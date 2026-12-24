"""지수 엔진의 상태 계산(시제품 6판, 회사 코드 아님). 변경안 = docs/claude/engine-3x-proposal-2026-12-22.md 2절.

순수 함수만 있다. 파일·네트워크·키움을 쓰지 않고, 수량과 금액을 내지 않는다.
상태는 저장하지 않는다. 시작 기록 + 날마다의 사실(days)에서 시작일부터 다시 센다. 다만 이미 나온 월말 판정·멈춤·도달·팔기는 앞 결과 칸(records)에서 읽는다.
그날의 자료가 뒤에 빠져도 없던 일이 되지 않게 하려는 것이다(6판, 2026-12-24 따로 검사 M1). 자료가 온전하면 records가 있든 없든 답이 같다.

부르는 차례: ① month_verdicts 월말 판정 ② replay 산 적·끄는 선·목표(지난 날들)
③ standing 지금 서 있는 자리 = 관문과 새 매수 멈춤을 몰라도 정해지는 것(한도 예외). 노출 검토가 쓰고 JSON으로 남김
④ todo 오늘 할 일 = 노출 검토와 관문이 나온 뒤. 자동 코어가 씀. evaluate = ③ + ④
⑤ carry 계산이 실패한 날 앞 결과를 옮김

바꿀 수 있는 값(상품, 배수 상한, 평균 날 수, 끄는 주문, 기한, 끄는 선)은 모두 정책 구역 growth_engine에서 온다(clean_rules). 함수 안에 상품 이름이나 숫자를 적지 않는다.
시작 기록은 그때의 정책 값을 통째로 적어 둔다(start["rules"], 날짜와 함께). 계산은 정책이 아니라 이 기록의 값으로 한다. 정책이 기록과 다르면 '상태 모름'이라
새로 사지 않고, 팔 것은 옛 값대로 계속 알린다. 사장이 새 값을 확인하면(RULES_OK) 한 줄이 더 붙고, 앞날의 멈춤은 그날의 선으로 정해진 그대로 남는다.
"""
from decimal import Decimal, InvalidOperation
from statistics import stdev

SCHEMA = "growth-engine/v1"
RULES = {                       # 정책 구역의 모양. 시험에만 쓴다(회사 코드에는 두지 않는다)
    "boost": "TQQQ", "base": "QQQ",  # 추세 위에서 드는 것, 아래에서 드는 것
    "ceiling_total": 3.0,       # 추세 위에서 서 있을 때의 노출 상한
    "sma_sessions": 200,
    "near_average": 0.005,      # 월말 종가와 평균이 이만큼 안이면 '종가 확인 필요'
    "cash_left": 0.02,          # 이만큼 넘게 남은 현금은 '덜 삼'
    "freed_days": 5,            # 엔진이 판 돈을 base로 되돌릴 때 관문 예외를 주는 날 수
    "due_limit": 3,             # 할 일의 기한(거래일)
    "exit_order": "MOC",        # 추세 위 상품을 파는 주문
    "stop": 0.4,                # 끄는 선(켠 날 총자산의 몇 배). 없음이면 None
}
EXIT_WORDS = {"MOC": "종가에 무조건", "LOC3_THEN_MOC": "종가 지정가(3배 폭), 안 되면 다음 날 무조건", "LOC1": "종가 지정가"}
CONFIRMS = {"REARM_NEW_BASE", "THESIS_OK", "UNKNOWN_OK", "GOAL_OK"}
WORDS = {"BOOST_WITHOUT_START": "시작 기록 없이 3배를 들고 있음", "BOOST_UNPLANNED": "할 일에 없던 3배를 들고 있음", "LEDGER_MISSING": "보유 수량을 못 읽음",
         "HISTORY_SHORT": "종가 기간이 모자람", "CLOSE_MISSING": "종가가 빠짐", "NO_MONTH_END": "월말 자료 없음",
         "RULES_CHANGED": "설정값이 시작 기록과 다름, 사장 확인 필요", "SPLIT_SUSPECTED": "분할 의심, 팔기 전에 보유 수량부터 확인"}
