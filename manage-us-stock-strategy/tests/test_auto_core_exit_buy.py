"""exit-buy: a sell card closes the buy, a trim card limits it; a morning on hold keeps the day's new facts; a later run
of the day does not make used facts new again.

x01-x17 of docs/claude/exit-buy-builder-prompt.md section 5 (the number is in the test name). Scenario tests call
evaluate_session on one evaluation session, Chain runs the real decide() on several mornings (test_auto_core_one_buy).
test_t2rc_exit_buy.py holds the independent check's side. All inputs are synthetic (TEST_ONLY): no network, no Kiwoom,
nothing of the repository is written.
"""

from __future__ import annotations

import itertools
import json
import sys
import unittest
from decimal import Decimal
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))

import test_auto_core_one_buy as one_buy  # noqa: E402  (a module, so its cases are not collected twice)
import test_auto_core_replay as replay_tests  # noqa: E402
from validation_common import load_json, validate_instance  # noqa: E402

tk, decide_module, helpers = one_buy.tk, one_buy.decide_module, one_buy.helpers
replay = replay_tests.replay
tickets_of, blocked_reasons = one_buy.tickets_of, one_buy.blocked_reasons
S1, S2, S3, S4, morning_of = one_buy.S1, one_buy.S2, one_buy.S3, one_buy.S4, one_buy.morning_of
EXIT_REASON, TRIM_REASON = "CARD_EXIT_NO_BUY", "CARD_TRIM_SIZE_MISSING"


def carded(scenario, cards):
    """scenario with these card actions: {symbol: (action, trim size)}."""
    for symbol, (action, trim) in cards.items():
        scenario.checks[symbol]["entry"].update(card_action=action, trim_target_weight=trim)
    return scenario


def no_card_rule():
    """The plan without the card rule (what the base code gives)."""
    return mock.patch.object(tk, "card_buy_limit", lambda check: (None, None))


def sides(result):
    return [(ticket["ticker"], ticket["side"]) for ticket in result["planned"]["tickets"]]


