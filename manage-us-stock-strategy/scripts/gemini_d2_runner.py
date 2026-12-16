"""Gemini dedicated-account runner (gemini-d2): runs as the Gemini account from the administrator bin copy
(C:\\gemini-d2-bin\\app\\manage-us-stock-strategy\\scripts), started every 5 minutes and at that account's logon by
the Windows task InvestmentV2-GeminiD2Runner (Interactive, Limited; pythonw, no console window).

One run sends at most one job, in this order (any stop sends nothing; the heartbeat is still written at the start
and at the end): own files against install.json (BIN_CHANGED) -> RUNNING folders without DONE latch CRASHED and
stale ones are closed as CRASHED (whatever the later gates give) -> in\\STOP (STOP_SEEN) -> bin limits.json (form,
window, kinds, daily max) -> state latches (released only by a later approved_kst) -> agy.exe sha256 (AGY_CHANGED)
-> account (WRONG_ACCOUNT) and the Antigravity app in any session outside the dedicated home (D2_APP_RUNNING, a rest)
-> expected task, Run key and startup lists (EXPECT_CHANGED) -> daily cap -> daily usage call -> latches again ->
oldest READY job (or the fixed trial jobs of limits trial_ids) -> recheck -> text window child -> latch (if any) ->
out folder.

The child is the text window's toolless child (gemini_worker.py, unchanged, imported from the same bin folder):
deny-all hooks, strict settings, restricted token with the user SID deny-only, Low integrity, dedicated home; the
text goes in on standard input only and no file tool is given. Results are written by this runner only:
out\\<id>\\result.md, meta.json and DONE last. Every exception gives one log line and exit code 4.

Usage (the task passes no argument; the others are run by a person in a window):
  pythonw -I -S <bin app>\\gemini_d2_runner.py
  python -I -S <bin app>\\gemini_d2_runner.py --preflight
  python -I -S <bin app>\\gemini_d2_runner.py --login        (the Gemini account's own window, once)
  python -I -S <bin app>\\gemini_d2_runner.py --setup-low    (administrator window, once, at install)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the bin app folder only (python -I -S adds none)

import argparse  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
from datetime import timedelta  # noqa: E402

import gemini_d2_common as dc  # noqa: E402
import gemini_worker as gw  # noqa: E402

LATCH_REASONS = ("STOP_SEEN", "BIN_CHANGED", "AGY_CHANGED", "EXPECT_CHANGED", "INIT_TOOLS_CHANGED", "TOOL_RAN",
                 "NOT_LOW", "NOT_RESTRICTED", "CHECK_FAILED", "CRASHED")
# integrity states that latch a job child (gemini_worker.classify gives them as the worker code; map_status latches)
INTEGRITY_LATCH_STATES = ("NOT_LOW", "NOT_RESTRICTED")
STATUSES = ("SUCCESS", "AUTH", "TIMEOUT", "EMPTY_OUTPUT", "MODEL_UNKNOWN", "INPUT_TOO_LARGE", "AGY_ERROR", "CRASHED",
            "REJECTED_PRECHECK", "NOT_LOW", "NOT_RESTRICTED", "TOOL_RAN", "INIT_TOOLS_CHANGED")
# worker classify codes that mean a tool ran or the deny wall did not hold (latch TOOL_RAN, the worker code is kept)
TOOL_RAN_CODES = frozenset({"TOOL_RAN", "TOOL_STEP", "HOOK_STEP_NOT_DENIED", "PERMISSION_MODE", "SETTINGS_CHANGED",
                            "HOOKS_CHANGED", "HOOK_NOT_LOADED", "HOOK_LOG_BAD", "HOOK_COUNT_UNDER",
                            "HOOK_COUNT_OVER"})
MODEL_WORDS = ("not found", "unknown", "invalid", "not available", "not supported")
JOB_PLACE_OK = frozenset({"GEMINI.md", ".agents", gw.HOOK_NONCE_FILE, gw.HOOK_LOG_DIR})
# gemini-d2hold H3: Windows notification task names that Windows recreates with a new GUID or number. Code
# constants only (never read from expect.json or any file); fullmatch only; used only for the "tasks" list.
NOISE_TASK_RES = (
    re.compile(r"(?:ActionCenter|SoftLanding)(?:Deferral|RefreshForExpiration)Task-"
               r"\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}", re.ASCII),
    re.compile(r"(?:ActionCenter|SoftLanding)TriggerTask-[0-9]{1,30}-render-"
               r"\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}", re.ASCII),
)
LOCK_NAME = "runner.lock"
LATCH_FILE = "latches.json"
INIT_TOOLS_FILE = "init-tools.json"
USAGE_DATE_FILE = "usage-date.txt"
LOCK_MINUTES = 40
STALE_EXTRA_MINUTES = 10
ARCHIVE_DAYS = 7
ACCOUNT_NAME = "Donghan2"
CREATE_NO_WINDOW = 0x08000000
USAGE_TIMEOUT_SECONDS = 120
USAGE_SANDBOX = "_probe-d2usage"
TASK_QUERY = ("Get-ScheduledTask | Where-Object { $_.Principal.UserId -like '*" + ACCOUNT_NAME + "' } | "
              "ForEach-Object { $_.TaskName }")


# ---------------------------------------------------------------- runtime (fixed places; tests inject their own)

class Runtime:
    def __init__(self, *, share_in, share_out, bin_dir, state_dir, assets_dir, worker_cfg, clock,
                 account_sid=None, observe=None, groups_text=None):
        self.share_in = Path(share_in)
        self.share_out = Path(share_out)
        self.bin_dir = Path(bin_dir)
        self.state_dir = Path(state_dir)
        self.assets_dir = Path(assets_dir)
        self.cfg = worker_cfg
        self.clock = clock
        self.account_sid = account_sid or default_account_sid
        self.observe = observe or default_observe
        self.groups_text = groups_text or default_groups_text
        self.writes = []  # names written under out, in order (a record: DONE comes last)
        self.log_dir = self.state_dir / "logs"

    @classmethod
    def production(cls):
        words, private_root = dc.read_realname(os.path.join(dc.BIN, dc.REALNAME_NAME))
        cfg = gw.Config(
            repo_root=dc.STATE, work_root=dc.HOME_ROOT, agy_exe=dc.AGY_EXE, launcher=(dc.AGY_EXE,),
            user_name="",  # P1: the account name is not the owner's; real-name words come from realname.json
            parent_systemroot=os.environ.get("SYSTEMROOT"), parent_windir=os.environ.get("WINDIR"),
            real_profile=os.environ.get("USERPROFILE"), python_exe=sys.executable,
            git_show=lambda _root, _rel: None, clock=dc.now_kst, hard_timeout=gw.HARD_TIMEOUT_SECONDS,
            kill_tree=gw.default_kill_tree, drive_root=gw.DRIVE_ROOT, private_root=private_root or dc.STATE,
            hook_python=gw.default_hook_python())
        here = Path(__file__).resolve().parent
        return cls(share_in=dc.SHARE_IN, share_out=dc.SHARE_OUT, bin_dir=dc.BIN, state_dir=dc.STATE,
                   assets_dir=here.parent / "assets", worker_cfg=cfg, clock=dc.now_kst)

    def log(self, now, code, detail=None):
        dc.log_line(self.log_dir, now, code, detail)


def _hidden_run(argv, timeout=60):
    """A helper process with no console window (the runner itself is pythonw). Returns stdout bytes or None."""
    try:
        result = subprocess.run(argv, shell=False, capture_output=True, timeout=timeout,
                                creationflags=CREATE_NO_WINDOW if os.name == "nt" else 0)
    except Exception:
        return None
    return result.stdout if result.returncode == 0 else None


def _system32(name):
    return os.path.join(os.environ.get("SYSTEMROOT", r"C:\Windows"), "System32", name)


def default_account_sid():
    """SID text of this process' account (whoami /user, CSV: name, SID), or None."""
    raw = _hidden_run([_system32("whoami.exe"), "/user", "/fo", "csv", "/nh"])
    if not raw:
        return None
    line = raw.decode("ascii", "replace").strip().splitlines()[-1]
    sid = line.rsplit(",", 1)[-1].strip().strip('"')
    return sid if sid.startswith("S-1-") else None


