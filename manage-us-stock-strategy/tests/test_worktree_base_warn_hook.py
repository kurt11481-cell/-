#!/usr/bin/env python3
"""wtwarn-1127: the SessionStart hook warns only when the work folder top has no CLAUDE.md, never blocks.

The hook runs as a subprocess with synthetic hook JSON on stdin inside a temporary fake tree. No git,
network, Kiwoom tool or credential is touched; the proposed settings file is only parsed.
"""

from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / ".claude" / "hooks" / "worktree_base_warn.py"
PROPOSED_SETTINGS = ROOT / "docs" / "claude" / "wtwarn-1127-settings-proposed.json"

# .claude/settings.json before the wtwarn-1127 merge (design F12). The proposed file minus the inserted
# block must hash to this, so the invariant holds both before and after the merge.
BASE_SETTINGS_SHA256 = "459cd04f0dee5aa915fafc0397af2369b9348aab19632505df953d466ea36942"
INSERTED_BLOCK = (
    b'    "SessionStart": [\r\n'
    b'      {\r\n'
    b'        "hooks": [\r\n'
    b'          {\r\n'
    b'            "type": "command",\r\n'
    b'            "command": "python \\"${CLAUDE_PROJECT_DIR}/.claude/hooks/worktree_base_warn.py\\"",\r\n'
    b'            "timeout": 10\r\n'
    b'          }\r\n'
    b'        ]\r\n'
    b'      }\r\n'
    b'    ],\r\n'
)
EXPECTED_SESSION_START = [{"hooks": [{"type": "command",
                                      "command": "python \"${CLAUDE_PROJECT_DIR}/.claude/hooks/worktree_base_warn.py\"",
                                      "timeout": 10}]}]

SOURCES = ("startup", "resume", "clear", "compact", "fork")
MAIN_PARTS = ("\uc0ac\uc5c5", "##\uae08\ub3d9\ud55c", "\ucf54\ub371\uc2a4\uc800\uc7a5\uc18c")
PHRASE_READ_ONLY = "\uc77d\uae30 \uc804\uc6a9 \uac80\ud1a0\ub9cc"
PHRASE_WORKTREE_OFF = "Worktree \ub054"
CONSTANT_NAMES = ("CONTEXT_TEMPLATE", "SYSTEM_MESSAGE", "FALLBACK_MAIN")
ALLOWED_IMPORTS = {"json", "os", "re", "sys"}
FORBIDDEN_NAMES = {"open", "subprocess", "socket", "eval", "exec", "compile", "__import__", "input", "getcwd",
                   "urllib", "http", "shutil", "pathlib"}
ALLOWED_OS_ATTRS = {"path", "environ", "name", "_exit"}


def load_hook_module():
    spec = importlib.util.spec_from_file_location("worktree_base_warn_under_test", HOOK)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


HOOK_MODULE = load_hook_module()


def base_env(project_dir: str | None) -> dict:
    env = dict(os.environ)
    env.pop("CLAUDE_PROJECT_DIR", None)
    if project_dir is not None:
        env["CLAUDE_PROJECT_DIR"] = project_dir
    return env


def git_bash_form(path: str) -> str:
    # E:\a\b -> /e/a/b (the form Claude Code sometimes records as cwd on Windows, design F6).
    drive, rest = os.path.splitdrive(os.path.abspath(path))
    return "/" + drive[0].lower() + rest.replace("\\", "/")


def has_git_ancestor(path: str) -> bool:
    current = os.path.abspath(path)
    while True:
        if os.path.exists(os.path.join(current, ".git")):
            return True
        parent = os.path.dirname(current)
        if parent == current:
            return False
        current = parent


class FakeTree:
    """tmp/<main>(.git folder + CLAUDE.md)/.claude/worktrees/{old-x (.git file), new-y (.git file + CLAUDE.md)}."""

    def __init__(self, base: str):
        self.main = os.path.join(base, *MAIN_PARTS)
        worktrees = os.path.join(self.main, ".claude", "worktrees")
        self.old = os.path.join(worktrees, "old-x")
        self.new = os.path.join(worktrees, "new-y")
        os.makedirs(os.path.join(self.main, ".git"))
        write(os.path.join(self.main, "CLAUDE.md"), b"# main\r\n")
        for wt in (self.old, self.new):
            os.makedirs(os.path.join(wt, "sub", "dir"))
            write(os.path.join(wt, ".git"), b"gitdir: x\n")
        write(os.path.join(self.new, "CLAUDE.md"), b"# new\r\n")
        self.main_claude = os.path.join(os.path.abspath(self.main), "CLAUDE.md")


