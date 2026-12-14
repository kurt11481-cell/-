#!/usr/bin/env python3
"""Stage, and optionally apply, a calendar-only renewal of the K3 Production combined manifest.

The instrument identity binding is read from the current Production manifest and kept as it is; only the
session calendar binding (and the cohort) changes. The new calendar must cover the old coverage and extend
its end, and every session and closure inside the old coverage must be identical. The default run only
writes a staged ACTIVE candidate under workspace/outputs. --apply-production-cutover replaces the
Production manifest through write_production_combined_activation_manifest with the expected current
sha256, after a raw-byte backup of the current manifest. There is no automatic rollback. No order or
quantity authority is involved.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Sequence

from authority_artifact_io import AuthorityArtifactIOError, read_once_no_reparse
from integrated_authority_snapshot import (
    COMBINED_ACTIVATION_RELATIVE_PATH,
    HASH_PATTERN,
    ROOT,
    IntegratedAuthorityLoadError,
    _strict_timestamp,
    build_combined_activation_manifest,
    load_integrated_authority_snapshot,
    load_production_integrated_authority_snapshot,
    write_production_combined_activation_manifest,
    write_staged_production_combined_activation_candidate,
)


MAX_ACTIVATED_AT_AGE = timedelta(minutes=10)
BACKUP_FILENAME = "previous-manifest.json"
# Staged candidates may only be removed from this git-ignored folder (.gitignore: workspace/outputs/activation/).
STAGING_ROOT_RELATIVE = Path("workspace/outputs/activation")
SAFETY_FIELDS = {
    "automatic_rollback": False,
    "order_authority": False,
    "execution_quantity": None,
    "automatic_order": False,
    "broker_submission": "disabled",
}


class RenewalError(ValueError):
    """Fail-closed renewal result with a fixed public reason code."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Stage a calendar-only renewal of the K3 Production manifest and optionally apply it",
    )
    parser.add_argument("--trusted-root", type=Path, default=ROOT)
    parser.add_argument("--session-calendar-artifact-sha256", required=True)
    parser.add_argument("--cohort-id", required=True)
    parser.add_argument("--activated-at", required=True)
    parser.add_argument("--activation-reason", required=True)
    parser.add_argument("--expected-current-manifest-sha256", required=True)
    parser.add_argument("--stage-output", required=True, type=Path)
    parser.add_argument("--apply-production-cutover", action="store_true")
    return parser


def _under_root(path: Path, trusted: Path) -> Path:
    candidate = path if path.is_absolute() else trusted / path
    return Path(os.path.abspath(os.fspath(candidate)))


def _check_activated_at(activated_at: str, now: datetime) -> None:
    try:
        moment = _strict_timestamp(activated_at)
    except (TypeError, ValueError) as exc:
        raise RenewalError("INVALID_INPUT") from exc
    if moment > now:
        raise RenewalError("ACTIVATED_AT_IN_FUTURE")
    if now - moment > MAX_ACTIVATED_AT_AGE:
        raise RenewalError("ACTIVATED_AT_TOO_OLD")


def _read_current_manifest(trusted: Path, expected_sha256: str) -> tuple[bytes, dict[str, Any]]:
    target = trusted / COMBINED_ACTIVATION_RELATIVE_PATH
    if not target.exists():
        raise RenewalError("PRODUCTION_MANIFEST_EXPECTED_BUT_MISSING")
    try:
        raw = read_once_no_reparse(target, trusted)
    except (AuthorityArtifactIOError, OSError) as exc:
        raise RenewalError("INTEGRITY_FAILURE") from exc
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise RenewalError("PRODUCTION_MANIFEST_STALE")
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RenewalError("INTEGRITY_FAILURE") from exc
    if not isinstance(manifest, dict) or not isinstance(manifest.get("instrument_identity"), dict):
        raise RenewalError("INTEGRITY_FAILURE")
    return raw, manifest


def _plain(value: Any) -> Any:
    if isinstance(value, dict) or hasattr(value, "items"):
        return {key: _plain(child) for key, child in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(child) for child in value]
    return value


