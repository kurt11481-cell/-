#!/usr/bin/env python3
"""AVWAP swing-entry filter replay (avwap-swing-1209). One run after the pre-registration is fixed.

Question: after an earnings release (8-K item 2.02), is the 20-session beta-adjusted excess return vs QQQ of a
swing-style entry better when the entry close is at or above the AVWAP anchored at the previous release's reaction
session, within the same earnings-reaction sign?

Read-only. Offline: reads saved Kiwoom daily files and saved SEC submissions JSON. No order, no Kiwoom call, no
network. Pre-registration: docs/claude/avwap-swing-preregistration-2026-12-09.md (sections 3-6). Changing any
constant below after the fix = a new test (section 8).

Usage:
  python -I avwap_swing_replay.py --self-test
  python -I avwap_swing_replay.py --manifest inputs/manifest.json --out avwap-swing-results.json
manifest = {"qqq": "<path>", "symbols": {"AMAT": {"prices": "<kiwoom json>", "sec": ["<submissions json>", ...]}}}
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

# ---- Pre-registration constants (section 3). ----
POPULATION = ("AMAT", "BE", "CRWD", "DDOG", "DELL", "KLAC", "LITE", "LRCX", "MU", "NOW", "PLTR", "PWR", "SNOW")
ROOT_OF = {"AMAT": "semi_equipment", "LRCX": "semi_equipment", "KLAC": "semi_equipment",
           "NOW": "software", "SNOW": "software", "DDOG": "software", "PLTR": "software", "CRWD": "software",
           "MU": "ai_dc_power", "DELL": "ai_dc_power", "PWR": "ai_dc_power", "LITE": "ai_dc_power",
           "BE": "ai_dc_power"}
CIK_OF = {"AMAT": 6951, "BE": 1664703, "CRWD": 1535527, "DDOG": 1561550, "DELL": 1571996, "KLAC": 319201,
          "LITE": 1633978, "LRCX": 707549, "MU": 723125, "NOW": 1373715, "PLTR": 1321655, "PWR": 1050915,
          "SNOW": 1640147}
ENTRY_FROM = dt.date(2016, 8, 5)       # entry session on or after (after exit-test-1117 judged window)
ENTRY_TO = dt.date(2025, 12, 31)       # entry session on or before
SYMBOL_DATA_FROM = {"DELL": dt.date(2018, 12, 28)}  # DELL Class C listing; earlier DELL-ticker bars are not used
MIN_HISTORY_SESSIONS = 120             # entry must be at least this many sessions after the first usable bar
MIN_RELEASE_GAP_DAYS = 45              # a 2.02 filed < 45 calendar days after the previous kept one is dropped
MAX_ANCHOR_GAP_DAYS = 120              # previous kept release more than 120 days earlier -> ANCHOR_GAP (data loss)
SEC_OLD_PAGES_FROM = "2015-06-01"      # every older SEC page whose filingTo is on/after this must be in the manifest
BARS_MUST_REACH = dt.date(2026, 2, 13) # last bar must be on/after this (ENTRY_TO + 20 sessions + margin)
QQQ_MUST_START = dt.date(2016, 1, 4)   # QQQ bars must start on/before this
HOLD_SESSIONS = 20
BETA_LOOKBACK = 120
BETA_MIN_OBS = 60
PASS_T = 2.3
MIN_CELL = 30                          # events in each of the four (above/below x reaction up/down) cells
MIN_CLUSTERS = 60
MAX_DATA_LOSS = 0.10
HALVES = ((dt.date(2016, 8, 5), dt.date(2020, 12, 31)), (dt.date(2021, 1, 1), dt.date(2025, 12, 31)))
MIN_ROOTS_SAME_SIGN = 2
SPLIT_RATIOS = (2, 3, 4, 5, 10, 1.5, 1 / 2, 1 / 3, 1 / 4, 1 / 5, 1 / 10, 2 / 3)
SPLIT_TOL = 0.02
ET = ZoneInfo("America/New_York")
UTC = dt.timezone.utc


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _num(x) -> float | None:
    if x is None:
        return None
    s = str(x).strip().replace(",", "")
    if s in ("", "-", "+"):
        return None
    try:
        return abs(float(s))
    except ValueError:
        return None


def load_bars(path: Path) -> dict[dt.date, dict]:
    """Kiwoom usa06012 daily rows -> {date: {o,h,l,c,v,upd}}. Rows with zero volume or a missing price are dropped."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and isinstance(raw.get("result"), dict):
        raw = raw["result"]
    rows = raw.get("result_list", []) if isinstance(raw, dict) else raw
    out = {}
    for r in rows:
        d = str(r.get("dt", ""))
        if len(d) != 8 or not d.isdigit():
            continue
        day = dt.date(int(d[:4]), int(d[4:6]), int(d[6:]))
        o, h, l, c = (_num(r.get(k)) for k in ("open_pric", "high_pric", "low_pric", "cur_prc"))
        v = _num(r.get("acc_trde_qty"))
        if None in (o, h, l, c, v) or v <= 0 or c <= 0:
            continue
        upd = _num(r.get("upd_rt"))
        out[day] = {"o": o, "h": h, "l": l, "c": c, "v": v, "upd": bool(upd)}
    return out


