"""End-to-end S5 exposure review runner: read-only inputs, ledger replay, display outputs. Temp folders only."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parents[1]
ROOT = SKILL_ROOT.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import apply_user_confirmed_broker_snapshot as apply_module  # noqa: E402
import cash_flow_evidence as cfe  # noqa: E402
import portfolio_review_journal as journal_module  # noqa: E402
import portfolio_status  # noqa: E402
import regular_session_close_history as rsch  # noqa: E402
import run_portfolio_exposure_review as runner  # noqa: E402
import s5_exposure_fixtures as fx  # noqa: E402
from portfolio_exposure import exposure_display_block  # noqa: E402
from test_s7_calendar_binding import SESSION_0829, SESSION_2026, build_authority_root  # noqa: E402
from validation_common import canonical_hash, validate_instance  # noqa: E402

CALENDAR = (ROOT / "workspace/calendar-authority/artifacts"
            / "2421eeb7e115ad640b6b0ec76d0d88cfe2a49499c12c39dc35ea5f71c1fed22b/us-equities-core-session-v2.calendar.json")
POLICY = ROOT / "stock-strategy-system/alert_policy.json"
EVAL = "2026-09-30"
NOW = "2026-10-01T12:00:00+00:00"


def calendar_sessions(count: int, end: str = EVAL) -> list[str]:
    sessions = sorted(row["session_date"] for row in json.loads(CALENDAR.read_text(encoding="utf-8"))["sessions"])
    return sessions[:sessions.index(end) + 1][-count:]


def broker_record(as_of: str) -> dict[str, Any]:
    return {"verified": True, "holdings_complete": True, "cash_verified": True, "source": "TEST_ONLY", "as_of": as_of}


class RunnerCase(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="exposure_runner_"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.state_path = self.root / "state/portfolio_state.json"
        self.ledger_path = self.root / "state/reconciliation_ledger.jsonl"
        self.journal_path = self.root / "state/decision_journal.json"
        self.closes_root = self.root / "closes"
        self.output_root = self.root / "out"
        # Calendar authority has no command-line override; tests point the trusted-root constant at a temp
        # integrated authority that activates the 2026 calendar (self.calendar is its LF copy; self.calendar_0829
        # is another valid artifact that is not active).
        self.trusted = self.root / "trusted"
        self.calendar = build_authority_root(self.trusted, extra_calendars=(SESSION_0829,))
        self.calendar_0829 = self.calendar.parents[1] / SESSION_0829 / self.calendar.name
        trusted_root = mock.patch.object(rsch, "TRUSTED_ROOT", self.trusted)
        trusted_root.start()
        self.addCleanup(trusted_root.stop)
        # The production default paths and the clock are patched the same way, so these runs count as
        # "default inputs" (an activation proposal is refused for anything else).
        for name, value in (("DEFAULT_STATE", self.state_path),
                            ("DEFAULT_JOURNAL", self.journal_path), ("DEFAULT_CLOSES_ROOT", self.closes_root)):
            patcher = mock.patch.object(runner, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        clock = mock.patch.object(runner, "current_time", side_effect=lambda: datetime.fromisoformat(self.next_now()))
        clock.start()
        self.addCleanup(clock.stop)
        self.sessions = calendar_sessions(70)
        self.state_path.parent.mkdir(parents=True)
        self.runs = 0

    def next_now(self) -> str:
        """Each run gets its own clock second, like real runs (result files are create-only)."""
        self.runs += 1
        return f"2026-10-01T12:00:{self.runs:02d}+00:00"

    def write_state(self, holdings: dict[str, int], cash: float, *, as_of: str = "2026-09-29", revision: int = 16,
                    ledger: bool = True) -> dict:
        """State file plus (by default) the one ledger entry that confirms this revision, as a real apply leaves it."""
        state = {"schema_version": "1.3", "state_revision": revision, "holdings": holdings,
                 "available_cash_usd": cash, "last_confirmed_broker_snapshot": broker_record(as_of),
                 "timing_plan": {"policy_version": "TEST_ONLY"}}
        self.state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
        if self.ledger_path.exists():
            self.ledger_path.unlink()
        if ledger:
            before = dict(state, state_revision=revision - 1, available_cash_usd=cash - 1.0)
            self.append_ledger(before, state, [
                {"field": "available_cash_usd", "key": None, "old_value": cash - 1.0, "new_value": cash}])
        return state

    def write_history(self, symbol: str, closes: dict[str, str], *, keep_pages: bool = True) -> None:
        """Synthetic pages (15:30 bar and 16:00 bar per session) -> verified history file."""
        rows = []
        for session in sorted(closes, reverse=True):
            day = session.replace("-", "")
            for label, price in (("160000", "1.0000"), ("153000", closes[session])):
                rows.append({"cur_prc": price, "trde_qty": "1", "open_pric": price, "high_pric": price,
                             "low_pric": price, "cntr_tm": day + label, "bus_dt": day, "upd_stkpc_tp": "", "upd_rt": ""})
        for index, row in enumerate(rows):
            if index % 100 == 99 or index == len(rows) - 1:
                row["upd_stkpc_tp"] = "1f"
        folder = self.closes_root / "pages" / symbol
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "p1.json").write_text(json.dumps({"result": {"result_list": rows, "return_code": 0}}), encoding="utf-8")
        snapshot, _ = rsch.load_production_snapshot(datetime(2026, 10, 1, tzinfo=timezone.utc))
        history = rsch.build_history(symbol=symbol, exchange="NASDAQ", page_paths=[folder / "p1.json"],
                                     calendar=rsch.load_calendar(self.calendar, snapshot))
        target = self.closes_root / "history" / f"{symbol}.close-history.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(history), encoding="utf-8")
        if not keep_pages:
            shutil.rmtree(folder)

    def set_active_calendar(self, session_hash: str) -> None:
        """Point the integrated authority at another calendar (both artifacts stay installed)."""
        other = SESSION_0829 if session_hash == SESSION_2026 else SESSION_2026
        shutil.rmtree(self.trusted)
        build_authority_root(self.trusted, session_hash=session_hash, extra_calendars=(other,))

    def write_default_histories(self) -> None:
        bench = fx.benchmark_returns(len(self.sessions))
        self.write_history("SOXX", fx.series(self.sessions, bench, last="500"))
        self.write_history("SOXL", fx.series(self.sessions, bench, last="100", multiple=2.9))

    def run_review(self, *extra: str) -> tuple[int, str, dict | None]:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = runner.main([
                "--policy", str(POLICY), "--state", str(self.state_path), "--journal", str(self.journal_path),
                "--closes-root", str(self.closes_root), "--calendar", str(self.calendar), "--session", EVAL,
                "--output-root", str(self.output_root), *extra])
        files = sorted(self.output_root.glob(f"{EVAL}/portfolio-exposure-review.*.json"))
        return code, buffer.getvalue(), json.loads(files[-1].read_text(encoding="utf-8")) if files else None

    def confirm_journal(self, proposal: dict) -> dict:
        return journal_module.apply_proposal(
            journal_path=self.journal_path, proposal=proposal,
            confirmation={"confirm_code": proposal["confirm_code"], "confirmation_method": "COWORK_CHAT_USER_MESSAGE",
                          "user_message": f"확인 {proposal['confirm_code']}"})

    def activate(self, review: dict) -> None:
        proposal = journal_module.build_proposal(
            entry_type="s5_activation", payload=journal_module.activation_payload(review), review=review,
            journal=journal_module.load_journal(self.journal_path), now=datetime.now(timezone.utc))
        self.confirm_journal(proposal)

    def append_ledger(self, before: dict, after: dict, changes: list[dict], block: Any = None) -> None:
        status = apply_module.ledger_status(self.ledger_path)
        entry = {"schema_version": "1.0", "event": "APPLY", "proposal_schema_version": "kiwoom-reconciliation-1.0",
                 "confirmed_at": "2026-09-30T00:00:00+00:00", "state_revision_before": before["state_revision"],
                 "state_revision_after": after["state_revision"], "portfolio_hash_before": canonical_hash(before),
                 "portfolio_hash_after": canonical_hash(after), "changes": changes,
                 "state_changed_outside_ledger": False, "previous_entry_sha256": status["last_entry_sha256"]}
        if block is not None:
            entry["cash_flow_declaration"] = block
        apply_module._append_ledger(self.ledger_path, entry)


class EndToEndTests(RunnerCase):
    def test_activation_then_verified_review_and_displays(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()
        before = {path: path.read_bytes() for path in (self.state_path, POLICY)}
        code, output, review = self.run_review()
        self.assertEqual(code, 0)
        self.assertEqual(validate_instance(review, runner.REVIEW_SCHEMA), [])
        active = [item["id"] for item in review["fail_closed"]["triggers"] if item["active"]]
        self.assertEqual(active, ["hwm_line_or_pause_state_missing_or_corrupt", "decision_journal_missing_or_corrupt"])
        self.assertEqual(review["recommendations"]["add"], [])
        self.assertEqual((review["activation_candidate"]["status"], review["activation_candidate"]["hwm_usd"]),
                         ("READY", "10000.0"))
        self.assertIn("노출 E 0.90(미확인)(짧은 이력)", output)
        self.assertIn("검토선 미적용", output)
        self.assertIn("주문·수량 권한 없음", output)
        self.assertFalse(self.journal_path.exists())  # the runner never writes the journal

        self.activate(review)
        code, output, review = self.run_review()
        self.assertEqual(code, 0)
        self.assertFalse(review["fail_closed"]["active"], review["fail_closed"])
        self.assertEqual((review["exposure"]["status"], review["exposure"]["return_sessions_used"],
                          review["exposure"]["short_history"]), ("VERIFIED", 69, True))
        # policy-a-1126: card_add_stock_only -> no card ADD gives no SOXL fill and no add summary line.
        self.assertEqual([item["symbol"] for item in review["recommendations"]["add"]], [])
        self.assertEqual(review["review_lines"]["status"], "EVALUATED")
        self.assertIn("노출 E 0.90(짧은 이력)", output)
        self.assertIn("다음 검토선 L1까지 10.0%", output)
        self.assertNotIn("채우기 권고", output)
        self.assertEqual((review["order_authority"], review["quantity_authority"], review["execution_quantity"]),
                         (False, "none", None))
        self.assertEqual(review["inputs"]["calendar"]["authority_status"], "ACTIVE")
        self.assertTrue(all(item["reproduced_from_pages"] for item in review["inputs"]["close_histories"].values()))
        self.assertEqual(review["inputs"]["non_default_inputs"], [])
        self.assertEqual(review["inputs"]["evaluation_session_status"], "LATEST_COMPLETED_SESSION")
        self.assertNotIn("[비표준 입력]", output)
        for path, content in before.items():
            self.assertEqual(path.read_bytes(), content)  # inputs are never written
        self.assertEqual(len(list(self.output_root.glob(f"{EVAL}/*.json"))), 2)
        self.assertEqual(sorted(path.name for path in self.state_path.parent.iterdir()),
                         ["decision_journal.json", "portfolio_state.json", "reconciliation_ledger.jsonl"])

        # Status one-liner picks up the latest review and does not count S5 entries as pending scoring.
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            portfolio_status.main(["--root", str(self.root / "empty"), "--journal", str(self.journal_path),
                                   "--exposure-dir", str(self.output_root), "--output", str(self.root / "status.json"),
                                   "--now", NOW])
        status = json.loads((self.root / "status.json").read_text(encoding="utf-8"))
        self.assertEqual(status["exposure_review"]["status"], "OK")
        self.assertEqual(status["exposure_review"]["review_id"], review["review_id"])
        self.assertEqual((status["scoring_pending"]["entry_count"], status["scoring_pending"]["pending_count"]), (1, 0))
        self.assertIn("노출 E 0.90(짧은 이력)", buffer.getvalue())

    def test_non_default_inputs_are_labelled_and_cannot_start_activation(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()
        other_journal = self.root / "other" / "decision_journal.json"
        code, output, review = self.run_review("--journal", str(other_journal), "--now", "2026-10-01T13:00:00+00:00")
        self.assertEqual(code, 0)
        self.assertEqual(review["inputs"]["non_default_inputs"], ["journal", "now"])
        self.assertTrue(output.splitlines()[0].endswith(" [비표준 입력]"))
        candidate = review["activation_candidate"]
        self.assertEqual((candidate["status"], candidate["reasons"]), ("NOT_READY", ["NON_DEFAULT_INPUTS:journal,now"]))
        with self.assertRaisesRegex(journal_module.JournalError, "ACTIVATION_CANDIDATE_NOT_READY"):
            journal_module.activation_payload(review)

    def test_a_journal_proposal_must_come_from_a_review_of_the_current_journal(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()
        _, _, stale = self.run_review()
        self.activate(stale)
        with self.assertRaisesRegex(journal_module.JournalError, "REVIEW_JOURNAL_HEAD_MISMATCH"):
            journal_module.build_proposal(
                entry_type="line_review_completed", payload={}, review=stale,
                journal=journal_module.load_journal(self.journal_path), now=datetime.now(timezone.utc))

    def test_missing_or_unverified_closes_fail_closed_but_keep_values_visible(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        bench = fx.benchmark_returns(len(self.sessions))
        self.write_history("SOXL", fx.series(self.sessions, bench, last="100", multiple=2.9))
        code, _, review = self.run_review()  # no SOXX history at all
        self.assertEqual(code, 0)
        self.assertEqual(review["inputs"]["close_histories"]["SOXX"], {"status": "MISSING"})
        self.assertIsNone(review["exposure"]["effective"])
        self.assertAlmostEqual(review["exposure"]["effective_lower_bound"], 0.9, places=6)
        self.assertIn(f"CLOSE_MISSING:SOXX:{EVAL}",
                      next(item for item in review["fail_closed"]["triggers"]
                           if item["id"] == "required_price_missing")["reasons"])
        self.write_history("SOXX", fx.series(self.sessions, bench, last="500"), keep_pages=False)
        _, _, review = self.run_review()
        reasons = next(item for item in review["fail_closed"]["triggers"] if item["id"] == "required_price_missing")
        self.assertEqual(reasons["reasons"], ["CLOSE_UNVERIFIED:SOXX:CLOSE_HISTORY_PAGES_NOT_VERIFIED"])
        self.assertEqual(review["exposure"]["status"], "UNVERIFIED")
        self.assertIsNotNone(review["exposure"]["effective"])

    def test_calendar_that_is_not_active_leaves_every_close_unverified(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.set_active_calendar(SESSION_0829)  # the integrated authority activates another calendar
        self.write_default_histories()
        _, output, review = self.run_review()
        reasons = next(item for item in review["fail_closed"]["triggers"] if item["id"] == "required_price_missing")
        self.assertEqual(reasons["reasons"], ["CLOSE_UNVERIFIED:SOXL:SESSION_CALENDAR_NOT_ACTIVE",
                                              "CLOSE_UNVERIFIED:SOXX:SESSION_CALENDAR_NOT_ACTIVE"])
        self.assertEqual(review["inputs"]["calendar"]["authority_status"], "EXPLICIT_ARTIFACT_NOT_ACTIVE")
        self.assertIn("(미확인)", output)
        # Judge fix b: no activation proposal while closes are unverified. A non-active explicit calendar is
        # also a labelled non-default input (S7 calendar binding).
        self.assertEqual(review["inputs"]["non_default_inputs"], ["calendar"])
        self.assertTrue(output.splitlines()[0].endswith(" [비표준 입력]"))
        self.assertEqual(review["activation_candidate"]["status"], "NOT_READY")
        with self.assertRaisesRegex(journal_module.JournalError, "ACTIVATION_CANDIDATE_NOT_READY"):
            journal_module.activation_payload(review)

    def test_history_file_cannot_claim_an_active_calendar_or_verified_closes_by_itself(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()  # built while the integrated authority activated this calendar
        for symbol in ("SOXX", "SOXL"):
            history = json.loads((self.closes_root / f"history/{symbol}.close-history.json").read_text(encoding="utf-8"))
            self.assertEqual(history["calendar"]["authority_status"], "ACTIVE")
        self.set_active_calendar(SESSION_0829)
        _, _, review = self.run_review()  # this run's calendar is not the active one
        reasons = next(item for item in review["fail_closed"]["triggers"] if item["id"] == "required_price_missing")
        self.assertEqual(reasons["reasons"], ["CLOSE_UNVERIFIED:SOXL:SESSION_CALENDAR_NOT_ACTIVE",
                                              "CLOSE_UNVERIFIED:SOXX:SESSION_CALENDAR_NOT_ACTIVE"])
        self.assertNotIn("calendar_activation", " ".join(runner.build_parser().format_help().split()))

    def test_edited_history_with_a_recomputed_hash_is_not_reproducible_from_the_pages(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()
        path = self.closes_root / "history/SOXL.close-history.json"
        history = json.loads(path.read_text(encoding="utf-8"))
        history["sessions"][-1]["close"] = "150"
        history["history_hash"] = rsch.history_content_hash(history)
        self.assertEqual(rsch.history_errors(history, pages_dir=self.closes_root / "pages/SOXL"), [])
        path.write_text(json.dumps(history), encoding="utf-8")
        _, _, review = self.run_review()
        self.assertEqual(review["inputs"]["close_histories"]["SOXL"],
                         {"status": "INVALID", "errors": ["CLOSE_HISTORY_NOT_REPRODUCIBLE_FROM_PAGES"]})
        self.assertEqual(review["equity"]["status"], "UNAVAILABLE")
        # A page that is saved but not yet built into the history makes the history stale.
        self.write_default_histories_overwrite()
        extra = self.closes_root / "pages/SOXX/p0.json"
        extra.write_text(json.dumps({"result": {"return_code": 0, "result_list": [
            {"cur_prc": "1", "trde_qty": "1", "open_pric": "1", "high_pric": "1", "low_pric": "1",
             "cntr_tm": "20261001040000", "bus_dt": "20261001", "upd_stkpc_tp": "1f", "upd_rt": ""}]}}),
            encoding="utf-8")
        _, _, review = self.run_review()
        self.assertEqual(review["inputs"]["close_histories"]["SOXX"]["errors"],
                         ["CLOSE_HISTORY_NOT_REPRODUCIBLE_FROM_PAGES"])

    def test_tampered_history_or_page_is_treated_as_absent(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()
        path = self.closes_root / "history/SOXL.close-history.json"
        path.write_text(path.read_text(encoding="utf-8").replace('"close": "100"', '"close": "150"'), encoding="utf-8")
        _, _, review = self.run_review()
        self.assertEqual(review["inputs"]["close_histories"]["SOXL"],
                         {"status": "INVALID", "errors": ["CLOSE_HISTORY_HASH_MISMATCH"]})
        self.assertEqual(review["equity"]["status"], "UNAVAILABLE")
        self.write_default_histories_overwrite()
        page = self.closes_root / "pages/SOXX/p1.json"
        page.write_bytes(page.read_bytes().replace(b'"500"', b'"501"'))
        _, _, review = self.run_review()
        self.assertEqual(review["inputs"]["close_histories"]["SOXX"]["errors"],
                         ["CLOSE_HISTORY_PAGE_HASH_MISMATCH:p1.json"])

    def write_default_histories_overwrite(self) -> None:
        shutil.rmtree(self.closes_root)
        self.write_default_histories()

    def test_output_root_inside_protected_folders_and_bad_sessions_are_rejected(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()
        for extra in (("--output-root", str(ROOT / "stock-strategy-system/s5-test-output")),
                      ("--output-root", str(ROOT / "workspace/policies/s5-test-output")),
                      ("--session", "2026-10-03")):
            with self.subTest(extra=extra):
                buffer = io.StringIO()
                with contextlib.redirect_stdout(buffer):
                    code = runner.main([
                        "--policy", str(POLICY), "--state", str(self.state_path), "--journal", str(self.journal_path),
                        "--closes-root", str(self.closes_root), "--calendar", str(self.calendar), "--session", EVAL,
                        "--output-root", str(self.output_root), *extra])
                self.assertEqual(code, 2)
                self.assertEqual(json.loads(buffer.getvalue())["status"], "FAIL")
        self.assertFalse((ROOT / "stock-strategy-system/s5-test-output").exists())

    def test_expected_completed_session_comes_from_the_calendar(self) -> None:
        calendar = rsch.load_calendar(CALENDAR, None)
        for now, expected in (("2026-09-30T19:59:00+00:00", "2026-09-29"), ("2026-09-30T20:00:00+00:00", "2026-09-30"),
                              ("2026-10-04T12:00:00+00:00", "2026-10-02")):
            self.assertEqual(runner.expected_completed_session(calendar, datetime.fromisoformat(now)), expected)


# s7-calgap: the 2027 calendar artifact (same 2026 sessions as SESSION_2026, tracked in the repository).
SESSION_RENEWED = "9ae0810f4f7cac7be4afbd93fe69d3a77474cb1f721252e32b75122547c3f0c2"
# The renewed artifact was generated on 2026-12-14, so its activation and every load happen after that.
RENEWAL_ACTIVATED_AT = "2026-12-15T00:00:00+00:00"
RENEWAL_NOW = datetime(2026, 12, 16, 12, 0, 0, tzinfo=timezone.utc)


class CalendarRenewalTests(RunnerCase):
    """A history built under the previous calendar is reproduced from its pages with this run's calendar."""

    def setUp(self) -> None:
        super().setUp()
        load_snapshot = rsch.load_production_snapshot
        patcher = mock.patch.object(rsch, "load_production_snapshot", lambda now: load_snapshot(RENEWAL_NOW))
        patcher.start()
        self.addCleanup(patcher.stop)

    def next_now(self) -> str:
        self.runs += 1
        return f"2026-12-16T12:00:{self.runs:02d}+00:00"

    def activate_calendar(self, session_hash: str, other: str) -> Path:
        """Rebuild the trusted root so that session_hash is the active calendar; returns that calendar copy."""
        shutil.rmtree(self.trusted)
        return build_authority_root(self.trusted, session_hash=session_hash, extra_calendars=(other,),
                                    activated_at=RENEWAL_ACTIVATED_AT)

    def renewed_calendar(self) -> Path:
        return self.calendar.parents[1] / SESSION_RENEWED / self.calendar.name

    def history_bytes(self) -> dict[str, bytes]:
        return {str(path): path.read_bytes() for path in sorted(self.closes_root.rglob("*.json"))}

    def direct_load(self, calendar_path: Path, symbols: tuple[str, ...] = ("SOXL", "SOXX")) -> tuple:
        snapshot, _ = rsch.load_production_snapshot(datetime(2026, 10, 1, tzinfo=timezone.utc))
        return runner.load_close_histories(list(symbols), self.closes_root, rsch.load_calendar(calendar_path, snapshot))

    def price_reasons(self, review: dict) -> list[str]:
        return next(item for item in review["fail_closed"]["triggers"] if item["id"] == "required_price_missing")["reasons"]

    def prepare_renewal(self) -> Path:
        """Histories built while SESSION_2026 is active, then the renewed calendar becomes active."""
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()
        return self.activate_calendar(SESSION_RENEWED, SESSION_2026)

    def test_a_history_from_the_previous_calendar_is_reproduced_with_the_renewed_calendar(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()
        closes_before, _, _ = self.direct_load(self.calendar)
        renewed = self.activate_calendar(SESSION_RENEWED, SESSION_2026)
        before = self.history_bytes()
        _, _, review = self.run_review("--calendar", str(renewed))
        self.assertEqual(review["inputs"]["calendar"]["authority_status"], "ACTIVE")
        for symbol in ("SOXL", "SOXX"):
            report = review["inputs"]["close_histories"][symbol]
            self.assertEqual(report["status"], "OK")
            self.assertTrue(report["reproduced_from_pages"])
            stored = json.loads((self.closes_root / f"history/{symbol}.close-history.json").read_text(encoding="utf-8"))
            self.assertNotEqual(stored["calendar"]["calendar_sha256"], SESSION_RENEWED)
        self.assertEqual(self.price_reasons(review), [])
        closes_after, unverified, report = self.direct_load(renewed)
        self.assertEqual(closes_after, closes_before)
        self.assertEqual(unverified, {"SOXL": {}, "SOXX": {}})
        self.assertEqual(sorted(report["SOXL"]), sorted(["status", "history_hash", "first_session", "last_session",
                                                         "session_count", "reproduced_from_pages"]))
        # (e) Nothing is written back: history files and pages keep their bytes.
        self.assertEqual(self.history_bytes(), before)

    def test_calendar_mismatch_without_pages_stays_invalid(self) -> None:
        renewed = self.prepare_renewal()
        shutil.rmtree(self.closes_root / "pages/SOXL")
        _, _, review = self.run_review("--calendar", str(renewed))
        self.assertEqual(review["inputs"]["close_histories"]["SOXL"],
                         {"status": "INVALID", "errors": ["CLOSE_HISTORY_CALENDAR_MISMATCH"]})
        self.assertEqual(review["inputs"]["close_histories"]["SOXX"]["status"], "OK")

    def test_calendar_mismatch_with_an_edited_history_is_invalid(self) -> None:
        renewed = self.prepare_renewal()
        path = self.closes_root / "history/SOXL.close-history.json"
        history = json.loads(path.read_text(encoding="utf-8"))
        history["sessions"][-1]["close"] = "150"
        history["history_hash"] = rsch.history_content_hash(history)
        self.assertEqual(rsch.history_errors(history, pages_dir=self.closes_root / "pages/SOXL"), [])
        path.write_text(json.dumps(history), encoding="utf-8")
        _, _, review = self.run_review("--calendar", str(renewed))
        self.assertEqual(review["inputs"]["close_histories"]["SOXL"],
                         {"status": "INVALID", "errors": ["CLOSE_HISTORY_CALENDAR_MISMATCH",
                                                          "CLOSE_HISTORY_NOT_REPRODUCIBLE_FROM_PAGES"]})

    def test_calendar_mismatch_with_an_extra_page_is_invalid(self) -> None:
        renewed = self.prepare_renewal()
        extra = self.closes_root / "pages/SOXX/p0.json"
        extra.write_text(json.dumps({"result": {"return_code": 0, "result_list": [
            {"cur_prc": "1", "trde_qty": "1", "open_pric": "1", "high_pric": "1", "low_pric": "1",
             "cntr_tm": "20261001040000", "bus_dt": "20261001", "upd_stkpc_tp": "1f", "upd_rt": ""}]}}),
            encoding="utf-8")
        _, _, review = self.run_review("--calendar", str(renewed))
        self.assertEqual(review["inputs"]["close_histories"]["SOXX"],
                         {"status": "INVALID", "errors": ["CLOSE_HISTORY_CALENDAR_MISMATCH",
                                                          "CLOSE_HISTORY_NOT_REPRODUCIBLE_FROM_PAGES"]})

    def test_renewed_calendar_that_is_not_active_leaves_closes_unverified(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()
        self.activate_calendar(SESSION_2026, SESSION_RENEWED)  # the previous calendar stays the active one
        _, _, review = self.run_review("--calendar", str(self.renewed_calendar()))
        self.assertEqual(review["inputs"]["calendar"]["authority_status"], "EXPLICIT_ARTIFACT_NOT_ACTIVE")
        self.assertEqual(review["inputs"]["close_histories"]["SOXL"]["status"], "OK")
        self.assertEqual(self.price_reasons(review), ["CLOSE_UNVERIFIED:SOXL:SESSION_CALENDAR_NOT_ACTIVE",
                                                      "CLOSE_UNVERIFIED:SOXX:SESSION_CALENDAR_NOT_ACTIVE"])

    def test_a_calendar_with_other_sessions_cannot_reproduce_the_history(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()  # SESSION_2026, sessions through 2026-09-30
        _, _, report = self.direct_load(self.calendar_0829, ("SOXL",))
        self.assertEqual(report["SOXL"], {"status": "INVALID", "errors": ["CLOSE_HISTORY_CALENDAR_MISMATCH",
                                                                         "CLOSE_HISTORY_NOT_REPRODUCIBLE_FROM_PAGES"]})

    def test_rebuilt_history_is_the_source_when_the_calendar_hash_differs(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        renewed = self.activate_calendar(SESSION_RENEWED, SESSION_2026)
        self.write_default_histories()  # built with SESSION_2026 while it is not the active calendar
        stored = json.loads((self.closes_root / "history/SOXL.close-history.json").read_text(encoding="utf-8"))
        self.assertTrue(all("SESSION_CALENDAR_NOT_ACTIVE" in item["unverified_reasons"] for item in stored["sessions"]))
        _, _, review = self.run_review("--calendar", str(renewed))
        self.assertEqual(review["inputs"]["close_histories"]["SOXL"]["status"], "OK")
        self.assertEqual(self.price_reasons(review), [])
        _, unverified, _ = self.direct_load(renewed)
        self.assertEqual(unverified, {"SOXL": {}, "SOXX": {}})


class LedgerReplayTests(RunnerCase):
    def states(self) -> list[dict]:
        base = {"schema_version": "1.3", "state_revision": 14, "holdings": {"SOXL": 30, "MVLL": 10},
                "available_cash_usd": 6500.0, "last_confirmed_broker_snapshot": broker_record("2026-09-25")}
        second = dict(base, state_revision=15, holdings={"SOXL": 30}, available_cash_usd=6500.0,
                      last_confirmed_broker_snapshot=broker_record("2026-09-28"))
        third = dict(second, state_revision=16, available_cash_usd=7000.0,
                     last_confirmed_broker_snapshot=broker_record("2026-09-29"))
        return [base, second, third]

    def write_ledger(self, blocks: tuple[Any, Any] = (None, None)) -> list[dict]:
        base, second, third = self.states()
        self.append_ledger(base, second, [
            {"field": "holdings", "key": "MVLL", "old_value": 10, "new_value": None},
            {"field": "last_confirmed_broker_snapshot", "key": "as_of", "old_value": "2026-09-25",
             "new_value": "2026-09-28"}], blocks[0])
        self.append_ledger(second, third, [
            {"field": "available_cash_usd", "key": None, "old_value": 6500.0, "new_value": 7000.0},
            {"field": "last_confirmed_broker_snapshot", "key": "as_of", "old_value": "2026-09-28",
             "new_value": "2026-09-29"}], blocks[1])
        self.state_path.write_text(json.dumps(third, indent=2), encoding="utf-8")
        return [base, second, third]

    def replay(self) -> tuple[list[dict], list[str], list[str]]:
        status = apply_module.ledger_status(self.ledger_path)
        entries = runner.read_ledger_entries(self.ledger_path) if status["exists"] and status["chain_ok"] else []
        return runner.reconstruct_snapshots(
            json.loads(self.state_path.read_text(encoding="utf-8")), entries,
            chain_ok=status["chain_ok"], ledger_exists=status["exists"])

    def test_holdings_history_is_rebuilt_from_the_ledger(self) -> None:
        self.write_ledger()
        snapshots, reasons, notes = self.replay()
        self.assertEqual((reasons, notes), ([], []))
        self.assertEqual([(item["state_revision"], item["as_of"], item["holdings"], item["cash_usd"],
                           item["holdings_decreased"], item["from_ledger_entry"]) for item in snapshots], [
            (14, "2026-09-25", {"SOXL": 30, "MVLL": 10}, "6500.0", False, False),
            (15, "2026-09-28", {"SOXL": 30}, "6500.0", True, True),
            (16, "2026-09-29", {"SOXL": 30}, "7000.0", False, True)])

    def test_state_changed_outside_the_ledger_is_not_trusted(self) -> None:
        self.write_ledger()
        state = json.loads(self.state_path.read_text(encoding="utf-8"))
        state["holdings"]["SOXL"] = 31
        self.state_path.write_text(json.dumps(state), encoding="utf-8")
        snapshots, reasons, _ = self.replay()
        self.assertEqual((len(snapshots), reasons), (1, ["STATE_CHANGED_OUTSIDE_LEDGER"]))
        self.write_default_histories()
        _, _, review = self.run_review()
        trigger = next(item for item in review["fail_closed"]["triggers"]
                       if item["id"] == "exposure_or_equity_or_v_unavailable")
        self.assertIn("STATE_CHANGED_OUTSIDE_LEDGER", trigger["reasons"])

    def test_broken_ledger_chain_is_not_trusted(self) -> None:
        self.write_ledger()
        lines = self.ledger_path.read_bytes().splitlines()
        self.ledger_path.write_bytes(lines[1] + b"\n")
        snapshots, reasons, _ = self.replay()
        self.assertEqual((len(snapshots), reasons), (1, ["LEDGER_INTEGRITY_FAILED"]))

    def test_unverified_broker_record_and_missing_ledger(self) -> None:
        state = self.write_state({"SOXL": 30}, 7000.0, ledger=False)
        snapshots, reasons, notes = self.replay()
        self.assertEqual((len(snapshots), reasons, notes), (1, [], ["RECONCILIATION_LEDGER_EMPTY_STATE_SNAPSHOT_ONLY"]))
        state["last_confirmed_broker_snapshot"]["cash_verified"] = False
        state["last_confirmed_broker_snapshot"]["holdings_complete"] = False
        self.state_path.write_text(json.dumps(state), encoding="utf-8")
        self.assertEqual(self.replay()[1], ["BROKER_SNAPSHOT_NOT_VERIFIED_COMPLETE", "BROKER_CASH_NOT_VERIFIED"])

    def test_entry_that_recorded_an_outside_change_ends_the_history(self) -> None:
        base, second, third = self.states()
        self.append_ledger(base, second, [{"field": "holdings", "key": "MVLL", "old_value": 10, "new_value": None}])
        status = apply_module.ledger_status(self.ledger_path)
        entry = {"schema_version": "1.0", "event": "APPLY", "proposal_schema_version": "kiwoom-reconciliation-1.0",
                 "state_revision_before": 15, "state_revision_after": 16, "portfolio_hash_before": "x",
                 "portfolio_hash_after": canonical_hash(third), "state_changed_outside_ledger": True,
                 "changes": [{"field": "available_cash_usd", "key": None, "old_value": 1.0, "new_value": 7000.0}],
                 "previous_entry_sha256": status["last_entry_sha256"]}
        apply_module._append_ledger(self.ledger_path, entry)
        self.state_path.write_text(json.dumps(third), encoding="utf-8")
        snapshots, reasons, notes = self.replay()
        self.assertEqual(([item["state_revision"] for item in snapshots], reasons), ([16], []))
        self.assertEqual(notes, ["LEDGER_ENTRY_RECORDED_OUTSIDE_CHANGE_AT_REVISION:16"])

    def test_post_activation_reconciliation_needs_a_cash_flow_declaration(self) -> None:
        deposit = {"deal_dt": "20260929", "deal_no": "000000001", "deal_kind_nm": "입출금",
                   "rmrk_nm": "이체입금", "fc_exct_amt": "500.00", "crnc_code": "USD"}
        evidence = cfe.normalize_transaction_history(
            {"result": {"return_code": 0, "result_list": [deposit]}}, period_from="2026-09-28",
            period_to="2026-09-30", raw_sha256="e" * 64)
        bench = fx.benchmark_returns(len(self.sessions))
        soxl = fx.series(self.sessions, bench, last="100", multiple=2.9)
        soxl.update({session: "100" for session in self.sessions[-3:]})  # flat closes: equity moves only by cash
        self.write_history("SOXX", fx.series(self.sessions, bench, last="500"))
        self.write_history("SOXL", soxl)
        for declared, expect_hold in ((None, True), ("500.00", False)):
            with self.subTest(declared=declared):
                if self.ledger_path.exists():
                    self.ledger_path.unlink()
                block = cfe.build_declaration(evidence, declared_usd=declared, prior_blocks=[])
                self.write_ledger((None, block))
                self.journal_path.write_text(json.dumps({
                    "schema_version": "decision-journal-1.0", "journal_type": "DECISION_JOURNAL",
                    "order_authority": False, "quantity_authority": "none", "entries": []}), encoding="utf-8")
                # Activation at revision 15: only the 15 -> 16 reconciliation needs cash-flow coverage.
                journal = journal_module.load_journal(self.journal_path)
                entry = {"entry_type": "s5_activation", "entry_id": "a" * 64, "sequence": 1,
                         "previous_entry_sha256": journal["head_sha256"], "confirm_code": "AAAAAAAA",
                         "confirmation_method": "USER_TERMINAL", "user_message": "AAAAAAAA",
                         "user_confirmed_at": "2026-09-28T21:00:00Z", "review_id": "b" * 64,
                         "evaluation_session": "2026-09-28",
                         "payload": {"activation_date": "2026-09-28", "hwm_usd": "9500", "hwm_as_of": "2026-09-28",
                                     "hwm_policy_initial_usd": "28473.94", "hwm_difference_usd": "-18973.94",
                                     "state_revision": 15, "window_start": "2026-09-28", "window_end": "2026-09-28",
                                     "close_basis": "FINAL_REGULAR_SESSION_30M_BAR_CLOSE"},
                         "order_authority": False, "quantity_authority": "none"}
                self.journal_path.write_text(json.dumps({
                    "schema_version": "decision-journal-1.0", "journal_type": "DECISION_JOURNAL",
                    "order_authority": False, "quantity_authority": "none", "entries": [entry]}), encoding="utf-8")
                _, _, review = self.run_review()
                trigger = next(item for item in review["fail_closed"]["triggers"] if item["id"] == "undeclared_cash_flow")
                self.assertEqual(trigger["active"], expect_hold)
                if expect_hold:
                    self.assertEqual(review["review_lines"]["status"], "HELD")
                    self.assertEqual(review["review_lines"]["hwm_usd"], "9500")
                else:
                    self.assertEqual((review["review_lines"]["status"], review["review_lines"]["hwm_usd"]),
                                     ("EVALUATED", "10000.00"))  # 9,500 + declared 500; equity 10,000 is not a gain
                    self.assertEqual(review["review_lines"]["hwm_date"], "2026-09-28")


class DisplayTests(RunnerCase):
    def test_display_block_never_carries_recommendation_targets(self) -> None:
        self.write_state({"SOXL": 62}, 3800.0)  # above band: reduce recommendations exist
        self.write_default_histories()
        _, _, review = self.run_review()
        self.assertTrue(review["recommendations"]["reduce"])
        block = exposure_display_block(review)
        self.assertNotIn("target", json.dumps(block))
        self.assertNotIn("recommendations", block)


class CorporateActionsRunnerTests(RunnerCase):
    """corporate-actions.json next to the close histories: read-only input that unlocks the split adjustment."""

    def setUp(self) -> None:
        super().setUp()
        self.split = self.sessions[-30]
        self.record_path = self.closes_root / "corporate-actions.json"

    def write_split_histories(self) -> None:
        bench = fx.benchmark_returns(len(self.sessions))
        self.write_history("SOXX", fx.series(self.sessions, bench, last="500"))
        self.write_history("SOXL", fx.series(self.sessions, bench, last="100", multiple=2.9))
        clean = fx.series(self.sessions, bench, last="50", multiple=1.9)
        self.write_history("MVLL", {session: format(Decimal(value) * 3, "f") if session < self.split else value
                                    for session, value in clean.items()})

    def split_action(self, **over: Any) -> dict[str, Any]:
        value = {"symbol": "MVLL", "action_type": "SPLIT", "effective_session": self.split, "new_shares": 3,
                 "old_shares": 1,
                 "official_source": {"issuer": "TestIssuer", "url": "https://issuer.example/split",
                                     "published_date": "2020-01-01"},
                 "kiwoom_crosscheck": {"api_id": "usa06012", "adjusted": "1", "dt": self.split.replace("-", ""),
                                       "upd_stkpc_tp": "3231", "upd_rt": "-66.66700"},
                 "recorded_by": "cowork", "recorded_at": "2026-10-02"}
        value.update(over)
        return value

    def write_record(self, *actions: dict[str, Any]) -> bytes:
        document = {"schema_version": "corporate-actions-1.0", "artifact_type": "CORPORATE_ACTIONS",
                    "actions": list(actions)}
        self.record_path.parent.mkdir(parents=True, exist_ok=True)
        self.record_path.write_bytes(json.dumps(document).encode("utf-8"))
        return self.record_path.read_bytes()

    def prepare(self) -> None:
        self.write_state({"MVLL": 50}, 3000.0)
        self.write_split_histories()

    def test_missing_file_changes_nothing(self) -> None:
        self.prepare()
        code, _, review = self.run_review()
        self.assertEqual(code, 0)
        self.assertEqual(review["exposure"]["unavailable_reasons"], [f"SPLIT_GUARD:MVLL:{self.split}"])
        self.assertEqual(review["inputs"]["corporate_actions"], {
            "status": "MISSING", "sha256": None, "errors": [], "applied": []})

    def test_valid_record_unlocks_v_and_is_echoed_in_inputs(self) -> None:
        self.prepare()
        raw = self.write_record(self.split_action())
        code, _, review = self.run_review()
        self.assertEqual(code, 0)
        self.assertEqual(validate_instance(review, runner.REVIEW_SCHEMA), [])
        self.assertEqual(review["exposure"]["unavailable_reasons"], [])
        self.assertIsNotNone(review["exposure"]["sox_equivalent"])
        self.assertEqual(review["inputs"]["corporate_actions"], {
            "status": "OK", "sha256": hashlib.sha256(raw).hexdigest(), "errors": [],
            "applied": [{"symbol": "MVLL", "effective_session": self.split, "new_shares": 3, "old_shares": 1,
                         "price_factor": "0.3333333333333333333333333333"}]})
        self.assertEqual(self.record_path.read_bytes(), raw)  # never rewritten
        self.assertEqual(review["positions"][0]["close"], "50")  # the last raw close, as saved

    def test_invalid_files_are_labelled_and_block_v(self) -> None:
        self.prepare()
        cases = {
            "not json": (lambda: self.record_path.write_bytes(b"{broken"), "CORPORATE_ACTIONS_NOT_JSON"),
            "extra key": (lambda: self.write_record(self.split_action(note="x")), "CORPORATE_ACTIONS_SCHEMA:"),
            "session outside the calendar": (lambda: self.write_record(self.split_action(
                effective_session="2099-01-01")), "CORPORATE_ACTION_INVALID:0:EFFECTIVE_SESSION_NOT_IN_CALENDAR"),
            "ratio disagrees": (lambda: self.write_record(self.split_action(kiwoom_crosscheck=dict(
                self.split_action()["kiwoom_crosscheck"], upd_rt="-50.00000"))),
                "CORPORATE_ACTION_INVALID:0:KIWOOM_CROSSCHECK_UPD_RT"),
        }
        for name, (write, expected) in cases.items():
            with self.subTest(name):
                write()
                code, _, review = self.run_review()
                self.assertEqual(code, 0)
                recorded = review["inputs"]["corporate_actions"]
                self.assertEqual((recorded["status"], recorded["applied"]), ("INVALID", []))
                self.assertTrue(any(error.startswith(expected) for error in recorded["errors"]), recorded["errors"])
                self.assertEqual(recorded["sha256"], hashlib.sha256(self.record_path.read_bytes()).hexdigest())
                self.assertEqual(review["exposure"]["unavailable_reasons"], ["CORPORATE_ACTIONS_INVALID"])

    def test_t11_change_during_the_run_is_detected(self) -> None:
        self.prepare()
        self.write_record(self.split_action())
        real = runner.build_exposure_review

        def build_then_edit(**kwargs: Any) -> dict[str, Any]:
            result = real(**kwargs)
            self.write_record()  # an outside writer empties the record while the run is in progress
            return result

        with mock.patch.object(runner, "build_exposure_review", side_effect=build_then_edit):
            code, output, review = self.run_review()
        self.assertEqual(code, 2)
        self.assertIn("READ_ONLY_INPUT_MUTATION_DETECTED", output)
        self.assertIsNone(review)  # nothing is written when an input changed

    def test_t11_creating_the_record_during_the_run_is_detected(self) -> None:
        self.prepare()
        real = runner.build_exposure_review

        def build_then_create(**kwargs: Any) -> dict[str, Any]:
            result = real(**kwargs)
            self.write_record(self.split_action())
            return result

        with mock.patch.object(runner, "build_exposure_review", side_effect=build_then_create):
            code, output, review = self.run_review()
        self.assertEqual(code, 2)
        self.assertIn("READ_ONLY_INPUT_MUTATION_DETECTED", output)


class EarningsInputTests(RunnerCase):
    """p-earn r1: the runner passes its own generated_at to the review; --earnings accepts NOT_ANNOUNCED."""

    def write_json(self, name: str, document: dict) -> Path:
        path = self.root / name
        path.write_text(json.dumps(document), encoding="utf-8")
        return path

    def test_generated_at_reaches_the_review_and_decides_a_not_announced_check(self) -> None:
        self.write_state({"SOXL": 30}, 7000.0)
        self.write_default_histories()
        self.write_history("MU", fx.series(self.sessions, fx.benchmark_returns(len(self.sessions)), last="120",
                                           multiple=0.5))
        _, _, review = self.run_review()
        self.activate(review)
        proposals = self.write_json("proposals.json", {"proposals": [
            {"kind": "new_buy_within_band", "symbol": "MU", "target_weight": "0.05"}]})
        record = {"status": "NOT_ANNOUNCED", "source_kind": "SEC_FILING", "source_url": "https://www.example.com/filing"}
        real = runner.build_exposure_review
        passed: list[Any] = []

        def spy(**kwargs: Any) -> dict:
            passed.append(kwargs.get("generated_at"))
            return real(**kwargs)

        # Every run's clock is 2026-10-01T12:00:0N+00:00; the EVAL close is 16:00 EDT = 20:00Z.
        for index, (checked_at, status, reasons) in enumerate((
                ("2026-09-30T20:00:00Z", "DISPLAY", []),
                ("2026-09-30T19:59:00Z", "OMITTED", ["EARNINGS_CHECK_STALE"]),
                ("2026-10-01T12:30:00Z", "OMITTED", ["EARNINGS_CHECK_FUTURE_TIMESTAMP"]))):
            earnings = self.write_json(f"earnings-{index}.json", {"earnings": {"MU": dict(record, checked_at=checked_at)}})
            with mock.patch.object(runner, "build_exposure_review", side_effect=spy):
                code, _, review = self.run_review("--earnings", str(earnings), "--proposals", str(proposals))
            self.assertEqual(code, 0)
            self.assertEqual(passed[-1], review["inputs"]["generated_at"])
            self.assertEqual(review["inputs"]["generated_at"], f"2026-10-01T12:00:{index + 2:02d}Z")
            self.assertFalse(review["fail_closed"]["active"], review["fail_closed"])
            result = review["recommendations"]["proposals"][0]
            self.assertEqual((result["status"], result["reasons"]), (status, reasons), checked_at)

    def test_earnings_help_shows_both_record_formats(self) -> None:
        text = runner.build_parser().format_help()
        for word in ("VERIFIED", "announcement_session", "NOT_ANNOUNCED", "source_kind", "source_url", "checked_at"):
            self.assertIn(word, text)


if __name__ == "__main__":
    unittest.main()
