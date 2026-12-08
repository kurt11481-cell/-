"""Tests of gemini-hk3b1b: every agy start of the jobs, the probe calls and the login on the r1 restricted Low token;
the piped launcher with a handle list; NOT_RESTRICTED latches like NOT_LOW.

Only fakes: no real token, pipe, process or agy, and no Windows function is called (the ctypes layer is faked; the
real binding object is built once only to read its structure classes). The fakes of test_gemini_worker are used through
that module (base.Bench, base.BenchCase, base.FakeLevel, base.FakeR1Launcher, base.PopenAgyRunner); none of its test
classes is imported or inherited here.
"""

from __future__ import annotations

import ast
import ctypes
import inspect
import queue
import subprocess
import sys
import threading
import time
import types
import unittest
from ctypes import wintypes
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
RESTRICTED = {"has_restrictions": True, "user_attributes": 0x10, "user_enabled": False}
MIB = 1024 * 1024


def worker_text():
    return WORKER_SOURCE.read_bytes().decode("ascii")


# ---------------------------------------------------------------- fake pipes and fake ctypes layer of run_piped

class FakePipe:
    """A bounded fake pipe: put blocks while it is full (until the reading side is gone), get blocks while it is empty
    (until the writing side is closed, then b"")."""

    def __init__(self, size):
        self.items = queue.Queue(size)
        self.closed = threading.Event()  # the writing side is gone
        self.broken = threading.Event()  # the reading side is gone

    def put(self, data):
        while not self.broken.is_set():
            try:
                self.items.put(data, timeout=0.01)
                return True
            except queue.Full:
                continue
        return False

    def get(self):
        while True:
            try:
                return self.items.get(timeout=0.01)
            except queue.Empty:
                if self.closed.is_set() and self.items.empty():
                    return b""


class FakePipedApi:
    """Fake ctypes layer of LowLauncher.run_piped. Parent ends 31 (standard input, written), 32 and 33 (output and
    error, read); child ends 41, 42, 43; token handles 11 (own) and 13 (restricted); process 21, thread 22, pid 4321.
    After the resume a fake child thread writes out and err in turns (chunk bytes at a time, through pipes that hold
    size chunks), then reads all of standard input, then closes its output and ends. hang: the child does nothing until
    it is ended. linger: the child ends but keeps its output open (as a grandchild holding the pipe would). fail names
    the step that fails; every call is kept in calls."""

    def __init__(self, fail=None, out=b"OUT", err=b"ERR", code=0, hang=False, linger=False, chunk=65536, size=8):
        self.fail = fail
        self.out, self.err, self.code = out, err, code
        self.hang, self.linger, self.chunk = hang, linger, chunk
        self.calls = []
        self.lock = threading.Lock()
        self.facts = dict(RESTRICTED)
        self.pipes = {31: FakePipe(size), 32: FakePipe(size), 33: FakePipe(size)}
        self.received = bytearray()
        self.exited = threading.Event()

    def note(self, *call):
        with self.lock:
            self.calls.append(call)

    def names(self):
        with self.lock:
            return [call[0] for call in self.calls]

    def index(self, name):
        return self.names().index(name)

    def closes(self):
        with self.lock:
            return [call[1] for call in self.calls if call[0] == "close"]

    def own_token(self):
        self.note("own_token")
        return None if self.fail == "own_token" else 11

    def duplicate_primary(self, token):
        self.note("duplicate_primary", token)
        return 12

    def restrict_user(self, token):
        self.note("restrict_user", token)
        return None if self.fail == "restrict_user" else 13

    def set_low(self, token):
        self.note("set_low", token)
        return self.fail != "set_low"

    def make_pipes(self):
        self.note("make_pipes")
        return None if self.fail == "make_pipes" else [(31, 41), (32, 42), (33, 43)]

    def create_suspended_piped(self, token, application, command, block, cwd, handles):
        self.note("create_suspended_piped", token, application, command, block, cwd, tuple(handles))
        return None if self.fail == "create" else (21, 22, 4321)

    def child_token_facts(self, process):
        self.note("child_token_facts", process)
        if self.fail == "facts":
            raise OSError("facts")
        return dict(self.facts)

    def resume(self, thread):
        self.note("resume", thread)
        if self.fail == "resume":
            return False
        threading.Thread(target=self._child, daemon=True).start()
        return True

    def _child(self):
        if self.hang:
            return
        left = [[32, bytes(self.out)], [33, bytes(self.err)]]
        while any(entry[1] for entry in left):
            for entry in left:
                if entry[1]:
                    piece, entry[1] = entry[1][:self.chunk], entry[1][self.chunk:]
                    if not self.pipes[entry[0]].put(piece):
                        return
        while True:
            piece = self.pipes[31].get()
            if not piece:
                break
            self.received.extend(piece)
        if not self.linger:
            self.pipes[32].closed.set()
            self.pipes[33].closed.set()
        self.exited.set()

    def wait(self, process, limit_ms):
        self.note("wait", process)
        if self.fail == "wait":
            raise OSError("wait")
        return self.exited.wait(limit_ms / 1000.0)

    def exit_code(self, process):
        self.note("exit_code", process)
        return self.code

    def terminate(self, process):
        self.note("terminate", process)
        self.pipes[32].closed.set()
        self.pipes[33].closed.set()
        self.pipes[31].broken.set()
        self.exited.set()
        return True

    def read(self, handle):
        self.note("read", handle)
        return self.pipes[handle].get()

    def write(self, handle, data):
        self.note("write", handle, len(data))
        data = bytes(data)
        for start in range(0, len(data), self.chunk):
            if not self.pipes[handle].put(data[start:start + self.chunk]):
                return False
        return True

    def close(self, handle):
        self.note("close", handle)
        if handle == 31:
            self.pipes[31].closed.set()
        return True


