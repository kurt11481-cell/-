"""buy-joint (user decision 2026-12-24): one buy ticket a day in the auto-core, the other buys wait for the next session.

c01-c20 of docs/claude/buy-joint-builder-prompt.md section 5 (the number is in the test name). Scenario tests call
evaluate_session on one evaluation session; Chain runs the real decide() on several mornings in a temporary folder.
test_t2rc_one_buy.py reads the same chains with the independent check. All inputs are synthetic (TEST_ONLY): no
network, no Kiwoom, nothing of the repository is written.
"""

from __future__ import annotations

import copy
import json
import sys
import unittest
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))

import test_auto_core_decide as decide_tests  # noqa: E402  (also puts scripts and fixtures on the path)
import test_auto_core_tickets as tickets_tests  # noqa: E402
from validation_common import load_json, validate_instance, write_json  # noqa: E402

tk = tickets_tests.tk
decide_module = tickets_tests.decide_module
helpers = tickets_tests.helpers
tickets_of, blocked_reasons = tickets_tests.tickets_of, tickets_tests.blocked_reasons
DAYS, LAST = tickets_tests.DAYS, tickets_tests.LAST
ORIGINAL_EVALUATE = decide_module.evaluate_session
ONE_BUY = "ONE_BUY_PER_DAY"
M6 = [("m6-relative-comparison-7stock-TEST.md", "MU PWR SOXL DELL AMD")]
NOTE = " \u00b7 오늘 매수는 1장만: {} 종목은 다음 거래일에 다시 계산"


# One evaluation session -------------------------------------------------------------------------

def static(symbol, count=1, *, strength="strong", kind="thesis", direction="+"):
    first = 1 if strength == "strong" else 51
    return [{"id": f"{symbol}-SE{first + index}", "e1_kind": kind, "strength": strength, "direction": direction,
             "as_of": "2026-10-02", "source": "docs/claude/TEST_ONLY.md:1", "quote": "TEST_ONLY"} for index in range(count)]


def buys_scenario(symbols=("DELL", "MU"), *, holdings=None, cash="14000", cards=None, prices=None, facts=True):
    """SOXL held and every symbol of `symbols` opened the same day by a new official fact (facts=False: no new fact).
    cards: {symbol: static evidence} (default: one strong row each); prices: {symbol: (start, amplitude, drift)}."""
    holdings = {"SOXL": 60, "MU": 5, "DELL": 3} if holdings is None else holdings
    scenario = tickets_tests.Scenario(holdings=dict(holdings), cash=str(cash),
                                      members=tuple(code for code in symbols))
    base_fact = scenario.facts[0]
    scenario.facts = [{**base_fact, "fact_id": f"{code}-F1", "symbol": code} for code in symbols] if facts else []
    for code in sorted(set(symbols) | (set(holdings) - {"SOXL"})):
        start, amplitude, drift = (prices or {}).get(code) or {"MU": (200, 3.0, 0.2)}.get(code, (300, 3.0, 0.2))
        scenario.bars[code] = helpers.bars(code, DAYS, helpers.zigzag(len(DAYS), start, amplitude, drift))
        scenario.checks[code] = helpers.check(code, helpers.entry(code, static=(cards or {}).get(code, static(code))))
        scenario.earnings[code] = copy.deepcopy(scenario.earnings["MU"])
        scenario.policy["portfolio_exposure_policy"]["nominal_multipliers"].setdefault(code, 1)
    return scenario


def run(scenario, *, put_off=(), **extra):
    """Scenario.run with other evaluate_session arguments (a list is added to the scenario's own)."""
    def patched(**kwargs):
        kwargs["m6_docs"] = M6
        if put_off:
            kwargs["put_off_buys"] = frozenset(put_off)
        for name, value in extra.items():
            kwargs[name] = [*(kwargs.get(name) or []), *value] if isinstance(value, list) else value
        return ORIGINAL_EVALUATE(**kwargs)
    with mock.patch.object(decide_module, "evaluate_session", patched):
        return scenario.run()


def no_rule():
    """The plan without the one-buy step (what the base code gives)."""
    return mock.patch.object(tk, "_one_buy", lambda ctx, tickets, blocked: tickets)


def plain(ticket):
    return {key: value for key, value in ticket.items() if key not in ("reason", "ticket_id")}


def buy_rows(planned):
    return [row for row in planned["blocked"] if row["side"] == "buy"]


def exposure_after(policy, days, session, holdings, cash, closes):
    review = helpers.s7_runner(policy_value=policy, days=days, evaluation_session=session, holdings=holdings,
                               cash=Decimal(str(cash)), closes=closes)([])
    return tk.s7_summary(review, session, None)["e"]