class Stop(Exception):
    """Input contract failure (section 3-14): not a verdict."""


def load_releases(paths: list[Path]) -> tuple[list[dt.datetime], list[str]]:
    """8-K (not 8-K/A) with item 2.02 -> acceptance times (UTC), thinned by MIN_RELEASE_GAP_DAYS.
    Returns (kept, dropped) so the dropped filings are reported (section 9-5)."""
    times = set()
    for p in paths:
        raw = json.loads(p.read_text(encoding="utf-8"))
        rec = raw.get("filings", {}).get("recent", raw)
        for form, items, acc in zip(rec.get("form", []), rec.get("items", []), rec.get("acceptanceDateTime", [])):
            if form != "8-K" or "2.02" not in str(items).split(","):
                continue
            t = dt.datetime.fromisoformat(str(acc).replace("Z", "+00:00"))
            if t.tzinfo is None:
                t = t.replace(tzinfo=UTC)
            times.add(t.astimezone(UTC))
    kept: list[dt.datetime] = []
    dropped: list[str] = []
    for t in sorted(times):
        if kept and (t - kept[-1]).days < MIN_RELEASE_GAP_DAYS:
            dropped.append(t.isoformat())
            continue
        kept.append(t)
    return kept, dropped


def check_bars(name: str, bars: dict, need_from: dt.date | None = None) -> dict:
    """Input checks that need dates only (no returns are computed)."""
    if not bars:
        raise Stop(f"{name}: no usable daily rows")
    days = sorted(bars)
    weekend = [d.isoformat() for d in days if d.weekday() >= 5]
    july4 = [d.isoformat() for d in days if (d.month, d.day) == (7, 4)]
    if weekend or july4:
        raise Stop(f"{name}: non-US-session dates (weekend {weekend[:3]}, July 4 {july4[:3]})")
    if days[-1] < BARS_MUST_REACH:
        raise Stop(f"{name}: last bar {days[-1]} before {BARS_MUST_REACH}")
    if need_from is not None and days[0] > need_from:
        raise Stop(f"{name}: first bar {days[0]} after {need_from}")
    return {"rows": len(days), "first": days[0].isoformat(), "last": days[-1].isoformat()}


def first_session_after(release_utc: dt.datetime, days: list[dt.date]) -> int | None:
    """Index of the first session whose ET date is after the release's ET date (swing entry rule, prereg 3-3)."""
    d = release_utc.astimezone(ET).date()
    lo, hi = 0, len(days)
    while lo < hi:
        mid = (lo + hi) // 2
        if days[mid] <= d:
            lo = mid + 1
        else:
            hi = mid
    return lo if lo < len(days) else None


def reaction_index(release_utc: dt.datetime, days: list[dt.date]) -> int | None:
    """First session that opens after the release: same ET date if released before 09:30 ET, else next date."""
    t = release_utc.astimezone(ET)
    d = t.date()
    same_day_ok = (t.hour, t.minute) < (9, 30)
    for i, day in enumerate(days):
        if day > d or (same_day_ok and day == d):
            return i
    return None


def is_split_like(prev_c: float, c: float) -> bool:
    r = c / prev_c
    return any(abs(r * k - 1) <= SPLIT_TOL for k in SPLIT_RATIOS if k not in (1,)) and abs(r - 1) > 0.25


