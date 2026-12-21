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
        # gemini-d2fix F10a: the same input text, written as escapes (test files stay ASCII)
        self.assertEqual(KINDS["pub_summary"]["input"],
                         "\uacf5\uac1c \ud30c\uc77c\u00b7\uc678\ubd80\uc790\ub8cc \uce90\uc2dc")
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
        self.assertNotIn("P3_WIDE", self.check(task=TASK + " portfolio_state"))  # gemini-d2share: word allowed
        self.assertIn("P3_WIDE", self.check(task=TASK + " LATEST_DECISION"))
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

    # gemini-d2url U3: digits inside an http(s) web address do not count for the narrow account-shape rule

    FM_URL = "https://www.fmkorea.com/index.php?mid=stock&document_srl=10490169180&search_keyword=x"

    def narrow_rules(self, text):
        return self.check(files=[("public", "a.md", text.encode("utf-8"))])

    def test_url_digits_pass_narrow(self):
        self.assertNotIn("P3_NARROW", self.narrow_rules("Source:\n" + self.FM_URL + "\n"))
        self.assertEqual(self.narrow_rules("Source:\n" + self.FM_URL + "\n"), [])

    def test_url_digits_pass_wrapped_and_upper(self):
        for text in ("<" + self.FM_URL + ">\n",
                     "[t](" + self.FM_URL + ")\n",
                     "HTTPS://WWW.FMKOREA.COM/10490169180\n"):
            with self.subTest(text=text):
                self.assertNotIn("P3_NARROW", self.narrow_rules(text))

    def test_url_digits_runner_sends(self):
        self.d.put_in("d2-20261224-01", files=(("public", "a.md", PUBLIC_TEXT + self.FM_URL + "\n"),))
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-01")["status"], "SUCCESS")
        self.assertEqual(len(self.d.calls()), 1)

    def test_digits_outside_url_still_refused(self):
        for text in ("document 10490169180\n",
                     self.FM_URL + " 123456789012\n",
                     self.FM_URL + "\t123456789012\n",
                     self.FM_URL + "\n123456789012\n",
                     self.FM_URL + " 110-123-456789\n",
                     "https://a.com/x\uacc4\uc88c12345678\n",
                     "http://10.0.0.1/12345678901\n",
                     "www.fmkorea.com/10490169180\n",
                     "ftp://a.com/10490169180\n",
                     "https://a.com/x,12345678901,abc\n",
                     "[link](https://a.com/x)12345678901\n",
                     "(https://a.com/x)110-123-456789\n",
                     "https://a.com/x;acct=12345678901\n",
                     "https://a.com12345678901\n",
                     "https://a.com:12345678\n"):
            with self.subTest(text=text):
                self.assertIn("P3_NARROW", self.narrow_rules(text))

    def test_url_in_task_still_wide(self):
        self.assertIn("P3_WIDE", self.check(task=TASK + " " + self.FM_URL))

    def test_realname_inside_url_still_p1(self):
        rules = self.narrow_rules("https://a.com/Gildong/10490169180\n")
        self.assertIn("P1_NARROW", rules)
        self.assertNotIn("P3_NARROW", rules)

    def test_key_shape_inside_url_still_p2(self):
        url_chars = re.compile(r"^[A-Za-z0-9\-._~/?#&=%+]+$")
        shapes = [shape for shape in gw.P2_KEY_SHAPES if url_chars.match(shape)]
        self.assertTrue(shapes)
        rules = self.narrow_rules("https://a.com/" + shapes[0] + "/10490169180\n")
        self.assertIn("P2_NARROW", rules)
        self.assertNotIn("P3_NARROW", rules)

    def test_missing_realname_fails_closed(self):
        ctx = dc.RecheckContext(self.d.b.cfg, (), {}, NOW)
        self.assertIn("REALNAME_MISSING", self.check(ctx=ctx))

    def test_runner_rechecks_and_sends_nothing(self):
        self.d.put_in("d2-20261224-01", task=TASK + " fc_ord")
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


# ---------------------------------------------------------------- gemini-d2share: P3 for the dedicated account

