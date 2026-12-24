"""engine-3x tests 2, 4-12, 14, 15, 17-19 through the decide run and the phone alert reader (docs/claude/engine-3x-builder-prompt.md),
and the tests of fix 1 (docs/claude/engine-3x-fix1-prompt.md) from RecordCase on.

decide() runs in a temporary folder on synthetic data (TEST_ONLY) with a fixed clock and a fake read-only bridge; no
network, no Kiwoom, nothing of the repository is written.
"""

from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
import unittest
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "manage-us-stock-strategy/tests"))

import test_auto_core_decide as base  # noqa: E402  (also puts scripts and fixtures on the path)
import auto_core_rules as rules  # noqa: E402
import growth_engine  # noqa: E402
import growth_engine_inputs  # noqa: E402
import helpers  # noqa: E402
import portfolio_exposure as exposure  # noqa: E402
from test_growth_engine_review import DAYS, GOAL, LAST, REVIEW_SCHEMA, RIDING, World, test_policy  # noqa: E402
from validation_common import load_json, validate_instance, write_json  # noqa: E402

READER = ROOT / "docs/claude/scheduled-prompts/auto-core-alert/read.py"
RUN_DAY = base.RUN_DAY
KST_DAYS = ("2026-10-11", "2026-10-12", "2026-10-13", "2026-10-14", "2026-10-15")
CLOCKS = {"generated_at", "started_at", "finished_at"}


class EngineEnv(base.Env):
    """test_auto_core_decide.Env whose S7 review, bars and state come from a World."""

    def __init__(self, world: World, **kwargs):
        last = world.history[-1]
        if last[0] != world.evaluation:
            world.history = [*world.history, (world.evaluation, last[1], last[2])]  # the account read of the day
        super().__init__(holdings=dict(last[1]), cash=last[2], **kwargs)
        self.world, self.bars, self.today = world, world.bars, RUN_DAY
        world.root, world.state, world.decisions = self.root, self.state, self.output
        self.alert = self.root / "alert_policy.json"
        write_json(self.alert, world.policy)
        write_json(self.root / "fixed.json", {"symbol": "QQQ", "closes": {}})

    def exposure_runner(self, output_directory, earnings, proposals):
        return {"review": self.world.review(proposals=proposals, earnings=earnings), "path": None}

    def run(self, **overrides):
        paths = {"readonly": self.readonly, "rate": self.rate, "alert": self.alert, "state": self.state, "journal": self.journal}
        return super().run(**{"policy_paths": paths, **overrides})

    def earlier(self, session: str, **changes) -> dict:
        """A complete earlier decision whose engine cell judged `session`; its cell with `changes` is returned."""
        if not hasattr(self, "template"):
            plain = EngineEnv(World())
            try:
                plain.world.start()
                self.template = plain.run()
            finally:
                plain.close(), plain.world.close()
        run_day = next(day for day in self.world.calendar_days if day > session)
        record = base._as_of(copy.deepcopy(self.template), run_day)
        cell = record["growth_engine"]
        cell.update({"session": session, "line": None, "sell_all": [], "buy": None, "pending_buy": None, "due_day": 0,
                     "switch_due": False, "holding_boost": False, **changes})
        self.output.joinpath(run_day).mkdir(exist_ok=True)
        write_json(self.output / run_day / "decision.json", record)
        return cell

    def exit_asked(self, session: str = DAYS[-2], **changes) -> dict:
        return self.earlier(session, **{"target": "QQQ", "sell_all": ["TQQQ"], "buy": "QQQ", "switch_due": True, "due_day": 1,
                                        "holding_boost": True, "state": "BASE", **changes})

    def phone(self, *reruns) -> list[str]:
        """What the 08:50 alert prints for this run (the real reader script)."""
        done = subprocess.run([sys.executable, "-X", "utf8", str(READER), self.today, "-",
                               str(self.output / self.today / "decision.json"), "-", *map(str, reruns)], capture_output=True, encoding="utf-8")
        if done.returncode:
            raise AssertionError(done.stderr)
        return done.stdout.splitlines()


class EngineCase(unittest.TestCase):
    def env(self, *, start=True, world=None, **kwargs) -> EngineEnv:
        world = world or World()
        env = EngineEnv(world, **kwargs)
        self.addCleanup(world.close)
        self.addCleanup(env.close)
        if start:
            world.start()
        return env

    def riding(self, *, up=True, asked=True, **kwargs) -> EngineEnv:
        """The boost product bought on DAYS[-5] after the engine asked for it on DAYS[-7]."""
        env = self.env(world=World(up=up, history=list(RIDING), policy=kwargs.pop("policy", None)), **kwargs)
        if asked:
            env.earlier(DAYS[-7], target="TQQQ", buy="TQQQ", state="BOOST")
        return env

    def first_push(self, env, text, *reruns):
        pushes = [line for line in env.phone(*reruns) if line.startswith("D PUSH")]
        self.assertTrue(pushes and pushes[0].startswith("D PUSH 지수 엔진: ") and text in pushes[0], pushes)
        return pushes[0]

    def cell(self, decision):
        self.assertEqual(validate_instance(decision, base.decide_module.DECISION_SCHEMA), [])
        cell = decision["growth_engine"]
        engine = [alert for alert in decision["alerts"] if alert["code"] == "ENGINE"]
        self.assertEqual([alert["line"] for alert in engine], [cell["line"]] if cell["line"] else [])
        if engine:
            self.assertEqual(decision["alerts"][0], engine[0])
            self.assertTrue(engine[0]["push"])
        self.assertEqual((cell["order_authority"], cell["quantity_authority"], cell["execution_quantity"]), (False, "none", None))
        self.assertEqual((decision["order_authority"], decision["execution_quantity"]), (False, None))
        return cell


class OffTests(EngineCase):
    def test_the_policy_section_alone_changes_nothing(self):
        env = self.env(start=False)
        env.write_good_news()
        on = env.run()
        del env.world.policy["portfolio_exposure_policy"]["growth_engine"]
        write_json(env.alert, env.world.policy)
        off = env.run()
        self.assertNotIn("growth_engine", on)
        self.assertTrue(on["tickets"])
        self.assertNotEqual(on["inputs"].pop("alert_policy"), off["inputs"].pop("alert_policy"))
        self.assertEqual({k: v for k, v in on.items() if k not in CLOCKS}, {k: v for k, v in off.items() if k not in CLOCKS})

    def test_nothing_of_the_engine_is_read_while_off(self):
        env = self.env(start=False)
        asked = []
        env.bars_loader = lambda symbol, session: asked.append(symbol) or env.bars.get(symbol) or helpers.missing_bars(symbol)
        env.run()
        self.assertNotIn("TQQQ", asked)
        self.assertNotIn("QQQ", asked)

    def test_waiting_is_the_same_run_without_the_engine_cell(self):
        env = self.env(world=World(up=False), start=False)
        env.write_good_news()
        off = env.run()
        env.world.start()
        on = env.run()
        cell = self.cell(on)
        self.assertEqual((cell["state"], cell["target"], cell["suppress_new_buys"]), ("WAIT", None, False))
        for key in ("status", "reasons", "candidates", "blocked", "exposure", "evidence", "buy_requirements", "shock", "no_action"):
            self.assertEqual(on[key], off[key], key)
        mine, plain = on["tickets"][0], off["tickets"][0]
        self.assertEqual({key for key in mine if mine[key] != plain[key]}, {"inputs"})
        self.assertEqual({key for key in mine["inputs"] if mine["inputs"][key] != plain["inputs"][key]}, {"s7_review_id"})
        self.assertEqual([a for a in on["alerts"] if a["code"] != "ENGINE"], off["alerts"])