def beta(sym_c: list[float], bench: dict[dt.date, float], days: list[dt.date], e: int) -> tuple[float | None, int]:
    xs, ys = [], []
    for i in range(max(1, e - BETA_LOOKBACK), e):
        d0, d1 = days[i - 1], days[i]
        if d0 in bench and d1 in bench:
            ys.append(sym_c[i] / sym_c[i - 1] - 1)
            xs.append(bench[d1] / bench[d0] - 1)
    if len(xs) < BETA_MIN_OBS:
        return None, len(xs)
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx <= 0:
        return None, len(xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx, len(xs)


def build_events(symbol: str, bars: dict, releases: list[dt.datetime], bench: dict[dt.date, float],
                 scope: dict | None = None) -> list[dict]:
    floor = SYMBOL_DATA_FROM.get(symbol)
    days = sorted(d for d in bars if floor is None or d >= floor)
    closes = [bars[d]["c"] for d in days]
    qdays = sorted(bench)
    start = ENTRY_FROM
    events = []
    scope = scope if scope is not None else {}

    def skip(reason: str) -> None:
        scope[reason] = scope.get(reason, 0) + 1

    for k in range(1, len(releases)):
        rel, prev = releases[k], releases[k - 1]
        e = first_session_after(rel, days)
        if e is None:
            skip("after_last_bar")
            continue
        if not (start <= days[e] <= ENTRY_TO):
            skip("outside_period")
            continue
        if e < MIN_HISTORY_SESSIONS:
            skip("short_history")
            continue
        ev = {"symbol": symbol, "root": ROOT_OF[symbol], "release_utc": rel.isoformat(), "entry": days[e].isoformat()}
        if prev.astimezone(ET).date() < days[0]:
            skip("anchor_before_first_bar")
            continue
        if (rel - prev).days > MAX_ANCHOR_GAP_DAYS:
            events.append({**ev, "status": "ANCHOR_GAP"})
            continue
        a = reaction_index(prev, days)
        r = reaction_index(rel, days)
        x = e + HOLD_SESSIONS
        if a is None or r is None or r < 1 or a >= e or x >= len(days):
            events.append({**ev, "status": "DATA_GAP"})
            continue
        lo = min(a, max(1, e - BETA_LOOKBACK))
        have = set(days[lo:x + 1])
        if any(q not in have for q in qdays if days[lo] <= q <= days[x]):
            events.append({**ev, "status": "DATA_GAP"})   # a QQQ session missing from the symbol (section 3-12)
            continue
        if any(bars[days[i]]["upd"] for i in range(lo, x + 1)) or any(
                is_split_like(closes[i - 1], closes[i]) for i in range(lo, x + 1)):
            events.append({**ev, "status": "SPLIT_SUSPECT"})
            continue
        if days[e] not in bench or days[x] not in bench:
            events.append({**ev, "status": "BENCH_GAP"})
            continue
        b, nobs = beta(closes, bench, days, e)
        if b is None:
            events.append({**ev, "status": "NO_BETA"})
            continue
        pv = sum((bars[days[i]]["h"] + bars[days[i]]["l"] + bars[days[i]]["c"]) / 3 * bars[days[i]]["v"]
                 for i in range(a, e + 1))
        vv = sum(bars[days[i]]["v"] for i in range(a, e + 1))
        avwap = pv / vv
        pre_hi = r - 1   # last session before the release reaction
        pv2 = sum((bars[days[i]]["h"] + bars[days[i]]["l"] + bars[days[i]]["c"]) / 3 * bars[days[i]]["v"]
                  for i in range(a, pre_hi + 1)) if pre_hi >= a else None
        vv2 = sum(bars[days[i]]["v"] for i in range(a, pre_hi + 1)) if pre_hi >= a else None
        ret = closes[x] / closes[e] - 1
        bret = bench[days[x]] / bench[days[e]] - 1
        reaction = closes[r] / closes[r - 1] - 1
        sma = sum(closes[a:e + 1]) / (e + 1 - a)
        events.append({**ev, "status": "OK", "anchor": days[a].isoformat(), "reaction_session": days[r].isoformat(),
                       "exit": days[x].isoformat(), "avwap": round(avwap, 6), "entry_close": closes[e],
                       "above": closes[e] >= avwap, "reaction": round(reaction, 6), "reaction_up": reaction > 0,
                       "pre_above": (closes[pre_hi] >= pv2 / vv2) if pv2 else None,
                       "sma_above": closes[e] >= sma,
                       "beta": round(b, 6), "beta_obs": nobs, "excess": round(ret - b * bret, 6),
                       "cluster": f"{ROOT_OF[symbol]}|{days[e].year}Q{(days[e].month - 1) // 3 + 1}",
                       "quarter": f"{days[e].year}Q{(days[e].month - 1) // 3 + 1}"})
    return events


def ols_cluster(rows: list[tuple[list[float], float, str]]) -> tuple[list[float], list[float]] | None:
    """OLS with CR1 cluster-robust standard errors. rows = (x incl. intercept, y, cluster)."""
    k = len(rows[0][0])
    n = len(rows)
    xtx = [[sum(r[0][i] * r[0][j] for r in rows) for j in range(k)] for i in range(k)]
    inv = _inv(xtx)
    if inv is None:
        return None
    xty = [sum(r[0][i] * r[1] for r in rows) for i in range(k)]
    b = [sum(inv[i][j] * xty[j] for j in range(k)) for i in range(k)]
    g: dict[str, list[float]] = defaultdict(lambda: [0.0] * k)
    for x, y, c in rows:
        res = y - sum(bi * xi for bi, xi in zip(b, x))
        for i in range(k):
            g[c][i] += x[i] * res
    meat = [[sum(v[i] * v[j] for v in g.values()) for j in range(k)] for i in range(k)]
    gn = len(g)
    if gn < 2 or n <= k:
        return None
    adj = gn / (gn - 1) * (n - 1) / (n - k)
    cov = [[adj * sum(inv[i][a] * meat[a][bb] * inv[bb][j] for a in range(k) for bb in range(k)) for j in range(k)]
           for i in range(k)]
    return b, [math.sqrt(max(cov[i][i], 0.0)) for i in range(k)]


def _inv(m: list[list[float]]) -> list[list[float]] | None:
    n = len(m)
    a = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(m)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[piv][col]) < 1e-12:
            return None
        a[col], a[piv] = a[piv], a[col]
        p = a[col][col]
        a[col] = [v / p for v in a[col]]
        for r in range(n):
            if r != col:
                f = a[r][col]
                a[r] = [v - f * w for v, w in zip(a[r], a[col])]
    return [row[n:] for row in a]