class F2ShareP3Tests(D2Case):
    """Builder prompt gemini-d2share S1-S6, tests (a) to (j)."""

    FM_URL = F2RecheckTests.FM_URL
    FREED = ("portfolio_state", "broker", "reconcile", "\ud3c9\ub2e8", "\ubcf4\uc720", "\uc608\uc218\uae08",
             "\ud604\uae08", "\ub300\uc870", "\uacc4\uc88c")
    OLD_WORDS = ("fc_ord", "decision_journal", "LATEST_DECISION", "\uc8fc\ubb38\ud45c")

    def setUp(self):
        super().setUp()
        self.ctx = dc.RecheckContext(self.d.b.cfg, WORDS, {}, NOW)

    def check(self, task=TASK, excerpt="", source_note=None,
              files=(("public", "a.md", PUBLIC_TEXT.encode("utf-8")),)):
        job = {"kind": "table_extract", "task": task, "excerpt": excerpt}
        if source_note is not None:
            job["source_note"] = source_note
        return dc.recheck(job, list(files), self.ctx, KINDS)

    def narrow(self, text):
        return self.check(files=[("public", "a.md", text.encode("utf-8"))])

    def wide_each(self, text):
        """Rules with text in task, in excerpt and in source_note, one at a time."""
        return {"task": self.check(task=TASK + " " + text), "excerpt": self.check(excerpt=text),
                "source_note": self.check(source_note=text)}

    # (a) holdings words are allowed
    def test_a_freed_words_pass(self):
        for word in self.FREED:
            with self.subTest(word=word):
                self.assertNotIn("P3_WIDE", self.check(task=TASK + " " + word))
        line = "QQQ 40% \u00b7 \ud604\uae08 12% \u00b7 \ub178\ucd9c E 0.85 \u00b7 \ubcf4\uc720 6\uc885\ubaa9"
        self.assertEqual(self.check(task=line), [])

    # (b) order-ticket and account-number marks are refused in task, excerpt and source_note
    MARKS = ("fc_ord", "FC-ORDS", "fcord", "latest_decision", "latestDecisions", "decision_journal",
             "decision-journals", "order_ticket", "orderTickets", "quantity_authority", "quantityauthority",
             "execution_quantity", "execution-quantity", "ticket_id", "ticketid", "ord_no", "ORD-NO", "acnt_no",
             "acntno", "account_number", "account-numbers", "account_no", "accountno", "acc_no", "acct_no",
             "acctno", "cano",
             "quantity_authority: ORDER_TICKET_HUMAN_ENTRY, ticket_id", "ORDER-TICKET", "decisionJournal",
             "ticket_ids", "LATEST_DECISION.json",
             "\uff2c\uff21\uff34\uff25\uff33\uff34\uff3f\uff24\uff25\uff23\uff29\uff33\uff29\uff2f\uff2e",
             "\uc8fc\ubb38\ud45c", "\uacc4\uc88c\ubc88\ud638", "\uacc4\uc88c \ubc88\ud638", "\uacc4\uc88c  \ubc88\ud638",
             "account number", "order ticket", "acct_no", "CANO", "fc_orders", "LATEST_DECISION2",
             "xLATEST_DECISION")

    def test_b_marks_refused_everywhere(self):
        for text in self.MARKS:
            for place, rules in self.wide_each(text).items():
                with self.subTest(text=text, place=place):
                    self.assertIn("P3_WIDE", rules)

    # (c) ordinary words that look like marks
    def test_c_not_marks_pass(self):
        for text in ("latest decision", "record no", "word not", "account now", "ordinal", "reorder tickets",
                     "\uc8fc\ubb38 \ud45c"):
            for place, rules in self.wide_each(text).items():
                with self.subTest(text=text, place=place):
                    self.assertNotIn("P3_WIDE", rules)

    # (d) job id tokens
    def test_d_job_ids(self):
        for token in ("d2-20261221-05", "gq-20261209-01"):
            with self.subTest(token=token):
                self.assertNotIn("P3_WIDE", self.check(task=TASK + " " + token))
                self.assertNotIn("P3_NARROW", self.narrow("Job " + token + " done.\n"))
        for token in ("xd2-20261221-05", "d2-20261221-051", "d2-20261221-05-11", "d2-12345678-05",
                      "d2-20261232-05", "D2-20261221-05"):
            with self.subTest(token=token):
                self.assertIn("P3_WIDE", self.check(task=TASK + " " + token))
                self.assertIn("P3_NARROW", self.narrow("Job " + token + " done.\n"))

    # (e) wide digit shapes
    def test_e_wide_digits(self):
        for text in ("1234 5678 12", "1234.5678.12", "1234/5678/12",
                     "\uff15\uff10\uff11\uff12\uff13\uff14\uff15\uff16\uff17\uff18", "5012-34-56", "12/21/2026",
                     "20261221", "2026 12-34-56-78", "1234\u20105678", "1234\u20135678", "1234\u22125678",
                     "1234\u30005678 12", "5012\t3456\t11", "5012  3456 11", "5012 - 3456 - 11"):
            with self.subTest(refused=text):
                self.assertIn("P3_WIDE", self.check(task=TASK + " " + text))
        for text in ("2026-12-21", "2026.12.21", "2026/12/21", "2026-12-21 14:27:39 KST", "2026-12-21 2027-01-04",
                     "v1.2.3", "RSI 14 50 70", "12,345,678\uc6d0", "Max 2 3",
                     "\uacc4\uc88c \ub05d\uc790\ub9ac 5678"):  # last one: the remaining gap (4 digits)
            with self.subTest(passed=text):
                self.assertNotIn("P3_WIDE", self.check(task=TASK + " " + text))

    # (f) masked shapes
    def test_f_masked(self):
        for text in ("5012****11", "5012-**-3411", "5012 **** 11", "5012 XXXX 11", "5012.xx.3411", "5012XX3411",
                     "5012xx3411", "acct5012****11"):
            with self.subTest(wide=text):
                self.assertIn("P3_WIDE", self.check(task=TASK + " " + text))
        for text in ("5012****11", "5012-**-3411", "5012XX3411", "5012xx3411", "acct5012****11"):
            with self.subTest(narrow=text):
                self.assertIn("P3_NARROW", self.narrow("x " + text + "\n"))
        for text in ("**2025**", "1920x1080", "0x1234ABCD", "2**32", "10**18"):
            with self.subTest(passed=text):
                self.assertNotIn("P3_WIDE", self.check(task=TASK + " " + text))
                self.assertNotIn("P3_NARROW", self.narrow("x " + text + "\n"))

    # (g) narrow side: hyphen is the only group separator, web address digits do not count
    def test_g_narrow(self):
        for text in ("1234 5678 12", "150.25 152.30", "12/21/2026", "2020\u20132025", "0001193125-26-123456",
                     "Source:\n" + self.FM_URL):
            with self.subTest(passed=text):
                self.assertNotIn("P3_NARROW", self.narrow(text + "\n"))
        for text in ("\uff15\uff10\uff11\uff12\uff13\uff14\uff15\uff16\uff17\uff18", "5012****11", "5012-34-56",
                     "20261221", "number 123456789012", self.FM_URL + " 123456789012"):
            with self.subTest(refused=text):
                self.assertIn("P3_NARROW", self.narrow(text + "\n"))

    # (h) source_note gets the wide check
    def test_h_source_note_wide(self):
        self.assertIn("P2_WIDE", self.check(source_note="key AIzaXXXX"))
        self.assertIn("P1_WIDE", self.check(source_note="by Hong Gildong"))
        self.assertIn("P4_WIDE", self.check(source_note="see cmsg_ABC"))
        self.assertIn("P3_WIDE", self.check(source_note="see LATEST_DECISION"))
        self.assertIn("P3_WIDE", self.check(source_note="acct 1234 5678 12"))
        self.assertNotIn("P3_WIDE", self.check(source_note=self.FM_URL))
        self.assertEqual(self.check(source_note=self.FM_URL), [])
        self.assertEqual(self.check(), [])  # no source_note: as before

    # (i) old refusals stay refused
    def test_i_old_refusals_kept(self):
        texts = ["document 10490169180\n",
                 self.FM_URL + " 123456789012\n",
                 self.FM_URL + "\t123456789012\n",
                 self.FM_URL + "\n123456789012\n",
                 self.FM_URL + " 110-123-456789\n",
                 "https://a.com/x\uacc4\uc88c12345678\n",
                 "http://10.0.0.1/12345678901\n",
                 "www.fmkorea.com/10490169180\n",
                 "ftp://a.com/10490169180\n",
                 "https://a.com/x,12345678901,abc\n",
                 "[link](https://a.com/x)12345678901\n",
                 "(https://a.com/x)110-123-456789\n",
                 "https://a.com/x;acct=12345678901\n",
                 "https://a.com12345678901\n",
                 "https://a.com:12345678\n",
                 "2026 12-34-56-78", "12-34-56-78", "1234-5678"]
        texts += list(self.OLD_WORDS) + ["x" + word + "y" for word in self.OLD_WORDS] + \
            [word.upper() for word in self.OLD_WORDS]
        checked = 0
        for text in texts:
            old_wide = gw.has_account_shape(text, False) or \
                any(word.casefold() in text.casefold() for word in self.OLD_WORDS)
            narrow = "a.md\n" + gw.narrow_check_text(text)
            old_narrow = gw.has_account_shape(narrow, True) and gw.has_account_shape(dc.strip_web_urls(narrow), True)
            if old_wide:
                checked += 1
                with self.subTest(wide=text):
                    self.assertIn("P3_WIDE", self.check(excerpt=text))
            if old_narrow:
                checked += 1
                with self.subTest(narrow=text):
                    self.assertIn("P3_NARROW", self.narrow(text))
        self.assertGreater(checked, 30)

    # (j) runner and feeder paths
    def test_j_runner_sends_holdings_words(self):
        self.d.put_in("d2-20261224-01", task=TASK + " broker \ubcf4\uc720 40%")
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-01")["status"], "SUCCESS")
        self.assertEqual(len(self.d.calls()), 1)

    def test_j_runner_refuses_mark(self):
        self.d.put_in("d2-20261224-01", task=TASK + " LATEST_DECISION")
        self.d.run()
        meta = self.d.meta("d2-20261224-01")
        self.assertEqual(meta["status"], "REJECTED_PRECHECK")
        self.assertIn("P3_WIDE", meta["precheck_rules"])
        self.assertEqual(self.d.calls(), [])

    def test_j_feeder_refuses_mark_in_source_note(self):
        f = FeederBench(self.d)
        f.add("d2-20261224-01", source_note="see quantity_authority")
        self.assertEqual(f.run(), 0)
        self.assertFalse((self.d.share_in / "d2-20261224-01").exists())
        rows = f.sent()
        self.assertEqual([row["status"] for row in rows], ["REJECTED"])
        self.assertIn("P3_WIDE", rows[0]["precheck"])