def _compare_calendars(old: dict[str, Any], new: dict[str, Any]) -> None:
    start, end = old["coverage_start"], old["coverage_end"]
    if new["coverage_start"] > start:
        raise RenewalError("COVERAGE_START_NOT_COVERED")
    if new["coverage_end"] <= end:
        raise RenewalError("COVERAGE_END_NOT_EXTENDED")

    def sessions(artifact: dict[str, Any]) -> list[Any]:
        rows = [row for row in artifact["sessions"] if start <= row["session_date"] <= end]
        return sorted(rows, key=lambda row: row["session_date"])

    def closures(artifact: dict[str, Any]) -> list[Any]:
        rows = [row for row in artifact["closures"] if start <= row["closure_date"] <= end]
        return sorted(rows, key=lambda row: row["closure_date"])

    if sessions(new) != sessions(old):
        raise RenewalError("OLD_COVERAGE_SESSIONS_CHANGED")
    if closures(new) != closures(old):
        raise RenewalError("OLD_COVERAGE_CLOSURES_CHANGED")


def _remove_staged(staged: Path, trusted: Path) -> bool:
    """Remove a rejected staged candidate, only inside the git-ignored staging folder."""
    staging_root = _under_root(STAGING_ROOT_RELATIVE, trusted)
    try:
        staged.relative_to(staging_root)
    except ValueError:
        return False
    if staged.is_file() and not staged.is_symlink():
        staged.unlink()
        return True
    return False


def _prepare_backup(backup: Path, current_raw: bytes, expected_sha256: str) -> str:
    """Raw-byte copy of the current manifest; an existing backup is kept only if it is that same file."""
    if backup.exists() or backup.is_symlink():
        if backup.is_symlink() or not backup.is_file():
            raise RenewalError("BACKUP_MISMATCH")
        if hashlib.sha256(backup.read_bytes()).hexdigest() != expected_sha256:
            raise RenewalError("BACKUP_MISMATCH")
        return expected_sha256
    backup.parent.mkdir(parents=True, exist_ok=True)
    with open(backup, "xb") as stream:
        stream.write(current_raw)
        stream.flush()
        os.fsync(stream.fileno())
    written = hashlib.sha256(backup.read_bytes()).hexdigest()
    if written != expected_sha256:
        raise RenewalError("BACKUP_MISMATCH")
    return written


