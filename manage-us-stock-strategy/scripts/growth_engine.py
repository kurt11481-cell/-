#!/usr/bin/env python3
"""Index engine (growth engine): the pure state calculation. Rules: docs/claude/engine-3x-proposal-2026-12-22.md
section 2; ported from the reviewed prototype docs/claude/engine-3x/growth_engine.py (edition 6).

Pure functions only: no file, clock, network or broker access, and no quantity or amount in any result.
Nothing is stored. The state is counted again from the start record and the facts of every session (days). What was
already announced (month-end verdicts, a stop, the goal, an open exit) is read from the earlier results' cells (records),
so a close or a total that goes missing later does not undo it. With complete data the answer is the same with or without
records. A verdict that can be measured again wins over the recorded one; a stop and the goal stay until the owner
releases them, whatever that day's total becomes later.

Call order: (1) month_verdicts  month-end trend verdicts
            (2) replay          has the engine bought, stop line, goal (past sessions)
            (3) standing        where it stands: what is known without the recovery gate and the buy pauses (the
                                exposure review uses it and keeps it as JSON)
            (4) todo            today's to-do line, after the exposure review and the gate (the auto-core)
            (5) carry           moves the previous result on a day whose calculation did not finish
                hold_over       moves it on a day without a new session (the day after a holiday)
                records_of      the records from the earlier results' cells
evaluate = (3) + (4).

Every changeable value (instruments, exposure ceiling, average length, exit order, deadline, stop line) comes from the
policy section growth_engine through clean_rules; no instrument name and no such number is written in this file.
The start record keeps a dated copy of the policy values (start["rules"]) and the calculation uses that copy, not the
policy. A policy that differs from the copy is RULES_CHANGED: the state is unknown, nothing new is bought and what must
be sold is still announced with the old values. When the owner confirms the new values (RULES_OK) one more copy is
added; a past stop stays as it was decided with the line in force on its own day.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from statistics import stdev
from typing import Any


SCHEMA = "growth-engine/v1"
STATES = ("OFF", "WAIT", "BOOST", "BASE", "SWITCHING", "HALTED", "GOAL", "UNKNOWN")
EXIT_WORDS = {"MOC": "\uc885\uac00\uc5d0 \ubb34\uc870\uac74", "LOC3_THEN_MOC": "\uc885\uac00 \uc9c0\uc815\uac00(3\ubc30 \ud3ed), \uc548 \ub418\uba74 \ub2e4\uc74c \ub0a0 \ubb34\uc870\uac74",
              "LOC1": "\uc885\uac00 \uc9c0\uc815\uac00"}
CONFIRMS = {"REARM_NEW_BASE", "THESIS_OK", "UNKNOWN_OK", "GOAL_OK"}
WORDS = {
    "BOOST_WITHOUT_START": "\uc2dc\uc791 \uae30\ub85d \uc5c6\uc774 3\ubc30\ub97c \ub4e4\uace0 \uc788\uc74c",
    "BOOST_UNPLANNED": "\ud560 \uc77c\uc5d0 \uc5c6\ub358 3\ubc30\ub97c \ub4e4\uace0 \uc788\uc74c",
    "LEDGER_MISSING": "\ubcf4\uc720 \uc218\ub7c9\uc744 \ubabb \uc77d\uc74c",
    "HISTORY_SHORT": "\uc885\uac00 \uae30\uac04\uc774 \ubaa8\uc790\ub78c",
    "CLOSE_MISSING": "\uc885\uac00\uac00 \ube60\uc9d0",
    "NO_MONTH_END": "\uc6d4\ub9d0 \uc790\ub8cc \uc5c6\uc74c",
    "RULES_CHANGED": "\uc124\uc815\uac12\uc774 \uc2dc\uc791 \uae30\ub85d\uacfc \ub2e4\ub984, \uc0ac\uc7a5 \ud655\uc778 \ud544\uc694",
    "SPLIT_SUSPECTED": "\ubd84\ud560 \uc758\uc2ec, \ud314\uae30 \uc804\uc5d0 \ubcf4\uc720 \uc218\ub7c9\ubd80\ud130 \ud655\uc778",
}
NO_RECORDS: dict[str, Any] = {  # without any earlier result
    "verdicts": {}, "halted": (), "goal": (), "near": (), "base": (), "ratios": {}, "exit_open": False}
SIGMA_CLOSES = 61  # 60 daily returns, the same window as the order tickets' sigma60


def say(code: str) -> str:
    """Korean words for a reason code. No code goes into the alert line: the alert reader drops a line that merely
    contains the letters of a ticker with a ticket waiting for confirmation."""
    return "\uc2dc\uc791 \uae30\ub85d\uc774 \uc774\uc0c1\ud568" if code.startswith("START_") else WORDS.get(code.split(":")[0], "\uc790\ub8cc \uc774\uc0c1")


def clean_rules(raw: Any) -> dict[str, Any]:
    """Policy section (JSON) -> values for the calculation. A missing or odd value is a ValueError, never a default."""
    out: dict[str, Any] = {}
    try:
        for key in ("boost", "base", "exit_order", "sma_sessions", "freed_days", "due_limit"):
            out[key] = raw[key]
        for key in ("ceiling_total", "near_average", "cash_left"):
            out[key] = Decimal(str(raw[key]))
        out["stop"] = None if raw["stop"] is None else Decimal(str(raw["stop"]))
    except (KeyError, TypeError, InvalidOperation) as exc:
        raise ValueError("GROWTH_ENGINE_RULES:%s" % exc) from exc
    good = (
        all(isinstance(out[key], str) and out[key] for key in ("boost", "base", "exit_order"))
        and out["boost"] != out["base"] and out["exit_order"] in EXIT_WORDS
        and all(type(out[key]) is int and out[key] > 0 for key in ("sma_sessions", "freed_days", "due_limit"))
        and all(out[key].is_finite() for key in ("ceiling_total", "near_average", "cash_left"))
        and out["ceiling_total"] > 0 and 0 <= out["near_average"] < 1 and 0 <= out["cash_left"] < 1
        and (out["stop"] is None or out["stop"].is_finite() and 0 < out["stop"] < 1))
    if not good:
        raise ValueError("GROWTH_ENGINE_RULES")
    return out


def plain(rules: dict[str, Any]) -> dict[str, Any]:
    """The JSON shape of clean_rules' values."""
    return {key: str(value) if isinstance(value, Decimal) else value for key, value in rules.items()}


