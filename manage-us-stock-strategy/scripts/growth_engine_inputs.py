#!/usr/bin/env python3
"""Index engine (growth engine): reads the start record, the QQQ/TQQQ closes and the earlier results, and shapes them
for growth_engine.py (rules: docs/claude/engine-3x-proposal-2026-12-22.md section 2).

OWNER ONLY: the commands below write stock-strategy-system/growth_engine_start.json. Only the owner runs them, in their
own terminal. Claude sessions, scheduled tasks, Codex, Judge sessions and subagents never run them (tests use a
temporary folder). They place no order, read no broker and print no amount.

  python manage-us-stock-strategy/scripts/growth_engine_inputs.py show
  python manage-us-stock-strategy/scripts/growth_engine_inputs.py start --goal <USD>
  python manage-us-stock-strategy/scripts/growth_engine_inputs.py confirm REARM_NEW_BASE|THESIS_OK|UNKNOWN_OK|GOAL_OK|RULES_OK
  python manage-us-stock-strategy/scripts/growth_engine_inputs.py pause | resume | stop

Without a start record and without a held boost product nothing is read and the engine does not exist (off = as before).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable

import auto_core_bars
import growth_engine
from corporate_actions import STATUS_INVALID, STATUS_OK, adjust_closes, applicable_actions
from portfolio_exposure import closing_equity, exposure_config, held, snapshot_for
from validation_common import load_json


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STATE = REPO_ROOT / "stock-strategy-system/portfolio_state.json"
DEFAULT_POLICY = REPO_ROOT / "stock-strategy-system/alert_policy.json"
START_FILE = "growth_engine_start.json"  # next to the portfolio state file
DECISIONS_ROOT = "workspace/outputs/auto-core"
DECISION_FILE = "decision.json"
ALLOWED_SESSIONS = 3  # a purchase is the engine's when a normal result of the 3 sessions before it asked for it
RECORD_DAYS = 400  # how far back the records go when a held boost product has no readable start record
RECORD_KEYS = {"session", "names", "last_month_end", "target", "sell_all", "stop_ratio"}
RECORD_DATES = ("halted_on", "goal_on", "goal_near_on", "base_on", "ratio_on")
RULES_OK = "RULES_OK"
RULE_KEYS = ("boost", "base", "ceiling_total", "sma_sessions", "near_average", "cash_left", "freed_days", "due_limit",
             "exit_order", "stop")
KST = timezone(timedelta(hours=9))
CONFIRM_WORD = "\ud655\uc778"
HIDDEN = "(\uc228\uae40)"


# ---------------------------------------------------------------------------------------------
# Start record
# ---------------------------------------------------------------------------------------------

def start_path(state_path: Path) -> Path:
    return Path(state_path).with_name(START_FILE)


def _day(value: Any) -> str | None:
    """An ISO calendar date (YYYY-MM-DD) or None."""
    try:
        return value if isinstance(value, str) and date.fromisoformat(value).isoformat() == value else None
    except ValueError:
        return None


def read_start(path: Path) -> Any:
    """None without a file. A record that cannot be read is a string: growth_engine then says START_INVALID (the state
    is unknown, nothing new is bought). An odd field becomes None, so start_problems reports it; nothing is filled in."""
    path = Path(path)
    if not path.exists():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return "UNREADABLE"
    if not isinstance(raw, dict):
        return "NOT_AN_OBJECT"
    confirms, rules = raw.get("confirms", []), raw.get("rules")
    if not isinstance(confirms, list) or not isinstance(rules, list) or any(
            raw.get(key) is not None and _day(raw[key]) is None for key in ("stopped", "paused")):
        return "SHAPE"
    try:
        goal = Decimal(str(raw.get("goal")))
    except InvalidOperation:
        goal = None
    return {
        "date": _day(raw.get("date")), "goal": goal if goal is not None and goal.is_finite() else None,
        "confirms": [{"kind": item.get("kind"), "date": _day(item.get("date"))} if isinstance(item, dict) else item
                     for item in confirms],
        "stopped": raw.get("stopped"), "paused": raw.get("paused"),
        "rules": [{"date": _day(item.get("date")), "values": item.get("values")} if isinstance(item, dict) else item
                  for item in rules]}


def engine_on(section: dict[str, Any] | None, start: Any, holdings: Any) -> bool:
    """The engine exists only with its policy section and a start record or a held boost product."""
    return section is not None and (start is not None or section["boost"] in holdings)


# ---------------------------------------------------------------------------------------------
# Closes and month-end verdicts
# ---------------------------------------------------------------------------------------------

def closes_hash(closes: dict[str, str]) -> str:
    return hashlib.sha256(json.dumps(closes, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def fixed_closes(section: dict[str, Any], symbol: str, repo_root: Path) -> tuple[dict[str, str], str | None]:
    """The fixed closes of the days before the stored history, or ({}, problem). The hash is of the closes object, not
    of the file bytes (line endings differ between the repository and the PC)."""
    try:
        document = load_json(Path(repo_root) / section["fixed_closes_path"])
        closes = document["closes"]
        if document["symbol"] != symbol or not isinstance(closes, dict) or closes_hash(closes) != section["closes_sha256"]:
            return {}, "FIXED_CLOSES_MISMATCH"
    except (OSError, ValueError, KeyError, TypeError):
        return {}, "FIXED_CLOSES_UNREADABLE"
    return dict(closes), None


def month_ends(sessions: list[str]) -> list[str]:
    """Sessions whose next calendar session is in another month. The calendar's last session has no known next one."""
    return [now for now, later in zip(sessions, sessions[1:]) if now[:7] != later[:7]]


