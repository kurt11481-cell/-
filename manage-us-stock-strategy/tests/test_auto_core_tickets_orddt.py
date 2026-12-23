"""recon-dt2: the ticket outcome reads ust21150 ord_dt as the U.S. trading day (pre-registered cases).

N1-N20 and E1-E10 are the table of docs/claude/recon-dt2-proposal-2026-12-23.md section 5: the expected values
are fixed there and are not changed here. An order row of a ticket (issued at 07:45 KST, session S) is one of
  certain  it is counted for the ticket,
  undated  its day cannot be decided: never counted, and the outcome is held (undated true) when no certain row
           is there or every certain row is unfilled while an undated row has (or may have) a fill,
  not its  before the issue or after the session's close in both readings.
All inputs are synthetic (TEST_ONLY) except the order clocks of N17 (observed 2026-11-18). E1-E10 go through
decide on test_auto_core_decide.Env and FakeReader. No network, no Kiwoom.
"""

from __future__ import annotations

import copy
import shutil
import sys
import unittest
from datetime import date, datetime, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "manage-us-stock-strategy/scripts"
FIXTURES = ROOT / "manage-us-stock-strategy/tests/fixtures/auto_core_t2"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(FIXTURES))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import auto_core_decide as decide_module  # noqa: E402
import auto_core_reconcile as core  # noqa: E402
import auto_core_tickets as tickets_module  # noqa: E402
import helpers  # noqa: E402
import portfolio_review_journal as journal_module  # noqa: E402
import test_auto_core_decide as decide_fixture  # noqa: E402
from validation_common import load_json, validate_instance, write_json  # noqa: E402

SELL, BUY = tickets_module.SIDE_NAMES["sell"], tickets_module.SIDE_NAMES["buy"]
CALENDAR = helpers.calendar(helpers.sessions("2026-09-01", 80))  # summer and winter time, no holiday
UNRESOLVED, MISMATCH = "ORDER_DATE_UNRESOLVED", "OUTCOME_MISMATCH_WITH_RECONCILE"
HELD_LINE = ("주문 날짜를 정하지 못함 — 그 주문표 결과는 기록 안 함, 오늘 새 주문표 없음. "
             "그 종목 주문을 키움에서 확인")


# ---------------------------------------------------------------------------------------------
# N1-N20: ticket_rows and order_days
# ---------------------------------------------------------------------------------------------

def _ticket(issued, session):
    return {"ticket_id": f"AT-{issued.replace('-', '')}-SOXL-1", "ticker": "SOXL", "side": "sell", "qty": 5,
            "issuedAt": f"{issued} 07:45 KST", "issued_day": issued, "session": session}


def _row(number, placed, *, filled=0, **overrides):
    row = helpers.fill_row("SOXL", SELL, ordered=5, filled=filled, price="95.00")
    row.update(ord_no=number, ord_time=placed, **overrides)
    return row


