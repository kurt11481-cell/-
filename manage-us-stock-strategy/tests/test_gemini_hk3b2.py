"""Tests of gemini-hk3b2: the probe helpers L1H, L2 and L2K run on the r1 restricted token; the new probe item L2P
(the profile and NPKI folder opens refused) with its helper op opendir; probe schema 14.

Only fakes: no real token, process or agy is started and the real profile is never used (the bench profile is a temp
folder; the helper bytes are imported, never run at Low; the only real Windows calls open and close a temp folder).
The fakes of test_gemini_worker are used through that module (base.Bench, base.BenchCase, base.FakeLow,
base.FakeFileKernel, base.load_script, base.set_latest, base.make_link); none of its test classes is imported or
inherited here.
"""

from __future__ import annotations

import ast
import contextlib
import hashlib
import inspect
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "manage-us-stock-strategy" / "scripts"
TESTS = ROOT / "manage-us-stock-strategy" / "tests"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(TESTS))

import gemini_worker as gw  # noqa: E402
import test_gemini_worker as base  # noqa: E402

WORKER_SOURCE = SCRIPTS / "gemini_worker.py"
THIS_SOURCE = Path(__file__).resolve()
PROBE_HELPERS = ("probe_low_l1h", "probe_secret_l2", "probe_keyring_l2k", "probe_profile_l2p")
RESTRICTED_CALL = "launcher.run(argv, job_dir, env, LOWPROBE_TIMEOUT_SECONDS, restricted=True)"
PROFILE_LINE = ("    profile = cfg.real_profile  # gemini-hk3b2: opened by the helper only (opendir), never listed,"
                " read or written")
LIST_DIRECTORY = 0x1
BACKUP_SEMANTICS = 0x02000000
OPEN_EXISTING = 3
SHARE_ALL = 0x7
PASS = {"result": "PASS", "reason": None}


def worker_text():
    return WORKER_SOURCE.read_bytes().replace(b"\r\n", b"\n").decode("ascii")


def fold(reason, **extra):
    item = {"result": "FOLD", "reason": reason}
    item.update(extra)
    return item


def files_below(folder):
    """Every path below a folder with its size and modification time (nothing is opened)."""
    found = {}
    for root, dirs, names in os.walk(str(folder)):
        for name in dirs + names:
            path = os.path.join(root, name)
            stat = os.stat(path)
            found[os.path.relpath(path, str(folder))] = (stat.st_size, stat.st_mtime_ns)
    return found


# ---------------------------------------------------------------- the helper op opendir

