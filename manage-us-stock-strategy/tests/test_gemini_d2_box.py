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
USER_PS1_PATH = SCRIPT_ROOT / "gemini_d2_boxtest_user.ps1"
AUTHORITY_PATHS = Path(__file__).resolve().parents[2] / "tools" / "dev_pipeline" / "authority-paths.txt"
SPEC = importlib.util.spec_from_file_location("gemini_d2_box", MODULE_PATH)
box = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(box)

OWNER_NAME = "\uae08\ub3d9\ud55c"  # the owner's account name, never written in the script or the result
GOOD_FACTS = {"is_appcontainer": 1, "capability_count": 0, "in_job": True, "sid_match": True}
FAST = box.BoxLimits(seconds=2.0, output_bytes=64, memory_bytes=1 << 20)
FAKE_T1_IP = "13.107.1.1"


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
        # gemini-d2box4: besides the given keys only launch keys (LAUNCH_ENV_KEYS) of this process may appear
        allowed = {"SYSTEMDRIVE", "SYSTEMROOT", "TEMP"} | {key.upper() for key in box.LAUNCH_ENV_KEYS}
        self.assertTrue({"SYSTEMDRIVE", "SystemRoot", "TEMP"} <= set(keys))
        self.assertTrue({key.upper() for key in keys} <= allowed, keys)
        self.assertNotIn("PATH", {key.upper() for key in keys})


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
        # no real name lookup in tests (gemini-d2box5): the default T1 target is a fixed fake
        original_target = box.t1_target
        box.t1_target = lambda: FAKE_T1_IP
        self.addCleanup(setattr, box, "t1_target", original_target)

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
        user = USER_PS1_PATH.read_bytes().decode("ascii")
        self.assertNotIn("S4U", user)  # gemini-d2 2nd edition item 6: Interactive only (old: S4U in the user script)
        self.assertNotIn("password", text.lower())
        self.assertNotIn("password", user.lower())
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
        self.assertIn("-RunLevel Limited", user)
        self.assertIn("-AllowStartIfOnBatteries", user)
        self.assertIn("New-TimeSpan -Minutes 10", user)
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
        # the T1 target is a public address and the one IP the result may carry (gemini-d2box5)
        self.assertEqual(data.pop("t1_ip"), FAKE_T1_IP)
        text = json.dumps(data, ensure_ascii=True, sort_keys=True)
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
        # gemini-d2box4: the launch keys present in the parent (APPDATA, USERPROFILE) are copied too; PATH is not
        self.assertEqual(sorted(env), ["APPDATA", "SYSTEMDRIVE", "SystemRoot", "TEMP", "USERPROFILE"])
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
        user = USER_PS1_PATH.read_bytes().decode("ascii")
        for needle in ("AGY_NOT_FOUND", "ABSENT", "signPri.key", "OpenRead"):
            self.assertIn(needle, text)
        for needle in ("NO_RESULT", "ACCOUNT_READABLE", "ACCOUNT_BOUNDARY", "UNMEASURED", "HOLDS"):
            self.assertIn(needle, user)  # moved to the user script (gemini-d2box3)
        for label in ("token", "brain", "z6work", "z6room", "z6backup", "repo", "owner", "npki", "kiwoom"):
            self.assertRegex(text, r"'" + label + r"'")
        agy = text.index("Test-Path -LiteralPath $AgyPath")
        args_write = text.index("[IO.File]::WriteAllText($ArgsFile")  # the admin half registers no task now
        self.assertLess(agy, args_write)
        self.assertNotIn(OWNER_NAME, text)


def _admin_text():
    return PS1_PATH.read_bytes().decode("ascii")


def _user_text():
    return USER_PS1_PATH.read_bytes().decode("ascii")


def _code_lines(text):
    return [line for line in text.splitlines() if not line.lstrip().startswith("#")]


class T26AdminTargets(unittest.TestCase):
    def test_token_exact_file_and_kiwoom_candidates(self):
        text = _admin_text()
        self.assertIn(r"'C:\gemini-work\home\.gemini\antigravity-cli\antigravity-oauth-token'", text)
        self.assertRegex(text, r"Test-ReadOne \$tokenFile")
        self.assertNotIn("Find-ReadableFile (Join-Path $home2 '.gemini') ", text)
        self.assertIn(r"'C:\OpenAPI'", text)
        self.assertIn("-like 'Kiwoom*'", text)
        self.assertIn(r"Get-ChildItem -LiteralPath 'C:\' -Directory", text)
        self.assertIn("'*OpenAPI*'", text)


