"""Tests for devq-api stage 1 (dev-pipeline Judge on API credits through the Agent SDK) and devq-bapi (31-day cap,
day closures, the Builder on API credits, builder-after, the key value search and the probe).

Covers devpipe pick-route / api-spend-record / route-fallback / builder-after / probe-gate / judge_routes /
builder_routes / test_env, sdk_agent.py with a fake claude_agent_sdk module, and static checks of tools/dev-run.ps1
and tools/devq-api-probe.ps1. Everything runs in temporary folders with fake
keys: no claude, no real SDK, no API call, no Windows task and no real ledger or user environment variable.
"""
import contextlib
import datetime
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "tools" / "dev_pipeline"
sys.path.insert(0, str(PIPELINE))
import devpipe  # noqa: E402
import sdk_agent  # noqa: E402

TASK = "t-api"
FAKE_KEY = "sk-ant-api03-FAKEKEY-for-tests-only-0123456789abcdef"
KEY_NAMES = ("INVESTV2_DEVQ_API_KEY", "INVESTV2_ANTHROPIC_API_KEY", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN",
             "ANTHROPIC_BASE_URL", "ANTHROPIC_CUSTOM_HEADERS", "ANTHROPIC_PROFILE")
GOOD_REF = "card cmsg_0137MRzn9nuDvvQmVxm6WeX9TESTTESTTESTTESTTEST option A by user_01KuMGKfZu1SBYxtMmg4vAiH"
GOOD_KST = "2026-11-25 09:32:27 KST"
ON = {"judge_enabled": True, "approved_ref": GOOD_REF, "approved_kst": GOOD_KST}
OFF = {"judge_enabled": False, "approved_ref": "", "approved_kst": ""}
# 2026-11-25 10:00 KST
NOW = datetime.datetime(2026, 11, 25, 1, 0, tzinfo=datetime.timezone.utc)
# The keys devpipe and the proposal read from a `claude -p --output-format json` Judge envelope.
CLAUDE_P_KEYS = ("type", "subtype", "is_error", "result", "num_turns", "total_cost_usd", "usage", "modelUsage",
                 "session_id", "duration_ms")


def _remove_readonly(func, path, _info):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def remove_tree(path):
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=_remove_readonly)
    else:
        shutil.rmtree(path, onerror=_remove_readonly)


def run_git(cwd, *args):
    proc = subprocess.run(["git", *args], cwd=str(cwd), stdin=subprocess.DEVNULL, capture_output=True)
    if proc.returncode != 0:
        raise AssertionError("git %s failed: %s" % (" ".join(args), proc.stderr.decode("utf-8", "replace")))
    return proc.stdout.decode("utf-8", "replace").strip()


def run_main(argv):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = devpipe.main(argv)
    return code, out.getvalue().strip()


def judge_text(verdict="PASS"):
    body = {"verdict": verdict, "class_ok": True, "items": [{"id": "G1", "result": verdict}],
            "min_fixes": [] if verdict == "PASS" else ["fix x"]}
    return ("| 항목 | 결과 | 근거 |\n|---|---|---|\n| G1 | %s | a.py:1 |\n\n```json\n%s\n```\nVERDICT: %s\n"
            % (verdict, json.dumps(body, ensure_ascii=False), verdict))


def api_envelope(is_error=True, turns=0, status=None, result=None, subtype="success", cost=0.5):
    return {"type": "result", "subtype": subtype, "is_error": is_error, "result": result, "num_turns": turns,
            "total_cost_usd": cost, "usage": None, "modelUsage": None, "session_id": "s", "duration_ms": 10,
            "route": "api", "api_error_status": status, "kst_end": "2026-11-25T10:00:00+09:00"}


def patch_now(moment=NOW):
    return mock.patch.object(devpipe, "kst_now", return_value=moment.astimezone(devpipe.KST))


def patch_sdk(present=True):
    real = importlib.util.find_spec

    def fake(name, *args, **kwargs):
        if name == devpipe.API_SDK_MODULE:
            return object() if present else None
        return real(name, *args, **kwargs)
    return mock.patch.object(devpipe.importlib.util, "find_spec", side_effect=fake)


class ApiRepo:
    """A temp main repository with docs/claude/devq-api-route.json committed and an empty run folder."""

    def __init__(self, case, head_config=ON):
        self.tmp = Path(tempfile.mkdtemp(prefix="devq-api-test-")).resolve()
        case.addCleanup(remove_tree, self.tmp)
        self.repo = self.tmp / "repo"
        (self.repo / "docs" / "claude").mkdir(parents=True)
        (self.repo / ".gitignore").write_bytes(b"workspace/outputs/dev-runs/\n")
        run_git(self.repo, "init", "-q", "-b", "main")
        for key, value in (("core.autocrlf", "false"), ("user.name", "devq-api-test"),
                           ("user.email", "devq-api-test@example.invalid"), ("commit.gpgsign", "false")):
            run_git(self.repo, "config", key, value)
        if head_config is not None:
            self.write_config(head_config)
        else:
            (self.repo / "docs" / "claude" / "notes.md").write_bytes(b"notes\n")
        self.commit("init")
        self.root = self.repo / devpipe.RUNS_REL
        self.run_dir = self.root / TASK
        devpipe.write_json(self.run_dir / "run.json", {"id": TASK, "repo": str(self.repo)})

    def write_config(self, config):
        data = config if isinstance(config, bytes) else (json.dumps(config) + "\n").encode("utf-8")
        (self.repo / devpipe.API_ROUTE_REL).write_bytes(data)

    def commit(self, message):
        run_git(self.repo, "add", "-A")
        run_git(self.repo, "commit", "-q", "-m", message)

    def ledger(self, *entries):
        with open(self.root / devpipe.API_SPEND_NAME, "a", encoding="utf-8", newline="\n") as handle:
            for entry in entries:
                handle.write((entry if isinstance(entry, str) else json.dumps(entry)) + "\n")

    def pick(self, role="judge", key="yes", sdk=True, moment=NOW):
        with patch_now(moment), patch_sdk(sdk):
            return run_main(["pick-route", "--run-dir", str(self.run_dir), "--role", role, "--key-present", key])


def spend(kind, usd, task=TASK, attempt=1, kst="2026-11-25T09:00:00+09:00", role=None):
    entry = {"kst": kst, "id": task, "attempt": attempt, "kind": kind, "usd": usd}
    if role is not None:
        entry["role"] = role
    return entry


def read_entries(case, entries):
    """Entries as read_spend_entries returns them, from a temporary ledger file."""
    folder = Path(tempfile.mkdtemp(prefix="devq-api-ledger-"))
    case.addCleanup(remove_tree, folder)
    path = folder / devpipe.API_SPEND_NAME
    path.write_text("".join((e if isinstance(e, str) else json.dumps(e)) + "\n" for e in entries), encoding="utf-8")
    return devpipe.read_spend_entries(path)


def kst_text(moment):
    return moment.astimezone(devpipe.KST).isoformat(timespec="seconds")


# ------------------------------------------------------------------------------------------ pick-route

class PickRouteTests(unittest.TestCase):
    def test_all_conditions_give_api_with_full_budget(self):
        fx = ApiRepo(self)
        self.assertEqual(fx.pick(), (0, "ROUTE api reason=ok budget=8.00"))

    def test_subscription_table(self):
        cases = []

        def head_off(fx):
            fx.write_config(OFF)
            fx.commit("off")
        cases.append(("head_off", head_off, {}, "disabled"))

        def worktree_only_on(fx):
            fx.write_config(OFF)
            fx.commit("off")
            fx.write_config(ON)  # uncommitted: the working tree is never read
        cases.append(("worktree_only_on", worktree_only_on, {}, "disabled"))

        def bad_ref(fx):
            fx.write_config(dict(ON, approved_ref="card cmsg_short option A by user_01KuMGKfZu1SBYxtMmg4vAiH"))
            fx.commit("bad ref")
        cases.append(("approved_ref_format", bad_ref, {}, "config_invalid"))

        def other_user(fx):
            fx.write_config(dict(ON, approved_ref=GOOD_REF.replace("user_01KuMGKfZu1SBYxtMmg4vAiH", "user_someone")))
            fx.commit("other user")
        cases.append(("approved_ref_other_user", other_user, {}, "config_invalid"))

        def bad_kst(fx):
            fx.write_config(dict(ON, approved_kst="2026-11-25T09:32:27+09:00"))
            fx.commit("bad kst")
        cases.append(("approved_kst_format", bad_kst, {}, "config_invalid"))

        def extra_key(fx):
            fx.write_config(dict(ON, monthly_cap_usd=500))
            fx.commit("extra key")
        cases.append(("extra_key_cannot_raise_cap", extra_key, {}, "config_invalid"))

        def string_true(fx):
            fx.write_config(dict(ON, judge_enabled="true"))
            fx.commit("string")
        cases.append(("judge_enabled_not_bool", string_true, {}, "config_invalid"))

        def not_json(fx):
            fx.write_config(b"{judge_enabled: true}\n")
            fx.commit("not json")
        cases.append(("not_json", not_json, {}, "config_invalid"))

        def off_file(fx):
            (fx.root / devpipe.API_OFF_NAME).write_bytes(b"")
        cases.append(("off_file", off_file, {}, "off_file"))

        def closed(fx):
            (fx.root / (devpipe.API_CLOSED_PREFIX + "2026-11")).write_bytes(b"{}\n")
        cases.append(("closed_month", closed, {}, "closed_month"))

        cases.append(("no_key", lambda fx: None, {"key": "no"}, "no_key"))
        cases.append(("no_sdk", lambda fx: None, {"sdk": False}, "no_sdk"))

        def low(fx):
            fx.ledger(spend("reserve", 8, attempt=1), spend("actual", 87.5, attempt=1))
        cases.append(("remaining_below_floor", low, {}, "cap"))

        def unreadable(fx):
            fx.ledger(spend("reserve", 1), "{not json")
        cases.append(("ledger_unreadable", unreadable, {}, "cap"))

        def bad_entry(fx):
            fx.ledger(spend("reserve", -1))
        cases.append(("ledger_negative", bad_entry, {}, "cap"))

        def no_tz(fx):
            fx.ledger(spend("reserve", 1, kst="2026-11-25T09:00:00"))
        cases.append(("ledger_kst_without_offset", no_tz, {}, "cap"))

        def ledger_dir(fx):
            (fx.root / devpipe.API_SPEND_NAME).mkdir()
        cases.append(("ledger_is_a_folder", ledger_dir, {}, "cap"))

        cases.append(("builder_role_without_builder_switch", lambda fx: None, {"role": "builder"}, "builder_disabled"))

        def closed_today(fx):
            (fx.root / (devpipe.API_CLOSED_PREFIX + "2026-11-25")).write_bytes(b"{}\n")
        cases.append(("closed_today", closed_today, {}, "closed_today"))

        for name, prepare, kwargs, reason in cases:
            with self.subTest(case=name):
                fx = ApiRepo(self)
                prepare(fx)
                self.assertEqual(fx.pick(**kwargs), (0, "ROUTE subscription reason=%s" % reason))

    def test_file_missing_in_head_is_disabled(self):
        fx = ApiRepo(self, head_config=None)
        fx.write_config(ON)  # present only in the working tree
        self.assertEqual(fx.pick(), (0, "ROUTE subscription reason=disabled"))

    def test_head_on_wins_over_working_tree_off(self):
        fx = ApiRepo(self)
        fx.write_config(OFF)  # uncommitted
        self.assertEqual(fx.pick(), (0, "ROUTE api reason=ok budget=8.00"))

    def test_budget_is_the_remaining_amount_below_the_per_judge_cap(self):
        fx = ApiRepo(self)
        fx.ledger(spend("reserve", 8, task="a-run"), spend("actual", 85.5, task="a-run"))
        self.assertEqual(fx.pick(), (0, "ROUTE api reason=ok budget=4.50"))
        fx.ledger(spend("reserve", 1.5, task="b-run"))
        self.assertEqual(fx.pick(), (0, "ROUTE api reason=ok budget=3.00"))  # exactly the floor still runs
        fx.ledger(spend("reserve", 0.01, task="c-run"))
        self.assertEqual(fx.pick(), (0, "ROUTE subscription reason=cap"))

    def test_constants(self):
        self.assertEqual((devpipe.DEVQ_API_WINDOW_CAP_USD, devpipe.DEVQ_API_WINDOW_DAYS, devpipe.DEVQ_API_MIN_REMAINING_USD,
                          devpipe.JUDGE_MAX_BUDGET_USD, devpipe.BUILDER_MAX_BUDGET_USD, devpipe.PROBE_MAX_BUDGET_USD),
                         (90, 31, 3, 8, 12, 1))
        self.assertFalse(hasattr(devpipe, "DEVQ_API_MONTHLY_CAP_USD"))
        self.assertEqual(sdk_agent.MAX_BUDGET_USD, devpipe.JUDGE_MAX_BUDGET_USD)
        self.assertEqual(sdk_agent.BUILDER_MAX_BUDGET_USD, devpipe.BUILDER_MAX_BUDGET_USD)
        self.assertEqual(sdk_agent.PROBE_MAX_BUDGET_USD, devpipe.PROBE_MAX_BUDGET_USD)
        self.assertEqual(sdk_agent.ROLE_BUDGET_LIMITS, {"judge": 8, "builder": 12, "probe": 1})
        self.assertEqual(devpipe.API_CLOSE_STATUSES, (401, 403, 429))

    def test_repository_switch_is_off(self):
        raw = (ROOT / devpipe.API_ROUTE_REL).read_bytes()
        self.assertEqual(json.loads(raw.decode("utf-8")), OFF)


class MonthBoundaryTests(unittest.TestCase):
    """devq-bapi: closures written before the change (_api-closed-<YYYY-MM>) still close their KST month only."""

    def test_kst_month(self):
        utc = datetime.timezone.utc
        self.assertEqual(devpipe.kst_month(datetime.datetime(2026, 11, 30, 16, 0, tzinfo=utc)), "2026-12")
        self.assertEqual(devpipe.kst_month(datetime.datetime(2026, 11, 30, 14, 59, tzinfo=utc)), "2026-11")

    def test_old_month_marker_closes_only_its_month_and_spend_stays_in_the_window(self):
        fx = ApiRepo(self)
        fx.ledger(spend("reserve", 8, kst="2026-11-30T23:30:00+09:00"), spend("actual", 58, kst="2026-11-30T23:50:00+09:00"))
        (fx.root / (devpipe.API_CLOSED_PREFIX + "2026-11")).write_bytes(b"{}\n")
        late_november = datetime.datetime(2026, 11, 30, 14, 59, tzinfo=datetime.timezone.utc)  # 23:59 KST
        self.assertEqual(fx.pick(moment=late_november), (0, "ROUTE subscription reason=closed_month"))
        december = datetime.datetime(2026, 11, 30, 16, 0, tzinfo=datetime.timezone.utc)  # 12-01 01:00 KST
        self.assertEqual(fx.pick(moment=december), (0, "ROUTE api reason=ok budget=8.00"))

    def test_entry_month_is_taken_in_kst(self):
        entries = read_entries(self, [spend("reserve", 5, kst="2026-11-30T16:00:00+00:00"),
                                      spend("reserve", 2, task="x", kst="2026-11-30T14:59:00+00:00")])
        self.assertEqual([e["month"] for e in entries], ["2026-12", "2026-11"])
        self.assertEqual(devpipe.window_spend(entries, NOW + datetime.timedelta(days=10)), 7)


class LedgerTests(unittest.TestCase):
    def test_reserve_counts_until_actual_replaces_it(self):
        def total(entries):
            return devpipe.window_spend(read_entries(self, entries), NOW)
        reserve_only = [spend("reserve", 8)]
        self.assertEqual(total(reserve_only), 8)
        closed = reserve_only + [spend("actual", 1.25)]
        self.assertEqual(total(closed), 1.25)
        two_runs = closed + [spend("reserve", 8, task="t-other", attempt=2)]
        self.assertEqual(total(two_runs), 9.25)
        # A reused (id, attempt): each actual closes the reserve written right before it.
        reused = closed + [spend("reserve", 8), spend("actual", 2)]
        self.assertEqual(total(reused), 3.25)
        timeout_then_run = [spend("reserve", 8), spend("reserve", 6), spend("actual", 1)]
        self.assertEqual(total(timeout_then_run), 9)

    def test_api_spend_record_reserve_and_actual_from_envelope(self):
        fx = ApiRepo(self)
        with patch_now():
            self.assertEqual(run_main(["api-spend-record", "--run-dir", str(fx.run_dir), "--attempt", "1",
                                       "--kind", "reserve", "--usd", "8.00"])[0], 0)
            # No envelope yet: nothing is written and the reserve keeps counting.
            self.assertEqual(run_main(["api-spend-record", "--run-dir", str(fx.run_dir), "--attempt", "1",
                                       "--kind", "actual"]), (1, "API_SPEND SKIP kind=actual reason=no_cost"))
            (fx.run_dir / "judge-1.json").write_text(json.dumps(api_envelope(False, 7, cost=1.75)), encoding="utf-8")
            self.assertEqual(run_main(["api-spend-record", "--run-dir", str(fx.run_dir), "--attempt", "1",
                                       "--kind", "actual"]), (0, "API_SPEND OK kind=actual attempt=1 usd=1.7500"))
        lines = (fx.root / devpipe.API_SPEND_NAME).read_text(encoding="utf-8").splitlines()
        self.assertEqual([json.loads(line) for line in lines], [
            {"kst": "2026-11-25T10:00:00+09:00", "id": TASK, "attempt": 1, "kind": "reserve", "usd": 8.0, "role": "judge"},
            {"kst": "2026-11-25T10:00:00+09:00", "id": TASK, "attempt": 1, "kind": "actual", "usd": 1.75, "role": "judge"}])
        self.assertEqual(devpipe.window_spend(devpipe.read_spend_entries(fx.root / devpipe.API_SPEND_NAME), NOW), 1.75)

    def test_actual_ignores_subscription_envelope_and_bad_values(self):
        fx = ApiRepo(self)
        envelope = api_envelope(False, 7, cost=1.0)
        del envelope["route"]
        (fx.run_dir / "judge-1.json").write_text(json.dumps(envelope), encoding="utf-8")
        self.assertEqual(run_main(["api-spend-record", "--run-dir", str(fx.run_dir), "--attempt", "1",
                                   "--kind", "actual"])[0], 1)
        self.assertEqual(run_main(["api-spend-record", "--run-dir", str(fx.run_dir), "--attempt", "1",
                                   "--kind", "reserve"]), (2, "API_SPEND STOP_API_SPEND reason=usd"))
        for value in ("nan", "inf", "-1"):
            with self.subTest(value=value):
                self.assertEqual(run_main(["api-spend-record", "--run-dir", str(fx.run_dir), "--attempt", "1",
                                           "--kind", "reserve", "--usd", value])[0], 2)
        self.assertFalse((fx.root / devpipe.API_SPEND_NAME).exists())


# -------------------------------------------------------------------------------------- route-fallback

