"""engine-3x test 7: the independent check (docs/claude/t2rc-oracle.py `check`) on a decision made while the index engine
blocks new buys. The core's decide run and the calculator read one temporary repository-like folder with the real 2026
session calendar and synthetic prices, cards and account (TEST_ONLY); the repository's workspace/outputs is not read.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import shutil
import sys
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "manage-us-stock-strategy/tests"))

import test_growth_engine_decide as engine_tests  # noqa: E402  (also puts scripts and fixtures on the path)
import auto_core_reconcile as core  # noqa: E402
from test_auto_core_decide import LAST, NOW, RUN_DAY  # noqa: E402
from test_growth_engine_review import World  # noqa: E402
from test_s7_calendar_binding import build_authority_root  # noqa: E402
from validation_common import load_json, write_json  # noqa: E402

ORACLE_PATH = ROOT / "docs/claude/t2rc-oracle.py"


def load_oracle():
    spec = importlib.util.spec_from_file_location("t2rc_oracle_engine", ORACLE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class OracleTests(engine_tests.ExitCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle = load_oracle()

    def tree(self, *, start):
        """An exit_env moved to the repository's own paths, with 30-minute pages for the calculator."""
        artifact = load_json(next((ROOT / "workspace/calendar-authority/artifacts").glob(
            f"{load_json(ROOT / 'workspace/policies/integrated_identity_session_activation.json')['session_calendar']['active_calendar_hash']}/*.calendar.json")))
        rows = {row["session_date"]: row for row in artifact["sessions"]}
        sessions = sorted(rows)
        days = sessions[:sessions.index(LAST) + 1][-95:]
        history = [(days[-12], {"SOXL": 40}, "30000.00")]
        env = self.exit_env(start=False, world=World(history=history, days=days, calendar_days=sessions))
        for symbol in ("SOXX", "MU"):
            env.bars[symbol] = dict(env.bars[symbol])
        moved = env.root / "workspace/outputs/auto-core"
        moved.parent.mkdir(parents=True)
        shutil.move(str(env.output), str(moved))
        shutil.move(str(env.research_root), str(moved.parent / "research-records"))
        env.output, env.day_dir, env.research_root = moved, moved / RUN_DAY, moved.parent / "research-records"
        (env.root / "stock-strategy-system").mkdir()
        for name in ("state", "alert"):
            target = env.root / "stock-strategy-system" / getattr(env, name).name
            shutil.move(str(getattr(env, name)), str(target))
            setattr(env, name, target)
        shutil.move(str(env.config), str(env.root / "auto_core.moved"))
        self.calendar_path = build_authority_root(env.root)
        env.config = env.root / "workspace/policies/auto_core.json"
        shutil.move(str(env.root / "auto_core.moved"), str(env.config))
        write_json(env.day_dir / "kiwoom_broker_snapshot.shadow.json", {
            **load_json(env.day_dir / "kiwoom_broker_snapshot.shadow.json"), "open_orders": []})
        env.world.state, env.world.decisions = env.state, env.output
        if start:
            env.world.start(days[-8])
        for symbol, item in env.bars.items():
            self.write_pages(env, symbol, item["raw"]["sessions"], rows)
        identity = {"calendar_version": "TEST_ONLY", "calendar_sha256": self.calendar_path.parent.name,
                    "coverage_start": sessions[0], "coverage_end": sessions[-1], "authority_status": "ACTIVE"}
        env.calendar = {"sessions": rows, "identity": identity}
        return env

    @staticmethod
    def write_pages(env, symbol, bars, rows):
        folder = env.root / "workspace/outputs/regular-session-closes/pages" / symbol
        folder.mkdir(parents=True)
        items = []
        for day, bar in bars.items():
            labels = bar_labels(rows[day])
            for index, label in enumerate(labels):
                items.append({"cntr_tm": label, "cur_prc": str(bar["close"]), "open_pric": str(bar["open"]),
                              "high_pric": str(bar["high"]), "low_pric": str(bar["low"]),
                              "trde_qty": str(bar["volume"]) if index == len(labels) - 1 else "0"})
        write_json(folder / "p1.json", {"result_list": items, "return_code": 0})

    def decide(self, env):
        def exposure_runner(output_directory, earnings, proposals):
            review = env.world.review(proposals=proposals, earnings=earnings)
            path = env.day_dir / "s7" / LAST / f"portfolio-exposure-review.{review['review_id'][:16]}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            write_json(path, review)
            return {"review": review, "path": core._repo_relative(path)}
        with mock.patch.object(core, "REPO_ROOT", env.root.resolve()):
            decision = env.run(exposure_runner=exposure_runner, calendar_loader=lambda now: env.calendar)
        self.assertEqual(decision["status"], "OK", decision["reasons"])
        return decision

    def check(self, env):
        written = (NOW + timedelta(minutes=5)).timestamp()
        os.utime(env.day_dir / "decision.json", (written, written))
        out = env.root / "check.json"
        with contextlib.redirect_stdout(io.StringIO()):
            self.oracle.main(["check", "--day", RUN_DAY, "--repo", str(env.root), "--out", str(out)])
        return json.loads(out.read_text(encoding="utf-8"))

    def test_the_check_agrees_and_still_sees_a_lost_ticket(self):
        env = self.tree(start=True)
        decision = self.decide(env)
        self.assertTrue(decision["growth_engine"]["suppress_new_buys"])
        self.assertEqual([(t["ticker"], t["side"]) for t in decision["tickets"]], [("SOXL", "sell")])
        result = self.check(env)
        self.assertEqual((result["verdict"], result["ticket_leaks"]), ("MATCH", []), json.dumps(result, ensure_ascii=False)[:3000])
        self.assertTrue(result["growth_engine_suppressed"])
        del decision["growth_engine"]
        write_json(env.day_dir / "decision.json", decision)
        result = self.check(env)
        self.assertEqual(result["verdict"], "MISMATCH")
        self.assertIn(("MU", "buy"), [(leak["symbol"], leak["side"]) for leak in result["ticket_leaks"]])
        self.assertNotIn("growth_engine_suppressed", result)

    def test_without_the_cell_the_check_is_as_before(self):
        env = self.tree(start=False)
        decision = self.decide(env)
        self.assertEqual([(t["ticker"], t["side"]) for t in decision["tickets"]], [("SOXL", "sell"), ("MU", "buy")])
        result = self.check(env)
        self.assertEqual(result["verdict"], "MATCH", json.dumps(result, ensure_ascii=False)[:3000])
        self.assertNotIn("growth_engine_suppressed", result)
        self.assertEqual(self.oracle.engine_suppressed({"growth_engine": {"suppress_new_buys": False}}), False)


def bar_labels(row):
    from auto_core_bars import regular_labels

    return regular_labels(row)


if __name__ == "__main__":
    unittest.main()