class OneDayTests(unittest.TestCase):
    def buys(self, result):
        return [ticket["ticker"] for ticket in tickets_of(result, side="buy")]

    def test_c01_one_buy_is_left_and_the_others_are_put_off(self):
        for symbols, waiting in ((("DELL", "MU"), ["MU"]), (("DELL", "MU", "PWR"), ["MU", "PWR"])):
            for hold in (True, False):
                with self.subTest(symbols=symbols, hold=hold):
                    result = run(buys_scenario(symbols), hold_range=hold)
                    with no_rule():
                        base = run(buys_scenario(symbols), hold_range=hold)
                    self.assertEqual(self.buys(base), list(symbols), base["planned"]["blocked"])
                    self.assertEqual(self.buys(result), ["DELL"])
                    ticket, before = tickets_of(result, "DELL", "buy")[0], tickets_of(base, "DELL", "buy")[0]
                    self.assertEqual(plain(ticket), plain(before))
                    self.assertEqual("hold" in ticket["priceCalc"], hold)
                    self.assertEqual(ticket["reason"], before["reason"] + NOTE.format("\u00b7".join(waiting)))
                    self.assertEqual(result["planned"]["blocked"], base["planned"]["blocked"] + [
                        {"symbol": code, "side": "buy", "reasons": [ONE_BUY]} for code in waiting])
                    self.assertEqual(result["planned"]["candidates"], base["planned"]["candidates"])
                    self.assertEqual(result["planned"]["no_action"], {"value": False, "reasons": []})
                    self.assertEqual(validate_instance(ticket, tickets_tests.TICKET_SCHEMA), [])
        self.assertIn(ONE_BUY, tk.ALLOWED_NO_TICKET)

    def test_c02_the_stronger_evidence_wins_over_the_code_and_the_amount(self):
        cards = {"MU": static("MU", 2)}
        scenario = lambda: buys_scenario(holdings={"SOXL": 60, "MU": 30}, cards=cards)  # noqa: E731
        with no_rule():
            base = {ticket["ticker"]: ticket for ticket in tickets_of(run(scenario()), side="buy")}
        self.assertEqual(sorted(base), ["DELL", "MU"])
        self.assertLess(base["MU"]["amount"], base["DELL"]["amount"])  # the data: later code and smaller amount
        result = run(scenario())
        strong = {code: len(result["evidence"][code]["buy"]["strong"]) for code in ("DELL", "MU")}
        self.assertEqual(strong, {"DELL": 2, "MU": 3})
        self.assertEqual(self.buys(result), ["MU"])
        self.assertEqual(blocked_reasons(result, "DELL", "buy"), [ONE_BUY])

    def test_c03_weak_kinds_break_a_tie_of_strong_evidence(self):
        cards = {"MU": static("MU") + static("MU", strength="weak", kind="valuation")}
        result = run(buys_scenario(cards=cards))
        view = {code: (len(result["evidence"][code]["buy"]["strong"]), len(result["evidence"][code]["buy"]["weak_kinds"]))
                for code in ("DELL", "MU")}
        self.assertEqual(view["DELL"][0], view["MU"][0])
        self.assertGreater(view["MU"][1], view["DELL"][1])
        self.assertEqual(self.buys(result), ["MU"])

    def test_c04_a_first_ticket_without_a_verified_hold_range_gives_way(self):
        real = tk.hold_range

        def unverified(ctx, ticket):
            hold = real(ctx, ticket)
            return {**hold, "status": "unverified", "reason": "TEST_ONLY"} if ticket["ticker"] == "DELL" else hold

        with mock.patch.object(tk, "hold_range", unverified):
            result = run(buys_scenario(), hold_range=True)
        self.assertEqual(blocked_reasons(result, "DELL", "buy"), ["HOLD_RANGE_UNVERIFIED"])
        self.assertEqual(self.buys(result), ["MU"], result["planned"]["blocked"])
        self.assertEqual(blocked_reasons(result, "MU", "buy"), [])
        self.assertNotIn("오늘 매수는 1장만", tickets_of(result, "MU", "buy")[0]["reason"])

    def test_c05_no_buy_or_one_buy_and_every_sell_are_as_before(self):
        soxx = helpers.zigzag(len(DAYS) - 1, 500, 2.0, 0.3) + [470.0]

        def sell():
            scenario = tickets_tests.Scenario(holdings={"SOXL": 120}, cash="300", soxx=soxx)
            scenario.bars["SOXL"] = helpers.bars("SOXL", DAYS, tickets_tests.falling_soxl())
            return scenario

        def sell_and_buys():
            scenario = buys_scenario(holdings={"SOXL": 40}, cash="30000")
            closes = helpers.zigzag(len(DAYS), 100, 1.0, 0.0)
            closes[-3:] = [97, 94, 90]
            scenario.bars["SOXL"] = helpers.bars("SOXL", DAYS, closes)
            scenario.checks["SOXL"] = helpers.check("SOXL", helpers.entry("SOXL", role="holding", action="EXIT"))
            return scenario

        for name, make, buys in (("none", lambda: buys_scenario(facts=False), 0), ("sell", sell, 0),
                                 ("one", lambda: buys_scenario(("MU",)), 1)):
            for hold in (True, False):
                with self.subTest(name=name, hold=hold):
                    result = run(make(), hold_range=hold)["planned"]
                    with no_rule():
                        base = run(make(), hold_range=hold)["planned"]
                    self.assertEqual(len([ticket for ticket in base["tickets"] if ticket["side"] == "buy"]), buys)
                    self.assertEqual(json.dumps(result, default=str), json.dumps(base, default=str))
        with no_rule():
            base = run(sell_and_buys(), hold_range=True)
        result = run(sell_and_buys(), hold_range=True)
        self.assertEqual([(t["ticker"], t["side"]) for t in base["planned"]["tickets"]],
                         [("SOXL", "sell"), ("DELL", "buy"), ("MU", "buy")])
        self.assertEqual([(t["ticker"], t["side"]) for t in result["planned"]["tickets"]], [("SOXL", "sell"), ("DELL", "buy")])
        self.assertEqual(json.dumps(tickets_of(result, side="sell"), default=str),
                         json.dumps(tickets_of(base, side="sell"), default=str))
        tickets = [{"ticker": "SOXL", "side": "sell"}, {"ticker": "MU", "side": "buy", "reason": "TEST_ONLY"}]
        self.assertIs(tk._one_buy({}, tickets, []), tickets)

    def test_c17_a_put_off_buy_without_new_evidence_gets_its_s7_target(self):
        without = run(buys_scenario(facts=False))
        self.assertEqual([item for item in without["proposal_results"] if item["symbol"] == "MU"], [])
        result = run(buys_scenario(facts=False), put_off=["MU"])
        self.assertFalse(result["evidence"]["MU"]["buy"]["new_basis_met"])
        self.assertIn({"symbol": "MU", "side": "buy", "trigger": ONE_BUY}, result["planned"]["candidates"])
        passing = [item["target_weight"] for item in result["proposal_results"]
                   if item["symbol"] == "MU" and item["status"] == "DISPLAY"]
        self.assertTrue(passing)
        self.assertEqual(tickets_of(result, "MU", "buy")[0]["gap"]["whole_target"], max(passing))

    def test_c17b_the_trigger_names_new_evidence_first_then_the_s7_add(self):
        fresh = run(buys_scenario(("MU",)), put_off=["MU"])
        self.assertIn({"symbol": "MU", "side": "buy", "trigger": "NEW_EVIDENCE"}, fresh["planned"]["candidates"])
        original = tk._circuit_inputs
        with mock.patch.object(tk, "_circuit_inputs", lambda ctx: (*original(ctx)[:2], {"MU"})):
            added = run(buys_scenario(facts=False), put_off=["MU"])
        self.assertIn({"symbol": "MU", "side": "buy", "trigger": "S7_ADD_RECOMMENDATION"}, added["planned"]["candidates"])

    def test_c19_the_cash_buffer_is_part_of_the_affordable_quantity(self):
        price = Decimal(str(tickets_of(run(buys_scenario(("MU",))), "MU", "buy")[0]["price"]))
        cash = price * 10 * Decimal("1.001")  # enough for 10 shares, not for 10 shares and the 0.25% margin
        ticket = tickets_of(run(buys_scenario(("MU",)), cash=cash), "MU", "buy")[0]
        self.assertEqual((ticket["qty"], ticket["gates"]["G4"]), (9, "cash_capped:9"))
        self.assertLessEqual(ticket["qty"] * price * Decimal("1.0025"), cash)

    def test_c20_two_sell_targets_use_the_lower_weight(self):
        for trim in (0.05, 0.9):
            with self.subTest(trim=trim):
                scenario = tickets_tests.Scenario(
                    holdings={"SOXL": 120}, cash="300", soxx=helpers.zigzag(len(DAYS) - 1, 500, 2.0, 0.3) + [470.0],
                    soxl_entry=helpers.entry("SOXL", role="holding", action="TRIM", trim=trim))
                scenario.bars["SOXL"] = helpers.bars("SOXL", DAYS, tickets_tests.falling_soxl())
                result = run(scenario)
                reduce_item = next(item for item in result["review"]["recommendations"]["reduce"] if item["symbol"] == "SOXL")
                self.assertTrue(0.05 < reduce_item["target_weight"] < 0.9)
                sell = next(item for item in result["planned"]["candidates"] if item["side"] == "sell")
                lower = min(trim, reduce_item["target_weight"])
                self.assertEqual(sell["target_weight"], lower)
                self.assertEqual(tickets_of(result, "SOXL", "sell")[0]["gap"]["target_weight"], lower)


