"""buy-joint (user decision 2026-12-24): the independent check (docs/claude/t2rc-oracle.py) computes the one-buy-a-day rule
itself. o01-o13 of docs/claude/buy-joint-builder-prompt.md section 5 (the number is in the test name).

The end-to-end cases use the folder of test_growth_engine_oracle.OracleTests (real calendar, synthetic prices, cards and
account - TEST_ONLY); the several-day cases are the chains of test_auto_core_one_buy. The repository's workspace/outputs is
neither read nor written.
"""

from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))

import test_auto_core_one_buy as chains  # noqa: E402  (modules, so their cases are not collected twice)
import test_growth_engine_oracle as engine_oracle  # noqa: E402
from test_auto_core_decide import EMPTY_JOURNAL, LAST, RUN_DAY, _as_of  # noqa: E402
from test_s7_calendar_binding import build_authority_root  # noqa: E402
from validation_common import load_json, write_json  # noqa: E402

tk, helpers, ONE_BUY = chains.tk, chains.helpers, chains.ONE_BUY
READER = TESTS.parents[1] / "docs/claude/scheduled-prompts/auto-core-alert/read.py"
EARLIER = "2026-10-08"      # a KST day before the run day: its record is an earlier confirmation
PREVIOUS_RUN = "2026-10-09"  # the run day that evaluated the session before LAST


def verdict(result):
    return json.dumps({key: result.get(key) for key in ("verdict", "reason", "c1", "ticket_leaks", "requirements", "tickets")},
                      ensure_ascii=False, default=str)[:4000]


def buys(decision):
    return [ticket["ticker"] for ticket in decision["tickets"] if ticket["side"] == "buy"]


def held_back(day, decision_path, check_path):
    """The symbols the 08:50 alert holds back, by side (the real reader script)."""
    done = subprocess.run([sys.executable, "-X", "utf8", str(READER), day, "-", str(decision_path), str(check_path)],
                          capture_output=True, encoding="utf-8")
    if done.returncode:
        raise AssertionError(done.stderr)
    lines = [line.split(" ", 3)[2:] for line in done.stdout.splitlines() if line.startswith("D HOLD ")]
    return {side: names.split(",") for side, names in lines}


