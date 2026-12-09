#!/usr/bin/env python3
"""Cyber-security benchmark replay for R-REC1 (preregistration docs/claude/cyber-bench-preregistration-2026-12-09.md).

Historical computation only: no order tool, no policy/state/journal write, no network.
Usage: python cyber_bench_replay.py --scripts <repo>/manage-us-stock-strategy/scripts --inputs <yahoo_raw dir>
                                    --docs <docs dir> (--self-test | --run)
All four variants call the production auto_core_rules.rrec1 unchanged; only the inputs differ (prereg 4).
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import json
import statistics
import sys
import types
from pathlib import Path

import numpy as np

ARGS = argparse.ArgumentParser()
ARGS.add_argument("--scripts", required=True)
ARGS.add_argument("--inputs", required=True)
ARGS.add_argument("--docs", required=True)
_G = ARGS.add_mutually_exclusive_group(required=True)
_G.add_argument("--self-test", action="store_true")
_G.add_argument("--run", action="store_true")
A = ARGS.parse_args()
SCRIPTS, INP, DOCS = Path(A.scripts), Path(A.inputs), Path(A.docs)
PREREG = DOCS / "cyber-bench-preregistration-2026-12-09.md"
SIDECAR = DOCS / "cyber-bench-preregistration-2026-12-09.sha256"
OUT_JSON = DOCS / "cyber-bench-results.json"

INDEXES = ["SOXX", "CIBR", "HACK"]
STOCKS = ["PANW", "NET", "CRWD", "FTNT", "ZS", "OKTA", "CHKP", "QLYS", "TENB", "S"]
STATE_ONLY = ["NTSK"]
FIRST_DAY = {"PANW": "2012-07-20", "NET": "2019-09-13", "CRWD": "2019-06-12", "FTNT": "2009-11-18",
             "ZS": "2018-03-16", "OKTA": "2017-04-07", "CHKP": "1996-06-28", "QLYS": "2012-09-28",
             "TENB": "2018-07-26", "S": "2021-06-30"}
CODE_HASHES = {
    "auto_core_rules.py": "ba979d234ea95644c6bb78456e8f500974060ab96c23f8dafe97281acaa4ea6a",
    "portfolio_exposure.py": "e0b59e7cd238ba6e477f29c39e7113b94b172d4bafde2ffef165e745c4cb0b90",
}
INPUT_HASHES: dict[str, str] = {
    "CHKP.json": "f49056f366a90caf63dbec5ac79d84dceb7b5a37bb5d816a71f101aa44e78cc4",
    "CIBR.json": "b4242e75332a2d0989d231e769d78bd14067f7cbf84776050154eb12beae06e8",
    "CRWD.json": "f613d6c2987fe19d9e7aa3d99aa0f9e00dedc9ab54dfc18746ee179d436b5e09",
    "FTNT.json": "7012d53075e96d7a2fda659d22f37d78cb331aee22039d52ba37843cf5977864",
    "HACK.json": "783ef49b98cacce0c39b16be065762e4fa1b7eadf04549cfa91267ef688a8c13",
    "NET.json": "6b7a82e66fe58bcc28474a7a97afc0744b70e5904cced9894c7798cbfe366968",
    "NTSK.json": "20f633d2684933c04fea28098700fd6e47d97b8f5eecad7698742f192d87e969",
    "OKTA.json": "f9fbf368fe1124aa846b0344c9ca87f0cc701c8b5b01d098597c123a3079431d",
    "PANW.json": "4a612b650437bc5875ae775a2fc7a2b2e1bbb3985c5e0b84062fbfd9f8f21467",
    "QLYS.json": "aed56824703ec9edb0e882bcdc430e0a678a123ff49a31da327deaabf87956af",
    "S.json": "acebd9ee42632afb869c87fed4d1ce69087379c3b55c729f9972b54385825cf7",
    "SOXX.json": "5ce1bbf8bda1906900ff07370c259be7191c936245f538126d36ac5a96483dbf",
    "TENB.json": "dc5a75f48c31ca6441b7523f7d2b9ba9d54140ba10f8577e5d63d9fa67b393c2",
    "ZS.json": "261d9d6963c8c29678d65431a5802f90c30727ed0ac225944c70eac57f914fd1",
}  # prereg 5
KEEP, COST, H = 130, 1.001, 60
END, HALF, STATE_DAY = "2026-12-07", "2021-01-01", "2026-12-07"
YEARS = range(2016, 2027)
VARIANTS = ("V0", "VC", "VR", "VH")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_rules():
    src = (SCRIPTS / "portfolio_exposure.py").read_text(encoding="utf-8")
    fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "_sample_std"][0]
    stub = types.ModuleType("portfolio_exposure")
    exec(compile("import math\nfrom decimal import Decimal\n" + ast.get_source_segment(src, fn), "pe_std", "exec"),
         stub.__dict__)
    sys.modules["portfolio_exposure"] = stub
    sys.path.insert(0, str(SCRIPTS))
    import auto_core_rules as rules  # noqa: E402
    return rules


RULES = load_rules()
SKIPPED: dict[str, list[str]] = {}


def load(sym: str) -> dict[str, dict[str, float]]:
    r = json.loads((INP / f"{sym}.json").read_text(encoding="utf-8"))["chart"]["result"][0]
    q, adj = r["indicators"]["quote"][0], r["indicators"]["adjclose"][0]["adjclose"]
    out, skipped = {}, []
    for i, ts in enumerate(r["timestamp"]):
        day = dt.datetime.fromtimestamp(ts, dt.timezone.utc).date().isoformat()
        vals = (q["open"][i], q["high"][i], q["low"][i], q["close"][i], adj[i])
        if any(v is None for v in vals) or vals[3] == 0:
            skipped.append(day)
            continue
        o, h, lo, c, ac = vals
        f = ac / c
        out[day] = {"open": o * f, "high": h * f, "low": lo * f, "close": ac, "volume": q["volume"][i] or 0}
    SKIPPED[sym] = skipped
    return out


def build(bars: dict[str, dict], days: list[str]):
    s = RULES.build_series({"sessions": {d: bars[d] for d in days}}, days, days[-1])
    assert s is not None and s["days"] == days, "series not contiguous over common days"
    return s


def view(s, t):
    lo = max(0, t - KEEP + 1)
    return {k: v[lo:t + 1] for k, v in s.items()}


def call(variant: str, ser: dict, t: int, sym: str):
    bench = {"V0": "SOXX", "VC": "CIBR", "VR": "SOXX", "VH": "HACK"}[variant]
    kw = dict(benchmark=view(ser[bench], t), candidate=view(ser[sym], t), evaluation_session=ser[sym]["days"][t],
              ev3_user_dates=[], thesis_damage=[], candidate_symbol=sym, research_sessions=None)
    if variant == "VR":
        kw["rg2_series"] = view(ser["CIBR"], t)
    return RULES.rrec1(**kw)


def prepare(sym: str, bars: dict):
    days = sorted(set.intersection(*(set(bars[x]) for x in INDEXES + [sym])))
    days = [d for d in days if d <= END]
    ser = {x: build(bars[x], days) for x in INDEXES + [sym]}
    return days, ser


def fwd(c: dict, t: int):
    p = c["close"][t + 1] * COST
    return c["close"][t + 1 + H] / p - 1, min(c["low"][t + 2:t + 2 + H]) / p - 1


def p10(x):
    return float(np.percentile(x, 10)) if x else None


def mean(x):
    return statistics.fmean(x) if x else None


# ---------------------------------------------------------------- self tests (prereg 8)
def synth_days(n=220):
    d0 = dt.date(2001, 1, 1)
    return [(d0 + dt.timedelta(i)).isoformat() for i in range(n)]


def synth_bar(x, low=None):
    return {"open": x, "close": x, "high": x * 1.002, "low": x * 0.998 if low is None else low, "volume": 1}


def wiggle(i, base, slope=0.02, amp=0.3):
    return base + slope * i + (amp if i % 2 else -amp)


def synthetic_cases():
    days = synth_days()
    # case 1: SOXX alone falls (EV2) at 150 and stays low; CIBR and stock keep rising above EMA50
    sx = {d: synth_bar(wiggle(i, 100) if i < 150 else wiggle(i, 70)) for i, d in enumerate(days)}
    cb = {d: synth_bar(wiggle(i, 100)) for i, d in enumerate(days)}
    st = {d: synth_bar(wiggle(i, 50, 0.05, 0.2)) for i, d in enumerate(days)}
    ser = {"SOXX": build(sx, days), "CIBR": build(cb, days), "HACK": build(cb, days), "X": build(st, days)}
    hit1 = any(call("V0", ser, t, "X")["status"] != "ok" and call("VC", ser, t, "X")["status"] == "ok"
               for t in range(152, 219))
    assert hit1, "synthetic 1: expected V0 blocked and VC open"
    # case 2: CIBR alone has a one-day EV1 crash at 150 and stays low; SOXX and stock calm
    cb2 = {d: synth_bar(wiggle(i, 100) if i < 150 else wiggle(i, 70)) for i, d in enumerate(days)}
    sx2 = {d: synth_bar(wiggle(i, 100)) for i, d in enumerate(days)}
    ser2 = {"SOXX": build(sx2, days), "CIBR": build(cb2, days), "HACK": build(cb2, days), "X": build(st, days)}
    hit2 = any(call("VC", ser2, t, "X")["status"] != "ok" and call("V0", ser2, t, "X")["status"] == "ok"
               for t in range(152, 219))
    assert hit2, "synthetic 2: expected VC blocked and V0 open"
    # F60 / MAE hand check (prereg 8-5)
    c = {"close": [10.0] * 70, "low": [9.0] * 70}
    c["close"][1], c["close"][61] = 20.0, 30.0
    c["low"][1], c["low"][2], c["low"][61], c["low"][62] = 1.0, 15.0, 14.0, 0.5
    r, m = fwd(c, 0)
    assert abs(r - (30.0 / (20.0 * COST) - 1)) < 1e-12, "F60 hand check"
    assert abs(m - (9.0 / (20.0 * COST) - 1)) < 1e-12, "MAE60 hand check (lows t+2..t+61 only)"
    c["low"][30] = 5.0
    assert abs(fwd(c, 0)[1] - (5.0 / (20.0 * COST) - 1)) < 1e-12, "MAE60 window inside"


def truncation_check(sym, bars, days, ser):
    """Prereg 8-6: state from data cut at t equals state from the full series viewed at t (20 sample sessions)."""
    n = len(days)
    for t in np.linspace(140, n - 1, 20).astype(int):
        cut = days[:t + 1]
        ser_cut = {x: build(bars[x], cut) for x in INDEXES + [sym]}
        for v in ("V0", "VC"):
            a, b = call(v, ser, t, sym), call(v, ser_cut, t, sym)
            assert (a["status"], a["rg"], a.get("closed_at")) == (b["status"], b["rg"], b.get("closed_at")), \
                f"truncation mismatch {sym} {days[t]} {v}"


def check_hashes(run: bool):
    for name, h in CODE_HASHES.items():
        assert sha(SCRIPTS / name) == h, f"code hash mismatch {name}"
    for name, h in INPUT_HASHES.items():
        assert sha(INP / name) == h, f"input hash mismatch {name}"
    if run:
        side = SIDECAR.read_text(encoding="utf-8").split()
        assert side[0] == sha(PREREG), "preregistration hash mismatch"
        assert side[side.index("runner") + 1] == sha(Path(__file__)), "runner hash mismatch"


# ---------------------------------------------------------------- main computation
def compute():
    bars = {x: load(x) for x in INDEXES + STOCKS + STATE_ONLY}
    rows, info, state = [], {}, {}
    for sym in STOCKS:
        first = min(bars[sym])
        assert first == FIRST_DAY[sym], f"first day {sym} {first}"
        days, ser = prepare(sym, bars)
        n = len(days)
        soxx_missing = sum(1 for d in bars["SOXX"] if days[0] <= d <= days[-1] and d not in set(days))
        truncation_check(sym, bars, days, ser)
        unk = {v: 0 for v in VARIANTS}
        c = ser[sym]
        for t in range(KEEP, n - 1 - H):
            st = {v: call(v, ser, t, sym)["status"] for v in VARIANTS}
            for v in VARIANTS:
                unk[v] += st[v] == "unk"
            if st["VR"] == "ok":
                assert st["V0"] == "ok", f"VR allowed but V0 blocked {sym} {days[t]}"
            f60, mae = fwd(c, t)
            sig, hi = c["sigma60"][t], c["hi20"][t]
            shock = None if sig is None or hi is None else c["close"][t] <= hi * (1 - 3 * sig)
            rows.append({"sym": sym, "day": days[t], **{v: st[v] == "ok" for v in VARIANTS},
                         "F60": f60, "MAE": mae, "shock": shock})
        assert all(u == 0 for u in unk.values()), f"unk states {sym} {unk}"
        info[sym] = {"common_days": n, "first_common": days[0], "eval_from": days[KEEP], "eval_to": days[n - 2 - H],
                     "soxx_missing_in_common": soxx_missing}
    for sym in ["PANW", "NET"] + STATE_ONLY:
        days, ser = prepare(sym, bars)
        if days[-1] == STATE_DAY and len(days) > KEEP:
            t = len(days) - 1
            state[sym] = {v: {k: call(v, ser, t, sym)[k] for k in ("status", "rg")} for v in VARIANTS}
        else:
            state[sym] = {"note": f"last common day {days[-1]}, sessions {len(days)}"}
    return rows, info, state


def summarize(rows):
    by = {}
    for r in rows:
        by.setdefault(r["sym"], []).append(r)
    for sym, rs in by.items():
        mu = statistics.fmean(r["F60"] for r in rs)
        for r in rs:
            r["F60d"] = r["F60"] - mu

    def split(rs):
        sp = [r for r in rs if r["VC"] and not r["V0"]]
        sm = [r for r in rs if r["V0"] and not r["VC"]]
        return sp, sm

    def j(rs):
        sp, sm = split(rs)
        out = {"n_plus": len(sp), "n_minus": len(sm),
               "dates_plus": len({r["day"] for r in sp}), "dates_minus": len({r["day"] for r in sm})}
        if sp and sm:
            out["J1"] = mean([r["F60d"] for r in sp]) - mean([r["F60d"] for r in sm])
            out["J2"] = p10([r["MAE"] for r in sp]) - p10([r["MAE"] for r in sm])
            out["F60_plus"], out["F60_minus"] = mean([r["F60"] for r in sp]), mean([r["F60"] for r in sm])
        return out

    res = {"all": j(rows)}
    res["years"] = {}
    for y in YEARS:
        ys = [r for r in rows if r["day"].startswith(str(y))]
        sp, sm = split(ys)
        if len(sp) >= 20 and len(sm) >= 20:
            res["years"][y] = j(ys)["J1"]
    res["halves"] = {}
    for name, sel in (("first", lambda r: r["day"] < HALF), ("second", lambda r: r["day"] >= HALF)):
        hs = [r for r in rows if sel(r)]
        out = j(hs)
        res["halves"][name] = out
    res["by_stock"] = {sym: j(rs) for sym, rs in by.items()}
    rep = {}
    for v in VARIANTS:
        al = [r for r in rows if r[v]]
        bl = [r for r in rows if not r[v]]
        sh = [r for r in rows if r["shock"]]
        share_block = len(bl) / len(rows)
        rep[v] = {"allowed_share": len(al) / len(rows),
                  "Q": (mean([r["F60"] for r in al]) - mean([r["F60"] for r in bl])) if al and bl else None,
                  "tail_allowed": p10([r["MAE"] for r in al]),
                  "fit_block_on_stock_shock": ((sum(1 for r in sh if not r[v]) / len(sh)) / share_block)
                  if sh and share_block else None}
    res["report_only"] = rep
    return res


def verdict(res):
    a = res["all"]
    if a["dates_plus"] < 100 or a["dates_minus"] < 100 or len(res["years"]) < 5:
        return "INCONCLUSIVE", {"reason": "sample short", "dates_plus": a["dates_plus"],
                                "dates_minus": a["dates_minus"], "years": len(res["years"])}
    pos_years = sum(1 for v in res["years"].values() if v > 0)
    halves_ok = all(h["n_plus"] >= 50 and h["n_minus"] >= 50 and h.get("J1") is not None and h["J1"] > 0
                    for h in res["halves"].values())
    c = {"1_J1_ge_2pp": a["J1"] >= 0.02, "2_J2_ge_-2pp": a["J2"] >= -0.02,
         "3_years_pos_ge_60pct": pos_years / len(res["years"]) >= 0.6, "4_halves_positive": halves_ok}
    return ("CANDIDATE" if all(c.values()) else "BELOW_STANDARD"), c


def main():
    check_hashes(A.run)
    synthetic_cases()
    print("synthetic ok")
    if A.self_test:
        bars = {x: load(x) for x in INDEXES + ["PANW"]}
        days, ser = prepare("PANW", bars)
        truncation_check("PANW", bars, days, ser)
        for t in range(KEEP, len(days) - 1 - H, 7):
            st = {v: call(v, ser, t, "PANW")["status"] for v in VARIANTS}
            assert "unk" not in st.values(), f"unk at {days[t]} {st}"
            if st["VR"] == "ok":
                assert st["V0"] == "ok", days[t]
        print("self-test ok: PANW", len(days), "common days", days[0], days[-1], "skipped", SKIPPED)
        return
    assert not OUT_JSON.exists(), "results already exist (one run only)"
    rows, info, state = compute()
    res = summarize(rows)
    v, crit = verdict(res)
    out = {"preregistration_sha256": sha(PREREG), "runner_sha256": sha(Path(__file__)),
           "verdict": v, "criteria": crit, "results": res, "stocks": info, "state_2026_12_07": state,
           "skipped_null_rows": SKIPPED, "rows": len(rows)}
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("verdict", "criteria", "rows")}, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
