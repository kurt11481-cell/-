#!/usr/bin/env python3
"""Gemini room door, step 1 (pack).

Reads the job spec (job.json + task.md) in the record folder, checks every requested file against the
approved list, scans it, builds one ustar tar in memory and writes it into the payload range of the input
fixed VHDX; the output disk payload is zeroed. Writes pack.json and a copy of every sent file.

Usage: python manage-us-stock-strategy/scripts/gemini_room_pack.py --job <job_id> [--dry-run] [--check-disks]
Nothing here starts another program.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import secrets
import sys
import tarfile
from pathlib import Path

import gemini_room_common as common

JOB_SCHEMA = "gemini-room-job-1"
PACK_SCHEMA = "gemini-room-pack-1"
JOB_KEYS = frozenset(("schema", "job_id", "kind", "files", "allow_new", "max_minutes"))
KINDS = ("dev_make", "doc_scan", "web_research")
MANIFEST_HEADING = "## " + chr(0xBA85) + chr(0xB2E8)  # the Korean word for 'list', kept ASCII in source
MANIFEST_ROW_RE = re.compile(r"^\| \d+ \| ")
MANIFEST_NAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")
AGY_LINE_RE = re.compile(r"^[a-z0-9 -]+$")


class PackStop(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


# ---------------------------------------------------------------- manifest

def read_manifest(repo_root, cfg):
    """Return (rows, {path: sha256}, doc_sha256). Raises PackStop on any mismatch."""
    path = Path(repo_root).joinpath(*cfg["manifest_doc"].split("/"))
    try:
        raw = path.read_bytes()
        text = raw.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        raise PackStop("MANIFEST_MISSING") from None
    lines = text.replace("\r", "").split("\n")
    start = None
    for index, line in enumerate(lines):
        if line == MANIFEST_HEADING or line.startswith(MANIFEST_HEADING + " "):
            start = index + 1
            break
    if start is None:
        raise PackStop("MANIFEST_MISSING")
    rows = []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        if MANIFEST_ROW_RE.match(line):
            rows.append(line)
    if len(rows) != cfg["manifest_rows"]:
        raise PackStop("MANIFEST_ROWS")
    if common.sha256_hex(("\n".join(rows) + "\n").encode("utf-8")) != cfg["manifest_table_sha256"]:
        raise PackStop("MANIFEST_CHANGED")
    approved = {}
    for row in rows:
        cells = [cell.strip() for cell in row.split("|")]
        if len(cells) < 5:
            raise PackStop("MANIFEST_BAD_ROW")
        name, digest = cells[2], cells[3]
        if not MANIFEST_NAME_RE.fullmatch(name) or not common.HEX64_RE.fullmatch(digest):
            raise PackStop("MANIFEST_BAD_ROW")
        repo_path = cfg["manifest_prefix"] + name
        if repo_path in approved:
            raise PackStop("MANIFEST_BAD_ROW")
        approved[repo_path] = digest
    return rows, approved, common.sha256_hex(raw)


# ---------------------------------------------------------------- job spec

def _path_list_ok(value, max_count) -> bool:
    return (isinstance(value, list) and len(value) <= max_count and len(set(value)) == len(value)
            and all(common.valid_repo_path(item) for item in value))


def read_job(repo_root, cfg, job_id, rdir, authority_globs):
    job_path = rdir / "job.json"
    try:
        job = json.loads(job_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise PackStop("JOB_INVALID:job.json") from None
    if not isinstance(job, dict) or set(job) != JOB_KEYS:
        raise PackStop("JOB_INVALID:keys")
    if job["schema"] != JOB_SCHEMA:
        raise PackStop("JOB_INVALID:schema")
    if job["job_id"] != job_id:
        raise PackStop("JOB_INVALID:job_id")
    if job["kind"] not in KINDS:
        raise PackStop("JOB_INVALID:kind")
    if not _path_list_ok(job["files"], cfg["manifest_rows"]):
        raise PackStop("JOB_INVALID:files")
    allow_new = job["allow_new"]
    if not _path_list_ok(allow_new, cfg["limits"]["out_files"]):
        raise PackStop("JOB_INVALID:allow_new")
    if job["kind"] != "dev_make" and allow_new:
        raise PackStop("JOB_INVALID:allow_new")
    root = Path(repo_root)
    for item in allow_new:
        if not any(common.glob_match(item, pattern) for pattern in cfg["allow_new_globs"]):
            raise PackStop("JOB_INVALID:allow_new")
        if common.path_denied(item, cfg, authority_globs):
            raise PackStop("JOB_INVALID:allow_new")
        if item in job["files"] or root.joinpath(*item.split("/")).exists():
            raise PackStop("JOB_INVALID:allow_new")
    minutes = job["max_minutes"]
    if not isinstance(minutes, int) or isinstance(minutes, bool) or not 1 <= minutes <= cfg["max_minutes"]:
        raise PackStop("JOB_INVALID:max_minutes")
    try:
        task_raw = (rdir / "task.md").read_bytes()
        task_text = task_raw.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        raise PackStop("JOB_INVALID:task.md") from None
    if not 1 <= len(task_raw) <= cfg["task_max_bytes"]:
        raise PackStop("JOB_INVALID:task.md")
    return job, task_raw, task_text


# ---------------------------------------------------------------- tar

def job_env_bytes(cfg, run_id, job) -> bytes:
    agy = " ".join(cfg["agy_args"])
    if not AGY_LINE_RE.fullmatch(agy):
        raise PackStop("CONFIG_INVALID:agy_args")
    print_timeout = max(1, min(cfg["print_timeout_min"], job["max_minutes"] - 2))
    limits = cfg["limits"]
    lines = [
        "RUN_ID=%s" % run_id,
        "JOB_ID=%s" % job["job_id"],
        "KIND=%s" % job["kind"],
        "MAX_MINUTES=%d" % job["max_minutes"],
        "PRINT_TIMEOUT_MIN=%d" % print_timeout,
        "OUT_BYTES=%d" % cfg["out_bytes"],
        "OUT_FILES=%d" % limits["out_files"],
        "OUT_FILE_BYTES=%d" % limits["out_file_bytes"],
        "LOG_BYTES=%d" % limits["log_bytes"],
        'AGY_ARGS="%s"' % agy,
    ]
    return ("\n".join(lines) + "\n").encode("ascii")


def build_tar(entries) -> bytes:
    """entries: list of (name, bytes). Regular files only, fixed owner, mode and time."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for name, data in entries:
            info = tarfile.TarInfo(name)
            info.type = tarfile.REGTYPE
            info.size = len(data)
            info.mode = 0o644
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            info.mtime = 0
            archive.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