class SwitchOnTests(EngineCase):
    def test_month_end_up_asks_for_the_boost_product(self):
        env = self.env()
        cell = self.cell(env.run())
        self.assertEqual((cell["target"], cell["sell_all"], cell["buy"]), ("TQQQ", ["SOXL"], "TQQQ"))
        self.assertTrue(cell["suppress_new_buys"] and cell["switch_due"])
        self.assertEqual((cell["due_day"], set(cell["limit_pct"])), (1, {"SOXL", "TQQQ"}))
        line = self.first_push(env, "TQQQ 사기(종가 지정가, 전날 종가 +")
        self.assertNotIn("SOXL", line)
        self.assertIsNone(re.search(r"LOC|MOC|\$", line))

    def test_no_amount_or_quantity_leaves_the_run(self):
        for env in (self.env(), self.riding(), self.riding(up=False)):
            decision = env.run()
            cell = self.cell(decision)
            text = json.dumps(cell, ensure_ascii=False)
            self.assertNotIn(GOAL, json.dumps(decision))
            self.assertNotRegex(text, r"equity|usd|qty|\$|340|30000|34\d\d\d")
            self.assertTrue(all(isinstance(value, float) and 0 < value < 60 for value in cell["limit_pct"].values()))

    def test_days_that_block_every_buy_block_the_boost_product_too(self):
        def broken_reconcile(env):
            write_json(env.day_dir / "reconcile.json", {"status": "FAIL", "fills": []})

        def other_state(env):
            write_json(env.state, {"holdings": {"SOXL": 41}, "available_cash_usd": float(env.cash)})

        def stale_base(env):
            env.world.bars = dict(env.bars, QQQ=helpers.bars("QQQ", DAYS[:-1], [500.0] * (len(DAYS) - 1)))
            env.bars = env.world.bars

        cases = {"research": ({"research": False}, lambda env: None), "reconcile": ({}, broken_reconcile),
                 "state": ({}, other_state), "QQQ close": ({}, stale_base),
                 "paused": ({}, lambda env: env.world.start(paused=DAYS[-2]))}
        for name, (kwargs, change) in cases.items():
            with self.subTest(name):
                env = self.env(**kwargs)
                change(env)
                cell = self.cell(env.run())
                self.assertIsNone(cell["buy"], cell)
                self.assertNotIn("TQQQ 사기", cell["line"] or "")

    def test_yesterdays_buy_that_is_gone_today_is_taken_back(self):
        env = self.env(research=False)
        env.earlier(DAYS[-2], target="TQQQ", sell_all=["SOXL"], buy="TQQQ", pending_buy="TQQQ", switch_due=True, due_day=1)
        self.cell(env.run())
        self.first_push(env, "켜기 거둠, TQQQ를 사지 않음")

    def test_an_open_review_line_blocks_the_boost_product(self):
        env = self.env()
        env.world.bars["SOXL"] = env.bars["SOXL"] = helpers.bars("SOXL", DAYS, helpers.zigzag(len(DAYS) - 5, 100, 2.0) + [80, 70, 60, 50, 40])
        env.world.history = [(DAYS[-12], {"SOXL": 400}, "1000.00"), (LAST, {"SOXL": 400}, "1000.00")]
        env.holdings, env.cash = {"SOXL": 400}, Decimal("1000.00")
        write_json(env.state, {"holdings": {"SOXL": 400}, "available_cash_usd": 1000.0})
        write_json(env.day_dir / "kiwoom_broker_snapshot.shadow.json", {
            "holdings": [{"ticker": "SOXL", "held_quantity": 400}],
            "cash": {"order_available_cash": 1000.0, "foreign_currency_deposit": 1000.0}})
        decision = env.run()
        self.assertTrue(any(reason.startswith("REVIEW_LINE_OPEN") for reason in
                            env.world.review()["engine"]["pause_reasons"]))
        self.assertIsNone(self.cell(decision)["buy"])

    def test_the_gate_is_skipped_only_for_the_engine(self):
        crash = helpers.zigzag(len(DAYS), 500, 4.0, 0.3)
        crash[-2:] = [crash[-3] * 0.90, crash[-3] * 0.88]
        found = {}
        for needs_gate in (False, True):
            env = self.env(world=World(policy=test_policy(boost_needs_gate=needs_gate)))
            env.bars["SOXX"] = helpers.bars("SOXX", DAYS, crash)
            env.write_good_news()
            decision = env.run()
            self.assertTrue(decision["shock"]["open"])
            self.assertEqual(decision["tickets"], [])
            found[needs_gate] = (self.cell(decision), decision["shock"])
        self.assertEqual((found[False][0]["buy"], found[True][0]["buy"]), ("TQQQ", None))
        self.assertIn("회복 관문 닫힘", found[True][0]["blocked"])
        self.assertEqual(found[False][1], found[True][1])

    def test_the_gate_uses_the_base_product_and_the_user_confirmation(self):
        env = self.env(world=World(policy=test_policy(boost_needs_gate=True)), start=False)
        env.world.start(confirms=[{"kind": "THESIS_OK", "date": DAYS[-3]}])
        calls = []
        real = rules.rrec1

        def spy(**kwargs):
            calls.append(kwargs)
            return real(**kwargs)
        with mock.patch.object(base.decide_module.rules, "rrec1", spy):
            cell = self.cell(env.run())
        mine = [call for call in calls if call.get("candidate_symbol") == "QQQ"]
        self.assertEqual(len(mine), 1)
        self.assertEqual((mine[0]["card_accepted_on"], mine[0]["candidate"]["days"][-1]), (DAYS[-3], LAST))
        self.assertEqual(cell["buy"], "TQQQ")

    def test_the_gate_document_reads_the_same_with_the_added_sentence(self):
        text = (ROOT / "docs/claude/recovery-gate-R-REC1-2026-10-09.md").read_text(encoding="utf-8")
        added = re.findall(r" ?예외: 지수 엔진\(정책 `growth_engine`.*?그대로\.", text)
        self.assertEqual(len(added), 1)
        self.assertEqual(rules.ev3_dates(text), rules.ev3_dates(text.replace(added[0], "")))

    def test_the_day_after_the_sale_keeps_the_purchase(self):
        history = [(DAYS[-12], {"SOXL": 40}, "30000.00"), (LAST, {}, "34000.00")]
        env = self.env(world=World(history=history))
        env.earlier(DAYS[-2], target="TQQQ", sell_all=["SOXL"], buy="TQQQ", pending_buy="TQQQ", switch_due=True, due_day=1)
        rows = env.world.snapshots()
        rows[-1]["holdings_decreased"] = True
        with mock.patch.object(env.world, "snapshots", return_value=rows):
            decision = env.run()
        cell = self.cell(decision)
        self.assertEqual((cell["target"], cell["sell_all"], cell["due_day"]), ("TQQQ", [], 2), cell)
        self.assertNotIn("켜기 거둠", cell["line"])
        self.assertNotIn("새 매수 멈춤", cell["blocked"])


