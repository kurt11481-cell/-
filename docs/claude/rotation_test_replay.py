#!/usr/bin/env python3
"""rotation-test-1209: 주도 업종 교체 신호 3단계 과거 자료 1회 시험 계산 파일 (2판).

사전 등록: docs/claude/rotation-test-preregistration-2026-12-09.md (사이드카 .sha256 — 1행 사전 등록, 2행 'runner <sha256>')
쓰는 법:  python3 -I rotation_test_replay.py --data <yahoo_raw 폴더> --self-test
          python3 -I rotation_test_replay.py --data <yahoo_raw 폴더> --count   (사건 수만, 수익 계산 없음)
          python3 -I rotation_test_replay.py --data <yahoo_raw 폴더> --prereg <사전 등록 md> --out <폴더> --run
읽기만 한다. 주문·키움·코어와 무관. 표시 판정용 시험.
"""
import argparse, hashlib, json, math, os, sys, datetime as dt
import numpy as np

INPUT_SUMS_SHA = "64a0688556a3d6dfd30b1683d086d3a73ec3b8f0ae5402557ffea5cd770e58bc"
MARKET = "SPY"
LEADER = "SOXX"
TIER_A = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE", "XLC"]
TIER_B = ["SOXX", "IGV", "IBB", "XBI", "KRE", "ITA", "XHB", "XME", "XRT", "IYT", "XOP", "GDX", "IHI", "CIBR", "GRID"]
UNIVERSE = TIER_A + TIER_B
EW = {"XLK": "RSPT", "XLV": "RSPH", "XLE": "RSPG", "XLF": "RSPF", "XLI": "RSPN",
      "XLB": "RSPM", "XLP": "RSPS", "XLY": "RSPD", "XLU": "RSPU"}
START = dt.date(1998, 12, 22)
END = dt.date(2026, 12, 8)
HI = 252            # 52주 = 252세션, 신호·순위 대상 자격도 252세션
DD_SPY = -0.10
DD_SOXX = -0.30
EP_GAP = 20         # 국면 날 사이 20세션 미만 틈은 같은 국면
GROUP_GAP = 120     # 앞 국면 마지막 날 ~ 다음 국면 첫날이 120세션 미만이면 같은 묶음
COOL = 60           # 간격 >= 60세션(60세션째부터 다시 셈)
REB_UP = 0.07
REB_TAIL = 60
SMA = 50
RS_LB = 120
TOPK = 3
W30 = 150           # 30주선 ≈ 150세션 단순평균(보고 전용)
W30_SLOPE = 20
TAIL_P = 0.125      # 묶음 양수 문턱: 동전 던지기로 넘을 확률 <= 12.5%가 되는 가장 작은 수


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def load_series(folder, sym):
    with open(os.path.join(folder, sym + ".json")) as f:
        r = json.load(f)["chart"]["result"][0]
    out = {}
    for t, c in zip(r["timestamp"], r["indicators"]["adjclose"][0]["adjclose"]):
        if c is None:
            continue
        out[dt.datetime.fromtimestamp(t, dt.UTC).date()] = float(c)
    return out


def build(folder):
    syms = sorted(set(UNIVERSE + [MARKET, LEADER] + list(EW.values())))
    raw = {s: load_series(folder, s) for s in syms}
    days = [d for d in sorted(raw[MARKET]) if START <= d <= END]
    P = {s: np.array([raw[s].get(d, np.nan) for d in days]) for s in syms}
    return days, P


# ---------- 정의 ----------
def eligible(v, i):
    """i일에 252세션 자료(i 포함)가 있다."""
    return i >= HI - 1 and not np.isnan(v[i - HI + 1]) and not np.isnan(v[i])


def roll_dd(v):
    n = len(v); out = np.full(n, np.nan)
    for i in range(HI - 1, n):
        w = v[i - HI + 1:i + 1]
        if np.isnan(w).any():
            continue
        out[i] = v[i] / w.max() - 1
    return out


def at_high(v, i):
    if i < HI - 1:
        return False
    w = v[i - HI + 1:i + 1]
    if np.isnan(w).any():
        return False
    return v[i] >= w.max()


