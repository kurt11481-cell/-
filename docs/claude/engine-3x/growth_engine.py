"""지수 엔진의 상태 계산(시제품 3판, 회사 코드 아님). 변경안 = docs/claude/engine-3x-proposal-2026-12-22.md 2절.

순수 함수만 있다. 파일·네트워크·키움을 쓰지 않고, 수량과 금액을 내지 않는다.
상태는 저장하지 않는다. 시작 기록 + 날마다의 사실(days)에서 시작일부터 다시 센다.

부르는 차례: ① month_verdicts 월말 판정 ② replay 산 적·끄는 선·목표(지난 날들)
③ standing 지금 서 있는 자리 = 관문과 새 매수 멈춤을 몰라도 정해지는 것(한도 예외). 노출 검토가 쓰고 JSON으로 남김
④ todo 오늘 할 일 = 노출 검토와 관문이 나온 뒤. 자동 코어가 씀. evaluate = ③ + ④
⑤ carry 계산이 실패한 날 앞 결과를 옮김
"""
from decimal import Decimal

SCHEMA = "growth-engine/v1"
BOOST, BASE = "TQQQ", "QQQ"
SMA_SESSIONS = 200
ENGINE_CEILING = 3.0
CASH_LEFT = Decimal("0.02")          # 이만큼 넘게 남은 현금은 '덜 삼'
FREED_DAYS = 5                       # 엔진이 판 돈을 QQQ로 되돌릴 때 관문 예외를 주는 날 수
CONFIRMS = {"REARM_NEW_BASE", "THESIS_OK", "UNKNOWN_OK", "GOAL_OK"}
WORDS = {"BOOST_WITHOUT_START": "시작 기록 없이 3배를 들고 있음", "BOOST_UNPLANNED": "할 일에 없던 3배를 들고 있음", "LEDGER_MISSING": "보유 수량을 못 읽음",
         "HISTORY_SHORT": "종가 기간이 모자람", "CLOSE_MISSING": "종가가 빠짐", "NO_MONTH_END": "월말 자료 없음"}


def say(code):
    """알림에는 영문 까닭을 적지 않는다(알림 도구가 글자 묶음으로 줄을 지울 수 있다)."""
    return "시작 기록이 이상함" if code.startswith("START_") else WORDS.get(code.split(":")[0], "자료 이상")


def month_verdicts(closes, sessions, month_ends, through):
    """[(월말, 'UP'|'DOWN'|None, 까닭)]. 종가가 200거래일 평균보다 높으면 UP, 같으면 DOWN. 하루라도 빠지면 None."""
    at = {s: i for i, s in enumerate(sessions)}
    out = []
    for end in month_ends:
        if end > through:
            break
        i = at.get(end)
        if i is None or i + 1 < SMA_SESSIONS:
            out.append((end, None, "HISTORY_SHORT")); continue
        window = [closes.get(s) for s in sessions[i + 1 - SMA_SESSIONS:i + 1]]
        if any(v is None or v <= 0 for v in window):
            out.append((end, None, "CLOSE_MISSING")); continue
        out.append((end, "UP" if window[-1] * SMA_SESSIONS > sum(window) else "DOWN", None))
    return out