class RunPipedTests(unittest.TestCase):
    """LowLauncher.run_piped on the fake layer: order, failures, the time limit and large output."""

    ARGV = [r"C:\gw\bin\agy.exe", "--output-format", "stream-json", "a b"]
    ENV = {"SYSTEMROOT": r"C:\Windows", "HOME": r"C:\gw\home"}
    CWD = r"C:\gw\jobs\gq-20261212-01"

    def launch(self, api, level=gw.RID_LOW, payload=b"IN", timeout=20, on_timeout=None):
        launcher = gw.LowLauncher(sec=base.FakeLevel(level, api), api=api)
        result = launcher.run_piped(self.ARGV, self.CWD, self.ENV, payload, timeout, on_timeout)
        return launcher, result

    def test_order_arguments_and_result(self):
        api = FakePipedApi(code=7)
        launcher, result = self.launch(api)
        facts = gw.LowLauncher.facts_record(RESTRICTED, gw.RID_LOW)
        self.assertEqual(result, gw.PipedRun(True, False, 7, b"OUT", b"ERR", gw.RID_LOW, facts))
        self.assertEqual(launcher.last_facts, facts)
        self.assertEqual(bytes(api.received), b"IN")
        names = api.names()
        self.assertEqual(names[:11], ["own_token", "restrict_user", "set_low", "make_pipes", "create_suspended_piped",
                                      "close", "close", "close", "integrity", "child_token_facts", "resume"])
        self.assertEqual(api.calls[1], ("restrict_user", 11))
        self.assertEqual(api.calls[2], ("set_low", 13))
        self.assertEqual(api.calls[4], ("create_suspended_piped", 13, self.ARGV[0], subprocess.list2cmdline(self.ARGV),
                                        gw.LowLauncher.env_block(self.ENV), self.CWD, (41, 42, 43)))
        self.assertEqual(api.calls[5:8], [("close", 41), ("close", 42), ("close", 43)])  # child ends right away
        self.assertEqual(api.calls[8], ("integrity", 21))
        self.assertNotIn("duplicate_primary", names)  # never the plain Low token
        self.assertNotIn("terminate", names)
        resume = api.index("resume")
        self.assertGreater(api.index("read"), resume)
        self.assertGreater(api.index("write"), resume)
        self.assertGreater(api.index("wait"), resume)
        self.assertGreater(api.index("exit_code"), api.index("wait"))
        for handle in (41, 42, 43, 31, 32, 33, 22, 21, 13, 11):
            self.assertEqual(api.closes().count(handle), 1, handle)

    def test_source_order_threads_before_wait(self):
        source = inspect.getsource(gw.LowLauncher.run_piped)
        order = [source.index(text) for text in ("api.own_token()", "api.restrict_user(own)", "api.set_low(low)",
                                                 "api.make_pipes()", "api.create_suspended_piped(",
                                                 "api.close(handle)", "self.sec.process_integrity(process)",
                                                 "api.child_token_facts(process)", "api.resume(thread)",
                                                 "self._start(self._drain, api, pipes[1][0]",
                                                 "self._start(self._drain, api, pipes[2][0]",
                                                 "self._start(self._feed, api, pipes[0], data)",
                                                 "api.wait(process,")]
        self.assertEqual(order, sorted(order))
        self.assertNotIn("restricted", inspect.signature(gw.LowLauncher.run_piped).parameters)
        self.assertNotIn("duplicate_primary", source)

    def test_each_step_before_the_start_that_fails_starts_nothing(self):
        cases = {"own_token": ["own_token"],
                 "restrict_user": ["own_token", "restrict_user", "close"],
                 "set_low": ["own_token", "restrict_user", "set_low", "close", "close"],
                 "make_pipes": ["own_token", "restrict_user", "set_low", "make_pipes", "close", "close"],
                 "create": ["own_token", "restrict_user", "set_low", "make_pipes", "create_suspended_piped", "close",
                            "close", "close", "close", "close", "close", "close", "close"]}
        for step, names in cases.items():
            with self.subTest(step=step):
                api = FakePipedApi(fail=step)
                _launcher, result = self.launch(api)
                self.assertEqual(result, gw.PipedRun(False, False, None, b"", b"", None, None))
                self.assertEqual(api.names(), names)
                if step == "create":
                    self.assertEqual(sorted(api.closes()), [11, 13, 31, 32, 33, 41, 42, 43])

    def test_child_not_measured_low_is_ended_without_resume_or_text(self):
        for level in (gw.RID_MEDIUM, None, 0x1001, "4096", True):
            with self.subTest(level=level):
                api = FakePipedApi()
                launcher, result = self.launch(api, level)
                self.assertEqual(result[:5], (True, False, None, b"", b""))
                self.assertEqual(result.level, level)
                self.assertEqual(result.facts, gw.LowLauncher.facts_record(None, level))
                names = api.names()
                self.assertIn(("terminate", 21), api.calls)
                self.assertLess(names.index("integrity"), names.index("terminate"))
                for name in ("child_token_facts", "resume", "read", "write", "wait"):
                    self.assertNotIn(name, names)
                self.assertEqual(bytes(api.received), b"")
                self.assertEqual(sorted(api.closes()), [11, 13, 21, 22, 31, 32, 33, 41, 42, 43])

    def test_child_not_shown_restricted_is_ended_without_resume_or_text(self):
        cases = ({"has_restrictions": True, "user_attributes": 0, "user_enabled": True},
                 {"has_restrictions": False, "user_attributes": 0x10, "user_enabled": False},
                 {"has_restrictions": 1, "user_attributes": 0x10, "user_enabled": 0}, {}, "raise")
        for facts in cases:
            with self.subTest(facts=facts):
                api = FakePipedApi(fail="facts" if facts == "raise" else None)
                if facts != "raise":
                    api.facts = facts
                launcher, result = self.launch(api)
                self.assertEqual(result[:6], (True, False, None, b"", b"", gw.RID_LOW))
                self.assertFalse(gw.restricted_facts_ok(result.facts))
                self.assertEqual(launcher.last_facts, result.facts)
                names = api.names()
                self.assertLess(names.index("child_token_facts"), names.index("terminate"))
                for name in ("resume", "read", "write", "wait"):
                    self.assertNotIn(name, names)

    def test_resume_failure_ends_the_child(self):
        api = FakePipedApi(fail="resume")
        _launcher, result = self.launch(api)
        self.assertEqual(result[:5], (True, False, None, b"", b""))
        self.assertIn(("terminate", 21), api.calls)
        for name in ("read", "write", "wait"):
            self.assertNotIn(name, api.names())

    def test_time_limit_calls_on_timeout_before_the_end(self):
        api = FakePipedApi(hang=True)
        seen = []
        _launcher, result = self.launch(api, timeout=0.3,
                                        on_timeout=lambda pid: seen.append((pid, api.names().count("terminate"))))
        self.assertEqual(result[:5], (True, True, None, b"", b""))
        self.assertEqual(seen, [(4321, 0)])  # the caller's tree end runs before the process is ended
        self.assertIn(("terminate", 21), api.calls)
        self.assertNotIn("exit_code", api.names())

    def test_reads_still_open_after_the_process_end_count_in_the_limit(self):
        api = FakePipedApi(linger=True)
        seen = []
        _launcher, result = self.launch(api, timeout=0.5, on_timeout=seen.append)
        self.assertTrue(result.timed_out)
        self.assertEqual(seen, [4321])
        self.assertEqual((result.out, result.err), (b"OUT", b"ERR"))
        self.assertIn(("terminate", 21), api.calls)

    def test_on_timeout_error_still_ends_the_child(self):
        api = FakePipedApi(hang=True)

        def boom(pid):
            raise RuntimeError("tree")

        _launcher, result = self.launch(api, timeout=0.2, on_timeout=boom)
        self.assertTrue(result.timed_out)
        self.assertIn(("terminate", 21), api.calls)

    def test_large_output_and_input_do_not_block(self):
        # 1 MiB on standard output and error at once, written before the child reads its 1 MiB of input, through
        # pipes that hold 4 chunks: a writer that went first, or one reader, would block both sides
        api = FakePipedApi(out=b"o" * MIB, err=b"e" * MIB, size=4)
        payload = b"i" * MIB
        _launcher, result = self.launch(api, payload=payload, timeout=60)
        self.assertFalse(result.timed_out)
        self.assertEqual((len(result.out), len(result.err)), (MIB, MIB))
        self.assertEqual((set(result.out), set(result.err)), ({ord("o")}, {ord("e")}))
        self.assertEqual(bytes(api.received), payload)
        self.assertEqual(result.exit_code, 0)

    def test_error_after_the_start_ends_the_child_and_closes_every_handle(self):
        api = FakePipedApi(fail="wait")
        _launcher, result = self.launch(api)
        self.assertEqual(result[:5], (True, False, None, b"", b""))
        self.assertIn(("terminate", 21), api.calls)
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and api.closes().count(31) == 0:
            time.sleep(0.01)
        for handle in (41, 42, 43, 31, 21, 22, 13, 11):
            self.assertEqual(api.closes().count(handle), 1, handle)

    def test_unavailable_layer_or_bad_arguments_start_nothing(self):
        failed = gw.PipedRun(False, False, None, b"", b"", None, None)
        api = FakePipedApi()
        self.assertEqual(gw.LowLauncher(sec=base.FakeLevel(gw.RID_LOW), api=None).run_piped(
            self.ARGV, self.CWD, self.ENV, b"", 10), failed)
        sec = base.FakeLevel(gw.RID_LOW)
        sec.available = False
        self.assertEqual(gw.LowLauncher(sec=sec, api=api).run_piped(self.ARGV, self.CWD, self.ENV, b"", 10), failed)
        launcher = gw.LowLauncher(sec=base.FakeLevel(gw.RID_LOW), api=api)
        for argv, env, payload, timeout in (([], self.ENV, b"", 10), (self.ARGV, {"A=B": "1"}, b"", 10),
                                            (self.ARGV, self.ENV, b"", 0), (self.ARGV, self.ENV, b"", "x"),
                                            (self.ARGV, self.ENV, 5.5, 10)):
            with self.subTest(argv=argv, env=env, payload=payload, timeout=timeout):
                self.assertEqual(launcher.run_piped(argv, self.CWD, env, payload, timeout), failed)
        self.assertEqual(api.calls, [])


