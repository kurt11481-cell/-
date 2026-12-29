"""exit-buy: the independent check (docs/claude/t2rc-oracle.py) computes the card rule itself and reads the facts that only an
earlier record holds. p01-p12 of docs/claude/exit-buy-builder-prompt.md section 5 (the number is in the test name).

Folders and chains are those of test_t2rc_one_buy and test_auto_core_one_buy (real calendar, synthetic prices, cards and
account - TEST_ONLY). The repository's workspace/outputs is neither read nor written.
"""

from __future__ import annotations

import shutil
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))

import test_auto_core_exit_buy as exit_buy  # noqa: E402  (modules, so their cases are not collected twice)
import test_growth_engine_oracle as engine_oracle  # noqa: E402
import test_t2rc_one_buy as one_buy  # noqa: E402
from test_auto_core_decide import EMPTY_JOURNAL, LAST, RUN_DAY  # noqa: E402
from validation_common import load_json, write_json  # noqa: E402

chains, tk, ONE_BUY = one_buy.chains, one_buy.tk, one_buy.ONE_BUY
verdict, buys = one_buy.verdict, one_buy.buys


def leaks_of(result):
    return [(leak["symbol"], leak["side"]) for leak in result["ticket_leaks"]]


class ExitBuyCase(one_buy.OneBuyCase):
    def cards(self, env, **cards):
        """{symbol: (action, trim size)} written into the folder's registry."""
        registry = load_json(env.registry)
        for symbol, (action, trim) in cards.items():
            registry["symbols"][symbol].update(card_action=action, trim_target_weight=trim)
        write_json(env.registry, registry)

    def fresh(self, env):
        """The folder as before its decide run (no decision, no S7 review, an empty journal)."""
        (env.day_dir / "decision.json").unlink()
        shutil.rmtree(env.day_dir / "s7")
        write_json(env.journal, EMPTY_JOURNAL)

    def matched(self, env):
        result = self.check(env)
        self.assertEqual((result["verdict"], result["ticket_leaks"]), ("MATCH", []), verdict(result))
        self.assertTrue(all(item["match"] for item in result["tickets"]), verdict(result))
        return result


