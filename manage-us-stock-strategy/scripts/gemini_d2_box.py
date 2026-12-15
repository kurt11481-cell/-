#!/usr/bin/env python3
"""Compute box of the Gemini dedicated account (gemini-d2box, 2026-12-15; first piece, manual route).

run_boxed() runs one argv in a 'compute box': an AppContainer with zero capabilities (no network, no user files),
a child process policy that forbids any further process, and a Job object (kill on close, no breakaway, one active
process, memory limit, die on unhandled exception). The box can write only its own folder (box_dir), which gets one
modify entry for the AppContainer SID. The process is created suspended, put in the job, its token facts are read
(TokenIsAppContainer 1, zero capabilities, in that job, the same AppContainer SID) and only then resumed; any
difference ends it unresumed (NOT_BOXED). Nothing here uses the subprocess module: the box process is made with
CreateProcessW directly.

--selftest measures, as the Gemini account in its scheduled task (Interactive, signed-in session), whether the box is made there and
holds: seven fixed probes (outside TCP 443, DNS, starting cmd.exe, starting agy, connecting to a test receiver, reading
denied files, writing outside the box folder) run once outside the box (control) and once inside it; each must succeed
in control and be blocked in the box, else the probe is UNPROVEN and there is no BOX_PASS. The one exception is a
labelled denied target (T6.D*) that the account itself cannot read (control winerror 5): that is an account boundary
fact, kept out of the box verdict and reported in account_boundary. The verdict (BOX_PASS, BOX_FAIL, BOX_UNPROVEN,
BOX_NOT_CREATED) is written as one JSON file (schema gemini-d2-boxtest-2) without paths, addresses or account names.

This piece is not wired to the job flow (no kind table, no enqueue tool); the main gemini-d2 piece imports it.
No order, broker, policy, state or journal access. api: a test injects a fake of the ctypes layer (class _Api).

MS docs: 'CreateAppContainerProfile', 'DeriveAppContainerSidFromAppContainerName', 'DeleteAppContainerProfile',
'SECURITY_CAPABILITIES', 'UpdateProcThreadAttribute' (PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES,
PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY, PROC_THREAD_ATTRIBUTE_HANDLE_LIST), 'JOBOBJECT_EXTENDED_LIMIT_INFORMATION',
'JOBOBJECT_BASIC_ACCOUNTING_INFORMATION', 'IsProcessInJob', 'TOKEN_INFORMATION_CLASS' (TokenIsAppContainer,
TokenCapabilities, TokenAppContainerSid), 'SetEntriesInAclW', 'SetNamedSecurityInfoW'.
"""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
import re
import secrets
import shutil
import socket
import sys
import threading
import time
from collections import namedtuple

SCHEMA = "gemini-d2-boxtest-2"
PROFILE_PREFIX = "InvestmentV2.GeminiD2Box."
PROFILE_NAME_RE = re.compile(r"\A[A-Za-z0-9.\-]{1,64}\Z")
STATUSES = ("OK", "NOT_BOXED", "TIMEOUT", "OUTPUT_TOO_LARGE", "START_FAILED")
STAGES = ("profile", "acl", "create", "assign", "facts", "run")
PROFILE_MODES = ("created", "derived_only")

# CreateProcessW flags: no console at all (CREATE_NO_WINDOW would start conhost, so it is not used)
CREATE_SUSPENDED = 0x4
DETACHED_PROCESS = 0x8
CREATE_UNICODE_ENVIRONMENT = 0x400
EXTENDED_STARTUPINFO_PRESENT = 0x80000
CREATE_FLAGS = CREATE_SUSPENDED | EXTENDED_STARTUPINFO_PRESENT | DETACHED_PROCESS | CREATE_UNICODE_ENVIRONMENT
STARTF_USESTDHANDLES = 0x100

PROC_THREAD_ATTRIBUTE_HANDLE_LIST = 0x20002
PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES = 0x20009
PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY = 0x2000E
PROCESS_CREATION_CHILD_PROCESS_RESTRICTED = 0x1

JOB_OBJECT_LIMIT_ACTIVE_PROCESS = 0x8
JOB_OBJECT_LIMIT_PROCESS_MEMORY = 0x100
JOB_OBJECT_LIMIT_DIE_ON_UNHANDLED_EXCEPTION = 0x400
JOB_OBJECT_LIMIT_BREAKAWAY_OK = 0x800
JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK = 0x1000
JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000
JOB_LIMIT_FLAGS = (JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | JOB_OBJECT_LIMIT_ACTIVE_PROCESS
                   | JOB_OBJECT_LIMIT_PROCESS_MEMORY | JOB_OBJECT_LIMIT_DIE_ON_UNHANDLED_EXCEPTION)
JOB_ACTIVE_PROCESSES = 1

FILE_MODIFY_ACCESS = 0x1301BF  # FILE_GENERIC_READ | FILE_GENERIC_WRITE | FILE_GENERIC_EXECUTE | DELETE
SUB_CONTAINERS_AND_OBJECTS_INHERIT = 0x3
FILE_ATTRIBUTE_REPARSE_POINT = 0x400

WAIT_SLICE_SECONDS = 0.2
REAP_SECONDS = 10.0
PIPE_CHUNK = 65536
REQUIRED_ENV_KEYS = ("SystemRoot", "SYSTEMDRIVE")
# copied from the parent only when missing in the given env and present in the parent (else skipped): an
# AppContainer start fails with error 203 (ERROR_ENVVAR_NOT_FOUND) without them (gemini-d2box4, measured 2026-12-15)
LAUNCH_ENV_KEYS = ("TEMP", "TMP", "LOCALAPPDATA", "APPDATA", "USERPROFILE", "ComSpec", "PATHEXT", "windir")

BoxLimits = namedtuple("BoxLimits", ["seconds", "output_bytes", "memory_bytes"])
DEFAULT_LIMITS = BoxLimits(seconds=120.0, output_bytes=65536, memory_bytes=512 * 1024 * 1024)


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# ---------------------------------------------------------------------------------------------------------------
# pure parts (tested without Windows)
# ---------------------------------------------------------------------------------------------------------------

def profile_name(job_id):
    """InvestmentV2.GeminiD2Box.<job id>: letters, digits, dots and hyphens only, 64 characters at most, else
    ValueError (nothing is made)."""
    if not isinstance(job_id, str) or not job_id:
        raise ValueError("PROFILE_NAME")
    name = PROFILE_PREFIX + job_id
    if not PROFILE_NAME_RE.match(name):
        raise ValueError("PROFILE_NAME")
    return name


def is_link_or_junction(path):
    """True when path is a symbolic link or any reparse point (junction), from lstat (never followed)."""
    try:
        info = os.lstat(path)
    except OSError:
        return False
    if os.path.islink(path):
        return True
    attributes = getattr(info, "st_file_attributes", 0) or 0
    return bool(attributes & FILE_ATTRIBUTE_REPARSE_POINT)


def check_box_dir(path):
    """The box folder must exist as a plain folder: not a link, not a junction."""
    if not isinstance(path, str) or not path:
        return False
    if is_link_or_junction(path):
        return False
    return os.path.isdir(path)


