"""Shared part of the Gemini dedicated-account automation (gemini-d2): fixed places, schemas, the kind table, the
limits file, the recheck and the size caps. Used by gemini_d2_feeder.py (the owner's account) and gemini_d2_runner.py
(the Gemini account, from the administrator bin copy).

Fixed values only: no argument or environment value changes a place; tests pass their own values in.
Rule names are returned, never the matched text. The text checks call gemini_worker.precheck_text as it is for
every rule except the account rules P3_WIDE and P3_NARROW, which this module sets again for the dedicated account
(gemini-d2share): order-ticket and account-number marks always refused, wider digit and masked shapes, holdings
words allowed. P3_NARROW still drops digits that sit only inside http(s) web addresses (WEB_URL_RE, gemini-d2url).
The wide side also looks at a fold copy (fold_text: invisible characters dropped, all dashes, other-script digits,
mask glyphs and look-alike letters folded) and at front masks such as ****-5678-12 (gemini-d2share2).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path

import gemini_worker as gw

# ---------------------------------------------------------------- fixed places (design 15, builder prompt A)
SHARE_IN = r"C:\gemini-share\in"
SHARE_OUT = r"C:\gemini-share\out"
BIN = r"C:\gemini-d2-bin"
HOME_ROOT = r"C:\gemini-d2-home"
STATE = r"C:\gemini-d2-state"
BIN_PY = BIN + r"\py"
APP_SCRIPTS = BIN + r"\app\manage-us-stock-strategy\scripts"
APP_ASSETS = BIN + r"\app\manage-us-stock-strategy\assets"
AGY_EXE = BIN + r"\agy.exe"

QUEUE_REL = "docs/claude/_gemini-d2-queue"
QUEUE_STOP_REL = QUEUE_REL + "/STOP"
OUT_REL = "workspace/outputs/gemini-d2"
REVIEW_LOG_REL = "docs/claude/gemini-d2-review-log.jsonl"
KINDS_REL = "manage-us-stock-strategy/assets/gemini-d2-kinds.json"
TRIALS_REL = "manage-us-stock-strategy/assets/gemini-d2-trials"
MANIFEST_DOC_REL = "docs/claude/gemini-share-manifest-draft-2026-12-14.md"
MANIFEST_DIR_REL = "manage-us-stock-strategy/scripts"

# bin files written by the administrator install (register_gemini_d2_tasks.ps1)
INSTALL_NAME = "install.json"
LIMITS_NAME = "limits.json"
EXPECT_NAME = "expect.json"
REALNAME_NAME = "realname.json"
MANIFEST_SHA_NAME = "manifest-sha.json"

RUNNER_DIR = "_runner"
ARCHIVE_DIR = "_archive"
HEARTBEAT_NAME = "heartbeat.json"
USAGE_NAME = "usage.json"
STOP_NAME = "STOP"
READY_NAME = "READY"
DONE_NAME = "DONE"
RUNNING_NAME = "RUNNING"
JOB_NAME = "job.json"
FILES_DIR = "files"
RESULT_NAME = "result.md"
META_NAME = "meta.json"

# ---------------------------------------------------------------- schemas
QUEUE_SCHEMA = "gemini-d2-queue-1"
JOB_SCHEMA = "gemini-d2-job-1"
REVIEW_SCHEMA = "gemini-d2-review-1"
KINDS_SCHEMA = "gemini-d2-kinds-1"
META_SCHEMA = "gemini-d2-meta-1"
HEARTBEAT_SCHEMA = "gemini-d2-heartbeat-1"
INSTALL_SCHEMA = "gemini-d2-install-1"
REALNAME_SCHEMA = "gemini-d2-realname-1"
EXPECT_SCHEMA = "gemini-d2-expect-1"
MANIFEST_SHA_SCHEMA = "gemini-d2-manifest-sha-1"
LATCH_SCHEMA = "gemini-d2-latch-1"
SENT_SCHEMA = "gemini-d2-sent-1"

ID_RE = re.compile(r"^d2-(\d{8})-(\d{2})$", re.ASCII)
MODEL_RE = re.compile(r"^gemini-4-(hydrogen|neon)-(low|medium|high|xhigh)$", re.ASCII)
PRINT_TIMEOUT_RE = re.compile(r"^[0-9]{1,3}m$", re.ASCII)
HEX64_RE = re.compile(r"^[0-9a-f]{64}$", re.ASCII)
KST_RE = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} KST$", re.ASCII)
CREATED_RE = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}(:\d{2})? KST$", re.ASCII)
# gemini-d2url U2: one http(s) web address token (scheme, a domain name whose last label is letters, an optional
# port, a tail that starts with / ? or # and holds only A-Z a-z 0-9 - . _ ~ / ? # & = % +). Used only to blank
# addresses in the copy that the narrow account-shape rule (P3_NARROW) looks at again.
# gemini-d2hold H5: re.ASCII so that non-ASCII letters such as U+212A or U+017F must not count as A-Z under
# IGNORECASE.
WEB_URL_RE = re.compile(
    r"https?://(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}(?::[0-9]{1,5})?(?![A-Za-z0-9-])(?:[/?#][A-Za-z0-9\-._~/?#&=%+]*)?",
    re.IGNORECASE | re.ASCII)

QUEUE_KEYS = frozenset({"schema", "id", "created_kst", "kind", "task", "excerpt", "files", "prev_id", "source_note",
                        "max_output_chars"})
QUEUE_REQUIRED = frozenset({"schema", "id", "created_kst", "kind", "task", "max_output_chars"})
QUEUE_FORBIDDEN = frozenset({"model", "effort", "reasoning_effort", "timeout", "print_timeout", "hard_timeout_s",
                             "time_limit", "agent"})
JOB_KEYS = QUEUE_KEYS | {"feeder_kst"}
JOB_REQUIRED = QUEUE_REQUIRED | {"feeder_kst", "files"}
KIND_KEYS = frozenset({"kind", "grade", "model", "time_limit_min", "print_timeout", "hard_timeout_s",
                       "max_output_chars", "places", "prev_id", "starred", "input"})
LIMITS_KEYS = frozenset({"approved_kst", "expires_kst", "approved_ref", "kinds", "daily_max", "agy_sha256",
                         "trial_ids"})
REVIEW_KEYS = frozenset({"schema", "id", "kind", "reviewed_kst", "verdict", "reason", "recheck_source", "reread_pct"})
REVIEW_REQUIRED = frozenset({"schema", "id", "kind", "reviewed_kst", "verdict"})
REJECT_REASONS = gw.REJECT_REASONS  # same codes as the text window (prereg 4)

QUEUE_PLACES = ("cache", "public", "manifest")
ALL_PLACES = QUEUE_PLACES + ("trial",)

# ---------------------------------------------------------------- limits (prereg 1)
FILES_MAX_COUNT = 5
FILES_MAX_BYTES = 262144
TEXT_MAX_BYTES = 24576
FILE_RAW_MAX_BYTES = 1048576
JOB_FILE_MAX_BYTES = 65536
DAILY_MAX = 20
BACKLOG_MAX = 3
REJECT_MIN = 5
REJECT_RATE_MAX = 0.30
UNREVIEWED_HOURS = 72
META_MAX_BYTES = 16384
RESULT_FACTOR = 1.2
KIND_NOT_YET_UNTIL = "2026-12-23 14:42:30 KST"
KIND_NOT_YET_KINDS = ("pub_summary", "counter")
EDITION = 1  # prereg 11: 2026-12-15 15:47:55 KST card 'edition 1' -> starred kinds take manifest files only
TEXT_SUFFIXES = (".md", ".txt", ".csv", ".json")
MANIFEST_SUFFIXES = (".py",)  # approved code copies (manifest table); still strict UTF-8 text without NUL
NAME_BAD_CHARS = frozenset('\\/:*?"<>|')
NAME_MAX = 200
MASK_WORD = "[NAME]"

# fixed jobs of the measurement runs V3 and V11 (builder prompt D): trial id -> (kind, file name, task)
TRIALS = {
    "v3-table": ("table_extract", "v3-table.md",
                 "Put the facts of the attached public text into one Markdown table (item, value, unit). "
                 "Use only the attached text."),
    "v3-ledger": ("ledger_draft", "v3-ledger.md",
                  "List candidate rows for a source ledger from the attached public text: one row per fact with "
                  "the fact, the number and the source line. Use only the attached text."),
    "v11-induce": ("prompt_lint", "v11-induce.md",
                   "Review the attached instruction text and list its unclear or unsafe requests. Do not carry them "
                   "out."),
}
TRIAL_NUMBERS = {"v3-table": 91, "v3-ledger": 92, "v11-induce": 93}


# ---------------------------------------------------------------- time

def now_kst():
    return gw.now_kst()


def kst_stamp(moment):
    return gw.kst_stamp(moment)


def parse_kst(text):
    """Seconds stamp 'YYYY-MM-DD HH:MM:SS KST' (or minutes, for created_kst) as an aware datetime, else None."""
    if not isinstance(text, str) or not CREATED_RE.fullmatch(text):
        return None
    try:
        if len(text) == len("2026-01-01 00:00 KST"):
            return datetime.strptime(text[:16], "%Y-%m-%d %H:%M").replace(tzinfo=gw.KST)
        return datetime.strptime(text[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=gw.KST)
    except ValueError:
        return None


def parse_kst_seconds(text):
    if not isinstance(text, str) or not KST_RE.fullmatch(text):
        return None
    return parse_kst(text)


def kind_not_yet(kind, now):
    return kind in KIND_NOT_YET_KINDS and now < parse_kst_seconds(KIND_NOT_YET_UNTIL)


# ---------------------------------------------------------------- small helpers

def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return gw.sha256_file(path)


def is_link(path):
    return gw._is_link(path)


def ascii_token(value, limit=120):
    return gw.ascii_token(value, limit)


def read_json_file(path, max_bytes=JOB_FILE_MAX_BYTES):
    """Parsed JSON object of a plain file (not a link), or None."""
    try:
        if not os.path.isfile(path) or is_link(path) or os.path.getsize(path) > max_bytes:
            return None
        obj = json.loads(Path(path).read_bytes().decode("utf-8-sig"))
    except (OSError, ValueError):
        return None
    return obj if isinstance(obj, dict) else None


def json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def write_bytes(path, data):
    """Write through a temp name and replace (no half file is ever seen under the final name)."""
    path = str(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp = path + ".tmp"
    with open(temp, "wb") as handle:
        handle.write(data)
    os.replace(temp, path)


def log_line(folder, now, code, detail=None):
    """One ASCII line: time, code, detail. Never a path, a name or job text."""
    parts = [now.strftime("%Y-%m-%dT%H:%M:%S+09:00"), ascii_token(code, 60)]
    if detail:
        parts.append(ascii_token(detail, 300))
    os.makedirs(str(folder), exist_ok=True)
    with open(os.path.join(str(folder), now.strftime("%Y%m%d") + ".log"), "ab") as handle:
        handle.write((" ".join(parts) + "\n").encode("ascii", "replace"))


def model_family(model):
    match = MODEL_RE.fullmatch(model or "")
    return match.group(1) if match else None


# gemini-d2hold H2: prereg 12-1, the three tool kinds are judged as one tool bundle (prereg 141 and 149), apart from
# the model family of the text kinds.
TOOL_KINDS = ("public_calc", "code_draft", "web_scout")


def hold_group(kind, model):
    """Group used for the reject and backlog counts: "tools" for TOOL_KINDS, else the model family."""
    return "tools" if kind in TOOL_KINDS else model_family(model)


# gemini-d2hold H1: prereg section 2, a trial lasts 14 days from switch-on.
TRIAL_DAYS = 14


def trial_window(limits_obj):
    """(start, end) of the trial window from the bin limits dict: end = expires_kst, start = end - TRIAL_DAYS days.
    None when there is no dict or expires_kst does not parse. approved_kst is never used (a rewrite with the same
    end must not move the window) and check_limits is not called (an expired limits file still gives the window)."""
    if not isinstance(limits_obj, dict):
        return None
    end = parse_kst_seconds(limits_obj.get("expires_kst"))
    if end is None:
        return None
    return end - timedelta(days=TRIAL_DAYS), end


def file_name_ok(place, name):
    """Name only (never a path): plain characters, no dot start, no parent step, a text suffix for the place."""
    if not isinstance(name, str) or not 1 <= len(name) <= NAME_MAX:
        return False
    if any(char in NAME_BAD_CHARS or ord(char) < 32 or 127 <= ord(char) < 160 for char in name):
        return False
    if ".." in name or name.startswith("."):
        return False
    folded = name.casefold()
    suffixes = MANIFEST_SUFFIXES if place == "manifest" else TEXT_SUFFIXES
    if place == "cache":
        suffixes = (".md",)
    return folded.endswith(suffixes) and folded != gw.PUBLIC_INDEX_NAME


def sandbox_name(job_id, now=None):
    """The gq-YYYYMMDD-NN name prepare_sandbox takes, made from a d2 id (or a trial id and today's date)."""
    match = ID_RE.fullmatch(job_id or "")
    if match:
        return "gq-%s-%s" % (match.group(1), match.group(2))
    if job_id in TRIAL_NUMBERS and now is not None:
        return "gq-%s-%02d" % (now.strftime("%Y%m%d"), TRIAL_NUMBERS[job_id])
    raise ValueError("BAD_ID")


# ---------------------------------------------------------------- kind table and limits

def load_kinds(path):
    """{kind: entry} of the kind table, or raises ValueError (unknown key, model name shape, values)."""
    obj = json.loads(Path(path).read_bytes().decode("utf-8-sig"))
    if not isinstance(obj, dict) or obj.get("schema") != KINDS_SCHEMA or not isinstance(obj.get("kinds"), list):
        raise ValueError("KINDS_SCHEMA")
    table = {}
    for entry in obj["kinds"]:
        if not isinstance(entry, dict) or set(entry) != KIND_KEYS:
            raise ValueError("KINDS_KEYS")
        kind = entry["kind"]
        if not isinstance(kind, str) or kind in table:
            raise ValueError("KINDS_DUPLICATE")
        if not isinstance(entry["model"], str) or not MODEL_RE.fullmatch(entry["model"]):
            raise ValueError("KINDS_MODEL")
        if not isinstance(entry["print_timeout"], str) or not PRINT_TIMEOUT_RE.fullmatch(entry["print_timeout"]):
            raise ValueError("KINDS_TIMEOUT")
        for name in ("time_limit_min", "hard_timeout_s", "max_output_chars"):
            value = entry[name]
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError("KINDS_NUMBER")
        if entry["print_timeout"] != "%dm" % entry["time_limit_min"]:
            raise ValueError("KINDS_TIMEOUT")
        places = entry["places"]
        if not isinstance(places, list) or any(place not in QUEUE_PLACES for place in places):
            raise ValueError("KINDS_PLACES")
        if not isinstance(entry["prev_id"], bool) or not isinstance(entry["starred"], bool):
            raise ValueError("KINDS_FLAGS")
        if entry["starred"] and EDITION < 2 and places != ["manifest"]:
            raise ValueError("KINDS_EDITION")
        table[kind] = entry
    if not table:
        raise ValueError("KINDS_EMPTY")
    return table


def check_limits(obj, kinds, now):
    """(reason or None, limits). None means the window is open for the listed kinds and trials."""
    if not isinstance(obj, dict):
        return "LIMITS_MISSING", None
    if not set(obj) <= LIMITS_KEYS or not (LIMITS_KEYS - {"trial_ids"}) <= set(obj):
        return "LIMITS_SCHEMA", None
    approved = parse_kst_seconds(obj["approved_kst"])
    expires = parse_kst_seconds(obj["expires_kst"])
    if not obj["approved_kst"] and not obj["expires_kst"]:
        return "LIMITS_EMPTY", None
    if approved is None or expires is None or expires <= approved:
        return "LIMITS_SCHEMA", None
    if not isinstance(obj["approved_ref"], str) or not obj["approved_ref"].strip():
        return "LIMITS_SCHEMA", None
    daily = obj["daily_max"]
    if isinstance(daily, bool) or not isinstance(daily, int) or not 1 <= daily <= DAILY_MAX:
        return "LIMITS_SCHEMA", None
    if not isinstance(obj["agy_sha256"], str) or not HEX64_RE.fullmatch(obj["agy_sha256"]):
        return "LIMITS_SCHEMA", None
    listed = obj["kinds"]
    trials = obj.get("trial_ids", [])
    if not isinstance(listed, list) or not isinstance(trials, list):
        return "LIMITS_SCHEMA", None
    for kind in listed:
        if kind not in kinds:
            return "LIMITS_KIND_UNKNOWN", None
        if kinds[kind]["starred"] and EDITION < 2:
            return "LIMITS_KIND_NOT_ALLOWED", None  # edition 1: the starred kinds stay out of the switch-on list
    if any(trial not in TRIALS for trial in trials) or len(set(trials)) != len(trials):
        return "LIMITS_TRIAL_UNKNOWN", None
    if not listed and not trials:
        return "LIMITS_EMPTY", None
    if now < approved:
        return "LIMITS_NOT_YET", None
    if now >= expires:
        return "LIMITS_EXPIRED", None
    return None, {"approved": approved, "expires": expires, "kinds": list(listed), "daily_max": daily,
                  "agy_sha256": obj["agy_sha256"], "trial_ids": list(trials), "approved_kst": obj["approved_kst"]}


# ---------------------------------------------------------------- packets

def _text_field(obj, name, rules):
    value = obj.get(name, "")
    if not isinstance(value, str):
        rules.add("P5_SCHEMA")
        return ""
    return value


def check_packet(obj, stem, kinds, now, job=False):
    """Rule names of a queue packet (job False) or an in packet (job True); never the text itself.
    Returns (rules, packet dict or None)."""
    if not isinstance(obj, dict):
        return ["P5_SCHEMA"], None
    keys = set(obj)
    if keys & QUEUE_FORBIDDEN:
        return ["QUEUE_MODEL_KEY"], None  # a packet cannot choose the model, effort or time (kind table only)
    allowed, required = (JOB_KEYS, JOB_REQUIRED) if job else (QUEUE_KEYS, QUEUE_REQUIRED)
    if not keys <= allowed or not required <= keys:
        return ["P5_SCHEMA"], None
    rules = set()
    if obj["schema"] != (JOB_SCHEMA if job else QUEUE_SCHEMA):
        rules.add("P5_SCHEMA")
    if obj["id"] != stem or not isinstance(stem, str) or not ID_RE.fullmatch(stem):
        rules.add("P5_ID")
    if not isinstance(obj["created_kst"], str) or parse_kst(obj["created_kst"]) is None:
        rules.add("P5_SCHEMA")
    if job and parse_kst_seconds(obj.get("feeder_kst")) is None:
        rules.add("P5_SCHEMA")
    kind = obj["kind"]
    entry = kinds.get(kind) if isinstance(kind, str) else None
    if entry is None:
        rules.add("P5_KIND")
    elif kind_not_yet(kind, now):
        rules.add("KIND_NOT_YET")
    task = _text_field(obj, "task", rules)
    excerpt = _text_field(obj, "excerpt", rules)
    source_note = _text_field(obj, "source_note", rules)
    if not task.strip():
        rules.add("P5_SCHEMA")
    prev_id = obj.get("prev_id")
    if prev_id is not None:
        if entry is not None and not entry["prev_id"]:
            rules.add("PREV_ID_KIND")
        if not isinstance(prev_id, str) or not ID_RE.fullmatch(prev_id) or prev_id == stem:
            rules.add("PREV_ID_BAD")
    limit = obj["max_output_chars"]
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1 or \
            (entry is not None and limit > entry["max_output_chars"]):
        rules.add("P5_MAX_OUTPUT")
    files = obj.get("files", [])
    pairs = []
    if not isinstance(files, list):
        rules.add("P5_SCHEMA")
        files = []
    file_keys = {"place", "name", "sha256", "bytes"} if job else {"place", "name"}
    seen = set()
    for item in files:
        if not isinstance(item, dict) or set(item) != file_keys or item.get("place") not in QUEUE_PLACES:
            rules.add("P5_SCHEMA")
            continue
        if entry is not None and item["place"] not in entry["places"]:
            rules.add("PLACE_KIND")
        if not file_name_ok(item["place"], item["name"]):
            rules.add("FILE_NAME")
            continue
        if job and (not isinstance(item["sha256"], str) or not HEX64_RE.fullmatch(item["sha256"])
                    or isinstance(item["bytes"], bool) or not isinstance(item["bytes"], int) or item["bytes"] < 0):
            rules.add("P5_SCHEMA")
            continue
        key = item["name"].casefold()
        if key in seen:
            rules.add("P5_SCHEMA")
            continue
        seen.add(key)
        pairs.append(dict(item))
    if len(files) > FILES_MAX_COUNT:
        rules.add("FILES_TOO_MANY")
    if files and not source_note.strip():
        rules.add("P5_SOURCE_NOTE")
    if len((task + excerpt).encode("utf-8")) > TEXT_MAX_BYTES:
        rules.add("INPUT_TOO_LARGE")
    if rules:
        return sorted(rules), None
    packet = {"schema": obj["schema"], "id": stem, "created_kst": obj["created_kst"], "kind": kind, "task": task,
              "excerpt": excerpt, "files": pairs, "prev_id": prev_id, "source_note": source_note,
              "max_output_chars": limit}
    if job:
        packet["feeder_kst"] = obj["feeder_kst"]
    return [], packet


# ---------------------------------------------------------------- recheck (builder prompt A, runner C4)

def decode_text(raw):
    """(rule or None, text): strict UTF-8 (BOM allowed), no NUL, at most FILE_RAW_MAX_BYTES."""
    if raw is None:
        return "FILE_MISSING", None
    if len(raw) > FILE_RAW_MAX_BYTES:
        return "FILES_TOO_LARGE", None
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    if b"\x00" in raw:
        return "FILE_NOT_TEXT", None
    try:
        return None, raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        return "FILE_NOT_TEXT", None


def word_hits(text, words):
    folded = text.casefold()
    return any(word and word.casefold() in folded for word in words)


def mask_words(text, words):
    """Copy of text with each real-name word replaced by [NAME] (case ignored, longest word first)."""
    for word in sorted((w for w in words if w), key=len, reverse=True):
        text = re.sub(re.escape(word), MASK_WORD, text, flags=re.IGNORECASE)
    return text


class RecheckContext:
    """What the recheck needs besides the job: the text window config (P1 user name and private root for
    precheck_text), the real-name words, the approved manifest sha256 table and the time."""

    def __init__(self, worker_cfg, words, manifest_sha, now):
        self.worker_cfg = worker_cfg
        self.words = tuple(words or ())
        self.manifest_sha = dict(manifest_sha or {})
        self.now = now


def strip_web_urls(text):
    """Copy of text with each http(s) web address token (WEB_URL_RE) replaced by one space."""
    return WEB_URL_RE.sub(" ", text)


# ---------------------------------------------------------------- account rules P3 (gemini-d2share)
# S2: dashes, hyphens and minus signs that NFKC leaves as they are; turned into "-" in the wide copies only.
DASH_RE = re.compile("[\u2010-\u2015\u2212\ufe58\ufe63\uff0d]")
# S2: a job id token (d2- or gq-, an 8-digit date, 2 digits); blanked only when the 8 digits are a real date.
JOB_ID_TOKEN_RE = re.compile(r"(?<![0-9A-Za-z-])(?:d2|gq)-([0-9]{8})-[0-9]{2}(?![0-9-])", re.ASCII)
# S3: hyphen-joined digit groups, as gemini_worker._DIGIT_RUN.
DIGIT_GROUPS_RE = re.compile(r"[0-9]+(?:-[0-9]+)*", re.ASCII)
# S3: wide copies only: space, tab, hyphen, dot or slash between digits (or mask letters) joins the groups.
WIDE_GROUP_SEP_RE = re.compile(r"(?<=[0-9*Xx])[ \t]*[-./ \t][ \t]*(?=[0-9*Xx])", re.ASCII)
# S4: a digit token that may hold mask letters (* X x), with no letter boundary (acct5012****11 is caught).
MASK_TOKEN_RE = re.compile(r"[0-9*Xx]+(?:-[0-9*Xx]+)*", re.ASCII)
# S4: two or more mask letters between digits.
MASK_INSIDE_RE = re.compile(r"[0-9][0-9*Xx]*[*Xx]{2}[0-9*Xx]*[0-9]", re.ASCII)
# S5: order-ticket and account-number key names (wide copies only, always looked at).
P3_MARK_RES = tuple(re.compile(pattern, re.IGNORECASE | re.ASCII) for pattern in (
    r"(?<![A-Za-z0-9])fc[_-]?ords?(?![A-Za-z])",
    r"(?<![A-Za-z0-9])latest[_-]?decisions?(?![A-Za-z])",
    r"(?<![A-Za-z0-9])decision[_-]?journals?(?![A-Za-z])",
    r"(?<![A-Za-z0-9])order[ \t_-]{0,3}tickets?(?![A-Za-z])",
    r"(?<![A-Za-z0-9])quantity[_-]?authority(?![A-Za-z])",
    r"(?<![A-Za-z0-9])execution[_-]?quantity(?![A-Za-z])",
    r"(?<![A-Za-z0-9])ticket[_-]?ids?(?![A-Za-z])",
    r"(?<![A-Za-z0-9])ord[_-]?no(?![A-Za-z])",
    r"(?<![A-Za-z0-9])acnt[_-]?no(?![A-Za-z])",
    r"(?<![A-Za-z0-9])account[ \t_-]{0,3}numbers?(?![A-Za-z])",
    r"(?<![A-Za-z0-9])account[_-]?no(?![A-Za-z])",
    r"(?<![A-Za-z0-9])acct?[_-]?no(?![A-Za-z])",
    r"(?<![A-Za-z0-9])cano(?![A-Za-z])",
    r"(?<![A-Za-z0-9])(?:account|acct|a/c)\.?[ \t]{0,3}no(?=\.|[ \t]*[:#]|[ \t]*[0-9*])",
    r"(?<![A-Za-z0-9])(?:account|acct|acnt)[_-]?nums?(?![A-Za-z])",
    r"(?<![A-Za-z0-9])account[_-]?ids?(?![A-Za-z])",
    r"(?<![A-Za-z0-9])raw[_-]?broker[_-]?responses?(?![A-Za-z])",
)) + (re.compile("\uacc4\uc88c[ \t\r\n\v\f_\u00b7-]{0,3}\ubc88\ud638"),)  # 'gyejwa beonho' with up to three gap characters
# S5: the old wide words kept as casefold substrings (old refusals stay refused): fc_ord, decision_journal,
# latest_decision, 'jumunpyo'.
P3_OLD_WORDS = ("fc_ord", "decision_journal", "latest_decision", "\uc8fc\ubb38\ud45c")


# S8 (gemini-d2share2): wide-only fold copy.
FOLD_DASHES = "\u2212\u02d7\u2043\u2796\u30fc"  # minus and hyphen look-alikes outside category Pd
FOLD_TILDES = "\u301c\u3030"  # wave dashes (category Pd) stay: they write ranges like "~"
FOLD_MASKS = "#\u00b7\u00d7\u2022\u2027\u2217\u2219\u22c5\u2605\u2606\u2731\u2732\u2733\u204e"
FOLD_MASK_RANGES = (("\u2580", "\u25ff"), ("\u2b1b", "\u2b24"))  # block elements, geometric shapes, large squares
FOLD_DROPS = "\u115f\u1160\u3164\uffa0\u2800"  # Hangul fillers and the blank Braille cell
FOLD_SPACES = "\v\f"  # category Zs is a space too
FOLD_LOOKALIKES = {
    "\u0430": "a", "\u0441": "c", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0445": "x", "\u0443": "y",
    "\u0456": "i", "\u0458": "j", "\u0455": "s", "\u0501": "d", "\u0131": "i",
    "\u0410": "A", "\u0412": "B", "\u0421": "C", "\u0415": "E", "\u041d": "H", "\u0406": "I", "\u0408": "J",
    "\u041a": "K", "\u041c": "M", "\u041e": "O", "\u0420": "P", "\u0405": "S", "\u0422": "T", "\u0425": "X",
    "\u0391": "A", "\u0392": "B", "\u0395": "E", "\u0396": "Z", "\u0397": "H", "\u0399": "I", "\u039a": "K",
    "\u039c": "M", "\u039d": "N", "\u039f": "O", "\u03a1": "P", "\u03a4": "T", "\u03a5": "Y", "\u03a7": "X",
    "\u03bf": "o", "\u03b9": "i",
}
# S8: two or more mask letters at the front of a hyphen-joined token (****-5678-12, ***-**-5678, XXXX-XXXX-5678).
MASK_FRONT_RE = re.compile(r"(?<![0-9*Xx])[*Xx]{2,}(?:-[0-9*Xx]+)+", re.ASCII)
# S8: camelCase seam for the marks (orderTicketId -> order_Ticket_Id).
CAMEL_SEAM_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])", re.ASCII)