class OrderDayTests(unittest.TestCase):
    """Rows are (ord_dt, order clock KST) or (ord_dt, clock, row overrides), unfilled unless given."""

    def pick(self, ticket, cells, calendar=CALENDAR, attributed=()):
        """(the kept (ord_dt, clock) cells, undated, note) of the rows given as cells."""
        rows = [(cell[0], _row(f"{index:07d}", cell[1], **(cell[2] if len(cell) > 2 else {})))
                for index, cell in enumerate(cells, start=1)]
        result = tickets_module.ticket_rows(ticket, rows, set(attributed),
                                            close_at=tickets_module.session_close(ticket, calendar))
        clocks = {(day, row["ord_no"]): row["ord_time"] for day, row in rows}
        kept = [(order["ord_dt"], clocks[(order["ord_dt"], order["ord_no"])]) for order in result["orders"]]
        self.assertEqual([row["ord_time"] for row in result["rows"]], [clock for _day, clock in kept])
        return kept, bool(result.get("undated")), result["note"]

    def assert_certain(self, ticket, cells, calendar=CALENDAR):
        self.assertEqual(self.pick(ticket, cells, calendar), ([tuple(cell[:2]) for cell in cells], False, None))

    def assert_not_its(self, ticket, cells, calendar=CALENDAR):
        self.assertEqual(self.pick(ticket, cells, calendar), ([], False, None))

    def assert_held_one_by_one(self, ticket, cells, calendar=CALENDAR):
        for cell in cells:
            with self.subTest(cell=cell):
                self.assertEqual(self.pick(ticket, [cell], calendar), ([], True, None))

    WEDNESDAY = _ticket("2026-10-14", "2026-10-14")
    SATURDAY = _ticket("2026-10-17", "2026-10-19")
    WINTER = _ticket("2026-11-04", "2026-11-04")

    def test_n01_an_evening_order_is_the_tickets(self):
        self.assert_certain(self.WEDNESDAY, [("2026-10-14", "22:30:00")])

    def test_n02_an_order_after_midnight_is_the_tickets(self):
        self.assert_certain(self.WEDNESDAY, [("2026-10-14", "01:30:00")])

    def test_n03_the_close_itself_counts_and_the_second_after_does_not(self):
        cells = [("2026-10-14", "04:59:59"), ("2026-10-14", "05:00:00"), ("2026-10-14", "05:00:01")]
        self.assertEqual(self.pick(self.WEDNESDAY, cells), (cells[:2], False, None))
        self.assert_not_its(self.WEDNESDAY, cells[2:])

    def test_n04_between_the_close_and_the_issue_clock_is_not_its(self):
        for clock in ("06:13:00", "07:44:59"):
            with self.subTest(clock=clock):
                self.assert_not_its(self.WEDNESDAY, [("2026-10-14", clock)])

    def test_n05_the_morning_of_the_session_day_is_undated(self):
        self.assert_held_one_by_one(self.WEDNESDAY, [("2026-10-14", "07:45:00"), ("2026-10-14", "08:00:00"),
                                                     ("2026-10-14", "09:00:00")])

    def test_n06_day_trading_hours_are_the_tickets(self):
        self.assert_certain(self.WEDNESDAY, [("2026-10-14", "09:00:01")])

    def test_n07_a_later_order_day_is_not_a_candidate(self):
        self.assert_not_its(self.WEDNESDAY, [("2026-10-15", "00:30:00"), ("2026-10-15", "18:00:00"),
                                             ("2026-10-15", "")])

    def test_n08_an_undated_row_holds_only_with_a_fill_beside_an_unfilled_certain_row(self):
        first, second = ("2026-10-14", "18:00:00"), ("2026-10-14", "08:00:00")
        filled = {"filled": 5}
        cases = (("both unfilled", first, second, False),
                 ("undated filled", first, (*second, filled), True),
                 ("undated fill unreadable", first, (*second, {"cntr_qty": "x"}), True),
                 ("both filled", (*first, filled), (*second, filled), False),
                 ("certain filled, day before filled", (*first, filled), ("2026-10-13", "08:00:00", filled), False))
        for name, one, two, held in cases:
            with self.subTest(case=name):
                self.assertEqual(self.pick(self.WEDNESDAY, [one, two]), ([first], held, None))

    def test_n09_a_saturday_ticket_takes_monday_evening_and_after_midnight(self):
        self.assert_certain(self.SATURDAY, [("2026-10-19", "18:00:00"), ("2026-10-19", "00:30:00")])

    def test_n10_weekend_order_days_are_undated(self):
        self.assert_held_one_by_one(self.SATURDAY, [("2026-10-17", "10:00:00"), ("2026-10-18", "03:00:00")])

    def test_n11_saturday_before_the_issue_clock_is_undated_in_the_us_reading(self):
        self.assert_held_one_by_one(self.SATURDAY, [("2026-10-17", "07:00:00")])

    def test_n12_monday_after_the_close_clock_is_undated_alone(self):
        self.assert_held_one_by_one(self.SATURDAY, [("2026-10-19", "06:13:00")])
        self.assertEqual(self.pick(self.SATURDAY, [("2026-10-19", "06:13:00"), ("2026-10-19", "18:00:00")]),
                         ([("2026-10-19", "18:00:00")], False, None))

    def test_n13_unreadable_clocks(self):
        self.assertEqual(self.pick(self.WEDNESDAY, [("2026-10-14", "")])[2], "ORD_TIME_UNREADABLE")
        self.assert_held_one_by_one(self.WEDNESDAY, [("2026-10-13", "")])
        self.assertEqual(self.pick(self.WEDNESDAY, [("2026-10-13", ""), ("2026-10-14", "18:00:00", {"filled": 5})]),
                         ([("2026-10-14", "18:00:00")], False, None))
        self.assert_held_one_by_one(self.SATURDAY, [("2026-10-18", "")])

    def test_n14_winter_time(self):
        cells = [("2026-11-04", "06:00:00"), ("2026-11-04", "06:00:01"), ("2026-11-04", "10:00:01")]
        self.assertEqual(self.pick(self.WINTER, cells), ([cells[0], cells[2]], False, None))
        self.assert_not_its(self.WINTER, cells[1:2])
        self.assert_held_one_by_one(self.WINTER, [("2026-11-04", "10:00:00")])

    def test_n15_an_early_close(self):
        calendar = copy.deepcopy(CALENDAR)
        calendar["sessions"]["2026-11-27"].update(core_close_at="2026-11-27T13:00:00-05:00", close_type="EARLY")
        ticket = _ticket("2026-11-27", "2026-11-27")
        cells = [("2026-11-27", "03:00:00"), ("2026-11-27", "03:00:01")]
        self.assertEqual(self.pick(ticket, cells, calendar), (cells[:1], False, None))

    def test_n16_the_weekend_daylight_saving_time_ends(self):
        ticket = _ticket("2026-10-31", "2026-11-02")
        self.assert_certain(ticket, [("2026-11-02", "05:30:00"), ("2026-11-02", "10:00:01"), ("2026-11-02", "18:00:00")])
        self.assertEqual(tickets_module.order_days(ticket, CALENDAR),
                         ["2026-10-30", "2026-10-31", "2026-11-01", "2026-11-02"])
        # That U.S. Sunday is 25 hours long: 09:30 KST comes twice in it, so the U.S. reading has no answer.
        sunday = date(2026, 11, 1)
        self.assertIsNone(core._kst_moment(
            time(9, 30), sunday, datetime.combine(sunday - timedelta(days=1), core.US_DAY_CLOSE, tzinfo=core.ET),
            datetime.combine(sunday, core.US_DAY_CLOSE, tzinfo=core.ET), low_open=True))
        self.assert_held_one_by_one(ticket, [("2026-11-01", "09:30:00")])

    def test_n17_the_observed_orders_of_2026_11_18(self):
        self.assert_certain(_ticket("2026-11-18", "2026-11-18"), [
            ("2026-11-18", clock) for clock in ("16:27:22", "16:55:40", "16:56:26", "23:25:13", "23:36:01")])

    def test_n18_the_day_before_the_issue_day(self):
        self.assert_not_its(self.WEDNESDAY, [("2026-10-13", clock) for clock in (
            "17:30:00", "00:30:00", "06:13:00", "07:44:59", "09:00:01")])
        self.assert_held_one_by_one(self.WEDNESDAY, [("2026-10-13", "07:45:00"), ("2026-10-13", "08:00:00"),
                                                     ("2026-10-13", "09:00:00")])

    def test_n19_the_day_before_in_winter(self):
        self.assert_held_one_by_one(self.WINTER, [("2026-11-03", "10:00:00")])
        self.assert_not_its(self.WINTER, [("2026-11-03", "10:00:01")])

    def test_n20_the_friday_before_a_saturday_ticket(self):
        self.assert_held_one_by_one(self.SATURDAY, [("2026-10-16", "08:00:00")])
        self.assert_not_its(self.SATURDAY, [("2026-10-16", "07:00:00")])


