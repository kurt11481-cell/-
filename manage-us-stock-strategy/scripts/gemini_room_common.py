#!/usr/bin/env python3
"""Gemini room door: shared helpers for pack, unpack and gate.

Config loading and validation, CRC-32C, the data range of a fixed VHDX file (MS-VHDX 1.0), record
paths, repository glob matching and the text scans. Nothing in this module starts another program;
it only reads and writes plain files.
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
import re
import struct
import uuid
from datetime import datetime, timezone
from os import environ as _PROCESS_ENV
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
CONFIG_PATH = SCRIPT_DIR.parent / "assets" / "gemini-room-config.json"
AUTHORITY_PATHS_FILE = "tools/dev_pipeline/authority-paths.txt"
GUEST_SCRIPT = "manage-us-stock-strategy/scripts/gemini_room_guest.sh"
CONFIG_SCHEMA = "gemini-room-config-1"

JOB_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,31}$")
NAME_RE = re.compile(r"^[A-Za-z0-9 ._-]{1,64}$")
DISK_NAME_RE = re.compile(r"^[A-Za-z0-9._-]{1,64}\.vhdx$")
REPO_PATH_RE = re.compile(r"^[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*$")
AGY_TOKEN_RE = re.compile(r"^--?[a-z][a-z-]*$|^[a-z]+$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")

INT_KEYS = ("in_bytes", "out_bytes", "manifest_rows", "max_minutes", "print_timeout_min", "task_max_bytes",
            "added_line_max_chars")
LIMIT_KEYS = ("tar_members", "out_files", "out_file_bytes", "out_total_bytes", "changed_lines", "log_bytes")
GLOB_LIST_KEYS = ("allow_new_globs", "deny_globs")
PATTERN_KEYS = ("gate_reject_patterns", "gate_flag_patterns")
CONFIG_KEYS = frozenset(("schema", "vm_name", "checkpoint", "disk_dir", "in_disk", "out_disk", "record_root",
                         "manifest_doc", "manifest_prefix", "limits", "flag_names", "manifest_table_sha256",
                         "agy_args") + INT_KEYS + GLOB_LIST_KEYS + PATTERN_KEYS)

KIB = 1024
MIB = 1024 * 1024


# ---------------------------------------------------------------- config

def _int_ok(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _str_list_ok(value) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) and item for item in value)


def _rel_path_ok(value, trailing_slash=False) -> bool:
    if not isinstance(value, str):
        return False
    text = value[:-1] if trailing_slash and value.endswith("/") else value
    if trailing_slash and not value.endswith("/"):
        return False
    if not REPO_PATH_RE.match(text) or "\n" in text:
        return False
    return all(part not in (".", "..") for part in text.split("/"))


def load_config(path=None) -> dict:
    """Read and validate the room config. Any problem raises ValueError (fail closed)."""
    config_path = Path(path) if path is not None else CONFIG_PATH
    try:
        cfg = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("config unreadable: %s" % type(exc).__name__) from None
    validate_config(cfg)
    return cfg


def validate_config(cfg) -> None:
    if not isinstance(cfg, dict):
        raise ValueError("config is not an object")
    keys = set(cfg)
    if keys != CONFIG_KEYS:
        raise ValueError("config keys differ: missing=%s extra=%s"
                         % (sorted(CONFIG_KEYS - keys), sorted(keys - CONFIG_KEYS)))
    if cfg["schema"] != CONFIG_SCHEMA:
        raise ValueError("config schema")
    for key in ("vm_name", "checkpoint"):
        if not isinstance(cfg[key], str) or not NAME_RE.fullmatch(cfg[key]):
            raise ValueError("config %s" % key)
    if not isinstance(cfg["disk_dir"], str) or not cfg["disk_dir"] or "\n" in cfg["disk_dir"]:
        raise ValueError("config disk_dir")
    for key in ("in_disk", "out_disk"):
        if not isinstance(cfg[key], str) or not DISK_NAME_RE.fullmatch(cfg[key]):
            raise ValueError("config %s" % key)
    if cfg["in_disk"].lower() == cfg["out_disk"].lower():
        raise ValueError("config in_disk equals out_disk")
    for key in INT_KEYS:
        if not _int_ok(cfg[key]):
            raise ValueError("config %s" % key)
    if cfg["in_bytes"] == cfg["out_bytes"]:
        raise ValueError("config in_bytes equals out_bytes")
    for key in ("record_root", "manifest_doc"):
        if not _rel_path_ok(cfg[key]):
            raise ValueError("config %s" % key)
    if not _rel_path_ok(cfg["manifest_prefix"], trailing_slash=True):
        raise ValueError("config manifest_prefix")
    limits = cfg["limits"]
    if not isinstance(limits, dict) or set(limits) != set(LIMIT_KEYS):
        raise ValueError("config limits keys")
    for key in LIMIT_KEYS:
        if not _int_ok(limits[key]):
            raise ValueError("config limits.%s" % key)
    for key in GLOB_LIST_KEYS + ("flag_names",):
        if not _str_list_ok(cfg[key]) or not cfg[key]:
            raise ValueError("config %s" % key)
    if not isinstance(cfg["manifest_table_sha256"], str) or not HEX64_RE.fullmatch(cfg["manifest_table_sha256"]):
        raise ValueError("config manifest_table_sha256")
    agy = cfg["agy_args"]
    if not _str_list_ok(agy) or not agy or not all(AGY_TOKEN_RE.fullmatch(token) for token in agy):
        raise ValueError("config agy_args")
    for key in PATTERN_KEYS:
        if not _str_list_ok(cfg[key]) or not cfg[key]:
            raise ValueError("config %s" % key)
        for pattern in cfg[key]:
            try:
                re.compile(pattern)
            except re.error:
                raise ValueError("config %s pattern" % key) from None


def compiled_patterns(cfg, key) -> list:
    return [re.compile(pattern) for pattern in cfg[key]]


def disk_paths(cfg, disk_dir=None):
    base = Path(disk_dir) if disk_dir is not None else Path(cfg["disk_dir"])
    return base / cfg["in_disk"], base / cfg["out_disk"]


# ---------------------------------------------------------------- small helpers

def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def json_bytes(obj) -> bytes:
    return (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode("ascii")


def write_json(path, obj, exclusive=False) -> None:
    with open(path, "xb" if exclusive else "wb") as handle:
        handle.write(json_bytes(obj))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def valid_repo_path(value) -> bool:
    return _rel_path_ok(value)


def record_dir(repo_root, cfg, job_id) -> Path:
    if not isinstance(job_id, str) or not JOB_ID_RE.fullmatch(job_id):
        raise ValueError("job_id")
    return Path(repo_root).joinpath(*cfg["record_root"].split("/"), job_id)


def load_authority_globs(repo_root) -> list:
    """Glob lines of the authority path list (comments and blank lines skipped). Missing file raises."""
    text = (Path(repo_root) / AUTHORITY_PATHS_FILE).read_text(encoding="utf-8").replace("\r", "")
    globs = []
    for line in text.split("\n"):
        line = line.strip()
        if line and not line.startswith("#"):
            globs.append(line)
    if not globs:
        raise ValueError("authority path list is empty")
    return globs


# ---------------------------------------------------------------- globs

@functools.lru_cache(maxsize=512)
def _glob_regex(pattern: str):
    out = []
    i = 0
    text = pattern.lower()
    while i < len(text):
        if text.startswith("**/", i):
            out.append("(?:[^/]+/)*")
            i += 3
        elif text.startswith("**", i):
            out.append(".*")
            i += 2
        elif text[i] == "*":
            out.append("[^/]*")
            i += 1
        elif text[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(text[i]))
            i += 1
    return re.compile("".join(out), re.DOTALL)


def glob_match(path: str, pattern: str) -> bool:
    """Repo-relative glob: '*' stays in one folder, '**/' is zero or more folders, case-insensitive."""
    return _glob_regex(pattern).fullmatch(path.replace("\\", "/").lower()) is not None


def path_denied(path: str, cfg, authority_globs) -> bool:
    return any(glob_match(path, pattern) for pattern in list(cfg["deny_globs"]) + list(authority_globs))


# ---------------------------------------------------------------- CRC-32C

def _crc32c_table():
    table = []
    for n in range(256):
        c = n
        for _ in range(8):
            c = (c >> 1) ^ 0x82F63B78 if c & 1 else c >> 1
        table.append(c)
    return tuple(table)


_CRC32C_TABLE = _crc32c_table()


def crc32c(data: bytes) -> int:
    crc = 0xFFFFFFFF
    table = _CRC32C_TABLE
    for byte in data:
        crc = table[(crc ^ byte) & 0xFF] ^ (crc >> 8)
    return crc ^ 0xFFFFFFFF


# ---------------------------------------------------------------- fixed VHDX

VHDX_FILE_SIGNATURE = b"vhdxfile"
HEADER_OFFSETS = (64 * KIB, 128 * KIB)
HEADER_SIZE = 4 * KIB
REGION_TABLE_OFFSET = 192 * KIB
REGION_TABLE_SIZE = 64 * KIB
REGION_MAX_ENTRIES = 2047
METADATA_MAX_ENTRIES = 2047
BAT_GUID = uuid.UUID("2DC27766-F623-4200-9D64-115E9BFD4A08").bytes_le
METADATA_GUID = uuid.UUID("8B7CA206-4790-4B9A-B8FE-575F050F886E").bytes_le
FILE_PARAMETERS_GUID = uuid.UUID("CAA16737-FA36-4D43-B3B6-33F0AA44E76B").bytes_le
VIRTUAL_DISK_SIZE_GUID = uuid.UUID("2FA54224-CD1B-4876-B211-5DBED83BF4B8").bytes_le
LOGICAL_SECTOR_SIZE_GUID = uuid.UUID("8141BF1D-A96F-4709-BA47-F233A8FAAB5F").bytes_le
PAYLOAD_BLOCK_FULLY_PRESENT = 6
HAS_PARENT_FLAG = 0x2


class VhdxError(Exception):
    """A fixed VHDX check failed. .code is a short reason code."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def bat_index(i: int, chunk_ratio: int) -> int:
    """BAT slot of payload block i: one sector bitmap slot follows every chunk_ratio payload blocks."""
    return i + i // chunk_ratio