# Several mornings through decide() ------------------------------------------------------------------

CHAIN_CALENDAR = helpers.sessions("2026-06-01", 104)
S1, S2, S3, S4 = CHAIN_CALENDAR[94:98]              # Friday 2026-10-09, Monday, Tuesday, Wednesday


def morning_of(session):
    """The KST day whose 07:45 run evaluates `session` when the next day has no session of its own before it."""
    return (date.fromisoformat(session) + timedelta(days=1)).isoformat()


class Chain(decide_tests.Env):
    """decide() on several mornings: every run writes its decision.json, the next one reads it. AMD, DELL and MU are
    watch members with an accepted card; DELL ranks before MU (code order at the same evidence)."""

    CLOSES = {"SOXL": (100, 2.0, 0.05), "SOXX": (500, 4.0, 0.3), "MU": (200, 3.0, 0.2), "DELL": (300, 3.0, 0.2),
              "AMD": (150, 2.0, 0.1)}

    def __init__(self, *, holidays=(), cards=None, closes=None, exit_soxl=False, **kwargs):
        super().__init__(members=("AMD", "DELL", "MU"), research=False, **kwargs)
        self.calendar = [day for day in CHAIN_CALENDAR if day not in holidays]
        self.session = None
        self.runs = []                              # run days, oldest first
        registry = load_json(self.registry)
        template = registry["symbols"]["MU"]
        for code in ("AMD", "DELL", "MU"):
            registry["symbols"][code] = {**template, "trigger_set": code[:2],
                                         "static_evidence": (cards or {}).get(code, static(code))}
        if exit_soxl:
            registry["symbols"]["SOXL"]["card_action"] = "EXIT"
        write_json(self.registry, registry)
        (self.docs / "m6-relative-comparison-7stock-TEST.md").write_text("MU SOXL DELL AMD", encoding="utf-8")
        self.closes = {}
        for code, shape in self.CLOSES.items():
            self.closes[code] = helpers.zigzag(len(self.calendar), *shape)
        for code, by_session in (closes or {}).items():
            for session, value in by_session.items():
                self.closes[code][self.calendar.index(session)] = value

    def day_bars(self, symbol):
        """The bars saved up to the evaluated session."""
        if symbol not in self.closes:
            return helpers.missing_bars(symbol)
        count = self.calendar.index(self.session) + 1
        return helpers.bars(symbol, self.calendar[:count], self.closes[symbol][:count])

    def closes_now(self):
        return helpers.closes_of({symbol: self.day_bars(symbol) for symbol in self.closes})

    def exposure_runner(self, output_directory, earnings, proposals):
        return {"review": helpers.s7_runner(
            policy_value=self.policy, days=self.calendar, evaluation_session=self.session, holdings=self.holdings,
            cash=self.cash, closes=self.closes_now(), earnings=earnings)(proposals), "path": None}

    def account(self, holdings, cash):
        self.holdings, self.cash = {code: count for code, count in holdings.items() if count}, Decimal(str(cash))

    def write_day(self, day, facts, fills):
        folder = self.output / day
        folder.mkdir(exist_ok=True)
        write_json(folder / "result.json", {"status": "OK"})
        write_json(folder / "reconcile.json", {"status": "OK", "fills": list(fills)})
        write_json(folder / "kiwoom_broker_snapshot.shadow.json", {
            "holdings": [{"ticker": symbol, "held_quantity": quantity} for symbol, quantity in self.holdings.items()],
            "cash": {"order_available_cash": float(self.cash), "foreign_currency_deposit": float(self.cash)}})
        write_json(self.state, {"holdings": dict(self.holdings), "available_cash_usd": float(self.cash)})
        (self.research_root / day).mkdir(parents=True, exist_ok=True)
        checked = {"status": "NOT_ANNOUNCED", "source_kind": "SEC_FILING", "source_url": "https://www.sec.gov/test",
                   "checked_at": f"{self.session}T16:40:00-04:00"}
        write_json(self.research_root / day / "research-record.json", {
            "schema_version": "auto-core-research-record-1.0", "record_day_kst": day, "evaluation_session": self.session,
            "written_at": (decide_tests._morning(day) - timedelta(minutes=50)).isoformat(), "writer": "TEST_ONLY",
            "earnings": {code: dict(checked) for code in ("AMD", "DELL", "MU")},
            "official_facts": [{"fact_id": f"{code}-{self.session}-{index}", "symbol": code, "direction": "+", "kind": "contract",
                                "card_trigger_ids": ["U2"], "event_session": self.session,
                                "announced_at": f"{self.session}T16:30:00-04:00", "source_kind": "SEC_FILING",
                                "source_url": "https://www.sec.gov/test", "criterion_a": True,
                                "root_thesis_damage": False, "summary_ko": "TEST_ONLY"}
                               for index, code in enumerate(facts)],
            "integrated_check_run": None, "order_authority": False, "quantity_authority": "none"})
        return folder

    def morning(self, day, *, session, facts=(), fills=(), rows=None, before=None, input_block=(), **overrides):
        """One 07:45 run on KST day `day` that evaluates `session`. facts: symbols with a new official fact; before:
        called with the day folder just before the run; input_block: added to decide's own (the index engine's way)."""
        self.session = session
        folder = self.write_day(day, facts, fills)
        if before is not None:
            before(folder)

        def patched(**kwargs):
            return ORIGINAL_EVALUATE(**{**kwargs, "input_block": [*(kwargs.get("input_block") or []), *input_block]})

        with mock.patch.object(decide_module, "evaluate_session", patched):
            decision = self.run(now=decide_tests._morning(day), clock=lambda: decide_tests._morning(day),
                                reader=decide_tests.FakeReader(fills=rows), bars_loader=lambda symbol, _: self.day_bars(symbol),
                                calendar_loader=lambda now: helpers.calendar(self.calendar), **overrides)
        self.runs.append(day)
        return decision

    def edit(self, day, change):
        """Change a written decision.json."""
        path = self.output / day / "decision.json"
        decision = load_json(path)
        change(decision)
        write_json(path, decision)
        return decision

    def waiting(self, session):
        """What the core opens again on the morning that evaluates `session` (put_off_buys on the files on disk)."""
        previous = [day for day in self.calendar if day < session][-1]
        return decide_module.put_off_buys(decide_module.previous_decisions(self.output, morning_of(session)), previous)


