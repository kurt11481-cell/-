"""Tests of gemini-hk3a5: the default DACL of the restricted R1 token (logon SID and SYSTEM) and the R1 measurements
that run agy -p with one fixed prompt.

Only fakes: no real token, process, agy or Windows call. The fakes of test_gemini_worker are used through that
module (base.FakeR1Launcher, base.BenchCase); none of its test classes is imported or inherited here.
"""

from __future__ import annotations

import ast
import contextlib
import ctypes
import inspect
import io
import json
import sys
import unittest
from ctypes import wintypes
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "manage-us-stock-strategy" / "scripts"
TESTS = ROOT / "manage-us-stock-strategy" / "tests"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(TESTS))

import gemini_worker as gw  # noqa: E402
import test_gemini_worker as base  # noqa: E402

WORKER_SOURCE = SCRIPTS / "gemini_worker.py"
POINTER_SIZE = ctypes.sizeof(ctypes.c_void_p)


def h(value):
    return getattr(value, "value", value)


class SidAndAttributes(ctypes.Structure):
    _fields_ = [("Sid", ctypes.c_void_p), ("Attributes", ctypes.c_uint32)]


class TokenGroupsOne(ctypes.Structure):
    _fields_ = [("GroupCount", ctypes.c_uint32), ("Groups", SidAndAttributes * 1)]


class DefaultDaclInfo(ctypes.Structure):
    _fields_ = [("DefaultDacl", ctypes.c_void_p)]


class FakeDaclLayer:
    """Fake ctypes bindings of _logon_default_dacl. The token information read fills a real TOKEN_GROUPS layout
    (DWORD count, then one SID_AND_ATTRIBUTES) whose SID address points into the same buffer, as Windows does.
    fail names a step that gives 0; error names a step that raises."""

    SYSTEM = 0x5150
    LOGON_LENGTH = 28
    SYSTEM_LENGTH = 12

    def __init__(self, count=1, sid=True, size=None, fail=None, error=None, logon_length=None):
        self.count = count
        self.sid = sid
        self.size = size
        self.fail = fail
        self.error = error
        self.logon_length = self.LOGON_LENGTH if logon_length is None else logon_length
        self.calls = []
        self.groups = None  # (address, size) of the token information buffer that was filled
        self.logon = None
        self.acl = None  # (address, size) of the ACL buffer
        self.dacl = None
        self.adds = 0

    def step(self, name):
        if self.error == name:
            raise RuntimeError(name)
        return self.fail != name

    def token_info(self, token, kind, buffer, size, out):
        self.calls.append(("info", h(token), kind, buffer is None))
        if buffer is None:
            self.step("size")
            out._obj.value = (ctypes.sizeof(TokenGroupsOne) + self.logon_length) if self.size is None else self.size
            return 0  # the size query fails with ERROR_INSUFFICIENT_BUFFER on Windows
        if not self.step("read"):
            return 0
        address = ctypes.addressof(buffer)
        self.groups = (address, h(size))
        groups = TokenGroupsOne.from_buffer(buffer)
        groups.GroupCount = self.count
        self.logon = address + ctypes.sizeof(TokenGroupsOne)
        groups.Groups[0].Sid = self.logon if self.sid else None
        groups.Groups[0].Attributes = 0xC0000007
        return 1

    def string_sid(self, text, out):
        self.calls.append(("string_sid", text))
        if not self.step("string_sid"):
            return 0
        out._obj.value = self.SYSTEM
        return 1

    def sid_length(self, sid):
        return self.logon_length if h(sid) == self.logon else self.SYSTEM_LENGTH

    def init_acl(self, acl, size, revision):
        self.calls.append(("init_acl", size, revision))
        self.acl = (ctypes.addressof(acl), len(acl))
        return 1 if self.step("init_acl") else 0

    def add_allowed(self, acl, revision, mask, sid):
        self.adds += 1
        self.calls.append(("add_allowed", revision, mask, h(sid), ctypes.addressof(acl) == self.acl[0]))
        return 1 if self.step("add_allowed_%d" % self.adds) else 0

    def set_info(self, token, kind, info, size):
        self.calls.append(("set_info", h(token), kind, size))
        self.dacl = info._obj.DefaultDacl
        return 1 if self.step("set_info") else 0

    def local_free(self, pointer):
        self.calls.append(("local_free", h(pointer)))

    def api(self):
        api = object.__new__(gw.LowLauncher._Api)
        api._ct = ctypes
        api._wt = wintypes
        api._token_groups = TokenGroupsOne
        api._default_dacl = DefaultDaclInfo
        api._token_info = self.token_info
        api._string_sid = self.string_sid
        api._sid_length = self.sid_length
        api._init_acl = self.init_acl
        api._add_allowed = self.add_allowed
        api._set_info = self.set_info
        api._local_free = self.local_free
        return api

    def names(self):
        return [call[0] for call in self.calls]