def default_groups_text():
    """The group list of this process' logon (whoami /groups, CSV) as ASCII text (other bytes replaced), or None.
    Not split into fields: the attribute field holds commas inside quotes (gemini-d2fix F7)."""
    raw = _hidden_run([_system32("whoami.exe"), "/groups", "/fo", "csv", "/nh"])
    if not raw:
        return None
    return raw.decode("ascii", "replace")


def _reg_value_names(subkey):
    import winreg
    names = []
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, subkey) as key:
            index = 0
            while True:
                try:
                    names.append(winreg.EnumValue(key, index)[0])
                except OSError:
                    break
                index += 1
    except FileNotFoundError:
        return []
    return names


def default_observe():
    """{tasks, run, runonce, startup} as this account sees them now, or None when any list cannot be read."""
    try:
        raw = _hidden_run([_system32(r"WindowsPowerShell\v1.0\powershell.exe"), "-NoProfile", "-NonInteractive",
                           "-Command", TASK_QUERY])
        if raw is None:
            return None
        tasks = [line.strip() for line in raw.decode("utf-8", "replace").splitlines() if line.strip()]
        base = r"Software\Microsoft\Windows\CurrentVersion"
        startup_dir = os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs",
                                   "Startup")
        startup = sorted(os.listdir(startup_dir)) if os.path.isdir(startup_dir) else []
        return {"tasks": sorted(tasks), "run": sorted(_reg_value_names(base + r"\Run")),
                "runonce": sorted(_reg_value_names(base + r"\RunOnce")), "startup": startup}
    except Exception:
        return None


# ---------------------------------------------------------------- state: latches, init tools, heartbeat

def read_latches(rt):
    """List of {reason, latched_kst}; a file that cannot be read gives one LATCH_FILE_BAD latch (fail closed)."""
    path = rt.state_dir / LATCH_FILE
    if not path.exists():
        return []
    obj = dc.read_json_file(path)
    rows = obj.get("latches") if isinstance(obj, dict) and obj.get("schema") == dc.LATCH_SCHEMA else None
    if not isinstance(rows, list) or not all(isinstance(row, dict) and dc.parse_kst_seconds(row.get("latched_kst"))
                                             for row in rows):
        return [{"reason": "LATCH_FILE_BAD", "latched_kst": "9999-12-31 23:59:59 KST"}]
    return rows


def add_latch(rt, now, reason):
    """One row per reason (Judge R4): first_kst keeps the first time, latched_kst the last time it was seen, so the
    file never grows past the 64KB read cap and an older TOOL_RAN is never dropped. The release rule reads
    latched_kst, the latest time, so a merged row is released only by limits approved after its last occurrence.
    A file that could not be read is replaced, keeping a LATCH_FILE_BAD row stamped now."""
    stamp = dc.kst_stamp(now)
    rows = []
    for row in read_latches(rt):
        if row.get("latched_kst") == "9999-12-31 23:59:59 KST" and row.get("reason") == "LATCH_FILE_BAD":
            row = {"reason": "LATCH_FILE_BAD", "first_kst": stamp, "latched_kst": stamp}
        rows.append(row)
    merged = False
    for row in rows:
        if row.get("reason") == reason:
            row["first_kst"] = row.get("first_kst") or row.get("latched_kst")
            row["latched_kst"] = stamp
            merged = True
    if not merged:
        rows.append({"reason": reason, "first_kst": stamp, "latched_kst": stamp})
    dc.write_bytes(rt.state_dir / LATCH_FILE, dc.json_bytes({"schema": dc.LATCH_SCHEMA, "latches": rows}))
    rt.log(now, "LATCH", reason)