def rules_in_force(start: Any, policy: Any, session: str) -> tuple[dict[str, Any], list[str]]:
    """(values used today, problems): the start record's copy when there is one. The instruments cannot change inside
    one start record (only with a new record after everything is sold)."""
    policy = clean_rules(policy)
    if start is None or start_problems(start):
        return policy, []
    first = clean_rules(start["rules"][0]["values"])
    now = first
    for entry in start["rules"]:
        values = clean_rules(entry["values"])
        if entry["date"] <= session and (values["boost"], values["base"]) == (first["boost"], first["base"]):
            now = values
    return now, [] if now == policy else ["RULES_CHANGED"]


def limit_pct(closes: list[Any], times: float) -> float | None:
    """How many percent from the previous close (a ratio only): the sample deviation of 60 daily returns x times.
    None without 61 closes. Rounded down to 0.1, the narrow side, like the order tickets."""
    values = [float(item) for item in closes[-SIGMA_CLOSES:]]
    if len(values) < SIGMA_CLOSES or min(values) <= 0:
        return None
    return sigma_pct(stdev(after / before - 1 for before, after in zip(values, values[1:])), times)


def sigma_pct(sigma: float, times: float) -> float:
    return int(1000 * times * sigma + 1e-9) / 10


def month_verdicts(closes: dict[str, Decimal], sessions: list[str], month_ends: list[str], through: str,
                   rules: dict[str, Any]) -> list[tuple[str, str | None, str | None, bool]]:
    """[(month end, 'UP'|'DOWN'|None, reason, close near the average)]. A close above the average is UP, an equal one
    DOWN; one missing close in the window means no verdict."""
    size = rules["sma_sessions"]
    at = {session: index for index, session in enumerate(sessions)}
    out: list[tuple[str, str | None, str | None, bool]] = []
    for end in month_ends:
        if end > through:
            break
        index = at.get(end)
        if index is None or index + 1 < size:
            out.append((end, None, "HISTORY_SHORT", False))
            continue
        window = [closes.get(session) for session in sessions[index + 1 - size:index + 1]]
        if any(value is None or value <= 0 for value in window):
            out.append((end, None, "CLOSE_MISSING", False))
            continue
        last, total = window[-1] * size, sum(window)
        out.append((end, "UP" if last > total else "DOWN", None, abs(last - total) <= total * rules["near_average"]))
    return out


def seen(verdict: Any, records: dict[str, Any]) -> str | None:
    """The verdict of a month end: the one measured now, else the one an earlier result recorded, else None."""
    return verdict[1] or records["verdicts"].get(verdict[0])


