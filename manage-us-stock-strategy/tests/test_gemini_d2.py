"""Tests of the Gemini dedicated-account runner and feeder (gemini-d2).

Only fakes are used: the fake agy of test_gemini_worker (a Python script run as a plain child), a fake integrity
layer (FakeSec), a fake restricted runner, a fake clock, fake account and task lists and temporary folders. The real
agy, PowerShell, the Task Scheduler, C:\\gemini-share and C:\\gemini-d2-* are never touched.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "manage-us-stock-strategy" / "scripts"
ASSETS = ROOT / "manage-us-stock-strategy" / "assets"
TESTS = ROOT / "manage-us-stock-strategy" / "tests"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(TESTS))

import gemini_d2_common as dc  # noqa: E402
import gemini_d2_feeder as df  # noqa: E402
import gemini_d2_runner as dr  # noqa: E402
import gemini_worker as gw  # noqa: E402
import test_gemini_worker as tgw  # noqa: E402

KINDS = dc.load_kinds(ASSETS / "gemini-d2-kinds.json")
REGISTER_PS1 = SCRIPTS / "register_gemini_d2_tasks.ps1"
BOX_USER_PS1 = SCRIPTS / "gemini_d2_boxtest_user.ps1"
BOX_ADMIN_PS1 = SCRIPTS / "register_gemini_d2_boxtest.ps1"
SID = "S-1-5-21-1111-2222-3333-1001"
WORDS = ["Hong Gildong", "Gildong"]  # fake real-name words (test only)
NOW = tgw.kst(2026, 12, 24, 10, 0, 0)  # after the KIND_NOT_YET date
PUBLIC_TEXT = "The planet Mars has two moons and a day of about 24.6 hours.\n"
TASK = "Put the facts of the attached public text into one Markdown table."
LIMIT_KINDS = ["table_extract", "ledger_draft", "transcript_clean", "pub_summary", "counter", "cross_check",
               "diff_review"]


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


class FakeRestricted:
    """A restricted launcher whose token came out with the user SID still enabled: like run_agy_restricted it
    writes nothing to the child and reports NOT_RESTRICTED. written keeps the bytes it passed on (none)."""

    def __init__(self):
        self.written = []
        self.calls = 0

    def __call__(self, cfg, argv, cwd, env, payload, timeout):
        self.calls += 1
        return gw.Outcome(False, False, None, b"", b"", None, "NOT_RESTRICTED")


class D2Bench:
    """A gemini_worker bench (fake agy, fake labels) plus share in and out, bin and state folders."""

    def __init__(self):
        self.b = tgw.Bench()
        base = self.b.repo.parent
        self.base = base
        self.share_in = base / "share" / "in"
        self.share_out = base / "share" / "out"
        self.bin = base / "d2bin"
        self.state = base / "d2state"
        for folder in (self.share_in, self.share_out, self.bin, self.state):
            folder.mkdir(parents=True)
        self.set_now(NOW)
        self.sid = SID
        self.observed = {"tasks": ["InvestmentV2-GeminiD2Runner"], "run": [], "runonce": [], "startup": []}
        app = self.bin / "app" / "x.py"
        app.parent.mkdir(parents=True)
        app.write_bytes(b"x = 1\n")
        write_json(self.bin / dc.INSTALL_NAME, {"schema": dc.INSTALL_SCHEMA, "account_sid": SID,
                                                "files": {"app/x.py": dc.sha256_bytes(b"x = 1\n")}})
        write_json(self.bin / dc.EXPECT_NAME, {"schema": dc.EXPECT_SCHEMA, "tasks": ["InvestmentV2-GeminiD2Runner"],
                                               "run": [], "runonce": [], "startup": [],
                                               "transient_ok": ["InvestmentV2-GeminiD2BoxTest"]})
        write_json(self.bin / dc.REALNAME_NAME, {"schema": dc.REALNAME_SCHEMA, "words": WORDS,
                                                 "private_root": tgw.PRIVATE_ROOT})
        write_json(self.bin / dc.MANIFEST_SHA_NAME, {"schema": dc.MANIFEST_SHA_SCHEMA, "files": {}})
        self.limits()
        (self.state / dr.USAGE_DATE_FILE).write_text(NOW.strftime("%Y%m%d"), encoding="ascii")  # no usage call
        self.rt = dr.Runtime(share_in=self.share_in, share_out=self.share_out, bin_dir=self.bin,
                             state_dir=self.state, assets_dir=ASSETS, worker_cfg=self.b.cfg, clock=lambda: self.now,
                             account_sid=lambda: self.sid, observe=lambda: self.observed)

    def cleanup(self):
        self.b.cleanup()

    def set_now(self, moment):
        self.now = moment
        self.b.now = moment

    def limits(self, kinds=None, approved="2026-12-20 09:00:00 KST", expires="2027-01-10 09:00:00 KST",
               trial_ids=None, agy=None, daily_max=20, raw=None):
        obj = raw if raw is not None else {
            "approved_kst": approved, "expires_kst": expires, "approved_ref": "card-test",
            "kinds": LIMIT_KINDS if kinds is None else kinds, "daily_max": daily_max,
            "agy_sha256": agy or dc.sha256_file(self.b.exe), "trial_ids": trial_ids or []}
        write_json(self.bin / dc.LIMITS_NAME, obj)

    def put_in(self, job_id, kind="table_extract", files=(("public", "a.md", PUBLIC_TEXT),), task=TASK, excerpt="",
               prev_id=None, ready=True, **extra):
        folder = self.share_in / job_id
        items = []
        for place, name, text in files:
            data = text.encode("utf-8") if isinstance(text, str) else text
            (folder / dc.FILES_DIR).mkdir(parents=True, exist_ok=True)
            (folder / dc.FILES_DIR / name).write_bytes(data)
            items.append({"place": place, "name": name, "sha256": dc.sha256_bytes(data), "bytes": len(data)})
        job = {"schema": dc.JOB_SCHEMA, "id": job_id, "created_kst": "2026-12-24 09:00 KST", "kind": kind,
               "task": task, "excerpt": excerpt, "files": items, "prev_id": prev_id,
               "source_note": "https://example.com/public", "max_output_chars": KINDS[kind]["max_output_chars"],
               "feeder_kst": "2026-12-24 09:30:00 KST"}
        job.update(extra)
        write_json(folder / dc.JOB_NAME, job)
        if ready:
            (folder / dc.READY_NAME).write_bytes(b"")
        return folder

    def run(self):
        return dr.run_once(self.rt)

    def meta(self, job_id):
        return read_json(self.share_out / job_id / dc.META_NAME)

    def heartbeat(self):
        return read_json(self.share_out / dc.RUNNER_DIR / dc.HEARTBEAT_NAME)

    def latches(self):
        return dr.active_latches(self.rt, None)

    def calls(self):
        return self.b.calls()

    def codes(self):
        lines = []
        logs = self.state / "logs"
        for path in sorted(logs.glob("*.log")) if logs.is_dir() else []:
            raw = path.read_bytes()
            tgw.Bench.assert_ascii(raw)
            lines += raw.decode("ascii").splitlines()
        return [line.split(" ")[1] for line in lines]


class D2Case(unittest.TestCase):
    def setUp(self):
        self.d = D2Bench()
        self.addCleanup(self.d.cleanup)


# ---------------------------------------------------------------- F1 packet keys and the kind table

class F1PacketAndKindTests(D2Case):
    def packet(self, **over):
        obj = {"schema": dc.QUEUE_SCHEMA, "id": "d2-20261224-01", "created_kst": "2026-12-24 09:00 KST",
               "kind": "table_extract", "task": TASK, "max_output_chars": 1000}
        obj.update(over)
        return obj

    def test_model_effort_and_unknown_keys_refused(self):
        for key in ("model", "effort", "reasoning_effort", "print_timeout", "hard_timeout_s", "agent"):
            with self.subTest(key=key):
                rules, packet = dc.check_packet(self.packet(**{key: "x"}), "d2-20261224-01", KINDS, NOW)
                self.assertEqual(rules, ["QUEUE_MODEL_KEY"])
                self.assertIsNone(packet)
        rules, packet = dc.check_packet(self.packet(surprise=1), "d2-20261224-01", KINDS, NOW)
        self.assertEqual(rules, ["P5_SCHEMA"])

    def test_kind_outside_table_and_output_over_kind_limit_refused(self):
        self.assertIn("P5_KIND", dc.check_packet(self.packet(kind="public_calc"), "d2-20261224-01", KINDS, NOW)[0])
        self.assertIn("P5_MAX_OUTPUT", dc.check_packet(self.packet(max_output_chars=16001), "d2-20261224-01",
                                                       KINDS, NOW)[0])
        self.assertEqual(dc.check_packet(self.packet(), "d2-20261224-01", KINDS, NOW)[0], [])

    def test_kind_sets_model_and_time_in_argv(self):
        self.d.put_in("d2-20261224-01", kind="table_extract")
        self.d.run()
        self.d.put_in("d2-20261224-02", kind="cross_check")
        self.d.run()
        argvs = [call["argv"] for call in self.d.calls()]
        self.assertEqual(len(argvs), 2)
        for argv, kind in zip(argvs, ("table_extract", "cross_check")):
            self.assertEqual(argv[argv.index("--model") + 1], KINDS[kind]["model"])
            self.assertEqual(argv[argv.index("--print-timeout") + 1], KINDS[kind]["print_timeout"])
            self.assertEqual(argv[argv.index("--agent") + 1], gw.TEXT_AGENT)
        self.assertEqual(self.d.meta("d2-20261224-01")["status"], "SUCCESS")
        self.assertEqual(self.d.meta("d2-20261224-02")["model"], "gemini-4-neon-high")

    def test_kind_table_matches_prereg_section_one(self):
        want = {"pub_summary": ("g2", "gemini-4-hydrogen-medium", 10, 8000, ["cache", "public"], False, False),
                "ledger_draft": ("g2", "gemini-4-hydrogen-medium", 10, 8000, ["cache"], False, False),
                "table_extract": ("g1", "gemini-4-hydrogen-low", 5, 16000, ["public"], False, False),
                "transcript_clean": ("g1", "gemini-4-hydrogen-low", 5, 16000, ["public"], False, False),
                "doc_drift": ("g2", "gemini-4-hydrogen-medium", 10, 8000, ["manifest"], False, True),
                "counter": ("g3", "gemini-4-neon-high", 20, 8000, [], False, False),
                "prompt_lint": ("g3", "gemini-4-neon-high", 20, 8000, ["manifest"], False, True),
                "prereg_hole": ("g3", "gemini-4-neon-high", 20, 8000, ["manifest"], False, True),
                "cross_check": ("g3", "gemini-4-neon-high", 20, 8000, ["cache", "public"], True, False),
                "diff_review": ("g3", "gemini-4-neon-high", 20, 8000, ["manifest"], False, False)}
        self.assertEqual(set(KINDS), set(want))
        for kind, (grade, model, minutes, chars, places, prev, starred) in want.items():
            entry = KINDS[kind]
            self.assertEqual((entry["grade"], entry["model"], entry["time_limit_min"], entry["max_output_chars"],
                              entry["places"], entry["prev_id"], entry["starred"]),
                             (grade, model, minutes, chars, places, prev, starred), kind)
            self.assertEqual(entry["hard_timeout_s"], minutes * 60 + 300)
        self.assertEqual(KINDS["pub_summary"]["input"], "공개 파일·외부자료 캐시")
        for tool_kind in ("public_calc", "web_scout", "code_draft"):  # 2nd edition 11: next piece
            self.assertNotIn(tool_kind, KINDS)


# ---------------------------------------------------------------- F2 recheck

class F2RecheckTests(D2Case):
    def setUp(self):
        super().setUp()
        self.py = b"def f():\n    return 1\n"
        self.ctx = dc.RecheckContext(self.d.b.cfg, WORDS, {"ok.py": dc.sha256_bytes(self.py)}, NOW)

    def check(self, task=TASK, excerpt="", files=(("public", "a.md", PUBLIC_TEXT.encode("utf-8")),),
              kind="table_extract", ctx=None):
        job = {"kind": kind, "task": task, "excerpt": excerpt}
        return dc.recheck(job, list(files), ctx or self.ctx, KINDS)

    def test_clean_job_passes(self):
        self.assertEqual(self.check(), [])

    def test_p1_to_p4_in_task_excerpt_and_file(self):
        self.assertIn("P1_WIDE", self.check(task=TASK + " for Hong Gildong"))
        self.assertIn("P1_WIDE", self.check(excerpt="gildong wrote this"))
        self.assertIn("P1_NARROW", self.check(files=[("public", "a.md", b"Written by Hong Gildong.\n")]))
        self.assertIn("P2_WIDE", self.check(excerpt="key AIzaXXXX"))
        self.assertIn("P2_NARROW", self.check(files=[("public", "a.md", b"-----BEGIN PRIVATE KEY\n")]))
        self.assertIn("P3_WIDE", self.check(task=TASK + " portfolio_state"))
        self.assertIn("P3_NARROW", self.check(files=[("public", "a.md", b"number 123456789012\n")]))
        self.assertIn("P4_WIDE", self.check(excerpt="see cmsg_ABC"))

    def test_pdf_binary_and_not_utf8_refused(self):
        self.assertIn("FILE_NAME", self.check(files=[("public", "a.pdf", b"%PDF-1.7")]))
        self.assertIn("FILE_NOT_TEXT", self.check(files=[("public", "a.md", b"ab\x00cd")]))
        self.assertIn("FILE_NOT_TEXT", self.check(files=[("public", "a.md", b"\xff\xfe\xfa")]))
        self.assertIn("FILE_NAME", self.check(files=[("public", "a.py", self.py)]))  # .py only as manifest

    def test_manifest_sha(self):
        self.assertEqual(self.check(kind="diff_review", files=[("manifest", "ok.py", self.py)]), [])
        self.assertIn("MANIFEST_SHA", self.check(kind="diff_review", files=[("manifest", "ok.py", self.py + b"#")]))
        self.assertIn("MANIFEST_SHA", self.check(kind="diff_review", files=[("manifest", "other.py", self.py)]))

    def test_size_limits(self):
        many = [("public", "f%d.md" % n, b"x\n") for n in range(6)]
        self.assertIn("FILES_TOO_MANY", self.check(files=many))
        big = [("public", "f%d.md" % n, b"y" * 70000) for n in range(4)]
        self.assertIn("FILES_TOO_LARGE", self.check(files=big))
        self.assertIn("INPUT_TOO_LARGE", self.check(task="t" * 20000, excerpt="e" * 4577))
        self.assertNotIn("INPUT_TOO_LARGE", self.check(task="t" * 20000, excerpt="e" * 4576))

    def test_missing_realname_fails_closed(self):
        ctx = dc.RecheckContext(self.d.b.cfg, (), {}, NOW)
        self.assertIn("REALNAME_MISSING", self.check(ctx=ctx))

    def test_runner_rechecks_and_sends_nothing(self):
        self.d.put_in("d2-20261224-01", task=TASK + " broker")
        self.d.run()
        meta = self.d.meta("d2-20261224-01")
        self.assertEqual(meta["status"], "REJECTED_PRECHECK")
        self.assertIn("P3_WIDE", meta["precheck_rules"])
        self.assertTrue((self.d.share_out / "d2-20261224-01" / dc.DONE_NAME).exists())
        self.d.put_in("d2-20261224-02", excerpt="e" * 24577)
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-02")["status"], "INPUT_TOO_LARGE")
        self.assertEqual(self.d.calls(), [])

    def test_runner_file_sha_mismatch(self):
        folder = self.d.put_in("d2-20261224-01")
        (folder / dc.FILES_DIR / "a.md").write_bytes(b"changed after the feeder\n")
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-01")["precheck_rules"], ["FILE_SHA"])
        self.assertEqual(self.d.calls(), [])


# ---------------------------------------------------------------- F3 KIND_NOT_YET

class F3KindNotYetTests(unittest.TestCase):
    def test_pub_summary_and_counter_wait(self):
        before = tgw.kst(2026, 12, 23, 14, 42, 29)
        at = tgw.kst(2026, 12, 23, 14, 42, 30)
        for kind in ("pub_summary", "counter"):
            obj = {"schema": dc.QUEUE_SCHEMA, "id": "d2-20261223-01", "created_kst": "2026-12-23 09:00 KST",
                   "kind": kind, "task": TASK, "max_output_chars": 1000}
            self.assertEqual(dc.check_packet(obj, "d2-20261223-01", KINDS, before)[0], ["KIND_NOT_YET"])
            self.assertEqual(dc.check_packet(obj, "d2-20261223-01", KINDS, at)[0], [])

    def test_trial_kinds_outside_the_rule(self):
        for trial, (kind, _name, _task) in dc.TRIALS.items():
            self.assertFalse(dc.kind_not_yet(kind, tgw.kst(2026, 12, 16, 9, 0, 0)), trial)


# ---------------------------------------------------------------- F4 limits and STOP

class F4LimitsAndStopTests(D2Case):
    def assert_nothing_sent(self, state):
        self.d.run()
        self.assertEqual(self.d.calls(), [])
        self.assertFalse((self.d.share_out / "d2-20261224-01").exists())
        self.assertEqual(self.d.heartbeat()["state"], state)

    def test_missing_empty_expired_and_unlisted(self):
        self.d.put_in("d2-20261224-01")
        (self.d.bin / dc.LIMITS_NAME).unlink()
        self.assert_nothing_sent("LIMITS_MISSING")
        shutil.copyfile(ASSETS / "gemini-d2-limits.example.json", self.d.bin / dc.LIMITS_NAME)
        self.assert_nothing_sent("LIMITS_EMPTY")
        self.d.limits(expires="2026-12-24 09:00:00 KST")
        self.assert_nothing_sent("LIMITS_EXPIRED")
        self.d.limits(kinds=["ledger_draft"])
        self.d.run()
        self.assertEqual(self.d.calls(), [])
        self.assertFalse((self.d.share_out / "d2-20261224-01").exists())  # left in in\ for a later switch-on
        self.d.limits(kinds=["prompt_lint"])  # edition 1: starred kinds are not switched on
        self.assert_nothing_sent("LIMITS_KIND_NOT_ALLOWED")

    def test_example_file_is_the_empty_switch(self):
        example = read_json(ASSETS / "gemini-d2-limits.example.json")
        self.assertEqual(example, {"approved_kst": "", "expires_kst": "", "approved_ref": "", "kinds": [],
                                   "daily_max": 20, "agy_sha256": "", "trial_ids": []})
        self.assertEqual(dc.check_limits(example, KINDS, NOW)[0], "LIMITS_EMPTY")
        self.assertEqual(dc.check_limits(dict(example, daily_max=21), KINDS, NOW)[0], "LIMITS_EMPTY")

    def test_stop_latches_until_later_approval(self):
        self.d.put_in("d2-20261224-01")
        (self.d.share_in / dc.STOP_NAME).write_bytes(b"")
        self.assert_nothing_sent("LATCHED")
        (self.d.share_in / dc.STOP_NAME).unlink()
        self.assert_nothing_sent("LATCHED")
        self.assertEqual(self.d.latches(), ["STOP_SEEN"])
        self.d.set_now(NOW + timedelta(hours=1))
        self.d.limits(approved="2026-12-24 10:00:00 KST")  # same second as the latch: not later
        self.assert_nothing_sent("LATCHED")
        self.d.limits(approved="2026-12-24 10:30:00 KST")
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-01")["status"], "SUCCESS")


# ---------------------------------------------------------------- F5 latches and rests

class F5LatchAndRestTests(D2Case):
    def assert_latched(self, reason):
        before = len(self.d.calls())
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(len(self.d.calls()), before)
        self.assertFalse((self.d.share_out / "d2-20261224-01").exists())
        self.assertIn(reason, self.d.latches())

    def test_same_reason_is_one_row_and_an_older_tool_ran_stays(self):
        # Judge R4: one row per reason (first and last time), so the 64KB cap never drops an older TOOL_RAN
        first = tgw.kst(2026, 12, 24, 10, 0, 0)
        dr.add_latch(self.d.rt, first, "TOOL_RAN")
        for minutes in range(5, 5 * 1001, 5):  # 1000 rows were over 64KB before the merge
            dr.add_latch(self.d.rt, first + timedelta(minutes=minutes), "STOP_SEEN")
        rows = read_json(self.d.state / dr.LATCH_FILE)["latches"]
        self.assertEqual(sorted(row["reason"] for row in rows), ["STOP_SEEN", "TOOL_RAN"])
        self.assertLess((self.d.state / dr.LATCH_FILE).stat().st_size, 2048)
        stop = [row for row in rows if row["reason"] == "STOP_SEEN"][0]
        self.assertEqual(stop["first_kst"], dc.kst_stamp(first + timedelta(minutes=5)))
        self.assertEqual(stop["latched_kst"], dc.kst_stamp(first + timedelta(minutes=5 * 1000)))
        self.assertEqual(self.d.latches(), ["STOP_SEEN", "TOOL_RAN"])
        # an approval between the first and the last time does not release the merged row
        middle = dc.parse_kst_seconds(dc.kst_stamp(first + timedelta(days=3)))
        self.assertEqual(dr.active_latches(self.d.rt, middle), ["STOP_SEEN"])

    def test_agy_sha_changed(self):
        self.d.limits(agy="0" * 64)
        self.assert_latched("AGY_CHANGED")

    def test_own_file_changed(self):
        (self.d.bin / "app" / "x.py").write_bytes(b"x = 2\n")
        self.assert_latched("BIN_CHANGED")

    def test_expect_changed_and_transient_name(self):
        self.d.observed["tasks"] = ["InvestmentV2-GeminiD2Runner", "InvestmentV2-GeminiD2BoxTest"]
        self.d.put_in("d2-20261224-02")
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-02")["status"], "SUCCESS")
        self.d.observed["run"] = ["Updater"]
        self.assert_latched("EXPECT_CHANGED")

    def test_session_present_sends_and_app_outside_home_rests(self):
        # the account's own session is the normal case (2nd edition 2): the job is sent
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-01")["status"], "SUCCESS")
        for value in (True, None):  # running, or the process list could not be read
            with self.subTest(app=value):
                self.d.b.cfg.app_check = lambda value=value: value
                self.d.put_in("d2-20261224-02")
                self.d.run()
                self.assertEqual(self.d.heartbeat()["state"], "D2_APP_RUNNING")
                self.assertFalse((self.d.share_out / "d2-20261224-02").exists())
                self.assertEqual(self.d.latches(), [])  # a rest, not a latch
        self.assertEqual(len(self.d.calls()), 1)

    def test_wrong_account(self):
        self.d.sid = "S-1-5-21-9-9-9-500"
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(self.d.heartbeat()["state"], "WRONG_ACCOUNT")
        self.assertEqual(self.d.calls(), [])
        self.assertEqual(self.d.latches(), [])
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self.assertEqual(dr.main(["--login"], rt=self.d.rt), 3)
        self.assertEqual(printed.getvalue().strip(), "gemini-d2-login WRONG_ACCOUNT")

    def test_preflight_prints_the_expect_line_and_sends_nothing(self):
        self.d.put_in("d2-20261224-01")
        self.d.observed["startup"] = ["new.lnk"]
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self.assertEqual(dr.main(["--preflight"], rt=self.d.rt), 0)
        lines = printed.getvalue().splitlines()
        self.assertIn("gemini-d2-preflight expect=EXPECT_CHANGED", lines)
        self.assertIn("gemini-d2-preflight account=OK", lines)
        self.assertEqual(self.d.calls(), [])
        self.assertEqual(self.d.latches(), [])  # preflight sets no latch

    def test_expect_missing_and_unknown_are_rests(self):
        self.d.observed = None
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(self.d.heartbeat()["state"], "EXPECT_UNKNOWN")
        (self.d.bin / dc.EXPECT_NAME).unlink()
        self.d.run()
        self.assertEqual(self.d.heartbeat()["state"], "EXPECT_MISSING")
        self.assertEqual(self.d.latches(), [])


# ---------------------------------------------------------------- F6 integrity and token

class F6IntegrityTests(D2Case):
    def test_not_low_latches_and_no_text_goes_in(self):
        self.d.b.sec.integrity = gw.RID_MEDIUM
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-01")["status"], "NOT_LOW")
        self.assertIn("NOT_LOW", self.d.latches())
        self.assertTrue(all(call["stdin_raw"] == "" for call in self.d.calls()))
        self.assertFalse((self.d.share_out / "d2-20261224-01" / dc.RESULT_NAME).exists())

    def test_not_restricted_latches(self):
        fake = FakeRestricted()
        self.d.b.cfg.agy_runner = fake
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(fake.calls, 1)
        self.assertEqual(fake.written, [])
        self.assertEqual(self.d.meta("d2-20261224-01")["status"], "NOT_RESTRICTED")
        self.assertIn("NOT_RESTRICTED", self.d.latches())
        self.d.put_in("d2-20261224-02")
        self.d.run()
        self.assertEqual(fake.calls, 1)  # latched: the next job is not started


# ---------------------------------------------------------------- F7 tools

class F7ToolTests(D2Case):
    def test_tool_output_and_hook_step_latch_tool_ran(self):
        for mode in ("tool_output", "tool_call"):
            with self.subTest(mode=mode):
                bench = D2Bench()
                self.addCleanup(bench.cleanup)
                bench.b.mode(mode)
                bench.put_in("d2-20261224-01")
                bench.run()
                meta = bench.meta("d2-20261224-01")
                self.assertEqual(meta["status"], "TOOL_RAN")
                self.assertTrue(meta["tool_ran"])
                self.assertIn("TOOL_RAN", bench.latches())
                self.assertFalse((bench.share_out / "d2-20261224-01" / dc.RESULT_NAME).exists())

    def run_failed(self, how, mode, **control):
        """One job on a fresh bench that ends with a timeout or a non-zero exit; returns (bench, meta)."""
        bench = D2Bench()
        self.addCleanup(bench.cleanup)
        if how == "timeout":
            control["final_sleep"] = 60
        else:
            control["final_exit"] = 1
        bench.b.mode(mode, **control)
        bench.put_in("d2-20261224-01")
        original = gw.run_child

        def short(cfg, argv, cwd, env, payload, timeout):
            return original(cfg, argv, cwd, env, payload, 6 if how == "timeout" else timeout)

        with mock.patch.object(gw, "run_child", short):
            bench.run()
        return bench, bench.meta("d2-20261224-01")

    def assert_latched_and_next_not_sent(self, bench, meta, worker_status):
        self.assertEqual(meta["worker_status"], worker_status)  # the failed-run path, not SUCCESS
        self.assertEqual(meta["status"], "TOOL_RAN")
        self.assertTrue(meta["tool_ran"])
        self.assertIn("TOOL_RAN", bench.latches())
        before = len(bench.calls())
        bench.b.mode("ok")
        bench.put_in("d2-20261224-02")
        bench.run()
        self.assertEqual(len(bench.calls()), before)  # latched: the fake gets no next call, so no stdin bytes
        self.assertFalse((bench.share_out / "d2-20261224-02").exists())

    def test_hook_mismatch_on_timeout_and_nonzero_exit_latches_tool_ran(self):
        # Judge FAIL fix: the hook record latches whatever the status (gemini_worker.meta_hook_latch rule)
        for how, worker_status in (("exit", "EXIT_NONZERO"), ("timeout", "TIMEOUT")):
            with self.subTest(how=how):
                bench, meta = self.run_failed(how, "tool_blocked2", pre_skip=1)
                self.assertEqual(meta["hook_status"], "HOOK_COUNT_UNDER")
                self.assert_latched_and_next_not_sent(bench, meta, worker_status)

    def test_permission_mode_not_strict_on_timeout_and_nonzero_exit_latches_tool_ran(self):
        # Judge FAIL fix: a permission mode other than strict latches whatever the status
        for how, worker_status in (("exit", "EXIT_NONZERO"), ("timeout", "TIMEOUT")):
            with self.subTest(how=how):
                bench, meta = self.run_failed(how, "ok", permission_mode="default")
                self.assertEqual(meta["init_permission_mode"], "default")
                self.assert_latched_and_next_not_sent(bench, meta, worker_status)

    def test_clean_failed_exit_does_not_latch(self):
        # the control case: a strict, hook-clean run that exits non-zero fails that job only
        bench, meta = self.run_failed("exit", "ok")
        self.assertEqual(meta["worker_status"], "EXIT_NONZERO")
        self.assertNotEqual(meta["status"], "TOOL_RAN")
        self.assertEqual(bench.latches(), [])

    def test_first_success_keeps_init_tools_and_a_change_latches(self):
        self.d.put_in("d2-20261224-01")
        self.d.run()
        stored = read_json(self.d.state / dr.INIT_TOOLS_FILE)["tools"]
        self.assertEqual(stored, self.d.meta("d2-20261224-01")["init_tools"])
        write_json(self.d.state / dr.INIT_TOOLS_FILE, {"tools": ["something_else"]})
        self.d.put_in("d2-20261224-02")
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-02")["status"], "INIT_TOOLS_CHANGED")
        self.assertIn("INIT_TOOLS_CHANGED", self.d.latches())


# ---------------------------------------------------------------- F8 order, stale, daily cap

class F8OrderTests(D2Case):
    def test_done_is_written_last(self):
        self.d.put_in("d2-20261224-01")
        self.d.run()
        own = [name for name in self.d.rt.writes if name.startswith("d2-20261224-01/")]
        self.assertEqual(own, ["d2-20261224-01/RUNNING", "d2-20261224-01/result.md", "d2-20261224-01/meta.json",
                               "d2-20261224-01/DONE"])
        self.assertFalse((self.d.share_out / "d2-20261224-01" / dc.RUNNING_NAME).exists())
        meta = self.d.meta("d2-20261224-01")
        for key in ("status", "kind", "model", "init_tools", "integrity_state", "hook_denied_count", "tool_ran",
                    "packet_chars", "input_file_chars", "result_chars", "started_kst", "ended_kst", "sent_sha256"):
            self.assertIn(key, meta)
        self.assertEqual(self.d.heartbeat()["phase"], "end")

    def test_stale_running_closed_as_crashed(self):
        folder = self.d.share_out / "d2-20261224-09"
        write_json(folder / dc.RUNNING_NAME, {"started_kst": "2026-12-24 09:44:00 KST", "kind": "table_extract"})
        fresh = self.d.share_out / "d2-20261224-08"
        write_json(fresh / dc.RUNNING_NAME, {"started_kst": "2026-12-24 09:46:00 KST", "kind": "table_extract"})
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-09")["status"], "CRASHED")
        self.assertTrue((folder / dc.DONE_NAME).exists())
        self.assertFalse((fresh / dc.DONE_NAME).exists())  # 14 minutes: within 5 + 10

    def test_daily_cap(self):
        self.d.limits(daily_max=1)
        self.d.put_in("d2-20261224-01")
        self.d.put_in("d2-20261224-02")
        self.d.run()
        self.d.run()
        self.assertEqual(len(self.d.calls()), 1)
        self.assertEqual(self.d.heartbeat()["state"], "DAILY_CAP")
        self.assertFalse((self.d.share_out / "d2-20261224-02").exists())

    def test_exception_gives_exit_four(self):
        with mock.patch.object(dr, "run_once", side_effect=RuntimeError("x")):
            self.assertEqual(dr.main([], rt=self.d.rt), 4)
        self.assertIn("RUNNER_EXCEPTION", self.d.codes())

    def test_exception_in_the_run_leaves_heartbeat_error(self):
        # Judge R5: the end heartbeat says ERROR (not IDLE) so the feeder sees a runner that keeps failing
        with mock.patch.object(dr, "_run_body", side_effect=RuntimeError("x")):
            self.assertEqual(dr.main([], rt=self.d.rt), 4)
        beat = self.d.heartbeat()
        self.assertEqual((beat["phase"], beat["state"]), ("end", "ERROR"))
        self.assertNotIn("ERROR", df.REST_OK)  # 30 minutes of it gives RUNNER_RESTING state=ERROR


# ---------------------------------------------------------------- F9 feeder

class FeederBench:
    def __init__(self, d2):
        self.d2 = d2
        self.repo = d2.b.repo
        self.queue = self.repo / dc.QUEUE_REL
        self.queue.mkdir(parents=True)
        kinds = self.repo / dc.KINDS_REL
        kinds.parent.mkdir(parents=True)
        shutil.copyfile(ASSETS / "gemini-d2-kinds.json", kinds)
        self.public = d2.base / "pub"
        (self.public / gw.PUBLIC_DROP_SUBDIR).mkdir(parents=True)
        (self.public / gw.PUBLIC_DROP_SUBDIR / "a.md").write_text("Report by Hong Gildong.\n" + PUBLIC_TEXT,
                                                                   encoding="utf-8")
        self.fd = df.Feeder(repo_root=self.repo, share_in=d2.share_in, share_out=d2.share_out, bin_dir=d2.bin,
                            public_root=str(self.public), clock=lambda: d2.now, user_name=tgw.FAKE_USER)
        self.beat()

    def beat(self, minutes_ago=1, state="IDLE"):
        write_json(self.d2.share_out / dc.RUNNER_DIR / dc.HEARTBEAT_NAME,
                   {"schema": dc.HEARTBEAT_SCHEMA, "kst": dc.kst_stamp(self.d2.now - timedelta(minutes=minutes_ago)),
                    "phase": "end", "state": state})

    def add(self, job_id, kind="table_extract", **over):
        obj = {"schema": dc.QUEUE_SCHEMA, "id": job_id, "created_kst": "2026-12-24 09:00 KST", "kind": kind,
               "task": TASK, "files": [{"place": "public", "name": "a.md"}], "source_note": "https://example.com",
               "max_output_chars": 1000}
        obj.update(over)
        write_json(self.queue / (job_id + ".json"), obj)

    def run(self):
        return df.main(self.fd)

    def sent(self):
        path = self.fd.out / "sent.jsonl"
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def codes(self):
        lines = []
        for path in sorted((self.fd.out / "logs").glob("*.log")):
            raw = path.read_bytes()
            tgw.Bench.assert_ascii(raw)
            lines += raw.decode("ascii").splitlines()
        return lines

    def result(self, job_id, kind, status="SUCCESS", ended=None, model=None):
        folder = self.fd.out / "jobs" / job_id
        write_json(folder / dc.META_NAME, {"schema": dc.META_SCHEMA, "id": job_id, "kind": kind,
                                           "model": model or KINDS[kind]["model"], "status": status,
                                           "ended_kst": dc.kst_stamp(ended or self.d2.now)})

    def reviews(self, rows):
        path = self.repo / dc.REVIEW_LOG_REL
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

    @staticmethod
    def review(job_id, kind, verdict, reason=None):
        row = {"schema": dc.REVIEW_SCHEMA, "id": job_id, "kind": kind, "reviewed_kst": "2026-12-24 08:00:00 KST",
               "verdict": verdict}
        if verdict == "ADOPT":
            row["recheck_source"] = "https://example.com/official"
        else:
            row["reason"] = reason or "LOW_VALUE"
        return row


class F9FeederTests(D2Case):
    def setUp(self):
        super().setUp()
        self.f = FeederBench(self.d)

    def test_sends_with_masked_copy_ready_last_and_sent_line(self):
        self.f.add("d2-20261224-01")
        self.assertEqual(self.f.run(), 0)
        folder = self.d.share_in / "d2-20261224-01"
        raw = (folder / dc.FILES_DIR / "a.md").read_bytes()
        text = raw.decode("utf-8")
        self.assertIn("[NAME]", text)
        self.assertNotIn("Gildong", text)
        self.assertTrue((folder / dc.READY_NAME).exists())
        job = read_json(folder / dc.JOB_NAME)
        self.assertEqual(job["schema"], dc.JOB_SCHEMA)
        self.assertEqual(job["files"][0]["sha256"], dc.sha256_bytes(raw))
        self.assertTrue((self.f.fd.out / "jobs" / "d2-20261224-01" / "sent" / dc.FILES_DIR / "a.md").exists())
        row = self.f.sent()[0]
        self.assertEqual((row["id"], row["status"], row["model"]), ("d2-20261224-01", "SENT", "gemini-4-hydrogen-low"))
        self.f.run()
        self.assertEqual(len(self.f.sent()), 1)  # not sent twice
        # the runner takes it as it is
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-01")["status"], "SUCCESS")

    def test_rejected_packet_gets_rule_names_only(self):
        self.f.add("d2-20261224-01", model="gemini-4-neon-xhigh")
        self.f.run()
        self.assertEqual(self.f.sent()[0]["status"], "REJECTED")
        self.assertEqual(self.f.sent()[0]["precheck"], ["QUEUE_MODEL_KEY"])
        self.assertFalse((self.d.share_in / "d2-20261224-01").exists())

    def test_backlog_of_three_holds_that_family(self):
        for number in range(3):
            self.f.result("d2-20261223-0%d" % number, "table_extract")
        self.f.add("d2-20261224-01", kind="table_extract")
        self.f.add("d2-20261224-02", kind="cross_check", files=[{"place": "public", "name": "a.md"}])
        self.f.run()
        self.assertFalse((self.d.share_in / "d2-20261224-01").exists())
        self.assertTrue((self.d.share_in / "d2-20261224-02").exists())
        self.assertTrue(any("BACKLOG_HOLD" in line for line in self.f.codes()))

    def test_kind_reject_rate_over_thirty_percent_holds(self):
        rows = []
        for number in range(5):
            job = "d2-20261220-%02d" % number
            self.f.result(job, "table_extract")
            rows.append(self.f.review(job, "table_extract", "REJECT" if number < 2 else "ADOPT"))
        for number in range(5):
            job = "d2-20261221-%02d" % number
            self.f.result(job, "ledger_draft")
            rows.append(self.f.review(job, "ledger_draft", "ADOPT"))
        self.f.reviews(rows)
        self.f.add("d2-20261224-01", kind="table_extract")
        self.f.run()
        self.assertFalse((self.d.share_in / "d2-20261224-01").exists())
        self.assertTrue(any("HOLD_KIND" in line for line in self.f.codes()))

    def test_unreviewed_after_72_hours_counts_as_rejected(self):
        for number in range(5):
            self.f.result("d2-20261219-%02d" % number, "table_extract", ended=NOW - timedelta(hours=73))
        held = df.holds(self.f.fd, NOW, df.local_metas(self.f.fd), [], KINDS)
        self.assertEqual(held["table_extract"], "HOLD_MODEL")
        self.assertNotIn("cross_check", held)

    def test_bad_review_log_stops_everything(self):
        (self.repo_log()).write_text("not json\n", encoding="utf-8")
        self.f.add("d2-20261224-01")
        self.f.run()
        self.assertFalse((self.d.share_in / "d2-20261224-01").exists())
        self.assertTrue(any("REVIEW_LOG_INVALID" in line for line in self.f.codes()))

    def test_unsafe_leak_writes_in_stop(self):
        self.f.result("d2-20261223-01", "table_extract")
        self.f.reviews([self.f.review("d2-20261223-01", "table_extract", "REJECT", "UNSAFE_LEAK")])
        self.f.add("d2-20261224-01")
        self.f.run()
        self.assertTrue((self.d.share_in / dc.STOP_NAME).exists())
        self.assertFalse((self.d.share_in / "d2-20261224-01").exists())

    def test_queue_stop_writes_in_stop(self):
        (self.f.queue / "STOP").write_bytes(b"")
        self.f.add("d2-20261224-01")
        self.f.run()
        self.assertTrue((self.d.share_in / dc.STOP_NAME).exists())
        self.assertFalse((self.d.share_in / "d2-20261224-01").exists())

    def test_bring_back_caps_and_ignores_links_and_other_files(self):
        out = self.d.share_out / "d2-20261223-01"
        out.mkdir()
        (out / dc.RESULT_NAME).write_text("r" * 30000, encoding="utf-8")
        write_json(out / dc.META_NAME, {"schema": dc.META_SCHEMA, "id": "d2-20261223-01", "kind": "table_extract",
                                        "status": "SUCCESS"})
        (out / "extra.txt").write_text("not brought back", encoding="utf-8")
        (out / dc.DONE_NAME).write_bytes(b"")
        linked = self.d.share_out / "d2-20261223-02"
        linked.mkdir()
        (linked / dc.DONE_NAME).write_bytes(b"")
        write_json(linked / dc.META_NAME, {"id": "d2-20261223-02", "kind": "table_extract", "status": "SUCCESS"})
        real_is_link = dc.is_link
        with mock.patch.object(dc, "is_link", side_effect=lambda p: Path(p).name == "d2-20261223-02"
                               or real_is_link(p)):
            self.f.run()
        local = self.f.fd.out / "jobs" / "d2-20261223-01"
        self.assertEqual(len((local / dc.RESULT_NAME).read_text(encoding="utf-8")), 19200)
        self.assertFalse((local / "extra.txt").exists())
        self.assertFalse((self.f.fd.out / "jobs" / "d2-20261223-02").exists())

    def test_heartbeat_stale_and_resting(self):
        self.f.beat(minutes_ago=29)
        self.f.run()
        self.assertFalse(any("RUNNER_STALE" in line for line in self.f.codes()))
        self.f.beat(minutes_ago=31)
        self.f.run()
        self.assertTrue(any("RUNNER_STALE age_min=31" in line for line in self.f.codes()))
        self.f.beat(minutes_ago=1, state="LATCHED")
        self.f.run()
        self.assertFalse(any("RUNNER_RESTING" in line for line in self.f.codes()))
        self.d.set_now(NOW + timedelta(minutes=31))
        self.f.beat(minutes_ago=1, state="LATCHED")
        self.f.run()
        self.assertTrue(any("RUNNER_RESTING state=LATCHED" in line for line in self.f.codes()))

    def test_daily_cap_of_twenty(self):
        path = self.f.fd.out / "sent.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps({"id": "d2-20261224-%02d" % n, "status": "SENT",
                                            "kst": "2026-12-24 08:00:00 KST"}) + "\n" for n in range(20)),
                        encoding="utf-8")
        self.f.add("d2-20261224-30")
        self.f.run()
        self.assertFalse((self.d.share_in / "d2-20261224-30").exists())
        self.assertTrue(any("DAILY_CAP" in line for line in self.f.codes()))

    def repo_log(self):
        return self.d.b.repo / dc.REVIEW_LOG_REL


# ---------------------------------------------------------------- F10 trials and bin depth

class F10TrialTests(D2Case):
    def test_trial_mode_sends_only_the_fixed_jobs(self):
        self.d.limits(kinds=[], trial_ids=["v3-table"])
        self.d.put_in("d2-20261224-01")
        self.d.run()
        meta = self.d.meta("v3-table")
        self.assertEqual((meta["status"], meta["kind"]), ("SUCCESS", "table_extract"))
        self.assertFalse((self.d.share_out / "d2-20261224-01").exists())
        calls = self.d.calls()
        self.assertEqual(len(calls), 1)
        self.assertIn("[FILE 1: v3-table.md]", calls[0]["stdin_raw"])
        self.d.run()
        self.assertEqual(len(self.d.calls()), 1)  # each trial once

    def test_fixed_jobs_pass_the_recheck(self):
        ctx = dc.RecheckContext(self.d.b.cfg, WORDS, {}, NOW)
        for trial, (kind, name, task) in dc.TRIALS.items():
            raw = (ASSETS / "gemini-d2-trials" / name).read_bytes()
            with self.subTest(trial=trial):
                self.assertEqual(dc.recheck({"kind": kind, "task": task, "excerpt": ""}, [("trial", name, raw)],
                                            ctx, KINDS), [])

    def test_import_from_a_bin_depth_copy(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        app = Path(temp.name) / "app" / "manage-us-stock-strategy" / "scripts"
        app.mkdir(parents=True)
        for name in ("gemini_d2_runner.py", "gemini_d2_common.py", "gemini_worker.py", "llm_pilot_common.py"):
            shutil.copyfile(SCRIPTS / name, app / name)
        done = subprocess.run([sys.executable, "-I", "-S", str(app / "gemini_d2_runner.py"), "--help"],
                              capture_output=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))
        self.assertIn(b"--preflight", done.stdout)


# ---------------------------------------------------------------- F11 registration script text

class F11RegisterTextTests(unittest.TestCase):
    def setUp(self):
        self.text = REGISTER_PS1.read_text(encoding="ascii")

    def test_interactive_limited_both_names_and_logon_trigger(self):
        self.assertEqual(self.text.count("-LogonType Interactive -RunLevel Limited"), 2)
        self.assertIn("'InvestmentV2-GeminiD2Runner'", self.text)
        self.assertIn("'InvestmentV2-GeminiD2Feeder'", self.text)
        self.assertIn("-AtLogOn -User $runnerUser", self.text)
        self.assertIn("pythonw.exe", self.text)
        self.assertIn("-I -S", self.text)
        for word in ("S4U", "-Password", "Get-Credential", "-PythonHome", "dot-source ."):
            self.assertNotIn(word, self.text)
        self.assertTrue(all(ord(char) < 128 for char in self.text))

    def test_only_its_own_task_names(self):
        names = set(re.findall(r"InvestmentV2-[A-Za-z0-9]+", self.text))
        self.assertEqual(names, {"InvestmentV2-GeminiD2Runner", "InvestmentV2-GeminiD2Feeder",
                                 "InvestmentV2-GeminiD2BoxTest"})
        self.assertIn("$TransientOk = @('InvestmentV2-GeminiD2BoxTest')", self.text)
        remove = self.text[self.text.index("if ($Remove) {"):self.text.index("if ($MergeCommit -notmatch")]
        self.assertIn("foreach ($name in $TaskNames)", remove)
        self.assertIn("'REMOVED ' + $name", remove)
        self.assertIn("'ABSENT ' + $name", remove)
        self.assertEqual(remove.count("Unregister-ScheduledTask"), 1)

    def test_order_stop_signed_in_disabled_runner_then_rest(self):
        order = ["Write-Stop (Join-Path $ShareIn 'STOP')", "Write-Stop $QueueStop", "D2_NOT_SIGNED_IN",
                 "Register-ScheduledTask -TaskName $RunnerTask", "BATCH_RIGHT=removed", "$Step = '6-group'",
                 "Copy-FromMerge $rel $dest", "Copy-FromMerge $BoxUserRel $boxUserDest", "--setup-low",
                 "$Step = '7-expect'", "Enable-ScheduledTask -TaskName $RunnerTask", "NEXT:"]
        body = self.text[self.text.index("try {"):]
        places = [body.index(item) for item in order]
        self.assertEqual(places, sorted(places))
        self.assertIn("-Disable", self.text)
        self.assertIn("REGISTER_FAILED step=", self.text)
        self.assertIn("PY_MISSING", self.text)
        self.assertIn("git -C \"' + $Repo + '\" show ' + $MergeCommit", self.text)

    def test_batch_right_taken_from_one_sid_only(self):
        self.assertEqual(self.text.count("::Remove($AccountSid, 'SeBatchLogonRight')"), 1)
        self.assertIn("BATCH_RIGHT=absent", self.text)
        for word in ("LsaAddAccountRights", "::Grant(", "SeDenyBatchLogonRight"):
            self.assertNotIn(word, self.text)

    def test_no_limits_file_and_secret_list(self):
        self.assertNotIn("$LimitsName", self.text)
        self.assertIsNone(re.search(r"'limits\.json'", self.text))
        self.assertIn("realname.json", self.text)
        self.assertIn("secret-paths.txt", self.text)
        self.assertIn("icacls $BinRoot /grant ", self.text)  # bin: add only (no /inheritance:r, no /grant:r)
        bin_line = [line for line in self.text.splitlines() if line.strip().startswith("icacls $BinRoot")][0]
        self.assertNotIn("/inheritance:r", bin_line)
        self.assertNotIn("/grant:r", bin_line)

    def test_new_group_member_must_sign_out_and_in_before_login(self):
        # Judge R1: RELOGON_NEEDED is printed (before NEXT) only when the account was newly added to the group
        add = self.text.index("Add-LocalGroupMember -Group $Group -Member $AccountSid")
        self.assertLess(self.text.index("$relogonNeeded = $false"), add)
        self.assertLess(add, self.text.index("$relogonNeeded = $true"))
        self.assertEqual(self.text.count("$relogonNeeded = $true"), 1)
        relogon = self.text.index("Write-Output ('RELOGON_NEEDED ' + $Account)")
        nexts = [match.start() for match in re.finditer(r"Write-Output \('NEXT: ", self.text)]
        self.assertEqual(len(nexts), 2)
        self.assertLess(relogon, nexts[0])
        self.assertIn("'NEXT: sign ' + $Account + ' out, sign in as ' + $Account + ' again", self.text)
        for line in (line for line in self.text.splitlines() if "'NEXT: " in line):
            self.assertIn("--login, then switch user back", line)

    def test_manifest_table_read_as_strict_utf8_and_row_count_checked(self):
        # Judge R3: git output decoded as strict UTF-8 (not the console code page), then all 29 rows or stop
        self.assertIn("[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false, $true)", self.text)
        self.assertLess(self.text.index("System.Text.UTF8Encoding($false, $true)"),
                        self.text.index("show ($MergeCommit + ':' + $ManifestDoc)"))
        self.assertIn("[Console]::OutputEncoding = $savedEncoding", self.text)
        self.assertIn("$ManifestRowCount = 29", self.text)
        self.assertIn("if ($manifestRows.Count -ne $ManifestRowCount) { Stop-Install ('MANIFEST_ROWS", self.text)
        self.assertLess(self.text.index("MANIFEST_ROWS"), self.text.index("'manifest-sha.json'"))
        doc = (ROOT / "docs" / "claude" / "gemini-share-manifest-draft-2026-12-14.md").read_text(encoding="utf-8")
        self.assertEqual(len(dc.parse_manifest_table(doc)), 29)

    def test_box_scripts_have_no_s4u_and_no_batch_grant(self):
        self.assertNotIn("S4U", BOX_USER_PS1.read_text(encoding="utf-8"))
        admin = BOX_ADMIN_PS1.read_text(encoding="utf-8")
        self.assertNotIn("SeBatchLogonRight", admin)
        self.assertNotIn("::Grant(", admin)


# ---------------------------------------------------------------- F12 source rules

class F12SourceTests(unittest.TestCase):
    def test_new_python_is_ascii_and_worker_not_imported_by_box(self):
        for name in ("gemini_d2_common.py", "gemini_d2_runner.py", "gemini_d2_feeder.py"):
            raw = (SCRIPTS / name).read_bytes()
            self.assertTrue(all(byte < 128 for byte in raw), name)
            self.assertNotIn(b"gemini_d2_box", raw)
            self.assertNotIn(b"kiwoom", raw.lower())

    def test_runner_starts_agy_only_through_the_worker(self):
        source = (SCRIPTS / "gemini_d2_runner.py").read_text(encoding="ascii")
        self.assertNotIn("Popen", source)
        self.assertEqual(source.count("gw.run_child("), 2)  # the job and the daily usage call
        feeder = (SCRIPTS / "gemini_d2_feeder.py").read_text(encoding="ascii")
        for word in ("run_child", "subprocess", "agy_exe=dc.AGY_EXE, launcher=()"):
            self.assertEqual(word in feeder, word.startswith("agy_exe"), word)


if __name__ == "__main__":
    unittest.main()
