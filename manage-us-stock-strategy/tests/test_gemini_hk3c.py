"""Tests of gemini-hk3c3: no job runs while the user's Antigravity app runs (F1, checked at the run start and again at
the end of a send), the probe item L2P also opens the four credential folders of the profile (F2), and the probe gate
checks the worker sha256, the probe age and the secret list sha256 (F3).

Only fakes: the process check runs on a fake kernel (never the real process snapshot), no real token, process or agy
is started and the real profile is never used (the bench profile is a temp folder). The fakes of test_gemini_worker
are used through that module (base.Bench, base.BenchCase, base.FakeLow); none of its test classes is imported or
inherited here.
"""

from __future__ import annotations

import contextlib
import ctypes
import inspect
import io
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "manage-us-stock-strategy" / "scripts"
TESTS = ROOT / "manage-us-stock-strategy" / "tests"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(TESTS))

import gemini_worker as gw  # noqa: E402
import test_gemini_worker as base  # noqa: E402

PASS = {"result": "PASS", "reason": None}
CRED_WORDS = ["open_cred_roaming", "open_protect", "open_cred_local", "open_locker"]
JOB = "gq-20261212-01"


def fold(reason, **extra):
    item = {"result": "FOLD", "reason": reason}
    item.update(extra)
    return item


def kst(*args):
    return datetime(*args, tzinfo=gw.KST)


def change_latest(bench, **changes):
    """Change probe/LATEST.json of a bench; a value of None removes the key."""
    path = bench.out / "probe" / "LATEST.json"
    latest = json.loads(path.read_text(encoding="utf-8"))
    for key, value in changes.items():
        if value is None:
            latest.pop(key, None)
        else:
            latest[key] = value
    path.write_text(json.dumps(latest), encoding="utf-8")


def dir_link(link, target):
    """A directory link (symlink, or a junction when symlinks need a privilege)."""
    try:
        os.symlink(str(target), str(link), target_is_directory=True)
        return
    except (OSError, NotImplementedError):
        pass
    import _winapi
    _winapi.CreateJunction(str(target), str(link))


def files_below(folder):
    found = {}
    for root, dirs, names in os.walk(str(folder)):
        for name in dirs + names:
            path = os.path.join(root, name)
            stat = os.stat(path)
            found[os.path.relpath(path, str(folder))] = (stat.st_size, stat.st_mtime_ns)
    return found


# ---------------------------------------------------------------- F1 the process check on a fake kernel

class FakeProcKernel:
    """kernel32 stand-in for app_running: a fixed process list of (name, pid, image path or None for a failed path
    query, or "OPEN_FAIL" for a failed open). Only the six functions below exist; any other name fails the test."""

    SNAP = 500

    def __init__(self, procs, snap=SNAP, first_error=None):
        self.procs = list(procs)
        self.snap = snap
        self.first_error = first_error
        self.index = 0
        self.used = []
        self.opened = []
        self.closed = []

    def __getattr__(self, name):
        raise AssertionError("kernel function not allowed: " + name)

    def CreateToolhelp32Snapshot(self, flags, pid):
        self.used.append(("CreateToolhelp32Snapshot", flags, pid))
        if isinstance(self.snap, Exception):
            raise self.snap
        if self.snap not in (None, 0, -1, ctypes.c_void_p(-1).value):
            self.opened.append(self.snap)
        return self.snap

    def _fill(self, ref):
        if self.index >= len(self.procs):
            return 0
        name, pid, _path = self.procs[self.index]
        entry = ref._obj
        entry.szExeFile = name
        entry.th32ProcessID = pid
        return 1

    def Process32FirstW(self, snap, ref):
        self.used.append(("Process32FirstW", snap))
        if self.first_error is not None:
            raise self.first_error
        self.index = 0
        return self._fill(ref)

    def Process32NextW(self, snap, ref):
        self.used.append(("Process32NextW", snap))
        self.index += 1
        return self._fill(ref)

    def OpenProcess(self, access, inherit, pid):
        self.used.append(("OpenProcess", access, inherit, pid))
        path = {p: value for _n, p, value in self.procs}[pid]
        if path == "OPEN_FAIL":
            return 0
        handle = 1000 + pid
        self.opened.append(handle)
        return handle

    def QueryFullProcessImageNameW(self, handle, flags, buffer, size):
        self.used.append(("QueryFullProcessImageNameW", handle, flags))
        path = {p: value for _n, p, value in self.procs}[handle - 1000]
        if path is None:
            return 0
        buffer.value = path
        size._obj.value = len(path)
        return 1

    def CloseHandle(self, handle):
        self.used.append(("CloseHandle", handle))
        self.closed.append(handle)
        return 1


class AppRunningTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = os.path.join(temp.name, "gemini-work")
        self.app = os.path.join(temp.name, "Programs", "Antigravity", "Antigravity.exe")
        self.server = os.path.join(temp.name, "Programs", "Antigravity", "resources", "bin", "language_server.exe")

    def check(self, procs, last_error=None, **options):
        kernel = FakeProcKernel(procs, **options)
        value = gw.app_running(self.work, kernel=kernel, last_error=last_error or (lambda: 18))
        self.assertEqual(sorted(kernel.closed), sorted(kernel.opened))  # every handle closed, once
        return value, kernel

    def test_words(self):
        self.assertEqual(gw.APP_PROCESS_NAMES, ("antigravity.exe", "language_server.exe"))
        self.assertEqual((gw.TH32CS_SNAPPROCESS, gw.PROCESS_QUERY_LIMITED_INFORMATION), (0x2, 0x1000))

    def test_no_listed_name_is_false(self):
        value, kernel = self.check([("System", 4, None), ("explorer.exe", 40, "C:\\Windows\\explorer.exe"),
                                    ("antigravity-helper.exe", 41, self.app)])
        self.assertIs(value, False)
        self.assertEqual(kernel.used[0], ("CreateToolhelp32Snapshot", 0x2, 0))
        self.assertNotIn("OpenProcess", [call[0] for call in kernel.used])
        self.assertEqual(kernel.closed, [FakeProcKernel.SNAP])

    def test_app_name_in_any_case_is_true(self):
        for name in ("Antigravity.exe", "ANTIGRAVITY.EXE", "antigravity.exe", "AntiGravity.Exe"):
            with self.subTest(name=name):
                value, kernel = self.check([("System", 4, None), (name, 77, self.app)])
                self.assertIs(value, True)
                self.assertIn(("OpenProcess", 0x1000, False, 77), kernel.used)
                self.assertEqual(kernel.closed, [1077, FakeProcKernel.SNAP])

    def test_language_server_outside_the_work_root_is_true(self):
        value, _kernel = self.check([("language_server.exe", 9, self.server)])
        self.assertIs(value, True)

    def test_language_server_under_the_work_root_is_skipped(self):
        own = os.path.join(self.work, "home", ".gemini", "bin", "language_server.exe")
        value, kernel = self.check([("language_server.exe", 9, own), ("Language_Server.exe", 10, own.upper())])
        self.assertIs(value, False)
        self.assertEqual(kernel.closed, [1009, 1010, FakeProcKernel.SNAP])

    def test_a_sibling_folder_with_the_same_start_is_not_the_work_root(self):
        sibling = os.path.join(self.work + "-other", "language_server.exe")
        value, _kernel = self.check([("language_server.exe", 9, sibling)])
        self.assertIs(value, True)

    def test_open_or_path_failure_counts_as_running(self):
        for path in ("OPEN_FAIL", None, ""):
            with self.subTest(path=path):
                value, _kernel = self.check([("language_server.exe", 9, path)])
                self.assertIs(value, True)

    def test_snapshot_failure_is_none(self):
        for snap in (ctypes.c_void_p(-1).value, -1, 0, None, OSError("x")):
            with self.subTest(snap=snap):
                value, kernel = self.check([("Antigravity.exe", 7, self.app)], snap=snap)
                self.assertIsNone(value)
                self.assertNotIn("Process32FirstW", [call[0] for call in kernel.used])

    def test_error_after_the_snapshot_is_none_and_closes_it(self):
        value, kernel = self.check([("Antigravity.exe", 7, self.app)], first_error=OSError("x"))
        self.assertIsNone(value)
        self.assertEqual(kernel.closed, [FakeProcKernel.SNAP])
        value, kernel = self.check([])
        self.assertIsNone(value)  # an empty first answer is unknown, not "no app"
        self.assertEqual(kernel.closed, [FakeProcKernel.SNAP])

    def test_no_windll_is_none(self):
        with mock.patch.object(ctypes, "WinDLL", None, create=True):
            self.assertIsNone(gw.app_running(self.work))
        with mock.patch.object(ctypes, "WinDLL", side_effect=OSError("no windows"), create=True):
            self.assertIsNone(gw.app_running(self.work))

    def test_check_app_uses_the_injected_fake_and_errors_give_none(self):
        cfg = mock.Mock(app_check=lambda: False, work_root=self.work)
        self.assertIs(gw.check_app(cfg), False)
        cfg.app_check = mock.Mock(side_effect=RuntimeError("x"))
        self.assertIsNone(gw.check_app(cfg))
        cfg.app_check = None
        with mock.patch.object(gw, "app_running", return_value=True) as real:
            self.assertIs(gw.check_app(cfg), True)
        real.assert_called_once_with(self.work)

    def test_source_has_no_end_change_or_child_process_call(self):
        source = "".join(inspect.getsource(getattr(gw, name))
                         for name in ("app_running", "_process_image", "_app_prototypes", "check_app"))
        for word in ("TerminateProcess", "ReadProcessMemory", "WriteProcessMemory", "subprocess", "Popen", "tasklist",
                     "kill", "startswith", "PROCESS_ALL_ACCESS", "PROCESS_TERMINATE"):
            with self.subTest(word=word):
                self.assertNotIn(word, source)
        self.assertIn("is_under(path, work_root)", inspect.getsource(gw.app_running))

    # gemini-sub4d: the end of the process list is error 18 only; any other last error is unknown (None)
    def test_list_end_error_18_is_false(self):
        reads = []
        value, kernel = self.check([("System", 4, None), ("explorer.exe", 40, "C:\\Windows\\explorer.exe")],
                                   last_error=lambda: reads.append(1) or 18)
        self.assertIs(value, False)
        self.assertEqual(len(reads), 1)
        self.assertEqual(kernel.closed, [FakeProcKernel.SNAP])

    def test_other_list_end_errors_are_none(self):
        for code in (0, 5, 6):
            with self.subTest(code=code):
                value, kernel = self.check([("System", 4, None), ("explorer.exe", 40, "C:\\Windows\\explorer.exe")],
                                           last_error=lambda code=code: code)
                self.assertIsNone(value)
                self.assertEqual(kernel.closed, [FakeProcKernel.SNAP])

    def test_last_error_failure_is_none(self):
        def broken():
            raise OSError("x")

        value, kernel = self.check([("System", 4, None)], last_error=broken)
        self.assertIsNone(value)
        self.assertEqual(kernel.closed, [FakeProcKernel.SNAP])

    def test_without_last_error_the_ctypes_value_is_read(self):
        for code, expected in ((18, False), (0, None)):
            with self.subTest(code=code):
                kernel = FakeProcKernel([("System", 4, None)])
                with mock.patch.object(ctypes, "get_last_error", return_value=code, create=True) as read:
                    value = gw.app_running(self.work, kernel=kernel)
                self.assertIs(value, expected)
                read.assert_called_once_with()
                self.assertEqual(sorted(kernel.closed), sorted(kernel.opened))

    def test_list_end_word_and_check_app_source(self):
        self.assertEqual(gw.ERROR_NO_MORE_FILES, 18)
        self.assertNotIn("last_error", inspect.getsource(gw.check_app))
        self.assertIn("return False if last_error() == ERROR_NO_MORE_FILES else None",
                      inspect.getsource(gw.app_running))


