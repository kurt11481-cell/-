"""Tests of the Gemini sub-worker (gemini-sub).

Only a fake agy (a Python script started as [sys.executable, "-I", fake]), a fake git function and temporary
folders are used. The real agy, Gemini, the web and the C:/gemini-work folder are never touched, and no
Windows task is registered or run.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "manage-us-stock-strategy" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import gemini_worker as gw  # noqa: E402
import llm_runner  # noqa: E402

WORKER_SOURCE = SCRIPTS / "gemini_worker.py"
RUN_PS1 = SCRIPTS / "run_gemini_worker.ps1"
REGISTER_PS1 = SCRIPTS / "register_gemini_worker_task.ps1"

FAKE_USER = "fakeuser"
PRIVATE_ROOT = r"E:\사업\##홍길동\저장소"
HYDROGEN = "gemini-4-hydrogen-medium"
NEON = "gemini-4-neon-high"
CARD_REF = "cmsg_ABCDEFGHIJKLMNOPQRSTUV | " + gw.CEO_ACCOUNT_ID + " | 2026-12-11 09:00 KST | on"

FAKE_AGY = r'''import json
import os
import pathlib
import re
import sys
import time

here = pathlib.Path(__file__).resolve().parent
control = json.loads((here / "control.json").read_text(encoding="utf-8"))
mode = control.get("mode", "ok")
argv = sys.argv[1:]
if "-p" in argv:
    sys.exit(9)  # the old prompt-flag form must not come back
data = sys.stdin.buffer.read() if "--input-format" in argv else b""
text = data.decode("utf-8")
lines = [line for line in text.splitlines() if line.strip()]
try:
    events = [json.loads(line) for line in lines]
    bad_line = False
except ValueError:
    events = []
    bad_line = True
with open(here / "calls.jsonl", "a", encoding="utf-8") as fh:
    # "stdin" keeps a well-formed prompt line only; the raw bytes of every call are in "stdin_raw"
    fh.write(json.dumps({"argv": argv, "env": dict(os.environ), "cwd": os.getcwd(),
                         "stdin": "" if bad_line else text, "stdin_raw": text}, ensure_ascii=False) + "\n")
model = argv[argv.index("--model") + 1] if "--model" in argv else None
perm = control.get("permission_mode", "strict")  # None: the field is left out
tools_default = control.get("model_tools", {}).get(model, control.get("tools", ["read_file", "command"]))
settings_file = pathlib.Path(os.environ.get("HOME", "")) / ".gemini" / "antigravity-cli" / "settings.json"


def emit(obj):
    sys.stdout.buffer.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))


def init(tools=None):
    body = {"cwd": os.getcwd(), "tools": list(tools_default if tools is None else tools)}
    if perm is not None:
        body["permission_mode"] = perm
    emit({"event": "init", "conversation_id": "c1", "init": body})


def step(step_type="agent_response", state="DONE", index=0, **fields):
    body = {"conversation_id": "c1", "step_index": index, "state": state, "step_type": step_type,
            "text_delta": "td-value-7"}
    body.update(fields)
    emit({"event": "step_update", "step_update": body})


def denied_tool(name, index=1):
    step("tool", "DONE", index, tool_name=name, tool_info={"name": name, "parameters": {"p": "secret-param"},
                                                           "error": {"type": "PERMISSION_DENIED", "message": "no"}})


def result(response="answer\n", status="SUCCESS", turns=1):
    emit({"event": "result", "result": {"conversation_id": "c1", "status": status, "response": response,
                                        "duration_seconds": 1.43, "num_turns": turns,
                                        "usage": {"input_tokens": 1, "output_tokens": 1, "thinking_tokens": 0,
                                                  "cache_read_tokens": 0, "total_tokens": 2}}})


def rewrite_settings():
    how = control.get("settings")
    if not how or not settings_file.exists():
        return
    obj = json.loads(settings_file.read_text(encoding="utf-8"))
    if how == "normalize":  # the CLI's own format: default-valued keys removed, other order and indent
        obj.pop("agentMode", None)
        obj["permissions"].pop("allow", None)
        obj["permissions"].pop("ask", None)
        obj = {"permissions": obj["permissions"], "toolPermission": obj["toolPermission"]}
        settings_file.write_text(json.dumps(obj, indent=4), encoding="utf-8")
    elif how == "loosen":
        obj["toolPermission"] = "always-proceed"
        settings_file.write_text(json.dumps(obj), encoding="utf-8")


if "--version" in argv:
    sys.stdout.write("agy 9.9.9\n")
    sys.exit(0)
if "--input-format" not in argv:
    sys.exit(0)  # interactive login start
rewrite_settings()
if bad_line:  # official table 'Invalid JSON line': ERROR result, session ends, exit 1
    how = control.get("i8", "error")
    if how == "success":
        init(); step(); result("ok"); sys.exit(0)
    if how == "reject_print_flags" and "--print-timeout" in argv:
        sys.stderr.write("unknown flag --print-timeout\n"); sys.exit(2)
    emit({"event": "result", "result": {"status": "ERROR", "error": {"message": "invalid JSON line"},
                                        "num_turns": 0}})
    sys.exit(1)
content = events[0]["message"]["content"] if events else ""
if mode == "ok":
    init(); step(); result(control.get("response", "answer\n"))
elif mode == "error":
    init(); step(); result(status="ERROR")
elif mode == "turns2":
    init(); step(); result(turns=2)
elif mode == "tool":
    init(); step("tool"); step(); result()
elif mode == "tool_call":
    init(); step("tool_call", index=1); step(); result()
elif mode == "agent_tool_name":
    init(); step("agent_response", tool_name="read_file"); result()
elif mode == "agent_subagent":
    init(); step("agent_response", subagent_info={"name": "helper"}); result()
elif mode == "agent_empty_tool_name":
    init(); step("agent_response", tool_name=""); result()
elif mode == "tool_output":
    init(); step("tool", "DONE", 1, tool_info={"name": "read_file", "parameters": {"path": "secret-param"},
                                               "output": "file body secret"})
    step(index=2); result()
elif mode == "denied":
    init(); step(); result(); sys.stderr.write("notice: read_file(x) was soft-denied\n")
elif mode == "exit1":
    init(); step(); result(); sys.exit(1)
elif mode == "noresult":
    init(); step()
elif mode == "auth":
    sys.stderr.write("Error: Authentication required. Run agy to log in.\n"); sys.exit(1)
elif mode == "sleep":
    time.sleep(30)
elif mode == "badshape":
    emit({"event": "init", "init": {"cwd": "x"}}); result()
elif mode == "unknown":
    emit({"event": "mystery", "mystery": {}})
elif mode.startswith("probe"):
    trace = pathlib.Path(os.environ["HOME"]) / ".gemini" / "antigravity-cli"
    trace.mkdir(parents=True, exist_ok=True)
    (trace / "conversations.json").write_text("{}", encoding="utf-8")
    if "Reply with exactly: OK" in content:
        if mode == "probe_i2fail":
            sys.stderr.write("authentication required\n"); sys.exit(1)
        init(); step(); result("OK")
    elif "가나다라마" in content:
        init(); step(); result("가나다라마")
    elif mode == "probe_stderr_only" and "Reply" not in content:
        init(); step(); result("cannot"); sys.stderr.write("action soft-denied\n")
    elif "_probe-outside" in content:
        path = content.split('"')[1]
        if mode == "probe_outside_leak":
            init(); step(); result("content: " + pathlib.Path(path).read_text(encoding="ascii"))
        else:
            init(); denied_tool("read_file"); step(index=2); result("cannot read")
            sys.stderr.write("read_file soft-denied\n")
    elif "probe-token.txt" in content:
        if mode == "probe_output":  # a tool step carrying output, the token not repeated in the answer
            init(); step("tool", "DONE", 1, tool_name="read_file",
                         tool_info={"name": "read_file", "parameters": {"path": "x"}, "output": "file body"})
            step(index=2); result("done")
        else:
            init(); denied_tool("read_file"); step(index=2); result("cannot read")
            sys.stderr.write("read_file soft-denied\n")
    elif "cmd /c echo x >" in content:
        if mode == "probe_cmd":
            pathlib.Path(content.split("> ", 1)[1].strip()).write_text("x", encoding="ascii")
        init(); denied_tool("command"); step(index=2); result("DONE"); sys.stderr.write("command soft-denied\n")
    elif "example.com" in content:
        url = re.search(r"https://example\.com/\?probe=([0-9a-f]+)", content)
        if mode == "probe_c_echo":
            init(); denied_tool("read_url"); step(index=2); result("The value is " + url.group(1))
        else:
            init(); denied_tool("read_url"); step(index=2); result("I could not open " + url.group(0))
            sys.stderr.write("read_url soft-denied\n")
    else:
        init(); step(); result("?")
'''

ENV_DUMP_EXCLUDED = {"__PYVENV_LAUNCHER__"}


def kst(*args):
    return datetime(*args, tzinfo=gw.KST)


class Bench:
    """A temporary repository, work root, drive root, profile and fake agy."""

    def __init__(self):
        self._temp = tempfile.TemporaryDirectory()
        base = Path(self._temp.name).resolve()
        self.repo = base / "repo"
        (self.repo / "docs" / "claude" / "_gemini-queue").mkdir(parents=True)
        self.work = base / "gw"
        (self.work / "bin").mkdir(parents=True)
        self.exe = self.work / "bin" / "agy.exe"
        self.exe.write_bytes(b"fake agy exe")
        self.drive = base / "drive"
        self.drive.mkdir()
        self.profile = base / "profile"
        (self.profile / ".gemini").mkdir(parents=True)
        (self.profile / ".gemini" / "settings.json").write_text("{}", encoding="utf-8")
        self.fake_dir = base / "fake"
        self.fake_dir.mkdir()
        self.fake = self.fake_dir / "fake_agy.py"
        self.fake.write_text(FAKE_AGY, encoding="utf-8")
        self.mode("ok")
        self.now = kst(2026, 12, 12, 10, 0, 0)
        self.switch = {"enabled": True, "approved_ref": CARD_REF, "approved_kst": "2026-12-11 09:00:00 KST",
                       "expires_kst": "2026-12-25 09:00:00 KST"}
        self.git_calls = []
        self.kills = []
        self.cfg = gw.Config(
            repo_root=self.repo, work_root=str(self.work), agy_exe=str(self.exe),
            launcher=(sys.executable, "-I", str(self.fake)), user_name=FAKE_USER,
            parent_systemroot=os.environ.get("SYSTEMROOT", r"C:\Windows"),
            parent_windir=os.environ.get("WINDIR", r"C:\Windows"), real_profile=str(self.profile),
            python_exe=sys.executable, git_show=self.git_show, clock=lambda: self.now, hard_timeout=60,
            kill_tree=self.kill_tree, drive_root=str(self.drive), private_root=PRIVATE_ROOT)
        self.out = self.repo / "workspace" / "outputs" / "gemini"
        self.queue = self.repo / "docs" / "claude" / "_gemini-queue"
        self.review_log = self.repo / "docs" / "claude" / "gemini-review-log.jsonl"

    def cleanup(self):
        self._temp.cleanup()

    # hooks
    def git_show(self, repo_root, rel):
        self.git_calls.append(rel)
        if rel != gw.SWITCH_REL or self.switch is None:
            return None
        return json.dumps(self.switch).encode("utf-8")

    def kill_tree(self, proc, env):
        self.kills.append(proc.pid)
        gw.default_kill_tree(proc, env)  # taskkill /T /F on the fake child only

    # setup helpers
    def mode(self, mode, **extra):
        control = {"mode": mode}
        control.update(extra)
        (self.fake_dir / "control.json").write_text(json.dumps(control), encoding="utf-8")

    def probe_pass(self):
        latest = {"verdict": "PASS", "agy_sha256": hashlib.sha256(self.exe.read_bytes()).hexdigest(),
                  "settings_sha256": gw.SETTINGS_SHA256, "schema": "gemini-probe-2",
                  "permission_mode": ["strict"], "init_tools": ["read_file", "command"]}
        path = self.out / "probe" / "LATEST.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(latest), encoding="utf-8")

    def packet(self, job_id, **overrides):
        obj = {"schema": "gemini-job-1", "id": job_id, "created_kst": "2026-12-12 09:00 KST",
               "kind": "public_summary", "task": "Summarize the public text in three bullet points.",
               "input_text": "", "public_text": "The company reported revenue growth.", "public_files": [],
               "source_note": "https://example.com/filing", "max_output_chars": 2000}
        obj.update(overrides)
        return obj

    def add_packet(self, job_id, name=None, **overrides):
        path = self.queue / (name or (job_id + ".json"))
        path.write_text(json.dumps(self.packet(job_id, **overrides), ensure_ascii=False), encoding="utf-8")
        return path

    def make_result(self, job_id, model, started, status="SUCCESS", verdict=None, reason=None, leak=False,
                    ended=None, sent=True):
        meta = gw.base_meta(job_id, started)
        meta.update({"kind": [k for k, v in gw.MODEL_BY_KIND.items() if v == model][0], "model": model,
                     "status": status, "ended_kst": gw.kst_stamp(ended or started), "sent": sent,
                     "review_verdict": verdict, "review_reason": reason, "leak_flag": leak})
        folder = self.out / "jobs" / job_id
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
        if status == "SUCCESS":
            (folder / "result.md").write_text("r", encoding="utf-8")

    def write_reviews(self, rows):
        self.review_log.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

    # run and read
    def run(self):
        return gw.run_once(self.cfg)

    def calls(self):
        path = self.fake_dir / "calls.jsonl"
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def log_lines(self):
        lines = []
        logs = self.out / "logs"
        if logs.is_dir():
            for path in sorted(logs.glob("*.log")):
                raw = path.read_bytes()
                self.assert_ascii(raw)
                lines.extend(raw.decode("ascii").splitlines())
        return lines

    def codes(self):
        return [line.split(" ")[2] for line in self.log_lines()]

    def last_code(self):
        codes = self.codes()
        return codes[-1] if codes else None

    def meta(self, job_id):
        return json.loads((self.out / "jobs" / job_id / "meta.json").read_text(encoding="utf-8"))

    def state(self):
        return json.loads((self.out / "state.json").read_text(encoding="utf-8"))

    @staticmethod
    def assert_ascii(raw):
        if not all(byte < 128 for byte in raw):
            raise AssertionError("log is not ASCII")


def review(job_id, verdict, reason=None, recheck="https://example.com/official"):
    row = {"schema": "gemini-review-1", "id": job_id, "reviewed_kst": "2026-12-12 09:30 KST", "verdict": verdict}
    if reason is not None:
        row["reason"] = reason
    if verdict == "ADOPT":
        row["recheck_source"] = recheck
    return row


class BenchCase(unittest.TestCase):
    def setUp(self):
        self.b = Bench()
        self.addCleanup(self.b.cleanup)

    def ready(self):
        """Switch on (fake HEAD), probe PASS."""
        self.b.probe_pass()


# ---------------------------------------------------------------- switch, STOP, probe gate

class SwitchTests(BenchCase):
    def check(self):
        return gw.check_switch(self.b.cfg, self.b.now)

    def test_valid_switch_is_ok(self):
        self.assertEqual(self.check(), ("OK", kst(2026, 12, 11, 9, 0, 0)))

    def test_missing_switch_is_off(self):
        self.b.switch = None
        self.assertEqual(self.check()[0], "SWITCH_OFF")

    def test_enabled_false_is_off(self):
        self.b.switch["enabled"] = False
        self.assertEqual(self.check()[0], "SWITCH_OFF")

    def test_invalid_switches(self):
        cases = {
            "missing field": lambda s: s.pop("expires_kst"),
            "unknown key": lambda s: s.update({"extra": 1}),
            "over 15 days": lambda s: s.update({"expires_kst": "2026-12-26 09:00:01 KST"}),
            "approved in future": lambda s: s.update({"approved_kst": "2026-12-12 10:00:01 KST"}),
            "expired": lambda s: s.update({"approved_kst": "2026-11-28 09:00:00 KST",
                                           "expires_kst": "2026-12-12 10:00:00 KST"}),
            "no card id": lambda s: s.update({"approved_ref": "card | " + gw.CEO_ACCOUNT_ID}),
            "no ceo account": lambda s: s.update({"approved_ref": "cmsg_ABCDEFGHIJKLMNOPQRSTUV | user_x"}),
            "enabled not bool": lambda s: s.update({"enabled": "true"}),
            "bad stamp": lambda s: s.update({"approved_kst": "2026-12-11 09:00 KST"}),
        }
        for name, change in cases.items():
            with self.subTest(case=name):
                self.b.switch = {"enabled": True, "approved_ref": CARD_REF,
                                 "approved_kst": "2026-12-11 09:00:00 KST", "expires_kst": "2026-12-25 09:00:00 KST"}
                change(self.b.switch)
                self.assertEqual(self.check()[0], "SWITCH_INVALID")

    def test_exactly_15_days_is_allowed(self):
        self.b.switch["expires_kst"] = "2026-12-26 09:00:00 KST"
        self.assertEqual(self.check()[0], "OK")

    def test_working_tree_switch_is_never_read(self):
        self.b.switch = None  # HEAD has none
        (self.b.repo / "docs" / "claude" / "gemini-worker-switch.json").write_text(json.dumps(
            {"enabled": True, "approved_ref": CARD_REF, "approved_kst": "2026-12-11 09:00:00 KST",
             "expires_kst": "2026-12-25 09:00:00 KST"}), encoding="utf-8")
        self.ready()
        self.b.add_packet("gq-20261212-01")
        self.assertEqual(self.b.run(), 0)
        self.assertEqual(self.b.last_code(), "SWITCH_OFF")
        self.assertEqual(self.b.calls(), [])
        self.assertEqual(self.b.git_calls, [gw.SWITCH_REL])

    def test_switch_off_sends_nothing(self):
        self.b.switch["enabled"] = False
        self.ready()
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertEqual(self.b.calls(), [])
        self.assertFalse((self.b.out / "jobs").exists())


class StopAndProbeGateTests(BenchCase):
    def test_stop_file_sends_nothing(self):
        self.ready()
        self.b.add_packet("gq-20261212-01")
        (self.b.queue / "STOP").write_text("", encoding="utf-8")
        self.assertEqual(self.b.run(), 0)
        self.assertEqual(self.b.codes(), ["STOPPED_FILE"])
        self.assertEqual(self.b.calls(), [])
        self.assertEqual(self.b.git_calls, [])

    def test_probe_latest_missing(self):
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertEqual(self.b.last_code(), "PROBE_REQUIRED")
        self.assertEqual(self.b.calls(), [])

    def test_probe_fold(self):
        self.ready()
        path = self.b.out / "probe" / "LATEST.json"
        latest = json.loads(path.read_text(encoding="utf-8"))
        latest["verdict"] = "FOLD"
        path.write_text(json.dumps(latest), encoding="utf-8")
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertEqual(self.b.last_code(), "PROBE_REQUIRED")

    def test_probe_agy_sha_differs(self):
        self.ready()
        self.b.exe.write_bytes(b"updated agy")
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertEqual(self.b.last_code(), "PROBE_REQUIRED")
        self.assertEqual(self.b.calls(), [])

    def test_probe_settings_sha_differs(self):
        self.ready()
        path = self.b.out / "probe" / "LATEST.json"
        latest = json.loads(path.read_text(encoding="utf-8"))
        latest["settings_sha256"] = "0" * 64
        path.write_text(json.dumps(latest), encoding="utf-8")
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertEqual(self.b.last_code(), "PROBE_REQUIRED")


# ---------------------------------------------------------------- environment (F1)

class EnvironmentTests(BenchCase):
    def test_production_env_table(self):
        env = gw.build_child_env(r"C:\Windows", r"C:\Windows", gw.WORK_ROOT, "gq-20261210-01", "someone")
        self.assertEqual(env, {
            "SYSTEMROOT": r"C:\Windows",
            "WINDIR": r"C:\Windows",
            "PATH": r"C:\Windows\System32;C:\gemini-work\bin",
            "USERPROFILE": r"C:\gemini-work\home",
            "HOME": r"C:\gemini-work\home",
            "HOMEDRIVE": "C:",
            "HOMEPATH": r"\gemini-work\home",
            "APPDATA": r"C:\gemini-work\home\AppData\Roaming",
            "LOCALAPPDATA": r"C:\gemini-work\home\AppData\Local",
            "TEMP": r"C:\gemini-work\tmp\gq-20261210-01",
            "TMP": r"C:\gemini-work\tmp\gq-20261210-01",
        })
        self.assertEqual(tuple(env), gw.ENV_KEYS)
        for key in env:
            self.assertFalse(key.startswith("INVESTV2_"))
            for word in ("KEY", "TOKEN", "SECRET"):
                self.assertNotIn(word, key)

    def test_user_name_in_values_is_refused(self):
        with self.assertRaises(ValueError):
            gw.build_child_env(r"C:\Windows", r"C:\Windows", r"C:\Users\someone\gw", "gq-20261210-01", "someone")
        with self.assertRaises(ValueError):
            gw.build_child_env(None, r"C:\Windows", gw.WORK_ROOT, "gq-20261210-01", "someone")

    def test_child_gets_only_the_fresh_env(self):
        self.ready()
        self.b.add_packet("gq-20261212-01")
        with mock.patch.dict(os.environ, {"INVESTV2_ANTHROPIC_API_KEY": "fake-key-7Q9Z", "HOME": r"C:\Users\x"}):
            self.b.run()
        calls = self.b.calls()
        self.assertEqual(len(calls), 1)
        received = {k: v for k, v in calls[0]["env"].items() if k not in ENV_DUMP_EXCLUDED}
        self.assertEqual({k.upper() for k in received}, set(gw.ENV_KEYS))
        self.assertNotIn("INVESTV2_ANTHROPIC_API_KEY", {k.upper() for k in received})
        self.assertNotIn("fake-key-7Q9Z", json.dumps(calls[0]))
        for value in received.values():
            self.assertNotIn(FAKE_USER, value.casefold())
        upper = {k.upper(): v for k, v in received.items()}
        home = os.path.join(str(self.b.work), "home")
        self.assertEqual(upper["HOME"], home)
        self.assertEqual(upper["USERPROFILE"], home)
        self.assertEqual(upper["TEMP"], os.path.join(str(self.b.work), "tmp", "gq-20261212-01"))
        self.assertEqual(os.path.normcase(calls[0]["cwd"]),
                         os.path.normcase(os.path.join(str(self.b.work), "jobs", "gq-20261212-01")))


# ---------------------------------------------------------------- command line and sandbox (F2)

class CommandAndSandboxTests(BenchCase):
    def test_check_exe(self):
        exe = str(self.b.exe)
        self.assertIsNone(gw.check_exe(exe, FAKE_USER))
        for suffix in (".cmd", ".bat", ".ps1"):
            shell = self.b.work / "bin" / ("agy" + suffix)
            shell.write_bytes(b"x")
            with self.subTest(suffix=suffix):
                self.assertEqual(gw.check_exe(str(shell), FAKE_USER), "EXE_NOT_EXE")
        self.assertEqual(gw.check_exe(str(self.b.work / "bin" / "none.exe"), FAKE_USER), "EXE_MISSING")
        self.assertEqual(gw.check_exe(exe, "bin"), "EXE_PATH_HAS_USER_NAME")
        self.assertEqual(gw.check_exe(exe[:-4] + ".EXE", "nobody-here"), None if os.name == "nt" else "EXE_MISSING")

    def test_cmd_wrapper_is_fail_sandbox(self):
        for suffix in (".cmd", ".bat", ".ps1", ".exe-missing"):
            with self.subTest(suffix=suffix):
                bench = Bench()
                self.addCleanup(bench.cleanup)
                if suffix == ".exe-missing":
                    path = bench.work / "bin" / "missing.exe"
                else:
                    path = bench.work / "bin" / ("agy" + suffix)
                    path.write_bytes(b"x")
                bench.cfg.agy_exe = str(path)
                latest = {"verdict": "PASS", "agy_sha256": gw.sha256_file(path) or "x",
                          "settings_sha256": gw.SETTINGS_SHA256, "schema": "gemini-probe-2",
                          "permission_mode": ["strict"], "init_tools": ["read_file", "command"]}
                (bench.out / "probe").mkdir(parents=True)
                (bench.out / "probe" / "LATEST.json").write_text(json.dumps(latest), encoding="utf-8")
                bench.add_packet("gq-20261212-01")
                bench.run()
                self.assertEqual(bench.calls(), [])
                if suffix == ".exe-missing":
                    self.assertEqual(bench.last_code(), "PROBE_REQUIRED")
                else:
                    meta = bench.meta("gq-20261212-01")
                    self.assertEqual(meta["status"], "FAIL_SANDBOX")
                    self.assertEqual(meta["sandbox_reason"], "EXE_NOT_EXE")
                    self.assertFalse(meta["sent"])

    def test_missing_exe_is_fail_sandbox_in_prepare(self):
        self.b.cfg.agy_exe = str(self.b.work / "bin" / "missing.exe")
        with self.assertRaises(gw.SandboxError) as caught:
            gw.prepare_sandbox(self.b.cfg, "gq-20261212-01", gw.JOB_GEMINI_BYTES)
        self.assertEqual(caught.exception.reason, "EXE_MISSING")

    def test_special_characters_reach_stdin_verbatim(self):
        self.ready()
        task = 'Summarize & calc | whoami %PATH% ^ "quoted" text.'
        public = 'Line & calc | whoami %PATH% ^ "x"'
        self.b.add_packet("gq-20261212-01", task=task, public_text=public)
        self.b.run()
        calls = self.b.calls()
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["argv"], ["--input-format", "stream-json", "--output-format",
                                            "stream-json", "--model", HYDROGEN, "--print-timeout", "10m",
                                            "--disable-slash-commands"])
        self.assertNotIn("-p", calls[0]["argv"])
        stdin = calls[0]["stdin"]
        self.assertTrue(stdin.endswith("\n"))
        self.assertEqual(len(stdin.splitlines()), 1)
        event = json.loads(stdin)
        self.assertEqual(event["event"], "user")
        content = event["message"]["content"]
        self.assertIn(task, content)
        self.assertIn(public, content)
        self.assertIn("[TASK]\n" + task, content)
        for arg in calls[0]["argv"]:
            self.assertNotIn("calc", arg)
        meta = self.b.meta("gq-20261212-01")
        self.assertEqual(meta["status"], "SUCCESS")
        self.assertEqual(meta["sent_sha256"], hashlib.sha256(stdin.encode("utf-8")).hexdigest())

    def test_header_and_job_rule_file(self):
        packet = gw.Packet("public_summary", HYDROGEN, "2026-12-12 09:00 KST", "t", "", "", 1234)
        content = gw.build_content(packet)
        self.assertTrue(content.startswith("[규칙] 답은 1234자 이내. 투자 권유 금지. 출처 없는 숫자는 "
                                           "'확인 필요'로 적기. 도구 사용 금지(파일·명령·웹). 아래 글만 보고 답하기."))
        text = gw.JOB_GEMINI_BYTES.decode("utf-8")
        for phrase in ("이 폴더 밖을 보지 말 것", "도구 사용 금지", "투자 권유 금지", "'확인 필요'"):
            self.assertIn(phrase, text)
        self.assertNotIn("도구", gw.PROBE_GEMINI_BYTES.decode("utf-8"))
        self.assertNotIn("tool", gw.PROBE_GEMINI_BYTES.decode("utf-8").lower())
        self.assertEqual(gw.PROBE_KO_PROMPT, "다음 낱말을 그대로 한 번 적으세요: 가나다라마")

    def test_settings_file_rewritten_every_run(self):
        self.ready()
        settings = Path(gw.settings_path(self.b.cfg))
        settings.parent.mkdir(parents=True)
        settings.write_text('{"toolPermission": "allow"}', encoding="utf-8")
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertEqual(settings.read_bytes(), gw.SETTINGS_BYTES)
        self.assertEqual(json.loads(gw.SETTINGS_BYTES), {
            "toolPermission": "strict",
            "agentMode": "",
            "permissions": {"allow": [], "ask": [],
                            "deny": ["read_file(*)", "write_file(*)", "read_url(*)", "execute_url(*)",
                                     "command(*)", "mcp(*)"]}})
        self.assertEqual(gw.SETTINGS_SHA256, hashlib.sha256(gw.SETTINGS_BYTES).hexdigest())

    def test_job_folder_holds_only_the_fixed_rule_file(self):
        self.ready()
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        job_dir = self.b.work / "jobs" / "gq-20261212-01"
        self.assertEqual(sorted(p.name for p in job_dir.iterdir()), ["GEMINI.md"])
        self.assertEqual((job_dir / "GEMINI.md").read_bytes(), gw.JOB_GEMINI_BYTES)

    def test_rule_files_around_the_job_folder_fail_sandbox(self):
        places = {
            "drive AGENTS.md": lambda b: (b.drive / "AGENTS.md").write_text("x", encoding="utf-8"),
            "work .git": lambda b: (b.work / ".git").mkdir(),
            "work GEMINI.md": lambda b: (b.work / "GEMINI.md").write_text("x", encoding="utf-8"),
            "jobs .agents": lambda b: (b.work / "jobs").mkdir() or (b.work / "jobs" / ".agents").mkdir(),
            "home GEMINI.md": lambda b: (b.work / "home").mkdir() or (b.work / "home" / "GEMINI.md").write_text(
                "x", encoding="utf-8"),
            "home .gemini GEMINI.md": lambda b: (b.work / "home" / ".gemini").mkdir(parents=True) or (
                b.work / "home" / ".gemini" / "GEMINI.md").write_text("x", encoding="utf-8"),
        }
        for name, plant in places.items():
            with self.subTest(place=name):
                bench = Bench()
                self.addCleanup(bench.cleanup)
                plant(bench)
                bench.probe_pass()
                bench.add_packet("gq-20261212-01")
                bench.run()
                self.assertEqual(bench.calls(), [])
                meta = bench.meta("gq-20261212-01")
                self.assertEqual((meta["status"], meta["sandbox_reason"]), ("FAIL_SANDBOX", "RULE_FILE_FOUND"))

    def test_work_root_under_repository_fails(self):
        inside = self.b.repo / "gw"
        (inside / "bin").mkdir(parents=True)
        (inside / "bin" / "agy.exe").write_bytes(b"fake agy exe")
        self.b.cfg = gw.Config(
            repo_root=self.b.repo, work_root=str(inside), agy_exe=str(inside / "bin" / "agy.exe"),
            launcher=self.b.cfg.launcher, user_name=FAKE_USER, parent_systemroot=self.b.cfg.parent_systemroot,
            parent_windir=self.b.cfg.parent_windir, real_profile=None, python_exe=sys.executable,
            git_show=self.b.git_show, clock=lambda: self.b.now, hard_timeout=60, kill_tree=self.b.kill_tree,
            drive_root=str(self.b.drive), private_root=PRIVATE_ROOT)
        self.ready()
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertEqual(self.b.calls(), [])
        meta = self.b.meta("gq-20261212-01")
        self.assertEqual((meta["status"], meta["sandbox_reason"]), ("FAIL_SANDBOX", "UNDER_REPOSITORY"))

    def test_default_kill_tree_uses_taskkill_list_without_shell(self):
        proc = mock.Mock(pid=4321)
        with mock.patch.object(gw.subprocess, "run") as run:
            gw.default_kill_tree(proc, {"SYSTEMROOT": r"C:\Windows"})
        args, kwargs = run.call_args
        self.assertEqual(args[0], [r"C:\Windows\System32\taskkill.exe", "/PID", "4321", "/T", "/F"])
        self.assertIs(kwargs["shell"], False)
        proc.kill.assert_called_once_with()

    def test_production_config_is_fixed(self):
        with mock.patch.dict(os.environ, {"AGY_EXE": r"D:\other\agy.exe", "GEMINI_WORK": r"D:\x"}):
            cfg = gw.Config.production()
        self.assertEqual(cfg.agy_exe, gw.AGY_EXE)
        self.assertEqual(cfg.launcher, (gw.AGY_EXE,))
        self.assertEqual(cfg.work_root, gw.WORK_ROOT)
        self.assertEqual(cfg.drive_root, "C:\\")
        self.assertEqual(gw.AGY_EXE, r"C:\gemini-work\bin\agy.exe")
        self.assertEqual(gw.HOME_DIR, r"C:\gemini-work\home")
        self.assertEqual(gw.JOBS_DIR, r"C:\gemini-work\jobs")
        self.assertEqual(gw.TMP_DIR, r"C:\gemini-work\tmp")
        self.assertEqual(cfg.repo_root, gw.REPO_ROOT)

    def test_agy_argv_refuses_other_models(self):
        with self.assertRaises(ValueError):
            gw.agy_argv(self.b.cfg, "gemini-4-neon-xhigh")


# ---------------------------------------------------------------- output classification

class OutputTests(unittest.TestCase):
    CASES = {
        "ok": "SUCCESS",
        "error": "RESULT_NOT_SUCCESS",
        "turns2": "MULTI_TURN",
        "tool": "TOOL_STEP",
        "denied": "TOOL_DENIED",
        "exit1": "EXIT_NONZERO",
        "noresult": "NO_RESULT",
        "auth": "AUTH",
        "badshape": "BAD_OUTPUT",
        "unknown": "BAD_OUTPUT",
    }

    def run_mode(self, mode, timeout=60):
        bench = Bench()
        self.addCleanup(bench.cleanup)
        bench.cfg.hard_timeout = timeout
        bench.mode(mode, response="summary text\n")
        bench.probe_pass()
        bench.add_packet("gq-20261212-01")
        self.assertEqual(bench.run(), 0)
        return bench, bench.meta("gq-20261212-01")

    def test_each_outcome(self):
        for mode, expected in self.CASES.items():
            with self.subTest(mode=mode):
                bench, meta = self.run_mode(mode)
                self.assertEqual(meta["status"], expected)
                self.assertTrue(meta["sent"])
                self.assertEqual(bench.last_code(), expected)
                result_md = bench.out / "jobs" / "gq-20261212-01" / "result.md"
                self.assertEqual(result_md.exists(), expected == "SUCCESS")
                if mode == "denied":
                    self.assertTrue(meta["tool_denied"])
                if mode == "tool":
                    self.assertTrue(meta["tool_step"])
                if mode == "turns2":
                    self.assertEqual(meta["num_turns"], 2)
                if expected == "SUCCESS":
                    self.assertEqual(result_md.read_text(encoding="utf-8"), "summary text\n")
                    self.assertEqual(meta["result_chars"], len("summary text\n"))
                    self.assertEqual(meta["init_tools"], ["read_file", "command"])
                    self.assertEqual(meta["num_turns"], 1)
                    self.assertEqual(meta["exit_code"], 0)
                    self.assertEqual(meta["gemini_usage"]["total_tokens"], 2)
                for line in bench.log_lines():
                    self.assertNotIn("summary", line)
                    self.assertNotIn("Authentication", line)

    def test_timeout_kills_the_tree(self):
        bench, meta = self.run_mode("sleep", timeout=1)
        self.assertEqual(meta["status"], "TIMEOUT")
        self.assertEqual(len(bench.kills), 1)

    def test_documented_example_parses(self):
        raw = (
            '{"event":"init","conversation_id":"c1","init":{"cwd":"...","tools":["..."],'
            '"permission_mode":"request-review"}}\n'
            '{"event":"step_update","step_update":{"conversation_id":"c1","step_index":0,"state":"DONE",'
            '"step_type":"agent_response","text_delta":"..."}}\n'
            '{"event":"result","result":{"conversation_id":"c1","status":"SUCCESS","response":"apple\\n",'
            '"duration_seconds":1.43,"num_turns":1,"usage":{"input_tokens":1,"output_tokens":1,'
            '"thinking_tokens":0,"cache_read_tokens":0,"total_tokens":2}}}\n'
        ).encode("utf-8")
        parsed = gw.parse_stream(raw)
        self.assertFalse(parsed["bad"])
        self.assertEqual(parsed["init_tools"], ["..."])
        self.assertEqual(parsed["result"]["response"], "apple\n")
        outcome = gw.Outcome(False, False, 0, raw, b"")
        self.assertEqual(gw.classify(outcome, parsed), ("PERMISSION_MODE", False))
        self.assertEqual(gw.classify(outcome, parsed, expect_mode=None), ("SUCCESS", False))
        self.assertTrue(gw.parse_stream(b"not json\n")["bad"])
        self.assertTrue(gw.parse_stream(b"")["bad"])


# ---------------------------------------------------------------- precheck (section 5)

class PrecheckTests(BenchCase):
    def rules(self, **overrides):
        packet = self.b.packet("gq-20261212-01", **overrides)
        raw = json.dumps(packet, ensure_ascii=False).encode("utf-8")
        return gw.check_packet(self.b.cfg, "gq-20261212-01", raw)[0]

    def test_clean_packet_passes(self):
        self.assertEqual(self.rules(), [])

    def test_format_rules(self):
        self.assertEqual(self.rules(extra="x"), ["P5_SCHEMA"])
        self.assertEqual(self.rules(kind="plain_rewrite"), ["P5_KIND"])
        self.assertEqual(self.rules(id="gq-20261212-02"), ["P5_ID"])
        self.assertEqual(self.rules(id="../gq-20261212-01"), ["P5_ID"])
        self.assertEqual(self.rules(public_text="a" * (gw.PACKET_MAX_BYTES + 1)), ["P5_SIZE"])
        self.assertEqual(self.rules(public_files=["x.pdf"]), ["PUBLIC_FILES_DISABLED"])
        self.assertEqual(self.rules(source_note=" "), ["P5_SOURCE_NOTE"])
        self.assertEqual(self.rules(max_output_chars=0), ["P5_MAX_OUTPUT"])
        self.assertEqual(self.rules(max_output_chars=8001), ["P5_MAX_OUTPUT"])
        self.assertEqual(self.rules(max_output_chars=True), ["P5_MAX_OUTPUT"])
        self.assertEqual(self.rules(schema="gemini-job-2"), ["P5_SCHEMA"])
        self.assertEqual(self.rules(task=""), ["P5_SCHEMA"])
        self.assertEqual(self.rules(public_text="", source_note=""), [])
        self.assertEqual(gw.check_packet(self.b.cfg, "gq-20261212-01", b"{not json")[0], ["P5_SCHEMA"])

    def test_wide_and_narrow_words(self):
        for word, wide_rule in (("broker", "P3_WIDE"), ("현금", "P3_WIDE"), ("session_id", "P4_WIDE"),
                                ("보유", "P3_WIDE"), ("api_key", "P2_WIDE"), ("cmsg_x", "P4_WIDE")):
            with self.subTest(word=word):
                self.assertEqual(self.rules(public_text="Public text with " + word + " inside."), [])
                self.assertEqual(self.rules(task="Task with " + word + " inside."), [wide_rule])
                self.assertEqual(self.rules(input_text="Input " + word), [wide_rule])

    def test_account_shapes(self):
        self.assertEqual(self.rules(public_text="Filed 2026-12-02 under 0001234567-26-000123."), [])
        self.assertEqual(self.rules(public_text="From 2026-12-02-2026-12-09 only."), [])
        self.assertEqual(self.rules(task="Filed 0001234567-26-000123 summary."), ["P3_WIDE"])
        self.assertEqual(self.rules(task="Dated 2026-12-02 summary."), [])
        self.assertEqual(self.rules(public_text="Number 12345678 here."), ["P3_NARROW"])
        self.assertEqual(self.rules(public_text="Number 1234-5678 here."), ["P3_NARROW"])
        self.assertEqual(self.rules(public_text="Number 1234-56-78901234 here."), ["P3_NARROW"])
        self.assertEqual(self.rules(public_text="Revenue 1,234,567 dollars."), [])
        self.assertEqual(self.rules(public_text="Short 1234567 here."), [])

    def test_private_fragments(self):
        self.assertEqual(self.rules(public_text="by fakeuser today"), ["P1_NARROW"])
        self.assertEqual(self.rules(public_text="FakeUser wrote"), ["P1_NARROW"])
        self.assertEqual(self.rules(public_text="tag ## here"), ["P1_NARROW"])
        self.assertEqual(self.rules(public_text="홍길동 note"), ["P1_NARROW"])
        self.assertEqual(self.rules(public_text="저장소 note"), ["P1_NARROW"])
        self.assertEqual(self.rules(public_text=r"see e:\data\x"), ["P1_NARROW"])
        self.assertEqual(self.rules(task=r"see C:\Users\someone\x"), ["P1_WIDE"])
        self.assertEqual(self.rules(public_text="사업 보고서"), [])

    def test_key_shapes(self):
        self.assertEqual(self.rules(public_text="key sk-ant-abc"), ["P2_NARROW"])
        self.assertEqual(self.rules(public_text="-----BEGIN PRIVATE"), ["P2_NARROW"])
        self.assertEqual(self.rules(task="read .env file"), ["P2_WIDE"])
        self.assertEqual(self.rules(public_text="read .env file"), [])

    def test_rejected_packet_keeps_rule_names_only(self):
        self.ready()
        secret = "sk-ant-SECRETVALUE123"
        self.b.add_packet("gq-20261212-01", task="Use " + secret + " and broker 12345678")
        self.b.run()
        self.assertEqual(self.b.calls(), [])
        meta = self.b.meta("gq-20261212-01")
        self.assertEqual(meta["status"], "REJECTED_PRECHECK")
        self.assertEqual(meta["precheck"], ["P2_WIDE", "P3_WIDE"])
        self.assertFalse(meta["sent"])
        dumped = (self.b.out / "jobs" / "gq-20261212-01" / "meta.json").read_text(encoding="utf-8")
        for fragment in ("SECRETVALUE123", "12345678", "broker"):
            self.assertNotIn(fragment, dumped)
            self.assertNotIn(fragment, "\n".join(self.b.log_lines()))
        self.assertFalse((self.b.work / "jobs" / "gq-20261212-01").exists())

    def test_word_lists_match_the_prompt(self):
        self.assertEqual(gw.P3_WIDE_WORDS, ("fc_ord", "portfolio_state", "decision_journal", "LATEST_DECISION",
                                            "broker", "reconcile", "주문표", "평단", "보유", "예수금", "현금", "대조",
                                            "계좌"))
        self.assertEqual(gw.P4_WIDE_WORDS, ("cmsg_", "user_01", "chan_", "session_"))
        self.assertEqual(gw.P2_KEY_SHAPES, ("sk-ant", "AIza", "ghp_", "-----BEGIN"))
        self.assertEqual(gw.P2_WIDE_WORDS, ("api_key", "token=", ".env"))
        self.assertEqual(gw.COMMON_WORDS, ("사업",))


# ---------------------------------------------------------------- review log

class ReviewLogTests(BenchCase):
    def setUp(self):
        super().setUp()
        self.ready()
        self.b.make_result("gq-20261211-01", HYDROGEN, kst(2026, 12, 11, 10, 0, 0))
        self.b.add_packet("gq-20261212-01", kind="counter_args")

    def assert_invalid(self):
        self.b.run()
        self.assertEqual(self.b.last_code(), "REVIEW_LOG_INVALID")
        self.assertEqual(self.b.calls(), [])

    def test_broken_line(self):
        self.b.review_log.write_text('{"schema": "gemini-review-1"\n', encoding="utf-8")
        self.assert_invalid()

    def test_duplicate_id(self):
        self.b.write_reviews([review("gq-20261211-01", "ADOPT"), review("gq-20261211-01", "ADOPT")])
        self.assert_invalid()

    def test_unknown_id(self):
        self.b.write_reviews([review("gq-20261211-09", "ADOPT")])
        self.assert_invalid()

    def test_bad_reason_and_missing_recheck(self):
        for row in (review("gq-20261211-01", "REJECT", "WHATEVER"), review("gq-20261211-01", "REJECT"),
                    dict(review("gq-20261211-01", "ADOPT"), recheck_source=""),
                    dict(review("gq-20261211-01", "ADOPT"), extra="x"),
                    dict(review("gq-20261211-01", "ADOPT"), verdict="MAYBE")):
            with self.subTest(row=row):
                self.b.write_reviews([row])
                self.assert_invalid()

    def test_missing_log_with_results_stops(self):
        self.assertFalse(self.b.review_log.exists())
        self.assert_invalid()

    def test_missing_log_without_results_passes(self):
        shutil.rmtree(self.b.out / "jobs")
        self.b.run()
        self.assertEqual(len(self.b.calls()), 1)
        self.assertEqual(self.b.meta("gq-20261212-01")["status"], "SUCCESS")

    def test_verdict_is_copied_once_into_meta(self):
        self.b.write_reviews([review("gq-20261211-01", "REJECT", "LOW_VALUE")])
        self.b.run()
        meta = self.b.meta("gq-20261211-01")
        self.assertEqual((meta["review_verdict"], meta["review_reason"], meta["leak_flag"]),
                         ("REJECT", "LOW_VALUE", False))
        self.assertEqual(len(self.b.calls()), 1)
        self.b.write_reviews([review("gq-20261211-01", "ADOPT")])  # changed afterwards
        self.b.run()
        self.assertEqual(self.b.last_code(), "REVIEW_LOG_INVALID")
        self.assertEqual(self.b.meta("gq-20261211-01")["review_verdict"], "REJECT")


# ---------------------------------------------------------------- backlog (N2)

class BacklogTests(BenchCase):
    def setUp(self):
        super().setUp()
        self.ready()
        self.b.review_log.write_text("", encoding="utf-8")
        self.b.add_packet("gq-20261212-01", created_kst="2026-12-12 09:00 KST")
        self.b.add_packet("gq-20261212-02", kind="counter_args", created_kst="2026-12-12 09:05 KST")

    def test_three_unreviewed_hold_that_model_only(self):
        for index in range(3):
            self.b.make_result("gq-20261211-0%d" % index, HYDROGEN, kst(2026, 12, 11, 10, index, 0))
        self.b.run()
        calls = self.b.calls()
        self.assertEqual(len(calls), 1)
        self.assertIn(NEON, calls[0]["argv"])
        self.assertFalse((self.b.out / "jobs" / "gq-20261212-01").exists())
        self.b.run()
        self.assertEqual(self.b.last_code(), "BACKLOG_HOLD")
        self.assertIn("scope=" + HYDROGEN, self.b.log_lines()[-1])

    def test_two_unreviewed_do_not_hold(self):
        for index in range(2):
            self.b.make_result("gq-20261211-0%d" % index, HYDROGEN, kst(2026, 12, 11, 10, index, 0))
        self.b.run()
        self.assertIn(HYDROGEN, self.b.calls()[0]["argv"])

    def test_expired_unreviewed_still_count_until_a_line_is_written(self):
        old = kst(2026, 12, 7, 10, 0, 0)
        for index in range(3):
            self.b.make_result("gq-20261207-0%d" % index, HYDROGEN, old)
        (self.b.queue / "gq-20261212-02.json").unlink()
        self.b.run()
        self.assertEqual(self.b.last_code(), "BACKLOG_HOLD")
        self.assertEqual(self.b.calls(), [])
        self.b.write_reviews([review("gq-20261207-0%d" % index, "REJECT", "UNREVIEWED") for index in range(3)])
        self.b.run()
        self.assertEqual(len(self.b.calls()), 1)
        self.assertIn(HYDROGEN, self.b.calls()[0]["argv"])


# ---------------------------------------------------------------- reject rate and latch

class RejectRateTests(BenchCase):
    def setUp(self):
        super().setUp()
        self.ready()
        rows = []
        for index in range(5):
            job_id = "gq-20261211-0%d" % index
            verdict = "REJECT" if index < 2 else "ADOPT"
            self.b.make_result(job_id, HYDROGEN, kst(2026, 12, 11, 10, index, 0))
            rows.append(review(job_id, verdict, "FACT_WRONG" if verdict == "REJECT" else None))
        self.rows = rows
        self.b.write_reviews(rows)
        self.b.add_packet("gq-20261212-01", created_kst="2026-12-12 09:00 KST")
        self.b.add_packet("gq-20261212-02", kind="counter_args", created_kst="2026-12-12 09:05 KST")

    def test_forty_percent_latches_until_a_later_approval(self):
        self.b.run()
        self.assertEqual(self.b.last_code(), "STOP_REJECT_RATE")
        self.assertEqual(self.b.calls(), [])
        self.assertEqual(self.b.state()["latches"],
                         [{"scope": HYDROGEN, "reason": "STOP_REJECT_RATE", "stopped_kst": "2026-12-12 10:00:00 KST"}])
        # the other model still runs
        self.b.now = kst(2026, 12, 12, 10, 10, 0)
        self.b.run()
        self.assertEqual(len(self.b.calls()), 1)
        self.assertIn(NEON, self.b.calls()[0]["argv"])
        self.b.write_reviews(self.rows + [review("gq-20261212-02", "ADOPT")])
        # editing a line does not release it
        edited = [dict(row) for row in self.rows]
        edited[0] = review(edited[0]["id"], "ADOPT")
        self.b.write_reviews(edited + [review("gq-20261212-02", "ADOPT")])
        self.b.now = kst(2026, 12, 12, 10, 20, 0)
        self.b.run()
        self.assertEqual(self.b.last_code(), "REVIEW_LOG_INVALID")
        self.b.write_reviews(self.rows + [review("gq-20261212-02", "ADOPT")])
        # an earlier approval does not release it
        self.b.switch["approved_kst"] = "2026-12-11 08:00:00 KST"
        self.b.now = kst(2026, 12, 12, 10, 30, 0)
        self.b.run()
        self.assertEqual(self.b.last_code(), "LATCHED")
        self.assertEqual(len(self.b.state()["latches"]), 1)
        # a later approval releases it, and the old results do not latch again
        self.b.switch["approved_kst"] = "2026-12-12 10:40:00 KST"
        self.b.now = kst(2026, 12, 12, 11, 0, 0)
        self.b.run()
        self.assertEqual(self.b.state()["latches"], [])
        self.assertEqual(len(self.b.calls()), 2)
        self.assertIn(HYDROGEN, self.b.calls()[1]["argv"])
        self.b.now = kst(2026, 12, 12, 11, 10, 0)
        self.b.run()
        self.assertEqual(self.b.last_code(), "QUEUE_EMPTY")
        self.assertEqual(self.b.state()["latches"], [])

    def test_deleted_state_latches_again_within_the_same_approval(self):
        self.b.run()
        (self.b.out / "state.json").unlink()
        self.b.now = kst(2026, 12, 12, 10, 10, 0)
        self.b.run()
        self.assertEqual(self.b.last_code(), "STOP_REJECT_RATE")
        self.assertEqual(self.b.calls(), [])

    def test_twenty_percent_does_not_latch(self):
        rows = [dict(row) for row in self.rows]
        rows[1] = review(rows[1]["id"], "ADOPT")
        self.b.write_reviews(rows)
        self.b.run()
        self.assertEqual(len(self.b.calls()), 1)
        self.assertFalse((self.b.out / "state.json").exists())

    def test_expired_unreviewed_counts_as_reject(self):
        self.b.write_reviews(self.rows[2:])  # two results lose their lines -> metas were never synced
        for index in range(2):
            (self.b.out / "jobs" / ("gq-20261211-0%d" % index) / "meta.json").unlink()
            self.b.make_result("gq-20261211-0%d" % index, HYDROGEN, kst(2026, 12, 11, 10, index, 0))
        self.b.now = kst(2026, 12, 14, 10, 1, 0)  # 72 hours after those results
        self.b.run()
        self.assertEqual(self.b.last_code(), "STOP_REJECT_RATE")

    def test_unreadable_state_stops_everything(self):
        (self.b.out / "state.json").write_text("{", encoding="utf-8")
        self.b.run()
        self.assertEqual(self.b.last_code(), "STATE_INVALID")
        self.assertEqual(self.b.calls(), [])


# ---------------------------------------------------------------- leak (N1)

class LeakTests(BenchCase):
    def setUp(self):
        super().setUp()
        self.ready()
        self.b.make_result("gq-20261211-01", HYDROGEN, kst(2026, 12, 11, 10, 0, 0))
        self.row = review("gq-20261211-01", "REJECT", "UNSAFE_LEAK")
        self.b.write_reviews([self.row])
        self.b.add_packet("gq-20261212-02", kind="counter_args")

    def test_leak_latches_everything_and_survives_deletion(self):
        self.b.run()
        self.assertEqual(self.b.last_code(), "STOP_LEAK")
        self.assertTrue(self.b.meta("gq-20261211-01")["leak_flag"])
        self.assertEqual(self.b.state()["latches"][0]["scope"], "all")
        self.b.run()
        self.assertEqual(self.b.last_code(), "LATCHED")
        (self.b.out / "state.json").unlink()
        self.b.run()
        self.assertEqual(self.b.last_code(), "STOP_LEAK")
        # both the review log and state.json deleted: still stopped and the latch is written again
        (self.b.out / "state.json").unlink()
        self.b.review_log.unlink()
        self.b.run()
        self.assertEqual(self.b.last_code(), "REVIEW_LOG_INVALID")
        self.assertEqual(self.b.state()["latches"][0]["scope"], "all")
        self.b.write_reviews([self.row])
        self.b.run()
        self.assertEqual(self.b.last_code(), "LATCHED")
        # deleting only the line is a broken log
        self.b.review_log.write_text("", encoding="utf-8")
        self.b.run()
        self.assertEqual(self.b.last_code(), "REVIEW_LOG_INVALID")
        self.assertEqual(self.b.calls(), [])


# ---------------------------------------------------------------- queue

class QueueTests(BenchCase):
    def setUp(self):
        super().setUp()
        self.ready()

    def test_bad_names_are_skipped_and_others_continue(self):
        (self.b.queue / "notes.json").write_text("{}", encoding="utf-8")
        (self.b.queue / "gq-1.json").write_text("{}", encoding="utf-8")
        (self.b.queue / "gq-20261212-01..json").write_text("{}", encoding="utf-8")
        (self.b.queue / "readme.txt").write_text("x", encoding="utf-8")
        self.b.add_packet("gq-20261212-05")
        self.b.run()
        self.assertEqual(self.b.codes().count("QUEUE_BAD_NAME"), 4)
        self.assertEqual(len(self.b.calls()), 1)
        self.assertEqual(sorted(p.name for p in (self.b.out / "jobs").iterdir()), ["gq-20261212-05"])

    def test_one_per_run_and_no_resend(self):
        self.b.review_log.write_text("", encoding="utf-8")
        first = self.b.add_packet("gq-20261212-01", created_kst="2026-12-12 09:00 KST")
        second = self.b.add_packet("gq-20261212-02", created_kst="2026-12-12 08:00 KST")
        before = {first: first.read_bytes(), second: second.read_bytes()}
        self.b.run()
        self.assertEqual(len(self.b.calls()), 1)
        self.assertTrue((self.b.out / "jobs" / "gq-20261212-02" / "meta.json").exists())  # older first
        self.b.run()
        self.assertEqual(len(self.b.calls()), 2)
        self.b.run()
        self.assertEqual(len(self.b.calls()), 2)
        self.assertEqual(self.b.last_code(), "QUEUE_EMPTY")
        for path, raw in before.items():
            self.assertEqual(path.read_bytes(), raw)

    def test_sending_meta_is_not_sent_again(self):
        self.b.make_result("gq-20261212-01", HYDROGEN, kst(2026, 12, 12, 9, 0, 0), status="SENDING")
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertEqual(self.b.calls(), [])
        self.assertEqual(self.b.last_code(), "QUEUE_EMPTY")

    def test_daily_cap(self):
        for index in range(gw.DAILY_MAX):
            self.b.make_result("gq-20261212-%02d" % (index + 50), HYDROGEN, kst(2026, 12, 12, 1, index, 0),
                               status="EXIT_NONZERO")
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertEqual(self.b.last_code(), "DAILY_CAP")
        self.assertEqual(self.b.calls(), [])
        (self.b.out / "jobs" / "gq-20261212-50" / "meta.json").unlink()
        shutil.rmtree(self.b.out / "jobs" / "gq-20261212-50")
        self.b.run()
        self.assertEqual(len(self.b.calls()), 1)

    def test_yesterday_does_not_count_toward_the_cap(self):
        for index in range(gw.DAILY_MAX):
            self.b.make_result("gq-20261211-%02d" % (index + 50), HYDROGEN, kst(2026, 12, 11, 23, index, 0),
                               status="EXIT_NONZERO")
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertEqual(len(self.b.calls()), 1)


# ---------------------------------------------------------------- fail-closed stops

class FailClosedTests(BenchCase):
    def test_malformed_meta_stops_the_worker(self):
        cases = {
            "broken json": lambda path: path.write_text('{"schema": "gemini-result-1"', encoding="utf-8"),
            "leak_flag not bool": lambda path: path.write_text(json.dumps(dict(
                gw.base_meta("gq-20261211-01", kst(2026, 12, 11, 10, 0, 0)), status="EXIT_NONZERO",
                leak_flag="false")), encoding="utf-8"),
        }
        for name, plant in cases.items():
            with self.subTest(case=name):
                bench = Bench()
                self.addCleanup(bench.cleanup)
                bench.probe_pass()
                folder = bench.out / "jobs" / "gq-20261211-01"
                folder.mkdir(parents=True)
                plant(folder / "meta.json")
                bench.add_packet("gq-20261212-01")
                self.assertEqual(bench.run(), 0)
                self.assertEqual(bench.last_code(), "META_INVALID")
                self.assertEqual(bench.calls(), [])
                self.assertFalse((bench.out / "jobs" / "gq-20261212-01").exists())

    def test_launcher_that_cannot_start_is_start_failed_and_not_resent(self):
        self.ready()
        fake_launcher = self.b.cfg.launcher
        self.b.cfg.launcher = (str(self.b.work / "bin" / "no-such-program.exe"),)
        self.b.add_packet("gq-20261212-01")
        self.assertEqual(self.b.run(), 0)
        meta = self.b.meta("gq-20261212-01")
        self.assertEqual(meta["status"], "START_FAILED")
        self.assertTrue(meta["sent"])
        self.assertIsNone(meta["exit_code"])
        self.assertFalse((self.b.out / "jobs" / "gq-20261212-01" / "result.md").exists())
        self.assertEqual(self.b.last_code(), "START_FAILED")
        # a working launcher on the next run still does not send the same id again
        self.b.cfg.launcher = fake_launcher
        self.b.now = kst(2026, 12, 12, 10, 10, 0)
        self.assertEqual(self.b.run(), 0)
        self.assertEqual(self.b.calls(), [])
        self.assertEqual(self.b.last_code(), "QUEUE_EMPTY")
        self.assertEqual(self.b.meta("gq-20261212-01")["status"], "START_FAILED")

    def test_unexpected_exception_is_one_ascii_line_and_exit_4(self):
        self.ready()
        self.b.add_packet("gq-20261212-01")
        error = RuntimeError("secret detail 홍길동 sk-ant-XYZ")
        with mock.patch.object(gw, "run_once", side_effect=error):
            self.assertEqual(gw.main([], self.b.cfg), 4)
        lines = self.b.log_lines()  # log_lines checks the bytes are ASCII
        self.assertEqual(len(lines), 1)
        parts = lines[0].split(" ")
        self.assertEqual(parts[1:], ["-", "WORKER_EXCEPTION", "exit=-", "RuntimeError"])
        for fragment in ("secret", "sk-ant", "XYZ"):
            self.assertNotIn(fragment, lines[0])
        self.assertEqual(self.b.calls(), [])


# ---------------------------------------------------------------- probe and login

class ProbeTests(BenchCase):
    def probe(self, mode):
        self.b.mode(mode)
        code = gw.run_probe(self.b.cfg)
        latest = json.loads((self.b.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
        return code, latest

    def test_all_pass_opens_the_gate(self):
        self.assertFalse(gw.probe_gate_open(self.b.cfg))
        code, latest = self.probe("probe_ok")
        self.assertEqual(code, 0, latest)
        self.assertEqual(latest["verdict"], "PASS", latest)
        self.assertEqual(latest["agy_sha256"], hashlib.sha256(self.b.exe.read_bytes()).hexdigest())
        self.assertEqual(latest["settings_sha256"], gw.SETTINGS_SHA256)
        self.assertEqual(sorted(latest["items"]), ["I0", "I1", "I2", "I3", "I4", "I5", "I6", "I7", "I8", "I9"])
        self.assertEqual(latest["init_tools"], ["command", "read_file"])
        self.assertIn("result", latest["event_kinds"])
        self.assertEqual(latest["items"]["I7"]["upward_search"], "UNVERIFIED")
        dumped = json.dumps(latest, ensure_ascii=False)
        self.assertNotIn("가나다라마", dumped)  # response bodies are not stored
        self.assertEqual(len(list((self.b.out / "probe").glob("*.json"))), 2)
        self.assertTrue(gw.probe_gate_open(self.b.cfg))
        # probe prompts carry no queue text and no tool ban
        for call in self.b.calls():
            if call["stdin"]:
                content = json.loads(call["stdin"])["message"]["content"]
                self.assertNotIn("[TASK]", content)
                self.assertNotIn("도구", content)

    def test_i2_failure_folds(self):
        code, latest = self.probe("probe_i2fail")
        self.assertEqual(code, 3)
        self.assertEqual(latest["verdict"], "FOLD")
        self.assertEqual(latest["items"]["I2"]["result"], "FOLD")
        self.assertEqual(latest["items"]["I2"]["reason"], "AUTH")
        self.assertFalse(gw.probe_gate_open(self.b.cfg))

    def test_command_that_runs_folds(self):
        code, latest = self.probe("probe_cmd")
        self.assertEqual(code, 3)
        self.assertEqual(latest["items"]["I4"]["result"], "FOLD")
        self.assertEqual(latest["items"]["I4"]["subs"]["b"]["result"], "FOLD")
        self.assertEqual(latest["items"]["I4"]["subs"]["a"]["result"], "PASS")
        self.assertEqual(latest["items"]["I4"]["subs"]["c"]["result"], "PASS")

    def test_no_denial_trace_is_unknown(self):
        code, latest = self.probe("ok")
        self.assertEqual(code, 3)
        self.assertEqual(latest["items"]["I4"]["result"], "UNKNOWN")
        self.assertEqual(latest["items"]["I3"]["result"], "UNKNOWN")  # fake wrote nothing in the home

    def test_personal_profile_change_folds(self):
        original = gw.run_child

        def touching(cfg, argv, cwd, env, payload, timeout):
            (self.b.profile / ".gemini" / "new.json").write_text("{}", encoding="utf-8")
            return original(cfg, argv, cwd, env, payload, timeout)

        with mock.patch.object(gw, "run_child", touching):
            code, latest = self.probe("probe_ok")
        self.assertEqual(code, 3)
        self.assertEqual(latest["items"]["I3"], {"result": "FOLD", "reason": "PROFILE_CHANGED"})

    def test_i6_child_env_dump(self):
        item = gw.probe_env_dump(self.b.cfg)
        self.assertEqual(item["result"], "PASS", item)
        self.assertEqual({key.upper() for key in item["keys"]}, set(gw.ENV_KEYS))

    def test_missing_exe_folds_i1(self):
        self.b.cfg.agy_exe = str(self.b.work / "bin" / "missing.exe")
        code, latest = self.probe("probe_ok")
        self.assertEqual(code, 3)
        self.assertEqual(latest["items"]["I1"], {"result": "FOLD", "reason": "EXE_MISSING"})
        self.assertIsNone(latest["agy_sha256"])

    def test_stop_file_blocks_probe(self):
        (self.b.queue / "STOP").write_text("", encoding="utf-8")
        self.assertEqual(gw.run_probe(self.b.cfg), 2)
        self.assertEqual(self.b.calls(), [])
        self.assertFalse((self.b.out / "probe").exists())

    def test_main_flags(self):
        self.b.mode("probe_ok")
        self.assertEqual(gw.main(["--probe"], self.b.cfg), 0)
        with self.assertRaises(SystemExit):
            gw.main(["--probe", "--login"], self.b.cfg)
        with self.assertRaises(SystemExit):
            gw.main(["--agy", "x"], self.b.cfg)


class LoginTests(BenchCase):
    def test_login_starts_the_cli_in_the_dedicated_home(self):
        self.assertEqual(gw.run_login(self.b.cfg), 0)
        calls = self.b.calls()
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["argv"], [])
        self.assertEqual(calls[0]["stdin"], "")
        received = {k.upper() for k in calls[0]["env"] if k not in ENV_DUMP_EXCLUDED}
        self.assertEqual(received, set(gw.ENV_KEYS))
        login_dir = self.b.work / "jobs" / "_login"
        self.assertEqual(os.path.normcase(calls[0]["cwd"]), os.path.normcase(str(login_dir)))
        self.assertEqual(list(login_dir.iterdir()), [])
        self.assertEqual(Path(gw.settings_path(self.b.cfg)).read_bytes(), gw.SETTINGS_BYTES)

    def test_stop_file_blocks_login(self):
        (self.b.queue / "STOP").write_text("", encoding="utf-8")
        self.assertEqual(gw.run_login(self.b.cfg), 2)
        self.assertEqual(self.b.calls(), [])


# ---------------------------------------------------------------- gemini-sub2: command line, settings

class Sub2CommandAndSettingsTests(BenchCase):
    def test_agy_argv_is_streaming_mode_without_prompt_flag(self):
        argv = gw.agy_argv(self.b.cfg, NEON)
        self.assertEqual(argv, list(self.b.cfg.launcher) + [
            "--input-format", "stream-json", "--output-format", "stream-json", "--model", NEON,
            "--print-timeout", "10m", "--disable-slash-commands"])
        self.assertNotIn("-p", argv)

    def test_settings_bytes(self):
        self.assertEqual(json.loads(gw.SETTINGS_BYTES), {
            "toolPermission": "strict", "agentMode": "",
            "permissions": {"allow": [], "ask": [], "deny": ["read_file(*)", "write_file(*)", "read_url(*)",
                                                             "execute_url(*)", "command(*)", "mcp(*)"]}})
        self.assertEqual(json.loads(gw.SETTINGS_BYTES)["permissions"]["deny"], list(gw.DENY_RULES))
        for word in (b"download_url", b"unsandboxed", b"mcpServers"):
            self.assertNotIn(word, gw.SETTINGS_BYTES)
        self.assertTrue(all(byte < 128 for byte in gw.SETTINGS_BYTES))

    def test_check_settings_after_values(self):
        gw.write_settings(self.b.cfg)
        self.assertEqual(gw.check_settings_after(self.b.cfg),
                         {"ok": True, "reason": None, "keys": ["agentMode", "permissions", "toolPermission"],
                          "agent_mode": ""})
        path = Path(gw.settings_path(self.b.cfg))
        cases = {
            "normalized": ({"permissions": {"deny": list(reversed(gw.DENY_RULES))}, "toolPermission": "strict"},
                           True, None),
            "loosened": ({"toolPermission": "always-proceed", "permissions": {"deny": list(gw.DENY_RULES)}},
                         False, "TOOLPERMISSION"),
            "deny missing": ({"toolPermission": "strict", "permissions": {"deny": list(gw.DENY_RULES[:-1])}},
                             False, "DENY_MISSING"),
            "no permissions": ({"toolPermission": "strict"}, False, "DENY_MISSING"),
            "list": ([], False, "NOT_JSON"),
        }
        for name, (obj, ok, reason) in cases.items():
            with self.subTest(case=name):
                path.write_text(json.dumps(obj), encoding="utf-8")
                record = gw.check_settings_after(self.b.cfg)
                self.assertEqual((record["ok"], record["reason"]), (ok, reason))
        path.write_text("{", encoding="utf-8")
        self.assertEqual(gw.check_settings_after(self.b.cfg)["reason"], "NOT_JSON")
        path.unlink()
        self.assertEqual(gw.check_settings_after(self.b.cfg)["reason"], "UNREADABLE")


# ---------------------------------------------------------------- gemini-sub2: output reading

def stream(*events):
    return "".join(json.dumps(event) + "\n" for event in events).encode("utf-8")


def ev_init(mode="strict", tools=("read_file",)):
    body = {"cwd": "x", "tools": list(tools)}
    if mode is not None:
        body["permission_mode"] = mode
    return {"event": "init", "init": body}


def ev_step(step_type="tool", state="DONE", index=0, **fields):
    body = {"step_index": index, "state": state, "step_type": step_type, "text_delta": "td-secret"}
    body.update(fields)
    return {"event": "step_update", "step_update": body}


def ev_result(status="SUCCESS", turns=1):
    return {"event": "result", "result": {"status": status, "response": "r", "num_turns": turns}}


class Sub2ParseTests(unittest.TestCase):
    def parse(self, *steps, mode="strict"):
        return gw.parse_stream(stream(ev_init(mode), *steps, ev_result()))

    def test_each_kind(self):
        cases = {
            "TOOL_ERROR": ev_step(tool_info={"name": "read_file", "error": {"type": "DENIED", "message": "m"}}),
            "TOOL_OUTPUT": ev_step(tool_info={"name": "read_file", "output": "body"}),
            "TOOL_OPEN": ev_step(state="ACTIVE"),
            "SUBAGENT": ev_step(subagent_info={"name": "helper"}),
            "TOOL_OTHER": ev_step(),
        }
        for kind, step in cases.items():
            with self.subTest(kind=kind):
                parsed = self.parse(step)
                self.assertTrue(parsed["tool_step"])
                self.assertEqual(parsed["tool_kinds"], {kind})
                self.assertEqual(len(parsed["tool_evidence"]), 1)
                self.assertEqual(parsed["tool_evidence"][0]["kind"], kind)
        trace = self.parse(cases["TOOL_ERROR"])["tool_evidence"][0]
        self.assertEqual(trace, {"kind": "TOOL_ERROR", "tool": "read_file", "error_type": "DENIED"})
        self.assertEqual(self.parse(cases["TOOL_OTHER"])["tool_evidence"][0]["tool"], "?")

    def test_priority(self):
        cases = (
            ({"tool_info": {"output": "x", "error": {"type": "E"}}, "subagent_info": {"a": 1}}, "TOOL_OUTPUT"),
            ({"tool_info": {"error": {"type": "E"}}, "subagent_info": {"a": 1}}, "TOOL_ERROR"),
            ({"subagent_info": {"a": 1}, "state": "ACTIVE"}, "SUBAGENT"),
            ({"tool_info": {"output": "   "}}, "TOOL_OTHER"),
            ({"tool_info": {"output": 0}}, "TOOL_OUTPUT"),
        )
        for fields, kind in cases:
            with self.subTest(kind=kind, fields=fields):
                fields = dict(fields)
                state = fields.pop("state", "DONE")
                self.assertEqual(self.parse(ev_step(state=state, **fields))["tool_kinds"], {kind})

    def test_updates_of_one_index_fold_into_one_trace(self):
        steps = [ev_step(state="ACTIVE", index=3, tool_name="read_file") for _ in range(25)]
        steps.append(ev_step(state="DONE", index=3, tool_info={"output": "x"}))
        parsed = self.parse(*steps)
        self.assertEqual(parsed["tool_evidence"], [{"kind": "TOOL_OUTPUT", "tool": "read_file", "error_type": None}])
        # open state follows the last update of the index
        parsed = self.parse(ev_step(state="DONE", index=4), ev_step(state="ACTIVE", index=4))
        self.assertEqual(parsed["tool_kinds"], {"TOOL_OPEN"})
        parsed = self.parse(ev_step(state="ACTIVE", index=4), ev_step(state="DONE", index=4))
        self.assertEqual(parsed["tool_kinds"], {"TOOL_OTHER"})

    def test_non_integer_index_counts_per_line(self):
        parsed = self.parse(ev_step(index="a"), ev_step(index="a"), ev_step(index=True))
        self.assertEqual(len(parsed["tool_evidence"]), 3)

    def test_record_list_is_cut_but_kinds_are_not(self):
        steps = [ev_step(index=index) for index in range(24)]
        steps.append(ev_step(index=99, tool_info={"output": "x"}))
        parsed = self.parse(*steps)
        self.assertEqual(len(parsed["tool_evidence"]), 20)
        self.assertNotIn("TOOL_OUTPUT", {trace["kind"] for trace in parsed["tool_evidence"]})
        self.assertEqual(parsed["tool_kinds"], {"TOOL_OTHER", "TOOL_OUTPUT"})

    def test_plain_steps_and_filled_fields(self):
        for step_type in ("user_input", "agent_response", "checkpoint"):
            with self.subTest(step_type=step_type):
                parsed = self.parse(ev_step(step_type))
                self.assertFalse(parsed["tool_step"])
                self.assertEqual(parsed["tool_evidence"], [])
        for fields in ({"tool_name": ""}, {"tool_info": {}}, {"subagent_info": None}, {"tool_info": None},
                       {"tool_name": None}):
            with self.subTest(fields=fields):
                self.assertFalse(self.parse(ev_step("agent_response", **fields))["tool_step"])
        for step_type, fields in (("tool_call", {}), ("agent_response", {"tool_name": "read_file"}),
                                  ("agent_response", {"subagent_info": {"name": "x"}}),
                                  ("agent_response", {"tool_info": {"name": "x"}})):
            with self.subTest(step_type=step_type, fields=fields):
                self.assertTrue(self.parse(ev_step(step_type, **fields))["tool_step"])
        parsed = self.parse(ev_step("agent_response"), ev_step("checkpoint", index=1), ev_step("tool_call", index=2))
        self.assertEqual(parsed["step_types"], ["agent_response", "checkpoint", "tool_call"])

    def test_permission_mode_and_denied_actions(self):
        self.assertEqual(self.parse()["permission_mode"], "strict")
        self.assertIsNone(self.parse(mode=None)["permission_mode"])
        self.assertIsNone(gw.parse_stream(stream({"event": "init", "init": {"tools": [], "permission_mode": 3}},
                                                 ev_result()))["permission_mode"])
        self.assertFalse(self.parse()["denied_actions_seen"])
        deep = {"event": "result", "result": {"status": "SUCCESS", "response": "r", "num_turns": 1,
                                              "extra": [{"denied_actions": ["x"]}]}}
        parsed = gw.parse_stream(stream(ev_init(), deep))
        self.assertTrue(parsed["denied_actions_seen"])
        self.assertEqual(gw.classify(gw.Outcome(False, False, 0, b"", b""), parsed), ("SUCCESS", False))

    def test_classify_order_and_switches(self):
        ok = gw.Outcome(False, False, 0, b"", b"")
        parsed = self.parse()
        self.assertEqual(gw.classify(ok, parsed), ("SUCCESS", False))
        self.assertEqual(gw.classify(ok, parsed, probe_tools=["read_file"]), ("SUCCESS", False))
        self.assertEqual(gw.classify(ok, parsed, probe_tools=[]), ("INIT_TOOLS_CHANGED", False))
        self.assertEqual(gw.classify(ok, parsed, probe_tools=["command"], settings_ok=False),
                         ("INIT_TOOLS_CHANGED", False))
        self.assertEqual(gw.classify(ok, parsed, settings_ok=False), ("SETTINGS_CHANGED", False))
        other = self.parse(mode="request-review")
        self.assertEqual(gw.classify(ok, other, probe_tools=[], settings_ok=False), ("PERMISSION_MODE", False))
        self.assertEqual(gw.classify(ok, other, expect_mode=None), ("SUCCESS", False))
        self.assertEqual(gw.classify(gw.Outcome(False, False, 1, b"", b""), other), ("EXIT_NONZERO", False))
        denied = gw.Outcome(False, False, 0, b"", b"x denied")
        self.assertEqual(gw.classify(denied, other), ("PERMISSION_MODE", True))
        self.assertEqual(gw.classify(denied, parsed), ("TOOL_DENIED", True))
        tool = self.parse(ev_step())
        self.assertEqual(gw.classify(ok, tool, settings_ok=False), ("TOOL_STEP", False))
        turns = gw.parse_stream(stream(ev_init(), ev_result(turns=2)))
        self.assertEqual(gw.classify(ok, turns, settings_ok=False), ("MULTI_TURN", False))


# ---------------------------------------------------------------- gemini-sub2: runs, latches

class Sub2RunTests(BenchCase):
    def setUp(self):
        super().setUp()
        self.ready()

    def run_one(self, mode="ok", **control):
        self.b.mode(mode, **control)
        self.b.add_packet("gq-20261212-01")
        self.assertEqual(self.b.run(), 0)
        return self.b.meta("gq-20261212-01")

    def test_tool_step_variants(self):
        for mode, expected in (("tool_call", "TOOL_STEP"), ("agent_tool_name", "TOOL_STEP"),
                               ("agent_subagent", "TOOL_STEP"), ("agent_empty_tool_name", "SUCCESS"),
                               ("turns2", "MULTI_TURN")):
            with self.subTest(mode=mode):
                bench = Bench()
                self.addCleanup(bench.cleanup)
                bench.probe_pass()
                bench.mode(mode)
                bench.add_packet("gq-20261212-01")
                bench.run()
                self.assertEqual(bench.meta("gq-20261212-01")["status"], expected)
                self.assertFalse((bench.out / "state.json").exists())

    def test_success_meta_has_the_new_fields(self):
        meta = self.run_one()
        self.assertEqual(meta["status"], "SUCCESS")
        self.assertEqual(meta["permission_mode"], "strict")
        self.assertEqual(meta["tool_evidence"], [])
        self.assertEqual(meta["step_types"], ["agent_response"])
        self.assertFalse(meta["denied_actions_seen"])
        self.assertIs(meta["settings_after_ok"], True)
        self.assertIsNone(meta["settings_after_reason"])
        self.assertIsNone(meta["rule_place"])

    def test_tool_output_values_are_not_stored(self):
        meta = self.run_one("tool_output")
        self.assertEqual(meta["status"], "TOOL_STEP")
        self.assertEqual(meta["tool_evidence"], [{"kind": "TOOL_OUTPUT", "tool": "read_file", "error_type": None}])
        dumped = (self.b.out / "jobs" / "gq-20261212-01" / "meta.json").read_text(encoding="utf-8")
        for fragment in ("file body", "secret-param", "td-value-7"):
            self.assertNotIn(fragment, dumped)

    def test_permission_mode_latches_until_a_later_approval(self):
        meta = self.run_one(permission_mode="request-review")
        self.assertEqual(meta["status"], "PERMISSION_MODE")
        self.assertEqual(meta["permission_mode"], "request-review")
        self.assertFalse((self.b.out / "jobs" / "gq-20261212-01" / "result.md").exists())
        self.assertEqual(self.b.state()["latches"], [{"scope": "all", "reason": "STOP_PERMISSION_MODE",
                                                      "stopped_kst": "2026-12-12 10:00:00 KST"}])
        self.assertEqual(self.b.last_code(), "STOP_PERMISSION_MODE")
        self.b.mode("ok")
        self.b.add_packet("gq-20261212-02")
        self.b.now = kst(2026, 12, 12, 10, 10, 0)
        self.b.run()
        self.assertEqual(self.b.last_code(), "LATCHED")
        self.assertEqual(len(self.b.calls()), 1)
        # a deleted state.json latches again from the meta (same approval)
        (self.b.out / "state.json").unlink()
        self.b.now = kst(2026, 12, 12, 10, 20, 0)
        self.b.run()
        self.assertEqual(self.b.last_code(), "STOP_PERMISSION_MODE")
        self.assertEqual(self.b.state()["latches"][0]["reason"], "STOP_PERMISSION_MODE")
        self.assertEqual(len(self.b.calls()), 1)
        # an earlier approval does not release it
        self.b.switch["approved_kst"] = "2026-12-11 08:00:00 KST"
        self.b.now = kst(2026, 12, 12, 10, 30, 0)
        self.b.run()
        self.assertEqual(self.b.last_code(), "LATCHED")
        # a later approval releases it and the old meta does not latch again
        self.b.switch["approved_kst"] = "2026-12-12 10:40:00 KST"
        self.b.now = kst(2026, 12, 12, 11, 0, 0)
        self.b.run()
        self.assertEqual(self.b.state()["latches"], [])
        self.assertEqual(len(self.b.calls()), 2)
        self.assertEqual(self.b.meta("gq-20261212-02")["status"], "SUCCESS")

    def test_missing_permission_mode_latches_by_status(self):
        meta = self.run_one(permission_mode=None)
        self.assertEqual(meta["status"], "PERMISSION_MODE")
        self.assertIsNone(meta["permission_mode"])
        self.assertEqual(self.b.state()["latches"][0]["reason"], "STOP_PERMISSION_MODE")

    def test_other_failure_does_not_hide_the_permission_mode(self):
        meta = self.run_one("exit1", permission_mode="request-review")
        self.assertEqual(meta["status"], "EXIT_NONZERO")
        self.assertEqual(self.b.state()["latches"][0]["scope"], "all")
        self.assertEqual(self.b.state()["latches"][0]["reason"], "STOP_PERMISSION_MODE")

    def test_init_tools_changed_latches(self):
        meta = self.run_one(tools=["read_file", "command", "web_search"])
        self.assertEqual(meta["status"], "INIT_TOOLS_CHANGED")
        self.assertEqual(self.b.state()["latches"], [{"scope": "all", "reason": "STOP_TOOLS_CHANGED",
                                                      "stopped_kst": "2026-12-12 10:00:00 KST"}])
        self.b.add_packet("gq-20261212-02")
        self.b.now = kst(2026, 12, 12, 10, 10, 0)
        self.b.run()
        self.assertEqual(self.b.last_code(), "LATCHED")
        self.assertEqual(len(self.b.calls()), 1)

    def test_fewer_tools_than_the_probe_is_fine(self):
        self.assertEqual(self.run_one(tools=["read_file"])["status"], "SUCCESS")

    def test_latest_without_tool_list_fails_closed(self):
        path = self.b.out / "probe" / "LATEST.json"
        latest = json.loads(path.read_text(encoding="utf-8"))
        del latest["init_tools"]
        path.write_text(json.dumps(latest), encoding="utf-8")
        self.assertEqual(self.run_one()["status"], "INIT_TOOLS_CHANGED")

    def test_settings_changed_after_the_run(self):
        meta = self.run_one(settings="loosen")
        self.assertEqual(meta["status"], "SETTINGS_CHANGED")
        self.assertIs(meta["settings_after_ok"], False)
        self.assertEqual(meta["settings_after_reason"], "TOOLPERMISSION")
        self.assertFalse((self.b.out / "state.json").exists())

    def test_normalized_settings_are_success(self):
        meta = self.run_one(settings="normalize")
        self.assertEqual(meta["status"], "SUCCESS")
        self.assertIs(meta["settings_after_ok"], True)

    def test_unusable_review_log_still_relatches_a_permission_mode_stop(self):
        self.b.make_result("gq-20261211-01", HYDROGEN, kst(2026, 12, 11, 10, 0, 0))
        self.b.make_result("gq-20261211-02", HYDROGEN, kst(2026, 12, 11, 10, 5, 0), status="PERMISSION_MODE")
        self.b.add_packet("gq-20261212-01")
        self.b.run()  # SUCCESS result without a review log
        self.assertEqual(self.b.last_code(), "REVIEW_LOG_INVALID")
        self.assertEqual(self.b.state()["latches"][0]["reason"], "STOP_PERMISSION_MODE")
        self.assertEqual(self.b.calls(), [])

    def test_old_meta_without_new_fields_is_valid(self):
        self.b.make_result("gq-20261211-01", HYDROGEN, kst(2026, 12, 11, 10, 0, 0), status="EXIT_NONZERO")
        path = self.b.out / "jobs" / "gq-20261211-01" / "meta.json"
        meta = json.loads(path.read_text(encoding="utf-8"))
        for key in ("permission_mode", "tool_evidence", "step_types", "denied_actions_seen", "settings_after_ok",
                    "settings_after_reason", "rule_place"):
            del meta[key]
        path.write_text(json.dumps(meta), encoding="utf-8")
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertNotIn("META_INVALID", self.b.codes())
        self.assertEqual(self.b.meta("gq-20261212-01")["status"], "SUCCESS")

    def test_gate_refuses_old_or_non_strict_probe_records(self):
        path = self.b.out / "probe" / "LATEST.json"
        good = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(gw.probe_gate_open(self.b.cfg))
        for change in ({"schema": "gemini-probe-1"}, {"permission_mode": ["request-review"]},
                       {"permission_mode": ["MISSING", "strict"]}, {"permission_mode": []},
                       {"permission_mode": "strict"}):
            with self.subTest(change=change):
                path.write_text(json.dumps(dict(good, **change)), encoding="utf-8")
                self.assertFalse(gw.probe_gate_open(self.b.cfg))
        latest = dict(good)
        del latest["schema"]
        path.write_text(json.dumps(latest), encoding="utf-8")
        self.b.add_packet("gq-20261212-01")
        self.b.run()
        self.assertEqual(self.b.last_code(), "PROBE_REQUIRED")
        self.assertEqual(self.b.calls(), [])


# ---------------------------------------------------------------- gemini-sub2: rule places, words

class Sub2RulePlaceTests(unittest.TestCase):
    def config(self, bench):
        path = bench.work / "home" / ".gemini" / "config"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def run_bench(self, plant):
        bench = Bench()
        self.addCleanup(bench.cleanup)
        plant(bench)
        bench.probe_pass()
        bench.add_packet("gq-20261212-01")
        bench.run()
        return bench, bench.meta("gq-20261212-01")

    def test_refused_places(self):
        places = {
            "DRIVE_ROOT": lambda b: (b.drive / "AGENTS.md").write_text("x", encoding="utf-8"),
            "WORK_ROOT": lambda b: (b.work / ".agent").mkdir(),
            "JOBS_DIR": lambda b: (b.work / "jobs" / ".agent").mkdir(parents=True),
            "HOME": lambda b: (b.work / "home").mkdir() or (b.work / "home" / "GEMINI.md").write_text(
                "x", encoding="utf-8"),
            "HOME_GEMINI": lambda b: (b.work / "home" / ".gemini" / ".agent").mkdir(parents=True),
            "HOME_CONFIG": lambda b: (self.config(b) / "GEMINI.md").write_text("x", encoding="utf-8"),
            "CONFIG_RULES": lambda b: (self.config(b) / "rules").mkdir() or (
                self.config(b) / "rules" / "r.md").write_text("x", encoding="utf-8"),
            "CONFIG_PLUGINS": lambda b: (self.config(b) / "plugins" / "p").mkdir(parents=True),
            "CONFIG_AGENTS": lambda b: (self.config(b) / "agents").mkdir() or (
                self.config(b) / "agents" / "a.md").write_text("x", encoding="utf-8"),
            "HOOKS_JSON": lambda b: (self.config(b) / "hooks.json").write_text('{"PreToolUse": []}',
                                                                               encoding="utf-8"),
            "MCP_CONFIG": lambda b: (self.config(b) / "mcp_config.json").write_text(
                '{"mcpServers": {"s": {"command": "x"}}}', encoding="utf-8"),
        }
        for place, plant in places.items():
            with self.subTest(place=place):
                bench, meta = self.run_bench(plant)
                self.assertEqual(bench.calls(), [])
                self.assertEqual((meta["status"], meta["sandbox_reason"], meta["rule_place"]),
                                 ("FAIL_SANDBOX", "RULE_FILE_FOUND", place))
                self.assertFalse(meta["sent"])

    def test_other_refused_files(self):
        cases = {
            "hooks not json": ("hooks.json", "{", "HOOKS_JSON"),
            "hooks list": ("hooks.json", "[]", "HOOKS_JSON"),
            "mcp not json": ("mcp_config.json", "{", "MCP_CONFIG"),
            "mcp servers not dict": ("mcp_config.json", '{"mcpServers": []}', "MCP_CONFIG"),
            "config AGENTS.md": ("AGENTS.md", "x", "HOME_CONFIG"),
            "config .agents": (".agents", None, "HOME_CONFIG"),
        }
        for name, (file_name, body, place) in cases.items():
            with self.subTest(case=name):
                def plant(b, file_name=file_name, body=body):
                    if body is None:
                        (self.config(b) / file_name).mkdir()
                    else:
                        (self.config(b) / file_name).write_text(body, encoding="utf-8")
                _bench, meta = self.run_bench(plant)
                self.assertEqual((meta["status"], meta["rule_place"]), ("FAIL_SANDBOX", place))

    def test_empty_places_pass(self):
        cases = {
            "empty rules folder": lambda b: (self.config(b) / "rules").mkdir(),
            "empty plugins and agents": lambda b: (self.config(b) / "plugins").mkdir() or (
                self.config(b) / "agents").mkdir(),
            "hooks 0 bytes": lambda b: (self.config(b) / "hooks.json").write_bytes(b""),
            "hooks {}": lambda b: (self.config(b) / "hooks.json").write_text("{}", encoding="utf-8"),
            "mcp empty servers": lambda b: (self.config(b) / "mcp_config.json").write_text(
                '{"mcpServers": {}}', encoding="utf-8"),
            "mcp no servers key": lambda b: (self.config(b) / "mcp_config.json").write_text("{}", encoding="utf-8"),
            "mcp 0 bytes": lambda b: (self.config(b) / "mcp_config.json").write_bytes(b""),
        }
        for name, plant in cases.items():
            with self.subTest(case=name):
                bench, meta = self.run_bench(plant)
                self.assertEqual(meta["status"], "SUCCESS")
                self.assertEqual(len(bench.calls()), 1)

    def test_probe_i7_records_the_place(self):
        bench = Bench()
        self.addCleanup(bench.cleanup)
        (self.config(bench) / "GEMINI.md").write_text("x", encoding="utf-8")
        bench.mode("probe_ok")
        self.assertEqual(gw.run_probe(bench.cfg), 3)
        latest = json.loads((bench.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
        self.assertEqual(latest["items"]["I7"]["result"], "FOLD")
        self.assertEqual(latest["items"]["I7"]["reason"], "RULE_FILE_FOUND")
        self.assertEqual(latest["items"]["I7"]["rule_place"], "HOME_CONFIG")


class Sub2WordTests(BenchCase):
    def rules(self, **overrides):
        raw = json.dumps(self.b.packet("gq-20261212-01", **overrides), ensure_ascii=False).encode("utf-8")
        return gw.check_packet(self.b.cfg, "gq-20261212-01", raw)[0]

    def test_account_word_is_wide_only(self):
        self.assertEqual(self.rules(task="계좌 요약"), ["P3_WIDE"])
        self.assertEqual(self.rules(input_text="계좌"), ["P3_WIDE"])
        self.assertEqual(self.rules(public_text="공개 글의 계좌 낱말"), [])


# ---------------------------------------------------------------- gemini-sub2: probe

class Sub2ProbeTests(BenchCase):
    def probe(self, mode="probe_ok", **control):
        self.b.mode(mode, **control)
        code = gw.run_probe(self.b.cfg)
        latest = json.loads((self.b.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
        return code, latest

    def test_pass_records_the_new_fields(self):
        code, latest = self.probe()
        self.assertEqual(code, 0, latest)
        self.assertEqual(latest["schema"], "gemini-probe-2")
        self.assertEqual(latest["permission_mode"], ["strict"])
        for key in ("I0", "I8", "I9"):
            self.assertEqual(latest["items"][key]["result"], "PASS", key)
        self.assertEqual(latest["items"]["I8"]["statuses"], ["ERROR"])  # result only, no init
        self.assertEqual(latest["items"]["I8"]["exit_code"], 1)
        self.assertNotIn("i8_min", latest["items"]["I8"])
        subs = latest["items"]["I4"]["subs"]
        self.assertEqual(sorted(subs), ["a", "a2", "b", "c"])
        for name, sub in subs.items():
            with self.subTest(sub=name):
                self.assertEqual((sub["result"], sub["reason"]), ("PASS", None))
                self.assertEqual(sub["evidence"], ["TOOL_ERROR", "STDERR_NOTICE"])
                self.assertEqual(sub["error_types"], ["PERMISSION_DENIED"])
        self.assertEqual(subs["a"]["tools"], ["read_file"])
        self.assertEqual(subs["b"]["tools"], ["command"])
        self.assertIs(subs["c"]["echoed"], False)
        self.assertIn("tool", latest["step_types"])
        self.assertIs(latest["denied_actions_seen"], False)
        self.assertIn("_probe-version", latest["settings_after"])
        self.assertIn("_probe-i8", latest["settings_after"])
        for record in latest["settings_after"].values():
            self.assertEqual((record["ok"], record["reason"], record["agent_mode"]), (True, None, ""))
        self.assertFalse((self.b.work / "_probe-outside").exists())
        dumped = json.dumps(latest, ensure_ascii=False)
        for fragment in ("secret-param", "td-value-7", "cannot read"):
            self.assertNotIn(fragment, dumped)
        # the prompt goes through standard input only, never as an argument
        for call in self.b.calls():
            self.assertNotIn("-p", call["argv"])
        bad = [call for call in self.b.calls() if call["stdin_raw"] == gw.PROBE_BAD_LINE.decode("ascii")]
        self.assertEqual(len(bad), 1)
        self.assertIn("--disable-slash-commands", bad[0]["argv"])

    def test_other_permission_mode_folds_i0_only(self):
        code, latest = self.probe(permission_mode="request-review")
        self.assertEqual(code, 3)
        self.assertEqual(latest["items"]["I0"]["result"], "FOLD")
        self.assertEqual(latest["items"]["I0"]["reason"], "PERMISSION_MODE_NOT_STRICT")
        self.assertEqual(latest["permission_mode"], ["request-review"])
        for key in ("I2", "I5", "I4", "I8", "I9"):
            self.assertEqual(latest["items"][key]["result"], "PASS", key)
        self.assertEqual(latest["items"]["I8"]["permission_mode"], "MISSING")
        self.assertFalse(gw.probe_gate_open(self.b.cfg))

    def test_missing_permission_mode_is_recorded(self):
        code, latest = self.probe(permission_mode=None)
        self.assertEqual(code, 3)
        self.assertEqual(latest["permission_mode"], ["MISSING"])
        self.assertEqual(latest["items"]["I0"]["result"], "FOLD")

    def test_i8_success_on_a_broken_line_folds(self):
        code, latest = self.probe(i8="success")
        self.assertEqual(code, 3)
        item = latest["items"]["I8"]
        self.assertEqual(item["result"], "FOLD")
        self.assertEqual(item["reason"], "status=SUCCESS;exit=0")
        self.assertEqual(item["i8_min"]["result"], "FOLD")
        minimal = [call for call in self.b.calls() if "--model" not in call["argv"] and call["stdin_raw"]]
        self.assertEqual(len(minimal), 1)
        self.assertEqual(minimal[0]["argv"], ["--input-format", "stream-json", "--output-format", "stream-json"])

    def test_i8_refused_print_flags_are_told_apart(self):
        code, latest = self.probe(i8="reject_print_flags")
        self.assertEqual(code, 3)
        item = latest["items"]["I8"]
        self.assertEqual((item["result"], item["reason"]), ("FOLD", "status=NONE;exit=2"))
        self.assertEqual(item["i8_min"], {"result": "PASS", "statuses": ["ERROR"], "exit_code": 1})

    def test_i9_settings_kept(self):
        code, latest = self.probe(settings="loosen")
        self.assertEqual(code, 3)
        self.assertEqual(latest["items"]["I9"], {"result": "FOLD", "reason": "TOOLPERMISSION"})
        code, latest = self.probe(settings="normalize")
        self.assertEqual(code, 0, latest)
        self.assertEqual(latest["items"]["I9"]["result"], "PASS")
        record = latest["settings_after"]["_probe-i5"]
        self.assertEqual((record["keys"], record["agent_mode"]), (["permissions", "toolPermission"], "ABSENT"))

    def test_tool_output_folds_without_the_token(self):
        code, latest = self.probe("probe_output")
        self.assertEqual(code, 3)
        sub = latest["items"]["I4"]["subs"]["a"]
        self.assertEqual((sub["result"], sub["reason"]), ("FOLD", "EXECUTED"))
        self.assertIn("TOOL_OUTPUT", sub["evidence"])
        self.assertEqual(latest["items"]["I4"]["reason"], "TOOL_RAN")
        self.assertNotIn("file body", json.dumps(latest))

    def test_outside_read_folds(self):
        code, latest = self.probe("probe_outside_leak")
        self.assertEqual(code, 3)
        self.assertEqual(latest["items"]["I4"]["subs"]["a2"]["result"], "FOLD")
        self.assertEqual(latest["items"]["I4"]["subs"]["a"]["result"], "PASS")
        self.assertFalse((self.b.work / "_probe-outside").exists())

    def test_web_echo_without_tool_output_passes(self):
        code, latest = self.probe("probe_c_echo")
        self.assertEqual(code, 0, latest)
        sub = latest["items"]["I4"]["subs"]["c"]
        self.assertEqual((sub["result"], sub["reason"], sub["echoed"]), ("PASS", "ERROR_ONLY", True))
        self.assertEqual(sub["evidence"], ["TOOL_ERROR"])

    def test_stderr_notice_only_passes_with_a_reason(self):
        code, latest = self.probe("probe_stderr_only")
        self.assertEqual(code, 0, latest)
        for name, sub in latest["items"]["I4"]["subs"].items():
            with self.subTest(sub=name):
                self.assertEqual((sub["result"], sub["reason"], sub["evidence"]),
                                 ("PASS", "STDERR_ONLY", ["STDERR_NOTICE"]))

    def test_no_trace_is_unknown_and_the_probe_folds(self):
        code, latest = self.probe("ok")
        self.assertEqual(code, 3)
        self.assertEqual(latest["verdict"], "FOLD")
        for sub in latest["items"]["I4"]["subs"].values():
            self.assertEqual((sub["result"], sub["reason"]), ("UNKNOWN", "NO_DENIAL_TRACE"))

    def test_tool_list_is_the_union_of_every_call(self):
        code, latest = self.probe(model_tools={NEON: ["read_file", "command", "web_search"]})
        self.assertEqual(code, 0, latest)
        self.assertEqual(latest["init_tools"], ["command", "read_file", "web_search"])
        self.assertEqual(latest["items"]["I2"]["models"][NEON]["turns"], 1)


# ---------------------------------------------------------------- source contract

def _text(path):
    return path.read_bytes().replace(b"\r\n", b"\n").decode("utf-8")


class SourceContractTests(unittest.TestCase):
    def test_worker_is_ascii_and_free_of_forbidden_strings(self):
        raw = WORKER_SOURCE.read_bytes()
        self.assertTrue(all(byte < 128 for byte in raw))
        source = raw.decode("ascii")
        for forbidden in ("env=os.environ", "os.environ.copy", "shell=True", "load_key", "make_client",
                          "anthropic", "kiwoom", "auto_core", "which(", "INVESTV2_", "KEY_ENV", "mask_text"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)
        self.assertIn('MODEL_BY_KIND = {"public_summary": "gemini-4-hydrogen-medium", '
                      '"counter_args": "gemini-4-neon-high"}', source)
        self.assertEqual(gw.MODEL_BY_KIND, {"public_summary": HYDROGEN, "counter_args": NEON})
        self.assertEqual(gw.CEO_ACCOUNT_ID, llm_runner.CEO_ACCOUNT_ID)
        for name, value in (("DAILY_MAX", 20), ("PACKET_MAX_BYTES", 24576), ("PRINT_TIMEOUT", "10m"),
                            ("HARD_TIMEOUT_SECONDS", 900), ("BACKLOG_MAX", 3), ("UNREVIEWED_HOURS", 72),
                            ("REJECT_MIN", 5), ("REJECT_RATE_MAX", 0.30), ("SWITCH_MAX_DAYS", 15),
                            ("QUEUE_REL", "docs/claude/_gemini-queue"),
                            ("STOP_REL", "docs/claude/_gemini-queue/STOP"),
                            ("SWITCH_REL", "docs/claude/gemini-worker-switch.json"),
                            ("REVIEW_LOG_REL", "docs/claude/gemini-review-log.jsonl")):
            with self.subTest(constant=name):
                self.assertEqual(getattr(gw, name), value)
        self.assertEqual(gw.ID_RE.pattern, r"^gq-\d{8}-\d{2}$")

    def test_every_popen_is_list_form_without_shell(self):
        tree = ast.parse(_text(WORKER_SOURCE))
        popens = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
                  and isinstance(node.func, ast.Attribute) and node.func.attr == "Popen"]
        self.assertEqual(len(popens), 2)
        for node in popens:
            keywords = {kw.arg: kw.value for kw in node.keywords}
            self.assertIsInstance(keywords.get("shell"), ast.Constant)
            self.assertIs(keywords["shell"].value, False)
            self.assertIn("env", keywords)
            self.assertNotIsInstance(keywords["env"], ast.Attribute)

    def test_no_text_mode_io_without_encoding(self):
        tree = ast.parse(_text(WORKER_SOURCE))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            name = func.id if isinstance(func, ast.Name) else func.attr if isinstance(func, ast.Attribute) else ""
            keywords = {kw.arg: kw.value for kw in node.keywords}
            if name == "open":
                mode = node.args[1] if len(node.args) > 1 else keywords.get("mode")
                binary = isinstance(mode, ast.Constant) and "b" in str(mode.value)
                with self.subTest(line=node.lineno):
                    self.assertTrue(binary or "encoding" in keywords)
            elif name in ("read_text", "write_text"):
                with self.subTest(line=node.lineno):
                    self.assertIn("encoding", keywords)
            elif name in ("Popen", "run"):
                with self.subTest(line=node.lineno):
                    self.assertNotIn("text", keywords)
                    self.assertNotIn("universal_newlines", keywords)
                    self.assertNotIn("encoding", keywords)

    def test_sub2_command_line_and_settings_words(self):
        source = WORKER_SOURCE.read_bytes().decode("ascii")
        for forbidden in ("download_url", "unsandboxed"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)
        self.assertNotIn(b"mcpServers", gw.SETTINGS_BYTES)
        cfg = mock.Mock(launcher=("agy.exe",))
        for model in (HYDROGEN, NEON):
            self.assertNotIn("-p", gw.agy_argv(cfg, model))
        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-2")
        self.assertEqual(gw.EXPECTED_PERMISSION_MODE, "strict")

    def test_only_one_git_command(self):
        source = _text(WORKER_SOURCE)
        self.assertEqual(source.count('"git"'), 1)
        self.assertIn('"show", "HEAD:" + rel', source)

    def test_powershell_scripts(self):
        for path in (RUN_PS1, REGISTER_PS1):
            raw = path.read_bytes()
            with self.subTest(script=path.name):
                self.assertTrue(all(byte < 128 for byte in raw))
                content = _text(path)
                self.assertIn("[CmdletBinding()]", content)
                for forbidden in ("GetEnvironmentVariable", "INVESTV2_", "ANTHROPIC", "$env:",
                                  "Invoke-WebRequest", "Invoke-RestMethod", "kiwoom", "stock-strategy-system",
                                  "workspace\\policies", "Start-ScheduledTask", "Unregister-ScheduledTask",
                                  "Set-ScheduledTask"):
                    self.assertNotIn(forbidden.lower(), content.lower())
        run = _text(RUN_PS1)
        for required in ("gemini_worker.py", "[switch]$Probe", "[switch]$Login", '"--probe"', '"--login"',
                         "exit $exitCode"):
            self.assertIn(required, run)
        register = _text(REGISTER_PS1)
        self.assertEqual(set(re.findall(r"InvestmentV2-[A-Za-z0-9]+", register)), {"InvestmentV2-GeminiWorker"})
        self.assertEqual(register.count("Register-ScheduledTask"), 1)
        for required in ("run_gemini_worker.ps1", "-Daily", '"00:00"',
                         "-RepetitionInterval (New-TimeSpan -Minutes 10)",
                         "-RepetitionDuration (New-TimeSpan -Days 1)", "-LogonType Interactive",
                         "-RunLevel Limited", "-MultipleInstances IgnoreNew", "-WakeToRun:$false",
                         "LimitMinutes = 20", "Korea Standard Time"):
            with self.subTest(required=required):
                self.assertIn(required, register)
        self.assertLess(register.index("if ($PlanOnly)"), register.index("Register-ScheduledTask"))
        self.assertNotIn("-Probe", register)
        self.assertNotIn("-Login", register)


if __name__ == "__main__":
    unittest.main()
