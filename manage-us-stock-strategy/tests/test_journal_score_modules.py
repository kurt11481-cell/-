"""Split of the read-only journal scorer into journal_score_common and journal_score_learning (move only).

The scorer keeps every moved name importable (explicit re-export), the default run never reaches the learning
code, the new modules never write and never import the scorer or an auto-core module, and a --learning run gives
the same learning block as before the move.
"""

from __future__ import annotations

import ast
import contextlib
import hashlib
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import journal_score_common as common  # noqa: E402
import journal_score_learning as learning_module  # noqa: E402
import score_decision_journal as scorer  # noqa: E402
import test_score_learning as base  # noqa: E402

SCRIPTS = SKILL_ROOT / "scripts"
NEW_MODULES = {"journal_score_common.py": common, "journal_score_learning.py": learning_module}
JOURNAL_NAMES = {"DEFAULT_JOURNAL_PATH", "JOURNAL_CARD_DECISION", "JOURNAL_CARD_USER_DECISION",
                 "JOURNAL_ORDER_TICKET", "JOURNAL_TICKET_OUTCOME", "load_journal"}
WRITE_ATTRIBUTES = {"write_text", "write_bytes", "rename", "unlink", "truncate", "touch", "mkdir"}
WRITE_NAMES = ("apply_proposal", "apply_proposal_entries", "_atomic_write", "build_card_proposal",
               "build_user_decision_proposal", "build_proposal")
# The names moved out of score_decision_journal.py (move check only; later additions to the modules are allowed).
COMMON_NAMES = (
    "SKILL_ROOT", "REPO_ROOT", "PROTECTED_OUTPUT_PARENTS", "REPORT_FILE", "BENCHMARK_SYMBOL",
    "MIN_SCORED_FOR_CONCLUSION", "PRICE_SOURCE", "PLACES", "DECISION_FILE", "DAY_FOLDER", "COUNTERFACTUAL_GRADE",
    "COUNTERFACTUAL_LABEL", "_decimal", "_text", "_moment", "_split_suspect", "_not_scorable", "_score_horizon",
    "_completed_sessions",
)
LEARNING_NAMES = (
    "LEARNING_SCHEMA", "PREREGISTRATION", "GATE_HORIZONS", "GATE_PRIMARY", "PATH_SESSIONS", "FLOOR_HORIZONS",
    "FLOOR_PRIMARY", "NEXT_FILL_WINDOW", "BAND_RETURNS", "BAND_HORIZON", "BAND_UP", "BAND_DOWN", "BAND_PRIMARY",
    "TRIGGER_HORIZONS", "TRIGGER_PRIMARY", "TAIL_SHARE", "COVERAGE_MAX_UNSCORABLE", "MUSEUM_HORIZON", "REQ_LABELS",
    "REQ5_GATE", "REQ5_UNK_GATE", "RESEARCH_GATE", "REQUIREMENT_CELLS", "DECISION_REQUIRED_KEYS",
    "DECISION_DAY_FIRST_KEYS", "S7_PATH_PREFIX", "RREC1_DISPLAY_KEYS", "DEFAULT_MUSEUM_PATH", "DEFAULT_EPOCHS_PATH",
    "MUSEUM_SCHEMA", "EPOCHS_SCHEMA", "MUSEUM_CATEGORIES", "LEARNING_FAILED", "REPORT_FOLDER", "TICKET_DAY",
    "KST_ZONE", "NO_BENCHMARK", "BUCKET_PRIMARY", "SHOWN_FINDINGS", "LEARNING_MESSAGES",
    "_dict", "_kst_day", "_iso_day", "_learning_failed", "load_decision_days", "load_s7_reduce",
    "load_learning_document", "_folder_order", "find_previous_learning", "_plan_shape_reason", "_eligibility",
    "_day_row", "_missing_row", "_decision_rows", "_epoch_context", "_epoch_applies", "_epoch", "_learning_env",
    "_gap", "_cf", "_path_20", "_band_quantile", "scenario_band", "band_closes", "_scored_values", "_mean",
    "_median", "_quantile_decimal", "_maybe_text", "_combined", "_shock_periods", "_blocked_gate", "_cell_gates",
    "_has_req5", "_day_units", "_episodes", "_rrec1_bundles", "_ticket_day", "_horizon_of", "_next_fill", "_spaced",
    "_sell_floor", "_ticket_band", "_scenario_band_rows", "_trigger_kinds", "_bucket_items", "_ratio", "_bucket",
    "_buckets", "_overlap_summary", "_museum_entry_errors", "_museum", "score_learning", "failed_learning",
    "_learning_tickets", "learning_symbols", "render_learning",
)
LEARNING_ENTRY_POINTS = ("score_learning", "load_decision_days", "find_previous_learning", "load_learning_document")