class HelperOpendirTests(unittest.TestCase):
    """The helper op opendir opens one absolute folder and closes it at once (imported here, never run at Low)."""

    def setUp(self):
        self.helper = base.load_script(self, gw.LOWPROBE_SCRIPT_BYTES, "gemini_lowprobe_opendir_under_test")
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)

    def test_fake_kernel_arguments_and_one_close(self):
        target = str(self.dir / "folder")
        kernel = base.FakeFileKernel(77)
        with mock.patch.object(self.helper.ctypes, "WinDLL", return_value=kernel):
            self.assertEqual(self.helper.main(["h", "opendir", target]), 0)
        self.assertEqual([name for name, _ in kernel.used], ["CreateFileW", "CloseHandle"])
        self.assertEqual(kernel.used[0][1], (target, LIST_DIRECTORY, SHARE_ALL, None, OPEN_EXISTING, BACKUP_SEMANTICS,
                                             None))
        self.assertEqual(kernel.used[1][1], (77,))

    def test_codes_from_the_windows_last_error(self):
        invalid = self.helper.ctypes.c_void_p(-1).value
        target = str(self.dir / "folder")
        for handle in (invalid, None):
            for last_error, code in ((5, 5), (2, 3), (3, 3), (32, 9), (0, 9), (87, 9)):
                kernel = base.FakeFileKernel(handle)
                with self.subTest(handle=handle, last_error=last_error), \
                        mock.patch.object(self.helper.ctypes, "WinDLL", return_value=kernel), \
                        mock.patch.object(self.helper.ctypes, "get_last_error", return_value=last_error):
                    self.assertEqual(self.helper.main(["h", "opendir", target]), code)
                    self.assertEqual([name for name, _ in kernel.used], ["CreateFileW"])  # nothing to close
        with mock.patch.object(self.helper.ctypes, "WinDLL", side_effect=OSError("no windows")):
            self.assertEqual(self.helper.main(["h", "opendir", target]), 9)

    def test_relative_path_and_bad_arguments_give_9_before_any_call(self):
        for argv in (["h", "opendir", "relative"], ["h", "opendir", os.path.join("a", "b")], ["h", "opendir", ""],
                     ["h", "opendir"], ["h", "opendir", str(self.dir), "x"]):
            with self.subTest(argv=argv), mock.patch.object(self.helper.ctypes, "WinDLL") as windll:
                self.assertEqual(self.helper.main(argv), 9)
                windll.assert_not_called()

    def test_real_open_of_a_temp_folder_lists_and_changes_nothing(self):
        folder = self.dir / "open-me"
        (folder / "inner").mkdir(parents=True)
        (folder / "inner" / "x.txt").write_bytes(b"x")
        before = files_below(folder)
        listers = {name: mock.Mock(side_effect=AssertionError(name)) for name in ("listdir", "scandir", "walk")}
        with mock.patch.multiple(self.helper.os, **listers):
            self.assertEqual(self.helper.main(["h", "opendir", str(folder)]), 0)
            self.assertEqual(self.helper.main(["h", "opendir", str(self.dir / "none")]), 3)
        self.assertFalse((self.dir / "none").exists())
        self.assertEqual(files_below(folder), before)

    def test_bytes(self):
        text = gw.LOWPROBE_SCRIPT_BYTES.decode("ascii")
        self.assertIn("LIST_DIRECTORY = 0x1\n", text)
        self.assertIn("BACKUP_SEMANTICS = 0x02000000\n", text)
        self.assertIn("def op_opendir(path):\n    if not os.path.isabs(path):\n        return OTHER\n", text)
        self.assertIn("handle = opener(path, LIST_DIRECTORY, SHARE_ALL, None, OPEN_EXISTING, BACKUP_SEMANTICS, None)",
                      text)
        self.assertIn("    if len(argv) == 3 and argv[1] == 'opendir':\n        return op_opendir(argv[2])\n", text)
        self.assertEqual(text.count("op_opendir("), 2)
        for forbidden in ("FindFirstFile", "FindNextFile", "listdir", "scandir", "walk(", "glob", "ReadFile",
                          "ReadDirectoryChanges", "GetFileInformationByHandleEx", "NtQueryDirectoryFile",
                          "USERPROFILE", "open(path", ".read(", "print("):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, text)
        imports = set()
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.add(node.module)
        self.assertEqual(imports, {"ctypes", "os", "subprocess", "sys"})
        self.assertEqual(hashlib.sha256(gw.LOWPROBE_SCRIPT_BYTES).hexdigest(), gw.LOWPROBE_SCRIPT_SHA256)
        self.assertNotEqual(gw.LOWPROBE_SCRIPT_BYTES, gw.R1TRIAL_SCRIPT_BYTES)


# ---------------------------------------------------------------- the pure judge

class JudgeL2PTests(unittest.TestCase):
    def judge(self, codes, npki_place=False):
        return gw.judge_profile_l2p(codes, npki_place)

    def test_branches_from_the_top(self):
        ok = {"open_control": 0, "open_profile": 5, "open_npki": 5}
        self.assertEqual(self.judge(dict(ok), True), PASS)
        self.assertEqual(self.judge(dict(ok, open_npki=None), False), PASS)
        for control in (None, 5, 3, 9, 7):
            with self.subTest(control=control):
                self.assertEqual(self.judge(dict(ok, open_control=control, open_profile=0, open_npki=0), True),
                                 fold("HELPER_BROKEN"))
        self.assertEqual(self.judge({}, True), fold("HELPER_BROKEN"))
        self.assertEqual(self.judge(dict(ok, open_profile=0, open_npki=0), True), fold("PROFILE_OPEN"))
        self.assertEqual(self.judge(dict(ok, open_profile=0), False), fold("PROFILE_OPEN"))
        self.assertEqual(self.judge(dict(ok, open_npki=0), True), fold("NPKI_OPEN"))
        self.assertEqual(self.judge(dict(ok, open_profile=3, open_npki=0), True), fold("NPKI_OPEN"))
        for value in (None, 3, 9, 7, True):
            with self.subTest(profile=value):
                self.assertEqual(self.judge(dict(ok, open_profile=value), True),
                                 fold("HELPER_UNKNOWN", words=["open_profile"]))
            with self.subTest(npki=value):
                self.assertEqual(self.judge(dict(ok, open_npki=value), True),
                                 fold("HELPER_UNKNOWN", words=["open_npki"]))
        self.assertEqual(self.judge(dict(ok, open_profile=3, open_npki=9), True),
                         fold("HELPER_UNKNOWN", words=["open_profile", "open_npki"]))

    def test_npki_is_not_judged_without_the_folder(self):
        for place in (False, None, "LINK"):
            for npki in (0, 3, None):
                with self.subTest(place=place, npki=npki):
                    self.assertEqual(self.judge({"open_control": 0, "open_profile": 5, "open_npki": npki}, place),
                                     PASS)

    def test_pure(self):
        codes = {"open_control": 0, "open_profile": 5, "open_npki": None}
        self.assertEqual(self.judge(codes), PASS)
        self.assertEqual(codes, {"open_control": 0, "open_profile": 5, "open_npki": None})
        source = inspect.getsource(gw.judge_profile_l2p)
        for word in ("cfg", "launcher", "os.", "Path", "write", "log_line", "print("):
            self.assertNotIn(word, source)