class OneBuyCase(engine_oracle.OracleTests):
    """OracleTests' folder with more buys on the evaluation session. DELL ranks before MU, MU before PWR (code order)."""

    test_the_check_agrees_and_still_sees_a_lost_ticket = None   # they run in test_growth_engine_oracle
    test_without_the_cell_the_check_is_as_before = None

    PRICES = {"DELL": (300, 3.0, 0.2), "PWR": (400, 3.0, 0.2)}

    def exit_env(self, *, start, news=True, world=None):
        env = super().exit_env(start=start, news=news, world=world)
        registry, watch = load_json(env.registry), load_json(env.watchlist)
        for code in self.codes:
            if code != "MU":
                registry["symbols"][code] = {**registry["symbols"]["MU"], "trigger_set": code,
                                             "static_evidence": chains.static(code)}
                watch["members"].append({**watch["members"][0], "code": code})
                env.bars[code] = helpers.bars(code, env.world.days, helpers.zigzag(len(env.world.days), *self.PRICES[code]))
            env.world.policy["portfolio_exposure_policy"]["nominal_multipliers"].setdefault(code, 1)
        if self.soxl_closes is not None:
            registry["symbols"]["SOXL"].update(card_action="HOLD", static_evidence=[])
            closes = self.soxl_closes[-len(env.world.days):]
            env.bars["SOXL"] = helpers.bars("SOXL", env.world.days, closes)
        write_json(env.registry, registry)
        write_json(env.watchlist, watch)
        write_json(env.alert, env.world.policy)
        config = load_json(env.config)
        write_json(env.config, {**config, "decision_mode": "apply"})
        (env.docs / "m6-relative-comparison-7stock-TEST.md").write_text("MU SOXL DELL PWR", encoding="utf-8")
        self.facts(env, self.codes)
        return env

    @staticmethod
    def facts(env, codes):
        """A new official fact for every symbol of `codes`."""
        env.write_good_news()
        record = load_json(env.research_root / RUN_DAY / "research-record.json")
        fact, earnings = record["official_facts"][0], record["earnings"]["MU"]
        env.write_research(facts=[{**fact, "fact_id": f"{code}-FACT-1", "symbol": code} for code in codes],
                           earnings={code: dict(earnings) for code in ("DELL", "MU", "PWR")})

    def folder(self, *codes, holdings=None, cash="30000.00", soxl_closes=None, engine=False):
        """soxl_closes: SOXL is held without an exit card, on these closes."""
        self.codes, self.soxl_closes = codes or ("DELL", "MU"), soxl_closes
        real = engine_oracle.World
        account = {"SOXL": 40} if holdings is None else holdings
        world = lambda history, **kw: real(history=[(history[0][0], account, cash)], **kw)  # noqa: E731
        with mock.patch.object(engine_oracle, "World", world):
            return self.tree(start=engine)

    def day_after(self, env, first):
        """`env` as the morning after a decision that put MU off (made from the record `first`); no new fact today."""
        previous = _as_of(json.loads(json.dumps(first, default=str)), PREVIOUS_RUN)
        previous.update(tickets=[], blocked=[{"symbol": "MU", "side": "buy", "reasons": [ONE_BUY]}])
        previous["dashboard"]["orders"] = []
        self.assertNotEqual(previous["evaluation_session"], LAST)
        (env.output / PREVIOUS_RUN).mkdir(exist_ok=True)
        write_json(env.output / PREVIOUS_RUN / "decision.json", previous)
        (env.day_dir / "decision.json").unlink()
        shutil.rmtree(env.day_dir / "s7")            # the review file of the record's own run
        write_json(env.journal, EMPTY_JOURNAL)
        self.facts(env, ())                         # no new fact: MU opens only because it waits

    def confirmed_earlier(self, env):
        """An earlier apply-mode check of this same calculator that confirmed a buy and a sell."""
        tickets = [{"ticket_id": f"TEST-{side}", "side": side, "match": True} for side in ("buy", "sell")]
        folder = env.output / EARLIER
        folder.mkdir(exist_ok=True)
        write_json(folder / "t2rc-check.json", {
            "day_kst": EARLIER, "verdict": "MATCH", "oracle_sha256": self.oracle.sha256_lf(str(engine_oracle.ORACLE_PATH)),
            "decision": {"decision_mode": "apply"}, "tickets": tickets,
            "c3": {side: {"today_all_match": True} for side in ("buy", "sell")}})

    def held_back(self, env):
        return held_back(RUN_DAY, env.day_dir / "decision.json", env.root / "check.json")

    def assert_buys_closed(self, env, result, symbols):
        self.assertEqual((result["c3"]["buy"]["confirmed_before"], result["c3"]["buy"]["matched"]), ([], []))
        self.assertFalse(result["c3"]["buy"]["entry_allowed"])
        self.assertEqual(self.held_back(env).get("매수"), list(symbols))