def write(path: str, data: bytes) -> None:
    with open(path, "wb") as handle:
        handle.write(data)


def payload(cwd: object, source: object = "startup", **extra) -> bytes:
    body = {"session_id": "TEST_ONLY", "hook_event_name": "SessionStart", "cwd": cwd}
    if source is not None:
        body["source"] = source
    body.update(extra)
    return json.dumps(body).encode("utf-8")


class HookTestBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tree = FakeTree(self._tmp.name)

    def run_hook(self, stdin_bytes: bytes, project_dir: str | None = "MAIN") -> bytes:
        if project_dir == "MAIN":
            project_dir = self.tree.main
        result = subprocess.run([sys.executable, str(HOOK)], input=stdin_bytes, capture_output=True, timeout=10,
                                cwd=self.tree.main, env=base_env(project_dir))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, b"")
        return result.stdout

    def assert_silent(self, stdin_bytes: bytes, project_dir: str | None = "MAIN") -> None:
        self.assertEqual(self.run_hook(stdin_bytes, project_dir), b"")

    def assert_warning(self, stdin_bytes: bytes, project_dir: str | None = "MAIN") -> dict:
        out = self.run_hook(stdin_bytes, project_dir)
        self.assertNotEqual(out, b"")
        data = json.loads(out.decode("ascii"))
        self.assertEqual(set(data), {"systemMessage", "hookSpecificOutput"})
        self.assertEqual(set(data["hookSpecificOutput"]), {"hookEventName", "additionalContext"})
        self.assertEqual(data["hookSpecificOutput"]["hookEventName"], "SessionStart")
        self.assertLessEqual(len(data["hookSpecificOutput"]["additionalContext"]), 1500)
        self.assertLessEqual(len(data["systemMessage"]), 200)
        self.assertIn("codex/master-recovery-expansion", data["systemMessage"])
        return data

    @staticmethod
    def context(data: dict) -> str:
        return data["hookSpecificOutput"]["additionalContext"]


class SilentWhenClaudeMdIsAtTheTop(HookTestBase):
    def test_new_worktree_and_main_are_silent(self):
        for cwd in (self.tree.new, os.path.join(self.tree.new, "sub", "dir"), self.tree.main):
            with self.subTest(cwd=cwd):
                self.assert_silent(payload(cwd))