def replay(start, days, verdicts):
    """시작일부터 하루씩. verdicts는 시작일 앞에서 마지막으로 잰 월말 판정부터 모두 넘긴다.
    days는 시작일이나 그 앞 거래일부터 빠짐없이: session, qty{종목: 분할 맞춘 수량}(못 읽으면 None), equity(확정 총자산 또는 None), deposit, tax_due(또는 None),
    allowed(그날 전 3세션 안의 가장 최근 정상 결과가 '3배'를 가리켰나. 없거나 못 읽으면 False)."""
    s = {"ever": False, "direction": None, "unplanned": None, "halted": None, "goal": None, "goal_near": None, "ratio": None,
         "stop_unmeasured": False, "stopped_done": False, "freed": False, "mixed": False, "problems": []}
    dates = lambda kind: sorted(c["date"] for c in start.get("confirms", []) if c["kind"] == kind)
    goal_ok, rearm, unknown_ok = dates("GOAL_OK"), dates("REARM_NEW_BASE"), dates("UNKNOWN_OK")   # 휴장일에 적은 확인도 다음 날에 씀
    known, vi, base, q, b, cut, missing, read = None, 0, None, 0, 0, None, None, False
    gap = start["date"] if days and days[0]["session"] > start["date"] else None                    # 앞부분을 모르면 산 적도 멈춤도 모른다
    for n, d in enumerate(days):
        while vi < len(verdicts) and verdicts[vi][0] <= d["session"]:
            known, vi = verdicts[vi][1] or known, vi + 1
        if d["qty"] is None:
            missing = d["session"]                    # 다음 날 수량이 나오면 그날 한꺼번에 센다
            if not read: gap = gap or d["session"]
            continue
        missing, read, was, was_b, was_alien = None, True, q, b, bool(s["unplanned"])
        q, b = d["qty"].get(BOOST, 0), d["qty"].get(BASE, 0)
        if d["session"] < start["date"]:
            continue
        standing_boost = s["direction"] == BOOST
        # 산 것이 할 일에 있던 것인가
        if not q: s["direction"], s["unplanned"] = None, None
        elif not standing_boost and not s["unplanned"]:
            if d.get("allowed") and (q > was or not b): s["ever"], s["direction"] = True, BOOST
            elif q > was or not s["ever"]: s["unplanned"] = d["session"]
        if s["unplanned"] and any(s["unplanned"] <= c <= d["session"] for c in unknown_ok):
            s["ever"], s["direction"], s["unplanned"] = True, BOOST, None                           # 사장이 엔진 것으로 받아들임. 기준이 이미 있으면 그대로, 멈춤도 안 풀림
        if gap and any(gap <= c <= d["session"] for c in unknown_ok):
            gap = None
            if q or b: s["ever"], s["direction"] = True, BOOST if q else None
        if s["ever"] and (q < was or b < was_b): cut, s["mixed"] = n, was_alien
        if d.get("deposit"): s["mixed"] = True                                                      # 새로 넣은 돈(또는 할 일 없이 산 것을 판 돈)이 섞였다. 관문 예외가 없다
        # 끄는 선과 목표
        eq = d["equity"]
        if base is not None and d.get("deposit"): base += d["deposit"]                              # 입금은 더하고 출금은 빼지 않는다(둘 다 일찍 멈추는 쪽)
        if eq is not None and s["ever"]:
            if base is None or s["halted"] and any(s["halted"] <= c <= d["session"] for c in rearm):
                base, s["halted"] = eq, None
            s["ratio"] = eq / base
            if start.get("stop") is not None and s["ratio"] <= start["stop"] and not s["halted"]:
                s["halted"] = d["session"]
            if not s["goal"] and s["goal_near"] and any(s["goal_near"] <= c <= d["session"] for c in goal_ok): s["goal"] = d["session"]
            if not s["goal"] and eq >= start["goal"]:
                if d.get("tax_due") is None: s["goal_near"] = d["session"]
                elif eq - d["tax_due"] >= start["goal"]: s["goal"] = d["session"]
        s["stop_unmeasured"] = bool(s["ever"] and eq is None and not s["halted"] and start.get("stop") is not None)
        if s["halted"] or s["goal"] or known == "DOWN": s["direction"] = None                       # 남은 찌꺼기로는 다시 3배가 되지 않는다
        if start.get("stopped") and d["session"] >= start["stopped"] and not q and b: s["stopped_done"] = True
    s["freed"] = cut is not None and not s["mixed"] and len(days) - 1 - cut < FREED_DAYS
    s["ratio"] = None if s["ratio"] is None else round(float(s["ratio"]), 4)
    if missing or gap: s["problems"].append("LEDGER_MISSING:" + (missing or gap))
    if s["unplanned"]: s["problems"].append("BOOST_UNPLANNED:" + s["unplanned"])
    return s


def start_problems(start):
    if not isinstance(start, dict): return ["START_INVALID"]
    p = []
    if not isinstance(start.get("date"), str): p.append("START_DATE")
    if not isinstance(start.get("goal"), Decimal) or start["goal"] <= 0: p.append("START_GOAL")
    stop = start.get("stop")
    if "stop" not in start or stop is not None and not (isinstance(stop, Decimal) and 0 < stop < 1): p.append("START_STOP")
    if any(not isinstance(c, dict) or c.get("kind") not in CONFIRMS or not isinstance(c.get("date"), str) for c in start.get("confirms", [])):
        p.append("START_CONFIRM")
    return p