def _positive(value: Any) -> Decimal | None:
    try:
        number = Decimal(str(value))
    except InvalidOperation:
        return None
    return number if number.is_finite() and number > 0 else None


def split_suspects(symbol: str, closes: dict[str, Decimal], sessions: list[str]) -> list[str]:
    """SPLIT_SUSPECTED:<symbol>:<session> after the recorded splits, by the auto-core's own bar check."""
    known = {session: {"close": closes[session]} for session in sessions if session in closes}
    return auto_core_bars.split_suspects({"symbol": symbol, "sessions": known}, sessions[-1])


def verdict_list(closes: dict[str, Decimal], sessions: list[str], evaluation_session: str, before: str,
                 rules: dict[str, Any], records: dict[str, Any]) -> list[tuple[str, str | None, str | None, bool]]:
    """Month-end verdicts through the evaluation session from the last one measured before `before` (one that an earlier
    result recorded counts as measured); when none was measured there, from the last month end before it (its reason
    stays visible)."""
    found = growth_engine.month_verdicts(closes, sessions, month_ends(sessions), evaluation_session, rules)
    earlier = [index for index, item in enumerate(found) if item[0] < before]
    measured = [index for index in earlier if growth_engine.seen(found[index], records)]
    return found[(measured or earlier or [0])[-1]:]