def renew(
    *,
    trusted_root: Path,
    session_calendar_artifact_sha256: str,
    cohort_id: str,
    activated_at: str,
    activation_reason: str,
    expected_current_manifest_sha256: str,
    stage_output: Path,
    apply_production_cutover: bool,
    now: datetime | None = None,
) -> dict[str, Any]:
    trusted = Path(os.path.abspath(os.fspath(trusted_root)))
    for value in (session_calendar_artifact_sha256, expected_current_manifest_sha256):
        if not isinstance(value, str) or HASH_PATTERN.fullmatch(value) is None:
            raise RenewalError("INVALID_INPUT")
    if not cohort_id or not activation_reason:
        raise RenewalError("INVALID_INPUT")
    _check_activated_at(activated_at, now or datetime.now(timezone.utc))

    current_raw, current_manifest = _read_current_manifest(trusted, expected_current_manifest_sha256)
    current = load_production_integrated_authority_snapshot(
        trusted_root=trusted, decision_as_of=activated_at, resolved_at=activated_at,
        run_id="cal-renewal-current",
    )
    if current.combined_activation_manifest_sha256 != expected_current_manifest_sha256:
        raise RenewalError("PRODUCTION_MANIFEST_STALE")
    if cohort_id == current.activation_cohort_id:
        raise RenewalError("SAME_COHORT")
    identity_block = current_manifest["instrument_identity"]

    manifest = build_combined_activation_manifest(
        trusted_root=trusted,
        identity_artifact_sha256=identity_block["active_registry_hash"],
        session_calendar_artifact_sha256=session_calendar_artifact_sha256,
        cohort_id=cohort_id,
        previous_cohort_id=current.activation_cohort_id,
        activated_at=activated_at,
        activation_status="ACTIVE",
        activation_reason=activation_reason,
    )
    if manifest.get("instrument_identity") != identity_block:
        raise RenewalError("IDENTITY_BLOCK_CHANGED")

    staged_path = _under_root(Path(stage_output), trusted)
    staged_hash = write_staged_production_combined_activation_candidate(
        manifest, staged_path, trusted_root=trusted,
    )
    try:
        staged = load_integrated_authority_snapshot(
            staged_path, trusted_root=trusted, decision_as_of=activated_at,
            required_activation_status="ACTIVE", resolved_at=activated_at, run_id="cal-renewal-staged",
        )
        if staged.identity.registry_hash != current.identity.registry_hash:
            raise RenewalError("IDENTITY_BLOCK_CHANGED")
        if staged.session.calendar_hash != session_calendar_artifact_sha256:
            raise RenewalError("INTEGRITY_FAILURE")
        _compare_calendars(_plain(current.session.artifact), _plain(staged.session.artifact))
    except (RenewalError, IntegratedAuthorityLoadError):
        _remove_staged(staged_path, trusted)
        raise

    result: dict[str, Any] = {
        "status": "PASS",
        "activation_status": "ACTIVE",
        "previous_activation_cohort_id": current.activation_cohort_id,
        "activation_cohort_id": cohort_id,
        "activated_at": activated_at,
        "instrument_identity_artifact_sha256": current.identity.registry_hash,
        "previous_session_calendar_artifact_sha256": current.session.calendar_hash,
        "session_calendar_artifact_sha256": staged.session.calendar_hash,
        "previous_coverage": [current.session.artifact["coverage_start"], current.session.artifact["coverage_end"]],
        "coverage": [staged.session.artifact["coverage_start"], staged.session.artifact["coverage_end"]],
        "expected_current_manifest_sha256": expected_current_manifest_sha256,
        "staged_manifest_path": str(staged_path),
        "staged_manifest_sha256": staged_hash,
        "previous_manifest_backup_path": None,
        "previous_manifest_backup_sha256": None,
        "production_manifest_path": None,
        "production_manifest_sha256": None,
        "production_cutover_performed": False,
    }
    if apply_production_cutover:
        backup = staged_path.parent / BACKUP_FILENAME
        result["previous_manifest_backup_path"] = str(backup)
        result["previous_manifest_backup_sha256"] = _prepare_backup(
            backup, current_raw, expected_current_manifest_sha256,
        )
        production_hash = write_production_combined_activation_manifest(
            manifest, trusted_root=trusted, expected_current_sha256=expected_current_manifest_sha256,
        )
        if production_hash != staged_hash:
            raise RenewalError("STAGED_PRODUCTION_HASH_MISMATCH")
        result["production_manifest_path"] = COMBINED_ACTIVATION_RELATIVE_PATH.as_posix()
        result["production_manifest_sha256"] = production_hash
        result["production_cutover_performed"] = True
    result.update(SAFETY_FIELDS)
    return result


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = renew(
            trusted_root=args.trusted_root,
            session_calendar_artifact_sha256=args.session_calendar_artifact_sha256,
            cohort_id=args.cohort_id,
            activated_at=args.activated_at,
            activation_reason=args.activation_reason,
            expected_current_manifest_sha256=args.expected_current_manifest_sha256,
            stage_output=args.stage_output,
            apply_production_cutover=args.apply_production_cutover,
        )
    except (RenewalError, IntegratedAuthorityLoadError) as exc:
        failure = {"status": "FAILED", "reason": exc.reason}
        failure.update(SAFETY_FIELDS)
        print(json.dumps(failure, ensure_ascii=True, indent=2, sort_keys=True))
        return 2
    except OSError as exc:
        failure = {"status": "FAILED", "reason": "IO_FAILURE", "detail": type(exc).__name__}
        failure.update(SAFETY_FIELDS)
        print(json.dumps(failure, ensure_ascii=True, indent=2, sort_keys=True))
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