class RidingTests(EngineCase):
    def test_no_alert_of_the_two_products_while_riding(self):
        env = self.riding()
        decision = env.run()
        cell = self.cell(decision)
        self.assertEqual((cell["target"], cell["measured_apart"], cell["sell_all"], cell["buy"]), ("TQQQ", True, [], None))
        self.assertEqual(cell["ceiling_total"], 3.0)
        self.assertEqual(decision["exposure"]["S7"]["band"] if "S7" in decision["exposure"] else decision["exposure"]["band"], "ENGINE_BOOST")
        noisy = [alert for alert in decision["alerts"] if re.match(r"(1|2|9|10):", alert["code"])]
        self.assertEqual([alert for alert in noisy if "QQQ" in json.dumps(alert)], [])
        self.assertEqual(decision["tickets"], [])

    def test_unplanned_holdings_keep_every_alert_and_raise_nothing(self):
        for name, start, asked in (("not on the to-do", True, False), ("no start record", False, False)):
            with self.subTest(name):
                env = self.riding(start=start, asked=asked)
                decision = env.run()
                self.assertNotEqual(decision["status"], "FAIL", decision["reasons"])
                cell = self.cell(decision)
                self.assertFalse(cell["measured_apart"] or cell["qqq_cap_exempt"])
                self.assertIsNone(cell["ceiling_total"])
                with mock.patch.object(env.world, "engine", return_value=None):
                    plain = env.run()
                self.assertNotIn("growth_engine", plain)
                self.assertEqual([a for a in decision["alerts"] if a["code"] != "ENGINE"], plain["alerts"])
                self.assertTrue(any("TQQQ" in alert["code"] for alert in plain["alerts"]), plain["alerts"])

    def test_the_exit_passes_gate_pause_and_data_problems(self):
        env = self.riding(up=False, research=False)
        write_json(env.day_dir / "reconcile.json", {"status": "FAIL", "fills": []})
        write_json(env.root / "fixed.json", {"symbol": "QQQ", "closes": {"2026-01-05": "1"}})
        env.world.start(paused=DAYS[-2])
        cell = self.cell(env.run())
        self.assertEqual((cell["target"], cell["sell_all"]), ("QQQ", ["TQQQ"]))
        self.first_push(env, "TQQQ(종가에 무조건) 모두 팔기")

    def test_the_engine_goes_back_to_the_base_product_through_a_closed_gate(self):
        env = self.riding(up=False)
        crash = helpers.zigzag(len(DAYS), 500, 4.0, 0.3)
        crash[-2:] = [crash[-3] * 0.90, crash[-3] * 0.88]
        env.bars["SOXX"] = helpers.bars("SOXX", DAYS, crash)
        cell = self.cell(env.run())
        self.assertEqual((cell["sell_all"], cell["buy"], cell["gate_exempt_buy"]), (["TQQQ"], "QQQ", "QQQ"))
        fresh = self.env(world=World(up=False))  # an engine that never bought gets no such exemption
        self.assertIsNone(self.cell(fresh.run())["gate_exempt_buy"])

    def test_paused_drops_only_the_boost_purchase(self):
        env = self.riding(up=False)
        env.world.start(paused=DAYS[-3])
        cell = self.cell(env.run())
        self.assertEqual((cell["sell_all"], cell["buy"]), (["TQQQ"], "QQQ"))

    def test_the_exit_stays_first_until_the_last_share_is_gone(self):
        history = [*RIDING, (DAYS[-2], {"TQQQ": 1}, "33900.00")]
        env = self.env(world=World(up=False, history=history))
        env.earlier(DAYS[-7], target="TQQQ", buy="TQQQ", state="BOOST")
        env.exit_asked(DAYS[-3])
        env.exit_asked(DAYS[-2], due_day=2)
        cell = self.cell(env.run())
        self.assertEqual((cell["sell_all"], cell["due_day"]), (["TQQQ"], 3))
        self.assertIn("TQQQ(종가에 무조건) 모두 팔기", self.first_push(env, "할 일(주문 아님)").split(" 뒤 ")[0])

    def test_an_unconfirmed_equity_never_hides_the_exit(self):
        env = self.riding(up=False)
        rows = env.world.snapshots()
        rows[-1]["holdings_decreased"] = True
        with mock.patch.object(env.world, "snapshots", return_value=rows):
            decision = env.run()
        self.assertEqual(self.cell(decision)["sell_all"], ["TQQQ"])
        self.first_push(env, "모두 팔기")

    def test_a_changed_policy_still_sells_the_old_product(self):
        env = self.riding(up=False)
        section = env.world.policy["portfolio_exposure_policy"]["growth_engine"]
        section.update(boost="SOXL", stop=0.3)
        write_json(env.alert, env.world.policy)
        cell = self.cell(env.run())
        self.assertIn("RULES_CHANGED", cell["problems"])
        self.assertEqual((cell["names"]["boost"], cell["sell_all"]), ("TQQQ", ["TQQQ"]))

    def test_renamed_products_and_ceiling_change_only_the_names(self):
        def rename(text):
            return text.replace("TQQQ", "XBOO").replace("QQQ", "XBAS")
        texts = []
        for renamed in (False, True):
            for up in (True, False):
                policy = test_policy()
                if renamed:
                    policy["portfolio_exposure_policy"]["nominal_multipliers"].update(XBOO=3.0, XBAS=1.0)
                    policy["portfolio_exposure_policy"]["allowed_index_etfs"] += ["XBOO", "XBAS"]
                    policy["portfolio_exposure_policy"]["growth_engine"].update(boost="XBOO", base="XBAS", ceiling_total=3.5)
                world = World(up=up, history=list(RIDING), policy=policy)
                if renamed:
                    world.bars = {rename(symbol): dict(value, symbol=rename(symbol)) for symbol, value in world.bars.items()}
                    world.history = [(day, {rename(symbol): n for symbol, n in held.items()}, cash) for day, held, cash in world.history]
                env = self.env(world=world)
                write_json(env.root / "fixed.json", {"symbol": "XBAS" if renamed else "QQQ", "closes": {}})
                env.earlier(DAYS[-7], target="XBOO" if renamed else "TQQQ", state="BOOST")
                cell = self.cell(env.run())
                self.assertEqual(cell.pop("ceiling_total"), (3.5 if renamed else 3.0) if up else None)
                texts.append(json.dumps(cell, ensure_ascii=False, sort_keys=True))
        self.assertEqual([rename(text) for text in texts[:2]], texts[2:])


class ExitCase(EngineCase):
    def exit_env(self, *, start, news=True, world=None):
        env = self.env(start=start, world=world)
        registry = load_json(env.registry)
        registry["symbols"]["SOXL"].update(card_action="EXIT", static_evidence=[{
            "id": "SOXL-SE1", "e1_kind": "thesis", "strength": "strong", "direction": "-", "as_of": "2026-10-02",
            "source": "docs/claude/TEST_ONLY.md:3", "quote": "TEST_ONLY"}])
        write_json(env.registry, registry)
        closes = helpers.zigzag(len(env.world.days), 100, 1.0, 0.0)
        closes[-3:] = [97, 94, 90]
        env.bars["SOXL"] = helpers.bars("SOXL", env.world.days, closes)
        if news:
            env.write_good_news()
        return env


class BlockedBuyTests(ExitCase):
    """Test 7: a to-do day, a card exit of SOXL and a buy that is otherwise ready (MU)."""

    def test_no_buy_ticket_and_the_same_exit_ticket(self):
        off = self.exit_env(start=False).run()
        self.assertEqual([(t["ticker"], t["side"]) for t in off["tickets"]], [("SOXL", "sell"), ("MU", "buy")])
        alone = self.exit_env(start=False, news=False).run()
        on = self.exit_env(start=True).run()
        self.assertTrue(self.cell(on)["suppress_new_buys"])
        self.assertEqual([(t["ticker"], t["side"]) for t in on["tickets"]], [("SOXL", "sell")])
        for key in ("ticker", "side", "type", "price", "qty", "amount"):
            self.assertEqual(on["tickets"][0][key], alone["tickets"][0][key], key)
        blocked = {(item["symbol"], item["side"]): item["reasons"] for item in on["blocked"]}
        self.assertIn(base.decide_module.ENGINE_PAUSE, " ".join(blocked[("MU", "buy")]))


