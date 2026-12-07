"""ceo_view_extract.py (ceo-view): read-only rebuild of the CEO operations dashboard data.

Synthetic task files in temp folders only: no real dev-board content, company data, balances, quantities or
account values. Every number used in the masking tests is invented.
"""

from __future__ import annotations

import ast
import contextlib
import hashlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import ceo_view_extract as ex  # noqa: E402

SCRIPT = Path(ex.__file__).resolve()
NOW = "2026-12-01T09:00:00+09:00"

# Pilot (Library copy, sha256 ae742f8b...) constants and regex sources, as written in
# docs/claude/ceo-view-builder-prompt.md. The repo script stores them as \uXXXX escapes; behaviour must match.
PILOT_LINES = ["실행", "전략", "배움", "체력", "눈"]
PILOT_STREAM_TO_LINE = {"policy": "전략", "recon": "실행", "cards": "전략",
                        "strategy": "전략", "external": "눈", "system": "체력"}
PILOT_TAGS = ["기대대로", "다름", "아직 모름"]
# ceo-mask 2026-12-07: 원+조사 가리기로 바뀜(시범 명세 docs/claude/ceo-view-builder-prompt.md 95행은 옛 판)
PILOT_MONEY = [
    r"[$₩]\s?\d[\d,]*(?:\.\d+)?",
    r"\d[\d,]*(?:\.\d+)?\s?(?:만원|억원|억|원|달러|USD|KRW)(?:(?=(?:에서|으로|이다|이고|이며|정도|가량|어치|까지|씩|을|를|이|가|은|는|의|에|로|과|와|도|만))|(?![가-힣]))",
]
PILOT_SHARES = r"(?<![\d.])(\d{2,}(?:,\d{3})*)\s?주(?!\s?(?:신고가|신저가|동안|하한|미달|뒤|창|빈도|일몰|넘게|간|차|마다|째))"
PILOT_QTY = r"수량\s?\d[\d,]*"
PILOT_MONEYWORD = r"(잔액|잔고|평가액|주문가능액|예수금|고점|금액|정산|원금)\s?[:=]?\s?\d[\d,]*(?:\.\d+)?"
PILOT_BIGNUM = r"(?<![A-Za-z0-9_.,:/-])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{3,}(?:\.\d+)?)(?![\d.,:/-]?\d)(?![A-Za-z_])(?!\s?(?:건|개|행|자|세션|일|년|월|%|분|초|시|번|회|줄|쪽|바이트|B\b|KB|MB|원|종목|명|차|단계|판|호|장|쌍|줄기|줄로))"
PILOT_META_LABELS = ["기준 시각(KST)", "관제판 마지막 갱신", "작업 수", "열린 일", "뽑은 스크립트 sha256",
                     "ceo_view_extract.py"]

_UESC = re.compile(r"\\u([0-9a-fA-F]{4})")


def _unescape(pattern: str) -> str:
    return _UESC.sub(lambda m: chr(int(m.group(1), 16)), pattern)


def _write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


TASK_A = {
    "title": "가짜 작업 A",
    "plain": "가짜 작업 A 쉬운 이름",
    "why": "시험용",
    "status": "active",
    "line": "배움",
    "stream": "system",
    "updatedAt": "2026-11-30T10:00:00+09:00",
    "ask": "물어볼 것",
    "next": "다음 할 일",
    "resume": {"type": "date", "date": "2026-12-05", "after": ["x", "y"]},
    "doc": "docs/claude/fake.md",
}
TASK_B = {
    "title": "가짜 작업 B",
    "status": "done",
    "stream": "recon",
    "doneAt": "2026-11-28",
    "updatedAt": "2026-11-29T08:00:00+09:00",
    "ask": "끝난 일의 질문",
    "next": "끝난 일의 다음",
    "result": "결과 한 줄",
    "resultTag": "기대대로",
    "recheckDate": "2026-12-29",
    "recheckWhat": "다시 볼 것",
}


class CeoViewExtractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ceo_view_test_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run(self, inp: Path, out: Path, now=NOW):
        buf_out, buf_err = io.StringIO(), io.StringIO()
        argv = ["--in", str(inp), "--out", str(out)]
        if now is not None:
            argv += ["--now", now]
        with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
            rc = ex.main(argv)
        return rc, buf_out.getvalue(), buf_err.getvalue()

    # (가) shape
    def test_shape_rows_meta_and_sha(self):
        inp = self.tmp / "in"
        _write(inp / "tasks" / "b.json", TASK_B)
        _write(inp / "tasks" / "a.json", TASK_A)
        _write(inp / "meta" / "board.json", {"updatedAt": "2026-11-27T16:45:00+09:00"})
        out = self.tmp / "o" / "ceo-view.json"
        out.parent.mkdir()
        rc, stdout, _ = self._run(inp, out)
        self.assertEqual(rc, 0)
        self.assertEqual(stdout.strip(), "OK rows=2 open=1 out=%s" % out)
        raw = out.read_bytes()
        self.assertNotIn(b"\r\n", raw)
        doc = json.loads(raw.decode("utf-8"))
        self.assertEqual(sorted(doc), ["meta", "rows"])
        self.assertEqual([r["id"] for r in doc["rows"]], ["a", "b"])
        self.assertEqual(list(doc["rows"][0]), [
            "id", "name", "title", "why", "status", "open", "line", "lineSet", "stream", "doneAt", "doneAtGuess",
            "updatedAt", "deadline", "ask", "next", "resumeType", "resumeDate", "resumeAfter", "doc", "result",
            "resultTag", "recheckDate", "recheckWhat"])
        meta = doc["meta"]
        self.assertEqual([m["label"] for m in meta], PILOT_META_LABELS)
        self.assertEqual(meta[0]["value"], NOW)
        self.assertEqual(meta[1]["value"], "2026-11-27T16:45:00+09:00")
        self.assertEqual(meta[2]["value"], "2")
        self.assertEqual(meta[3]["value"], "1")
        code = SCRIPT.read_bytes()
        self.assertEqual(meta[4]["value"], hashlib.sha256(code).hexdigest())
        self.assertEqual(meta[5]["value"], code.decode("utf-8"))
        self.assertEqual((meta[5]["type"], meta[5]["lang"]), ("code", "python"))
        a = doc["rows"][0]
        self.assertEqual(a["name"], "가짜 작업 A 쉬운 이름")
        self.assertEqual(a["resumeType"], "date")
        self.assertEqual(a["resumeDate"], "2026-12-05")
        self.assertEqual(a["resumeAfter"], "x,y")
        self.assertEqual(a["doc"], "docs/claude/fake.md")

    def test_board_missing_is_visible(self):
        inp = self.tmp / "in"
        _write(inp / "tasks" / "a.json", TASK_A)
        out = self.tmp / "out.json"
        rc, _, _ = self._run(inp, out)
        self.assertEqual(rc, 0)
        meta = json.loads(out.read_text(encoding="utf-8"))["meta"]
        self.assertEqual(meta[1]["value"], "확인 필요")

    def test_default_now_is_kst(self):
        inp = self.tmp / "in"
        _write(inp / "tasks" / "a.json", TASK_A)
        out = self.tmp / "out.json"
        rc, _, _ = self._run(inp, out, now=None)
        self.assertEqual(rc, 0)
        meta = json.loads(out.read_text(encoding="utf-8"))["meta"]
        self.assertTrue(meta[0]["value"].endswith("+09:00"))

    def test_no_tasks_returns_2_and_writes_nothing(self):
        inp = self.tmp / "in"
        (inp / "tasks").mkdir(parents=True)
        out = self.tmp / "out.json"
        rc, stdout, stderr = self._run(inp, out)
        self.assertEqual(rc, 2)
        self.assertIn("NO_TASKS", stderr)
        self.assertEqual(stdout, "")
        self.assertFalse(out.exists())
        rc2, _, _ = self._run(self.tmp / "missing", out)
        self.assertEqual(rc2, 2)
        self.assertFalse(out.exists())

    # (나) wrapped documents
    def test_wrapped_document_gives_same_rows(self):
        plain_in, wrap_in = self.tmp / "plain", self.tmp / "wrap"
        for name, task in (("a", TASK_A), ("b", TASK_B)):
            _write(plain_in / "tasks" / (name + ".json"), task)
            _write(wrap_in / "tasks" / (name + ".json"), {"data": task, "version": 3})
        out1, out2 = self.tmp / "o1.json", self.tmp / "o2.json"
        self.assertEqual(self._run(plain_in, out1)[0], 0)
        self.assertEqual(self._run(wrap_in, out2)[0], 0)
        rows1 = json.loads(out1.read_text(encoding="utf-8"))["rows"]
        rows2 = json.loads(out2.read_text(encoding="utf-8"))["rows"]
        self.assertEqual(rows1, rows2)

    # (다) line
    def test_line_set_and_stream_fallback(self):
        for line in PILOT_LINES:
            r = ex.row("t", {"status": "active", "line": line, "stream": "recon"})
            self.assertEqual((r["line"], r["lineSet"]), (line, True))
        expected = {"policy": "전략", "cards": "전략", "strategy": "전략", "recon": "실행",
                    "external": "눈", "system": "체력", "other": "체력", None: "체력"}
        for stream, line in expected.items():
            for bad in (None, "엉뚱", "dev"):
                t = {"status": "active", "stream": stream}
                if bad is not None:
                    t["line"] = bad
                r = ex.row("t", t)
                self.assertEqual((r["line"], r["lineSet"]), (line, False), (stream, bad))
                self.assertEqual(r["stream"], stream)

    # (라) done date, ask/next
    def test_done_date_and_guess(self):
        r = ex.row("t", {"status": "done", "doneAt": "2026-11-30T10:00:00+09:00", "updatedAt": "2026-12-01"})
        self.assertEqual((r["doneAt"], r["doneAtGuess"], r["open"]), ("2026-11-30", False, False))
        r = ex.row("t", {"status": "done", "updatedAt": "2026-11-29T08:00:00+09:00"})
        self.assertEqual((r["doneAt"], r["doneAtGuess"]), ("2026-11-29", True))
        r = ex.row("t", {"status": "done", "doneAt": "엉뚱한 값입니다", "updatedAt": "2026-11-29"})
        self.assertEqual((r["doneAt"], r["doneAtGuess"]), ("2026-11-29", True))
        r = ex.row("t", {"status": "done", "ask": "질문", "next": "다음"})
        self.assertEqual((r["ask"], r["next"]), (None, None))
        self.assertEqual((r["doneAt"], r["doneAtGuess"]), (None, True))

    def test_open_task_has_ask_next_and_no_done_date(self):
        for status in sorted(ex.OPEN):
            r = ex.row("t", {"status": status, "doneAt": "2026-11-30", "ask": "질문", "next": "다음"})
            self.assertTrue(r["open"])
            self.assertIsNone(r["doneAt"])
            self.assertFalse(r["doneAtGuess"])
            self.assertEqual((r["ask"], r["next"]), ("질문", "다음"))
        r = ex.row("t", {})
        self.assertEqual((r["status"], r["open"], r["name"]), ("?", False, "t"))

    # (마) masking (invented values)
    def test_mask_hides_money_and_quantities(self):
        cases = {
            "$1,234.56": "[금액]",
            "예산 3만원": "예산 [금액]",
            "잔고 9,876.5": "잔고 [금액]",
            "수량 12": "수량 [수량]",
            "150주": "[수량]",
            "합계 4,321": "합계 [숫자]",
            "번호 12345": "번호 [숫자]",
        }
        for src, want in cases.items():
            self.assertEqual(ex.mask(src), want, src)

    def test_mask_hides_amount_followed_by_unit_and_particle(self):
        cases = {
            "출금 1,250,000원을 확인": "출금 [금액]을 확인",
            "5000원이 남음": "[금액]이 남음",
            "300원에 샀다": "[금액]에 샀다",
            "1,000원으로": "[금액]으로",
            "2,500원과 3,000원": "[금액]과 [금액]",
            "1,234.5원은": "[금액]은",
            "99원을": "[금액]을",
            "50만원을 출금": "[금액]을 출금",
            "3억을 넘음": "[금액]을 넘음",
            "30억원이": "[금액]이",
            "1.5억원을": "[금액]을",
            "20달러에 삼": "[금액]에 삼",
        }
        for src, want in cases.items():
            self.assertEqual(ex.mask(src), want, src)
            self.assertNotRegex(ex.mask(src), r"\d", src)

    def test_mask_keeps_unit_words_that_are_not_amounts(self):
        for keep in ("3원짜리", "500원짜리", "오류 300 원인", "2 원인", "10개 원본", "120건 원문"):
            self.assertEqual(ex.mask(keep), keep, keep)

    def test_mask_keeps_years_versions_ids_and_counts(self):
        for keep in ("20주", "52주 신고가", "2026년", "2026", "v3.12.17", "cmsg_01ABC123", "0bd3dee", "fab690d",
                     "12건", "120건", "3단계"):
            self.assertEqual(ex.mask(keep), keep, keep)
        sentence = "20주 52주 신고가 2026년 v3.12.17 cmsg_01ABC123 0bd3dee 12건 3단계"
        self.assertEqual(ex.mask(sentence), sentence)
        self.assertIsNone(ex.mask(None))
        self.assertIsNone(ex.mask(5))

    def test_cut_masks_collapses_and_truncates(self):
        self.assertEqual(ex.cut("  잔고 9,876.5 \n 끝 ", 50), "잔고 [금액] 끝")
        # pilot behaviour: masking runs before whitespace is collapsed, so a wide gap after the word falls
        # through to the bare-number rule (still hidden, as [숫자]).
        self.assertEqual(ex.cut("잔고   9,876.5", 50), "잔고 [숫자]")
        long = ex.cut("가" * 200, 160)
        self.assertEqual(len(long), 160)
        self.assertTrue(long.endswith("…"))
        self.assertIsNone(ex.cut(None, 10))

    def test_free_text_fields_are_masked_in_rows(self):
        r = ex.row("t", {"status": "active", "title": "매수 150주", "why": "잔고 9,876.5", "ask": "$1,234.56",
                         "next": "수량 12", "result": "3만원", "recheckWhat": "합계 4,321"})
        self.assertEqual((r["title"], r["why"], r["ask"], r["next"], r["result"], r["recheckWhat"]),
                         ("매수 [수량]", "잔고 [금액]", "[금액]", "수량 [수량]", "[금액]", "합계 [숫자]"))

    # (바) resultTag and recheckDate
    def test_result_tag_and_recheck_date(self):
        for tag in PILOT_TAGS:
            self.assertEqual(ex.row("t", {"status": "done", "resultTag": tag})["resultTag"], tag)
        for bad in ("좋음", "기대 대로", "", None, 1):
            self.assertIsNone(ex.row("t", {"status": "done", "resultTag": bad})["resultTag"], bad)
        r = ex.row("t", {"status": "done", "recheckDate": "2026-12-29T10:00:00+09:00"})
        self.assertEqual(r["recheckDate"], "2026-12-29")
        for bad in ("없음", "2026-13-40", "12/29", None):
            self.assertIsNone(ex.row("t", {"status": "done", "recheckDate": bad})["recheckDate"], bad)
        self.assertIsNone(ex.row("t", {"status": "done"})["result"])
        self.assertIsNone(ex.row("t", {"status": "done", "resultTag": "좋음"})["result"])
        self.assertEqual(ex.row("t", {"status": "done", "result": "한 줄"})["result"], "한 줄")

    # fidelity: escaped constants and regex sources equal the pilot's text
    def test_escaped_text_matches_pilot(self):
        self.assertEqual(ex.LINES, PILOT_LINES)
        self.assertEqual(ex.STREAM_TO_LINE, PILOT_STREAM_TO_LINE)
        self.assertEqual(ex.TAGS, PILOT_TAGS)
        self.assertEqual([_unescape(rx.pattern) for rx in ex.MONEY], PILOT_MONEY)
        self.assertEqual(_unescape(ex.SHARES.pattern), PILOT_SHARES)
        self.assertEqual(_unescape(ex.QTY.pattern), PILOT_QTY)
        self.assertEqual(_unescape(ex.MONEYWORD.pattern), PILOT_MONEYWORD)
        self.assertEqual(_unescape(ex.BIGNUM.pattern), PILOT_BIGNUM)
        self.assertEqual(ex.mask("₩12,000"), "[금액]")
        self.assertEqual(ex.mask("3원짜리"), "3원짜리")

    # (사) hygiene
    def test_source_hygiene(self):
        raw = SCRIPT.read_bytes()
        raw.decode("ascii")  # raises if any non-ASCII byte
        src = raw.decode("ascii")
        tree = ast.parse(src)
        stdlib = getattr(sys, "stdlib_module_names", None) or {
            "argparse", "datetime", "glob", "hashlib", "json", "os", "re", "sys"}
        imported = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported += [a.name.split(".")[0] for a in node.names]
                self.assertIn(node, tree.body, "import below top level")
            elif isinstance(node, ast.ImportFrom):
                imported.append((node.module or "").split(".")[0])
                self.assertIn(node, tree.body, "import below top level")
        self.assertTrue(imported)
        for name in imported:
            self.assertIn(name, stdlib, name)
        writes = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open":
                mode = None
                if len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
                    mode = node.args[1].value
                for kw in node.keywords:
                    if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                        mode = kw.value.value
                if len(node.args) > 1 or any(kw.arg == "mode" for kw in node.keywords):
                    self.assertIsInstance(mode, str, "non-literal open mode")
                if mode and any(ch in mode for ch in "wax+"):
                    writes.append(node)
        self.assertEqual(len(writes), 1)
        target = writes[0].args[0]
        self.assertTrue(isinstance(target, ast.Attribute) and target.attr == "out"
                        and isinstance(target.value, ast.Name) and target.value.id == "a")
        for word in ("subprocess", "socket", "urllib", "requests", "http.client", "importlib", "__import__",
                     "auto_core", "write_text", "write_bytes", "shutil", "os.remove", "os.rename"):
            self.assertNotIn(word, src, word)


if __name__ == "__main__":
    unittest.main()