def regime(P):
    ddS = roll_dd(P[MARKET]); ddX = roll_dd(P[LEADER])
    R = (np.nan_to_num(ddS, nan=0) <= DD_SPY) | (np.nan_to_num(ddX, nan=0) <= DD_SOXX)
    return R, ddS, ddX


def episodes(R):
    eps = []; n = len(R); i = 0
    while i < n:
        if R[i]:
            last = i; j = i
            while j < n and (R[j] or j - last < EP_GAP):
                if R[j]:
                    last = j
                j += 1
            eps.append((i, last)); i = last + 1
        else:
            i += 1
    return eps


def groups(eps):
    """국면 번호 -> 묶음 번호."""
    g = []; cur = -1; prev_b = None
    for a, b in eps:
        if prev_b is None or a - prev_b >= GROUP_GAP:
            cur += 1
        g.append(cur); prev_b = b
    return g


def ep_of(eps, i):
    for k, (a, b) in enumerate(eps):
        if a <= i <= b:
            return k
    return None


def s1_events(P, R):
    spy = P[MARKET]; ev = []; n = len(R)
    for s in UNIVERSE:
        v = P[s]; rs = v / spy; lastf = -10 ** 9
        for i in range(HI - 1, n):
            if not R[i]:
                continue
            if at_high(v, i) and at_high(rs, i) and i - lastf >= COOL:
                ev.append((i, s)); lastf = i
    ev.sort()
    return ev


def sma(v, i, k):
    if i < k - 1:
        return np.nan
    w = v[i - k + 1:i + 1]
    return np.nan if np.isnan(w).any() else w.mean()


def w30_on(v, i):
    m = sma(v, i, W30); m0 = sma(v, i - W30_SLOPE, W30) if i - W30_SLOPE >= 0 else np.nan
    if np.isnan(m) or np.isnan(m0):
        return False
    return v[i] > m and m > m0


def s1w_events(P, R):
    """보고 전용: 30주선(150세션) 위로 올라서고 30주선이 20세션 전보다 높은 첫날, 국면 날·자격 252세션."""
    ev = []; n = len(R)
    for s in UNIVERSE:
        v = P[s]; lastf = -10 ** 9
        for i in range(HI, n):
            if not R[i] or not eligible(v, i):
                continue
            if w30_on(v, i) and not w30_on(v, i - 1) and i - lastf >= COOL:
                ev.append((i, s)); lastf = i
    ev.sort()
    return ev


def s2_points(P, R, eps):
    n = len(R); spy = P[MARKET]; pts = []; lastX = -10 ** 9
    for k, (a, b) in enumerate(eps):
        runmin = np.inf; L = None; usedL = None
        for i in range(a, min(n - 1, b + REB_TAIL) + 1):
            if i <= b and spy[i] < runmin:
                runmin = spy[i]; L = i
            if L is None or L == usedL:
                continue
            m = sma(spy, i, SMA)
            if spy[i] >= runmin * (1 + REB_UP) and spy[i] > m and i - lastX >= COOL:
                pts.append((L, i, k)); usedL = L; lastX = i
    return pts


def s2_rank(P, L, X, univ=None):
    univ = univ or UNIVERSE
    sc = []
    for s in univ:
        v = P[s]
        if not eligible(v, X) or np.isnan(v[L]):
            continue
        sc.append(((v[X] / v[L]) / (P[MARKET][X] / P[MARKET][L]) - 1, s))
    sc.sort(key=lambda x: (-x[0], x[1]))
    return [s for _, s in sc]


def rs_n(P, s, i, k):
    v = P[s]; spy = P[MARKET]
    if i - k < 0 or np.isnan(v[i]) or np.isnan(v[i - k]):
        return np.nan
    return (v[i] / v[i - k]) / (spy[i] / spy[i - k]) - 1


def alt_top(P, i, univ=None):
    univ = univ or UNIVERSE
    sc = [(rs_n(P, s, i, RS_LB), s) for s in univ if eligible(P[s], i)]
    sc = [x for x in sc if not np.isnan(x[0])]
    sc.sort(key=lambda x: (-x[0], x[1]))
    return [s for _, s in sc[:TOPK]]


