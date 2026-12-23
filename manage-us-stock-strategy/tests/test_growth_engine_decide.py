"""engine-3x tests 2, 4-12, 14, 15, 17-19 through the decide run and the phone alert reader (docs/claude/engine-3x-builder-prompt.md).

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
from decimal import Decimal
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "manage-us-stock-strategy/tests"))

import test_auto_core_decide as base  # noqa: E402  (also puts scripts and fixtures on the path)
import auto_core_rules as rules  # noqa: E402
import growth_engine  # noqa: E402
import helpers  # noqa: E402
from test_growth_engine_review import DAYS, GOAL, LAST, RIDING, World, test_policy  # noqa: E402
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
        self.world, self.bars = world, world.bars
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
        done = subprocess.run([sys.executable, "-X", "utf8", str(READER), RUN_DAY, "-",
                               str(self.day_dir / "decision.json"), "-", *map(str, reruns)], capture_output=True, encoding="utf-8")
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


if __name__ == "__main__":
    unittest.main()