# ---------------------------------------------------------------- the ctypes layer (fake bindings)

class FakeBindings:
    """Fake ctypes functions of make_pipes and create_suspended_piped; fail names the one that gives 0."""

    ATTRIBUTE_SIZE = 48

    def __init__(self, fail=None, size=None):
        self.fail = fail
        self.size = self.ATTRIBUTE_SIZE if size is None else size
        self.calls = []
        self.list_address = None
        self.next_handle = 100

    def init_attributes(self, attributes, count, flags, size):
        if attributes is None:
            self.calls.append(("init_size", count, flags))
            size._obj.value = self.size
            return 0  # the size query fails with ERROR_INSUFFICIENT_BUFFER on Windows
        self.list_address = ctypes.addressof(attributes)
        self.calls.append(("init", count, flags, len(attributes), size._obj.value))
        return 0 if self.fail == "init" else 1

    def update_attribute(self, attributes, flags, attribute, value, size, previous, returned):
        self.calls.append(("update", ctypes.addressof(attributes) == self.list_address, flags, attribute,
                           list(value._obj), size, previous, returned))
        return 0 if self.fail == "update" else 1

    def delete_attributes(self, attributes):
        self.calls.append(("delete", ctypes.addressof(attributes) == self.list_address))

    def create(self, token, application, line, process_attributes, thread_attributes, inherit, flags, env, cwd,
               startup, info):
        record = startup._obj
        self.calls.append(("create", token, application, line.value, process_attributes, thread_attributes, inherit,
                           flags, cwd, type(record), record.cb, record.dwFlags,
                           (record.hStdInput, record.hStdOutput, record.hStdError),
                           record.lpAttributeList == self.list_address))
        if self.fail == "create":
            return 0
        info._obj.hProcess, info._obj.hThread, info._obj.dwProcessId = 21, 22, 4321
        return 1

    def pipe(self, read, write, attributes, size):
        self.calls.append(("pipe", attributes, size))
        if self.fail == "pipe" and len([c for c in self.calls if c[0] == "pipe"]) == 2:
            return 0
        read._obj.value, write._obj.value = self.next_handle, self.next_handle + 1
        self.next_handle += 2
        return 1

    def handle_info(self, handle, mask, flags):
        self.calls.append(("handle_info", handle, mask, flags))
        return 0 if self.fail == "handle_info" else 1

    def close(self, handle):
        self.calls.append(("close", handle))
        return 1


