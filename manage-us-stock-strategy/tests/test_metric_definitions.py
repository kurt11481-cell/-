"""docs/claude/metric-definitions.md 의 '코드 원본(이름)' 칸에 적힌 파일·이름이 코드에 있는지 본다.

scripts 모듈은 import하지 않고 글로 읽어 ast로만 본다. 이름의 있고 없음만 보며 뜻·값은 보지 않는다.
"""

import ast
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "manage-us-stock-strategy/scripts"
REGISTRY = ROOT / "docs/claude/metric-definitions.md"

HEADER = ["ID", "지표", "코드 원본(이름)", "규칙 원본", "주의"]
NO_CODE = "코드 없음"
KNOWN_IDS = {
    "MD-V6-HWM",
    "MD-S7-HWM",
    "MD-R5-REVIEW",
    "MD-R5-NEAR",
    "MD-EQ-V6",
    "MD-EQ-S7",
    "MD-CASH-BUY",
    "MD-CASH-EQ",
    "MD-CARD-STALE",
}


def split_cells(line):
    """표 한 줄을 칸으로 나눈다(글자로 쓴 \\| 는 칸 경계가 아니다)."""
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line)]


def parse_registry(text):
    """등록부 글 -> ([(ID, 코드 칸), ...], [표 오류 글, ...])."""
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if split_cells(line) == HEADER), None)
    if start is None:
        return [], ["등록부 표 머리 줄이 없음"]

    errors = []
    body = start + 1
    if body < len(lines) and re.fullmatch(r"\|(\s*:?-+:?\s*\|){5}", lines[body].strip()):
        body += 1
    else:
        errors.append("등록부 표 머리 줄 아래 구분 줄이 없음")
    end = body
    while end < len(lines) and lines[end].strip():
        end += 1

    rows = []
    seen = set()
    for line in lines[body:end]:
        cells = split_cells(line)
        if len(cells) != len(HEADER):
            errors.append(f"{cells[0]}: 칸 수가 {len(HEADER)}가 아니라 {len(cells)}")
            continue
        metric_id, code_cell = cells[0], cells[2]
        if not metric_id:
            errors.append(f"ID가 빈 행: {line.strip()}")
        if metric_id in seen:
            errors.append(f"{metric_id}: ID가 겹침")
        seen.add(metric_id)
        rows.append((metric_id, code_cell))
    if end == body:
        errors.append("등록부 표의 행이 0개")

    # 빈 줄로 표가 끊기면 뒤쪽 행이 검사에서 조용히 빠지므로 오류로 본다.
    for line in lines[:start] + lines[end:]:
        if line.lstrip().startswith("|") and split_cells(line)[0].startswith("MD-"):
            errors.append(f"{split_cells(line)[0]}: 표 밖에 있는 행")
    return rows, errors


def names_in_source(source):
    """파일 안 이름. 문자열은 값 전체만 이름으로 치므로 주석·docstring 문장 속 이름은 빠진다."""
    tree = ast.parse(source)
    fstring_parts = {
        id(part)
        for node in ast.walk(tree)
        if isinstance(node, ast.JoinedStr)
        for part in node.values
    }
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Name):
            names.add(node.id)
        elif isinstance(node, ast.Attribute):
            names.add(node.attr)
        elif isinstance(node, (ast.arg, ast.keyword)):
            if node.arg is not None:
                names.add(node.arg)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if id(node) not in fstring_parts:
                names.add(node.value)
    return names


def find_problems(text, scripts_dir):
    """등록부 글과 scripts 폴더 -> 문제 글 목록(없으면 빈 목록)."""
    rows, problems = parse_registry(text)
    scripts = {path.name: path for path in Path(scripts_dir).glob("*.py")}

    for metric_id, cell in rows:
        if cell.count("`") % 2:
            problems.append(f"{metric_id}: 코드 칸의 백틱 짝이 맞지 않음")
        tokens = [token.strip() for token in re.findall(r"`([^`]*)`", cell)]
        files = [token for token in tokens if token.endswith(".py")]
        names = [token for token in tokens if not token.endswith(".py")]

        if cell.startswith(NO_CODE):
            for name in files:
                problems.append(f"{metric_id}: '{NO_CODE}' 칸에 파일이 적혀 있음: {name}")
            continue
        if not files:
            problems.append(f"{metric_id}: 코드 칸에 파일이 없음")
        if not names:
            problems.append(f"{metric_id}: 코드 칸에 이름이 없음")

        found = set()
        for name in files:
            if name not in scripts:
                problems.append(f"{metric_id}: 파일이 없음: {name}")
                continue
            try:
                found |= names_in_source(scripts[name].read_bytes())
            except (SyntaxError, ValueError) as exc:
                problems.append(f"{metric_id}: 파일을 읽지 못함: {name} ({exc})")
        for token in names:
            for part in token.split("."):
                if part not in found:
                    problems.append(f"{metric_id}: 이름이 그 행의 파일에 없음: {part}")
    return problems