# ---------- 수익 ----------
def fwd(v, i, h):
    j0 = i + 1; j1 = i + 1 + h
    if j1 >= len(v) or np.isnan(v[j0]) or np.isnan(v[j1]):
        return np.nan
    return v[j1] / v[j0] - 1


def excess(P, syms, i, h, univ=None):
    """syms 평균 fwd - (syms 뺀 우주 평균 fwd)."""
    univ = univ or UNIVERSE
    f = [fwd(P[s], i, h) for s in syms]; f = [x for x in f if not np.isnan(x)]
    u = [fwd(P[s], i, h) for s in univ if s not in syms]; u = [x for x in u if not np.isnan(x)]
    if not f or not u:
        return np.nan
    return float(np.mean(f) - np.mean(u))


def vs_mkt(P, syms, i, h):
    f = [fwd(P[s], i, h) for s in syms]; f = [x for x in f if not np.isnan(x)]
    m = fwd(P[MARKET], i, h)
    if not f or np.isnan(m):
        return np.nan
    return float(np.mean(f) - m)


# ---------- 판정 ----------
def k_min(G):
    """양수 묶음 문턱: P(X >= k | G, 0.5) <= TAIL_P 인 가장 작은 k."""
    for k in range(0, G + 1):
        tail = sum(math.comb(G, j) for j in range(k, G + 1)) / 2 ** G
        if tail <= TAIL_P:
            return k
    return G + 1


def judge(rows, min_n, min_g):
    ok = [r for r in rows if all(not np.isnan(r[x]) for x in ("e60", "e120", "a120", "m120"))]
    n = len(ok); gs = sorted(set(r["grp"] for r in ok))
    out = {"n": n, "n_groups": len(gs)}
    if n == 0:
        out["verdict"] = "UNDECIDABLE"; return out
    M60 = float(np.mean([r["e60"] for r in ok])); M120 = float(np.mean([r["e120"] for r in ok]))
    A120 = float(np.mean([r["a120"] for r in ok])); MS120 = float(np.mean([r["m120"] for r in ok]))
    gm = {g: float(np.mean([r["e120"] for r in ok if r["grp"] == g])) for g in gs}
    GM120 = float(np.mean(list(gm.values())))
    pos = sum(1 for g in gs if gm[g] > 0); km = k_min(len(gs))
    c = [M120 >= 0.03 and GM120 >= 0.03, M60 > 0, M120 - A120 >= 0.01, pos >= km, MS120 > 0]
    out.update(M60=M60, M120=M120, GM120=GM120, ALT120=A120, D_ALT=M120 - A120, MS120=MS120,
               groups_pos=pos, groups_need=km, group_M120={str(k): v for k, v in gm.items()},
               hit120=float(np.mean([r["e120"] > 0 for r in ok])),
               p10_e120=float(np.percentile([r["e120"] for r in ok], 10)), conds=c)
    if n < min_n or len(gs) < min_g:
        out["verdict"] = "UNDECIDABLE"
    elif all(c):
        out["verdict"] = "PASS"
    else:
        out["verdict"] = "BELOW_STANDARD"
    return out


def s3_flag(P, s, i):
    ew = EW.get(s)
    if ew is None or not eligible(P[ew], i):
        return None
    return bool(at_high(P[ew], i))


def rows_s1(P, ev, eps, gmap, ddS, univ=None):
    rows = []
    for i, s in ev:
        if univ and s not in univ:
            continue
        alt = alt_top(P, i, univ)
        k = ep_of(eps, i)
        rows.append({"date": None, "i": i, "etf": s, "tier": "A" if s in TIER_A else "B", "ep": k, "grp": gmap[k],
                     "spy_leg": bool(not np.isnan(ddS[i]) and ddS[i] <= DD_SPY),
                     "e60": excess(P, [s], i, 60, univ), "e120": excess(P, [s], i, 120, univ),
                     "a60": excess(P, alt, i, 60, univ), "a120": excess(P, alt, i, 120, univ),
                     "m120": vs_mkt(P, [s], i, 120), "alt": alt, "s3": s3_flag(P, s, i)})
    return rows