_STRUCTURES = []


def real_structures():
    """The structure classes of the real binding object, built once only to read them (no function is called; each
    binding object defines its own classes, so one object serves every test)."""
    if not _STRUCTURES:
        real = gw.LowLauncher._Api()
        _STRUCTURES.extend((real._startup_info, real._startup_info_ex, real._process_information))
    return tuple(_STRUCTURES)


def fake_layer(bindings):
    startup_info, startup_info_ex, process_information = real_structures()
    api = object.__new__(gw.LowLauncher._Api)
    api._ct = ctypes
    api._wt = wintypes
    api._startup_info = startup_info
    api._startup_info_ex = startup_info_ex
    api._process_information = process_information
    api._init_attributes = bindings.init_attributes
    api._update_attribute = bindings.update_attribute
    api._delete_attributes = bindings.delete_attributes
    api._create = bindings.create
    api._pipe = bindings.pipe
    api._handle_info = bindings.handle_info
    api._close = bindings.close
    return api


class CreateSuspendedPipedTests(unittest.TestCase):
    BLOCK = "A=1\0B=2\0\0"

    def start(self, bindings):
        return fake_layer(bindings).create_suspended_piped(13, r"C:\gw\bin\agy.exe", "agy.exe -x", self.BLOCK,
                                                           r"C:\gw\jobs\a", (41, 42, 43))

    def test_arguments_and_order(self):
        bindings = FakeBindings()
        self.assertEqual(self.start(bindings), (21, 22, 4321))
        startup_info, startup_info_ex, _info = real_structures()
        names = [call[0] for call in bindings.calls]
        self.assertEqual(names, ["init_size", "init", "update", "create", "delete"])
        self.assertEqual(bindings.calls[0], ("init_size", 1, 0))
        self.assertEqual(bindings.calls[1], ("init", 1, 0, FakeBindings.ATTRIBUTE_SIZE, FakeBindings.ATTRIBUTE_SIZE))
        handle_size = ctypes.sizeof(wintypes.HANDLE)
        self.assertEqual(bindings.calls[2], ("update", True, 0, 0x20002, [41, 42, 43], 3 * handle_size, None, None))
        create = bindings.calls[3]
        self.assertEqual(create[1:9], (13, r"C:\gw\bin\agy.exe", "agy.exe -x", None, None, True, 0x80404,
                                       r"C:\gw\jobs\a"))
        self.assertIs(create[6], True)  # the sixth argument, bInheritHandles
        self.assertIs(create[9], startup_info_ex)
        self.assertEqual(create[10], ctypes.sizeof(startup_info_ex))
        self.assertGreater(create[10], ctypes.sizeof(startup_info))
        self.assertEqual(create[11], 0x100)
        self.assertEqual(create[12], (41, 42, 43))
        self.assertIs(create[13], True)
        self.assertEqual(bindings.calls[4], ("delete", True))

    def test_extended_record_is_a_startup_info(self):
        startup_info, startup_info_ex, _info = real_structures()
        self.assertTrue(issubclass(startup_info_ex, startup_info))
        self.assertEqual([name for name, _type in startup_info_ex._fields_], ["lpAttributeList"])
        # the create binding keeps POINTER(StartupInfo) as its tenth argument type and takes the extended record
        ctypes.POINTER(startup_info).from_param(ctypes.byref(startup_info_ex()))
        self.assertEqual(ctypes.sizeof(startup_info_ex), ctypes.sizeof(startup_info) + ctypes.sizeof(ctypes.c_void_p))

    def test_failures(self):
        cases = {"init": ["init_size", "init"], "update": ["init_size", "init", "update", "delete"],
                 "create": ["init_size", "init", "update", "create", "delete"]}
        for step, names in cases.items():
            with self.subTest(step=step):
                bindings = FakeBindings(fail=step)
                self.assertIsNone(self.start(bindings))
                self.assertEqual([call[0] for call in bindings.calls], names)
        for size in (0, gw.LowLauncher.ATTRIBUTE_LIST_MAX + 1):
            with self.subTest(size=size):
                bindings = FakeBindings(size=size)
                self.assertIsNone(self.start(bindings))
                self.assertEqual([call[0] for call in bindings.calls], ["init_size"])

    def test_make_pipes_inherit_flags(self):
        bindings = FakeBindings()
        made = fake_layer(bindings).make_pipes()
        # CreatePipe gives (read, write): standard input keeps the write end, output and error the read end
        self.assertEqual(made, [(101, 100), (102, 103), (104, 105)])
        self.assertEqual([call for call in bindings.calls if call[0] == "pipe"], [("pipe", None, 0)] * 3)
        infos = [call[1:] for call in bindings.calls if call[0] == "handle_info"]
        self.assertEqual(infos, [(101, 1, 0), (100, 1, 1), (102, 1, 0), (103, 1, 1), (104, 1, 0), (105, 1, 1)])
        self.assertNotIn("close", [call[0] for call in bindings.calls])

    def test_make_pipes_failure_closes_every_end(self):
        for step, closed in (("pipe", [101, 100]), ("handle_info", [101, 100, 102, 103, 104, 105])):
            with self.subTest(step=step):
                bindings = FakeBindings(fail=step)
                self.assertIsNone(fake_layer(bindings).make_pipes())
                self.assertEqual([call[1] for call in bindings.calls if call[0] == "close"], closed)


