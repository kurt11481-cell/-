"""engine-3x tests 2-6, 9, 11, 13, 16, 17, 20 on the inputs module and the S7 review (docs/claude/engine-3x-builder-prompt.md).

Prices, holdings and start records are synthetic (TEST_ONLY) and written only to temporary folders, except RealCloseTests,
which reads the stored closes of the main repository (never writes there) and is skipped when they are not on this PC.
World is also used by test_growth_engine_decide.py.
"""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "manage-us-stock-strategy/scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(ROOT / "manage-us-stock-strategy/tests"))
sys.path.insert(0, str(ROOT / "manage-us-stock-strategy/tests/fixtures/auto_core_t2"))

import growth_engine  # noqa: E402
import growth_engine_inputs as inputs  # noqa: E402
import helpers  # noqa: E402
import portfolio_exposure as exposure  # noqa: E402
from test_portfolio_exposure_fail_closed import declaration  # noqa: E402
from validation_common import validate_instance, write_json  # noqa: E402

REVIEW_SCHEMA = ROOT / "manage-us-stock-strategy/schemas/portfolio-exposure-review.schema.json"
DAYS = helpers.sessions("2026-06-01", 95)           # month ends 06-30 07-31 08-31 09-30, last session 2026-10-09
CALENDAR_DAYS = helpers.sessions("2026-06-01", 100)
LAST = DAYS[-1]
SMA = 20                                            # the synthetic history is too short for 200
GOAL = "987654321"


def wave(first: float, last: float, times: float = 1.0, count: int = len(DAYS)) -> list[float]:
    """A straight move with small alternating days (volatility stays above zero)."""
    out = []
    for index in range(count):
        out.append(round((first + (last - first) * index / (count - 1)) * (1 + (0.002 if index % 2 else -0.002) * times), 4))
    return out


def test_policy(**changes) -> dict:
    policy = helpers.policy()
    policy["portfolio_exposure_policy"]["growth_engine"].update(
        {"sma_sessions": SMA, "fixed_closes_path": "fixed.json", "closes_sha256": inputs.closes_hash({}), **changes})
    return policy


test_policy.__test__ = False


class World:
    """A temporary folder with a start record, and an S7 review on a holdings history of confirmed snapshots."""

    def __init__(self, *, up: bool = True, history=None, policy=None, evaluation: str = LAST, days=DAYS,
                 calendar_days=CALENDAR_DAYS):
        self.days, self.calendar_days, count = list(days), list(calendar_days), len(days)
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.state = self.root / "portfolio_state.json"
        self.decisions = self.root / "auto-core"
        self.decisions.mkdir()
        self.policy = policy or test_policy()
        write_json(self.root / "fixed.json", {"symbol": "QQQ", "closes": {}})
        qqq = wave(400, 500, count=count) if up else wave(500, 400, count=count)
        tqqq = wave(80, 100, 3, count) if up else wave(110, 100, 3, count)
        self.bars = {
            "SOXL": helpers.bars("SOXL", self.days, helpers.zigzag(count, 100, 2.0, 0.05)),
            "SOXX": helpers.bars("SOXX", self.days, helpers.zigzag(count, 500, 6.0, 0.3)),
            "MU": helpers.bars("MU", self.days, helpers.zigzag(count, 200, 3.0, 0.2)),
            "QQQ": helpers.bars("QQQ", self.days, qqq),
            "TQQQ": helpers.bars("TQQQ", self.days, tqqq)}
        self.history = history or [(DAYS[-12], {"SOXL": 40}, "30000.00")]
        self.evaluation = evaluation
        self.actions = None
        self.unverified: dict = {}

    def close(self):
        self.temp.cleanup()

    # start record -----------------------------------------------------------------------------
    def start(self, day: str = DAYS[-8], *, rules=None, **fields):
        section = self.policy["portfolio_exposure_policy"]["growth_engine"]
        values = {key: section[key] for key in inputs.RULE_KEYS}
        write_json(inputs.start_path(self.state), {
            "date": day, "goal": GOAL, "confirms": [], "stopped": None, "paused": None,
            "rules": rules or [{"date": day, "values": values}], **fields})
        return self

    def asked(self, session: str, target: str = "TQQQ", **cell):
        """An earlier normal decision whose engine cell points at `target`, written on the day after `session`."""
        run_day = next(day for day in self.calendar_days if day > session)
        folder = self.decisions / run_day
        folder.mkdir(exist_ok=True)
        write_json(folder / "decision.json", {"growth_engine": {"session": session, "fresh": True, "target": target, **cell}})
        return self

    # review ------------------------------------------------------------------------------------
    def snapshots(self):
        return [{"as_of": day, "state_revision": index + 1, "holdings": dict(holdings), "cash_usd": cash,
                 "holdings_decreased": False, "from_ledger_entry": True,
                 "cash_flow_declaration": declaration([], None, period=(self.history[index - 1][0], day)) if index else None}
                for index, (day, holdings, cash) in enumerate(self.history)]

    def closes(self):
        return {symbol: {day: value for day, value in per_day.items() if day <= self.evaluation}
                for symbol, per_day in helpers.closes_of(self.bars).items()}

    def engine(self, start="FILE"):
        return inputs.review_inputs(
            section=exposure.exposure_config(self.policy)["growth_engine"],
            start=inputs.read_start(inputs.start_path(self.state)) if start == "FILE" else start,
            snapshots=self.snapshots(), closes=self.closes(), unverified=self.unverified,
            corporate_actions=self.actions or {"status": "MISSING", "actions": []}, calendar_sessions=self.calendar_days,
            evaluation_session=self.evaluation, repo_root=self.root, decisions_root=self.decisions)

    def review(self, *, engine="AUTO", proposals=None, earnings=None, journal=None, policy=None):
        first_day, _holdings, _cash = self.history[0]
        equity = exposure.closing_equity(self.snapshots()[0], self.closes(), first_day)[0]
        stamp = f"{self.evaluation}T21:00:00Z"
        return exposure.build_exposure_review(
            policy=policy or self.policy, evaluation_session=self.evaluation, calendar_sessions=self.calendar_days,
            snapshots=self.snapshots(), snapshot_reasons=[], closes=self.closes(), close_unverified=self.unverified,
            journal=journal or helpers.activation_journal(equity, first_day), earnings=earnings, proposals=proposals or [],
            inputs={"generated_at": stamp}, generated_at=stamp, corporate_actions=self.actions,
            engine=self.engine() if engine == "AUTO" else engine)