def _read_at(handle, offset: int, length: int, code: str) -> bytes:
    handle.seek(offset)
    data = handle.read(length)
    if len(data) != length:
        raise VhdxError(code)
    return data


def _current_header(handle) -> bytes:
    best = None
    for offset in HEADER_OFFSETS:
        header = _read_at(handle, offset, HEADER_SIZE, "TOO_SMALL")
        if header[:4] != b"head":
            continue
        stored = struct.unpack_from("<I", header, 4)[0]
        if crc32c(header[:4] + b"\0\0\0\0" + header[8:]) != stored:
            continue
        sequence = struct.unpack_from("<Q", header, 8)[0]
        if best is None or sequence > best[0]:
            best = (sequence, header)
    if best is None:
        raise VhdxError("BAD_HEADER")
    return best[1]


def _regions(handle, file_size: int) -> dict:
    table = _read_at(handle, REGION_TABLE_OFFSET, REGION_TABLE_SIZE, "TOO_SMALL")
    if table[:4] != b"regi":
        raise VhdxError("BAD_REGION")
    stored = struct.unpack_from("<I", table, 4)[0]
    if crc32c(table[:4] + b"\0\0\0\0" + table[8:]) != stored:
        raise VhdxError("BAD_REGION")
    count = struct.unpack_from("<I", table, 8)[0]
    if count > REGION_MAX_ENTRIES:
        raise VhdxError("BAD_REGION")
    regions = {}
    for k in range(count):
        base = 16 + 32 * k
        guid = table[base:base + 16]
        offset, length, required = struct.unpack_from("<QII", table, base + 16)
        if guid in regions:
            raise VhdxError("BAD_REGION")
        if guid not in (BAT_GUID, METADATA_GUID) and required & 1:
            raise VhdxError("BAD_REGION")
        regions[guid] = (offset, length)
    if BAT_GUID not in regions or METADATA_GUID not in regions:
        raise VhdxError("REGION_MISSING")
    for guid in (BAT_GUID, METADATA_GUID):
        offset, length = regions[guid]
        if offset < MIB or offset % MIB or length <= 0 or offset + length > file_size:
            raise VhdxError("BAD_REGION")
    return regions