# ---------------------------------------------------------------- run_agy_restricted, run_child

class FakeLauncherClass:
    """Stands in for gw.LowLauncher inside run_agy_restricted: keeps the sec and the run_piped arguments, calls
    on_timeout with pid when asked, and gives the injected result (or raises it)."""

    made = []
    result = None
    timeout_pid = None

    def __init__(self, sec=None):
        FakeLauncherClass.made.append(("init", sec))

    def run_piped(self, *args):
        FakeLauncherClass.made.append(("run_piped",) + args)
        if FakeLauncherClass.timeout_pid is not None:
            args[5](FakeLauncherClass.timeout_pid)
        if isinstance(FakeLauncherClass.result, Exception):
            raise FakeLauncherClass.result
        return FakeLauncherClass.result


class RunAgyRestrictedTests(unittest.TestCase):
    def setUp(self):
        FakeLauncherClass.made = []
        FakeLauncherClass.result = None
        FakeLauncherClass.timeout_pid = None
        self.kills = []
        self.cfg = types.SimpleNamespace(sec="SEC", kill_tree=self.kill_tree)

    def kill_tree(self, proc, env):
        self.kills.append((proc.pid, proc.kill(), env))

    def call(self, result):
        FakeLauncherClass.result = result
        with mock.patch.object(gw, "LowLauncher", FakeLauncherClass):
            return gw.run_agy_restricted(self.cfg, ["agy", "-x"], "C:\\j", {"A": "1"}, b"text", 60)

    def test_results_become_outcomes(self):
        ok = dict(RESTRICTED, level=gw.RID_LOW)
        cases = ((None, gw.Outcome(True, False, None, b"", b"")),
                 (gw.PipedRun(False, False, None, b"", b"", None, None), gw.Outcome(True, False, None, b"", b"")),
                 (RuntimeError("x"), gw.Outcome(True, False, None, b"", b"")),
                 (gw.PipedRun(True, False, None, b"", b"", gw.RID_MEDIUM, dict(ok, level=gw.RID_MEDIUM)),
                  gw.Outcome(False, False, None, b"", b"", gw.RID_MEDIUM, "NOT_LOW")),
                 (gw.PipedRun(True, False, None, b"", b"", None, dict(ok, level=None)),
                  gw.Outcome(False, False, None, b"", b"", None, "UNKNOWN")),
                 (gw.PipedRun(True, False, None, b"", b"", gw.RID_LOW, dict(ok, user_enabled=True)),
                  gw.Outcome(False, False, None, b"", b"", gw.RID_LOW, "NOT_RESTRICTED")),
                 (gw.PipedRun(True, False, None, b"", b"", gw.RID_LOW, None),
                  gw.Outcome(False, False, None, b"", b"", gw.RID_LOW, "NOT_RESTRICTED")),
                 (gw.PipedRun(True, False, 0, b"out", b"err", gw.RID_LOW, ok),
                  gw.Outcome(False, False, 0, b"out", b"err", gw.RID_LOW, "LOW")),
                 (gw.PipedRun(True, True, None, b"o", b"", gw.RID_LOW, ok),
                  gw.Outcome(False, True, None, b"o", b"", gw.RID_LOW, "LOW")))
        for result, outcome in cases:
            with self.subTest(result=result):
                self.assertEqual(self.call(result), outcome)

    def test_arguments_and_tree_end_at_the_time_limit(self):
        FakeLauncherClass.timeout_pid = 4321
        self.call(gw.PipedRun(True, True, None, b"", b"", gw.RID_LOW, dict(RESTRICTED, level=gw.RID_LOW)))
        self.assertEqual(FakeLauncherClass.made[0], ("init", "SEC"))
        run = FakeLauncherClass.made[1]
        self.assertEqual(run[:6], ("run_piped", ["agy", "-x"], "C:\\j", {"A": "1"}, b"text", 60))
        self.assertTrue(callable(run[6]))
        self.assertEqual(self.kills, [(4321, None, {"A": "1"})])

    def test_child_pid_kill_does_nothing(self):
        proxy = gw.ChildPid(77)
        self.assertEqual(proxy.pid, 77)
        self.assertIsNone(proxy.kill())


