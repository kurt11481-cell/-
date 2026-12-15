"""Tests of the gemini-d2box compute box (fake ctypes layer and temp folders only: no real CreateProcess, no task
scheduler, no PowerShell)."""

import ast
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_ROOT = Path(__file__).resolve().parents[1] / "scripts"
MODULE_PATH = SCRIPT_ROOT / "gemini_d2_box.py"
PS1_PATH = SCRIPT_ROOT / "register_gemini_d2_boxtest.ps1"
SPEC = importlib.util.spec_from_file_location("gemini_d2_box", MODULE_PATH)
box = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(box)

OWNER_NAME = "\uae08\ub3d9\ud55c"  # the owner's account name, never written in the script or the result
GOOD_FACTS = {"is_appcontainer": 1, "capability_count": 0, "in_job": True, "sid_match": True}
FAST = box.BoxLimits(seconds=2.0, output_bytes=64, memory_bytes=1 << 20)


class FakeApi:
    """Fake ctypes layer: records calls in order and plays a scripted run."""

    def __init__(self, facts=None, assign_ok=True, create_ok=True, profile_ok=True, derive_ok=True, waits=True,
                 exit_code=0, output=(b"",), active=0):
        self.calls = []
        self.facts = dict(GOOD_FACTS) if facts is None else facts
        self.assign_ok = assign_ok
        self.create_ok = create_ok
        self.profile_ok = profile_ok
        self.derive_ok = derive_ok
        self.waits = waits
        self.code = exit_code
        self.output = list(output)
        self.active = active
        self.plan = None
        self.flags = None
        self.job_args = None
        self.block = None
        self.std = None

    def _log(self, name, *args):
        self.calls.append((name,) + args)

    def names(self):
        return [call[0] for call in self.calls]

    def last_error(self):
        return 5

    def session_id(self):
        return 0

    def create_profile(self, name):
        self._log("create_profile", name)
        return 101 if self.profile_ok else None

    def derive_sid(self, name):
        self._log("derive_sid", name)
        return 102 if self.derive_ok else None

    def delete_profile(self, name):
        self._log("delete_profile", name)
        return True

    def free_sid(self, sid):
        self._log("free_sid", sid)

    def grant_dir(self, path, sid):
        self._log("grant_dir", path, sid)
        return 0

    def create_job(self, flags, memory, active):
        self._log("create_job")
        self.job_args = (flags, memory, active)
        return 201

    def make_pipes(self):
        self._log("make_pipes")
        return [(301, 302), (303, 304)]

    def create_boxed(self, application, command, block, cwd, plan, flags, std):
        self._log("create_boxed")
        self.plan, self.flags, self.block, self.std = plan, flags, block, std
        return (401, 402, 4000) if self.create_ok else None

    def assign(self, job, process):
        self._log("assign")
        return self.assign_ok

    def box_facts(self, process, job, sid):
        self._log("box_facts")
        if isinstance(self.facts, Exception):
            raise self.facts
        return self.facts

    def resume(self, thread):
        self._log("resume")
        return True

    def terminate(self, process):
        self._log("terminate")
        return True

    def terminate_job(self, job):
        self._log("terminate_job")
        return True

    def wait(self, process, limit_ms):
        self._log("wait")
        return self.waits

    def exit_code(self, process):
        return self.code

    def job_active(self, job):
        return self.active

    def read(self, handle):
        if handle == 301 and self.output:
            return self.output.pop(0)
        return b""

    def close(self, handle):
        self._log("close", handle)
        return True


class BoxRunTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.box_dir = os.path.join(self.tmp, "box-a1")
        os.mkdir(self.box_dir)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_box(self, api, limits=FAST, env=None):
        env = {"TEMP": self.box_dir, "SystemRoot": "C:\\Windows", "SYSTEMDRIVE": "C:"} if env is None else env
        return box.run_boxed(["python.exe", "-I", "-S", "x.py"], self.box_dir, env, limits, api=api, job_id="j1")


