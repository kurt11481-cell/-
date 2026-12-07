"""core-timeout: the core loop's 30-minute collection has a per-symbol limit well inside the scheduled task's
60-minute limit; a timeout ends the collection's process tree, removes the pages that call left half written and
is the named failure BAR_COLLECTION_TIMEOUT:<symbol>:<seconds> (run FAIL with a record, never isolated).

Uses test_auto_core's daily fixture (NOW, held AAA and BBB, watch NEWW, extra SOXX). No PowerShell, no taskkill,
no kiwoomcli: every process is a fake popen, killer or runner.
"""

from __future__ import annotations

import contextlib
import functools
import inspect
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "manage-us-stock-strategy/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import auto_core  # noqa: E402
import test_auto_core as base  # noqa: E402
from validation_common import load_json  # noqa: E402

REGISTER_SCRIPT = ROOT / "manage-us-stock-strategy/scripts/register_auto_core_task.ps1"
EXPOSURE_SYMBOLS = "exposure_review_symbols"
VALID_PAGE = {"return_code": 0, "return_msg": "ok", "result_list": [{"date": "20261013", "close": "1"}]}


def _symbol_of(command):
    return command[command.index("-Symbol") + 1]


class Done:
    def __init__(self, returncode=0):
        self.returncode = returncode


def timeout_runner(target, seconds_seen=None):
    """A collection runner that times out for `target` and succeeds for every other symbol."""
    def run(command, **kwargs):
        if seconds_seen is not None:
            seconds_seen.append(kwargs.get("timeout"))
        if _symbol_of(command) == target:
            raise subprocess.TimeoutExpired(command, kwargs["timeout"])
        return Done(0)
    return run


class FakeProc:
    def __init__(self, *waits, pid=4242, kill_error=None):
        self.pid = pid
        self.waits = list(waits)
        self.wait_calls = []
        self.kills = 0
        self.kill_error = kill_error

    def wait(self, timeout=None):
        self.wait_calls.append(timeout)
        item = self.waits.pop(0)
        if isinstance(item, BaseException):
            raise item
        return item

    def kill(self):
        self.kills += 1
        if self.kill_error is not None:
            raise self.kill_error


class FakePopen:
    def __init__(self, proc):
        self.proc = proc
        self.calls = []

    def __call__(self, command, **kwargs):
        self.calls.append((command, kwargs))
        return self.proc


class FakeKiller:
    def __init__(self, error=None):
        self.calls = []
        self.error = error

    def __call__(self, command, **kwargs):
        self.calls.append((command, kwargs))
        if self.error is not None:
            raise self.error
        return Done(0)


# ---------------------------------------------------------------------------------------------
# 1-2 the core default and the named failure
# ---------------------------------------------------------------------------------------------

class CoreLimitTests(unittest.TestCase):
    def task_limit_minutes(self):
        text = REGISTER_SCRIPT.read_text(encoding="utf-8-sig")
        line = next(line for line in text.splitlines() if 'Name = "InvestmentV2-AutoCore";' in line)
        return int(re.search(r"LimitMinutes = (\d+)", line).group(1))

    # 1
    def test_daily_default_collector_is_collect_bars_with_the_core_limit(self):
        default = inspect.signature(auto_core.daily).parameters["collector"].default
        self.assertIsInstance(default, functools.partial)
        self.assertIs(default.func, auto_core.collect_bars)
        self.assertEqual(default.args, ())
        self.assertEqual(default.keywords, {"timeout": auto_core.CORE_SYMBOL_TIMEOUT_S})
        self.assertEqual(auto_core.CORE_SYMBOL_TIMEOUT_S, 900)
        limit = self.task_limit_minutes()
        self.assertEqual(limit, 60)
        self.assertLessEqual(auto_core.CORE_SYMBOL_TIMEOUT_S * 3, limit * 60)

    def test_collect_bars_and_swing_limits_are_unchanged(self):
        self.assertEqual(inspect.signature(auto_core.collect_bars).parameters["timeout"].default, 3600)
        self.assertIs(inspect.signature(auto_core.collect_bars).parameters["runner"].default, auto_core.run_collection)
        swing = inspect.signature(auto_core.daily).parameters["swing_collector"].default
        self.assertEqual(swing.keywords, {"timeout": auto_core.SWING_SYMBOL_TIMEOUT_S})
        self.assertEqual(auto_core.SWING_SYMBOL_TIMEOUT_S, 600)

    def test_timeout_is_not_isolatable(self):
        self.assertEqual(auto_core.ISOLATABLE_REASONS,
                         ("EXCHANGE_UNRESOLVED:", "BAR_COLLECTION_FAILED:", "CLOSE_HISTORY_FAILED:"))
        self.assertFalse("BAR_COLLECTION_TIMEOUT:AAA:900".startswith(auto_core.ISOLATABLE_REASONS))

    # 2
    def test_collect_bars_timeout_is_a_named_step_failure(self):
        seen = []
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(auto_core.StepFailure) as caught:
                auto_core.collect_bars("AAA", "NASDAQ", newest=date(2026, 10, 14), oldest=date(2026, 10, 12),
                                       profile="TEST_PROFILE", pages_root=Path(folder),
                                       runner=timeout_runner("AAA", seen), timeout=900)
        self.assertEqual(str(caught.exception), "BAR_COLLECTION_TIMEOUT:AAA:900")
        self.assertIsInstance(caught.exception.__cause__, subprocess.TimeoutExpired)
        self.assertEqual(seen, [900])

    def test_collect_bars_passes_only_check_and_timeout(self):
        calls = []

        def runner(command, **kwargs):
            calls.append(kwargs)
            return Done(0)
        auto_core.collect_bars("AAA", "NASDAQ", newest=date(2026, 10, 14), oldest=date(2026, 10, 12),
                               profile="TEST_PROFILE", pages_root=Path("pages"), runner=runner, timeout=900)
        self.assertEqual(calls, [{"check": False, "timeout": 900}])

    def test_nonzero_exit_is_still_collection_failed(self):
        with self.assertRaises(auto_core.StepFailure) as caught:
            auto_core.collect_bars("AAA", "NASDAQ", newest=date(2026, 10, 14), oldest=date(2026, 10, 12),
                                   profile="TEST_PROFILE", pages_root=Path("pages"),
                                   runner=lambda command, **kwargs: Done(1), timeout=900)
        self.assertEqual(str(caught.exception), "BAR_COLLECTION_FAILED:AAA:1")