SOLD = (DAYS[-6], {}, "34000.00")
RIDING = [(DAYS[-12], {"SOXL": 40}, "30000.00"), SOLD, (DAYS[-5], {"TQQQ": 340}, "300.00")]


def riding(up: bool = True, **kwargs) -> World:
    """The engine asked for the boost product on DAYS[-7] and it was bought on DAYS[-5]. The verdict on 09-30 (before
    that purchase in calendar order) decides whether it stays."""
    return World(up=up, history=RIDING, **kwargs).start().asked(DAYS[-7])


class WorldCase(unittest.TestCase):
    def world(self, *args, **kwargs) -> World:
        world = World(*args, **kwargs)
        self.addCleanup(world.close)
        return world

    def riding(self, **kwargs) -> World:
        world = riding(**kwargs)
        self.addCleanup(world.close)
        return world

    def alerts_of(self, review):
        return review["band"]["state"], [item["symbol"] for item in review["recommendations"]["reduce"]], \
            [item["symbol"] for item in review["single_stock_cap"]["breaches"]], \
            [item["symbol"] for item in review["peak_reviews"]]


class OffTests(WorldCase):
    def test_no_record_and_no_boost_reads_nothing_and_changes_nothing(self):
        world = self.world()
        with mock.patch.object(inputs, "fixed_closes", side_effect=AssertionError("read")), \
                mock.patch.object(inputs, "allowed_sessions", side_effect=AssertionError("read")):
            self.assertIsNone(world.engine())
        review = world.review()
        self.assertNotIn("engine", review)
        without = copy.deepcopy(world.policy)
        del without["portfolio_exposure_policy"]["growth_engine"]
        self.assertIsNone(exposure.exposure_config(without)["growth_engine"])
        self.assertEqual(json.dumps(review, sort_keys=True), json.dumps(world.review(engine=None, policy=without), sort_keys=True))

    def test_waiting_adds_only_the_engine_cell(self):
        world = self.world(up=False).start()
        review = world.review()
        off = world.review(engine=None)
        cell = review.pop("engine")
        review.pop("review_id"), off.pop("review_id")
        self.assertEqual(review, off)
        self.assertFalse(cell["ever"] or cell["apart"] or cell["qqq_cap_exempt"])
        self.assertEqual(cell["verdicts"][-1][:2], ["2026-09-30", "DOWN"])