NO_RECORDS = {"verdicts": {}, "halted": (), "goal": (), "near": (), "base": (), "ratios": {}, "exit_open": False}      # 앞 결과가 없을 때


def say(code):
    """알림에는 영문 까닭을 적지 않는다(알림 도구가 글자 묶음으로 줄을 지울 수 있다)."""
    return "시작 기록이 이상함" if code.startswith("START_") else WORDS.get(code.split(":")[0], "자료 이상")


def clean_rules(raw):
    """정책 구역(JSON) → 계산에 쓰는 값. 빠지거나 이상하면 기본값을 쓰지 않고 ValueError."""
    out = {}
    try:
        for k in ("boost", "base", "exit_order"): out[k] = raw[k]
        for k in ("sma_sessions", "freed_days", "due_limit"): out[k] = raw[k]
        for k in ("ceiling_total", "near_average", "cash_left"): out[k] = Decimal(str(raw[k]))
        out["stop"] = None if raw["stop"] is None else Decimal(str(raw["stop"]))
    except (KeyError, TypeError, InvalidOperation) as exc:
        raise ValueError("GROWTH_ENGINE_RULES:%s" % exc) from exc
    good = (all(isinstance(out[k], str) and out[k] for k in ("boost", "base")) and out["boost"] != out["base"] and out["exit_order"] in EXIT_WORDS
            and all(type(out[k]) is int and out[k] > 0 for k in ("sma_sessions", "freed_days", "due_limit"))
            and all(out[k].is_finite() for k in ("ceiling_total", "near_average", "cash_left")) and out["ceiling_total"] > 0
            and 0 <= out["near_average"] < 1 and 0 <= out["cash_left"] < 1 and (out["stop"] is None or out["stop"].is_finite() and 0 < out["stop"] < 1))
    if not good: raise ValueError("GROWTH_ENGINE_RULES")
    return out


def plain(rules):
    """JSON에 적는 모양."""
    return {k: str(v) if isinstance(v, Decimal) else v for k, v in rules.items()}


def rules_in_force(start, policy, session):
    """(오늘 쓰는 값, 문제). 시작 기록이 있으면 그 기록의 값. 상품은 기록 안에서 못 바꾼다(다 판 뒤 새 시작 기록으로만)."""
    policy = clean_rules(policy)
    if start is None or start_problems(start): return policy, []
    first = clean_rules(start["rules"][0]["values"])
    now = first
    for e in start["rules"]:
        v = clean_rules(e["values"])
        if e["date"] <= session and (v["boost"], v["base"]) == (first["boost"], first["base"]): now = v
    return now, [] if now == policy else ["RULES_CHANGED"]


def limit_pct(closes, times):
    """전날 종가에서 몇 %까지(비율만). 60일 하루 수익의 표준편차 x times. 61개가 안 되면 None."""
    c = [float(x) for x in closes[-61:]]
    if len(c) < 61 or min(c) <= 0: return None
    return int(1000 * times * stdev(b / a - 1 for a, b in zip(c, c[1:])) + 1e-9) / 10          # 좁은 쪽으로 버림(주문표와 같음)


def month_verdicts(closes, sessions, month_ends, through, rules):
    """[(월말, 'UP'|'DOWN'|None, 까닭, 평균에 가까운가)]. 종가가 평균보다 높으면 UP, 같으면 DOWN. 하루라도 빠지면 None."""
    size = rules["sma_sessions"]
    at = {s: i for i, s in enumerate(sessions)}
    out = []
    for end in month_ends:
        if end > through:
            break
        i = at.get(end)
        if i is None or i + 1 < size:
            out.append((end, None, "HISTORY_SHORT", False)); continue
        window = [closes.get(s) for s in sessions[i + 1 - size:i + 1]]
        if any(v is None or v <= 0 for v in window):
            out.append((end, None, "CLOSE_MISSING", False)); continue
        last, total = window[-1] * size, sum(window)
        out.append((end, "UP" if last > total else "DOWN", None, abs(last - total) <= total * rules["near_average"]))
    return out