class CardTests(unittest.TestCase):
    def test_x01_a_sell_card_takes_no_buy_and_leaves_the_day_to_the_next(self):
        for symbols, card in itertools.product((("DELL",), ("DELL", "MU")), (("EXIT", None), ("EXIT", 0.05), ("TRIM", None))):
            reason = EXIT_REASON if card[0] == "EXIT" else TRIM_REASON
            for holdings in ({"SOXL": 60, "MU": 5, "DELL": 3}, {"SOXL": 60, "MU": 5}):
                with self.subTest(symbols=symbols, card=card, holdings=holdings):
                    make = lambda: carded(one_buy.buys_scenario(symbols, holdings=dict(holdings)), {"DELL": card})  # noqa: E731,B023
                    with no_card_rule():
                        base = one_buy.run(make())
                    self.assertEqual(sides(base), [("DELL", "buy")])            # the fault this closes
                    result = one_buy.run(make())
                    self.assertEqual(sides(result), [("MU", "buy")] if "MU" in symbols else [])
                    self.assertEqual(blocked_reasons(result, "DELL", "buy"), [reason])
                    self.assertEqual(result["planned"]["candidates"], base["planned"]["candidates"])
                    self.assertNotIn(reason, tk.ALLOWED_NO_TICKET)

    def test_x02_a_trim_card_lets_a_buy_reach_its_size_only(self):
        for trim in (0.05, 0.0505):
            with self.subTest(trim=trim):
                make = lambda: carded(one_buy.buys_scenario(("DELL",), cash="60000"), {"DELL": ("TRIM", trim)})  # noqa: E731,B023
                with no_card_rule():
                    before = tickets_of(one_buy.run(make()), "DELL", "buy")[0]
                result = one_buy.run(make())
                ticket = tickets_of(result, "DELL", "buy")[0]
                self.assertGreater(before["gap"]["whole_target"], 0.05)
                self.assertEqual((ticket["gap"]["whole_target"], ticket["gap"]["target_weight"]), (0.05, 0.05))
                self.assertLess(ticket["qty"], before["qty"])
                self.assertIn("카드 줄이기 목표 0.05", ticket["reason"])
                self.assertNotIn("S7 목표", ticket["reason"])
                self.assertEqual(validate_instance(ticket, one_buy.tickets_tests.TICKET_SCHEMA), [])
                weight = ticket["gap"]["current_weight"] / 3 * (3 + ticket["qty"])       # 3 shares are held
                self.assertTrue(0.04 < weight <= 0.05, weight)

    def test_x03_a_first_buy_under_a_trim_card_is_half_of_its_size(self):
        scenario = carded(one_buy.buys_scenario(("DELL",), holdings={"SOXL": 60}, cash="60000"), {"DELL": ("TRIM", 0.08)})
        ticket = tickets_of(one_buy.run(scenario), "DELL", "buy")[0]
        self.assertTrue(ticket["gap"]["first_entry"])
        self.assertEqual((ticket["gap"]["whole_target"], ticket["gap"]["target_weight"]), (0.08, 0.04))

    def test_x04_at_or_above_the_size_there_is_no_buy(self):
        for trim in (0.01, 0.02):
            with self.subTest(trim=trim):
                result = one_buy.run(carded(one_buy.buys_scenario(("DELL",), holdings={"SOXL": 60, "DELL": 12}),
                                            {"DELL": ("TRIM", trim)}))
                self.assertEqual(sides(result), [])
                self.assertEqual(blocked_reasons(result, "DELL", "buy"), ["LOT_ZERO"])

    def test_x05_a_size_above_the_s7_target_changes_nothing(self):
        make = lambda: carded(one_buy.buys_scenario(("DELL",)), {"DELL": ("TRIM", 0.9)})  # noqa: E731
        with no_card_rule():
            base = one_buy.run(make())
        self.assertEqual(json.dumps(one_buy.run(make())["planned"], default=str), json.dumps(base["planned"], default=str))

    def test_x06_every_other_card_is_as_before(self):
        for action in ("ADD", "HOLD", "WATCH", None):
            for trim in (None, 0.01):
                with self.subTest(action=action, trim=trim):
                    make = lambda: carded(one_buy.buys_scenario(), {"DELL": (action, trim), "MU": (action, trim)})  # noqa: E731,B023
                    with no_card_rule():
                        base = one_buy.run(make(), hold_range=action is None)
                    result = one_buy.run(make(), hold_range=action is None)
                    self.assertEqual(json.dumps(result["planned"], default=str), json.dumps(base["planned"], default=str))
        self.assertEqual(tk.card_buy_limit(None), (None, None))
        self.assertEqual(tk.card_buy_limit({"entry": None}), (None, None))

    def grid(self):
        soxx = helpers.zigzag(len(one_buy.DAYS) - 1, 500, 2.0, 0.3) + [470.0]
        falling = one_buy.tickets_tests.falling_soxl()
        for card, shares, cash, drop, weak in itertools.product(
                (("EXIT", None), ("TRIM", 0.02), ("TRIM", 0.1), ("TRIM", None)),
                (0, 10, 20), ("300", "20000"), (False, True), (False, True)):
            holdings = {"SOXL": 40, **({"DELL": shares} if shares else {})}
            scenario = one_buy.buys_scenario(("DELL", "MU"), holdings=holdings, cash=cash)
            if weak:
                fact = scenario.facts[0]
                scenario.facts.append({**fact, "fact_id": "DELL-BAD", "symbol": "DELL", "direction": "-", "kind": "guidance"})
            if drop:
                scenario.bars["SOXX"] = helpers.bars("SOXX", one_buy.DAYS, soxx)
                scenario.bars["DELL"] = helpers.bars("DELL", one_buy.DAYS, [value * 3 for value in falling])
            yield (card, shares, cash, drop, weak), lambda: carded(scenario, {"DELL": card})  # noqa: B023

    def test_x07_no_symbol_is_sold_and_bought_the_same_day(self):
        both = {True: 0, False: 0}
        sold = 0
        for name, make in self.grid():
            scenario = make()
            result = one_buy.run(scenario)
            with no_card_rule():
                base = one_buy.run(scenario)
            for rule, planned in ((True, result), (False, base)):
                seen = [side for symbol, side in sides(planned) if symbol == "DELL"]
                both[rule] += sorted(seen) == ["buy", "sell"]
            sold += ("DELL", "sell") in sides(result)
            self.assertEqual(json.dumps(tickets_of(result, side="sell"), default=str),
                             json.dumps(tickets_of(base, side="sell"), default=str), name)   # the sells are as before
        self.assertEqual(both[True], 0)
        self.assertGreater(both[False], 0)      # the grid does show the fault without the rule
        self.assertGreater(sold, 0)

    def test_x08_a_closed_card_is_no_place_for_the_sale_money(self):
        cells = [{"s": "ok"}] * 8
        rows = [{"code": code, "c": cells} for code in ("DELL", "MU", "PWR")]
        entries = {"DELL": ("EXIT", None), "MU": ("TRIM", 0.05), "PWR": ("TRIM", None)}
        plain = {code: {"eligible": True, "entry": helpers.entry(code)} for code in entries}
        cards = {code: {"eligible": True, "entry": helpers.entry(code, action=action, trim=trim)}
                 for code, (action, trim) in entries.items()}
        evidence = {code: {"buy": {"strong": [], "weak_kinds": []}} for code in entries}

        def ranking(checks):
            out = decide_module.redeploy_ranking(rows=rows, checks=checks, evidence=evidence,
                                                 policy_instruments=set(entries),
                                                 scenarios={code: {"status": "ok", "up": 0.1, "down": -0.1} for code in entries})
            return [item["symbol"] for item in out]
        self.assertEqual(sorted(ranking(plain)), ["DELL", "MU", "PWR"])
        self.assertEqual(ranking(cards), ["MU"])