class F2ShareFoldTests(D2Case):
    """Builder prompt gemini-d2share2 S8-S10 (wide fold copy, front masks, mark variants), tests (k) to (p).
    Borrows the F2ShareP3Tests helpers without subclassing it (its tests do not run twice)."""

    check = F2ShareP3Tests.check
    narrow = F2ShareP3Tests.narrow
    wide_each = F2ShareP3Tests.wide_each

    def setUp(self):
        super().setUp()
        self.ctx = dc.RecheckContext(self.d.b.cfg, WORDS, {}, NOW)

    def assert_refused_everywhere(self, text):
        for place, rules in self.wide_each(text).items():
            with self.subTest(text=text, place=place):
                self.assertIn("P3_WIDE", rules)

    # (k) separators: invisible characters, other dashes, VT and FF, Hangul fillers, controls, Ogham space, keycap
    SEPARATORS = ("\u200b", "\u200c", "\u2060", "\ufeff", "\u00ad", "\u02d7", "\u2043", "\u2e3a", "\u30fc", "\u2796",
                  "\u058a", "\v", "\f", "\u3164", "\u1160", "\u115f", "\u2800", "\x01", "\x7f", "\x85", "\u1680",
                  "\u20e3")

    def test_k_separators_refused(self):
        for sep in self.SEPARATORS:
            self.assert_refused_everywhere("5012{0}3456{0}11".format(sep))

    # (l) decimal digits of other scripts
    def test_l_other_script_digits_refused(self):
        def digits(base, text):
            return "".join(chr(base + int(char)) if char.isdigit() else char for char in text)
        for base in (0x0660, 0x0966, 0x0E50):
            self.assert_refused_everywhere(digits(base, "5012345611"))
        self.assert_refused_everywhere(digits(0x0660, "5012-3456-11"))

    # (m) mask glyphs between digits and front masks
    MASK_GLYPHS = ("\u25cf", "\u2217", "\u00d7", "#", "\u2022", "\u00b7", "\u2606", "\u2588", "\u2593", "\u2b24",
                   "\u25fc")
    FRONT_MASKS = ("****-5678-12", "***-**-5678", "XXXX-XXXX-5678", "\u25cf\u25cf\u25cf\u25cf-5678-12",
                   "acct****-5678-12", "no. ****-5678-12", "****\u20135678\u201312")

    def test_m_masks_refused(self):
        for glyph in self.MASK_GLYPHS:
            self.assert_refused_everywhere("5012{0}{0}{0}{0}11".format(glyph))
        for text in self.FRONT_MASKS:
            self.assert_refused_everywhere(text)

    # (n) mark variants
    MARK_VARIANTS = ("acct_no1", "ticket_id2", "orderTicketId", "accountNumber", "account  number",
                     "account\tnumber", "order   ticket", "Acct. No.", "account no. 5678", "A/C No. 5678",
                     "Account No: 5012", "acct no #12", "account_num", "acct_num", "\uacc4\uc88c   \ubc88\ud638",
                     "\uacc4\uc88c\n\ubc88\ud638", "\uacc4\uc88c\u00b7\ubc88\ud638", "\u043erder_ticket",
                     "LATEST_DEC\u0130SION", "\u039fRDER_TICKET", "account_id", "raw_broker_response",
                     "order\u200b_ticket", "acnt\u00ad_no")

    def test_n_mark_variants_refused(self):
        for text in self.MARK_VARIANTS:
            self.assert_refused_everywhere(text)

    # (o) false-positive guard: ordinary text stays clear of P3_WIDE in task, excerpt and source_note
    ORDINARY = ("1920\u00d71080 screen", "**2025** results", "the Fed's latest decision", "take into account now",
                "record no change", "keep a decision journal", "A/C no longer works",
                "take into account no fewer than 3", "account no more than 5", "acct no longer needed", "6000~6100",
                "6000\u301c6100", "2024\u00b72025", "| 150 | 152 | 30 |", "09:30:00 to 16:00:00", "## 2025 outlook",
                "#### 2025 outlook", "#### 2025\ub144 \uc804\ub9dd", "#### 1234", "#1234 and #5678",
                "\u2605\u2605\u2605\u2605 2024", "\u25cb\u25cb\u25cb\u25cb 2025\ub144",
                "\ub9e4\ucd9c \u00b7\u00b7\u00b7\u00b7 2024", "XXXX 2025", "\u2022 2024 \u2022 2025",
                "\u25b21,234 \u25bc567", "\u25b2 150 \u25bc 200 \u25b2 30", "\u25a0 2024 \uc2e4\uc801",
                "\u30c7\u30fc\u30bf 2025", "\u2605 4.5 rating", "\u0391\u03b8\u03ae\u03bd\u03b1 2025",
                "\u041c\u043e\u0441\u043a\u0432\u0430 2025", "\u0661\u0662\u0663 item", "150.25, 152.30, 149.80",
                "\uacc4\uc88c. \ubc88\ud638\ub294", "account names", "orderly tickets", "ticketing ids",
                "iPhone 15 Pro", "FY XX-25-26", "acctg notes", "account ideas")

    def test_o_ordinary_text_passes(self):
        for text in self.ORDINARY:
            for place, rules in self.wide_each(text).items():
                with self.subTest(text=text, place=place):
                    self.assertNotIn("P3_WIDE", rules)

    # (p) runner path: an invisible separator is refused before agy
    def test_p_runner_refuses_invisible_separator(self):
        self.d.put_in("d2-20261224-01", task=TASK + " " + "5012\u200b3456\u200b11")
        self.d.run()
        meta = self.d.meta("d2-20261224-01")
        self.assertEqual(meta["status"], "REJECTED_PRECHECK")
        self.assertIn("P3_WIDE", meta["precheck_rules"])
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

    def test_hook_mismatch_on_auth_and_no_result_and_hooks_file_changed_latches_tool_ran(self):
        # gemini-d2fix F6 (N5): the same hook rule on the AUTH and NO_RESULT paths, and a changed hooks file
        original = gw.run_child

        def auth(cfg, argv, cwd, env, payload, timeout):
            out = original(cfg, argv, cwd, env, payload, timeout)
            return out._replace(stderr=out.stderr + b"\nauthentication required\n")

        def no_result(cfg, argv, cwd, env, payload, timeout):
            out = original(cfg, argv, cwd, env, payload, timeout)
            kept = [line for line in out.stdout.splitlines() if b'"result"' not in line]
            return out._replace(stdout=b"\n".join(kept) + b"\n")

        for name, wrapper, worker_status in (("auth", auth, "AUTH"), ("no_result", no_result, "NO_RESULT")):
            with self.subTest(path=name):
                with mock.patch.object(gw, "run_child", wrapper):
                    bench, meta = self.run_failed("exit", "tool_blocked2", pre_skip=1)
                self.assertEqual(meta["hook_status"], "HOOK_COUNT_UNDER")
                self.assert_latched_and_next_not_sent(bench, meta, worker_status)
        real_checks = gw.run_hook_checks

        def hooks_changed(cfg, job_dir, nonce, outcome, parsed):
            hooks, _ok, after, stderr_hook = real_checks(cfg, job_dir, nonce, outcome, parsed)
            return hooks, False, after, stderr_hook

        with mock.patch.object(gw, "run_hook_checks", hooks_changed):
            bench, meta = self.run_failed("exit", "ok")
        self.assert_latched_and_next_not_sent(bench, meta, "EXIT_NONZERO")

    def test_settings_or_agent_file_changed_on_failed_paths_latches_tool_ran(self):
        # gemini-d2fix F5 (N4): a changed settings or agent file latches whatever the status
        bad_settings = {"ok": False, "reason": "TOOLPERMISSION", "keys": None, "agent_mode": None}
        for how, worker_status in (("exit", "EXIT_NONZERO"), ("timeout", "TIMEOUT")):
            for what in ("settings", "agent"):
                with self.subTest(how=how, what=what):
                    target = ("check_settings_after", lambda cfg: dict(bad_settings)) if what == "settings" else \
                        ("check_agent_after", lambda cfg, agent: (False, "AGENT_CHANGED"))
                    with mock.patch.object(gw, target[0], target[1]):
                        bench, meta = self.run_failed(how, "ok")
                    self.assertEqual((meta["settings_after_ok"], meta["agent_after_ok"]),
                                     (what != "settings", what != "agent"))
                    self.assertEqual(meta["latched"], "TOOL_RAN")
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

    def result(self, job_id, kind, status="SUCCESS", ended=None, model=None, started=None):
        folder = self.fd.out / "jobs" / job_id
        meta = {"schema": dc.META_SCHEMA, "id": job_id, "kind": kind, "model": model or KINDS[kind]["model"],
                "status": status, "ended_kst": dc.kst_stamp(ended or self.d2.now)}
        if started is not None:  # gemini-d2hold: no started_kst unless given (counted in every window)
            meta["started_kst"] = started
        write_json(folder / dc.META_NAME, meta)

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


# ---------------------------------------------------------------- gemini-d2fix (Judge 2 N1-N5, R7, R8, R10)

def outcome_runner(state, rid, exit_code=None, stdout=b"", usage_only=False, fallback=None):
    """A fake agy runner giving one fixed Outcome (usage_only: only for the usage call, else the bench runner)."""
    calls = []

    def runner(cfg, argv, cwd, env, payload, timeout):
        calls.append(list(argv))
        if usage_only and "usage" not in argv:
            return fallback(cfg, argv, cwd, env, payload, timeout)
        return gw.Outcome(False, False, exit_code, stdout, b"", rid, state)

    runner.calls = calls
    return runner