def opened(decision):
    return [item["symbol"] for item in decision["candidates"] if item["side"] == "buy"]


def bought(decision):
    return [ticket["ticker"] for ticket in decision["tickets"] if ticket["side"] == "buy"]


def reasons_of(decision, symbol):
    return [reason for row in decision["blocked"] if row["symbol"] == symbol and row["side"] == "buy" for reason in row["reasons"]]


def uncommitted(path, repo):
    """input_committed_check: the M6 document is not committed."""
    return (not path.name.startswith("m6-"), None)


def other_state(chain):
    """A morning on hold: the state file is not the broker's (G1)."""
    return lambda folder: write_json(chain.state, {"holdings": {**chain.holdings, "SOXL": 1},
                                                   "available_cash_usd": float(chain.cash)})


HOLDS = {"G1": {}, "G1 and an input document": {"input_committed_check": uncommitted},
         "G1 and the index engine": {"input_block": (decide_module.ENGINE_PAUSE,)}}
DAMAGED = {"no symbol": {"side": "buy", "reasons": [ONE_BUY]},
           "a number": {"symbol": 7, "side": "buy", "reasons": [ONE_BUY]},
           "reasons is a text": {"symbol": "MU", "side": "buy", "reasons": ONE_BUY},
           "a text row": f"MU buy {ONE_BUY}",
           "blocked is not a list": None}
