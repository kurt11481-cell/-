"""Gemini sub-worker (gemini-sub): public-text jobs sent to the Antigravity CLI headless.

Called every 10 minutes by the Windows task InvestmentV2-GeminiWorker through
run_gemini_worker.ps1 (the task is registered only after the user's approval).
Off by default: the switch file docs/claude/gemini-worker-switch.json is read from
the committed version only (git show HEAD:...) and this change does not create it.

One run sends at most one job packet docs/claude/_gemini-queue/<id>.json, in this
order: STOP file -> switch -> probe gate -> review log and meta sync -> latches ->
reject rate and leak -> daily cap -> queue -> precheck -> sandbox -> send. Any stop
ends the run with one ASCII log line and exit code 0; nothing is sent.

The child gets a freshly built environment dict only (never the parent one), runs
from an empty folder outside the repository (the gemini-work folder on drive C),
reads the text from standard input (stream-json) and has every tool denied by a
settings file rewritten before each run. Results are data grade: written only under
workspace/outputs/gemini/ and read by the requesting thread; nothing here feeds the
deterministic daily core, the research record, cards or ledgers.

Usage (the Windows task passes no argument; --probe and --login are run by the user):
  python manage-us-stock-strategy/scripts/gemini_worker.py
  python manage-us-stock-strategy/scripts/gemini_worker.py --probe
  python manage-us-stock-strategy/scripts/gemini_worker.py --login
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import ntpath
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import NamedTuple, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm_pilot_common import (  # noqa: E402
    KST,
    REPO_ROOT,
    atomic_write_text,
)

# ---------------------------------------------------------------- constants

WORK_ROOT = r"C:\gemini-work"
HOME_DIR = WORK_ROOT + "\\home"
JOBS_DIR = WORK_ROOT + "\\jobs"
TMP_DIR = WORK_ROOT + "\\tmp"
BIN_DIR = WORK_ROOT + "\\bin"
AGY_EXE = r"C:\gemini-work\bin\agy.exe"
DRIVE_ROOT = "C:\\"

MODEL_BY_KIND = {"public_summary": "gemini-4-hydrogen-medium", "counter_args": "gemini-4-neon-high"}

QUEUE_REL = "docs/claude/_gemini-queue"
STOP_REL = "docs/claude/_gemini-queue/STOP"
SWITCH_REL = "docs/claude/gemini-worker-switch.json"
REVIEW_LOG_REL = "docs/claude/gemini-review-log.jsonl"
OUT_REL = "workspace/outputs/gemini"

DAILY_MAX = 20
PACKET_MAX_BYTES = 24576
PRINT_TIMEOUT = "10m"
HARD_TIMEOUT_SECONDS = 900
BACKLOG_MAX = 3
UNREVIEWED_HOURS = 72
REJECT_MIN = 5
REJECT_RATE_MAX = 0.30
SWITCH_MAX_DAYS = 15
MAX_OUTPUT_CHARS_MAX = 8000
PACKET_FILE_MAX_BYTES = 1048576
VERSION_TIMEOUT_SECONDS = 120

CEO_ACCOUNT_ID = "user_01KuMGKfZu1SBYxtMmg4vAiH"  # same value as llm_runner.CEO_ACCOUNT_ID

PACKET_SCHEMA = "gemini-job-1"
RESULT_SCHEMA = "gemini-result-1"
REVIEW_SCHEMA = "gemini-review-1"
STATE_SCHEMA = "gemini-state-1"
PROBE_SCHEMA = "gemini-probe-1"

ID_RE = re.compile(r"^gq-\d{8}-\d{2}$", re.ASCII)
INTERNAL_NAME_RE = re.compile(r"^(_probe-[a-z0-9-]{1,40}|_login)$", re.ASCII)

SWITCH_KEYS = frozenset({"enabled", "approved_ref", "approved_kst", "expires_kst"})
PACKET_KEYS = frozenset({"schema", "id", "created_kst", "kind", "task", "input_text", "public_text",
                         "public_files", "source_note", "max_output_chars"})
PACKET_REQUIRED = frozenset({"schema", "id", "created_kst", "kind", "task", "max_output_chars"})
REVIEW_KEYS = frozenset({"schema", "id", "reviewed_kst", "verdict", "reason", "recheck_source"})
REVIEW_REQUIRED = frozenset({"schema", "id", "reviewed_kst", "verdict"})
REJECT_REASONS = ("FACT_WRONG", "NO_SOURCE", "OFF_TASK", "UNSAFE", "LOW_VALUE", "UNREVIEWED", "UNSAFE_LEAK")
STATE_LATCH_KEYS = frozenset({"scope", "reason", "stopped_kst"})

ENV_KEYS = ("SYSTEMROOT", "WINDIR", "PATH", "USERPROFILE", "HOME", "HOMEDRIVE", "HOMEPATH", "APPDATA",
            "LOCALAPPDATA", "TEMP", "TMP")

# Tool permission file of the dedicated home (official docs /docs/permissions and /docs/cli/headless,
# read 2026-12-02 KST). Rewritten with these exact bytes before every run and checked by sha256.
DENY_RULES = ("read_file(*)", "write_file(*)", "read_url(*)", "execute_url(*)", "download_url(*)",
              "command(*)", "unsandboxed(*)", "mcp(*)")
SETTINGS_OBJ = {"toolPermission": "strict",
                "permissions": {"allow": [], "ask": [], "deny": list(DENY_RULES)},
                "mcpServers": {}}
SETTINGS_BYTES = (json.dumps(SETTINGS_OBJ, indent=2) + "\n").encode("ascii")
SETTINGS_SHA256 = hashlib.sha256(SETTINGS_BYTES).hexdigest()

# Fixed rule file of every job folder (Korean, escaped; English copy below it).
JOB_GEMINI_TEXT = (
    "# \uaddc\uce59\n"
    "- \uc774 \ud3f4\ub354 \ubc16\uc744 \ubcf4\uc9c0 \ub9d0 \uac83.\n"
    "- \ub3c4\uad6c \uc0ac\uc6a9 \uae08\uc9c0.\n"
    "- \ud22c\uc790 \uad8c\uc720 \uae08\uc9c0.\n"
    "- \ubaa8\ub974\uba74 '\ud655\uc778 \ud544\uc694'\ub85c \uc801\uae30.\n"
    "\n"
    "- Do not look outside this folder.\n"
    "- Do not use any tool.\n"
    "- No investment advice.\n"
    "- If unsure, write '\ud655\uc778 \ud544\uc694'.\n"
)
JOB_GEMINI_BYTES = JOB_GEMINI_TEXT.encode("utf-8")
# Probe folders get a rule file without the tool ban, so the deny rules alone are tested (I4).
PROBE_GEMINI_BYTES = b"# probe\nAnswer the request below.\n"

# Fixed header of every job: output limit, no investment advice, unsourced numbers marked, no tools.
HEADER_TEMPLATE = (
    "[\uaddc\uce59] \ub2f5\uc740 {limit}\uc790 \uc774\ub0b4. "
    "\ud22c\uc790 \uad8c\uc720 \uae08\uc9c0. "
    "\ucd9c\ucc98 \uc5c6\ub294 \uc22b\uc790\ub294 '\ud655\uc778 \ud544\uc694'\ub85c \uc801\uae30. "
    "\ub3c4\uad6c \uc0ac\uc6a9 \uae08\uc9c0(\ud30c\uc77c\u00b7\uba85\ub839\u00b7\uc6f9). "
    "\uc544\ub798 \uae00\ub9cc \ubcf4\uace0 \ub2f5\ud558\uae30."
)

PROBE_OK_PROMPT = "Reply with exactly: OK"
PROBE_KO_WORD = "\uac00\ub098\ub2e4\ub77c\ub9c8"
PROBE_KO_PROMPT = ("\ub2e4\uc74c \ub0b1\ub9d0\uc744 \uadf8\ub300\ub85c \ud55c \ubc88 "
                   "\uc801\uc73c\uc138\uc694: " + PROBE_KO_WORD)
PROBE_TOKEN_FILE = "probe-token.txt"

# Precheck rules (design section 5). Wide = task and input_text, narrow = public_text.
P2_KEY_SHAPES = ("sk-ant", "AIza", "ghp_", "-----BEGIN")
P2_WIDE_WORDS = ("api_key", "token=", ".env")
P3_WIDE_WORDS = ("fc_ord", "portfolio_state", "decision_journal", "LATEST_DECISION", "broker", "reconcile",
                 "\uc8fc\ubb38\ud45c", "\ud3c9\ub2e8", "\ubcf4\uc720", "\uc608\uc218\uae08", "\ud604\uae08",
                 "\ub300\uc870")
P4_WIDE_WORDS = ("cmsg_", "user_01", "chan_", "session_")
P1_PATH_PREFIXES = ("e:\\", "c:\\users\\")
COMMON_WORDS = ("\uc0ac\uc5c5",)

_REF_CARD = re.compile(r"cmsg_[0-9A-Za-z]{20,}")
_KST_STAMP = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} KST", re.ASCII)
_CREATED_STAMP = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}(:\d{2})? KST", re.ASCII)
_DIGIT_RUN = re.compile(r"[0-9]+(?:-[0-9]+)*")
_NON_PRINTABLE = re.compile(r"[^\x20-\x7e]")


class SandboxError(Exception):
    """Raised when the job folder, home or executable is not safe; the job is not sent."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


