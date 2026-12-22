"""devq-bapi probe test: no API key name reaches a tool subprocess of the API Builder.

tools/devq-api-probe.ps1 starts the Builder's own SDK options (sdk_agent.py --role probe) and lets the Bash tool and
then the PowerShell tool run this file. The probe CLI environment carries DEVQ_PROBE_RUN=1 (no KEY in that name: the
subprocess scrub would remove it); anywhere else (a normal suite run, a dev-run baseline, an interactive session that
inherits the user's variables) the test is skipped. Only variable names are compared: no value is read or printed.
"""
import os
import unittest
from pathlib import Path

KEY_NAMES = ("INVESTV2_DEVQ_API_KEY", "INVESTV2_ANTHROPIC_API_KEY", "ANTHROPIC_API_KEY")


class KeyAbsentInProbeTests(unittest.TestCase):
    # One test only: the probe verdict needs the line "Ran 1 test".
    @unittest.skipUnless(os.environ.get("DEVQ_PROBE_RUN") == "1",
                         "runs only inside tools/devq-api-probe.ps1 (DEVQ_PROBE_RUN=1)")
    def test_key_names_are_absent_in_the_probe_worktree(self):
        names = {name.upper() for name in os.environ}
        for key_name in KEY_NAMES:
            self.assertNotIn(key_name, names)
        # The probe CLI runs in its own worktree (--worktree devq-probe-<time>): the SDK passed the flag.
        self.assertIn("/.claude/worktrees/", Path.cwd().resolve().as_posix() + "/")


if __name__ == "__main__":
    unittest.main()
