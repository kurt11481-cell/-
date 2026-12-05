"""ic-corecalc: ic_core_values.py (values / apply) against the core's own functions.

Synthetic calendars, bars, registry entries and run documents only (TEST_ONLY): no account data, no network,
no Kiwoom runtime, no repository data is read by the helper (temporary folders only).
"""

from __future__ import annotations

import copy
import hashlib
import io
import json
import re
import sys
import tempfile
import unittest
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "manage-us-stock-strategy/scripts"
FIXTURES = ROOT / "manage-us-stock-strategy/tests/fixtures/auto_core_t2"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(FIXTURES))

import auto_core_bars as bars_module  # noqa: E402
import auto_core_compare as compare_module  # noqa: E402
import auto_core_decide as decide_module  # noqa: E402
import auto_core_rules as rules  # noqa: E402
import auto_core_tickets as tickets_module  # noqa: E402
import helpers  # noqa: E402
import ic_core_values as ic  # noqa: E402
import regular_session_close_history as close_history  # noqa: E402
import run_portfolio_exposure_review as review_module  # noqa: E402
from validation_common import validate_instance  # noqa: E402

SCRIPT = SCRIPTS / "ic_core_values.py"
DAYS = helpers.sessions("2026-06-01", 90)
EVAL = DAYS[-1]
CAL = helpers.calendar(DAYS)
AS_OF = (date.fromisoformat(EVAL) + timedelta(days=1)).isoformat()  # 06:40 KST = after the EVAL close (EDT)
ACCOUNT = "계좌"
HELD_QUANTITY = 987654


def trig(rule_id, kind, side):
    return {"id": rule_id, "kind": kind, "side": side, "strength": "weak", "params": {},
            "active_when": "held_or_member", "source": "docs/claude/TEST_ONLY.md:1"}


def registry_entries():
    be = helpers.entry("BE", role="holding", triggers=[trig("BE5", "new_high_hold", "+"),
                                                       trig("BE9", "good_news_drop", "-"),
                                                       trig("BE8", "earnings_notice", "info")])
    sp = helpers.entry("SP")
    sp["c8"] = {"one_day": 0.10, "five_day": 0.15}
    return {"BE": be, "FB": helpers.entry("FB"), "PR": helpers.entry("PR"), "SP": sp,
            "MISS": helpers.entry("MISS"), "SPLT": helpers.entry("SPLT")}


HOLDINGS = ["BE", "HN"]
MEMBERS = ["BE", "FB", "MISS", "PR", "SP", "SPLT"]
M6_DOCS = [("m6-relative-comparison-7stock-TEST_ONLY.md", "BE FB")]
APPROVED = ("BE", "FB", "PR", "SP")


def soxx(kind):
    if kind == "open":
        return helpers.bars("SOXX", DAYS, helpers.zigzag(89, 500, 2.0, 0.3) + [470.0])
    if kind == "closed":
        return helpers.bars("SOXX", DAYS, helpers.zigzag(90, 500, 2.0, 0.3))
    return None


def scenario_bars(shock="open"):
    split = helpers.bars("SPLT", DAYS, [100.0] * 89 + [33.4])
    split["split_suspects"] = bars_module.split_suspects(split["adjusted"], EVAL)
    out = {
        "BE": helpers.bars("BE", DAYS, helpers.zigzag(88, 100, 1.0) + [105.0, 106.0]),
        "FB": helpers.bars("FB", DAYS, helpers.zigzag(88, 100, 1.0) + [104.0, 100.0]),
        "PR": helpers.bars("PR", DAYS, helpers.ramp(88, 80, 0.3) + [104.0, 105.0]),
        "SP": helpers.bars("SP", DAYS, helpers.zigzag(85, 100, 1.0) + [104.0, 108.0, 112.0, 116.0, 119.0]),
        "HN": helpers.bars("HN", DAYS, helpers.zigzag(90, 50, 0.5)),
        "SPLT": split,
    }
    bench = soxx(shock)
    if bench is not None:
        out["SOXX"] = bench
    return out


def scenario_checks():
    entries = registry_entries()
    checks = {symbol: helpers.check(symbol, entries.get(symbol)) for symbol in sorted(set(HOLDINGS) | set(MEMBERS))}
    return checks


def compute_kwargs(shock="open", **over):
    kwargs = dict(evaluation_session=EVAL, calendar=CAL, bars=scenario_bars(shock), holdings=list(HOLDINGS),
                  members=list(MEMBERS), sectors={symbol: None for symbol in set(HOLDINGS) | set(MEMBERS)},
                  checks=scenario_checks(), multipliers={"BE": 1}, facts=[],
                  research={"sessions": [], "damage": []}, ev3=[], m6_docs=M6_DOCS, approved_buy=APPROVED)
    kwargs.update(over)
    return kwargs


def direct_symbol(kwargs, symbol):
    check = kwargs["checks"][symbol]
    held = symbol in kwargs["holdings"]
    facts = kwargs["facts"]
    return rules.evaluate_symbol(symbol=symbol, role="held" if held else "member", bars=kwargs["bars"].get(symbol),
                                 calendar=kwargs["calendar"], evaluation_session=kwargs["evaluation_session"],
                                 registry_entry=check["entry"], held=held, member=symbol in kwargs["members"],
                                 multiplier=kwargs["multipliers"].get(symbol),
                                 facts=None if facts is None else [f for f in facts if f["symbol"] == symbol],
                                 buy_approved=symbol in kwargs["approved_buy"])


def direct_series(kwargs):
    sessions = sorted(kwargs["calendar"]["sessions"])
    return {symbol: rules.build_series(item["adjusted"], sessions, kwargs["evaluation_session"])
            for symbol, item in kwargs["bars"].items() if item["status"] == "OK" and not item["split_suspects"]}


def direct_shocks(kwargs):
    series = direct_series(kwargs)
    sessions = sorted(set(kwargs["research"]["sessions"]) | {kwargs["evaluation_session"]})
    accepted = {symbol: decide_module.card_accepted_on(kwargs["checks"][symbol])
                for symbol in sorted(set(kwargs["holdings"]) | set(kwargs["members"]))}
    by_symbol = {symbol: rules.rrec1(benchmark=series.get("SOXX"), candidate=series.get(symbol),
                                     evaluation_session=kwargs["evaluation_session"], ev3_user_dates=kwargs["ev3"],
                                     thesis_damage=kwargs["research"]["damage"], candidate_symbol=symbol,
                                     research_sessions=sessions,
                                     rg2_series=series.get(rules.rg2_benchmark(kwargs["sectors"].get(symbol))),
                                     card_accepted_on=accepted[symbol]) for symbol in accepted}
    portfolio = rules.rrec1(benchmark=series.get("SOXX"), candidate=None,
                            evaluation_session=kwargs["evaluation_session"], ev3_user_dates=kwargs["ev3"],
                            thesis_damage=kwargs["research"]["damage"], research_sessions=sessions,
                            card_accepted_on=decide_module.portfolio_accepted_on(accepted, kwargs["holdings"]))
    return by_symbol, portfolio


def direct_row(kwargs, symbol, shock):
    """buy_requirements with decide-like (not placeholder) arguments: cells 4 and 5 must not depend on them."""
    return tickets_module.buy_requirements(
        symbol=symbol, held=symbol in kwargs["holdings"], s7={"fresh": True, "e": 1.2}, nominal={"n": 1.2, "status": "OK"},
        peaks={}, earnings=None, calendar_sessions=sorted(CAL["sessions"]), buy_session=None, evaluation_session=EVAL,
        generated_at=None, cash=Decimal("1000"), close=Decimal("100"), check=kwargs["checks"][symbol],
        evidence={"basis_met": True, "composition": "TEST_ONLY"}, watch_status="수락",
        m6=rules.m6_listed(symbol, kwargs["m6_docs"]), shock=shock, research_block=None)