def seen(verdict, records):
    """그 월말의 판정: 지금 잰 것, 못 재면 앞 결과에 적힌 것. 한 번도 못 쟀으면 None."""
    return verdict[1] or records["verdicts"].get(verdict[0])


def replay(start, days, verdicts, rules, records=NO_RECORDS):
    """시작일부터 하루씩. verdicts는 시작일 앞에서 마지막으로 잰 월말 판정부터 모두 넘긴다.
    days는 시작일이나 그 앞 거래일부터 빠짐없이: session, qty{종목: 분할 맞춘 수량}(못 읽으면 None), equity(확정 총자산 또는 None), deposit, tax_due(또는 None),
    allowed(그날 전 3세션 안의 가장 최근 정상 결과가 '3배'를 가리켰나. 없거나 못 읽으면 False).
    records = 앞 결과 칸들에 적힌 판정. 뒤에 자료가 빠져도 이미 나온 판정·멈춤·도달이 없던 일이 되지 않게 한다."""
    boost, base_etf = rules["boost"], rules["base"]
    s = {"ever": False, "direction": None, "unplanned": None, "halted": None, "goal": None, "goal_near": None, "ratio": None, "ratio_on": None, "base_on": None,
         "stop_unmeasured": False, "stopped_done": False, "freed": False, "mixed": False, "problems": []}
    dates = lambda kind: sorted(c["date"] for c in start.get("confirms", []) if c["kind"] == kind)
    goal_ok, rearm, unknown_ok = dates("GOAL_OK"), dates("REARM_NEW_BASE"), dates("UNKNOWN_OK")   # 휴장일에 적은 확인도 다음 날에 씀
    stops = [(e["date"], clean_rules(e["values"])["stop"]) for e in start["rules"]]                    # 끄는 선은 그날의 값으로 잰다. 뒤에 바꿔도 지난 멈춤이 안 풀린다
    known, vi, base, q, b, cut, missing, read = None, 0, None, 0, 0, None, None, False
    gap = start["date"] if days and days[0]["session"] > start["date"] else None                    # 앞부분을 모르면 산 적도 멈춤도 모른다
    blind = False                                     # 기준을 잡은 날의 총자산이 뒤에 빠져 기준을 모름
    def remember(day, eq):                            # 멈춤과 도달은 사장이 풀기 전에는 안 풀린다(그날 값을 다시 못 재거나 달라져도)
        if day >= start["date"]:
            for key in ("halted", "goal"):
                if day in records[key] and not s[key]: s[key] = day
            if day in records["near"] and eq is None: s["goal_near"] = day
    for n, d in enumerate(days):
        while vi < len(verdicts) and verdicts[vi][0] <= d["session"]:
            known, vi = seen(verdicts[vi], records) or known, vi + 1
        if d["qty"] is None:
            remember(d["session"], None)
            missing = d["session"]                    # 다음 날 수량이 나오면 그날 한꺼번에 센다
            if not read: gap = gap or d["session"]
            continue
        missing, read, was, was_b, was_alien = None, True, q, b, bool(s["unplanned"])
        q, b = d["qty"].get(boost, 0), d["qty"].get(base_etf, 0)
        if d["session"] < start["date"]:
            continue
        standing_boost = s["direction"] == boost
        # 산 것이 할 일에 있던 것인가
        if not q: s["direction"], s["unplanned"] = None, None
        elif not standing_boost and not s["unplanned"]:
            if d.get("allowed") and (q > was or not b): s["ever"], s["direction"] = True, boost
            elif q > was or not s["ever"]: s["unplanned"] = d["session"]
        if s["unplanned"] and any(s["unplanned"] <= c <= d["session"] for c in unknown_ok):
            s["ever"], s["direction"], s["unplanned"] = True, boost, None                           # 사장이 엔진 것으로 받아들임. 기준이 이미 있으면 그대로, 멈춤도 안 풀림
        if gap and any(gap <= c <= d["session"] for c in unknown_ok):
            gap = None
            if q or b: s["ever"], s["direction"] = True, boost if q else None
        if s["ever"] and (q < was or b < was_b): cut, s["mixed"] = n, was_alien
        if d.get("deposit"): s["mixed"] = True                                                      # 새로 넣은 돈(또는 할 일 없이 산 것을 판 돈)이 섞였다. 관문 예외가 없다
        # 끄는 선과 목표
        eq, stop = d["equity"], [v for day, v in stops if day <= d["session"]][-1]
        if base is not None and d.get("deposit"): base += d["deposit"]                              # 입금은 더하고 출금은 빼지 않는다(둘 다 일찍 멈추는 쪽)
        anew = s["ever"] and (base is None and not blind or bool(s["halted"]) and any(s["halted"] <= c <= d["session"] for c in rearm))     # 새 기준을 잡을 차례
        if anew and eq is None and d["session"] in records["base"]:
            base, s["halted"], blind = None, None, True                                             # 이날 잡았던 기준을 지금은 못 잰다. 다른 날을 기준으로 삼지 않는다
        if eq is not None and s["ever"]:
            if anew: base, s["halted"], s["base_on"], blind = eq, None, d["session"], False
            elif blind and d["session"] in records["ratios"]:                                       # 적힌 비율로 기준을 되살린다
                base, s["base_on"], blind = eq / Decimal(str(records["ratios"][d["session"]])), max(x for x in records["base"] if x <= d["session"]), False
            if not blind: s["ratio"], s["ratio_on"] = eq / base, d["session"]
            if not blind and stop is not None and s["ratio"] <= stop and not s["halted"]:
                s["halted"] = d["session"]
            if not s["goal"] and s["goal_near"] and any(s["goal_near"] <= c <= d["session"] for c in goal_ok): s["goal"] = d["session"]
            if not s["goal"] and eq >= start["goal"]:
                if d.get("tax_due") is None: s["goal_near"] = d["session"]
                elif eq - d["tax_due"] >= start["goal"]: s["goal"] = d["session"]
        remember(d["session"], eq)
        s["stop_unmeasured"] = bool(s["ever"] and (eq is None or blind) and not s["halted"] and stop is not None)
        if s["halted"] or s["goal"] or known == "DOWN": s["direction"] = None                       # 남은 찌꺼기로는 다시 3배가 되지 않는다
        if start.get("stopped") and d["session"] >= start["stopped"] and not q and b: s["stopped_done"] = True
    s["freed"] = cut is not None and not s["mixed"] and len(days) - 1 - cut < rules["freed_days"]
    s["ratio"] = None if s["ratio"] is None else round(float(s["ratio"]), 4)
    if missing or gap: s["problems"].append("LEDGER_MISSING:" + (missing or gap))
    if s["unplanned"]: s["problems"].append("BOOST_UNPLANNED:" + s["unplanned"])
    return s