def active_latches(rt, approved):
    """Reasons of latches not released: a latch is released only by limits approved later than it."""
    active = []
    for row in read_latches(rt):
        latched = dc.parse_kst_seconds(row.get("latched_kst"))
        if approved is None or latched is None or latched >= approved:
            active.append(str(row.get("reason")))
    return sorted(set(active))


def read_init_tools(rt):
    obj = dc.read_json_file(rt.state_dir / INIT_TOOLS_FILE)
    tools = obj.get("tools") if obj else None
    return list(tools) if isinstance(tools, list) and all(isinstance(t, str) for t in tools) else None


def write_heartbeat(rt, now, phase, state, latches=(), waiting=0, today=0):
    body = {"schema": dc.HEARTBEAT_SCHEMA, "kst": dc.kst_stamp(now), "phase": phase, "state": state,
            "latches": list(latches), "waiting": waiting, "today": today}
    try:
        dc.write_bytes(rt.share_out / dc.RUNNER_DIR / dc.HEARTBEAT_NAME, dc.json_bytes(body))
    except OSError:
        rt.log(now, "HEARTBEAT_WRITE_FAILED")


# ---------------------------------------------------------------- checks (builder prompt C1, C2; 2nd edition 2, 13)

def check_self(rt):
    """BIN_CHANGED when install.json is missing or any installed file differs from its recorded sha256."""
    install = dc.read_json_file(rt.bin_dir / dc.INSTALL_NAME, max_bytes=dc.FILE_RAW_MAX_BYTES)
    files = install.get("files") if install and install.get("schema") == dc.INSTALL_SCHEMA else None
    if not isinstance(files, dict) or not files:
        return "BIN_CHANGED"
    for rel, sha in files.items():
        if not isinstance(rel, str) or ".." in rel or dc.sha256_file(rt.bin_dir / rel) != sha:
            return "BIN_CHANGED"
    return None


def read_install(rt):
    return dc.read_json_file(rt.bin_dir / dc.INSTALL_NAME, max_bytes=dc.FILE_RAW_MAX_BYTES) or {}


def check_account(rt):
    """WRONG_ACCOUNT when this process is not the account install.json recorded (not a latch)."""
    expected = read_install(rt).get("account_sid")
    try:
        seen = rt.account_sid()
    except Exception:
        seen = None
    if not isinstance(expected, str) or not expected or seen != expected:
        return "WRONG_ACCOUNT"
    return None


def check_group(rt):
    """OK when this logon's group list holds the group SID install.json recorded (whole SID: no digit may follow),
    MISSING when it does not, UNKNOWN when no SID is recorded or the list cannot be read. Preflight line only, not a
    gate: without the group the sandbox already fails closed (gemini-d2fix F7). Attributes are not read (their
    words depend on the display language)."""
    want = read_install(rt).get("group_sid")
    if not isinstance(want, str) or not re.fullmatch(r"S-1-[0-9-]+", want):
        return "UNKNOWN"
    try:
        text = rt.groups_text()
    except Exception:
        text = None
    if not isinstance(text, str) or not text:
        return "UNKNOWN"
    return "OK" if re.search(r"(?<![0-9-])" + re.escape(want) + r"(?![0-9])", text) else "MISSING"


def check_app(rt):
    """D2_APP_RUNNING when antigravity.exe or language_server.exe runs outside the dedicated home in any session
    (gemini_worker.app_running as it is; unknown counts as running). A rest, not a latch."""
    return None if gw.check_app(rt.cfg) is False else "D2_APP_RUNNING"


def _all_str(items):
    return isinstance(items, list) and all(isinstance(item, str) for item in items)


def _noise_task(name):
    return any(pattern.fullmatch(name) for pattern in NOISE_TASK_RES)


def compare_expect(expect, seen):
    """None when the lists match. A non-string element on the expected side (or a transient_ok that is not a list
    of strings) is EXPECT_MISSING, on the observed side EXPECT_UNKNOWN: a rest, never an exception or a latch
    (gemini-d2fix2 G3). Only EXPECT_CHANGED latches. In "tasks" only, names that fully match NOISE_TASK_RES
    (Windows notification tasks) are left out on both sides after transient_ok (gemini-d2hold H3)."""
    if not isinstance(expect, dict) or expect.get("schema") != dc.EXPECT_SCHEMA:
        return "EXPECT_MISSING"
    if not isinstance(seen, dict):
        return "EXPECT_UNKNOWN"
    transient_raw = expect.get("transient_ok")
    if transient_raw is None:
        transient_raw = []
    if not _all_str(transient_raw):
        return "EXPECT_MISSING"
    transient = set(transient_raw)
    for key in ("tasks", "run", "runonce", "startup"):
        want = expect.get(key)
        have = seen.get(key)
        if not isinstance(want, list) or not isinstance(have, list):
            return "EXPECT_MISSING" if not isinstance(want, list) else "EXPECT_UNKNOWN"
        if not _all_str(want):
            return "EXPECT_MISSING"
        if not _all_str(have):
            return "EXPECT_UNKNOWN"
        if key == "tasks":
            want, have = set(want) - transient, set(have) - transient
            want = {name for name in want if not _noise_task(name)}
            have = {name for name in have if not _noise_task(name)}
        if set(want) != set(have):
            return "EXPECT_CHANGED"
    return None


