#!/usr/bin/env python3
"""매달 숫자 둘 — 목표 금액까지 '예상 도달 기간'과 '기한 안 도달 확률'.

마스터플랜(docs/claude/growth-masterplan-2026-12-22.md) 1절의 두 숫자를 늘 같은 틀로 다시 낸다.
읽기 전용 계산이다. 주문·정책·예약·회사 상태를 읽거나 바꾸지 않는다(order_authority=false).

    python3 growth_numbers.py selftest
    python3 growth_numbers.py run  --live <폴더> --input inputs/2027-01.json     # 계산해 보여 주기만
    python3 growth_numbers.py run  --live <폴더> --input inputs/2027-01.json --save   # 장부에 한 줄 더함

<폴더>에는 frame1.npz(얼린 자료), inputs/, growth-numbers-ledger.jsonl이 있다. 입력에는 비율만 적는다(금액 없음).
나누어 둔 곳: 틀(Frame) · 돈 두는 방법(PLANS) · 돈길(simulate) · 숫자(numbers) · 견주기(explain) · 장부 · 보이기.
새 방법(예: 종목 몫)은 PLANS에 함수 하나를 더한다. 틀을 바꾸면 FRAME을 새 이름으로 올린다.
"""
import argparse, datetime as dt, hashlib, json, math, os, sys
import numpy as np

VERSION = "1.2"
FRAME = {"id": "frame1", "file": "frame1.npz",
         "sha256": "478eb95d6b056949b65972fa33d1dd4e6f702bb99299f612e808c6337f5c930a",
         "mq": 0.13, "ms": 0.15}          # 지수·지금 보유 묶음의 산술 평균(연). 여기만 바꿔도 '가정 바꿈'이다
DEADLINE = dt.date(2031, 12, 22)          # 사장 지시 2026-12-22 20:14 KST '5년 내'
YEARS, PATHS, SEEDS, BLOCK = 30, 10000, (21, 22, 23), 126
TAX, TAX_FREE = 0.22, 0.1 / 4.44          # 해외주식 양도세, 공제액(목표 금액을 1로 본 값)
SAME_P, SAME_M = 1.0, 3.0                 # 이보다 작은 변화는 '그대로'(확률 %p, 달)
KEYS = {"asof", "ratio", "tax", "flow", "withdraw", "now", "decided", "decided_withdraw", "source"}
# 비율은 모두 목표 금액을 1로 본 값이다. 지금 총자산으로 나누면 계좌만 움직여도 규칙이나 출금이 바뀐 것처럼 보인다


class Stop(Exception):
    """값이 이상하면 숫자를 내지 않고 멈춘다."""


# ── 틀 ───────────────────────────────────────────────
class Frame:
    def __init__(self, r, c, up, beta=1.0, z=None, mq=0.0, ms=0.0):
        self.r = r + mq / 252; self.c = c; self.up = up; self.n = len(r)
        self.basket = beta * r + (0 if z is None else z) + ms / 252

    @classmethod
    def load(cls, live):
        path = os.path.join(live, FRAME["file"])
        if not os.path.exists(path): raise Stop("얼린 자료 없음: " + path)
        if hashlib.sha256(open(path, "rb").read()).hexdigest() != FRAME["sha256"]: raise Stop("얼린 자료가 바뀜(sha256 다름)")
        d = np.load(path)
        return cls(d["r"], d["c"], d["up"], float(d["beta"]), d["z"], FRAME["mq"], FRAME["ms"])


# ── 돈 두는 방법: plan → (칸 비중, 하루 수익 함수) ──────────────
def lever(level, r, c):
    """지수를 level배로 드는 하루 수익. 1배 넘으면 상품 보수와 빌리는 값을 뺀다."""
    return level * r - (level - 1) * c - np.where(level > 1, 0.0095 + (level - 1) * 0.005, 0.002) / 252