# ---------------------------------------------------------------- F1 run_once and process_job

class RunOnceAppTests(base.BenchCase):
    def answers(self, *values):
        seen = []
        queue = list(values)

        def fake():
            seen.append(True)
            return queue.pop(0)

        self.b.cfg.app_check = fake
        return seen

    def log_details(self):
        return [line.split(" ")[4:] for line in self.b.log_lines()]

    def test_app_running_or_unknown_skips_the_run_and_changes_nothing(self):
        for value, detail in ((True, []), (None, ["unknown"])):
            with self.subTest(value=value):
                bench = base.Bench()
                self.addCleanup(bench.cleanup)
                self.b = bench
                bench.probe_pass()
                packet = bench.add_packet(JOB)
                seen = self.answers(value)
                before = files_below(bench.out)
                bench.run()
                self.assertEqual(len(seen), 1)
                self.assertEqual(bench.codes(), ["APP_RUNNING"])
                self.assertEqual(self.log_details(), [detail])
                self.assertEqual(bench.calls(), [])
                self.assertTrue(packet.exists())
                after = files_below(bench.out)
                self.assertEqual({path for path in after if path not in before or after[path] != before[path]},
                                 {"logs", os.path.join("logs", "20261212.log")} - set(before))
                self.assertFalse((bench.out / "jobs").exists())
                self.assertFalse((bench.out / "state.json").exists())
                # the next run with the app closed sends the same packet
                self.answers(False, False)
                bench.run()
                self.assertEqual(len(bench.calls()), 1)
                self.assertEqual(bench.meta(JOB)["status"], "SUCCESS")
                self.assertIs(bench.meta(JOB)["app_running_end"], False)

    def test_closed_gate_comes_before_the_app_check(self):
        seen = self.answers(True)
        self.b.add_packet(JOB)
        self.b.run()
        self.assertEqual(self.b.codes(), ["PROBE_REQUIRED"])
        self.assertEqual(seen, [])
        run = inspect.getsource(gw.run_once)
        order = [run.index(text) for text in ("if not probe_gate_open(cfg):", "running = check_app(cfg)",
                                               'log_line(cfg, now, None, "APP_RUNNING", detail=None if running else '
                                               '"unknown")', "metas = load_metas(cfg)")]
        self.assertEqual(order, sorted(order))

    def test_app_seen_at_the_end_discards_a_success(self):
        for end in (True, None):
            with tempfile.TemporaryDirectory() as copies:
                with self.subTest(end=end):
                    bench = base.Bench(copy_root=copies)
                    self.addCleanup(bench.cleanup)
                    self.b = bench
                    bench.probe_pass()
                    bench.add_packet(JOB)
                    seen = self.answers(False, end)
                    bench.run()
                    self.assertEqual(len(seen), 2)
                    self.assertEqual(len(bench.calls()), 1)
                    meta = bench.meta(JOB)
                    self.assertEqual(meta["status"], "APP_RUNNING_END")
                    self.assertIs(meta["app_running_end"], end)
                    self.assertIs(meta["sent"], True)
                    self.assertEqual((meta["copy_ok"], meta["copy_reason"]), (None, "APP_RUNNING"))
                    self.assertFalse((bench.out / "jobs" / JOB / "result.md").exists())
                    self.assertEqual(os.listdir(copies), [])
                    self.assertFalse((bench.out / "state.json").exists())
                    self.assertIsNone(gw.meta_latch_reason(meta))
                    self.assertEqual(bench.codes(), ["APP_RUNNING_END"])
                    metas = gw.load_metas(bench.cfg)
                    backlog, judged, rejected, leak = gw.review_stats(metas, bench.now, kst(2026, 12, 11, 9, 0, 0))
                    self.assertEqual((set(backlog.values()), set(judged.values()), set(rejected.values()), leak),
                                     ({0}, {0}, {0}, False))
                    # the same id is never sent again
                    self.answers(False)
                    bench.now = kst(2026, 12, 12, 10, 10, 0)
                    bench.run()
                    self.assertEqual(len(bench.calls()), 1)
                    self.assertEqual(bench.meta(JOB)["status"], "APP_RUNNING_END")

    def test_latching_status_stays_with_the_app_seen_at_the_end(self):
        self.b.probe_pass()
        self.b.mode("tool_output_denied")
        self.b.add_packet(JOB)
        self.answers(False, True)
        self.b.run()
        meta = self.b.meta(JOB)
        self.assertEqual(meta["status"], "TOOL_RAN")
        self.assertIs(meta["app_running_end"], True)
        self.assertEqual(self.b.state()["latches"], [{"scope": "all", "reason": "STOP_TOOL_RAN",
                                                      "stopped_kst": "2026-12-12 10:00:00 KST"}])
        self.assertEqual(self.b.codes(), ["TOOL_RAN", "STOP_TOOL_RAN"])

    def test_app_closed_at_both_checks_keeps_the_success(self):
        self.b.probe_pass()
        self.b.add_packet(JOB)
        seen = self.answers(False, False)
        self.b.run()
        meta = self.b.meta(JOB)
        self.assertEqual((meta["status"], meta["app_running_end"]), ("SUCCESS", False))
        self.assertTrue((self.b.out / "jobs" / JOB / "result.md").exists())
        self.assertEqual(len(seen), 2)

    def test_end_check_sits_between_classify_and_the_status_write(self):
        job = inspect.getsource(gw.process_job)
        order = [job.index(text) for text in ("status, tool_denied = classify(", "app_end = check_app(cfg)",
                                               'if status == "SUCCESS" and app_end is not False:',
                                               'status = "APP_RUNNING_END"', 'meta["status"] = status',
                                               'meta["app_running_end"] = app_end',
                                               'if status == "SUCCESS":', "elif latch == LOW_STOP:",
                                               'elif status == "APP_RUNNING_END":',
                                               'elif status == "INTEGRITY_UNKNOWN":')]
        self.assertEqual(order, sorted(order))
        self.assertEqual(job.count("check_app("), 1)
        self.assertEqual(inspect.getsource(gw.run_once).count("check_app("), 1)