class WarnsWhenClaudeMdIsMissing(HookTestBase):
    def test_old_worktree_top_and_subfolder_warn(self):
        for cwd in (self.tree.old, os.path.join(self.tree.old, "sub", "dir")):
            with self.subTest(cwd=cwd):
                data = self.assert_warning(payload(cwd))
                text = self.context(data)
                self.assertTrue(text.startswith("[wt-base-warn v1 \u00b7 startup]"))
                self.assertIn(os.path.abspath(self.tree.old), text)
                self.assertIn(self.tree.main_claude, text)

    def test_source_label(self):
        cases = [(s, s) for s in SOURCES] + [(None, "unknown"), ("weird", "unknown"), (5, "unknown")]
        for source, label in cases:
            with self.subTest(source=source):
                data = self.assert_warning(payload(self.tree.old, source=source))
                self.assertTrue(self.context(data).startswith("[wt-base-warn v1 \u00b7 " + label + "]"))

    def test_main_claude_falls_back_when_project_dir_is_unusable(self):
        empty = os.path.join(self._tmp.name, "no-claude")
        os.makedirs(empty)
        for project_dir in (None, "", empty, self.tree.old, os.path.join(self._tmp.name, "missing")):
            with self.subTest(project_dir=project_dir):
                data = self.assert_warning(payload(self.tree.old), project_dir=project_dir)
                text = self.context(data)
                self.assertIn(HOOK_MODULE.FALLBACK_MAIN, text)
                self.assertNotIn(self.tree.main_claude, text)

    def test_project_dir_in_git_bash_form(self):
        if os.name != "nt":
            self.assertEqual(HOOK_MODULE.to_native("/e/x/y"), "/e/x/y")
            return
        data = self.assert_warning(payload(self.tree.old), project_dir=git_bash_form(self.tree.main))
        self.assertIn(self.tree.main_claude, self.context(data))

    def test_utf8_bom_input_warns(self):
        self.assert_warning(b"\xef\xbb\xbf" + payload(self.tree.old))

    def test_git_bash_form_cwd(self):
        if os.name != "nt":
            self.assertEqual(HOOK_MODULE.to_native("/c/Users/x"), "/c/Users/x")
            self.assertEqual(HOOK_MODULE.to_native("/tmp/x"), "/tmp/x")
            return
        data = self.assert_warning(payload(git_bash_form(self.tree.old)))
        self.assertIn(os.path.abspath(self.tree.old), self.context(data))
        self.assert_silent(payload(git_bash_form(self.tree.new)))
        self.assert_silent(payload(git_bash_form(os.path.join(self.tree.new, "sub", "dir"))))

    def test_long_paths_stay_within_the_limit(self):
        # Four 40-character folders keep the whole path under the 260-character Windows limit.
        deep = os.path.join(self._tmp.name, *(["L" * 40] * 4), "old-deep")
        os.makedirs(deep)
        write(os.path.join(deep, ".git"), b"gitdir: x\n")
        long_main = os.path.join(self._tmp.name, *(["M" * 40] * 4), "main-deep")
        os.makedirs(long_main)
        write(os.path.join(long_main, "CLAUDE.md"), b"# m\r\n")
        self.assertGreater(len(os.path.abspath(deep)), 200)
        self.assertGreater(len(os.path.join(os.path.abspath(long_main), "CLAUDE.md")), 200)
        data = self.assert_warning(payload(deep), project_dir=long_main)
        text = self.context(data)
        self.assertIn("\u2026" + os.path.abspath(deep)[-199:], text)
        self.assertIn("\u2026" + os.path.join(os.path.abspath(long_main), "CLAUDE.md")[-199:], text)

    def test_braces_in_paths_are_not_filled_again(self):
        odd = os.path.join(self._tmp.name, "a{root}b{main_claude}c{source}")
        os.makedirs(odd)
        write(os.path.join(odd, ".git"), b"gitdir: x\n")
        data = self.assert_warning(payload(odd))
        self.assertIn(os.path.abspath(odd), self.context(data))
        self.assertIn(self.tree.main_claude, self.context(data))

    def test_wording(self):
        text = self.context(self.assert_warning(payload(self.tree.old)))
        for phrase in (PHRASE_READ_ONLY, PHRASE_WORKTREE_OFF, "codex/master-recovery-expansion", "41f7b3f",
                       "wtwarn-1127-design.md"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_timing_is_loose(self):
        stdin_bytes = payload(self.tree.old)
        times = []
        for _ in range(5):
            start = time.perf_counter()
            self.assert_warning(stdin_bytes)
            times.append(time.perf_counter() - start)
        self.assertLess(statistics.median(times), 1.0, times)
        for value in times:
            self.assertLess(value, 5.0, times)


class SilentWhenUndecidable(HookTestBase):
    def test_broken_input_is_silent(self):
        too_big = (b'{"cwd": ' + json.dumps(self.tree.old).encode("utf-8") + b', "pad": "'
                   + b"x" * 1048576 + b'"}')
        self.assertGreater(len(too_big), 1048576)
        for stdin_bytes in (b"", b"not json", b"[]", b"null", b'{"cwd": 5}', b'{"cwd": ""}', b'{"cwd": null}',
                            b"{}", b"\xff\xfe\x00", too_big):
            with self.subTest(stdin=stdin_bytes[:40]):
                self.assert_silent(stdin_bytes)

    def test_missing_path_file_path_and_no_git_ancestor_are_silent(self):
        file_path = os.path.join(self.tree.old, "README.txt")
        write(file_path, b"x")
        self.assert_silent(payload(os.path.join(self.tree.old, "missing")))
        self.assert_silent(payload(file_path))
        with tempfile.TemporaryDirectory() as bare:
            if has_git_ancestor(bare):
                self.fail("precondition: a .git exists above the temporary folder " + bare)
            self.assert_silent(payload(bare))


class HookFileShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = HOOK.read_bytes()
        cls.text = cls.raw.decode("utf-8")
        cls.tree = ast.parse(cls.text)

    def test_utf8_without_bom_and_crlf(self):
        self.assertFalse(self.raw.startswith(b"\xef\xbb\xbf"))
        self.assertIn(b"\r\n", self.raw)
        self.assertNotIn(b"\n", self.raw.replace(b"\r\n", b""))

    def test_imports_and_names_are_limited(self):
        imported = set()
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported.add(node.module or "")
            elif isinstance(node, ast.Name):
                self.assertNotIn(node.id, FORBIDDEN_NAMES)
            elif isinstance(node, ast.Attribute):
                self.assertNotIn(node.attr, FORBIDDEN_NAMES)
        self.assertLessEqual(imported, ALLOWED_IMPORTS)

    def test_os_use_is_limited(self):
        parents = {}
        for node in ast.walk(self.tree):
            for child in ast.iter_child_nodes(node):
                parents[child] = node
        env_keys = []
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Name) and node.id == "os" and isinstance(node.ctx, ast.Load):
                parent = parents.get(node)
                if isinstance(parent, (ast.Import, ast.alias)):
                    continue
                self.assertIsInstance(parent, ast.Attribute, ast.dump(parent))
                self.assertIn(parent.attr, ALLOWED_OS_ATTRS)
                if parent.attr == "environ":
                    get = parents.get(parent)
                    self.assertIsInstance(get, ast.Attribute)
                    self.assertEqual(get.attr, "get")
                    call = parents.get(get)
                    self.assertIsInstance(call, ast.Call)
                    env_keys.append(call.args[0].value)
        self.assertEqual(env_keys, ["CLAUDE_PROJECT_DIR"])

    def test_non_ascii_only_inside_the_three_constants(self):
        allowed_lines = set()
        for node in self.tree.body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in CONSTANT_NAMES
                                                    for t in node.targets):
                allowed_lines.update(range(node.lineno, node.end_lineno + 1))
        self.assertEqual(len(allowed_lines) > 0, True)
        for number, line in enumerate(self.text.split("\r\n"), start=1):
            if any(ord(ch) > 127 for ch in line):
                self.assertIn(number, allowed_lines, line)

    def test_constant_lengths(self):
        bare = HOOK_MODULE.CONTEXT_TEMPLATE
        for slot in ("{source}", "{root}", "{main_claude}"):
            self.assertEqual(bare.count(slot), 1, slot)
            bare = bare.replace(slot, "")
        self.assertLessEqual(len(bare), 1100)
        self.assertNotIn("{decided}", HOOK_MODULE.CONTEXT_TEMPLATE)
        self.assertIn("2026-11-27", HOOK_MODULE.CONTEXT_TEMPLATE)
        self.assertLessEqual(len(HOOK_MODULE.SYSTEM_MESSAGE), 200)


class ProposedSettingsOnlyInsert(unittest.TestCase):
    def test_removing_the_block_gives_the_base_settings(self):
        raw = PROPOSED_SETTINGS.read_bytes()
        self.assertEqual(raw.count(INSERTED_BLOCK), 1)
        self.assertEqual(hashlib.sha256(raw.replace(INSERTED_BLOCK, b"")).hexdigest(), BASE_SETTINGS_SHA256)
        self.assertNotIn(b"\n", raw.replace(b"\r\n", b""))
        self.assertTrue(raw.endswith(b"}\r\n") and not raw.endswith(b"\r\n\r\n"))

    def test_session_start_entry(self):
        proposed = json.loads(PROPOSED_SETTINGS.read_text(encoding="utf-8"))
        self.assertEqual(set(proposed["hooks"]), {"SessionStart", "PreToolUse"})
        entry = proposed["hooks"]["SessionStart"]
        self.assertEqual(entry, EXPECTED_SESSION_START)
        self.assertNotIn("matcher", entry[0])
        self.assertNotIn("onFailure", entry[0]["hooks"][0])
        self.assertEqual(entry[0]["hooks"][0]["timeout"], 10)


if __name__ == "__main__":
    unittest.main()
