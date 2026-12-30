"""entry-slot (a): the decision of recorded days on real closes, cards, policy and research records with an INVENTED account.

    python real_days.py run <code tree> <data repo> <out.json> <none|off|record|on> [first day] [last day]
    python real_days.py compare <a.json> <b.json>
    python real_days.py picks <on.json>

<code tree>: the folder whose scripts are run (a scratch copy or a worktree). <data repo>: the repository whose workspace,
docs and policy are read; nothing is written there. The policy section is added in memory only (its
slot_since is the day itself: the invented holdings are older than the slot, and a sheet may not name a later day). A day = one research record.
Bars are the saved regular-session closes with a +/-1% range (no page is read), so evidence from highs, lows and volume differs
from the real run: this compares two versions of the code and shows sizes, it does not repeat a real decision.
run prints one line a day; compare must print "different days: 0". No network, no Kiwoom, no order.
"""
import copy
import json
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

SHEET = {"schema": "entry-rules-1.0", "state": "on",
         "fence": {"slot_total": 0.05, "slot_stop": 0.2, "review_by": "2027-07-20", "resume_after": None, "slot_since": "each day"},
         "roots": {**dict.fromkeys(("SOXL", "MVLL", "TQQQ", "BE", "LITE", "DELL", "PWR", "MU", "NBIS", "AMD", "DRAM"), "ai_infra"),
                   "PLTR": "software", **dict.fromkeys(("PANW", "CRWD", "NET", "NTSK"), "security")},
         "live": {"id": "fast-first", "version": 1, "gate": {"part": "own_shock_rest", "sigma": 2, "rest": 2},
                  "trigger": {"part": "while_valid"},
                  "order": {"part": "root_then_overlap", "first_roots": ["security"], "hold": True}}}
EQUITY, WEIGHTS = 50000.0, {"BE": 0.33, "LITE": 0.35, "SOXL": 0.067}   # invented


