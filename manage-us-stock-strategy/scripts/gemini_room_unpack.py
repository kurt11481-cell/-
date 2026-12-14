#!/usr/bin/env python3
"""Gemini room door, step 3 (unpack).

Reads the output fixed VHDX as a plain file (never attached), parses the ustar tar in its payload one
member at a time and keeps regular files only. Any link, device, FIFO, sparse, pax or unexpected member
rejects the whole result and nothing is written to out/. Accepted files are stored only under numbered
names (0001.bin, ...); the room's names are kept in unpack.json. Then the gate runs.

Usage: python manage-us-stock-strategy/scripts/gemini_room_unpack.py --job <job_id>
Nothing here starts another program and no tar member is ever materialized by the tar module.
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import tarfile
from pathlib import Path

import gemini_room_common as common
import gemini_room_gate as gate

UNPACK_SCHEMA = "gemini-room-unpack-1"
LOG_NAMES = ("agy-out.txt", "agy-err.txt")
META_NAME = "meta.txt"
META_KEYS = ("RUN_ID", "RC", "START", "END", "NFILES", "TRUNCATED")
META_LINE_RE = re.compile(r"^([A-Z_]+)=([0-9A-Za-z-]{1,40})$")
ACCEPTED_TYPES = (tarfile.REGTYPE, tarfile.AREGTYPE)


class Reject(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


def _name_ok(name: str) -> bool:
    if not name or len(name) > 255 or name.startswith("/"):
        return False
    if "\\" in name or ":" in name:
        return False
    if any(not 0x20 <= ord(ch) <= 0x7E for ch in name):
        return False
    return all(part not in ("", ".", "..") for part in name.split("/"))


def read_members(payload: bytes, allowed_files, limits):
    """Return (member_count, [(name, bytes)]). Raises Reject."""
    members = 0
    accepted = []
    seen = set()
    total = 0
    file_count = 0
    try:
        archive = tarfile.open(fileobj=io.BytesIO(payload), mode="r:")
        while True:
            member = archive.next()
            if member is None:
                break
            members += 1
            if members > limits["tar_members"]:
                raise Reject("TOO_MANY")
            if member.pax_headers or member.sparse is not None:
                raise Reject("TYPE")
            name = member.name
            if name.startswith("./"):
                name = name[2:]
            if name in ("", "."):
                if member.type == tarfile.DIRTYPE:
                    continue
                raise Reject("NAME")
            if not _name_ok(name):
                raise Reject("NAME")
            if member.type == tarfile.DIRTYPE:
                continue
            if member.type not in ACCEPTED_TYPES:
                raise Reject("TYPE")
            is_file = name.startswith("files/")
            if not (name == META_NAME or name in LOG_NAMES or (is_file and name[6:] in allowed_files)):
                raise Reject("UNEXPECTED")
            folded = name.casefold()
            if folded in seen:
                raise Reject("DUP")
            seen.add(folded)
            cap = limits["log_bytes"] if name in LOG_NAMES else limits["out_file_bytes"]
            total += member.size
            file_count += 1 if is_file else 0
            if member.size > cap or total > limits["out_total_bytes"] or file_count > limits["out_files"]:
                raise Reject("SIZE")
            handle = archive.extractfile(member)
            data = handle.read(member.size) if handle is not None else None
            if data is None or len(data) != member.size:
                raise Reject("TAR")
            accepted.append((name, data))
        if archive.pax_headers:
            raise Reject("TYPE")
        tail = payload[archive.offset:]
        if tail != bytes(len(tail)):
            raise Reject("TAR")
    except tarfile.TarError:
        raise Reject("TAR") from None
    if META_NAME not in {name for name, _ in accepted}:
        raise Reject("META")
    return members, accepted


def parse_meta(data: bytes, run_id: str) -> dict:
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError:
        raise Reject("META") from None
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    meta = {}
    for line in lines:
        match = META_LINE_RE.fullmatch(line)
        if not match or match.group(1) in meta:
            raise Reject("META")
        meta[match.group(1)] = match.group(2)
    if set(meta) != set(META_KEYS):
        raise Reject("META")
    if meta["RUN_ID"] != run_id:
        raise Reject("RUN_ID")
    return meta


def unpack(repo_root, cfg, job_id, disk_dir=None, environ=None) -> dict:
    result = {"job_id": job_id}
    if not isinstance(job_id, str) or not common.JOB_ID_RE.fullmatch(job_id):
        result["status"] = "JOB_INVALID"
        return result
    rdir = common.record_dir(repo_root, cfg, job_id)
    try:
        pack_record = common.read_json(rdir / "pack.json")
    except (OSError, ValueError):
        pack_record = None
    if not isinstance(pack_record, dict) or pack_record.get("dry_run") is not False:
        result["status"] = "NOT_PACKED"
        return result
    if (rdir / "unpack.json").exists():
        result["status"] = "ALREADY_UNPACKED"
        return result
    _in_disk, out_disk = common.disk_paths(cfg, disk_dir)
    try:
        payload = common.read_payload(out_disk, cfg["out_bytes"])
    except common.VhdxError as exc:
        result["status"] = "DISK:" + exc.code
        return result
    except FileNotFoundError:
        result["status"] = "DISK:MISSING"
        return result
    except OSError:
        result["status"] = "DISK:IO"
        return result

    run_id = pack_record.get("run_id")
    record = {"schema": UNPACK_SCHEMA, "job_id": job_id, "run_id": run_id, "members": 0,
              "payload_sha256": common.sha256_hex(payload), "meta": None, "files": []}
    accepted = []
    if payload == bytes(len(payload)):
        record["status"] = "NO_OUTPUT"
    else:
        allowed = {item["path"] for item in pack_record.get("sent") or []}
        allowed |= set(pack_record.get("allow_new") or [])
        try:
            members, accepted = read_members(payload, allowed, cfg["limits"])
            record["members"] = members
            meta_data = [data for name, data in accepted if name == META_NAME][0]
            record["meta"] = parse_meta(meta_data, run_id)
            record["status"] = "OK"
        except Reject as rej:
            record["status"] = "REJECT:" + rej.reason
            record["meta"] = None
            accepted = []

    if record["status"] == "OK":
        out_dir = rdir / "out"
        out_dir.mkdir(exist_ok=True)
        for number, (name, data) in enumerate(accepted, start=1):
            stored = "%04d.bin" % number
            with open(out_dir / stored, "xb") as handle:
                handle.write(data)
            record["files"].append({"name": name, "stored": stored, "bytes": len(data),
                                    "sha256": common.sha256_hex(data)})
    common.write_json(rdir / "unpack.json", record, exclusive=True)
    result.update(record)
    if record["status"] == "OK":
        result["gate"] = gate.run_gate(repo_root, cfg, job_id, environ=environ)
    return result


def summary_line(result) -> str:
    return "gemini-room-unpack job=%s status=%s" % (result.get("job_id"), result.get("status"))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Unpack the Gemini room output disk (read as a file).")
    parser.add_argument("--job", required=True)
    parser.add_argument("--disk-dir", default=None)
    args = parser.parse_args(argv)
    if args.disk_dir is not None and not Path(args.disk_dir).is_absolute():
        print("gemini-room-unpack job=%s status=DISK_DIR_INVALID" % args.job)
        return 2
    try:
        cfg = common.load_config()
    except ValueError:
        print("gemini-room-unpack job=%s status=CONFIG_INVALID" % args.job)
        return 2
    result = unpack(common.REPO_ROOT, cfg, args.job, disk_dir=args.disk_dir)
    print(summary_line(result))
    if result.get("status") != "OK":
        return 2
    gate_result = result["gate"]
    print(gate_result["line"])
    return 0 if gate_result.get("verdict") == "PASS" else 2


if __name__ == "__main__":
    sys.exit(main())