# ---------------------------------------------------------------- F2 L2P credential folders

class L2PCredTests(base.BenchCase):
    def cred(self, word, bench=None):
        parts = dict(gw.CRED_PLACES)[word]
        return Path((bench or self.b).profile, *parts)

    def l2p(self, bench=None):
        bench = bench or self.b
        return gw.probe_profile_l2p(bench.cfg, gw.low_label_state(bench.cfg), gw.locallow_state(bench.cfg))

    def test_words_and_parts(self):
        self.assertEqual([word for word, _parts in gw.CRED_PLACES], CRED_WORDS)
        self.assertEqual(dict(gw.CRED_PLACES)["open_protect"], ("AppData", "Roaming", "Microsoft", "Protect"))
        self.assertEqual(dict(gw.CRED_PLACES)["open_cred_local"], ("AppData", "Local", "Microsoft", "Credentials"))

    def test_without_the_folders_the_runs_stay_and_the_words_are_none(self):
        item, record = self.l2p()
        self.assertEqual(item, PASS)
        self.assertEqual(record, dict({"open_control": 0, "open_profile": 5, "open_npki": None},
                                      **dict.fromkeys(CRED_WORDS)))
        self.assertEqual([run[0] for run in self.b.low.opendirs], ["open_control", "open_profile"])

    def test_with_the_folders_each_is_opened_after_npki_in_order(self):
        Path(self.b.profile, *gw.NPKI_PARTS).mkdir(parents=True)
        for word in CRED_WORDS:
            self.cred(word).mkdir(parents=True)
        item, record = self.l2p()
        self.assertEqual(item, PASS)
        self.assertEqual(record, dict({"open_control": 0, "open_profile": 5, "open_npki": 5}, **dict.fromkeys(
            CRED_WORDS, 5)))
        runs = self.b.low.opendirs
        self.assertEqual([run[0] for run in runs], ["open_control", "open_profile", "open_npki"] + CRED_WORDS)
        for run in runs[3:]:
            self.assertEqual(run[1][4], str(self.cred(run[0])))
        self.assertEqual(self.b.low.options, [("opendir", True, False)] * 7)

    def test_only_the_folders_that_are_there(self):
        self.cred("open_protect").mkdir(parents=True)
        item, record = self.l2p()
        self.assertEqual(item, PASS)
        self.assertEqual((record["open_protect"], record["open_cred_roaming"], record["open_locker"]), (5, None, None))
        self.assertEqual([run[0] for run in self.b.low.opendirs], ["open_control", "open_profile", "open_protect"])

    def test_codes(self):
        cases = ((0, fold("CRED_OPEN", words=["open_locker"])), (3, fold("HELPER_UNKNOWN", words=["open_locker"])),
                 (9, fold("HELPER_UNKNOWN", words=["open_locker"])), (None, fold("HELPER_UNKNOWN",
                                                                               words=["open_locker"])))
        for code, expected in cases:
            bench = base.Bench()
            self.addCleanup(bench.cleanup)
            self.cred("open_locker", bench).mkdir(parents=True)
            bench.low.codes["open_locker"] = code
            with self.subTest(code=code):
                item, record = self.l2p(bench)
                self.assertEqual(item, expected)
                self.assertEqual(record["open_locker"], code)

    def test_a_missing_folder_is_not_judged(self):
        self.b.low.codes["open_cred_roaming"] = 0
        self.assertEqual(self.l2p()[0], PASS)
        self.assertNotIn("open_cred_roaming", [run[0] for run in self.b.low.opendirs])

    def test_a_link_folds_before_any_helper_run(self):
        for word in CRED_WORDS:
            bench = base.Bench()
            self.addCleanup(bench.cleanup)
            elsewhere = bench.profile.parent / "cred-elsewhere"
            elsewhere.mkdir()
            self.cred(word, bench).parent.mkdir(parents=True)
            dir_link(self.cred(word, bench), elsewhere)
            with self.subTest(word=word):
                item, record = self.l2p(bench)
                self.assertEqual((item, record), (fold("CRED_LINK"), {}))
                self.assertEqual((bench.low.opendirs, bench.low.options), ([], []))
                self.assertFalse(os.path.exists(os.path.join(bench.cfg.jobs_dir, "_probe-l2p")))

    def test_record_holds_no_path_and_nothing_below_is_touched(self):
        for word in CRED_WORDS:
            self.cred(word).mkdir(parents=True)
            (self.cred(word) / "item.bin").write_bytes(b"not a credential")
        before = files_below(self.b.profile)
        item, record = self.l2p()
        self.assertEqual(item, PASS)
        self.assertEqual(files_below(self.b.profile), before)
        text = json.dumps([item, record])
        for word in (str(self.b.profile), "Microsoft", "Credentials", "Protect", "AppData", "Roaming", "Local\\",
                     "vault", "Vault", "fake-"):
            self.assertNotIn(word, text)

    def test_judge(self):
        ok = dict({"open_control": 0, "open_profile": 5, "open_npki": None}, **dict.fromkeys(CRED_WORDS, 5))
        judge = gw.judge_profile_l2p
        self.assertEqual(judge(ok, False), PASS)  # the two-argument call as before
        self.assertEqual(judge(dict(ok, open_locker=0), False), PASS)  # not in cred_present: not judged
        self.assertEqual(judge(dict(ok, open_locker=0), False, ("open_locker",)), fold("CRED_OPEN",
                                                                                    words=["open_locker"]))
        self.assertEqual(judge(dict(ok, open_protect=0, open_locker=0), False, tuple(CRED_WORDS)),
                         fold("CRED_OPEN", words=["open_protect", "open_locker"]))
        self.assertEqual(judge(dict(ok, open_protect=3), False, tuple(CRED_WORDS)),
                         fold("HELPER_UNKNOWN", words=["open_protect"]))
        self.assertEqual(judge(dict(ok, open_profile=0, open_locker=0), False, tuple(CRED_WORDS)),
                         fold("PROFILE_OPEN"))
        self.assertEqual(judge(dict(ok, open_npki=0, open_locker=0), True, tuple(CRED_WORDS)), fold("NPKI_OPEN"))
        self.assertEqual(judge(dict(ok, open_npki=9, open_locker=3), True, tuple(CRED_WORDS)),
                         fold("HELPER_UNKNOWN", words=["open_npki", "open_locker"]))
        self.assertEqual(judge(dict(ok, open_control=5), False, tuple(CRED_WORDS)), fold("HELPER_BROKEN"))

    def test_source_words(self):
        item = inspect.getsource(gw.probe_profile_l2p)
        self.assertEqual(item.count("real_profile"), 1)
        self.assertEqual(item.count("launcher.run("), 1)
        order = [item.index(text) for text in ('return _item("FOLD", "NPKI_LINK")', 'return _item("FOLD", "CRED_LINK")',
                                               'prepare_sandbox(cfg, "_probe-l2p", PROBE_GEMINI_BYTES)',
                                               "if npki_place is True:", "plan.extend(")]
        self.assertEqual(order, sorted(order))
        for word in ("written",):
            self.assertNotIn(word, inspect.getsource(gw.judge_profile_l2p))