def rows_s2(P, pts, gmap, univ=None):
    rows = []
    for L, X, k in pts:
        rk = s2_rank(P, L, X, univ)
        if len(rk) < 2 * TOPK:
            continue
        top = rk[:TOPK]; bot = rk[-TOPK:]; alt = alt_top(P, X, univ)
        rows.append({"low_i": L, "i": X, "ep": k, "grp": gmap[k], "top": top, "bottom": bot, "alt": alt,
                     "e60": excess(P, top, X, 60, univ), "e120": excess(P, top, X, 120, univ),
                     "a60": excess(P, alt, X, 60, univ), "a120": excess(P, alt, X, 120, univ),
                     "m120": vs_mkt(P, top, X, 120), "b120": excess(P, bot, X, 120, univ),
                     "s3": {s: s3_flag(P, s, X) for s in top}})
    return rows


def analyze(days, P):
    R, ddS, ddX = regime(P); eps = episodes(R); gmap = groups(eps)
    res = {"data_first": str(days[0]), "data_last": str(days[-1]), "sessions": len(days),
           "regime_days": int(R.sum()),
           "episodes": [[str(days[a]), str(days[b]), gmap[k]] for k, (a, b) in enumerate(eps)]}
    ev = s1_events(P, R); pts = s2_points(P, R, eps)
    r1 = rows_s1(P, ev, eps, gmap, ddS); r2 = rows_s2(P, pts, gmap)
    for r in r1: r["date"] = str(days[r["i"]])
    for r in r2: r["low"] = str(days[r["low_i"]]); r["x"] = str(days[r["i"]])
    res["s1_rows"] = r1; res["s2_rows"] = r2
    res["s1"] = judge(r1, 20, 5); res["s2"] = judge(r2, 15, 8)
    # 보고 전용
    def s3sum(pairs):
        c = [e for f, e in pairs if f is True and not np.isnan(e)]
        u = [e for f, e in pairs if f is False and not np.isnan(e)]
        return {"confirmed_n": len(c), "confirmed_M120": float(np.mean(c)) if c else None,
                "unconfirmed_n": len(u), "unconfirmed_M120": float(np.mean(u)) if u else None}
    p2 = [(r["s3"][s], excess(P, [s], r["i"], 120)) for r in r2 for s in r["top"]]
    res["s3_report"] = {"s1": s3sum([(r["s3"], r["e120"]) for r in r1]), "s2": s3sum(p2)}
    rA1 = rows_s1(P, ev, eps, gmap, ddS, TIER_A); rA2 = rows_s2(P, pts, gmap, TIER_A)
    ew = s1w_events(P, R); rw = rows_s1(P, ew, eps, gmap, ddS)
    res["report"] = {
        "s1_tierA_only_universe": judge(rA1, 0, 0), "s2_tierA_only_universe": judge(rA2, 0, 0),
        "s1_tierB_rows": judge([r for r in r1 if r["tier"] == "B"], 0, 0),
        "s1_spy_leg": judge([r for r in r1 if r["spy_leg"]], 0, 0),
        "s1_soxx_only": judge([r for r in r1 if not r["spy_leg"]], 0, 0),
        "s2_bottom_M120": float(np.nanmean([r["b120"] for r in r2])) if r2 else None,
        "w30_stage2": judge(rw, 0, 0), "w30_n_events": len(ew),
    }
    n = len(days); i = n - 1
    res["now"] = {"date": str(days[i]), "regime": bool(R[i]), "ddSPY": float(ddS[i]), "ddSOXX": float(ddX[i]),
                  "s1_last60": [[str(days[k]), s] for k, s in ev if k >= n - 60],
                  "w30_last60": [[str(days[k]), s] for k, s in ew if k >= n - 60],
                  "s2_last120": [[str(days[L]), str(days[X])] for L, X, _ in pts if X >= n - 120],
                  "rs120_top": alt_top(P, i)}
    return res