class ReviewTests(WorldCase):
    def test_riding_is_not_reduced_or_reported(self):
        world = self.riding()
        review = world.review(proposals=[{"kind": "new_buy_within_band", "symbol": "SOXL", "target_weight": 0.05}])
        self.assertEqual(validate_instance(review, REVIEW_SCHEMA), [])
        self.assertTrue(review["engine"]["riding"], review["engine"])
        self.assertEqual(self.alerts_of(review), ("ENGINE_BOOST", [], [], []))
        self.assertFalse(review["pauses"]["new_buy_recommendations"]["paused"])
        self.assertEqual(review["recommendations"]["add"], [])
        self.assertEqual(review["recommendations"]["proposals"][0]["status"], "OMITTED")
        self.assertIn("PROJECTED_EXPOSURE_ABOVE_TARGET", review["recommendations"]["proposals"][0]["reasons"])
        self.assertEqual(review["engine"]["exposure_outside"], 0.0)
        off = world.review(engine=None)
        self.assertEqual(off["band"]["state"], "HARD_CEILING")
        self.assertEqual(review["exposure"], off["exposure"])  # E itself is not hidden

    def test_total_over_the_ceiling_and_outside_over_the_band(self):
        world = self.riding(policy=test_policy(ceiling_total=2.5))
        self.assertEqual(world.review()["band"]["state"], "HARD_CEILING")
        history = RIDING[:2] + [(DAYS[-5], {"TQQQ": 100, "SOXL": 230}, "10.00")]
        world = World(history=history).start().asked(DAYS[-7])
        self.addCleanup(world.close)
        review = world.review()
        self.assertTrue(review["engine"]["riding"])
        self.assertIn(review["band"]["state"], ("ABOVE_BAND", "HARD_CEILING"))
        self.assertEqual([item["symbol"] for item in review["recommendations"]["reduce"]], ["SOXL"])
        self.assertGreater(review["engine"]["exposure_outside"], 1.85)

    def test_boost_not_asked_for_gets_no_exemption(self):
        cases = {"no start record": World(history=RIDING), "not on the to-do": World(history=RIDING).start(),
                 "held before the start": World(history=[(DAYS[-12], {"TQQQ": 340}, "300.00")]).start(),
                 "asked for the base product": World(history=RIDING).start().asked(DAYS[-7], "QQQ"),
                 "asked too long ago": World(history=RIDING).start(DAYS[-10]).asked(DAYS[-9])}
        for name, world in cases.items():
            self.addCleanup(world.close)
            with self.subTest(name):
                review, off = world.review(), world.review(engine=None)
                self.assertTrue(review["engine"]["alien"])
                self.assertFalse(review["engine"]["apart"] or review["engine"]["qqq_cap_exempt"])
                self.assertIsNone(review["engine"]["ceiling_total"])
                self.assertEqual(self.alerts_of(review), self.alerts_of(off))
                self.assertEqual(review["pauses"], off["pauses"])

    def test_a_removed_decision_file_makes_the_purchase_unplanned(self):
        world = self.riding()
        self.assertFalse(world.review()["engine"]["alien"])
        for path in world.decisions.glob("*/decision.json"):
            path.unlink()
        self.assertTrue(world.review()["engine"]["alien"])

    def test_base_product_is_exempt_from_the_cap_only_for_the_engine(self):
        history = RIDING + [(DAYS[-3], {}, "34000.00"), (DAYS[-2], {"QQQ": 82}, "900.00")]
        world = World(up=False, history=history).start(DAYS[-8]).asked(DAYS[-7])
        self.addCleanup(world.close)
        review, off = world.review(), world.review(engine=None)
        self.assertTrue(review["engine"]["apart"] and review["engine"]["qqq_cap_exempt"])
        self.assertEqual([item["symbol"] for item in review["single_stock_cap"]["breaches"]], [])
        self.assertEqual([item["symbol"] for item in off["single_stock_cap"]["breaches"]], ["QQQ"])
        self.assertNotIn("QQQ", exposure.exposure_config(world.policy)["cap_exempt"])

    def test_peak_items_leave_but_their_data_reasons_stay(self):
        world = self.riding()
        closes = world.bars["TQQQ"]["raw"]["sessions"]
        for day in DAYS[-4:]:
            closes[day]["close"] = Decimal("60")
        world.unverified = {"TQQQ": {DAYS[-2]: ["TEST_ONLY"]}}
        review, off = world.review(), world.review(engine=None)
        self.assertNotIn("TQQQ", [item["symbol"] for item in review["peak_reviews"]])
        self.assertIn("TQQQ", [item["symbol"] for item in off["peak_reviews"]])

        def reasons(value):
            return next(item for item in value["fail_closed"]["triggers"] if item["id"] == "required_price_missing")["reasons"]
        self.assertEqual(reasons(review), reasons(off))

    def test_pause_reasons_leave_out_only_the_sale_wait_and_the_band(self):
        names = {name: [] for name in exposure.FAIL_CLOSED_TRIGGERS}
        first = next(iter(names))
        names[first] = ["SALE_PROCEEDS_PENDING_CASH_CONFIRMATION", "LINE_EVALUATION_ON_HOLD", "OTHER"]
        waiting = exposure.engine_pause_reasons(names, {"cash_flow": {"hold_active": False}}, ["L2"])
        self.assertEqual(waiting, [f"{first}:OTHER", "REVIEW_LINE_OPEN:L2"])
        self.assertEqual(waiting, exposure.engine_pause_reasons(names, {"cash_flow": None}, ["L2"]))
        self.assertEqual(len(exposure.engine_pause_reasons(names, {"cash_flow": {"hold_active": True}}, [])), 3)

    def test_the_day_after_the_sale_does_not_pause_and_is_measured_later(self):
        world = World(history=RIDING[:2], evaluation=DAYS[-6]).start().asked(DAYS[-7])
        self.addCleanup(world.close)
        snapshots = world.snapshots()
        snapshots[1]["holdings_decreased"] = True
        with mock.patch.object(world, "snapshots", return_value=snapshots):
            review = world.review()
        self.assertEqual(review["review_lines"]["status"], "HELD")
        self.assertEqual(review["engine"]["pause_reasons"], [])
        self.assertTrue(review["pauses"]["new_buy_recommendations"]["paused"])  # today's rule for everything else stays

    def test_a_held_review_line_pauses_the_engine(self):
        world = self.world(history=[(DAYS[-12], {"SOXL": 40}, "30000.00")]).start()
        journal = helpers.activation_journal(Decimal(100000), DAYS[-12])
        self.assertIn("REVIEW_LINE_OPEN:L2", world.review(journal=journal)["engine"]["pause_reasons"])

    def test_no_amount_or_quantity_in_the_cell(self):
        for world in (self.riding(), self.riding(up=False), self.world().start()):
            text = json.dumps(world.review()["engine"])
            self.assertNotIn(GOAL, text)
            self.assertNotRegex(text, r"equity|cash_usd|quantity|qty|\b340\b|34\d\d\d")