def values_document(shock="open", **over):
    document = ic.compute(**compute_kwargs(shock, **over))
    return {**document, "source": "TEST_ONLY", "rules_sha256": "0" * 64, "t1_isolated": []}


def trimmed(triggers):
    return [{key: trigger.get(key) for key in ("id", "group", "name", "side", "state", "previous_state", "new",
                                               "source")}
            for trigger in triggers]


def states(document, symbol):
    return {trigger["id"]: trigger["state"] for trigger in document["symbols"][symbol]["triggers"]}


class ComputeFidelityTests(unittest.TestCase):
    def test_triggers_and_groups_are_evaluate_symbol_results(self):
        kwargs = compute_kwargs()
        document = ic.compute(**copy.deepcopy(kwargs))
        for symbol in sorted(set(HOLDINGS) | set(MEMBERS)):
            direct = direct_symbol(kwargs, symbol)
            mine = document["symbols"][symbol]
            self.assertEqual(mine["triggers"], trimmed(direct["triggers"]), symbol)
            self.assertEqual(mine["groups"], {group: item["state"] for group, item in direct["groups"].items()}, symbol)
            self.assertEqual((mine["status"], mine["reasons"]), (direct["status"], direct["reasons"]), symbol)
            self.assertEqual(mine["indicators"], direct["indicators"], symbol)
            self.assertEqual(mine["margins"], direct.get("margins"), symbol)

    def test_the_fixture_shows_each_price_pattern(self):
        document = ic.compute(**compute_kwargs())
        self.assertEqual(states(document, "BE")["BE5"], "hit")       # new-high breakout held (card alias)
        self.assertNotIn("C5+", states(document, "BE"))               # replaced by the card definition
        self.assertEqual(document["symbols"]["BE"]["replaced"], {"C5+": "BE5", "C7-": "BE9"})
        self.assertEqual(states(document, "FB")["C4-"], "hit")       # false breakout
        self.assertEqual(states(document, "PR")["C6+"], "hit")       # pullback rebound
        self.assertEqual(states(document, "SP")["C8+"], "review")    # 5-session spike (card c8 five_day)
        self.assertEqual(document["symbols"]["SP"]["c8"], {"one_day": 0.10, "five_day": 0.15})

    def test_shock_and_buy_cells_are_rrec1_and_buy_requirements_results(self):
        for case in ("open", "closed", "unk"):
            kwargs = compute_kwargs(case)
            document = ic.compute(**copy.deepcopy(kwargs))
            by_symbol, portfolio = direct_shocks(kwargs)
            mine = document["shock"]["portfolio"]
            self.assertEqual((mine["status"], mine["open"], mine["rg"], mine["event"], mine["reasons"]),
                             (portfolio["status"], portfolio["open"], portfolio["rg"], portfolio["event"],
                              portfolio["reasons"]), case)
            for symbol, item in by_symbol.items():
                self.assertEqual(document["shock"]["by_symbol"][symbol],
                                 {"status": item["status"], "open": item["open"], "rg": item["rg"]}, (case, symbol))
                row = direct_row(kwargs, symbol, item)
                self.assertEqual(document["buy_cells"][symbol], [row["c"][3], row["c"][4]], (case, symbol))
                self.assertEqual(document["m6"][symbol], row["c"][3]["s"])
        self.assertTrue(ic.compute(**compute_kwargs("open"))["shock"]["portfolio"]["open"])
        self.assertIs(ic.compute(**compute_kwargs("closed"))["shock"]["portfolio"]["open"], False)
        self.assertEqual(ic.compute(**compute_kwargs("unk"))["shock"]["portfolio"]["status"], "unk")
        self.assertEqual(ic.compute(**compute_kwargs("unk"))["buy_cells"]["BE"][1]["s"], "unk")

    def test_research_sessions_add_the_evaluation_session(self):
        kwargs = compute_kwargs("open", research={"sessions": [DAYS[-3]], "damage": []})
        document = ic.compute(**copy.deepcopy(kwargs))
        _by_symbol, portfolio = direct_shocks(kwargs)
        self.assertEqual(document["shock"]["portfolio"]["rg"], portfolio["rg"])
        self.assertTrue(document["assumed_today_record"])
        self.assertEqual(document["facts_scope"], "prior_records")


class MissingDataTests(unittest.TestCase):
    def test_missing_and_split_symbols_are_unknown_and_others_unaffected(self):
        document = ic.compute(**compute_kwargs())
        for symbol, reason in (("MISS", "BARS_MISSING"), ("SPLT", "SPLIT_SUSPECTED:SPLT:" + EVAL)):
            item = document["symbols"][symbol]
            self.assertEqual(item["status"], "UNK")
            self.assertIn(reason, item["reasons"])
            for trigger in item["triggers"]:
                if trigger["state"] in ("info",) or trigger["id"] == "NOCARD":
                    continue
                self.assertEqual(trigger["state"], "unk", (symbol, trigger["id"]))
            self.assertIsNone(item["indicators"])
        self.assertEqual(document["symbols"]["BE"]["status"], "OK")
        self.assertEqual(states(document, "BE")["BE5"], "hit")
        self.assertIn(("NOCARD", "review"), [(t["id"], t["state"]) for t in document["symbols"]["HN"]["triggers"]])