def standing(*, start, days, verdicts, held, session, data_problems=()):
    """held = 마지막으로 확정된 보유 종목(이름만). 총자산이 미확정이어도 안다. 금액은 돌려주지 않는다."""
    has_boost, problems, s, confirms, stopped = BOOST in held, list(data_problems), None, [], False
    known = next((v[1] for v in reversed(verdicts) if v[1]), None)     # 마지막으로 잰 판정(끄기에 씀)
    if start is not None:
        bad = start_problems(start)
        problems += bad
        if not bad:                       # 이상한 시작 기록은 있다는 것만 알고 안의 값은 쓰지 않는다
            s = replay(start, days, verdicts); problems += s["problems"]
            confirms = [c for c in start.get("confirms", []) if c["date"] <= session]
            stopped = bool(start.get("stopped"))
    elif has_boost: problems.append("BOOST_WITHOUT_START")
    alien = has_boost and (s is None or not s["ever"] or bool(s["unplanned"]))     # 엔진이 사라고 한 것이 아닌 3배 = 예외 없음, 끄기만 알림
    ever = bool(s and s["ever"])
    off = bool(s and (s["halted"] or s["goal"])) or stopped or known == "DOWN"
    riding = has_boost and not alien and s["direction"] == BOOST and not off
    apart = ever and not alien and not (stopped and s["stopped_done"] and not has_boost)
    return {"present": start is not None, "replay": s, "problems": problems, "stopped": stopped, "ever": ever, "alien": alien, "off": off,
            "apart": apart, "riding": riding, "ceiling_total": ENGINE_CEILING if riding else None, "qqq_cap_exempt": apart,
            "verdicts": [list(v) for v in verdicts], "thesis_ok_on": max((c["date"] for c in confirms if c["kind"] == "THESIS_OK"), default=None)}