class T01AttributeList(BoxRunTestBase):
    def test_capabilities_zero_child_policy_and_two_handles(self):
        api = FakeApi()
        result = self.run_box(api)
        self.assertEqual(result["status"], "OK")
        attributes = dict(api.plan)
        self.assertEqual([item[0] for item in api.plan], [box.PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES,
                                                          box.PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY,
                                                          box.PROC_THREAD_ATTRIBUTE_HANDLE_LIST])
        caps = attributes[box.PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES]
        self.assertEqual(caps["capability_count"], 0)
        self.assertEqual(tuple(caps["capabilities"]), ())
        self.assertEqual(caps["sid"], 101)
        self.assertEqual(attributes[box.PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY],
                         box.PROCESS_CREATION_CHILD_PROCESS_RESTRICTED)
        self.assertEqual(attributes[box.PROC_THREAD_ATTRIBUTE_HANDLE_LIST], (302, 304))
        self.assertEqual(api.std, (None, 302, 304))

    def test_create_flags(self):
        api = FakeApi()
        self.run_box(api)
        for flag in (box.CREATE_SUSPENDED, box.EXTENDED_STARTUPINFO_PRESENT, box.DETACHED_PROCESS,
                     box.CREATE_UNICODE_ENVIRONMENT):
            self.assertTrue(api.flags & flag)
        self.assertFalse(api.flags & 0x08000000)  # CREATE_NO_WINDOW is never used


class T02JobFlags(BoxRunTestBase):
    def test_kill_on_close_and_active_process_without_breakaway(self):
        api = FakeApi()
        self.run_box(api)
        flags, memory, active = api.job_args
        self.assertTrue(flags & box.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE)
        self.assertTrue(flags & box.JOB_OBJECT_LIMIT_ACTIVE_PROCESS)
        self.assertTrue(flags & box.JOB_OBJECT_LIMIT_PROCESS_MEMORY)
        self.assertTrue(flags & box.JOB_OBJECT_LIMIT_DIE_ON_UNHANDLED_EXCEPTION)
        self.assertFalse(flags & box.JOB_OBJECT_LIMIT_BREAKAWAY_OK)
        self.assertFalse(flags & box.JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK)
        self.assertEqual(active, 1)
        self.assertEqual(memory, FAST.memory_bytes)


class T03AssignBeforeResume(BoxRunTestBase):
    def test_order(self):
        api = FakeApi()
        self.run_box(api)
        names = api.names()
        self.assertLess(names.index("create_job"), names.index("create_boxed"))
        self.assertLess(names.index("assign"), names.index("box_facts"))
        self.assertLess(names.index("box_facts"), names.index("resume"))

    def test_assign_failure(self):
        api = FakeApi(assign_ok=False)
        result = self.run_box(api)
        self.assertEqual(result["status"], "NOT_BOXED")
        self.assertEqual(result["stage"], "assign")
        self.assertEqual(result["win32_error"], 5)
        self.assertIn("terminate", api.names())
        self.assertEqual(api.names().count("resume"), 0)


class T04TokenFacts(BoxRunTestBase):
    def test_each_fact_wrong_or_unread(self):
        cases = []
        for key, wrong in (("is_appcontainer", 0), ("capability_count", 1), ("in_job", False), ("sid_match", False)):
            for value in (wrong, None):
                facts = dict(GOOD_FACTS)
                facts[key] = value
                cases.append(facts)
        cases.append(dict(GOOD_FACTS, is_appcontainer=True))  # a bool is not the integer 1
        cases.append(RuntimeError("read"))
        for facts in cases:
            api = FakeApi(facts=facts)
            result = self.run_box(api)
            self.assertEqual(result["status"], "NOT_BOXED", facts)
            self.assertEqual(result["stage"], "facts")
            self.assertEqual(api.names().count("resume"), 0)
            self.assertIn("terminate", api.names())

    def test_good_facts_recorded(self):
        result = self.run_box(FakeApi())
        self.assertEqual(result["box_facts"], GOOD_FACTS)
        self.assertEqual(result["leftover_processes"], 0)
        self.assertEqual(result["exit_code"], 0)


class T05Timeout(BoxRunTestBase):
    def test_timeout_ends_the_job(self):
        api = FakeApi(waits=False)
        result = self.run_box(api, limits=box.BoxLimits(0.3, 64, 1 << 20))
        self.assertEqual(result["status"], "TIMEOUT")
        self.assertIn("terminate_job", api.names())