class UnfinishedDayTests(EngineCase):
    """Tests 9, 10, 12 and 18: days without a normal result."""

    def failures(self):
        def kill(env):
            write_json(env.config, {**load_json(env.config), "kill_switch": True})

        def t1(env):
            write_json(env.day_dir / "result.json", {"status": "FAIL"})

        def policy(env):
            env.alert.write_text("{broken", encoding="utf-8")

        def section(env):
            value = load_json(env.alert)
            del value["portfolio_exposure_policy"]["growth_engine"]["stop"]
            write_json(env.alert, value)
        return {"kill switch": kill, "T1 FAIL": t1, "policy file": policy, "engine section": section}

    def test_the_exit_of_the_day_before_is_sent_again(self):
        for name, change in self.failures().items():
            with self.subTest(name):
                env = self.riding(up=False)
                env.exit_asked()
                change(env)
                decision = env.run()
                self.assertIn(decision["status"], ("HOLD", "FAIL"))
                cell = self.cell(decision)
                self.assertEqual((cell["fresh"], cell["sell_all"], cell["buy"], cell["due_day"]), (False, ["TQQQ"], None, 2))
                self.assertEqual((cell["session"], cell["measured_apart"], cell["gate_exempt_buy"]), (LAST, False, None))
                self.first_push(env, "TQQQ(종가에 무조건) 모두 팔기")

    def test_without_an_exit_it_says_that_nothing_was_judged(self):
        for name, change in self.failures().items():
            with self.subTest(name):
                env = self.riding()
                env.earlier(DAYS[-2], target="TQQQ", holding_boost=True, state="BOOST")
                change(env)
                cell = self.cell(env.run())
                self.assertEqual((cell["sell_all"], cell["buy"]), ([], None))
                self.first_push(env, "끌지 판정을 못 함")

    def test_without_any_earlier_cell_a_failed_day_is_as_before(self):
        env = self.env(kill=True)
        decision = env.run()
        self.assertNotIn("growth_engine", decision)
        self.assertEqual([alert for alert in decision["alerts"] if alert["code"] == "ENGINE"], [])

    def test_a_failure_after_the_evaluation_keeps_todays_exit(self):
        import portfolio_review_journal as journal

        env = self.riding(up=False, decision_mode="apply")
        with mock.patch.object(journal, "append_auto_core_entries", side_effect=journal.JournalError("TEST_ONLY")):
            decision = env.run()
        self.assertEqual(decision["status"], "FAIL")
        self.assertEqual((self.cell(decision)["sell_all"], decision["growth_engine"]["session"]), (["TQQQ"], LAST))
        self.first_push(env, "TQQQ(종가에 무조건) 모두 팔기")
        env = self.riding(up=False)
        with mock.patch.object(base.decide_module.compare_module, "streak", return_value="not a number"):
            decision = env.run()
        self.assertEqual(decision["status"], "FAIL", decision["reasons"])
        self.assertEqual(decision["growth_engine"]["sell_all"], ["TQQQ"])
        self.first_push(env, "모두 팔기")

    def test_an_unusable_earlier_cell_never_changes_the_fail_record(self):
        env = self.riding(up=False)
        cell = env.exit_asked()
        path = next(iter(sorted(env.output.glob("*/decision.json"))[-1:]))
        record = load_json(path)
        record["growth_engine"] = {key: value for key, value in cell.items() if key != "names"}
        write_json(path, record)
        write_json(env.day_dir / "result.json", {"status": "FAIL"})
        decision = env.run()
        self.assertEqual((decision["status"], decision["reasons"]), ("HOLD", ["T1_NOT_OK"]))
        self.assertNotIn("growth_engine", decision)
        self.first_push(env, "할 일을 직접 확인")

    def test_a_day_without_a_new_session_repeats_the_cell(self):
        env = self.riding(up=False)
        env.exit_asked()
        first = env.run()
        self.assertEqual(self.cell(first)["due_day"], 2)
        folder = env.output / KST_DAYS[0]
        folder.mkdir()
        for name in ("result.json", "reconcile.json", "kiwoom_broker_snapshot.shadow.json"):
            (folder / name).write_bytes((env.day_dir / name).read_bytes())
        quiet = env.run(now=base._morning(KST_DAYS[0]))
        self.assertTrue(quiet["no_new_session"])
        self.assertEqual(self.cell(quiet), first["growth_engine"])

    def test_a_rerun_the_same_day(self):
        env = self.riding(up=False, decision_mode="apply")
        env.exit_asked()
        first, again = env.run(), env.run()
        self.assertEqual(self.cell(first), self.cell(again))
        env.bars["SOXX"] = helpers.bars("SOXX", DAYS, helpers.zigzag(len(DAYS), 510, 6.0, 0.3))
        env.world.start(stopped=DAYS[-2])
        other = env.run()
        self.assertIn("CORE_DECISION_ALREADY_RECORDED_DIFFERENT", other["reasons"])
        kept = env.day_dir / other["journal"]["rerun_file"]
        self.assertEqual(load_json(kept)["alerts"][0]["code"], "ENGINE")
        self.assertTrue(any(line.startswith("D RERUN") and "지수 엔진" in line for line in env.phone(kept)))

    def test_a_ticket_waiting_for_its_check_never_removes_the_line(self):
        env = self.riding(up=False)
        env.exit_asked()
        decision = env.run()
        line = decision["growth_engine"]["line"]
        self.assertLessEqual(set(re.findall(r"[A-Za-z]+", line)), {"TQQQ", "QQQ"})
        decision.update(decision_mode="apply", tickets=[
            {"ticket_id": symbol, "side": "buy", "ticker": symbol} for symbol in ("MU", "NU", "ON", "BE", "SOXL")])
        write_json(env.day_dir / "decision.json", decision)
        self.first_push(env, "모두 팔기")


class WordsTests(EngineCase):
    """Test 15 (section F)."""

    def test_exit_words_follow_the_policy(self):
        for order, words in (("MOC", "종가에 무조건"), ("LOC1", "종가 지정가"),
                             ("LOC3_THEN_MOC", "종가 지정가(3배 폭), 안 되면 다음 날 무조건")):
            env = self.riding(up=False, policy=test_policy(exit_order=order))
            cell = self.cell(env.run())
            self.assertIn(f"TQQQ({words}) 모두 팔기", cell["line"])
            self.assertNotRegex(cell["line"], "LOC|MOC")
            self.assertIn(f"TQQQ({words}) 모두 팔기", growth_engine.carry(cell, LAST)["line"])

    def test_the_count_of_days(self):
        for before, day, late in ((None, 1, False), (1, 2, False), (2, 3, False), (3, 4, True)):
            env = self.riding(up=False)
            if before:
                env.exit_asked(due_day=before)
            cell = self.cell(env.run())
            self.assertEqual((cell["due_day"], "3거래일 기한 지남" in cell["line"]), (day, late))
        env = self.riding(up=False)  # it asked to switch on the day before: the exit starts at 1
        env.earlier(DAYS[-2], target="TQQQ", buy="TQQQ", switch_due=True, due_day=3, holding_boost=True)
        self.assertEqual(self.cell(env.run())["due_day"], 1)

    def test_a_close_near_the_average_is_marked_on_both_sides(self):
        for shift, near in ((0.0049, True), (0.0051, False), (-0.0049, True), (-0.0051, False)):
            world = World()
            month_end = DAYS.index("2026-09-30")
            closes = [400.0 + (0.4 if index % 2 else -0.4) for index in range(len(DAYS))]
            others = sum(closes[month_end - 19:month_end])
            closes[month_end] = others * (1 + shift) / (20 - (1 + shift))  # close = average x (1 + shift)
            world.bars["QQQ"] = helpers.bars("QQQ", DAYS, closes)
            env = self.env(world=world)
            cell = self.cell(env.run())
            self.assertEqual((cell["near_average"], cell["last_month_end"]["verdict"]), (near, "UP" if shift > 0 else "DOWN"))
            self.assertEqual("종가 확인 필요" in (cell["line"] or ""), near and shift > 0)


AUGUST, SEPTEMBER = "2026-08-31", "2026-09-30"
HOLE = "2026-09-15"  # a session inside the average of September, not of August
CARRIED = "오늘 계산이 끝나지 않음"
KEPT_WORDS = "월말 종가를 다시 못 재서(종가가 빠짐) 앞서 나온 판정(%s)을 그대로 씀"


def path_of(points: dict[str, float]) -> list[float]:
    """Closes of DAYS on straight lines between the points, with small alternating days."""
    known = sorted((DAYS.index(day), value) for day, value in points.items())
    out = []
    for index in range(len(DAYS)):
        before = max((item for item in known if item[0] <= index), default=known[0])
        after = min((item for item in known if item[0] >= index), default=known[-1])
        share = (index - before[0]) / (after[0] - before[0]) if after[0] > before[0] else 0
        out.append(round((before[1] + (after[1] - before[1]) * share) * (1.001 if index % 2 else 0.999), 4))
    return out


QQQ_DOWN = {DAYS[0]: 400, "2026-09-14": 470, "2026-09-30": 430, LAST: 425}                      # August UP, September DOWN
QQQ_BACK = {DAYS[0]: 480, "2026-08-31": 420, "2026-09-10": 425, "2026-09-30": 470, LAST: 480}   # August DOWN, September UP
QQQ_UP = {DAYS[0]: 400, LAST: 500}
TQQQ_CALM = {DAYS[0]: 90, "2026-09-01": 100, LAST: 105}
# Bought at 100 on 09-02; the stop line (0.4) is touched on 09-22, afterwards the price is well above it.
TQQQ_STOP = {DAYS[0]: 90, "2026-09-02": 100, "2026-09-11": 90, "2026-09-15": 72, "2026-09-17": 57, "2026-09-21": 43,
             "2026-09-22": 37, "2026-09-23": 45, "2026-09-25": 58, LAST: 60}


