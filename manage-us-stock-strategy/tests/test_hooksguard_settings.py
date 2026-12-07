#!/usr/bin/env python3
"""hooksguard-1207: the proposed settings only add one deny line that blocks edits of .claude/hooks/**.

The proposed file is compared with a fixed base (the room-pc-link-1130 proposed file, which is the live
.claude/settings.json before this merge, pinned by sha256), so the checks hold before and after the merge
(docs/claude/code-review-2026-12-06.md section 1 N-3). Nothing is executed; the files are only read and parsed.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
PROPOSED = ROOT / "docs" / "claude" / "hooksguard-1207-settings-proposed.json"
BASE = ROOT / "docs" / "claude" / "room-pc-link-1130-settings-proposed.json"
BASE_SHA256 = "907325f48e52a5a45bfa8e73de9bb5db7e451fabd1982d2b794807d92f3b7e2f"
LIVE = ROOT / ".claude" / "settings.json"

ADDED_DENY = "Edit(/.claude/hooks/**)"
PROPOSED_TAIL = b'"mcp__*__kiwoom_commands",\r\n      "Edit(/.claude/hooks/**)"\r\n    ]'
BASE_TAIL = b'"mcp__*__kiwoom_commands"\r\n    ]'


class HooksguardProposedSettings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = PROPOSED.read_bytes()
        cls.base_raw = BASE.read_bytes()
        cls.proposed = json.loads(cls.raw.decode("utf-8"))
        cls.base = json.loads(cls.base_raw.decode("utf-8"))

    # (a)
    def test_base_file_is_the_pinned_pre_merge_settings(self):
        self.assertEqual(hashlib.sha256(self.base_raw).hexdigest(), BASE_SHA256)

    # (b)
    def test_proposed_minus_the_addition_is_the_base_byte_for_byte(self):
        self.assertEqual(self.raw.count(PROPOSED_TAIL), 1)
        self.assertEqual(self.base_raw.count(BASE_TAIL), 1)
        self.assertEqual(self.raw.replace(PROPOSED_TAIL, BASE_TAIL), self.base_raw)

    # (c)
    def test_deny_is_the_base_deny_plus_exactly_one_line(self):
        base_deny = self.base["permissions"]["deny"]
        deny = self.proposed["permissions"]["deny"]
        self.assertEqual(len(base_deny), 28)
        self.assertEqual(deny[:28], base_deny)
        self.assertEqual(deny[28:], [ADDED_DENY])
        self.assertEqual(len(deny), len(set(deny)))

    def test_allow_ask_hooks_worktree_effort_and_keys_are_unchanged(self):
        base_perm = self.base["permissions"]
        perm = self.proposed["permissions"]
        self.assertEqual(perm["allow"], base_perm["allow"])
        self.assertEqual(perm["ask"], base_perm["ask"])
        self.assertEqual(set(perm), set(base_perm))
        for key in ("hooks", "worktree", "effortLevel"):
            self.assertEqual(self.proposed[key], self.base[key], key)
        self.assertEqual(set(self.proposed), set(self.base))

    def test_no_mode_or_extra_directory_keys(self):
        # Key checks only: the existing deny lines contain the text 'auto', so no substring check here.
        for key in ("defaultMode", "additionalDirectories"):
            self.assertNotIn(key, self.proposed)
            self.assertNotIn(key, self.proposed["permissions"])

    # (d)
    def test_proposed_file_is_ascii_crlf_json(self):
        self.raw.decode("ascii")
        self.assertEqual(self.raw.count(b"\n"), self.raw.count(b"\r\n"))
        self.assertIsInstance(self.proposed, dict)

    # (e)
    def test_live_settings_are_the_base_or_the_proposed_file(self):
        self.assertIn(LIVE.read_bytes(), (self.base_raw, self.raw))


if __name__ == "__main__":
    unittest.main()