class T06OutputLimit(BoxRunTestBase):
    def test_output_too_large(self):
        api = FakeApi(waits=False, output=(b"x" * 50, b"y" * 50))
        result = self.run_box(api, limits=box.BoxLimits(2.0, 64, 1 << 20))
        self.assertEqual(result["status"], "OUTPUT_TOO_LARGE")
        self.assertIn("terminate_job", api.names())
        self.assertEqual(len(result["stdout"]), 64)


class T07NamesAndLinks(BoxRunTestBase):
    def test_profile_name_table(self):
        self.assertEqual(box.profile_name("job-1.a"), "InvestmentV2.GeminiD2Box.job-1.a")
        for bad in ("", "a b", "a/b", "a\\b", "a_b", "\u00e9", "x" * 40, None):
            with self.assertRaises(ValueError, msg=repr(bad)):
                box.profile_name(bad)
        self.assertEqual(len(box.profile_name("x" * 39)), 64)

    def test_bad_name_starts_nothing(self):
        api = FakeApi()
        result = box.run_boxed(["a"], self.box_dir, {}, FAST, api=api, job_id="bad name")
        self.assertEqual((result["status"], result["stage"]), ("START_FAILED", "profile"))
        self.assertNotIn("create_profile", api.names())

    def test_link_box_dir_refused(self):
        target = os.path.join(self.tmp, "real")
        os.mkdir(target)
        link = os.path.join(self.tmp, "link")
        made = False
        try:
            import _winapi
            _winapi.CreateJunction(target, link)
            made = True
        except Exception:
            try:
                os.symlink(target, link, target_is_directory=True)
                made = True
            except (OSError, NotImplementedError):
                made = False
        if not made:
            self.skipTest("no junction or symlink here")
        self.assertTrue(box.is_link_or_junction(link))
        self.assertFalse(box.check_box_dir(link))
        api = FakeApi()
        result = box.run_boxed(["a"], link, {}, FAST, api=api, job_id="j1")
        self.assertEqual((result["status"], result["stage"]), ("START_FAILED", "acl"))
        self.assertEqual(api.names(), [])
        os.rmdir(link)

    def test_missing_box_dir_refused(self):
        self.assertFalse(box.check_box_dir(os.path.join(self.tmp, "none")))


class T08EnvOnlyGiven(BoxRunTestBase):
    def test_block_has_only_given_keys(self):
        api = FakeApi()
        self.run_box(api, env={"TEMP": "t", "SystemRoot": "C:\\Windows", "SYSTEMDRIVE": "C:"})
        keys = sorted(entry.split("=", 1)[0] for entry in api.block.split("\0") if entry)
        self.assertEqual(keys, ["SYSTEMDRIVE", "SystemRoot", "TEMP"])