class LogonDefaultDaclTests(unittest.TestCase):
    """_logon_default_dacl on the fake bindings: order, arguments and every failure."""

    TOKEN = 41

    def run_step(self, layer):
        return layer.api()._logon_default_dacl(self.TOKEN)

    def test_order_and_arguments(self):
        layer = FakeDaclLayer()
        self.assertIs(self.run_step(layer), True)
        size = (8 + 2 * 8 + FakeDaclLayer.LOGON_LENGTH + FakeDaclLayer.SYSTEM_LENGTH + 3) & ~3
        self.assertEqual(layer.calls, [("info", 41, 28, True), ("info", 41, 28, False), ("string_sid", "S-1-5-18"),
                                       ("init_acl", size, 2), ("add_allowed", 2, 0x10000000, layer.logon, True),
                                       ("add_allowed", 2, 0x10000000, FakeDaclLayer.SYSTEM, True),
                                       ("set_info", 41, 6, POINTER_SIZE), ("local_free", FakeDaclLayer.SYSTEM)])
        # the logon SID handed to the ACL lies inside the token information buffer, after TOKEN_GROUPS
        start, length = layer.groups
        self.assertEqual(length, ctypes.sizeof(TokenGroupsOne) + FakeDaclLayer.LOGON_LENGTH)
        self.assertTrue(start < layer.logon < start + length)
        # the structure given to SetTokenInformation points at the ACL buffer, which has the computed size
        self.assertEqual(layer.dacl, layer.acl[0])
        self.assertEqual(layer.acl[1], size)

    def test_acl_size_is_rounded_to_four_bytes(self):
        for logon_length, size in ((28, 64), (29, 68), (30, 68), (31, 68), (32, 68)):
            with self.subTest(logon_length=logon_length):
                layer = FakeDaclLayer(logon_length=logon_length)
                self.assertIs(self.run_step(layer), True)
                self.assertEqual(layer.calls[3], ("init_acl", size, 2))

    def test_constants(self):
        low = gw.LowLauncher
        self.assertEqual((low.TOKEN_LOGON_SID, low.TOKEN_DEFAULT_DACL, low.ACL_REVISION, low.GENERIC_ALL,
                          low.SYSTEM_SID), (28, 6, 2, 0x10000000, "S-1-5-18"))
        self.assertEqual(low.FACT_KEYS, ("has_restrictions", "user_attributes", "user_enabled", "level"))

    def test_logon_group_not_exactly_one_or_empty(self):
        for options in ({"count": 0}, {"count": 2}, {"sid": False}):
            with self.subTest(options=options):
                layer = FakeDaclLayer(**options)
                self.assertIs(self.run_step(layer), False)
                self.assertEqual(layer.names(), ["info", "info"])

    def test_size_zero_too_small_or_too_large(self):
        for size in (0, 4, gw.LowLauncher.TOKEN_INFO_MAX + 1):
            with self.subTest(size=size):
                layer = FakeDaclLayer(size=size)
                self.assertIs(self.run_step(layer), False)
                self.assertEqual(layer.names(), ["info"])

    def test_each_step_that_fails_stops_there(self):
        cases = {"read": ["info", "info"],
                 "string_sid": ["info", "info", "string_sid"],
                 "init_acl": ["info", "info", "string_sid", "init_acl", "local_free"],
                 "add_allowed_1": ["info", "info", "string_sid", "init_acl", "add_allowed", "local_free"],
                 "add_allowed_2": ["info", "info", "string_sid", "init_acl", "add_allowed", "add_allowed",
                                   "local_free"],
                 "set_info": ["info", "info", "string_sid", "init_acl", "add_allowed", "add_allowed", "set_info",
                              "local_free"]}
        for step, names in cases.items():
            with self.subTest(step=step):
                layer = FakeDaclLayer(fail=step)
                self.assertIs(self.run_step(layer), False)
                self.assertEqual(layer.names(), names)

    def test_each_step_that_raises_gives_false(self):
        cases = {"size": ["info"],
                 "read": ["info", "info"],
                 "string_sid": ["info", "info", "string_sid"],
                 "init_acl": ["info", "info", "string_sid", "init_acl", "local_free"],
                 "add_allowed_1": ["info", "info", "string_sid", "init_acl", "add_allowed", "local_free"],
                 "add_allowed_2": ["info", "info", "string_sid", "init_acl", "add_allowed", "add_allowed",
                                   "local_free"],
                 "set_info": ["info", "info", "string_sid", "init_acl", "add_allowed", "add_allowed", "set_info",
                              "local_free"]}
        for step, names in cases.items():
            with self.subTest(step=step):
                layer = FakeDaclLayer(error=step)
                self.assertIs(self.run_step(layer), False)
                self.assertEqual(layer.names(), names)
                if "string_sid" in names and step != "string_sid":
                    self.assertEqual(layer.calls[-1], ("local_free", FakeDaclLayer.SYSTEM))