def replay(start: dict[str, Any], days: list[dict[str, Any]], verdicts: list[Any],
           rules: dict[str, Any], records: dict[str, Any] = NO_RECORDS) -> dict[str, Any]:
    """Session by session from the start date. verdicts: every month-end verdict from the last one measured before the
    start date on. days: every session from the start date (or the session before it) without a gap - session,
    qty {symbol: split-adjusted quantity} (None = unreadable), equity (confirmed total or None), deposit, tax_due (or
    None), allowed (did the latest normal result of the 3 sessions before that session point at the boost product;
    False when there is none or it cannot be read). records: records_of the earlier results."""
    boost, base_etf = rules["boost"], rules["base"]
    s: dict[str, Any] = {
        "ever": False, "direction": None, "unplanned": None, "halted": None, "goal": None, "goal_near": None,
        "ratio": None, "ratio_on": None, "base_on": None, "stop_unmeasured": False, "stopped_done": False,
        "freed": False, "mixed": False, "problems": []}

    def dates(kind: str) -> list[str]:  # a confirmation written on a holiday counts from the next session
        return sorted(item["date"] for item in start.get("confirms", []) if item["kind"] == kind)

    goal_ok, rearm, unknown_ok = dates("GOAL_OK"), dates("REARM_NEW_BASE"), dates("UNKNOWN_OK")
    # The stop line is measured with the value of its own day: a later change does not undo a past stop.
    stops = [(entry["date"], clean_rules(entry["values"])["stop"]) for entry in start["rules"]]
    known, vi, base, q, b, cut, missing, read = None, 0, None, 0, 0, None, None, False
    # Without the first part of the ledger neither a purchase nor a stop is known.
    gap = start["date"] if days and days[0]["session"] > start["date"] else None
    blind = False  # the total of the day the base value was taken on went missing: the base value is not known

    def remember(day: str, total: Any) -> None:  # a stop and the goal stay although that day cannot be measured again
        if day < start["date"]:
            return
        for key in ("halted", "goal"):
            if day in records[key] and not s[key]:
                s[key] = day
        if day in records["near"] and total is None:
            s["goal_near"] = day

    for n, d in enumerate(days):
        while vi < len(verdicts) and verdicts[vi][0] <= d["session"]:
            known, vi = seen(verdicts[vi], records) or known, vi + 1
        if d["qty"] is None:
            remember(d["session"], None)
            missing = d["session"]  # counted together on the next session that has quantities
            if not read:
                gap = gap or d["session"]
            continue
        missing, read, was, was_b, was_alien = None, True, q, b, bool(s["unplanned"])
        q, b = d["qty"].get(boost, 0), d["qty"].get(base_etf, 0)
        if d["session"] < start["date"]:
            continue
        standing_boost = s["direction"] == boost
        # Was the purchase on the to-do line?
        if not q:
            s["direction"], s["unplanned"] = None, None
        elif not standing_boost and not s["unplanned"]:
            if d.get("allowed") and (q > was or not b):
                s["ever"], s["direction"] = True, boost
            elif q > was or not s["ever"]:
                s["unplanned"] = d["session"]
        if s["unplanned"] and any(s["unplanned"] <= day <= d["session"] for day in unknown_ok):
            # The owner takes it as the engine's. An existing base value and a stop stay.
            s["ever"], s["direction"], s["unplanned"] = True, boost, None
        if gap and any(gap <= day <= d["session"] for day in unknown_ok):
            gap = None
            if q or b:
                s["ever"], s["direction"] = True, boost if q else None
        if s["ever"] and (q < was or b < was_b):
            cut, s["mixed"] = n, was_alien
        if d.get("deposit"):
            # New money (or proceeds of an unplanned purchase) is mixed in: no gate exemption for it.
            s["mixed"] = True
        # Stop line and goal. A deposit is added to the base value and a withdrawal is not taken off (both stop earlier).
        eq, stop = d["equity"], [value for day, value in stops if day <= d["session"]][-1]
        if base is not None and d.get("deposit"):
            base += d["deposit"]
        # The turn to take a new base value: the first one, or the owner's release of a stop.
        anew = s["ever"] and (base is None and not blind or bool(s["halted"]) and any(
            s["halted"] <= day <= d["session"] for day in rearm))
        if anew and eq is None and d["session"] in records["base"]:
            base, s["halted"], blind = None, None, True  # it was taken on this day: no other day replaces it
        if eq is not None and s["ever"]:
            if anew:
                base, s["halted"], s["base_on"], blind = eq, None, d["session"], False
            elif blind and d["session"] in records["ratios"]:  # the recorded ratio of this day gives it back
                base = eq / Decimal(str(records["ratios"][d["session"]]))
                s["base_on"], blind = max(day for day in records["base"] if day <= d["session"]), False
            if not blind:
                s["ratio"], s["ratio_on"] = eq / base, d["session"]
            if not blind and stop is not None and s["ratio"] <= stop and not s["halted"]:
                s["halted"] = d["session"]
            if not s["goal"] and s["goal_near"] and any(s["goal_near"] <= day <= d["session"] for day in goal_ok):
                s["goal"] = d["session"]
            if not s["goal"] and eq >= start["goal"]:
                if d.get("tax_due") is None:
                    s["goal_near"] = d["session"]
                elif eq - d["tax_due"] >= start["goal"]:
                    s["goal"] = d["session"]
        remember(d["session"], eq)
        s["stop_unmeasured"] = bool(s["ever"] and (eq is None or blind) and not s["halted"] and stop is not None)
        if s["halted"] or s["goal"] or known == "DOWN":
            s["direction"] = None  # a left-over share does not make it stand at the boost product again
        if start.get("stopped") and d["session"] >= start["stopped"] and not q and b:
            s["stopped_done"] = True
    s["freed"] = cut is not None and not s["mixed"] and len(days) - 1 - cut < rules["freed_days"]
    s["ratio"] = None if s["ratio"] is None else round(float(s["ratio"]), 4)
    if missing or gap:
        s["problems"].append("LEDGER_MISSING:" + (missing or gap))
    if s["unplanned"]:
        s["problems"].append("BOOST_UNPLANNED:" + s["unplanned"])
    return s