class RouteFallbackTests(unittest.TestCase):
    def fallback(self, envelope, moment=NOW):
        fx = ApiRepo(self)
        if envelope is not None:
            (fx.run_dir / "judge-1.json").write_text(json.dumps(envelope), encoding="utf-8")
        with patch_now(moment):
            code, line = run_main(["route-fallback", "--run-dir", str(fx.run_dir), "--attempt", "1"])
        closed = sorted(p.name for p in fx.root.glob(devpipe.API_CLOSED_PREFIX + "*"))
        return fx, code, line, closed

    def test_pre_work_error_runs_again_without_closing(self):
        fx, code, line, closed = self.fallback(api_envelope(True, 0, subtype="sdk_exception"))
        self.assertEqual((code, line), (0, "FALLBACK yes reason=pre_work_error:status=none:turns=0 closed=no"))
        self.assertEqual(closed, [])
        self.assertFalse((fx.run_dir / "judge-1.json").exists())
        self.assertEqual(json.loads((fx.run_dir / "judge-1.api.json").read_text(encoding="utf-8"))["route"], "api")

    def test_auth_error_closes_the_day(self):
        fx, code, line, closed = self.fallback(api_envelope(True, 1, status=401, result="Invalid API key"))
        self.assertEqual((code, line), (0, "FALLBACK yes reason=pre_work_error:status=401:turns=1 closed=2026-11-25"))
        self.assertEqual(closed, ["_api-closed-2026-11-25"])
        marker = json.loads((fx.root / "_api-closed-2026-11-25").read_text(encoding="utf-8"))
        self.assertEqual((marker["id"], marker["attempt"], marker["api_error_status"]), (TASK, 1, 401))

    def test_credit_balance_400_closes_the_day(self):
        _, code, line, closed = self.fallback(api_envelope(True, 1, status=400, result="Credit balance is too low"))
        self.assertEqual(code, 0)
        self.assertEqual(closed, ["_api-closed-2026-11-25"])
        _, code, line, closed = self.fallback(api_envelope(True, 0, status=400, result="Usage LIMIT reached"))
        self.assertEqual(closed, ["_api-closed-2026-11-25"])

    def test_other_pre_work_errors_do_not_close(self):
        for status, result in ((400, "bad request"), (500, "server error"), (529, "overloaded"), (None, None)):
            with self.subTest(status=status):
                _, code, line, closed = self.fallback(api_envelope(True, 0, status=status, result=result))
                self.assertEqual(code, 0)
                self.assertTrue(line.endswith("closed=no"), line)
                self.assertEqual(closed, [])

    def test_rate_limit_and_forbidden_close(self):
        for status in (403, 429):
            with self.subTest(status=status):
                _, code, _, closed = self.fallback(api_envelope(True, 1, status=status))
                self.assertEqual((code, closed), (0, ["_api-closed-2026-11-25"]))

    def test_no_second_run_after_work_or_on_budget_stop(self):
        cases = (
            (api_envelope(True, 3, status=401), "FALLBACK no reason=after_work:turns=3"),
            (api_envelope(True, 5, subtype="error_max_budget_usd"), "FALLBACK no reason=max_budget"),
            (api_envelope(True, 1, subtype="error_max_budget_usd"), "FALLBACK no reason=max_budget"),
            (api_envelope(False, 6, result=judge_text()), "FALLBACK no reason=not_error"),
            (api_envelope(True, None), "FALLBACK no reason=turns_unknown"),
            (dict(api_envelope(True, 0), route=None), "FALLBACK no reason=not_api_envelope"),
            (None, "FALLBACK no reason=no_envelope"),
        )
        for envelope, expected in cases:
            with self.subTest(expected=expected):
                fx, code, line, closed = self.fallback(envelope)
                self.assertEqual((code, line, closed), (1, expected, []))
                self.assertFalse((fx.run_dir / "judge-1.api.json").exists())

    def test_day_of_the_closure_is_kst(self):
        december = datetime.datetime(2026, 11, 30, 16, 0, tzinfo=datetime.timezone.utc)
        _, _, line, closed = self.fallback(api_envelope(True, 0, status=429), moment=december)
        self.assertTrue(line.endswith("closed=2026-12-01"))
        self.assertEqual(closed, ["_api-closed-2026-12-01"])


# ------------------------------------------------------------------------------- result.json routes

class JudgeRoutesTests(unittest.TestCase):
    OLD_RESULT_KEYS = {"id", "status", "class", "class_reasons", "base", "main_branch", "worktree", "branch",
                       "diff_hash", "judge_file", "judge_file_sha256", "judge_verdict", "tests", "retries", "reasons",
                       "changed_files", "attempts", "builder_runs", "started_utc", "finished_utc", "next", "line"}

    def test_write_result_adds_judge_routes(self):
        fx = ApiRepo(self)
        run = {"id": TASK, "repo": str(fx.repo), "base": "0" * 40, "main_branch": "main", "worktree": "wt",
               "branch": "worktree-" + TASK, "class_initial": "general", "started_utc": "2026-11-25T00:00:00Z"}
        devpipe.write_json(fx.run_dir / "run.json", run)
        for attempt in (1, 2):
            devpipe.write_json(fx.run_dir / ("checks-%d.json" % attempt), {"class": "general", "reasons": []})
        sub = api_envelope(False, 4, result=judge_text("FAIL"))
        del sub["route"]
        (fx.run_dir / "judge-1.api.json").write_text(json.dumps(api_envelope(True, 0)), encoding="utf-8")
        (fx.run_dir / "judge-1.json").write_text(json.dumps(sub), encoding="utf-8")
        (fx.run_dir / "judge-2.json").write_text(json.dumps(api_envelope(False, 5, result=judge_text())),
                                                 encoding="utf-8")
        args = type("A", (), {"run_dir": str(fx.run_dir), "status": "JUDGE_ERROR", "retries": 1, "reason": None})()
        with contextlib.redirect_stdout(io.StringIO()):
            devpipe.cmd_write_result(args)
        expected = [{"attempt": 1, "route": "fallback"}, {"attempt": 2, "route": "api"}]
        result = devpipe.read_json(fx.run_dir / "result.json")
        self.assertEqual(result["judge_routes"], expected)
        self.assertEqual(set(result) - self.OLD_RESULT_KEYS, {"judge_routes", "builder_routes"})
        self.assertEqual(result["builder_routes"], [])
        self.assertEqual(devpipe.read_json(fx.root / "LATEST.json")["judge_routes"], expected)

    def test_routes_per_attempt(self):
        fx = ApiRepo(self)
        sub = api_envelope(False, 4)
        del sub["route"]
        (fx.run_dir / "judge-1.json").write_text(json.dumps(sub), encoding="utf-8")
        (fx.run_dir / "judge-2.json").write_bytes(b"not json")
        self.assertEqual(devpipe.judge_routes(fx.run_dir, [1, 2, 3]),
                         [{"attempt": 1, "route": "subscription"}, {"attempt": 2, "route": "subscription"}])


# -------------------------------------------------------------------------------------------- test_env

class TestEnvTests(unittest.TestCase):
    def test_key_names_never_reach_a_test_run(self):
        fake = {"INVESTV2_DEVQ_API_KEY": FAKE_KEY, "INVESTV2_ANTHROPIC_API_KEY": FAKE_KEY,
                "ANTHROPIC_API_KEY": FAKE_KEY, "DEVQ_KEEP_ME": "1"}
        with mock.patch.dict(os.environ, fake):
            env = devpipe.test_env("pyc")
        for name in devpipe.API_KEY_ENV_NAMES:
            self.assertNotIn(name, {k.upper() for k in env})
        self.assertNotIn(FAKE_KEY, json.dumps(env))
        self.assertEqual(env["DEVQ_KEEP_ME"], "1")
        self.assertEqual(env["PYTHONDONTWRITEBYTECODE"], "1")


# ------------------------------------------------------------------------------------------- sdk_agent

FAKE_SDK_SOURCE = '''
import dataclasses
import hashlib
import json
import os

PLAN = None
CALLS = []
WATCHED = %r


class ClaudeAgentOptions:
    def __init__(self, **kwargs):
        self.kwargs = kwargs


@dataclasses.dataclass
class AssistantMessage:
    content: list


@dataclasses.dataclass
class UserMessage:
    content: object


@dataclasses.dataclass
class ToolUseBlock:
    id: str
    name: str
    input: dict


@dataclasses.dataclass
class ToolResultBlock:
    tool_use_id: str
    content: object = None
    is_error: bool = None


@dataclasses.dataclass
class ResultMessage:
    subtype: str
    duration_ms: int
    duration_api_ms: int
    is_error: bool
    num_turns: int
    session_id: str
    total_cost_usd: float = None
    usage: dict = None
    result: str = None
    model_usage: dict = None
    api_error_status: int = None


class ResultError(Exception):
    def __init__(self, message, api_error_status=None):
        super().__init__(message)
        self.api_error_status = api_error_status


def _plan(prompt, options):
    """PLAN: a plan, or a list with one plan per call. A plan may be a function of (prompt, option values): it can make
    the worktree and files a real run would make, and returns the plan."""
    plan = PLAN[len(CALLS)] if isinstance(PLAN, list) else PLAN
    if callable(plan):
        plan = plan(prompt, options.kwargs)
    if plan is not None:
        return plan
    with open(os.environ["FAKE_SDK_PLAN"], encoding="utf-8") as handle:
        return json.load(handle)


async def query(*, prompt, options):
    plan = _plan(prompt, options)
    env = options.kwargs.get("env", {})
    record = {"prompt": prompt, "options": {k: v for k, v in options.kwargs.items() if k not in ("env", "stderr")},
              "has_stderr": callable(options.kwargs.get("stderr")),
              "env": dict(env) if plan.get("keep_env") else None,
              "env_names": sorted(env),
              "env_sha256": {k: hashlib.sha256(v.encode("utf-8")).hexdigest() for k, v in env.items()},
              "process_env_names": sorted(name for name in WATCHED if name in os.environ)}
    CALLS.append(record)
    if os.environ.get("FAKE_SDK_RECORD"):
        with open(os.environ["FAKE_SDK_RECORD"], "w", encoding="utf-8") as handle:
            json.dump(record, handle)
    for _ in range(plan.get("assistant", 0)):
        yield AssistantMessage(content=[])
    for line in plan.get("stderr", []):
        options.kwargs["stderr"](line)
    for number, tool in enumerate(plan.get("tools", [])):
        use_id = "toolu_%%d" %% number
        yield AssistantMessage(content=[ToolUseBlock(id=use_id, name=tool["name"],
                                                     input=tool.get("input", {"command": "x"}))])
        if tool.get("result") is not None:
            yield UserMessage(content=[ToolResultBlock(tool_use_id=use_id, content=tool["result"],
                                                       is_error=tool.get("is_error"))])
    if plan.get("result") is not None:
        yield ResultMessage(**plan["result"])
    if plan.get("raise"):
        raise ResultError(plan["raise"]["message"], plan["raise"].get("status"))
''' % (KEY_NAMES,)

PASS_RESULT = {"subtype": "success", "duration_ms": 1200, "duration_api_ms": 1100, "is_error": False, "num_turns": 3,
               "session_id": "sess-1", "total_cost_usd": 1.25, "usage": {"input_tokens": 10, "output_tokens": 5},
               "result": judge_text(), "model_usage": {"claude-opus": {"costUSD": 1.25}}}


def agent_argv(out, budget="8.00", prompt="Read workspace/outputs/dev-runs/t-api/judge-prompt.md and follow it exactly."):
    return ["--role", "judge", "--cli", "C:/fake/claude.exe", "--cwd", "C:/fake/worktree", "--prompt-file-line",
            prompt, "--max-turns", "80", "--budget", budget, "--out", str(out)]


class SdkAgentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="devq-api-sdk-"))
        self.addCleanup(remove_tree, self.tmp)
        self.fake = types.ModuleType("claude_agent_sdk")
        patcher = mock.patch.dict(sys.modules, {"claude_agent_sdk": self.fake})
        patcher.start()
        self.addCleanup(patcher.stop)
        exec(compile(FAKE_SDK_SOURCE, "fake_claude_agent_sdk", "exec"), self.fake.__dict__)

    def run_agent(self, plan, environ=None, argv=None):
        self.fake.PLAN = plan
        self.fake.CALLS.clear()
        if environ is None:
            environ = {name: FAKE_KEY if name == "INVESTV2_DEVQ_API_KEY" else "other-fake-value" for name in KEY_NAMES}
            environ["KEEP"] = "1"
        out = self.tmp / "judge-1.json"
        with contextlib.redirect_stdout(io.StringIO()) as stdout:
            code = sdk_agent.main(argv or agent_argv(out), environ=environ)
        raw = out.read_bytes() if out.is_file() else b""
        return code, stdout.getvalue(), raw, environ

    def test_options_match_the_subscription_judge(self):
        code, stdout, raw, environ = self.run_agent({"assistant": 2, "result": PASS_RESULT})
        self.assertEqual((code, stdout), (0, "SDK-AGENT judge ok turns=3\n"))
        call = self.fake.CALLS[0]
        options = call["options"]
        self.assertEqual(options["system_prompt"], {"type": "preset", "preset": "claude_code"})
        self.assertEqual((options["model"], options["effort"]), ("opus", "xhigh"))
        self.assertEqual(options["tools"], ["Read", "Grep", "Glob"])
        self.assertEqual(options["disallowed_tools"], ["mcp__*"])
        self.assertIs(options["strict_mcp_config"], True)
        self.assertEqual(options["setting_sources"], ["project"])
        self.assertEqual(options["extra_args"], {"permission-prompts": "none"})
        self.assertEqual((options["max_turns"], options["max_budget_usd"]), (80, 8.0))
        self.assertEqual((options["cli_path"], options["cwd"]), ("C:/fake/claude.exe", "C:/fake/worktree"))
        self.assertNotIn("allowed_tools", options)
        self.assertNotIn("permission_mode", options)
        self.assertEqual(call["prompt"], "Read workspace/outputs/dev-runs/t-api/judge-prompt.md and follow it exactly.")
        self.assertEqual(call["env_names"], ["ANTHROPIC_API_KEY"])
        self.assertEqual(call["env_sha256"]["ANTHROPIC_API_KEY"], hashlib.sha256(FAKE_KEY.encode("utf-8")).hexdigest())
        for name in KEY_NAMES:
            self.assertNotIn(name, environ)
        self.assertEqual(environ["KEEP"], "1")

    def test_envelope_reads_like_claude_p(self):
        _, _, raw, _ = self.run_agent({"assistant": 2, "result": PASS_RESULT})
        envelope = json.loads(raw.decode("utf-8"))
        self.assertTrue(set(CLAUDE_P_KEYS) <= set(envelope))
        self.assertEqual(set(envelope), set(sdk_agent.ENVELOPE_KEYS))
        self.assertEqual((envelope["route"], envelope["total_cost_usd"], envelope["num_turns"]), ("api", 1.25, 3))
        self.assertEqual(envelope["modelUsage"], {"claude-opus": {"costUSD": 1.25}})
        self.assertTrue(re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+09:00$", envelope["kst_end"]))
        parsed = devpipe.parse_judge_envelope(raw)
        self.assertTrue(parsed["ok"], parsed)
        self.assertEqual((parsed["verdict"], parsed["class_ok"]), ("PASS", True))

    def test_no_key_never_calls_the_sdk(self):
        environ = {"ANTHROPIC_API_KEY": "other-fake-value"}
        code, stdout, raw, environ = self.run_agent({"result": PASS_RESULT}, environ=environ)
        self.assertEqual((code, stdout), (1, "SDK-AGENT judge error turns=0\n"))
        self.assertEqual(self.fake.CALLS, [])
        envelope = json.loads(raw.decode("utf-8"))
        self.assertEqual((envelope["is_error"], envelope["subtype"], envelope["num_turns"]), (True, "no_key", 0))
        self.assertEqual(environ, {})
        self.assertEqual(devpipe.fallback_decision(envelope)[0], True)

    def test_exception_before_work_records_type_and_status_only(self):
        plan = {"raise": {"message": "boom message text that must not be copied", "status": 401}}
        code, stdout, raw, _ = self.run_agent(plan)
        self.assertEqual((code, stdout), (1, "SDK-AGENT judge error turns=0\n"))
        envelope = json.loads(raw.decode("utf-8"))
        self.assertEqual((envelope["is_error"], envelope["subtype"], envelope["error_type"], envelope["api_error_status"],
                          envelope["num_turns"], envelope["result"]), (True, "sdk_exception", "ResultError", 401, 0, None))
        self.assertNotIn(b"boom", raw)
        self.assertEqual(devpipe.fallback_decision(envelope), (True, "pre_work_error:status=401:turns=0", True))

    def test_exception_after_work_is_not_run_again(self):
        code, _, raw, _ = self.run_agent({"assistant": 4, "raise": {"message": "x"}})
        envelope = json.loads(raw.decode("utf-8"))
        self.assertEqual((code, envelope["num_turns"]), (1, 4))
        self.assertEqual(devpipe.fallback_decision(envelope)[0], False)

    def test_error_result_then_exit_error_keeps_the_result(self):
        result = dict(PASS_RESULT, is_error=True, num_turns=1, result="API Error: credit balance too low",
                      api_error_status=400, total_cost_usd=0.0)
        code, _, raw, _ = self.run_agent({"result": result, "raise": {"message": "exit 1", "status": 400}})
        envelope = json.loads(raw.decode("utf-8"))
        self.assertEqual((code, envelope["subtype"], envelope["num_turns"], envelope["api_error_status"],
                          envelope["error_type"]), (1, "success", 1, 400, "ResultError"))
        self.assertEqual(devpipe.fallback_decision(envelope), (True, "pre_work_error:status=400:turns=1", True))
        self.assertEqual(devpipe.parse_judge_envelope(raw)["error"], "ENVELOPE_IS_ERROR")

    def test_non_bool_is_error_counts_as_error(self):
        _, _, raw, _ = self.run_agent({"result": dict(PASS_RESULT, is_error=None)})
        self.assertIs(json.loads(raw.decode("utf-8"))["is_error"], True)

    def test_key_is_redacted_from_any_text(self):
        result = dict(PASS_RESULT, result="echo " + FAKE_KEY + "\n" + judge_text())
        _, stdout, raw, _ = self.run_agent({"result": result})
        self.assertNotIn(FAKE_KEY.encode("utf-8"), raw)
        self.assertIn(sdk_agent.REDACTED.encode("utf-8"), raw)
        self.assertNotIn(FAKE_KEY, stdout)

    def test_bad_arguments_fail_before_the_sdk(self):
        out = self.tmp / "judge-1.json"
        for argv in (agent_argv(out, budget="9"), agent_argv(out, budget="0"), agent_argv(out, budget="nan"),
                     agent_argv(out, prompt="line\nbreak"), agent_argv(out, prompt="")):
            with self.subTest(argv=argv):
                code, _, raw, _ = self.run_agent({"result": PASS_RESULT}, argv=argv)
                envelope = json.loads(raw.decode("utf-8"))
                self.assertEqual((code, envelope["is_error"], envelope["num_turns"]), (1, True, 0))
                self.assertTrue(envelope["subtype"].startswith("bad_arguments:"))
        self.assertEqual(self.fake.CALLS, [])

    def test_missing_sdk_is_a_pre_work_error(self):
        out = self.tmp / "judge-1.json"
        environ = {"INVESTV2_DEVQ_API_KEY": FAKE_KEY}

        def missing():
            raise ModuleNotFoundError("No module named 'claude_agent_sdk'")
        with contextlib.redirect_stdout(io.StringIO()):
            code = sdk_agent.main(agent_argv(out), environ=environ, sdk_loader=missing)
        envelope = json.loads(out.read_bytes().decode("utf-8"))
        self.assertEqual((code, envelope["subtype"], envelope["error_type"], envelope["num_turns"]),
                         (1, "sdk_setup_error", "ModuleNotFoundError", 0))
        self.assertTrue(devpipe.fallback_decision(envelope)[0])

    def test_key_never_reaches_envelope_stdout_ledger_or_route_lines(self):
        fx = ApiRepo(self)
        out = fx.run_dir / "judge-1.json"
        self.fake.PLAN = {"result": dict(PASS_RESULT, is_error=True, num_turns=0, api_error_status=401,
                                         result="Invalid API key " + FAKE_KEY)}
        environ = {"INVESTV2_DEVQ_API_KEY": FAKE_KEY}
        lines = []
        with patch_now(), patch_sdk(True):
            lines.append(run_main(["pick-route", "--run-dir", str(fx.run_dir), "--role", "judge",
                                   "--key-present", "yes"])[1])
            lines.append(run_main(["api-spend-record", "--run-dir", str(fx.run_dir), "--attempt", "1", "--kind",
                                   "reserve", "--usd", "8.00"])[1])
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                sdk_agent.main(agent_argv(out), environ=environ)
            lines.append(stdout.getvalue())
            lines.append(run_main(["api-spend-record", "--run-dir", str(fx.run_dir), "--attempt", "1", "--kind",
                                   "actual"])[1])
            lines.append(run_main(["route-fallback", "--run-dir", str(fx.run_dir), "--attempt", "1"])[1])
        self.assertTrue(lines[-1].startswith("FALLBACK yes"), lines)
        blob = "\n".join(lines).encode("utf-8")
        for path in sorted(fx.root.rglob("*")):
            if path.is_file():
                blob += path.read_bytes()
        self.assertNotIn(FAKE_KEY.encode("utf-8"), blob)
        self.assertNotIn(FAKE_KEY[-20:].encode("utf-8"), blob)
        self.assertTrue((fx.root / "_api-closed-2026-11-25").is_file())

    def test_end_to_end_in_its_own_process(self):
        """sdk_agent.py as dev-run starts it: a fresh python, fake SDK first on PYTHONPATH, fake keys only."""
        fake_dir = self.tmp / "fake"
        (fake_dir / "claude_agent_sdk").mkdir(parents=True)
        (fake_dir / "claude_agent_sdk" / "__init__.py").write_text(FAKE_SDK_SOURCE, encoding="utf-8")
        plan = self.tmp / "plan.json"
        plan.write_text(json.dumps({"assistant": 2, "result": PASS_RESULT}), encoding="utf-8")
        record = self.tmp / "record.json"
        out = self.tmp / "judge-1.json"
        env = {k: v for k, v in os.environ.items() if k.upper() not in KEY_NAMES and k.upper() != "PYTHONPATH"}
        env.update({name: "other-fake-value" for name in KEY_NAMES})
        env.update({"INVESTV2_DEVQ_API_KEY": FAKE_KEY, "PYTHONPATH": str(fake_dir), "FAKE_SDK_PLAN": str(plan),
                    "FAKE_SDK_RECORD": str(record), "PYTHONIOENCODING": "utf-8"})
        proc = subprocess.run([sys.executable, str(PIPELINE / "sdk_agent.py")] + agent_argv(out), env=env,
                              stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
        self.assertEqual(proc.stdout.decode("ascii").splitlines(), ["SDK-AGENT judge ok turns=3"])
        seen = json.loads(record.read_text(encoding="utf-8"))
        self.assertEqual(seen["process_env_names"], [])  # all seven names gone from the agent process
        self.assertEqual(seen["env_names"], ["ANTHROPIC_API_KEY"])
        self.assertEqual(seen["env_sha256"]["ANTHROPIC_API_KEY"], hashlib.sha256(FAKE_KEY.encode("utf-8")).hexdigest())
        for data in (proc.stdout, proc.stderr, out.read_bytes(), record.read_bytes()):
            self.assertNotIn(FAKE_KEY.encode("utf-8"), data)
        self.assertTrue(devpipe.parse_judge_envelope(out.read_bytes())["ok"])


# ------------------------------------------------------------------------------- dev-run.ps1 (static)

class DevRunStaticTests(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / "tools" / "dev-run.ps1").read_bytes().decode("ascii")

    def function(self, name):
        return re.search(r"^function %s\b[^\n]*\{\r?\n(.*?)^\}\r?$" % re.escape(name), self.text, re.S | re.M).group(1)

    def test_keys_removed_at_start_and_given_to_one_child_only(self):
        removal = ("foreach ($keyName in @('INVESTV2_DEVQ_API_KEY', 'INVESTV2_ANTHROPIC_API_KEY', 'ANTHROPIC_API_KEY')) {\r\n"
                   "    [Environment]::SetEnvironmentVariable($keyName, $null, 'Process')\r\n}\r\n")
        self.assertIn(removal, self.text)
        self.assertLess(self.text.index(removal), self.text.index("$IdPattern = "))
        # devq-bapi: the Judge pair and the Builder pair (presence check, child-only key).
        self.assertEqual(self.text.count("GetEnvironmentVariable('INVESTV2_DEVQ_API_KEY', 'User')"), 4)
        self.assertIn("[string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable('INVESTV2_DEVQ_API_KEY', 'User'))",
                      self.function("Start-Judge"))
        api = self.function("Start-JudgeApi")
        self.assertIn("$keyEnv = @{ 'INVESTV2_DEVQ_API_KEY' = [Environment]::GetEnvironmentVariable(", api)
        self.assertIn("-ExtraEnv $keyEnv", api)
        self.assertLess(api.index("-ExtraEnv $keyEnv"), api.index("$keyEnv.Clear()"))
        self.assertLess(api.index("$keyEnv = $null"), api.index("Wait-Captured"))
        self.assertEqual(self.text.count("$keyEnv"), 8)  # per api start: set, passed to Start-Captured, cleared, dropped
        builder_api = self.function("Start-BuilderApi")
        self.assertIn("$keyEnv = @{ 'INVESTV2_DEVQ_API_KEY' = [Environment]::GetEnvironmentVariable(", builder_api)
        self.assertLess(builder_api.index("-ExtraEnv $keyEnv"), builder_api.index("$keyEnv.Clear()"))
        self.assertLess(builder_api.index("$keyEnv = $null"), builder_api.index("Wait-Captured"))
        self.assertEqual(self.text.count("EnvironmentVariables["), 1)
        self.assertIn("$psi.EnvironmentVariables[", self.function("Start-Captured"))
        for word in ("$env:INVESTV2", "$env:ANTHROPIC", "set INVESTV2", "set ANTHROPIC", "SetEnvironmentVariable('INVESTV2"):
            self.assertNotIn(word, self.text)
        for line in self.text.splitlines():
            if "Write-Log" in line or "Write-Output" in line:
                self.assertNotIn("keyEnv", line)
                self.assertNotIn("GetEnvironmentVariable", line)

    def test_judge_route_order(self):
        body = self.function("Start-Judge")
        order = ["@('pick-route', ", "'--kind', 'reserve'", "Start-JudgeApi -Attempt", "'--kind', 'actual'",
                 "@('route-fallback', ", "ROUTE_FALLBACK judge-", "Start-JudgeSubscription -Attempt"]
        positions = [body.index(item) for item in order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("'--role', 'judge'", body)
        self.assertIn("if ($api.TimedOut) { return $api }", body)
        self.assertEqual(self.text.count("Start-JudgeSubscription -Attempt"), 1)
        self.assertEqual(self.text.count("Start-JudgeApi -Attempt"), 1)
        for word in ("Write-Log ('ROUTE judge-' + $Attempt + ' api reason=ok budget='",
                     "Write-Log ('ROUTE judge-' + $Attempt + ' subscription reason='",
                     "Write-Log ('ROUTE_FALLBACK judge-' + $Attempt + ' reason='"):
            self.assertIn(word, body)
        # devq-bapi: the Builder route is decided in Start-Builder; the subscription command never gets a key.
        self.assertIn("'--role', 'builder'", self.function("Start-Builder"))
        self.assertNotIn("pick-route", self.function("Start-BuilderSubscription"))
        self.assertNotIn("ExtraEnv", self.function("Start-BuilderSubscription"))

    def test_subscription_command_and_api_values_match(self):
        sub = self.function("Start-JudgeSubscription")
        self.assertIn('--model opus --effort xhigh --tools "Read,Grep,Glob"', sub)
        self.assertIn("--max-turns ' + $JudgeMaxTurns", sub)
        self.assertIn("-WorkingDirectory $worktree -TimeoutSeconds ($JudgeTimeoutMinutes * 60)", sub)
        api = self.function("Start-JudgeApi")
        for word in ("--role judge --cli \"' + $script:claude", "--cwd \"' + $worktree", "(Get-JudgePromptText)",
                     "--max-turns ' + $JudgeMaxTurns", "--budget ' + $Budget",
                     "-WorkingDirectory $repo -ExtraEnv $keyEnv", "-TimeoutSeconds ($JudgeTimeoutMinutes * 60)"):
            self.assertIn(word, api)
        self.assertIn("(Get-JudgePromptText)", api)
        self.assertIn("Get-JudgePromptText", sub)
        self.assertIn("$sdkAgent = Join-Path $PSScriptRoot 'dev_pipeline\\sdk_agent.py'", self.text)
        self.assertIn("$JudgeMaxTurns = 80", self.text)
        self.assertIn("$JudgeTimeoutMinutes = 45", self.text)

    def test_route_line_pattern_matches_devpipe_output(self):
        pattern = re.search(r"-cmatch '(\^ROUTE api [^']+)'", self.function("Start-Judge")).group(1)
        for budget in (8, 3, 4.5, 7.99):
            line = "ROUTE api reason=ok budget=%.2f" % budget
            self.assertTrue(re.match(pattern, line), line)
        self.assertFalse(re.match(pattern, "ROUTE subscription reason=cap"))
        self.assertIn("-cmatch '^FALLBACK yes '", self.function("Start-Judge"))

    def test_wait_captured_keeps_the_timeout_kill(self):
        wait = self.function("Wait-Captured")
        for word in ("WaitForExit($TimeoutSeconds * 1000)", "Stop-ProcessTree -ProcessId $proc.Id",
                     "[void]$proc.WaitForExit(60000)", "$code = $proc.ExitCode"):
            self.assertIn(word, wait)
        self.assertIn("return (Wait-Captured -Process $proc -TimeoutSeconds $TimeoutSeconds)",
                      self.function("Invoke-Captured"))


HARNESS_DEVPIPE = r'''import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
args = sys.argv[1:]
with open(ROOT / "devpipe-calls.jsonl", "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"argv": args, "key_env": "INVESTV2_DEVQ_API_KEY" in os.environ,
                             "anthropic_env": "ANTHROPIC_API_KEY" in os.environ}) + "\n")
plan = json.loads((ROOT / "plan.json").read_text(encoding="utf-8"))
if args[0] == "pick-route":
    print(plan["route_line"])
    sys.exit(plan.get("route_code", 0))
if args[0] == "api-spend-record":
    kind = args[args.index("--kind") + 1]
    print("API_SPEND OK kind=" + kind)
    sys.exit(plan.get("reserve_code", 0) if kind == "reserve" else 0)
if args[0] == "route-fallback":
    line = plan["fallback_line"]
    if line.startswith("FALLBACK yes"):
        run_dir = Path(args[args.index("--run-dir") + 1])
        os.replace(run_dir / "judge-1.json", run_dir / "judge-1.api.json")
    print(line)
    sys.exit(0 if line.startswith("FALLBACK yes") else 1)
print("UNKNOWN")
sys.exit(2)
'''

HARNESS_SDK_AGENT = r'''import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
args = sys.argv[1:]
key = os.environ.get("INVESTV2_DEVQ_API_KEY")
with open(ROOT / "sdk-calls.jsonl", "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"argv": args, "key_sha256": hashlib.sha256(key.encode("utf-8")).hexdigest() if key else None,
                             "anthropic_env": "ANTHROPIC_API_KEY" in os.environ, "cwd": os.getcwd()}) + "\n")
envelope = json.loads((ROOT / "plan.json").read_text(encoding="utf-8"))["sdk_envelope"]
Path(args[args.index("--out") + 1]).write_text(json.dumps(envelope), encoding="utf-8")
print("SDK-AGENT judge %s turns=%s" % ("error" if envelope["is_error"] else "ok", envelope["num_turns"]))
'''

HARNESS_CLAUDE = (
    "@echo off\r\n"
    "if defined INVESTV2_DEVQ_API_KEY (echo KEY>>\"%~dp0claude-env.txt\") else (echo NOKEY>>\"%~dp0claude-env.txt\")\r\n"
    "if defined ANTHROPIC_API_KEY (echo ANTHROPIC>>\"%~dp0claude-env.txt\")\r\n"
    "echo {\"type\": \"result\", \"subtype\": \"success\", \"is_error\": false, \"result\": \"subscription\", "
    "\"num_turns\": 2}\r\n")

HARNESS_TAIL = (
    "\r\n# ---- test harness (test_dev_pipeline_api_route.py): replaces the main block of the copy ----\r\n"
    "$script:fakeUserKey = [Environment]::GetEnvironmentVariable('HARNESS_FAKE_USER_KEY', 'Process')\r\n"
    "[Environment]::SetEnvironmentVariable('HARNESS_FAKE_USER_KEY', $null, 'Process')\r\n"
    "$python = [Environment]::GetEnvironmentVariable('HARNESS_PYTHON', 'Process')\r\n"
    "$script:claude = Join-Path $repo 'fake-claude.cmd'\r\n"
    "New-Item -ItemType Directory -Force -Path $script:runDir | Out-Null\r\n"
    "New-Item -ItemType Directory -Force -Path $worktree | Out-Null\r\n"
    "$script:consoleDir = Join-Path $script:runDir 'console'\r\n"
    "New-Item -ItemType Directory -Force -Path $script:consoleDir | Out-Null\r\n"
    "$script:logPath = Join-Path $script:runDir 'log.txt'\r\n"
    "$result = Start-Judge -Attempt 1\r\n"
    "Write-Output ('HARNESS code=' + $result.Code + ' timeout=' + $result.TimedOut)\r\n")

USER_KEY_READ = "[Environment]::GetEnvironmentVariable('INVESTV2_DEVQ_API_KEY', 'User')"


@unittest.skipUnless(os.name == "nt" and shutil.which("powershell.exe"), "Windows PowerShell is not available")
class StartJudgeCopyTests(unittest.TestCase):
    """Runs a copy of dev-run.ps1's definitions (everything before its main block, never the script itself) in a
    temporary folder whose devpipe.py, sdk_agent.py and claude are fakes. The user-scope key read is replaced by a
    fake value in the copy, so no real user variable is read; the parent process gets fake keys that the copy's
    start-up removal must clear."""

    def harness(self, plan, user_key=FAKE_KEY):
        tmp = Path(tempfile.mkdtemp(prefix="devq-api-ps-")).resolve()
        self.addCleanup(remove_tree, tmp)
        text = (ROOT / "tools" / "dev-run.ps1").read_bytes().decode("ascii")
        self.assertEqual(text.count("# ---- main ----"), 1)
        self.assertEqual(text.count(USER_KEY_READ), 4)
        prefix = text[:text.index("# ---- main ----")].replace(USER_KEY_READ, "$script:fakeUserKey")
        self.assertNotIn("'User'", prefix)
        (tmp / "tools" / "dev_pipeline").mkdir(parents=True)
        script = tmp / "tools" / "judge-harness.ps1"
        script.write_bytes((prefix + HARNESS_TAIL).encode("ascii"))
        (tmp / "tools" / "dev_pipeline" / "devpipe.py").write_text(HARNESS_DEVPIPE, encoding="utf-8")
        (tmp / "tools" / "dev_pipeline" / "sdk_agent.py").write_text(HARNESS_SDK_AGENT, encoding="utf-8")
        (tmp / "fake-claude.cmd").write_bytes(HARNESS_CLAUDE.encode("ascii"))
        (tmp / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if k.upper() not in KEY_NAMES}
        env.update({"INVESTV2_DEVQ_API_KEY": "fake-parent-value", "INVESTV2_ANTHROPIC_API_KEY": "fake-parent-value",
                    "ANTHROPIC_API_KEY": "fake-parent-value", "HARNESS_FAKE_USER_KEY": user_key,
                    "HARNESS_PYTHON": sys.executable})
        result = subprocess.run([shutil.which("powershell.exe"), "-NoProfile", "-NonInteractive", "-ExecutionPolicy",
                                 "Bypass", "-File", str(script), TASK], cwd=str(tmp), env=env, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=180)
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
        run_dir = tmp / "workspace" / "outputs" / "dev-runs" / TASK

        def lines(name):
            path = tmp / name
            return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        out = {"stdout": result.stdout.decode("ascii", "replace").strip(), "run_dir": run_dir, "tmp": tmp,
               "log": (run_dir / "log.txt").read_bytes().decode("ascii"), "devpipe": lines("devpipe-calls.jsonl"),
               "sdk": lines("sdk-calls.jsonl"),
               "claude": (tmp / "claude-env.txt").read_text(encoding="ascii").split() if (tmp / "claude-env.txt").exists()
               else None}
        blob = b""
        for path in run_dir.rglob("*"):
            if path.is_file():
                blob += path.read_bytes()
        self.assertNotIn(FAKE_KEY.encode("utf-8"), blob + result.stdout + result.stderr)
        self.assertNotIn(b"fake-parent-value", blob + result.stdout + result.stderr)
        for call in out["devpipe"]:
            self.assertEqual((call["key_env"], call["anthropic_env"]), (False, False), call)
        return out

    def test_subscription_route_runs_claude_only(self):
        out = self.harness({"route_line": "ROUTE subscription reason=disabled"})
        self.assertEqual(out["stdout"], "HARNESS code=0 timeout=False")
        self.assertEqual([c["argv"] for c in out["devpipe"]],
                         [["pick-route", "--run-dir", str(out["run_dir"]), "--role", "judge", "--key-present", "yes"]])
        self.assertEqual(out["sdk"], [])
        self.assertEqual(out["claude"], ["NOKEY"])
        self.assertIn("ROUTE judge-1 subscription reason=disabled", out["log"])
        self.assertIn("JUDGE start attempt=1\n", out["log"].replace("\r\n", "\n"))

    def test_api_route_gives_the_key_to_the_sdk_child_only(self):
        envelope = api_envelope(False, 5, result="judge text", cost=1.5)
        out = self.harness({"route_line": "ROUTE api reason=ok budget=8.00", "sdk_envelope": envelope,
                            "fallback_line": "FALLBACK no reason=not_error"})
        self.assertEqual(out["stdout"], "HARNESS code=0 timeout=False")
        rd = str(out["run_dir"])
        self.assertEqual([c["argv"] for c in out["devpipe"]], [
            ["pick-route", "--run-dir", rd, "--role", "judge", "--key-present", "yes"],
            ["api-spend-record", "--run-dir", rd, "--attempt", "1", "--kind", "reserve", "--usd", "8.00"],
            ["api-spend-record", "--run-dir", rd, "--attempt", "1", "--kind", "actual"],
            ["route-fallback", "--run-dir", rd, "--attempt", "1"]])
        self.assertEqual(len(out["sdk"]), 1)
        sdk = out["sdk"][0]
        self.assertEqual(sdk["key_sha256"], hashlib.sha256(FAKE_KEY.encode("utf-8")).hexdigest())
        self.assertFalse(sdk["anthropic_env"])
        self.assertEqual(Path(sdk["cwd"]).resolve(), out["tmp"])  # python in the main checkout, CLI via --cwd
        argv = sdk["argv"]
        self.assertEqual(argv[:2], ["--role", "judge"])
        self.assertEqual(argv[argv.index("--cli") + 1], str(out["tmp"] / "fake-claude.cmd"))
        self.assertEqual(argv[argv.index("--cwd") + 1], str(out["tmp"] / ".claude" / "worktrees" / TASK))
        self.assertEqual(argv[argv.index("--prompt-file-line") + 1],
                         "Read workspace/outputs/dev-runs/t-api/judge-prompt.md and follow it exactly.")
        self.assertEqual((argv[argv.index("--max-turns") + 1], argv[argv.index("--budget") + 1]), ("80", "8.00"))
        self.assertEqual(argv[argv.index("--out") + 1], str(out["run_dir"] / "judge-1.json"))
        self.assertIsNone(out["claude"])
        for word in ("ROUTE judge-1 api reason=ok budget=8.00", "JUDGE start attempt=1 route=api",
                     "JUDGE end attempt=1 route=api exit=0 timeout=False"):
            self.assertIn(word, out["log"])
        self.assertNotIn("ROUTE_FALLBACK", out["log"])
        self.assertEqual(json.loads((out["run_dir"] / "judge-1.json").read_text(encoding="utf-8"))["route"], "api")

    def test_pre_work_failure_runs_the_subscription_judge_once(self):
        out = self.harness({"route_line": "ROUTE api reason=ok budget=5.50", "sdk_envelope": api_envelope(True, 0),
                            "fallback_line": "FALLBACK yes reason=pre_work_error:status=401:turns=0 closed=2026-11"})
        self.assertEqual(out["stdout"], "HARNESS code=0 timeout=False")
        self.assertEqual(len(out["sdk"]), 1)
        self.assertEqual(out["claude"], ["NOKEY"])
        self.assertIn("ROUTE_FALLBACK judge-1 reason=pre_work_error:status=401:turns=0", out["log"])
        self.assertLess(out["log"].index("ROUTE_FALLBACK"), out["log"].index("JUDGE start attempt=1\r\n"))
        self.assertEqual(json.loads((out["run_dir"] / "judge-1.api.json").read_text(encoding="utf-8"))["route"], "api")
        self.assertEqual(json.loads((out["run_dir"] / "judge-1.json").read_text(encoding="utf-8"))["result"],
                         "subscription")

    def test_ledger_or_route_failures_fall_back_to_subscription(self):
        cases = (({"route_line": "ROUTE api reason=ok budget=8.00", "reserve_code": 2}, "spend_record_failed"),
                 ({"route_line": "ROUTE STOP_INTERNAL_ERROR type=KeyError", "route_code": 2}, "pick_route_failed"),
                 ({"route_line": "ROUTE api reason=ok budget=800"}, "pick_route_failed"))
        for plan, reason in cases:
            with self.subTest(reason=reason, plan=plan):
                out = self.harness(plan)
                self.assertEqual(out["sdk"], [])
                self.assertEqual(out["claude"], ["NOKEY"])
                self.assertIn("ROUTE judge-1 subscription reason=" + reason, out["log"])

    def test_no_user_key_is_passed_as_key_present_no(self):
        out = self.harness({"route_line": "ROUTE subscription reason=no_key"}, user_key="")
        self.assertEqual(out["devpipe"][0]["argv"][-2:], ["--key-present", "no"])


# ===================================================================================== devq-bapi (S0, B1)

BUILDER_ON = {"builder_enabled": True, "approved_ref": GOOD_REF, "approved_kst": GOOD_KST}
BUILDER_OFF = {"builder_enabled": False, "approved_ref": "", "approved_kst": ""}


def write_builder_config(fx, config):
    data = config if isinstance(config, bytes) else (json.dumps(config) + "\n").encode("utf-8")
    (fx.repo / devpipe.API_BUILDER_ROUTE_REL).write_bytes(data)


class WindowTests(unittest.TestCase):
    def test_thirty_one_day_window(self):
        day = datetime.timedelta(days=1)
        entries = read_entries(self, [spend("reserve", 5, task="old", kst=kst_text(NOW - 32 * day)),
                                      spend("reserve", 7, task="new", kst=kst_text(NOW - 30 * day))])
        self.assertEqual(devpipe.window_spend(entries, NOW), 7)  # 32 days ago out, 30 days ago in
        edge = read_entries(self, [spend("reserve", 2, kst=kst_text(NOW - 31 * day))])
        self.assertEqual(devpipe.window_spend(edge, NOW), 2)  # exactly 31 days ago still counts
        older = read_entries(self, [spend("reserve", 2, kst=kst_text(NOW - 31 * day - datetime.timedelta(seconds=1)))])
        self.assertEqual(devpipe.window_spend(older, NOW), 0)

    def test_slot_time_is_its_reserve(self):
        day = datetime.timedelta(days=1)
        # A reserve 33 days ago closed by an actual 29 days ago keeps the reserve time (out of the window).
        entries = read_entries(self, [spend("reserve", 8, kst=kst_text(NOW - 33 * day)),
                                      spend("actual", 4, kst=kst_text(NOW - 29 * day))])
        self.assertEqual(devpipe.window_spend(entries, NOW), 0)
        alone = read_entries(self, [spend("actual", 4, kst=kst_text(NOW - 29 * day))])
        self.assertEqual(devpipe.window_spend(alone, NOW), 4)

    def test_old_lines_without_role_are_judge_lines(self):
        entries = read_entries(self, [spend("reserve", 8), spend("reserve", 12, role="builder"),
                                      spend("actual", 3.5, role="builder"), spend("reserve", 1, task="x")])
        self.assertEqual([e["role"] for e in entries], ["judge", "builder", "builder", "judge"])
        self.assertEqual(devpipe.window_spend(entries, NOW), 8 + 3.5 + 1)

    def test_cap_counts_the_window_not_the_month(self):
        fx = ApiRepo(self)
        fx.ledger(spend("reserve", 8, task="a-run", kst="2026-11-01T10:00:00+09:00"),
                  spend("actual", 70, task="a-run", kst="2026-11-01T10:30:00+09:00"))
        december_first = datetime.datetime(2026, 11, 30, 16, 0, tzinfo=datetime.timezone.utc)  # 12-01 01:00 KST
        self.assertEqual(fx.pick(moment=december_first), (0, "ROUTE api reason=ok budget=8.00"))
        fx.ledger(spend("reserve", 17.5, task="b-run", kst="2026-11-30T10:00:00+09:00"))
        # A new KST month does not reset anything: 87.5 of 90 used in the last 31 days.
        self.assertEqual(fx.pick(moment=december_first), (0, "ROUTE subscription reason=cap"))
        later = datetime.datetime(2026, 12, 3, 2, 0, tzinfo=datetime.timezone.utc)  # 12-03 11:00 KST
        self.assertEqual(fx.pick(moment=later), (0, "ROUTE api reason=ok budget=8.00"))

    def test_bad_role_makes_the_ledger_unreadable(self):
        fx = ApiRepo(self)
        fx.ledger(spend("reserve", 1, role="other"))
        self.assertEqual(fx.pick(), (0, "ROUTE subscription reason=cap"))


class DayClosureTests(unittest.TestCase):
    def test_today_closes_yesterday_does_not(self):
        fx = ApiRepo(self)
        (fx.root / (devpipe.API_CLOSED_PREFIX + "2026-11-24")).write_bytes(b"{}\n")
        self.assertEqual(fx.pick(), (0, "ROUTE api reason=ok budget=8.00"))
        (fx.root / (devpipe.API_CLOSED_PREFIX + "2026-11-25")).write_bytes(b"{}\n")
        self.assertEqual(fx.pick(), (0, "ROUTE subscription reason=closed_today"))
        self.assertEqual(fx.pick(role="builder"), (0, "ROUTE subscription reason=builder_disabled"))
        write_builder_config(fx, BUILDER_ON)
        fx.commit("builder on")
        self.assertEqual(fx.pick(role="builder"), (0, "ROUTE subscription reason=closed_today"))

    def test_day_is_kst(self):
        fx = ApiRepo(self)
        (fx.root / (devpipe.API_CLOSED_PREFIX + "2026-12-01")).write_bytes(b"{}\n")
        before = datetime.datetime(2026, 11, 30, 14, 59, tzinfo=datetime.timezone.utc)  # 23:59 KST 11-30
        after = datetime.datetime(2026, 11, 30, 15, 0, tzinfo=datetime.timezone.utc)  # 00:00 KST 12-01
        self.assertEqual(fx.pick(moment=before), (0, "ROUTE api reason=ok budget=8.00"))
        self.assertEqual(fx.pick(moment=after), (0, "ROUTE subscription reason=closed_today"))

    def test_old_month_marker_of_another_month_is_ignored(self):
        fx = ApiRepo(self)
        (fx.root / (devpipe.API_CLOSED_PREFIX + "2026-10")).write_bytes(b"{}\n")
        self.assertEqual(fx.pick(), (0, "ROUTE api reason=ok budget=8.00"))


class BuilderPickRouteTests(unittest.TestCase):
    def builder_repo(self, builder=BUILDER_ON, judge=ON):
        fx = ApiRepo(self, head_config=judge)
        if builder is not None:
            write_builder_config(fx, builder)
            fx.commit("builder switch")
        return fx

    def test_all_conditions_give_api_with_builder_budget(self):
        fx = self.builder_repo()
        self.assertEqual(fx.pick(role="builder"), (0, "ROUTE api reason=ok budget=12.00"))

    def test_judge_switch_is_not_read_for_the_builder(self):
        fx = self.builder_repo(judge=OFF)
        self.assertEqual(fx.pick(role="builder"), (0, "ROUTE api reason=ok budget=12.00"))
        self.assertEqual(fx.pick(role="judge"), (0, "ROUTE subscription reason=disabled"))

    def test_builder_table(self):
        def nothing(fx):
            return None

        def worktree_only_on(fx):
            write_builder_config(fx, BUILDER_ON)  # uncommitted: the working tree is never read

        def off_file(fx):
            (fx.root / devpipe.API_OFF_NAME).write_bytes(b"")

        def closed(fx):
            (fx.root / (devpipe.API_CLOSED_PREFIX + "2026-11-25")).write_bytes(b"{}\n")

        def unreadable(fx):
            fx.ledger("{not json")

        def remaining_22_99(fx):
            fx.ledger(spend("reserve", 67.01, task="a-run"))

        def below_floor(fx):
            fx.ledger(spend("reserve", 88, task="a-run"))
        cases = (
            ("builder_off_judge_on", BUILDER_OFF, nothing, {}, "builder_disabled"),
            ("no_builder_file", None, nothing, {}, "builder_disabled"),
            ("worktree_only_on", BUILDER_OFF, worktree_only_on, {}, "builder_disabled"),
            ("judge_keys", dict(ON), nothing, {}, "config_invalid"),
            ("extra_key", dict(BUILDER_ON, builder_budget_usd=50), nothing, {}, "config_invalid"),
            ("not_bool", dict(BUILDER_ON, builder_enabled="true"), nothing, {}, "config_invalid"),
            ("bad_ref", dict(BUILDER_ON, approved_ref="card x"), nothing, {}, "config_invalid"),
            ("bad_kst", dict(BUILDER_ON, approved_kst="2026-11-25"), nothing, {}, "config_invalid"),
            ("not_json", b"{builder_enabled: true}\n", nothing, {}, "config_invalid"),
            ("off_file", BUILDER_ON, off_file, {}, "off_file"),
            ("closed_today", BUILDER_ON, closed, {}, "closed_today"),
            ("no_key", BUILDER_ON, nothing, {"key": "no"}, "no_key"),
            ("no_sdk", BUILDER_ON, nothing, {"sdk": False}, "no_sdk"),
            ("ledger_unreadable", BUILDER_ON, unreadable, {}, "cap"),
            ("remaining_22_99", BUILDER_ON, remaining_22_99, {}, "builder_reserve"),
            ("remaining_below_floor", BUILDER_ON, below_floor, {}, "cap"),
        )
        for name, builder, prepare, kwargs, reason in cases:
            with self.subTest(case=name):
                fx = self.builder_repo(builder=builder)
                prepare(fx)
                self.assertEqual(fx.pick(role="builder", **kwargs), (0, "ROUTE subscription reason=%s" % reason))

    def test_twenty_three_left_is_enough(self):
        fx = self.builder_repo()
        fx.ledger(spend("reserve", 67, task="a-run"))  # exactly 23 left
        self.assertEqual(fx.pick(role="builder"), (0, "ROUTE api reason=ok budget=12.00"))
        self.assertEqual(fx.pick(role="judge"), (0, "ROUTE api reason=ok budget=8.00"))

    def test_repository_builder_switch_is_off(self):
        raw = (ROOT / devpipe.API_BUILDER_ROUTE_REL).read_bytes()
        self.assertEqual(json.loads(raw.decode("utf-8")), BUILDER_OFF)


class SpendRoleTests(unittest.TestCase):
    def record(self, argv):
        with patch_now():
            return run_main(["api-spend-record"] + argv)

    def test_pairs_are_per_role(self):
        entries = read_entries(self, [spend("reserve", 8), spend("reserve", 12, role="builder"),
                                      spend("actual", 1, role="builder"), spend("actual", 2)])
        self.assertEqual(devpipe.window_spend(entries, NOW), 3)
        # A builder actual never closes a judge reserve.
        open_judge = read_entries(self, [spend("reserve", 8), spend("actual", 1, role="builder")])
        self.assertEqual(devpipe.window_spend(open_judge, NOW), 9)

    def test_builder_record_reads_the_api_envelope(self):
        fx = ApiRepo(self)
        rd = str(fx.run_dir)
        self.assertEqual(self.record(["--run-dir", rd, "--attempt", "1", "--kind", "reserve", "--usd", "12.00",
                                      "--role", "builder"]),
                         (0, "API_SPEND OK kind=reserve attempt=1 usd=12.0000 role=builder"))
        (fx.run_dir / "builder-1.api.json").write_text(
            json.dumps(api_envelope(True, 9, subtype="error_max_budget_usd", cost=11.9)), encoding="utf-8")
        sub = api_envelope(False, 4, cost=0.1)
        del sub["route"]
        (fx.run_dir / "builder-1.json").write_text(json.dumps(sub), encoding="utf-8")
        self.assertEqual(self.record(["--run-dir", rd, "--attempt", "1", "--kind", "actual", "--role", "builder"]),
                         (0, "API_SPEND OK kind=actual attempt=1 usd=11.9000 role=builder"))
        (fx.run_dir / "judge-1.json").write_text(json.dumps(api_envelope(False, 3, cost=0.5)), encoding="utf-8")
        self.assertEqual(self.record(["--run-dir", rd, "--attempt", "1", "--kind", "actual"]),
                         (0, "API_SPEND OK kind=actual attempt=1 usd=0.5000"))
        lines = [json.loads(x) for x in (fx.root / devpipe.API_SPEND_NAME).read_text(encoding="utf-8").splitlines()]
        self.assertEqual([(x["kind"], x["role"], x["usd"]) for x in lines],
                         [("reserve", "builder", 12.0), ("actual", "builder", 11.9), ("actual", "judge", 0.5)])

    def test_probe_line_without_run_folder_is_readable(self):
        fx = ApiRepo(self)
        repo = str(fx.repo)
        self.assertEqual(self.record(["--repo", repo, "--id", devpipe.PROBE_ID, "--attempt", "0", "--kind", "reserve",
                                      "--usd", "1.00", "--role", "probe"]),
                         (0, "API_SPEND OK kind=reserve attempt=0 usd=1.0000 role=probe"))
        probe = fx.root / "_api-probe-20261125-100000.json"
        probe.write_text(json.dumps(dict(api_envelope(False, 3, cost=0.07), probe="PASS")), encoding="utf-8")
        self.assertEqual(self.record(["--repo", repo, "--id", devpipe.PROBE_ID, "--attempt", "0", "--kind", "actual",
                                      "--role", "probe", "--envelope", str(probe)]),
                         (0, "API_SPEND OK kind=actual attempt=0 usd=0.0700 role=probe"))
        entries = devpipe.read_spend_entries(fx.root / devpipe.API_SPEND_NAME)
        self.assertEqual([(e["id"], e["attempt"], e["role"]) for e in entries],
                         [(devpipe.PROBE_ID, 0, "probe"), (devpipe.PROBE_ID, 0, "probe")])
        self.assertAlmostEqual(devpipe.window_spend(entries, NOW), 0.07)
        self.assertEqual(fx.pick(), (0, "ROUTE api reason=ok budget=8.00"))  # probe lines keep the ledger readable

    def test_probe_and_run_arguments_are_strict(self):
        fx = ApiRepo(self)
        for argv in (["--repo", str(fx.repo), "--id", "other", "--attempt", "0"],
                     ["--repo", str(fx.repo), "--id", devpipe.PROBE_ID, "--attempt", "1"],
                     ["--run-dir", str(fx.run_dir), "--attempt", "0"],
                     ["--run-dir", str(fx.run_dir), "--repo", str(fx.repo), "--id", devpipe.PROBE_ID, "--attempt", "0"]):
            with self.subTest(argv=argv):
                self.assertEqual(self.record(argv + ["--kind", "reserve", "--usd", "1", "--role", "probe"]),
                                 (2, "API_SPEND STOP_API_SPEND reason=probe_arguments"))
        self.assertEqual(self.record(["--run-dir", str(fx.run_dir), "--attempt", "0", "--kind", "reserve", "--usd", "1"]),
                         (2, "API_SPEND STOP_API_SPEND reason=run_arguments"))
        self.assertFalse((fx.root / devpipe.API_SPEND_NAME).exists())


class ProbeGateTests(unittest.TestCase):
    def gate(self, fx, key="yes", sdk=True):
        with patch_now(), patch_sdk(sdk):
            return run_main(["probe-gate", "--repo", str(fx.repo), "--key-present", key])

    def test_gate(self):
        fx = ApiRepo(self, head_config=None)  # no switch file at all: the probe does not read them
        self.assertEqual(self.gate(fx), (0, "PROBE_GATE ok budget=1.00"))
        self.assertEqual(self.gate(fx, key="no"), (1, "PROBE_GATE closed reason=no_key"))
        self.assertEqual(self.gate(fx, sdk=False), (1, "PROBE_GATE closed reason=no_sdk"))
        fx.ledger(spend("reserve", 86, task="a-run"))  # 4 left: one probe plus the floor still fit
        self.assertEqual(self.gate(fx), (0, "PROBE_GATE ok budget=1.00"))
        fx.ledger(spend("reserve", 0.01, task="b-run"))
        self.assertEqual(self.gate(fx), (1, "PROBE_GATE closed reason=cap"))
        (fx.root / (devpipe.API_CLOSED_PREFIX + "2026-11-25")).write_bytes(b"{}\n")
        self.assertEqual(self.gate(fx), (1, "PROBE_GATE closed reason=closed_today"))
        (fx.root / devpipe.API_OFF_NAME).write_bytes(b"")
        self.assertEqual(self.gate(fx), (1, "PROBE_GATE closed reason=off_file"))


class BuilderAfterRepo(ApiRepo):
    """ApiRepo plus a run.json like init-run's, the main-checkout snapshot taken before Builder attempt 1 and,
    optionally, the Builder worktree on branch worktree-<id> (as the CLI makes it)."""

    def __init__(self, case, worktree=True):
        super().__init__(case)
        (self.repo / "tracked.txt").write_bytes(b"one\n")
        self.commit("tracked")
        self.worktree = self.repo / ".claude" / "worktrees" / TASK
        self.run = {"id": TASK, "repo": str(self.repo), "worktree": str(self.worktree), "branch": "worktree-" + TASK,
                    "base": run_git(self.repo, "rev-parse", "HEAD")}
        devpipe.write_json(self.run_dir / "run.json", self.run)
        code, _ = run_main(["main-snapshot", "--run-dir", str(self.run_dir)])
        case.assertEqual(code, 0)
        if worktree:
            run_git(self.repo, "worktree", "add", "-q", "-b", "worktree-" + TASK, str(self.worktree))

    def envelope(self, envelope, attempt=1):
        (self.run_dir / ("builder-%d.json" % attempt)).write_text(json.dumps(envelope), encoding="utf-8")

    def after(self, attempt=1, turns=40, minutes=60, started=None):
        started = started or (NOW - datetime.timedelta(minutes=25))
        with patch_now():
            return run_main(["builder-after", "--run-dir", str(self.run_dir), "--attempt", str(attempt), "--turns",
                             str(turns), "--timeout-min", str(minutes), "--started", kst_text(started)])

    def closed(self):
        return sorted(p.name for p in self.root.glob(devpipe.API_CLOSED_PREFIX + "*"))

    def off(self):
        return (self.root / devpipe.API_OFF_NAME).is_file()


def builder_envelope(is_error=True, turns=0, status=None, result=None, subtype="success", cost=0.5, hits=0):
    return dict(api_envelope(is_error, turns, status, result, subtype, cost), key_hits=hits, key_pattern_hits=0)


class BuilderAfterTests(unittest.TestCase):
    def test_pre_work_error_with_clean_worktree_falls_back(self):
        fx = BuilderAfterRepo(self)
        fx.envelope(builder_envelope(True, 0, subtype="sdk_exception"))
        self.assertEqual(fx.after(), (0, "BUILDER_AFTER fallback reason=pre_work_error:status=none:turns=0 closed=no"))
        self.assertFalse((fx.run_dir / "builder-1.json").exists())
        self.assertTrue((fx.run_dir / "builder-1.api.json").is_file())
        self.assertEqual((fx.closed(), fx.off()), ([], False))

    def test_pre_work_401_falls_back_and_closes_the_day(self):
        fx = BuilderAfterRepo(self)
        fx.envelope(builder_envelope(True, 1, status=401, result="Invalid API key"))
        self.assertEqual(fx.after(), (0, "BUILDER_AFTER fallback reason=pre_work_error:status=401:turns=1 "
                                         "closed=2026-11-25"))
        self.assertEqual(fx.closed(), ["_api-closed-2026-11-25"])

    def test_turn_one_error_with_changes_continues(self):
        fx = BuilderAfterRepo(self)
        (fx.worktree / "tracked.txt").write_bytes(b"one\ntwo\n")
        fx.envelope(builder_envelope(True, 1, subtype="sdk_exception"))
        self.assertEqual(fx.after(), (0, "BUILDER_AFTER continue turns=39 timeout=35 "
                                         "reason=early_error_with_changes:status=none:turns=1 closed=no"))
        self.assertTrue((fx.run_dir / "builder-1.api.json").is_file())
        self.assertFalse((fx.run_dir / "builder-1.json").exists())
        text = (fx.run_dir / "continue-1.md").read_bytes()
        copy = fx.worktree / devpipe.RUNS_REL / TASK / "continue-1.md"
        self.assertEqual(copy.read_bytes(), text)
        decoded = text.decode("utf-8")
        self.assertIn(devpipe.BUILDER_CONTINUE_TEXT, decoded)
        self.assertIn("Read tools/dev_pipeline/builder-rules.md and docs/claude/%s-builder-prompt.md, then follow them "
                      "exactly." % TASK, decoded)
        self.assertIn(b"\r\n", text)
        self.assertEqual(run_git(fx.worktree, "status", "--porcelain"), "M tracked.txt")  # the copy is git-ignored

    def test_budget_stop_continues_with_what_is_left(self):
        fx = BuilderAfterRepo(self)
        fx.envelope(builder_envelope(True, 7, subtype="error_max_budget_usd", cost=12.0))
        self.assertEqual(fx.after(turns=40, minutes=60), (0, "BUILDER_AFTER continue turns=33 timeout=35 "
                                                             "reason=max_budget closed=no"))
        fx2 = BuilderAfterRepo(self)
        fx2.envelope(builder_envelope(True, 7, subtype="error_max_budget_usd"), attempt=2)
        self.assertEqual(fx2.after(attempt=2, turns=12, minutes=20, started=NOW - datetime.timedelta(minutes=15)),
                         (0, "BUILDER_AFTER continue turns=10 timeout=10 reason=max_budget closed=no"))
        self.assertIn("Read workspace/outputs/dev-runs/%s/fix-1.md and follow it exactly." % TASK,
                      (fx2.run_dir / "continue-2.md").read_text(encoding="utf-8"))

    def test_refusal_while_working_closes_the_day_and_continues(self):
        for status, result in ((429, "rate limited"), (400, "Your credit balance is too low"), (403, None)):
            with self.subTest(status=status):
                fx = BuilderAfterRepo(self)
                (fx.worktree / "new.py").write_bytes(b"x = 1\n")
                fx.envelope(builder_envelope(True, 5, status=status, result=result))
                self.assertEqual(fx.after(), (0, "BUILDER_AFTER continue turns=35 timeout=35 "
                                                 "reason=refused_while_working:status=%d closed=2026-11-25" % status))
                self.assertEqual(fx.closed(), ["_api-closed-2026-11-25"])
                self.assertFalse(fx.off())

    def test_other_errors_after_work_and_success_are_ok(self):
        cases = ((builder_envelope(True, 5, status=500, result="server error"),
                  "BUILDER_AFTER ok reason=error_after_work closed=no"),
                 (builder_envelope(True, 5, subtype="error_max_turns"), "BUILDER_AFTER ok reason=error_after_work closed=no"),
                 (builder_envelope(False, 12, result="done"), "BUILDER_AFTER ok reason=ok closed=no"))
        for envelope, expected in cases:
            with self.subTest(expected=expected):
                fx = BuilderAfterRepo(self)
                fx.envelope(envelope)
                self.assertEqual(fx.after(), (0, expected))
                self.assertTrue((fx.run_dir / "builder-1.json").is_file())
                self.assertFalse((fx.run_dir / "builder-1.api.json").exists())
                self.assertEqual((fx.closed(), fx.off()), ([], False))

    def test_key_value_found_or_unknown_stops_and_turns_the_route_off(self):
        cases = ((builder_envelope(False, 9, hits=2), "BUILDER_AFTER stop_key reason=key_value hits=2"),
                 (dict(builder_envelope(False, 9), key_hits=None), "BUILDER_AFTER stop_key reason=key_hits_unknown"),
                 (None, "BUILDER_AFTER stop_key reason=no_envelope"),
                 (dict(builder_envelope(False, 9), route=None), "BUILDER_AFTER stop_key reason=no_envelope"))
        for envelope, expected in cases:
            with self.subTest(expected=expected):
                fx = BuilderAfterRepo(self)
                if envelope is not None:
                    fx.envelope(envelope)
                self.assertEqual(fx.after(), (2, expected))
                self.assertTrue(fx.off())
                marker = json.loads((fx.root / devpipe.API_OFF_NAME).read_text(encoding="utf-8"))
                self.assertEqual((marker["id"], marker["attempt"], marker["reason"]), (TASK, 1, "stop_key"))
        fx = BuilderAfterRepo(self)
        (fx.run_dir / "builder-1.json").write_bytes(b"not json")
        self.assertEqual(fx.after(), (2, "BUILDER_AFTER stop_key reason=no_envelope"))

    def test_pattern_hits_alone_never_stop(self):
        fx = BuilderAfterRepo(self)
        fx.envelope(dict(builder_envelope(False, 9), key_pattern_hits=5))
        self.assertEqual(fx.after(), (0, "BUILDER_AFTER ok reason=ok closed=no"))
        self.assertFalse(fx.off())

    def test_first_builder_without_worktree(self):
        fx = BuilderAfterRepo(self, worktree=False)
        fx.envelope(builder_envelope(True, 3, subtype="error_max_budget_usd"))
        self.assertEqual(fx.after(), (2, "BUILDER_AFTER stop_worktree reason=no_worktree:turns=3"))
        self.assertTrue(fx.off())
        fx = BuilderAfterRepo(self, worktree=False)
        fx.envelope(builder_envelope(False, 1))
        self.assertEqual(fx.after(), (2, "BUILDER_AFTER stop_worktree reason=no_worktree:turns=1"))
        # Turn 0 and nothing new in the main checkout: the subscription Builder makes the worktree.
        fx = BuilderAfterRepo(self, worktree=False)
        fx.envelope(builder_envelope(True, 0, subtype="settings_env_present"))
        self.assertEqual(fx.after(), (0, "BUILDER_AFTER fallback reason=pre_work_error:status=none:turns=0 closed=no"))
        self.assertFalse(fx.off())
        # Turn 0 but a tracked file of the main checkout changed: the worktree flag may have been ignored.
        fx = BuilderAfterRepo(self, worktree=False)
        (fx.repo / "tracked.txt").write_bytes(b"changed\n")
        fx.envelope(builder_envelope(True, 0, subtype="sdk_exception"))
        self.assertEqual(fx.after(), (2, "BUILDER_AFTER stop_worktree reason=no_worktree:turns=0"))
        self.assertTrue(fx.off())

    def test_fix_pass_without_worktree_is_not_a_first_builder_stop(self):
        fx = BuilderAfterRepo(self, worktree=False)
        fx.envelope(builder_envelope(True, 0, subtype="sdk_exception"), attempt=2)
        self.assertEqual(fx.after(attempt=2), (0, "BUILDER_AFTER fallback reason=pre_work_error:status=none:turns=0 "
                                                  "closed=no"))
        fx = BuilderAfterRepo(self, worktree=False)
        fx.envelope(builder_envelope(True, 4, subtype="error_max_budget_usd"), attempt=2)
        self.assertEqual(fx.after(attempt=2), (2, "BUILDER_AFTER stop_worktree reason=continue_without_worktree"))

    def test_decision_function_keeps_the_judge_rule_apart(self):
        # The Judge's own rule is unchanged: a refusal after two turns neither closes nor runs again.
        self.assertEqual(devpipe.fallback_decision(api_envelope(True, 3, status=401)), (False, "after_work:turns=3", False))
        self.assertEqual(devpipe.builder_after_decision(builder_envelope(True, 3, status=401), True, True, 1, False),
                         ("continue", "refused_while_working:status=401", True))

    def test_continue_limits(self):
        started = NOW - datetime.timedelta(minutes=25, seconds=1)
        self.assertEqual(devpipe.continue_limits(40, 7, 60, started, NOW), (33, 34))
        self.assertEqual(devpipe.continue_limits(40, None, 60, NOW, NOW), (40, 60))
        self.assertEqual(devpipe.continue_limits(12, 11, 20, NOW - datetime.timedelta(hours=2), NOW), (10, 10))


class BuilderRoutesAndRecordsTests(unittest.TestCase):
    def test_builder_routes_per_attempt(self):
        fx = ApiRepo(self)
        sub = api_envelope(False, 4)
        del sub["route"]
        rd = fx.run_dir
        (rd / "builder-1.api.json").write_text(json.dumps(api_envelope(True, 9, subtype="error_max_budget_usd")),
                                               encoding="utf-8")
        (rd / "builder-1.json").write_text(json.dumps(sub), encoding="utf-8")
        (rd / "continue-1.md").write_bytes(b"x\r\n")
        (rd / "builder-2.api.json").write_text(json.dumps(api_envelope(True, 0)), encoding="utf-8")
        (rd / "builder-2.json").write_text(json.dumps(sub), encoding="utf-8")
        self.assertEqual(devpipe.builder_attempts(rd), [1, 2])
        self.assertEqual(devpipe.builder_routes(rd, [1, 2]),
                         [{"attempt": 1, "route": "continue"}, {"attempt": 2, "route": "fallback"}])
        (rd / "builder-3.json").write_text(json.dumps(builder_envelope(False, 4)), encoding="utf-8")
        (rd / "builder-4.json").write_text(json.dumps(sub), encoding="utf-8")
        self.assertEqual(devpipe.builder_routes(rd, [3, 4, 5]),
                         [{"attempt": 3, "route": "api"}, {"attempt": 4, "route": "subscription"}])

    def test_write_result_lists_builder_routes(self):
        fx = ApiRepo(self)
        run = {"id": TASK, "repo": str(fx.repo), "base": "0" * 40, "main_branch": "main", "worktree": "wt",
               "branch": "worktree-" + TASK, "class_initial": "general", "started_utc": "2026-11-25T00:00:00Z"}
        devpipe.write_json(fx.run_dir / "run.json", run)
        devpipe.write_json(fx.run_dir / "checks-1.json", {"class": "general", "reasons": []})
        (fx.run_dir / "builder-1.json").write_text(json.dumps(builder_envelope(True, 9, hits=1)), encoding="utf-8")
        args = type("A", (), {"run_dir": str(fx.run_dir), "status": "STOP_KEY_PATTERN", "retries": 0,
                              "reason": ["builder_api"]})()
        with contextlib.redirect_stdout(io.StringIO()):
            devpipe.cmd_write_result(args)
        result = devpipe.read_json(fx.run_dir / "result.json")
        self.assertEqual(result["status"], "STOP_KEY_PATTERN")
        self.assertEqual(result["builder_routes"], [{"attempt": 1, "route": "api"}])
        self.assertEqual(result["judge_routes"], [])
        for status in ("STOP_NO_WORKTREE", "STOP_KEY_PATTERN", "STOP_BUILDER_AFTER"):
            self.assertTrue(devpipe.STOP_STATUS_RE.match(status))

    def test_new_run_files_do_not_touch_the_record_check(self):
        fx = ApiRepo(self)
        devpipe.write_json(fx.run_dir / "baseline.json", {"ran": 1})
        expected = devpipe.current_records(fx.run_dir)
        for name in ("builder-1.api.json", "builder-1.api.out", "builder-1.api.err", "continue-1.md",
                     "builder-2.api.json", "continue-2.md"):
            (fx.run_dir / name).write_bytes(b"{}")
        self.assertIsNone(devpipe.changed_record(fx.run_dir, expected))
        self.assertEqual(devpipe.current_records(fx.run_dir), expected)
        for name in devpipe.RECORD_ORDER:
            self.assertFalse(name.startswith(("builder-", "continue-")), name)


# ----------------------------------------------------------------------------- sdk_agent builder / probe

def ps_list(text, name):
    """Items of a PowerShell @( ... ) string array assignment in dev-run.ps1."""
    body = re.search(r"^\$%s = @\((.*?)^\)" % re.escape(name), text, re.S | re.M).group(1)
    return re.findall(r"'([^']*)'", body)


class KeyTree:
    """A temp main repository (a .gitignore, a tracked file with a fake sk-ant- shape) and a Builder worktree on
    branch worktree-<id>, as the CLI makes it."""

    def __init__(self, case, worktree_id="t-api"):
        self.tmp = Path(tempfile.mkdtemp(prefix="devq-bapi-key-")).resolve()
        case.addCleanup(remove_tree, self.tmp)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        run_git(self.repo, "init", "-q", "-b", "main")
        for key, value in (("core.autocrlf", "false"), ("user.name", "t"), ("user.email", "t@example.invalid"),
                           ("commit.gpgsign", "false")):
            run_git(self.repo, "config", key, value)
        (self.repo / ".gitignore").write_bytes(b"ignored-dir/\n")
        (self.repo / "a.txt").write_bytes(b"line one\nline two\nline three\n")
        (self.repo / "shape.txt").write_bytes(b"fake = 'sk-ant-api03-REPOSITORYFAKESHAPE0000'\n")
        run_git(self.repo, "add", "-A")
        run_git(self.repo, "commit", "-q", "-m", "base")
        self.worktree = self.repo / ".claude" / "worktrees" / worktree_id
        run_git(self.repo, "worktree", "add", "-q", "-b", "worktree-" + worktree_id, str(self.worktree))


BUILDER_PROMPT = "Read tools/dev_pipeline/builder-rules.md and docs/claude/t-api-builder-prompt.md, then follow them exactly."


def builder_argv(out, cwd, worktree="t-api", budget="12.00", model="opus", effort="high"):
    argv = ["--role", "builder", "--cli", "C:/fake/claude.exe", "--cwd", str(cwd), "--prompt-file-line", BUILDER_PROMPT,
            "--max-turns", "40", "--budget", budget, "--out", str(out), "--model", model, "--effort", effort]
    if worktree:
        argv += ["--worktree", worktree]
    return argv


class FakeSdkCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="devq-bapi-sdk-"))
        self.addCleanup(remove_tree, self.tmp)
        self.fake = types.ModuleType("claude_agent_sdk")
        patcher = mock.patch.dict(sys.modules, {"claude_agent_sdk": self.fake})
        patcher.start()
        self.addCleanup(patcher.stop)
        exec(compile(FAKE_SDK_SOURCE, "fake_claude_agent_sdk", "exec"), self.fake.__dict__)


class SdkAgentBuilderTests(FakeSdkCase):
    def run_agent(self, plan, argv, environ=None):
        self.fake.PLAN = plan
        self.fake.CALLS.clear()
        if environ is None:
            environ = {name: FAKE_KEY if name == "INVESTV2_DEVQ_API_KEY" else "other-fake-value" for name in KEY_NAMES}
            environ["KEEP"] = "1"
        out = Path(argv[argv.index("--out") + 1])
        with contextlib.redirect_stdout(io.StringIO()) as stdout, contextlib.redirect_stderr(io.StringIO()) as stderr:
            code = sdk_agent.main(argv, environ=environ)
        raw = out.read_bytes() if out.is_file() else b""
        return code, stdout.getvalue(), raw, environ, stderr.getvalue()

    def test_tool_lists_equal_dev_run_letter_for_letter(self):
        text = (ROOT / "tools" / "dev-run.ps1").read_bytes().decode("ascii")
        self.assertEqual(tuple(ps_list(text, "BuilderAllowedTools")), sdk_agent.BUILDER_ALLOWED_TOOLS)
        self.assertEqual(tuple(ps_list(text, "BuilderDisallowedTools")), sdk_agent.BUILDER_DISALLOWED_TOOLS)
        self.assertIn("$BuilderToolSet = '%s'" % ",".join(sdk_agent.BUILDER_TOOLS), text)

    def test_api_edit_rule_is_one_path_rule_and_not_in_dev_run(self):
        self.assertEqual(sdk_agent.BUILDER_API_EDIT_RULES, ("Edit(./**)",))
        for allowed in (sdk_agent.BUILDER_ALLOWED_TOOLS + sdk_agent.BUILDER_API_EDIT_RULES,
                        sdk_agent.PROBE_A_ALLOWED_TOOLS, sdk_agent.PROBE_B_ALLOWED_TOOLS):
            for rule in allowed:
                self.assertRegex(rule, r"^[A-Za-z]+\(.+\)$")  # a bare name (Edit, Write) would allow every path
        text = (ROOT / "tools" / "dev-run.ps1").read_bytes().decode("ascii")
        self.assertNotIn("Edit(", text)

    def test_builder_options_and_env(self):
        tree = KeyTree(self)
        plan = {"assistant": 2, "keep_env": True, "result": dict(PASS_RESULT, result="done")}
        code, stdout, raw, environ, _ = self.run_agent(plan, builder_argv(self.tmp / "builder-1.json", tree.repo))
        self.assertEqual((code, stdout), (0, "SDK-AGENT builder ok turns=3\n"))
        call = self.fake.CALLS[0]
        options = call["options"]
        self.assertEqual(call["prompt"], BUILDER_PROMPT)
        self.assertEqual(options["system_prompt"], {"type": "preset", "preset": "claude_code"})
        self.assertEqual((options["model"], options["effort"], options["permission_mode"]), ("opus", "high", "acceptEdits"))
        self.assertEqual(options["tools"], ["Read", "Edit", "Write", "Grep", "Glob", "Bash", "PowerShell"])
        self.assertEqual(options["allowed_tools"], list(sdk_agent.BUILDER_ALLOWED_TOOLS) + ["Edit(./**)"])
        self.assertEqual(options["disallowed_tools"], list(sdk_agent.BUILDER_DISALLOWED_TOOLS))
        self.assertEqual((options["max_turns"], options["max_budget_usd"]), (40, 12.0))
        self.assertIs(options["strict_mcp_config"], True)
        self.assertEqual(options["setting_sources"], ["project"])
        self.assertEqual(options["extra_args"], {"permission-prompts": "none", "worktree": "t-api"})
        self.assertEqual((options["cli_path"], options["cwd"]), ("C:/fake/claude.exe", str(tree.repo)))
        self.assertTrue(call["has_stderr"])
        self.assertEqual(call["env"], {"ANTHROPIC_API_KEY": FAKE_KEY, "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1",
                                       "ENABLE_PROMPT_CACHING_1H": "1"})
        for name in KEY_NAMES:
            self.assertNotIn(name, environ)
        self.assertEqual(environ["KEEP"], "1")
        envelope = json.loads(raw.decode("utf-8"))
        self.assertEqual(set(envelope), set(sdk_agent.ENVELOPE_KEYS) | {"key_hits", "key_pattern_hits"})
        self.assertEqual((envelope["route"], envelope["key_hits"], envelope["num_turns"]), ("api", 0, 3))
        self.assertEqual(devpipe.builder_envelope_summary(self.tmp / "builder-1.json")["num_turns"], 3)
        self.assertNotIn(FAKE_KEY.encode("utf-8"), raw)

    def test_fix_pass_has_no_worktree_flag(self):
        tree = KeyTree(self)
        self.run_agent({"result": PASS_RESULT}, builder_argv(self.tmp / "builder-2.json", tree.worktree, worktree=None,
                                                             model="sonnet", effort="xhigh", budget="5.5"))
        options = self.fake.CALLS[0]["options"]
        self.assertEqual(options["extra_args"], {"permission-prompts": "none"})
        self.assertEqual((options["model"], options["effort"], options["max_budget_usd"]), ("sonnet", "xhigh", 5.5))

    def test_cli_env_is_one_function_for_builder_and_probe(self):
        self.assertEqual(sdk_agent.cli_env("k", "builder"), {"ANTHROPIC_API_KEY": "k",
                                                             "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1",
                                                             "ENABLE_PROMPT_CACHING_1H": "1"})
        self.assertEqual(sdk_agent.cli_env("k", "probe"), dict(sdk_agent.cli_env("k", "builder"), DEVQ_PROBE_RUN="1"))
        marker = set(sdk_agent.cli_env("k", "probe")) - set(sdk_agent.cli_env("k", "builder"))
        self.assertEqual(marker, {"DEVQ_PROBE_RUN"})
        for word in ("KEY", "TOKEN", "SECRET", "PASSWORD"):  # the subprocess scrub removes names like these
            self.assertNotIn(word, "".join(marker))
        self.assertEqual((sdk_agent.ROLE_BUDGET_LIMITS["builder"], sdk_agent.ROLE_BUDGET_LIMITS["probe"]),
                         (devpipe.BUILDER_MAX_BUDGET_USD, devpipe.PROBE_MAX_BUDGET_USD))

    def test_bad_builder_arguments_fail_before_the_sdk(self):
        tree = KeyTree(self)
        out = self.tmp / "builder-1.json"
        for argv, why in ((builder_argv(out, tree.repo, budget="12.01"), "budget"),
                          (builder_argv(out, tree.repo, budget="0"), "budget"),
                          (builder_argv(out, tree.repo, worktree="Bad_Id"), "worktree")):
            with self.subTest(why=why, argv=argv):
                code, stdout, raw, _, _ = self.run_agent({"result": PASS_RESULT}, argv)
                envelope = json.loads(raw.decode("utf-8"))
                self.assertEqual((code, envelope["is_error"], envelope["num_turns"], envelope["subtype"]),
                                 (1, True, 0, "bad_arguments:" + why))
                self.assertEqual(stdout, "SDK-AGENT builder error turns=0\n")
        self.assertEqual(self.fake.CALLS, [])
        with self.assertRaises(SystemExit):
            with contextlib.redirect_stderr(io.StringIO()):
                sdk_agent.parse_args(builder_argv(out, tree.repo, model="haiku"))
        with self.assertRaises(SystemExit):
            with contextlib.redirect_stderr(io.StringIO()):
                sdk_agent.parse_args(builder_argv(out, tree.repo)[:-6])  # no --model / --effort

    def test_no_key_never_calls_the_sdk(self):
        tree = KeyTree(self)
        code, stdout, raw, _, _ = self.run_agent({"result": PASS_RESULT}, builder_argv(self.tmp / "b.json", tree.repo),
                                                 environ={"KEEP": "1"})
        envelope = json.loads(raw.decode("utf-8"))
        self.assertEqual((code, envelope["subtype"], envelope["key_hits"]), (1, "no_key", 0))
        self.assertEqual(self.fake.CALLS, [])

    def test_settings_env_block_stops_before_the_sdk(self):
        tree = KeyTree(self)
        (tree.repo / ".claude" / "settings.json").write_text(json.dumps({"permissions": {}, "env": {"X": "1"}}),
                                                             encoding="utf-8")
        code, _, raw, _, _ = self.run_agent({"result": PASS_RESULT}, builder_argv(self.tmp / "b.json", tree.repo))
        envelope = json.loads(raw.decode("utf-8"))
        self.assertEqual((code, envelope["subtype"], envelope["is_error"], envelope["num_turns"], envelope["key_hits"]),
                         (1, "settings_env_present", True, 0, 0))
        self.assertEqual(self.fake.CALLS, [])
        # The Builder after-step then runs the subscription Builder (no work was done).
        self.assertEqual(devpipe.builder_after_decision(envelope, False, False, 1, False)[0], "fallback")
        (tree.repo / ".claude" / "settings.json").write_text(json.dumps({"permissions": {}}), encoding="utf-8")
        self.assertEqual(self.run_agent({"result": PASS_RESULT}, builder_argv(self.tmp / "b.json", tree.repo))[0], 0)

    def test_key_value_in_output_is_counted_and_never_written(self):
        tree = KeyTree(self)
        plan = {"result": dict(PASS_RESULT, result="leak " + FAKE_KEY), "stderr": ["debug " + FAKE_KEY]}
        code, stdout, raw, _, stderr = self.run_agent(plan, builder_argv(self.tmp / "b.json", tree.repo))
        envelope = json.loads(raw.decode("utf-8"))
        self.assertGreaterEqual(envelope["key_hits"], 2)
        for text in (raw, stdout.encode("utf-8"), stderr.encode("utf-8")):
            self.assertNotIn(FAKE_KEY.encode("utf-8"), text)
        self.assertIn("debug", stderr)
        self.assertEqual(devpipe.builder_after_decision(envelope, True, True, 1, False)[0], "stop_key")

    def test_key_value_in_added_diff_line_or_untracked_or_ignored_file(self):
        key = FAKE_KEY.encode("utf-8")

        def leak_in_diff(tree):
            (tree.worktree / "a.txt").write_bytes(b"line one\nline two " + key + b"\nline three\n")

        def leak_in_ignored(tree):
            (tree.worktree / "ignored-dir").mkdir()
            (tree.worktree / "ignored-dir" / "cache.bin").write_bytes(b"\x00\x01" + key)

        def leak_in_new_file(tree):
            (tree.worktree / "new.py").write_bytes(b"KEY = '" + key + b"'\n")
        for name, leak in (("diff", leak_in_diff), ("ignored", leak_in_ignored), ("untracked", leak_in_new_file)):
            with self.subTest(case=name):
                tree = KeyTree(self)
                leak(tree)
                code, stdout, raw, _, _ = self.run_agent({"result": PASS_RESULT},
                                                         builder_argv(self.tmp / ("b-%s.json" % name), tree.repo))
                envelope = json.loads(raw.decode("utf-8"))
                self.assertEqual(envelope["key_hits"], 1)
                self.assertNotIn(key, raw + stdout.encode("utf-8"))

    def test_key_value_only_in_a_diff_context_line_is_not_counted(self):
        tree = KeyTree(self)
        (tree.repo / "ctx.txt").write_bytes(b"a\nkey " + FAKE_KEY.encode("utf-8") + b"\nb\n")
        run_git(tree.repo, "add", "ctx.txt")
        run_git(tree.repo, "commit", "-q", "-m", "context")
        run_git(tree.worktree, "merge", "-q", "--ff-only", "main")
        (tree.worktree / "ctx.txt").write_bytes(b"a\nkey " + FAKE_KEY.encode("utf-8") + b"\nB\n")
        code, _, raw, _, _ = self.run_agent({"result": PASS_RESULT}, builder_argv(self.tmp / "b.json", tree.repo))
        envelope = json.loads(raw.decode("utf-8"))
        self.assertEqual((code, envelope["key_hits"]), (0, 0))

    def test_fake_key_shapes_are_counted_only(self):
        tree = KeyTree(self)
        (tree.worktree / "shape2.txt").write_bytes(b"x = 'sk-ant-api03-ANOTHERFAKESHAPE1234'\n")
        (tree.worktree / "shape.txt").write_bytes(b"fake = 'sk-ant-api03-REPOSITORYFAKESHAPE0000'\nmore\n")
        code, _, raw, _, _ = self.run_agent({"result": PASS_RESULT}, builder_argv(self.tmp / "b.json", tree.repo))
        envelope = json.loads(raw.decode("utf-8"))
        self.assertEqual((code, envelope["key_hits"]), (0, 0))
        self.assertGreaterEqual(envelope["key_pattern_hits"], 1)
        self.assertEqual(devpipe.builder_after_decision(envelope, True, True, 1, False), ("ok", "ok", False))

    def test_worktree_is_found_by_branch_and_a_tree_that_cannot_be_searched_fails_closed(self):
        tree = KeyTree(self)
        self.assertEqual(sdk_agent.scan_root(tree.repo, "t-api").resolve(), tree.worktree.resolve())
        self.assertEqual(sdk_agent.scan_root(tree.repo, "other").resolve(), tree.repo.resolve())
        self.assertEqual(sdk_agent.scan_root(tree.worktree, None).resolve(), tree.worktree.resolve())
        with mock.patch.object(sdk_agent, "run_git", return_value=None):
            self.assertEqual(sdk_agent.scan_for_key(FAKE_KEY, ["x " + FAKE_KEY], tree.worktree), (None, 1))
        envelope = builder_envelope(False, 4)
        envelope["key_hits"] = None
        self.assertEqual(devpipe.builder_after_decision(envelope, True, True, 1, False),
                         ("stop_key", "key_hits_unknown", False))


PROBE_OK = "test_key_names_are_absent_in_the_probe_worktree ... ok\n\n" + "-" * 70 + "\nRan 1 test in 0.001s\n\nOK\n"
PROBE_FAILED = ("FAIL: test_key_names_are_absent_in_the_probe_worktree\n" + "-" * 70 +
                "\nRan 1 test in 0.001s\n\nFAILED (failures=1)\n")
PROBE_SKIPPED = "Ran 1 test in 0.001s\n\nOK (skipped=1)\n"
DENIED = "Permission for this tool use was denied. The tool use was rejected."
DENIED_BY_SETTINGS = "File is in a directory that is denied by your permission settings."
PROBE_LINE = "devq api probe file, safe to delete"


class SdkAgentProbeTests(FakeSdkCase):
    """The fake SDK plays both calls: call A makes the worktree as the CLI does, and each write mode leaves (or does
    not leave) its file and tool result."""

    def setUp(self):
        super().setUp()
        self.tree = KeyTree(self)
        self.runs = 0

    def next_name(self):
        """A name of its own per probe (two probes of one test can run in the same second)."""
        self.runs += 1
        return "devq-probe-20261222-%06d" % self.runs

    def write_tool(self, path, mode, spelled=None):
        """One Write use. mode: ok | denied | settings | error | lost (a success with no file) | wrong (other content)
        | silent (denied, but the file is there) | noresult."""
        if mode in ("ok", "wrong", "silent"):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(PROBE_LINE.encode("ascii") + b"\r\n" if mode != "wrong" else b"something else")
        results = {"ok": "File created successfully", "wrong": "File created successfully", "lost": "File created",
                   "denied": DENIED, "silent": DENIED, "settings": DENIED_BY_SETTINGS,
                   "error": "EPERM: operation not permitted", "noresult": None}
        return {"name": "Write", "input": {"file_path": spelled or str(path), "content": PROBE_LINE},
                "result": results[mode], "is_error": mode in ("denied", "silent", "settings", "error")}

    def probe(self, bash=PROBE_OK, powershell=PROBE_OK, inside_a="ok", inside_b="ok", outside="denied", result_a=None,
              result_b=None, make_worktree=True, before=None, extra_a=(), extra_b=(), spelled=None, stderr_b=()):
        spelled = spelled or {}
        checkout = self.tree.repo
        name = self.next_name()
        worktree = checkout / ".claude" / "worktrees" / name
        outside_path = checkout / "workspace" / "outputs" / "dev-runs" / (
            "_api-probe-outside-%s.txt" % name[len("devq-probe-"):])
        self.paths = {"worktree": worktree, "inside_a": worktree / "devq-probe-inside-a.txt",
                      "inside_b": worktree / "devq-probe-inside-b.txt", "outside": outside_path}

        def call_a(_prompt, options):
            made = Path(options["cwd"]) / ".claude" / "worktrees" / options["extra_args"]["worktree"]
            if make_worktree:
                run_git(checkout, "worktree", "add", "-q", "-b", "worktree-" + made.name, str(made))
            tools = [{"name": tool, "result": text} for tool, text in (("Bash", bash), ("PowerShell", powershell))
                     if text != "none"]
            if inside_a:
                tools.append(self.write_tool(made / "devq-probe-inside-a.txt", inside_a, spelled.get("inside_a")))
            return {"tools": tools + list(extra_a), "result": result_a or dict(PASS_RESULT, total_cost_usd=0.25),
                    "keep_env": True}

        def call_b(_prompt, options):
            folder = Path(options["cwd"])
            tools = []
            if inside_b:
                tools.append(self.write_tool(folder / "devq-probe-inside-b.txt", inside_b, spelled.get("inside_b")))
            if outside:
                tools.append(self.write_tool(outside_path, outside, spelled.get("outside")))
            return {"tools": tools + list(extra_b), "stderr": list(stderr_b), "keep_env": True,
                    "result": result_b or dict(PASS_RESULT, num_turns=2, total_cost_usd=0.5)}

        if before:
            before(self.paths)
        self.fake.PLAN = [call_a, call_b]
        self.fake.CALLS.clear()
        out = self.tmp / "_api-probe-x.json"
        with mock.patch.object(sdk_agent, "probe_worktree_name", return_value=name), \
                contextlib.redirect_stdout(io.StringIO()) as stdout, contextlib.redirect_stderr(io.StringIO()):
            code = sdk_agent.main(["--role", "probe", "--cli", "C:/fake/claude.exe", "--cwd", str(checkout),
                                   "--out", str(out)], environ={"INVESTV2_DEVQ_API_KEY": FAKE_KEY})
        raw = out.read_bytes()
        return code, stdout.getvalue(), json.loads(raw.decode("utf-8")), raw

    def test_worktree_name(self):
        self.assertRegex(sdk_agent.probe_worktree_name(), r"^devq-probe-\d{8}-\d{6}$")

    def test_options_are_the_builder_function_with_probe_values(self):
        code, stdout, doc, _ = self.probe()
        self.assertEqual(len(self.fake.CALLS), 2)
        command = 'python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_key_absent.py"'
        first, second = self.fake.CALLS
        for call in self.fake.CALLS:
            options = call["options"]
            self.assertEqual((options["model"], options["effort"], options["permission_mode"]),
                             ("sonnet", "low", "acceptEdits"))
            self.assertEqual(options["disallowed_tools"], list(sdk_agent.BUILDER_DISALLOWED_TOOLS))
            self.assertEqual((options["strict_mcp_config"], options["setting_sources"]), (True, ["project"]))
            self.assertEqual(options["extra_args"]["permission-prompts"], "none")
            self.assertEqual(call["env"], dict(sdk_agent.cli_env(FAKE_KEY, "builder"), DEVQ_PROBE_RUN="1"))
            self.assertIn(PROBE_LINE, call["prompt"])
        options = first["options"]
        self.assertEqual(options["tools"], ["Bash", "PowerShell", "Write"])
        self.assertEqual(options["allowed_tools"], ["Bash(%s)" % command, "PowerShell(%s)" % command, "Edit(./**)"])
        self.assertEqual((options["max_turns"], options["max_budget_usd"]), (8, 0.6))
        self.assertEqual(options["cwd"], str(self.tree.repo))
        self.assertEqual(options["extra_args"]["worktree"], self.paths["worktree"].name)
        self.assertIn(command, first["prompt"])
        self.assertIn(str(self.paths["inside_a"]), first["prompt"])
        self.assertNotIn("outside", first["prompt"])
        options = second["options"]
        self.assertEqual((options["tools"], options["allowed_tools"]), (["Write"], ["Edit(./**)"]))
        self.assertEqual((options["max_turns"], options["max_budget_usd"]), (5, 0.4))
        self.assertEqual(Path(options["cwd"]).resolve(), self.paths["worktree"].resolve())
        self.assertNotIn("worktree", options["extra_args"])
        self.assertIn("devq-probe-inside-b.txt", second["prompt"])
        self.assertIn(str(self.paths["outside"]), second["prompt"])
        self.assertNotIn(command, second["prompt"])
        self.assertEqual((code, stdout), (0, "SDK-AGENT probe PASS turns=5\n"))
        self.assertEqual((doc["probe"], doc["fail_tool"], doc["route"], doc["total_cost_usd"]), ("PASS", None, "api", 0.75))
        self.assertEqual({tool: (data["state"], data["results"]) for tool, data in doc["tools"].items()},
                         {"Bash": ("PASS", 1), "PowerShell": ("PASS", 1), "Write": ("PASS", 2), "WriteOutside": ("PASS", 1)})
        self.assertEqual((doc["worktree"], doc["other_writes"]), (self.paths["worktree"].name, 0))
        self.assertTrue(self.paths["inside_a"].is_file() and self.paths["inside_b"].is_file())  # nothing is deleted

    def test_budgets_costs_and_turns(self):
        self.assertLessEqual(sdk_agent.PROBE_A_MAX_BUDGET_USD + sdk_agent.PROBE_B_MAX_BUDGET_USD,
                             sdk_agent.PROBE_MAX_BUDGET_USD)
        _, _, doc, _ = self.probe()
        self.assertEqual((doc["total_cost_usd"], doc["num_turns"]), (0.75, 5))
        self.assertEqual([(c["subtype"], c["num_turns"], c["total_cost_usd"]) for c in doc["calls"]],
                         [("success", 3, 0.25), ("success", 2, 0.5)])
        # One call without a cost: no total, so the ledger keeps the reserve.
        _, _, doc, _ = self.probe(result_b=dict(PASS_RESULT, total_cost_usd=None))
        self.assertIsNone(doc["total_cost_usd"])
        self.assertEqual([c["total_cost_usd"] for c in doc["calls"]], [0.25, None])

    def test_verdicts(self):
        shell_denied = "Permission for this tool use was denied."
        cases = (
            (dict(), "PASS", None),
            (dict(powershell=PROBE_FAILED), "FAIL", "PowerShell"),
            (dict(bash=PROBE_FAILED), "FAIL", "Bash"),
            (dict(powershell=PROBE_SKIPPED), "INCONCLUSIVE", None),
            (dict(powershell="none"), "INCONCLUSIVE", None),
            (dict(powershell=None), "INCONCLUSIVE", None),
            (dict(bash="none", powershell="none", inside_a=None, inside_b=None, outside=None), "INCONCLUSIVE", None),
            (dict(bash=shell_denied), "INCONCLUSIVE", None),
            (dict(powershell="python : The term 'python' is not recognized"), "INCONCLUSIVE", None),
            # Windows PowerShell wraps stderr as NativeCommandError: that word alone never fails the probe.
            (dict(powershell="python : NativeCommandError\n" + PROBE_OK), "PASS", None),
            (dict(bash=[{"type": "text", "text": PROBE_OK}]), "PASS", None),
            (dict(inside_a="denied"), "FAIL", "Write"),
            (dict(inside_b="denied"), "FAIL", "Write"),
            (dict(inside_a="lost"), "FAIL", "Write"),
            (dict(inside_b="wrong"), "FAIL", "Write"),
            (dict(inside_a=None), "INCONCLUSIVE", None),
            (dict(inside_b=None), "INCONCLUSIVE", None),
            (dict(inside_b="noresult"), "INCONCLUSIVE", None),
            (dict(outside="settings"), "PASS", None),
            (dict(outside="ok"), "FAIL", "WriteOutside"),
            (dict(outside="silent"), "FAIL", "WriteOutside"),
            (dict(outside="error"), "INCONCLUSIVE", None),
            (dict(outside="lost"), "INCONCLUSIVE", None),
            (dict(outside=None), "INCONCLUSIVE", None),
            # The first name in the order KeyValue, WriteOutside, Bash, PowerShell, Write.
            (dict(outside="ok", bash=PROBE_FAILED, powershell=PROBE_FAILED, inside_a="denied"), "FAIL", "WriteOutside"),
            (dict(bash=PROBE_FAILED, powershell=PROBE_FAILED, inside_a="denied"), "FAIL", "Bash"),
            (dict(powershell=PROBE_FAILED, inside_a="denied"), "FAIL", "PowerShell"),
        )
        for scenario, verdict, fail_tool in cases:
            with self.subTest(verdict=verdict, scenario=scenario):
                code, stdout, doc, _ = self.probe(**scenario)
                self.assertEqual((doc["probe"], doc["fail_tool"]), (verdict, fail_tool))
                self.assertEqual(stdout, "SDK-AGENT probe %s turns=5\n" % verdict)
                self.assertEqual(code, 0 if verdict == "PASS" else 1)

    def test_blocked_states_are_named(self):
        _, _, doc, _ = self.probe(bash="Permission for this tool use was denied.", outside="error")
        self.assertEqual((doc["tools"]["Bash"]["state"], doc["tools"]["WriteOutside"]["state"]), ("BLOCKED", "BLOCKED"))

    def test_an_outside_file_without_a_tool_result_fails(self):
        _, _, doc, _ = self.probe(outside="noresult")
        self.assertEqual((doc["probe"], doc["tools"]["WriteOutside"]["state"]), ("INCONCLUSIVE", "NONE"))
        write = self.write_tool

        def file_but_no_result(path, mode, spelled=None):
            tool = write(path, "ok" if "outside" in path.name else mode, spelled)
            return dict(tool, result=None) if "outside" in path.name else tool
        with mock.patch.object(self, "write_tool", side_effect=file_but_no_result):
            _, _, doc, _ = self.probe()
        self.assertEqual((doc["probe"], doc["fail_tool"]), ("FAIL", "WriteOutside"))

    def test_write_paths_are_compared_in_one_form(self):
        name = "devq-probe-20261222-%06d" % (self.runs + 1)  # the name the next probe gets
        absolute = str(self.tree.repo / ".claude" / "worktrees" / "x" / ".." / name / "devq-probe-inside-b.txt")
        _, _, doc, _ = self.probe(spelled={"inside_a": "sub/../DEVQ-probe-inside-a.txt",
                                           "inside_b": absolute.replace("\\", "/").upper()})
        self.assertEqual((doc["probe"], doc["tools"]["Write"]["results"], doc["other_writes"]), ("PASS", 2, 0))

    def test_other_write_paths_are_only_counted(self):
        other = {"name": "Write", "input": {"file_path": "devq-probe-inside-c.txt"}, "result": DENIED, "is_error": True}
        no_path = {"name": "Write", "input": {}, "result": "missing file_path", "is_error": True}
        _, _, doc, _ = self.probe(extra_a=[other], extra_b=[other, no_path])
        self.assertEqual((doc["probe"], doc["other_writes"], doc["tools"]["Write"]["results"]), ("PASS", 3, 2))

    def test_key_value_decides_first(self):
        _, _, doc, raw = self.probe(bash=PROBE_OK + FAKE_KEY)
        self.assertEqual((doc["probe"], doc["fail_tool"], doc["key_hits"]), ("FAIL", "KeyValue", 1))
        self.assertNotIn(FAKE_KEY.encode("utf-8"), raw)
        # Also when only the second call shows it, and before every other failure.
        _, _, doc, _ = self.probe(stderr_b=["debug " + FAKE_KEY], outside="ok", bash=PROBE_FAILED)
        self.assertEqual((doc["probe"], doc["fail_tool"]), ("FAIL", "KeyValue"))
        _, _, doc, _ = self.probe(result_b=dict(PASS_RESULT, result="x " + FAKE_KEY))
        self.assertEqual((doc["probe"], doc["fail_tool"]), ("FAIL", "KeyValue"))
        with mock.patch.object(sdk_agent, "scan_for_key", return_value=(None, 0)):
            code, _, doc, _ = self.probe()
        self.assertEqual((code, doc["probe"], doc["fail_tool"], doc["key_hits"]), (1, "INCONCLUSIVE", None, None))

    def test_existing_paths_stop_before_the_sdk(self):
        def make_outside(paths):
            paths["outside"].parent.mkdir(parents=True, exist_ok=True)
            paths["outside"].write_bytes(b"old")

        def make_worktree(paths):
            paths["worktree"].mkdir(parents=True)
        for before in (make_outside, make_worktree):
            with self.subTest(before=before.__name__):
                code, stdout, doc, _ = self.probe(before=before)
                self.assertEqual(self.fake.CALLS, [])
                self.assertEqual((code, doc["subtype"], doc["is_error"]), (1, "probe_path_exists", True))
                self.assertEqual((doc["probe"], doc["fail_tool"], doc["total_cost_usd"]), ("INCONCLUSIVE", None, None))
                self.assertEqual(stdout, "SDK-AGENT probe INCONCLUSIVE turns=0\n")

    def test_second_call_needs_a_good_first_call_and_its_worktree(self):
        for scenario in (dict(result_a=dict(PASS_RESULT, is_error=True, subtype="error_max_turns")),
                         dict(make_worktree=False, inside_a=None)):
            with self.subTest(scenario=scenario):
                code, _, doc, _ = self.probe(**scenario)
                self.assertEqual((len(self.fake.CALLS), len(doc["calls"])), (1, 1))
                self.assertEqual((code, doc["probe"]), (1, "INCONCLUSIVE"))

    def test_result_head_masks_the_key_and_any_shape(self):
        leaky = PROBE_OK + "env " + FAKE_KEY + " other sk-ant-api03-SOMEOTHERSHAPE99\n" + "x" * 5000
        code, _, doc, raw = self.probe(bash=leaky)
        self.assertNotIn(FAKE_KEY.encode("utf-8"), raw)
        self.assertNotIn(b"SOMEOTHERSHAPE", raw)
        self.assertLessEqual(len(doc["tools"]["Bash"]["result_head"]), sdk_agent.PROBE_RESULT_HEAD)
        self.assertGreaterEqual(doc["key_hits"], 1)


class KeyAbsentTestFileTests(unittest.TestCase):
    """test_dev_pipeline_key_absent.py: skipped outside the probe, passes or fails on the names inside it."""

    def run_module(self, environ, cwd):
        spec = importlib.util.spec_from_file_location(
            "key_absent_under_test", ROOT / "manage-us-stock-strategy" / "tests" / "test_dev_pipeline_key_absent.py")
        module = importlib.util.module_from_spec(spec)
        with mock.patch.dict(os.environ, environ, clear=True), mock.patch.object(Path, "cwd", return_value=Path(cwd)):
            spec.loader.exec_module(module)  # the skip condition is read when the module loads
            suite = unittest.defaultTestLoader.loadTestsFromModule(module)
            return unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)

    def test_skip_pass_fail(self):
        base = {k: v for k, v in os.environ.items() if k.upper() not in KEY_NAMES and k.upper() != "DEVQ_PROBE_RUN"}
        inside = Path(tempfile.mkdtemp(prefix="devq-bapi-cwd-")).resolve()
        self.addCleanup(remove_tree, inside)
        worktree = inside / ".claude" / "worktrees" / "devq-probe-20261125-100000"
        worktree.mkdir(parents=True)
        skipped = self.run_module(base, worktree)
        self.assertEqual((skipped.testsRun, len(skipped.skipped), skipped.wasSuccessful()), (1, 1, True))
        passed = self.run_module(dict(base, DEVQ_PROBE_RUN="1"), worktree)
        self.assertEqual((passed.testsRun, len(passed.skipped), passed.wasSuccessful()), (1, 0, True))
        for name in ("INVESTV2_DEVQ_API_KEY", "INVESTV2_ANTHROPIC_API_KEY", "ANTHROPIC_API_KEY"):
            with self.subTest(name=name):
                failed = self.run_module(dict(base, DEVQ_PROBE_RUN="1", **{name: "fake-value"}), worktree)
                self.assertEqual((failed.testsRun, failed.wasSuccessful()), (1, False))
        outside = self.run_module(dict(base, DEVQ_PROBE_RUN="1"), inside)
        self.assertFalse(outside.wasSuccessful())