def review_inputs(*, section: dict[str, Any], start: Any, snapshots: list[dict[str, Any]],
                  closes: dict[str, dict[str, str]], unverified: dict[str, dict[str, list[str]]],
                  corporate_actions: dict[str, Any], calendar_sessions: list[str], evaluation_session: str,
                  repo_root: Path, decisions_root: Path) -> dict[str, Any] | None:
    """The `engine` argument of build_exposure_review, or None while the engine does not exist. The stored Kiwoom close
    comes first; the fixed file only fills days without one, and a day whose stored close is not verified is a missing
    day, never filled from the fixed file."""
    current = snapshot_for(snapshots, evaluation_session)
    holdings = held(current) if current else {}
    if not engine_on(section, start, holdings):
        return None
    rules, _changed = growth_engine.rules_in_force(start, section, evaluation_session)
    boost, base = rules["boost"], rules["base"]
    sessions = [session for session in calendar_sessions if session <= evaluation_session]
    invalid = corporate_actions.get("status") == STATUS_INVALID
    actions = (applicable_actions(list(corporate_actions.get("actions") or []), evaluation_session)
               if corporate_actions.get("status") == STATUS_OK else [])
    problems: list[str] = ["CORPORATE_ACTIONS_INVALID"] if invalid else []
    fixed, problem = fixed_closes(section, base, repo_root)
    if problem:
        problems.append(problem)

    def usable(symbol: str, filler: dict[str, str]) -> dict[str, Decimal]:
        stored, marks = closes.get(symbol) or {}, unverified.get(symbol) or {}
        raw = {session: stored.get(session, filler.get(session)) for session in sessions if not marks.get(session)}
        adjusted = adjust_closes({symbol: {key: value for key, value in raw.items() if value is not None}}, actions)
        values = {session: _positive(value) for session, value in adjusted[symbol].items()}
        return {session: value for session, value in values.items() if value is not None}

    series = {boost: usable(boost, {}), base: usable(base, fixed)}
    recent = sessions[-rules["sma_sessions"]:]
    for symbol in (boost, base):
        if evaluation_session not in series[symbol] and (symbol == base or symbol in holdings):
            marked = (unverified.get(symbol) or {}).get(evaluation_session)
            problems.append(("CLOSE_UNVERIFIED:" if marked else "CLOSE_MISSING:") + symbol)
        suspects = split_suspects(symbol, series[symbol], recent)
        problems += suspects
        for item in suspects if symbol == base else []:
            del series[base][item.rsplit(":", 1)[1]]  # an average over an unrecorded split is not a verdict
    valid_start = isinstance(start, dict) and not growth_engine.start_problems(start)
    since = start["date"] if valid_start else ""
    records = growth_engine.records_of(record_cells(
        decisions_root, since or (date.fromisoformat(evaluation_session) - timedelta(days=RECORD_DAYS)).isoformat(),
        evaluation_session) if valid_start or boost in holdings else [], rules, since)
    verdicts = verdict_list({} if invalid else series[base], calendar_sessions, evaluation_session,
                            since or evaluation_session, rules, records)
    allowed = allowed_sessions(
        [session for session in sessions if session >= start["date"]
         and boost in held(snapshot_for(snapshots, session) or {})] if valid_start else [],
        sessions, decisions_root, boost)

    def days_of(lines: dict[str, Any]) -> list[dict[str, Any]]:
        return build_days(start=start, rules=rules, sessions=sessions, snapshots=snapshots, closes=closes, lines=lines,
                          actions=actions, evaluation_session=evaluation_session, allowed=allowed) if valid_start else []

    return {"section": section, "start": start, "verdicts": verdicts, "data_problems": problems, "days_of": days_of,
            "records": records}


# ---------------------------------------------------------------------------------------------
# The earlier results: what they recorded (records) and whether a purchase was asked for (allowed)
# ---------------------------------------------------------------------------------------------

def _run_folders(decisions_root: Path) -> list[Path]:
    return sorted((path for path in Path(decisions_root).glob("*") if _day(path.name) and path.is_dir()),
                  key=lambda path: path.name)


def _read_cell(folder: Path) -> dict[str, Any] | None:
    """The growth_engine cell of <folder>/decision.json; None without one or when the file cannot be read."""
    try:
        cell = load_json(folder / DECISION_FILE).get("growth_engine")
    except (OSError, ValueError, AttributeError):
        return None
    return cell if isinstance(cell, dict) else None


def _well_formed(cell: dict[str, Any]) -> bool:
    """Whether growth_engine.records_of can read the cell. One broken cell is skipped and never ends the review."""
    if not RECORD_KEYS <= cell.keys():
        return False
    names, month, ratio = cell["names"], cell["last_month_end"], cell["stop_ratio"]
    return (_day(cell["session"]) is not None and isinstance(names, dict)
            and all(isinstance(names.get(key), str) for key in ("boost", "base")) and type(names.get("sma_sessions")) is int
            and isinstance(month, dict) and {"session", "verdict"} <= month.keys()
            and (month["session"] is None or _day(month["session"]) is not None) and month["verdict"] in ("UP", "DOWN", None)
            and (cell["target"] is None or isinstance(cell["target"], str)) and isinstance(cell["sell_all"], list)
            and all(cell.get(key) is None or _day(cell[key]) is not None for key in RECORD_DATES)
            and (ratio is None or type(ratio) in (int, float) and math.isfinite(ratio) and ratio >= 0))