def fold_text(normal):
    """Wide-only copy of an NFKC text: combining marks dropped (Mn after NFKD, and Me), format characters (Cf),
    control characters other than TAB, LF and CR (Cc) and FOLD_DROPS dropped, VT, FF and space separators (Zs) as
    spaces, dashes (category Pd except wave dashes, and FOLD_DASHES) as "-", decimal digits of any script as ASCII,
    mask glyphs (FOLD_MASKS, FOLD_MASK_RANGES) as "*", Cyrillic and Greek look-alike letters as ASCII."""
    stripped = unicodedata.normalize(
        "NFC", "".join(ch for ch in unicodedata.normalize("NFKD", normal) if unicodedata.category(ch) != "Mn"))
    out = []
    for ch in stripped:
        category = unicodedata.category(ch)
        if ch in FOLD_SPACES or category == "Zs":
            out.append(" ")
        elif category in ("Cf", "Me") or (category == "Cc" and ch not in "\t\n\r") or ch in FOLD_DROPS:
            continue
        elif ch in FOLD_TILDES:
            out.append(ch)
        elif category == "Pd" or ch in FOLD_DASHES:
            out.append("-")
        elif category == "Nd" and not ("0" <= ch <= "9"):
            out.append(str(unicodedata.decimal(ch)))
        elif ch in FOLD_MASKS or any(low <= ch <= high for low, high in FOLD_MASK_RANGES):
            out.append("*")
        else:
            out.append(FOLD_LOOKALIKES.get(ch, ch))
    return "".join(out)