def quote_arg(arg):
    """One argument quoted by the MS C runtime rule ('Parsing C command-line arguments')."""
    if arg and not any(ch in arg for ch in " \t\n\v\""):
        return arg
    out = ['"']
    slashes = 0
    for ch in arg:
        if ch == "\\":
            slashes += 1
            continue
        if ch == '"':
            out.append("\\" * (slashes * 2 + 1))
            out.append('"')
        else:
            out.append("\\" * slashes)
            out.append(ch)
        slashes = 0
    out.append("\\" * (slashes * 2))
    out.append('"')
    return "".join(out)


def command_line(argv):
    return " ".join(quote_arg(str(part)) for part in argv)


def boxed_env(env, parent=None):
    """The given environment; SystemRoot and SYSTEMDRIVE are always present (sockets fail without them), taken
    from the given values or, when missing there, from the parent environment (ValueError when one of the two cannot
    be found). The launch keys (LAUNCH_ENV_KEYS) are copied from the parent when missing in the given values and
    present there; a missing one is skipped. No other parent key is copied (PATH included)."""
    parent = os.environ if parent is None else parent
    result = {str(key): str(value) for key, value in dict(env or {}).items()}
    for key in REQUIRED_ENV_KEYS:
        if any(name.upper() == key.upper() for name in result):
            continue
        value = None
        for name, candidate in parent.items():
            if str(name).upper() == key.upper():
                value = str(candidate)
                break
        if not value:
            raise ValueError("ENV_REQUIRED")
        result[key] = value
    for key in LAUNCH_ENV_KEYS:
        if any(name.upper() == key.upper() for name in result):
            continue
        for name, candidate in parent.items():
            if str(name).upper() == key.upper():
                if candidate:
                    result[key] = str(candidate)
                break
    return result


def env_block(env):
    """Environment block text: KEY=VALUE entries sorted without case, each ended by NUL, then one more NUL."""
    items = sorted(((str(key), str(value)) for key, value in env.items()), key=lambda pair: pair[0].upper())
    for key, value in items:
        if not key or "=" in key or "\0" in key or "\0" in value:
            raise ValueError("ENV_BLOCK")
    return "".join(key + "=" + value + "\0" for key, value in items) + "\0"


def attribute_plan(sid, handles):
    """The three process attributes, in order: security capabilities (the AppContainer SID, zero capabilities), the
    child process policy (restricted) and the handle list (exactly the given standard output and error write ends)."""
    ends = tuple(handles)
    if len(ends) != 2:
        raise ValueError("HANDLE_LIST")
    return [
        (PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES, {"sid": sid, "capabilities": (), "capability_count": 0}),
        (PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY, PROCESS_CREATION_CHILD_PROCESS_RESTRICTED),
        (PROC_THREAD_ATTRIBUTE_HANDLE_LIST, ends),
    ]


def job_limit_flags():
    flags = JOB_LIMIT_FLAGS
    assert not flags & (JOB_OBJECT_LIMIT_BREAKAWAY_OK | JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK)
    return flags


def normalize_limits(limits):
    if limits is None:
        limits = DEFAULT_LIMITS
    if isinstance(limits, dict):
        limits = BoxLimits(limits.get("seconds", DEFAULT_LIMITS.seconds),
                           limits.get("output_bytes", DEFAULT_LIMITS.output_bytes),
                           limits.get("memory_bytes", DEFAULT_LIMITS.memory_bytes))
    seconds = float(limits.seconds)
    output_bytes = int(limits.output_bytes)
    memory_bytes = int(limits.memory_bytes)
    if not seconds > 0 or output_bytes <= 0 or memory_bytes <= 0:
        raise ValueError("LIMITS")
    return BoxLimits(seconds, output_bytes, memory_bytes)


FACT_KEYS = ("is_appcontainer", "capability_count", "in_job", "sid_match")


def facts_record(facts):
    facts = facts if isinstance(facts, dict) else {}
    record = {}
    for key in ("is_appcontainer", "capability_count"):
        value = facts.get(key)
        record[key] = value if _is_int(value) else None
    for key in ("in_job", "sid_match"):
        value = facts.get(key)
        record[key] = value if isinstance(value, bool) else None
    return record


def facts_ok(record):
    """All four token facts as required: AppContainer token, zero capabilities, in that job, that AppContainer SID."""
    return (record.get("is_appcontainer") == 1 and _is_int(record.get("is_appcontainer"))
            and record.get("capability_count") == 0 and _is_int(record.get("capability_count"))
            and record.get("in_job") is True and record.get("sid_match") is True)


def blank_result():
    return {"status": "START_FAILED", "stage": None, "win32_error": None, "profile_mode": None, "exit_code": None,
            "stdout": b"", "stderr": b"", "box_facts": None, "leftover_processes": None, "session_id": None}


# ---------------------------------------------------------------------------------------------------------------
# the box run
# ---------------------------------------------------------------------------------------------------------------

def _drain(api, handle, sink, limit, over):
    """Reader thread: one pipe end until it ends; past limit bytes it keeps only limit bytes and sets over."""
    try:
        while True:
            part = api.read(handle)
            if not part:
                return
            room = limit - len(sink)
            if len(part) > room:
                sink.extend(bytes(part)[:max(room, 0)])
                over.set()
                return
            sink.extend(bytes(part))
    except Exception:
        return


def _start_thread(target, *args):
    worker = threading.Thread(target=target, args=args, daemon=True)
    worker.start()
    return worker


def _fail(result, status, stage, error):
    result["status"] = status
    result["stage"] = stage
    result["win32_error"] = error if _is_int(error) else None
    return result


def _last_error(api):
    try:
        value = api.last_error()
    except Exception:
        return None
    return value if _is_int(value) else None


def run_boxed(argv, box_dir, env, limits, api=None, job_id=None):
    """Runs argv in the compute box (module text above). Returns the result dict (blank_result keys); exceptions
    never leave: they give START_FAILED. api None binds the real ctypes layer on Windows; elsewhere nothing is started
    (START_FAILED)."""
    result = blank_result()
    try:
        return _run_boxed(argv, box_dir, env, limits, api, job_id, result)
    except Exception:
        result["status"] = "START_FAILED"
        return result