def check_expect(rt):
    expect = dc.read_json_file(rt.bin_dir / dc.EXPECT_NAME)
    try:
        seen = rt.observe()
    except Exception:
        seen = None
    return compare_expect(expect, seen)


def out_job_dirs(rt):
    if not rt.share_out.is_dir():
        return []
    return [path for path in rt.share_out.iterdir()
            if path.is_dir() and not dc.is_link(path) and not path.name.startswith("_")]


def _started(path):
    for name in (dc.META_NAME, dc.RUNNING_NAME):
        obj = dc.read_json_file(path / name)
        if obj and dc.parse_kst_seconds(obj.get("started_kst")):
            return dc.parse_kst_seconds(obj["started_kst"])
    return None


def today_count(rt, now):
    return sum(1 for path in out_job_dirs(rt) if (_started(path) or now - timedelta(days=2)).date() == now.date())


def kinds_table(rt):
    return dc.load_kinds(rt.assets_dir / "gemini-d2-kinds.json")


def gates(rt, now, kinds):
    """(code or None, limits, latches): the first stop of C2 1-7 in order; latches are set here, rests are not."""
    if (rt.share_in / dc.STOP_NAME).exists():
        add_latch(rt, now, "STOP_SEEN")
    reason, limits = dc.check_limits(dc.read_json_file(rt.bin_dir / dc.LIMITS_NAME), kinds, now)
    approved = limits["approved"] if limits else None
    if reason:
        return reason, None, active_latches(rt, approved)
    latches = active_latches(rt, approved)
    if latches:
        return "LATCHED", limits, latches
    if dc.sha256_file(rt.cfg.agy_exe) != limits["agy_sha256"]:
        add_latch(rt, now, "AGY_CHANGED")
        return "AGY_CHANGED", limits, active_latches(rt, approved)
    code = check_account(rt) or check_app(rt)
    if code:
        return code, limits, latches
    code = check_expect(rt)
    if code == "EXPECT_CHANGED":
        add_latch(rt, now, code)
        return code, limits, active_latches(rt, approved)
    if code:
        return code, limits, latches
    if today_count(rt, now) >= limits["daily_max"]:
        return "DAILY_CAP", limits, latches
    return None, limits, latches


# ---------------------------------------------------------------- out folder writes (runner only)

def out_write(rt, job_id, name, data):
    dc.write_bytes(rt.share_out / job_id / name, data)
    rt.writes.append(job_id + "/" + name)


def finish(rt, job_id, meta, result_text=None):
    """result.md (when given), meta.json, then the empty DONE file last; RUNNING is removed after DONE."""
    if result_text is not None:
        out_write(rt, job_id, dc.RESULT_NAME, result_text.encode("utf-8"))
    out_write(rt, job_id, dc.META_NAME, dc.json_bytes(meta))
    out_write(rt, job_id, dc.DONE_NAME, b"")
    running = rt.share_out / job_id / dc.RUNNING_NAME
    if running.exists():
        running.unlink()


def base_meta(job_id, now):
    return {"schema": dc.META_SCHEMA, "id": job_id, "kind": None, "model": None, "status": None, "worker_status": None,
            "exit_code": None, "timed_out": False, "init_model": None, "init_permission_mode": None,
            "init_tools": None, "integrity_state": None, "hook_status": None, "hook_denied_count": 0,
            "hook_denied_names": [], "tool_ran": False, "job_new_files": [], "packet_chars": 0,
            "input_file_chars": 0, "result_chars": 0, "usage": None, "agy_sha256": None,
            "started_kst": dc.kst_stamp(now), "ended_kst": None, "precheck_rules": [], "prev_id": None,
            "sandbox_reason": None, "sent_sha256": None, "latched": None, "settings_after_ok": None,
            "agent_after_ok": None}


def latch_crashed(rt, now, started):
    """CRASHED latch for a RUNNING folder without DONE (the child may have run). A folder started no later than an
    existing CRASHED row is already covered by it, so one crash needs one approval only (gemini-d2fix F3)."""
    if started is not None:
        for row in read_latches(rt):
            seen = dc.parse_kst_seconds(row.get("latched_kst"))
            if row.get("reason") == "CRASHED" and seen is not None and seen >= started:
                return
    add_latch(rt, now, "CRASHED")


def close_stale(rt, now, kinds):
    """Every RUNNING folder without DONE latches CRASHED whatever its age (gemini-d2fix F3); one older than its kind
    limit + 10 minutes is then closed as CRASHED (the latch is written before the close). Run before the gates."""
    longest = max(entry["time_limit_min"] for entry in kinds.values())
    for path in out_job_dirs(rt):
        if not (path / dc.RUNNING_NAME).exists() or (path / dc.DONE_NAME).exists():
            continue
        running = dc.read_json_file(path / dc.RUNNING_NAME) or {}
        started = dc.parse_kst_seconds(running.get("started_kst"))
        latch_crashed(rt, now, started)
        entry = kinds.get(running.get("kind"))
        limit = (entry["time_limit_min"] if entry else longest) + STALE_EXTRA_MINUTES
        if started is None or now - started > timedelta(minutes=limit):
            meta = base_meta(path.name, started or now)
            meta.update({"status": "CRASHED", "kind": running.get("kind"), "ended_kst": dc.kst_stamp(now)})
            finish(rt, path.name, meta)
            rt.log(now, "CRASHED", path.name)


# ---------------------------------------------------------------- picking and reading a job

def in_candidates(rt):
    """Ids with READY in in\\ and no out folder, oldest first (ids sort by date and number)."""
    if not rt.share_in.is_dir():
        return []
    found = []
    for path in rt.share_in.iterdir():
        if path.is_dir() and not dc.is_link(path) and dc.ID_RE.fullmatch(path.name) \
                and (path / dc.READY_NAME).is_file() and not (rt.share_out / path.name).exists():
            found.append(path.name)
    return sorted(found)