def record_cells(decisions_root: Path, first: str, evaluation_session: str) -> list[dict[str, Any]]:
    """The earlier results' cells for growth_engine.records_of, in the order of their run days from `first` on: every one
    that judged the evaluation session or an earlier one (after a U.S. holiday two runs judge the same session), the ones
    carried over a failed day too."""
    cells = [_read_cell(path) for path in _run_folders(decisions_root) if path.name >= first]
    return [cell for cell in cells if cell is not None and _well_formed(cell) and cell["session"] <= evaluation_session]


# ---------------------------------------------------------------------------------------------
# Facts of every session (days)
# ---------------------------------------------------------------------------------------------

def allowed_sessions(wanted: list[str], sessions: list[str], decisions_root: Path, boost: str) -> dict[str, bool]:
    """{session: did the latest normal result of the 3 sessions before it point at the boost product}. A normal result
    is the growth_engine cell of <decisions_root>/<KST day>/decision.json with fresh true; an unreadable or missing one
    is skipped, none at all is False. When two runs judged the same session (after a U.S. holiday), the later run counts:
    it may have withdrawn the purchase. Only the run days that can hold such a result are read, each once."""
    cells: dict[str, dict[str, Any] | None] = {}

    def cell_of(folder: Path) -> dict[str, Any] | None:
        if folder.name not in cells:
            cell = _read_cell(folder)
            good = cell is not None and cell.get("fresh") is True and isinstance(cell.get("session"), str)
            cells[folder.name] = cell if good else None
        return cells[folder.name]

    folders = _run_folders(decisions_root) if wanted else []
    found: dict[str, bool] = {}
    for session in wanted:
        window = [item for item in sessions if item < session][-ALLOWED_SESSIONS:]
        # The run that evaluates session S has a KST day after S and, for S before `session`, not after `session`.
        near = [cell_of(path) for path in folders if window and window[0] < path.name <= session]
        usable = [cell for cell in near if cell is not None and cell["session"] in window]
        latest = max(reversed(usable), key=lambda cell: cell["session"], default=None)  # the later run of a tie
        found[session] = latest is not None and latest.get("target") == boost
    return found


def build_days(*, start: dict[str, Any], rules: dict[str, Any], sessions: list[str], snapshots: list[dict[str, Any]],
               closes: dict[str, dict[str, str]], lines: dict[str, Any], actions: list[dict[str, Any]],
               evaluation_session: str, allowed: dict[str, bool]) -> list[dict[str, Any]]:
    """growth_engine.replay's days: every session from the one before the start date on, without a gap.

    equity: the revalued closing equity when the review lines have one; None for a session on hold or after
    evaluated_through (it is measured later, when the hold ends); else confirmed holdings x close + cash.
    qty: the confirmed quantity as of that day, scaled by the splits after its own as_of date (never twice).
    deposit: positive declared cash flows only, on the first session on or after their date.
    tax_due: None (no source), so reaching the goal is only decided by the owner's GOAL_OK."""
    revalued = {item["session"]: Decimal(item["closing_equity_usd"]) for item in lines.get("revalued_sessions") or []}
    skipped, through = set(lines.get("skipped_sessions") or []), lines.get("evaluated_through")
    adjustments = [(item["effective_date"], Decimal(str(item["amount_usd"])))
                   for item in (lines.get("cash_flow") or {}).get("adjustments") or []]
    first = max((index for index, session in enumerate(sessions) if session < start["date"]), default=0)
    days = []
    for index in range(first, len(sessions)):
        session, previous = sessions[index], sessions[index - 1] if index else ""
        snapshot = snapshot_for(snapshots, session)
        if session in revalued:
            equity = revalued[session]
        elif snapshot is None or session in skipped or through is None or session > through:
            equity = None
        else:
            equity = closing_equity(snapshot, closes, session, actions)[0]
        days.append({
            "session": session,
            "qty": None if snapshot is None else {
                symbol: _split_quantity(symbol, quantity, snapshot["as_of"], actions, evaluation_session)
                for symbol, quantity in held(snapshot).items() if symbol in (rules["boost"], rules["base"])},
            "equity": equity if equity is None or equity > 0 else None,
            "deposit": sum((amount for day, amount in adjustments if amount > 0 and previous < day <= session),
                           Decimal(0)),
            "tax_due": None, "allowed": allowed.get(session, False)})
    return days