def start_problems(start: Any) -> list[str]:
    if not isinstance(start, dict):
        return ["START_INVALID"]
    problems = []
    if not isinstance(start.get("date"), str):
        problems.append("START_DATE")
    if not isinstance(start.get("goal"), Decimal) or start["goal"] <= 0:
        problems.append("START_GOAL")
    try:
        log = [(entry["date"], clean_rules(entry["values"])) for entry in start["rules"]]
        if not log or not all(isinstance(day, str) for day, _ in log) or log != sorted(log, key=lambda e: e[0]) or (
                not problems and log[0][0] > start["date"]):
            raise ValueError
    except (KeyError, TypeError, ValueError):
        problems.append("START_RULES")
    if any(not isinstance(item, dict) or item.get("kind") not in CONFIRMS or not isinstance(item.get("date"), str)
           for item in start.get("confirms", [])):
        problems.append("START_CONFIRM")
    return problems


def standing(*, start: Any, days: list[dict[str, Any]], verdicts: list[Any], held: list[str], session: str,
             data_problems: Any = (), policy: Any, records: dict[str, Any] | None = None) -> dict[str, Any]:
    """policy: the policy section as it is. verdicts: built with rules_in_force's sma_sessions. held: the names of the
    last confirmed holdings (known even when the total is not). records: records_of the earlier results. No amount is
    returned."""
    rules, changed = rules_in_force(start, policy, session)
    boost = rules["boost"]
    has_boost, problems = boost in held, list(data_problems) + changed
    s, confirms, stopped, paused = None, [], False, False
    records = records or NO_RECORDS
    known = next((found for found in (seen(item, records) for item in reversed(verdicts)) if found), None)  # for the exit
    if start is not None:
        bad = start_problems(start)
        problems += bad
        if not bad:  # an odd start record only counts as present; its values are not used
            s = replay(start, days, verdicts, rules, records)
            problems += s["problems"]
            confirms = [item for item in start.get("confirms", []) if item["date"] <= session]
            stopped, paused = bool(start.get("stopped")), bool(start.get("paused"))
    elif has_boost:
        problems.append("BOOST_WITHOUT_START")
    # A boost product the engine did not ask for: no exemption, only its exit is announced.
    alien = has_boost and (s is None or not s["ever"] or bool(s["unplanned"]))
    ever = bool(s and s["ever"])
    # An exit announced before is not withdrawn while the start record or the ledger cannot be read. A boost product held
    # without a start record is free again once a month end is measured UP and no stop or goal was recorded.
    free = (start is None and bool(verdicts) and verdicts[-1][1] == "UP"
            and not records["halted"] and not records["goal"])
    lost = s is None and not free or bool(s) and any(item.startswith("LEDGER_MISSING") for item in s["problems"])
    off = (bool(s and (s["halted"] or s["goal"])) or stopped or known == "DOWN"
           or lost and has_boost and records["exit_open"])
    riding = has_boost and not alien and s["direction"] == boost and not off
    apart = ever and not alien and not (stopped and s["stopped_done"] and not has_boost)
    return {
        "rules": plain(rules), "paused": paused, "present": start is not None, "replay": s, "problems": problems,
        "stopped": stopped, "ever": ever, "alien": alien, "off": off, "apart": apart, "riding": riding,
        "ceiling_total": float(rules["ceiling_total"]) if riding else None, "qqq_cap_exempt": apart,
        "verdicts": [list(item) for item in verdicts],
        "kept_verdict": seen(verdicts[-1], records) if verdicts and not verdicts[-1][1] else None,
        "thesis_ok_on": max((item["date"] for item in confirms if item["kind"] == "THESIS_OK"), default=None)}