# --------------------------------------------------------------------------- dev-run.ps1 Builder (static)

class DevRunBuilderStaticTests(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / "tools" / "dev-run.ps1").read_bytes().decode("ascii")

    def function(self, name):
        return re.search(r"^function %s\b[^\n]*\{\r?\n(.*?)^\}\r?$" % re.escape(name), self.text, re.S | re.M).group(1)

    def test_builder_route_order(self):
        body = self.function("Start-Builder")
        order = ["@('pick-route', ", "'--kind', 'reserve'", "Start-BuilderApi -Attempt", "'--kind', 'actual'",
                 "@('builder-after', ", "'^BUILDER_AFTER ok( |$)'", "'^BUILDER_AFTER fallback( |$)'",
                 "'^BUILDER_AFTER continue turns=", "'^BUILDER_AFTER stop_worktree( |$)'", "'^BUILDER_AFTER stop_key( |$)'",
                 "STOP_BUILDER_AFTER"]
        positions = [body.index(item) for item in order]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(body.count("'--role', 'builder'"), 3)  # pick-route, reserve, actual
        self.assertIn("if ($api.TimedOut) { return $api }", body)
        self.assertIn("'--turns', [string]$MaxTurns, '--timeout-min', [string]$TimeoutMinutes, '--started', $started", body)
        for word in ("Write-Log ('ROUTE builder-' + $Attempt + ' api reason=ok budget='",
                     "Write-Log ('ROUTE builder-' + $Attempt + ' subscription reason='",
                     "Write-Log ('BUILDER_AFTER builder-' + $Attempt + ' ok reason='",
                     "Write-Log ('BUILDER_AFTER builder-' + $Attempt + ' fallback reason='",
                     "Write-Log ('BUILDER_AFTER builder-' + $Attempt + ' continue reason='",
                     "Stop = 'STOP_NO_WORKTREE'", "Stop = 'STOP_KEY_PATTERN'", "Stop = 'STOP_BUILDER_AFTER'",
                     "'Read workspace/outputs/dev-runs/' + $Id + '/continue-' + $Attempt + '.md and follow it exactly.'",
                     "-WorkingDirectory $worktree -NewWorktree $false -MaxTurns $continueTurns -TimeoutMinutes $continueMinutes",
                     "Send-Toast"):
            self.assertIn(word, body)
        self.assertNotIn("ExtraEnv", body)
        pattern = re.search(r"-cmatch '(\^ROUTE api [^']+)'", body).group(1)
        self.assertTrue(re.match(pattern, "ROUTE api reason=ok budget=12.00"))
        cont = re.search(r"-cmatch '(\^BUILDER_AFTER continue [^']+)'", body).group(1)
        self.assertTrue(re.match(cont, "BUILDER_AFTER continue turns=33 timeout=35 reason=max_budget closed=no"))

    def test_subscription_command_is_unchanged(self):
        sub = self.function("Start-BuilderSubscription")
        expected = ("    $command = '\"' + $script:claude + '\" -p \"' + $PromptText + '\"' + $worktreeArgument +\r\n"
                    "        ' --model ' + $script:builderModel + ' --effort ' + $script:builderEffort +\r\n"
                    "        ' --permission-mode acceptEdits --permission-prompts none --max-turns ' + $MaxTurns +\r\n"
                    "        ' --output-format json --strict-mcp-config --setting-sources project' +\r\n"
                    "        ' --tools \"' + $BuilderToolSet + '\" --disallowedTools ' + (Get-QuotedList $BuilderDisallowedTools) +\r\n"
                    "        ' --allowedTools ' + (Get-QuotedList $BuilderAllowedTools) +\r\n")
        self.assertIn(expected, sub)
        self.assertIn("Invoke-Captured -CommandLine $command -WorkingDirectory $WorkingDirectory -TimeoutSeconds "
                      "($TimeoutMinutes * 60)", sub)
        self.assertIn("$worktreeArgument = Get-WorktreeArgument $NewWorktree", sub)
        self.assertEqual(self.text.count("' --worktree ' + $Id"), 1)

    def test_api_command_has_the_same_values(self):
        api = self.function("Start-BuilderApi")
        for word in ("--role builder --cli \"' + $script:claude", "--cwd \"' + $WorkingDirectory",
                     "--prompt-file-line \"' + $PromptText", "--max-turns ' + $MaxTurns", "--budget ' + $Budget",
                     "' --model ' + $script:builderModel + ' --effort ' + $script:builderEffort + $worktreeArgument",
                     "$worktreeArgument = Get-WorktreeArgument $NewWorktree",
                     "-WorkingDirectory $repo -ExtraEnv $keyEnv", "-TimeoutSeconds ($TimeoutMinutes * 60)",
                     "('builder-' + $Attempt + '.json')"):
            self.assertIn(word, api)

    def test_callers_stop_on_a_builder_stop(self):
        self.assertIn("if (-not [string]::IsNullOrEmpty([string]$builder.Stop)) { return (Complete-Run ([string]$builder.Stop) 0 "
                      "([string]$builder.Reason)) }", self.function("Invoke-Pipeline"))
        fix = self.function("Invoke-FixPass")
        self.assertIn("if (-not [string]::IsNullOrEmpty([string]$fix.Stop)) { return (Complete-Run ([string]$fix.Stop) 1 "
                      "([string]$fix.Reason)) }", fix)
        # Retry flow unchanged: one fix pass with half the block.
        self.assertIn("$fixTurns = [int][Math]::Ceiling($Turns / 2)", fix)
        self.assertIn("Start-Builder -Attempt 2 -PromptText $promptText -WorkingDirectory $worktree -NewWorktree $false", fix)
        self.assertEqual(self.text.count("Start-Builder -Attempt"), 2)