def run(tree, repo, out, state, first="2026-10-13", last="2099-12-31"):
    skill = Path(tree) / "manage-us-stock-strategy"
    sys.path[:0] = [str(skill / "scripts"), str(skill / "tests"), str(skill / "tests/fixtures/auto_core_t2")]
    import auto_core_decide as decide
    import auto_core_inputs as inputs
    import auto_core_replay as replay
    import auto_core_rules as rules
    import helpers
    import portfolio_exposure
    from run_portfolio_exposure_review import load_corporate_actions
    repo, docs = Path(repo), Path(repo) / "docs/claude"
    closes_root = repo / "workspace/outputs/regular-session-closes"
    history = {}
    for path in sorted((closes_root / "history").glob("*.close-history.json")):
        rows = json.loads(path.read_text(encoding="utf-8"))["sessions"]
        history[path.name.split(".")[0]] = {row["session_date"]: float(row["close"]) for row in rows}
    days = sorted(history["SOXX"])
    ahead = [date(2026, 12, 30) + timedelta(n) for n in range(90)]   # weekdays less the exchange holidays to March 2027
    calendar_days = days + [str(d) for d in ahead if str(d) > days[-1] and d.weekday() < 5
                            and str(d) not in ("2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26")]
    corporate = load_corporate_actions(closes_root, calendar_days)
    policy = json.loads((repo / "stock-strategy-system/alert_policy.json").read_text(encoding="utf-8"))
    policy["portfolio_exposure_policy"].pop("entry_rules", None)
    if state != "none":
        policy["portfolio_exposure_policy"]["entry_rules"] = {**copy.deepcopy(SHEET), "state": state}
    registry = inputs.load_registry(docs / "card-evidence-registry.json", repo=repo, committed_check=lambda *_: (True, None))
    watchlist = inputs.load_watchlist(docs / "watchlist-registry.json")
    recovery = rules.ev3_dates((docs / "recovery-gate-R-REC1-2026-10-09.md").read_text(encoding="utf-8"))
    build = portfolio_exposure.build_exposure_review
    portfolio_exposure.build_exposure_review = lambda **kw: build(**{**kw, "corporate_actions": corporate})
    results, damage, recorded = {}, {}, []
    for path in sorted((repo / "workspace/outputs/research-records").glob("20??-??-??/research-record.json")):
        day, record = path.parent.name, json.loads(path.read_text(encoding="utf-8"))
        past = [item for item in days if item < day]
        if not past or not isinstance(record.get("earnings"), dict):
            continue
        session = past[-1]
        facts = [fact for fact in record.get("official_facts") or [] if fact.get("event_session") and fact["event_session"] <= session]
        damage.update({fact["fact_id"]: fact for fact in facts if fact.get("root_thesis_damage")})
        recorded.append(session)
        if not first <= day <= last:
            continue
        if state != "none":
            policy["portfolio_exposure_policy"]["entry_rules"]["fence"]["slot_since"] = day
        members = sorted(code for code in watchlist["members"] if session in history.get(code, {}) and len(
            [d for d in history[code] if d <= session]) > 70)
        held = {code: int(share * EQUITY / history[code][session]) for code, share in WEIGHTS.items()}
        cash = Decimal(str(round(EQUITY - sum(qty * history[code][session] for code, qty in held.items()), 2)))
        checks = {code: inputs.card_check(code, registry, watchlist, repo=repo, held=code in held) for code in sorted({*held, *members})}
        for code in held:   # an old day on today's cards: the holdings' cards are taken as sound
            checks[code].update(eligible=True, hash_ok=True, reasons=[])
        raw = {code: helpers.bars(code, [d for d in days if d in history[code] and d <= session],
                                  [history[code][d] for d in days if d in history[code] and d <= session])["raw"]
               for code in sorted({*checks, "SOXX", "GRID"})}
        bars = replay._bars_at(raw, corporate.get("actions") or [], session)
        runner = helpers.s7_runner(policy_value=policy, days=calendar_days, evaluation_session=session, holdings=held, cash=cash,
                                   closes=helpers.closes_of(bars), earnings=record["earnings"])
        extra = {"entry_carry": {"before": None, "cell": None}} if (skill / "scripts/auto_core_entry.py").exists() else {}
        got = decide.evaluate_session(
            day=day, mode="compare", issued_at=f"{day} 07:45 KST", calendar=helpers.calendar(calendar_days), evaluation_session=session,
            bars=bars, holdings=held, cash=cash, deposit=cash, members=members, checks=checks, watchlist=watchlist,
            sectors={code: (watchlist["members"].get(code) or {}).get("sector") or (registry["entries"].get(code) or {}).get("sector")
                     for code in checks},
            m6_docs=inputs.m6_documents(docs), facts=facts, earnings=record["earnings"], ev3=recovery, seen_fact_ids=set(), policy=policy,
            config={"decision_mode": "compare"}, keys={}, gate0=[], gate1=[], s7_runner=runner, input_hashes={}, hold_range=True,
            research={"block": None, "sessions": sorted(set(recorded)), "damage": list(damage.values())}, **extra)
        cell = extra["entry_carry"]["cell"] if extra else None
        results[day] = {"planned": got["planned"], "rows": got["rows"], "evidence": got["evidence"], "cell": cell}
        buys = [(t["ticker"], t["qty"], round(t["qty"] * t["price"] / EQUITY, 4)) for t in got["planned"]["tickets"] if t["side"] == "buy"]
        sells = [t["ticker"] for t in got["planned"]["tickets"] if t["side"] == "sell"]
        print(day, "buys", buys, "sells", sells, "pick", cell and (cell["live"] or {"pick": cell["status"]})["pick"],
              "slot", cell and cell["names"], flush=True)
    Path(out).write_text(json.dumps(results, default=str, sort_keys=True), encoding="utf-8")


def compare(a, b):
    def view(path):
        out = json.loads(Path(path).read_text(encoding="utf-8"))
        for item in out.values():
            item.pop("cell")
            for ticket in item["planned"]["tickets"]:
                ticket["inputs"].pop("s7_review_id", None)   # the policy text and the number of target questions change it
        return out
    one, two = view(a), view(b)
    bad = [day for day in sorted({*one, *two}) if one.get(day) != two.get(day)]
    print("days:", len(one), len(two), "different days:", len(bad), bad)


def picks(path):
    for day, item in sorted(json.loads(Path(path).read_text(encoding="utf-8")).items()):
        live = (item["cell"] or {}).get("live") or {}
        print(day, live.get("pick"), live.get("why"), {row["symbol"]: row["why"] for row in live.get("rows") or [] if row["lane"] == "first"})


if __name__ == "__main__":
    {"run": run, "compare": compare, "picks": picks}[sys.argv[1]](*sys.argv[2:])