def todo(at: dict[str, Any], today: dict[str, Any], prev: dict[str, Any] | None = None) -> dict[str, Any]:
    """at: standing's result (also after a JSON round trip). today: session, held (names), cash (weight, None when the
    total is not confirmed), gate (True/False/None: rrec1 with the base product as candidate and thesis_ok_on as the card
    acceptance date; None without its closes), pauses (why new buys are paused, without the sale-proceeds wait and the
    exposure band; None = unreadable), limit_pct (optional {symbol: percent from the previous close}, up for a buy and
    down for a sale; only ratios are written). prev: the latest earlier result with this cell, only used to announce
    what changed since (a withdrawn switch-on, a first stop)."""
    rules = clean_rules(at["rules"])
    boost, base = rules["boost"], rules["base"]
    held, cash, gate, s = set(today["held"]), today["cash"], today["gate"], at["replay"]
    has_boost, has_base, others = boost in held, base in held, sorted(held - {boost, base})
    last = at["verdicts"][-1] if at["verdicts"] else (None, None, "NO_MONTH_END", False)
    present, problems, stopped, ever = at["present"], at["problems"], at["stopped"], at["ever"]
    halted, goal = (s["halted"], s["goal"]) if s else (None, None)
    blocked = [why for bad, why in (
        (not present, "\uc2dc\uc791 \uae30\ub85d \uc5c6\uc74c"), (last[1] is None, "\uc6d4\ub9d0 \ud310\uc815 \uc5c6\uc74c"),
        (last[1] == "DOWN", "\uc6d4\ub9d0 \uc885\uac00\uac00 %d\uc77c \ud3c9\uade0 \uc544\ub798" % rules["sma_sessions"]),
        (gate is None, "\ud68c\ubcf5 \uad00\ubb38\uc744 \ubabb \uc7bc"), (gate is False, "\ud68c\ubcf5 \uad00\ubb38 \ub2eb\ud798"),
        (today["pauses"] is None or today["pauses"], "\uc0c8 \ub9e4\uc218 \uba48\ucda4"), (at["paused"], "\uc0ac\uc7a5\uc774 \uc0c8\ub85c \uc0ac\uae30\ub97c \uba48\ucda4"),
        (cash is None, "\ucd1d\uc790\uc0b0 \ubbf8\ud655\uc815"), (problems, "\uc0c1\ud0dc \ubaa8\ub984"), (halted, "\ub044\ub294 \uc120\uc5d0\uc11c \uba48\ucda4"),
        (goal, "\ubaa9\ud45c \ub3c4\ub2ec"), (stopped, "\uc5d4\uc9c4 \uc815\uc9c0")) if bad]
    can, left = not blocked, cash is not None and cash > rules["cash_left"]
    # On a day blocked by something unmeasured the cash is not moved to the base product (it could be free tomorrow:
    # two trades for nothing). With a reason to switch off it is moved as usual.
    unsure = not at["off"] and (bool(problems) or gate is None or last[1] is None or today["pauses"] is None)
    ask, sell, buy, idle = None, [], None, False

    if at["alien"]:  # not the engine's purchase: only the exit is announced, the base product follows today's rules
        state = "UNKNOWN"
        if at["off"]:
            ask, sell = base, [boost]
    elif not ever:
        state = "OFF" if not present or stopped else "UNKNOWN" if problems else "BOOST" if can else "WAIT"
        if can:
            ask, sell, buy = boost, others + ([base] if has_base else []), boost
    elif stopped and not at["apart"]:
        state = "OFF"
    elif at["riding"] or can:
        state, ask = "BOOST" if not problems else "UNKNOWN", boost
        if can:
            sell = others + ([base] if has_base else [])
            buy = boost if sell or left or not has_boost else None
        elif left:  # kept, but no more is bought: money the engine just freed goes to the base product, the rest waits
            buy = base if s["freed"] and not unsure else None
            idle = buy is None
    else:
        ask, sell = base, [boost] if has_boost else []
        if cash is not None:
            buy = base if sell or not unsure and (not has_base or left and s["freed"]) else None
        idle = left and buy is None
        state = ("OFF" if stopped else "HALTED" if halted else "GOAL" if goal else "UNKNOWN" if problems
                 else "BASE" if has_base or has_boost else "SWITCHING")

    due, month_end = bool(sell or buy), any(item[0] == today["session"] for item in at["verdicts"])
    was, said = prev or {}, []
    # The switch-on announced before is withdrawn today.
    pulled = boost in (was.get("buy"), was.get("pending_buy")) and buy != boost and not at["riding"]
    # The exit announced before is withdrawn today.
    dropped = has_boost and was.get("target") == base and boost in was.get("sell_all", ()) and boost not in sell

    def new(name: str) -> bool:
        return due or month_end or was.get("state") != name

    near = bool(last[3]) if len(last) > 3 else False
    # The count goes on over a day without a to-do (total not confirmed) until everything is moved.
    settled = not ask or ask in held and not sell
    due_day = due_count(was, today["session"], ask) if (
        due or was.get("due_day") and was.get("target") == ask and not settled) else 0
    pct = {key: value for key, value in (today.get("limit_pct") or {}).items()
           if value is not None and (key in sell and key != boost or key == buy)}

    def loc(symbol: str, sign: str) -> str:
        return "(\uc885\uac00 \uc9c0\uc815\uac00" + (", \uc804\ub0a0 \uc885\uac00 %s%s%%\uae4c\uc9c0)" % (sign, pct[symbol]) if symbol in pct else ")")

    if due:
        # The names of the other holdings are never written.
        names = (["\ub2e4\ub978 \uc885\ubaa9(\uc885\uac00 \uc9c0\uc815\uac00)"] if set(sell) - {boost, base} else []) + [
            item + ("(%s)" % EXIT_WORDS[rules["exit_order"]] if item == boost else loc(item, "-"))
            for item in sell if item in (boost, base)]
        steps = ["\u00b7".join(names) + " \ubaa8\ub450 \ud314\uae30" if sell else "",
                 buy + " \uc0ac\uae30" + loc(buy, "+") + ("(\uc0c8\ub85c \ub123\uc740 \ub3c8\uc740 \ube7c\uace0)" if buy == base and s["mixed"] else "")
                 if buy else ""]
        said.append("\ud560 \uc77c(\uc8fc\ubb38 \uc544\ub2d8) " + " \ub4a4 ".join(step for step in steps if step))
        if due_day > 1:
            said[-1] += ", %d\uc77c\uc9f8" % due_day + (
                " %d\uac70\ub798\uc77c \uae30\ud55c \uc9c0\ub0a8" % rules["due_limit"] if due_day > rules["due_limit"] else "")
        if ask == base and buy is None and not at["alien"]:
            said.append(base + " \uc0ac\uae30\ub294 \ucd1d\uc790\uc0b0\uc774 \ud655\uc815\ub41c \ub4a4")
    if near and (due or month_end):
        said.append("\uc6d4\ub9d0 \uc885\uac00\uac00 \ud3c9\uade0\uc5d0 \uac00\uae4c\uc6c0, \uc885\uac00 \ud655\uc778 \ud544\uc694")
    if pulled:
        said.append("\ucf1c\uae30 \uac70\ub460, %s\ub97c \uc0ac\uc9c0 \uc54a\uc74c(%s)" % (boost, ", ".join(blocked)))
    if dropped:
        said.append("\uc55e\uc11c \uc54c\ub9b0 %s \ud314\uae30\ub97c \uac70\ub460, \uc624\ub298 \uc790\ub8cc\ub85c\ub294 \ub4e4\uace0 \uac10" % boost)
    if problems:
        said.append("\uc0c1\ud0dc \ubaa8\ub984: " + ", ".join(dict.fromkeys(say(item) for item in problems)))
    if halted and new("HALTED"):
        said.append("\ub044\ub294 \uc120\uc5d0\uc11c \uba48\ucda4(%s), \ub2e4\uc2dc \ucf24\uc9c0\ub294 \uc0ac\uc7a5 \uacb0\uc815" % halted)
    if goal and new("GOAL"):
        said.append("\ubaa9\ud45c \ub3c4\ub2ec(%s), \ubc30\uc218\ub97c \ub044\uace0 \ub2e4\uc74c \uc804\ub7b5 \uacb0\uc815" % goal)
    elif s and s["goal_near"] and not goal:
        said.append("\ubaa9\ud45c \uadfc\ucc98, \uc138\uae08 \ud655\uc778 \ud544\uc694")
    if at["riding"] and s["stop_unmeasured"]:
        said.append("\ucd1d\uc790\uc0b0 \ubbf8\ud655\uc815\uc774\ub77c \ub044\ub294 \uc120\uc744 \ubabb \uc7bc")
    if idle and (at["riding"] or month_end or not has_base or not was.get("idle_cash")):
        said.append("\ub0a8\uc740 \ud604\uae08\uc740 \uae30\ub2e4\ub9bc")
    if present and last[1] is None and state != "OFF":
        said.append("\uc6d4\ub9d0 \uc885\uac00\ub97c \ub2e4\uc2dc \ubabb \uc7ac\uc11c(%s) \uc55e\uc11c \ub098\uc628 \ud310\uc815(%s)\uc744 \uadf8\ub300\ub85c \uc500"
                    % (say(last[2]), "\uc704" if at["kept_verdict"] == "UP" else "\uc544\ub798")
                    if at["kept_verdict"] else "\uc6d4\ub9d0 \ud310\uc815 \uc5c6\uc74c(%s)" % say(last[2]))
    if state == "WAIT" and month_end:
        said.append("\ub300\uae30: " + ", ".join(blocked))
    # The next days' records. With a suspected split of the boost product or an invalid split record the quantity may be
    # wrong, and with it the total: nothing of that day is made permanent.
    firm = s is not None and not any(
        item.startswith("SPLIT_SUSPECTED:%s:" % boost) or item == "CORPORATE_ACTIONS_INVALID" for item in problems)
    kept = {name: s[key] if firm else None for name, key in (
        ("halted_on", "halted"), ("goal_on", "goal"), ("goal_near_on", "goal_near"), ("base_on", "base_on"),
        ("ratio_on", "ratio_on"))}
    return {
        "schema": SCHEMA, "session": today["session"], "fresh": True, "state": state, "target": ask, "sell_all": sell,
        "buy": buy, "switch_due": due, "blocked": blocked,
        "last_month_end": {"session": last[0], "verdict": last[1], "reason": last[2]},
        "stop_ratio": s["ratio"] if s else None, "problems": problems, "idle_cash": idle, "due_day": due_day,
        "near_average": near, "ceiling_total": at["ceiling_total"], "measured_apart": at["apart"],
        "gate_exempt_buy": base if buy == base else None, "suppress_new_buys": at["apart"] or state == "BOOST",
        "qqq_cap_exempt": at["qqq_cap_exempt"], "line": "\uc9c0\uc218 \uc5d4\uc9c4: " + " / ".join(said) if said else None,
        "limit_pct": pct, "holding_boost": has_boost, "pending_buy": None, **kept,
        "names": {"boost": boost, "base": base, "exit": EXIT_WORDS[rules["exit_order"]],
                  "due_limit": rules["due_limit"], "sma_sessions": rules["sma_sessions"]},
        "order_authority": False, "quantity_authority": "none", "execution_quantity": None}