def _metadata(handle, offset: int, length: int):
    table = _read_at(handle, offset, length, "BAD_METADATA")
    if table[:8] != b"metadata":
        raise VhdxError("BAD_METADATA")
    count = struct.unpack_from("<H", table, 10)[0]
    if count > METADATA_MAX_ENTRIES or 32 + 32 * count > length:
        raise VhdxError("BAD_METADATA")
    items = {}
    for k in range(count):
        base = 32 + 32 * k
        item_id = table[base:base + 16]
        item_offset, item_length = struct.unpack_from("<II", table, base + 16)
        if item_id in items:
            raise VhdxError("BAD_METADATA")
        items[item_id] = (item_offset, item_length)

    def item(guid: bytes, size: int) -> bytes:
        if guid not in items:
            raise VhdxError("BAD_METADATA")
        item_offset, item_length = items[guid]
        if item_length < size or item_offset + size > length or item_offset < 32:
            raise VhdxError("BAD_METADATA")
        return table[item_offset:item_offset + size]

    block_size, flags = struct.unpack("<II", item(FILE_PARAMETERS_GUID, 8))
    if flags & HAS_PARENT_FLAG:
        raise VhdxError("HAS_PARENT")
    if block_size < MIB or block_size > 256 * MIB or block_size & (block_size - 1):
        raise VhdxError("BAD_METADATA")
    virtual_size = struct.unpack("<Q", item(VIRTUAL_DISK_SIZE_GUID, 8))[0]
    sector = struct.unpack("<I", item(LOGICAL_SECTOR_SIZE_GUID, 4))[0]
    if sector not in (512, 4096) or virtual_size <= 0:
        raise VhdxError("BAD_METADATA")
    return block_size, virtual_size, sector