GOOD_ROW = {"symbol": "DELL", "side": "buy", "reasons": [ONE_BUY]}


class ChainCase(unittest.TestCase):
    """The several-day cases c08-c16: case_*() runs one and returns (chain, [(evaluated session, waiting symbols)]). The
    independent check's test o08 reads the same files."""

    def chain(self, **kwargs) -> Chain:
        chain = Chain(**kwargs)
        self.addCleanup(chain.close)
        return chain

    def first(self, chain, **kwargs):
        """Saturday morning: DELL and MU have a new fact; DELL gets the ticket and MU waits."""
        decision = chain.morning(morning_of(S1), session=S1, facts=("DELL", "MU"), **kwargs)
        self.assertEqual((decision["status"], bought(decision)), ("OK", ["DELL"]), (decision["reasons"], decision["blocked"]))
        self.assertEqual(reasons_of(decision, "MU"), [ONE_BUY])
        return decision

    def assert_shut(self, decision, symbol="MU"):
        self.assertNotIn(symbol, bought(decision))
        self.assertNotIn(ONE_BUY, reasons_of(decision, symbol))

    def case_c08(self):
        chain = self.chain(cards={"MU": []})        # MU opened on the new fact alone
        self.first(chain)
        self.second = chain.morning(morning_of(S2), session=S2)
        return chain, [(S2, {"MU"}), (S3, set())]

    def case_c09(self):
        chain = self.chain(closes={"MU": {S2: 190.0}})  # MU's own -2 sigma60 day: its recovery gate opens an event
        self.first(chain)
        self.second = chain.morning(morning_of(S2), session=S2)
        return chain, [(S2, {"MU"}), (S3, set())]

    def case_c10(self):
        chain = self.chain()
        self.first(chain)                           # no run on Tuesday morning
        return chain, [(S3, set())]

    def case_c11(self, unreadable):
        chain = self.chain()
        self.first(chain)
        if unreadable:
            (chain.output / morning_of(S1) / "decision.json").write_text("{broken", encoding="utf-8")
        else:
            chain.edit(morning_of(S1), lambda item: item.update(status="FAIL", f6_ran=False, reasons=["TEST_ONLY"]))
        return chain, [(S2, set())]

    def case_c11b(self, name):
        chain = self.chain(exit_soxl=True, closes={"SOXL": {S1: 97.0, S2: 90.0}})
        chain.morning(morning_of(S1), session=S1, facts=("DELL", "MU"))
        row = DAMAGED[name]
        chain.edit(morning_of(S1), lambda item: item.update(
            blocked={"0": GOOD_ROW} if row is None else [row, GOOD_ROW]))
        return chain, [(S2, set() if row is None else {"DELL"})]

    def case_c12(self):
        chain = self.chain()
        decision = chain.morning(morning_of(S1), session=S1, facts=("DELL", "MU"), input_committed_check=uncommitted)
        self.assertEqual((bought(decision), opened(decision)), ([], ["DELL", "MU"]))
        self.assertTrue(all(reason.startswith("CORE_INPUT_UNCOMMITTED") for reason in reasons_of(decision, "MU")))
        return chain, [(S2, set())]

    def case_c13(self):
        chain = self.chain(holidays=(S2,))          # Monday is a U.S. holiday: Tuesday morning has no new session
        self.first(chain)
        self.quiet = chain.morning(morning_of(S2), session=S1)
        return chain, [(S3, {"MU"})]

    def case_c14(self, name):
        chain = self.chain()
        self.first(chain)
        self.hold = chain.morning(morning_of(S2), session=S2, before=other_state(chain), **HOLDS[name])
        return chain, [(S2, {"MU"}), (S3, {"MU"})]

    def case_c15(self):
        chain = self.chain(holidays=(S2,))
        self.first(chain)
        self.failed = chain.morning(morning_of(S2), session=S1, before=lambda folder: (folder / "result.json").unlink())
        return chain, [(S3, set())]

    def case_c16(self):
        chain = self.chain()
        self.first(chain)
        self.second = chain.morning(morning_of(S2), session=S2, facts=("AMD",))
        return chain, [(S2, {"MU"}), (S3, {"MU"})]

    def every_case(self):
        yield "c08", self.case_c08()
        yield "c09", self.case_c09()
        yield "c10", self.case_c10()
        for unreadable in (False, True):
            yield f"c11 unreadable={unreadable}", self.case_c11(unreadable)
        for name in DAMAGED:
            yield f"c11b {name}", self.case_c11b(name)
        yield "c12", self.case_c12()
        yield "c13", self.case_c13()
        for name in HOLDS:
            yield f"c14 {name}", self.case_c14(name)
        yield "c15", self.case_c15()
        yield "c16", self.case_c16()

    def assert_waiting(self, chain, expected):
        for session, symbols in expected:
            self.assertEqual(chain.waiting(session), symbols, session)


