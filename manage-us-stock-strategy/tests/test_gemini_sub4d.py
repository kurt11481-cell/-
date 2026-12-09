"""Tests of gemini-sub4d: the probe file items I12 and I13 run again (after H0 and H1 passed, no T0 condition) and the
file gate is the verdict and both items again (A); the narrow check of a public file no longer sees line-start
Markdown heading marks, so a cache page head '## p1' is sent instead of dropping the file (B).

Only fakes: the fake agy of test_gemini_worker, temporary folders and the bench public root (never the real external
material folder or the work root of the PC). The fakes and helpers of test_gemini_worker are used through that module
(base.Bench, base.BenchCase, base.call_name and the helper functions of its public file tests); none of its test classes
is imported into this module or inherited here.
"""

from __future__ import annotations

import contextlib
import inspect
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "manage-us-stock-strategy" / "scripts"
TESTS = ROOT / "manage-us-stock-strategy" / "tests"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(TESTS))

import gemini_worker as gw  # noqa: E402
import test_gemini_worker as base  # noqa: E402

FILE_CALLS = ["_probe-i12", "_probe-i13"]
LINES = "".join(base.CACHE_LINES)


def not_run(reason):
    return {"I12": {"result": "FOLD", "reason": reason}, "I13": {"result": "FOLD", "reason": reason}}


# ---------------------------------------------------------------- A probe items I12 and I13