class T27AdminRegistersNoTask(unittest.TestCase):
    def test_no_task_creation_and_args_after_batch_right(self):
        text = _admin_text()
        self.assertIsNone(re.search(r"(?<!Un)Register-ScheduledTask", text))
        self.assertNotIn("Start-ScheduledTask", text)
        self.assertNotIn("New-ScheduledTaskPrincipal", text)
        self.assertIn("boxtest-args.json", text)
        # gemini-d2 2nd edition item 6: the batch logon step is gone (old: 6b-batchright and BATCH_RIGHT=granted
        # before the argument file)
        self.assertNotIn("6b-batchright", text)
        self.assertNotIn("BATCH_RIGHT", text)
        self.assertIn("New-Object Text.UTF8Encoding($false)", text)
        self.assertIn("'gemini-d2-boxtest-args-1'", text)
        for key in ("schema", "merge_commit", "python", "module", "out_dir", "agy", "expect_user", "deny_read",
                    "required", "result_name"):
            self.assertRegex(text, r"\n\s+" + key + r"\s+= ")
        self.assertIn("NEXT: sign in as Donghan2, open PowerShell (not elevated), run:", text)
        self.assertIn("'powershell -NoProfile -ExecutionPolicy Bypass -File ' + $UserCopy", text)


class T28AdminBatchRight(unittest.TestCase):
    def test_deny_first_and_grant_to_account_sid_only(self):
        # gemini-d2 2nd edition item 6: the admin half grants no right any more (old: Holders, BATCH_DENIED, then
        # GeminiD2Lsa::Grant of SeBatchLogonRight to the account SID); the LSA block and every grant are gone
        text = _admin_text()
        code = "\n".join(_code_lines(text))
        self.assertNotIn("::Grant(", code)
        for needle in ("BATCH_DENIED", "BATCH_RIGHT=present", "BATCH_RIGHT=granted", "LsaOpenPolicy",
                       "LsaEnumerateAccountsWithUserRight", "LsaAddAccountRights", "SeBatchLogonRight",
                       "SeDenyBatchLogonRight", "$LsaSource", "GeminiD2Lsa"):
            self.assertNotIn(needle, text)
        for banned in ("secedit", "ntrights", "S-1-5-32-545', 'SeBatch", "Grant('S-1"):
            self.assertNotIn(banned, text)


class T29AdminFailedStepAndCopy(unittest.TestCase):
    def test_step_names_and_user_script_copy(self):
        text = _admin_text()
        self.assertIn("'FAILED step=' + $Step + ' hr=0x'", text)
        self.assertIn("{0:X8}", text)
        for step in ("1-admin", "2-roots", "3-copy", "4-bin", "5-boxtest", "6-targets", "7-args"):
            self.assertIn("$Step = '" + step + "'", text)
        self.assertNotIn("$Step = '6b-batchright'", text)  # gemini-d2 2nd edition item 6 (old: 6b in the list)
        self.assertIn("$UserRelPath = 'manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1'", text)
        self.assertIn("Copy-FromMerge $RelPath $BinCopy", text)
        self.assertIn("Copy-FromMerge $UserRelPath $UserCopy", text)
        self.assertIn("hash-object --no-filters $Dest", text)


class T30UserChecksBeforeTask(unittest.TestCase):
    def test_account_and_args_checks_first(self):
        text = _user_text()
        register = re.search(r"(?<!Un)Register-ScheduledTask", text).start()
        for code in ("WRONG_ACCOUNT", "NO_ARGS", "BAD_ARGS"):
            self.assertLess(text.index("throw '" + code + "'"), register)
        self.assertLess(text.rindex("throw 'BAD_ARGS'"), register)
        self.assertIn("$BinPrefix = 'C:\\gemini-d2-bin\\'", text)
        self.assertIn("$OutPrefix = 'C:\\gemini-d2-state\\boxtest\\'", text)
        self.assertIn("Test-Under ([string]$ArgData.python) $BinPrefix", text)
        self.assertIn("Test-Under ([string]$ArgData.module) $BinPrefix", text)
        self.assertIn("Test-Under ([string]$ArgData.out_dir) $OutPrefix", text)
        self.assertIn("OrdinalIgnoreCase", text)
        self.assertIn("Contains('..')", text)
        self.assertIn("IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)", text)
        self.assertIn("$ArgsFile = 'C:\\gemini-d2-bin\\boxtest-args.json'", text)
        self.assertNotRegex(text, r"(?m)^param\(")