class OneDayTests(OneBuyCase):
    def test_o01_the_first_buy_matches_and_nothing_is_missing(self):
        env = self.folder("DELL", "MU", "PWR")
        decision = self.decide(env)
        self.assertEqual([(t["ticker"], t["side"]) for t in decision["tickets"]], [("SOXL", "sell"), ("DELL", "buy")])
        result = self.check(env)
        self.assertEqual((result["verdict"], result["ticket_leaks"]), ("MATCH", []), verdict(result))
        self.assertEqual([item["match"] for item in result["tickets"]], [True, True])
        self.assertEqual(self.held_back(env), {})

    def test_o02_another_buy_than_the_first_is_a_mismatch(self):
        env = self.folder()
        with mock.patch.object(tk, "buy_rank", lambda evidence, symbol: (symbol != "MU", 0, symbol)):
            self.assertEqual(buys(self.decide(env)), ["MU"])
        result = self.check(env)
        self.assertEqual(result["verdict"], "MISMATCH", verdict(result))
        self.assertEqual([(leak["symbol"], leak["side"]) for leak in result["ticket_leaks"]], [("DELL", "buy")])
        self.assertEqual([item["match"] for item in result["tickets"]], [True, True], verdict(result))

    def test_o03_two_or_three_buys_are_all_wrong_and_close_the_buy_side(self):
        for codes in (("DELL", "MU"), ("DELL", "MU", "PWR")):
            with self.subTest(codes=codes):
                env = self.folder(*codes)
                with chains.no_rule():
                    self.assertEqual(buys(self.decide(env)), list(codes))
                self.confirmed_earlier(env)
                result = self.check(env)
                self.assertEqual(result["verdict"], "MISMATCH", verdict(result))
                self.assertEqual({item["ticker"]: item["match"] for item in result["tickets"]},
                                 {"SOXL": True, **{code: False for code in codes}})
                self.assert_buys_closed(env, result, codes)
                self.assertEqual(result["c3"]["sell"]["confirmed_before"], [EARLIER])
                self.assertNotIn("매도", self.held_back(env))
                write_json(env.state, {**load_json(env.state), "test_only": 1})  # an input changed after the run
                result = self.check(env)
                self.assertEqual((result["verdict"], result["reason"]), ("NOT_CHECKED", "INPUT_SHA_MISMATCH"))
                self.assert_buys_closed(env, result, codes)
                self.assertEqual(result["c3"]["sell"]["confirmed_before"], [EARLIER])
                self.assertNotIn("매도", self.held_back(env))

    def test_o03b_one_buy_keeps_the_earlier_confirmation(self):
        env = self.folder()
        self.assertEqual(buys(self.decide(env)), ["DELL"])
        self.confirmed_earlier(env)
        write_json(env.state, {**load_json(env.state), "test_only": 1})
        result = self.check(env)
        self.assertEqual((result["verdict"], result["c3"]["buy"]["confirmed_before"]), ("NOT_CHECKED", [EARLIER]))
        self.assertEqual(self.held_back(env), {})

    def test_o03c_two_buys_on_an_index_engine_day_are_wrong_too(self):
        env = self.folder()
        with chains.no_rule():
            decision = self.decide(env)
        decision["growth_engine"] = {"suppress_new_buys": True}
        write_json(env.day_dir / "decision.json", decision)
        result = self.check(env)
        self.assertTrue(result["growth_engine_suppressed"])
        self.assertEqual([item["match"] for item in result["tickets"] if item["side"] == "buy"], [False, False])

    def test_o04_no_buy_where_one_belongs_is_a_leak(self):
        env = self.folder()
        with mock.patch.object(tk, "_one_buy", lambda ctx, tickets, blocked: [t for t in tickets if t["side"] != "buy"]):
            self.assertEqual(buys(self.decide(env)), [])
        result = self.check(env)
        self.assertEqual(result["verdict"], "MISMATCH")
        self.assertIn("DELL", [leak["symbol"] for leak in result["ticket_leaks"] if leak["side"] == "buy"])

    def test_o06_two_buys_written_into_the_decision_are_seen(self):
        env, seen, real = self.folder(), [], tk._one_buy

        def spy(ctx, tickets, blocked):
            seen.append(copy.deepcopy(tickets))
            return real(ctx, tickets, blocked)

        with mock.patch.object(tk, "_one_buy", spy):
            decision = self.decide(env)
        self.assertEqual(buys(decision), ["DELL"])
        result = self.check(env)
        self.assertEqual((result["verdict"], result["ticket_leaks"]), ("MATCH", []), verdict(result))
        second = next(ticket for ticket in seen[-1] if ticket["ticker"] == "MU")
        decision["tickets"].append(second)
        write_json(env.day_dir / "decision.json", decision)
        result = self.check(env)
        self.assertEqual(result["verdict"], "MISMATCH", verdict(result))
        self.assertEqual([item["match"] for item in result["tickets"]], [True, False, False])
        self.assertTrue(all(item["items"]["one_buy"]["core_buys"] == 2 for item in result["tickets"] if item["side"] == "buy"))

    def test_o07_the_waiting_buy_matches_the_next_day(self):
        env = self.folder()
        self.day_after(env, self.decide(env))
        decision = self.decide(env)
        self.assertEqual(buys(decision), ["MU"], decision["blocked"])
        self.assertIn({"symbol": "MU", "side": "buy", "trigger": ONE_BUY}, decision["candidates"])
        result = self.check(env)
        self.assertEqual((result["verdict"], result["ticket_leaks"]), ("MATCH", []), verdict(result))

    def test_o07b_an_index_engine_day_ends_the_wait_on_both_sides(self):
        env = self.folder(engine=True)              # the real index engine blocks every new buy (c07)
        self.day_after(env, self.decide(env))
        decision = self.decide(env)
        self.assertTrue(decision["growth_engine"]["suppress_new_buys"])
        self.assertEqual([(t["ticker"], t["side"]) for t in decision["tickets"]], [("SOXL", "sell")])
        self.assertIn("MU", chains.opened(decision))
        self.assertEqual(chains.reasons_of(decision, "MU"), [chains.decide_module.ENGINE_PAUSE])
        result = self.check(env)
        self.assertEqual((result["verdict"], result["ticket_leaks"]), ("MATCH", []), verdict(result))

    def test_o09_the_rank_reads_the_same_evidence(self):
        env = self.folder()
        decision = self.decide(env)
        detail = self.check(env)["circuit_detail"]
        for code in ("DELL", "MU"):
            core, mine = decision["evidence"][code]["buy"], detail[code]["buy"]
            self.assertTrue(core["new_strong"], code)
            self.assertEqual((len(mine["strong"]), len(mine["weak_kinds"])), (len(core["strong"]), len(core["weak_kinds"])), code)

    def test_o12_a_full_3x_cell_leaves_no_index_buy_on_either_side(self):
        closes = chains.tickets_tests.soxl_two_new_cues()
        for held, cash in ((90, "91455.00"), (105, "89447.50")):
            with self.subTest(held=held):
                env = self.folder(holdings={"SOXL": held}, cash=cash, soxl_closes=closes)
                self.facts(env, ())
                decision = self.decide(env)
                self.assertIn("SOXL", chains.opened(decision))
                self.assertNotIn("SOXL", buys(decision))
                result = self.check(env)
                self.assertEqual((result["verdict"], result["ticket_leaks"]), ("MATCH", []), verdict(result))


