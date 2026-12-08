"""Kiwoom 30-minute page time labels: the old 24-27h form and the 2026-12-08 next-business-date bus_dt form."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import regular_session_close_history as rsch  # noqa: E402
from test_regular_session_close_history import CALENDAR, page  # noqa: E402


def labeled_page(rows: list[tuple[str, str, str]]) -> dict[str, Any]:
    """Rows newest first as (cntr_tm, close, bus_dt); built with page() and then bus_dt overwritten per row."""
    document = page([(stamp, close) for stamp, close, _ in rows])
    for item, (_, _, bus_dt) in zip(document["result"]["result_list"], rows):
        item["bus_dt"] = bus_dt
    return document


# New form (2026-12-08): calendar time 00:00-23:30, bars from 20:00 ET carry the next business date.
NEW_FORM_ROWS = [
    ("20261207160000", "21.00", "20261207"), ("20261207153000", "20.90", "20261207"),
    ("20261207150000", "20.80", "20261207"), ("20261207093000", "20.50", "20261207"),
    ("20261207040000", "20.40", "20261207"), ("20261207033000", "20.30", "20261207"),
    ("20261207000000", "20.20", "20261207"), ("20261206233000", "20.10", "20261207"),
    ("20261206200000", "20.00", "20261207"), ("20261204193000", "19.90", "20261204"),
]
# Old form (up to 2026-12-05): overnight bars stay on the start date as hours 24-27; bus_dt == cntr_tm date.
OLD_FORM_ROWS = [
    ("20261125160000", "8.00", "20261125"), ("20261125153000", "7.90", "20261125"),
    ("20261124273000", "7.80", "20261124"), ("20261124240000", "7.70", "20261124"),
    ("20261124200000", "7.60", "20261124"), ("20261124153000", "7.50", "20261124"),
]


class OvernightLabelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="close_overnight_"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.calendar = rsch.load_calendar(CALENDAR, None)
        self.count = 0

    def write(self, document: dict[str, Any], root: str = "single", symbol: str = "TEST",
              name: str | None = None) -> Path:
        folder = self.tmp / root / symbol
        folder.mkdir(parents=True, exist_ok=True)
        self.count += 1
        path = folder / (name or f"p{self.count}.json")
        path.write_text(json.dumps(document), encoding="utf-8")
        return path

    def parse(self, rows: list[tuple[str, str, str]]) -> dict[str, Any]:
        return rsch.parse_page(self.write(labeled_page(rows)))

    def test_new_form_page_passes(self) -> None:
        parsed = self.parse(NEW_FORM_ROWS)
        self.assertEqual(parsed["row_count"], len(NEW_FORM_ROWS))
        self.assertEqual((parsed["first_cntr_tm"], parsed["last_cntr_tm"]), ("20261207160000", "20261204193000"))
        # Boundary: a 20:00 bar whose bus_dt is 4 days later (weekend plus one holiday) still passes.
        boundary = self.parse([("20261207153000", "5.00", "20261207"), ("20261203200000", "4.90", "20261207"),
                               ("20261203153000", "4.80", "20261203")])
        self.assertEqual(boundary["row_count"], 3)

    def test_old_form_page_still_passes(self) -> None:
        parsed = self.parse(OLD_FORM_ROWS)
        self.assertEqual(parsed["row_count"], len(OLD_FORM_ROWS))
        self.assertIn("20261124273000", [item["cntr_tm"] for item in parsed["rows"]])

    def test_bus_dt_outside_the_narrow_allowance_is_rejected(self) -> None:
        head = [("20261207160000", "3.00", "20261207"), ("20261207153000", "3.00", "20261207")]
        cases = {
            "a_1930_next_day": ("20261204193000", "2.00", "20261205"),
            "b_2000_previous_day": ("20261204200000", "2.00", "20261203"),
            "c_2000_five_days_later": ("20261202200000", "2.00", "20261207"),
            "d_2600_next_day": ("20261203260000", "2.00", "20261204"),
            "e_2000_impossible_date": ("20261204200000", "2.00", "20261332"),
            "f_bad_time_label": ("20261204151500", "2.00", "20261204"),
        }
        for case, bad in cases.items():
            with self.subTest(case=case):
                path = self.write(labeled_page(head + [bad]))
                with self.assertRaisesRegex(rsch.CloseHistoryError, f"^PAGE_ROW_TIME_INVALID:{path.name}:2$"):
                    rsch.parse_page(path)

    def test_bus_dt_helper_never_raises(self) -> None:
        for stamp, bus_dt in (("20261204200000", "2026120"), ("20261204200000", "abcdefgh"),
                              ("20261332200000", "20261333"), ("20261204200000", "")):
            with self.subTest(stamp=stamp, bus_dt=bus_dt):
                self.assertFalse(rsch._bus_dt_valid(stamp, bus_dt))

    def test_page_mixing_the_two_forms_is_rejected(self) -> None:
        path = self.write(labeled_page([
            ("20261204160000", "3.00", "20261204"), ("20261204153000", "3.00", "20261204"),
            ("20261203273000", "2.90", "20261203"), ("20261203200000", "2.80", "20261204"),
            ("20261203153000", "2.70", "20261203")]))
        with self.assertRaisesRegex(rsch.CloseHistoryError, f"^PAGE_ROW_TIME_FORMAT_MIXED:{path.name}$"):
            rsch.parse_page(path)

    def test_old_and_new_form_pages_give_the_same_regular_session_closes(self) -> None:
        regular = [("20261204160000", "11.00"), ("20261204153000", "10.50"), ("20261204150000", "10.40"),
                   ("20261204093000", "10.00"), ("20261204040000", "9.90")]
        tail = [("20261203160000", "9.55"), ("20261203153000", "9.50"), ("20261203150000", "9.40")]
        old = labeled_page([(s, c, s[:8]) for s, c in regular] + [
            ("20261203273000", "9.80", "20261203"), ("20261203240000", "9.70", "20261203"),
            ("20261203200000", "9.60", "20261203")] + [(s, c, s[:8]) for s, c in tail])
        new = labeled_page([(s, c, s[:8]) for s, c in regular] + [
            ("20261204033000", "9.80", "20261204"), ("20261204000000", "9.70", "20261204"),
            ("20261203230000", "9.65", "20261204"), ("20261203200000", "9.60", "20261204")]
            + [(s, c, s[:8]) for s, c in tail])
        old_only = self.write(old, root="old", name="old_p1.json")
        both_old = self.write(old, root="both", name="old_p1.json")
        both_new = self.write(new, root="both", name="new_p1.json")
        self.assertNotEqual(both_old.read_bytes(), both_new.read_bytes())

        def build(paths: list[Path]) -> dict[str, Any]:
            return rsch.build_history(symbol="TEST", exchange="NASDAQ", page_paths=paths, calendar=self.calendar)

        def sessions(history: dict[str, Any]) -> list[tuple[str, str, str]]:
            return [(item["session_date"], item["close"], item["bar_cntr_tm"]) for item in history["sessions"]]

        expected = [("2026-12-03", "9.50", "20261203153000"), ("2026-12-04", "10.50", "20261204153000")]
        self.assertEqual(sessions(build([old_only])), expected)
        self.assertEqual(sessions(build([both_old, both_new])), expected)
        self.assertEqual(sessions(build([self.write(new, root="new", name="new_p1.json")])), expected)


def load_tests(loader: unittest.TestLoader, tests: unittest.TestSuite, pattern: str | None) -> unittest.TestSuite:
    """Run only this file's tests, never the imported helper module's TestCase classes."""
    return loader.loadTestsFromTestCase(OvernightLabelTests)


if __name__ == "__main__":
    unittest.main()