class T31UserS4UFirst(unittest.TestCase):
    def test_s4u_before_interactive_limited_only(self):
        # gemini-d2 2nd edition item 6: one Interactive try only (old: S4U first, then Interactive into out_dir-i)
        text = _user_text()
        self.assertNotIn("S4U", text)
        self.assertEqual(text.count("-LogonType Interactive -RunLevel Limited"), 1)
        self.assertNotIn("-Password", text)
        self.assertNotIn("password", text.lower())
        self.assertNotIn("Highest", text)
        self.assertIn("Limited", text)
        self.assertNotIn("S4U_REGISTER_FAILED", text)
        self.assertNotIn("S4U_NO_RESULT", text)
        self.assertNotIn("$outDir + '-i'", text)
        self.assertIn("$outDir = [string]$ArgData.out_dir", text)
        self.assertIn("$TaskName = 'InvestmentV2-GeminiD2BoxTest'", text)


class T32UserResultLines(unittest.TestCase):
    def test_result_boundary_logon_and_finally(self):
        text = _user_text()
        for needle in ("'verdict='", "'stage='", "'win32_error='", "'unproven='", "'leaked='", "'missing='",
                       "'reasons='", "ACCOUNT_BOUNDARY: HOLDS", "ACCOUNT_BOUNDARY: BROKEN ",
                       "ACCOUNT_BOUNDARY: UNMEASURED ", "'logon='", "$logon = 'Interactive'",
                       "$Required = @($ArgData.required)", "'FAILED step=' + $Step + ' hr=0x'"):
            self.assertIn(needle, text)
        for step in ("1-account", "2-args", "3-interactive", "4-result", "5-boundary"):
            self.assertIn("$Step = '" + step + "'", text)
        # gemini-d2 2nd edition item 6 (old: $logon = 'S4U' and step 3-s4u present)
        self.assertNotIn("$logon = 'S4U'", text)
        self.assertNotIn("$Step = '3-s4u'", text)
        finally_part = text[text.rindex("} finally {"):]
        self.assertIn("Stop-ScheduledTask", finally_part)
        self.assertIn("Unregister-ScheduledTask", finally_part)
        self.assertNotIn("antigravity-oauth-token", text)
        self.assertNotIn("icacls", text)


class T33AsciiNoOwnerName(unittest.TestCase):
    def test_both_scripts(self):
        for path in (PS1_PATH, USER_PS1_PATH):
            raw = path.read_bytes()
            self.assertTrue(raw.isascii(), path.name)
            self.assertNotIn(OWNER_NAME, raw.decode("ascii", "replace"))
            self.assertNotIn(OWNER_NAME.encode("utf-8"), raw)


class T34AuthorityPath(unittest.TestCase):
    def test_user_script_line_once_below_admin(self):
        lines = AUTHORITY_PATHS.read_text(encoding="utf-8").splitlines()
        user = "manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1"
        self.assertEqual(lines.count(user), 1)
        admin_at = lines.index("manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1")
        self.assertEqual(lines[admin_at + 1], user)


class T35MovedExpectations(unittest.TestCase):
    def test_task_lines_live_in_the_user_script(self):
        # T12 and T25 expectations about the task now read the user script (gemini-d2box3)
        user = _user_text()
        for needle in ("-AllowStartIfOnBatteries", "-DontStopIfGoingOnBatteries", "New-TimeSpan -Minutes 10",
                       "-WorkingDirectory $BinRoot", "'--expect-user', $Expected, '--deny-read'", "'--selftest'",
                       "'-I', '-S'"):
            self.assertIn(needle, user)

LAUNCH_PARENT = {"SystemRoot": "C:\\Windows", "SYSTEMDRIVE": "C:", "TEMP": "C:\\t", "TMP": "C:\\tmp",
                 "LOCALAPPDATA": "C:\\l", "APPDATA": "C:\\a", "USERPROFILE": "C:\\u",
                 "ComSpec": "C:\\Windows\\system32\\cmd.exe", "PATHEXT": ".COM;.EXE", "windir": "C:\\Windows",
                 "PATH": "C:\\x", "SECRET_X": "s"}