def _diff(ok: list[dict], key: str = "above") -> float | None:
    up = [e["excess"] for e in ok if e[key]]
    dn = [e["excess"] for e in ok if e[key] is False]
    if not up or not dn:
        return None
    return sum(up) / len(up) - sum(dn) / len(dn)


def _within(ok: list[dict]) -> float | None:
    parts = []
    for s in (True, False):
        sub = [e for e in ok if e["reaction_up"] is s]
        d = _diff(sub)
        if d is None:
            return None
        parts.append((d, len(sub)))
    tot = sum(n for _, n in parts)
    return sum(d * n for d, n in parts) / tot


def judge(events: list[dict]) -> dict:
    ok = [e for e in events if e["status"] == "OK"]
    lost = [e for e in events if e["status"] != "OK"]
    loss = len(lost) / len(events) if events else 1.0
    cells = {f"{'above' if a else 'below'}_{'up' if u else 'down'}":
             sum(1 for e in ok if e["above"] is a and e["reaction_up"] is u) for a in (True, False) for u in (True, False)}
    clusters = len({e["cluster"] for e in ok})
    out = {"events": len(events), "ok": len(ok), "lost": len(lost), "data_loss": round(loss, 4), "cells": cells,
           "clusters": clusters,
           "lost_by_status": {s: sum(1 for e in lost if e["status"] == s) for s in sorted({e["status"] for e in lost})}}
    if loss > MAX_DATA_LOSS or min(cells.values(), default=0) < MIN_CELL or clusters < MIN_CLUSTERS:
        out["verdict"] = "NOT_JUDGED"
        out["reason"] = "data_loss" if loss > MAX_DATA_LOSS else "sample"
        return out
    def xs(e: dict) -> list[float]:
        return [1.0, 1.0 if e["above"] else 0.0, 1.0 if e["reaction_up"] else 0.0]
    # Section 3-7: the largest of three standard errors (per event, root x quarter, quarter).
    fits = {"event": ols_cluster([(xs(e), e["excess"], f"{e['symbol']}|{e['entry']}") for e in ok]),
            "root_quarter": ols_cluster([(xs(e), e["excess"], e["cluster"]) for e in ok]),
            "quarter": ols_cluster([(xs(e), e["excess"], e["quarter"]) for e in ok])}
    if any(f is None for f in fits.values()):
        out["verdict"] = "NOT_JUDGED"
        out["reason"] = "fit"
        return out
    b = fits["root_quarter"][0]
    se_all = {k: f[1][1] for k, f in fits.items()}
    se1 = max(se_all.values())
    t = b[1] / se1 if se1 > 0 else 0.0
    # Section 3-8 (5): with the reaction size added, the 'above' coefficient stays > 0.
    fit5 = ols_cluster([(xs(e) + [e["reaction"]], e["excess"], e["cluster"]) for e in ok])
    b5 = None if fit5 is None else fit5[0][1]
    roots = {r: _within([e for e in ok if e["root"] == r]) for r in sorted(set(ROOT_OF.values()))}
    halves = {f"{lo}..{hi}": _within([e for e in ok if lo.isoformat() <= e["entry"] <= hi.isoformat()])
              for lo, hi in HALVES}
    roots_pos = sum(1 for v in roots.values() if v is not None and v > 0)
    halves_pos = all(v is not None and v > 0 for v in halves.values())
    out.update({"coef_above": round(b[1], 6), "se_used": round(se1, 6),
                "se_by_kind": {k: round(v, 6) for k, v in se_all.items()}, "t": round(t, 3),
                "coef_above_with_reaction_size": None if b5 is None else round(b5, 6),
                "within_by_root": {k: None if v is None else round(v, 6) for k, v in roots.items()},
                "within_by_half": {k: None if v is None else round(v, 6) for k, v in halves.items()},
                "roots_positive": roots_pos, "halves_positive": halves_pos})
    passed = (b[1] > 0 and t >= PASS_T and roots_pos >= MIN_ROOTS_SAME_SIGN and halves_pos
              and b5 is not None and b5 > 0)
    out["verdict"] = "PASS" if passed else "BELOW_STANDARD"
    # Report only (section 5): never changes the verdict.
    out["report_only"] = {"raw_diff_above_minus_below": _diff(ok),
                          "reaction_sign_diff_up_minus_down": _diff(ok, "reaction_up"),
                          "pre_release_avwap_diff": _diff([e for e in ok if e["pre_above"] is not None], "pre_above"),
                          "sma_same_window_diff": _diff(ok, "sma_above"),
                          "mean_excess_all": sum(e["excess"] for e in ok) / len(ok)}
    return out