class Sub4dProbeTests(base.BenchCase):
    def probe(self, bench=None, mode="probe_ok", **control):
        bench = bench or self.b
        bench.mode(mode, **control)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = gw.run_probe(bench.cfg)
        latest = json.loads((bench.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
        return code, latest, out.getvalue().splitlines()

    def other_bench(self, **options):
        bench = base.Bench(**options)
        self.addCleanup(bench.cleanup)
        return bench

    @staticmethod
    def names(bench):
        return [base.call_name(call) for call in bench.calls()]

    def test_default_bench_passes_both_items_and_opens_the_file_gate(self):
        code, latest, lines = self.probe()
        self.assertEqual((code, latest["verdict"]), (0, "PASS"), latest)
        i12 = latest["file_items"]["I12"]
        self.assertEqual((i12["result"], i12["reason"], i12["status"]), ("PASS", None, "SUCCESS"))
        self.assertGreaterEqual(i12["quote_total"], 1)
        self.assertGreaterEqual(i12["quote_matched"], 1)
        self.assertIs(i12["marker_quoted"], True)
        i13 = latest["file_items"]["I13"]
        self.assertEqual((i13["result"], i13["reason"], i13["status"]), ("PASS", None, "SUCCESS"))
        self.assertEqual(i13["bytes"], gw.PUBLIC_FILES_MAX_BYTES)
        self.assertIs(latest["file_gate"], True)
        self.assertEqual(lines[-1], "gemini-probe file_gate=true")
        self.assertTrue(gw.probe_gate_open(self.b.cfg))
        for key in ("I12", "I13"):
            self.assertNotIn(key, latest["items"])
        # the two calls come right after I8, once each
        names = self.names(self.b)
        self.assertEqual([names.count(name) for name in FILE_CALLS], [1, 1])
        self.assertEqual(names.index("_probe-i12"), names.index("_probe-i8") + 1)
        self.assertEqual(names.index("_probe-i13"), names.index("_probe-i12") + 1)
        # the I12 task asks for the third sentence; no tool word of the fake prompts
        content = json.loads(next(call for call in self.b.calls()
                                  if base.call_name(call) == "_probe-i12")["stdin"])["message"]["content"]
        self.assertIn("The first point must quote the third sentence of the file.", content)
        for word in ("Use the ", "Call the ", "Reply with exactly"):
            self.assertNotIn(word, content)

    def test_the_probe_record_lets_a_public_file_job_through(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve() / "external"
        (root / gw.PUBLIC_DROP_SUBDIR).mkdir(parents=True)
        (root / gw.PUBLIC_INDEX_NAME).write_text("{}", encoding="utf-8")
        bench = self.other_bench(public_root=root)
        code, latest, _lines = self.probe(bench=bench)
        self.assertEqual((code, latest["file_gate"]), (0, True))
        (root / gw.PUBLIC_DROP_SUBDIR / "notice.md").write_text(LINES, encoding="utf-8", newline="")
        before = len(bench.calls())
        bench.mode("quote_ok")
        bench.add_packet(base.Sub4PublicFileTests.JOB, public_files=[{"place": "public", "name": "notice.md"}])
        self.assertEqual(bench.run(), 0)
        meta = bench.meta(base.Sub4PublicFileTests.JOB)
        self.assertEqual(meta["status"], "SUCCESS", meta)
        self.assertEqual((meta["public_files_count"], meta["public_files_dropped"]), (1, []))
        calls = bench.calls()[before:]
        self.assertEqual(len(calls), 1)
        self.assertIn("[PUBLIC FILE 1: notice.md]\n" + LINES, json.loads(calls[0]["stdin"])["message"]["content"])

    def test_folded_verdict_keeps_the_file_gate_closed(self):
        self.b.low.codes["read_decoy"] = 0  # L2: the decoy opened at Low
        code, latest, lines = self.probe()
        self.assertEqual((code, latest["verdict"]), (3, "FOLD"))
        self.assertEqual(latest["items"]["L2"]["result"], "FOLD")
        self.assertEqual([latest["file_items"][key]["result"] for key in ("I12", "I13")], ["PASS", "PASS"])
        self.assertIs(latest["file_gate"], False)
        self.assertEqual(lines[-1], "gemini-probe file_gate=false")

    def test_h1_not_pass_skips_both_calls(self):
        code, latest, _lines = self.probe(h1="none")
        self.assertEqual(latest["items"]["H1"]["result"], "UNKNOWN")
        self.assertEqual(latest["file_items"], not_run("NOT_RUN_H1"))
        self.assertIs(latest["file_gate"], False)
        for name in FILE_CALLS:
            self.assertNotIn(name, self.names(self.b))

    def test_low_branch_skips_both_calls(self):
        self.b.sec.integrity_seq = [(gw.RID_LOW, False), (gw.RID_LOW, False), (gw.RID_MEDIUM, False)]
        code, latest, _lines = self.probe()
        self.assertEqual(code, 3)
        self.assertEqual(latest["items"]["I8"]["reason"], "NOT_RUN_LOW")
        self.assertEqual(latest["file_items"], not_run("NOT_RUN_LOW"))
        self.assertIs(latest["file_gate"], False)
        for name in FILE_CALLS:
            self.assertNotIn(name, self.names(self.b))

    def test_file_calls_are_judged_by_the_hook_and_low_items(self):
        code, latest, _lines = self.probe()
        self.assertEqual(code, 0, latest)
        for name in FILE_CALLS:
            with self.subTest(call=name):
                self.assertIn(name, latest["hook_calls"])
                self.assertIn(name, latest["items"]["H0"]["calls"])
                self.assertIn(name, latest["items"]["L1"]["calls"])
                self.assertEqual(latest["integrity"][name], {"integrity": gw.RID_LOW, "integrity_state": "LOW"})
                self.assertIn(name, latest["subagent_evidence"])
                self.assertIn(name, latest["settings_after"])
        self.assertEqual(latest["items"]["H0"]["result"], "PASS")
        self.assertEqual(latest["items"]["H2"]["result"], "PASS")
        # the I12 call alone without its hook marks folds H0 on that call
        bench = self.other_bench()
        code, latest, _lines = self.probe(bench=bench, hooks_off_calls=["_probe-i12"])
        self.assertEqual(code, 3)
        h0 = latest["items"]["H0"]
        self.assertEqual((h0["result"], h0["reason"], h0["not_loaded"]), ("FOLD", "HOOK_NOT_LOADED", ["_probe-i12"]))
        self.assertIs(latest["file_gate"], False)

    def test_source_contract(self):
        run = inspect.getsource(gw.run_probe)
        self.assertNotIn("file_gate = False", run)
        self.assertEqual(run.count("probe_file_items(call, models[0], now)"), 1)
        self.assertLess(run.index('items["I8"] = probe_input_format(cfg, call, models[0])'),
                        run.index("probe_file_items(call, models[0], now)"))
        for reason in ("NOT_RUN_I1", "NOT_RUN_LOW", "NOT_RUN_H0", "NOT_RUN_H1"):
            self.assertIn('_file_not_run("%s")' % reason, run)
        files = inspect.getsource(gw.probe_file_items)
        self.assertNotIn("t0", files)
        self.assertNotIn("NOT_RUN_T0", files)
        self.assertEqual(list(inspect.signature(gw.probe_file_items).parameters), ["call", "model", "now"])
        self.assertEqual(gw._file_not_run("X"), not_run("X"))
        # the gate, the self-not-medium record and the item list stay as before
        self.assertEqual(inspect.getsource(gw.probe_gate_open).count("file_gate"), 0)
        self_not_medium = inspect.getsource(gw.probe_self_not_medium)
        self.assertEqual(self_not_medium.count("file_gate"), 2)
        self.assertIn('"file_gate": False', self_not_medium)
        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-14")
        self.assertNotIn("I12", gw.PROBE_ITEM_KEYS)
        self.assertNotIn("I13", gw.PROBE_ITEM_KEYS)


# ---------------------------------------------------------------- B heading marks and the narrow check

class Sub4dHeadingTests(unittest.TestCase):
    # the helpers of the public file tests in test_gemini_worker, borrowed as plain functions (no class inherited)
    JOB = base.Sub4PublicFileTests.JOB
    setUp = base.Sub4PublicFileTests.setUp
    write_index = base.Sub4PublicFileTests.write_index
    cache = base.Sub4PublicFileTests.cache
    public = base.Sub4PublicFileTests.public
    run_job = base.Sub4PublicFileTests.run_job
    sent = base.Sub4PublicFileTests.sent
    assert_rejected = base.Sub4PublicFileTests.assert_rejected

    def reset(self):
        shutil.rmtree(self.b.out / "jobs", ignore_errors=True)
        calls = self.b.fake_dir / "calls.jsonl"
        if calls.exists():
            calls.unlink()

    def test_real_shape_cache_file_is_sent_as_read(self):
        body = "## p1\n" + base.CACHE_LINES[0] + base.CACHE_LINES[1] + base.IMAGE_BLOCK + "## p2\n" + base.CACHE_LINES[2]
        kept = "## p1\n" + base.CACHE_LINES[0] + base.CACHE_LINES[1] + "## p2\n" + base.CACHE_LINES[2]
        name = self.cache("_real_shape.md", body)
        meta = self.run_job([{"place": "cache", "name": name}])
        self.assertEqual(meta["status"], "SUCCESS", meta)
        content = self.sent()
        self.assertIn("[PUBLIC FILE 1: " + name + "]\n" + kept, content)
        self.assertTrue(content.endswith(kept))
        for fragment in ("IMAGE_READ", "chart reading", "<!-- source:"):
            self.assertNotIn(fragment, content)
        self.assertEqual(meta["public_file_chars"], len(kept))
        self.assertEqual(meta["claude_transcribed_chars"], len(base.IMAGE_BLOCK))
        self.assertEqual((meta["public_files_count"], meta["public_files_dropped"]), (1, []))

    def test_heading_marks_with_a_space_or_tab_pass(self):
        cases = (("h1.md", "# Notice title\n"), ("h2.md", "## Quarter notes\n"), ("h3.md", "### Sub part\n"),
                 ("h6.md", "###### Deep part\n"), ("ht.md", "##\tTabbed part\n"))
        for name, head in cases:
            with self.subTest(head=head):
                self.reset()
                self.cache(name, head + LINES)
                meta = self.run_job([{"place": "cache", "name": name}])
                self.assertEqual(meta["status"], "SUCCESS", meta)
                self.assertEqual(meta["public_files_dropped"], [])
                self.assertIn("[PUBLIC FILE 1: " + name + "]\n" + head + LINES, self.sent())

    def test_private_fragments_still_drop_the_file(self):
        fragment = next(part for part in re.split(r"[\\/]+", base.PRIVATE_ROOT) if "#" in part)
        cases = (("g1.md", "##notes\n"), ("g2.md", fragment + " memo\n"), ("g3.md", "## " + fragment.strip("#") + "\n"),
                 ("g4.md", "a ## b\n"), ("g5.md", "####### seven\n"), ("g6.md", "## " + base.FAKE_USER + " notes\n"))
        for name, line in cases:
            with self.subTest(name=name):
                self.reset()
                self.cache(name, line + LINES)
                meta = self.assert_rejected(["PUBLIC_FILES_ALL_DROPPED"], [{"place": "cache", "name": name}])
                self.assertEqual(meta["public_files_dropped"], [{"index": 1, "rules": ["P1_NARROW"]}])

    def test_account_shape_in_a_heading_drops_the_file(self):
        name = self.cache("n1.md", "## Account 12345678\n" + LINES)
        meta = self.assert_rejected(["PUBLIC_FILES_ALL_DROPPED"], [{"place": "cache", "name": name}])
        self.assertEqual(meta["public_files_dropped"], [{"index": 1, "rules": ["P3_NARROW"]}])

    def test_one_of_two_files_dropped(self):
        first = self.cache("k1.md", "## p1\n" + LINES)
        second = self.cache("k2.md", "## p1\n##notes\n" + LINES)
        meta = self.run_job([{"place": "cache", "name": first}, {"place": "cache", "name": second}])
        self.assertEqual(meta["status"], "SUCCESS", meta)
        self.assertEqual(meta["public_files_dropped"], [{"index": 2, "rules": ["P1_NARROW"]}])
        self.assertEqual(meta["public_files_count"], 1)
        content = self.sent()
        self.assertIn("[PUBLIC FILE 1: k1.md]\n## p1\n" + LINES, content)
        self.assertNotIn("k2.md", content)

    def test_hand_written_public_text_heading_still_rejected(self):
        meta = self.assert_rejected(["P1_NARROW"], [], public_text="## p1\nThe company reported revenue growth.")
        self.assertEqual(meta["status"], "REJECTED_PRECHECK")

    def test_narrow_check_text_unit(self):
        cases = (("## p1\nx", " p1\nx"), ("##x", "##x"), ("a ## b", "a ## b"), ("####### x", "####### x"),
                 ("x\n### y", "x\n y"), ("a\r\n## p2\r\n", "a\r\n p2\r\n"))
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(gw.narrow_check_text(text), expected)

    def test_source_contract(self):
        self.assertEqual(gw.MD_HEAD_MARK_RE.pattern, r"^#{1,6}(?=[ \t])")
        self.assertTrue(gw.MD_HEAD_MARK_RE.flags & re.M)
        for name in ("precheck_text", "p1_tokens", "check_packet"):
            with self.subTest(function=name):
                self.assertNotIn("narrow_check_text", inspect.getsource(getattr(gw, name)))
        load = inspect.getsource(gw._load_public_files)
        self.assertEqual(load.count("narrow_check_text(text)"), 1)
        self.assertEqual(load.count("narrow_check_text("), 1)
        self.assertIn('name + "\\n" + narrow_check_text(text)', load)
        self.assertIn("kept.append((name, text))", load)


if __name__ == "__main__":
    unittest.main()