class RestrictUserDaclTests(unittest.TestCase):
    """restrict_user with the default DACL step faked: the new handle only when that step gives True."""

    def make(self, dacl):
        seen = {"restrict": 0, "dacl": [], "close": []}

        def restrict(*args):
            seen["restrict"] += 1
            args[8]._obj.value = 77
            return 1

        def logon_default_dacl(token):
            seen["dacl"].append(token)
            return dacl(token)

        api = object.__new__(gw.LowLauncher._Api)
        api._ct = ctypes
        api._wt = wintypes
        api._sid_and_attributes = SidAndAttributes
        api._token_user = lambda token: (b"buffer", 0x1234, 0)
        api._restrict = restrict
        api._logon_default_dacl = logon_default_dacl
        api._close = lambda handle: seen["close"].append(handle) or True
        return api, seen

    def test_true_gives_the_new_handle(self):
        api, seen = self.make(lambda token: True)
        self.assertEqual(api.restrict_user(11), 77)
        self.assertEqual((seen["dacl"], seen["close"]), ([77], []))

    def test_false_or_error_closes_the_new_handle(self):
        def boom(token):
            raise OSError("x")

        for name, dacl in (("false", lambda token: False), ("truthy not True", lambda token: 1),
                           ("none", lambda token: None), ("error", boom)):
            with self.subTest(case=name):
                api, seen = self.make(dacl)
                self.assertIsNone(api.restrict_user(11))
                self.assertEqual((seen["dacl"], seen["close"]), ([77], [77]))

    def test_no_user_or_no_token_skips_the_dacl_step(self):
        api, seen = self.make(lambda token: True)
        api._token_user = lambda token: None
        self.assertIsNone(api.restrict_user(11))
        self.assertEqual((seen["restrict"], seen["dacl"], seen["close"]), (0, [], []))
        api, seen = self.make(lambda token: True)
        api._restrict = lambda *args: 0
        self.assertIsNone(api.restrict_user(11))
        self.assertEqual((seen["dacl"], seen["close"]), ([], []))

    def test_launcher_with_the_restricted_token_refused_starts_nothing(self):
        api = base.FakeLowApi(fail="restrict_user")
        launcher = gw.LowLauncher(sec=base.FakeLevel(gw.RID_LOW, api), api=api)
        self.assertIsNone(launcher.run(["a.exe"], "C:\\x", {"A": "1"}, 60, restricted=True))
        for name in ("set_low", "create_suspended", "resume", "duplicate_primary"):
            self.assertNotIn(name, api.names())