def _plain_file(path):
    return os.path.isfile(path) and not dc.is_link(path)


def read_in_job(rt, job_id, kinds, now):
    """(rules, job, files) of in\\<id>: job.json checked as gemini-d2-job-1, each file read by its name only and
    matched to its recorded sha256 and size (FILE_SHA)."""
    folder = rt.share_in / job_id
    obj = dc.read_json_file(folder / dc.JOB_NAME)
    rules, job = dc.check_packet(obj, job_id, kinds, now, job=True)
    if job is None:
        return rules, None, []
    files = []
    bad = set()
    for item in job["files"]:
        path = folder / dc.FILES_DIR / item["name"]
        raw = Path(path).read_bytes() if _plain_file(path) else None
        if raw is None or len(raw) != item["bytes"] or dc.sha256_bytes(raw) != item["sha256"]:
            bad.add("FILE_SHA")
            continue
        files.append((item["place"], item["name"], raw))
    return sorted(bad), job, files


def trial_job(rt, trial_id, kinds, now):
    kind, file_name, task = dc.TRIALS[trial_id]
    path = rt.assets_dir / "gemini-d2-trials" / file_name
    raw = Path(path).read_bytes() if _plain_file(path) else None
    job = {"schema": dc.JOB_SCHEMA, "id": trial_id, "created_kst": dc.kst_stamp(now), "kind": kind, "task": task,
           "excerpt": "", "files": [{"place": "trial", "name": file_name}], "prev_id": None, "source_note": "trial",
           "max_output_chars": kinds[kind]["max_output_chars"], "feeder_kst": dc.kst_stamp(now)}
    return ([] if raw is not None else ["FILE_MISSING"]), job, ([("trial", file_name, raw)] if raw else [])


def prev_text(rt, prev_id):
    """(rule or None, text) of the earlier result this account wrote itself (one step: that job had no prev_id)."""
    folder = rt.share_out / prev_id
    meta = dc.read_json_file(folder / dc.META_NAME)
    path = folder / dc.RESULT_NAME
    if not (folder / dc.DONE_NAME).exists() or not meta or meta.get("status") != "SUCCESS" or not _plain_file(path):
        return "PREV_MISSING", None
    if meta.get("prev_id"):
        return "PREV_CHAIN", None
    rule, text = dc.decode_text(Path(path).read_bytes())
    return rule, text


def build_content(job, files, prev=None):
    parts = [gw.HEADER_TEMPLATE.replace("{limit}", str(job["max_output_chars"])), "", "[TASK]", job["task"]]
    if job.get("excerpt"):
        parts += ["", "[EXCERPT]", job["excerpt"]]
    if prev is not None:
        parts += ["", "[PREVIOUS RESULT %s]" % job["prev_id"], prev]
    for number, (_place, name, text) in enumerate(files, 1):
        parts += ["", "[FILE %d: %s]" % (number, name), text]
    return "\n".join(parts)


def child_argv(cfg, entry):
    """Same flag order as gemini_worker.agy_argv; the model and print timeout come from the kind table."""
    return list(cfg.launcher) + ["--input-format", "stream-json", "--output-format", "stream-json",
                                 "--model", entry["model"], "--print-timeout", entry["print_timeout"],
                                 "--disable-slash-commands", "--agent", gw.TEXT_AGENT]


def init_model(raw):
    """The model word of the first init line, if any (record only)."""
    for line in raw.decode("utf-8", "replace").splitlines():
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if isinstance(obj, dict) and obj.get("event") == "init" and isinstance(obj.get("init"), dict):
            model = obj["init"].get("model")
            return dc.ascii_token(model, 60) if isinstance(model, str) else None
    return None


def job_new_files(job_dir):
    try:
        return sorted(dc.ascii_token(name, 60) for name in os.listdir(job_dir) if name not in JOB_PLACE_OK)
    except OSError:
        return ["UNREADABLE"]


def map_status(worker_status, outcome, response):
    """(status, latch or None) of the D2 status table from the gemini_worker classify code."""
    if worker_status == "NOT_RESTRICTED":
        return "NOT_RESTRICTED", "NOT_RESTRICTED"
    if worker_status == "NOT_LOW":
        return "NOT_LOW", "NOT_LOW"
    if worker_status in TOOL_RAN_CODES:
        return "TOOL_RAN", "TOOL_RAN"
    if worker_status == "INIT_TOOLS_CHANGED":
        return "INIT_TOOLS_CHANGED", "INIT_TOOLS_CHANGED"
    if worker_status == "TIMEOUT":
        return "TIMEOUT", None
    if worker_status == "AUTH":
        return "AUTH", None
    if worker_status == "SUCCESS":
        return ("SUCCESS" if response.strip() else "EMPTY_OUTPUT"), None
    err = outcome.stderr.decode("utf-8", "replace").lower()
    if "model" in err and any(word in err for word in MODEL_WORDS):
        return "MODEL_UNKNOWN", None
    if not outcome.start_failed and not outcome.stdout.strip() and worker_status in ("BAD_OUTPUT", "NO_RESULT"):
        return "EMPTY_OUTPUT", None
    return "AGY_ERROR", None


def recheck_context(rt, now):
    words, _root = dc.read_realname(rt.bin_dir / dc.REALNAME_NAME)
    return dc.RecheckContext(rt.cfg, words, dc.read_manifest_sha(rt.bin_dir / dc.MANIFEST_SHA_NAME), now)