def start_problems(start):
    if not isinstance(start, dict): return ["START_INVALID"]
    p = []
    if not isinstance(start.get("date"), str): p.append("START_DATE")
    if not isinstance(start.get("goal"), Decimal) or start["goal"] <= 0: p.append("START_GOAL")
    try:
        log = [(e["date"], clean_rules(e["values"])) for e in start["rules"]]
        if not log or not all(isinstance(a, str) for a, _ in log) or log != sorted(log, key=lambda e: e[0]) or not p and log[0][0] > start["date"]: raise ValueError
    except (KeyError, TypeError, ValueError): p.append("START_RULES")
    if any(not isinstance(c, dict) or c.get("kind") not in CONFIRMS or not isinstance(c.get("date"), str) for c in start.get("confirms", [])):
        p.append("START_CONFIRM")
    return p


def standing(*, start, days, verdicts, held, session, data_problems=(), policy, records=None):
    """policy = 정책 구역 그대로. verdicts는 rules_in_force의 sma_sessions로 만든 것.
    held = 마지막으로 확정된 보유 종목(이름만). 총자산이 미확정이어도 안다. 금액은 돌려주지 않는다."""
    rules, changed = rules_in_force(start, policy, session)
    boost = rules["boost"]
    has_boost, problems, s, confirms, stopped, paused = boost in held, list(data_problems) + changed, None, [], False, False
    records = records or NO_RECORDS
    known = next((seen(v, records) for v in reversed(verdicts) if seen(v, records)), None)     # 마지막으로 나온 판정(끄기에 씀)
    if start is not None:
        bad = start_problems(start)
        problems += bad
        if not bad:                       # 이상한 시작 기록은 있다는 것만 알고 안의 값은 쓰지 않는다
            s = replay(start, days, verdicts, rules, records); problems += s["problems"]
            confirms = [c for c in start.get("confirms", []) if c["date"] <= session]
            stopped, paused = bool(start.get("stopped")), bool(start.get("paused"))
    elif has_boost: problems.append("BOOST_WITHOUT_START")
    alien = has_boost and (s is None or not s["ever"] or bool(s["unplanned"]))     # 엔진이 사라고 한 것이 아닌 3배 = 예외 없음, 끄기만 알림
    ever = bool(s and s["ever"])
    # 시작 기록이나 장부를 못 읽는 날에는 앞에 나온 팔기를 거두지 않는다
    free = start is None and bool(verdicts) and verdicts[-1][1] == "UP" and not records["halted"] and not records["goal"]     # 기록 없이 든 것: 월말을 '위'로 다시 쟀으면 팔기를 거둔다
    lost = s is None and not free or bool(s) and any(p.startswith("LEDGER_MISSING") for p in s["problems"])
    off = bool(s and (s["halted"] or s["goal"])) or stopped or known == "DOWN" or lost and has_boost and records["exit_open"]
    riding = has_boost and not alien and s["direction"] == boost and not off
    apart = ever and not alien and not (stopped and s["stopped_done"] and not has_boost)
    return {"rules": plain(rules), "paused": paused, "present": start is not None, "replay": s, "problems": problems, "stopped": stopped, "ever": ever, "alien": alien, "off": off,
            "apart": apart, "riding": riding, "ceiling_total": float(rules["ceiling_total"]) if riding else None, "qqq_cap_exempt": apart,
            "verdicts": [list(v) for v in verdicts], "kept_verdict": seen(verdicts[-1], records) if verdicts and not verdicts[-1][1] else None, "thesis_ok_on": max((c["date"] for c in confirms if c["kind"] == "THESIS_OK"), default=None)}