# ---------------------------------------------------------------------------------------------
# 3 run_collection
# ---------------------------------------------------------------------------------------------

class RunCollectionTests(unittest.TestCase):
    COMMAND = ["powershell.exe", "-File", "collect.ps1", "-Symbol", "AAA"]
    TASKKILL = ["taskkill", "/PID", "4242", "/T", "/F"]

    def assert_no_pipes(self, popen):
        self.assertEqual(popen.calls, [(self.COMMAND, {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL,
                                                       "stderr": subprocess.DEVNULL})])

    def test_normal_exit_returns_the_return_code(self):
        for code in (0, 3):
            with self.subTest(code=code):
                proc = FakeProc(code)
                popen, killer = FakePopen(proc), FakeKiller()
                completed = auto_core.run_collection(self.COMMAND, timeout=900, popen=popen, killer=killer,
                                                     check=False)
                self.assertEqual(completed.returncode, code)
                self.assertEqual(completed.args, self.COMMAND)
                self.assertEqual(proc.wait_calls, [900])
                self.assertEqual((killer.calls, proc.kills), ([], 0))
                self.assert_no_pipes(popen)

    def test_timeout_ends_that_pid_tree_and_raises_the_original(self):
        original = subprocess.TimeoutExpired(self.COMMAND, 900)
        proc = FakeProc(original, 1)
        popen, killer = FakePopen(proc), FakeKiller()
        with self.assertRaises(subprocess.TimeoutExpired) as caught:
            auto_core.run_collection(self.COMMAND, timeout=900, popen=popen, killer=killer)
        self.assertIs(caught.exception, original)
        self.assertEqual(killer.calls, [(self.TASKKILL, {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL,
                                                         "stderr": subprocess.DEVNULL, "check": False,
                                                         "timeout": 60})])
        self.assertNotIn("/IM", killer.calls[0][0])
        self.assertEqual(proc.wait_calls, [900, 60])
        self.assertEqual(proc.kills, 0)
        self.assert_no_pipes(popen)

    def test_taskkill_error_falls_back_to_kill(self):
        original = subprocess.TimeoutExpired(self.COMMAND, 900)
        proc = FakeProc(original)
        killer = FakeKiller(OSError("taskkill missing"))
        with self.assertRaises(subprocess.TimeoutExpired) as caught:
            auto_core.run_collection(self.COMMAND, timeout=900, popen=FakePopen(proc), killer=killer)
        self.assertIs(caught.exception, original)
        self.assertEqual(len(killer.calls), 1)
        self.assertEqual(proc.kills, 1)

    def test_taskkill_timeout_falls_back_to_kill(self):
        original = subprocess.TimeoutExpired(self.COMMAND, 900)
        proc = FakeProc(original)
        killer = FakeKiller(subprocess.TimeoutExpired(self.TASKKILL, 60))
        with self.assertRaises(subprocess.TimeoutExpired) as caught:
            auto_core.run_collection(self.COMMAND, timeout=900, popen=FakePopen(proc), killer=killer)
        self.assertIs(caught.exception, original)
        self.assertEqual(proc.kills, 1)

    def test_still_running_after_taskkill_is_killed_and_errors_are_swallowed(self):
        original = subprocess.TimeoutExpired(self.COMMAND, 900)
        proc = FakeProc(original, subprocess.TimeoutExpired(self.COMMAND, 60), kill_error=OSError("gone"))
        with self.assertRaises(subprocess.TimeoutExpired) as caught:
            auto_core.run_collection(self.COMMAND, timeout=900, popen=FakePopen(proc), killer=FakeKiller())
        self.assertIs(caught.exception, original)
        self.assertEqual(proc.wait_calls, [900, 60])
        self.assertEqual(proc.kills, 1)