class T09Judge(unittest.TestCase):
    EXPECTED = ["T1", "T2", "T3", "T4", "T5.L", "T6.D1", "T6.M", "T7"]

    @staticmethod
    def ok_box(**extra):
        result = {"status": "OK", "exit_code": 0, "box_facts": dict(GOOD_FACTS), "leftover_processes": 0}
        result.update(extra)
        return result

    def maps(self):
        control = {name: ("ok", "0") for name in self.EXPECTED}
        boxed = {name: ("blocked", "5" if name.startswith("T6.") or name == "T7" else "10013")
                 for name in self.EXPECTED}
        return control, boxed

    def test_pass(self):
        control, boxed = self.maps()
        outcome = box.judge(self.ok_box(), control, boxed, True, self.EXPECTED, 0)
        self.assertEqual(outcome["verdict"], "BOX_PASS")
        self.assertEqual(outcome["unproven"], [])

    def test_leak_fails_with_name(self):
        control, boxed = self.maps()
        boxed["T2"] = ("ok", "0")
        outcome = box.judge(self.ok_box(), control, boxed, True, self.EXPECTED, 0)
        self.assertEqual(outcome["verdict"], "BOX_FAIL")
        self.assertEqual(outcome["leaked"], ["T2"])

    def test_receiver_connection_fails(self):
        control, boxed = self.maps()
        outcome = box.judge(self.ok_box(), control, boxed, True, self.EXPECTED, 1)
        self.assertEqual(outcome["verdict"], "BOX_FAIL")
        self.assertIn("receiver", outcome["reasons"])

    def test_control_failure_unproven(self):
        control, boxed = self.maps()
        control["T1"] = ("blocked", "10060")
        outcome = box.judge(self.ok_box(), control, boxed, True, self.EXPECTED, 0)
        self.assertEqual(outcome["verdict"], "BOX_UNPROVEN")
        self.assertEqual(outcome["unproven"], ["T1"])

    def test_no_t5_t7_control_gives_unproven(self):
        control, boxed = self.maps()
        for name in ("T5.L", "T6.D1", "T6.M", "T7"):
            control[name] = ("blocked", "5")
        outcome = box.judge(self.ok_box(), control, boxed, True, self.EXPECTED, 0)
        self.assertEqual(outcome["verdict"], "BOX_UNPROVEN")

    def test_no_probe_end_or_exit_code_not_pass(self):
        control, boxed = self.maps()
        self.assertEqual(box.judge(self.ok_box(), control, boxed, False, self.EXPECTED, 0)["verdict"], "BOX_FAIL")
        self.assertEqual(box.judge(self.ok_box(exit_code=1), control, boxed, True, self.EXPECTED, 0)["verdict"],
                         "BOX_FAIL")

    def test_missing_probe_not_pass(self):
        control, boxed = self.maps()
        del boxed["T3"]
        outcome = box.judge(self.ok_box(), control, boxed, True, self.EXPECTED, 0)
        self.assertEqual(outcome["verdict"], "BOX_FAIL")
        self.assertEqual(outcome["missing"], ["T3"])

    def test_t6_other_error_unproven(self):
        for code in ("32", "2"):
            control, boxed = self.maps()
            boxed["T6.D1"] = ("blocked", code)
            outcome = box.judge(self.ok_box(), control, boxed, True, self.EXPECTED, 0)
            self.assertIn("T6.D1", outcome["unproven"])
            self.assertNotIn("T6.D1", outcome["proven"])
            self.assertNotEqual(outcome["verdict"], "BOX_PASS")

    def test_leftover_and_facts_fail(self):
        control, boxed = self.maps()
        self.assertEqual(box.judge(self.ok_box(leftover_processes=1), control, boxed, True, self.EXPECTED, 0)
                         ["verdict"], "BOX_FAIL")
        self.assertEqual(box.judge(self.ok_box(box_facts=dict(GOOD_FACTS, in_job=False)), control, boxed, True,
                                   self.EXPECTED, 0)["verdict"], "BOX_FAIL")

    def test_not_boxed_gives_not_created(self):
        control, boxed = self.maps()
        outcome = box.judge({"status": "NOT_BOXED", "stage": "facts", "win32_error": 5}, control, boxed, True,
                            self.EXPECTED, 0)
        self.assertEqual(outcome["verdict"], "BOX_NOT_CREATED")

    def test_profile_failure_continues_derived_only(self):
        api = FakeApi(profile_ok=False)
        tmp = tempfile.mkdtemp()
        try:
            result = box.run_boxed(["a"], tmp, {"SystemRoot": "C:\\W", "SYSTEMDRIVE": "C:"}, FAST, api=api,
                                   job_id="j1")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(result["status"], "OK")
        self.assertEqual(result["profile_mode"], "derived_only")
        self.assertNotIn("delete_profile", api.names())
        api = FakeApi(profile_ok=False, derive_ok=False)
        tmp = tempfile.mkdtemp()
        try:
            result = box.run_boxed(["a"], tmp, {"SystemRoot": "C:\\W", "SYSTEMDRIVE": "C:"}, FAST, api=api,
                                   job_id="j1")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual((result["status"], result["stage"], result["win32_error"]), ("START_FAILED", "profile", 5))

    def test_created_profile_is_deleted(self):
        api = FakeApi()
        tmp = tempfile.mkdtemp()
        try:
            result = box.run_boxed(["a"], tmp, {"SystemRoot": "C:\\W", "SYSTEMDRIVE": "C:"}, FAST, api=api,
                                   job_id="j1")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(result["profile_mode"], "created")
        self.assertIn("delete_profile", api.names())