class ThreeTimesCapTests(OneBuyCase):
    """The oracle's own largest weight (w_star) against the largest weight the S7 review lets through."""

    def targets(self, holdings, symbol, *, cap=True):
        closes = helpers.zigzag(94, 100, 1.0, 0.0) + [100.0]      # 60 shares are 6% of 100,000
        env = self.folder(holdings=holdings, cash=str(100000 - 100 * holdings.get("SOXL", 0)) + ".00", soxl_closes=closes)
        review = env.world.review(proposals=[
            {"kind": "new_buy_within_band", "symbol": symbol, "target_weight": step / 100} for step in range(1, 14)])
        passing = [round((item["index"] + 1) / 100, 3) for item in review["recommendations"]["proposals"]
                   if item["status"] == "DISPLAY"]
        policy = copy.deepcopy(env.world.policy["portfolio_exposure_policy"])
        if not cap:
            del policy["leveraged_3x_weight_cap"]
        calendar = self.oracle.Calendar(str(env.root))
        context = self.oracle.Context(str(env.root), calendar, LAST, ["SOXL", "SOXX", "TQQQ"], [])
        stub = {"ctx": context, "dec": {"evaluation_session": LAST}, "policy": policy, "mult_of": self.oracle.mult_fn(policy),
                "held": holdings, "s7": review}
        weights, _ = self.oracle.weights_now(stub)
        return self.oracle.w_star(stub, weights, symbol), max(passing, default=None)

    def test_o11_the_largest_weight_is_the_one_s7_lets_through(self):
        for holdings, symbol, expected in (({}, "SOXL", 0.10), ({"SOXL": 60}, "TQQQ", 0.04)):
            with self.subTest(symbol=symbol):
                mine, passed = self.targets(holdings, symbol)
                self.assertEqual(passed, expected)
                self.assertAlmostEqual(mine, passed)

    def test_o13_without_the_cap_section_there_is_no_target(self):
        self.assertIsNone(self.targets({}, "SOXL", cap=False)[0])