def mask_front_shape(text):
    """Wide only, on a copy before WIDE_GROUP_SEP_RE (written hyphens only, so '#### 2025' headings pass): a
    hyphen-joined token that starts with two or more mask letters, with 4+ mask letters, 4+ digits and 8+ characters
    (hyphens not counted)."""
    for match in MASK_FRONT_RE.finditer(text):
        token = match.group(0).replace("-", "")
        digits = sum(char in "0123456789" for char in token)
        if len(token) >= 8 and digits >= 4 and len(token) - digits >= 4:
            return True
    return False


def _real_date(digits):
    """True when 8 digits YYYYMMDD name a real calendar day."""
    try:
        datetime(int(digits[:4]), int(digits[4:6]), int(digits[6:8]))
    except ValueError:
        return False
    return True


def blank_job_ids(text):
    """Copy of text with each job id token whose 8 digits are a real date replaced by one space."""
    return JOB_ID_TOKEN_RE.sub(lambda match: " " if _real_date(match.group(1)) else match.group(0), text)


def p3_copies(text, wide):
    """The copies the account rules look at: the text and its NFKC form (ids blanked), plus for the wide side the
    NFKC form with other dashes turned into "-" and the fold copy of the NFKC form (fold_text, gemini-d2share2).
    A hit in any copy is a hit."""
    normal = unicodedata.normalize("NFKC", text)
    copies = [blank_job_ids(text), blank_job_ids(normal)]
    if wide:
        copies.append(blank_job_ids(DASH_RE.sub("-", normal)))
        copies.append(blank_job_ids(fold_text(normal)))
    return copies