def process(rt, now, job_id, kinds, limits, trial=False):
    """Recheck, sandbox and send one job; returns its status (or a rest code when nothing was consumed)."""
    if trial:
        rules, job, files = trial_job(rt, job_id, kinds, now)
    else:
        rules, job, files = read_in_job(rt, job_id, kinds, now)
    meta = base_meta(job_id, now)
    if job is not None:
        meta.update({"kind": job["kind"], "model": kinds[job["kind"]]["model"], "prev_id": job.get("prev_id")})
        if not trial and job["kind"] not in limits["kinds"]:
            return "KIND_NOT_ENABLED"  # left in in\ for a later switch-on; nothing written
    prev = None
    if job is not None and job.get("prev_id"):
        rule, prev = prev_text(rt, job["prev_id"])
        if rule:
            rules = sorted(set(rules) | {rule})
    texts = []
    if job is not None and not rules:
        rules = dc.recheck(job, files + ([("trial", "previous.md", prev.encode("utf-8"))] if prev else []),
                           recheck_context(rt, now), kinds)
        for place, name, raw in files:
            texts.append((place, name, dc.decode_text(raw)[1]))
    if job is None or rules:
        meta["status"] = "INPUT_TOO_LARGE" if dc.size_rule(rules) else "REJECTED_PRECHECK"
        meta["precheck_rules"] = list(rules)
        meta["ended_kst"] = meta["started_kst"]
        (rt.share_out / job_id).mkdir(parents=True, exist_ok=True)
        finish(rt, job_id, meta)
        rt.log(now, meta["status"], job_id + " " + ",".join(rules))
        return meta["status"]
    entry = kinds[job["kind"]]
    cfg = rt.cfg
    try:
        job_dir, _tmp, env = gw.prepare_sandbox(cfg, dc.sandbox_name(job_id, now), gw.JOB_GEMINI_BYTES,
                                                agent=gw.TEXT_AGENT)
        nonce = gw.hook_nonce(job_dir)
    except gw.SandboxError as exc:
        rt.log(now, "SANDBOX_FAILED", exc.reason)
        return "SANDBOX_FAILED"  # nothing consumed: the job stays READY
    (rt.share_out / job_id).mkdir(parents=True, exist_ok=True)
    out_write(rt, job_id, dc.RUNNING_NAME, dc.json_bytes({"started_kst": meta["started_kst"], "kind": job["kind"]}))
    try:
        return _send_and_record(rt, now, job_id, job, texts, prev, entry, limits, meta, nonce, job_dir, env)
    except BaseException:
        # gemini-d2fix F2: from RUNNING on the child may have run; any exception latches CHECK_FAILED first and is
        # raised again (main ends RUNNER_EXCEPTION, exit 4). If this write fails too, the RUNNING-only folder gives
        # the CRASHED latch on the next run (F3).
        try:
            add_latch(rt, now, "CHECK_FAILED")
        except Exception:
            pass
        raise


def swallowed_outcome(outcome):
    """True for a started, not timed-out Low child with no exit code: the launcher swallowed an exception after the
    resume (gemini_worker LowLauncher.run_piped except branch), so the child may have read the text (F2)."""
    return (not outcome.start_failed and not outcome.timed_out and outcome.exit_code is None
            and outcome.integrity_state == "LOW")


def _send_and_record(rt, now, job_id, job, texts, prev, entry, limits, meta, nonce, job_dir, env):
    cfg = rt.cfg
    content = build_content(job, [(p, n, t) for p, n, t in texts], prev)
    payload = gw.stdin_payload(content)
    meta["packet_chars"] = len(job["task"]) + len(job["excerpt"])
    meta["input_file_chars"] = sum(len(text) for _p, _n, text in texts) + (len(prev) if prev else 0)
    meta["sent_sha256"] = dc.sha256_bytes(payload)
    meta["agy_sha256"] = limits["agy_sha256"]
    stored_tools = read_init_tools(rt)
    outcome = gw.run_child(cfg, child_argv(cfg, entry), job_dir, env, payload, entry["hard_timeout_s"])
    parsed = gw.parse_stream(outcome.stdout)
    after = gw.check_settings_after(cfg)
    agent_ok, _agent_reason = gw.check_agent_after(cfg, gw.TEXT_AGENT)
    hooks, hooks_after_ok, _hooks_after, _stderr_hook = gw.run_hook_checks(cfg, job_dir, nonce, outcome, parsed)
    hook_code = None if outcome.start_failed else gw.hook_status(hooks["code"], hooks_after_ok)
    worker_status, _denied = gw.classify(outcome, parsed, gw.EXPECTED_PERMISSION_MODE, stored_tools,
                                         after["ok"] and agent_ok, (), hook_code)
    if worker_status == "SUCCESS" and stored_tools is not None and \
            sorted(parsed["init_tools"] or []) != sorted(stored_tools):
        worker_status = "INIT_TOOLS_CHANGED"
    new_files = [] if outcome.start_failed else job_new_files(job_dir)
    result = parsed["result"] if isinstance(parsed["result"], dict) else {}
    response = result.get("response") if isinstance(result.get("response"), str) else ""
    status, latch = map_status(worker_status, outcome, response)
    # Whatever the status (TIMEOUT, AUTH, BAD_OUTPUT, NO_RESULT, EXIT_NONZERO included; Judge FAIL fix): a hook
    # record mismatch (same rule as gemini_worker.meta_hook_latch) or a permission mode other than strict (same
    # rule as gemini_worker.meta_latch_reason) latches TOOL_RAN, as do a new job-folder file and a tool output.
    hook_latch = gw.meta_hook_latch({"hooks": hooks, "hooks_after_ok": hooks_after_ok})
    mode = parsed["permission_mode"]
    mode_latch = isinstance(mode, str) and mode != gw.EXPECTED_PERMISSION_MODE
    # gemini-d2fix F5: a changed settings or agent file latches whatever the status (on SUCCESS classify already
    # gives SETTINGS_CHANGED, a TOOL_RAN_CODES member)
    files_ok = bool(after["ok"] and agent_ok)
    if latch not in INTEGRITY_LATCH_STATES and (new_files or "TOOL_OUTPUT" in parsed["tool_kinds"]
                                                or hook_latch or mode_latch or not files_ok):
        status, latch = "TOOL_RAN", "TOOL_RAN"
    if latch is None and swallowed_outcome(outcome):
        latch = "CHECK_FAILED"
    if latch:  # gemini-d2fix F1: the latch is written before any out write (result, meta, DONE)
        add_latch(rt, now, latch)
    meta.update({"status": status, "worker_status": dc.ascii_token(worker_status, 60),
                 "exit_code": outcome.exit_code, "timed_out": outcome.timed_out,
                 "init_model": init_model(outcome.stdout), "init_permission_mode": parsed["permission_mode"],
                 "init_tools": parsed["init_tools"], "integrity_state": outcome.integrity_state,
                 "hook_status": hook_code, "hook_denied_count": hooks.get("trace_count", 0),
                 "hook_denied_names": list(hooks.get("pre_names") or []),
                 "tool_ran": status == "TOOL_RAN", "job_new_files": new_files,
                 "usage": gw._usage_numbers(result.get("usage")), "ended_kst": dc.kst_stamp(rt.clock()),
                 "latched": latch or None, "settings_after_ok": bool(after["ok"]), "agent_after_ok": bool(agent_ok)})
    text = None
    if status == "SUCCESS":
        text = dc.cap_text(response, entry["max_output_chars"])
        meta["result_chars"] = len(text)
        if stored_tools is None:
            dc.write_bytes(rt.state_dir / INIT_TOOLS_FILE,
                           dc.json_bytes({"tools": list(parsed["init_tools"] or []), "kst": meta["ended_kst"]}))
    finish(rt, job_id, meta, text)
    rt.log(now, status, job_id)
    return status