def due_count(prev: dict[str, Any], session: str | None, target: str | None) -> int:
    """How many sessions the same to-do has been open. Only a new session raises it; a failed day does not break it."""
    if not prev.get("due_day") or prev.get("target") != target:
        return 1
    return prev["due_day"] + (prev.get("session") != session)


def carry(prev: dict[str, Any] | None, session: str | None) -> dict[str, Any] | None:
    """Moves a result on a day that ended failed, on hold or switched off. prev: the cell this run already made, else
    the latest earlier one. Only the exit (selling the boost product) stays; every buy and exemption is dropped. It must
    work when the policy cannot be read, so names and words come from prev only. While the boost product is held and no
    verdict was made today, the line says so (a new exit signal has to be looked up by hand)."""
    if not prev:
        return None
    names, said = prev["names"], []
    sell = [names["boost"]] if prev["target"] == names["base"] and names["boost"] in prev["sell_all"] else []
    day = due_count(prev, session, prev["target"]) if prev["due_day"] else 0
    if sell:
        late = "" if day <= 1 else ", %d\uc77c\uc9f8" % day + (
            " %d\uac70\ub798\uc77c \uae30\ud55c \uc9c0\ub0a8" % names["due_limit"] if day > names["due_limit"] else "")
        said.append("\ud560 \uc77c(\uc8fc\ubb38 \uc544\ub2d8) %s(%s) \ubaa8\ub450 \ud314\uae30%s / \uc624\ub298 \uacc4\uc0b0\uc774 \ub05d\ub098\uc9c0 \uc54a\uc74c" % (names["boost"], names["exit"], late)
                    + (", %s\ub294 \uc544\uc9c1 \uc0ac\uc9c0 \uc54a\uc74c" % names["base"] if prev["buy"] else ""))
    else:
        if prev["holding_boost"]:
            said.append("\uc624\ub298 \uacc4\uc0b0\uc774 \ub05d\ub098\uc9c0 \uc54a\uc544 %s\ub97c \ub04c\uc9c0 \ud310\uc815\uc744 \ubabb \ud568, \uc6d4\ub9d0\uc774\uba74 \uc885\uac00\uc640 %d\uc77c \ud3c9\uade0\uc744 \uc9c1\uc811 \ud655\uc778"
                        % (names["boost"], names["sma_sessions"]))
        if prev["buy"]:
            said.append("\uc624\ub298 \uacc4\uc0b0\uc774 \ub05d\ub098\uc9c0 \uc54a\uc544 %s \uc0ac\uae30\ub97c \ubbf8\ub8f8" % prev["buy"])
    return dict(prev, session=session, fresh=False, sell_all=sell, buy=None, switch_due=bool(sell), due_day=day,
                gate_exempt_buy=None, ceiling_total=None, qqq_cap_exempt=False, measured_apart=False, limit_pct={},
                pending_buy=prev["buy"] or prev["pending_buy"],
                line="\uc9c0\uc218 \uc5d4\uc9c4: " + " / ".join(said) if said else None)