def _split_quantity(symbol: str, quantity: int, as_of: str, actions: list[dict[str, Any]], through: str) -> Fraction:
    value = Fraction(quantity)
    for action in actions:
        if action["symbol"] == symbol and as_of < action["effective_session"] <= through:
            value *= Fraction(action["new_shares"], action["old_shares"])
    return value


# ---------------------------------------------------------------------------------------------
# Owner commands
# ---------------------------------------------------------------------------------------------

class CommandRefused(RuntimeError):
    """The command does not apply; nothing is written."""


def masked(record: dict[str, Any] | None) -> str:
    """The record without its amount and without the ended records' contents."""
    if record is None:
        return "(\uc5c6\uc74c)"
    shown = {key: HIDDEN if key == "goal" else len(value) if key == "ended" else value for key, value in record.items()}
    return json.dumps(shown, ensure_ascii=False, indent=1)


def change(record: dict[str, Any] | None, command: str, *, today: str, section: dict[str, Any], holdings: Any,
           kind: str | None = None, goal: str | None = None) -> dict[str, Any]:
    """The start record after one owner command (pure). CommandRefused when it does not apply."""
    values = {key: section[key] for key in RULE_KEYS}
    if command == "start":
        amount = _positive(goal)
        if amount is None:
            raise CommandRefused("\ubaa9\ud45c \uae08\uc561\uc774 \uc5c6\uac70\ub098 \uc774\uc0c1\ud568")
        ended = []
        if record is not None:
            if not record.get("stopped") or {section["boost"], record["rules"][0]["values"]["boost"]} & set(holdings):
                raise CommandRefused("\uc774\ubbf8 \uc2dc\uc791 \uae30\ub85d\uc774 \uc788\uc74c. stop\uc744 \ud558\uace0 \ubc30\uc218 \uc0c1\ud488\uc744 \ub2e4 \ud310 \ub4a4\uc5d0\ub9cc \uc0c8\ub85c \uc2dc\uc791")
            ended = [*record.get("ended", []), {key: value for key, value in record.items() if key != "ended"}]
        return {"date": today, "goal": format(amount, "f"), "confirms": [], "stopped": None, "paused": None,
                "rules": [{"date": today, "values": values}], **({"ended": ended} if ended else {})}
    if record is None:
        raise CommandRefused("\uc2dc\uc791 \uae30\ub85d\uc774 \uc5c6\uc74c")
    changed = json.loads(json.dumps(record))
    if command == "confirm" and kind == RULES_OK:
        first, latest = record["rules"][0]["values"], record["rules"][-1]["values"]
        if (values["boost"], values["base"]) != (first["boost"], first["base"]):
            raise CommandRefused("\uc0c1\ud488\uc774 \ubc14\ub01c. \ub2e4 \ud310 \ub4a4 \uc0c8 \uc2dc\uc791 \uae30\ub85d\uc73c\ub85c")
        if growth_engine.clean_rules(latest) == growth_engine.clean_rules(values):
            raise CommandRefused("\uc815\ucc45 \uac12\uc774 \uc2dc\uc791 \uae30\ub85d\uacfc \uc774\ubbf8 \uac19\uc74c")
        changed["rules"].append({"date": today, "values": values})
    elif command == "confirm":
        if kind not in growth_engine.CONFIRMS:
            raise CommandRefused("\ubaa8\ub974\ub294 \ud655\uc778 \uc885\ub958")
        changed.setdefault("confirms", []).append({"kind": kind, "date": today})
    elif command in ("pause", "stop"):
        key = "paused" if command == "pause" else "stopped"
        if record.get(key):
            raise CommandRefused("\uc774\ubbf8 \ub418\uc5b4 \uc788\uc74c")
        changed[key] = today
    elif command == "resume":
        if not record.get("paused"):
            raise CommandRefused("\uba48\ucdb0 \uc788\uc9c0 \uc54a\uc74c")
        changed["paused"] = None
    else:
        raise CommandRefused("\ubaa8\ub974\ub294 \uba85\ub839")
    return changed