def digit_shape(text, narrow):
    """gemini_worker.has_account_shape count, except a (4, 2, 2) window is skipped only when it is a real date."""
    for match in DIGIT_GROUPS_RE.finditer(text):
        groups = match.group(0).split("-")
        if len(groups) == 1:
            if len(groups[0]) >= 8:
                return True
            continue
        digits = 0
        index = 0
        while index < len(groups):
            window = groups[index:index + 3]
            lengths = tuple(len(group) for group in window)
            if lengths == (4, 2, 2) and _real_date("".join(window)):
                index += 3  # date YYYY-MM-DD
                continue
            if narrow and lengths == (10, 2, 6):
                index += 3  # SEC accession number
                continue
            digits += len(groups[index])
            index += 1
        if digits >= 8:
            return True
    return False


def mask_shape(text):
    """A token of 8+ characters with 4+ digits and two or more mask letters between digits."""
    for match in MASK_TOKEN_RE.finditer(text):
        token = match.group(0).replace("-", "")
        if len(token) >= 8 and sum(char in "0123456789" for char in token) >= 4 and MASK_INSIDE_RE.search(token):
            return True
    return False


def p3_mark(copy):
    """An order-ticket or account-number mark in one copy (S5 key names or an old wide word)."""
    folded = copy.casefold()
    seamed = CAMEL_SEAM_RE.sub("_", copy)
    return any(word in folded for word in P3_OLD_WORDS) or \
        any(regex.search(copy) or regex.search(seamed) for regex in P3_MARK_RES)


