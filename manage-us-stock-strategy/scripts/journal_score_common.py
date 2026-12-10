"""Shared helpers and constants of the decision journal scorer, moved from score_decision_journal.py."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from portfolio_exposure import SPLIT_GUARD_HIGH, SPLIT_GUARD_LOW

SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parent
PROTECTED_OUTPUT_PARENTS = ("stock-strategy-system", "workspace/policies", "workspace/state")
REPORT_FILE = "journal-scores.json"
BENCHMARK_SYMBOL = "SPY"
MIN_SCORED_FOR_CONCLUSION = 30
PRICE_SOURCE = "KIWOOM_30M_APPROX_CLOSE"
PLACES = Decimal("0.000001")
DECISION_FILE = "decision.json"
DAY_FOLDER = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
COUNTERFACTUAL_GRADE = "D"
COUNTERFACTUAL_LABEL = "COUNTERFACTUAL_D"


def _decimal(value: Any) -> Decimal | None:
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    try:
        number = Decimal(str(value))
    except InvalidOperation:
        return None
    return number if number.is_finite() and number > 0 else None


def _text(number: Decimal) -> str:
    return format(number.quantize(PLACES, rounding=ROUND_HALF_EVEN), "f")


def _moment(value: Any) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def _split_suspect(closes: dict[str, str], window: list[str]) -> bool:
    """True when two consecutive sessions of the window jump like an unadjusted split."""
    previous: Decimal | None = None
    for session in window:
        current = _decimal(closes.get(session))
        if current is None:
            previous = None
            continue
        if previous is not None:
            ratio = current / previous
            if ratio <= Decimal(str(SPLIT_GUARD_LOW)) or ratio >= Decimal(str(SPLIT_GUARD_HIGH)):
                return True
        previous = current
    return False


def _not_scorable(horizon: int, reason: str, **extra: Any) -> dict[str, Any]:
    return {"horizon_sessions": horizon, "status": "NOT_SCORABLE", "reason": reason, **extra}


def _score_horizon(*, horizon: int, symbol: str, direction: str, start_session: str, sessions: list[str],
                   calendar_rows: dict[str, Any], completed: list[str], closes: dict[str, dict[str, str]],
                   unverified: dict[str, dict[str, list[str]]], benchmark: dict[str, Any],
                   evaluation_as_of: datetime) -> dict[str, Any]:
    index = sessions.index(start_session)
    if index + horizon >= len(sessions):
        return _not_scorable(horizon, "CALENDAR_DOES_NOT_COVER_HORIZON")
    target = sessions[index + horizon]
    target_closed = _moment(calendar_rows[target].get("core_close_at"))
    if target_closed is None:
        return _not_scorable(horizon, "CALENDAR_CLOSE_TIME_INVALID", target_session=target)
    if target_closed > evaluation_as_of:
        elapsed = sum(1 for session in completed if session > start_session)
        return {"horizon_sessions": horizon, "status": "PENDING", "target_session": target,
                "remaining_sessions": max(horizon - elapsed, 1)}
    per_symbol = closes.get(symbol)
    if per_symbol is None:
        return _not_scorable(horizon, f"CLOSE_HISTORY_MISSING:{symbol}", target_session=target)
    start_close, target_close = _decimal(per_symbol.get(start_session)), _decimal(per_symbol.get(target))
    if start_close is None:
        return _not_scorable(horizon, "START_CLOSE_MISSING", target_session=target)
    if target_close is None:
        return _not_scorable(horizon, "TARGET_CLOSE_MISSING", target_session=target)
    window = sessions[index:index + horizon + 1]
    if _split_suspect(per_symbol, window):
        return _not_scorable(horizon, "POSSIBLE_UNADJUSTED_SPLIT", target_session=target)
    reasons = sorted({reason for session in (start_session, target)
                      for reason in (unverified.get(symbol) or {}).get(session, [])})
    stock_return = target_close / start_close - 1
    sign = 1 if direction == "LONG" else -1
    result: dict[str, Any] = {
        "horizon_sessions": horizon, "status": "SCORED", "target_session": target,
        "observed_at": target_closed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "price_source": PRICE_SOURCE, "price_grade": "REFERENCE_ONLY" if reasons else "GRADE_B",
        "unverified_reasons": reasons, "stock_return": _text(stock_return),
        "vs_cash": _text(sign * stock_return),
    }
    spy_start, spy_target = _decimal(benchmark["closes"].get(start_session)), _decimal(benchmark["closes"].get(target))
    if benchmark["status"] != "OK":
        result["vs_benchmark"] = {"symbol": BENCHMARK_SYMBOL, "status": "BENCHMARK_UNAVAILABLE",
                                  "reason": f"REFERENCE_CLOSES_{benchmark['status']}"}
    elif spy_start is None or spy_target is None:
        result["vs_benchmark"] = {"symbol": BENCHMARK_SYMBOL, "status": "BENCHMARK_UNAVAILABLE",
                                  "reason": "BENCHMARK_CLOSE_MISSING"}
    elif _split_suspect(benchmark["closes"], window):
        result["vs_benchmark"] = {"symbol": BENCHMARK_SYMBOL, "status": "BENCHMARK_UNAVAILABLE",
                                  "reason": "POSSIBLE_UNADJUSTED_SPLIT"}
    else:
        benchmark_return = spy_target / spy_start - 1
        result["vs_benchmark"] = {"symbol": BENCHMARK_SYMBOL, "status": "OK", "label": "REFERENCE_ONLY",
                                  "benchmark_return": _text(benchmark_return),
                                  "value": _text(sign * (stock_return - benchmark_return))}
    return result


def _completed_sessions(calendar: dict[str, Any], evaluation_as_of: datetime) -> list[str]:
    """Sessions whose core close is at or before the evaluation time (the only closes that may be used)."""
    done = []
    for session in sorted(calendar["sessions"]):
        closed = _moment(calendar["sessions"][session].get("core_close_at"))
        if closed is not None and closed <= evaluation_as_of:
            done.append(session)
    return done