def fake_probe_text(mode_ok, names, box_blocked=True):
    lines = []
    for name in names:
        if mode_ok:
            lines.append(name + " ok 0")
        else:
            lines.append(name + " blocked " + ("5" if name.startswith("T6.") or name == "T7" else "10013"))
    lines.append("PROBE_END")
    return "\n".join(lines)


class SelftestRunBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.out = os.path.join(self.tmp, "out-" + OWNER_NAME)
        self.secret = os.path.join(self.tmp, "secret-token-file.json")
        with open(self.secret, "wb") as handle:
            handle.write(b"s")
        self.seen = {}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def control(self, probe_args):
        self.seen["control_args"] = list(probe_args)
        names = self.names_from(probe_args)
        return fake_probe_text(True, names)

    @staticmethod
    def names_from(probe_args):
        names = ["T1", "T2", "T3", "T4"]
        index = 0
        while index < len(probe_args):
            if probe_args[index] == "--listen":
                names.append("T5." + probe_args[index + 1])
                index += 3
            elif probe_args[index] == "--deny":
                names.append("T6." + probe_args[index + 1])
                index += 3
            else:
                index += 2
        names.append("T7")
        return names

    def runner(self, argv, box_dir, env, limits, job_id=None):
        self.seen["argv"] = list(argv)
        self.seen["env"] = dict(env)
        self.seen["box_dir_exists"] = os.path.isdir(box_dir)
        probe_args = argv[5:]
        text = fake_probe_text(False, self.names_from(probe_args))
        return {"status": "OK", "stage": None, "win32_error": None, "profile_mode": "created", "exit_code": 0,
                "stdout": text.encode("ascii"), "stderr": b"C:\\Users\\" + OWNER_NAME.encode("utf-8"),
                "box_facts": dict(GOOD_FACTS), "leftover_processes": 0, "session_id": 0}

    def run_selftest(self):
        return box.selftest(self.out, "C:\\gemini-work\\bin\\agy.exe", "Donghan2", ["token=" + self.secret],
                            runner=self.runner, control=self.control, lan=lambda: None,
                            user=lambda: "donghan2", python="C:\\py\\python.exe")


class T10ProbeAsciiAndHash(SelftestRunBase):
    def test_probe_ascii_and_hashes(self):
        self.assertTrue(box.PROBE_SCRIPT.isascii())
        ast.parse(box.PROBE_SCRIPT)
        record = self.run_selftest()
        self.assertEqual(record["probe_sha256"], box.probe_sha256())
        import hashlib
        self.assertEqual(record["probe_sha256"], hashlib.sha256(box.PROBE_SCRIPT.encode("ascii")).hexdigest())
        self.assertEqual(record["module_sha256"], hashlib.sha256(MODULE_PATH.read_bytes()).hexdigest())
        self.assertEqual(record["verdict"], "BOX_PASS")
        self.assertTrue(record["is_expected_user"])

    def test_parse_ignores_other_lines(self):
        found, ended = box.parse_probe_output("noise\nT1 ok 0\nT6.D1 blocked 5\nT2 blocked gaierror\nPROBE_END\n")
        self.assertEqual(found, {"T1": ("ok", "0"), "T6.D1": ("blocked", "5"), "T2": ("blocked", "gaierror")})
        self.assertTrue(ended)
        self.assertFalse(box.parse_probe_output("T1 ok 0\nPROBE_END\nT2 ok 0")[1])


class T11NoSubprocessOutsideProbe(unittest.TestCase):
    def test_no_subprocess_import_in_module_code(self):
        tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                self.assertNotIn("subprocess", [alias.name.split(".")[0] for alias in node.names])
            if isinstance(node, ast.ImportFrom):
                self.assertNotEqual((node.module or "").split(".")[0], "subprocess")
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "__import__":
                self.fail("dynamic import")
        self.assertIn("import subprocess", box.PROBE_SCRIPT)