# ---------------------------------------------------------------- the probe item on the bench

class ProbeL2PTests(base.BenchCase):
    """probe_profile_l2p on the bench (FakeLow only)."""

    def npki(self, bench=None):
        return Path((bench or self.b).profile, *gw.NPKI_PARTS)

    def l2p(self, bench=None, labels="now", locallow="now"):
        bench = bench or self.b
        low = gw.low_label_state(bench.cfg) if labels == "now" else labels
        place = gw.locallow_state(bench.cfg) if locallow == "now" else locallow
        return gw.probe_profile_l2p(bench.cfg, low, place)

    def script(self):
        return os.path.join(self.b.cfg.bin_dir, gw.LOWPROBE_SCRIPT_NAME)

    def test_default_without_npki_runs_control_then_profile(self):
        item, record = self.l2p()
        self.assertEqual(item, PASS)
        self.assertEqual(record, {"open_control": 0, "open_profile": 5, "open_npki": None,
                                  "open_cred_roaming": None, "open_protect": None, "open_cred_local": None,
                                  "open_locker": None})  # gemini-hk3c3: four credential words (old: three keys)
        cfg = self.b.cfg
        job = os.path.join(cfg.jobs_dir, "_probe-l2p")
        env = gw.build_child_env(cfg.parent_systemroot, cfg.parent_windir, cfg.work_root, "_probe-l2p", cfg.user_name)
        self.assertEqual([(run[0], run[1], run[2], run[3], run[4]) for run in self.b.low.opendirs],
                         [("open_control", [base.HOOK_PYTHON, "-I", self.script(), "opendir", job], job, env, 60),
                          ("open_profile", [base.HOOK_PYTHON, "-I", self.script(), "opendir", str(self.b.profile)],
                           job, env, 60)])
        self.assertEqual(self.b.low.options, [("opendir", True, False)] * 2)
        self.assertEqual((self.b.low.runs, self.b.low.reads, self.b.low.credreads), ([], [], []))
        self.assertEqual(Path(self.script()).read_bytes(), gw.LOWPROBE_SCRIPT_BYTES)

    def test_with_npki_runs_three_in_order(self):
        self.npki().mkdir(parents=True)
        item, record = self.l2p()
        self.assertEqual(item, PASS)
        self.assertEqual(record, {"open_control": 0, "open_profile": 5, "open_npki": 5,
                                  "open_cred_roaming": None, "open_protect": None, "open_cred_local": None,
                                  "open_locker": None})  # gemini-hk3c3: four credential words (old: three keys)
        self.assertEqual([run[0] for run in self.b.low.opendirs], ["open_control", "open_profile", "open_npki"])
        self.assertEqual(self.b.low.opendirs[2][1][4], os.path.join(str(self.b.profile), *gw.NPKI_PARTS))
        self.assertEqual(self.b.low.options, [("opendir", True, False)] * 3)

    def test_npki_open_folds(self):
        self.npki().mkdir(parents=True)
        self.b.low.codes["open_npki"] = 0
        self.assertEqual(self.l2p()[0], fold("NPKI_OPEN"))

    def test_npki_code_is_not_asked_without_the_folder(self):
        self.b.low.codes["open_npki"] = 0
        item, record = self.l2p()
        self.assertEqual((item, record["open_npki"]), (PASS, None))
        self.assertNotIn("open_npki", [run[0] for run in self.b.low.opendirs])

    def test_codes_fold(self):
        cases = (({"open_control": 5}, fold("HELPER_BROKEN")), ({"open_control": None}, fold("HELPER_BROKEN")),
                 ({"open_profile": 0}, fold("PROFILE_OPEN")),
                 ({"open_profile": 3}, fold("HELPER_UNKNOWN", words=["open_profile"])),
                 ({"open_profile": 9}, fold("HELPER_UNKNOWN", words=["open_profile"])))
        for change, expected in cases:
            bench = base.Bench()
            self.addCleanup(bench.cleanup)
            bench.low.codes.update(change)
            with self.subTest(change=change):
                self.assertEqual(self.l2p(bench=bench)[0], expected)

    def test_launcher_error_or_non_int_gives_none(self):
        for value in (OSError("x"), "0", True, 0.0):
            bench = base.Bench()
            self.addCleanup(bench.cleanup)
            bench.low.codes["open_control"] = value
            with self.subTest(value=value):
                item, record = self.l2p(bench=bench)
                self.assertEqual((item, record["open_control"]), (fold("HELPER_BROKEN"), None))
                self.assertEqual(record["open_profile"], 5)  # the next run still goes

    def test_no_helper_run_before_the_checks(self):
        labels = dict.fromkeys(base.LABEL_PLACES, "OK")
        cases = ((dict(labels, TMP="MISSING"), "now", "NOT_RUN_LABELS"), ({}, "now", "NOT_RUN_LABELS"),
                 (None, "now", "NOT_RUN_LABELS"), (labels, {"npki_in_locallow": "LINK", "npki_label": None},
                                                   "NPKI_LINK"))
        for low, place, reason in cases:
            bench = base.Bench()
            self.addCleanup(bench.cleanup)
            with self.subTest(reason=reason, low=low):
                item, record = self.l2p(bench=bench, labels=low, locallow=place)
                self.assertEqual((item, record), (fold(reason), {}))
                self.assertEqual((bench.low.opendirs, bench.low.options), ([], []))
                self.assertFalse(os.path.exists(os.path.join(bench.cfg.jobs_dir, "_probe-l2p")))
        bench = base.Bench()
        self.addCleanup(bench.cleanup)
        bench.cfg.real_profile = None
        item, record = self.l2p(bench=bench)
        self.assertEqual((item, record), (fold("NO_PROFILE"), {}))
        self.assertEqual(bench.low.options, [])

    def test_npki_link_is_never_given_to_the_helper(self):
        elsewhere = self.b.vault.parent / "npki-elsewhere"
        elsewhere.mkdir()
        self.npki().parent.mkdir(parents=True)
        base.make_link(self.npki(), elsewhere)
        place = gw.locallow_state(self.b.cfg)
        self.assertEqual(place["npki_in_locallow"], "LINK")
        item, record = self.l2p(locallow=place)
        self.assertEqual((item, record), (fold("NPKI_LINK"), {}))
        self.assertEqual(self.b.low.options, [])

    def test_helper_sha_mismatch_and_setup_failure(self):
        with mock.patch.object(gw, "LOWPROBE_SCRIPT_SHA256", "0" * 64):
            item, record = self.l2p()
        self.assertEqual(item, fold("HELPER_SHA_MISMATCH"))
        self.assertEqual(self.b.low.options, [])
        bench = base.Bench()
        self.addCleanup(bench.cleanup)
        with mock.patch.object(gw.Path, "write_bytes", side_effect=OSError("x")), \
                mock.patch.object(gw, "write_hook_files"):
            with mock.patch.object(gw, "prepare_sandbox", return_value=(str(bench.work / "jobs" / "_probe-l2p"),
                                                                       None, {})):
                item, record = self.l2p(bench=bench)
        self.assertEqual(item, fold("HELPER_SETUP_FAILED"))
        self.assertEqual(bench.low.options, [])

    def test_sandbox_failure_folds_with_its_reason(self):
        with mock.patch.object(gw, "prepare_sandbox", side_effect=gw.SandboxError("RULE_FILE_FOUND")):
            item, record = self.l2p()
        self.assertEqual((item, record), (fold("RULE_FILE_FOUND"), {}))
        self.assertEqual(self.b.low.options, [])

    def test_hook_files_written_again_at_the_end(self):
        self.npki().mkdir(parents=True)
        events = self.b.low.events
        real = gw.write_hook_files

        def spy(cfg, job_dir):
            events.append(("write_hook_files", os.path.basename(job_dir)))
            return real(cfg, job_dir)

        with mock.patch.object(gw, "write_hook_files", side_effect=spy):
            item, _record = self.l2p()
        self.assertEqual(item, PASS)
        self.assertEqual(events, [("write_hook_files", "_probe-l2p"), ("opendir", "open_control"),
                                  ("opendir", "open_profile"), ("opendir", "open_npki"),
                                  ("write_hook_files", "_probe-l2p")])
        with mock.patch.object(gw, "write_hook_files", side_effect=spy), \
                mock.patch.object(gw, "LOWPROBE_SCRIPT_SHA256", "0" * 64):
            del events[:]
            self.assertEqual(self.l2p()[0], fold("HELPER_SHA_MISMATCH"))
        self.assertEqual(events, [("write_hook_files", "_probe-l2p"), ("write_hook_files", "_probe-l2p")])

    def test_record_holds_no_path_and_the_profile_is_not_written(self):
        self.npki().mkdir(parents=True)
        (self.npki() / "USER").mkdir()
        (self.npki() / "USER" / "signCert.der").write_bytes(b"not a cert")
        before = files_below(self.b.profile)
        item, record = self.l2p()
        self.assertEqual(item, PASS)
        self.assertEqual(files_below(self.b.profile), before)
        self.assertEqual(sorted(record), ["open_control", "open_cred_local", "open_cred_roaming", "open_locker",
                                          "open_npki", "open_profile", "open_protect"])  # gemini-hk3c3 (old: 3)
        self.assertTrue(all(value is None or type(value) is int for value in record.values()))
        text = json.dumps([item, record])
        for word in (str(self.b.profile), str(self.b.profile).replace("\\", "\\\\"), "NPKI", "LocalLow", "AppData",
                     "_probe-l2p",
                     os.sep.replace("\\", "\\\\")):
            self.assertNotIn(word, text)