def parsed(name: str) -> tuple[str, ast.Module]:
    source = (SCRIPTS / name).read_bytes().decode("ascii")
    return source, ast.parse(source)


def top_level_names(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names.update(target.id for target in node.targets if isinstance(target, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


def imported_modules(tree: ast.Module) -> set[str]:
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module)
    return found


# ---------------------------------------------------------------------------------------------------------------
# (a) (b) the new modules read only
# ---------------------------------------------------------------------------------------------------------------

class NewModuleSafetyTests(unittest.TestCase):
    def test_new_modules_are_ascii_and_have_no_write_path(self) -> None:
        for name in NEW_MODULES:
            with self.subTest(name=name):
                source, tree = parsed(name)
                self.assertEqual(sorted({node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)
                                         and node.attr in WRITE_ATTRIBUTES}), [])
                self.assertEqual(source.count("write_json("), 0)

    def test_new_modules_import_no_journal_writer_no_scorer_and_no_auto_core(self) -> None:
        for name, module in NEW_MODULES.items():
            with self.subTest(name=name):
                source, tree = parsed(name)
                from_journal = {alias.name for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
                                and node.module == "portfolio_review_journal" for alias in node.names}
                self.assertLessEqual(from_journal, JOURNAL_NAMES)
                for writer in WRITE_NAMES:
                    self.assertNotIn(writer, source)
                    self.assertFalse(hasattr(module, writer), writer)
                modules = imported_modules(tree)
                self.assertNotIn("score_decision_journal", modules)
                self.assertEqual(sorted(item for item in modules if item.startswith("auto_core")), [])
        self.assertNotIn("journal_score_learning", imported_modules(parsed("journal_score_common.py")[1]))


# ---------------------------------------------------------------------------------------------------------------
# (c) explicit re-export
# ---------------------------------------------------------------------------------------------------------------

class ReExportTests(unittest.TestCase):
    def test_every_moved_name_is_the_same_object_in_the_scorer(self) -> None:
        self.assertEqual((len(COMMON_NAMES), len(set(COMMON_NAMES))), (19, 19))
        self.assertEqual((len(LEARNING_NAMES), len(set(LEARNING_NAMES))), (97, 97))
        self.assertLessEqual(set(COMMON_NAMES), top_level_names(parsed("journal_score_common.py")[1]))
        self.assertLessEqual(set(LEARNING_NAMES), top_level_names(parsed("journal_score_learning.py")[1]))
        for module, names in ((common, COMMON_NAMES), (learning_module, LEARNING_NAMES)):
            for name in names:
                with self.subTest(name=name):
                    self.assertIs(getattr(scorer, name), getattr(module, name))

    def test_the_scorer_defines_none_of_the_moved_names_and_uses_no_star_import(self) -> None:
        _source, tree = parsed("score_decision_journal.py")
        self.assertEqual(sorted(top_level_names(tree) & (set(COMMON_NAMES) | set(LEARNING_NAMES))), [])
        stars = [node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
                 and any(alias.name == "*" for alias in node.names)]
        self.assertEqual(stars, [])
        imported = {alias.name for node in tree.body if isinstance(node, ast.ImportFrom)
                    and node.module in ("journal_score_common", "journal_score_learning") for alias in node.names}
        self.assertLessEqual(set(COMMON_NAMES) | set(LEARNING_NAMES), imported)


# ---------------------------------------------------------------------------------------------------------------
# (d) the default run never reaches the learning code; (e) a learning run is unchanged by the move
# ---------------------------------------------------------------------------------------------------------------

# Recorded once by running this same scenario against the scorer before the move (HEAD bf3390d).
EXPECTED_LEARNING_KEYS = [
    "buckets", "counts", "decision_days", "decisions_root_status", "display_only", "epochs", "errors",
    "evaluation_day_kst", "gate_episodes", "gate_units", "label", "museum", "overlap_summary", "preregistration",
    "previous_report", "rrec1_units", "rrec1_unk_units", "scenario_band", "schema", "sell_floor", "shock_periods",
    "trigger_kinds",
]
EXPECTED_LEARNING_LINES = [
    "[학습 채점] 결정 날짜 3일 · 자격 3 · 제외 0 "
    "· 보존 깨짐 0 (표시 전용 D)",
    "[학습 채점] 버킷 2개 · 결론 허용 0개 (독립 "
    "단위 30건 기준)",
    "[Failure Museum] MISSING · 후보 0 · 채움 0 · 대기 0",
]
EXPECTED_LEARNING_SHA256 = "ae1a85b5ff3e60b0b8b3a1361e47399a27c143e12307951f55d05539737ec813"


class LearningRunTests(base.CliCase):
    def test_the_default_run_reaches_no_learning_code_in_either_module(self) -> None:
        self.write_day(base.doc(10, {"AAA": base.sym()}))
        guard = mock.Mock(side_effect=AssertionError("learning code ran"))
        with contextlib.ExitStack() as stack:
            for module in (scorer, learning_module):
                for name in LEARNING_ENTRY_POINTS:
                    stack.enter_context(mock.patch.object(module, name, guard))
            code, _out, report = self.run_main()
        self.assertEqual(code, 0)
        self.assertNotIn("learning", report)
        guard.assert_not_called()

    def test_the_learning_run_calls_the_scorer_entry_point(self) -> None:
        self.write_day(base.doc(10, {"AAA": base.sym()}))
        fake = mock.Mock(return_value=learning_module.failed_learning(RuntimeError("stub")))
        with mock.patch.object(scorer, "score_learning", fake):
            code, _out, report = self.run_main("--learning")
        self.assertEqual(code, 0)
        self.assertEqual(fake.call_count, 1)
        self.assertEqual(report["learning"]["errors"], [{"reason": "LEARNING_FAILED:RuntimeError:stub"}])

    def test_a_learning_run_matches_the_output_recorded_before_the_move(self) -> None:
        for document in (base.doc(10, {"AAA": base.sym(), "BBB": base.sym(role="held", buy=False, sell=True)}),
                         base.doc(11, {"AAA": base.sym()}),
                         base.doc(30, {"AAA": base.sym(buy=False), "CCC": base.sym()})):
            path = self.root / document["run_day_kst"] / "decision.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(document, sort_keys=True), encoding="utf-8")
        self.inputs = {**self.inputs, "closes": base.flat_closes(AAA={base.S[16]: "110", base.S[40]: "90"},
                                                                CCC={base.S[45]: "120"})}
        code, out, report = self.run_main("--learning")
        learning = report["learning"]
        self.assertEqual(code, 0)
        self.assertEqual(sorted(learning), EXPECTED_LEARNING_KEYS)
        self.assertEqual(scorer.render_learning(learning), EXPECTED_LEARNING_LINES)
        printed = out.splitlines()
        start = printed.index(EXPECTED_LEARNING_LINES[0])
        self.assertEqual(printed[start:start + len(EXPECTED_LEARNING_LINES)], EXPECTED_LEARNING_LINES)
        self.assertEqual(hashlib.sha256(json.dumps(learning, sort_keys=True).encode("utf-8")).hexdigest(),
                         EXPECTED_LEARNING_SHA256)


if __name__ == "__main__":
    unittest.main()