def make_registry(*rows):
    """가짜 등록부 글. 행은 (ID, 코드 칸)."""
    lines = ["# 가짜 등록부", "", "| " + " | ".join(HEADER) + " |", "|---|---|---|---|---|"]
    lines += [f"| {metric_id} | 지표 | {cell} | 규칙 | |" for metric_id, cell in rows]
    return "\n".join(lines + ["", "## 한계", "- 끝", ""])


class RealRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = REGISTRY.read_text(encoding="utf-8")

    def replace_in_row(self, metric_id, old, new):
        """실제 등록부 글의 한 행 코드 칸에서만 글자를 바꾼다(메모리에서만)."""
        lines = self.text.splitlines()
        hits = [i for i, line in enumerate(lines) if split_cells(line)[0] == metric_id]
        self.assertEqual(len(hits), 1, metric_id)
        cell = split_cells(lines[hits[0]])[2]
        self.assertIn(old, cell)
        lines[hits[0]] = lines[hits[0]].replace(cell, cell.replace(old, new), 1)
        return "\n".join(lines)

    def test_a_registry_names_exist_in_scripts(self):
        problems = find_problems(self.text, SCRIPTS)
        self.assertEqual(problems, [], "\n" + "\n".join(problems))

    def test_a_result_is_same_for_crlf_and_lf(self):
        lf = self.text.replace("\r\n", "\n")
        crlf = lf.replace("\n", "\r\n")
        self.assertEqual(parse_registry(lf), parse_registry(crlf))
        self.assertEqual(find_problems(lf, SCRIPTS), find_problems(crlf, SCRIPTS))

    def test_b_known_ids_are_registered(self):
        rows, errors = parse_registry(self.text)
        self.assertEqual(errors, [])
        self.assertLessEqual(KNOWN_IDS, {metric_id for metric_id, _ in rows})

    def test_c_renamed_name_is_reported(self):
        text = self.replace_in_row("MD-V6-HWM", "`v6_account`", "`v6_account_gone`")
        self.assertEqual(
            find_problems(text, SCRIPTS),
            ["MD-V6-HWM: 이름이 그 행의 파일에 없음: v6_account_gone"],
        )

    def test_c_renamed_file_is_reported(self):
        text = self.replace_in_row("MD-V6-HWM", "`auto_core_rules.py`", "`auto_core_rules_gone.py`")
        problems = find_problems(text, SCRIPTS)
        self.assertIn("MD-V6-HWM: 파일이 없음: auto_core_rules_gone.py", problems)
        self.assertIn("MD-V6-HWM: 이름이 그 행의 파일에 없음: v6_account", problems)


class FakeScriptTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.scripts = Path(folder.name)

    def write(self, name, source):
        (self.scripts / name).write_text(source, encoding="utf-8")

    def problems(self, *rows):
        return find_problems(make_registry(*rows), self.scripts)

    def test_d_function_name_passes(self):
        self.write("one.py", "def old_name():\n    return 1\n")
        self.assertEqual(self.problems(("MD-X", "`one.py` 함수 `old_name`")), [])

    def test_d_each_kind_of_name_passes(self):
        self.write(
            "one.py",
            "LIMIT = 1\n"
            "class Box:\n    pass\n"
            "async def run(argument):\n"
            "    argument.attribute = call(option=1)\n"
            "    return {'dict_key': 'STATE_OPEN'}\n",
        )
        cell = "`one.py` `LIMIT`·`Box`·`run`·`argument.attribute`·`option`·`dict_key`·`STATE_OPEN`"
        self.assertEqual(self.problems(("MD-X", cell)), [])

    def test_d_name_left_only_in_comment_and_docstring_is_reported(self):
        self.write(
            "one.py",
            '"""old_name computes the line."""\n'
            "# old_name was here\n"
            "def new_name(value):\n"
            '    """Replaces old_name."""\n'
            '    return f"old_name{value}"\n',
        )
        self.assertEqual(
            self.problems(("MD-X", "`one.py` 함수 `old_name`")),
            ["MD-X: 이름이 그 행의 파일에 없음: old_name"],
        )

    def test_d_name_only_in_other_rows_file_is_reported(self):
        self.write("one.py", "def first():\n    return 1\n")
        self.write("two.py", "def second():\n    return 2\n")
        self.assertEqual(
            self.problems(("MD-X", "`one.py` `second`"), ("MD-Y", "`two.py` `second`")),
            ["MD-X: 이름이 그 행의 파일에 없음: second"],
        )
        self.assertEqual(self.problems(("MD-X", "`one.py` `first`, `two.py` `second`")), [])

    def test_d_every_dotted_part_is_checked(self):
        self.write("one.py", "DATA = {'outer': 1}\n")
        self.assertEqual(
            self.problems(("MD-X", "`one.py` `outer.inner`")),
            ["MD-X: 이름이 그 행의 파일에 없음: inner"],
        )

    def test_d_unparsable_script_is_reported(self):
        self.write("one.py", "def broken(:\n")
        problems = self.problems(("MD-X", "`one.py` `broken`"))
        self.assertTrue(any("MD-X: 파일을 읽지 못함: one.py" in p for p in problems), problems)


class BrokenTableTests(unittest.TestCase):
    GOOD = ("MD-X", "`one.py` `name`")

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.scripts = Path(folder.name)
        (self.scripts / "one.py").write_text("name = 1\n", encoding="utf-8")
        # 바탕 글은 문제가 없어야 아래 시험의 문제가 그 고장 때문임이 분명하다.
        self.assertEqual(find_problems(make_registry(self.GOOD), self.scripts), [])

    def check(self, text, expected):
        self.assertEqual(find_problems(text, self.scripts), expected)

    def test_e_missing_header(self):
        text = make_registry(self.GOOD).replace("코드 원본(이름)", "코드")
        problems = find_problems(text, self.scripts)
        self.assertEqual(problems, ["등록부 표 머리 줄이 없음"])
        self.check("", ["등록부 표 머리 줄이 없음"])

    def test_e_missing_separator(self):
        text = make_registry(self.GOOD).replace("|---|---|---|---|---|\n", "")
        self.check(text, ["등록부 표 머리 줄 아래 구분 줄이 없음"])

    def test_e_zero_rows(self):
        self.check(make_registry(), ["등록부 표의 행이 0개"])

    def test_e_duplicate_id(self):
        self.check(make_registry(self.GOOD, self.GOOD), ["MD-X: ID가 겹침"])

    def test_e_empty_id(self):
        problems = find_problems(make_registry(("", "`one.py` `name`")), self.scripts)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("ID가 빈 행", problems[0])

    def test_e_wrong_cell_count(self):
        good = make_registry(self.GOOD)
        self.check(good.replace("| 규칙 | |", "| 규칙 |"), ["MD-X: 칸 수가 5가 아니라 4"])
        self.check(good.replace("| 규칙 | |", "| 규칙 | | 더 |"), ["MD-X: 칸 수가 5가 아니라 6"])

    def test_e_row_cut_off_by_blank_line(self):
        text = make_registry(self.GOOD, ("MD-Y", "`one.py` `gone`")).replace("| MD-Y", "\n| MD-Y")
        self.check(text, ["MD-Y: 표 밖에 있는 행"])

    def test_e_no_file_in_code_cell(self):
        problems = find_problems(make_registry(("MD-X", "함수 `name`")), self.scripts)
        self.assertIn("MD-X: 코드 칸에 파일이 없음", problems)

    def test_e_no_name_in_code_cell(self):
        self.check(make_registry(("MD-X", "`one.py` 함수")), ["MD-X: 코드 칸에 이름이 없음"])

    def test_e_unpaired_backtick(self):
        text = make_registry(("MD-X", "`one.py` `name` `gone"))
        self.check(text, ["MD-X: 코드 칸의 백틱 짝이 맞지 않음"])

    def test_e_no_code_cell(self):
        self.check(make_registry(("MD-X", "코드 없음 — 태그 `TAG*`")), [])
        self.check(
            make_registry(("MD-X", "코드 없음 — `one.py` `name`")),
            ["MD-X: '코드 없음' 칸에 파일이 적혀 있음: one.py"],
        )


if __name__ == "__main__":
    unittest.main()