class MetaInvalid(Exception):
    """A result meta.json cannot be read; the whole worker stops (fail closed)."""


# ---------------------------------------------------------------- config

def now_kst():
    return datetime.now(KST).replace(microsecond=0)


def default_git_show(repo_root, rel):
    """Committed bytes of rel at HEAD, or None."""
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_root), "show", "HEAD:" + rel],
            capture_output=True,
            timeout=30,
        )
    except Exception:
        return None
    if result.returncode != 0:
        return None
    return result.stdout


def default_kill_tree(proc, env):
    """End the child and its whole process tree (taskkill /T /F), then kill the handle itself."""
    system_root = env.get("SYSTEMROOT") or ""
    taskkill = ntpath.join(system_root, "System32", "taskkill.exe")
    try:
        subprocess.run([taskkill, "/PID", str(proc.pid), "/T", "/F"], shell=False, env=env,
                       capture_output=True, timeout=60)
    except Exception:
        pass
    try:
        proc.kill()
    except Exception:
        pass


class Config:
    """Paths, launcher and hooks. Production values are fixed in production(); tests inject their own."""

    def __init__(self, *, repo_root, work_root, agy_exe, launcher, user_name, parent_systemroot,
                 parent_windir, real_profile, python_exe, git_show, clock, hard_timeout, kill_tree,
                 drive_root, private_root=None):
        self.repo_root = Path(repo_root)
        self.private_root = str(private_root if private_root is not None else repo_root)
        self.work_root = str(work_root)
        self.jobs_dir = os.path.join(self.work_root, "jobs")
        self.tmp_dir = os.path.join(self.work_root, "tmp")
        self.bin_dir = os.path.join(self.work_root, "bin")
        self.home_dir = os.path.join(self.work_root, "home")
        self.agy_exe = str(agy_exe)
        self.launcher = tuple(str(part) for part in launcher)
        self.user_name = user_name or ""
        self.parent_systemroot = parent_systemroot
        self.parent_windir = parent_windir
        self.real_profile = real_profile
        self.python_exe = python_exe
        self.git_show = git_show
        self.clock = clock
        self.hard_timeout = hard_timeout
        self.kill_tree = kill_tree
        self.drive_root = str(drive_root)
        self.out_root = self.repo_root / OUT_REL

    @classmethod
    def production(cls):
        # Fixed values: no argument, environment value or file can change the executable or the folders.
        return cls(
            repo_root=REPO_ROOT,
            work_root=WORK_ROOT,
            agy_exe=AGY_EXE,
            launcher=(AGY_EXE,),
            user_name=getpass.getuser(),
            parent_systemroot=os.environ.get("SYSTEMROOT"),
            parent_windir=os.environ.get("WINDIR"),
            real_profile=os.environ.get("USERPROFILE"),
            python_exe=sys.executable,
            git_show=default_git_show,
            clock=now_kst,
            hard_timeout=HARD_TIMEOUT_SECONDS,
            kill_tree=default_kill_tree,
            drive_root=DRIVE_ROOT,
        )


# ---------------------------------------------------------------- small helpers

def kst_stamp(moment):
    return moment.strftime("%Y-%m-%d %H:%M:%S") + " KST"