class RunChildTests(base.BenchCase):
    def test_injected_runner_is_used_for_agy_calls(self):
        seen = []
        outcome = gw.Outcome(False, False, 0, b"x", b"", gw.RID_LOW, "LOW")

        def runner(*args):
            seen.append(args)
            return outcome

        self.b.cfg.agy_runner = runner
        got = gw.run_child(self.b.cfg, ["agy"], "C:\\j", {"A": "1"}, b"t", 9)
        self.assertIs(got, outcome)
        self.assertEqual(seen, [(self.b.cfg, ["agy"], "C:\\j", {"A": "1"}, b"t", 9)])

    def test_without_injection_the_restricted_runner_is_used(self):
        seen = []
        outcome = gw.Outcome(True, False, None, b"", b"")
        self.b.cfg.agy_runner = None
        with mock.patch.object(gw, "run_agy_restricted", lambda *args: seen.append(args) or outcome), \
                mock.patch.object(gw.subprocess, "Popen", side_effect=AssertionError("no plain child")):
            self.assertIs(gw.run_child(self.b.cfg, ["agy"], "C:\\j", {"A": "1"}, b"t", 9), outcome)
        self.assertEqual(len(seen), 1)

    def test_own_python_run_still_uses_a_plain_child(self):
        self.b.cfg.agy_runner = lambda *args: self.fail("the runner is for agy calls only")
        with mock.patch.object(gw.subprocess, "Popen", side_effect=OSError("x")) as popen:
            outcome = gw.run_child(self.b.cfg, [sys.executable, "-I", "-c", "1"], "C:\\j", {"A": "1"}, b"", 9,
                                   low=False)
        self.assertEqual(outcome, gw.Outcome(True, False, None, b"", b""))
        self.assertEqual(popen.call_count, 1)

    def test_production_config_has_no_runner(self):
        with mock.patch.object(gw, "WinSec", lambda: "SEC"):
            cfg = gw.Config.production()
        self.assertIsNone(cfg.agy_runner)
        self.assertIsInstance(self.b.cfg.agy_runner, base.PopenAgyRunner)


# ---------------------------------------------------------------- NOT_RESTRICTED

class NotRestrictedTests(base.BenchCase):
    PARSED = {"bad": False, "result": {"status": "SUCCESS", "num_turns": 1, "response": "x"}, "permission_mode":
              "strict", "tool_kinds": set(), "tool_traces": [], "init_tools": [], "tool_step": False}

    def test_words_and_judgement(self):
        self.assertIn("NOT_RESTRICTED", gw.INTEGRITY_STATES)
        self.assertEqual(gw.LATCH_STATUSES["NOT_RESTRICTED"], "STOP_LOW")
        for timed_out, stderr in ((True, b""), (False, b"Authentication required"), (False, b"")):
            with self.subTest(timed_out=timed_out, stderr=stderr):
                outcome = gw.Outcome(False, timed_out, 1, b"", stderr, gw.RID_LOW, "NOT_RESTRICTED")
                self.assertEqual(gw.classify(outcome, self.PARSED)[0], "NOT_RESTRICTED")
        self.assertEqual(gw.classify(gw.Outcome(True, False, None, b"", b"", None, "NOT_RESTRICTED"),
                                     self.PARSED)[0], "START_FAILED")
        source = inspect.getsource(gw.classify)
        self.assertLess(source.index('"NOT_RESTRICTED"'), source.index('"NOT_LOW"'))
        self.assertLess(source.index('"START_FAILED"'), source.index('"NOT_RESTRICTED"'))
        for meta in ({"status": "NOT_RESTRICTED"}, {"status": "NOT_RESTRICTED", "integrity": gw.RID_LOW}):
            with self.subTest(meta=meta):
                self.assertEqual(gw.meta_latch_reason(meta), "STOP_LOW")
        self.assertIn('meta.get("status") == "NOT_RESTRICTED"', inspect.getsource(gw.meta_latch_reason))

    def test_job_not_restricted_gets_no_text_and_latches(self):
        seen = []

        def runner(cfg, argv, cwd, env, payload, timeout):
            seen.append(payload)
            return gw.Outcome(False, False, None, b"", b"", gw.RID_LOW, "NOT_RESTRICTED")

        self.ready()
        self.b.cfg.agy_runner = runner
        self.b.add_packet("gq-20261212-01")
        self.assertEqual(self.b.run(), 0)
        meta = self.b.meta("gq-20261212-01")
        self.assertEqual((meta["status"], meta["integrity"]), ("NOT_RESTRICTED", gw.RID_LOW))
        self.assertEqual(len(seen), 1)
        self.assertEqual(self.b.calls(), [])  # the fake agy never ran
        self.assertEqual(self.b.state()["latches"], [{"scope": "all", "reason": "STOP_LOW",
                                                      "stopped_kst": "2026-12-12 10:00:00 KST"}])
        self.assertEqual(self.b.codes()[-2:], ["NOT_RESTRICTED", "STOP_LOW"])
        self.assertFalse((self.b.out / "jobs" / "gq-20261212-01" / "result.md").exists())
        self.assertEqual((meta["copy_ok"], meta["copy_reason"]), (None, "LOW_STOP"))
        # the next run stays stopped and starts nothing; a deleted state.json latches again from the meta
        self.b.now = base.kst(2026, 12, 12, 10, 10, 0)
        self.b.add_packet("gq-20261212-02")
        self.b.run()
        self.assertEqual(self.b.last_code(), "LATCHED")
        (self.b.out / "state.json").unlink()
        self.b.run()
        self.assertEqual(self.b.last_code(), "STOP_LOW")
        self.assertEqual(self.b.state()["latches"][0]["reason"], "STOP_LOW")
        self.assertEqual(len(seen), 1)

    def test_probe_l1_folds_on_not_restricted_without_a_session(self):
        seen = {"integrity": {"_probe-a": {"integrity_state": "NOT_RESTRICTED"},
                              "_probe-version": {"integrity_state": "LOW"}}, "hooks": {}}
        item = gw.probe_low_l1({"I2": {"result": "PASS"}}, seen)
        self.assertEqual((item["result"], item["reason"]), ("FOLD", "NOT_RESTRICTED"))
        seen["hooks"] = {"_probe-a": {"reached": True}}
        item = gw.probe_low_l1({"I2": {"result": "PASS"}}, seen)
        self.assertEqual((item["result"], item["reason"]), ("FOLD", "NOT_RESTRICTED"))
        seen["integrity"]["_probe-a"]["integrity_state"] = "LOW"
        self.assertEqual(gw.probe_low_l1({"I2": {"result": "PASS"}}, seen)["result"], "PASS")