def execute(command: str, *, path: Path, policy_path: Path, state_path: Path, today: str, kind: str | None = None,
            goal: str | None = None, ask: Callable[[str], str] = input, out: Callable[[str], None] = print) -> bool:
    """Runs one command. A write shows the record before and after, takes the typed confirmation word, checks that the
    file did not change meanwhile and replaces it in one step. Returns whether something was written."""
    path = Path(path)
    before = path.read_bytes() if path.exists() else None
    record = None if before is None else json.loads(before.decode("utf-8-sig"))
    if command == "show":
        out(masked(record))
        return False
    if record is not None and growth_engine.start_problems(read_start(path)):
        raise CommandRefused("\uc2dc\uc791 \uae30\ub85d\uc774 \uc774\uc0c1\ud568. \ud30c\uc77c\uc744 \uba3c\uc800 \ud655\uc778")
    section = exposure_config(load_json(policy_path)).get("growth_engine")
    if section is None:
        raise CommandRefused("\uc815\ucc45\uc5d0 \uc9c0\uc218 \uc5d4\uc9c4 \uad6c\uc5ed\uc774 \uc5c6\uc74c")
    holdings = [symbol for symbol, quantity in (load_json(state_path).get("holdings") or {}).items() if quantity]
    after = change(record, command, today=today, section=section, holdings=holdings, kind=kind, goal=goal)
    out("\ubc14\uafb8\uae30 \uc804:\n" + masked(record) + "\n\ubc14\uafbc \ub4a4:\n" + masked(after))
    if record is None or record.get("goal") != after["goal"]:
        out("\ubaa9\ud45c \uae08\uc561\uc774 \uc0c8\ub85c \uc801\ud798(\uae08\uc561\uc740 \ubcf4\uc774\uc9c0 \uc54a\uc74c)")
    try:
        typed = ask("\uc774\ub300\ub85c \uc801\uc73c\ub824\uba74 '" + CONFIRM_WORD + "'\uc744 \uc785\ub825: ").strip()
    except EOFError:
        typed = ""
    if typed != CONFIRM_WORD:
        out("\uc801\uc9c0 \uc54a\uc74c")
        return False
    if (path.read_bytes() if path.exists() else None) != before:
        raise CommandRefused("\uadf8 \uc0ac\uc774 \ud30c\uc77c\uc774 \ubc14\ub01c. \ub2e4\uc2dc \uc2e4\ud589")
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(after, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if growth_engine.start_problems(read_start(temporary)):
        temporary.unlink()
        raise CommandRefused("\ub9cc\ub4e0 \uae30\ub85d\uc774 \uc774\uc0c1\ud568. \uc801\uc9c0 \uc54a\uc74c")
    os.replace(temporary, path)
    out("\uc801\uc74c. \ub2e4\uc74c \uc790\ub3d9 \uc2e4\ud589\ubd80\ud130 \uc4f0\uc784")
    return True


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description="Index engine start record (owner only)")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("start").add_argument("--goal", required=True)
    commands.add_parser("confirm").add_argument("kind", choices=[*sorted(growth_engine.CONFIRMS), RULES_OK])
    for name in ("pause", "resume", "stop", "show"):
        commands.add_parser(name)
    args = parser.parse_args(argv)
    if args.command != "show" and not sys.stdin.isatty():
        print("\uc0ac\uc7a5\uc774 \uc790\uae30 \ud130\ubbf8\ub110\uc5d0\uc11c \uc9c1\uc811 \uc2e4\ud589\ud558\ub294 \uba85\ub839")
        return 2
    try:
        execute(args.command, path=start_path(DEFAULT_STATE), policy_path=DEFAULT_POLICY, state_path=DEFAULT_STATE,
                today=datetime.now(KST).date().isoformat(), kind=getattr(args, "kind", None),
                goal=getattr(args, "goal", None))
    except (CommandRefused, OSError, ValueError) as exc:
        print("\ud558\uc9c0 \uc54a\uc74c: " + str(exc))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