def hold_over(prev: dict[str, Any] | None, start: Any) -> dict[str, Any] | None:
    """Moves a result as it is on a day without a new session (the day after a holiday). Only a switch-on is withdrawn
    when the owner paused or stopped the engine since, or when the start record cannot be read."""
    if not prev or prev["buy"] != prev["names"]["boost"]:
        return prev
    if isinstance(start, dict) and not start_problems(start) and not start.get("paused") and not start.get("stopped"):
        return prev
    boost = prev["names"]["boost"]
    return dict(prev, target=boost if prev["holding_boost"] else None, sell_all=[], buy=None, switch_due=False, due_day=0,
                limit_pct={}, pending_buy=None,
                line="\uc9c0\uc218 \uc5d4\uc9c4: \ucf1c\uae30 \uac70\ub460, %s\ub97c \uc0ac\uc9c0 \uc54a\uc74c(\uc2dc\uc791 \uae30\ub85d\uc774 \uba48\ucda4\uc774\uac70\ub098 \uc774\uc0c1\ud568)" % boost)


def records_of(cells: list[dict[str, Any]], rules: dict[str, Any], since: str = "") -> dict[str, Any]:
    """What the earlier results recorded. cells: their growth_engine cells in the order of their run days, of sessions up
    to the one judged today, the cells carried over a failed day too. since: the start date; a stop, goal, base value or
    ratio of an earlier session belongs to an ended start record."""
    out: dict[str, Any] = {"verdicts": {}, "halted": set(), "goal": set(), "near": set(), "base": set(), "ratios": {},
                           "exit_open": False}
    for cell in cells:
        names, month = cell["names"], cell["last_month_end"]
        if (names["base"], names["sma_sessions"]) == (rules["base"], rules["sma_sessions"]) and (
                month["session"] and month["verdict"]):
            out["verdicts"][month["session"]] = month["verdict"]
        if names["boost"] != rules["boost"]:
            continue
        for key, name in (("halted", "halted_on"), ("goal", "goal_on"), ("near", "goal_near_on"), ("base", "base_on")):
            if cell.get(name) and cell[name] >= since:
                out[key].add(cell[name])
        if cell.get("ratio_on") and cell["ratio_on"] >= since and cell["stop_ratio"]:
            out["ratios"][cell["ratio_on"]] = cell["stop_ratio"]
        out["exit_open"] = cell["target"] == names["base"] and names["boost"] in cell["sell_all"]
    return out


def evaluate(*, start: Any, days: list[dict[str, Any]], verdicts: list[Any], today: dict[str, Any],
             prev: dict[str, Any] | None = None, policy: Any, records: dict[str, Any] | None = None) -> dict[str, Any]:
    return todo(standing(start=start, days=days, verdicts=verdicts, held=today["held"], session=today["session"],
                         data_problems=today.get("data_problems") or (), policy=policy, records=records), today, prev)