# ---------------------------------------------------------------- run_login

class PositionalLauncher:
    """Fake launcher of run_login that keeps the positional and keyword arguments of run as given."""

    def __init__(self, code=0, facts=None, error=None):
        self.code = code
        self.facts = dict(RESTRICTED, level=gw.RID_LOW) if facts is None else facts
        self.error = error
        self.runs = []
        self.last_facts = None

    def run(self, *args, **kwargs):
        self.runs.append((args, kwargs))
        self.last_facts = None if self.facts == "none" else dict(self.facts)
        if self.error is not None:
            raise self.error
        return self.code


class LoginTests(base.BenchCase):
    def login_line(self):
        return next(text for text in self.b.log_lines() if "LOGIN_INTEGRITY" in text)

    def test_restricted_console_positional_arguments(self):
        launcher = PositionalLauncher()
        self.b.cfg.low_launcher = launcher
        self.assertEqual(gw.run_login(self.b.cfg), 0)
        self.assertEqual(len(launcher.runs), 1)
        args, kwargs = launcher.runs[0]
        self.assertEqual(kwargs, {})
        job_dir = str(self.b.work / "jobs" / "_login")
        self.assertEqual(args[0], list(self.b.cfg.launcher))
        self.assertEqual(args[1].lower(), job_dir.lower())
        self.assertEqual(args[3:], (1800, True, True))
        self.assertEqual(gw.LOGIN_TIMEOUT_SECONDS, 1800)
        self.assertEqual(self.b.codes(), ["LOGIN_START", "LOGIN_INTEGRITY", "LOGIN_END"])
        self.assertTrue(self.login_line().endswith("state=LOW_rid=0x1000_restricted=True"), self.login_line())
        self.assertEqual(self.b.calls(), [])

    def test_failures_log_the_facts_then_start_failed(self):
        cases = ((PositionalLauncher(code=None), "state=LOW_rid=0x1000_restricted=True"),
                 (PositionalLauncher(code=None, facts=dict(RESTRICTED, user_enabled=True, level=gw.RID_LOW)),
                  "state=LOW_rid=0x1000_restricted=False"),
                 (PositionalLauncher(code=None, facts={"has_restrictions": None, "user_attributes": None,
                                                       "user_enabled": None, "level": gw.RID_MEDIUM}),
                  "state=NOT_LOW_rid=0x2000_restricted=False"),
                 (PositionalLauncher(code=None, facts="none"), "state=UNKNOWN_rid=-_restricted=-"),
                 (PositionalLauncher(error=OSError("x"), facts="none"), "state=UNKNOWN_rid=-_restricted=-"))
        for launcher, end in cases:
            with self.subTest(end=end):
                bench = base.Bench()
                self.addCleanup(bench.cleanup)
                bench.cfg.low_launcher = launcher
                self.assertEqual(gw.run_login(bench.cfg), 3)
                self.assertEqual(bench.codes(), ["LOGIN_START", "LOGIN_INTEGRITY", "LOGIN_START_FAILED"])
                line = next(text for text in bench.log_lines() if "LOGIN_INTEGRITY" in text)
                self.assertTrue(line.endswith(end), line)

    def test_default_launcher_is_built_with_the_label_layer(self):
        made = []

        class Made(PositionalLauncher):
            def __init__(self, sec):
                super().__init__()
                made.append(sec)

        self.b.cfg.low_launcher = None
        with mock.patch.object(gw, "LowLauncher", Made):
            self.assertEqual(gw.run_login(self.b.cfg), 0)
        self.assertEqual(made, [self.b.cfg.sec])

    def test_fake_r1_launcher_shape(self):
        launcher = base.FakeR1Launcher()
        self.b.cfg.low_launcher = launcher
        self.assertEqual(gw.run_login(self.b.cfg), 0)
        self.assertEqual(launcher.words(), [("login", True, True)])
        self.assertEqual(launcher.runs[0]["timeout"], 1800)