def todo(at, today, prev=None):
    """at = standing 결과(JSON으로 적었다 읽은 것도 됨). today: session, held(보유 종목 이름), cash(비중. 총자산 미확정이면 None),
    gate(True/False/None. QQQ를 후보로, thesis_ok_on을 카드 수락 날짜 자리에 넣어 잰 것. QQQ 종가가 없으면 None),
    pauses(새 매수 멈춤 까닭. 매도 대금 대기와 노출 밴드 까닭은 뺀 것, 못 읽었으면 None).
    prev = 이 칸이 있는 가장 최근 앞 결과. 어제와 달라진 것(켜기를 거둠, 처음 멈춤)을 알리는 데만 쓴다."""
    held, cash, gate, s = set(today["held"]), today["cash"], today["gate"], at["replay"]
    has_boost, has_base, others = BOOST in held, BASE in held, sorted(held - {BOOST, BASE})
    last = at["verdicts"][-1] if at["verdicts"] else (None, None, "NO_MONTH_END")
    present, problems, stopped, ever = at["present"], at["problems"], at["stopped"], at["ever"]
    halted, goal = (s["halted"], s["goal"]) if s else (None, None)
    blocked = [why for bad, why in (
        (not present, "시작 기록 없음"), (last[1] is None, "월말 판정 없음"), (last[1] == "DOWN", "월말 종가가 200일 평균 아래"),
        (gate is None, "회복 관문을 못 잼"), (gate is False, "회복 관문 닫힘"), (today["pauses"] is None or today["pauses"], "새 매수 멈춤"),
        (cash is None, "총자산 미확정"), (problems, "상태 모름"), (halted, "끄는 선에서 멈춤"), (goal, "목표 도달"), (stopped, "엔진 정지")) if bad]
    can, left = not blocked, cash is not None and cash > CASH_LEFT
    # 못 잰 것 때문에 막힌 날은 현금을 QQQ로 옮기지 않는다(다음 날 풀리면 헛되이 두 번 사고판다). 끄는 까닭이 있으면 그대로 옮긴다
    unsure = not at["off"] and (bool(problems) or gate is None or last[1] is None or today["pauses"] is None)
    ask, sell, buy, idle = None, [], None, False

    if at["alien"]:                                    # 엔진이 시킨 것이 아닌 3배: 끄기만 알리고 QQQ는 지금 규칙대로
        state = "UNKNOWN"
        if at["off"]: ask, sell = BASE, [BOOST]
    elif not ever:
        state = "OFF" if not present or stopped else "UNKNOWN" if problems else "BOOST" if can else "WAIT"
        if can: ask, sell, buy = BOOST, others + ([BASE] if has_base else []), BOOST
    elif stopped and not at["apart"]: state = "OFF"
    elif at["riding"] or can:
        state = "BOOST" if not problems else "UNKNOWN"; ask = BOOST
        if can:
            sell = others + ([BASE] if has_base else [])
            buy = BOOST if sell or left or not has_boost else None
        elif left:                                     # 들고 가되 더 못 산다. 엔진이 방금 판 돈이면 QQQ로, 아니면 현금으로 기다림
            buy = BASE if s["freed"] and not unsure else None
            idle = buy is None
    else:
        ask, sell = BASE, [BOOST] if has_boost else []
        if cash is not None: buy = BASE if sell or not unsure and (not has_base or left and s["freed"]) else None
        idle = left and buy is None
        state = "OFF" if stopped else "HALTED" if halted else "GOAL" if goal else "UNKNOWN" if problems else "BASE" if has_base or has_boost else "SWITCHING"

    due, month_end = bool(sell or buy), any(v[0] == today["session"] for v in at["verdicts"])
    was, said = prev or {}, []
    pulled = was.get("buy") == BOOST and buy != BOOST and not at["riding"]                           # 어제 알린 켜기를 오늘 거둠
    new = lambda name: due or month_end or was.get("state") != name
    if due:
        names = (["다른 종목"] if set(sell) - {BOOST, BASE} else []) + [x for x in sell if x in (BOOST, BASE)]      # 다른 종목의 이름은 안 적음
        said.append("할 일(주문 아님) " + " 뒤 ".join(x for x in ("·".join(names) + " 모두 팔기" if sell else "", buy + " 사기" + ("(새로 넣은 돈은 빼고)" if buy == BASE and s["mixed"] else "") if buy else "") if x))
        if ask == BASE and buy is None and not at["alien"]: said.append("QQQ 사기는 총자산이 확정된 뒤")
    if pulled: said.append("켜기 거둠, TQQQ를 사지 않음(%s)" % ", ".join(blocked))
    if problems: said.append("상태 모름: " + ", ".join(dict.fromkeys(say(p) for p in problems)))
    if halted and new("HALTED"): said.append("끄는 선에서 멈춤(%s), 다시 켤지는 사장 결정" % halted)
    if goal and new("GOAL"): said.append("목표 도달(%s), 배수를 끄고 다음 전략 결정" % goal)
    elif s and s["goal_near"] and not goal: said.append("목표 근처, 세금 확인 필요")
    if at["riding"] and s["stop_unmeasured"]: said.append("총자산 미확정이라 끄는 선을 못 잼")
    if idle and (at["riding"] or month_end or not has_base or not was.get("idle_cash")): said.append("남은 현금은 기다림")
    if present and last[1] is None and state != "OFF": said.append("월말 판정 없음(%s)" % say(last[2]))
    if state == "WAIT" and month_end: said.append("대기: " + ", ".join(blocked))
    return {"schema": SCHEMA, "session": today["session"], "fresh": True, "state": state, "target": ask, "sell_all": sell, "buy": buy, "switch_due": due,
            "blocked": blocked, "last_month_end": {"session": last[0], "verdict": last[1], "reason": last[2]}, "stop_ratio": s["ratio"] if s else None,
            "problems": problems, "idle_cash": idle, "ceiling_total": at["ceiling_total"], "measured_apart": at["apart"],
            "gate_exempt_buy": BASE if buy == BASE else None, "suppress_new_buys": at["apart"] or state == "BOOST", "qqq_cap_exempt": at["qqq_cap_exempt"],
            "line": "지수 엔진: " + " / ".join(said) if said else None,
            "order_authority": False, "quantity_authority": "none", "execution_quantity": None}


def carry(prev, session):
    """오늘 계산이 실패·보류·정지로 끝났을 때 옮긴다. prev = 이번 실행에서 이미 나온 칸, 없으면 이 칸이 있는 가장 최근 앞 결과.
    끄기(TQQQ 팔기)만 남기고 사기와 예외는 모두 뺀다."""
    if not prev: return None
    sell = [BOOST] if prev["target"] == BASE and BOOST in prev["sell_all"] else []
    return dict(prev, session=session, fresh=False, sell_all=sell, buy=None, switch_due=bool(sell), gate_exempt_buy=None, ceiling_total=None, qqq_cap_exempt=False, measured_apart=False,
                line="지수 엔진: 할 일(주문 아님) TQQQ 모두 팔기 / 오늘 계산이 끝나지 않음" + (", QQQ는 아직 사지 않음" if prev["buy"] else "") if sell
                else "지수 엔진: 오늘 계산이 끝나지 않아 %s 사기를 미룸" % prev["buy"] if prev["buy"] else None)


def evaluate(*, start, days, verdicts, today, prev=None):
    return todo(standing(start=start, days=days, verdicts=verdicts, held=today["held"], session=today["session"], data_problems=today.get("data_problems") or ()), today, prev)