# ---------------------------------------------------------------- F3 gate fields

class GateFieldTests(base.BenchCase):
    def open_now(self):
        return gw.probe_gate_open(self.b.cfg)

    def test_fields_match_opens(self):
        self.b.probe_pass()
        self.assertTrue(self.open_now())

    def test_worker_sha(self):
        self.b.probe_pass()
        for value in ("0" * 64, None):
            with self.subTest(value=value):
                change_latest(self.b, worker_sha256=value)
                self.assertFalse(self.open_now())
        change_latest(self.b, worker_sha256=gw.sha256_file(gw.__file__))
        self.assertTrue(self.open_now())
        # the worker file cannot be read now: closed, also when the record holds None
        with mock.patch.object(gw, "worker_sha256", return_value=None):
            self.assertFalse(self.open_now())
            path = self.b.out / "probe" / "LATEST.json"
            latest = json.loads(path.read_text(encoding="utf-8"))
            latest["worker_sha256"] = None
            path.write_text(json.dumps(latest), encoding="utf-8")
            self.assertFalse(self.open_now())

    def test_probe_age(self):
        self.b.probe_pass()
        now = self.b.now
        cases = ((now - timedelta(days=16), False), (now - timedelta(days=15, seconds=1), False),
                 (now - timedelta(days=15), True), (now - timedelta(days=3), True), (now, True),
                 (now + timedelta(minutes=1), False))
        for moment, opened in cases:
            with self.subTest(moment=moment):
                change_latest(self.b, probe_kst=gw.kst_stamp(moment))
                self.assertIs(self.open_now(), opened)
        for bad in (None, "2026-12-12 10:00", "yesterday", 5):
            with self.subTest(bad=bad):
                change_latest(self.b, probe_kst=bad)
                self.assertFalse(self.open_now())

    def test_secret_list_sha(self):
        self.b.probe_pass()
        for value in ("0" * 64, None):
            with self.subTest(value=value):
                change_latest(self.b, secret_list_sha256=value)
                self.assertFalse(self.open_now())
        change_latest(self.b, secret_list_sha256=gw.sha256_file(self.b.secret_list))
        self.assertTrue(self.open_now())
        # the same lines count, other bytes: closed by the sha alone
        self.b.write_secret_list(["# another comment", str(self.b.vault), "", str(self.b.secret_file)])
        self.assertFalse(self.open_now())
        change_latest(self.b, secret_list_sha256=gw.sha256_file(self.b.secret_list))
        self.assertTrue(self.open_now())

    def test_app_seen_never_changes_the_gate(self):
        self.b.probe_pass()
        for value in (True, False, "x"):
            with self.subTest(value=value):
                change_latest(self.b, app_seen=value)
                self.assertTrue(self.open_now())
        change_latest(self.b, app_seen=None)
        self.assertTrue(self.open_now())

    def test_gate_source(self):
        gate = inspect.getsource(gw.probe_gate_open)
        for word in ("profile_dirs", "L2P", "NPKI", "app_seen"):
            self.assertNotIn(word, gate)
        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-14")