class CardTests(ExitBuyCase):
    CLOSED = (("EXIT", None), ("TRIM", None))

    def test_p01_a_closed_card_is_no_missing_ticket(self):
        for card in self.CLOSED:
            with self.subTest(card=card):
                env = self.folder()
                self.cards(env, DELL=card)
                decision = self.decide(env)
                self.assertEqual(buys(decision), ["MU"], decision["blocked"])
                self.matched(env)

    def test_p02_a_buy_of_a_closed_card_is_a_mismatch(self):
        for card in self.CLOSED:
            with self.subTest(card=card):
                env = self.folder()
                self.cards(env, DELL=card)
                with exit_buy.no_card_rule():
                    self.assertEqual(buys(self.decide(env)), ["DELL"])
                result = self.check(env)
                self.assertEqual(result["verdict"], "MISMATCH", verdict(result))
                self.assertEqual({item["ticker"]: item["match"] for item in result["tickets"]}, {"SOXL": True, "DELL": False})
                self.assertEqual(leaks_of(result), [("MU", "buy")])     # the buy that belongs there

    def test_p03_a_trim_card_gives_the_same_quantity_on_both_sides(self):
        for holdings, trim, bought in (({"SOXL": 40}, 0.08, True), ({"SOXL": 40, "DELL": 3}, 0.0805, True),
                                       ({"SOXL": 40, "DELL": 12}, 0.03, False)):
            with self.subTest(holdings=holdings, trim=trim):
                env = self.folder("DELL", holdings=holdings)
                self.cards(env, DELL=("TRIM", trim))
                decision = self.decide(env)
                self.assertEqual(buys(decision), ["DELL"] if bought else [], decision["blocked"])
                self.matched(env)
                if not bought:
                    continue
                self.fresh(env)
                with exit_buy.no_card_rule():
                    self.assertGreater(self.decide(env)["tickets"][-1]["qty"], decision["tickets"][-1]["qty"])
                self.assertEqual(self.check(env)["verdict"], "MISMATCH")

    def test_p04_the_sale_money_goes_to_the_same_open_card(self):
        """The sell is sized with the first redeployment candidate: both sides leave a closed card out."""
        real, seen = chains.decide_module.redeploy_ranking, []

        def spy(**kwargs):
            seen.append([item["symbol"] for item in real(**kwargs)])
            return real(**kwargs)

        for card, expected in ((("HOLD", None), ["DELL", "MU"]), (("EXIT", None), ["MU"]), (("TRIM", None), ["MU"]),
                               (("TRIM", 0.05), ["DELL", "MU"])):
            with self.subTest(card=card):
                env = self.folder()
                self.cards(env, DELL=card)
                with mock.patch.object(chains.decide_module, "redeploy_ranking", spy), \
                        mock.patch.object(self.oracle, "redeploy_candidates", wraps=self.oracle.redeploy_candidates) as mine:
                    self.decide(env)
                    self.matched(env)
                    env_of, sold = mine.call_args.args
                self.assertEqual([code for code in seen[-1] if code != "SOXL"], expected)
                self.assertEqual([item["symbol"] for item in self.oracle.redeploy_candidates(env_of, sold)[0]], expected)

    def test_p05_the_first_buy_is_not_the_first_code(self):
        env = self.folder()
        registry = load_json(env.registry)
        registry["symbols"]["MU"]["static_evidence"] = chains.static("MU", 2)
        write_json(env.registry, registry)
        self.assertEqual(buys(self.decide(env)), ["MU"])
        self.matched(env)
        self.fresh(env)
        with mock.patch.object(tk, "buy_rank", lambda evidence, symbol: symbol):
            self.assertEqual(buys(self.decide(env)), ["DELL"])
        result = self.check(env)
        self.assertEqual((result["verdict"], leaks_of(result)), ("MISMATCH", [("MU", "buy")]), verdict(result))

    def test_p06_buys_are_counted_by_number_and_symbol(self):
        ticket = {"ticket_id": "T-1", "ticker": "DELL", "side": "buy"}
        order = {"id": "T-1", "ticker": "DELL", "side": "buy"}
        count = lambda tickets, orders: len(self.oracle.buys_shown({"tickets": tickets, "dashboard": {"orders": orders}}))  # noqa: E731
        self.assertEqual(count([ticket], [order]), 1)                       # the same buy on both lists
        self.assertEqual(count([ticket, {**ticket, "ticker": "MU"}], []), 2)
        self.assertEqual(count([ticket], [{**order, "ticker": "MU"}]), 2)
        self.assertEqual(count([{**ticket, "side": "sell"}], []), 0)