class Chain(EngineEnv):
    """Real decide runs one after another in one folder: each run reads the decision.json files that the runs before it
    wrote. day(session) is the run of the KST day after `session`; `gone` takes closes away for that run only."""

    def __init__(self, *, qqq, tqqq=None, history, policy=None, start="2026-08-28", **fields):
        world = World(policy=policy)
        world.bars["QQQ"] = helpers.bars("QQQ", DAYS, path_of(qqq))
        world.bars["TQQQ"] = helpers.bars("TQQQ", DAYS, path_of(tqqq or TQQQ_CALM))
        self.whole, self.moves, self.begun = world.bars, list(history), (start, fields)
        super().__init__(world)
        if start:
            world.start(start, **fields)

    def confirm(self, kind, day):
        start, fields = self.begun
        self.begun = (start, {**fields, "confirms": [*fields.get("confirms", []), {"kind": kind, "date": day}]})
        self.world.start(start, **self.begun[1])

    def view(self, session, gone=(), marked=(), bars=None):
        """The world as it is known after `session`."""
        world = self.world
        world.evaluation = session
        world.bars = self.bars = {}
        for symbol, item in (bars or self.whole).items():
            days = [day for day in item["raw"]["sessions"] if day <= session and (symbol, day) not in gone]
            world.bars[symbol] = helpers.bars(symbol, days, [item["raw"]["sessions"][day]["close"] for day in days])
        world.unverified = {}
        for symbol, day in marked:
            world.unverified.setdefault(symbol, {})[day] = ["TEST_ONLY"]
        past = [item for item in self.moves if item[0] <= session]
        world.history = past if past[-1][0] == session else [*past, (session, *past[-1][1:])]

    def day(self, session, *, gone=(), marked=(), bars=None, change=None, now=None, **overrides):
        self.view(session, gone, marked, bars)
        now = now or base._morning((date.fromisoformat(session) + timedelta(days=1)).isoformat())
        self.today = (now + timedelta(hours=9)).date().isoformat()
        folder, (_day, held, cash) = self.output / self.today, self.world.history[-1]
        folder.mkdir(exist_ok=True)
        write_json(self.state, {"holdings": held, "available_cash_usd": float(cash)})
        write_json(folder / "result.json", {"status": "OK"})
        write_json(folder / "reconcile.json", {"status": "OK", "fills": []})
        write_json(folder / "kiwoom_broker_snapshot.shadow.json", {
            "holdings": [{"ticker": symbol, "held_quantity": quantity} for symbol, quantity in held.items()],
            "cash": {"order_available_cash": float(cash), "foreign_currency_deposit": float(cash)}})
        research = load_json(self.research_root / RUN_DAY / "research-record.json")
        research.update(record_day_kst=self.today, evaluation_session=session,
                        written_at=(now - timedelta(minutes=50)).isoformat(), earnings={})
        self.research_root.joinpath(self.today).mkdir(exist_ok=True)
        write_json(self.research_root / self.today / "research-record.json", research)
        if change:
            change(self, folder)
        return self.run(now=now, clock=lambda: now, sleeper=lambda _seconds: None, **overrides)

    def exposure_runner(self, output_directory, earnings, proposals):
        self.seen = self.world.review(proposals=proposals, earnings=earnings)
        return {"review": self.seen, "path": None}

    def decision_file(self, session) -> Path:
        return self.output / (date.fromisoformat(session) + timedelta(days=1)).isoformat() / "decision.json"


SWITCHED = [(DAYS[0], {"SOXL": 40}, "30000.00"), ("2026-09-01", {}, "34000.00"), ("2026-09-02", {"TQQQ": 335}, "300.00")]
SWITCHED_LATE = [(DAYS[0], {"SOXL": 40}, "30000.00"), ("2026-10-01", {}, "34000.00"), ("2026-10-02", {"TQQQ": 325}, "300.00")]


class RecordCase(EngineCase):
    """Fix 1: what an earlier result said (a verdict, a stop, the goal, an exit) stays when its data goes missing later."""

    def chain(self, **kwargs) -> Chain:
        chain = Chain(**{"qqq": QQQ_DOWN, "history": SWITCHED, **kwargs})
        self.addCleanup(chain.world.close)
        self.addCleanup(chain.close)
        return chain

    def ran(self, chain, session, **kwargs):
        """The cell of a real run that ended normally; the S7 review it was made from is schema-valid too."""
        decision = chain.day(session, **kwargs)
        self.assertNotEqual(decision["status"], "FAIL", decision["reasons"])
        cell = self.cell(decision)
        self.assertEqual((cell["session"], cell["fresh"]), (session, True))
        self.assertEqual(validate_instance(chain.seen, REVIEW_SCHEMA), [])
        chain.band = chain.seen["band"]["state"]
        return cell

    def exit_chain(self, **kwargs) -> Chain:
        """Bought in September, the September month end is DOWN: the exit is on its first day."""
        chain = self.chain(**kwargs)
        self.assertEqual(self.ran(chain, AUGUST)["buy"], "TQQQ")
        self.ran(chain, "2026-09-01")
        riding = self.ran(chain, "2026-09-02")
        self.assertEqual((riding["ceiling_total"], riding["base_on"], riding["ratio_on"], riding["stop_ratio"], chain.band),
                         (3.0, "2026-09-02", "2026-09-02", 1.0, "ENGINE_BOOST"))
        first = self.ran(chain, SEPTEMBER)
        self.assertEqual((first["sell_all"], first["due_day"], first["last_month_end"]["verdict"]), (["TQQQ"], 1, "DOWN"))
        return chain

    def stop_chain(self, sessions=("2026-09-22",), **kwargs) -> Chain:
        """Bought on 09-02, the stop line is touched on 09-22 while the trend stays UP."""
        chain = self.chain(**{"qqq": QQQ_UP, "tqqq": TQQQ_STOP, **kwargs})
        for session in (AUGUST, "2026-09-01", "2026-09-02", "2026-09-21"):
            cell = self.ran(chain, session)
        self.assertEqual((cell["state"], cell["halted_on"]), ("BOOST", None))
        for session in sessions:
            cell = self.ran(chain, session)
        self.assertEqual((cell["state"], cell["halted_on"], cell["sell_all"], cell["due_day"]),
                         ("HALTED", "2026-09-22", ["TQQQ"], len(sessions)))
        return chain

    def assert_exit(self, chain, cell, day):
        self.assertEqual((cell["sell_all"], cell["due_day"], cell["ceiling_total"]), (["TQQQ"], day, None), cell["line"])
        self.assertNotEqual(cell["buy"], "TQQQ")
        self.assertNotEqual(chain.band, "ENGINE_BOOST")
        self.assertIsNone(chain.seen["engine"]["ceiling_total"])
        self.assertIn("%d일째" % day, self.first_push(chain, "TQQQ(종가에 무조건) 모두 팔기"))


def without(*items):
    return {"gone": set(items)}