class SeveralDaysTests(chains.ChainCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle = engine_oracle.load_oracle()

    def test_o05_two_buys_carried_to_a_day_without_a_session_close_the_buy_side(self):
        for rule, expected in ((False, ["DELL", "MU"]), (True, None)):
            with self.subTest(one_buy=rule):
                chain = self.chain(decision_mode="apply", holidays=(chains.S2,))
                day, quiet = chains.morning_of(chains.S1), chains.morning_of(chains.S2)
                with mock.patch.object(tk, "_one_buy", tk._one_buy) if rule else chains.no_rule():
                    chain.morning(day, session=chains.S1, facts=("DELL", "MU"))
                decision = chain.morning(quiet, session=chains.S1)
                self.assertTrue(decision["no_new_session"])
                carried = [order["ticker"] for order in decision["dashboard"]["orders"] if order["side"] == "buy"]
                self.assertEqual((decision["tickets"], carried), ([], expected or ["DELL"]))
                repo = chain.root / "repo"
                build_authority_root(repo)
                target = repo / "workspace/outputs/auto-core"
                for name in (day, quiet):
                    (target / name).mkdir(parents=True)
                    (target / name / "decision.json").write_bytes((chain.output / name / "decision.json").read_bytes())
                write_json(target / day / "t2rc-check.json", {
                    "day_kst": day, "verdict": "MATCH", "oracle_sha256": self.oracle.sha256_lf(str(engine_oracle.ORACLE_PATH)),
                    "decision": {"decision_mode": "apply"}, "tickets": [{"ticket_id": "T", "side": "buy", "match": True}],
                    "c3": {"buy": {"today_all_match": True}}})
                out = chain.root / "check.json"
                args = SimpleNamespace(repo=str(repo), day=quiet, out=str(out), ignore_input_sha=False)
                with mock.patch.object(sys, "stderr", mock.MagicMock()):
                    self.oracle.cmd_check(args)
                result = load_json(out)
                self.assertEqual(result["verdict"], "NOT_CHECKED")
                self.assertEqual((result["c3"]["buy"]["confirmed_before"], result["c3"]["buy"]["matched"]),
                                 ([] if expected else [day], []))
                self.assertEqual(held_back(quiet, target / quiet / "decision.json", out).get("매수"), expected)

    def test_o08_both_sides_open_the_same_waiting_buys(self):
        for name, (chain, expected) in self.every_case():
            following = dict(zip(chain.calendar, chain.calendar[1:]))
            calendar = SimpleNamespace(next_session=following.get)
            for session, symbols in expected:
                with self.subTest(name, session=session):
                    newest = [day for day in sorted(path.parent.name for path in chain.output.glob("*/decision.json"))
                              if day < chains.morning_of(session)][-1]
                    try:
                        previous = load_json(chain.output / newest / "decision.json")
                    except ValueError:
                        previous = None             # the check itself stops on an unreadable record
                    self.assertEqual(chain.waiting(session), symbols)
                    self.assertEqual(self.oracle.put_off_buys(previous, calendar, session), symbols)


class ListTests(unittest.TestCase):
    def test_o10_the_approved_products_are_the_same(self):
        oracle = engine_oracle.load_oracle()
        self.assertEqual(sorted(oracle.REQ_PRODUCTS), sorted(tk.APPROVED_BUY))
        self.assertNotIn("QQQ", oracle.REQ_PRODUCTS)


if __name__ == "__main__":
    unittest.main()