class SeveralDaysTests(ChainCase):
    def test_c06_the_waiting_buy_comes_the_next_day_on_what_is_left(self):
        start, cash = {"SOXL": 60, "MU": 5, "DELL": 3}, Decimal("14000")
        for share in (Decimal(1), Decimal("0.5"), Decimal(0)):
            with self.subTest(filled=str(share)):
                chain = self.chain(holdings=dict(start), cash=str(cash))
                ticket = self.first(chain)["tickets"][0]
                filled = int(ticket["qty"] * share)
                paid = Decimal(str(ticket["price"]))  # the worst price a LOC buy can fill at
                left = cash - filled * paid * Decimal("1.0025")
                chain.account({**start, "DELL": start["DELL"] + filled}, round(left, 2))
                row = helpers.fill_row("DELL", "매수", ordered=ticket["qty"], filled=filled, price=str(paid))
                fills = [{"ticker": "DELL", "side": "BUY", "quantity": filled, "session_date": S2}] if filled else []
                second = chain.morning(morning_of(S2), session=S2, fills=fills, rows={S2.replace("-", ""): [row]})
                self.assertEqual((second["status"], bought(second)), ("OK", ["MU"]), (second["reasons"], second["blocked"]))
                self.assertEqual(second["outcomes"][0]["filled_qty"], filled)
                other = next(item for item in second["tickets"] if item["side"] == "buy")
                need = other["qty"] * Decimal(str(other["price"])) * Decimal("1.0025")
                self.assertLessEqual(need, chain.cash)
                after = {**chain.holdings, "MU": start["MU"] + other["qty"]}
                close = Decimal(str(other["ref"]["price"]))
                exposure = exposure_after(chain.policy, chain.calendar, S2, after, chain.cash - other["qty"] * close,
                                          chain.closes_now())
                self.assertLessEqual(exposure, 1.55)

    def test_c06b_two_buys_of_one_day_would_have_used_the_same_money_twice(self):
        with no_rule():
            tickets = tickets_of(run(buys_scenario(), hold_range=True), side="buy")
        need = sum(ticket["qty"] * Decimal(str(ticket["price"])) for ticket in tickets) * Decimal("1.0025")
        self.assertEqual(len(tickets), 2)
        self.assertGreater(need, Decimal("14000"))  # the data of c06 and c01 does show the fault

    def test_c07_an_index_engine_day_ends_the_wait(self):
        result = run(buys_scenario(facts=False), put_off=["MU"], input_block=[decide_module.ENGINE_PAUSE])
        self.assertEqual(result["gate1"], [])
        self.assertEqual(tickets_of(result, side="buy"), [])
        self.assertEqual(blocked_reasons(result, "MU", "buy"), [decide_module.ENGINE_PAUSE])
        chain = self.chain()
        self.first(chain)
        second = chain.morning(morning_of(S2), session=S2, input_block=(decide_module.ENGINE_PAUSE,))
        self.assertEqual((second["status"], opened(second), bought(second)), ("OK", ["MU"], []))
        self.assert_shut(second)
        self.assert_waiting(chain, [(S2, {"MU"}), (S3, set())])

    def test_c08_evidence_that_no_longer_meets_the_basis_does_not_open(self):
        chain, expected = self.case_c08()
        self.assertEqual(self.second["status"], "OK", self.second["reasons"])
        self.assertFalse(self.second["evidence"]["MU"]["buy"]["basis_met"])
        self.assertNotIn("MU", opened(self.second))
        self.assert_shut(self.second)
        self.assert_waiting(chain, expected)

    def test_c09_a_closed_recovery_gate_blocks_and_ends_the_wait(self):
        chain, expected = self.case_c09()
        self.assertEqual(self.second["status"], "OK", self.second["reasons"])
        self.assertIn("MU", opened(self.second))
        self.assertTrue(any(reason.startswith("REQ5_RREC1") for reason in reasons_of(self.second, "MU")), self.second["blocked"])
        self.assert_shut(self.second)
        self.assert_waiting(chain, expected)

    def test_c10_an_older_decision_does_not_open(self):
        chain, expected = self.case_c10()
        self.assert_waiting(chain, expected)
        third = chain.morning(morning_of(S3), session=S3)
        self.assertNotIn("MU", opened(third))
        self.assert_shut(third)

    def test_c11_a_failed_or_unreadable_decision_does_not_open(self):
        for unreadable in (False, True):
            with self.subTest(unreadable=unreadable):
                chain, expected = self.case_c11(unreadable)
                self.assert_waiting(chain, expected)
                second = chain.morning(morning_of(S2), session=S2)
                # An unreadable record also loses the facts already seen, so Friday's fact counts as new again; that
                # morning is on hold (G0) and nothing is opened by the wait.
                self.assertNotIn(ONE_BUY, [item.get("trigger") for item in second["candidates"]])
                self.assertEqual("G0_PREVIOUS_DECISION_UNREADABLE" in second["reasons"], unreadable)
                self.assertEqual("MU" in opened(second), unreadable)
                self.assert_shut(second)

    def test_c11b_a_damaged_row_neither_opens_a_buy_nor_stops_the_sells(self):
        for name in DAMAGED:
            with self.subTest(name):
                chain, expected = self.case_c11b(name)
                self.assert_waiting(chain, expected)
                second = chain.morning(morning_of(S2), session=S2)
                self.assertEqual(second["status"], "OK", second["reasons"])
                self.assertEqual([ticket["ticker"] for ticket in second["tickets"] if ticket["side"] == "sell"], ["SOXL"])
                self.assertEqual(opened(second), sorted(expected[0][1]))
                self.assertEqual(bought(second), sorted(expected[0][1]))

    def test_c12_a_buy_blocked_for_another_reason_does_not_open(self):
        chain, expected = self.case_c12()
        self.assert_waiting(chain, expected)
        second = chain.morning(morning_of(S2), session=S2)
        self.assertEqual((opened(second), bought(second)), ([], []))

    def test_c13_a_day_without_a_new_session_keeps_the_wait(self):
        chain, expected = self.case_c13()
        self.assertEqual((self.quiet["no_new_session"], self.quiet["tickets"]), (True, []))
        self.assertEqual(self.quiet["blocked"], [{"symbol": "MU", "side": "buy", "reasons": [ONE_BUY]}])
        written = load_json(chain.output / morning_of(S2) / "decision.json")
        self.assertEqual(validate_instance(written, decide_module.DECISION_SCHEMA), [])
        self.assert_waiting(chain, expected)
        third = chain.morning(morning_of(S3), session=S3)
        self.assertEqual((third["status"], third["no_new_session"], bought(third)), ("OK", False, ["MU"]), third["blocked"])

    def test_c14_a_morning_on_hold_keeps_the_wait(self):
        for name in HOLDS:
            with self.subTest(name):
                chain, expected = self.case_c14(name)
                self.assertEqual((self.hold["status"], self.hold["tickets"]), ("HOLD", []))
                reasons = reasons_of(self.hold, "MU")
                self.assertIn("G1_STATE_NOT_EQUAL_BROKER", reasons)
                self.assertIn(ONE_BUY, reasons)
                self.assertEqual(len(reasons) > 2, name != "G1", reasons)
                self.assert_waiting(chain, expected)
                third = chain.morning(morning_of(S3), session=S3)
                self.assertEqual((third["status"], bought(third)), ("OK", ["MU"]), (third["reasons"], third["blocked"]))

    def test_c15_a_failed_day_without_a_new_session_ends_the_wait(self):
        chain, expected = self.case_c15()
        self.assertEqual((self.failed["reasons"], self.failed["evaluation_session"], self.failed["f6_ran"]),
                         (["T1_RESULT_MISSING"], None, False))
        self.assert_waiting(chain, expected)
        third = chain.morning(morning_of(S3), session=S3)
        self.assertNotIn("MU", opened(third))
        self.assert_shut(third)

    def test_c16_put_off_again_by_a_third_symbol_waits_once_more(self):
        chain, expected = self.case_c16()
        self.assertEqual(bought(self.second), ["AMD"], self.second["blocked"])
        self.assertEqual([row for row in self.second["blocked"] if row["symbol"] == "MU"],
                         [{"symbol": "MU", "side": "buy", "reasons": [ONE_BUY]}])
        self.assert_waiting(chain, expected)
        third = chain.morning(morning_of(S3), session=S3)
        self.assertEqual(bought(third), ["MU"], third["blocked"])

    def test_c18_the_order_line_names_the_waiting_buys_and_no_alert_does(self):
        chain = self.chain(decision_mode="apply")
        decision = self.first(chain)
        order = next(item for item in decision["dashboard"]["orders"] if item["side"] == "buy")
        self.assertTrue(order["reason"].endswith(NOTE.format("MU")), order["reason"])
        self.assertTrue(decision["alerts"])
        text = json.dumps(decision["alerts"], ensure_ascii=False)
        self.assertNotIn(ONE_BUY, text)
        self.assertNotIn("오늘 매수는 1장만", text)
        self.assertEqual(validate_instance(decision, decide_module.DECISION_SCHEMA), [])


if __name__ == "__main__":
    unittest.main()