class DaclSourceTests(unittest.TestCase):
    """Source words of the default DACL step and the agy -p measurement."""

    def setUp(self):
        self.source = WORKER_SOURCE.read_bytes().decode("ascii")
        self.tree = ast.parse(self.source)
        self.funcs = {node.name: node for node in self.tree.body if isinstance(node, ast.FunctionDef)}

    def test_launcher_words(self):
        low = inspect.getsource(gw.LowLauncher)
        self.assertEqual(low.count("advapi.InitializeAcl"), 1)
        self.assertEqual(low.count("advapi.AddAccessAllowedAce"), 1)
        self.assertEqual(low.count("self._logon_default_dacl("), 1)
        for word in ("TokenOwner", "TOKEN_OWNER", "SetSecurityInfo", "SetKernelObjectSecurity", "TokenPrimaryGroup",
                     "Privilege", "Cred", "KeyringProbe", "Popen", "subprocess.run"):
            with self.subTest(word=word):
                self.assertNotIn(word, low)
        restrict = inspect.getsource(gw.LowLauncher._Api.restrict_user)
        self.assertLess(restrict.index("self._restrict("), restrict.index("self._logon_default_dacl("))
        self.assertIn("self._restrict(token, 0, 1, ct.byref(entry), 0, None, 0, None, ct.byref(new))", restrict)
        for name in ("duplicate_primary", "set_low", "create_suspended", "own_token"):
            with self.subTest(name=name):
                self.assertNotIn("_logon_default_dacl", inspect.getsource(getattr(gw.LowLauncher._Api, name)))
        self.assertNotIn("_logon_default_dacl", inspect.getsource(gw.LowLauncher.run))
        self.assertIn('    FACT_KEYS = ("has_restrictions", "user_attributes", "user_enabled", "level")\r\n',
                      WORKER_SOURCE.read_bytes().decode("ascii"))

    def test_print_args_only_in_the_two_measurement_functions(self):
        self.assertEqual((gw.R1_PRINT_PROMPT, gw.R1_PRINT_ARGS, gw.R1_PRINT_TIMEOUT_SECONDS), ("hi", ("-p", "hi"), 180))
        self.assertEqual(gw.R1TRIAL_TIMEOUT_SECONDS, 60)

        def users(word):
            found = set()
            for name, node in self.funcs.items():
                if any(isinstance(item, ast.Name) and item.id == word for item in ast.walk(node)):
                    found.add(name)
            return found

        self.assertEqual(users("R1_PRINT_ARGS"), {"r1_login", "r1_hook_round"})
        self.assertEqual(users("R1_PRINT_PROMPT"), set())
        self.assertEqual(users("R1_PRINT_TIMEOUT_SECONDS"), {"r1_login"})
        self.assertIn("argv = list(cfg.launcher) + list(R1_PRINT_ARGS)", inspect.getsource(gw.r1_hook_round))
        login = inspect.getsource(gw.r1_login)
        self.assertIn("launch(list(cfg.launcher) + list(R1_PRINT_ARGS), True, True, R1_PRINT_TIMEOUT_SECONDS, "
                      "dict(env))", login)
        self.assertLess(login.index("R1_PRINT_ARGS"), login.index("for number, extra in"))
        # launch is called with positional arguments only in r1_login and r1_hook_round
        for name in ("r1_login", "r1_hook_round"):
            for call in ast.walk(self.funcs[name]):
                if isinstance(call, ast.Call) and getattr(call.func, "id", None) == "launch":
                    self.assertEqual(call.keywords, [], name)

    def test_no_permission_skip_arguments(self):
        text = self.source.lower()
        for word in ("dangerously", "yolo"):
            with self.subTest(word=word):
                self.assertNotIn(word, text)