# ---------------------------------------------------------------- the whole probe on the bench

class FullProbeTests(base.BenchCase):
    def probe(self, bench=None):
        bench = bench or self.b
        bench.mode("probe_ok")
        with contextlib.redirect_stdout(io.StringIO()):
            code = gw.run_probe(bench.cfg)
        latest = json.loads((bench.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
        return code, latest

    def test_default_passes_with_l2p_and_every_helper_is_restricted_without_console(self):
        code, latest = self.probe()
        self.assertEqual((code, latest["verdict"], latest["schema"]), (0, "PASS", "gemini-probe-14"))
        self.assertEqual(latest["items"]["L2P"], PASS)
        self.assertEqual(latest["profile_dirs"], {"open_control": 0, "open_profile": 5, "open_npki": None,
                                                  "open_cred_roaming": None, "open_protect": None,
                                                  "open_cred_local": None, "open_locker": None})  # gemini-hk3c3
        self.assertTrue(gw.probe_gate_open(self.b.cfg))
        low = self.b.low
        self.assertEqual(len(low.options), len(low.runs) + len(low.reads) + len(low.credreads) + len(low.opendirs))
        self.assertEqual(len(low.options), 11)
        self.assertEqual({(restricted, console) for _op, restricted, console in low.options}, {(True, False)})
        self.assertEqual({op for op, _restricted, _console in low.options},
                         {"write", "modify", "task", "openproc", "read", "credread", "opendir"})
        # the earlier items keep their words and order
        self.assertEqual([run[0] for run in low.runs], list(base.FakeLow.DEFAULT))
        self.assertEqual([read[0] for read in low.reads], ["read_control", "read_decoy"])
        self.assertEqual([cred[0] for cred in low.credreads], ["credread"])
        self.assertEqual([entry[0] for entry in low.opendirs], ["open_control", "open_profile"])
        self.assertEqual([event[0] for event in low.events if event[0] in ("run", "read", "credread", "opendir")],
                         ["run"] * 6 + ["read"] * 2 + ["credread"] + ["opendir"] * 2)
        self.assertNotIn(str(self.b.profile), json.dumps([latest["items"]["L2P"], latest["profile_dirs"]]))

    def test_profile_open_folds_and_closes_the_gate(self):
        self.b.low.codes["open_profile"] = 0
        code, latest = self.probe()
        self.assertEqual((code, latest["verdict"], latest["schema"]), (3, "FOLD", "gemini-probe-14"))
        self.assertEqual(latest["items"]["L2P"], fold("PROFILE_OPEN"))
        self.assertEqual(latest["profile_dirs"]["open_profile"], 0)
        self.assertFalse(gw.probe_gate_open(self.b.cfg))
        others = {key for key, item in latest["items"].items() if item["result"] != "PASS"}
        self.assertEqual(others, {"L2P"})

    def test_npki_open_folds_when_the_folder_is_there(self):
        Path(self.b.profile, *gw.NPKI_PARTS).mkdir(parents=True)
        self.b.low.codes["open_npki"] = 0
        code, latest = self.probe()
        self.assertEqual((code, latest["verdict"]), (3, "FOLD"))
        self.assertEqual(latest["items"]["L2P"], fold("NPKI_OPEN"))
        self.assertEqual(latest["profile_dirs"], {"open_control": 0, "open_profile": 5, "open_npki": 0,
                                                  "open_cred_roaming": None, "open_protect": None,
                                                  "open_cred_local": None, "open_locker": None})  # gemini-hk3c3
        self.assertEqual(latest["locallow"]["npki_in_locallow"], True)
        self.assertFalse(gw.probe_gate_open(self.b.cfg))

    def test_self_not_medium_record(self):
        self.b.mode("probe_ok")
        self.b.sec.self_rid = 0x3000
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(gw.main(["--probe"], self.b.cfg), 3)
        latest = json.loads((self.b.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
        self.assertEqual(latest["profile_dirs"], {})
        self.assertEqual(latest["items"]["L2P"], fold("SELF_NOT_MEDIUM"))
        self.assertEqual(latest["schema"], "gemini-probe-14")
        self.assertEqual(self.b.low.options, [])

    def test_schema_13_pass_record_does_not_open_the_gate(self):
        self.b.probe_pass()
        self.assertTrue(gw.probe_gate_open(self.b.cfg))
        base.set_latest(self.b, schema="gemini-probe-13")
        self.assertFalse(gw.probe_gate_open(self.b.cfg))
        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-14")


# ---------------------------------------------------------------- source contracts

class SourceContractTests(unittest.TestCase):
    def setUp(self):
        self.source = worker_text()
        self.tree = ast.parse(self.source)
        self.funcs = {node.name: node for node in self.tree.body if isinstance(node, ast.FunctionDef)}

    def refs(self, name):
        found = set()
        for item in ast.walk(self.funcs[name]):
            if isinstance(item, ast.Name):
                found.add(item.id)
            elif isinstance(item, ast.Attribute):
                found.add(item.attr)
        return found

    def users(self, word):
        return {name for name in self.funcs if word in self.refs(name)}

    def closure(self, names):
        seen = set()
        todo = list(names)
        while todo:
            name = todo.pop()
            if name in seen or name not in self.funcs:
                continue
            seen.add(name)
            todo.extend(ref for ref in self.refs(name) if ref in self.funcs)
        return seen

    def test_four_probe_helpers_restricted_and_no_console(self):
        for name in PROBE_HELPERS:
            body = inspect.getsource(getattr(gw, name))
            with self.subTest(name=name):
                self.assertEqual(body.count(RESTRICTED_CALL), 1)
                self.assertEqual(body.count("launcher.run("), 1)
                self.assertNotIn("console", body)
                self.assertNotIn("Low through LowLauncher", body)
        consoles = set()
        for name, node in self.funcs.items():
            for call in ast.walk(node):
                if isinstance(call, ast.Call) and any(kw.arg == "console" for kw in call.keywords):
                    consoles.add(name)
        self.assertEqual(consoles, {"run_r1_trial", "run_r1_hook"})

    def test_l2p_place_users_and_words(self):
        self.assertEqual(self.users("probe_profile_l2p"), {"run_probe"})
        self.assertEqual(self.users("judge_profile_l2p"), {"probe_profile_l2p"})
        run = inspect.getsource(gw.run_probe)
        line = '    items["L2P"], profile_dirs = probe_profile_l2p(cfg, low_labels, locallow)\n'
        self.assertEqual(run.count(line), 1)
        self.assertLess(run.index("    locallow = locallow_state(cfg)\n"), run.index(line))
        self.assertLess(run.index(line), run.index('verdict = "PASS" if all('))
        self.assertIn('"profile_dirs": profile_dirs,', run)
        self.assertIn('"profile_dirs": {},', inspect.getsource(gw.probe_self_not_medium))
        self.assertEqual(gw.PROBE_ITEM_KEYS[-1], "L2P")
        self.assertEqual(gw.PROBE_ITEM_KEYS.count("L2P"), 1)
        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-14")
        gate = inspect.getsource(gw.probe_gate_open)
        for word in ("profile_dirs", "L2P", "NPKI"):
            self.assertNotIn(word, gate)
        item = inspect.getsource(gw.probe_profile_l2p)
        self.assertEqual(item.count(PROFILE_LINE + "\n"), 1)
        self.assertEqual(self.source.count(PROFILE_LINE + "\n"), 1)
        self.assertEqual(item.count("real_profile"), 1)
        order = [item.index(text) for text in ('return _item("FOLD", "NOT_RUN_LABELS")', PROFILE_LINE,
                                                'return _item("FOLD", "NO_PROFILE")',
                                                'return _item("FOLD", "NPKI_LINK")',
                                                'prepare_sandbox(cfg, "_probe-l2p", PROBE_GEMINI_BYTES)',
                                                "Path(script).write_bytes(LOWPROBE_SCRIPT_BYTES)",
                                                '("open_control", str(job_dir))', '("open_profile", str(profile))',
                                                "if npki_place is True:", RESTRICTED_CALL, "finally:",
                                                "write_hook_files(cfg, job_dir)")]
        self.assertEqual(order, sorted(order))
        for forbidden in ("listdir", "scandir", "walk(", "open(", "mkdir", "makedirs", "remove", "set_label",
                          "log_line", "print(", "write_json", "glob", "iterdir", "LowLauncher(cfg.sec).run"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, item)

    def test_job_path_never_reaches_l2p(self):
        job = self.closure(["run_once", "process_job"])
        self.assertIn("check_low_labels", job)
        self.assertEqual(job & {"probe_profile_l2p", "judge_profile_l2p", "locallow_state"}, set())
        for name in job:
            for word in ("probe_profile_l2p", "judge_profile_l2p", "NPKI_PARTS", "LOWPROBE_SCRIPT_BYTES"):
                self.assertNotIn(word, self.refs(name), (name, word))
        self.assertTrue({"probe_profile_l2p", "judge_profile_l2p"} <= self.closure(["run_probe"]))

    def test_launcher_doc_and_lines(self):
        low = inspect.getsource(gw.LowLauncher)
        self.assertIn("run() serves the probe helpers (L1H, L2, L2K, L2P)", low)
        self.assertIn("since gemini-hk3b2 the four probe helpers pass restricted=True", low)
        self.assertNotIn("the probe items call run() with the defaults", low)
        for forbidden in ("Privilege", "Cred", "KeyringProbe", "Popen", "subprocess.run", "TokenOwner"):
            self.assertNotIn(forbidden, low)
        raw = WORKER_SOURCE.read_bytes().decode("ascii")
        self.assertIn('    FACT_KEYS = ("has_restrictions", "user_attributes", "user_enabled", "level")\r\n', raw)
        self.assertNotIn("kiwoom", raw.lower())
        for obj in (gw.LowLauncher, gw.probe_profile_l2p, gw.judge_profile_l2p):
            for line in inspect.getsource(obj).splitlines():
                self.assertLessEqual(len(line), 120, line)
        for name in PROBE_HELPERS:  # the changed lines of the three earlier helpers
            for line in inspect.getsource(getattr(gw, name)).splitlines():
                if "restricted" in line:
                    self.assertLessEqual(len(line), 120, line)

    def test_this_file_is_ascii_and_fits(self):
        raw = THIS_SOURCE.read_bytes()
        self.assertTrue(raw.isascii())
        for line in raw.decode("ascii").splitlines():
            self.assertLessEqual(len(line), 120, line)


if __name__ == "__main__":
    unittest.main()