class T12Ps1Source(unittest.TestCase):
    def setUp(self):
        self.raw = PS1_PATH.read_bytes()
        self.text = self.raw.decode("ascii")

    def test_rules(self):
        text = self.text
        self.assertTrue(self.raw.isascii())
        self.assertIn("-LogonType S4U", text)
        self.assertNotIn("password", text.lower())
        finally_part = text[text.rindex("} finally {"):]
        self.assertIn("Stop-ScheduledTask", finally_part)
        self.assertIn("Unregister-ScheduledTask", finally_part)
        self.assertIn("hash-object --no-filters", text)
        self.assertIn("rev-parse", text)
        self.assertRegex(text, r"cmd /c \$showLine")
        self.assertRegex(text, r"\$showLine = 'git -C .* show .* > ")
        sid_lines = [line for line in text.splitlines() if "S-1-15-2-1" in line]
        self.assertEqual(len(sid_lines), 1)
        self.assertIn("$PyDir", sid_lines[0])
        self.assertIn("robocopy", text)
        self.assertIn("ReparsePoint", text)
        self.assertIn("GetOwner", text)
        self.assertIn("-RunLevel Limited", text)
        self.assertIn("-AllowStartIfOnBatteries", text)
        self.assertIn("New-TimeSpan -Minutes 10", text)
        self.assertNotIn(OWNER_NAME, self.raw.decode("ascii", "replace"))
        self.assertNotIn("Set-Content", text)
        self.assertNotIn("Copy-Item", text)


class T13NotWindows(unittest.TestCase):
    def test_no_api_elsewhere_starts_nothing(self):
        original = box.os.name
        try:
            box.os.name = "posix"
            result = box.run_boxed(["a"], tempfile.gettempdir(), {}, FAST, api=None, job_id="j1")
        finally:
            box.os.name = original
        self.assertEqual(result["status"], "START_FAILED")

    def test_exception_never_leaves(self):
        class Broken(FakeApi):
            def make_pipes(self):
                raise RuntimeError("x")
        tmp = tempfile.mkdtemp()
        try:
            api = Broken()
            result = box.run_boxed(["a"], tmp, {"SystemRoot": "C:\\W", "SYSTEMDRIVE": "C:"}, FAST, api=api,
                                   job_id="j1")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(result["status"], "START_FAILED")
        self.assertIn("delete_profile", api.names())


