"""buy-joint-1223 참고 자료(시험 아님, 정답 아님): 하루에 매수가 두 종목 열리는 지어낸 계좌와 이틀 이어 보기.

실행: python -I docs/claude/buy-joint/scenarios.py <manage-us-stock-strategy 폴더의 절대 경로>
읽기만 한다. 모든 값은 TEST_ONLY(회사 계좌 아님). 네트워크·키움 호출 없음.
"""
import copy
import sys
from decimal import Decimal

ROOT = sys.argv[1]
sys.path[:0] = [ROOT + "/tests", ROOT + "/tests/fixtures/auto_core_t2", ROOT + "/scripts"]
import helpers  # noqa: E402
import test_auto_core_tickets as t  # noqa: E402

M6 = [("m6-relative-comparison-7stock-TEST.md", "MU PWR SOXL DELL NBIS PLTR")]
REAL = t.decide_module.evaluate_session


def two_buys(cash, holdings, other="DELL", amp=3.0, more=()):
    """MU(원래 자료)와 other가 같은 날 새 공식 사실로 열린다. more=("PWR",)이면 PWR까지 세 종목이 열린다."""
    s = t.Scenario(holdings=dict(holdings), cash=str(cash), extra_members=(other, *more))
    for code in more:  # 원래 자료에 가격·카드·실적 칸이 있는 종목(PWR)
        s.facts.append({**s.facts[0], "fact_id": code + "-F1", "symbol": code})
        s.policy["portfolio_exposure_policy"]["nominal_multipliers"].setdefault(code, 1)
    s.facts.append({**s.facts[0], "fact_id": other + "-F1", "symbol": other})
    static = [{"id": other + "-SE1", "e1_kind": "thesis", "strength": "strong", "direction": "+", "as_of": "2026-10-02",
               "source": "docs/claude/TEST_ONLY.md:1", "quote": "TEST_ONLY"}]
    s.bars[other] = helpers.bars(other, t.DAYS, helpers.zigzag(len(t.DAYS), 300, amp, 0.2))
    s.checks[other] = helpers.check(other, helpers.entry(other, static=static))
    s.earnings[other] = copy.deepcopy(s.earnings["MU"])
    return s


def run(scenario, put_off=(), **extra):
    """extra: gate1·input_block 같은 목록 인자는 덧붙인다."""
    def patched(**kwargs):
        kwargs["m6_docs"] = M6
        if put_off:
            kwargs["put_off_buys"] = frozenset(put_off)
        for name, value in extra.items():
            kwargs[name] = list(kwargs.get(name) or []) + value
        return REAL(**kwargs)
    t.decide_module.evaluate_session = patched
    try:
        return scenario.run()
    finally:
        t.decide_module.evaluate_session = REAL


def exposure(scenario, holdings, cash):
    review = helpers.s7_runner(policy_value=scenario.policy, days=t.CALENDAR_DAYS, evaluation_session=t.LAST,
                               holdings=holdings, cash=Decimal(str(cash)), closes=helpers.closes_of(scenario.bars),
                               earnings=scenario.earnings)([])
    return t.tk.s7_summary(review, t.LAST, None)["e"]


def show(ticket):
    return ticket["ticker"], ticket["qty"], ticket["reason"][-40:]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    three = run(two_buys(14000, {"SOXL": 60, "MU": 5, "DELL": 3}, more=("PWR",)))
    print("three", [show(x) for x in t.tickets_of(three, side="buy")],
          [row for row in three["planned"]["blocked"] if row["side"] == "buy"])
    for holdings, cash in (({"SOXL": 60, "MU": 5, "DELL": 3}, 14000), ({"SOXL": 90, "MU": 5, "DELL": 3}, 16000),
                           ({"SOXL": 30, "MU": 5, "DELL": 3}, 9000)):
        first = run(two_buys(cash, holdings))
        buys = t.tickets_of(first, side="buy")
        waiting = [row["symbol"] for row in first["planned"]["blocked"] if "ONE_BUY_PER_DAY" in row["reasons"]]
        print("day 1", holdings, cash, [show(x) for x in buys], "put off", waiting)
        if len(buys) != 1:
            continue
        ticket, price = buys[0], Decimal(str(buys[0]["ref"]["price"]))
        for name, filled in (("filled", ticket["qty"]), ("partial", ticket["qty"] // 2), ("not filled", 0)):
            after = {**holdings, ticket["ticker"]: holdings.get(ticket["ticker"], 0) + filled}
            left = Decimal(cash) - filled * price
            second = two_buys(round(left, 2), after)
            second.facts = []  # 둘째 날에는 새 사실이 없다(카드 근거만 남음)
            result = run(second, put_off=waiting)
            day2 = t.tickets_of(result, side="buy")
            both, rest = dict(after), left
            for x in day2:
                both[x["ticker"]] = both.get(x["ticker"], 0) + x["qty"]
                rest -= Decimal(str(x["ref"]["price"])) * x["qty"]
            print("  ", name, filled, "-> day 2", [show(x)[:2] for x in day2], "cash", round(left),
                  "E after both", exposure(second, both, rest))