def plan_engine(p, f):
    """추세 위 on배, 아래 off배. 기준(base, 목표의 몇 배)의 stop_fraction에 닿으면 off로 두고 다시 안 켬. base가 없으면 = 아직 안 켬, 지금 돈이 기준."""
    on, off, part, base = float(p["on"]), float(p["off"]), p.get("stop_fraction"), p.get("base")
    if not (0 <= off <= on <= 3): raise Stop("engine 배수가 이상함")
    if part is not None and not 0 < part < 1: raise Stop("engine stop_fraction은 0과 1 사이")
    if base is not None and not 0 < base < 2: raise Stop("engine base는 목표의 몇 배인지")

    def step(i, value, mem, goal):
        dead = mem.setdefault("dead", np.zeros(len(value), bool)); last = mem.get("last", np.ones(len(value)))
        if part is not None: dead |= value <= part * (1.0 if base is None else base * goal)
        level = np.where(f.up[i] & ~dead, on, off); mem["last"] = level
        return (lever(level, f.r[i], f.c[i]) - np.minimum(np.abs(level - last), 1) * 0.001)[None]
    return np.array([1.0]), step


def plan_hold(p, f):
    """지금 보유를 손대지 않고 둠: 묶음 · 지수 3배 상품 · 현금."""
    w = np.array([p["basket"], p["lev3"], p["cash"]], float)
    if (w < 0).any() or abs(w.sum() - 1) > 0.005: raise Stop("hold 비중의 합이 1이 아님")

    def step(i, value, mem, goal):
        return np.stack([f.basket[i], lever(np.float64(3), f.r[i], f.c[i]), f.c[i]])
    return w / w.sum(), step


PLANS = {"engine": (plan_engine, {"kind", "on", "off", "stop_fraction", "base"}), "hold": (plan_hold, {"kind", "basket", "lev3", "cash"})}


def build(plan, frame):
    kind = plan.get("kind")
    if kind not in PLANS: raise Stop("모르는 방법: %s" % kind)
    make, keys = PLANS[kind]
    if set(plan) - keys: raise Stop("모르는 칸: %s" % sorted(set(plan) - keys))
    try: return make(plan, frame)
    except (KeyError, TypeError, ValueError) as e: raise Stop("방법의 값이 빠지거나 이상함: %r" % e)