class EarlierOrderDayCellTests(unittest.TestCase):
    """Implementation requirement 3-2 (not in the table): the cells of a row of an order day before the session."""

    TICKET = OrderDayTests.WEDNESDAY

    def chosen(self, rows, attributed=()):
        return tickets_module.ticket_rows(self.TICKET, rows, set(attributed),
                                          close_at=tickets_module.session_close(self.TICKET, CALENDAR))

    def test_no_number_or_a_conflict_is_undated_without_a_note(self):
        for name, rows in (("no number", [_row(" ", "17:30:00")]),
                           ("conflict", [_row("0000001", "17:30:00"), _row("0000001", "17:30:00", stk_cd="MU")])):
            with self.subTest(case=name):
                result = self.chosen([("2026-10-13", row) for row in rows])
                self.assertEqual(result, {"rows": [], "orders": [], "note": None, "undated": True})

    def test_an_attributed_row_is_left_out_first(self):
        result = self.chosen([("2026-10-13", _row("0000001", ""))], attributed={("2026-10-13", "0000001")})
        self.assertEqual(result, {"rows": [], "orders": [], "note": None, "undated": False})


# ---------------------------------------------------------------------------------------------
# E1-E10: through decide (recording mode)
# ---------------------------------------------------------------------------------------------

D0, D1, D2 = "2026-10-14", "2026-10-15", "2026-10-16"  # Wednesday to Friday
KEY = "b" * 64
OPEN_KEY = {"first_cap": 95.0, "market_tests": 0, "consecutive_not_entered": 1, "closed": False, "closed_reason": None}
LISTED = {"ord_dt": "2026-10-08", "ord_no": "0000901", "ticket_id": "AT-20261008-SOXL-1"}


def _journaled(env):
    return [(entry["payload"]["ticket_id"], entry["payload"]["outcome_state"])
            for entry in journal_module.load_journal(env.journal)["entries"] if entry["entry_type"] == "ticket_outcome"]