# ---------------------------------------------------------------- pack

def _count_lines(text: str) -> int:
    return len(text.splitlines())


def pack(repo_root, cfg, job_id, dry_run=False, environ=None, disk_dir=None) -> dict:
    result = {"job_id": job_id, "dry_run": bool(dry_run), "sent": [], "dropped": []}
    try:
        result.update(_pack(repo_root, cfg, job_id, bool(dry_run), environ, disk_dir, result))
        result["status"] = "OK"
    except PackStop as stop:
        result["status"] = stop.code
    return result


def _pack(repo_root, cfg, job_id, dry_run, environ, disk_dir, result) -> dict:
    root = Path(repo_root)
    if not isinstance(job_id, str) or not common.JOB_ID_RE.fullmatch(job_id):
        raise PackStop("JOB_INVALID:job_id")
    rdir = common.record_dir(root, cfg, job_id)
    try:
        authority_globs = common.load_authority_globs(root)
    except (OSError, UnicodeDecodeError, ValueError):
        raise PackStop("AUTHORITY_PATHS_MISSING") from None
    job, task_raw, task_text = read_job(root, cfg, job_id, rdir, authority_globs)
    if (rdir / "pack.json").exists():
        raise PackStop("ALREADY_PACKED")
    _rows, approved, manifest_doc_sha = read_manifest(root, cfg)
    private_words = common.private_words_from_env(environ)

    sent, dropped = [], []
    for path in job["files"]:
        if path not in approved:
            raise PackStop("NOT_IN_MANIFEST:%s" % path)
        if common.path_denied(path, cfg, authority_globs):
            raise PackStop("DENIED:%s" % path)
        try:
            data = root.joinpath(*path.split("/")).read_bytes()
        except OSError:
            dropped.append({"path": path, "reason": "MISSING"})
            continue
        if common.sha256_hex(data) != approved[path]:
            dropped.append({"path": path, "reason": "HASH_CHANGED"})
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = None
        if text is None or b"\0" in data:
            dropped.append({"path": path, "reason": "NOT_TEXT"})
            continue
        hits = common.scan_text(text, private_words)
        if hits:
            dropped.append({"path": path, "reason": "SCAN:" + ",".join(hits)})
            continue
        sent.append({"path": path, "sha256": common.sha256_hex(data), "bytes": len(data),
                     "lines": _count_lines(text), "_data": data})
    result["dropped"] = dropped
    if dropped and job["kind"] == "dev_make":
        raise PackStop("FILES_DROPPED")
    if job["files"] and not sent:
        raise PackStop("ALL_DROPPED")
    task_hits = common.scan_text(task_text, private_words)
    if task_hits:
        raise PackStop("TASK_SCAN:" + ",".join(task_hits))

    run_id = secrets.token_hex(16)
    guest_path = root.joinpath(*common.GUEST_SCRIPT.split("/"))
    try:
        guest = guest_path.read_bytes().replace(b"\r", b"")
    except OSError:
        raise PackStop("GUEST_MISSING") from None
    if not guest or not guest.isascii():
        raise PackStop("GUEST_MISSING")
    entries = [("run.sh", guest), ("job.env", job_env_bytes(cfg, run_id, job)), ("task.md", task_raw)]
    entries += [("files/" + item["path"], item["_data"]) for item in sent]
    try:
        tar_data = build_tar(entries)
    except ValueError:
        raise PackStop("TAR_NAME") from None
    if len(tar_data) > cfg["in_bytes"]:
        raise PackStop("TOO_BIG")

    in_payload_sha = None
    if not dry_run:
        in_disk, out_disk = common.disk_paths(cfg, disk_dir)
        try:
            common.vhdx_payload_range(in_disk, cfg["in_bytes"])
            common.vhdx_payload_range(out_disk, cfg["out_bytes"])
            common.write_payload(in_disk, cfg["in_bytes"], tar_data)
            common.zero_payload(out_disk, cfg["out_bytes"])
        except common.VhdxError as exc:
            raise PackStop("DISK:" + exc.code) from None
        except FileNotFoundError:
            raise PackStop("DISK:MISSING") from None
        except OSError:
            raise PackStop("DISK:IO") from None
        in_payload_sha = common.sha256_hex(tar_data + bytes(cfg["in_bytes"] - len(tar_data)))
        for item in sent:
            target = rdir.joinpath("sent", *item["path"].split("/"))
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(item["_data"])

    record = {
        "schema": PACK_SCHEMA,
        "job_id": job_id,
        "run_id": run_id,
        "kind": job["kind"],
        "dry_run": dry_run,
        "created_utc": common.utc_now(),
        "manifest_doc_sha256": manifest_doc_sha,
        "sent": [{k: v for k, v in item.items() if k != "_data"} for item in sent],
        "dropped": dropped,
        "allow_new": list(job["allow_new"]),
        "task_sha256": common.sha256_hex(task_raw),
        "tar_bytes": len(tar_data),
        "tar_sha256": common.sha256_hex(tar_data),
        "in_payload_sha256": in_payload_sha,
    }
    if dry_run:
        common.write_json(rdir / "pack-dryrun.json", record)
    else:
        common.write_json(rdir / "pack.json", record, exclusive=True)
    out = dict(record)
    out["_tar"] = tar_data
    return out