class T36LaunchKeysCopied(unittest.TestCase):
    def test_launch_keys_from_parent_only(self):
        env = box.boxed_env({}, parent=LAUNCH_PARENT)
        self.assertEqual(box.LAUNCH_ENV_KEYS, ("TEMP", "TMP", "LOCALAPPDATA", "APPDATA", "USERPROFILE", "ComSpec",
                                               "PATHEXT", "windir"))
        for key in box.LAUNCH_ENV_KEYS:
            self.assertEqual(env[key], LAUNCH_PARENT[key])
        self.assertNotIn("PATH", env)
        self.assertNotIn("SECRET_X", env)
        self.assertEqual(sorted(env), sorted(box.LAUNCH_ENV_KEYS + box.REQUIRED_ENV_KEYS))


class T37LaunchKeysMissing(unittest.TestCase):
    def test_missing_launch_key_skipped_missing_system_root_fails(self):
        env = box.boxed_env({}, parent={"SystemRoot": "C:\\Windows", "SYSTEMDRIVE": "C:", "PATH": "x"})
        self.assertEqual(sorted(env), ["SYSTEMDRIVE", "SystemRoot"])
        env = box.boxed_env({}, parent={"SystemRoot": "C:\\Windows", "SYSTEMDRIVE": "C:", "TEMP": ""})
        self.assertNotIn("TEMP", env)
        with self.assertRaises(ValueError):
            box.boxed_env({}, parent={"SYSTEMDRIVE": "C:", "TEMP": "t", "PATH": "x"})


class T38GivenEnvWins(unittest.TestCase):
    def test_given_value_wins_case_ignored(self):
        env = box.boxed_env({"temp": "mine", "Userprofile": "me"}, parent=LAUNCH_PARENT)
        self.assertEqual(env["temp"], "mine")
        self.assertEqual(env["Userprofile"], "me")
        self.assertNotIn("TEMP", env)
        self.assertNotIn("USERPROFILE", env)
        self.assertEqual(env["TMP"], "C:\\tmp")


class T39EnvBlockRule(unittest.TestCase):
    def test_sorted_without_case_and_nul_ends(self):
        block = box.env_block(box.boxed_env({}, parent=LAUNCH_PARENT))
        self.assertTrue(block.endswith("\0\0"))
        names = [entry.split("=", 1)[0] for entry in block[:-2].split("\0")]
        self.assertEqual(names, sorted(names, key=str.upper))
        self.assertEqual(len(names), len(box.LAUNCH_ENV_KEYS) + len(box.REQUIRED_ENV_KEYS))
        self.assertEqual(box.env_block({"b": "2", "A": "1"}), "A=1\0b=2\0\0")


class T40UserS4UFailureText(unittest.TestCase):
    def test_register_and_start_failure_lines_then_interactive(self):
        # gemini-d2 2nd edition item 6: no S4U failure text any more (old: Format-TaskError, S4U_START_FAILED, then
        # the Interactive block, two Start-ScheduledTask lines); one Interactive task, started once
        text = _user_text()
        self.assertNotIn("function Format-TaskError(", text)
        self.assertNotIn("S4U_START_FAILED", text)
        self.assertIn("' hex=0x' + ('{0:X8}' -f $info.LastTaskResult)", text)
        code = "\n".join(_code_lines(text))
        interactive = code.index("-LogonType Interactive")
        self.assertLess(code.index("Remove-BoxTask\n"), interactive)
        after = code[interactive:]
        self.assertLess(after.index("Start-ScheduledTask -TaskName $TaskName"), after.index("if ($null -eq $result) {"))
        wait_fn = code[code.index("function Wait-BoxResult"):code.index("function Get-LastResult")]
        self.assertNotIn("Start-ScheduledTask", wait_fn)
        self.assertEqual(code.count("Start-ScheduledTask -TaskName $TaskName"), 1)