class DaysTests(WorldCase):
    LINES = {"revalued_sessions": [], "skipped_sessions": [], "evaluated_through": LAST, "cash_flow": None}

    def days(self, world, **lines):
        return {day["session"]: day for day in world.engine()["days_of"]({**self.LINES, **lines})}

    def test_from_the_session_before_the_start_without_a_gap(self):
        days = self.days(self.riding())
        self.assertEqual(list(days), DAYS[-9:])
        self.assertEqual([days[day]["qty"] for day in DAYS[-7:-4]], [{}, {}, {"TQQQ": 340}])
        self.assertEqual([day for day in days if days[day]["allowed"]], [DAYS[-5], DAYS[-6 + 2]])
        self.assertTrue(all(day["tax_due"] is None for day in days.values()))

    def test_equity_of_held_later_and_revalued_sessions(self):
        world = self.riding()
        held = self.days(world, skipped_sessions=[DAYS[-6]], evaluated_through=DAYS[-3])
        self.assertIsNone(held[DAYS[-6]]["equity"])
        self.assertIsNone(held[DAYS[-2]]["equity"])
        self.assertIsNotNone(held[DAYS[-3]]["equity"])
        later = self.days(world, skipped_sessions=[DAYS[-6]],
                          revalued_sessions=[{"session": DAYS[-6], "closing_equity_usd": "12345.67"}])
        self.assertEqual(later[DAYS[-6]]["equity"], Decimal("12345.67"))
        self.assertTrue(all(day["equity"] is None for day in self.days(world, evaluated_through=None).values()))

    def test_a_value_that_arrives_later_is_judged_on_its_own_day(self):
        world = self.riding()
        engine = world.engine()

        def halted(**lines):
            days = engine["days_of"]({**self.LINES, **lines})
            return growth_engine.replay(engine["start"], days, engine["verdicts"], growth_engine.clean_rules(engine["section"]))["halted"]
        day = DAYS[-4]
        self.assertIsNone(halted(skipped_sessions=[day]))
        self.assertEqual(halted(skipped_sessions=[day], revalued_sessions=[{"session": day, "closing_equity_usd": "9000"}]), day)

    def test_only_positive_cash_flows_are_deposits(self):
        days = self.days(self.riding(), cash_flow={"adjustments": [
            {"effective_date": DAYS[-4], "amount_usd": "500"}, {"effective_date": DAYS[-3], "amount_usd": "-700"}]})
        self.assertEqual([day for day in days if days[day]["deposit"]], [DAYS[-4]])
        self.assertEqual(days[DAYS[-4]]["deposit"], 500)

    def test_a_split_is_not_a_purchase(self):
        world = self.riding()
        split = {"symbol": "TQQQ", "effective_session": DAYS[-3], "new_shares": 2, "old_shares": 1}
        world.actions = {"status": "OK", "actions": [split]}
        self.assertEqual({days["qty"].get("TQQQ") for day, days in self.days(world).items() if day >= DAYS[-5]}, {680})
        world.history = RIDING + [(DAYS[-3], {"TQQQ": 680}, "300.00")]
        self.assertEqual({days["qty"].get("TQQQ") for day, days in self.days(world).items() if day >= DAYS[-5]}, {680})
        self.assertEqual(inputs._split_quantity("QQQ", 5, DAYS[-5], [split], LAST), Fraction(5))