class EarlierFactTests(ExitBuyCase):
    """A fact that only the record of a stopped morning holds."""

    def two_days(self, *, stopped=True, extra=(), late=False):
        """Yesterday's run (evaluated the session before LAST) with a record of its own; no fact in today's record."""
        env = self.folder()
        self.day_after(env, self.decide(env))
        previous_day = one_buy.PREVIOUS_RUN
        decision = load_json(env.output / previous_day / "decision.json")
        session = decision["evaluation_session"]
        today = load_json(env.research_root / RUN_DAY / "research-record.json")
        self.assertEqual(today["official_facts"], [])
        env.write_good_news()
        fact = load_json(env.research_root / RUN_DAY / "research-record.json")["official_facts"][0]
        write_json(env.research_root / RUN_DAY / "research-record.json", today)
        facts = [{**fact, "fact_id": f"{code}-EARLY", "symbol": code, "event_session": session,
                  "announced_at": f"{session}T16:30:00-04:00"} for code in ("DELL", *extra)]
        folder = env.research_root / previous_day
        folder.mkdir(exist_ok=True)
        written = today["written_at"] if late else f"{previous_day}T07:00:00+09:00"
        write_json(folder / "research-record.json", {**today, "record_day_kst": previous_day, "evaluation_session": session,
                                                     "written_at": written, "official_facts": facts})
        decision.update(blocked=[], facts_seen=[] if stopped else [item["fact_id"] for item in facts])
        if stopped:
            decision.update(status="HOLD", reasons=["G1_STATE_NOT_EQUAL_BROKER"])
        write_json(env.output / previous_day / "decision.json", decision)
        return env

    def test_p07_the_fact_of_a_stopped_morning_opens_the_buy_on_both_sides(self):
        for late in (False, True):          # late: written after yesterday's run (the core did not have it then)
            with self.subTest(late=late):
                env = self.two_days(late=late)
                decision = self.decide(env)
                self.assertEqual(buys(decision), ["DELL"], decision["blocked"])
                self.assertIn("DELL-EARLY", self.matched(env)["facts"]["valid"])
                with mock.patch.object(self.oracle, "facts_missed", lambda *args: []):     # the check as it was
                    self.assertEqual(self.check(env)["verdict"], "MISMATCH")

    def test_p08_a_fact_the_last_decision_used_stays_used(self):
        for replaced in (False, True):      # True: a later run of that day stopped and replaced the file of the one that judged
            with self.subTest(replaced=replaced):
                env = self.two_days(stopped=False)
                if replaced:
                    path = env.output / one_buy.PREVIOUS_RUN / "decision.json"
                    write_json(path, {**load_json(path), "status": "HOLD", "reasons": ["T1_RESULT_MISSING"], "f6_ran": False})
                self.assertEqual(buys(self.decide(env)), [])
                self.assertNotIn("DELL-EARLY", self.matched(env)["facts"]["valid"])

    def test_p09_two_records_of_one_session_and_the_first_version_of_a_fact(self):
        env = self.two_days(extra=("MU",))
        first = load_json(env.research_root / one_buy.PREVIOUS_RUN / "research-record.json")
        day = "2026-10-08"                      # an earlier KST day whose record names the same session
        (env.research_root / day).mkdir(exist_ok=True)
        dell, mu = first["official_facts"]
        write_json(env.research_root / day / "research-record.json", {
            **first, "record_day_kst": day, "official_facts": [{**dell, "criterion_a": False}]})
        write_json(env.research_root / one_buy.PREVIOUS_RUN / "research-record.json", {**first, "official_facts": [dell, mu]})
        decision = self.decide(env)
        self.assertEqual(buys(decision), ["MU"], decision["blocked"])       # the first version of the DELL fact counts
        self.matched(env)

    def test_p09c_the_first_version_counts_even_when_it_is_too_old_to_be_new(self):
        """The core keeps the first version of a fact it reads; a later record that moves its event forward opens nothing."""
        env = self.two_days()
        path = env.research_root / one_buy.PREVIOUS_RUN / "research-record.json"
        record = load_json(path)
        fact, day = record["official_facts"][0], "2026-10-08"
        older = env.world.days[env.world.days.index(record["evaluation_session"]) - 1]
        (env.research_root / day).mkdir(exist_ok=True)
        write_json(env.research_root / day / "research-record.json", {**record, "record_day_kst": day, "official_facts": [
            {**fact, "event_session": older, "announced_at": f"{older}T16:30:00-04:00"}]})
        self.assertEqual(buys(self.decide(env)), [])
        self.assertNotIn(fact["fact_id"], self.matched(env)["facts"]["valid"])

    def test_p09b_a_fact_of_the_session_itself_in_an_earlier_record(self):
        """A holiday: the morning before evaluated the same session and stopped; today's record does not repeat the fact."""
        env = self.two_days()
        path = env.research_root / one_buy.PREVIOUS_RUN / "research-record.json"
        record = load_json(path)
        today = load_json(env.research_root / RUN_DAY / "research-record.json")
        fact = {**record["official_facts"][0], "event_session": LAST, "announced_at": f"{LAST}T16:30:00-04:00"}
        write_json(path, {**record, "evaluation_session": LAST, "written_at": today["written_at"], "official_facts": [fact]})
        self.assertEqual(buys(self.decide(env)), ["DELL"])
        self.matched(env)


