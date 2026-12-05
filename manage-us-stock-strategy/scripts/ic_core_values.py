#!/usr/bin/env python3
"""ic-corecalc: the core's own price-trigger, R-REC1 and buy-requirement (4)(5) values for the integrated check.

Read only. Two commands:

  values  Reads the inputs the auto-core decide run reads (calendar, the same KST day's T1 result and broker
          snapshot, 30-minute pages with the split record, card registry, watchlist, research records, alert
          policy multipliers, the R-REC1 document, M6 documents), runs the core's own functions on them
          (auto_core_rules.evaluate_symbol, build_series, rrec1, m6_listed; auto_core_tickets.buy_requirements
          for cells 4 and 5 only) and prints one JSON document to standard output. It writes no file.
  apply   Standard library only. Checks the sha256 of a values output file (the same bytes are then parsed),
          and writes a copy of a dashboard run document with the price-trigger states, the account shock gate
          and buy-requirement cells 4 and 5 taken from it. Only existing keys are changed, with one addition: a
          core trigger that is hit, review or pending and has no item in the first run-document block of its
          symbol is appended to that block's existing "items" list (five keys: id, label, name, note, state).
          No block or other key is created; the input is not changed. Cells that depend on today's official
          facts (shock open, RG1, the account RREC item, cell 5) move only towards blocking.

No new formula, threshold or constant is written here: every judged value is a return value of a core function.
Official-fact groups (good_news_drop, bad_news_rise), NOCARD, the LLM-only ids and triggers without a group are
outside this helper (the integrated check judges them) and are never written.
Nothing here reads quantities, cash or account identifiers into its output (held symbol codes only).
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Any, Callable
from zoneinfo import ZoneInfo

SCHEMA = "ic-core-values-1.2"
SCRIPTS = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS.parents[1]
KST = ZoneInfo("Asia/Seoul")
AS_OF_TIME = time(6, 40)
EXCLUDED_GROUPS = ("good_news_drop", "bad_news_rise")  # official-fact groups: judged by the integrated check
EXCLUDED_IDS = ("NOCARD",)
ACCOUNT_CODE = chr(0xACC4) + chr(0xC88C)  # the account block code of the run document (code points: ASCII source)
ACCOUNT_ITEM = "RREC"
ALIAS_SEPARATOR = chr(0x00B7)  # the middle dot between aliases of one run-document item
STATE_MAP = {"hit": "hit", "review": "hit", "pending": "near", "none": "none", "unk": "unk"}
ALIAS_RANK = {"hit": 3, "near": 2, "unk": 1, "none": 0}
BLOCK_RANK = {"hit": 3, "unk": 2, "near": 1, "none": 0}
ADDED_STATES = ("hit", "review", "pending")  # core trigger states that apply adds when the run document lacks them
ADDED_LABEL = "\ucf54\uc5b4 \uacc4\uc0b0 \ucd94\uac00"  # label of an item added by apply (escaped: ASCII source)
FIXED = "IC_CORE_VALUES"  # placeholder of the buy_requirements arguments that cells 4 and 5 do not read
EXIT_FAIL = 2
EXIT_APPLY_REFUSED = 3


class ValuesFailure(RuntimeError):
    """An input the values command needs is missing or invalid (exit 2, status FAIL)."""


# ---------------------------------------------------------------------------------------------
# compute (pure: no file, clock or network)
# ---------------------------------------------------------------------------------------------

def _excluded_trigger(trigger: dict[str, Any], excluded: dict[str, Any]) -> bool:
    return (trigger.get("group") is None or trigger.get("group") in excluded["groups"]
            or trigger.get("id") in excluded["ids"])


def _flag(value: Any) -> str:
    return "true" if value is True else "false" if value is False else "unk"


def _gate_text(rg: dict[str, Any]) -> str:
    return ",".join(f"{gate}:{rg.get(gate, 'na')}" for gate in ("RG1", "RG2", "RG3", "RG4"))


def state_lines(symbols: dict[str, Any], shock: dict[str, Any], buy_cells: dict[str, Any], m6: dict[str, str],
                excluded: dict[str, Any]) -> str:
    lines = []
    for code in sorted(symbols):
        kept = sorted((trigger["id"], trigger["state"]) for trigger in symbols[code]["triggers"]
                      if not _excluded_trigger(trigger, excluded))
        lines.append(f"{code}|" + ",".join(f"{rule_id}:{state}" for rule_id, state in kept))
    portfolio = shock["portfolio"]
    lines.append(f"RREC|open:{_flag(portfolio['open'])}," + _gate_text(portfolio["rg"] or {}))
    for code in sorted(shock["by_symbol"]):
        item = shock["by_symbol"][code]
        lines.append(f"RREC:{code}|open:{_flag(item['open'])}," + _gate_text(item["rg"] or {}))
    for code in sorted(buy_cells):
        cell4, cell5 = buy_cells[code]
        lines.append(f"BUY:{code}|4:{cell4['s']},5:{cell5['s']}")
    lines.append("M6|" + ",".join(f"{code}:{m6[code]}" for code in sorted(m6)))
    return "".join(line + "\n" for line in lines)


def compute(*, evaluation_session: str, calendar: dict[str, Any], bars: dict[str, Any], holdings: Any,
            members: Any, sectors: dict[str, Any], checks: dict[str, Any], multipliers: dict[str, Any],
            facts: list[dict[str, Any]] | None, research: dict[str, Any], ev3: list[str],
            m6_docs: list[tuple[str, str]], approved_buy: Any) -> dict[str, Any]:
    """The core values of one evaluation session (see the module docstring). bars: load_symbol-shaped results;
    holdings: held symbol codes; checks: inputs.card_check results; research: {sessions, damage} of the earlier
    records (today's record is assumed to be written for the evaluation session: assumed_today_record)."""
    import auto_core_compare as compare_module
    import auto_core_decide as decide_module
    import auto_core_rules as rules
    import auto_core_tickets as tickets_module

    sessions = sorted(calendar["sessions"])
    held = set(holdings)
    member_list = list(members)
    symbols = sorted(held | set(member_list))
    excluded = {"groups": list(EXCLUDED_GROUPS),
                "ids": list(EXCLUDED_IDS) + sorted(set(compare_module.LLM_ONLY_IDS) - set(EXCLUDED_IDS))}
    results: dict[str, dict[str, Any]] = {}
    for symbol in symbols:
        is_held = symbol in held
        check = checks[symbol]
        own_facts = None if facts is None else [fact for fact in facts if fact["symbol"] == symbol]
        results[symbol] = rules.evaluate_symbol(symbol=symbol, role="held" if is_held else "member",
                                                bars=bars.get(symbol), calendar=calendar,
                                                evaluation_session=evaluation_session,
                                                registry_entry=check["entry"], held=is_held,
                                                member=symbol in member_list, multiplier=multipliers.get(symbol),
                                                facts=own_facts, buy_approved=symbol in approved_buy)
    series = {}
    for symbol in sorted(bars):
        if bars[symbol]["status"] == "OK" and not bars[symbol]["split_suspects"]:
            series[symbol] = rules.build_series(bars[symbol]["adjusted"], sessions, evaluation_session)
    research_sessions = sorted(set(research["sessions"]) | {evaluation_session})
    damage = list(research["damage"])
    accepted_on = {symbol: decide_module.card_accepted_on(checks[symbol]) for symbol in symbols}
    benchmark = rules.C["RREC_BENCHMARK"]
    shocks = {}
    for symbol in symbols:
        shocks[symbol] = rules.rrec1(benchmark=series.get(benchmark), candidate=series.get(symbol),
                                     evaluation_session=evaluation_session, ev3_user_dates=ev3,
                                     thesis_damage=damage, candidate_symbol=symbol,
                                     research_sessions=research_sessions,
                                     rg2_series=series.get(rules.rg2_benchmark(sectors.get(symbol))),
                                     card_accepted_on=accepted_on[symbol])
    portfolio = rules.rrec1(benchmark=series.get(benchmark), candidate=None, evaluation_session=evaluation_session,
                            ev3_user_dates=ev3, thesis_damage=damage, research_sessions=research_sessions,
                            card_accepted_on=decide_module.portfolio_accepted_on(accepted_on, holdings))
    buy_cells, m6 = {}, {}
    for symbol in symbols:
        listed = rules.m6_listed(symbol, m6_docs)
        row = tickets_module.buy_requirements(
            symbol=symbol, held=False, s7={}, nominal={"n": None, "status": FIXED}, peaks={}, earnings=None,
            calendar_sessions=sessions, buy_session=None, evaluation_session=evaluation_session, generated_at=None,
            cash=None, close=None, check={"entry": None}, evidence={}, watch_status=None, m6=listed,
            shock=shocks[symbol], research_block=FIXED)
        buy_cells[symbol] = [{"s": row["c"][3]["s"], "t": row["c"][3]["t"]},
                             {"s": row["c"][4]["s"], "t": row["c"][4]["t"]}]
        m6[symbol] = listed["s"]
    symbols_out = {}
    for symbol in symbols:
        result = results[symbol]
        entry = checks[symbol]["entry"] or {}
        kinds = {trigger.get("id"): trigger.get("kind") for trigger in entry.get("card_triggers") or []}
        replaced = {}
        for trigger in result["triggers"]:
            if trigger["source"] != "card":
                continue
            common = rules.CARD_KINDS.get(kinds.get(trigger["id"]), (None, None))[1]
            if common is not None:
                replaced[common] = trigger["id"]
        symbols_out[symbol] = {
            "status": result["status"], "reasons": list(result["reasons"]), "indicators": result["indicators"],
            "triggers": [{key: trigger.get(key) for key in ("id", "group", "name", "side", "state", "previous_state",
                                                             "new", "source")} for trigger in result["triggers"]],
            "groups": {group: item["state"] for group, item in sorted(result["groups"].items())},
            "replaced": dict(sorted(replaced.items())),
            "c8": rules.c8_thresholds(entry or None, multipliers.get(symbol)),
            "margins": result.get("margins"),
        }
    shock = {
        "portfolio": {"status": portfolio["status"], "open": portfolio["open"], "event": portfolio["event"],
                      "rg": dict(portfolio["rg"]), "ds1": portfolio["ds1"], "closed_at": portfolio.get("closed_at"),
                      "reasons": list(portfolio["reasons"])},
        "by_symbol": {symbol: {"status": item["status"], "open": item["open"], "rg": dict(item["rg"])}
                      for symbol, item in shocks.items()},
    }
    lines = state_lines(symbols_out, shock, buy_cells, m6, excluded)
    return {
        "schema": SCHEMA, "status": "OK", "evaluation_session": evaluation_session, "assumed_today_record": True,
        "facts_scope": "prior_records", "excluded": excluded, "symbols": symbols_out, "shock": shock,
        "buy_cells": buy_cells, "m6": m6, "state_lines": lines,
        "state_lines_sha256": hashlib.sha256(lines.encode("utf-8")).hexdigest(),
    }


# ---------------------------------------------------------------------------------------------
# values (reads the repository; writes nothing)
# ---------------------------------------------------------------------------------------------

def _load_calendar(now: datetime) -> dict[str, Any]:
    from regular_session_close_history import calendar_from_snapshot, load_production_snapshot

    snapshot, failure = load_production_snapshot(now)
    if snapshot is None:
        raise ValuesFailure(f"SESSION_CALENDAR_UNAVAILABLE:{failure}")
    return calendar_from_snapshot(snapshot)


def _read_json(path: Path) -> Any:
    return json.loads(Path(path).read_bytes().decode("utf-8-sig"))


def _exchange(symbol: str, closes_root: Path) -> str:
    """The exchange of <closes_root>/history/<code>.close-history.json (the file auto_core.known_exchange reads)."""
    path = Path(closes_root) / "history" / f"{symbol}.close-history.json"
    if not path.is_file():
        return "NASDAQ"
    return _read_json(path).get("exchange") or "NASDAQ"


def _ok_bars(symbol: str, sessions: dict[str, Any]) -> dict[str, Any]:
    from decimal import Decimal

    def number(value: Any) -> Any:
        return None if value is None else Decimal(str(value))

    data = {}
    for day, bar in sessions.items():
        close = number(bar["close"])
        complete = all(bar.get(key) is not None for key in ("high", "low", "volume"))
        data[day] = {"open": close, "close": close, "high": number(bar.get("high")), "low": number(bar.get("low")),
                     "volume": number(bar.get("volume")), "complete": complete,
                     "reasons": [] if complete else ["INCOMPLETE"]}
    raw = {"symbol": symbol, "status": "OK", "errors": [], "sessions": data, "continuity_gaps": []}
    return {"symbol": symbol, "status": "OK", "errors": [], "raw": raw, "adjusted": raw, "applied_actions": [],
            "split_suspects": [], "continuity_gaps": []}


def collect(*, repo: Path, now: datetime, series_json: Path | None = None,
            calendar_loader: Callable[[datetime], dict[str, Any]] | None = None,
            committed_check: Callable[[Path, Path], tuple[bool, str | None]] | None = None) -> dict[str, Any]:
    """Read the inputs as auto_core_decide does and return the full values document (raises ValuesFailure)."""
    import auto_core_bars as bars_module
    import auto_core_decide as decide_module
    import auto_core_inputs as inputs
    import auto_core_rules as rules
    import auto_core_tickets as tickets_module
    import run_portfolio_exposure_review as review_module

    repo = Path(repo)

    def under_repo(path: Path) -> Path:
        return repo / Path(path).relative_to(decide_module.REPO_ROOT)

    output_root = under_repo(decide_module.AUTO_OUTPUT_ROOT)
    closes_root = under_repo(decide_module.CLOSES_ROOT)
    docs_dir = under_repo(decide_module.DOCS_DIR)
    research_root = under_repo(inputs.RESEARCH_ROOT)
    registry_path = under_repo(inputs.REGISTRY_PATH)
    watchlist_path = under_repo(inputs.WATCHLIST_PATH)
    alert_path = under_repo(decide_module.POLICY_PATHS["alert"])
    recovery_path = docs_dir / decide_module.RECOVERY_GATE_DOC.name

    day = now.astimezone(KST).date().isoformat()
    calendar = (calendar_loader or _load_calendar)(now)
    sessions = sorted(calendar["sessions"])
    external = None
    if series_json is not None:
        try:
            external = _read_json(series_json)
            evaluation_session = str(external["evaluation_session"])
            external_holdings = sorted(str(code).upper() for code in external["holdings"])
            external_bars = {str(code).upper(): item["sessions"] for code, item in external["bars"].items()}
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            raise ValuesFailure(f"SERIES_JSON_INVALID:{type(exc).__name__}") from exc
        if evaluation_session not in calendar["sessions"]:
            raise ValuesFailure("SERIES_JSON_SESSION_NOT_IN_CALENDAR")
    else:
        evaluation_session = review_module.expected_completed_session(calendar, now)
        if evaluation_session is None:
            raise ValuesFailure("NO_COMPLETED_SESSION")
    t1 = None
    if external is None:
        output_directory = output_root / day
        t1_path = output_directory / decide_module.T1_RESULT_FILE
        try:
            t1 = _read_json(t1_path) if t1_path.is_file() else None
        except (OSError, ValueError) as exc:
            raise ValuesFailure("T1_RESULT_UNREADABLE") from exc
        if t1 is None:
            raise ValuesFailure("T1_RESULT_MISSING")
        if not isinstance(t1, dict) or t1.get("status") == "FAIL":
            raise ValuesFailure("T1_NOT_OK")
        snapshot_path = output_directory / decide_module.SNAPSHOT_FILE
        try:
            snapshot = _read_json(snapshot_path) if snapshot_path.is_file() else None
            held = sorted(decide_module.snapshot_holdings(snapshot)) if snapshot is not None else None
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            raise ValuesFailure("BROKER_SNAPSHOT_MISSING") from exc
        if held is None:
            raise ValuesFailure("BROKER_SNAPSHOT_MISSING")
    else:
        held = external_holdings
    registry = inputs.load_registry(registry_path, repo=repo,
                                    committed_check=committed_check or inputs.registry_committed)
    watchlist = inputs.load_watchlist(watchlist_path)
    m6_docs = inputs.m6_documents(docs_dir)
    recovery_text = recovery_path.read_text(encoding="utf-8") if recovery_path.is_file() else ""
    try:
        policy = _read_json(alert_path)
        multipliers = dict(policy["portfolio_exposure_policy"]["nominal_multipliers"])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ValuesFailure("ALERT_POLICY_UNREADABLE") from exc
    members = sorted(watchlist["members"])
    sectors = {symbol: (watchlist["members"].get(symbol) or {}).get("sector")
               or ((registry["entries"].get(symbol) or {}).get("sector")) for symbol in set(held) | set(members)}
    benchmarks = {rules.C["RREC_BENCHMARK"]} | {rules.rg2_benchmark(sector) for sector in sectors.values()}
    universe = sorted(set(held) | set(members) | benchmarks)
    isolated: list[str] = []
    bars: dict[str, Any] = {}
    if external is None:
        try:
            isolated = decide_module.t1_isolated(t1, holdings=held, benchmarks=benchmarks)
        except decide_module.DecideFailure as exc:
            raise ValuesFailure(decide_module.T1_BARS_ISOLATED_INVALID) from exc
        corporate = review_module.load_corporate_actions(closes_root, sessions)
        for symbol in universe:
            loaded = bars_module.load_symbol(symbol, pages_root=closes_root / "pages", calendar=calendar,
                                             corporate_actions=corporate, evaluation_session=evaluation_session,
                                             exchange=_exchange(symbol, closes_root))
            if symbol in isolated:
                loaded = {**loaded, "status": "ISOLATED", "errors": [decide_module.T1_BARS_ISOLATED],
                          "split_suspects": []}
            bars[symbol] = loaded
    else:
        bars = {symbol: _ok_bars(symbol, item) for symbol, item in external_bars.items()}
    checks = {symbol: inputs.card_check(symbol, registry, watchlist, repo=repo, held=symbol in held)
              for symbol in sorted(set(held) | set(members))}
    window = [session for session in sessions if session <= evaluation_session][-rules.C["RREC_WINDOW_SESSIONS"]:]
    run_day = (date.fromisoformat(day) - timedelta(days=1)).isoformat()
    research = inputs.load_research(root=research_root, run_day=run_day, calendar_sessions=sessions,
                                    decide_time=now, registry=registry, window_start=window[0])
    document = compute(evaluation_session=evaluation_session, calendar=calendar, bars=bars, holdings=held,
                       members=members, sectors=sectors, checks=checks, multipliers=multipliers,
                       facts=research["facts"], research={"sessions": research["sessions"],
                                                          "damage": research["damage"]},
                       ev3=rules.ev3_dates(recovery_text), m6_docs=m6_docs,
                       approved_buy=tickets_module.APPROVED_BUY)
    return {
        "schema": document["schema"], "status": document["status"],
        "evaluation_session": document["evaluation_session"],
        "source": "series-json" if external is not None else "repo",
        "assumed_today_record": document["assumed_today_record"], "facts_scope": document["facts_scope"],
        "excluded": document["excluded"],
        "rules_sha256": hashlib.sha256(Path(rules.__file__).read_bytes()).hexdigest(),
        "t1_isolated": list(isolated), "symbols": document["symbols"], "shock": document["shock"],
        "buy_cells": document["buy_cells"], "m6": document["m6"], "state_lines": document["state_lines"],
        "state_lines_sha256": document["state_lines_sha256"],
    }


def render(document: dict[str, Any]) -> str:
    """The values output text (ASCII JSON, sorted keys, final newline); apply hashes these bytes."""
    return json.dumps(document, ensure_ascii=True, sort_keys=True, indent=1) + "\n"


def compact(document: dict[str, Any]) -> dict[str, Any]:
    return {"status": document["status"], "state_lines": document["state_lines"],
            "state_lines_sha256": document["state_lines_sha256"],
            "symbols": {code: {"status": item["status"], "reasons": item["reasons"]}
                        for code, item in document["symbols"].items()}}


def now_for(as_of: str | None) -> datetime:
    if as_of is None:
        return datetime.now(KST)
    return datetime.combine(date.fromisoformat(as_of), AS_OF_TIME, tzinfo=KST)


def run_values(argv_args: argparse.Namespace, *, out: Any = None, err: Any = None,
               calendar_loader: Callable[[datetime], dict[str, Any]] | None = None,
               committed_check: Callable[[Path, Path], tuple[bool, str | None]] | None = None) -> int:
    out = out or sys.stdout
    err = err or sys.stderr
    try:
        now = now_for(argv_args.as_of)
        document = collect(repo=Path(argv_args.repo), now=now, series_json=argv_args.series_json,
                           calendar_loader=calendar_loader, committed_check=committed_check)
    except Exception as exc:  # noqa: BLE001 - any failure is a visible FAIL, never a partial document
        reason = str(exc) if isinstance(exc, ValuesFailure) else f"UNEXPECTED_ERROR:{type(exc).__name__}"
        out.write(json.dumps({"status": "FAIL", "reasons": [reason]}, separators=(",", ":")) + "\n")
        err.write(f"{reason}\n")
        return EXIT_FAIL
    out.write(render(compact(document) if argv_args.compact else document))
    return 0


# ---------------------------------------------------------------------------------------------
# apply (standard library only)
# ---------------------------------------------------------------------------------------------

class ApplyRefused(RuntimeError):
    """apply writes nothing (exit 3)."""


def _counts() -> dict[str, Any]:
    return {"changed": 0, "same": 0, "added": 0, "kept": [], "missing": []}


def _alias_state(alias: str, triggers: dict[str, dict[str, Any]], replaced: dict[str, str],
                 excluded: dict[str, Any]) -> tuple[str, str | None]:
    """('info', None) | ('excluded', None) | ('unfound', None) | ('state', mapped state) of one alias."""
    trigger = triggers.get(alias)
    if trigger is None and alias in replaced:
        trigger = triggers.get(replaced[alias])
    if trigger is None:
        return ("excluded", None) if alias in excluded["ids"] else ("unfound", None)
    if trigger.get("state") == "info":
        return "info", None
    if _excluded_trigger(trigger, excluded) or alias in excluded["ids"]:
        return "excluded", None
    mapped = STATE_MAP.get(trigger.get("state"))
    return ("state", mapped) if mapped is not None else ("unfound", None)


def _apply_triggers(run: dict[str, Any], values: dict[str, Any], counts: dict[str, Any]) -> None:
    excluded = values["excluded"]
    blocks = [block for block in run.get("triggers") or [] if isinstance(block, dict)]
    present: dict[str, set[str]] = {}
    first_block: dict[str, dict[str, Any]] = {}
    for block in blocks:
        code = block.get("code")
        symbol = values["symbols"].get(code)
        if symbol is None:
            continue
        first_block.setdefault(code, block)  # document order: missing items are added to this block only
        triggers = {trigger["id"]: trigger for trigger in symbol["triggers"]}
        replaced = symbol.get("replaced") or {}
        seen = present.setdefault(code, set())
        for item in block.get("items") or []:
            if not isinstance(item, dict):
                continue
            aliases = [alias.strip() for alias in str(item.get("id") or "").split(ALIAS_SEPARATOR) if alias.strip()]
            for alias in aliases:
                seen.add(alias)
                if alias in replaced:
                    seen.add(replaced[alias])
            found = [_alias_state(alias, triggers, replaced, excluded) for alias in aliases]
            useful = [(kind, state) for kind, state in found if kind != "info"]
            if not useful:
                continue  # every alias is an information trigger: left as it is
            if any(kind != "state" for kind, _state in useful) or "state" not in item:
                counts["kept"].append(f"{code}:{item.get('id')}")
                continue
            target = max((state for _kind, state in useful), key=lambda state: ALIAS_RANK[state])
            if item["state"] == target:
                counts["same"] += 1
            else:
                item["state"] = target
                counts["changed"] += 1
    for code in sorted(values["symbols"]):
        seen = present.setdefault(code, set())
        block = first_block.get(code)
        items = block.get("items") if block is not None else None
        for trigger in values["symbols"][code]["triggers"]:
            if _excluded_trigger(trigger, excluded) or trigger.get("state") not in ADDED_STATES:
                continue
            if trigger["id"] in seen:
                continue
            if not isinstance(items, list):
                counts["missing"].append(f"{code}:{trigger['id']}")  # no block or no items list: nothing created
                continue
            items.append({"id": trigger["id"], "label": ADDED_LABEL, "name": trigger.get("name") or trigger["id"],
                          "note": "", "state": STATE_MAP[trigger["state"]]})
            seen.add(trigger["id"])
            counts["added"] += 1


def _more_blocking(core_rank: int, run_rank: int, write: Callable[[], None], label: str,
                   counts: dict[str, Any]) -> None:
    if core_rank > run_rank:
        write()
        counts["changed"] += 1
    elif run_rank > core_rank:
        counts["kept"].append(label)
    else:
        counts["same"] += 1


def _apply_shock(run: dict[str, Any], values: dict[str, Any], counts: dict[str, Any]) -> None:
    portfolio = values["shock"]["portfolio"]
    core_rg = portfolio.get("rg") or {}
    damage_only = portfolio.get("status") == "no" and portfolio.get("open") is False
    shock = run.get("shock")
    if not isinstance(shock, dict):
        counts["missing"].append("shock")
    else:
        rg = shock.get("rg")
        if not isinstance(rg, dict):
            counts["missing"].append("shock.rg")
        for gate in ("RG2", "RG3", "RG4"):
            if not isinstance(rg, dict):
                break
            key = next((name for name in (gate.lower(), gate) if name in rg), None)
            if key is None:
                counts["missing"].append(f"shock.rg.{gate.lower()}")
            elif gate not in core_rg or damage_only:
                counts["kept"].append(f"shock.rg.{key}")
            else:
                target = core_rg[gate] == "ok"
                if rg[key] is target:
                    counts["same"] += 1
                else:
                    rg[key] = target
                    counts["changed"] += 1
        # Fact-dependent cells: only towards blocking.
        if "open" not in shock:
            counts["missing"].append("shock.open")
        elif damage_only:
            counts["kept"].append("shock.open")
        else:
            core_open = portfolio.get("open") is True
            run_open = bool(shock["open"])

            def write_open() -> None:
                shock["open"] = True

            _more_blocking(int(core_open), int(run_open), write_open, "shock.open", counts)
        if isinstance(rg, dict):
            key = next((name for name in ("rg1", "RG1") if name in rg), None)
            if key is None:
                counts["missing"].append("shock.rg.rg1")
            elif "RG1" not in core_rg or damage_only:
                counts["kept"].append(f"shock.rg.{key}")
            else:
                core_block = core_rg["RG1"] != "ok"
                run_block = rg[key] not in ("ok", True, "hit")

                def write_rg1() -> None:
                    rg[key] = False

                _more_blocking(int(core_block), int(run_block), write_rg1, f"shock.rg.{key}", counts)
    items = [item for block in run.get("triggers") or [] if isinstance(block, dict) and block.get("code") == ACCOUNT_CODE
             for item in block.get("items") or [] if isinstance(item, dict) and item.get("id") == ACCOUNT_ITEM]
    if not items:
        counts["missing"].append(f"{ACCOUNT_CODE}:{ACCOUNT_ITEM}")
    core_state = "hit" if portfolio.get("open") is True else "unk" if portfolio.get("status") == "unk" else "none"
    for item in items:
        label = f"{ACCOUNT_CODE}:{ACCOUNT_ITEM}"
        if "state" not in item:
            counts["missing"].append(label + ".state")
            continue
        if damage_only:
            counts["kept"].append(label)
            continue

        def write_state(item: dict[str, Any] = item) -> None:
            item["state"] = core_state

        _more_blocking(BLOCK_RANK[core_state], BLOCK_RANK.get(item["state"], 0), write_state, label, counts)


def _write_cell(cell: dict[str, Any], value: dict[str, str]) -> bool:
    """Existing keys s and t only; True when something changed."""
    changed = False
    for key in ("s", "t"):
        if key in cell and cell[key] != value[key]:
            cell[key] = value[key]
            changed = True
    return changed


def _apply_buy_cells(run: dict[str, Any], values: dict[str, Any], counts: dict[str, Any]) -> None:
    buy = run.get("buyReq")
    rows = buy.get("rows") if isinstance(buy, dict) else None
    if not isinstance(rows, list):
        counts["missing"].append("buyReq.rows")
        return
    by_code = {}
    for row in rows:
        if isinstance(row, dict) and row.get("code") not in by_code:
            by_code[row.get("code")] = row
    for code in sorted(values["buy_cells"]):
        cell4, cell5 = values["buy_cells"][code]
        row = by_code.get(code)
        if row is None:
            counts["missing"].append(f"buyReq:{code}")
            continue
        cells = row.get("c")
        if not isinstance(cells, list) or len(cells) < 5 or not isinstance(cells[3], dict) \
                or not isinstance(cells[4], dict) or "s" not in cells[3] or "s" not in cells[4]:
            counts["missing"].append(f"buyReq:{code}:c")
            continue
        if _write_cell(cells[3], cell4):
            counts["changed"] += 1
        else:
            counts["same"] += 1
        if cell5["s"] in ("no", "unk"):
            if _write_cell(cells[4], cell5):
                counts["changed"] += 1
            else:
                counts["same"] += 1
        elif cells[4]["s"] != "ok":
            counts["kept"].append(f"buyReq:{code}:5")
        else:
            counts["same"] += 1


def apply_values(run: dict[str, Any], values: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """(changed copy of the run document, counts {changed, same, added, kept, missing}); `run` is not changed."""
    out = copy.deepcopy(run)
    counts = _counts()
    _apply_triggers(out, values, counts)
    _apply_shock(out, values, counts)
    _apply_buy_cells(out, values, counts)
    return out, counts


def load_values(path: Path, expected_sha256: str) -> dict[str, Any]:
    """Read the values file once: the sha256 and the JSON come from the same bytes."""
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != str(expected_sha256).strip().lower():
        raise ApplyRefused("VALUES_SHA256_MISMATCH")
    try:
        values = json.loads(raw.decode("utf-8"))
    except ValueError as exc:
        raise ApplyRefused("VALUES_NOT_JSON") from exc
    if not isinstance(values, dict) or values.get("status") != "OK" or values.get("schema") != SCHEMA:
        raise ApplyRefused("VALUES_NOT_OK")
    lines = values.get("state_lines")
    if not isinstance(lines, str) or hashlib.sha256(lines.encode("utf-8")).hexdigest() != values.get("state_lines_sha256"):
        raise ApplyRefused("STATE_LINES_SHA256_MISMATCH")
    return values


def run_apply(args: argparse.Namespace, *, out: Any = None, err: Any = None) -> int:
    out = out or sys.stdout
    err = err or sys.stderr
    try:
        if Path(args.out).resolve() == Path(args.run_doc).resolve():
            raise ApplyRefused("OUT_IS_INPUT")
        values = load_values(Path(args.values), args.sha256)
        try:
            run = json.loads(Path(args.run_doc).read_bytes().decode("utf-8-sig"))
        except (OSError, ValueError) as exc:
            raise ApplyRefused("RUN_DOCUMENT_UNREADABLE") from exc
        if not isinstance(run, dict):
            raise ApplyRefused("RUN_DOCUMENT_NOT_OBJECT")
        changed, counts = apply_values(run, values)
    except (ApplyRefused, OSError, KeyError, TypeError) as exc:
        err.write(f"APPLY_REFUSED {type(exc).__name__}:{exc}\n")
        return EXIT_APPLY_REFUSED
    Path(args.out).write_text(json.dumps(changed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    line = (f"APPLIED changed {counts['changed']} same {counts['same']} added {counts['added']} "
            f"kept {len(counts['kept'])} missing {len(counts['missing'])}")
    if counts["missing"]:
        line += " " + json.dumps(counts["missing"])
    out.write(line + "\n")
    return 0


# ---------------------------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------------------------

def parser() -> argparse.ArgumentParser:
    main_parser = argparse.ArgumentParser(description="Core values for the integrated check (read only)")
    commands = main_parser.add_subparsers(dest="command", required=True)
    values = commands.add_parser("values", help="print the core values (JSON) to standard output")
    values.add_argument("--as-of", help="YYYY-MM-DD: read as of that day 06:40 KST")
    values.add_argument("--repo", default=str(REPO_ROOT))
    values.add_argument("--compact", action="store_true")
    values.add_argument("--series-json", type=Path, default=None)
    apply = commands.add_parser("apply", help="write a run document copy with the core values")
    apply.add_argument("--run-doc", required=True)
    apply.add_argument("--values", required=True)
    apply.add_argument("--sha256", required=True)
    apply.add_argument("--out", required=True)
    return main_parser


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command == "values":
        if str(SCRIPTS) not in sys.path:
            sys.path.insert(0, str(SCRIPTS))
        return run_values(args)
    return run_apply(args)


if __name__ == "__main__":
    raise SystemExit(main())