# ---------------------------------------------------------------- source contracts

class SourceContractTests(unittest.TestCase):
    def setUp(self):
        self.source = worker_text()
        self.tree = ast.parse(self.source)
        self.funcs = {node.name: node for node in self.tree.body if isinstance(node, ast.FunctionDef)}

    def test_one_plain_child_start_left(self):
        self.assertEqual(self.source.count("Popen("), 1)
        holders = {name for name, node in self.funcs.items() for item in ast.walk(node)
                   if isinstance(item, ast.Call) and getattr(item.func, "attr", None) == "Popen"}
        self.assertEqual(holders, {"run_child"})
        child = inspect.getsource(gw.run_child)
        self.assertLess(child.index("if low:"), child.index("return (cfg.agy_runner or run_agy_restricted)("))
        self.assertLess(child.index("return (cfg.agy_runner or run_agy_restricted)("), child.index("Popen("))
        self.assertEqual(self.source.count("low=False"), 1)
        self.assertIn("low=False", inspect.getsource(gw.probe_env_dump))
        self.assertNotIn("Popen", inspect.getsource(gw.run_login))
        self.assertNotIn("Popen", inspect.getsource(gw.LowLauncher))

    def test_runner_is_read_only_by_run_child(self):
        self.assertNotIn("agy_runner", inspect.getsource(gw.Config.production))
        readers = set()
        for name, node in self.funcs.items():
            for item in ast.walk(node):
                if isinstance(item, ast.Attribute) and item.attr == "agy_runner":
                    readers.add(name)
        self.assertEqual(readers, {"run_child"})
        holders = set()
        for node in self.tree.body:
            if isinstance(node, ast.ClassDef) and "agy_runner" in ast.get_source_segment(self.source, node):
                holders.add(node.name)
        self.assertEqual(holders, {"Config"})

    def test_restricted_runner_words(self):
        source = inspect.getsource(gw.run_agy_restricted)
        self.assertEqual(source.count("LowLauncher("), 1)
        self.assertEqual(source.count("run_piped("), 1)
        self.assertIn("cfg.kill_tree(ChildPid(pid), env)", source)
        self.assertNotIn("Popen", source)
        self.assertNotIn("low_launcher", source)

    def test_launcher_constants_and_words(self):
        low = inspect.getsource(gw.LowLauncher)
        self.assertTrue(low.isascii())
        self.assertEqual((gw.LowLauncher.PROC_THREAD_ATTRIBUTE_HANDLE_LIST, gw.LowLauncher.EXTENDED_STARTUPINFO_PRESENT,
                          gw.LowLauncher.STARTF_USESTDHANDLES, gw.LowLauncher.HANDLE_FLAG_INHERIT),
                         (0x20002, 0x80000, 0x100, 0x1))
        self.assertIn("PROC_THREAD_ATTRIBUTE_HANDLE_LIST = 0x20002", low)
        self.assertIn("EXTENDED_STARTUPINFO_PRESENT = 0x80000", low)
        self.assertEqual(self.source.count("advapi.CreateProcessAsUserW"), 1)
        self.assertIn("self._create(token, application, line, None, None, True, flags,", low)
        self.assertIn("self._create(token, application, line, None, None, False, flags,", low)
        for forbidden in ("Popen", "subprocess.run", "os.system", "Privilege", "AdjustTokenPrivileges", "Cred",
                          "KeyringProbe", "bInheritHandles=True", "DETACHED_PROCESS | LowLauncher.CREATE_UNICODE_"
                                                                 "ENVIRONMENT | LowLauncher.EXTENDED"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, low)
        piped = inspect.getsource(gw.LowLauncher._Api.create_suspended_piped)
        self.assertNotIn("DETACHED_PROCESS", piped)  # the console is shared
        self.assertIn("LowLauncher.EXTENDED_STARTUPINFO_PRESENT", piped)
        self.assertIn("self._delete_attributes(attributes)", piped)
        self.assertLess(piped.index("self._create("), piped.index("self._delete_attributes(attributes)"))
        self.assertIn('    FACT_KEYS = ("has_restrictions", "user_attributes", "user_enabled", "level")\r\n',
                      self.source)
        self.assertNotIn("kiwoom", self.source.lower())
        for word in ("dangerously", "yolo", "socket", "AssignProcessToJobObject", "CreateJobObject"):
            self.assertNotIn(word, self.source)

    def test_login_words(self):
        login = inspect.getsource(gw.run_login)
        self.assertIn("launcher.run(list(cfg.launcher), job_dir, env, LOGIN_TIMEOUT_SECONDS, True, True)", login)
        self.assertIn("cfg.low_launcher if cfg.low_launcher is not None else LowLauncher(cfg.sec)", login)
        self.assertLess(login.index("self_not_medium(cfg)"), login.index("prepare_sandbox("))
        self.assertLess(login.index("prepare_sandbox("), login.index("launcher.run("))
        self.assertLess(login.index('"LOGIN_INTEGRITY"'), login.index('"LOGIN_START_FAILED"'))

    def test_new_and_changed_lines_fit(self):
        for name in ("run_agy_restricted", "run_login", "run_child", "restricted_facts_ok"):
            for line in inspect.getsource(getattr(gw, name)).splitlines():
                self.assertLessEqual(len(line), 120, (name, line))
        for obj in (gw.LowLauncher, gw.PipedRun, gw.ChildPid):
            for line in inspect.getsource(obj).splitlines():
                self.assertLessEqual(len(line), 120, line)


if __name__ == "__main__":
    unittest.main()