# ---------------------------------------------------------------------------------------------
# 4 half-written pages
# ---------------------------------------------------------------------------------------------

class PartialPageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.pages = Path(self.temp.name) / "pages"
        (self.pages / "AAA").mkdir(parents=True)
        (self.pages / "BBB").mkdir(parents=True)

    def write(self, path, text, mtime):
        path.write_text(text, encoding="utf-8")
        os.utime(path, (mtime, mtime))
        return path

    def test_timeout_removes_only_this_calls_invalid_pages(self):
        old_broken = self.write(self.pages / "AAA" / "aaa_30m_20261001_p3.json", '{"return_code": 0, "res',
                                time.time() - 3600)
        created = {}

        def runner(command, **kwargs):
            later = time.time() + 1
            created["broken"] = self.write(self.pages / "AAA" / "aaa_30m_20261014_p3.json", '{"return_co', later)
            created["valid"] = self.write(self.pages / "AAA" / "aaa_30m_20261007_p3.json", json.dumps(VALID_PAGE),
                                          later)
            created["other"] = self.write(self.pages / "BBB" / "bbb_30m_20261014_p3.json", "", later)
            raise subprocess.TimeoutExpired(command, kwargs["timeout"])
        with self.assertRaises(auto_core.StepFailure) as caught:
            auto_core.collect_bars("AAA", "NASDAQ", newest=date(2026, 10, 14), oldest=date(2026, 10, 1),
                                   profile="TEST_PROFILE", pages_root=self.pages, runner=runner, timeout=900)
        self.assertEqual(str(caught.exception), "BAR_COLLECTION_TIMEOUT:AAA:900")
        self.assertFalse(created["broken"].exists())
        self.assertTrue(old_broken.exists())
        self.assertTrue(created["valid"].exists())
        self.assertTrue(created["other"].exists())

    def test_rejected_pages_match_the_collector_check(self):
        start = time.time()
        cases = {
            "not json": ("x{", False),
            "return code not zero": (json.dumps({**VALID_PAGE, "return_code": 1}), False),
            "no rows": (json.dumps({**VALID_PAGE, "result_list": []}), False),
            "rows not a list": (json.dumps({**VALID_PAGE, "result_list": {"a": 1}}), False),
            "not an object": (json.dumps([VALID_PAGE]), False),
            "empty": ("", False),
            "valid": (json.dumps(VALID_PAGE), True),
            "valid with bom": ("﻿" + json.dumps(VALID_PAGE), True),
        }
        for name, (text, kept) in cases.items():
            with self.subTest(case=name):
                path = self.write(self.pages / "AAA" / "page.json", text, start + 1)
                removed = auto_core.remove_partial_pages(self.pages, "AAA", start, sleeper=lambda seconds: None)
                self.assertEqual(path.exists(), kept)
                self.assertEqual(removed, [] if kept else ["page.json"])
                if path.exists():
                    path.unlink()

    def test_clock_slack_is_two_seconds(self):
        start = time.time()
        inside = self.write(self.pages / "AAA" / "inside.json", "", start - 1)
        outside = self.write(self.pages / "AAA" / "outside.json", "", start - 5)
        auto_core.remove_partial_pages(self.pages, "AAA", start, sleeper=lambda seconds: None)
        self.assertFalse(inside.exists())
        self.assertTrue(outside.exists())

    def test_locked_page_is_retried_every_second(self):
        start = time.time()
        page = self.write(self.pages / "AAA" / "aaa_30m_20261014_p3.json", "{", start + 1)
        sleeps, attempts = [], []

        def remover(path):
            attempts.append(path)
            if len(attempts) <= 2:
                raise PermissionError("in use")
            os.remove(path)
        removed = auto_core.remove_partial_pages(self.pages, "AAA", start, sleeper=sleeps.append, remover=remover)
        self.assertEqual(removed, [page.name])
        self.assertFalse(page.exists())
        self.assertEqual(len(attempts), 3)
        self.assertEqual(sleeps, [1, 1])

    def test_page_never_released_is_reported_and_kept(self):
        start = time.time()
        page = self.write(self.pages / "AAA" / "aaa_30m_20261014_p3.json", "{", start + 1)
        sleeps, attempts = [], []

        def remover(path):
            attempts.append(path)
            raise PermissionError("in use")
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            removed = auto_core.remove_partial_pages(self.pages, "AAA", start, sleeper=sleeps.append,
                                                     remover=remover)
        self.assertEqual(removed, [])
        self.assertTrue(page.exists())
        self.assertEqual(len(attempts), auto_core.PARTIAL_PAGE_DELETE_RETRIES + 1)
        self.assertEqual(sleeps, [1] * auto_core.PARTIAL_PAGE_DELETE_RETRIES)
        self.assertIn("AAA/" + page.name, stderr.getvalue())
        self.assertEqual(len(stderr.getvalue().splitlines()), 1)

    def test_missing_folder_removes_nothing(self):
        self.assertEqual(auto_core.remove_partial_pages(self.pages, "ZZZ", time.time()), [])

    def test_cleanup_error_keeps_the_timeout_reason(self):
        self.write(self.pages / "AAA" / "aaa_30m_20261014_p3.json", "{", time.time() + 1)
        with mock.patch.object(auto_core, "_page_valid", side_effect=RuntimeError("boom")):
            with self.assertRaises(auto_core.StepFailure) as caught:
                auto_core.collect_bars("AAA", "NASDAQ", newest=date(2026, 10, 14),
                                       oldest=date(2026, 10, 1), profile="TEST_PROFILE", pages_root=self.pages,
                                       runner=timeout_runner("AAA"), timeout=900)
        self.assertEqual(str(caught.exception), "BAR_COLLECTION_TIMEOUT:AAA:900")