class TrialPrintTests(base.BenchCase):
    """run_r1_trial M9 with the print check (round 0) on the bench: fake launcher, nothing real is started."""

    def setUp(self):
        super().setUp()
        self.low = base.FakeR1Launcher()
        self.b.cfg.low_launcher = self.low
        self.asked = []

    def ask(self, prompt):
        self.asked.append(prompt)
        return "n"

    def trial(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = gw.run_r1_trial(self.b.cfg, ask=self.ask)
        return code, out.getvalue().splitlines()

    def record(self):
        return json.loads((self.b.out / "r1-trial" / "20261212-100000.json").read_text(encoding="utf-8"))

    def env(self):
        return gw.build_child_env(self.b.cfg.parent_systemroot, self.b.cfg.parent_windir, str(self.b.work),
                                  "_r1-trial", base.FAKE_USER)

    def agy_runs(self):
        return [run for run in self.low.runs if run["word"] == "login"]

    def test_print_zero_ends_m9_without_typing(self):
        code, lines = self.trial()
        self.assertEqual(code, 0)
        record = self.record()
        self.assertEqual(record["m9"], [{"round": 0, "var": None, "login_exit": None, "check_exit": 0,
                                         "asked_again": None, "changed": []}])
        self.assertEqual(record["m9_reason"], None)
        runs = self.agy_runs()
        self.assertEqual(len(runs), 1)
        self.assertEqual({key: runs[0][key] for key in ("place", "argv", "timeout", "restricted", "console", "env")},
                         {"place": "print", "argv": list(self.b.cfg.launcher) + ["-p", "hi"], "timeout": 180,
                          "restricted": True, "console": True, "env": self.env()})
        self.assertEqual(self.low.runs[-1], runs[0])  # the last start of the trial
        self.assertEqual(self.asked, [])
        self.assertIn("gemini-r1-trial PRINT round=0: no typing needed; agy answers once and exits", lines)
        text = "\n".join(lines)
        for word in ("LOGIN", "CHECK", "/quit", "sign in"):
            self.assertNotIn(word, text)
        self.assertTrue(lines[-1].endswith(" m9=-,0,-"))
        self.assertTrue(set(gw.R1TRIAL_KEYS) <= set(record))
        self.assertEqual(set(record["m9"][0]), {"round", "var", "login_exit", "check_exit", "asked_again", "changed"})

    def test_print_not_zero_then_the_interactive_rounds(self):
        for value, shown in ((1, "1"), (None, "-")):
            with self.subTest(value=value):
                self.low.runs.clear()
                self.asked.clear()
                self.low.codes = {("login", "print", True): value}
                code, lines = self.trial()
                self.assertEqual(code, 0)
                record = self.record()
                self.assertEqual(record["m9"][0], {"round": 0, "var": None, "login_exit": None, "check_exit": value,
                                                   "asked_again": None, "changed": []})
                self.assertEqual(record["m9"][1:], [{"round": 1, "var": None, "login_exit": 0, "check_exit": 0,
                                                     "asked_again": "n", "changed": []}])
                runs = self.agy_runs()
                self.assertEqual([(run["place"], run["timeout"]) for run in runs],
                                 [("print", 180), ("", 900), ("", 900)])
                self.assertEqual([run["argv"] for run in runs],
                                 [list(self.b.cfg.launcher) + ["-p", "hi"]] + [list(self.b.cfg.launcher)] * 2)
                self.assertTrue(all(run["restricted"] and run["console"] for run in runs))
                self.assertEqual(self.asked, ["asked to sign in again? (y/n) "])
                notices = [line.split(":", 1)[0] for line in lines[:-1]]
                self.assertEqual(notices, ["gemini-r1-trial PRINT round=0", "gemini-r1-trial LOGIN round=1",
                                           "gemini-r1-trial CHECK round=1"])
                self.assertTrue(lines[-1].endswith(" m9=-,%s,-/0,0,n" % shown))

    def test_print_check_not_run_when_m9_is_skipped(self):
        self.low.codes = {("credread", True): 0}  # keyring open: M9 skipped
        code, lines = self.trial()
        self.assertEqual((code, self.record()["m9"]), (0, "SKIPPED"))
        self.assertEqual(self.agy_runs(), [])
        self.assertNotIn("PRINT", "\n".join(lines))


class HookPrintTests(base.BenchCase):
    """run_r1_hook H2 rounds with agy -p on the bench: fake launcher, nothing real is started."""

    def setUp(self):
        super().setUp()
        self.low = base.FakeR1Launcher()
        self.b.cfg.low_launcher = self.low

    def test_rounds_use_print_args_and_the_shared_console(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = gw.run_r1_hook(self.b.cfg)
        lines = out.getvalue().splitlines()
        self.assertEqual(code, 0)
        runs = [run for run in self.low.runs if run["word"] == "login"]
        self.assertEqual([(run["place"], run["restricted"], run["console"], run["timeout"]) for run in runs],
                         [("print", False, True, 300), ("print", True, True, 300)])
        self.assertTrue(all(run["argv"] == list(self.b.cfg.launcher) + ["-p", "hi"] for run in runs))
        self.assertEqual(lines[:2], ["gemini-r1-hook AGY round=%s: no typing needed; agy answers once and exits "
                                     "(about 30 seconds)" % name for name in ("low", "restricted")])
        self.assertNotIn("/quit", "\n".join(lines))
        record = json.loads((self.b.out / "r1-trial" / "20261212-100000-hook.json").read_text(encoding="utf-8"))
        self.assertEqual((record["h2_low_exit"], record["h2_restricted_exit"]), (0, 0))
        self.assertEqual(lines[-1], gw.r1_hook_done_line(record))

    def test_agy_job_argv_still_has_no_print_flag(self):
        for model in (base.HYDROGEN, base.NEON):
            with self.subTest(model=model):
                self.assertNotIn("-p", gw.agy_argv(self.b.cfg, model))


if __name__ == "__main__":
    unittest.main()