class SeveralMorningsTests(one_buy.ChainCase):
    """The new facts and the alert states of a morning that ended before its judgment."""

    def facts_of(self, session, *codes):
        return {f"{code}-{session}-{index}" for index, code in enumerate(codes)}

    def hold(self, chain, name):
        """The morning after S1, with a new fact of MU that no other record holds."""
        day = {"day": morning_of(S2), "session": S2, "facts": ("MU",)}
        if name == "G1":
            return chain.morning(**day, before=one_buy.other_state(chain))
        if name == "T1 missing":
            return chain.morning(**day, before=lambda folder: (folder / "result.json").unlink())
        with mock.patch.object(decide_module, "evaluate_session", side_effect=RuntimeError("TEST_ONLY")):
            return chain.morning(**day)

    STOPS = {"G1": "HOLD", "T1 missing": "HOLD"}

    def chain_with_one_day(self):
        chain = self.chain()
        first = chain.morning(morning_of(S1), session=S1, facts=("DELL",))
        self.assertEqual((first["status"], one_buy.bought(first)), ("OK", ["DELL"]), first["reasons"])
        self.assertEqual(set(first["facts_seen"]), self.facts_of(S1, "DELL"))
        self.assertTrue(first["alert_states"])
        return chain, first

    def test_x09_the_fact_of_a_stopped_morning_opens_the_buy_the_next_day(self):
        for name, status in self.STOPS.items():
            with self.subTest(name):
                chain, first = self.chain_with_one_day()
                stopped = self.hold(chain, name)
                self.assertEqual((stopped["status"], stopped["tickets"]), (status, []), stopped["reasons"])
                self.assertEqual(stopped["facts_seen"], first["facts_seen"])
                third = chain.morning(morning_of(S3), session=S3)
                self.assertEqual((third["status"], one_buy.bought(third)), ("OK", ["MU"]), (third["reasons"], third["blocked"]))
                self.assertEqual(set(third["facts_seen"]), self.facts_of(S1, "DELL") | self.facts_of(S2, "MU"))
                fourth = chain.morning(morning_of(S4), session=S4)
                self.assertEqual(one_buy.opened(fourth), [])                # used once

    def test_x10_a_fact_older_than_one_session_does_not_come_back(self):
        chain, _first = self.chain_with_one_day()
        self.hold(chain, "G1")
        chain.morning(morning_of(S3), session=S3, before=one_buy.other_state(chain))
        fourth = chain.morning(morning_of(S4), session=S4)
        self.assertEqual((fourth["status"], one_buy.opened(fourth)), ("OK", []), fourth["reasons"])

    def test_x11_a_judged_morning_uses_its_facts_up(self):
        chain, _first = self.chain_with_one_day()
        second = chain.morning(morning_of(S2), session=S2, facts=("MU",), input_block=(decide_module.ENGINE_PAUSE,))
        self.assertEqual((second["status"], one_buy.bought(second)), ("OK", []))
        self.assertTrue(self.facts_of(S2, "MU") <= set(second["facts_seen"]))
        self.assertEqual(one_buy.opened(chain.morning(morning_of(S3), session=S3)), [])

    def test_x12_the_alert_states_pass_over_a_stopped_morning(self):
        chain, first = self.chain_with_one_day()
        quiet = self.hold(chain, "T1 missing")
        self.assertEqual(quiet["alert_states"], first["alert_states"])
        third = chain.morning(morning_of(S3), session=S3)
        other = self.chain()
        other.morning(morning_of(S1), session=S1, facts=("DELL",))
        same = other.morning(morning_of(S3), session=S3)
        self.assertEqual(third["alert_states"], same["alert_states"])
        self.assertEqual([alert["code"] for alert in third["alerts"]], [alert["code"] for alert in same["alerts"]
                                                                          if alert["code"] != "11"])     # "11": no run on that day
        held = self.hold(self.chain_with_one_day()[0], "G1")                 # a judged HOLD writes its own states
        self.assertIn("2:RREC", held["alert_states"])

    def test_x17_the_same_day_twice_judges_the_same(self):
        chain, _first = self.chain_with_one_day()
        self.hold(chain, "T1 missing")
        runs = [chain.morning(morning_of(S3), session=S3) for _run in range(3)]     # the fact is of the session before
        for run in runs:
            self.assertEqual((one_buy.bought(run), run["facts_seen"]), (["MU"], runs[0]["facts_seen"]), run["blocked"])