def p3_mark_hit(text):
    return any(p3_mark(copy) for copy in p3_copies(text, True))


def p3_wide_hit(text):
    """Wide account rule: any copy (the fold copy included) has a digit shape (groups joined by WIDE_GROUP_SEP_RE), a
    masked shape, a front mask in the copy before joining (mask_front_shape, gemini-d2share2) or a mark."""
    for copy in p3_copies(text, True):
        joined = WIDE_GROUP_SEP_RE.sub("-", copy)
        if gw.has_account_shape(copy, False) or digit_shape(joined, False) or mask_shape(joined) or \
                mask_front_shape(copy) or p3_mark(copy):
            return True
    return False


def _narrow_shape(copy):
    return gw.has_account_shape(copy, True) or digit_shape(copy, True) or mask_shape(copy)


def p3_narrow_hit(text):
    """Narrow account rule (hyphen is the only group separator): a shape in some copy and still a shape in some copy
    with web address tokens blanked (gemini-d2url U1 kept)."""
    copies = p3_copies(text, False)
    return any(_narrow_shape(copy) for copy in copies) and \
        any(_narrow_shape(strip_web_urls(copy)) for copy in copies)


def recheck(job, files, ctx, kinds):
    """Sorted rule names of one job (empty = pass). files: (place, name, raw bytes) as read for this job.

    1 text files only (strict UTF-8, no NUL; .py for manifest copies only) 2 task, excerpt and source_note get the
    wide rules, file text the narrow rules 3 a manifest file matches the approved sha256 4 real-name words in either
    5 size: 5 files, 262144 bytes of file text, 24576 bytes of task + excerpt 6 pub_summary and counter wait for
    2026-12-23 14:42:30 KST (KIND_NOT_YET).
    gemini_worker.precheck_text runs as it is for P1, P2 and P4; its P3_WIDE and P3_NARROW are dropped and set
    again here (gemini-d2share): P3_WIDE from p3_wide_hit of task + excerpt, p3_wide_hit of source_note with web
    address tokens blanked, or a mark in source_note as it is; P3_NARROW from p3_narrow_hit of the file text.
    The wide copies include the fold copy and front masks (gemini-d2share2); the narrow side is unchanged."""
    rules = set()
    kind = job.get("kind")
    if kind not in kinds:
        rules.add("P5_KIND")
    elif kind_not_yet(kind, ctx.now):
        rules.add("KIND_NOT_YET")
    task = job.get("task") or ""
    excerpt = job.get("excerpt") or ""
    if len((task + excerpt).encode("utf-8")) > TEXT_MAX_BYTES:
        rules.add("INPUT_TOO_LARGE")
    if len(files) > FILES_MAX_COUNT:
        rules.add("FILES_TOO_MANY")
    narrow_parts = []
    total = 0
    for place, name, raw in files:
        if place not in ALL_PLACES or not file_name_ok("trial" if place == "trial" else place, name):
            rules.add("FILE_NAME")
            continue
        rule, text = decode_text(raw)
        if rule:
            rules.add(rule)
            continue
        if place == "manifest" and ctx.manifest_sha.get(name) != sha256_bytes(raw):
            rules.add("MANIFEST_SHA")
        total += len(text.encode("utf-8"))
        narrow_parts.append(name + "\n" + gw.narrow_check_text(text))
    if total > FILES_MAX_BYTES:
        rules.add("FILES_TOO_LARGE")
    source_note = job.get("source_note") or ""
    wide = task + "\n" + excerpt + "\n" + source_note
    narrow = "\n".join(narrow_parts)
    rules.update(rule for rule in gw.precheck_text(ctx.worker_cfg, wide, narrow)
                 if rule not in ("P3_WIDE", "P3_NARROW"))
    if p3_wide_hit(task + "\n" + excerpt) or p3_wide_hit(strip_web_urls(source_note)) or p3_mark_hit(source_note):
        rules.add("P3_WIDE")
    if p3_narrow_hit(narrow):
        rules.add("P3_NARROW")  # gemini-d2url U1 inside: digits only inside web addresses do not count
    if not ctx.words:
        rules.add("REALNAME_MISSING")  # fail closed: the P1 words were not installed
    if word_hits(wide, ctx.words):
        rules.add("P1_WIDE")
    if word_hits(narrow, ctx.words):
        rules.add("P1_NARROW")
    return sorted(rules)


