"""지수 엔진 입력 쪽 고침(시제품, 회사 코드 아님). growth_engine_inputs.py에 옮길 것 셋: split_suspects · counted_as_of · build_days의 총자산과 수량.
held·snapshot_for·closing_equity·split_reconciliation_symbols·_split_quantity는 회사 코드(2cdd545)의 논리를 줄여 옮긴 것이라 옮기지 않는다."""
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction

SPLIT_MOVE_MINIMUM = Decimal("0.45")          # auto_core_bars.SPLIT_MOVE_MINIMUM을 그대로 씀
LATE_DAYS = 14                               # 분할 뒤 이 날수 안에만 "수량이 아직 안 왔다"고 본다. 그 뒤에도 같으면 진짜 수량이다(같은 날 판 경우 등)


def split_suspects(symbol, closes, sessions):
    """기록된 분할을 반영한 종가가 하루에 45% 넘게 움직인 날. 지수 상품은 스스로 이만큼 움직이지 않으므로 정수배가 아니어도 의심한다
    (3배 상품은 분할하는 날에도 3% 넘게 움직이는 날이 흔해, 정수배 ±3%만 보면 놓친다)."""
    known = [s for s in sessions if s in closes]
    return ["SPLIT_SUSPECTED:%s:%s" % (symbol, now) for before, now in zip(known, known[1:]) if abs(closes[now] / closes[before] - 1) >= SPLIT_MOVE_MINIMUM]


def counted_as_of(symbol, snapshot, snapshots, actions):
    """이 장부의 수량이 언제 것인가. 분할 시행일이나 그 뒤에 확정된 장부인데 수량이 시행일 앞 장부와 똑같으면, 증권사가 새 주식을 아직 안 넣은 것이라 앞 장부의 날짜로 본다.
    그러면 그날 총자산은 없음(못 잼)이 되고 수량은 비율대로 맞춰진다. 대조로 새 수량이 확정되거나 14일이 지나면 저절로 풀린다."""
    as_of = snapshot["as_of"]
    for action in actions:
        split_day = date.fromisoformat(action["effective_session"])
        if action["symbol"] == symbol and split_day <= date.fromisoformat(snapshot["as_of"]) <= split_day + timedelta(days=LATE_DAYS):
            before = snapshot_for(snapshots, (split_day - timedelta(days=1)).isoformat())
            if before and held(before).get(symbol) and held(before).get(symbol) == held(snapshot).get(symbol): as_of = min(as_of, before["as_of"])
    return as_of


def day_of(session, snapshots, closes, actions, through, names, reasons=(), skipped=()):
    """build_days에서 바뀌는 부분만: 총자산·까닭·수량. through = 오늘 평가하는 세션(그날까지 시행된 분할만 actions에 있다)."""
    snapshot = snapshot_for(snapshots, session)
    if snapshot is None: return {"session": session, "qty": None, "equity": None, "why": None}
    counted = {symbol: counted_as_of(symbol, snapshot, snapshots, actions) for symbol in held(snapshot)}
    late = [a["effective_session"] for a in actions if a["symbol"] in counted and counted[a["symbol"]] < a["effective_session"] <= snapshot["as_of"]]
    equity = None if late or session in skipped else closing_equity(snapshot, closes, session, actions)
    why = None if equity is not None else "HOLD" if session in skipped else "SPLIT:" + max(late) if late else next((r for r in reasons if r != "LINE_EVALUATION_ON_HOLD"), None)
    return {"session": session, "qty": {s: split_quantity(s, q, counted[s], actions, through) for s, q in held(snapshot).items() if s in names}, "equity": equity, "why": why}


# 아래는 회사 코드의 논리(옮기지 않음)
def held(snapshot): return {s: q for s, q in snapshot["holdings"].items() if q > 0}
def snapshot_for(snapshots, session):
    chosen = None
    for item in snapshots:
        if item["as_of"] <= session: chosen = item
    return chosen
def closing_equity(snapshot, closes, session, actions):
    if any(a["symbol"] in held(snapshot) and snapshot["as_of"] < a["effective_session"] <= session for a in actions): return None
    values = [closes.get(s, {}).get(session) for s in held(snapshot)]
    return None if None in values else sum((q * v for q, v in zip(held(snapshot).values(), values)), Decimal(snapshot["cash_usd"]))
def split_quantity(symbol, quantity, as_of, actions, through):
    value = Fraction(quantity)
    for a in actions:
        if a["symbol"] == symbol and as_of < a["effective_session"] <= through: value *= Fraction(a["new_shares"], a["old_shares"])
    return value