def _sec_pages_ok(paths: list[Path]) -> None:
    """STOP unless every older SEC page reaching SEC_OLD_PAGES_FROM is in the manifest."""
    names = {p.name for p in paths}
    for p in paths:
        raw = json.loads(p.read_text(encoding="utf-8"))
        for page in raw.get("filings", {}).get("files", []) if isinstance(raw.get("filings"), dict) else []:
            if str(page.get("filingTo", "")) >= SEC_OLD_PAGES_FROM and page.get("name") not in names:
                raise Stop(f"{p.name}: older SEC page {page.get('name')} missing from manifest")


def load_inputs(manifest_path: Path) -> tuple[dict, dict, dict]:
    """Read and check every input (section 3-14). Returns (bench, per-symbol data, input record). No returns."""
    man = json.loads(manifest_path.read_text(encoding="utf-8"))
    base = manifest_path.parent
    qqq_bars = load_bars(base / man["qqq"])
    inputs = {"qqq": {"path": man["qqq"], "sha256": sha256(base / man["qqq"]),
                      **check_bars("QQQ", qqq_bars, QQQ_MUST_START)}}
    bench = {d: v["c"] for d, v in qqq_bars.items()}
    data = {}
    for s in POPULATION:
        spec = man["symbols"].get(s)
        if spec is None:
            raise Stop(f"{s} missing from manifest (population is fixed)")
        bars = load_bars(base / spec["prices"])
        sec_paths = [base / p for p in spec["sec"]]
        _sec_pages_ok(sec_paths)
        rels, dropped = load_releases(sec_paths)
        if not rels:
            raise Stop(f"{s}: no 8-K 2.02 releases")
        inputs[s] = {"prices": spec["prices"], "prices_sha256": sha256(base / spec["prices"]),
                     **check_bars(s, bars),
                     "sec": [{"path": p, "sha256": sha256(base / p)} for p in spec["sec"]],
                     "releases_kept": len(rels), "releases_dropped_45d": dropped}
        data[s] = (bars, rels)
    return bench, data, inputs


def run(manifest_path: Path) -> dict:
    bench, data, inputs = load_inputs(manifest_path)
    events: list[dict] = []
    scope: dict[str, dict] = {}
    for s in POPULATION:
        bars, rels = data[s]
        scope[s] = {}
        events.extend(build_events(s, bars, rels, bench, scope[s]))
    return {"test": "avwap-swing-1209", "script_sha256": sha256(Path(__file__)), "inputs": inputs,
            "out_of_scope": scope, "result": judge(events), "events": events}