class StateLinesTests(unittest.TestCase):
    def test_fixed_shape_of_a_small_input(self):
        symbols = {"ZZ": {"triggers": [{"id": "C1-", "group": "overheat", "state": "none"},
                                       {"id": "C7-", "group": "good_news_drop", "state": "hit"},
                                       {"id": "NOCARD", "group": None, "state": "review"}]},
                   "AA": {"triggers": [{"id": "C3-", "group": "trend_break", "state": "hit"},
                                       {"id": "C1+", "group": "oversold", "state": "unk"},
                                       {"id": "S2", "group": "trend_break", "state": "hit"}]}}
        shock = {"portfolio": {"open": True, "rg": {"RG1": "no", "RG2": "ok", "RG3": "unk", "RG4": "ok"}},
                 "by_symbol": {"ZZ": {"open": None, "rg": {}}, "AA": {"open": False, "rg": {"RG1": "no"}}}}
        cells = {"ZZ": [{"s": "no", "t": ""}, {"s": "unk", "t": ""}], "AA": [{"s": "ok", "t": ""}, {"s": "ok", "t": ""}]}
        excluded = {"groups": list(ic.EXCLUDED_GROUPS), "ids": ["NOCARD", "S2"]}
        text = ic.state_lines(symbols, shock, cells, {"ZZ": "no", "AA": "ok"}, excluded)
        self.assertEqual(text, "AA|C1+:unk,C3-:hit\n"
                               "ZZ|C1-:none\n"
                               "RREC|open:true,RG1:no,RG2:ok,RG3:unk,RG4:ok\n"
                               "RREC:AA|open:false,RG1:no,RG2:na,RG3:na,RG4:na\n"
                               "RREC:ZZ|open:unk,RG1:na,RG2:na,RG3:na,RG4:na\n"
                               "BUY:AA|4:ok,5:ok\n"
                               "BUY:ZZ|4:no,5:unk\n"
                               "M6|AA:ok,ZZ:no\n")

    def test_order_hash_repeatability_and_exclusions(self):
        first = ic.compute(**compute_kwargs())
        second = ic.compute(**compute_kwargs())
        text = first["state_lines"]
        self.assertEqual(text, second["state_lines"])
        self.assertEqual(first["state_lines_sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertTrue(text.endswith("\n"))
        lines = text.splitlines()
        codes = sorted(set(HOLDINGS) | set(MEMBERS))
        self.assertEqual([line.split("|")[0] for line in lines[:len(codes)]], codes)
        self.assertTrue(lines[len(codes)].startswith("RREC|open:"))
        self.assertEqual([line.split("|")[0] for line in lines[len(codes) + 1:2 * len(codes) + 1]],
                         [f"RREC:{code}" for code in codes])
        self.assertEqual([line.split("|")[0] for line in lines[2 * len(codes) + 1:3 * len(codes) + 1]],
                         [f"BUY:{code}" for code in codes])
        self.assertTrue(lines[-1].startswith("M6|"))
        self.assertEqual(len(lines), 3 * len(codes) + 2)
        for forbidden in ("C7-:", "C7+:", "BE9:", "BE8:", "NOCARD:"):
            self.assertNotIn(forbidden, text)
        self.assertIn("BE5:hit", text)


class OutputContractTests(unittest.TestCase):
    def test_excluded_groups_are_the_compare_research_groups(self):
        self.assertEqual(set(ic.EXCLUDED_GROUPS), set(compare_module.RESEARCH_GROUPS))
        document = ic.compute(**compute_kwargs())
        self.assertEqual(document["excluded"]["ids"][0], "NOCARD")
        self.assertEqual(set(document["excluded"]["ids"]), {"NOCARD"} | set(compare_module.LLM_ONLY_IDS))

    def test_no_quantity_in_the_output(self):
        with tempfile.TemporaryDirectory() as root:
            repo = make_repo(Path(root))
            code, text = run_cli(repo, ["values", "--as-of", AS_OF, "--repo", str(repo)])
        self.assertEqual(code, 0, text)
        self.assertNotIn(str(HELD_QUANTITY), text)
        document = json.loads(text)
        self.assertEqual(document["schema"], ic.SCHEMA)
        self.assertEqual(sorted(document["symbols"]), ["BE", "FB", "HN", "PR"])

    def test_source_contract(self):
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertTrue(text.isascii())
        for forbidden in ("evaluate_session(", "write_json", "bridge", "kiwoom_query"):
            self.assertNotIn(forbidden, text)
        data = SCRIPT.read_bytes()
        self.assertNotIn(b"\r", data.replace(b"\r\n", b""))
        if b"\r\n" in data:
            self.assertEqual(data.count(b"\n"), data.count(b"\r\n"))


# ---------------------------------------------------------------------------------------------
# A temporary repository for the values command
# ---------------------------------------------------------------------------------------------

def make_repo(root: Path, *, t1="ok", snapshot=True, isolated=None, corporate=None) -> Path:
    repo = root / "repo"
    day = AS_OF
    out = repo / "workspace/outputs/auto-core" / day
    out.mkdir(parents=True)
    if t1 is not None:
        result = {"status": "FAIL" if t1 == "fail" else "OK"}
        if isolated:
            result["steps"] = {"bars": {"isolated": [{"symbol": code, "reason": "TEST_ONLY"} for code in isolated]}}
        (out / "result.json").write_text(json.dumps(result), encoding="utf-8")
    if snapshot:
        (out / "kiwoom_broker_snapshot.shadow.json").write_text(json.dumps(
            {"holdings": [{"ticker": "BE", "held_quantity": HELD_QUANTITY},
                          {"ticker": "HN", "held_quantity": HELD_QUANTITY}]}), encoding="utf-8")
    policy = repo / "stock-strategy-system/alert_policy.json"
    policy.parent.mkdir(parents=True)
    policy.write_text(json.dumps({"portfolio_exposure_policy": {"nominal_multipliers": {"BE": 1}}}), encoding="utf-8")
    docs = repo / "docs/claude"
    docs.mkdir(parents=True)
    (docs / "watchlist-registry.json").write_text(json.dumps(
        {"members": [{"code": "FB", "cardStatus": "TEST_ONLY", "sector": None},
                     {"code": "PR", "cardStatus": "TEST_ONLY", "sector": None}]}), encoding="utf-8")
    (docs / M6_DOCS[0][0]).write_text(M6_DOCS[0][1], encoding="utf-8")
    closes = repo / "workspace/outputs/regular-session-closes"
    (closes / "pages").mkdir(parents=True)
    if corporate is not None:
        (closes / "corporate-actions.json").write_text(json.dumps(corporate), encoding="utf-8")
    return repo


class FakeLoader:
    """Stands in for auto_core_bars.load_symbol and records its arguments."""

    def __init__(self):
        self.calls = []
        self.data = scenario_bars("open")

    def __call__(self, symbol, *, pages_root, calendar, corporate_actions, evaluation_session, exchange="NASDAQ"):
        self.calls.append({"symbol": symbol, "pages_root": pages_root, "corporate_actions": corporate_actions,
                           "evaluation_session": evaluation_session, "exchange": exchange})
        return copy.deepcopy(self.data.get(symbol) or helpers.missing_bars(symbol))


def run_cli(repo, argv, *, loader=None, calendar_loader=lambda now: CAL):
    loader = loader or FakeLoader()
    original = bars_module.load_symbol
    bars_module.load_symbol = loader
    try:
        out, err = io.StringIO(), io.StringIO()
        args = ic.parser().parse_args(argv)
        code = ic.run_values(args, out=out, err=err, calendar_loader=calendar_loader,
                             committed_check=lambda path, repo_path: (True, None))
    finally:
        bars_module.load_symbol = original
    return code, out.getvalue()


class ValuesCommandTests(unittest.TestCase):
    def fail_reason(self, code, text):
        self.assertEqual(code, ic.EXIT_FAIL, text)
        self.assertTrue(text.startswith('{"status":"FAIL","reasons":['), text)
        document = json.loads(text)
        self.assertEqual(document["status"], "FAIL")
        return document["reasons"][0]

    def test_isolated_watch_symbol_is_unknown(self):
        with tempfile.TemporaryDirectory() as root:
            repo = make_repo(Path(root), isolated=["FB"])
            code, text = run_cli(repo, ["values", "--as-of", AS_OF, "--repo", str(repo)])
        self.assertEqual(code, 0, text)
        document = json.loads(text)
        self.assertEqual(document["t1_isolated"], ["FB"])
        self.assertEqual(document["symbols"]["FB"]["status"], "UNK")
        self.assertIn("BARS_ISOLATED", document["symbols"]["FB"]["reasons"])
        self.assertEqual(document["symbols"]["PR"]["status"], "OK")
        self.assertEqual(document["symbols"]["BE"]["status"], "OK")
        self.assertEqual(document["evaluation_session"], EVAL)
        self.assertEqual(document["source"], "repo")

    def test_t1_result_missing_fail_and_invalid_isolation(self):
        with tempfile.TemporaryDirectory() as root:
            repo = make_repo(Path(root), t1=None)
            self.assertEqual(self.fail_reason(*run_cli(repo, ["values", "--as-of", AS_OF, "--repo", str(repo)])),
                             "T1_RESULT_MISSING")
        with tempfile.TemporaryDirectory() as root:
            repo = make_repo(Path(root), t1="fail")
            self.assertEqual(self.fail_reason(*run_cli(repo, ["values", "--as-of", AS_OF, "--repo", str(repo)])),
                             "T1_NOT_OK")
        with tempfile.TemporaryDirectory() as root:
            repo = make_repo(Path(root), isolated=["BE"])
            self.assertEqual(self.fail_reason(*run_cli(repo, ["values", "--as-of", AS_OF, "--repo", str(repo)])),
                             "T1_BARS_ISOLATED_INVALID")

    def test_snapshot_missing_and_calendar_missing_fail(self):
        with tempfile.TemporaryDirectory() as root:
            repo = make_repo(Path(root), snapshot=False)
            self.assertEqual(self.fail_reason(*run_cli(repo, ["values", "--as-of", AS_OF, "--repo", str(repo)])),
                             "BROKER_SNAPSHOT_MISSING")
        original = close_history.load_production_snapshot
        close_history.load_production_snapshot = lambda now: (None, "TEST_ONLY_REASON")
        try:
            with tempfile.TemporaryDirectory() as root:
                repo = make_repo(Path(root))
                reason = self.fail_reason(*run_cli(repo, ["values", "--as-of", AS_OF, "--repo", str(repo)],
                                                   calendar_loader=None))
        finally:
            close_history.load_production_snapshot = original
        self.assertEqual(reason, "SESSION_CALENDAR_UNAVAILABLE:TEST_ONLY_REASON")

    def test_split_record_reaches_load_symbol(self):
        split_day = DAYS[50]
        action = {"symbol": "FB", "action_type": "SPLIT", "effective_session": split_day, "new_shares": 2,
                  "old_shares": 1,
                  "official_source": {"issuer": "TestIssuer", "url": "https://issuer.example/split",
                                      "published_date": "2020-01-01"},
                  "kiwoom_crosscheck": {"api_id": "usa06012", "adjusted": "1", "dt": split_day.replace("-", ""),
                                        "upd_stkpc_tp": "3231", "upd_rt": "-50.00000"},
                  "recorded_by": "cowork", "recorded_at": "2026-10-02"}
        corporate = {"schema_version": "corporate-actions-1.0", "artifact_type": "CORPORATE_ACTIONS",
                     "actions": [action]}
        loader = FakeLoader()
        with tempfile.TemporaryDirectory() as root:
            repo = make_repo(Path(root), corporate=corporate)
            code, text = run_cli(repo, ["values", "--as-of", AS_OF, "--repo", str(repo)], loader=loader)
            closes_root = repo / "workspace/outputs/regular-session-closes"
            expected = review_module.load_corporate_actions(closes_root, sorted(CAL["sessions"]))
        self.assertEqual(code, 0, text)
        self.assertEqual(expected["status"], "OK", expected["errors"])
        self.assertEqual(sorted(call["symbol"] for call in loader.calls), ["BE", "FB", "HN", "PR", "SOXX"])
        for call in loader.calls:
            self.assertEqual(call["corporate_actions"], expected)
            self.assertEqual(call["evaluation_session"], EVAL)
            self.assertEqual(call["pages_root"], closes_root / "pages")
            self.assertEqual(call["exchange"], "NASDAQ")

    def test_series_json_entry(self):
        with tempfile.TemporaryDirectory() as root:
            repo = make_repo(Path(root), snapshot=False, t1=None)
            data = scenario_bars("open")
            series = {"evaluation_session": EVAL, "holdings": ["BE"],
                      "bars": {code: {"sessions": {day: {key: (None if bar[key] is None else float(bar[key]))
                                                         for key in ("close", "high", "low", "volume")}
                                                   for day, bar in data[code]["raw"]["sessions"].items()}}
                               for code in ("BE", "FB", "SOXX")}}
            path = Path(root) / "series.json"
            path.write_text(json.dumps(series), encoding="utf-8")
            code, text = run_cli(repo, ["values", "--as-of", AS_OF, "--repo", str(repo), "--series-json", str(path)])
            compact_code, compact_text = run_cli(repo, ["values", "--as-of", AS_OF, "--repo", str(repo),
                                                        "--series-json", str(path), "--compact"])
        self.assertEqual(code, 0, text)
        document = json.loads(text)
        self.assertEqual((document["source"], document["t1_isolated"]), ("series-json", []))
        self.assertEqual(states(document, "FB")["C4-"], "hit")
        self.assertEqual(document["symbols"]["PR"]["status"], "UNK")  # not in the file
        self.assertEqual(compact_code, 0)
        self.assertEqual(sorted(json.loads(compact_text)), ["state_lines", "state_lines_sha256", "status", "symbols"])


# ---------------------------------------------------------------------------------------------
# apply
# ---------------------------------------------------------------------------------------------

def write_values(folder: Path, document) -> tuple[Path, str]:
    path = folder / "values.json"
    raw = ic.render(document).encode("utf-8")
    path.write_bytes(raw)
    return path, hashlib.sha256(raw).hexdigest()


def basic_run():
    return {
        "date": AS_OF, "basis": f"{EVAL} TEST_ONLY", "status": [{"label": "점검 상태", "value": "정상"}],
        "triggers": [
            {"code": "BE", "items": [{"id": "C5+·BE5", "state": "none", "note": "TEST_ONLY"},
                                     {"id": "BE2·BE3", "state": "wait"}, {"id": "S2", "state": "hit"},
                                     {"id": "BE8", "state": "info"}, {"id": "C5+·BE8", "state": "none"},
                                     {"id": "C1-", "state": "hit"}, {"id": "XX9", "state": "hit"}]},
            {"code": ACCOUNT, "items": [{"id": "RREC", "state": "none"}]},
        ],
        "buyReq": {"rows": []},
        "shock": {"open": False, "rg": {"rg1": True, "rg2": True, "rg3": True, "rg4": True}},
    }


def run_apply(folder: Path, run, values_path, sha, *, out_name="out.json"):
    run_path = folder / "run.json"
    if not run_path.exists():
        run_path.write_text(json.dumps(run, ensure_ascii=False), encoding="utf-8")
    out_path = folder / out_name
    out, err = io.StringIO(), io.StringIO()
    args = ic.parser().parse_args(["apply", "--run-doc", str(run_path), "--values", str(values_path),
                                   "--sha256", sha, "--out", str(out_path)])
    code = ic.run_apply(args, out=out, err=err)
    return code, out.getvalue(), run_path, out_path


class ApplyBasicTests(unittest.TestCase):
    def test_file_hash_mismatch_writes_nothing(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            values_path, _sha = write_values(folder, values_document())
            code, _out, _run, out_path = run_apply(folder, basic_run(), values_path, "0" * 64)
            self.assertEqual(code, ic.EXIT_APPLY_REFUSED)
            self.assertFalse(out_path.exists())

    def test_state_lines_hash_mismatch_is_refused(self):
        document = values_document()
        document["state_lines_sha256"] = "0" * 64
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            values_path, sha = write_values(folder, document)
            code, _out, _run, out_path = run_apply(folder, basic_run(), values_path, sha)
            self.assertEqual(code, ic.EXIT_APPLY_REFUSED)
            self.assertFalse(out_path.exists())

    def test_not_ok_values_and_out_equal_to_in_are_refused(self):
        document = values_document()
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            values_path, sha = write_values(folder, {**document, "status": "FAIL"})
            self.assertEqual(run_apply(folder, basic_run(), values_path, sha)[0], ic.EXIT_APPLY_REFUSED)
            values_path, sha = write_values(folder, document)
            before = (folder / "run.json").read_bytes()
            code, _out, run_path, _out_path = run_apply(folder, basic_run(), values_path, sha, out_name="run.json")
            self.assertEqual(code, ic.EXIT_APPLY_REFUSED)
            self.assertEqual(run_path.read_bytes(), before)

    def test_states_aliases_kept_and_missing(self):
        document = values_document()
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            values_path, sha = write_values(folder, document)
            code, line, run_path, out_path = run_apply(folder, basic_run(), values_path, sha)
            self.assertEqual(code, 0, line)
            changed = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(run_path.read_bytes(), json.dumps(basic_run(), ensure_ascii=False).encode("utf-8"))
        items = {item["id"]: item for item in changed["triggers"][0]["items"]}
        expected_c1 = ic.STATE_MAP[states(document, "BE")["C1-"]]
        self.assertEqual(items["C5+·BE5"], {"id": "C5+·BE5", "state": "hit", "note": "TEST_ONLY"})  # via replaced
        self.assertEqual(items["C5+·BE8"]["state"], "hit")       # the information alias is ignored
        self.assertEqual(items["BE8"]["state"], "info")          # only information aliases: untouched
        self.assertEqual(items["BE2·BE3"]["state"], "wait")      # LLM-only ids: untouched
        self.assertEqual(items["S2"]["state"], "hit")
        self.assertEqual(items["XX9"]["state"], "hit")           # unknown id: untouched
        self.assertEqual(items["C1-"]["state"], expected_c1)
        _changed, counts = ic.apply_values(basic_run(), document)
        self.assertIn("BE:BE2·BE3", counts["kept"])
        self.assertIn("BE:S2", counts["kept"])
        self.assertIn("BE:XX9", counts["kept"])
        self.assertNotIn("BE:BE8", counts["kept"])
        self.assertIn("FB:C4-", counts["missing"])               # hit in values, no FB block in the run document
        self.assertIn("PR:C6+", counts["missing"])
        core_rg = document["shock"]["portfolio"]["rg"]
        gate_changes = sum(core_rg[gate] != "ok" for gate in ("RG2", "RG3", "RG4"))  # run document has true
        # 2 BE aliases, C1- if it differs, shock open, rg1 (open event: RG1 no), account RREC, rg2..rg4 not ok
        self.assertEqual(counts["changed"], 2 + (expected_c1 != "hit") + 3 + gate_changes)
        self.assertTrue(line.startswith(f"APPLIED changed {counts['changed']} same {counts['same']} "
                                        f"added {counts['added']} "
                                        f"kept {len(counts['kept'])} missing {len(counts['missing'])}"))

    def test_bare_common_id_resolves_through_the_card_alias(self):
        run = basic_run()
        run["triggers"][0]["items"] = [{"id": "C5+", "state": "none"}]
        changed, counts = ic.apply_values(run, values_document())
        self.assertEqual(changed["triggers"][0]["items"][0]["state"], "hit")
        self.assertNotIn("BE:BE5", counts["missing"])


class ApplyOfficialFactTests(unittest.TestCase):
    def test_official_fact_items_are_left_byte_for_byte(self):
        document = values_document()
        self.assertEqual(states(document, "FB")["C7-"], "none")
        run = basic_run()
        run["triggers"].append({"code": "FB", "items": [{"id": "C7-", "state": "hit", "note": "공식 사실 TEST_ONLY"},
                                                        {"id": "C7+·BE9", "state": "hit"},
                                                        {"id": "C4-", "state": "none"}]})
        run["triggers"][0]["items"].append({"id": "C7-", "state": "hit"})
        changed, counts = ic.apply_values(run, document)
        self.assertEqual(json.dumps(changed["triggers"][2]["items"][:2], ensure_ascii=False),
                         json.dumps(run["triggers"][2]["items"][:2], ensure_ascii=False))
        self.assertEqual(changed["triggers"][2]["items"][2]["state"], "hit")
        self.assertEqual([item for item in changed["triggers"][0]["items"] if item["id"] == "C7-"],
                         [{"id": "C7-", "state": "hit"}])
        for label in ("FB:C7-", "FB:C7+·BE9", "BE:C7-"):
            self.assertIn(label, counts["kept"])
        self.assertNotIn("C7-", ic.state_lines(document["symbols"], document["shock"], document["buy_cells"],
                                               document["m6"], document["excluded"]))


# ---------------------------------------------------------------------------------------------
# ic-corecalc5: core hit / review / pending triggers missing from the run document are added
# ---------------------------------------------------------------------------------------------

ADDED_LABEL = "코어 계산 추가"
ADDED_KEYS = {"id", "label", "name", "note", "state"}


def wanted(document, code, present=()):
    """Core triggers apply adds to an empty block of `code`: hit/review/pending, not excluded, not present."""
    return [trigger for trigger in document["symbols"][code]["triggers"]
            if not ic._excluded_trigger(trigger, document["excluded"])
            and trigger["state"] in ("hit", "review", "pending") and trigger["id"] not in present]


def core_trigger(document, code, rule_id):
    return next(trigger for trigger in document["symbols"][code]["triggers"] if trigger["id"] == rule_id)


def added_items(block):
    return [item for item in block.get("items") or [] if isinstance(item, dict) and item.get("label") == ADDED_LABEL]


def fb_run_with_all_but_c4(document):
    """Account block plus an FB block that already lists every other FB trigger apply would add."""
    others = [trigger["id"] for trigger in wanted(document, "FB") if trigger["id"] != "C4-"]
    return {"date": AS_OF, "basis": f"{EVAL} TEST_ONLY", "status": [{"label": "점검 상태", "value": "정상"}],
            "triggers": [{"code": "FB", "quiet": "조용함 TEST_ONLY",
                          "items": [{"id": rule_id, "state": "none"} for rule_id in others]},
                         {"code": ACCOUNT, "items": [{"id": "RREC", "state": "none"}]}],
            "buyReq": {"rows": []},
            "shock": {"open": False, "rg": {"rg1": True, "rg2": True, "rg3": True, "rg4": True}}}


class ApplyAddTests(unittest.TestCase):
    def test_missing_core_hit_is_appended_with_five_keys(self):
        kwargs = compute_kwargs()
        document = values_document()
        trigger = core_trigger(document, "FB", "C4-")
        self.assertEqual(trigger["state"], "hit")
        direct = next(item for item in direct_symbol(kwargs, "FB")["triggers"] if item["id"] == "C4-")
        self.assertEqual(trigger["name"], direct["name"])
        self.assertEqual(trigger["name"], rules.GROUP_NAMES[trigger["group"]])
        run = fb_run_with_all_but_c4(document)
        changed, counts = ic.apply_values(run, document)
        block = changed["triggers"][0]
        self.assertEqual(counts["added"], 1)
        self.assertEqual(block["items"][-1], {"id": "C4-", "label": ADDED_LABEL, "name": direct["name"], "note": "",
                                              "state": "hit"})
        self.assertEqual(set(block["items"][-1]), ADDED_KEYS)
        self.assertEqual(len(block["items"]), len(run["triggers"][0]["items"]) + 1)
        self.assertNotIn("FB:C4-", counts["missing"])
        self.assertEqual(len(run["triggers"][0]["items"]), len(block["items"]) - 1)  # the input is not changed
        self.assertEqual(block["quiet"].encode("utf-8"), "조용함 TEST_ONLY".encode("utf-8"))
        self.assertEqual(set(block), {"code", "quiet", "items"})
        self.assertEqual(set(changed), set(run))

    def test_pending_is_added_as_near_and_review_as_hit(self):
        document = copy.deepcopy(values_document())
        pending = next(trigger for trigger in document["symbols"]["FB"]["triggers"]
                       if trigger["state"] == "none" and not ic._excluded_trigger(trigger, document["excluded"]))
        pending["state"] = "pending"
        self.assertEqual(core_trigger(document, "SP", "C8+")["state"], "review")
        run = basic_run()
        run["triggers"] += [{"code": "FB", "items": []}, {"code": "SP", "items": []}]
        changed, counts = ic.apply_values(run, document)
        fb = {item["id"]: item for item in changed["triggers"][2]["items"]}
        sp = {item["id"]: item for item in changed["triggers"][3]["items"]}
        self.assertEqual(fb[pending["id"]], {"id": pending["id"], "label": ADDED_LABEL,
                                             "name": pending["name"] or pending["id"], "note": "", "state": "near"})
        self.assertEqual(fb["C4-"]["state"], "hit")
        self.assertEqual(sp["C8+"]["state"], "hit")
        self.assertEqual(sp["C8+"]["label"], ADDED_LABEL)
        self.assertEqual([item["id"] for item in changed["triggers"][2]["items"]],
                         [trigger["id"] for trigger in wanted(document, "FB")])
        self.assertEqual([item["id"] for item in changed["triggers"][3]["items"]],
                         [trigger["id"] for trigger in wanted(document, "SP")])
        for code in ("FB", "SP"):
            self.assertFalse([label for label in counts["missing"] if label.startswith(f"{code}:")])
        self.assertEqual(counts["added"], sum(len(added_items(block)) for block in changed["triggers"]))

    def test_name_falls_back_to_the_id(self):
        document = copy.deepcopy(values_document())
        core_trigger(document, "FB", "C4-")["name"] = None
        run = fb_run_with_all_but_c4(document)
        changed, _counts = ic.apply_values(run, document)
        self.assertEqual(changed["triggers"][0]["items"][-1]["name"], "C4-")

    def test_no_block_or_no_items_list_stays_missing(self):
        document = values_document()
        run = basic_run()
        changed, counts = ic.apply_values(run, document)
        self.assertIn("FB:C4-", counts["missing"])                 # no FB block: none is created
        self.assertEqual([block["code"] for block in changed["triggers"]], [block["code"] for block in run["triggers"]])
        for items in ("TEST_ONLY", None, {"id": "C4-"}):
            run = basic_run()
            run["triggers"].append({"code": "FB", "items": items})
            changed, counts = ic.apply_values(run, document)
            self.assertIn("FB:C4-", counts["missing"], items)
            self.assertEqual(changed["triggers"][2], {"code": "FB", "items": items})
        run = basic_run()
        run["triggers"].append({"code": "FB", "quiet": "TEST_ONLY"})
        changed, counts = ic.apply_values(run, document)
        self.assertIn("FB:C4-", counts["missing"])
        self.assertEqual(changed["triggers"][2], {"code": "FB", "quiet": "TEST_ONLY"})  # no items key is created

    def test_first_block_only_and_no_duplicates(self):
        document = values_document()
        run = basic_run()
        run["triggers"] += [{"code": "FB", "items": []}, {"code": "FB", "items": [{"id": "XX1", "state": "none"}]}]
        changed, counts = ic.apply_values(run, document)
        first, second = changed["triggers"][2], changed["triggers"][3]
        self.assertEqual([item["id"] for item in first["items"]], [trigger["id"] for trigger in wanted(document, "FB")])
        self.assertEqual(second, {"code": "FB", "items": [{"id": "XX1", "state": "none"}]})
        ids = [item["id"] for item in first["items"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertNotIn("FB:C4-", counts["missing"])
        # A first block without an items list keeps it missing even when a later block has one.
        run = basic_run()
        run["triggers"] += [{"code": "FB", "items": "TEST_ONLY"}, {"code": "FB", "items": []}]
        changed, counts = ic.apply_values(run, document)
        self.assertIn("FB:C4-", counts["missing"])
        self.assertEqual(changed["triggers"][3], {"code": "FB", "items": []})

    def test_excluded_groups_ids_and_ungrouped_triggers_are_not_added(self):
        document = copy.deepcopy(values_document())
        for trigger in document["symbols"]["FB"]["triggers"]:
            if trigger["group"] in ic.EXCLUDED_GROUPS:
                trigger["state"] = "hit"
        extra = {"group": "trend_break", "name": "TEST_ONLY", "side": "-", "state": "hit", "previous_state": "none",
                 "new": True, "source": "card"}
        document["symbols"]["FB"]["triggers"] += [{**extra, "id": "S2"}, {**extra, "id": "BE2"},
                                                  {**extra, "id": "ZZ1", "group": None}]
        self.assertIn(("NOCARD", "review"), [(t["id"], t["state"]) for t in document["symbols"]["HN"]["triggers"]])
        self.assertTrue([t for t in document["symbols"]["FB"]["triggers"] if t["group"] in ic.EXCLUDED_GROUPS])
        run = basic_run()
        run["triggers"] += [{"code": "FB", "items": []}, {"code": "HN", "items": []}]
        changed, counts = ic.apply_values(run, document)
        fb_ids = [item["id"] for item in changed["triggers"][2]["items"]]
        for rule_id in ("C7-", "C7+", "S2", "BE2", "ZZ1"):
            self.assertNotIn(rule_id, fb_ids)
            self.assertNotIn(f"FB:{rule_id}", counts["missing"])
        self.assertIn("C4-", fb_ids)
        self.assertNotIn("NOCARD", [item["id"] for item in changed["triggers"][3]["items"]])
        self.assertNotIn("HN:NOCARD", counts["missing"])

    def test_aliases_and_replaced_ids_already_present_are_not_added(self):
        document = values_document()
        self.assertEqual(core_trigger(document, "BE", "BE5")["state"], "hit")
        for items in ([{"id": "C5+·BE5", "state": "none"}], [{"id": "C5+", "state": "none"}],
                      [{"id": "BE5", "state": "none"}]):
            run = basic_run()
            run["triggers"][0]["items"] = copy.deepcopy(items)
            changed, counts = ic.apply_values(run, document)
            block = changed["triggers"][0]["items"]
            self.assertEqual(block[0]["state"], "hit", items)
            self.assertNotIn("BE5", [item["id"] for item in added_items({"items": block})], items)
            self.assertNotIn("C5+", [item["id"] for item in added_items({"items": block})], items)
            self.assertNotIn("BE:BE5", counts["missing"], items)
            self.assertEqual([item["id"] for item in added_items({"items": block})],
                             [trigger["id"] for trigger in wanted(document, "BE", {"BE5"})], items)

    def test_quiet_string_is_left_byte_for_byte(self):
        document = values_document()
        run = fb_run_with_all_but_c4(document)
        run["triggers"][0]["quiet"] = "조용함 — 코어 hit 없음 TEST_ONLY"
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            values_path, sha = write_values(folder, document)
            code, line, _run_path, out_path = run_apply(folder, run, values_path, sha)
            self.assertEqual(code, 0, line)
            applied = json.loads(out_path.read_text(encoding="utf-8"))
        self.assertEqual(applied["triggers"][0]["quiet"].encode("utf-8"), run["triggers"][0]["quiet"].encode("utf-8"))
        self.assertEqual(applied["triggers"][0]["items"][-1]["label"], ADDED_LABEL)
        self.assertRegex(line, r"^APPLIED changed \d+ same \d+ added 1 kept \d+ missing \d+")


class SchemaAndLineTests(unittest.TestCase):
    def test_values_schema_and_trigger_names(self):
        document = values_document()
        self.assertEqual(ic.SCHEMA, "ic-core-values-1.2")
        self.assertEqual(document["schema"], "ic-core-values-1.2")
        for code, item in document["symbols"].items():
            for trigger in item["triggers"]:
                self.assertIn("name", trigger, (code, trigger["id"]))
        self.assertEqual(core_trigger(document, "HN", "NOCARD")["name"], "카드 없음")

    def test_apply_refuses_the_previous_schema(self):
        document = {**values_document(), "schema": "ic-core-values-1.1"}
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            values_path, sha = write_values(folder, document)
            code, line, _run_path, out_path = run_apply(folder, basic_run(), values_path, sha)
            self.assertEqual(code, ic.EXIT_APPLY_REFUSED, line)
            self.assertEqual(line, "")
            self.assertFalse(out_path.exists())

    def test_output_line_shape(self):
        document = values_document()
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            values_path, sha = write_values(folder, document)
            code, line, _run_path, _out_path = run_apply(folder, basic_run(), values_path, sha)
        self.assertEqual(code, 0, line)
        self.assertRegex(line, r"^APPLIED changed \d+ same \d+ added \d+ kept \d+ missing \d+( \[.*\])?\n$")
        _changed, counts = ic.apply_values(basic_run(), document)
        self.assertTrue(line.startswith(f"APPLIED changed {counts['changed']} same {counts['same']} "
                                        f"added {counts['added']} kept {len(counts['kept'])} "
                                        f"missing {len(counts['missing'])} "))
        self.assertEqual(json.loads(line.split(" ", 11)[11]), counts["missing"])


def buy_rows(codes, s4, s5):
    return [{"code": code, "c": [{"s": "ok", "t": "c1"}, {"s": "no", "t": "c2"}, {"s": "unk", "t": "c3"},
                                 {"s": s4, "t": "c4"}, {"s": s5, "t": "c5"}, {"s": "wait", "t": "c6"}]}
            for code in codes]


class ApplyShockAndBuyTests(unittest.TestCase):
    def test_price_gates_both_ways_and_fact_cells_towards_blocking(self):
        document = values_document("open")
        core = document["shock"]["portfolio"]
        self.assertTrue(core["open"])
        self.assertEqual(core["rg"]["RG1"], "no")
        run = basic_run()
        run["shock"] = {"open": False, "rg": {"rg1": True, "rg2": core["rg"]["RG2"] != "ok",
                                              "rg3": core["rg"]["RG3"] != "ok", "rg4": core["rg"]["RG4"] != "ok"},
                        "note": "TEST_ONLY"}
        run["buyReq"]["rows"] = buy_rows(["BE", "PR"], "no", "ok")
        run["buyReq"]["rows"][1]["c"][3]["s"] = "ok"
        changed, _counts = ic.apply_values(run, document)
        self.assertEqual(changed["shock"], {"open": True, "rg": {"rg1": False, "rg2": core["rg"]["RG2"] == "ok",
                                                                 "rg3": core["rg"]["RG3"] == "ok",
                                                                 "rg4": core["rg"]["RG4"] == "ok"},
                                            "note": "TEST_ONLY"})
        rows = {row["code"]: row["c"] for row in changed["buyReq"]["rows"]}
        self.assertEqual(rows["BE"][3], {**document["buy_cells"]["BE"][0]})
        self.assertEqual(rows["BE"][3]["s"], "ok")               # listed in the M6 document
        self.assertEqual(rows["PR"][3]["s"], "no")               # not listed: ok -> no
        self.assertIn(document["buy_cells"]["BE"][1]["s"], ("no", "unk"))
        self.assertEqual(rows["BE"][4], document["buy_cells"]["BE"][1])
        for code in ("BE", "PR"):
            original = {row["code"]: row["c"] for row in run["buyReq"]["rows"]}[code]
            self.assertEqual([rows[code][i] for i in (0, 1, 2, 5)], [original[i] for i in (0, 1, 2, 5)])
        account = changed["triggers"][1]["items"][0]
        self.assertEqual(account, {"id": "RREC", "state": "hit"})

    def test_new_damage_in_the_run_document_is_kept(self):
        document = values_document("closed")
        self.assertIs(document["shock"]["portfolio"]["open"], False)
        self.assertEqual(document["buy_cells"]["BE"][1]["s"], "ok")
        run = basic_run()
        run["shock"] = {"open": True, "rg": {"rg1": False, "rg2": True}}
        run["triggers"][1]["items"][0]["state"] = "hit"
        run["buyReq"]["rows"] = buy_rows(["BE"], "ok", "no")
        changed, counts = ic.apply_values(run, document)
        self.assertEqual(changed["shock"], {"open": True, "rg": {"rg1": False, "rg2": True}})
        self.assertEqual(changed["triggers"][1]["items"][0]["state"], "hit")
        self.assertEqual(changed["buyReq"]["rows"][0]["c"][4], {"s": "no", "t": "c5"})
        for label in ("shock.open", "shock.rg.rg1", f"{ACCOUNT}:RREC", "buyReq:BE:5"):
            self.assertIn(label, counts["kept"])
        self.assertIn("shock.rg.rg3", counts["missing"])
        self.assertIn("shock.rg.rg4", counts["missing"])
        self.assertNotIn("rg3", changed["shock"]["rg"])

    def test_no_shock_key_is_created_and_short_rows_are_missing(self):
        run = basic_run()
        del run["shock"]
        run["buyReq"]["rows"] = [{"code": "BE", "c": [{"s": "ok"}, {"s": "ok"}, {"s": "ok"}]}]
        changed, counts = ic.apply_values(run, values_document("open"))
        self.assertNotIn("shock", changed)
        self.assertIn("shock", counts["missing"])
        self.assertIn("buyReq:BE:c", counts["missing"])
        self.assertIn("buyReq:PR", counts["missing"])
        self.assertEqual(changed["buyReq"]["rows"][0]["c"], [{"s": "ok"}, {"s": "ok"}, {"s": "ok"}])

    def test_cell_without_t_gets_no_new_key(self):
        run = basic_run()
        run["buyReq"]["rows"] = [{"code": "BE", "c": [{"s": "ok"}, {"s": "ok"}, {"s": "ok"}, {"s": "no"},
                                                      {"s": "ok"}, {"s": "wait"}]}]
        changed, _counts = ic.apply_values(run, values_document("open"))
        cells = changed["buyReq"]["rows"][0]["c"]
        self.assertEqual(cells[3], {"s": "ok"})
        self.assertEqual(set(cells[4]), {"s"})


# ---------------------------------------------------------------------------------------------
# F5: the apply output does not break auto_core_compare.compare or its schema
# ---------------------------------------------------------------------------------------------

WRONG = {"hit": "none", "review": "none", "pending": "hit", "none": "hit", "unk": "hit"}


class CompareSafetyTests(unittest.TestCase):
    def decision(self, kwargs):
        by_symbol, portfolio = direct_shocks(kwargs)
        symbols = {symbol: direct_symbol(kwargs, symbol) for symbol in sorted(set(HOLDINGS) | set(MEMBERS))}
        return {
            "run_day_kst": AS_OF, "evaluation_session": EVAL, "symbols": symbols,
            "buy_requirements": [direct_row(kwargs, symbol, by_symbol[symbol]) for symbol in sorted(symbols)],
            "exposure": {}, "shock": {**portfolio, "by_symbol": {symbol: {"status": item["status"], "open": item["open"],
                                                                          "rg": item["rg"]}
                                                                 for symbol, item in by_symbol.items()}},
        }

    def wrong_run(self, document):
        blocks = []
        for code, item in sorted(document["symbols"].items()):
            items = [{"id": trigger["id"], "state": WRONG.get(trigger["state"], "hit")}
                     for trigger in item["triggers"] if not ic._excluded_trigger(trigger, document["excluded"])]
            items.append({"id": "C7-", "state": "none"})
            blocks.append({"code": code, "items": items})
        blocks.append({"code": ACCOUNT, "items": [{"id": "RREC", "state": "none"}]})
        rows = []
        for code, (cell4, cell5) in sorted(document["buy_cells"].items()):
            rows.append({"code": code, "c": [{"s": "ok", "t": ""}, {"s": "ok", "t": ""}, {"s": "ok", "t": ""},
                                             {"s": "no" if cell4["s"] == "ok" else "ok", "t": ""},
                                             {"s": "ok", "t": ""}, {"s": "wait", "t": ""}]})
        rg = document["shock"]["portfolio"]["rg"]
        return {"date": AS_OF, "basis": f"{EVAL} TEST_ONLY", "status": [{"label": "점검 상태", "value": "정상"}],
                "triggers": blocks, "buyReq": {"rows": rows},
                "shock": {"open": False, "rg": {"rg1": True, "rg2": rg.get("RG2") != "ok", "rg3": rg.get("RG3") != "ok",
                                                "rg4": rg.get("RG4") != "ok"}}}

    def test_compare_after_apply_is_same_and_schema_valid(self):
        for case in ("open", "unk"):
            kwargs = compute_kwargs(case)
            document = values_document(case)
            decision = self.decision(kwargs)
            run = self.wrong_run(document)
            with tempfile.TemporaryDirectory() as root:
                folder = Path(root)
                values_path, sha = write_values(folder, document)
                code, line, _run_path, out_path = run_apply(folder, run, values_path, sha)
                self.assertEqual(code, 0, line)
                applied = json.loads(out_path.read_text(encoding="utf-8"))
            registry = {code: entry for code, entry in registry_entries().items()}
            block = compare_module.compare(decision, applied, registry, True)
            self.assertEqual(block["status"], "COMPARED")
            self.assertFalse(block["llm_run"]["incomplete"])
            found = {item["item_key"]: item for item in block["items"]}
            checked = 0
            for symbol, result in decision["symbols"].items():
                for group in result["groups"]:
                    if group in ic.EXCLUDED_GROUPS:
                        continue
                    self.assertEqual(found[f"{symbol}:{group}"]["category"], "B1", (case, symbol, group))
                    checked += 1
            for row in decision["buy_requirements"]:
                for index in (4, 5):
                    self.assertEqual(found[f"buyReq:{row['code']}:{index}"]["category"], "B1", (case, row["code"], index))
                    checked += 1
            for key in [key for key in found if key.startswith("RREC:")]:
                self.assertEqual(found[key]["category"], "B1", (case, key))
                checked += 1
            self.assertGreater(checked, 20)
            if case == "open":
                self.assertIn("RREC:RG2", found)
            # The pre-apply run document differs (the test would catch a no-op apply).
            before = compare_module.compare(decision, run, registry, True)
            self.assertTrue(any(item["category"] != "B1" for item in before["items"]
                                if item["unit"] in ("trigger", "rrec1") and not item["item_key"].endswith(
                                    tuple(ic.EXCLUDED_GROUPS))))
            compare_document = {"schema_version": compare_module.COMPARE_SCHEMA_VERSION, "run_day_kst": AS_OF,
                                "evaluation_session": EVAL, **block, "streak": 0, "required": 5,
                                "explained_errors": []}
            self.assertEqual(validate_instance(compare_document, compare_module.COMPARE_SCHEMA), [])
            allowed = {"hit", "near", "none", "unk"}
            for after, original in zip(applied["triggers"], run["triggers"]):
                for item_after, item_before in zip(after["items"], original["items"]):
                    self.assertTrue(item_after["state"] in allowed or item_after["state"] == item_before["state"])
                    self.assertEqual(set(item_after), set(item_before))
            self.assertEqual(set(applied), set(run))
            self.assertEqual(set(applied["shock"]), set(run["shock"]))
            self.assertEqual(set(applied["shock"]["rg"]), set(run["shock"]["rg"]))
            self.assertTrue(all(isinstance(value, bool) for value in applied["shock"]["rg"].values()))

    def test_added_items_compare_as_same_and_schema_valid(self):
        kwargs = compute_kwargs("open")
        document = values_document("open")
        decision = self.decision(kwargs)
        run = self.wrong_run(document)
        emptied = ("FB", "PR", "SP")
        for block in run["triggers"]:
            if block["code"] in emptied:
                block["items"] = []
        self.assertIn(EVAL, run["basis"])                       # timing False
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            values_path, sha = write_values(folder, document)
            code, line, _run_path, out_path = run_apply(folder, run, values_path, sha)
            self.assertEqual(code, 0, line)
            applied = json.loads(out_path.read_text(encoding="utf-8"))
        added = {(block["code"], item["id"]): item for block in applied["triggers"] for item in added_items(block)}
        self.assertIn(("FB", "C4-"), added)
        self.assertIn(("PR", "C6+"), added)
        self.assertIn(("SP", "C8+"), added)
        self.assertEqual(set(added), {(code, trigger["id"]) for code in emptied for trigger in wanted(document, code)})
        self.assertRegex(line, rf"^APPLIED changed \d+ same \d+ added {len(added)} kept \d+ missing \d+")
        for item in added.values():
            self.assertEqual(set(item), ADDED_KEYS)
        registry = {code: entry for code, entry in registry_entries().items()}
        block = compare_module.compare(decision, applied, registry, True)
        self.assertEqual(block["status"], "COMPARED")
        self.assertFalse(block["llm_run"]["incomplete"])
        found = {item["item_key"]: item for item in block["items"]}
        for code, rule_id in added:
            group = core_trigger(document, code, rule_id)["group"]
            self.assertEqual(found[f"{code}:{group}"]["category"], "B1", (code, rule_id, group))
        for symbol, result in decision["symbols"].items():
            for group in result["groups"]:
                if group not in ic.EXCLUDED_GROUPS:
                    self.assertEqual(found[f"{symbol}:{group}"]["category"], "B1", (symbol, group))
        # Without the added items the emptied blocks differ from the core (the test would catch a no-op add).
        before = compare_module.compare(decision, run, registry, True)
        before_found = {item["item_key"]: item for item in before["items"]}
        self.assertTrue(any(before_found[f"{code}:{core_trigger(document, code, rule_id)['group']}"]["category"]
                            != "B1" for code, rule_id in added if added[(code, rule_id)]["state"] == "hit"))
        compare_document = {"schema_version": compare_module.COMPARE_SCHEMA_VERSION, "run_day_kst": AS_OF,
                            "evaluation_session": EVAL, **block, "streak": 0, "required": 5,
                            "explained_errors": []}
        self.assertEqual(validate_instance(compare_document, compare_module.COMPARE_SCHEMA), [])


if __name__ == "__main__":
    unittest.main()