class D2FixLatchOrderTests(D2Case):
    """F1 (N1): the latch is on disk before any out write; F2: an exception after RUNNING latches CHECK_FAILED."""

    def run_with_failing_finish(self, setup):
        bench = D2Bench()
        self.addCleanup(bench.cleanup)
        setup(bench)
        bench.put_in("d2-20261224-01")
        seen = []

        def failing_finish(rt, job_id, meta, result_text=None):
            seen.append(dr.active_latches(rt, None))
            raise OSError("disk full")

        with mock.patch.object(dr, "finish", failing_finish):
            self.assertEqual(dr.main([], rt=bench.rt), 4)
        self.assertFalse((bench.share_out / "d2-20261224-01" / dc.DONE_NAME).exists())
        self.assertIn("RUNNER_EXCEPTION", bench.codes())
        return bench, seen

    def test_latch_written_before_out_write_on_three_states(self):
        cases = (("tool_ran", lambda bench: bench.b.mode("tool_output"), ["TOOL_RAN"]),
                 ("not_low", lambda bench: setattr(bench.b.sec, "integrity", gw.RID_MEDIUM), ["NOT_LOW"]),
                 ("clean_failure", lambda bench: bench.b.mode("ok", final_exit=1), []))
        for name, setup, want in cases:
            with self.subTest(state=name):
                bench, seen = self.run_with_failing_finish(setup)
                self.assertEqual(seen, [want])  # at the out write: the status latch only (none for a clean failure)
                self.assertEqual(bench.latches(), sorted(want + ["CHECK_FAILED"]))  # F2 adds CHECK_FAILED
                beat = bench.heartbeat()
                self.assertEqual((beat["state"], beat["latches"]), ("ERROR", sorted(want + ["CHECK_FAILED"])))

    def test_exception_in_the_checks_latches_check_failed_and_is_raised(self):
        for target in ("parse_stream", "run_hook_checks"):
            with self.subTest(target=target):
                bench = D2Bench()
                self.addCleanup(bench.cleanup)
                bench.put_in("d2-20261224-01")
                with mock.patch.object(gw, target, side_effect=RuntimeError("x")):
                    self.assertEqual(dr.main([], rt=bench.rt), 4)
                self.assertEqual(bench.latches(), ["CHECK_FAILED"])
                self.assertIn("RUNNER_EXCEPTION", bench.codes())
                folder = bench.share_out / "d2-20261224-01"
                self.assertTrue((folder / dc.RUNNING_NAME).exists())
                self.assertFalse((folder / dc.DONE_NAME).exists())
                self.assertEqual(bench.heartbeat()["latches"], ["CHECK_FAILED"])

    def test_swallowed_exception_outcome_latches_check_failed(self):
        self.assertTrue(dr.swallowed_outcome(gw.Outcome(False, False, None, b"", b"", gw.RID_LOW, "LOW")))
        for outcome in (gw.Outcome(True, False, None, b"", b""),
                        gw.Outcome(False, True, None, b"", b"", gw.RID_LOW, "LOW"),
                        gw.Outcome(False, False, 0, b"", b"", gw.RID_LOW, "LOW"),
                        gw.Outcome(False, False, None, b"", b"", gw.RID_MEDIUM, "NOT_LOW")):
            self.assertFalse(dr.swallowed_outcome(outcome), outcome)
        self.d.b.cfg.agy_runner = outcome_runner("LOW", gw.RID_LOW)
        self.d.put_in("d2-20261224-01")
        self.d.run()
        meta = self.d.meta("d2-20261224-01")
        self.assertIsNone(meta["exit_code"])
        self.assertNotEqual(meta["status"], "TOOL_RAN")
        self.assertEqual(meta["latched"], "CHECK_FAILED")
        self.assertEqual(self.d.latches(), ["CHECK_FAILED"])
        self.d.b.cfg.agy_runner = outcome_runner("LOW", gw.RID_LOW)
        self.d.put_in("d2-20261224-02")
        self.d.run()
        self.assertFalse((self.d.share_out / "d2-20261224-02").exists())  # latched: the next job is not sent


class D2FixCrashedTests(D2Case):
    """F3 (N1): a RUNNING folder without DONE latches CRASHED whatever its age and whatever the gates give."""

    def running(self, job_id, started):
        write_json(self.d.share_out / job_id / dc.RUNNING_NAME, {"started_kst": started, "kind": "table_extract"})
        return self.d.share_out / job_id

    def test_a_fresh_running_folder_latches_without_closing(self):
        folder = self.running("d2-20261224-08", "2026-12-24 09:59:00 KST")
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(self.d.latches(), ["CRASHED"])
        self.assertFalse((folder / dc.DONE_NAME).exists())
        self.assertEqual(self.d.calls(), [])
        self.assertFalse((self.d.share_out / "d2-20261224-01").exists())
        self.assertEqual(self.d.heartbeat()["state"], "LATCHED")

    def test_b_stale_running_folder_latches_and_closes(self):
        folder = self.running("d2-20261224-09", "2026-12-24 09:44:00 KST")
        self.d.run()
        self.assertEqual(self.d.latches(), ["CRASHED"])
        self.assertEqual(self.d.meta("d2-20261224-09")["status"], "CRASHED")
        self.assertTrue((folder / dc.DONE_NAME).exists())

    def test_c_latch_set_while_limits_are_missing(self):
        self.running("d2-20261224-08", "2026-12-24 09:59:00 KST")
        (self.d.bin / dc.LIMITS_NAME).unlink()
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(self.d.heartbeat()["state"], "LIMITS_MISSING")
        self.assertEqual(self.d.latches(), ["CRASHED"])
        self.assertEqual(self.d.calls(), [])

    def test_d_one_crash_needs_one_later_approval(self):
        self.running("d2-20261224-08", "2026-12-24 09:59:00 KST")
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(self.d.heartbeat()["state"], "LATCHED")
        self.d.set_now(NOW + timedelta(minutes=5))  # the folder is still fresh (6 of 15 minutes)
        self.d.limits(approved="2026-12-24 10:02:00 KST")
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-01")["status"], "SUCCESS")
        self.assertEqual(dr.active_latches(self.d.rt, dc.parse_kst_seconds("2026-12-24 10:02:00 KST")), [])
        self.assertEqual(read_json(self.d.state / dr.LATCH_FILE)["latches"][0]["latched_kst"],
                         dc.kst_stamp(NOW))  # not stamped again
        self.d.set_now(NOW + timedelta(minutes=30))  # now stale: closed, still no new latch
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-08")["status"], "CRASHED")
        self.assertEqual(dr.active_latches(self.d.rt, dc.parse_kst_seconds("2026-12-24 10:02:00 KST")), [])

    def test_a_later_crash_latches_again(self):
        self.running("d2-20261224-08", "2026-12-24 09:59:00 KST")
        self.d.run()
        self.running("d2-20261224-07", "2026-12-24 10:03:00 KST")
        self.d.set_now(NOW + timedelta(minutes=5))
        self.d.limits(approved="2026-12-24 10:02:00 KST")
        self.d.run()
        self.assertEqual(dr.active_latches(self.d.rt, dc.parse_kst_seconds("2026-12-24 10:02:00 KST")), ["CRASHED"])