# ── 돈길: 지금 돈(낼 세금 뺀 값)을 1로 놓고 목표(1/ratio)에 닿는 해 ─────
def simulate(frame, plan, ratio, withdraw, years=YEARS, paths=PATHS, seed=21):
    w, step = build(plan, frame); goal = 1 / ratio; free = TAX_FREE * goal; withdraw = withdraw * goal
    rng = np.random.default_rng(seed); starts = rng.integers(0, frame.n, size=(paths, -(-252 * years // BLOCK)))
    money = np.repeat(w[:, None], paths, 1); basis = np.ones(paths); taken = np.zeros(paths); hit = np.full(paths, np.inf); mem = {}
    for t in range(252 * years):
        i = (starts[:, t // BLOCK] + t % BLOCK) % frame.n; live = hit == np.inf
        value = money.sum(0)
        money = np.where(live, money * (1 + np.maximum(step(i, value, mem, goal), -0.95)), money); value = money.sum(0)
        if withdraw and t % 21 == 20:
            q = np.where(live, np.minimum(withdraw, value), 0); money = money * (1 - q / np.maximum(value, 1e-12)); taken += q; value = value - q
        owed = np.minimum(np.maximum(value - basis + taken - free, 0) * TAX, value)
        if t % 252 == 251:
            money = np.where(live, money * (1 - owed / np.maximum(value, 1e-12)), money); value = np.where(live, value - owed, value)
            basis = np.where(live, value, basis); taken[:] = 0; owed = 0
        hit[live & (value - owed >= goal)] = (t + 1) / 252
        if t % 252 == 0 and not (hit == np.inf).any(): break
    return hit


def numbers(frame, x, line, paths=PATHS, seeds=SEEDS, years=YEARS):
    """한 줄(now 또는 decided)의 숫자. 확률은 %, 기간은 해. 못 닿으면 None."""
    left = (DEADLINE - dt.date.fromisoformat(x["asof"])).days / 365.25
    if left <= 0: raise Stop("기한이 지남 — 틀을 새로 정해야 함")
    a = np.concatenate([simulate(frame, x["plan"], x["ratio"], x["withdraw"], years, paths, s) for s in seeds]); a.sort()
    at = lambda q: float(a[int(q * len(a))]) if np.isfinite(a[int(q * len(a))]) else None
    return {"p_deadline": round(float((a <= left).mean() * 100), 2), "p10": round(float((a <= 10).mean() * 100), 2), "median": at(.5), "fast25": at(.25)}


# ── 입력 ──────────────────────────────────────────────
def check(x):
    if set(x) != KEYS: raise Stop("입력 칸이 다름: 빠짐 %s, 모르는 칸 %s" % (sorted(KEYS - set(x)), sorted(set(x) - KEYS)))
    try: day = dt.date.fromisoformat(x["asof"])
    except (TypeError, ValueError): raise Stop("asof는 YYYY-MM-DD")
    if day > dt.date.today() + dt.timedelta(days=1): raise Stop("asof가 앞날임")
    for k, lo, hi in (("ratio", 0.0, 1.0), ("tax", -1e-12, 0.3), ("flow", -1.0, 1.0), ("withdraw", -1e-12, 0.02), ("decided_withdraw", -1e-12, 0.02)):
        v = x[k]
        if k == "tax" and v is None: continue
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not lo < v < hi: raise Stop("%s 값이 범위 밖" % k)
    if x["ratio"] - (x["tax"] or 0) <= 0: raise Stop("세금이 총자산보다 큼")
    if not str(x["source"]).strip(): raise Stop("source(값을 어디서 봤는지)가 비어 있음")
    return x


def lines(x):
    """입력 하나를 두 줄로: 지금 그대로 / 정한 길."""
    b = {"asof": x["asof"], "ratio": x["ratio"] - (x["tax"] or 0)}
    b["tax"] = x["tax"]
    return {"now": dict(b, plan=x["now"], withdraw=x["withdraw"]), "decided": dict(b, plan=x["decided"], withdraw=x["decided_withdraw"])}


# ── 견주기: 지난달 값에서 까닭을 하나씩 바꿔 가며 ─────────────────
def arrive(asof, median):
    return None if median is None else dt.date.fromisoformat(asof) + dt.timedelta(days=median * 365.25)


def shift(a, b):
    """닿는 때가 몇 달 앞당겨졌나(+ = 빨라짐). 어느 쪽이든 30년을 넘으면 None."""
    return None if a is None or b is None else round((a - b).days / 30.4375, 1)


def steps(old, new, flow):
    """까닭을 하나씩 바꾸는 차례: (이름, 바꿀 칸들). 넣고 꺼낸 돈을 먼저 빼 두어야 남는 것이 운용 성적이다. 세금은 앞뒤를 다 알 때만 성적에 넣는다."""
    p, q = old["plan"], new["plan"]; one_sided = (old["tax"] is None) != (new["tax"] is None)
    after_flow, after_run = dict(p), dict(p)
    if p.get("base") is not None: after_flow["base"] = after_run["base"] = round(p["base"] + max(flow, 0), 9)     # 넣은 돈은 끄는 선의 기준도 올린다
    elif q.get("base") is not None and p.get("kind") == "engine": after_run["base"] = q["base"]                    # 처음 켜서 기준이 잡힘
    if q.get("base") is not None and after_run.get("base") is not None and abs(after_run["base"] - q["base"]) < 1e-3: after_run["base"] = q["base"]
    gross = new["ratio"] + (new["tax"] or 0); same = p.get("kind") == q.get("kind") == "hold"
    return (("시간이 흐름", {"asof": new["asof"]}), ("넣고 꺼낸 돈", {"ratio": old["ratio"] + flow, "plan": after_flow}),
            ("운용 성적" if one_sided else "운용 성적(세금 뺀 값)", {"ratio": gross - (old["tax"] or 0) if one_sided else new["ratio"], "plan": after_run}),
            ("세금 추정이 새로 생김(성과 아님)" if old["tax"] is None else "세금 추정이 없어짐(성과 아님)", {"ratio": new["ratio"], "tax": new["tax"]}),
            ("앞으로 꺼낼 돈", {"withdraw": new["withdraw"]}), ("든 것의 비중이 바뀜" if same else "방법(규칙)", {"plan": q}))


def explain(calc, old, new, flow=0.0, old_saved=None):
    """calc(줄) → numbers. 까닭별 변화의 합은 전체 변화와 같다."""
    if not 0 < old["ratio"] + flow < 1: raise Stop("flow가 이상함")
    cur = dict(old); val = calc(cur); out = []; date = arrive(cur["asof"], val["median"])
    if old_saved is not None and any(val[k] != old_saved[k] for k in ("p_deadline", "median")):
        out.append(("가정 바꿈(성과 아님)", round(val["p_deadline"] - old_saved["p_deadline"], 2), shift(arrive(old["asof"], old_saved["median"]), date)))
    differ = lambda k, v: abs(cur[k] - v) > 1e-12 if k == "ratio" else k != "tax" and cur[k] != v
    for name, change in steps(old, new, flow):
        moved = any(differ(k, v) for k, v in change.items()); cur.update(change)
        if not moved: continue
        nxt = calc(cur); d2 = arrive(cur["asof"], nxt["median"])
        out.append((name, round(nxt["p_deadline"] - val["p_deadline"], 2), shift(date, d2))); val, date = nxt, d2
    return out, val


# ── 장부 ──────────────────────────────────────────────
def read_ledger(path):
    if not os.path.exists(path): return []
    rows = [json.loads(s) for s in open(path, encoding="utf-8") if s.strip()]
    for a, b in zip(rows, rows[1:]):
        if b["input"]["asof"] <= a["input"]["asof"]: raise Stop("장부의 날짜 순서가 틀림")
    return rows


# ── 보이기(비율·비중은 찍지 않음) ───────────────────────────
def span(v): return "30년 넘음" if v is None else "%.1f년" % v
def when(asof, v):
    d = arrive(asof, v); return "—" if d is None else "%d년 %d월" % (d.year, d.month)
def move_p(v): return "그대로" if abs(v) < SAME_P else "%+.0f%%p" % v
def move_m(v): return "견줄 수 없음(30년 넘음)" if v is None else "그대로" if abs(v) < SAME_M else ("%.0f달 앞당김" if v > 0 else "%.0f달 늦어짐") % abs(v)


NAMES = {"now": "지금 그대로", "decided": "정한 길"}
def show(row):
    asof = row["input"]["asof"]; o = ["| 기준일 | 줄 | 예상 도달 기간 | 닿는 때 | 기한 안 도달 | 10년 안 | 지난달과 견줌 |", "|---|---|---|---|---|---|---|"]
    for k, name in NAMES.items():
        r = row["result"][k]; w = row["why"].get(k)
        why = "첫 값" if w is None else "; ".join("%s %s · %s" % (n, move_p(p), move_m(m)) for n, p, m in w) or "바뀐 것 없음"
        o.append("| %s | %s | %s | %s | %.0f%% | %.0f%% | %s |" % (asof, name, span(r["median"]), when(asof, r["median"]), r["p_deadline"], r["p10"], why))
    if row["input"]["tax"] is None: o.append("\n낼 세금 확인 필요: 이익이 난 상태면 실제보다 빠르게 나온 값이다.")
    return "\n".join(o)


def make_row(frame, x, prev, **kw):
    check(x); new = lines(x); res, why = {}, {}
    if prev and x["asof"] <= prev["input"]["asof"]: raise Stop("asof가 장부 마지막 날짜보다 뒤가 아님")
    for k in NAMES:
        calc = lambda y, k=k: numbers(frame, y, k, **kw)
        if prev: why[k], res[k] = explain(calc, lines(prev["input"])[k], new[k], x["flow"], prev["result"][k])
        else: res[k] = calc(new[k])
    return {"version": VERSION, "frame": {k: FRAME[k] for k in ("id", "mq", "ms")}, "input": x, "result": res, "why": why}


# ── 스스로 시험 ─────────────────────────────────────────
def selftest(live):
    ok = []
    def t(name, cond): ok.append(bool(cond)); print(("OK  " if cond else "실패 ") + name)
    def stops(fn):
        try: fn()
        except Stop: return True
        return False
    flat = lambda r, up=True, c=0.0: Frame(np.full(300, r), np.full(300, c), np.full(300, up))
    # 손으로 풀 수 있는 길: 날마다 g만큼 오르면 세금까지 넣어 며칠에 닿는지 따로 센다
    def by_hand(g, ratio, wd):
        v = b = 1.0; tk = 0.0; free = TAX_FREE / ratio
        for d in range(1, 252 * 30 + 1):
            v *= 1 + g
            if wd and d % 21 == 0: v -= wd; tk += wd
            tax = max(v - b + tk - free, 0) * TAX
            if d % 252 == 0: v -= tax; b = v; tk = 0; tax = 0
            if v - tax >= 1 / ratio: return d / 252
        return math.inf
    one = {"kind": "engine", "on": 1, "off": 1}; g = .001 - .002 / 252
    for ratio, wd in ((.5, 0), (.25, 0), (.25, .009 * .25)):
        t("고정 수익 길이 손셈과 같음 ratio=%s 출금=%s" % (ratio, wd), abs(simulate(flat(.001), one, ratio, wd, paths=3)[0] - by_hand(g, ratio, wd / ratio)) < 1e-9)
    l3 = 3 * .001 - 2 * .0001 - (.0095 + .01) / 252
    eng = {"kind": "engine", "on": 3, "off": 1}
    t("추세 위에서 3배, 첫날 갈아타는 비용", abs(simulate(flat(.001, True, .0001), eng, .5, 0, paths=2)[0] - by_hand(l3, .5 * .999, 0)) <= 1 / 252 + 1e-9)
    t("추세 아래에서는 1배와 같음", simulate(flat(.001, False), eng, .5, 0, paths=2)[0] == simulate(flat(.001), one, .5, 0, paths=2)[0])
    dn = Frame(np.r_[np.full(12, -.02), np.full(288, .002)], np.zeros(300), np.ones(300, bool))   # 3배면 한 번 반토막 난 뒤 오래 오름
    f = lambda **k: np.median(simulate(dn, dict(eng, **k), .05, 0, years=20, paths=400))
    t("끄는 선에 닿으면 다시 안 켜서 늦어지고, 안 닿으면 그대로", math.inf > f(stop_fraction=.5) == f(stop_fraction=.5, base=.05) > f() == f(stop_fraction=.01) and f(stop_fraction=.5, base=.02) < math.inf)
    t("꺼내면 늦어지고, 가까우면 빨라짐", by_hand(g, .25, .009) > by_hand(g, .25, 0) > by_hand(g, .5, 0))
    x = {"asof": "2026-12-21", "ratio": .3, "tax": 0.0, "flow": 0.0, "withdraw": .002, "now": {"kind": "hold", "basket": .8, "lev3": .1, "cash": .1}, "decided": eng, "decided_withdraw": 0, "source": "시험"}
    bad = [dict(x, ratio=1.2), dict(x, ratio=float("nan")), dict(x, ratio=True), dict(x, asof="2026-13-01"), dict(x, asof="2999-01-01"), dict(x, withdraw=.2), dict(x, 금액=1), dict(x, tax=.29999, ratio=.2), dict(x, flow=None), dict(x, source=" "), {k: v for k, v in x.items() if k != "now"}]
    t("이상한 입력 %d가지에서 멈춤" % len(bad), all(stops(lambda b=b: check(b)) for b in bad))
    fr = flat(.0005)
    badp = [{"kind": "x"}, {"kind": "engine", "on": 4, "off": 1}, {"kind": "engine", "on": 3}, dict(eng, 몫=1), dict(eng, stop=.1), dict(eng, stop_fraction=.4, base=3), {"kind": "hold", "basket": .5, "lev3": .1, "cash": .1}]
    t("이상한 방법 %d가지에서 멈춤" % len(badp), all(stops(lambda p=p: build(p, fr)) for p in badp))
    fz = Frame.load(live); kw = dict(paths=1500, seeds=(1, 2), years=30)
    a = make_row(fz, dict(x, asof="2026-11-30"), None, **kw)
    b = make_row(fz, dict(x, ratio=.4, flow=.05, withdraw=0.0, now=eng, asof="2026-12-21"), a, **kw)
    n = numbers(fz, lines(b["input"])["now"], "now", **kw)
    t("까닭을 하나씩 바꾼 끝값 = 바로 계산한 값", n == b["result"]["now"])
    t("까닭별 확률 변화의 합 = 전체 변화", abs(sum(p for _, p, _ in b["why"]["now"]) - (n["p_deadline"] - a["result"]["now"]["p_deadline"])) < .05 and len(b["why"]["now"]) == 5)
    st3 = dict(eng, stop_fraction=.4); a3 = make_row(fz, dict(x, asof="2026-11-30", decided=st3), None, **kw)
    names = lambda **k: {l: [w[0] for w in make_row(fz, dict(x, asof="2026-11-30", decided=st3, **k) | {"asof": "2026-12-01"}, a3, **kw)["why"][l]][1:] for l in NAMES}
    t("계좌만 움직이면 끄는 선이 있어도 까닭은 '운용 성적' 하나", all(names(ratio=v) == {"now": ["운용 성적(세금 뺀 값)"], "decided": ["운용 성적(세금 뺀 값)"]} for v in (.225, .375)))
    t("입금만으로 늘면 '넣고 꺼낸 돈' 하나, 성적으로 안 셈", names(ratio=.35, flow=.05) == {"now": ["넣고 꺼낸 돈"], "decided": ["넣고 꺼낸 돈"]})
    x5 = dict(x, asof="2026-11-30", decided=dict(st3, base=.3)); a5 = make_row(fz, x5, None, **kw)
    why = lambda p, **k: [w[0] for w in make_row(fz, dict(x5, **k) | {"asof": "2026-12-01"}, p, **kw)["why"]["decided"]][1:]
    t("켠 뒤 입금으로 기준이 올라도 '넣고 꺼낸 돈' 하나, 끄는 선 값을 바꿔야 '방법'", why(a5, ratio=.35, flow=.05, decided=dict(st3, base=.35)) == ["넣고 꺼낸 돈"] and why(a5, decided=dict(st3, stop_fraction=.5, base=.3)) == ["방법(규칙)"])
    t("처음 켜서 기준이 잡힌 것은 규칙이 바뀐 것이 아님", why(a3, ratio=.33, decided=dict(st3, base=.32)) == ["운용 성적(세금 뺀 값)"])
    a6 = make_row(fz, dict(x, asof="2026-11-30", tax=None), None, **kw)
    t("세금을 처음 적은 것은 성적이 아님, 둘 다 알면 성적에 넣음", why(a6, tax=.03, decided=eng) == ["세금 추정이 새로 생김(성과 아님)"] and why(a, tax=.03, decided=eng) == ["운용 성적(세금 뺀 값)"])
    t("비중만 흐르면 규칙이라고 안 부름", names(now=dict(x["now"], basket=.7, cash=.2))["now"] == ["든 것의 비중이 바뀜"])
    t("낼 세금만큼 가진 돈을 줄여 셈, 모르면 표에 적음", lines(dict(x, tax=.05))["now"]["ratio"] == .3 - .05 and "세금 확인 필요" in show(dict(a, input=dict(a["input"], tax=None))) and "세금 확인" not in show(a))
    a2 = json.loads(json.dumps(a)); a2["result"]["decided"]["p_deadline"] += 5
    c = make_row(fz, dict(x), a2, **kw)
    t("앞 값이 지금 틀과 다르면 '가정 바꿈'으로 따로 적음", c["why"]["decided"][0][0].startswith("가정 바꿈") and not any(w[0].startswith("가정") for w in c["why"]["now"]))
    t("지난달보다 앞선 날짜면 멈춤", stops(lambda: make_row(fz, dict(x, asof="2026-11-30"), a, **kw)))
    s = show(b); t("보이는 표에 비율·비중·출금 값이 없음", not any(v in s for v in ("0.3", "0.4", ".002", "0.8", "0.05", "ratio", "basket")))
    base = json.load(open(os.path.join(live, "inputs", "2026-12.json"), encoding="utf-8")); r = make_row(fz, base, None)["result"]
    print("   기준 회차:", r)
    t("마스터플랜 1절의 값과 맞음(4%·30년 넘음 / 21%·약 12년)", abs(r["now"]["p_deadline"] - 4.4) < 1 and r["now"]["median"] is None and abs(r["decided"]["p_deadline"] - 21.3) < 1.2 and abs(r["decided"]["median"] - 12.1) < .6)
    print("%d개 가운데 %d개 통과" % (len(ok), sum(ok))); return all(ok)


def main(argv=None):
    ap = argparse.ArgumentParser(description="매달 숫자 둘"); ap.add_argument("cmd", choices=("run", "selftest")); ap.add_argument("--live", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--input"); ap.add_argument("--save", action="store_true"); a = ap.parse_args(argv)
    try:
        if a.cmd == "selftest": return 0 if selftest(a.live) else 1
        if not a.input: raise Stop("--input이 필요함")
        x = json.load(open(os.path.join(a.live, a.input), encoding="utf-8")); path = os.path.join(a.live, "growth-numbers-ledger.jsonl"); rows = read_ledger(path)
        row = make_row(Frame.load(a.live), x, rows[-1] if rows else None); print(show(row))
        if a.save:
            with open(path, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print("장부에 적음: %d번째 줄" % (len(rows) + 1))
        return 0
    except (Stop, json.JSONDecodeError, FileNotFoundError) as e:
        print("멈춤:", e); return 2


if __name__ == "__main__": sys.exit(main())