def _payload_range_handle(handle, file_size: int, expect_bytes: int):
    if file_size < REGION_TABLE_OFFSET + REGION_TABLE_SIZE:
        raise VhdxError("TOO_SMALL")
    if _read_at(handle, 0, 8, "TOO_SMALL") != VHDX_FILE_SIGNATURE:
        raise VhdxError("BAD_SIGNATURE")
    header = _current_header(handle)
    if header[48:64] != bytes(16):
        raise VhdxError("LOG_PENDING")
    regions = _regions(handle, file_size)
    block_size, virtual_size, sector = _metadata(handle, *regions[METADATA_GUID])
    if virtual_size != expect_bytes:
        raise VhdxError("SIZE_MISMATCH")
    numerator = (2 ** 23) * sector
    if numerator % block_size:
        raise VhdxError("BAD_METADATA")
    chunk_ratio = numerator // block_size
    blocks = -(-virtual_size // block_size)
    bat_offset, bat_length = regions[BAT_GUID]
    need = (bat_index(blocks - 1, chunk_ratio) + 1) * 8
    if need > bat_length:
        raise VhdxError("BAD_BAT")
    bat = _read_at(handle, bat_offset, need, "BAD_BAT")
    entries = [struct.unpack_from("<Q", bat, bat_index(i, chunk_ratio) * 8)[0] for i in range(blocks)]
    if any(entry & 0x7 != PAYLOAD_BLOCK_FULLY_PRESENT for entry in entries):
        raise VhdxError("NOT_FIXED")
    first = (entries[0] >> 20) * MIB
    for i, entry in enumerate(entries):
        if (entry >> 20) * MIB != first + i * block_size:
            raise VhdxError("NOT_CONTIGUOUS")
    if first < MIB:
        raise VhdxError("BAD_BAT")
    if first + virtual_size > file_size:
        raise VhdxError("TRUNCATED")
    for region_offset, region_length in regions.values():
        if region_offset < first + virtual_size and first < region_offset + region_length:
            raise VhdxError("REGION_OVERLAP")
    return first, virtual_size


def vhdx_payload_range(path, expect_bytes):
    """(file offset of payload block 0, virtual size) of a fixed, contiguous VHDX. Raises VhdxError."""
    with open(path, "rb") as handle:
        return _payload_range_handle(handle, os.fstat(handle.fileno()).st_size, expect_bytes)


def read_payload(path, expect_bytes) -> bytes:
    with open(path, "rb") as handle:
        offset, length = _payload_range_handle(handle, os.fstat(handle.fileno()).st_size, expect_bytes)
        return _read_at(handle, offset, length, "TRUNCATED")


def write_payload(path, expect_bytes, data) -> None:
    """Write data into the payload range and fill the rest with zeros (exactly expect_bytes)."""
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data must be bytes")
    if len(data) > expect_bytes:
        raise ValueError("TOO_BIG")
    with open(path, "r+b") as handle:
        offset, length = _payload_range_handle(handle, os.fstat(handle.fileno()).st_size, expect_bytes)
        if length != expect_bytes:
            raise VhdxError("SIZE_MISMATCH")
        handle.seek(offset)
        handle.write(bytes(data))
        handle.write(bytes(expect_bytes - len(data)))
        handle.flush()
        os.fsync(handle.fileno())


def zero_payload(path, expect_bytes) -> None:
    write_payload(path, expect_bytes, b"")


# ---------------------------------------------------------------- text scans

DRIVE_PATH_RE = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]")
SECRET_RES = (
    re.compile(r"-----BEGIN"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
    re.compile(r"xox[abprs]-"),
    re.compile(r"(?i)(api[_-]?key|secret|passw(or)?d|token)\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']"),
)
CONTACT_RES = (
    re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}"),
    re.compile(r"\b01[016789][- ]?\d{3,4}[- ]?\d{4}\b"),
)
ACCOUNT_RE = re.compile(r"\b\d{3,6}-\d{2,6}-\d{4,8}\b")
INVISIBLE_RANGES = (
    (0x00AD, 0x00AD), (0x061C, 0x061C), (0x115F, 0x1160), (0x180E, 0x180E), (0x200B, 0x200F),
    (0x202A, 0x202E), (0x2060, 0x2064), (0x2066, 0x2069), (0x3164, 0x3164), (0xFE00, 0xFE0F),
    (0xFEFF, 0xFEFF), (0xFFA0, 0xFFA0), (0xE0000, 0xE007F), (0xE0100, 0xE01EF),
    (0x00, 0x08), (0x0B, 0x0C), (0x0E, 0x1F), (0x7F, 0x9F),
)
INVISIBLE_RE = re.compile(
    "[" + "".join("%s-%s" % (re.escape(chr(low)), re.escape(chr(high))) for low, high in INVISIBLE_RANGES) + "]"
)
SCAN_RULES = ("PRIVATE", "DRIVE_PATH", "SECRET", "CONTACT", "ACCOUNT", "INVISIBLE")