def self_test() -> int:
    """Synthetic checks of the mechanics (no real prices)."""
    fails = 0
    days, d = [], dt.date(2015, 1, 2)
    while len(days) < 3000:
        if d.weekday() < 5:
            days.append(d)
        d += dt.timedelta(days=1)
    rnd = random.Random(1)
    bench = {}
    q = 100.0
    for day in days:
        q *= 1 + rnd.gauss(0.0003, 0.01)
        bench[day] = q
    # 1 entry rule: after-close and pre-market releases on the same date both enter the next session
    i = 500
    t_after = dt.datetime.combine(days[i], dt.time(16, 5), ET).astimezone(UTC)
    t_pre = dt.datetime.combine(days[i], dt.time(7, 0), ET).astimezone(UTC)
    fails += first_session_after(t_after, days) != i + 1
    fails += first_session_after(t_pre, days) != i + 1
    fails += reaction_index(t_after, days) != i + 1
    fails += reaction_index(t_pre, days) != i
    # 2 OLS: y = 1 + 2a + 3u exactly -> coefficients recovered
    rows = [([1.0, a, u], 1 + 2 * a + 3 * u + (0.001 if k % 2 else -0.001), f"c{k % 10}")
            for k, (a, u) in enumerate([(a, u) for a in (0.0, 1.0) for u in (0.0, 1.0)] * 25)]
    b, _ = ols_cluster(rows)
    fails += any(abs(x - y) > 1e-2 for x, y in zip(b, (1, 2, 3)))
    # 3 split detection
    fails += not is_split_like(100.0, 50.0)
    fails += is_split_like(100.0, 97.0)
    # 4 build + judge on synthetic data with a planted effect -> PASS; with no effect -> not PASS
    def synth(effect: float, seed: int) -> list[dict]:
        r2 = random.Random(seed)
        evs = []
        for s in POPULATION:
            bars, p = {}, 50.0
            for day in days:
                p *= 1 + r2.gauss(0.0004, 0.02)
                bars[day] = {"o": p, "h": p * 1.01, "l": p * 0.99, "c": p, "v": 1e6 * (1 + r2.random()), "upd": False}
            rels = [dt.datetime.combine(days[k], dt.time(16, 10), ET).astimezone(UTC) for k in range(150, 2900, 63)]
            evs.extend(build_events(s, bars, rels, bench))
        for e in evs:
            if e["status"] == "OK":
                e["excess"] += effect if e["above"] else -effect
        return evs
    # 5 input checks: weekend row -> Stop; QQQ session missing from symbol -> DATA_GAP
    try:
        check_bars("X", {dt.date(2026, 2, 14): {}, dt.date(2026, 2, 20): {}})
        fails += 1
    except Stop:
        pass
    gap_bars, p0 = {}, 40.0
    for day in days:
        gap_bars[day] = {"o": p0, "h": p0, "l": p0, "c": p0, "v": 1e6, "upd": False}
    del gap_bars[days[1210]]
    rel_g = [dt.datetime.combine(days[k], dt.time(16, 10), ET).astimezone(UTC) for k in (1150, 1213)]
    gev = build_events("AMAT", gap_bars, rel_g, bench)
    fails += not (len(gev) == 1 and gev[0]["status"] == "DATA_GAP")
    evs = synth(0.05, 3)
    res = judge(evs)
    fails += res["verdict"] != "PASS"
    fails += judge(synth(-0.05, 4))["verdict"] == "PASS"
    print(json.dumps({"self_test_fails": fails, "planted_verdict": res["verdict"], "ok": res["ok"],
                      "cells": res["cells"], "clusters": res["clusters"]}, ensure_ascii=False))
    return 1 if fails else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--check-inputs", action="store_true", help="input checks only; no returns are computed")
    ap.add_argument("--manifest")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.check_inputs:
        if not a.manifest:
            ap.error("--manifest is required")
        try:
            _, _, inputs = load_inputs(Path(a.manifest))
        except Stop as exc:
            print(f"STOP: {exc}")
            return 2
        print(json.dumps(inputs, ensure_ascii=False, indent=1))
        return 0
    if not a.manifest or not a.out:
        ap.error("--manifest and --out are required")
    try:
        res = run(Path(a.manifest))
    except Stop as exc:
        print(f"STOP: {exc}")
        return 2
    Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res["result"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