class D2FixUsageTests(D2Case):
    """F4 (N3): the daily usage child latches NOT_LOW / NOT_RESTRICTED like a job child; the run then sends 0."""

    def test_usage_child_integrity_latches_and_nothing_is_sent(self):
        for state, rid in (("NOT_LOW", gw.RID_MEDIUM), ("NOT_RESTRICTED", gw.RID_LOW)):
            with self.subTest(state=state):
                bench = D2Bench()
                self.addCleanup(bench.cleanup)
                (bench.state / dr.USAGE_DATE_FILE).unlink()
                runner = outcome_runner(state, rid, usage_only=True, fallback=bench.b.cfg.agy_runner)
                bench.b.cfg.agy_runner = runner
                bench.put_in("d2-20261224-01")
                bench.run()
                self.assertEqual(bench.latches(), [state])
                self.assertEqual([argv[-2:] for argv in runner.calls], [["usage", "--json"]])
                self.assertFalse((bench.share_out / "d2-20261224-01").exists())
                self.assertEqual(bench.heartbeat()["state"], "LATCHED")

    def test_usage_child_low_does_not_latch(self):
        (self.d.state / dr.USAGE_DATE_FILE).unlink()
        runner = outcome_runner("LOW", gw.RID_LOW, exit_code=0, stdout=b"{}", usage_only=True,
                                fallback=self.d.b.cfg.agy_runner)
        self.d.b.cfg.agy_runner = runner
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(self.d.latches(), [])
        self.assertEqual(self.d.meta("d2-20261224-01")["status"], "SUCCESS")

    def test_latch_is_written_even_when_the_usage_write_fails(self):
        (self.d.state / dr.USAGE_DATE_FILE).unlink()
        self.d.b.cfg.agy_runner = outcome_runner("NOT_LOW", gw.RID_MEDIUM, usage_only=True,
                                                 fallback=self.d.b.cfg.agy_runner)
        real_write = dc.write_bytes

        def write(path, data):
            if Path(path).name == dc.USAGE_NAME:
                raise OSError("disk full")
            return real_write(path, data)

        with mock.patch.object(dc, "write_bytes", write):
            self.d.run()
        self.assertIn("USAGE_FAILED", self.d.codes())
        self.assertEqual(self.d.latches(), ["NOT_LOW"])

    def test_latch_survives_when_usage_write_and_its_log_both_fail(self):
        (self.d.state / dr.USAGE_DATE_FILE).unlink()
        self.d.b.cfg.agy_runner = outcome_runner("NOT_LOW", gw.RID_MEDIUM, usage_only=True,
                                                 fallback=self.d.b.cfg.agy_runner)
        self.d.put_in("d2-20261224-01")
        real_write = dc.write_bytes
        real_log = self.d.rt.log
        seen = []

        def write(path, data):
            if Path(path).name == dc.USAGE_NAME:
                seen.append(dr.active_latches(self.d.rt, None))
                raise OSError("disk full")
            return real_write(path, data)

        def log(now, code, detail=None):
            if code == "USAGE_FAILED":
                raise OSError("log disk full")
            return real_log(now, code, detail)

        with mock.patch.object(dc, "write_bytes", write), mock.patch.object(self.d.rt, "log", log):
            self.assertEqual(dr.main([], rt=self.d.rt), 4)
        self.assertEqual(seen, [["NOT_LOW"]])  # on disk before the usage.json write
        self.assertEqual(self.d.latches(), ["NOT_LOW"])
        self.assertFalse((self.d.share_out / "d2-20261224-01").exists())  # nothing sent in that run


class D2FixPreflightGroupTests(D2Case):
    """F7 (N2): --preflight prints group=OK|MISSING|UNKNOWN; not a gate."""

    GROUP_SID = "S-1-5-21-1111-2222-3333-1010"
    ENGLISH = ('"Everyone","Well-known group","S-1-1-0","Mandatory group, Enabled by default, Enabled group"\r\n'
               '"PC\\gemini-d2","Alias","S-1-5-21-1111-2222-3333-1010","Mandatory group, Enabled by default, '
               'Enabled group"\r\n')
    KOREAN = ('"Everyone","\uc798 \uc54c\ub824\uc9c4 \uadf8\ub8f9","S-1-1-0","\ud544\uc218 \uadf8\ub8f9"\r\n'
              '"PC\\gemini-d2","\ubcc4\uce6d","S-1-5-21-1111-2222-3333-1010","\ud544\uc218 \uadf8\ub8f9, '
              '\uc0ac\uc6a9"\r\n')

    def set_group(self, sid):
        install = read_json(self.d.bin / dc.INSTALL_NAME)
        if sid is None:
            install.pop("group_sid", None)
        else:
            install["group_sid"] = sid
        write_json(self.d.bin / dc.INSTALL_NAME, install)

    def preflight_lines(self):
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self.assertEqual(dr.main(["--preflight"], rt=self.d.rt), 0)
        return printed.getvalue().splitlines()

    def group_line(self, text):
        self.d.rt.groups_text = lambda: text
        lines = self.preflight_lines()
        group = [line for line in lines if line.startswith("gemini-d2-preflight group=")]
        self.assertEqual(len(group), 1)
        self.assertEqual(lines.index(group[0]), lines.index("gemini-d2-preflight account=OK") + 1)
        return group[0].split("=", 1)[1]

    def test_english_and_korean_lists(self):
        self.set_group(self.GROUP_SID)
        korean = self.KOREAN.encode("cp949").decode("ascii", "replace")  # the runner's own decoding
        for name, text in (("english", self.ENGLISH), ("korean", korean)):
            with self.subTest(language=name):
                self.assertEqual(self.group_line(text), "OK")
                self.assertEqual(self.group_line(text.replace(self.GROUP_SID, "S-1-5-21-1111-2222-3333-1011")),
                                 "MISSING")

    def test_longer_sid_is_missing_and_unknowns(self):
        self.set_group(self.GROUP_SID)
        self.assertEqual(self.group_line(self.ENGLISH.replace(self.GROUP_SID, self.GROUP_SID + "1")), "MISSING")
        self.assertEqual(self.group_line(None), "UNKNOWN")
        self.set_group(None)
        self.assertEqual(self.group_line(self.ENGLISH), "UNKNOWN")

    def test_group_missing_is_not_a_gate(self):
        self.set_group(self.GROUP_SID)
        self.d.rt.groups_text = lambda: "no groups"
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(self.d.meta("d2-20261224-01")["status"], "SUCCESS")
        self.assertEqual(self.d.latches(), [])

    def test_production_runtime_reads_groups_through_whoami_only(self):
        source = (SCRIPTS / "gemini_d2_runner.py").read_text(encoding="ascii")
        self.assertIn('_hidden_run([_system32("whoami.exe"), "/groups", "/fo", "csv", "/nh"])', source)
        self.assertNotIn("group=", source[source.index("def gates("):source.index("def out_write(")])


class D2FixRegisterTextTests(unittest.TestCase):
    """F7, F8 (R7), F9 (R8): registration script text (static only; the script is never run)."""

    def setUp(self):
        self.text = REGISTER_PS1.read_text(encoding="ascii")

    def test_install_json_records_group_sid(self):
        self.assertIn("files = $installed; group_sid = $GroupSid })", self.text)
        self.assertLess(self.text.index("$GroupSid = (Get-LocalGroup -Name $Group).SID.Value"),
                        self.text.index("group_sid = $GroupSid"))

    def test_bin_root_acl_checked_before_the_copy(self):
        grant = self.text.index("icacls $BinRoot /grant ")
        check = self.text.index("$binAcl = Get-Acl -LiteralPath $BinRoot")
        stop = self.text.index("Stop-Install 'BIN_WRITABLE'")
        copy = self.text.index("Copy-FromMerge $rel $dest")
        self.assertLess(grant, check)
        self.assertLess(check, stop)
        self.assertLess(stop, copy)
        self.assertLess(stop, self.text.index("Enable-ScheduledTask -TaskName $RunnerTask"))
        block = self.text[check:stop]
        self.assertIn("$binAcl.GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier])", block)
        self.assertIn("$TrustedSids -contains $rule.IdentityReference.Value", block)
        self.assertIn("-band $WriteMask", block)
        self.assertNotIn("icacls", block)
        self.assertNotIn("Set-Acl", self.text)
        self.assertIn("Write-Output 'bin-acl check=OK'", self.text)

    def test_failed_line_is_register_failed_only(self):
        self.assertEqual(len(re.findall(r"'FAILED step=", self.text)), 0)
        self.assertEqual(self.text.count("Write-Output ('REGISTER_FAILED step=' + $Step"), 2)


class D2FixFeederTests(D2Case):
    """F10 (R10): FILE_EMPTY and ID_RESERVED in the feeder."""

    def setUp(self):
        super().setUp()
        self.f = FeederBench(self.d)

    def test_empty_file_rejected(self):
        (self.f.public / gw.PUBLIC_DROP_SUBDIR / "a.md").write_text(" \n\n", encoding="utf-8")
        self.f.add("d2-20261224-01")
        self.f.run()
        row = self.f.sent()[0]
        self.assertEqual(row["status"], "REJECTED")
        self.assertIn("FILE_EMPTY", row["precheck"])
        self.assertFalse((self.d.share_in / "d2-20261224-01").exists())

    def test_reserved_ids_rejected(self):
        for number in ("90", "91", "99"):
            self.f.add("d2-20261224-" + number)
            self.f.run()
        rows = {row["id"]: row for row in self.f.sent()}
        for number in ("90", "91", "99"):
            self.assertEqual(rows["d2-20261224-" + number]["status"], "REJECTED")
            self.assertIn("ID_RESERVED", rows["d2-20261224-" + number]["precheck"])
            self.assertFalse((self.d.share_in / ("d2-20261224-" + number)).exists())
        self.assertTrue(df.reserved_id("d2-20261224-95"))
        self.assertFalse(df.reserved_id("d2-20261224-89"))
        self.assertFalse(df.reserved_id("v3-table"))