class DecideOrderDayTests(unittest.TestCase):
    """E1-E7: a SOXL sell ticket of 5 shares issued on 10/14 for that session, classified on 10/15."""

    def setUp(self):
        self.env = decide_fixture.Env(decision_mode="apply")
        self.addCleanup(self.env.close)
        self.base = self.env.run()  # a real record to copy (its journal entry is dropped again below)
        write_json(self.env.journal, decide_fixture.EMPTY_JOURNAL)
        self.ticket = decide_fixture._fake_ticket("SOXL", "sell", 5, 95.0, mode="apply")
        self.ticket.update(ticket_id="AT-20261014-SOXL-1", session=D0, issuedAt=f"{D0} 07:45 KST", decision_key=KEY)
        del self.ticket["issued_day"]
        record = copy.deepcopy(self.base)
        record.update(run_day_kst=D0, evaluation_session="2026-10-13", buy_session=D0, tickets=[self.ticket],
                      open_tickets=[], keys={KEY: dict(OPEN_KEY)}, attributed_orders=[dict(LISTED)], f6_ran=True,
                      carried_from=None)
        (self.env.output / D0).mkdir()
        write_json(self.env.output / D0 / "decision.json", record)

    def run_on(self, day, fills=None, sold=(), t1=True):
        """That day's 07:45 KST run: fills = the broker's rows by ord_dt, sold = T1's explained SOXL fills by session."""
        folder = self.env.output / day
        folder.mkdir(exist_ok=True)
        if t1:
            for name in ("result.json", "kiwoom_broker_snapshot.shadow.json"):
                shutil.copyfile(self.env.day_dir / name, folder / name)
            write_json(folder / "reconcile.json", {"status": "OK", "fills": [
                {"ticker": "SOXL", "side": "SELL", "quantity": 5, "session_date": session} for session in sold]})
        decision = self.env.run(now=decide_fixture._morning(day), reader=decide_fixture.FakeReader(fills=fills),
                                calendar_loader=lambda now: helpers.calendar(decide_fixture.R3_DAYS))
        self.assertEqual(validate_instance(load_json(folder / "decision.json"), decide_module.DECISION_SCHEMA), [])
        return decision

    def order(self, placed, filled=0, number="0000101"):
        return decide_fixture._order_row(number, placed, filled=filled)

    def reason(self, name):
        return f"{name}:{self.ticket['ticket_id']}"

    def assert_held(self, decision):
        """Both reasons, nothing recorded: no journal outcome, the key and the ledger as they were."""
        self.assertEqual(decision["status"], "HOLD")
        self.assertIn(self.reason(UNRESOLVED), decision["reasons"])
        self.assertIn(self.reason(MISMATCH), decision["reasons"])
        self.assertEqual([(item["note"], item["reconcile_mismatch"]) for item in decision["outcomes"]],
                         [(UNRESOLVED, True)])
        self.assertNotIn("ticket_outcome", decision["journal"]["would_append"] + decision["journal"]["appended"])
        self.assertEqual(_journaled(self.env), [])
        self.assertEqual((decision["keys"], decision["attributed_orders"]), ({KEY: OPEN_KEY}, [LISTED]))
        self.assertEqual((decision["open_tickets"], decision["tickets"]), ([], []))
        self.assertEqual([alert for alert in decision["alerts"] if alert["code"] == MISMATCH],
                         [{"code": MISMATCH, "line": HELD_LINE, "push": True}])

    def assert_recorded(self, decision, state):
        self.assertFalse(any(reason.startswith((UNRESOLVED, MISMATCH)) for reason in decision["reasons"]),
                         decision["reasons"])
        self.assertEqual([(item["state"], item["reconcile_mismatch"]) for item in decision["outcomes"]], [(state, False)])
        self.assertEqual(_journaled(self.env), [(self.ticket["ticket_id"], state)])
        self.assertEqual(decision["open_tickets"], [])

    def test_e01_a_fill_ordered_after_midnight_is_filled(self):
        decision = self.run_on(D1, {"20261014": [self.order("01:30:00", 5)]}, sold=[D0])
        self.assert_recorded(decision, "filled")
        self.assertEqual((decision["keys"][KEY]["closed"], decision["keys"][KEY]["closed_reason"]), (True, "FILLED"))
        self.assertEqual(decision["attributed_orders"],
                         [LISTED, {"ord_dt": D0, "ord_no": "0000101", "ticket_id": self.ticket["ticket_id"]}])

    def test_e02_an_unfilled_order_after_midnight_is_unfilled(self):
        self.assert_recorded(self.run_on(D1, {"20261014": [self.order("01:30:00")]}), "unfilled")

    def test_e03_an_undated_order_holds_the_outcome(self):
        self.assert_held(self.run_on(D1, {"20261014": [self.order("08:00:00")]}))

    def test_e04_the_hold_is_one_day(self):
        self.assert_held(self.run_on(D1, {"20261014": [self.order("08:00:00")]}))
        after = self.run_on(D2)
        self.assertFalse(any(reason.startswith((UNRESOLVED, MISMATCH)) for reason in after["reasons"]), after["reasons"])
        self.assertEqual((after["outcomes"], after["open_tickets"]), ([], []))

    def test_e05_the_next_sessions_order_is_not_this_tickets_two_days_later(self):
        held = self.run_on(D1, t1=False)  # T1 missing on 10/15: HOLD before F6
        self.assertEqual((held["status"], held["f6_ran"]), ("HOLD", False))
        decision = self.run_on(D2, {"20261015": [self.order("00:30:00", 5)]}, sold=[D1])
        self.assert_recorded(decision, "not_entered")

    def test_e06_a_fill_on_the_day_before_the_issue_day_holds(self):
        self.assert_held(self.run_on(D1, {"20261013": [self.order("08:00:00", 5)]}))

    def test_e07_an_undated_fill_beside_an_unfilled_order_holds(self):
        self.assert_held(self.run_on(D1, {"20261014": [self.order("18:00:00"),
                                                       self.order("08:00:00", 5, number="0000102")]}))