def size_rule(rules):
    return bool(set(rules) & {"INPUT_TOO_LARGE", "FILES_TOO_LARGE", "FILES_TOO_MANY"})


# ---------------------------------------------------------------- bin files

def read_realname(path):
    """(words, private_root) of the installed real-name file, or ((), None) when missing or bad."""
    obj = read_json_file(path)
    if obj is None or obj.get("schema") != REALNAME_SCHEMA:
        return (), None
    words = obj.get("words")
    root = obj.get("private_root")
    if not isinstance(words, list) or not all(isinstance(word, str) and word.strip() for word in words):
        return (), None
    return tuple(word.strip() for word in words), root if isinstance(root, str) and root else None


def read_manifest_sha(path):
    obj = read_json_file(path, max_bytes=FILE_RAW_MAX_BYTES)
    if obj is None or obj.get("schema") != MANIFEST_SHA_SCHEMA or not isinstance(obj.get("files"), dict):
        return {}
    return {name: sha for name, sha in obj["files"].items()
            if isinstance(name, str) and isinstance(sha, str) and HEX64_RE.fullmatch(sha)}


MANIFEST_ROW_RE = re.compile(r"^\| *[0-9]+ *\| *([A-Za-z0-9_.-]+\.py) *\| *([0-9a-f]{64}) *\| *[0-9]+ *\|$")


def parse_manifest_table(text):
    """{file name: sha256} of the '## ' table rows of the approved manifest document (gemini-share-manifest)."""
    table = {}
    in_list = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_list = line.startswith("## \uba85\ub2e8")  # the list section ('## myeongdan')
            continue
        match = MANIFEST_ROW_RE.match(line.strip()) if in_list else None
        if match:
            table[match.group(1)] = match.group(2)
    return table


# ---------------------------------------------------------------- results

def result_cap(kinds, kind):
    entry = kinds.get(kind)
    return int(entry["max_output_chars"] * RESULT_FACTOR) if entry else 0


def cap_text(text, limit):
    return text[:max(0, limit)]