class AllowedTests(WorldCase):
    def allowed(self, world, session):
        return inputs.allowed_sessions([session], DAYS, world.decisions, "TQQQ")[session]

    def test_the_latest_normal_result_of_the_three_sessions_before_decides(self):
        world = self.world()
        self.assertFalse(self.allowed(world, LAST))
        world.asked(DAYS[-5])
        self.assertFalse(self.allowed(world, LAST))     # four sessions before
        world.asked(DAYS[-4])
        self.assertTrue(self.allowed(world, LAST))
        world.asked(DAYS[-3], "QQQ")
        self.assertFalse(self.allowed(world, LAST))     # a later normal result wins
        world.asked(DAYS[-2], "TQQQ", fresh=False)
        self.assertFalse(self.allowed(world, LAST))     # a carried result is not a normal one
        world.asked(LAST)
        self.assertFalse(self.allowed(world, LAST))     # the day's own result came after the close
        world.asked(DAYS[-2])
        self.assertTrue(self.allowed(world, LAST))
        (world.decisions / LAST / "decision.json").write_text("{broken", encoding="utf-8")
        self.assertFalse(self.allowed(world, LAST))     # unreadable: back to the QQQ result

    def test_the_later_run_of_the_same_session_counts(self):
        """Two runs judge one session after a U.S. holiday; the second may have withdrawn the purchase (or the exit)."""
        for first, second in (("TQQQ", None), (None, "TQQQ")):
            world = self.world()
            for run_day, target in (("2026-10-06", first), ("2026-10-07", second)):
                (world.decisions / run_day).mkdir()
                write_json(world.decisions / run_day / "decision.json",
                           {"growth_engine": {"session": "2026-10-05", "fresh": True, "target": target}})
            self.assertEqual(self.allowed(world, "2026-10-07"), second == "TQQQ")

    def test_nothing_is_read_on_a_day_without_the_boost_product(self):
        world = self.world().start()
        with mock.patch.object(inputs, "load_json", side_effect=AssertionError("read")), \
                mock.patch.object(inputs, "fixed_closes", return_value=({}, None)):
            world.engine()