# ---------------------------------------------------------------- F12 source rules

class D2Fix2ExpectGuardTests(D2Case):
    """gemini-d2fix2 G3: non-string elements and an oversize expect.json are rests, never exceptions or latches."""

    def expect_raw(self, **fields):
        obj = {"schema": dc.EXPECT_SCHEMA, "tasks": ["InvestmentV2-GeminiD2Runner"], "run": [], "runonce": [],
               "startup": [], "transient_ok": ["InvestmentV2-GeminiD2BoxTest"]}
        obj.update(fields)
        write_json(self.d.bin / dc.EXPECT_NAME, obj)

    def assert_rest(self, state):
        self.d.put_in("d2-20261224-01")
        self.d.run()
        self.assertEqual(self.d.heartbeat()["state"], state)
        self.assertFalse((self.d.share_out / "d2-20261224-01").exists())
        self.assertEqual(self.d.calls(), [])
        self.assertEqual(self.d.latches(), [])

    def test_dict_element_on_the_expected_side_is_missing(self):
        decorated = {"value": "desktop.ini", "PSPath": "Microsoft.PowerShell.Core\\FileSystem::C:\\x"}
        self.assertEqual(dr.compare_expect({"schema": dc.EXPECT_SCHEMA, "tasks": ["InvestmentV2-GeminiD2Runner"],
                                            "run": [], "runonce": [], "startup": [decorated]}, self.d.observed),
                         "EXPECT_MISSING")
        self.expect_raw(startup=[decorated])
        self.assert_rest("EXPECT_MISSING")

    def test_dict_element_on_the_observed_side_is_unknown(self):
        self.d.observed["run"] = [{"name": "Updater"}]
        self.assertEqual(dr.compare_expect(read_json(self.d.bin / dc.EXPECT_NAME), self.d.observed),
                         "EXPECT_UNKNOWN")
        self.assert_rest("EXPECT_UNKNOWN")

    def test_oversize_expect_file_is_missing(self):
        pad = ["x" * 100] * 700  # well over 65536 bytes of JSON
        self.expect_raw(startup=pad)
        self.assertGreater((self.d.bin / dc.EXPECT_NAME).stat().st_size, dc.JOB_FILE_MAX_BYTES)
        self.d.observed["startup"] = pad
        self.assert_rest("EXPECT_MISSING")

    def test_transient_ok_not_a_list_of_strings_is_missing(self):
        for bad in ("InvestmentV2-GeminiD2BoxTest", [{"value": "InvestmentV2-GeminiD2BoxTest"}], 5,
                    {"a": "b"}):
            with self.subTest(transient_ok=bad):
                self.expect_raw(transient_ok=bad)
                self.d.observed["tasks"] = ["InvestmentV2-GeminiD2Runner", "InvestmentV2-GeminiD2BoxTest"]
                self.assertEqual(dr.compare_expect(read_json(self.d.bin / dc.EXPECT_NAME), self.d.observed),
                                 "EXPECT_MISSING")
        self.assert_rest("EXPECT_MISSING")

    def test_transient_ok_absent_or_null_is_an_empty_list(self):
        for fields in ({"transient_ok": None}, {}):
            with self.subTest(fields=fields):
                obj = {"schema": dc.EXPECT_SCHEMA, "tasks": ["InvestmentV2-GeminiD2Runner"], "run": [],
                       "runonce": [], "startup": []}
                obj.update(fields)
                self.assertIsNone(dr.compare_expect(obj, {"tasks": ["InvestmentV2-GeminiD2Runner"], "run": [],
                                                          "runonce": [], "startup": []}))
                seen = {"tasks": ["InvestmentV2-GeminiD2Runner", "InvestmentV2-GeminiD2BoxTest"], "run": [],
                        "runonce": [], "startup": []}
                self.assertEqual(dr.compare_expect(obj, seen), "EXPECT_CHANGED")


class D2Fix2RegisterTextTests(unittest.TestCase):
    """gemini-d2fix2 G1, G2: registration script text (static only; the script is never run)."""

    def setUp(self):
        self.text = REGISTER_PS1.read_text(encoding="ascii")
        self.step7 = self.text[self.text.index("$Step = '7-expect'"):self.text.index("$Step = '8-enable'")]

    def test_startup_names_are_plain_strings(self):
        self.assertEqual(re.findall(r"Get-ChildItem[^\r\n|]*-Name\b", self.step7), [])
        self.assertIn("Get-ChildItem -LiteralPath $startupDir -Force | ForEach-Object { [string]$_.Name } | Sort-Object",
                      self.step7)

    def test_self_check_after_write_and_before_enable(self):
        write = self.step7.index("Write-JsonFile $expectPath")
        size = self.step7.index("(Get-Item -LiteralPath $expectPath).Length")
        parse = self.step7.index("| ConvertFrom-Json")
        self.assertEqual(self.step7.count("| ConvertFrom-Json"), 1)
        self.assertLess(write, size)
        self.assertLess(size, parse)
        self.assertIn("$ExpectMaxBytes = 65536", self.step7)
        self.assertIn("JOB_FILE_MAX_BYTES", self.step7)
        self.assertEqual(dc.JOB_FILE_MAX_BYTES, 65536)
        self.assertIn("if ($expectBytes -gt $ExpectMaxBytes) { Stop-Install 'EXPECT_BAD' }", self.step7)
        self.assertIn("[IO.File]::ReadAllText($expectPath, $Utf8) | ConvertFrom-Json", self.step7)
        self.assertNotIn("Get-Content", self.step7)
        self.assertIn("if ($expectObj.schema -ne 'gemini-d2-expect-1') { Stop-Install 'EXPECT_BAD' }", self.step7)
        for field in ("tasks", "run", "runonce", "startup", "transient_ok"):
            self.assertIn("if (-not ($expectObj." + field + " -is [array])) { Stop-Install 'EXPECT_BAD' }",
                          self.step7)
        self.assertNotIn("@($expectObj", self.step7)
        self.assertIn("if (-not ($element -is [string])) { Stop-Install 'EXPECT_BAD' }", self.step7)
        self.assertIn("Write-Output ('expect.json bytes=' + $expectBytes + ' tasks=' + $expectObj.tasks.Count",
                      self.step7)
        self.assertGreaterEqual(self.step7.count("Stop-Install 'EXPECT_BAD'"), 9)
        self.assertLess(self.text.index("Stop-Install 'EXPECT_BAD'"),
                        self.text.index("Enable-ScheduledTask -TaskName $RunnerTask"))


# ---------------------------------------------------------------- gemini-d2hold H1, H2: trial window, tool bundle

TOOL_KINDS_TABLE = dict(KINDS)
TOOL_KINDS_TABLE["web_scout"] = dict(KINDS["counter"], kind="web_scout", model="gemini-4-neon-high")
TRIAL_EXPIRES = "2026-12-30 16:19:38 KST"
TRIAL_APPROVED = "2026-12-16 18:26:59 KST"
TRIAL_STARTS = ["2026-12-16 16:40:01 KST", "2026-12-16 16:45:01 KST", "2026-12-16 16:50:01 KST",
                "2026-12-16 16:55:01 KST", "2026-12-16 17:00:01 KST"]
NEXT_EXPIRES = "2027-01-13 16:19:38 KST"
HYDROGEN_KINDS = ("pub_summary", "ledger_draft", "table_extract", "transcript_clean", "doc_drift")
NEON_TEXT_KINDS = ("cross_check", "counter", "diff_review")