def count_only(days, P):
    R, _, _ = regime(P); eps = episodes(R); gmap = groups(eps); n = len(days)
    ev = [e for e in s1_events(P, R) if e[0] + 121 < n]
    pts = s2_points(P, R, eps)
    p2 = [p for p in pts if p[1] + 121 < n and len(s2_rank(P, p[0], p[1])) >= 2 * TOPK]
    g1 = {}
    for i, _ in ev:
        g = gmap[ep_of(eps, i)]; g1[g] = g1.get(g, 0) + 1
    g2 = {}
    for _, X, k in p2:
        g2[gmap[k]] = g2.get(gmap[k], 0) + 1
    ew = [e for e in s1w_events(P, R) if e[0] + 121 < n]
    print("episodes", len(eps), "groups", max(gmap) + 1)
    print("S1 rows", len(ev), "groups", len(g1), "per group", list(g1.values()), "need pos", k_min(len(g1)))
    print("S2 rows", len(p2), "groups", len(g2), "per group", list(g2.values()), "need pos", k_min(len(g2)))
    print("S1 s3-able", sum(1 for i, s in ev if s3_flag(P, s, i) is not None),
          "S2 top s3-able", sum(1 for L, X, k in p2 for s in s2_rank(P, L, X)[:TOPK] if s3_flag(P, s, X) is not None))
    print("W30 report rows", len(ew))