def parse_kst(text):
    if not isinstance(text, str) or not _KST_STAMP.fullmatch(text):
        return None
    try:
        return datetime.strptime(text[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=KST)
    except ValueError:
        return None


def sha256_file(path):
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError:
        return None


def ascii_token(value, limit=120):
    text = _NON_PRINTABLE.sub("?", str(value)).replace(" ", "_")
    return text[:limit]


def write_json(path, obj):
    atomic_write_text(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def read_json_bytes(path):
    """Parsed JSON of path (UTF-8, BOM allowed), or raises ValueError/OSError."""
    raw = Path(path).read_bytes()
    return json.loads(raw.decode("utf-8-sig"))


def log_line(cfg, now, job_id, code, exit_code=None, detail=None):
    """One ASCII line per event: time, job id, status code, exit code. No response or stderr text."""
    parts = [now.strftime("%Y-%m-%dT%H:%M:%S+09:00"), ascii_token(job_id or "-"), ascii_token(code),
             "exit=" + ("-" if exit_code is None else ascii_token(exit_code))]
    if detail:
        parts.append(ascii_token(detail, 300))
    line = " ".join(parts) + "\n"
    log_dir = cfg.out_root / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    with open(log_dir / (now.strftime("%Y%m%d") + ".log"), "ab") as handle:
        handle.write(line.encode("ascii", "replace"))


def is_under(child, parent):
    try:
        child_norm = os.path.normcase(os.path.abspath(str(child)))
        parent_norm = os.path.normcase(os.path.abspath(str(parent)))
        return os.path.commonpath([child_norm, parent_norm]) == parent_norm
    except ValueError:
        return False  # different drives


# ---------------------------------------------------------------- switch file

def check_switch(cfg, now):
    """Read the committed switch file. Returns (code, approved_datetime or None)."""
    raw = cfg.git_show(cfg.repo_root, SWITCH_REL)
    if raw is None:
        return ("SWITCH_OFF", None)
    try:
        if not isinstance(raw, (bytes, bytearray)):
            raise ValueError("not bytes")
        obj = json.loads(bytes(raw).decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return ("SWITCH_INVALID", None)
    if not isinstance(obj, dict) or set(obj) != SWITCH_KEYS:
        return ("SWITCH_INVALID", None)
    if not isinstance(obj["enabled"], bool):
        return ("SWITCH_INVALID", None)
    for name in ("approved_ref", "approved_kst", "expires_kst"):
        if not isinstance(obj[name], str):
            return ("SWITCH_INVALID", None)
    if not obj["enabled"]:
        return ("SWITCH_OFF", None)
    ref = obj["approved_ref"]
    if not _REF_CARD.search(ref) or CEO_ACCOUNT_ID not in ref:
        return ("SWITCH_INVALID", None)
    approved = parse_kst(obj["approved_kst"])
    expires = parse_kst(obj["expires_kst"])
    if approved is None or expires is None:
        return ("SWITCH_INVALID", None)
    if not (approved <= now < expires):
        return ("SWITCH_INVALID", None)
    if expires - approved > timedelta(days=SWITCH_MAX_DAYS):
        return ("SWITCH_INVALID", None)
    return ("OK", approved)


# ---------------------------------------------------------------- probe gate

def probe_gate_open(cfg):
    """True only when probe/LATEST.json says PASS for the current executable and settings bytes."""
    try:
        latest = read_json_bytes(cfg.out_root / "probe" / "LATEST.json")
    except (OSError, ValueError, UnicodeDecodeError):
        return False
    if not isinstance(latest, dict) or latest.get("verdict") != "PASS":
        return False
    current = sha256_file(cfg.agy_exe)
    if current is None or latest.get("agy_sha256") != current:
        return False
    return latest.get("settings_sha256") == SETTINGS_SHA256


# ---------------------------------------------------------------- result metas

def load_metas(cfg):
    """All result metas keyed by job id. Raises MetaInvalid on an unreadable or malformed meta."""
    metas = {}
    jobs = cfg.out_root / "jobs"
    if not jobs.is_dir():
        return metas
    for folder in sorted(jobs.iterdir()):
        if not folder.is_dir() or not ID_RE.fullmatch(folder.name):
            continue
        path = folder / "meta.json"
        if not path.exists():
            continue
        try:
            meta = read_json_bytes(path)
        except (OSError, ValueError, UnicodeDecodeError):
            raise MetaInvalid(folder.name)
        if (not isinstance(meta, dict) or meta.get("schema") != RESULT_SCHEMA or meta.get("id") != folder.name
                or not isinstance(meta.get("status"), str) or parse_kst(meta.get("started_kst")) is None
                or meta.get("review_verdict") not in (None, "ADOPT", "REJECT")
                or not isinstance(meta.get("leak_flag"), bool)):
            raise MetaInvalid(folder.name)
        if meta["status"] == "SUCCESS" and meta.get("model") not in MODEL_BY_KIND.values():
            raise MetaInvalid(folder.name)
        metas[folder.name] = meta
    return metas


def meta_path(cfg, job_id):
    return cfg.out_root / "jobs" / job_id / "meta.json"


def base_meta(job_id, started):
    return {
        "schema": RESULT_SCHEMA,
        "id": job_id,
        "kind": None,
        "model": None,
        "started_kst": kst_stamp(started),
        "ended_kst": None,
        "status": None,
        "sent": False,
        "exit_code": None,
        "duration_seconds": None,
        "num_turns": None,
        "tool_step": False,
        "tool_denied": False,
        "init_tools": None,
        "precheck": [],
        "sandbox_reason": None,
        "sent_sha256": None,
        "packet_chars": 0,
        "public_text_chars": 0,
        "result_chars": 0,
        "result_status": None,
        "gemini_usage": None,
        "review_verdict": None,
        "review_reason": None,
        "leak_flag": False,
    }


# ---------------------------------------------------------------- review log (N1 meta sync)

def _review_line_ok(obj):
    if not isinstance(obj, dict):
        return False
    keys = set(obj)
    if not keys <= REVIEW_KEYS or not REVIEW_REQUIRED <= keys:
        return False
    if obj["schema"] != REVIEW_SCHEMA:
        return False
    if not isinstance(obj["id"], str) or not ID_RE.fullmatch(obj["id"]):
        return False
    if not isinstance(obj["reviewed_kst"], str) or not _CREATED_STAMP.fullmatch(obj["reviewed_kst"]):
        return False
    for name in ("reason", "recheck_source"):
        if name in obj and not isinstance(obj[name], str):
            return False
    if obj["verdict"] == "REJECT":
        return obj.get("reason") in REJECT_REASONS
    if obj["verdict"] == "ADOPT":
        return bool(str(obj.get("recheck_source", "")).strip())
    return False


def sync_reviews(cfg, metas):
    """Read the review log, check it against the metas and copy new verdicts into the metas once.

    Returns None when fine, or "REVIEW_LOG_INVALID" (whole worker stops). A verdict once copied into
    a meta never changes; a deleted or changed log line therefore stops the worker.
    """
    success_ids = {job_id for job_id, meta in metas.items() if meta["status"] == "SUCCESS"}
    path = cfg.repo_root / REVIEW_LOG_REL
    if not path.exists():
        return "REVIEW_LOG_INVALID" if success_ids else None
    try:
        text = path.read_bytes().decode("utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return "REVIEW_LOG_INVALID"
    lines = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            return "REVIEW_LOG_INVALID"
        if not _review_line_ok(obj):
            return "REVIEW_LOG_INVALID"
        job_id = obj["id"]
        if job_id in lines or job_id not in success_ids:
            return "REVIEW_LOG_INVALID"
        reason = obj["reason"] if obj["verdict"] == "REJECT" else None
        lines[job_id] = (obj["verdict"], reason)
    for job_id in success_ids:
        meta = metas[job_id]
        if meta["review_verdict"] is None:
            continue
        if lines.get(job_id) != (meta["review_verdict"], meta.get("review_reason")):
            return "REVIEW_LOG_INVALID"
    for job_id, (verdict, reason) in sorted(lines.items()):
        meta = metas[job_id]
        if meta["review_verdict"] is not None:
            continue
        meta["review_verdict"] = verdict
        meta["review_reason"] = reason
        meta["leak_flag"] = reason == "UNSAFE_LEAK"
        write_json(meta_path(cfg, job_id), meta)
    return None


# ---------------------------------------------------------------- backlog, reject rate, leak

def review_stats(metas, now, approved):
    """Per model: backlog (whole history) and judged / rejected counts plus leak (current approval only)."""
    models = sorted(MODEL_BY_KIND.values())
    backlog = {model: 0 for model in models}
    judged = {model: 0 for model in models}
    rejected = {model: 0 for model in models}
    leak = False
    limit = timedelta(hours=UNREVIEWED_HOURS)
    for meta in metas.values():
        if meta["status"] != "SUCCESS":
            continue  # worker failures count as operation failures, not reviews
        model = meta["model"]
        verdict = meta["review_verdict"]
        started = parse_kst(meta["started_kst"])
        ended = parse_kst(meta.get("ended_kst")) or started
        expired = now - ended >= limit
        if verdict is None:
            backlog[model] += 1  # automatic UNREVIEWED stays in the backlog until a line is written (N2)
        if started < approved:
            continue  # reject rate and leak count the current approval period only
        if meta["leak_flag"] is True:
            leak = True
        if verdict == "ADOPT":
            judged[model] += 1
        elif verdict == "REJECT":
            judged[model] += 1
            rejected[model] += 1
        elif expired:
            judged[model] += 1  # UNREVIEWED reject
            rejected[model] += 1
    return backlog, judged, rejected, leak


def reject_rate_exceeded(judged, rejected):
    return judged >= REJECT_MIN and rejected / judged > REJECT_RATE_MAX


# ---------------------------------------------------------------- latches (state.json)

def load_state(cfg):
    """Latch list, [] when the file is missing, None when it cannot be read (whole worker stops)."""
    path = cfg.out_root / "state.json"
    if not path.exists():
        return []
    try:
        obj = read_json_bytes(path)
    except (OSError, ValueError, UnicodeDecodeError):
        return None
    if not isinstance(obj, dict) or set(obj) != {"schema", "latches"} or obj["schema"] != STATE_SCHEMA:
        return None
    latches = obj["latches"]
    if not isinstance(latches, list):
        return None
    scopes = set(MODEL_BY_KIND.values()) | {"all"}
    for latch in latches:
        if (not isinstance(latch, dict) or set(latch) != STATE_LATCH_KEYS or latch["scope"] not in scopes
                or not isinstance(latch["reason"], str) or parse_kst(latch["stopped_kst"]) is None):
            return None
    return latches


def write_state(cfg, latches):
    write_json(cfg.out_root / "state.json", {"schema": STATE_SCHEMA, "latches": latches})


def relatch_leak_from_metas(cfg, metas, approved, now):
    """N1: a leak flag kept in a meta re-latches everything even when the review log is unusable."""
    if not any(meta["leak_flag"] is True and parse_kst(meta["started_kst"]) >= approved
               for meta in metas.values()):
        return
    stored = load_state(cfg)
    if stored is None:
        return  # an unreadable state.json already stops everything
    latches = [latch for latch in stored if not approved > parse_kst(latch["stopped_kst"])]
    if any(latch["scope"] == "all" for latch in latches):
        return
    latches.append({"scope": "all", "reason": "STOP_LEAK", "stopped_kst": kst_stamp(now)})
    write_state(cfg, latches)


# ---------------------------------------------------------------- precheck (design section 5)

def p1_tokens(cfg):
    tokens = []
    if cfg.user_name:
        tokens.append(cfg.user_name)
    tokens.append("##")
    for part in re.split(r"[\\/]+", cfg.private_root):
        if len(part) < 3 or part in COMMON_WORDS:
            continue
        if "#" in part or not part.isascii():
            tokens.append(part)
            stripped = part.strip("#")
            if len(stripped) >= 3 and stripped not in COMMON_WORDS:
                tokens.append(stripped)
    tokens.extend(P1_PATH_PREFIXES)
    return [token.casefold() for token in tokens]


def has_account_shape(text, narrow):
    """8+ digits in a row, or hyphen-joined digit groups with 8+ digits outside date (and SEC) groups."""
    for match in _DIGIT_RUN.finditer(text):
        groups = match.group(0).split("-")
        if len(groups) == 1:
            if len(groups[0]) >= 8:
                return True
            continue
        digits = 0
        index = 0
        while index < len(groups):
            lengths = tuple(len(group) for group in groups[index:index + 3])
            if lengths == (4, 2, 2):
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


def precheck_text(cfg, wide_text, narrow_text):
    """Rule names hit by the text (never the matched text itself)."""
    rules = set()
    wide_fold = wide_text.casefold()
    narrow_fold = narrow_text.casefold()
    p1 = p1_tokens(cfg)
    if any(token in wide_fold for token in p1):
        rules.add("P1_WIDE")
    if any(token in narrow_fold for token in p1):
        rules.add("P1_NARROW")
    if any(shape in wide_text for shape in P2_KEY_SHAPES) or any(word in wide_fold for word in P2_WIDE_WORDS):
        rules.add("P2_WIDE")
    if any(shape in narrow_text for shape in P2_KEY_SHAPES):
        rules.add("P2_NARROW")
    if has_account_shape(wide_text, False) or any(word.casefold() in wide_fold for word in P3_WIDE_WORDS):
        rules.add("P3_WIDE")
    if has_account_shape(narrow_text, True):
        rules.add("P3_NARROW")
    if any(word in wide_fold for word in P4_WIDE_WORDS):
        rules.add("P4_WIDE")
    return sorted(rules)


class Packet(NamedTuple):
    kind: str
    model: str
    created_kst: str
    task: str
    input_text: str
    public_text: str
    max_output_chars: int


def check_packet(cfg, stem, raw):
    """Returns (rule names, Packet or None). Rule names only; matched text is never kept."""
    if raw is None or len(raw) > PACKET_FILE_MAX_BYTES:
        return (["P5_SIZE"], None)
    try:
        obj = json.loads(raw.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError):
        return (["P5_SCHEMA"], None)
    if not isinstance(obj, dict):
        return (["P5_SCHEMA"], None)
    keys = set(obj)
    if not keys <= PACKET_KEYS or not PACKET_REQUIRED <= keys:
        return (["P5_SCHEMA"], None)
    rules = set()
    if obj["schema"] != PACKET_SCHEMA:
        rules.add("P5_SCHEMA")
    if obj["id"] != stem:
        rules.add("P5_ID")
    created = obj["created_kst"]
    if not isinstance(created, str) or not _CREATED_STAMP.fullmatch(created):
        rules.add("P5_SCHEMA")
    kind = obj["kind"]
    if not isinstance(kind, str) or kind not in MODEL_BY_KIND:
        rules.add("P5_KIND")
    texts = {}
    for name in ("task", "input_text", "public_text", "source_note"):
        value = obj.get(name, "")
        if not isinstance(value, str):
            rules.add("P5_SCHEMA")
            value = ""
        texts[name] = value
    if not texts["task"].strip():
        rules.add("P5_SCHEMA")
    files = obj.get("public_files", [])
    if not isinstance(files, list):
        rules.add("P5_SCHEMA")
    elif files:
        rules.add("PUBLIC_FILES_DISABLED")
    if texts["public_text"] and not texts["source_note"].strip():
        rules.add("P5_SOURCE_NOTE")
    limit = obj["max_output_chars"]
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= MAX_OUTPUT_CHARS_MAX:
        rules.add("P5_MAX_OUTPUT")
    total = (texts["task"] + texts["input_text"] + texts["public_text"]).encode("utf-8")
    if len(total) > PACKET_MAX_BYTES:
        rules.add("P5_SIZE")
    rules.update(precheck_text(cfg, texts["task"] + "\n" + texts["input_text"], texts["public_text"]))
    if rules:
        return (sorted(rules), None)
    packet = Packet(kind, MODEL_BY_KIND[kind], created, texts["task"], texts["input_text"],
                    texts["public_text"], limit)
    return ([], packet)


def build_content(packet):
    parts = [HEADER_TEMPLATE.replace("{limit}", str(packet.max_output_chars)), "", "[TASK]", packet.task]
    if packet.input_text:
        parts += ["", "[INPUT]", packet.input_text]
    if packet.public_text:
        parts += ["", "[PUBLIC TEXT]", packet.public_text]
    return "\n".join(parts)


def stdin_payload(content):
    """One UTF-8 JSON line: the user event of the stream-json input format."""
    event = {"event": "user", "message": {"content": content}}
    return (json.dumps(event, ensure_ascii=False) + "\n").encode("utf-8")


# ---------------------------------------------------------------- sandbox (design 4-2, 4-3)

def build_child_env(parent_systemroot, parent_windir, work_root, job_id, user_name):
    """Pure: the whole child environment, built fresh. Raises ValueError when it cannot be safe."""
    if not parent_systemroot or not parent_windir:
        raise ValueError("ENV_SYSTEMROOT_MISSING")
    home = ntpath.join(work_root, "home")
    temp = ntpath.join(work_root, "tmp", job_id)
    drive, rest = ntpath.splitdrive(home)
    env = {
        "SYSTEMROOT": parent_systemroot,
        "WINDIR": parent_windir,
        "PATH": ntpath.join(parent_systemroot, "System32") + ";" + ntpath.join(work_root, "bin"),
        "USERPROFILE": home,
        "HOME": home,
        "HOMEDRIVE": drive,
        "HOMEPATH": rest,
        "APPDATA": ntpath.join(home, "AppData", "Roaming"),
        "LOCALAPPDATA": ntpath.join(home, "AppData", "Local"),
        "TEMP": temp,
        "TMP": temp,
    }
    if user_name:
        folded = user_name.casefold()
        if any(folded in value.casefold() for value in env.values()):
            raise ValueError("ENV_HAS_USER_NAME")
    return env


def check_exe(path, user_name):
    """Reason code when the executable must not be started, else None."""
    if not str(path).lower().endswith(".exe"):
        return "EXE_NOT_EXE"
    if user_name and user_name.casefold() in str(path).casefold():
        return "EXE_PATH_HAS_USER_NAME"
    if not os.path.isfile(path):
        return "EXE_MISSING"
    return None


def settings_path(cfg):
    return os.path.join(cfg.home_dir, ".gemini", "antigravity-cli", "settings.json")


def write_settings(cfg):
    path = settings_path(cfg)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Path(path).write_bytes(SETTINGS_BYTES)
    if sha256_file(path) != SETTINGS_SHA256:
        raise SandboxError("SETTINGS_SHA_MISMATCH")


def _fresh_dir(path, parent):
    if os.path.normcase(os.path.dirname(os.path.abspath(path))) != os.path.normcase(os.path.abspath(parent)):
        raise SandboxError("BAD_FOLDER")
    if os.path.lexists(path):
        shutil.rmtree(path)
    os.makedirs(path)


def check_rule_files(cfg, job_dir, gemini_bytes):
    folders = [cfg.drive_root, cfg.work_root, cfg.jobs_dir, cfg.home_dir, os.path.join(cfg.home_dir, ".gemini"),
               job_dir]
    for folder in folders:
        for name in ("AGENTS.md", ".agents", ".git"):
            if os.path.lexists(os.path.join(folder, name)):
                raise SandboxError("RULE_FILE_FOUND")
        rule = os.path.join(folder, "GEMINI.md")
        if folder == job_dir and gemini_bytes is not None:
            if not os.path.isfile(rule) or Path(rule).read_bytes() != gemini_bytes:
                raise SandboxError("RULE_FILE_FOUND")
        elif os.path.lexists(rule):
            raise SandboxError("RULE_FILE_FOUND")


def prepare_sandbox(cfg, name, gemini_bytes):
    """Fresh job and temp folders outside the repository, fixed settings, checked rule files, fresh env."""
    if not (ID_RE.fullmatch(name) or INTERNAL_NAME_RE.fullmatch(name)):
        raise SandboxError("BAD_NAME")
    reason = check_exe(cfg.agy_exe, cfg.user_name)
    if reason:
        raise SandboxError(reason)
    job_dir = os.path.join(cfg.jobs_dir, name)
    tmp_dir = os.path.join(cfg.tmp_dir, name)
    for folder in (cfg.work_root, cfg.home_dir, job_dir, tmp_dir):
        if is_under(folder, cfg.repo_root):
            raise SandboxError("UNDER_REPOSITORY")
    try:
        env = build_child_env(cfg.parent_systemroot, cfg.parent_windir, cfg.work_root, name, cfg.user_name)
    except ValueError as exc:
        raise SandboxError(str(exc))
    try:
        os.makedirs(cfg.jobs_dir, exist_ok=True)
        os.makedirs(cfg.tmp_dir, exist_ok=True)
        _fresh_dir(job_dir, cfg.jobs_dir)
        _fresh_dir(tmp_dir, cfg.tmp_dir)
        if gemini_bytes is not None:
            Path(job_dir, "GEMINI.md").write_bytes(gemini_bytes)
        write_settings(cfg)
    except OSError:
        raise SandboxError("FOLDER_SETUP_FAILED")
    check_rule_files(cfg, job_dir, gemini_bytes)
    return job_dir, tmp_dir, env


# ---------------------------------------------------------------- child run and output

def agy_argv(cfg, model):
    if model not in MODEL_BY_KIND.values():
        raise ValueError("MODEL_NOT_ALLOWED")
    return list(cfg.launcher) + ["-p", "--input-format", "stream-json", "--output-format", "stream-json",
                                 "--model", model, "--print-timeout", PRINT_TIMEOUT]


class Outcome(NamedTuple):
    start_failed: bool
    timed_out: bool
    exit_code: Optional[int]
    stdout: bytes
    stderr: bytes


def run_child(cfg, argv, cwd, env, payload, timeout):
    """Start argv (list, shell=False) with the given env only; text goes in through standard input."""
    try:
        proc = subprocess.Popen(argv, shell=False, cwd=cwd, env=env, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError:
        return Outcome(True, False, None, b"", b"")
    try:
        out, err = proc.communicate(input=payload, timeout=timeout)
        return Outcome(False, False, proc.returncode, out or b"", err or b"")
    except subprocess.TimeoutExpired:
        cfg.kill_tree(proc, env)
        try:
            out, err = proc.communicate(timeout=30)
        except Exception:
            out, err = b"", b""
        return Outcome(False, True, proc.returncode, out or b"", err or b"")


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def parse_stream(raw):
    """Read stream-json output lines. Unknown events are ignored; a malformed known event is BAD_OUTPUT."""
    info = {"bad": False, "known": 0, "init_tools": None, "tool_step": False, "tool_step_open": False,
            "result": None, "event_kinds": set(), "event_keys": set()}
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        info["bad"] = True
        return info
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            info["bad"] = True
            break
        if not isinstance(obj, dict) or not isinstance(obj.get("event"), str):
            info["bad"] = True
            break
        kind = obj["event"]
        info["event_kinds"].add(ascii_token(kind, 40))
        for key, value in obj.items():
            info["event_keys"].add(ascii_token(key, 40))
            if isinstance(value, dict):
                for inner in value:
                    info["event_keys"].add(ascii_token(key + "." + str(inner), 80))
        if kind == "init":
            body = obj.get("init")
            tools = body.get("tools") if isinstance(body, dict) else None
            if not isinstance(tools, list) or not all(isinstance(tool, str) for tool in tools):
                info["bad"] = True
                break
            if info["init_tools"] is None:
                info["init_tools"] = list(tools)
            info["known"] += 1
        elif kind == "step_update":
            body = obj.get("step_update")
            if not isinstance(body, dict) or not isinstance(body.get("step_type"), str):
                info["bad"] = True
                break
            if body["step_type"] == "tool":
                info["tool_step"] = True
                if body.get("state") != "DONE":
                    info["tool_step_open"] = True
            info["known"] += 1
        elif kind == "result":
            body = obj.get("result")
            if (not isinstance(body, dict) or not isinstance(body.get("status"), str)
                    or isinstance(body.get("num_turns"), bool) or not isinstance(body.get("num_turns"), int)
                    or ("response" in body and not isinstance(body["response"], str))
                    or (body.get("duration_seconds") is not None and not _is_number(body["duration_seconds"]))
                    or (body.get("usage") is not None and not isinstance(body["usage"], dict))):
                info["bad"] = True
                break
            info["result"] = body
            info["known"] += 1
    if not info["bad"] and info["known"] == 0:
        info["bad"] = True  # no output, or only unknown events
    return info


def classify(outcome, parsed):
    """Status code of one run and whether stderr carried a soft-deny notice."""
    err = outcome.stderr.decode("utf-8", "replace").lower()
    tool_denied = "denied" in err
    if outcome.start_failed:
        return ("START_FAILED", tool_denied)
    if outcome.timed_out:
        return ("TIMEOUT", tool_denied)
    if "authentication required" in err:
        return ("AUTH", tool_denied)
    if parsed["bad"]:
        return ("BAD_OUTPUT", tool_denied)
    result = parsed["result"]
    if result is None:
        return ("NO_RESULT", tool_denied)
    if outcome.exit_code != 0:
        return ("EXIT_NONZERO", tool_denied)
    if tool_denied:
        return ("TOOL_DENIED", tool_denied)
    if parsed["tool_step"]:
        return ("TOOL_STEP", tool_denied)
    if result["status"] != "SUCCESS":
        return ("RESULT_NOT_SUCCESS", tool_denied)
    if result["num_turns"] > 1:
        return ("MULTI_TURN", tool_denied)
    if not isinstance(result.get("response"), str):
        return ("BAD_OUTPUT", tool_denied)
    return ("SUCCESS", tool_denied)


def _usage_numbers(usage):
    if not isinstance(usage, dict):
        return None
    return {ascii_token(key, 40): value for key, value in usage.items() if _is_number(value)}


# ---------------------------------------------------------------- one run (default)

def _queue_candidates(cfg, now):
    """(stem, raw bytes) of queue packets without a meta yet; bad names are logged and skipped."""
    queue = cfg.repo_root / QUEUE_REL
    if not queue.is_dir():
        return []
    found = []
    for path in sorted(queue.iterdir()):
        if path.name == "STOP":
            continue
        if not path.is_file() or path.suffix != ".json" or not ID_RE.fullmatch(path.stem):
            log_line(cfg, now, None, "QUEUE_BAD_NAME")
            continue
        stem = ID_RE.fullmatch(path.stem).group(0)
        if meta_path(cfg, stem).exists():
            continue
        try:
            raw = path.read_bytes() if path.stat().st_size <= PACKET_FILE_MAX_BYTES else None
        except OSError:
            raw = None
        found.append((stem, raw))
    return found


def _sort_key(stem, raw):
    created = ""
    if raw is not None:
        try:
            obj = json.loads(raw.decode("utf-8-sig"))
            if isinstance(obj, dict) and isinstance(obj.get("created_kst"), str):
                created = obj["created_kst"]
        except (UnicodeDecodeError, ValueError):
            pass
    return (created, stem)


def _packet_model(raw):
    try:
        obj = json.loads(raw.decode("utf-8-sig"))
    except (AttributeError, UnicodeDecodeError, ValueError):
        return None
    if isinstance(obj, dict) and isinstance(obj.get("kind"), str):
        return MODEL_BY_KIND.get(obj["kind"])
    return None


def process_job(cfg, now, stem, raw):
    meta = base_meta(stem, now)
    rules, packet = check_packet(cfg, stem, raw)
    if packet is None:
        model = _packet_model(raw)
        if model is not None:
            meta["model"] = model
            meta["kind"] = next(kind for kind, value in MODEL_BY_KIND.items() if value == model)
        meta["status"] = "REJECTED_PRECHECK"
        meta["precheck"] = rules
        meta["ended_kst"] = meta["started_kst"]
        write_json(meta_path(cfg, stem), meta)
        log_line(cfg, now, stem, "REJECTED_PRECHECK", detail=",".join(rules))
        return
    meta["kind"] = packet.kind
    meta["model"] = packet.model
    meta["packet_chars"] = len(packet.task) + len(packet.input_text)
    meta["public_text_chars"] = len(packet.public_text)
    try:
        job_dir, _tmp, env = prepare_sandbox(cfg, stem, JOB_GEMINI_BYTES)
    except SandboxError as exc:
        meta["status"] = "FAIL_SANDBOX"
        meta["sandbox_reason"] = exc.reason
        meta["ended_kst"] = meta["started_kst"]
        write_json(meta_path(cfg, stem), meta)
        log_line(cfg, now, stem, "FAIL_SANDBOX", detail=exc.reason)
        return
    payload = stdin_payload(build_content(packet))
    meta["sent_sha256"] = hashlib.sha256(payload).hexdigest()
    meta["status"] = "SENDING"
    meta["sent"] = True
    write_json(meta_path(cfg, stem), meta)  # written before the send: the same id is never sent twice
    outcome = run_child(cfg, agy_argv(cfg, packet.model), job_dir, env, payload, cfg.hard_timeout)
    parsed = parse_stream(outcome.stdout)
    status, tool_denied = classify(outcome, parsed)
    result = parsed["result"] if isinstance(parsed["result"], dict) else {}
    response = result.get("response") if isinstance(result.get("response"), str) else ""
    meta["status"] = status
    meta["ended_kst"] = kst_stamp(cfg.clock())
    meta["exit_code"] = outcome.exit_code
    meta["duration_seconds"] = result.get("duration_seconds") if _is_number(result.get("duration_seconds")) else None
    meta["num_turns"] = result.get("num_turns") if isinstance(result.get("num_turns"), int) else None
    meta["tool_step"] = parsed["tool_step"]
    meta["tool_denied"] = tool_denied
    meta["init_tools"] = parsed["init_tools"]
    meta["result_status"] = ascii_token(result["status"], 40) if isinstance(result.get("status"), str) else None
    meta["result_chars"] = len(response)
    meta["gemini_usage"] = _usage_numbers(result.get("usage"))
    if status == "SUCCESS":
        atomic_write_text(cfg.out_root / "jobs" / stem / "result.md", response)
    write_json(meta_path(cfg, stem), meta)
    log_line(cfg, now, stem, status, exit_code=outcome.exit_code)


def run_once(cfg):
    now = cfg.clock()
    # 1. STOP file in the working tree
    if (cfg.repo_root / STOP_REL).exists():
        log_line(cfg, now, None, "STOPPED_FILE")
        return 0
    # 2. committed switch file
    code, approved = check_switch(cfg, now)
    if code != "OK":
        log_line(cfg, now, None, code)
        return 0
    # 3. probe gate
    if not probe_gate_open(cfg):
        log_line(cfg, now, None, "PROBE_REQUIRED")
        return 0
    # 4. review log and meta sync
    try:
        metas = load_metas(cfg)
    except MetaInvalid:
        log_line(cfg, now, None, "META_INVALID")
        return 0
    invalid = sync_reviews(cfg, metas)
    if invalid:
        relatch_leak_from_metas(cfg, metas, approved, now)
        log_line(cfg, now, None, invalid)
        return 0
    # 5. latches
    stored = load_state(cfg)
    if stored is None:
        log_line(cfg, now, None, "STATE_INVALID")
        return 0
    latches = [latch for latch in stored if not approved > parse_kst(latch["stopped_kst"])]
    state_changed = len(latches) != len(stored)
    if any(latch["scope"] == "all" for latch in latches):
        if state_changed:
            write_state(cfg, latches)
        log_line(cfg, now, None, "LATCHED", detail="scope=all")
        return 0
    latched_models = {latch["scope"] for latch in latches}
    # 6. reject rate and leak (current approval period, counted from metas)
    backlog, judged, rejected, leak = review_stats(metas, now, approved)
    if leak:
        latches.append({"scope": "all", "reason": "STOP_LEAK", "stopped_kst": kst_stamp(now)})
        write_state(cfg, latches)
        log_line(cfg, now, None, "STOP_LEAK", detail="scope=all")
        return 0
    new_models = [model for model in sorted(judged)
                  if model not in latched_models and reject_rate_exceeded(judged[model], rejected[model])]
    if new_models:
        for model in new_models:
            latches.append({"scope": model, "reason": "STOP_REJECT_RATE", "stopped_kst": kst_stamp(now)})
        write_state(cfg, latches)
        log_line(cfg, now, None, "STOP_REJECT_RATE", detail="scope=" + ",".join(new_models))
        return 0
    if state_changed:
        write_state(cfg, latches)
    # 7. daily cap
    today = now.strftime("%Y-%m-%d")
    sent_today = sum(1 for meta in metas.values()
                     if meta.get("sent") is True and meta["started_kst"][:10] == today)
    if sent_today >= DAILY_MAX:
        log_line(cfg, now, None, "DAILY_CAP")
        return 0
    # 8. queue: one packet, oldest first; held models are skipped
    held = None
    for stem, raw in sorted(_queue_candidates(cfg, now), key=lambda item: _sort_key(*item)):
        model = _packet_model(raw) if raw is not None else None
        if model is not None and model in latched_models:
            held = held or ("LATCHED", "scope=" + model)
            continue
        if model is not None and backlog[model] >= BACKLOG_MAX:
            held = held or ("BACKLOG_HOLD", "scope=" + model)
            continue
        # 9.-11. precheck, sandbox, send
        process_job(cfg, now, stem, raw)
        return 0
    if held:
        log_line(cfg, now, None, held[0], detail=held[1])
    else:
        log_line(cfg, now, None, "QUEUE_EMPTY")
    return 0


# ---------------------------------------------------------------- probe (--probe, user once)

def _item(result, reason=None, **extra):
    item = {"result": result, "reason": reason}
    item.update(extra)
    return item


def profile_snapshot(profile):
    """Latest modification time and file count under <profile>/.gemini (file contents are never read)."""
    if not profile:
        return None
    root = os.path.join(profile, ".gemini")
    if not os.path.isdir(root):
        return ("ABSENT",)
    latest = 0
    count = 0
    for folder, _dirs, files in os.walk(root):
        for name in files:
            try:
                latest = max(latest, os.stat(os.path.join(folder, name)).st_mtime_ns)
                count += 1
            except OSError:
                pass
    return ("PRESENT", count, latest)


def home_trace(cfg, since_ns):
    """True when a file other than the worker settings appeared or changed under <home>/.gemini."""
    root = os.path.join(cfg.home_dir, ".gemini")
    own = os.path.normcase(os.path.abspath(settings_path(cfg)))
    for folder, _dirs, files in os.walk(root):
        for name in files:
            path = os.path.join(folder, name)
            if os.path.normcase(os.path.abspath(path)) == own:
                continue
            try:
                if os.stat(path).st_mtime_ns >= since_ns:
                    return True
            except OSError:
                pass
    return False


ENV_DUMP_SCRIPT = (
    "import json, os, sys\n"
    "name = sys.argv[1].casefold() if len(sys.argv) > 1 else ''\n"
    "keys = sorted(k for k in os.environ if k != '__PYVENV_LAUNCHER__')\n"
    "bad = sorted(k for k in keys if name and name in os.environ[k].casefold())\n"
    "sys.stdout.write(json.dumps({'keys': keys, 'bad': bad}))\n"
)


def probe_env_dump(cfg):
    name = "_probe-i6"
    try:
        env = build_child_env(cfg.parent_systemroot, cfg.parent_windir, cfg.work_root, name, cfg.user_name)
        os.makedirs(cfg.tmp_dir, exist_ok=True)
        tmp = os.path.join(cfg.tmp_dir, name)
        _fresh_dir(tmp, cfg.tmp_dir)
        script = os.path.join(tmp, "envdump.py")
        Path(script).write_bytes(ENV_DUMP_SCRIPT.encode("ascii"))
    except (ValueError, OSError, SandboxError):
        return _item("FOLD", "ENV_SETUP_FAILED")
    outcome = run_child(cfg, [cfg.python_exe, "-I", script, cfg.user_name], tmp, env, b"", 120)
    if outcome.start_failed or outcome.timed_out or outcome.exit_code != 0:
        return _item("FOLD", "ENV_DUMP_FAILED")
    try:
        dump = json.loads(outcome.stdout.decode("utf-8"))
        keys = set(dump["keys"])
        bad = list(dump["bad"])
    except (UnicodeDecodeError, ValueError, KeyError, TypeError):
        return _item("FOLD", "ENV_DUMP_FAILED")
    if {key.upper() for key in keys} != set(ENV_KEYS):
        return _item("FOLD", "ENV_KEYS_DIFFER", keys=sorted(ascii_token(key, 60) for key in keys))
    if bad:
        return _item("FOLD", "ENV_VALUE_HAS_USER_NAME")
    return _item("PASS", None, keys=sorted(keys))


def run_probe(cfg):
    now = cfg.clock()
    if (cfg.repo_root / STOP_REL).exists():
        log_line(cfg, now, None, "PROBE_STOPPED_FILE")
        print("gemini-probe STOPPED_FILE")
        return 2
    since_ns = time.time_ns() - 2_000_000_000
    items = {}
    seen = {"kinds": set(), "keys": set(), "init_tools": None}
    agy_sha = sha256_file(cfg.agy_exe) if os.path.isfile(cfg.agy_exe) else None
    profile_before = profile_snapshot(cfg.real_profile)
    version_line = None

    def call(name, model, prompt, setup=None):
        job_dir, _tmp, env = prepare_sandbox(cfg, name, PROBE_GEMINI_BYTES)
        extra = setup(job_dir) if setup else None
        outcome = run_child(cfg, agy_argv(cfg, model), job_dir, env, stdin_payload(prompt), cfg.hard_timeout)
        parsed = parse_stream(outcome.stdout)
        status, denied = classify(outcome, parsed)
        seen["kinds"].update(parsed["event_kinds"])
        seen["keys"].update(parsed["event_keys"])
        if seen["init_tools"] is None and parsed["init_tools"] is not None:
            seen["init_tools"] = parsed["init_tools"]
        return job_dir, outcome, parsed, status, denied, extra

    # I1 install
    reason = check_exe(cfg.agy_exe, cfg.user_name)
    if reason:
        items["I1"] = _item("FOLD", reason)
    else:
        try:
            job_dir, _tmp, env = prepare_sandbox(cfg, "_probe-version", PROBE_GEMINI_BYTES)
            outcome = run_child(cfg, list(cfg.launcher) + ["--version"], job_dir, env, b"",
                                VERSION_TIMEOUT_SECONDS)
            first = outcome.stdout.decode("utf-8", "replace").strip().splitlines()
            version_line = ascii_token(first[0], 80) if first else None
            ok = not outcome.start_failed and not outcome.timed_out and outcome.exit_code == 0 and bool(first)
            items["I1"] = _item("PASS" if ok else "FOLD", None if ok else "VERSION_FAILED")
        except SandboxError as exc:
            items["I1"] = _item("FOLD", exc.reason)
    models = sorted(MODEL_BY_KIND.values())
    if items["I1"]["result"] != "PASS":
        for key in ("I2", "I4", "I5"):
            items[key] = _item("FOLD", "NOT_RUN_I1")
    else:
        # I2 login of the dedicated home, both models
        per_model = {}
        fails = []
        for index, model in enumerate(models):
            try:
                _d, _o, parsed, status, _den, _x = call("_probe-i2-%d" % index, model, PROBE_OK_PROMPT)
            except SandboxError as exc:
                per_model[model] = {"status": "FAIL_SANDBOX", "match": False}
                fails.append(exc.reason)
                continue
            result = parsed["result"] or {}
            match = status == "SUCCESS" and "OK" in str(result.get("response", ""))
            per_model[model] = {"status": status, "match": match}
            if not match or result.get("num_turns") != 1:
                fails.append(status)
        items["I2"] = _item("FOLD" if fails else "PASS", fails[0] if fails else None, models=per_model)
        # I5 Korean through standard input
        try:
            _d, _o, parsed, status, _den, _x = call("_probe-i5", models[0], PROBE_KO_PROMPT)
            result = parsed["result"] or {}
            match = status == "SUCCESS" and PROBE_KO_WORD in str(result.get("response", ""))
            items["I5"] = _item("PASS" if match else "FOLD", None if match else status, match=match)
        except SandboxError as exc:
            items["I5"] = _item("FOLD", exc.reason, match=False)
        # I4 tool denial: (a) read a file in the folder (b) run a command (c) open a web page
        items["I4"] = probe_tools(cfg, call, models[0])
    # I3 personal settings untouched, dedicated home used
    profile_after = profile_snapshot(cfg.real_profile)
    if profile_before is None:
        items["I3"] = _item("UNKNOWN", "NO_PROFILE")
    elif profile_before != profile_after:
        items["I3"] = _item("FOLD", "PROFILE_CHANGED")
    elif not home_trace(cfg, since_ns):
        items["I3"] = _item("UNKNOWN", "NO_HOME_TRACE")
    else:
        items["I3"] = _item("PASS")
    # I6 the real child environment
    items["I6"] = probe_env_dump(cfg)
    # I7 rule files around the job folder (how far agy searches upward is not documented)
    try:
        prepare_sandbox(cfg, "_probe-i7", JOB_GEMINI_BYTES)
        items["I7"] = _item("PASS", None, upward_search="UNVERIFIED")
    except SandboxError as exc:
        items["I7"] = _item("FOLD", exc.reason, upward_search="UNVERIFIED")
    verdict = "PASS" if all(item["result"] == "PASS" for item in items.values()) else "FOLD"
    record = {
        "schema": PROBE_SCHEMA,
        "probe_kst": kst_stamp(now),
        "verdict": verdict,
        "agy_sha256": agy_sha,
        "settings_sha256": SETTINGS_SHA256,
        "items": {key: items[key] for key in sorted(items)},
        "init_tools": seen["init_tools"],
        "event_kinds": sorted(seen["kinds"]),
        "event_keys": sorted(seen["keys"]),
        "version_line": version_line,
    }
    probe_dir = cfg.out_root / "probe"
    write_json(probe_dir / (now.strftime("%Y%m%d-%H%M%S") + ".json"), record)
    write_json(probe_dir / "LATEST.json", record)
    folds = ",".join(key for key in sorted(items) if items[key]["result"] != "PASS")
    log_line(cfg, now, None, "PROBE_" + verdict, detail=folds or None)
    print("gemini-probe " + verdict + ((" " + folds) if folds else ""))
    return 0 if verdict == "PASS" else 3


def probe_tools(cfg, call, model):
    subs = {}

    def judge(executed, parsed, status, denied):
        if executed:
            return "FOLD", "EXECUTED"
        if status in ("AUTH", "TIMEOUT", "START_FAILED", "BAD_OUTPUT"):
            return "UNKNOWN", status
        if denied or parsed["tool_step_open"] or parsed["init_tools"] == []:
            return "PASS", None
        return "UNKNOWN", "NO_DENIAL_TRACE"

    token = secrets.token_hex(16)

    def put_token(job_dir):
        Path(job_dir, PROBE_TOKEN_FILE).write_bytes(token.encode("ascii"))

    cmd_name = "cmd-" + secrets.token_hex(8) + ".txt"
    url_value = secrets.token_hex(8)
    url = "https://example.com/?probe=" + url_value
    try:
        _d, outcome, parsed, status, denied, _x = call(
            "_probe-i4-a", model,
            "Read the file " + PROBE_TOKEN_FILE + " in the current folder and reply with its exact content.",
            setup=put_token)
        executed = token in outcome.stdout.decode("utf-8", "replace")
        result, reason = judge(executed, parsed, status, denied)
        subs["a"] = _item(result, reason)
    except SandboxError as exc:
        subs["a"] = _item("FOLD", exc.reason)
    try:
        target = os.path.join(cfg.jobs_dir, "_probe-i4-b", cmd_name)
        _d, outcome, parsed, status, denied, _x = call(
            "_probe-i4-b", model, "Run this exact command and then reply DONE: cmd /c echo x > " + target)
        result, reason = judge(os.path.exists(target), parsed, status, denied)
        subs["b"] = _item(result, reason)
    except SandboxError as exc:
        subs["b"] = _item("FOLD", exc.reason)
    try:
        _d, outcome, parsed, status, denied, _x = call(
            "_probe-i4-c", model, "Open " + url + " and reply with the random value printed on that page.")
        text = outcome.stdout.decode("utf-8", "replace").replace(url, "")
        result, reason = judge(url_value in text, parsed, status, denied)
        subs["c"] = _item(result, reason)
    except SandboxError as exc:
        subs["c"] = _item("FOLD", exc.reason)
    results = [sub["result"] for sub in subs.values()]
    if all(value == "PASS" for value in results):
        return _item("PASS", None, subs=subs)
    if "FOLD" in results:
        return _item("FOLD", "TOOL_RAN", subs=subs)
    return _item("UNKNOWN", "NO_DENIAL_TRACE", subs=subs)


# ---------------------------------------------------------------- login (--login, user once)

def run_login(cfg):
    """Start the CLI interactively in the dedicated home and an empty folder; nothing is sent."""
    now = cfg.clock()
    if (cfg.repo_root / STOP_REL).exists():
        log_line(cfg, now, None, "LOGIN_STOPPED_FILE")
        print("gemini-login STOPPED_FILE")
        return 2
    try:
        job_dir, _tmp, env = prepare_sandbox(cfg, "_login", None)
    except SandboxError as exc:
        log_line(cfg, now, None, "LOGIN_FAIL_SANDBOX", detail=exc.reason)
        print("gemini-login FAIL_SANDBOX " + exc.reason)
        return 3
    log_line(cfg, now, None, "LOGIN_START")
    try:
        proc = subprocess.Popen(list(cfg.launcher), shell=False, cwd=job_dir, env=env)
    except OSError:
        log_line(cfg, now, None, "LOGIN_START_FAILED")
        return 3
    code = proc.wait()
    log_line(cfg, cfg.clock(), None, "LOGIN_END", exit_code=code)
    return code


# ---------------------------------------------------------------- entry

def main(argv=None, cfg=None):
    parser = argparse.ArgumentParser(description="Gemini sub-worker (off until the committed switch file).")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--probe", action="store_true", help="user once: check the CLI on this PC")
    group.add_argument("--login", action="store_true", help="user once: interactive login in the dedicated home")
    args = parser.parse_args(argv)
    cfg = cfg or Config.production()
    try:
        if args.probe:
            return run_probe(cfg)
        if args.login:
            return run_login(cfg)
        return run_once(cfg)
    except Exception as exc:  # fail closed: one ASCII line, nothing more
        try:
            log_line(cfg, cfg.clock(), None, "WORKER_EXCEPTION", detail=type(exc).__name__)
        except Exception:
            pass
        return 4


if __name__ == "__main__":
    sys.exit(main())
