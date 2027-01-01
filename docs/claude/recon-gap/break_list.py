"""recon-gap: break one line at a time and see the named test fail.
    python break_list.py <folder> [m01 m02 ...]
<folder> is a scratch copy of the reviewed commit OUTSIDE the repository (git archive, extracted). A folder with .git is
refused. Each break is undone from memory before the next one. Reads and writes nothing else.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
if (ROOT / ".git").exists() or not (ROOT / "manage-us-stock-strategy/tests").is_dir():
    sys.exit("give a scratch copy without .git")
A = "manage-us-stock-strategy/scripts/auto_core_reconcile.py"
X = "manage-us-stock-strategy/scripts/run_portfolio_exposure_review.py"
G, FOUND, CLASS = "test_auto_core_reconcile_gap", {}, None
for line in (ROOT / "manage-us-stock-strategy/tests" / f"{G}.py").read_text(encoding="utf-8").splitlines():
    if line.startswith("class "):
        CLASS = re.match(r"class (\w+)", line)[1]
    elif found := re.match(r"    def (test_g(\d\d)_\w+)", line):
        FOUND[int(found[2])] = f"{G}.{CLASS}.{found[1]}"
M = [
    ("m01 the same session is not tried", A, "tries = [same_day] +", "tries = [[]] +", [1]),
    ("m02 no session before is tried", A, "range(1, len(days) + 1)", "range(1, 1)", [2]),
    ("m03 only one session before is tried", A, "range(1, len(days) + 1)", "range(1, min(2, len(days) + 1))", [5]),
    ("m04 the whole amount is counted", A, "amounts[side] if counted == gross else", "amounts[side] if True else", [1]),
    ("m05 the share is by shares, not by money", A, 'item["quantity"] * Decimal(item["price"])\n    for item in [',
     'item["quantity"]\n    for item in [', [1]),
    ("m06 bought and sold share one split", A, "before, after = (part.get((session, ticker, side), Decimal(\"0\"))",
     "before, after = (sum(part.get((session, ticker, one), Decimal(\"0\")) for one in (\"BUY\", \"SELL\"))", [12]),
    ("m07 before-the-fill is not a shared-date reason", A, ', "SETTLEMENT_BEFORE_FILL:")', ")", [21]),
    ("m08 every failure reads more", A, "if not first[2] or not all(reason.startswith(SHARED_DATE_REASONS) for reason in first[2]):",
     "if not first[2]:", [11]),
    ("m09 reads more even when it matches", A, "    first = fill_settlement(window, day_trade_results, **reads)\n",
     "    first = fill_settlement(window, day_trade_results, **reads)\n    prior_sessions() if prior_sessions else None\n", [11]),
    ("m10 an unreadable earlier read is used", A, "if not errors and all(_read_passed(item) and",
     "if all(True or", [6]),
    ("m11 a failed try replaces the reasons", A, "(*first, [])\n\n\n", "found + ([],)\n\n\n", [8]),
    ("m12 a carried amount that no longer fits is final", A, "unseen_today = bool(earlier)", "unseen_today = False", [10]),
    ("m13 the open day compares with the whole gross", A,
     'unseen.get(f"counted_gross_{side}_usd", unseen[f"gross_{side}_usd"])', 'unseen[f"gross_{side}_usd"]', [10]),
    ("m14 fewer days are read", A, "PRIOR_SESSION_DAYS = 7", "PRIOR_SESSION_DAYS = 3", [2]),
    ("m15 the evidence starts at the last block", A, "last if answered_in_part else min(last, covered)", "last",
     [14, 15]),
    ("m16 no copy of the proposal", A, "        write_json(kept_proposal, proposal)\n", "        pass\n", [17]),
    ("m17 the copy is not searched", X, ',\n                  "workspace/outputs/auto-core/*/reconciliation_proposal.*.json")', ")",
     [17]),
    ("m18 a rerun forgets the recorded fills", A, '"fills": recorded_fills + [', '"fills": [',
     [18]),
    ("m19 a third run forgets them", A, '        **({"fills_recorded_earlier_today": recorded_fills} if recorded_fills else {}),\n', "",
     [18]),
    ("m20 unrecorded fills are carried", A, 'earlier.get("fills" if earlier.get("applied") else "fills_recorded_earlier_today")',
     'earlier.get("fills")', [19]),
    ("m21 a git timeout is not caught", A, "(OSError, ValueError, subprocess.TimeoutExpired)", "(OSError, ValueError)", [20]),
    ("m22 the oldest session is tried first", A, "for item in before}, reverse=True)", "for item in before})", [22]),
    ("m23 an outflow is accepted with earlier fills", A, "        if window_reasons:\n            outflow", "        if False:\n            outflow", [23]),
    ("m24 the first way to match is taken", A, "if passed is not None and abs(cash - passed[0]) > SAME_CASH_USD:",
     "if False:", [24]),
    ("m25 the prices need not add up", A, "if earlier and abs(before + after - amount) >", "if False and abs(before + after - amount) >",
     [25]),
    ("m27 a stale carried amount is used", A, " and not (earlier and _read_too_early(carried[today], sessions, today))", "", [27]),
    ("m28 the fee may go either way", A, "or (\"counted\" in sessions[0] and gain > SAME_CASH_USD)", "or False", [28]),
    ("m29 only the usual errors are caught", A, "RuntimeError, AttributeError, ArithmeticError)", "RuntimeError)", [29]),
    ("m30 planned days are not put back", A, "[*prior[\"fills\"], *fills]", "prior[\"fills\"]", [30]),
    ("m32 an answer in part is read again", A, "last if answered_in_part else min(last, covered)", "min(last, covered)", [32]),
    ("m33 days that cannot be settled stop the run", A, "if evidence_reasons and evidence_last is not None", "if False and evidence_last", [33]),
    ("m34 an old open period stops the run", A, "if evidence_last is not None and \\\n", "if False and \\\n", [34]),
    ("m35 a fill is listed twice", A, " if item not in recorded_fills]", "]", [35]),
    ("m36 what the window said is lost", A, "{\"window_reasons\": window_reasons} if window_reasons", "{} if window_reasons", [2]),
    ("m37 two tries with other cash are both fine", A, "and abs(found[0] - matched[0]) > SAME_CASH_USD):", "and False):", [36]),
    ("m38 an earlier day whose reads disagree is used", A, "if _reads_disagree(", "if False and _reads_disagree(", [26, 37]),
    ("m39 only the days with fills are checked", A,
     "[{\"session_date\": day.isoformat()} for day in days if day.weekday() < 5] + fills", "fills", [37]),
    ("m40 a small session that may be missing is taken", A, "if any(_would_not_be_missed(", "if False and any(_would_not_be_missed(", [31, 38]),
    ("m26 a history cut short stops the run", A, "if evidence_last is not None and evidence_from < evidence_last and not all(",
     "if False and not all(", [39]),
    ("m31 open coverage is not named", A, "if open_from is not None and open_from < evidence_from:", "if False:", [33, 34, 39, 40]),
]
M = [(*item, [FOUND[number] for number in numbers]) for *item, numbers in M]
picked = sys.argv[2:]
missed = 0


def run_tests(tests):
    return subprocess.run([sys.executable, "-m", "unittest", *tests], cwd=ROOT / "manage-us-stock-strategy/tests",
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})


whole = run_tests(sorted({test for name, *_rest, tests in M if not picked or name.split()[0] in picked for test in tests}))
if whole.returncode:
    sys.exit("the named tests fail before anything is broken:\n" + whole.stderr[-3000:])
print("unbroken: OK", flush=True)
for name, file, old, new, tests in M:
    if picked and name.split()[0] not in picked:
        continue
    path = ROOT / file
    text = path.read_bytes().decode("utf-8")
    if "\r\n" in text:
        old, new = old.replace("\n", "\r\n"), new.replace("\n", "\r\n")
    if text.count(old) != 1:
        print(name, "NOT APPLIED", text.count(old), flush=True)
        missed += 1
        continue
    try:
        path.write_bytes(text.replace(old, new).encode("utf-8"))
        run = run_tests(tests)
    finally:
        path.write_bytes(text.encode("utf-8"))
    bad = set(re.findall(r"^(?:FAIL|ERROR): (\S+)", run.stderr, re.M))
    caught = "_FailedTest" not in run.stderr and {test.rsplit(".", 1)[-1] for test in tests} <= bad
    missed += not caught
    print(name, "CAUGHT" if caught else "SURVIVED", sorted(bad), flush=True)
print("not caught:", missed)