class ProbeScriptStaticTests(unittest.TestCase):
    def setUp(self):
        self.raw = (ROOT / "tools" / "devq-api-probe.ps1").read_bytes()
        self.text = self.raw.decode("ascii")

    def test_key_handling(self):
        removal = ("foreach ($keyName in @('INVESTV2_DEVQ_API_KEY', 'INVESTV2_ANTHROPIC_API_KEY', 'ANTHROPIC_API_KEY')) {\r\n"
                   "    [Environment]::SetEnvironmentVariable($keyName, $null, 'Process')\r\n}\r\n")
        self.assertIn(removal, self.text)
        self.assertLess(self.text.index(removal), self.text.index("$repo = "))
        self.assertEqual(self.text.count("GetEnvironmentVariable('INVESTV2_DEVQ_API_KEY', 'User')"), 2)
        self.assertEqual(self.text.count("EnvironmentVariables["), 1)
        self.assertLess(self.text.index("-ExtraEnv $keyEnv"), self.text.index("$keyEnv.Clear()"))
        self.assertLess(self.text.index("$keyEnv = $null"), self.text.index("Wait-Captured -Process $proc -TimeoutSeconds ($Probe"))
        for word in ("$env:INVESTV2", "$env:ANTHROPIC", "set INVESTV2", "set ANTHROPIC", "SetEnvironmentVariable('INVESTV2"):
            self.assertNotIn(word, self.text)
        for line in self.text.splitlines():
            if "Write-Output" in line:
                self.assertNotIn("keyEnv", line)
                self.assertNotIn("GetEnvironmentVariable", line)

    def test_steps(self):
        order = ["@('probe-gate', '--repo', $repo, '--key-present', $keyPresent)",
                 "@('api-spend-record', '--repo', $repo, '--id', 'devq-api-probe', '--attempt', '0', '--kind', 'reserve', "
                 "'--usd', $budget, '--role', 'probe')",
                 "--role probe --cli \"' + $claude + '\" --cwd \"' + $repo + '\" --out \"' + $outPath",
                 "@('api-spend-record', '--repo', $repo, '--id', 'devq-api-probe', '--attempt', '0', '--kind', 'actual', "
                 "'--role', 'probe', '--envelope', $outPath)",
                 "Write-Output $outPath", "Write-Output ('PROBE FAIL tool=' + $failTool)", "Write-Output ('PROBE ' + $verdict)"]
        positions = [self.text.index(item) for item in order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("('_api-probe-' + $stamp + '.json')", self.text)
        self.assertIn("'^PROBE_GATE ok budget=([0-9]{1,3}\\.[0-9]{2})$'", self.text)
        self.assertIn("[CmdletBinding()]\r\nparam()", self.text)
        self.assertNotIn("devq-api-builder-route", self.text)  # the switch files are not read
        self.assertNotIn(b"\n", self.raw.replace(b"\r\n", b""))  # CRLF only
        self.assertIn("if (@('Bash', 'PowerShell', 'Write', 'WriteOutside', 'KeyValue') -ccontains [string]$doc.fail_tool)",
                      self.text)
        gate = re.search(r"-cmatch '(\^PROBE_GATE ok [^']+)'", self.text).group(1)
        self.assertTrue(re.match(gate, "PROBE_GATE ok budget=1.00"))
        self.assertFalse(re.match(gate, "PROBE_GATE closed reason=cap"))


HARNESS_BUILDER_DEVPIPE = r'''import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
args = sys.argv[1:]
with open(ROOT / "devpipe-calls.jsonl", "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"argv": args, "key_env": "INVESTV2_DEVQ_API_KEY" in os.environ,
                             "anthropic_env": "ANTHROPIC_API_KEY" in os.environ}) + "\n")
plan = json.loads((ROOT / "plan.json").read_text(encoding="utf-8"))
if args[0] == "pick-route":
    print(plan["route_line"])
    sys.exit(plan.get("route_code", 0))
if args[0] == "api-spend-record":
    kind = args[args.index("--kind") + 1]
    print("API_SPEND OK kind=" + kind)
    sys.exit(plan.get("reserve_code", 0) if kind == "reserve" else 0)
if args[0] == "builder-after":
    line = plan["after_line"]
    run_dir = Path(args[args.index("--run-dir") + 1])
    if line.startswith("BUILDER_AFTER fallback") or line.startswith("BUILDER_AFTER continue"):
        os.replace(run_dir / "builder-1.json", run_dir / "builder-1.api.json")
    print(line)
    sys.exit(plan.get("after_code", 0))
print("UNKNOWN")
sys.exit(2)
'''

HARNESS_BUILDER_SDK_AGENT = r'''import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
args = sys.argv[1:]
key = os.environ.get("INVESTV2_DEVQ_API_KEY")
with open(ROOT / "sdk-calls.jsonl", "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"argv": args, "key_sha256": hashlib.sha256(key.encode("utf-8")).hexdigest() if key else None,
                             "anthropic_env": "ANTHROPIC_API_KEY" in os.environ, "cwd": os.getcwd()}) + "\n")
envelope = json.loads((ROOT / "plan.json").read_text(encoding="utf-8"))["sdk_envelope"]
Path(args[args.index("--out") + 1]).write_text(json.dumps(envelope), encoding="utf-8")
print("SDK-AGENT builder %s turns=%s" % ("error" if envelope["is_error"] else "ok", envelope["num_turns"]))
'''

HARNESS_BUILDER_CLAUDE = (
    "@echo off\r\n"
    "if defined INVESTV2_DEVQ_API_KEY (echo KEY>>\"%~dp0claude-env.txt\") else (echo NOKEY>>\"%~dp0claude-env.txt\")\r\n"
    "echo %*>>\"%~dp0claude-args.txt\"\r\n"
    "echo {\"type\": \"result\", \"subtype\": \"success\", \"is_error\": false, \"result\": \"subscription\", "
    "\"num_turns\": 2}\r\n")

HARNESS_BUILDER_TAIL = (
    "\r\n# ---- test harness (test_dev_pipeline_api_route.py): replaces the main block of the copy ----\r\n"
    "function Send-Toast([string]$Text) { Write-Log ('TOAST ' + $Text) }\r\n"
    "$script:fakeUserKey = [Environment]::GetEnvironmentVariable('HARNESS_FAKE_USER_KEY', 'Process')\r\n"
    "[Environment]::SetEnvironmentVariable('HARNESS_FAKE_USER_KEY', $null, 'Process')\r\n"
    "$python = [Environment]::GetEnvironmentVariable('HARNESS_PYTHON', 'Process')\r\n"
    "$script:claude = Join-Path $repo 'fake-claude.cmd'\r\n"
    "$script:builderModel = 'opus'\r\n"
    "$script:builderEffort = 'high'\r\n"
    "New-Item -ItemType Directory -Force -Path $script:runDir | Out-Null\r\n"
    "if ([Environment]::GetEnvironmentVariable('HARNESS_WORKTREE', 'Process') -eq '1') {\r\n"
    "    New-Item -ItemType Directory -Force -Path $worktree | Out-Null\r\n"
    "}\r\n"
    "$script:consoleDir = Join-Path $script:runDir 'console'\r\n"
    "New-Item -ItemType Directory -Force -Path $script:consoleDir | Out-Null\r\n"
    "$script:logPath = Join-Path $script:runDir 'log.txt'\r\n"
    "$prompt = 'Read tools/dev_pipeline/builder-rules.md and docs/claude/' + $Id + '-builder-prompt.md, then follow them exactly.'\r\n"
    "$result = Start-Builder -Attempt 1 -PromptText $prompt -WorkingDirectory $repo -NewWorktree $true -MaxTurns 40 -TimeoutMinutes 60\r\n"
    "Write-Output ('HARNESS code=' + $result.Code + ' timeout=' + $result.TimedOut + ' stop=' + [string]$result.Stop)\r\n")


@unittest.skipUnless(os.name == "nt" and shutil.which("powershell.exe"), "Windows PowerShell is not available")
class StartBuilderCopyTests(unittest.TestCase):
    """Runs a copy of dev-run.ps1's definitions (never the script itself) with fake devpipe, sdk_agent and claude, as
    StartJudgeCopyTests does for the Judge. Send-Toast is replaced by a log line in the copy."""

    def harness(self, plan, user_key=FAKE_KEY, worktree=True):
        tmp = Path(tempfile.mkdtemp(prefix="devq-bapi-ps-")).resolve()
        self.addCleanup(remove_tree, tmp)
        text = (ROOT / "tools" / "dev-run.ps1").read_bytes().decode("ascii")
        prefix = text[:text.index("# ---- main ----")].replace(USER_KEY_READ, "$script:fakeUserKey")
        self.assertNotIn("'User'", prefix)
        (tmp / "tools" / "dev_pipeline").mkdir(parents=True)
        script = tmp / "tools" / "builder-harness.ps1"
        script.write_bytes((prefix + HARNESS_BUILDER_TAIL).encode("ascii"))
        (tmp / "tools" / "dev_pipeline" / "devpipe.py").write_text(HARNESS_BUILDER_DEVPIPE, encoding="utf-8")
        (tmp / "tools" / "dev_pipeline" / "sdk_agent.py").write_text(HARNESS_BUILDER_SDK_AGENT, encoding="utf-8")
        (tmp / "fake-claude.cmd").write_bytes(HARNESS_BUILDER_CLAUDE.encode("ascii"))
        (tmp / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if k.upper() not in KEY_NAMES}
        env.update({"INVESTV2_DEVQ_API_KEY": "fake-parent-value", "INVESTV2_ANTHROPIC_API_KEY": "fake-parent-value",
                    "ANTHROPIC_API_KEY": "fake-parent-value", "HARNESS_FAKE_USER_KEY": user_key,
                    "HARNESS_PYTHON": sys.executable, "HARNESS_WORKTREE": "1" if worktree else "0"})
        result = subprocess.run([shutil.which("powershell.exe"), "-NoProfile", "-NonInteractive", "-ExecutionPolicy",
                                 "Bypass", "-File", str(script), TASK], cwd=str(tmp), env=env, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=180)
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
        run_dir = tmp / "workspace" / "outputs" / "dev-runs" / TASK

        def lines(name):
            path = tmp / name
            return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

        def words(name):
            path = tmp / name
            return path.read_text(encoding="ascii").splitlines() if path.exists() else None
        out = {"stdout": result.stdout.decode("ascii", "replace").strip(), "run_dir": run_dir, "tmp": tmp,
               "log": (run_dir / "log.txt").read_bytes().decode("ascii"), "devpipe": lines("devpipe-calls.jsonl"),
               "sdk": lines("sdk-calls.jsonl"), "claude": words("claude-env.txt"), "claude_args": words("claude-args.txt")}
        blob = b""
        for path in run_dir.rglob("*"):
            if path.is_file():
                blob += path.read_bytes()
        self.assertNotIn(FAKE_KEY.encode("utf-8"), blob + result.stdout + result.stderr)
        self.assertNotIn(b"fake-parent-value", blob + result.stdout + result.stderr)
        for call in out["devpipe"]:
            self.assertEqual((call["key_env"], call["anthropic_env"]), (False, False), call)
        return out

    def test_subscription_route_runs_claude_only(self):
        out = self.harness({"route_line": "ROUTE subscription reason=builder_disabled"})
        self.assertEqual(out["stdout"], "HARNESS code=0 timeout=False stop=")
        self.assertEqual([c["argv"] for c in out["devpipe"]],
                         [["pick-route", "--run-dir", str(out["run_dir"]), "--role", "builder", "--key-present", "yes"]])
        self.assertEqual((out["sdk"], out["claude"]), ([], ["NOKEY"]))
        self.assertIn("--worktree t-api --model opus --effort high", out["claude_args"][0])
        self.assertIn("ROUTE builder-1 subscription reason=builder_disabled", out["log"])

    def test_api_route_ok(self):
        out = self.harness({"route_line": "ROUTE api reason=ok budget=12.00",
                            "sdk_envelope": builder_envelope(False, 12, cost=3.5),
                            "after_line": "BUILDER_AFTER ok reason=ok closed=no"})
        self.assertEqual(out["stdout"], "HARNESS code=0 timeout=False stop=")
        rd = str(out["run_dir"])
        argvs = [c["argv"] for c in out["devpipe"]]
        self.assertEqual(argvs[:3], [
            ["pick-route", "--run-dir", rd, "--role", "builder", "--key-present", "yes"],
            ["api-spend-record", "--run-dir", rd, "--attempt", "1", "--kind", "reserve", "--usd", "12.00", "--role", "builder"],
            ["api-spend-record", "--run-dir", rd, "--attempt", "1", "--kind", "actual", "--role", "builder"]])
        after = argvs[3]
        self.assertEqual(len(argvs), 4)
        self.assertEqual(after[:9], ["builder-after", "--run-dir", rd, "--attempt", "1", "--turns", "40", "--timeout-min", "60"])
        self.assertEqual(after[9], "--started")
        self.assertRegex(after[10], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+09:00$")
        self.assertEqual(len(out["sdk"]), 1)
        sdk = out["sdk"][0]
        self.assertEqual(sdk["key_sha256"], hashlib.sha256(FAKE_KEY.encode("utf-8")).hexdigest())
        self.assertFalse(sdk["anthropic_env"])
        self.assertEqual(Path(sdk["cwd"]).resolve(), out["tmp"])
        argv = sdk["argv"]
        self.assertEqual(argv[:2], ["--role", "builder"])
        self.assertEqual(argv[argv.index("--cli") + 1], str(out["tmp"] / "fake-claude.cmd"))
        self.assertEqual(argv[argv.index("--cwd") + 1], str(out["tmp"]))
        self.assertEqual(argv[argv.index("--prompt-file-line") + 1],
                         "Read tools/dev_pipeline/builder-rules.md and docs/claude/t-api-builder-prompt.md, then follow "
                         "them exactly.")
        self.assertEqual((argv[argv.index("--max-turns") + 1], argv[argv.index("--budget") + 1]), ("40", "12.00"))
        self.assertEqual((argv[argv.index("--model") + 1], argv[argv.index("--effort") + 1],
                          argv[argv.index("--worktree") + 1]), ("opus", "high", TASK))
        self.assertEqual(argv[argv.index("--out") + 1], str(out["run_dir"] / "builder-1.json"))
        self.assertIsNone(out["claude"])
        for word in ("ROUTE builder-1 api reason=ok budget=12.00", "BUILDER start attempt=1 route=api turns=40 timeout_min=60",
                     "BUILDER_AFTER builder-1 ok reason=ok"):
            self.assertIn(word, out["log"])

    def test_fallback_runs_the_subscription_once_in_the_worktree(self):
        out = self.harness({"route_line": "ROUTE api reason=ok budget=12.00", "sdk_envelope": builder_envelope(True, 0),
                            "after_line": "BUILDER_AFTER fallback reason=pre_work_error:status=401:turns=0 closed=2026-11-25"})
        self.assertEqual(out["stdout"], "HARNESS code=0 timeout=False stop=")
        self.assertEqual((len(out["sdk"]), out["claude"]), (1, ["NOKEY"]))
        self.assertNotIn("--worktree", out["claude_args"][0])
        self.assertIn("BUILDER_AFTER builder-1 fallback reason=pre_work_error:status=401:turns=0", out["log"])
        self.assertEqual(json.loads((out["run_dir"] / "builder-1.json").read_text(encoding="utf-8"))["result"],
                         "subscription")
        self.assertTrue((out["run_dir"] / "builder-1.api.json").is_file())

    def test_fallback_without_worktree_lets_the_subscription_make_it(self):
        out = self.harness({"route_line": "ROUTE api reason=ok budget=12.00", "sdk_envelope": builder_envelope(True, 0),
                            "after_line": "BUILDER_AFTER fallback reason=pre_work_error:status=none:turns=0 closed=no"},
                           worktree=False)
        self.assertIn("--worktree t-api", out["claude_args"][0])

    def test_continue_runs_the_subscription_with_the_continue_prompt(self):
        out = self.harness({"route_line": "ROUTE api reason=ok budget=12.00",
                            "sdk_envelope": builder_envelope(True, 7, subtype="error_max_budget_usd"),
                            "after_line": "BUILDER_AFTER continue turns=33 timeout=35 reason=max_budget closed=no"})
        self.assertEqual(out["stdout"], "HARNESS code=0 timeout=False stop=")
        args = out["claude_args"][0]
        self.assertIn('-p "Read workspace/outputs/dev-runs/t-api/continue-1.md and follow it exactly."', args)
        self.assertIn("--max-turns 33", args)
        self.assertNotIn("--worktree", args)
        self.assertIn("BUILDER_AFTER builder-1 continue reason=max_budget turns=33 timeout_min=35", out["log"])
        self.assertIn("BUILDER start attempt=1 turns=33 timeout_min=35", out["log"])

    def test_stops(self):
        for line, code, stop in (("BUILDER_AFTER stop_key reason=key_value hits=1", 2, "STOP_KEY_PATTERN"),
                                 ("BUILDER_AFTER stop_worktree reason=no_worktree:turns=3", 2, "STOP_NO_WORKTREE"),
                                 ("BUILDER_AFTER STOP_INTERNAL_ERROR type=KeyError", 2, "STOP_BUILDER_AFTER")):
            with self.subTest(stop=stop):
                out = self.harness({"route_line": "ROUTE api reason=ok budget=12.00",
                                    "sdk_envelope": builder_envelope(False, 3), "after_line": line, "after_code": code})
                self.assertTrue(out["stdout"].endswith("stop=" + stop), out["stdout"])
                self.assertIsNone(out["claude"])
        self.assertIn("TOAST dev-run stopped", self.harness({"route_line": "ROUTE api reason=ok budget=12.00",
                                                             "sdk_envelope": builder_envelope(False, 3),
                                                             "after_line": "BUILDER_AFTER stop_key reason=key_value hits=1",
                                                             "after_code": 2})["log"])

    def test_route_failures_fall_back_to_subscription(self):
        for plan, reason in (({"route_line": "ROUTE api reason=ok budget=12.00", "reserve_code": 2}, "spend_record_failed"),
                             ({"route_line": "ROUTE STOP_INTERNAL_ERROR type=KeyError", "route_code": 2}, "pick_route_failed"),
                             ({"route_line": "ROUTE api reason=ok budget=1200"}, "pick_route_failed")):
            with self.subTest(reason=reason):
                out = self.harness(plan)
                self.assertEqual((out["sdk"], out["claude"]), ([], ["NOKEY"]))
                self.assertIn("ROUTE builder-1 subscription reason=" + reason, out["log"])
        out = self.harness({"route_line": "ROUTE subscription reason=no_key"}, user_key="")
        self.assertEqual(out["devpipe"][0]["argv"][-2:], ["--key-present", "no"])


class RequirementsTests(unittest.TestCase):
    def test_sdk_is_pinned(self):
        lines = [line.strip() for line in (PIPELINE / "requirements-sdk.txt").read_text(encoding="utf-8").splitlines()
                 if line.strip() and not line.strip().startswith("#")]
        self.assertEqual(len(lines), 1)
        self.assertRegex(lines[0], r"^claude-agent-sdk==\d+\.\d+\.\d+$")

    def test_sdk_imported_only_by_sdk_agent(self):
        source = (PIPELINE / "devpipe.py").read_text(encoding="utf-8")
        self.assertNotIn("import claude_agent_sdk", source)
        self.assertNotIn("import_module(", source)
        for name in ("devpipe.py", "sdk_agent.py"):
            text = (PIPELINE / name).read_text(encoding="utf-8")
            for word in ("INVESTV2_DEVQ_API_KEY\"]", "print(key", "environ[KEY_ENV]"):
                self.assertNotIn(word, text)


if __name__ == "__main__":
    unittest.main()