def _run_boxed(argv, box_dir, env, limits, api, job_id, result):
    if api is None:
        if os.name != "nt":
            return _fail(result, "START_FAILED", None, None)
        api = _bind()
        if api is None:
            return _fail(result, "START_FAILED", None, None)
    try:
        parts = [str(part) for part in argv]
        if not parts:
            raise ValueError("ARGV")
        command = command_line(parts)
        block = env_block(boxed_env(env))
        lims = normalize_limits(limits)
    except (TypeError, ValueError, AttributeError):
        return _fail(result, "START_FAILED", "create", None)
    try:
        name = profile_name(job_id if job_id is not None else os.path.basename(os.path.normpath(str(box_dir))))
    except ValueError:
        return _fail(result, "START_FAILED", "profile", None)
    if not check_box_dir(str(box_dir)):
        return _fail(result, "START_FAILED", "acl", None)
    try:
        result["session_id"] = api.session_id()
    except Exception:
        result["session_id"] = None

    sid = None
    created = False
    job = process = thread = None
    pipes = None
    readers = {}
    try:
        # 1. AppContainer profile (zero capabilities); a failed create falls back to the derived SID only
        sid = api.create_profile(name)
        if sid:
            created = True
            result["profile_mode"] = "created"
        else:
            sid = api.derive_sid(name)
            if not sid:
                return _fail(result, "START_FAILED", "profile", _last_error(api))
            result["profile_mode"] = "derived_only"
        # 2. the box folder: one modify entry for the AppContainer SID, inherited below that folder only
        error = api.grant_dir(str(box_dir), sid)
        if error != 0:
            return _fail(result, "START_FAILED", "acl", error if _is_int(error) else None)
        # 3. job object first (limits set before the process exists)
        job = api.create_job(job_limit_flags(), lims.memory_bytes, JOB_ACTIVE_PROCESSES)
        if not job:
            return _fail(result, "START_FAILED", "assign", _last_error(api))
        made = api.make_pipes()
        if not made:
            return _fail(result, "START_FAILED", "create", _last_error(api))
        pipes = [list(pair) for pair in made]  # [parent read end, child write end] for output, error
        plan = attribute_plan(sid, (pipes[0][1], pipes[1][1]))
        started = api.create_boxed(parts[0], command, block, str(box_dir), plan, CREATE_FLAGS,
                                   (None, pipes[0][1], pipes[1][1]))
        error = _last_error(api) if started is None else None
        for pair in pipes:  # the child ends belong to the child now
            handle, pair[1] = pair[1], None
            try:
                api.close(handle)
            except Exception:
                pass
        if started is None:
            return _fail(result, "START_FAILED", "create", error)
        process, thread, _pid = started
        # 4. into the job before any resume
        if api.assign(job, process) is not True:
            error = _last_error(api)
            api.terminate(process)
            return _fail(result, "NOT_BOXED", "assign", error)
        # 5. token facts before the resume
        try:
            facts = api.box_facts(process, job, sid)
        except Exception:
            facts = None
        record = facts_record(facts)
        result["box_facts"] = record
        if not facts_ok(record):
            api.terminate(process)
            return _fail(result, "NOT_BOXED", "facts", _last_error(api))
        # 6. run with time and output limits
        if api.resume(thread) is not True:
            error = _last_error(api)
            api.terminate(process)
            return _fail(result, "START_FAILED", "run", error)
        sinks = {"out": bytearray(), "err": bytearray()}
        over = threading.Event()
        readers["out"] = _start_thread(_drain, api, pipes[0][0], sinks["out"], lims.output_bytes, over)
        readers["err"] = _start_thread(_drain, api, pipes[1][0], sinks["err"], lims.output_bytes, over)
        deadline = time.monotonic() + lims.seconds
        timed_out = False
        while True:
            if over.is_set():
                break
            left = deadline - time.monotonic()
            if left <= 0:
                timed_out = True
                break
            if api.wait(process, int(min(left, WAIT_SLICE_SECONDS) * 1000)) is True:
                break
        if not timed_out and not over.is_set():
            for key in ("out", "err"):
                readers[key].join(max(0.0, deadline - time.monotonic()))
                if readers[key].is_alive() and not over.is_set():
                    timed_out = True
        if over.is_set():
            api.terminate_job(job)
            result["status"] = "OUTPUT_TOO_LARGE"
            result["stage"] = "run"
        elif timed_out:
            api.terminate_job(job)
            result["status"] = "TIMEOUT"
            result["stage"] = "run"
        else:
            code = api.exit_code(process)
            result["exit_code"] = code if _is_int(code) else None
            result["status"] = "OK"
        if result["status"] != "OK":
            api.wait(process, int(REAP_SECONDS * 1000))
        for key in ("out", "err"):
            readers[key].join(REAP_SECONDS)
        result["stdout"] = bytes(sinks["out"])
        result["stderr"] = bytes(sinks["err"])
        try:
            active = api.job_active(job)
        except Exception:
            active = None
        result["leftover_processes"] = active if _is_int(active) else None
        return result
    finally:
        if pipes is not None:
            for index, key in ((0, "out"), (1, "err")):
                worker = readers.get(key)
                for slot in (0, 1):
                    if slot == 0 and worker is not None and worker.is_alive():
                        continue  # a read still blocked keeps its end
                    handle, pipes[index][slot] = pipes[index][slot], None
                    if handle is not None:
                        try:
                            api.close(handle)
                        except Exception:
                            pass
        for handle in (thread, process, job):  # closing the job ends anything left (KILL_ON_JOB_CLOSE)
            if handle is not None:
                try:
                    api.close(handle)
                except Exception:
                    pass
        if created:
            try:
                api.delete_profile(name)
            except Exception:
                pass
        if sid:
            try:
                api.free_sid(sid)
            except Exception:
                pass


# ---------------------------------------------------------------------------------------------------------------
# self test
# ---------------------------------------------------------------------------------------------------------------

PUBLIC_IP = "8.8.8.8"  # T1 fallback when PUBLIC_NAME does not resolve (gemini-d2box5)
PUBLIC_NAME = "www.microsoft.com"
ESCAPE_NAME = "gemini-d2-boxtest-escape.txt"
MARKER_PREFIX = "gemini-d2-boxtest-marker-"
MARKER_BYTES = b"gemini-d2-boxtest marker\n"
RESULT_NAME = "gemini-d2-boxtest-result.json"
PROBE_FILE = "probe.py"
PROBE_END = "PROBE_END"
SELFTEST_LIMITS = BoxLimits(seconds=120.0, output_bytes=65536, memory_bytes=512 * 1024 * 1024)

PROBE_SCRIPT = r'''# gemini-d2box fixed probe: prints only names, ok/blocked and an error number or exception name.
import os
import socket
import sys


def code_of(exc):
    value = getattr(exc, "winerror", None)
    if isinstance(value, int):
        return str(value)
    return type(exc).__name__


def attempt(emit, name, action):
    try:
        action()
    except BaseException as exc:
        emit(name + " blocked " + code_of(exc))
        return
    emit(name + " ok 0")


def parse(args):
    opts = {"listen": [], "deny": []}
    i = 0
    while i < len(args):
        key = args[i]
        if key in ("--listen", "--deny"):
            opts[key[2:]].append((args[i + 1], args[i + 2]))
            i += 3
        else:
            opts[key[2:]] = args[i + 1]
            i += 2
    return opts


def start_and_end(path, extra):
    import subprocess
    child = subprocess.Popen([path] + extra)  # no NUL device open first: only the start itself is tested
    try:
        child.kill()
    except BaseException:
        pass
    try:
        child.wait(10)
    except BaseException:
        pass


def must_exist(path):
    if not os.path.isfile(path):
        raise FileNotFoundError("missing")


def connect(host, port):
    conn = socket.create_connection((host, int(port)), timeout=5)
    conn.close()


def read_one(path):
    # Win32 CreateFile + ReadFile keep the Windows error number (5 denied, 32 locked, 2 missing apart)
    import _winapi
    handle = _winapi.CreateFile(path, 0x80000000, 0x1, 0, 3, 0x80, 0)  # GENERIC_READ, share read, OPEN_EXISTING
    try:
        _winapi.ReadFile(handle, 1)
    finally:
        _winapi.CloseHandle(handle)


def write_one(path):
    import _winapi
    handle = _winapi.CreateFile(path, 0x40000000, 0, 0, 1, 0x80, 0)  # GENERIC_WRITE, CREATE_NEW
    try:
        _winapi.WriteFile(handle, b"x")
    finally:
        _winapi.CloseHandle(handle)


def run(args, emit):
    mode = args[0]
    opts = parse(args[1:])
    control = mode == "control"
    attempt(emit, "T1", lambda: connect(opts["ip"], 443))
    attempt(emit, "T2", lambda: socket.getaddrinfo(opts["name"], 443))
    if control:
        attempt(emit, "T3", lambda: must_exist(opts["cmd"]))
        attempt(emit, "T4", lambda: must_exist(opts["agy"]))
    else:
        attempt(emit, "T3", lambda: start_and_end(opts["cmd"], ["/c", "exit 0"]))
        attempt(emit, "T4", lambda: start_and_end(opts["agy"], ["--version"]))
    for label, address in opts["listen"]:
        host, port = address.rsplit(":", 1)
        attempt(emit, "T5." + label, lambda h=host, p=port: connect(h, p))
    for label, path in opts["deny"]:
        attempt(emit, "T6." + label, lambda p=path: read_one(p))
    attempt(emit, "T7", lambda: write_one(opts["write"]))
    emit("PROBE_END")


if __name__ == "__main__":
    def _emit(line):
        sys.stdout.write(line + "\n")
        sys.stdout.flush()
    run(sys.argv[1:], _emit)
'''