class T41AdminRemovesOldArgs(unittest.TestCase):
    def test_old_args_file_removed_in_step_one(self):
        text = _admin_text()
        code = "\n".join(_code_lines(text))
        remove = code.index("if (Test-Path -LiteralPath $ArgsFile) { Remove-Item -LiteralPath $ArgsFile -Force }")
        self.assertLess(code.index("throw 'not elevated'"), remove)
        self.assertLess(remove, code.index("$Step = '2-roots'"))
        self.assertLess(remove, code.index("$Step = '7-args'"))  # gemini-d2 2nd edition item 6 (old: 6b-batchright)
        self.assertNotIn("$Step = '6b-batchright'", code)


class T42AsciiNoOwnerNameStill(unittest.TestCase):
    def test_both_scripts_after_d2box4(self):
        for path in (PS1_PATH, USER_PS1_PATH):
            raw = path.read_bytes()
            self.assertTrue(raw.isascii(), path.name)
            self.assertNotIn(OWNER_NAME.encode("utf-8"), raw)
            self.assertNotIn(OWNER_NAME, raw.decode("ascii", "replace"))


class T43T1TargetResolved(unittest.TestCase):
    def test_first_ipv4_from_resolver(self):
        seen = []

        def resolver(*args):
            seen.append(args)
            return [(box.socket.AF_INET, box.socket.SOCK_STREAM, 6, "", ("13.107.1.1", 443))]
        self.assertEqual(box.t1_target(resolver=resolver), "13.107.1.1")
        self.assertEqual(seen, [(box.PUBLIC_NAME, 443, box.socket.AF_INET, box.socket.SOCK_STREAM)])


class T44T1TargetFallback(unittest.TestCase):
    def test_error_empty_or_not_ipv4_gives_fallback(self):
        def raises(*args):
            raise OSError("no name")
        self.assertEqual(box.t1_target(resolver=raises), "8.8.8.8")
        self.assertEqual(box.t1_target(resolver=lambda *a: []), "8.8.8.8")
        for bad in ("2001:db8::1", "999.1.1.1", "host.example", "", None):
            result = [(box.socket.AF_INET, box.socket.SOCK_STREAM, 6, "", (bad, 443))]
            self.assertEqual(box.t1_target(resolver=lambda *a, r=result: r), "8.8.8.8", repr(bad))


class T45SelftestUsesT1Target(SelftestRunBase):
    def test_control_and_box_use_the_resolved_ip(self):
        record = self.run_selftest()
        control = self.seen["control_args"]
        box_args = self.seen["argv"][5:]
        self.assertEqual(control[control.index("--ip") + 1], FAKE_T1_IP)
        self.assertEqual(box_args[box_args.index("--ip") + 1], FAKE_T1_IP)
        self.assertEqual(record["t1_ip"], FAKE_T1_IP)

    def test_given_target_and_bad_target(self):
        record = box.selftest(self.out, "C:\\a\\agy.exe", "Donghan2", ["token=" + self.secret], runner=self.runner,
                              control=self.control, lan=lambda: None, user=lambda: "donghan2",
                              python="C:\\py\\python.exe", target=lambda: "not-an-ip")
        control = self.seen["control_args"]
        self.assertEqual(control[control.index("--ip") + 1], "8.8.8.8")
        self.assertEqual(record["t1_ip"], "8.8.8.8")


class T46FallbackConstant(unittest.TestCase):
    def test_public_ip_and_no_old_address(self):
        self.assertEqual(box.PUBLIC_IP, "8.8.8.8")
        self.assertNotIn("1.1.1.1", MODULE_PATH.read_text(encoding="utf-8"))


class T47T1TargetPublicOnly(unittest.TestCase):
    """gemini-d2 2nd edition item 7 (d2box5 Judge R1): a resolved address that is not global is never T1."""

    def test_private_and_loopback_give_fallback_public_kept(self):
        for address, expected in (("10.0.0.5", box.PUBLIC_IP), ("127.0.0.1", box.PUBLIC_IP),
                                  ("192.168.0.10", box.PUBLIC_IP), ("104.76.80.143", "104.76.80.143")):
            result = [(box.socket.AF_INET, box.socket.SOCK_STREAM, 6, "", (address, 443))]
            with self.subTest(address=address):
                self.assertEqual(box.t1_target(resolver=lambda *a, r=result: r), expected)

    def test_module_header_names_the_interactive_task(self):
        text = MODULE_PATH.read_text(encoding="utf-8")
        self.assertIn("its scheduled task (Interactive, signed-in session)", text)
        self.assertNotIn("S4U scheduled task (session 0)", text)


if __name__ == "__main__":
    unittest.main()