def todo(at, today, prev=None):
    """at = standing 결과(JSON으로 적었다 읽은 것도 됨). today: session, held(보유 종목 이름), cash(비중. 총자산 미확정이면 None),
    gate(True/False/None. QQQ를 후보로, thesis_ok_on을 카드 수락 날짜 자리에 넣어 잰 것. QQQ 종가가 없으면 None),
    pauses(새 매수 멈춤 까닭. 매도 대금 대기와 노출 밴드 까닭은 뺀 것, 못 읽었으면 None).
    limit_pct(선택) = {종목: 전날 종가에서 몇 %까지}. 산 것은 위로, 판 것은 아래로. 글과 결과 칸에 비율로만 적는다.
    prev = 이 칸이 있는 가장 최근 앞 결과. 어제와 달라진 것(켜기를 거둠, 처음 멈춤)을 알리는 데만 쓴다."""
    rules = clean_rules(at["rules"])
    boost, base = rules["boost"], rules["base"]
    held, cash, gate, s = set(today["held"]), today["cash"], today["gate"], at["replay"]
    has_boost, has_base, others = boost in held, base in held, sorted(held - {boost, base})
    last = at["verdicts"][-1] if at["verdicts"] else (None, None, "NO_MONTH_END", False)
    present, problems, stopped, ever = at["present"], at["problems"], at["stopped"], at["ever"]
    halted, goal = (s["halted"], s["goal"]) if s else (None, None)
    blocked = [why for bad, why in (
        (not present, "시작 기록 없음"), (last[1] is None, "월말 판정 없음"), (last[1] == "DOWN", "월말 종가가 %d일 평균 아래" % rules["sma_sessions"]),
        (gate is None, "회복 관문을 못 잼"), (gate is False, "회복 관문 닫힘"), (today["pauses"] is None or today["pauses"], "새 매수 멈춤"), (at["paused"], "사장이 새로 사기를 멈춤"),
        (cash is None, "총자산 미확정"), (problems, "상태 모름"), (halted, "끄는 선에서 멈춤"), (goal, "목표 도달"), (stopped, "엔진 정지")) if bad]
    can, left = not blocked, cash is not None and cash > rules["cash_left"]
    # 못 잰 것 때문에 막힌 날은 현금을 QQQ로 옮기지 않는다(다음 날 풀리면 헛되이 두 번 사고판다). 끄는 까닭이 있으면 그대로 옮긴다
    unsure = not at["off"] and (bool(problems) or gate is None or last[1] is None or today["pauses"] is None)
    ask, sell, buy, idle = None, [], None, False

    if at["alien"]:                                    # 엔진이 시킨 것이 아닌 3배: 끄기만 알리고 QQQ는 지금 규칙대로
        state = "UNKNOWN"
        if at["off"]: ask, sell = base, [boost]
    elif not ever:
        state = "OFF" if not present or stopped else "UNKNOWN" if problems else "BOOST" if can else "WAIT"
        if can: ask, sell, buy = boost, others + ([base] if has_base else []), boost
    elif stopped and not at["apart"]: state = "OFF"
    elif at["riding"] or can:
        state = "BOOST" if not problems else "UNKNOWN"; ask = boost
        if can:
            sell = others + ([base] if has_base else [])
            buy = boost if sell or left or not has_boost else None
        elif left:                                     # 들고 가되 더 못 산다. 엔진이 방금 판 돈이면 QQQ로, 아니면 현금으로 기다림
            buy = base if s["freed"] and not unsure else None
            idle = buy is None
    else:
        ask, sell = base, [boost] if has_boost else []
        if cash is not None: buy = base if sell or not unsure and (not has_base or left and s["freed"]) else None
        idle = left and buy is None
        state = "OFF" if stopped else "HALTED" if halted else "GOAL" if goal else "UNKNOWN" if problems else "BASE" if has_base or has_boost else "SWITCHING"

    due, month_end = bool(sell or buy), any(v[0] == today["session"] for v in at["verdicts"])
    was, said = prev or {}, []
    pulled = boost in (was.get("buy"), was.get("pending_buy")) and buy != boost and not at["riding"]                           # 어제 알린 켜기를 오늘 거둠
    dropped = has_boost and was.get("target") == base and boost in was.get("sell_all", ()) and boost not in sell      # 앞서 알린 팔기를 오늘 거둠
    new = lambda name: due or month_end or was.get("state") != name
    near = bool(last[3]) if len(last) > 3 else False
    settled = not ask or ask in held and not sell                                                     # 할 일이 하루 비어도(총자산 미확정) 다 옮길 때까지 이어 센다
    due_day = due_count(was, today["session"], ask) if due or was.get("due_day") and was.get("target") == ask and not settled else 0
    pct = {k: v for k, v in (today.get("limit_pct") or {}).items() if v is not None and (k in sell and k != boost or k == buy)}
    loc = lambda k, sign: "(종가 지정가" + (", 전날 종가 %s%s%%까지)" % (sign, pct[k]) if k in pct else ")")
    if due:
        names = (["다른 종목(종가 지정가)"] if set(sell) - {boost, base} else []) + [x + ("(%s)" % EXIT_WORDS[rules["exit_order"]] if x == boost else loc(x, "-")) for x in sell if x in (boost, base)]   # 다른 종목의 이름은 안 적음
        said.append("할 일(주문 아님) " + " 뒤 ".join(x for x in ("·".join(names) + " 모두 팔기" if sell else "", buy + " 사기" + loc(buy, "+") + ("(새로 넣은 돈은 빼고)" if buy == base and s["mixed"] else "") if buy else "") if x))
        if due_day > 1: said[-1] += ", %d일째" % due_day + (" %d거래일 기한 지남" % rules["due_limit"] if due_day > rules["due_limit"] else "")
        if ask == base and buy is None and not at["alien"]: said.append(base + " 사기는 총자산이 확정된 뒤")
    if near and (due or month_end): said.append("월말 종가가 평균에 가까움, 종가 확인 필요")
    if pulled: said.append("켜기 거둠, %s를 사지 않음(%s)" % (boost, ", ".join(blocked)))
    if dropped: said.append("앞서 알린 %s 팔기를 거둠, 오늘 자료로는 들고 감" % boost)
    if problems: said.append("상태 모름: " + ", ".join(dict.fromkeys(say(p) for p in problems)))
    if halted and new("HALTED"): said.append("끄는 선에서 멈춤(%s), 다시 켤지는 사장 결정" % halted)
    if goal and new("GOAL"): said.append("목표 도달(%s), 배수를 끄고 다음 전략 결정" % goal)
    elif s and s["goal_near"] and not goal: said.append("목표 근처, 세금 확인 필요")
    if at["riding"] and s["stop_unmeasured"]: said.append("총자산 미확정이라 끄는 선을 못 잼")
    if idle and (at["riding"] or month_end or not has_base or not was.get("idle_cash")): said.append("남은 현금은 기다림")
    if present and last[1] is None and state != "OFF": said.append(
        "월말 종가를 다시 못 재서(%s) 앞서 나온 판정(%s)을 그대로 씀" % (say(last[2]), "위" if at["kept_verdict"] == "UP" else "아래") if at["kept_verdict"] else "월말 판정 없음(%s)" % say(last[2]))
    if state == "WAIT" and month_end: said.append("대기: " + ", ".join(blocked))
    return {"schema": SCHEMA, "session": today["session"], "fresh": True, "state": state, "target": ask, "sell_all": sell, "buy": buy, "switch_due": due,
            "blocked": blocked, "last_month_end": {"session": last[0], "verdict": last[1], "reason": last[2]}, "stop_ratio": s["ratio"] if s else None,
            "problems": problems, "idle_cash": idle, "due_day": due_day, "near_average": near, "ceiling_total": at["ceiling_total"], "measured_apart": at["apart"],
            "gate_exempt_buy": base if buy == base else None, "suppress_new_buys": at["apart"] or state == "BOOST", "qqq_cap_exempt": at["qqq_cap_exempt"],
            "line": "지수 엔진: " + " / ".join(said) if said else None, "limit_pct": pct, "holding_boost": has_boost, "pending_buy": None,
            # 다음 날의 records가 된다. 분할 의심(추세 위 상품)이나 분할 기록 이상인 날의 총자산은 수량이 틀렸을 수 있어 굳히지 않는다
            **{k: None if s is None or any(p.startswith("SPLIT_SUSPECTED:%s:" % boost) or p == "CORPORATE_ACTIONS_INVALID" for p in problems) else s[f]
               for k, f in (("halted_on", "halted"), ("goal_on", "goal"), ("goal_near_on", "goal_near"), ("base_on", "base_on"), ("ratio_on", "ratio_on"))},
            "names": {"boost": boost, "base": base, "exit": EXIT_WORDS[rules["exit_order"]], "due_limit": rules["due_limit"], "sma_sessions": rules["sma_sessions"]},
            "order_authority": False, "quantity_authority": "none", "execution_quantity": None}