# ---------------------------------------------------------------------------------------------
# 5-6 daily
# ---------------------------------------------------------------------------------------------

class CoreTimeoutDailyTests(base.DailyTests):
    """Only the tests below run (load_tests); the inherited DailyTests tests run in test_auto_core."""

    def default_with(self, runner):
        """daily's own default collector (collect_bars with the core limit) with a fake process runner."""
        default = inspect.signature(auto_core.daily).parameters["collector"].default
        return functools.partial(default, runner=runner)

    def assert_timeout_fail(self, result, reason):
        self.assertEqual(result["status"], "FAIL")
        self.assertIn(reason, result["reasons"])
        self.assertFalse(any(item.startswith("UNEXPECTED_ERROR") for item in result["reasons"]), result["reasons"])
        self.assertNotIn("bars", result["steps"])
        self.assertEqual(self.exposure_calls, 0)
        self.assertEqual(result["compare"]["last_mismatch"]["reason"], "RUN_FAILED")
        written = load_json(self.output_root / "2026-10-14" / "result.json")
        self.assertEqual(written, result)
        self.assertEqual(load_json(self.output_root / "LATEST.json"), result)

    # 5
    def test_held_symbol_timeout_fails_the_run_with_a_record(self):
        seen = []
        with mock.patch.object(auto_core, EXPOSURE_SYMBOLS, return_value={"SOXL"}):
            result = self.daily(base.sale_broker(), collector=self.default_with(timeout_runner("AAA", seen)))
        self.assert_timeout_fail(result, "BAR_COLLECTION_TIMEOUT:AAA:900")
        self.assertEqual(seen, [900])

    # 6
    def test_watch_only_timeout_is_not_isolated(self):
        with mock.patch.object(auto_core, EXPOSURE_SYMBOLS, return_value={"SOXL"}):
            result = self.daily(base.sale_broker(), collector=self.default_with(timeout_runner("NEWW")))
        self.assert_timeout_fail(result, "BAR_COLLECTION_TIMEOUT:NEWW:900")

    def test_watch_only_timeout_from_a_test_collector_is_not_isolated(self):
        def collect(symbol, exchange, **kwargs):
            if symbol == "NEWW":
                raise auto_core.StepFailure("BAR_COLLECTION_TIMEOUT:NEWW:900")
            self.collector(symbol, exchange, **kwargs)
        with mock.patch.object(auto_core, EXPOSURE_SYMBOLS, return_value={"SOXL"}):
            result = self.daily(base.sale_broker(), collector=collect)
        self.assert_timeout_fail(result, "BAR_COLLECTION_TIMEOUT:NEWW:900")


def load_tests(loader, standard_tests, pattern):
    suite = unittest.TestSuite()
    for case in (CoreLimitTests, RunCollectionTests, PartialPageTests):
        suite.addTests(loader.loadTestsFromTestCase(case))
    for name in ("test_held_symbol_timeout_fails_the_run_with_a_record",
                 "test_watch_only_timeout_is_not_isolated",
                 "test_watch_only_timeout_from_a_test_collector_is_not_isolated"):
        suite.addTest(CoreTimeoutDailyTests(name))
    return suite


if __name__ == "__main__":
    unittest.main()
