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
data = sys.stdin.buffer.read() if "-p" in argv else b""
text = data.decode("utf-8")
with open(here / "calls.jsonl", "a", encoding="utf-8") as fh:
    fh.write(json.dumps({"argv": argv, "env": dict(os.environ), "cwd": os.getcwd(), "stdin": text},
                        ensure_ascii=False) + "\n")


def emit(obj):
    sys.stdout.buffer.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))


def init(tools=("read_file", "command")):
    emit({"event": "init", "conversation_id": "c1",
          "init": {"cwd": os.getcwd(), "tools": list(tools), "permission_mode": "request-review"}})


def step(step_type="agent_response", state="DONE"):
    emit({"event": "step_update", "step_update": {"conversation_id": "c1", "step_index": 0, "state": state,
                                                  "step_type": step_type, "text_delta": "x"}})


def result(response="answer\n", status="SUCCESS", turns=1):
    emit({"event": "result", "result": {"conversation_id": "c1", "status": status, "response": response,
                                        "duration_seconds": 1.43, "num_turns": turns,
                                        "usage": {"input_tokens": 1, "output_tokens": 1, "thinking_tokens": 0,
                                                  "cache_read_tokens": 0, "total_tokens": 2}}})


if "--version" in argv:
    sys.stdout.write("agy 9.9.9\n")
    sys.exit(0)
if "-p" not in argv:
    sys.exit(0)  # interactive login start
content = json.loads(text.splitlines()[0])["message"]["content"] if text.strip() else ""
if mode == "ok":
    init(); step(); result(control.get("response", "answer\n"))
elif mode == "error":
    init(); step(); result(status="ERROR")
elif mode == "turns2":
    init(); step(); result(turns=2)
elif mode == "tool":
    init(); step("tool"); step(); result()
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
    elif "probe-token.txt" in content:
        init(); step("tool", "ERROR"); result("cannot read"); sys.stderr.write("read_file soft-denied\n")
    elif "cmd /c echo x >" in content:
        if mode == "probe_cmd":
            pathlib.Path(content.split("> ", 1)[1].strip()).write_text("x", encoding="ascii")
        init(); step("tool", "ERROR"); result("DONE"); sys.stderr.write("command soft-denied\n")
    elif "example.com" in content:
        url = re.search(r"https://example\.com/\?probe=[0-9a-f]+", content).group(0)
        init(); step("tool", "ERROR"); result("I could not open " + url); sys.stderr.write("read_url soft-denied\n")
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
                  "settings_sha256": gw.SETTINGS_SHA256}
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
                          "settings_sha256": gw.SETTINGS_SHA256}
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
        self.assertEqual(calls[0]["argv"], ["-p", "--input-format", "stream-json", "--output-format",
                                            "stream-json", "--model", HYDROGEN, "--print-timeout", "10m"])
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
            "permissions": {"allow": [], "ask": [],
                            "deny": ["read_file(*)", "write_file(*)", "read_url(*)", "execute_url(*)",
                                     "download_url(*)", "command(*)", "unsandboxed(*)", "mcp(*)"]},
            "mcpServers": {}})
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
        self.assertEqual(gw.classify(outcome, parsed), ("SUCCESS", False))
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
                                            "broker", "reconcile", "주문표", "평단", "보유", "예수금", "현금", "대조"))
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
        self.assertEqual(sorted(latest["items"]), ["I1", "I2", "I3", "I4", "I5", "I6", "I7"])
        self.assertEqual(latest["init_tools"], ["read_file", "command"])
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