class D2HoldWindowTests(D2Case):
    """gemini-d2hold H1: reject counts per trial window (start = expires_kst - 14 days, no upper end)."""

    def setUp(self):
        super().setUp()
        self.f = FeederBench(self.d)

    def hydrogen_five(self, starts=TRIAL_STARTS):
        rows = []
        for number, started in enumerate(starts):
            job = "d2-20261216-%02d" % (number + 2)
            self.f.result(job, "ledger_draft", started=started)
            rows.append(self.f.review(job, "ledger_draft", "REJECT" if number < 2 else "ADOPT"))
        self.f.reviews(rows)
        return rows

    def held(self, kinds=KINDS, now=NOW):
        window = dc.trial_window(dc.read_json_file(self.d.bin / dc.LIMITS_NAME))
        ok, rows, _leak = df.read_review_log(self.f.fd, df.local_metas(self.f.fd))
        self.assertTrue(ok)
        return df.holds(self.f.fd, now, df.local_metas(self.f.fd), rows, kinds, window=window)

    def run_feeder_held(self):
        self.f.add("d2-20261224-01", kind="table_extract")
        self.f.run()
        return not (self.d.share_in / "d2-20261224-01").exists()

    def assert_hydrogen_held(self, held):
        for kind in HYDROGEN_KINDS:
            self.assertEqual(held.get(kind), "HOLD_MODEL", kind)
        self.assertNotIn("cross_check", held)

    def test_a_this_window_counts_stay(self):
        self.d.limits(approved=TRIAL_APPROVED, expires=TRIAL_EXPIRES)
        self.hydrogen_five()
        self.assert_hydrogen_held(self.held())
        self.assertTrue(self.run_feeder_held())
        self.assertTrue(any("HOLD_MODEL" in line for line in self.f.codes()))

    def test_b_approved_time_is_not_the_window(self):
        self.d.limits(approved="2026-12-29 00:00:00 KST", expires=TRIAL_EXPIRES)
        self.hydrogen_five()
        self.assert_hydrogen_held(self.held())

    def test_c_earlier_window_results_left_out(self):
        self.d.limits(approved="2026-12-30 17:00:00 KST", expires=NEXT_EXPIRES)
        self.hydrogen_five()
        held = self.held()
        for kind in HYDROGEN_KINDS:
            self.assertNotIn(kind, held)
        self.assertFalse(self.run_feeder_held())

    def test_d_missing_broken_or_unreadable_limits_count_everything(self):
        self.hydrogen_five()
        cases = (("missing", None), ("broken", b"{not json"), ("expires", "soon"))
        for name, value in cases:
            with self.subTest(case=name):
                path = self.d.bin / dc.LIMITS_NAME
                if value is None:
                    path.unlink(missing_ok=True)
                elif isinstance(value, bytes):
                    path.write_bytes(value)
                else:
                    self.d.limits(expires=value)
                self.assertIsNone(dc.trial_window(dc.read_json_file(path)))
                self.assert_hydrogen_held(self.held())
        (self.d.bin / dc.LIMITS_NAME).unlink()
        self.assertTrue(self.run_feeder_held())
        self.assertTrue(any("HOLD_MODEL" in line for line in self.f.codes()))

    def test_d2_window_start_edge_and_after_the_end(self):
        self.d.limits(expires=NEXT_EXPIRES)
        start = dc.parse_kst_seconds(NEXT_EXPIRES) - timedelta(days=14)
        self.assertEqual(dc.trial_window(dc.read_json_file(self.d.bin / dc.LIMITS_NAME))[0], start)
        for started, counted in ((start, False), (start + timedelta(seconds=1), True),
                                 (dc.parse_kst_seconds(NEXT_EXPIRES) + timedelta(days=1), True)):
            with self.subTest(started=started):
                self.hydrogen_five([dc.kst_stamp(started)] * 5)
                held = self.held()
                if counted:
                    self.assertEqual(held.get("ledger_draft"), "HOLD_MODEL")
                else:
                    self.assertNotIn("ledger_draft", held)

    def test_e_missing_started_is_counted(self):
        self.d.limits(expires=NEXT_EXPIRES)
        self.hydrogen_five([None] * 5)
        self.assert_hydrogen_held(self.held())
        self.hydrogen_five(["not a time"] * 5)
        self.assert_hydrogen_held(self.held())

    def test_f_unreviewed_after_72_hours_per_window_backlog_always(self):
        self.d.limits(expires="2027-01-01 00:00:00 KST")  # start 2026-12-18 00:00:00
        for number in range(5):
            self.f.result("d2-20261219-%02d" % number, "table_extract", ended=NOW - timedelta(hours=73),
                          started="2026-12-10 09:00:00 KST")
        held = self.held()
        self.assertEqual(held["table_extract"], "BACKLOG_HOLD")
        for number in range(5):
            self.f.result("d2-20261219-%02d" % number, "table_extract", ended=NOW - timedelta(hours=73),
                          started="2026-12-20 09:00:00 KST")
        self.assertEqual(self.held()["table_extract"], "HOLD_MODEL")

    def test_g_backlog_counts_earlier_window(self):
        self.d.limits(expires=NEXT_EXPIRES)
        for number in range(3):
            self.f.result("d2-20261216-%02d" % number, "table_extract", started=TRIAL_STARTS[number])
        held = self.held()
        self.assertEqual(held["table_extract"], "BACKLOG_HOLD")
        self.assertNotIn("cross_check", held)


class D2HoldToolBundleTests(D2Case):
    """gemini-d2hold H2: the three tool kinds are one hold group apart from the Neon text kinds."""

    def setUp(self):
        super().setUp()
        self.f = FeederBench(self.d)

    def five(self, kind, rejects=2):
        rows = []
        for number in range(5):
            job = "d2-20261222-%02d" % number
            self.f.result(job, kind, model=TOOL_KINDS_TABLE[kind]["model"])
            rows.append(self.f.review(job, kind, "REJECT" if number < rejects else "ADOPT"))
        return rows

    def held(self, rows):
        return df.holds(self.f.fd, NOW, df.local_metas(self.f.fd), rows, TOOL_KINDS_TABLE)

    def test_h_tool_rejects_hold_tools_only(self):
        held = self.held(self.five("web_scout"))
        self.assertEqual(held["web_scout"], "HOLD_MODEL")
        for kind in NEON_TEXT_KINDS:
            self.assertNotIn(kind, held)

    def test_i_neon_text_rejects_do_not_hold_tools(self):
        held = self.held(self.five("cross_check"))
        for kind in NEON_TEXT_KINDS:
            self.assertEqual(held[kind], "HOLD_MODEL", kind)
        self.assertNotIn("web_scout", held)

    def test_j_tool_backlog_holds_tools_only(self):
        for number in range(3):
            self.f.result("d2-20261223-%02d" % number, "web_scout", model="gemini-4-neon-high")
        held = self.held([])
        self.assertEqual(held, {"web_scout": "BACKLOG_HOLD"})

    def test_k_hold_group(self):
        for kind in ("public_calc", "code_draft", "web_scout"):
            self.assertEqual(dc.hold_group(kind, "gemini-4-neon-high"), "tools")
            self.assertEqual(dc.hold_group(kind, "gemini-4-hydrogen-low"), "tools")
        self.assertEqual(dc.TOOL_KINDS, ("public_calc", "code_draft", "web_scout"))
        for kind, model in (("cross_check", "gemini-4-neon-high"), ("table_extract", "gemini-4-hydrogen-low"),
                            ("x", "bad")):
            self.assertEqual(dc.hold_group(kind, model), dc.model_family(model))


# ---------------------------------------------------------------- gemini-d2hold H3: Windows notification tasks

REAL_TASKS = [
    "ActionCenterDeferralTask-{8166b52a-bacc-4cc9-8629-e67d2243dcee}",
    "ActionCenterRefreshForExpirationTask-{34462cbb-5332-464d-a8dc-a4192e098826}",
    "ActionCenterTriggerTask-128000000001627409-render-{d2ee4326-5983-4ee2-bdf3-17f5fd9a0536}",
    "InvestmentV2-GeminiD2Runner",
    "OneDrive Reporting Task-S-1-5-21-0-0-0-1003",
    "OneDrive Standalone Update Task-S-1-5-21-0-0-0-1003",
    "OneDrive Startup Task-S-1-5-21-0-0-0-1003",
    "SoftLandingCreativeManagementTask",
    "SoftLandingDeferralTask-{2e95c1a1-01e9-4a2e-9eb4-47ee2ac986b9}",
    "SoftLandingRefreshForExpirationTask-{c3a2912e-ed52-4cf8-b47e-2d0c47b56e7a}",
    "SoftLandingTriggerTask-128000000001615609-render-{931a9deb-d94a-4b96-a6d5-0d79f90cc65e}",
]
GUID = "{0f1e2d3c-4b5a-6978-8796-a5b4c3d2e1f0}"