def due_count(prev, session, target):
    """같은 할 일이 며칠째인가. 새 거래일이 아니면 올리지 않는다. 계산이 실패한 날이 끼어도 이어 센다."""
    if not prev.get("due_day") or prev.get("target") != target: return 1
    return prev["due_day"] + (prev.get("session") != session)


def carry(prev, session):
    """오늘 계산이 실패·보류·정지로 끝났을 때 옮긴다. prev = 이번 실행에서 이미 나온 칸, 없으면 이 칸이 있는 가장 최근 앞 결과.
    끄기(boost 팔기)만 남기고 사기와 예외는 모두 뺀다. 정책을 못 읽은 날에도 돌아야 하므로 이름과 글은 prev에 적힌 것만 쓴다.
    3배를 들고 있는데 오늘 판정이 안 나왔으면 그 말을 낸다(새 끄기 신호를 놓치지 않게 손으로 보라고)."""
    if not prev: return None
    n, said = prev["names"], []
    sell = [n["boost"]] if prev["target"] == n["base"] and n["boost"] in prev["sell_all"] else []
    day = due_count(prev, session, prev["target"]) if prev["due_day"] else 0
    if sell:
        late = ", %d일째" % day + (" %d거래일 기한 지남" % n["due_limit"] if day > n["due_limit"] else "") if day > 1 else ""
        said.append("할 일(주문 아님) %s(%s) 모두 팔기%s / 오늘 계산이 끝나지 않음" % (n["boost"], n["exit"], late) + (", %s는 아직 사지 않음" % n["base"] if prev["buy"] else ""))
    else:
        if prev["holding_boost"]: said.append("오늘 계산이 끝나지 않아 %s를 끌지 판정을 못 함, 월말이면 종가와 %d일 평균을 직접 확인" % (n["boost"], n["sma_sessions"]))
        if prev["buy"]: said.append("오늘 계산이 끝나지 않아 %s 사기를 미룸" % prev["buy"])
    return dict(prev, session=session, fresh=False, sell_all=sell, buy=None, switch_due=bool(sell), due_day=day, gate_exempt_buy=None, ceiling_total=None, qqq_cap_exempt=False, measured_apart=False,
                limit_pct={}, pending_buy=prev["buy"] or prev["pending_buy"], line="지수 엔진: " + " / ".join(said) if said else None)