# ---------- 자체 시험 ----------
def self_test(days, P, step=5):
    fails = []
    v = np.array([1.0, 2.0, 4.0, 8.0, 16.0])
    if abs(fwd(v, 0, 2) - 3.0) > 1e-12 or not np.isnan(fwd(v, 2, 2)): fails.append("fwd")
    w = np.arange(1, 300, dtype=float)
    if not at_high(w, 260) or at_high(w, 100): fails.append("at_high")
    w2 = w.copy(); w2[260] = 1.0
    if at_high(w2, 260): fails.append("at_high2")
    if not eligible(w, 251) or eligible(w, 250): fails.append("eligible")
    # 국면 묶기 틈 19/20, 묶음 119/120
    Rz = np.zeros(400, bool); Rz[10] = True; Rz[29] = True; Rz[50] = True
    if episodes(Rz) != [(10, 29), (50, 50)]: fails.append("episodes-gap")
    if groups([(0, 10), (129, 140), (260, 270)]) != [0, 0, 1]: fails.append("groups-gap")
    # 판정 경계: 묶음 문턱, +3%p, +1%p
    if k_min(6) != 5 or k_min(11) != 8 or k_min(7) != 6: fails.append("k_min")
    def mk(e, a, m, g): return {"e60": 0.01, "e120": e, "a120": a, "m120": m, "grp": g}
    rows = [mk(0.031, 0.02, 0.01, g) for g in range(6)] * 4
    if judge(rows, 20, 5)["verdict"] != "PASS": fails.append("judge-pass")
    rows_b = [mk(0.0299, 0.0199, 0.01, g) for g in range(6)] * 4
    if judge(rows_b, 20, 5)["verdict"] != "BELOW_STANDARD": fails.append("judge-3pp")
    rows_c = [mk(0.03, 0.0201, 0.01, g) for g in range(6)] * 4
    if judge(rows_c, 20, 5)["conds"][2]: fails.append("judge-alt")
    rows_d = [mk(0.20 if g < 4 else -0.01, 0.0, 0.01, g) for g in range(6)] * 4
    if judge(rows_d, 20, 5)["conds"][3]: fails.append("judge-groups")
    if judge(rows[:19], 20, 5)["verdict"] != "UNDECIDABLE": fails.append("judge-n")
    # 합성 순위: ALT·S2 자격
    Q = {MARKET: np.ones(300)}
    for j, s in enumerate(UNIVERSE):
        Q[s] = np.linspace(1, 1 + 0.01 * j, 300)
    Q["GRID"] = np.r_[np.full(100, np.nan), np.linspace(1, 9, 200)]   # 자격 없음(200세션)
    if alt_top(Q, 299) != ["CIBR", "IHI", "GDX"]: fails.append("alt-rank")
    if "GRID" in s2_rank(Q, 150, 299): fails.append("s2-eligible")
    # 자료
    R, _, _ = regime(P); eps = episodes(R)
    full = s1_events(P, R); fullp = s2_points(P, R, eps); fullw = s1w_events(P, R)
    for s in UNIVERSE:
        ii = [i for i, x in full if x == s]
        if any(b - a < COOL for a, b in zip(ii, ii[1:])): fails.append("cool " + s)
    i0, s0 = full[0]
    man = fwd(P[s0], i0, 60) - np.nanmean([fwd(P[s], i0, 60) for s in UNIVERSE if s != s0])
    if abs(man - excess(P, [s0], i0, 60)) > 1e-12: fails.append("excess")
    for s in UNIVERSE + list(EW.values()) + [MARKET]:
        k = np.where(~np.isnan(P[s]))[0]
        if len(k) == 0 or np.isnan(P[s][k[0]:]).any(): fails.append("gap " + s)
    # 미래 자료 안 씀: step 간격 모든 날짜
    for t in range(HI + 1, len(days) - 1, step):
        Pt = {s: x[:t + 1] for s, x in P.items()}
        Rt, _, _ = regime(Pt)
        if not np.array_equal(Rt, R[:t + 1]): fails.append(f"regime-cut {days[t]}"); break
        if s1_events(Pt, Rt) != [e for e in full if e[0] <= t]: fails.append(f"s1-cut {days[t]}"); break
        if s1w_events(Pt, Rt) != [e for e in fullw if e[0] <= t]: fails.append(f"w30-cut {days[t]}"); break
        if s2_points(Pt, Rt, episodes(Rt)) != [p for p in fullp if p[1] <= t]: fails.append(f"s2-cut {days[t]}"); break
    print("SELF-TEST", "PASS" if not fails else "FAIL " + ";".join(fails))
    return not fails


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--prereg"); ap.add_argument("--out")
    ap.add_argument("--step", type=int, default=5)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--self-test", action="store_true"); g.add_argument("--run", action="store_true")
    g.add_argument("--count", action="store_true")
    a = ap.parse_args()
    sums_path = os.path.join(a.data, "SHA256SUMS")
    if sha(sums_path) != INPUT_SUMS_SHA:
        sys.exit("STOP SHA256SUMS hash mismatch")
    with open(sums_path) as f:
        for line in f:
            h, name = line.split()
            if sha(os.path.join(a.data, name)) != h:
                sys.exit("STOP input hash mismatch " + name)
    days, P = build(a.data)
    if a.count:
        count_only(days, P); return
    if a.self_test:
        sys.exit(0 if self_test(days, P, a.step) else 1)
    side = open(a.prereg[:-3] + ".sha256").read().split()
    if sha(a.prereg) != side[0]:
        sys.exit("STOP prereg hash mismatch")
    if "runner" not in side or sha(os.path.abspath(__file__)) != side[side.index("runner") + 1]:
        sys.exit("STOP runner hash mismatch")
    out_json = os.path.join(a.out, "rotation-test-results.json")
    if os.path.exists(out_json):
        sys.exit("STOP results already exist (1회)")
    if not self_test(days, P, a.step):
        sys.exit("STOP self-test failed")
    res = analyze(days, P)
    res.update(prereg_sha256=side[0], runner_sha256=sha(os.path.abspath(__file__)), inputs_sha256sums=INPUT_SUMS_SHA)

    def clean(o):
        if isinstance(o, (float, np.floating)): return None if np.isnan(o) else float(o)
        if isinstance(o, (np.bool_,)): return bool(o)
        if isinstance(o, (np.integer,)): return int(o)
        if isinstance(o, dict): return {k: clean(x) for k, x in o.items()}
        if isinstance(o, (list, tuple)): return [clean(x) for x in o]
        return o
    with open(out_json, "w") as f:
        json.dump(clean(res), f, ensure_ascii=False, indent=1)
    print("S1", res["s1"]["verdict"], "S2", res["s2"]["verdict"])


if __name__ == "__main__":
    main()