# ---------------------------------------------------------------- daily usage and archive

def integrity_latch(outcome):
    """NOT_LOW or NOT_RESTRICTED when a child's integrity state is one that latches a job child (map_status as it
    is, fed the same code gemini_worker.classify gives for that state), else None (gemini-d2fix F4)."""
    state = getattr(outcome, "integrity_state", None)
    if state not in INTEGRITY_LATCH_STATES:
        return None
    return map_status(state, outcome, "")[1]


def daily_usage(rt, now):
    """agy usage --json once a day, on the same restricted child; any failure is logged and the run goes on. A
    NOT_LOW or NOT_RESTRICTED child latches like a job child; that latch is written outside the broad except, right
    after the child outcome is known and before usage.json and any USAGE_FAILED log (gemini-d2fix judge fix 1)."""
    marker = rt.state_dir / USAGE_DATE_FILE
    today = now.strftime("%Y%m%d")
    outcome = None
    try:
        if marker.exists() and marker.read_text(encoding="ascii").strip() == today:
            return
        dc.write_bytes(marker, today.encode("ascii"))
        job_dir, _tmp, env = gw.prepare_sandbox(rt.cfg, USAGE_SANDBOX, None)
        outcome = gw.run_child(rt.cfg, list(rt.cfg.launcher) + ["usage", "--json"], job_dir, env, b"",
                               USAGE_TIMEOUT_SECONDS)
    except Exception as exc:
        rt.log(now, "USAGE_FAILED", type(exc).__name__)
    if outcome is None:
        return
    latch = integrity_latch(outcome)
    if latch:
        add_latch(rt, now, latch)
    try:
        try:
            usage = json.loads(outcome.stdout.decode("utf-8"))
        except ValueError:
            usage = None
        body = {"schema": "gemini-d2-usage-1", "kst": dc.kst_stamp(now), "ok": isinstance(usage, (dict, list)),
                "integrity_state": outcome.integrity_state, "usage": usage if isinstance(usage, (dict, list)) else None}
        dc.write_bytes(rt.share_out / dc.RUNNER_DIR / dc.USAGE_NAME, dc.json_bytes(body))
    except Exception as exc:
        rt.log(now, "USAGE_FAILED", type(exc).__name__)


def archive_old(rt, now):
    """Out folders with DONE and sandbox job folders older than 7 days move to out\\_archive (best effort)."""
    limit = now - timedelta(days=ARCHIVE_DAYS)
    target = rt.share_out / dc.ARCHIVE_DIR
    try:
        for path in out_job_dirs(rt):
            started = _started(path)
            if (path / dc.DONE_NAME).exists() and started is not None and started < limit:
                target.mkdir(parents=True, exist_ok=True)
                shutil.move(str(path), str(target / path.name))
        jobs = Path(rt.cfg.jobs_dir)
        if jobs.is_dir():
            for path in jobs.iterdir():
                if path.is_dir() and not dc.is_link(path) and path.stat().st_mtime < limit.timestamp():
                    (target / "jobs").mkdir(parents=True, exist_ok=True)
                    shutil.move(str(path), str(target / "jobs" / path.name))
    except OSError as exc:
        rt.log(now, "ARCHIVE_FAILED", type(exc).__name__)


# ---------------------------------------------------------------- one run, preflight, lock

def take_lock(rt, now):
    path = rt.state_dir / LOCK_NAME
    obj = dc.read_json_file(path)
    held = dc.parse_kst_seconds(obj.get("kst")) if obj else None
    if held is not None and now - held < timedelta(minutes=LOCK_MINUTES):
        return False
    dc.write_bytes(path, dc.json_bytes({"kst": dc.kst_stamp(now)}))
    return True