def hold_over(prev, start):
    """새 거래일이 없는 날(휴장 다음 날) 앞 결과를 그대로 옮긴다. 그 사이 사장이 멈춤·정지를 적었거나 시작 기록을 못 읽으면 켜기만 거둔다."""
    if not prev or prev["buy"] != prev["names"]["boost"]: return prev
    if isinstance(start, dict) and not start_problems(start) and not start.get("paused") and not start.get("stopped"): return prev
    return dict(prev, target=prev["names"]["boost"] if prev["holding_boost"] else None, sell_all=[], buy=None, switch_due=False, due_day=0, limit_pct={}, pending_buy=None,
                line="지수 엔진: 켜기 거둠, %s를 사지 않음(시작 기록이 멈춤이거나 이상함)" % prev["names"]["boost"])


def records_of(cells, rules, since=""):
    """cells = 이 칸이 있는 앞 결과들, 실행일 차례(칸의 세션이 오늘 평가하는 세션과 같거나 앞선 것). 실패한 날 옮긴 칸도 넣는다."""
    out = {"verdicts": {}, "halted": set(), "goal": set(), "near": set(), "base": set(), "ratios": {}, "exit_open": False}
    for c in cells:
        n, m = c["names"], c["last_month_end"]
        if (n["base"], n["sma_sessions"]) == (rules["base"], rules["sma_sessions"]) and m["session"] and m["verdict"]: out["verdicts"][m["session"]] = m["verdict"]
        if n["boost"] != rules["boost"]: continue
        for key, name in (("halted", "halted_on"), ("goal", "goal_on"), ("near", "goal_near_on"), ("base", "base_on")):
            if c.get(name) and c[name] >= since: out[key].add(c[name])
        if c.get("ratio_on") and c["ratio_on"] >= since and c["stop_ratio"]: out["ratios"][c["ratio_on"]] = c["stop_ratio"]
        out["exit_open"] = c["target"] == n["base"] and n["boost"] in c["sell_all"]
    return out


def evaluate(*, start, days, verdicts, today, prev=None, policy, records=None):
    return todo(standing(start=start, days=days, verdicts=verdicts, held=today["held"], session=today["session"], data_problems=today.get("data_problems") or (), policy=policy, records=records), today, prev)