class WaitTests(chains.ChainCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle = engine_oracle.load_oracle()

    def both(self, chain, session, expected):
        following = dict(zip(chain.calendar, chain.calendar[1:]))
        newest = [day for day in sorted(path.parent.name for path in chain.output.glob("*/decision.json"))
                  if day < chains.morning_of(session)][-1]
        previous = load_json(chain.output / newest / "decision.json")
        mine = self.oracle.put_off_buys(previous, SimpleNamespace(next_session=following.get), session)
        self.assertEqual((chain.waiting(session), mine), (expected, expected))

    def test_p10_only_the_newest_decision_can_make_a_buy_wait(self):
        chain = self.chain()
        self.first(chain)                                                   # MU waits in the first decision
        second = chain.morning(chains.morning_of(chains.S2), session=chains.S2, input_block=("TEST_ONLY",))
        self.assertEqual(chains.reasons_of(second, "MU"), ["TEST_ONLY"])
        self.both(chain, chains.S2, {"MU"})
        self.both(chain, chains.S3, set())

    def test_p11_a_sell_row_with_the_same_word_makes_nothing_wait(self):
        chain = self.chain()
        self.first(chain)
        chain.edit(chains.morning_of(chains.S1), lambda item: item.update(
            blocked=[{"symbol": "SOXL", "side": "sell", "reasons": [ONE_BUY]}, {"symbol": "MU", "side": "sell", "reasons": [ONE_BUY]}]))
        self.both(chain, chains.S2, set())

    def test_p11b_a_waiting_buy_whose_card_now_says_sell_does_not_come(self):
        chain = self.chain()
        self.first(chain)
        registry = load_json(chain.registry)
        registry["symbols"]["MU"]["card_action"] = "EXIT"
        write_json(chain.registry, registry)
        second = chain.morning(chains.morning_of(chains.S2), session=chains.S2)
        self.assertEqual((second["status"], chains.bought(second)), ("OK", []), second["reasons"])
        self.assertEqual(chains.reasons_of(second, "MU"), [exit_buy.EXIT_REASON])
        self.both(chain, chains.S3, set())


class ReplayTests(ExitBuyCase):
    """The replay passes the buys one session put off to the next one, and so does the check of a replay."""

    SESSIONS = ("2026-10-07", "2026-10-08", "2026-10-09")

    def test_p12_the_check_of_a_replay_carries_the_waiting_buys(self):
        env = self.folder()
        folder = env.root / "workspace/outputs/regular-session-closes"
        write_json(folder / "corporate-actions.json", {"actions": []})
        row = {"symbol": "MU", "side": "buy", "reasons": [ONE_BUY]}
        portfolio = lambda *states, **kw: {"holdings": {"SOXL": 40}, "cash": 1000.0, "sessions": [  # noqa: E731
            {"session": day, "status": status, "candidates": [], "blocked": [row], "E": 1.0}
            for day, status in zip(self.SESSIONS, states)], **kw}
        write_json(env.root / "replay.json", {"period": {"end": LAST}, "portfolios": {
            "P": portfolio("OK", "OK", "EXCEPTION"), "Q": portfolio("EXCEPTION", "OK", "OK"),
            "R": portfolio("OK", "OK", "OK", no_data=[{"session": self.SESSIONS[0], "symbols": ["MU"]}])}})
        seen = []

        def circuit(ctx, day, *args, put_off=frozenset(), **kwargs):
            seen.append((day, set(put_off)))
            return [], {}

        context = SimpleNamespace(ser={"SOXL": SimpleNamespace(raw_c=[], index={})})
        with mock.patch.object(self.oracle, "circuit_for_session", circuit), \
                mock.patch.object(self.oracle, "Context", lambda *args: context), \
                mock.patch.object(self.oracle, "compute_V", lambda *args: (None, None)), \
                mock.patch.object(self.oracle, "finish", lambda res, args: res):
            args = SimpleNamespace(repo=str(env.root), replay_json=str(env.root / "replay.json"), out=None)
            self.assertEqual(self.oracle.cmd_replay(args)["verdict"], "REPRODUCED")
        waits = [(set(), {"MU"}, {"MU"}), (set(), set(), {"MU"}), (set(), set(), {"MU"})]    # after a sound session only
        self.assertEqual(seen, [item for given in waits for item in zip(self.SESSIONS, given)])


if __name__ == "__main__":
    unittest.main()