class VerdictTests(WorldCase):
    def test_starts_from_the_last_verdict_measured_before_the_start(self):
        world = self.world().start(DAYS[-3])
        self.assertEqual([item[0] for item in world.engine()["verdicts"]], ["2026-09-30"])
        world.start("2026-08-20")
        self.assertEqual([item[0] for item in world.engine()["verdicts"]], ["2026-07-31", "2026-08-31", "2026-09-30"])

    def test_calendar_month_end_and_the_last_calendar_day(self):
        self.assertEqual(inputs.month_ends(["2026-11-27", "2026-11-30", "2026-12-01", "2026-12-31"]), ["2026-11-30"])

    def problems(self, world):
        engine = world.engine()
        return engine["data_problems"], engine["verdicts"][-1][1:3]

    def test_missing_unverified_and_mismatched_closes_give_no_verdict(self):
        world = self.world().start()
        del world.bars["QQQ"]["raw"]["sessions"]["2026-09-15"]
        self.assertEqual(self.problems(world), ([], (None, "CLOSE_MISSING")))
        closes = {"2026-09-15": "470"}
        write_json(world.root / "fixed.json", {"symbol": "QQQ", "closes": closes})
        self.assertEqual(self.problems(world), (["FIXED_CLOSES_MISMATCH"], (None, "CLOSE_MISSING")))
        section = world.policy["portfolio_exposure_policy"]["growth_engine"]
        section["closes_sha256"] = inputs.closes_hash(closes)
        self.assertEqual(self.problems(world), ([], ("UP", None)))
        world.unverified = {"QQQ": {"2026-09-16": ["TEST_ONLY"]}}
        self.assertEqual(self.problems(world), ([], (None, "CLOSE_MISSING")))
        (world.root / "fixed.json").unlink()
        self.assertEqual(self.problems(world)[0], ["FIXED_CLOSES_UNREADABLE"])

    def test_the_stored_close_comes_before_the_fixed_one(self):
        world = self.world().start()
        closes = {day: "9999" for day in DAYS}
        world.policy["portfolio_exposure_policy"]["growth_engine"]["closes_sha256"] = inputs.closes_hash(closes)
        write_json(world.root / "fixed.json", {"symbol": "QQQ", "closes": closes})
        self.assertEqual(self.problems(world), ([], ("UP", None)))

    def test_evaluation_close_split_suspicion_and_invalid_record_are_problems(self):
        world = self.world().start()
        world.bars["QQQ"]["raw"]["sessions"][LAST]["close"] = Decimal("250")
        self.assertEqual(self.problems(world)[0], [f"SPLIT_SUSPECTED:QQQ:{LAST}"])
        del world.bars["QQQ"]["raw"]["sessions"][LAST]
        self.assertEqual(self.problems(world)[0], ["CLOSE_MISSING:QQQ"])
        world.actions = {"status": "INVALID", "actions": [], "errors": ["x"], "sha256": None}
        self.assertEqual(self.problems(world), (["CORPORATE_ACTIONS_INVALID", "CLOSE_MISSING:QQQ"], (None, "CLOSE_MISSING")))

    def test_a_recorded_split_moves_the_fixed_closes_too(self):
        world = self.world().start()
        effective = "2026-09-21"
        stored = world.bars["QQQ"]["raw"]["sessions"]
        fixed = {}
        for day in DAYS:
            if day >= effective:
                stored[day]["close"] /= 2
            else:
                fixed[day] = format(stored.pop(day)["close"], "f")
        write_json(world.root / "fixed.json", {"symbol": "QQQ", "closes": fixed})
        world.policy["portfolio_exposure_policy"]["growth_engine"]["closes_sha256"] = inputs.closes_hash(fixed)
        world.actions = {"status": "OK", "actions": [
            {"symbol": "QQQ", "effective_session": effective, "new_shares": 2, "old_shares": 1}]}
        self.assertEqual(self.problems(world), ([], ("UP", None)))