class ExitStaysTests(RecordCase):
    """Tests 1 and 4 (the judge's C1, C3, C4, C6 and S2)."""

    def suspected_split(self, chain):
        """Every QQQ close before a session inside the average is twice as high and no split is recorded."""
        bars = copy.deepcopy(chain.whole)
        for day, bar in bars["QQQ"]["raw"]["sessions"].items():
            if day < HOLE:
                bar["close"] *= 2
        return {"bars": bars}

    def holes(self, chain):
        return {"C1 one close not verified": {"marked": [("QQQ", HOLE)]}, "C3 one close missing": without(("QQQ", HOLE)),
                "C4 no QQQ close at all": without(*(("QQQ", day) for day in DAYS)), "C6 suspected split": self.suspected_split(chain)}

    def test_a_down_month_end_stays_when_its_closes_go_missing(self):
        chain = self.exit_chain()
        saved = {path: path.read_bytes() for path in chain.output.glob("*/decision.json")}
        for name, hole in self.holes(chain).items():
            with self.subTest(name):
                for path in chain.output.glob("*/decision.json"):  # every case starts from the same earlier results
                    path.unlink() if path not in saved else path.write_bytes(saved[path])
                cell = self.ran(chain, "2026-10-01", **hole)
                self.assertEqual((cell["last_month_end"]["verdict"], chain.seen["engine"]["kept_verdict"]), (None, "DOWN"))
                self.assert_exit(chain, cell, 2)
                self.assert_exit(chain, self.ran(chain, "2026-10-02"), 3)  # the data is back

    def test_a_touched_stop_line_stays_when_that_close_goes_missing(self):
        chain = self.stop_chain()
        cell = self.ran(chain, "2026-09-23", **without(("TQQQ", "2026-09-22")))
        self.assertEqual((cell["state"], cell["halted_on"]), ("HALTED", "2026-09-22"))
        self.assert_exit(chain, cell, 2)
        self.assert_exit(chain, self.ran(chain, "2026-09-24"), 3)

    def test_the_exit_goes_on_after_a_failed_day_and_a_missing_close(self):
        def kill(env, _folder):
            write_json(env.config, {**load_json(env.config), "kill_switch": True})

        def t1(_env, folder):
            write_json(folder / "result.json", {"status": "FAIL"})

        for name, change in (("kill switch", kill), ("T1 FAIL", t1)):
            with self.subTest(name):
                chain = self.exit_chain()
                config = chain.config.read_bytes()
                carried = self.cell(chain.day("2026-10-01", change=change))
                self.assertEqual((carried["fresh"], carried["sell_all"], carried["due_day"]), (False, ["TQQQ"], 2))
                self.assertIn(CARRIED, carried["line"])
                chain.config.write_bytes(config)
                self.assert_exit(chain, self.ran(chain, "2026-10-02", **without(("QQQ", HOLE))), 3)

    def test_a_corrected_close_that_makes_the_month_end_up_withdraws_the_exit(self):
        """Test 5: a verdict measured again wins over the recorded one."""
        chain = self.exit_chain()
        bars = copy.deepcopy(chain.whole)
        bars["QQQ"]["raw"]["sessions"][SEPTEMBER]["close"] = Decimal("480")
        cell = self.ran(chain, "2026-10-01", bars=bars)
        self.assertEqual((cell["sell_all"], cell["target"], cell["last_month_end"]["verdict"]), ([], "TQQQ", "UP"))
        self.first_push(chain, "앞서 알린 TQQQ 팔기를 거둠, 오늘 자료로는 들고 감")


class StaysAsItWasTests(RecordCase):
    """Tests 2 and 3 (1b, 2b, 3b, 4b and 5b)."""

    def test_1b_an_up_month_end_stays_when_a_close_goes_missing(self):
        chain = self.chain(qqq=QQQ_BACK, history=SWITCHED_LATE)
        self.assertEqual(self.ran(chain, AUGUST)["last_month_end"]["verdict"], "DOWN")
        self.assertEqual(self.ran(chain, SEPTEMBER)["buy"], "TQQQ")
        self.ran(chain, "2026-10-01"), self.ran(chain, "2026-10-02")
        for session in ("2026-10-05", "2026-10-06"):
            cell = self.ran(chain, session, **without(("QQQ", HOLE)))
            self.assertEqual((cell["sell_all"], cell["buy"], cell["target"], chain.seen["engine"]["kept_verdict"]),
                             ([], None, "TQQQ", "UP"), cell["line"])
            self.first_push(chain, KEPT_WORDS % "위")

    def test_1b_a_recorded_month_end_before_the_start_stays_the_first_one(self):
        chain = self.chain(start="2026-09-09")
        self.ran(chain, "2026-09-09")
        cell = self.ran(chain, "2026-09-10", **without(("QQQ", "2026-08-20")))
        self.assertEqual([item[0] for item in chain.seen["engine"]["verdicts"]], [AUGUST])
        self.assertEqual((cell["last_month_end"]["verdict"], chain.seen["engine"]["kept_verdict"]), (None, "UP"))
        self.assertIsNone(cell["buy"])  # a kept verdict never switches on

    def test_1b_an_exit_says_which_verdict_it_uses(self):
        chain = self.exit_chain()
        self.ran(chain, "2026-10-01", **without(("QQQ", HOLE)))
        self.first_push(chain, KEPT_WORDS % "아래")

    def test_2b_a_stop_stays_after_the_sale_until_the_owner_takes_a_new_base(self):
        history = [*SWITCHED, ("2026-09-23", {}, "15000.00"), ("2026-09-24", {"QQQ": 30}, "1000.00")]
        chain = self.stop_chain(history=history)
        self.ran(chain, "2026-09-23")
        hole = without(("TQQQ", "2026-09-22"))
        # The loss itself opens a review line that pauses every purchase; without that pause only the stop is left.
        no_pause = mock.patch.object(exposure, "engine_pause_reasons", return_value=[])
        no_pause.start()
        self.addCleanup(no_pause.stop)
        for session in ("2026-09-24", "2026-09-25"):
            cell = self.ran(chain, session, **hole)
            self.assertEqual((cell["state"], cell["halted_on"], cell["sell_all"], cell["target"]),
                             ("HALTED", "2026-09-22", [], "QQQ"), cell["line"])
            self.assertNotEqual(cell["buy"], "TQQQ")
        chain.confirm("REARM_NEW_BASE", "2026-09-28")
        cell = self.ran(chain, "2026-09-28", **hole)
        self.assertEqual((cell["state"], cell["halted_on"], cell["base_on"], cell["buy"]),
                         ("BOOST", None, "2026-09-28", "TQQQ"), cell["line"])

    def goal_chain(self, answered="2026-09-11", **kwargs):
        """The total passes the goal only on 09-10; no tax amount is known, so the owner's GOAL_OK decides."""
        tqqq = {DAYS[0]: 90, "2026-09-02": 100, "2026-09-09": 110, "2026-09-10": 125, "2026-09-11": 110, LAST: 112}
        history = [*SWITCHED, ("2026-09-14", {}, "36500.00"), ("2026-09-15", {"QQQ": 75}, "1000.00")]
        chain = self.chain(**{"qqq": QQQ_UP, "history": history, **kwargs}, tqqq=tqqq, goal="40000")
        for session in (AUGUST, "2026-09-01", "2026-09-02"):
            self.ran(chain, session)
        cell = self.ran(chain, "2026-09-10")
        self.assertEqual((cell["goal_near_on"], cell["goal_on"], cell["sell_all"]), ("2026-09-10", None, []))
        self.assertIn("목표 근처, 세금 확인 필요", cell["line"])
        chain.confirm("GOAL_OK", answered)
        return chain

    def test_3b_a_reached_goal_stays_after_the_sale(self):
        chain = self.goal_chain()
        cell = self.ran(chain, "2026-09-11")
        self.assertEqual((cell["state"], cell["goal_on"], cell["sell_all"]), ("GOAL", "2026-09-11", ["TQQQ"]))
        self.ran(chain, "2026-09-14")
        for gone in (["2026-09-11"], ["2026-09-10"], ["2026-09-10", "2026-09-11"]):
            cell = self.ran(chain, "2026-09-15", **without(*(("TQQQ", day) for day in gone)))
            self.assertEqual((cell["state"], cell["goal_on"], cell["sell_all"]), ("GOAL", "2026-09-11", []), cell["line"])
            self.assertNotEqual(cell["buy"], "TQQQ")
            chain.decision_file("2026-09-15").unlink()

    # 4b and 5b. The S7 review lines stop at the first missing close of a symbol that is still held (rule D5), so every
    # later total is unconfirmed too: while the boost product is held the engine says each day that it cannot measure,
    # and judges the days again when the close is back. After the sale only that one day is left out.

    SOLD_AGAIN = [("2026-10-01", {}, "17300.00"), ("2026-10-02", {"QQQ": 40}, "300.00")]

    def test_4b_the_stop_line_keeps_its_base_when_that_close_goes_missing_after_the_sale(self):
        """The day after the purchase is far above the base (a base taken there stops too early) or below it (never)."""
        for name, next_day, last_price, halted in (("no stop", 130, 372, None), ("stop", 80, 305, "2026-10-06")):
            qqq = {**QQQ_DOWN, "2026-10-02": 425, "2026-10-05": 372, "2026-10-06": last_price, LAST: last_price}
            tqqq = {DAYS[0]: 90, "2026-09-02": 100, "2026-09-03": next_day, "2026-09-04": 95, LAST: 50}
            answers = []
            for hole in ({}, without(("TQQQ", "2026-09-02"))):
                chain = self.chain(qqq=qqq, tqqq=tqqq, history=[*SWITCHED, *self.SOLD_AGAIN])
                for session in (AUGUST, "2026-09-01", "2026-09-02", "2026-09-03", SEPTEMBER, "2026-10-01", "2026-10-02"):
                    cell = self.ran(chain, session)
                    self.assertIsNone(cell["halted_on"])
                cells = [self.ran(chain, session, **hole) for session in ("2026-10-05", "2026-10-06", "2026-10-07")]
                answers.append([(cell["state"], cell["halted_on"], cell["base_on"], cell["stop_ratio"], cell["line"]) for cell in cells])
            with self.subTest(name):
                self.assertEqual(answers[0], answers[1])
                self.assertEqual([item[1:3] for item in answers[0]],
                                 [(None, "2026-09-02"), (halted, "2026-09-02"), (halted, "2026-09-02")])

    def test_4b_while_the_boost_product_is_held_it_says_that_the_stop_line_is_not_measured(self):
        higher = {**TQQQ_STOP, "2026-09-03": 130, "2026-09-04": 100, "2026-09-22": 45}
        for name, tqqq, halted in (("no stop", higher, None), ("stop", TQQQ_STOP, "2026-09-22")):
            with self.subTest(name):
                chain = self.chain(qqq=QQQ_UP, tqqq=tqqq)
                for session in (AUGUST, "2026-09-01", "2026-09-02", "2026-09-03", "2026-09-18"):
                    self.ran(chain, session)
                for session in ("2026-09-21", "2026-09-22"):
                    cell = self.ran(chain, session, **without(("TQQQ", "2026-09-02")))
                    self.assertEqual((cell["halted_on"], cell["sell_all"], cell["buy"], cell["base_on"]), (None, [], None, None))
                    self.first_push(chain, "총자산 미확정이라 끄는 선을 못 잼")
                cell = self.ran(chain, "2026-09-23")  # the close is back: judged on its own day
                self.assertEqual((cell["halted_on"], cell["base_on"], cell["sell_all"]),
                                 (halted, "2026-09-02", ["TQQQ"] if halted else []))

    def test_5b_the_owners_goal_answer_counts_although_the_day_near_the_goal_is_gone(self):
        hole = without(("TQQQ", "2026-09-10"))
        history = [*SWITCHED, ("2026-10-01", {}, "36500.00"), ("2026-10-02", {"QQQ": 85}, "300.00")]
        chain = self.goal_chain(qqq=QQQ_DOWN, history=history, answered="2026-10-05")
        for session in (SEPTEMBER, "2026-10-01", "2026-10-02"):
            self.ran(chain, session)
        cell = self.ran(chain, "2026-10-05", **hole)
        self.assertEqual((cell["state"], cell["goal_on"]), ("GOAL", "2026-10-05"), cell["line"])
        chain = self.goal_chain()
        cell = self.ran(chain, "2026-09-11", **hole)  # still held: no confirmed total, so not decided and said
        self.assertEqual((cell["goal_on"], cell["buy"]), (None, None))
        self.first_push(chain, "총자산 미확정")
        self.assertEqual(self.ran(chain, "2026-09-14")["goal_on"], "2026-09-11")

    def test_with_complete_data_the_records_change_nothing(self):
        """Test 11 on the real runs: the review without the earlier results' records is the same to the letter."""
        cases = (self.exit_chain(), "2026-10-01"), (self.stop_chain(), "2026-09-23"), (self.goal_chain(), "2026-09-11")
        for chain, session in cases:
            self.ran(chain, session)
            with_records = json.dumps(chain.world.review(), sort_keys=True)
            with mock.patch.object(growth_engine_inputs, "record_cells", return_value=[]):
                self.assertEqual(json.dumps(chain.world.review(), sort_keys=True), with_records)