def private_words_from_env(environ=None) -> list:
    """Last folder of USERPROFILE and USERNAME (length 2 or more). No real name is written in the source."""
    env = _PROCESS_ENV if environ is None else environ
    words = []
    profile = str(env.get("USERPROFILE", "") or "")
    last = re.split(r"[\\/]", profile.rstrip("\\/"))[-1] if profile else ""
    for word in (last, str(env.get("USERNAME", "") or "")):
        word = word.strip()
        if len(word) >= 2 and word.casefold() not in [w.casefold() for w in words]:
            words.append(word)
    return words


def scan_text(text: str, private_words) -> list:
    """Names of the scan rules the text hits, in SCAN_RULES order, no duplicates."""
    hits = []
    folded = text.casefold()
    if any(word and word.casefold() in folded for word in private_words):
        hits.append("PRIVATE")
    if DRIVE_PATH_RE.search(text):
        hits.append("DRIVE_PATH")
    if any(rx.search(text) for rx in SECRET_RES):
        hits.append("SECRET")
    if any(rx.search(text) for rx in CONTACT_RES):
        hits.append("CONTACT")
    if ACCOUNT_RE.search(text):
        hits.append("ACCOUNT")
    if INVISIBLE_RE.search(text):
        hits.append("INVISIBLE")
    return hits


def mask_invisible(text: str) -> str:
    return INVISIBLE_RE.sub("?", text)