def run_once(rt):
    now = rt.clock()
    write_heartbeat(rt, now, "start", "RUNNING", today=today_count(rt, now))
    if not take_lock(rt, now):
        rt.log(now, "LOCKED")
        write_heartbeat(rt, now, "end", "LOCKED")
        return 0
    state, latches, waiting = "ERROR", [], 0  # stays ERROR when the body raises (Judge R5): main exits 4
    try:
        state, latches, waiting = _run_body(rt, now)
    finally:
        try:
            (rt.state_dir / LOCK_NAME).unlink()
        except OSError:
            pass
        end = rt.clock()
        if state == "ERROR":  # gemini-d2fix F2: carry the latches the failed body may just have set
            latches = error_latches(rt, end)
        write_heartbeat(rt, end, "end", state, latches, waiting, today_count(rt, end))
    return 0


def error_latches(rt, now):
    """Active latches read again for the end heartbeat of a body that raised (an empty list when unreadable)."""
    try:
        _reason, limits = dc.check_limits(dc.read_json_file(rt.bin_dir / dc.LIMITS_NAME), kinds_table(rt), now)
        return active_latches(rt, limits["approved"] if limits else None)
    except Exception:
        return []


def _run_body(rt, now):
    kinds = kinds_table(rt)
    if check_self(rt):
        add_latch(rt, now, "BIN_CHANGED")
    # gemini-d2fix F3: RUNNING-only folders latch CRASHED (and stale ones close) whatever the gates give, so a
    # crash latches once, before any limits approval (latch and close only: nothing is sent here)
    close_stale(rt, now, kinds)
    code, limits, latches = gates(rt, now, kinds)
    waiting = len(in_candidates(rt))
    if code:
        rt.log(now, code, ",".join(latches) if latches else None)
        return code, latches, waiting
    daily_usage(rt, now)
    latches = active_latches(rt, limits["approved"])  # F3 and F4: one recheck after usage, before process
    if latches:
        rt.log(now, "LATCHED", ",".join(latches))
        return "LATCHED", latches, waiting
    if limits["trial_ids"]:
        pending = [trial for trial in limits["trial_ids"] if not (rt.share_out / trial).exists()]
        if not pending:
            rt.log(now, "IDLE", "trials done")
            return "IDLE", latches, waiting
        state = process(rt, now, pending[0], kinds, limits, trial=True)
    else:
        candidates = in_candidates(rt)
        state = "IDLE"
        for job_id in candidates:
            state = process(rt, now, job_id, kinds, limits)
            if state != "KIND_NOT_ENABLED":
                break
        if state == "IDLE":
            rt.log(now, "IDLE")
    archive_old(rt, now)
    _code, _limits, latches = gates_latches_only(rt, limits)
    return state, latches, len(in_candidates(rt))


def gates_latches_only(rt, limits):
    return None, limits, active_latches(rt, limits["approved"] if limits else None)


def preflight(rt):
    """Steps 1 and 2 of one run as result lines (sends nothing, sets no latch)."""
    now = rt.clock()
    out = []
    try:
        kinds = kinds_table(rt)
        out.append("kinds=OK n=%d" % len(kinds))
    except (OSError, ValueError) as exc:
        kinds = {}
        out.append("kinds=FAIL " + dc.ascii_token(str(exc), 40))
    out.append("self=" + (check_self(rt) or "OK"))
    out.append("stop=" + ("STOP" if (rt.share_in / dc.STOP_NAME).exists() else "none"))
    reason, limits = dc.check_limits(dc.read_json_file(rt.bin_dir / dc.LIMITS_NAME), kinds, now)
    out.append("limits=" + (reason or "OK"))
    latches = active_latches(rt, limits["approved"] if limits else None)
    out.append("latches=" + (",".join(latches) if latches else "none"))
    agy = dc.sha256_file(rt.cfg.agy_exe)
    out.append("agy=" + ("MISSING" if agy is None else ("-" if not limits else
                                                        ("OK" if agy == limits["agy_sha256"] else "AGY_CHANGED"))))
    out.append("account=" + (check_account(rt) or "OK"))
    out.append("group=" + check_group(rt))
    out.append("app=" + (check_app(rt) or "OK"))
    out.append("expect=" + (check_expect(rt) or "OK"))
    out.append("daily=%d/%s" % (today_count(rt, now), limits["daily_max"] if limits else "-"))
    out.append("waiting=%d" % len(in_candidates(rt)))
    for line in out:
        print("gemini-d2-preflight " + line)
    rt.log(now, "PREFLIGHT", " ".join(out))
    return 0


def main(argv=None, rt=None):
    parser = argparse.ArgumentParser(description="Gemini dedicated-account runner (gemini-d2).")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--preflight", action="store_true", help="print the checks, send nothing")
    group.add_argument("--login", action="store_true", help="the Gemini account's window, once: interactive login")
    group.add_argument("--setup-low", action="store_true", help="administrator window, once: Low labels")
    args = parser.parse_args(argv)
    rt = rt or Runtime.production()
    try:
        if args.setup_low:
            return gw.run_setup_low(rt.cfg)
        if args.preflight:
            return preflight(rt)
        if args.login:
            if check_account(rt):  # 2nd edition 2a: the login runs as the recorded Gemini account only
                rt.log(rt.clock(), "LOGIN_WRONG_ACCOUNT")
                print("gemini-d2-login WRONG_ACCOUNT")
                return 3
            return gw.run_login(rt.cfg)
        return run_once(rt)
    except Exception as exc:  # fail closed: one ASCII line, nothing sent
        try:
            rt.log(rt.clock(), "RUNNER_EXCEPTION", type(exc).__name__)
        except Exception:
            pass
        return 4


if __name__ == "__main__":
    sys.exit(main())