class HolidayTests(RecordCase):
    """Test 6: a day without a new session."""

    def quiet(self, env, **overrides):
        folder = env.output / KST_DAYS[0]
        folder.mkdir()
        for name in ("result.json", "reconcile.json", "kiwoom_broker_snapshot.shadow.json"):
            (folder / name).write_bytes((env.day_dir / name).read_bytes())
        decision = env.run(now=base._morning(KST_DAYS[0]), **overrides)
        self.assertTrue(decision["no_new_session"])
        env.today = KST_DAYS[0]
        return decision

    def changes(self):
        return {"pause": lambda env: env.world.start(paused=LAST), "stop": lambda env: env.world.start(stopped=LAST),
                "broken": lambda env: growth_engine_inputs.start_path(env.state).write_text("{", encoding="utf-8"),
                "gone": lambda env: growth_engine_inputs.start_path(env.state).unlink()}

    def test_a_switch_on_is_withdrawn_when_the_start_record_changed(self):
        for name, change in self.changes().items():
            with self.subTest(name):
                env = self.env()
                self.assertEqual(self.cell(env.run())["buy"], "TQQQ")
                change(env)
                cell = self.cell(self.quiet(env))
                self.assertEqual((cell["buy"], cell["sell_all"], cell["target"], cell["switch_due"]), (None, [], None, False))
                self.assertNotIn("TQQQ 사기", self.first_push(env, "켜기 거둠, TQQQ를 사지 않음"))
                # A purchase made anyway in the next session is not the engine's any more.
                self.assertFalse(growth_engine_inputs.allowed_sessions(
                    ["2026-10-12"], [*DAYS, "2026-10-12"], env.output, "TQQQ")["2026-10-12"])

    def test_an_exit_and_an_unchanged_record_are_sent_again_as_they_are(self):
        for name, change in {**self.changes(), "nothing": lambda env: None}.items():
            with self.subTest(name):
                env = self.riding(up=False)
                first = self.cell(env.run())
                self.assertEqual(first["sell_all"], ["TQQQ"])
                change(env)
                self.assertEqual(self.cell(self.quiet(env)), first)
                self.first_push(env, "TQQQ(종가에 무조건) 모두 팔기")
        env = self.env()
        first = self.cell(env.run())
        self.assertEqual(self.cell(self.quiet(env)), first)

    def test_the_review_of_that_day_knows_the_exit_of_the_day_before(self):
        chain = self.exit_chain()
        chain.view(SEPTEMBER, gone={("QQQ", HOLE)})  # the same session judged again, now with a close missing
        review = chain.world.review()
        self.assertEqual((review["engine"]["verdicts"][-1][1], review["engine"]["kept_verdict"]), (None, "DOWN"))
        self.assertEqual((review["engine"]["riding"], review["engine"]["off"], review["engine"]["ceiling_total"]), (False, True, None))
        self.assertNotEqual(review["band"]["state"], "ENGINE_BOOST")