class NewTicketDayTests(unittest.TestCase):
    """E8-E10: a day on which a new MU ticket can come (Saturday 10/10), after a MU buy ticket of 10/01."""

    def setUp(self):
        self.env = decide_fixture.Env(holdings={"SOXL": 10}, decision_mode="apply")
        self.addCleanup(self.env.close)
        previous = decide_fixture._as_of(copy.deepcopy(self.env.run()), "2026-10-01")
        write_json(self.env.journal, decide_fixture.EMPTY_JOURNAL)
        self.env.write_good_news()  # after the copied record: its facts_seen does not hold the new fact
        self.ticket = decide_fixture._fake_ticket("MU", "buy", 5, 95.0, mode="apply")
        previous.update(tickets=[self.ticket], open_tickets=[], keys={}, attributed_orders=[])
        (self.env.output / "2026-10-01").mkdir()
        write_json(self.env.output / "2026-10-01" / "decision.json", previous)

    def order(self, placed, filled=0, number="0000101"):
        row = helpers.fill_row("MU", BUY, ordered=5, filled=filled, price="95.00")
        row.update(ord_no=number, ord_time=placed)
        return row

    def decide(self, fills, bought=0):
        write_json(self.env.day_dir / "reconcile.json", {"status": "OK", "fills": [
            {"ticker": "MU", "side": "BUY", "quantity": bought, "session_date": "2026-10-01"}] if bought else []})
        decision = self.env.run(reader=decide_fixture.FakeReader(fills=fills))
        self.assertEqual(validate_instance(load_json(self.env.day_dir / "decision.json"),
                                           decide_module.DECISION_SCHEMA), [])
        return decision

    def reason(self, name):
        return f"{name}:{self.ticket['ticket_id']}"

    def test_e08_no_new_ticket_on_a_held_day(self):
        decision = self.decide({"20261001": [self.order("08:00:00")]})
        self.assertEqual((len(decision["tickets"]), decision["status"]), (0, "HOLD"))

    def test_e09_a_filled_certain_order_is_recorded_beside_an_undated_fill(self):
        decision = self.decide({"20261001": [self.order("18:00:00", 5)],
                                "20260930": [self.order("08:00:00", 5, number="0000102")]}, bought=5)
        self.assertEqual([item["state"] for item in decision["outcomes"]], ["filled"])
        self.assertFalse(any(reason.startswith((UNRESOLVED, MISMATCH)) for reason in decision["reasons"]),
                         decision["reasons"])
        self.assertEqual((decision["keys"][KEY]["closed"], decision["keys"][KEY]["closed_reason"]), (True, "FILLED"))

    def test_e10_an_unreadable_row_of_the_day_before_holds_one_day(self):
        decision = self.decide({"20260930": [self.order("")]})
        self.assertIn(self.reason(UNRESOLVED), decision["reasons"])
        self.assertIn(self.reason(MISMATCH), decision["reasons"])
        self.assertFalse(any(reason.startswith("OUTCOME_UNKNOWN") for reason in decision["reasons"]), decision["reasons"])
        self.assertEqual(decision["open_tickets"], [])


if __name__ == "__main__":
    unittest.main()