class StartRecordTests(WorldCase):
    def test_broken_records_are_unknown_and_never_switch_on(self):
        path = inputs.start_path(self.world().state)
        for text in ("{", "[]", "{}", json.dumps({"date": DAYS[-8], "rules": [], "confirms": "x"}),
                     json.dumps({"date": "2026-9-1", "goal": GOAL, "rules": []}), json.dumps({"rules": [1], "confirms": [2]}),
                     json.dumps({"date": DAYS[-8], "goal": "NaN", "rules": [], "stopped": "later"})):
            world = self.world()
            path = inputs.start_path(world.state)
            path.write_text(text, encoding="utf-8")
            with self.subTest(text):
                cell = world.review()["engine"]
                self.assertTrue(cell["problems"] and cell["problems"][0].startswith("START_"), cell["problems"])
                self.assertFalse(cell["ever"] or cell["apart"])

    def command(self, world, name, *, answer=inputs.CONFIRM_WORD, today=LAST, holdings=None, **kwargs):
        write_json(world.state, {"holdings": holdings or {}})
        write_json(world.root / "policy.json", world.policy)
        said = []
        done = inputs.execute(name, path=inputs.start_path(world.state), policy_path=world.root / "policy.json",
                              state_path=world.state, today=today, ask=lambda _text: answer, out=said.append, **kwargs)
        return done, "\n".join(said)

    def record(self, world):
        return json.loads(inputs.start_path(world.state).read_text(encoding="utf-8"))

    def test_commands_write_only_after_the_typed_word_and_never_print_the_goal(self):
        world = self.world()
        path = inputs.start_path(world.state)
        done, said = self.command(world, "start", goal=GOAL, answer="y")
        self.assertFalse(done or path.exists())
        everything = [said]
        for name, kwargs in (("start", {"goal": GOAL}), ("show", {}), ("confirm", {"kind": "GOAL_OK"}), ("pause", {}),
                             ("resume", {}), ("stop", {}), ("show", {})):
            done, said = self.command(world, name, **kwargs)
            self.assertEqual(done, name != "show", name)
            everything.append(said)
        self.assertNotIn(GOAL, "".join(everything))
        record = self.record(world)
        self.assertEqual(record["goal"], GOAL)
        self.assertEqual((record["stopped"], record["paused"], record["confirms"]), (LAST, None, [{"kind": "GOAL_OK", "date": LAST}]))
        self.assertEqual(growth_engine.start_problems(inputs.read_start(path)), [])
        self.assertEqual([item.name for item in path.parent.glob("*.tmp")], [])

    def test_refusals(self):
        world = self.world()
        for name, kwargs in (("confirm", {"kind": "GOAL_OK"}), ("pause", {}), ("stop", {}), ("start", {"goal": "0"}),
                             ("start", {"goal": "x"})):
            with self.subTest(name), self.assertRaises(inputs.CommandRefused):
                self.command(world, name, **kwargs)
        self.command(world, "start", goal=GOAL)
        for name, kwargs in (("start", {"goal": GOAL}), ("resume", {}), ("confirm", {"kind": "X"}), ("confirm", {"kind": "RULES_OK"})):
            with self.subTest(name), self.assertRaises(inputs.CommandRefused):
                self.command(world, name, **kwargs)
        self.command(world, "stop")
        with self.assertRaises(inputs.CommandRefused):
            self.command(world, "start", goal=GOAL, holdings={"TQQQ": 1})
        self.assertTrue(self.command(world, "start", goal=GOAL, holdings={"QQQ": 1})[0])
        self.assertEqual(len(self.record(world)["ended"]), 1)

    def test_rules_ok_copies_the_new_values_but_not_new_products(self):
        world = self.world()
        self.command(world, "start", goal=GOAL, today=DAYS[-8])
        section = world.policy["portfolio_exposure_policy"]["growth_engine"]
        section["stop"] = 0.3
        self.assertEqual(world.review()["engine"]["problems"], ["RULES_CHANGED"])
        self.command(world, "confirm", kind="RULES_OK")
        record = self.record(world)
        self.assertEqual([(item["date"], item["values"]["stop"]) for item in record["rules"]], [(DAYS[-8], 0.4), (LAST, 0.3)])
        self.assertEqual(record["confirms"], [])
        self.assertEqual(world.review()["engine"]["problems"], [])
        section["boost"] = "SOXL"
        with self.assertRaisesRegex(inputs.CommandRefused, "다 판 뒤 새 시작 기록으로"):
            self.command(world, "confirm", kind="RULES_OK")

    def test_the_command_line_needs_a_person_at_the_terminal(self):
        with mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: False)), \
                mock.patch.object(inputs, "execute", side_effect=AssertionError("ran")), mock.patch("builtins.print"):
            self.assertEqual(inputs.main(["stop"]), 2)