class SuspectedSplitTests(RecordCase):
    """Test 7: the boost product splits 3:1 and the split is not recorded on the first day."""

    def test_nothing_of_the_day_is_made_permanent(self):
        chain = self.chain(qqq=QQQ_UP, history=[*SWITCHED, ("2026-09-23", {"TQQQ": 1005}, "300.00")])
        for day, bar in chain.whole["TQQQ"]["raw"]["sessions"].items():
            if day >= "2026-09-22":
                bar["close"] = round(bar["close"] / 3, 4)
        for session in (AUGUST, "2026-09-01", "2026-09-02", "2026-09-21"):
            self.ran(chain, session)
        cell = self.ran(chain, "2026-09-22")
        self.assertEqual((cell["state"], cell["sell_all"]), ("HALTED", ["TQQQ"]), cell["line"])
        self.assertEqual([cell[key] for key in ("halted_on", "goal_on", "goal_near_on", "base_on", "ratio_on")], [None] * 5)
        self.first_push(chain, "분할 의심, 팔기 전에 보유 수량부터 확인")
        chain.world.actions = {"status": "OK", "actions": [
            {"symbol": "TQQQ", "effective_session": "2026-09-22", "new_shares": 3, "old_shares": 1}]}
        cell = self.ran(chain, "2026-09-23")
        self.assertEqual((cell["state"], cell["halted_on"], cell["sell_all"]), ("BOOST", None, []), cell["line"])
        self.first_push(chain, "앞서 알린 TQQQ 팔기를 거둠")


class BrokenResultTests(RecordCase):
    """Test 8: one decision.json of the earlier days cannot be read or has another shape."""

    ODD = {"no names": {"names": None}, "other names": {"names": {"boost": "TQQQ"}}, "session": {"session": 20260930},
           "odd session": {"session": "yesterday"}, "month end": {"last_month_end": "2026-09-30"},
           "month end day": {"last_month_end": {"session": 9, "verdict": "UP", "reason": None}},
           "verdict": {"last_month_end": {"session": "2026-09-30", "verdict": ["UP"], "reason": None}},
           "target": {"target": ["QQQ"]}, "sell_all": {"sell_all": None}, "ratio": {"stop_ratio": "0.9"},
           "ratio true": {"stop_ratio": True}, "halted_on": {"halted_on": 7}, "base_on": {"base_on": ["2026-09-02"]}}

    def broken(self, path):
        """Each way to break the file, one after another; the file is as before afterwards."""
        before = path.read_bytes()
        cell = load_json(path)["growth_engine"]
        for name, content in {"unreadable": b"{broken", "a list": b"[]", "no cell": b"{}", "cell is text": b'{"growth_engine": "x"}'}.items():
            path.write_bytes(content)
            yield name
        for name, change in self.ODD.items():
            write_json(path, {"growth_engine": {**cell, **change}})
            yield name
        for key in growth_engine_inputs.RECORD_KEYS:
            write_json(path, {"growth_engine": {name: value for name, value in cell.items() if name != key}})
            yield "without " + key
        path.unlink()
        yield "no file"
        path.write_bytes(before)

    def test_one_broken_result_does_not_change_the_answer(self):
        down = self.exit_chain()
        self.ran(down, "2026-10-01")
        stop = self.stop_chain(("2026-09-22", "2026-09-23"))
        # Not the 3 sessions before the purchase: without them it is a boost product nobody asked for (approved rule).
        for chain, session, hole, files in (
                (down, "2026-10-02", ("QQQ", HOLE), ("2026-09-02", SEPTEMBER, "2026-10-01")),
                (stop, "2026-09-24", ("TQQQ", "2026-09-22"), ("2026-09-02", "2026-09-21", "2026-09-22", "2026-09-23"))):
            chain.view(session, gone={hole})
            whole = chain.world.review()["engine"]
            self.assertEqual((whole["off"], whole["riding"], whole["alien"], whole["ceiling_total"]), (True, False, False, None))
            for day in files:
                for name in self.broken(chain.decision_file(day)):
                    with self.subTest(f"{day} {name}"):
                        self.assertEqual(chain.world.review()["engine"], whole)

    def test_a_real_run_after_a_broken_result(self):
        for content in ("{broken", '{"growth_engine": {"session": "2026-10-01"}}'):
            with self.subTest(content):
                chain = self.exit_chain()
                self.ran(chain, "2026-10-01")
                chain.decision_file(SEPTEMBER).write_text(content, encoding="utf-8")
                self.assert_exit(chain, self.ran(chain, "2026-10-02", **without(("QQQ", HOLE))), 3)


class OffStaysOffTests(EngineCase):
    """Test 9: no start record and no boost product, with engine cells of an engine that ended."""

    def test_earlier_cells_are_not_read_while_off(self):
        env = self.env(start=False)
        env.write_good_news()
        plain = env.run()
        env.earlier(DAYS[-3], target="TQQQ", buy="TQQQ", state="BOOST")
        env.exit_asked()
        for path in env.output.glob("*/decision.json"):  # only the engine's cell is new to the run
            if path.parent.name != RUN_DAY:
                write_json(path, {**load_json(path), "f6_ran": False, "attributed_orders": []})
        with mock.patch.object(growth_engine_inputs, "record_cells", side_effect=AssertionError("read")), \
                mock.patch.object(growth_engine_inputs, "allowed_sessions", side_effect=AssertionError("read")), \
                mock.patch.object(growth_engine, "standing", side_effect=AssertionError("asked")):
            decision = env.run()
        self.assertNotEqual(decision["status"], "FAIL", decision["reasons"])
        self.assertNotIn("growth_engine", decision)
        self.assertEqual([alert for alert in decision["alerts"] if alert["code"] == "ENGINE"], [])
        self.assertEqual((decision["tickets"], decision["exposure"]), (plain["tickets"], plain["exposure"]))

    def test_an_old_cell_does_not_come_back_on_a_day_without_a_result(self):
        def kill(env):
            write_json(env.config, {**load_json(env.config), "kill_switch": True})

        def t1(env):
            write_json(env.day_dir / "result.json", {"status": "FAIL"})

        # The runs of 2026-09-09 and 2026-09-10 are 31 and 30 days before RUN_DAY.
        for session, kept in (("2026-09-08", False), ("2026-09-09", True)):
            for change in (kill, t1):
                with self.subTest(session=session, change=change.__name__):
                    env = self.env(start=False)
                    env.exit_asked(session)
                    change(env)
                    decision = env.run()
                    self.assertEqual(decision["status"], "HOLD")
                    self.assertEqual("growth_engine" in decision, kept)
                    self.assertEqual(any(alert["code"] == "ENGINE" for alert in decision["alerts"]), kept)

    def test_the_day_after_a_holiday_reads_no_start_record_while_off(self):
        env = self.env(start=False)
        env.exit_asked("2026-09-08")
        self.assertNotIn("growth_engine", env.run())
        with mock.patch.object(growth_engine_inputs, "read_start", side_effect=AssertionError("read")):
            decision = HolidayTests.quiet(self, env)
        self.assertEqual(decision["status"], "OK", decision["reasons"])
        self.assertNotIn("growth_engine", decision)
        self.assertEqual([alert for alert in decision["alerts"] if alert["code"] == "ENGINE"], [])


class WithoutStartTests(RecordCase):
    """Test 10: a boost product held without a start record."""

    def held(self) -> Chain:
        chain = self.chain(qqq=QQQ_BACK, history=[(DAYS[0], {"TQQQ": 335}, "300.00")], start=None)
        for day, session in enumerate((AUGUST, "2026-09-01"), 1):
            cell = self.ran(chain, session)
            self.assertEqual((cell["sell_all"], cell["due_day"], cell["ceiling_total"]), (["TQQQ"], day, None), cell["line"])
        return chain

    def test_a_new_month_end_up_withdraws_the_exit(self):
        chain = self.held()
        self.assertEqual(self.ran(chain, "2026-09-02", **without(("QQQ", "2026-08-20")))["sell_all"], ["TQQQ"])
        cell = self.ran(chain, SEPTEMBER)
        self.assertEqual((cell["sell_all"], cell["ceiling_total"], cell["last_month_end"]["verdict"]), ([], None, "UP"))
        self.first_push(chain, "앞서 알린 TQQQ 팔기를 거둠")

    def test_a_recorded_stop_keeps_the_exit(self):
        chain = self.held()
        path = chain.decision_file("2026-09-01")
        record = load_json(path)
        record["growth_engine"].update(halted_on="2026-09-01", state="HALTED")
        write_json(path, record)
        cell = self.ran(chain, SEPTEMBER)
        self.assertEqual((cell["sell_all"], cell["ceiling_total"], cell["last_month_end"]["verdict"]), (["TQQQ"], None, "UP"))


if __name__ == "__main__":
    unittest.main()