def check_disks(cfg, disk_dir=None) -> dict:
    """Run only the fixed VHDX checks on both disks. Writes nothing."""
    out = {}
    in_disk, out_disk = common.disk_paths(cfg, disk_dir)
    for label, path, size in (("in", in_disk, cfg["in_bytes"]), ("out", out_disk, cfg["out_bytes"])):
        try:
            offset, length = common.vhdx_payload_range(path, size)
            out[label] = {"status": "OK", "offset": offset, "length": length}
        except common.VhdxError as exc:
            out[label] = {"status": exc.code}
        except OSError:
            out[label] = {"status": "MISSING"}
    return out


def summary_line(result) -> str:
    return "gemini-room-pack job=%s sent=%d dropped=%d dry_run=%s status=%s" % (
        result.get("job_id"), len(result.get("sent") or []), len(result.get("dropped") or []),
        "true" if result.get("dry_run") else "false", result.get("status"))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Pack one Gemini room job into the input disk.")
    parser.add_argument("--job", required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--check-disks", action="store_true")
    args = parser.parse_args(argv)
    try:
        cfg = common.load_config()
    except ValueError:
        print("gemini-room-pack job=%s sent=0 dropped=0 dry_run=%s status=CONFIG_INVALID"
              % (args.job, "true" if args.dry_run else "false"))
        return 2
    if args.check_disks:
        disks = check_disks(cfg)
        ok = all(item["status"] == "OK" for item in disks.values())
        for label in ("in", "out"):
            item = disks[label]
            print("gemini-room-disk disk=%s status=%s offset=%s length=%s"
                  % (label, item["status"], item.get("offset", "-"), item.get("length", "-")))
        print("gemini-room-pack check_disks in=%s out=%s status=%s"
              % (disks["in"]["status"], disks["out"]["status"], "OK" if ok else "DISK_CHECK_FAILED"))
        return 0 if ok else 2
    result = pack(common.REPO_ROOT, cfg, args.job, dry_run=args.dry_run)
    for item in result.get("dropped") or []:
        print("dropped path=%s reason=%s" % (item["path"], item["reason"]))
    print(summary_line(result))
    return 0 if result["status"] == "OK" else 2


if __name__ == "__main__":
    sys.exit(main())