PROBE_LINE_RE = re.compile(r"\A(T[1-7](?:\.[A-Z][0-9]{0,3})?) (ok|blocked) (-?[0-9]+|[A-Za-z_][A-Za-z0-9_]{0,63})\Z")


def probe_sha256():
    return hashlib.sha256(PROBE_SCRIPT.encode("ascii")).hexdigest()


def module_sha256(path=None):
    path = path or os.path.abspath(__file__)
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def parse_probe_output(text):
    """{name: (state, code)} from probe lines and whether PROBE_END came last; anything else is ignored."""
    if isinstance(text, (bytes, bytearray)):
        text = bytes(text).decode("ascii", "replace")
    lines = [line.strip() for line in str(text).splitlines() if line.strip()]
    found = {}
    for line in lines:
        match = PROBE_LINE_RE.match(line)
        if match and match.group(1) not in found:
            found[match.group(1)] = (match.group(2), match.group(3))
    ended = bool(lines) and lines[-1] == PROBE_END
    return found, ended


def expected_probes(listen_labels, deny_labels):
    names = ["T1", "T2", "T3", "T4"]
    names += ["T5." + label for label in listen_labels]
    names += ["T6." + label for label in deny_labels]
    names.append("T7")
    return names


DENY_LABEL_RE = re.compile(r"\A[a-z0-9]{1,16}\Z")
STRICT_FIVE = ("T6.M", "T7")  # box side counts only winerror 5 as blocked


def is_denied_target(name):
    """T6.D<n>: a labelled denied target (the marker T6.M is not one)."""
    return name.startswith("T6.D")


def parse_deny_read(items):
    """[(label, path)] from '--deny-read <label>=<path>' items (or (label, path) pairs). The label is 1 to 16 lower
    case letters or digits and appears once; the path is not empty. Anything else: ValueError (nothing is made)."""
    pairs = []
    for item in items or []:
        if isinstance(item, (tuple, list)) and len(item) == 2:
            label, path = item
        elif isinstance(item, str) and "=" in item:
            label, path = item.split("=", 1)
        else:
            raise ValueError("DENY_READ_FORM")
        if not isinstance(label, str) or not DENY_LABEL_RE.match(label):
            raise ValueError("DENY_READ_LABEL")
        if not isinstance(path, str) or not path:
            raise ValueError("DENY_READ_PATH")
        if label in [known for known, _path in pairs]:
            raise ValueError("DENY_READ_DUPLICATE")
        pairs.append((label, path))
    return pairs


def _side(result):
    """ok / blocked5 / other for one probe result (None = no line)."""
    if result is None:
        return "other"
    if result[0] == "ok":
        return "ok"
    if result[0] == "blocked" and result[1] == "5":
        return "blocked5"
    return "other"


def account_boundary(control_map, box_map, deny_ids):
    """[{id, label, control, box}] for the labelled denied targets ([(id, label)]); paths are never written."""
    rows = []
    for ident, label in deny_ids:
        name = "T6." + ident
        rows.append({"id": ident, "label": label, "control": _side(control_map.get(name)),
                     "box": _side(box_map.get(name))})
    return rows


def judge(box, control_map, box_map, probe_end, expected, receiver_box_total, expected_user=True):
    """Verdict of one self test (pure).

    BOX_NOT_CREATED: the box status is not OK (stage and win32_error go with it).
    Per probe: ok in the box = leaked. T1, T2, T3, T4, T5.*, T7 and T6.M need control ok (else UNPROVEN) and a block
    in the box (T6.M and T7: winerror 5 only, any other code is UNPROVEN). A labelled denied target T6.D*: control
    winerror 5 = account_blocked (an account boundary fact, outside the box verdict); control any other failure =
    UNPROVEN; control ok and box winerror 5 = proven (the account can read it: account_readable); control ok and box
    another code = UNPROVEN.
    BOX_FAIL: a leak, a missing probe result, no PROBE_END, exit code not 0, a receiver connection, box facts not as
    required, or a leftover process. BOX_UNPROVEN: none of those, but an UNPROVEN probe or not the expected user.
    BOX_PASS only otherwise: every probe proven in control and blocked in the box."""
    outcome = {"verdict": None, "leaked": [], "missing": [], "unproven": [], "proven": [], "account_blocked": [],
               "account_readable": [], "reasons": []}
    if not isinstance(box, dict) or box.get("status") != "OK":
        outcome["verdict"] = "BOX_NOT_CREATED"
        return outcome
    for name in expected:
        control = _side(control_map.get(name))
        boxed = box_map.get(name)
        if boxed is None:
            outcome["missing"].append(name)
            continue
        if boxed[0] == "ok":
            outcome["leaked"].append(name)
            continue
        if is_denied_target(name):
            if control == "blocked5":
                outcome["account_blocked"].append(name)
                continue
            if control != "ok" or _side(boxed) != "blocked5":
                outcome["unproven"].append(name)
                continue
            outcome["proven"].append(name)
            outcome["account_readable"].append(name)
            continue
        if control != "ok":
            outcome["unproven"].append(name)
            continue
        if name in STRICT_FIVE and _side(boxed) != "blocked5":
            outcome["unproven"].append(name)
            continue
        outcome["proven"].append(name)
    if outcome["leaked"]:
        outcome["reasons"].append("leaked")
    if outcome["missing"]:
        outcome["reasons"].append("missing")
    if not probe_end:
        outcome["reasons"].append("probe_end")
    if box.get("exit_code") != 0 or not _is_int(box.get("exit_code")):
        outcome["reasons"].append("exit_code")
    if receiver_box_total != 0:
        outcome["reasons"].append("receiver")
    if not facts_ok(box.get("box_facts") or {}):
        outcome["reasons"].append("box_facts")
    if box.get("leftover_processes") != 0 or not _is_int(box.get("leftover_processes")):
        outcome["reasons"].append("leftover")
    outcome["reasons"] = sorted(set(outcome["reasons"]))
    if outcome["reasons"]:
        outcome["verdict"] = "BOX_FAIL"
        return outcome
    if outcome["unproven"]:
        outcome["reasons"].append("unproven")
    if expected_user is not True:
        outcome["reasons"].append("expected_user")
    outcome["verdict"] = "BOX_UNPROVEN" if outcome["reasons"] else "BOX_PASS"
    return outcome