class PolicyTests(WorldCase):
    def test_a_missing_or_odd_value_is_an_error_never_a_default(self):
        for key in (*inputs.RULE_KEYS, "boost_needs_gate", "fixed_closes_path", "closes_sha256", "order_authority",
                    "quantity_authority", "execution_quantity"):
            policy = helpers.policy()
            del policy["portfolio_exposure_policy"]["growth_engine"][key]
            with self.subTest(key), self.assertRaises(exposure.ExposureError):
                exposure.exposure_config(policy)
        for changes in ({"boost": "NOPE"}, {"boost": "MU"}, {"base": "TQQQ"}, {"ceiling_total": 0}, {"ceiling_total": -1},
                        {"exit_order": "MARKET"}, {"boost_needs_gate": "no"}, {"stop": 40}, {"order_authority": True},
                        {"quantity_authority": "auto"}, {"execution_quantity": 1}):
            with self.subTest(str(changes)), self.assertRaises(exposure.ExposureError):
                exposure.exposure_config(test_policy(**changes))
        for changes in ({"stop": None}, {"boost_needs_gate": True}, {"exit_order": "LOC1"}, {"exit_order": "LOC3_THEN_MOC"}):
            self.assertIsNotNone(exposure.exposure_config(test_policy(**changes))["growth_engine"])

    def test_the_company_policy(self):
        section = exposure.exposure_config(helpers.policy())["growth_engine"]
        self.assertEqual({key: section[key] for key in inputs.RULE_KEYS}, {
            "boost": "TQQQ", "base": "QQQ", "ceiling_total": 3.0, "sma_sessions": 200, "near_average": 0.005, "cash_left": 0.02,
            "freed_days": 5, "due_limit": 3, "exit_order": "MOC", "stop": 0.4})
        self.assertIs(section["boost_needs_gate"], False)
        closes, problem = inputs.fixed_closes(section, "QQQ", ROOT)
        self.assertIsNone(problem)
        self.assertEqual((len(closes), min(closes), max(closes)), (89, "2026-02-02", "2026-06-09"))


def stored_closes_root() -> Path | None:
    """This tree's stored closes, or the main repository's when the tests run in a worktree of it."""
    candidates = [ROOT] + ([ROOT.parents[2]] if ROOT.parent.name == "worktrees" else [])
    found = [root / "workspace/outputs/regular-session-closes" for root in candidates]
    return next((path for path in found if (path / "history/QQQ.close-history.json").is_file()), None)


@unittest.skipUnless(stored_closes_root(), "no stored closes on this PC")
class RealCloseTests(unittest.TestCase):
    """Test 20: the real stored closes once. 2026-11-30 is a DOWN month end (657.98 against an average of 683.96)."""

    def test_november_2026_is_down(self):
        import run_portfolio_exposure_review as runner
        from regular_session_close_history import calendar_from_snapshot, load_production_snapshot

        snapshot, failure = load_production_snapshot(datetime.now(timezone.utc))
        self.assertIsNotNone(snapshot, failure)
        calendar = calendar_from_snapshot(snapshot)
        closes_root = stored_closes_root()
        closes, unverified, report = runner.load_close_histories(["QQQ"], closes_root, calendar)
        self.assertEqual(report["QQQ"]["status"], "OK", report)
        section = exposure.exposure_config(helpers.policy())["growth_engine"]
        sessions = sorted(calendar["sessions"])
        day = "2026-11-30"
        with tempfile.TemporaryDirectory() as folder:
            path = inputs.start_path(Path(folder) / "portfolio_state.json")
            write_json(path, {"date": "2026-12-01", "goal": GOAL, "confirms": [], "stopped": None, "paused": None,
                              "rules": [{"date": "2026-12-01", "values": {key: section[key] for key in inputs.RULE_KEYS}}]})
            engine = inputs.review_inputs(
                section=section, start=inputs.read_start(path), closes=closes, unverified=unverified,
                snapshots=[{"as_of": "2026-12-01", "holdings": {}, "cash_usd": "1", "state_revision": 1}],
                corporate_actions=runner.load_corporate_actions(closes_root, sessions), calendar_sessions=sessions,
                evaluation_session="2026-12-01", repo_root=ROOT, decisions_root=Path(folder))
        self.assertEqual(engine["verdicts"], [(day, "DOWN", None, False)])
        merged = {**inputs.fixed_closes(section, "QQQ", ROOT)[0], **closes["QQQ"]}
        window = [Decimal(merged[item]) for item in sessions[:sessions.index(day) + 1][-200:]]
        self.assertEqual(len(window), 200)
        self.assertEqual((round(window[-1], 2), round(sum(window) / 200, 2)), (Decimal("657.98"), Decimal("683.96")))


if __name__ == "__main__":
    unittest.main()