class D2HoldNoiseTaskTests(unittest.TestCase):
    """gemini-d2hold H3: names that fully match the two notification task forms are left out of "tasks" only."""

    def expect(self, tasks=REAL_TASKS):
        return {"schema": dc.EXPECT_SCHEMA, "tasks": list(tasks), "run": [], "runonce": [], "startup": [],
                "transient_ok": ["InvestmentV2-GeminiD2BoxTest"]}

    @staticmethod
    def seen(tasks, run=()):
        return {"tasks": list(tasks), "run": list(run), "runonce": [], "startup": []}

    def test_l_renamed_notification_tasks_match(self):
        have = [
            "ActionCenterDeferralTask-{11111111-2222-3333-4444-555555555555}",
            "ActionCenterRefreshForExpirationTask-{AAAAAAAA-bbbb-CCCC-dddd-EEEEEEEEEEEE}",
            "ActionCenterTriggerTask-1-render-{99999999-8888-7777-6666-555555555555}",
            "InvestmentV2-GeminiD2Runner",
            "OneDrive Reporting Task-S-1-5-21-0-0-0-1003",
            "OneDrive Standalone Update Task-S-1-5-21-0-0-0-1003",
            "OneDrive Startup Task-S-1-5-21-0-0-0-1003",
            "SoftLandingCreativeManagementTask",
            "SoftLandingDeferralTask-{12345678-abcd-ef01-2345-6789abcdef01}",
            "SoftLandingRefreshForExpirationTask-{fedcba98-7654-3210-fedc-ba9876543210}",
            "SoftLandingTriggerTask-999999999999999999999999999999-render-" + GUID,
            "SoftLandingDeferralTask-" + GUID,
            "ActionCenterTriggerTask-42-render-" + GUID,
            "InvestmentV2-GeminiD2BoxTest",
        ]
        self.assertIsNone(dr.compare_expect(self.expect(), self.seen(have)))
        self.assertIsNone(dr.compare_expect(self.expect(), self.seen(REAL_TASKS)))

    def test_m_other_changes_still_latch(self):
        cases = {
            "creative added": REAL_TASKS + ["SoftLandingCreativeManagementTask2"],
            "creative removed": [name for name in REAL_TASKS if name != "SoftLandingCreativeManagementTask"],
            "not a guid": REAL_TASKS + ["ActionCenterDeferralTask-{not-a-guid}"],
            "tail": REAL_TASKS + ["ActionCenterDeferralTask-" + GUID + "x"],
            "head": REAL_TASKS + ["XActionCenterDeferralTask-" + GUID],
            "no number": REAL_TASKS + ["ActionCenterTriggerTask--render-" + GUID],
            "other name": REAL_TASKS + ["EvilTask-" + GUID],
            "onedrive removed": [name for name in REAL_TASKS if not name.startswith("OneDrive Startup")],
            "runner removed": [name for name in REAL_TASKS if name != "InvestmentV2-GeminiD2Runner"],
            "non-ascii digit": REAL_TASKS + ["ActionCenterTriggerTask-\u0661-render-" + GUID],
        }
        for name, have in cases.items():
            with self.subTest(case=name):
                self.assertEqual(dr.compare_expect(self.expect(), self.seen(have)), "EXPECT_CHANGED")
        with self.subTest(case="creative missing on the expected side"):
            want = [name for name in REAL_TASKS if name != "SoftLandingCreativeManagementTask"]
            self.assertEqual(dr.compare_expect(self.expect(want), self.seen(REAL_TASKS)), "EXPECT_CHANGED")
        with self.subTest(case="same form under run"):
            self.assertEqual(dr.compare_expect(self.expect(), self.seen(REAL_TASKS, run=["SoftLandingDeferralTask-"
                                                                                        + GUID])),
                             "EXPECT_CHANGED")

    def test_patterns_are_code_constants(self):
        source = (SCRIPTS / "gemini_d2_runner.py").read_text(encoding="ascii")
        self.assertEqual(len(dr.NOISE_TASK_RES), 2)
        for pattern in dr.NOISE_TASK_RES:
            self.assertTrue(pattern.flags & re.ASCII)
        self.assertIn("pattern.fullmatch(name)", source)
        self.assertNotIn(".search(name)", source)


# ---------------------------------------------------------------- gemini-d2hold H4: projects file at install

PROJECTS_BYTES = b'{\n  "id": "default-cli-project",\n  "name": "CLI Project",\n  "projectResources": {}\n}'


class D2HoldRegisterTextTests(unittest.TestCase):
    """gemini-d2hold H4: registration script text (static only; the script is never run)."""

    def setUp(self):
        self.text = REGISTER_PS1.read_text(encoding="ascii")
        self.step = self.text[self.text.index("$Step = '6-projects'"):self.text.index("$Step = '7-expect'")]

    def test_o_projects_step_after_setup_low(self):
        self.assertLess(self.text.index("& $PyExe -I -S $RunnerPath --setup-low"),
                        self.text.index("$Step = '6-projects'"))
        self.assertEqual(len(PROJECTS_BYTES), 84)
        self.assertEqual(dc.sha256_bytes(PROJECTS_BYTES).upper(),
                         "66C15B284796CA599D42B844C2870FA40ABD8D41BE2422B30B372B198C8D135D")
        self.assertIn("'66C15B284796CA599D42B844C2870FA40ABD8D41BE2422B30B372B198C8D135D'", self.step)
        literal = re.search(r'\$projectsText = "(.*)"\r?\n', self.step).group(1)
        rebuilt = literal.replace("`n", "\n").replace('`"', '"').encode("ascii")
        self.assertEqual(rebuilt, PROJECTS_BYTES)
        self.assertIn("$Utf8.GetBytes($projectsText)", self.step)
        self.assertIn("$Utf8 = New-Object Text.UTF8Encoding($false)", self.text)
        self.assertIn("[IO.File]::Open($projectsFile, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)", self.step)
        for word in ("PROJECTS_FILE_KEPT", "PROJECTS_FILE_BAD", "PROJECTS_FILE OK", "Get-Item", "ReparsePoint",
                     "-ErrorAction SilentlyContinue", "home\\.gemini\\config\\projects", "default-cli-project.json"):
            self.assertIn(word, self.step)
        for word in ("icacls", "Set-Content", "WriteAllBytes", "WriteAllText", "Test-Path -LiteralPath", "setintegritylevel"):
            self.assertNotIn(word, self.step)
        self.assertIn("6-projects", self.text[:self.text.index("param(")])
        self.assertIn("PLAN 6-projects", self.text)


# ---------------------------------------------------------------- gemini-d2hold H5: web address regex is ASCII

class D2HoldUrlAsciiTests(D2Case):
    def setUp(self):
        super().setUp()
        self.ctx = dc.RecheckContext(self.d.b.cfg, WORDS, {}, NOW)

    def narrow_rules(self, text):
        job = {"kind": "table_extract", "task": TASK, "excerpt": ""}
        return dc.recheck(job, [("public", "a.md", text.encode("utf-8"))], self.ctx, KINDS)

    def test_p_non_ascii_letters_do_not_make_an_address(self):
        self.assertTrue(dc.WEB_URL_RE.flags & re.ASCII)
        for text in ("https://a.\u212aom/12345678901\n", "https://a.co\u017f/10490169180\n"):
            with self.subTest(text=text):
                self.assertIn("P3_NARROW", self.narrow_rules(text))
        self.assertIsNone(dc.WEB_URL_RE.fullmatch("https://a.\u212aom/1"))
        self.assertEqual(dc.WEB_URL_RE.match("https://a.co\u017f/10490169180").group(0), "https://a.co")
        self.assertNotIn("P3_NARROW", self.narrow_rules("https://A.COM/10490169180\n"))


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