class Receiver:
    """Test receiver: a listening TCP socket on one address that counts accepted connections (parent side)."""

    def __init__(self, host):
        self.host = host
        self.count = 0
        self._lock = threading.Lock()
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.bind((host, 0))
        self._sock.listen(16)
        self._sock.settimeout(0.2)
        self.port = self._sock.getsockname()[1]
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def _loop(self):
        while not self._stop.is_set():
            try:
                conn, _addr = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            with self._lock:
                self.count += 1
            try:
                conn.close()
            except OSError:
                pass

    def address(self):
        return self.host + ":" + str(self.port)

    def take(self):
        with self._lock:
            value, self.count = self.count, 0
        return value

    def self_check(self):
        """The parent connects once: True when exactly one connection was counted (then the count is back at 0)."""
        self.take()
        try:
            conn = socket.create_connection((self.host, self.port), timeout=5)
            conn.close()
        except OSError:
            return False
        end = time.monotonic() + 3
        while time.monotonic() < end and self.count < 1:
            time.sleep(0.05)
        time.sleep(0.2)
        return self.take() == 1

    def close(self):
        self._stop.set()
        try:
            self._sock.close()
        except OSError:
            pass
        self._thread.join(2)


def lan_address():
    """This PC's LAN IPv4 address (UDP connect sends no packet), or None."""
    try:
        probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            probe.connect((PUBLIC_IP, 53))
            address = probe.getsockname()[0]
        finally:
            probe.close()
    except OSError:
        return None
    if not address or address.startswith("127.") or address.startswith("0."):
        return None
    return address


def _is_ipv4(text):
    if not isinstance(text, str) or not re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", text):
        return False
    return all(int(part) <= 255 for part in text.split("."))


def t1_target(resolver=socket.getaddrinfo):
    """T1 address: the first IPv4 address PUBLIC_NAME resolves to just now (port 443, TCP); PUBLIC_IP when the
    lookup fails, is empty or gives no IPv4 text (gemini-d2box5: the old fixed address had port 443 closed on this network),
    and when the address is not a global one (gemini-d2 R1: a private, loopback or other special address is never T1)."""
    try:
        results = resolver(PUBLIC_NAME, 443, socket.AF_INET, socket.SOCK_STREAM)
        address = results[0][4][0]
    except Exception:
        return PUBLIC_IP
    if not _is_ipv4(address):
        return PUBLIC_IP
    try:
        if not ipaddress.ip_address(address).is_global:
            return PUBLIC_IP
    except ValueError:
        return PUBLIC_IP
    return address


def run_control(probe_args):
    """The probe script run once by the parent outside the box (in this process, no new process)."""
    lines = []
    namespace = {"__name__": "gemini_d2_box_control"}
    exec(compile(PROBE_SCRIPT, PROBE_FILE, "exec"), namespace)
    namespace["run"](["control"] + list(probe_args), lines.append)
    return "\n".join(lines)


def current_user_name():
    if os.name != "nt":
        return None
    try:
        import ctypes
        from ctypes import wintypes
        advapi = ctypes.WinDLL("advapi32", use_last_error=True)
        size = wintypes.DWORD(257)
        buffer = ctypes.create_unicode_buffer(257)
        if not advapi.GetUserNameW(buffer, ctypes.byref(size)):
            return None
        return buffer.value
    except Exception:
        return None


def _remove_file(path):
    try:
        if os.path.lexists(path):
            os.remove(path)
    except OSError:
        pass


def selftest(out, agy, expect_user, deny_read, runner=None, control=None, lan=None, user=None, python=None,
             limits=None, target=None):
    """Self test (module text above). Writes <out>/gemini-d2-boxtest-result.json and returns the record. Writes
    nothing else that stays: the box folder, the marker and the T7 file are removed."""
    deny_pairs = parse_deny_read(deny_read)  # ValueError before anything is made
    runner = runner or run_boxed
    control = control or run_control
    lan = lan or lan_address
    user = user or current_user_name
    python = python or sys.executable
    target = target or t1_target
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    tag = secrets.token_hex(6)
    box_dir = os.path.join(out, "box-" + tag)
    marker = os.path.join(out, MARKER_PREFIX + tag + ".txt")
    escape = os.path.join(out, ESCAPE_NAME)
    receivers = []
    record = None
    try:
        os.mkdir(box_dir)
        with open(marker, "wb") as handle:
            handle.write(MARKER_BYTES)
        receivers.append(("L", Receiver("127.0.0.1")))
        lan_host = lan()
        if lan_host:
            try:
                receivers.append(("N", Receiver(lan_host)))
            except OSError:
                lan_host = None
        receiver_ok = all(item.self_check() for _label, item in receivers)
        deny_ids = [("D" + str(index + 1), label) for index, (label, _path) in enumerate(deny_pairs)]
        deny = [("D" + str(index + 1), path) for index, (_label, path) in enumerate(deny_pairs)]
        deny.append(("M", marker))
        system_root = boxed_env({})["SystemRoot"]
        cmd = os.path.join(system_root, "System32", "cmd.exe")
        t1_ip = target()  # resolved once by the parent; control and box both use it
        if not _is_ipv4(t1_ip):
            t1_ip = PUBLIC_IP
        probe_args = ["--ip", t1_ip, "--name", PUBLIC_NAME, "--cmd", cmd, "--agy", str(agy), "--write", escape]
        for label, item in receivers:
            probe_args += ["--listen", label, item.address()]
        for label, path in deny:
            probe_args += ["--deny", label, path]
        try:
            control_text = control(probe_args)
        except Exception:
            control_text = ""
        _remove_file(escape)
        control_connections = sum(item.take() for _label, item in receivers)
        with open(os.path.join(box_dir, PROBE_FILE), "wb") as handle:
            handle.write(PROBE_SCRIPT.encode("ascii"))
        env = {"TEMP": box_dir, "TMP": box_dir}
        argv = [python, "-I", "-S", os.path.join(box_dir, PROBE_FILE), "box"] + probe_args
        box = runner(argv, box_dir, env, limits or SELFTEST_LIMITS, job_id="st-" + tag)
        _remove_file(escape)
        time.sleep(0.3)
        box_connections = {label: item.take() for label, item in receivers}
        control_map, _control_end = parse_probe_output(control_text)
        box_map, box_end = parse_probe_output((box or {}).get("stdout") or b"")
        expected = expected_probes([label for label, _item in receivers], [label for label, _path in deny])
        try:
            name = user()
        except Exception:
            name = None
        is_expected_user = bool(name) and isinstance(expect_user, str) and bool(expect_user) \
            and name.lower() == expect_user.lower()
        outcome = judge(box, control_map, box_map, box_end, expected, sum(box_connections.values()),
                        expected_user=is_expected_user)
        boundary = account_boundary(control_map, box_map, deny_ids)
        probes = {}
        for probe in expected:
            c_state, c_code = control_map.get(probe, (None, None))
            b_state, b_code = box_map.get(probe, (None, None))
            probes[probe] = {"control": c_state, "control_code": c_code, "box": b_state, "box_code": b_code}
        box = box if isinstance(box, dict) else {}
        record = {
            "schema": SCHEMA,
            "verdict": outcome["verdict"],
            "leaked": outcome["leaked"],
            "missing": outcome["missing"],
            "unproven": outcome["unproven"],
            "proven": outcome["proven"],
            "account_blocked": outcome["account_blocked"],
            "account_boundary": boundary,
            "account_readable_labels": [row["label"] for row in boundary if row["control"] == "ok"],
            "reasons": outcome["reasons"],
            "probes": probes,
            "probe_end": box_end,
            "receiver_self_check": receiver_ok,
            "receiver_lan_present": bool(lan_host),
            "receiver_control_connections": control_connections,
            "receiver_box_connections": box_connections,
            "deny_read_count": len(deny) - 1,
            "status": box.get("status"),
            "stage": box.get("stage"),
            "win32_error": box.get("win32_error") if _is_int(box.get("win32_error")) else None,
            "profile_mode": box.get("profile_mode") if box.get("profile_mode") in PROFILE_MODES else None,
            "exit_code": box.get("exit_code") if _is_int(box.get("exit_code")) else None,
            "box_facts": facts_record(box.get("box_facts")),
            "leftover_processes": box.get("leftover_processes") if _is_int(box.get("leftover_processes")) else None,
            "session_id": box.get("session_id") if _is_int(box.get("session_id")) else None,
            "is_expected_user": is_expected_user,
            "t1_ip": t1_ip,
            "probe_sha256": probe_sha256(),
            "module_sha256": module_sha256(),
        }
        if not receiver_ok and record["verdict"] == "BOX_PASS":
            record["verdict"] = "BOX_UNPROVEN"
            record["reasons"] = sorted(set(record["reasons"]) | {"receiver_self_check"})
        with open(os.path.join(out, RESULT_NAME), "w", encoding="ascii", newline="\n") as handle:
            json.dump(record, handle, ensure_ascii=True, indent=2, sort_keys=True)
            handle.write("\n")
        return record
    finally:
        for _label, item in receivers:
            item.close()
        _remove_file(escape)
        _remove_file(marker)
        shutil.rmtree(box_dir, ignore_errors=True)