class LaterRunTests(one_buy.ChainCase):
    """A second decide run on the same KST day, which replaces the first one's file."""

    def later_run(self, chain, name):
        day = {"day": morning_of(S1), "session": S1, "facts": ("DELL",)}
        if name == "error":
            with mock.patch.object(chain, "exposure_runner", side_effect=RuntimeError("TEST_ONLY")):
                return chain.morning(**day)
        if name == "G1":
            return chain.morning(**day, before=one_buy.other_state(chain))
        return chain.morning(**day, before=lambda folder: (folder / "result.json").unlink())

    def test_x13_the_facts_the_first_run_used_stay_used(self):
        for mode, name, status in (("compare", "T1 missing", "HOLD"), ("compare", "G1", "HOLD"), ("compare", "error", "FAIL"),
                                   ("apply", "T1 missing", "HOLD"), ("apply", "error", "FAIL")):
            with self.subTest(mode=mode, name=name):
                chain = self.chain(decision_mode=mode)
                first = chain.morning(morning_of(S1), session=S1, facts=("DELL",))
                self.assertEqual(one_buy.bought(first), ["DELL"])
                for again in (name, name, "T1 missing"):        # a third and a fourth run read the second one's file
                    self.later_run(chain, again)
                    written = load_json(chain.output / morning_of(S1) / "decision.json")
                    self.assertEqual((written["status"], written["tickets"]), (status if again == name else "HOLD", []))
                    self.assertEqual(written["facts_seen"], first["facts_seen"])
                    self.assertEqual(written["alert_states"].keys(), first["alert_states"].keys())
                self.assertEqual(one_buy.opened(chain.morning(morning_of(S2), session=S2)), [])

    def test_x14_only_sound_values_of_earlier_records_are_handed_on(self):
        chain = self.chain()
        folder = chain.output / morning_of(S1)
        folder.mkdir(exist_ok=True)
        good = {"facts_seen": ["A"], "alert_states": {"1": "x"}}
        damaged = [None, [], {"facts_seen": "BC", "alert_states": "y"}, {"facts_seen": ["D", 3, {}], "alert_states": {}}]
        runs = [("2026-01-01", good), *(("2026-01-02", item) for item in damaged)]
        for text, facts, states in (("{", ["A", "D"], {"1": "x"}), ("[]", ["A", "D"], {"1": "x"}),
                                    (json.dumps({"facts_seen": ["E"], "alert_states": {}}), ["A", "D", "E"], {"1": "x"}),
                                    (json.dumps({**good, "facts_seen": ["E"], "alert_states": {"1": "z"}}), ["A", "D", "E"], {"1": "z"})):
            with self.subTest(text=text):
                (folder / "decision.json").write_text(text, encoding="utf-8")
                self.assertEqual(decide_module.known_before(runs, folder), {"facts_seen": facts, "alert_states": states})


