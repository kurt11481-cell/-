"""cal-2027: the 2026-2027 session calendar candidate and the calendar-only renewal of the integrated authority.

Every authority root used for the renewal script is a temp folder built from repository artifacts (LF bytes,
checked against their content address). The real Production manifest is only read, never written.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

SKILL_ROOT = Path(__file__).resolve().parents[1]
ROOT = SKILL_ROOT.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import integrated_authority_snapshot as integrated  # noqa: E402
import materialize_session_calendar_artifact as materialize  # noqa: E402
from session_calendar_artifact import _semantic_validate_artifact  # noqa: E402
from validation_common import validate_instance  # noqa: E402

try:  # the script under test is added by cal-2027; tests fail (not error at import) before it exists
    import renew_integrated_session_calendar as renew  # noqa: E402
except ImportError:  # pragma: no cover - only before the implementation exists
    renew = None

ET = ZoneInfo("America/New_York")
PACKET = ROOT / ("workspace/calendar-authority/reviewed-inputs/"
                 "us-equities-core-session-2026-2027-as-of-20261213.reviewed.json")
OLD_SESSION = "2421eeb7e115ad640b6b0ec76d0d88cfe2a49499c12c39dc35ea5f71c1fed22b"
IDENTITY_HASH = "4664e82b3c8968f850857c0de5849f33a24a4e862c3c60fc47b4746b1e7988c9"
IDENTITY_FILE = "us-equity-instrument-identity-current-v1.registry.json"
CALENDAR_FILE = "us-equities-core-session-v2.calendar.json"
# Byte copy of the Production manifest as of 2026-12-14 (before cal-2027); the live file is never read here.
FIXTURE = SKILL_ROOT / "tests/fixtures/k3/integrated_identity_session_activation.cal2027-before.json"
PRODUCTION_SHA = "c5ee680d47dc04228dc6cb94603650df78dcc02d6bb4a454dcf685d021404e3a"
CURRENT_COHORT = "identity-confirmation-approved-20260922T234229Z"
NEW_COHORT = "TEST-CAL2027-RENEWAL"
HOLIDAYS_2027 = ["2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31",
                 "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"]
STAGE = Path("workspace/outputs/activation/cal-2027-test/manifest.json")
SAFETY = {"order_authority": False, "execution_quantity": None, "automatic_order": False,
          "broker_submission": "disabled"}


def lf_bytes(path: Path, expected_sha256: str) -> bytes:
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raw = raw.replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise AssertionError(f"artifact does not match its address: {path}")
    return raw


def load_packet() -> dict:
    return json.loads(PACKET.read_text(encoding="utf-8"))


def new_hash() -> str:
    return materialize.build_materialization(load_packet())[4]


def new_artifact_path(artifact_hash: str) -> Path:
    return ROOT / "workspace/calendar-authority/artifacts" / artifact_hash / CALENDAR_FILE


def read_artifact(artifact_hash: str) -> dict:
    raw = lf_bytes(new_artifact_path(artifact_hash), artifact_hash)
    return json.loads(raw.decode("utf-8"))


def install(root: Path, relative: str, artifact_hash: str, filename: str) -> None:
    source = ROOT / relative / artifact_hash / filename
    target = root / relative / artifact_hash / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(lf_bytes(source, artifact_hash))


def now_text(offset_seconds: int = 0) -> str:
    moment = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(seconds=offset_seconds)
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class CandidateTests(unittest.TestCase):
    """T1-T3: the committed candidate artifact built from the reviewed packet."""

    def test_t1_candidate_is_reproducible_schema_and_loader_valid(self) -> None:
        artifact_hash = new_hash()
        self.assertTrue(new_artifact_path(artifact_hash).exists(), "candidate artifact not materialized")
        artifact = read_artifact(artifact_hash)
        self.assertEqual([], validate_instance(
            artifact, SKILL_ROOT / "schemas/session-calendar-artifact.schema.json"))
        _semantic_validate_artifact(artifact)
        self.assertEqual(("2026-01-01", "2027-12-31"), (artifact["coverage_start"], artifact["coverage_end"]))
        self.assertEqual("US_EQUITIES_CORE_SESSION_2026_THROUGH_20271231_V1", artifact["source_bundle_id"])
        bundle = ROOT / "workspace/calendar-authority/source-bundles" / artifact["source_bundle_hash"] / (
            "us-equities-core-session-v2.sources.json")
        lf_bytes(bundle, artifact["source_bundle_hash"])

    def test_t1_packet_sources_are_official_and_honest(self) -> None:
        packet = load_packet()
        self.assertEqual(["NYSE_GROUP", "NASDAQ", "CBOE"], [s["source_family"] for s in packet["sources"]])
        for source in packet["sources"]:
            self.assertNotIn("nasdaqtrader", source["official_url"])
            self.assertEqual("NOT_CAPTURED", source["content_capture_status"])
            self.assertIsNone(source["content_sha256"])
            self.assertEqual("2026-12-13", source["retrieved_date"])
        self.assertEqual("2026-12-13T21:29:59-05:00", packet["authority_as_of"])
        self.assertEqual("2026-12-13.1", packet["calendar_version"])

    def test_t2_2026_part_is_identical_to_current_artifact(self) -> None:
        old = json.loads(lf_bytes(new_artifact_path(OLD_SESSION), OLD_SESSION).decode("utf-8"))
        new = read_artifact(new_hash())
        self.assertEqual(old["sessions"], [row for row in new["sessions"] if row["session_date"] <= "2026-12-31"])
        self.assertEqual(old["closures"], [row for row in new["closures"] if row["closure_date"] <= "2026-12-31"])

    def test_t3_2027_sessions_closures_and_early_close(self) -> None:
        new = read_artifact(new_hash())
        sessions = {row["session_date"]: row for row in new["sessions"] if row["session_date"] >= "2027-01-01"}
        closures = [row["closure_date"] for row in new["closures"] if row["closure_date"] >= "2027-01-01"]
        self.assertEqual(251, len(sessions))
        self.assertEqual(HOLIDAYS_2027, closures)
        early = {day: row for day, row in sessions.items() if row["close_type"] == "EARLY"}
        self.assertEqual(["2027-11-26"], sorted(early))
        self.assertEqual("2027-11-26T13:00:00-05:00", early["2027-11-26"]["core_close_at"])
        for day in ("2027-07-02", "2027-12-23", "2027-12-31"):
            self.assertEqual("REGULAR", sessions[day]["close_type"])
            self.assertTrue(sessions[day]["core_close_at"].endswith("T16:00:00" + sessions[day]["core_close_at"][-6:]))
        weekdays = sum(1 for n in range(365) if (date(2027, 1, 1) + timedelta(days=n)).weekday() < 5)
        self.assertEqual(261, weekdays)


class RenewalCase(unittest.TestCase):
    """A temp trusted root holding a byte copy of the current Production manifest and its artifacts."""

    def setUp(self) -> None:
        if renew is None:
            self.fail("renew_integrated_session_calendar.py is missing")
        self.tmp = Path(tempfile.mkdtemp(prefix="cal2027_renewal_"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.root = self.tmp / "trusted"
        install(self.root, "workspace/instrument-identity-authority/artifacts", IDENTITY_HASH, IDENTITY_FILE)
        install(self.root, "workspace/calendar-authority/artifacts", OLD_SESSION, CALENDAR_FILE)
        self.new = new_hash()
        install(self.root, "workspace/calendar-authority/artifacts", self.new, CALENDAR_FILE)
        self.manifest = self.root / integrated.COMBINED_ACTIVATION_RELATIVE_PATH
        self.manifest.parent.mkdir(parents=True, exist_ok=True)
        self.manifest.write_bytes(lf_bytes(FIXTURE, PRODUCTION_SHA))
        self.before = self.manifest.read_bytes()

    def argv(self, *, calendar: str | None = None, cohort: str = NEW_COHORT, activated_at: str | None = None,
             expected: str = PRODUCTION_SHA, apply: bool = False) -> list[str]:
        args = ["--trusted-root", str(self.root),
                "--session-calendar-artifact-sha256", calendar or self.new,
                "--cohort-id", cohort,
                "--activated-at", activated_at or now_text(),
                "--activation-reason", "TEST cal-2027 calendar renewal, identity unchanged",
                "--expected-current-manifest-sha256", expected,
                "--stage-output", str(STAGE)]
        return args + (["--apply-production-cutover"] if apply else [])

    def run_main(self, argv: list[str]) -> tuple[int, dict]:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = renew.main(argv)
        return code, json.loads(buffer.getvalue())

    def staged(self) -> Path:
        return self.root / STAGE

    def backup(self) -> Path:
        return self.root / STAGE.parent / "previous-manifest.json"

    def materialize_variant(self, change) -> str:
        packet = load_packet()
        change(packet)
        result = materialize.materialize_evidence_and_candidate(packet, trusted_root=self.root)
        return result.candidate_artifact_sha256

    def assert_rejected(self, argv: list[str], reason: str) -> dict:
        code, out = self.run_main(argv)
        self.assertEqual(2, code, out)
        self.assertEqual("FAILED", out["status"])
        self.assertEqual(reason, out["reason"])
        for key, value in SAFETY.items():
            self.assertEqual(value, out[key])
        self.assertEqual(self.before, self.manifest.read_bytes())
        return out


class StagingTests(RenewalCase):
    def test_t4_staging_succeeds_identity_unchanged_and_2027_session_is_regular(self) -> None:
        code, out = self.run_main(self.argv())
        self.assertEqual(0, code, out)
        self.assertEqual("PASS", out["status"])
        self.assertFalse(out["production_cutover_performed"])
        for key, value in SAFETY.items():
            self.assertEqual(value, out[key])
        staged = json.loads(self.staged().read_text(encoding="utf-8"))
        current = json.loads(self.before.decode("utf-8"))
        self.assertEqual(current["instrument_identity"], staged["instrument_identity"])
        self.assertEqual(self.new, staged["session_calendar"]["active_calendar_hash"])
        self.assertEqual(NEW_COHORT, staged["activation_cohort_id"])
        self.assertEqual(out["staged_manifest_sha256"], sha(self.staged()))
        snapshot = integrated.load_integrated_authority_snapshot(
            self.staged(), trusted_root=self.root, decision_as_of="2027-01-04T15:00:00Z")
        view = integrated.derive_us_market_session_authority_from_snapshot(
            snapshot, "2027-01-04T15:00:00Z", primary_listing_operating_mic="XNYS",
            decision_as_of="2027-01-04T15:00:00Z")
        self.assertEqual("VERIFIED", view.authority_status)
        self.assertEqual("2027-01-04", view.current_date_session.session_date)
        self.assertEqual("REGULAR", view.current_date_session.close_type)

    def test_t6_without_apply_production_bytes_are_unchanged(self) -> None:
        code, out = self.run_main(self.argv())
        self.assertEqual(0, code, out)
        self.assertEqual(self.before, self.manifest.read_bytes())
        self.assertFalse(self.backup().exists())
        self.assertIsNone(out["production_manifest_sha256"])

    def test_t7_no_identity_hash_argument(self) -> None:
        parser = renew.build_parser()
        options = [opt for action in parser._actions for opt in action.option_strings]
        self.assertFalse([opt for opt in options if "identity" in opt], options)
        self.assertIn("--expected-current-manifest-sha256", options)
        required = {opt for action in parser._actions if action.required for opt in action.option_strings}
        self.assertIn("--expected-current-manifest-sha256", required)


class RejectionTests(RenewalCase):
    def test_t5_does_not_extend_old_coverage(self) -> None:
        self.assert_rejected(self.argv(calendar=OLD_SESSION), "COVERAGE_END_NOT_EXTENDED")

    def test_t5_starts_after_old_coverage(self) -> None:
        def later_start(packet: dict) -> None:
            packet["coverage_start"] = "2026-01-05"
            for calendar in packet["calendars"]:
                calendar["closures"] = [row for row in calendar["closures"] if row["session_date"] >= "2026-01-05"]
        variant = self.materialize_variant(later_start)
        self.assert_rejected(self.argv(calendar=variant), "COVERAGE_START_NOT_COVERED")
        self.assertFalse(self.staged().exists())

    def test_t5_2026_session_differs(self) -> None:
        def drop_good_friday(packet: dict) -> None:
            for calendar in packet["calendars"]:
                calendar["closures"] = [row for row in calendar["closures"] if row["session_date"] != "2026-04-03"]
        variant = self.materialize_variant(drop_good_friday)
        self.assert_rejected(self.argv(calendar=variant), "OLD_COVERAGE_SESSIONS_CHANGED")
        self.assertFalse(self.staged().exists())

    def test_t5_2026_early_close_differs(self) -> None:
        def no_christmas_eve_early(packet: dict) -> None:
            for calendar in packet["calendars"]:
                calendar["early_closes"] = [row for row in calendar["early_closes"]
                                            if row["session_date"] != "2026-12-24"]
        variant = self.materialize_variant(no_christmas_eve_early)
        self.assert_rejected(self.argv(calendar=variant), "OLD_COVERAGE_SESSIONS_CHANGED")

    def test_t5_same_cohort(self) -> None:
        self.assert_rejected(self.argv(cohort=CURRENT_COHORT), "SAME_COHORT")

    def test_t5_future_activated_at(self) -> None:
        self.assert_rejected(self.argv(activated_at=now_text(120)), "ACTIVATED_AT_IN_FUTURE")

    def test_t5_activated_at_older_than_ten_minutes(self) -> None:
        self.assert_rejected(self.argv(activated_at=now_text(-11 * 60)), "ACTIVATED_AT_TOO_OLD")

    def test_t5_expected_sha_mismatch(self) -> None:
        self.assert_rejected(self.argv(expected="0" * 64), "PRODUCTION_MANIFEST_STALE")
        self.assert_rejected(self.argv(expected="not-a-hash"), "INVALID_INPUT")

    def test_t5_identity_block_changed_is_rejected(self) -> None:
        original = integrated.build_combined_activation_manifest

        def tampered(**kwargs):
            manifest = original(**kwargs)
            manifest["instrument_identity"] = dict(manifest["instrument_identity"], scope=["SOXX"])
            return manifest

        with mock.patch.object(renew, "build_combined_activation_manifest", side_effect=tampered):
            self.assert_rejected(self.argv(), "IDENTITY_BLOCK_CHANGED")
        self.assertFalse(self.staged().exists())


class CutoverTests(RenewalCase):
    def test_t8_apply_rerun_and_interrupted_apply(self) -> None:
        argv = self.argv(apply=True)
        code, out = self.run_main(argv)
        self.assertEqual(0, code, out)
        self.assertTrue(out["production_cutover_performed"])
        self.assertEqual(out["staged_manifest_sha256"], out["production_manifest_sha256"])
        self.assertEqual(sha(self.manifest), out["production_manifest_sha256"])
        live = json.loads(self.manifest.read_text(encoding="utf-8"))
        self.assertEqual(self.new, live["session_calendar"]["active_calendar_hash"])
        self.assertEqual(IDENTITY_HASH, live["instrument_identity"]["active_registry_hash"])
        self.assertEqual(PRODUCTION_SHA, sha(self.backup()))
        self.assertEqual(PRODUCTION_SHA, out["previous_manifest_backup_sha256"])
        self.assertEqual(self.before, self.backup().read_bytes())
        # The same line again is refused and leaves the backup bytes as they were.
        applied = self.manifest.read_bytes()
        code, out = self.run_main(argv)
        self.assertEqual(2, code, out)
        self.assertEqual("PRODUCTION_MANIFEST_STALE", out["reason"])
        self.assertEqual(applied, self.manifest.read_bytes())
        self.assertEqual(self.before, self.backup().read_bytes())

    def test_t8_interrupted_cutover_can_be_rerun(self) -> None:
        argv = self.argv(apply=True)
        with mock.patch.object(renew, "write_production_combined_activation_manifest",
                               side_effect=OSError("interrupted")):
            code, out = self.run_main(argv)
        self.assertEqual(2, code, out)
        self.assertEqual(self.before, self.manifest.read_bytes())
        self.assertEqual(PRODUCTION_SHA, sha(self.backup()))
        code, out = self.run_main(argv)
        self.assertEqual(0, code, out)
        self.assertEqual(self.new, json.loads(self.manifest.read_text(encoding="utf-8"))[
            "session_calendar"]["active_calendar_hash"])
        self.assertEqual(self.before, self.backup().read_bytes())

    def test_t8_foreign_backup_is_refused(self) -> None:
        self.backup().parent.mkdir(parents=True, exist_ok=True)
        self.backup().write_bytes(b"{}\n")
        self.assert_rejected(self.argv(apply=True), "BACKUP_MISMATCH")
        self.assertEqual(b"{}\n", self.backup().read_bytes())

    def test_t9_latest_completed_session_across_the_year_end(self) -> None:
        code, out = self.run_main(self.argv(apply=True))
        self.assertEqual(0, code, out)
        for observed, expected in (("2027-01-01T20:00:00-05:00", "2026-12-31"),
                                   ("2027-01-05T09:00:00-05:00", "2027-01-04")):
            snapshot = integrated.load_production_integrated_authority_snapshot(
                trusted_root=self.root, decision_as_of=observed, resolved_at=observed)
            view = integrated.derive_us_market_session_authority_from_snapshot(
                snapshot, observed, primary_listing_operating_mic="XNYS", decision_as_of=observed)
            self.assertEqual("VERIFIED", view.authority_status, observed)
            self.assertEqual(expected, view.expected_completed_session.session_date, observed)


if __name__ == "__main__":
    unittest.main()