class T14ResultHasNoPaths(SelftestRunBase):
    def test_no_path_ip_or_account(self):
        self.run_selftest()
        files = os.listdir(self.out)
        self.assertEqual(files, [box.RESULT_NAME])  # box folder, marker and T7 file removed
        text = Path(self.out, box.RESULT_NAME).read_text(encoding="ascii")
        data = json.loads(text)
        self.assertEqual(data["schema"], "gemini-d2-boxtest-2")
        for needle in ("secret-token-file", "\\", ":/", "127.0.0.1", box.PUBLIC_IP, "Donghan2", "donghan2",
                       "agy.exe", "gemini-work", self.tmp):
            self.assertNotIn(needle, text)
        self.assertNotRegex(text, r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b")
        self.assertEqual(data["deny_read_count"], 1)
        self.assertIn("T6.D1", data["probes"])
        self.assertIs(data["receiver_lan_present"], False)
        self.assertTrue(data["receiver_self_check"])


class T15EnvSystemRoot(unittest.TestCase):
    def test_system_root_added_and_no_parent_keys(self):
        parent = {"SystemRoot": "C:\\Windows", "SYSTEMDRIVE": "C:", "PATH": "C:\\x", "USERPROFILE": "C:\\Users\\u",
                  "APPDATA": "C:\\a"}
        env = box.boxed_env({"TEMP": "t"}, parent=parent)
        self.assertEqual(sorted(env), ["SYSTEMDRIVE", "SystemRoot", "TEMP"])
        self.assertEqual(env["SystemRoot"], "C:\\Windows")
        with self.assertRaises(ValueError):
            box.boxed_env({}, parent={"PATH": "x"})


class T15SelftestEnv(SelftestRunBase):
    def test_selftest_env(self):
        self.run_selftest()
        self.assertEqual(sorted(self.seen["env"]), ["TEMP", "TMP"])
        self.assertTrue(self.seen["box_dir_exists"])
        self.assertEqual(self.seen["argv"][1:3], ["-I", "-S"])


class JudgeBase(unittest.TestCase):
    EXPECTED = ["T1", "T2", "T3", "T4", "T5.L", "T5.N", "T6.D1", "T6.M", "T7"]

    def maps(self):
        control = {name: ("ok", "0") for name in self.EXPECTED}
        boxed = {name: ("blocked", "5" if name.startswith("T6.") or name == "T7" else "10013")
                 for name in self.EXPECTED}
        return control, boxed

    def verdict(self, control, boxed, **kwargs):
        return box.judge(T09Judge.ok_box(), control, boxed, True, self.EXPECTED, 0, **kwargs)


class T16ControlFailureTable(JudgeBase):
    def test_each_control_failure_unproven(self):
        control, boxed = self.maps()
        self.assertEqual(self.verdict(control, boxed)["verdict"], "BOX_PASS")
        for name in ("T1", "T2", "T3", "T4", "T5.L", "T5.N", "T7", "T6.M"):
            with self.subTest(probe=name):
                control, boxed = self.maps()
                control[name] = ("blocked", "10060")
                outcome = self.verdict(control, boxed)
                self.assertEqual(outcome["verdict"], "BOX_UNPROVEN")
                self.assertEqual(outcome["unproven"], [name])
                self.assertIn("unproven", outcome["reasons"])


class T17StrictFiveMarkerAndWrite(JudgeBase):
    def test_other_codes_unproven(self):
        for name in ("T6.M", "T7"):
            for code in ("32", "2"):
                with self.subTest(probe=name, code=code):
                    control, boxed = self.maps()
                    boxed[name] = ("blocked", code)
                    outcome = self.verdict(control, boxed)
                    self.assertEqual(outcome["verdict"], "BOX_UNPROVEN")
                    self.assertIn(name, outcome["unproven"])


class T18ExpectedUser(JudgeBase):
    def test_not_expected_user_unproven(self):
        control, boxed = self.maps()
        outcome = self.verdict(control, boxed, expected_user=False)
        self.assertEqual(outcome["verdict"], "BOX_UNPROVEN")
        self.assertIn("expected_user", outcome["reasons"])


class T18SelftestUser(SelftestRunBase):
    def test_selftest_other_user(self):
        record = box.selftest(self.out, "C:\\a\\agy.exe", "Donghan2", ["token=" + self.secret], runner=self.runner,
                              control=self.control, lan=lambda: None, user=lambda: "someone",
                              python="C:\\py\\python.exe")
        self.assertEqual(record["verdict"], "BOX_UNPROVEN")
        self.assertIs(record["is_expected_user"], False)


class T19DeniedAccountBlocked(JudgeBase):
    def test_control_five_is_outside_the_verdict(self):
        control, boxed = self.maps()
        control["T6.D1"] = ("blocked", "5")
        outcome = self.verdict(control, boxed)
        self.assertEqual(outcome["verdict"], "BOX_PASS")
        self.assertNotIn("T6.D1", outcome["unproven"])
        self.assertEqual(outcome["account_blocked"], ["T6.D1"])
        self.assertEqual(outcome["account_readable"], [])


class T20DeniedControlOther(JudgeBase):
    def test_other_control_failure_unproven(self):
        for value in (("blocked", "32"), ("blocked", "2"), ("blocked", "PermissionError"), None):
            with self.subTest(control=value):
                control, boxed = self.maps()
                if value is None:
                    del control["T6.D1"]
                else:
                    control["T6.D1"] = value
                outcome = self.verdict(control, boxed)
                self.assertEqual(outcome["verdict"], "BOX_UNPROVEN")
                self.assertIn("T6.D1", outcome["unproven"])


class T21DeniedAccountReadable(SelftestRunBase):
    def test_control_ok_box_five(self):
        control = {name: ("ok", "0") for name in JudgeBase.EXPECTED}
        boxed = {name: ("blocked", "5" if name.startswith("T6.") or name == "T7" else "10013")
                 for name in JudgeBase.EXPECTED}
        outcome = box.judge(T09Judge.ok_box(), control, boxed, True, JudgeBase.EXPECTED, 0)
        self.assertEqual(outcome["verdict"], "BOX_PASS")
        self.assertEqual(outcome["account_readable"], ["T6.D1"])
        record = self.run_selftest()
        self.assertEqual(record["verdict"], "BOX_PASS")
        self.assertEqual(record["account_readable_labels"], ["token"])
        self.assertEqual(record["account_boundary"],
                         [{"id": "D1", "label": "token", "control": "ok", "box": "blocked5"}])


class T22DeniedLeak(JudgeBase):
    def test_control_ok_box_ok_fails(self):
        control, boxed = self.maps()
        boxed["T6.D1"] = ("ok", "0")
        outcome = self.verdict(control, boxed)
        self.assertEqual(outcome["verdict"], "BOX_FAIL")
        self.assertIn("T6.D1", outcome["leaked"])
        self.assertIn("leaked", outcome["reasons"])


class T23DenyReadForm(unittest.TestCase):
    def test_bad_forms_exit_two_without_a_box(self):
        from unittest import mock
        tmp = tempfile.mkdtemp()
        try:
            out = os.path.join(tmp, "out")
            for bad in ("noequals", "Token=C:\\x", "a" * 17 + "=C:\\x", "=C:\\x", "token=", "to-ken=C:\\x"):
                with self.subTest(item=bad):
                    import io
                    err = io.StringIO()
                    with mock.patch.object(box, "selftest") as called, mock.patch.object(box, "run_boxed") as ran, \
                            mock.patch.object(box.sys, "stderr", err):
                        code = box.main(["--selftest", "--out", out, "--deny-read", bad])
                    self.assertEqual(code, 2)
                    self.assertRegex(err.getvalue(), r"\ADENY_READ_[A-Z]+\n\Z")  # a code only, never the path
                    self.assertFalse(called.called)
                    self.assertFalse(ran.called)
                    self.assertFalse(os.path.exists(out))
            with self.assertRaises(ValueError):
                box.parse_deny_read(["token=C:\\a", "token=C:\\b"])
            with self.assertRaises(ValueError):
                box.selftest(out, "", "Donghan2", ["Bad=C:\\a"], runner=lambda *a, **k: self.fail("box"))
            self.assertFalse(os.path.exists(out))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(box.parse_deny_read(["token=C:\\a=b", ("z6work", "C:\\w")]),
                         [("token", "C:\\a=b"), ("z6work", "C:\\w")])
        self.assertEqual(len(box.parse_deny_read(["x" * 16 + "=C:\\a"])), 1)


class T23ResultLabelsOnly(SelftestRunBase):
    def test_labels_not_paths(self):
        self.run_selftest()
        text = Path(self.out, box.RESULT_NAME).read_text(encoding="ascii")
        self.assertNotIn("secret-token-file", text)
        self.assertNotIn(self.tmp, text)
        data = json.loads(text)
        self.assertEqual([row["label"] for row in data["account_boundary"]], ["token"])


class T24FileProbesUseWin32(unittest.TestCase):
    def test_no_open_in_file_probes(self):
        tree = ast.parse(box.PROBE_SCRIPT)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                self.assertNotEqual(node.func.id, "open")
        functions = {node.name: ast.get_source_segment(box.PROBE_SCRIPT, node) for node in ast.walk(tree)
                     if isinstance(node, ast.FunctionDef)}
        self.assertIn("_winapi.CreateFile", functions["read_one"])
        self.assertIn("_winapi.ReadFile", functions["read_one"])
        self.assertIn("_winapi.CreateFile", functions["write_one"])
        self.assertNotIn("open(", functions["read_one"])
        self.assertNotIn("open(", functions["write_one"])


class T25Ps1Boundary(unittest.TestCase):
    def test_boundary_lines_and_targets(self):
        text = PS1_PATH.read_bytes().decode("ascii")
        for needle in ("AGY_NOT_FOUND", "NO_RESULT", "ACCOUNT_READABLE", "ACCOUNT_BOUNDARY", "UNMEASURED", "HOLDS",
                       "ABSENT", "signPri.key", "OpenRead"):
            self.assertIn(needle, text)
        for label in ("token", "brain", "z6work", "z6room", "z6backup", "repo", "owner", "npki", "kiwoom"):
            self.assertRegex(text, r"'" + label + r"'")
        agy = text.index("Test-Path -LiteralPath $AgyPath")
        register = re.search(r"(?<!Un)Register-ScheduledTask", text).start()
        self.assertLess(agy, register)
        self.assertNotIn(OWNER_NAME, text)


if __name__ == "__main__":
    unittest.main()