class ReplayTests(replay_tests.OracleTests):
    """The replay's own expectation of the day's buys."""

    test_oracle_and_ticket_path_agree_on_an_open_buy = None     # they run in test_auto_core_replay
    test_oracle_closed_without_new_evidence = None
    test_oracle_is_a_different_code_path = None

    def test_x15_the_replay_expects_no_buy_of_a_closed_card(self):
        for card, expected in ((("EXIT", None), []), (("TRIM", None), []), (("TRIM", 0.05), ["MU"]), (("HOLD", None), ["MU"])):
            with self.subTest(card=card):
                result, should = self.oracle_for(carded(one_buy.tickets_tests.Scenario(), {"MU": card}))
                self.assertEqual([item["symbol"] for item in should if item["side"] == "buy"], expected)
                self.assertEqual([symbol for symbol, side in sides(result) if side == "buy"], expected)

    def test_x16_the_buys_one_session_put_off_open_the_next_one_in_the_replay(self):
        waits = [{"symbol": "MU", "side": "buy", "reasons": [one_buy.ONE_BUY]}]
        out, seen, calls = self.replayed([waits, [], None, []])                     # None: an exception
        self.assertEqual([row["status"] for row in out["sessions"]], ["OK", "OK", "EXCEPTION", "OK"])
        self.assertEqual(seen, [set(), {"MU"}, set(), set()])
        self.assertEqual(calls, [set(), {"MU"}, set()])                     # the replay's own expectation reads the same

    def test_x16b_a_session_without_its_data_puts_no_buy_off_in_the_replay(self):
        waits = [{"symbol": "MU", "side": "buy", "reasons": [one_buy.ONE_BUY]}]
        out, seen, _calls = self.replayed([waits, waits, waits, []], gap=1)
        self.assertEqual(([row["status"] for row in out["sessions"]], [row["session"] for row in out["no_data"]]),
                         (["OK"] * 4, [one_buy.DAYS[-3]]))
        self.assertEqual(seen, [set(), {"MU"}, set(), {"MU"}])

    def replayed(self, rows, gap=None):
        """(the replay of the last sessions, the waiting buys each session was given, those its expectation was given).
        rows: the blocked rows of each session; gap: the session whose bars are missing."""
        days = one_buy.DAYS[-len(rows):]
        seen = []

        def session_of(**kwargs):
            seen.append(set(kwargs["put_off_buys"]))
            blocked = rows[len(seen) - 1]
            if blocked is None:
                raise RuntimeError("TEST_ONLY")
            return {"planned": {"tickets": [], "blocked": blocked, "candidates": [], "no_action": {"value": True, "reasons": []}},
                    "gate1": [], "s7": {}}

        calls = []
        bars = {"status": "OK", "sessions": {day: {"close": Decimal(100)} for number, day in enumerate(days)
                                             if number != gap}, "errors": [], "continuity_gaps": []}
        with mock.patch.object(replay, "daily_bars", lambda *args, **kwargs: bars), \
                mock.patch.object(replay, "_bars_at", lambda raw, actions, session: {code: {"status": "OK", "raw": bars} for code in raw}), \
                mock.patch.object(replay.inputs, "card_check", lambda *args, **kwargs: {}), \
                mock.patch.object(replay.decide_module, "evaluate_session", session_of), \
                mock.patch.object(replay, "oracle", lambda result, **kwargs: calls.append(set(kwargs["put_off"])) or []), \
                mock.patch.object(replay, "_judge", lambda results, *args: results):
            out = replay.run_replay(
                start=days[0], end=days[-1], closes_root=Path("TEST_ONLY"), calendar=helpers.calendar(one_buy.tickets_tests.CALENDAR_DAYS),
                policy={}, corporate={}, registry={"entries": {}}, watchlist={"members": {"MU": {"sector": "TEST_ONLY"}}}, m6_docs=[],
                measurements={"earnings_announcements_sec": {"records": []}, replay.ANCHOR_KEY: {"rows": []}}, recovery_text="",
                config={}, portfolios={"P": {"holdings": {"SOXL": 1}, "cash": Decimal(100)}})
        return out["P"], seen, calls


if __name__ == "__main__":
    unittest.main()
