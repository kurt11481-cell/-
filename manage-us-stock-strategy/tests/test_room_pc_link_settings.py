#!/usr/bin/env python3
"""room-pc-link-1130: the proposed settings only add a narrow allow list and two deny lines.

The proposed file is compared with a fixed base (the wtwarn-1127 proposed file, which is the live
.claude/settings.json before this merge, pinned by sha256), so the checks hold before and after the merge.
Nothing is executed; the files are only read and parsed.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
PROPOSED = ROOT / "docs" / "claude" / "room-pc-link-1130-settings-proposed.json"
BASE = ROOT / "docs" / "claude" / "wtwarn-1127-settings-proposed.json"
BASE_SHA256 = "c341b871a6e0ca473e9ae0d0d1c8fa4c221c359e50e7b1d3c060740015c96a71"
LIVE = ROOT / ".claude" / "settings.json"

EXPECTED_ALLOW = [
    "WebSearch",
    "WebFetch(domain:code.claude.com)",
    "WebFetch(domain:docs.claude.com)",
    "WebFetch(domain:www.sec.gov)",
    "WebFetch(domain:fred.stlouisfed.org)",
    "Edit(/docs/claude/_room-outbox/20*.md)",
]
ADDED_DENY = ["Read(**/.env*)", "mcp__*__kiwoom_commands"]

ALLOW_BLOCK = (
    b'    "allow": [\r\n'
    b'      "WebSearch",\r\n'
    b'      "WebFetch(domain:code.claude.com)",\r\n'
    b'      "WebFetch(domain:docs.claude.com)",\r\n'
    b'      "WebFetch(domain:www.sec.gov)",\r\n'
    b'      "WebFetch(domain:fred.stlouisfed.org)",\r\n'
    b'      "Edit(/docs/claude/_room-outbox/20*.md)"\r\n'
    b'    ],\r\n'
)
DENY_TAIL = b',\r\n      "Read(**/.env*)",\r\n      "mcp__*__kiwoom_commands"\r\n    ]\r\n  },\r\n  "hooks": {'
BASE_DENY_TAIL = b'\r\n    ]\r\n  },\r\n  "hooks": {'


class RoomPcLinkProposedSettings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = PROPOSED.read_bytes()
        cls.base_raw = BASE.read_bytes()
        cls.proposed = json.loads(cls.raw.decode("utf-8"))
        cls.base = json.loads(cls.base_raw.decode("utf-8"))

    def test_base_file_is_the_pinned_pre_merge_settings(self):
        self.assertEqual(hashlib.sha256(self.base_raw).hexdigest(), BASE_SHA256)

    def test_proposed_minus_the_additions_is_the_base_byte_for_byte(self):
        self.assertEqual(self.raw.count(ALLOW_BLOCK), 1)
        self.assertEqual(self.raw.count(DENY_TAIL), 1)
        self.assertEqual(self.base_raw.count(BASE_DENY_TAIL), 1)
        stripped = self.raw.replace(ALLOW_BLOCK, b"").replace(DENY_TAIL, BASE_DENY_TAIL)
        self.assertEqual(stripped, self.base_raw)

    def test_existing_ask_deny_hooks_worktree_effort_are_unchanged(self):
        base_perm = self.base["permissions"]
        perm = self.proposed["permissions"]
        self.assertEqual(len(base_perm["ask"]), 8)
        self.assertEqual(perm["ask"], base_perm["ask"])
        self.assertEqual(len(base_perm["deny"]), 26)
        self.assertEqual(perm["deny"][:26], base_perm["deny"])
        for key in ("hooks", "worktree", "effortLevel"):
            self.assertEqual(self.proposed[key], self.base[key], key)
        self.assertEqual(set(self.proposed), set(self.base))

    def test_allow_is_exactly_the_approved_list(self):
        self.assertEqual(self.proposed["permissions"]["allow"], EXPECTED_ALLOW)

    def test_permission_keys_and_no_mode_or_extra_directories(self):
        perm = self.proposed["permissions"]
        self.assertEqual(set(perm), {"allow", "ask", "deny"})
        for key in ("defaultMode", "additionalDirectories", "disableBypassPermissionsMode"):
            self.assertNotIn(key, perm)
            self.assertNotIn(key, self.proposed)

    def test_no_kiwoom_and_no_wildcard_in_allow(self):
        allow = self.proposed["permissions"]["allow"]
        # Judge FIX-3: no shell allow lines (relative-path commands can be redirected by cd / Set-Location).
        self.assertEqual([e for e in allow if e.startswith(("Bash(", "PowerShell("))], [])
        for entry in allow:
            with self.subTest(entry=entry):
                self.assertNotIn("kiwoom", entry.lower())
                self.assertNotIn("mcp__", entry)
                if entry.startswith(("Bash(", "PowerShell(")):
                    self.assertNotIn("*", entry)
                    self.assertNotIn(":", entry)

    def test_new_deny_lines_are_appended(self):
        deny = self.proposed["permissions"]["deny"]
        self.assertEqual(deny[26:], ADDED_DENY)
        self.assertEqual(len(deny), len(set(deny)))

    def test_proposed_file_is_ascii_crlf_json(self):
        self.raw.decode("ascii")
        self.assertEqual(self.raw.count(b"\n"), self.raw.count(b"\r\n"))
        self.assertIsInstance(self.proposed, dict)

    def test_live_settings_are_the_base_or_the_proposed_file(self):
        live = LIVE.read_bytes()
        # hooksguard-1207: the live file may also be exactly that proposed file (checked by test_hooksguard_settings).
        hooksguard = (ROOT / "docs" / "claude" / "hooksguard-1207-settings-proposed.json").read_bytes()
        self.assertIn(live, (self.base_raw, self.raw, hooksguard))


if __name__ == "__main__":
    unittest.main()