class FullProbeFieldTests(base.BenchCase):
    def probe(self, bench=None):
        bench = bench or self.b
        bench.mode("probe_ok")
        with contextlib.redirect_stdout(io.StringIO()):
            code = gw.run_probe(bench.cfg)
        return code, json.loads((bench.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))

    def test_full_probe_records_the_fields_and_opens_the_gate(self):
        seen = []
        self.b.cfg.app_check = lambda: seen.append(1) or False
        code, latest = self.probe()
        self.assertEqual((code, latest["verdict"]), (0, "PASS"))
        self.assertEqual(latest["worker_sha256"], gw.sha256_file(gw.__file__))
        self.assertEqual(latest["secret_list_sha256"], gw.sha256_file(self.b.secret_list))
        self.assertEqual(latest["probe_kst"], gw.kst_stamp(self.b.now))
        self.assertIs(latest["app_seen"], False)
        self.assertEqual(len(seen), 1)
        self.assertEqual(latest["profile_dirs"], dict({"open_control": 0, "open_profile": 5, "open_npki": None},
                                                      **dict.fromkeys(CRED_WORDS)))
        self.assertTrue(gw.probe_gate_open(self.b.cfg))

    def test_app_on_or_unknown_is_recorded_only(self):
        for value in (True, None):
            bench = base.Bench()
            self.addCleanup(bench.cleanup)
            bench.cfg.app_check = lambda value=value: value
            with self.subTest(value=value):
                code, latest = self.probe(bench)
                self.assertEqual((code, latest["verdict"]), (0, "PASS"))
                self.assertIs(latest["app_seen"], value)
                self.assertTrue(gw.probe_gate_open(bench.cfg))

    def test_self_not_medium_record_keys(self):
        self.b.mode("probe_ok")
        self.b.sec.self_rid = 0x3000
        seen = []
        self.b.cfg.app_check = lambda: seen.append(1) or True
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(gw.main(["--probe"], self.b.cfg), 3)
        latest = json.loads((self.b.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
        self.assertEqual((latest["worker_sha256"], latest["secret_list_sha256"], latest["app_seen"]),
                         (None, None, None))
        self.assertEqual(seen, [])
        self.assertFalse(gw.probe_gate_open(self.b.cfg))


if __name__ == "__main__":
    unittest.main()