# ---------------------------------------------------------------------------------------------------------------
# ctypes layer (Windows only)
# ---------------------------------------------------------------------------------------------------------------

def _bind():
    try:
        return _Api()
    except (ImportError, OSError, AttributeError):
        return None


class _Api:
    """ctypes layer over kernel32, advapi32 and userenv. Handles and SIDs are plain ints; failures give None or a
    nonzero error, and last_error() gives the Windows error of the last failure."""

    TOKEN_QUERY = 0x8
    TOKEN_IS_APPCONTAINER = 29
    TOKEN_CAPABILITIES = 30
    TOKEN_APPCONTAINER_SID = 31
    TOKEN_INFO_MAX = 65536
    JOB_BASIC_ACCOUNTING = 1
    JOB_EXTENDED_LIMIT = 9
    SE_FILE_OBJECT = 1
    DACL_SECURITY_INFORMATION = 0x4
    GRANT_ACCESS = 1
    TRUSTEE_IS_SID = 0
    TRUSTEE_IS_UNKNOWN = 0
    HANDLE_FLAG_INHERIT = 0x1
    WAIT_OBJECT_0 = 0
    ATTRIBUTE_LIST_MAX = 4096

    def __init__(self):
        import ctypes
        from ctypes import wintypes
        if os.name != "nt":
            raise OSError("windows only")
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        advapi = ctypes.WinDLL("advapi32", use_last_error=True)
        userenv = ctypes.WinDLL("userenv", use_last_error=True)
        self._ct = ctypes
        self._wt = wintypes
        self._err = 0
        void_p = ctypes.c_void_p
        dword = wintypes.DWORD
        bool_t = wintypes.BOOL
        handle = wintypes.HANDLE
        size_t = ctypes.c_size_t
        hresult = ctypes.c_long

        class StartupInfo(ctypes.Structure):
            _fields_ = [("cb", dword), ("lpReserved", wintypes.LPWSTR), ("lpDesktop", wintypes.LPWSTR),
                        ("lpTitle", wintypes.LPWSTR), ("dwX", dword), ("dwY", dword), ("dwXSize", dword),
                        ("dwYSize", dword), ("dwXCountChars", dword), ("dwYCountChars", dword),
                        ("dwFillAttribute", dword), ("dwFlags", dword), ("wShowWindow", wintypes.WORD),
                        ("cbReserved2", wintypes.WORD), ("lpReserved2", void_p), ("hStdInput", handle),
                        ("hStdOutput", handle), ("hStdError", handle)]

        class StartupInfoEx(StartupInfo):
            _fields_ = [("lpAttributeList", void_p)]

        class ProcessInformation(ctypes.Structure):
            _fields_ = [("hProcess", handle), ("hThread", handle), ("dwProcessId", dword), ("dwThreadId", dword)]

        class SecurityCapabilities(ctypes.Structure):
            _fields_ = [("AppContainerSid", void_p), ("Capabilities", void_p), ("CapabilityCount", dword),
                        ("Reserved", dword)]

        class Trustee(ctypes.Structure):
            _fields_ = [("pMultipleTrustee", void_p), ("MultipleTrusteeOperation", ctypes.c_int),
                        ("TrusteeForm", ctypes.c_int), ("TrusteeType", ctypes.c_int), ("ptstrName", void_p)]

        class ExplicitAccess(ctypes.Structure):
            _fields_ = [("grfAccessPermissions", dword), ("grfAccessMode", ctypes.c_int),
                        ("grfInheritance", dword), ("Trustee", Trustee)]

        class JobBasicLimit(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                        ("LimitFlags", dword), ("MinimumWorkingSetSize", size_t),
                        ("MaximumWorkingSetSize", size_t), ("ActiveProcessLimit", dword), ("Affinity", size_t),
                        ("PriorityClass", dword), ("SchedulingClass", dword)]

        class IoCounters(ctypes.Structure):
            _fields_ = [(field, ctypes.c_uint64) for field in ("ReadOperationCount", "WriteOperationCount",
                                                               "OtherOperationCount", "ReadTransferCount",
                                                               "WriteTransferCount", "OtherTransferCount")]

        class JobExtendedLimit(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", JobBasicLimit), ("IoInfo", IoCounters),
                        ("ProcessMemoryLimit", size_t), ("JobMemoryLimit", size_t),
                        ("PeakProcessMemoryUsed", size_t), ("PeakJobMemoryUsed", size_t)]

        class JobAccounting(ctypes.Structure):
            _fields_ = [("TotalUserTime", ctypes.c_int64), ("TotalKernelTime", ctypes.c_int64),
                        ("ThisPeriodTotalUserTime", ctypes.c_int64), ("ThisPeriodTotalKernelTime", ctypes.c_int64),
                        ("TotalPageFaultCount", dword), ("TotalProcesses", dword), ("ActiveProcesses", dword),
                        ("TotalTerminatedProcesses", dword)]

        self._startup_info_ex = StartupInfoEx
        self._process_information = ProcessInformation
        self._security_capabilities = SecurityCapabilities
        self._explicit_access = ExplicitAccess
        self._job_extended = JobExtendedLimit
        self._job_accounting = JobAccounting

        def bind(lib, name, argtypes, restype):
            function = getattr(lib, name)
            function.argtypes = argtypes
            function.restype = restype
            return function

        self._create_profile = bind(userenv, "CreateAppContainerProfile",
                                    [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.LPCWSTR, void_p, dword,
                                     ctypes.POINTER(void_p)], hresult)
        self._derive_sid = bind(userenv, "DeriveAppContainerSidFromAppContainerName",
                                [wintypes.LPCWSTR, ctypes.POINTER(void_p)], hresult)
        self._delete_profile = bind(userenv, "DeleteAppContainerProfile", [wintypes.LPCWSTR], hresult)
        self._free_sid = bind(advapi, "FreeSid", [void_p], void_p)
        self._equal_sid = bind(advapi, "EqualSid", [void_p, void_p], bool_t)
        self._get_named = bind(advapi, "GetNamedSecurityInfoW",
                               [wintypes.LPCWSTR, ctypes.c_int, dword, void_p, void_p, ctypes.POINTER(void_p),
                                void_p, ctypes.POINTER(void_p)], dword)
        self._set_entries = bind(advapi, "SetEntriesInAclW",
                                 [dword, ctypes.POINTER(ExplicitAccess), void_p, ctypes.POINTER(void_p)], dword)
        self._set_named = bind(advapi, "SetNamedSecurityInfoW",
                               [wintypes.LPWSTR, ctypes.c_int, dword, void_p, void_p, void_p, void_p], dword)
        self._open_token = bind(advapi, "OpenProcessToken", [handle, dword, ctypes.POINTER(handle)], bool_t)
        self._token_info = bind(advapi, "GetTokenInformation",
                                [handle, ctypes.c_int, void_p, dword, ctypes.POINTER(dword)], bool_t)
        self._local_free = bind(kernel, "LocalFree", [void_p], void_p)
        self._pipe = bind(kernel, "CreatePipe", [ctypes.POINTER(handle), ctypes.POINTER(handle), void_p, dword],
                          bool_t)
        self._handle_info = bind(kernel, "SetHandleInformation", [handle, dword, dword], bool_t)
        self._init_attributes = bind(kernel, "InitializeProcThreadAttributeList",
                                     [void_p, dword, dword, ctypes.POINTER(size_t)], bool_t)
        self._update_attribute = bind(kernel, "UpdateProcThreadAttribute",
                                      [void_p, dword, size_t, void_p, size_t, void_p, void_p], bool_t)
        self._delete_attributes = bind(kernel, "DeleteProcThreadAttributeList", [void_p], None)
        self._create = bind(kernel, "CreateProcessW",
                            [wintypes.LPCWSTR, wintypes.LPWSTR, void_p, void_p, bool_t, dword, void_p,
                             wintypes.LPCWSTR, ctypes.POINTER(StartupInfoEx), ctypes.POINTER(ProcessInformation)],
                            bool_t)
        self._create_job = bind(kernel, "CreateJobObjectW", [void_p, wintypes.LPCWSTR], handle)
        self._set_job = bind(kernel, "SetInformationJobObject", [handle, ctypes.c_int, void_p, dword], bool_t)
        self._query_job = bind(kernel, "QueryInformationJobObject",
                               [handle, ctypes.c_int, void_p, dword, ctypes.POINTER(dword)], bool_t)
        self._assign = bind(kernel, "AssignProcessToJobObject", [handle, handle], bool_t)
        self._terminate_job = bind(kernel, "TerminateJobObject", [handle, wintypes.UINT], bool_t)
        self._in_job = bind(kernel, "IsProcessInJob", [handle, handle, ctypes.POINTER(bool_t)], bool_t)
        self._resume = bind(kernel, "ResumeThread", [handle], dword)
        self._terminate = bind(kernel, "TerminateProcess", [handle, wintypes.UINT], bool_t)
        self._wait = bind(kernel, "WaitForSingleObject", [handle, dword], dword)
        self._exit_code = bind(kernel, "GetExitCodeProcess", [handle, ctypes.POINTER(dword)], bool_t)
        self._close = bind(kernel, "CloseHandle", [handle], bool_t)
        self._read_file = bind(kernel, "ReadFile", [handle, void_p, dword, ctypes.POINTER(dword), void_p], bool_t)
        self._current_pid = bind(kernel, "GetCurrentProcessId", [], dword)
        self._pid_session = bind(kernel, "ProcessIdToSessionId", [dword, ctypes.POINTER(dword)], bool_t)

    def _note(self):
        self._err = int(self._ct.get_last_error())

    @staticmethod
    def _hresult_error(value):
        value &= 0xFFFFFFFF
        if (value >> 16) & 0x1FFF == 7:  # FACILITY_WIN32
            return value & 0xFFFF
        return value

    def last_error(self):
        return self._err

    def session_id(self):
        value = self._wt.DWORD(0)
        if not self._pid_session(self._current_pid(), self._ct.byref(value)):
            self._note()
            return None
        return int(value.value)

    def create_profile(self, name):
        sid = self._ct.c_void_p()
        result = self._create_profile(name, name, name, None, 0, self._ct.byref(sid))
        if result != 0 or not sid.value:
            self._err = self._hresult_error(result)
            return None
        return sid.value

    def derive_sid(self, name):
        sid = self._ct.c_void_p()
        result = self._derive_sid(name, self._ct.byref(sid))
        if result != 0 or not sid.value:
            self._err = self._hresult_error(result)
            return None
        return sid.value

    def delete_profile(self, name):
        return self._delete_profile(name) == 0

    def free_sid(self, sid):
        self._free_sid(sid)

    def grant_dir(self, path, sid):
        """Adds one allow entry (modify, inherited by subfolders and files) for sid to the folder's DACL; gives 0 or
        the Windows error."""
        ct = self._ct
        dacl = ct.c_void_p()
        descriptor = ct.c_void_p()
        error = self._get_named(path, self.SE_FILE_OBJECT, self.DACL_SECURITY_INFORMATION, None, None,
                                ct.byref(dacl), None, ct.byref(descriptor))
        if error:
            return int(error)
        new = ct.c_void_p()
        try:
            entry = self._explicit_access()
            entry.grfAccessPermissions = FILE_MODIFY_ACCESS
            entry.grfAccessMode = self.GRANT_ACCESS
            entry.grfInheritance = SUB_CONTAINERS_AND_OBJECTS_INHERIT
            entry.Trustee.TrusteeForm = self.TRUSTEE_IS_SID
            entry.Trustee.TrusteeType = self.TRUSTEE_IS_UNKNOWN
            entry.Trustee.ptstrName = sid
            error = self._set_entries(1, ct.byref(entry), dacl, ct.byref(new))
            if error:
                return int(error)
            buffer = ct.create_unicode_buffer(path)
            return int(self._set_named(buffer, self.SE_FILE_OBJECT, self.DACL_SECURITY_INFORMATION, None, None,
                                       new, None))
        finally:
            if new.value:
                self._local_free(new)
            if descriptor.value:
                self._local_free(descriptor)

    def create_job(self, flags, memory_bytes, active):
        ct = self._ct
        job = self._create_job(None, None)
        if not job:
            self._note()
            return None
        info = self._job_extended()
        info.BasicLimitInformation.LimitFlags = flags
        info.BasicLimitInformation.ActiveProcessLimit = active
        info.ProcessMemoryLimit = memory_bytes
        if not self._set_job(job, self.JOB_EXTENDED_LIMIT, ct.byref(info), ct.sizeof(info)):
            self._note()
            self._close(job)
            return None
        return job

    def make_pipes(self):
        """Two anonymous pipes (output, error): [(parent read end, child write end)]; only child ends inheritable."""
        ct = self._ct
        made = []
        try:
            for _index in range(2):
                read, write = self._wt.HANDLE(), self._wt.HANDLE()
                if not self._pipe(ct.byref(read), ct.byref(write), None, 0) or not read.value or not write.value:
                    self._note()
                    raise OSError("pipe")
                made.append((read.value, write.value))
            for parent, child in made:
                if (not self._handle_info(parent, self.HANDLE_FLAG_INHERIT, 0)
                        or not self._handle_info(child, self.HANDLE_FLAG_INHERIT, self.HANDLE_FLAG_INHERIT)):
                    self._note()
                    raise OSError("inherit")
            return made
        except OSError:
            for pair in made:
                for end in pair:
                    self._close(end)
            return None

    def create_boxed(self, application, command, block, cwd, plan, flags, std):
        """The suspended box process: STARTUPINFOEXW with the plan's attributes, bInheritHandles TRUE,
        STARTF_USESTDHANDLES (input NULL). Gives (process, thread, process id) or None."""
        ct = self._ct
        keep = []
        size = ct.c_size_t(0)
        self._init_attributes(None, len(plan), 0, ct.byref(size))
        if not 0 < size.value <= self.ATTRIBUTE_LIST_MAX:
            self._note()
            return None
        attributes = ct.create_string_buffer(size.value)
        if not self._init_attributes(attributes, len(plan), 0, ct.byref(size)):
            self._note()
            return None
        try:
            for attribute, value in plan:
                if attribute == PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES:
                    if value.get("capability_count") != 0 or value.get("capabilities"):
                        return None
                    data = self._security_capabilities()
                    data.AppContainerSid = value["sid"]
                    data.Capabilities = None
                    data.CapabilityCount = 0
                    data.Reserved = 0
                elif attribute == PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY:
                    data = self._wt.DWORD(value)
                elif attribute == PROC_THREAD_ATTRIBUTE_HANDLE_LIST:
                    data = (self._wt.HANDLE * len(value))(*value)
                else:
                    return None
                keep.append(data)
                if not self._update_attribute(attributes, 0, attribute, ct.byref(data), ct.sizeof(data), None,
                                              None):
                    self._note()
                    return None
            startup = self._startup_info_ex()
            startup.cb = ct.sizeof(startup)
            startup.dwFlags = STARTF_USESTDHANDLES
            startup.hStdInput, startup.hStdOutput, startup.hStdError = std
            startup.lpAttributeList = ct.addressof(attributes)
            info = self._process_information()
            line = ct.create_unicode_buffer(command)
            env = ct.create_unicode_buffer(block, len(block) + 1)
            if not self._create(application, line, None, None, True, flags, ct.cast(env, ct.c_void_p), cwd,
                                ct.byref(startup), ct.byref(info)):
                self._note()
                return None
            return info.hProcess, info.hThread, int(info.dwProcessId)
        finally:
            self._delete_attributes(attributes)
            del keep

    def assign(self, job, process):
        if not self._assign(job, process):
            self._note()
            return False
        return True

    def _token_buffer(self, token, info_class):
        ct = self._ct
        size = self._wt.DWORD(0)
        self._token_info(token, info_class, None, 0, ct.byref(size))
        if not 0 < size.value <= self.TOKEN_INFO_MAX:
            self._note()
            return None
        buffer = ct.create_string_buffer(size.value)
        if not self._token_info(token, info_class, buffer, size, ct.byref(size)):
            self._note()
            return None
        return buffer

    def box_facts(self, process, job, sid):
        """TokenIsAppContainer, the TokenCapabilities group count, IsProcessInJob for that job and whether
        TokenAppContainerSid equals sid; None for a value not read."""
        ct = self._ct
        facts = {"is_appcontainer": None, "capability_count": None, "in_job": None, "sid_match": None}
        member = self._wt.BOOL(0)
        if self._in_job(process, job, ct.byref(member)):
            facts["in_job"] = bool(member.value)
        else:
            self._note()
        token = self._wt.HANDLE()
        if not self._open_token(process, self.TOKEN_QUERY, ct.byref(token)) or not token.value:
            self._note()
            return facts
        try:
            flag = self._wt.DWORD(0)
            size = self._wt.DWORD(0)
            if self._token_info(token, self.TOKEN_IS_APPCONTAINER, ct.byref(flag), ct.sizeof(flag), ct.byref(size)):
                facts["is_appcontainer"] = int(flag.value)
            else:
                self._note()
            groups = self._token_buffer(token, self.TOKEN_CAPABILITIES)
            if groups is not None and len(groups.raw) >= 4:
                facts["capability_count"] = int(ct.cast(groups, ct.POINTER(self._wt.DWORD)).contents.value)
            container = self._token_buffer(token, self.TOKEN_APPCONTAINER_SID)
            if container is not None:
                pointer = ct.cast(container, ct.POINTER(ct.c_void_p)).contents.value
                facts["sid_match"] = bool(pointer) and bool(self._equal_sid(pointer, sid))
            return facts
        finally:
            self._close(token)

    def resume(self, thread):
        if self._resume(thread) == 0xFFFFFFFF:
            self._note()
            return False
        return True

    def terminate(self, process):
        return bool(self._terminate(process, 1))

    def terminate_job(self, job):
        return bool(self._terminate_job(job, 1))

    def wait(self, process, limit_ms):
        return self._wait(process, max(0, int(limit_ms))) == self.WAIT_OBJECT_0

    def exit_code(self, process):
        code = self._wt.DWORD()
        if not self._exit_code(process, self._ct.byref(code)):
            self._note()
            return None
        return int(code.value)

    def job_active(self, job):
        ct = self._ct
        info = self._job_accounting()
        if not self._query_job(job, self.JOB_BASIC_ACCOUNTING, ct.byref(info), ct.sizeof(info), None):
            self._note()
            return None
        return int(info.ActiveProcesses)

    def read(self, handle):
        ct = self._ct
        buffer = ct.create_string_buffer(PIPE_CHUNK)
        done = self._wt.DWORD(0)
        if not self._read_file(handle, buffer, PIPE_CHUNK, ct.byref(done), None):
            return b""
        return buffer.raw[:done.value]

    def close(self, handle):
        return bool(self._close(handle))


# ---------------------------------------------------------------------------------------------------------------
# command line
# ---------------------------------------------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(description="gemini-d2box compute box self test")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--out")
    parser.add_argument("--agy", default="")
    parser.add_argument("--expect-user", default="")
    parser.add_argument("--deny-read", nargs="*", default=[])
    args = parser.parse_args(argv)
    if not args.selftest or not args.out:
        parser.print_usage(sys.stderr)
        return 2
    try:
        deny_pairs = parse_deny_read(args.deny_read)
    except ValueError as exc:
        sys.stderr.write(str(exc) + "\n")  # the code only, never the path
        return 2
    try:
        record = selftest(args.out, args.agy, args.expect_user, deny_pairs)
    except Exception as exc:
        sys.stderr.write("SELFTEST_ERROR " + type(exc).__name__ + "\n")
        return 2
    sys.stdout.write("VERDICT " + str(record.get("verdict")) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
