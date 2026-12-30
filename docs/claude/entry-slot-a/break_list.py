"""entry-slot (a): break one line at a time and see the named test fail.
    python break_list.py <folder> [b01 b02 ...]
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
P = "manage-us-stock-strategy/scripts/"
E, K, D, T, O = P + "auto_core_entry.py", P + "auto_core_entry_parts.py", P + "auto_core_decide.py", P + "auto_core_tickets.py", "docs/claude/t2rc-oracle.py"
X = "test_auto_core_entry."
BAD = X + "SlotOnBadDaysTests."
CELL = X + "CellTests.test_e22_each_cell_closes_alone"
M = [
    ("b01 lane: a held stock is a first buy", E, 'lambda r, a: r["held"] is not False', "lambda r, a: False", [CELL]),
    ("b02 lane: a leveraged product too", E, 'lambda r, a: r["leverage"] != 1,', "lambda r, a: False,", [CELL]),
    ("b03 lane: the root already held", E, 'lambda r, a: not r["root"] or r["root"] in a["held_roots"] or None in a["held_roots"]',
     "lambda r, a: False", [CELL, X + "GateTests.test_e07_the_same_root_stays_on_the_present_path_but_inside_the_slot"]),
    ("b04 fence: requirements", E, 'lambda r, a, f: r["requirements"] != "ok"', "lambda r, a, f: False", [CELL]),
    ("b05 fence: own damage", E, 'lambda r, a, f: r["damage"] is None or bool(r["damage"])', "lambda r, a, f: False",
     [CELL, X + "GateTests.test_e10_own_damage_shuts_only_its_own_symbol"]),
    ("b06 fence: slot full", E, 'lambda r, a, f: a["slot"]["used"] is None or f["slot_total"] - a["slot"]["used"] < a["min_order"]',
     "lambda r, a, f: False", [CELL]),
    ("b07 fence: slot stopped", E, 'lambda r, a, f: a["slot"]["stopped_on"] is not None and (', "lambda r, a, f: False and (",
     [CELL, X + "SlotTests.test_e13_the_stop_day_is_carried_and_only_the_sheet_reopens"]),
    ("b08 fence: review overdue", E, 'lambda r, a, f: a["run_day"] > f["review_by"]', "lambda r, a, f: False", [CELL]),
    ("b09 fence: another module's hold", E, 'lambda r, a, f: a["outside_hold"] is not None', "lambda r, a, f: False", [CELL]),
    ("b10 a broken part opens", E, 's, why, again = "unk", "PART_ERROR:" + type(exc).__name__, None', 's, why, again = "ok", "", None',
     [X + "DamagedTests.test_e17_a_broken_part_is_unknown_and_the_sells_stay"]),
    ("b11 a damaged sheet means off", E, 'if raw is None or isinstance(raw, dict) and raw.get("state") == "off":',
     'if not isinstance(raw, dict) or raw.get("state") not in ("record", "on"):',
     [X + "DamagedTests.test_e16_a_damaged_sheet_shuts_only_the_first_buys"]),
    ("b12 the slot is not cut", E, 'return min(qty, int(math.floor(Decimal(str(room)) * equity / price)))', "return qty",
     [X + "SlotTests.test_e20_the_second_stock_gets_only_the_room_left"]),
    ("b13 the cut forgets the +1% price", T, 'ctx["equity"], price_info["price"] * ENTRY_BAND_HIGH)', 'ctx["equity"], price_info["price"])',
     [X + "StateTests.test_e25_the_quantity_is_the_floor_of_the_room_at_the_highest_screen_price"]),
    ("b14 a slot stock is added to", T, 'or (entry is not None and symbol in entry["names"])', "",
     [X + "SlotTests.test_e12_a_slot_stock_takes_no_further_buy"]),
    ("b15 yesterday's turn opens the lane", T, 'if (first and symbol != entry["pick"])', 'if (first and symbol != entry["pick"] and not put_off)',
     [X + "SlotTests.test_e14_a_buy_put_off_yesterday_opens_only_by_the_module"]),
    ("b16 requirement (5) stays", T, 'cells = row["c"][:4] if first else row["c"]', 'cells = row["c"]',
     [X + "StateTests.test_e04_no_new_evidence_and_a_shut_main_gate"]),
    ("b17 two mornings not entered end it", T, 'if first and ledger.get("closed_reason") != "FILLED":', "if False:",
     [X + "SlotTests.test_e15_a_ticket_not_entered_twice_comes_again_until_the_first_fill"]),
    ("b18 a filled key opens again", T, 'if first and ledger.get("closed_reason") != "FILLED":', "if first:",
     [X + "SlotTests.test_e15_a_ticket_not_entered_twice_comes_again_until_the_first_fill"]),
    ("b19 the target is asked for new evidence only", D, 'or (symbol in new_stocks and evidence[symbol]["buy"]["basis_met"])', "",
     [X + "StateTests.test_e04_no_new_evidence_and_a_shut_main_gate"]),
    ("b20 record acts", D, '        if entry_state == "on":\n            ctx["entry"]', '        if entry_state:\n            ctx["entry"]',
     [X + "StateTests.test_e02_record_only_adds_the_cell"]),
    ("b21 the module's error stops the run", D, "        except Exception as exc:  # noqa: BLE001 - the module never stops the run: the sells would be lost with it",
     "        except KeyError as exc:", [X + "DamagedTests.test_e17_a_broken_part_is_unknown_and_the_sells_stay"]),
    ("b22 the +/-1% check asks the old answer", D, '            view["entry"] = entry_at(', "            entry_at(",
     [X + "RangeAndReplayTests.test_e18_the_hold_range_asks_the_modules_own_gate"]),
    ("b23 a failed run loses the slot", D, '            decision["entry"] = carry["entry"]["cell"]\n        # exit-buy', "            pass\n        # exit-buy",
     [X + "SlotTests.test_e21_a_run_that_fails_later_keeps_the_stop_day"]),
    ("b24 the engine does not shut the lane", D, 'None if engine is None else "INDEX_ENGINE"', "None",
     [X + "GateTests.test_e11_the_engine_start_record_shuts_the_lane"]),
    ("b25 the rest after a fall", K, 'if move["ret"] < 0 and move["ret"] <= -v["sigma"] * move["sigma60"]:', "if False:",
     [X + "GateTests.test_e06_the_own_fall_rests_two_sessions_and_holds_the_slot"]),
    ("b26 the slot is not kept for the first root", K, 'if v["hold"] and waiting and line', "if False and waiting and line",
     [X + "GateTests.test_e06_the_own_fall_rests_two_sessions_and_holds_the_slot"]),
    ("b27 a missing damage record counts as none", D, "            return None\n    return [str(fact", "            continue\n    return [str(fact",
     [X + "CellTests.test_e26_a_fall_on_a_day_without_a_record_is_unknown_damage"]),
    ("b28 the check ignores the module", O, 'if e is None or e["state"] != "on":', "if True:",
     [X + "StateTests.test_e04_no_new_evidence_and_a_shut_main_gate"]),
    ("b29 the check passes an unknown part", O, '"match": same and not unknown,', '"match": True,',
     [X + "DamagedTests.test_e16_a_damaged_sheet_shuts_only_the_first_buys"]),
    ("b30 the check counts any earlier fill", O, 'o.get("decision_key") in (None, key) and', "True and",
     [X + "SlotTests.test_e15_a_ticket_not_entered_twice_comes_again_until_the_first_fill"]),
    ("b31 a damaged sheet forgets the slot stocks", D, '"names": cell["names"],', '"names": cell["names"] if cell["inputs"] else [],',
     [BAD + "test_e27_a_damaged_sheet_or_module_adds_nothing_to_a_slot_stock"]),
    ("b32 a stop leaves the present path open", E, 'if slot["used"] is None or shut else', 'if slot["used"] is None else',
     [BAD + "test_e28_the_stop_and_the_review_day_shut_the_present_path_too"]),
    ("b33 the engine leaves the present path open", E, '("SLOT_STOPPED", "REVIEW_OVERDUE", "OUTSIDE_HOLD")', '("SLOT_STOPPED", "REVIEW_OVERDUE")',
     [X + "CellTests.test_e24_the_part_answers_never_open_what_the_fence_shut_and_hold_no_amount"]),
    ("b34 an unreadable earlier cell is no stop", E, 'stop if stop is None or _day(stop) else run_day}', 'stop if stop is None or _day(stop) else None}',
     [BAD + "test_e29_an_earlier_cell_that_cannot_be_read_never_stops_the_day"]),
    ("b35 the check rounds the sum only", O, "used += round(w[sym], 6)", "used += w[sym]",
     [BAD + "test_e30_two_slot_stocks_weigh_the_same_on_both_sides"]),
    ("b36 one stock without data hides the stop of another", E, 'if h["close"] and h["peak"]), default=0.0)',
     'if known and h["close"] and h["peak"]), default=0.0)', [X + "CellTests.test_e23_the_slot_stops_at_a_fifth_below_the_peak_and_the_day_stays"]),
    ("b37 a ticket left twice stays first", T, 'buys.sort(key=lambda ticket: (bool((', 'buys.sort(key=lambda ticket: (False and bool((',
     [BAD + "test_e31_a_slot_ticket_left_twice_goes_behind_a_holding"]),
    ("b38 the check keeps it first", O, "        if row >= 2 or tests >= 2:", "        if False:",
     [BAD + "test_e31_a_slot_ticket_left_twice_goes_behind_a_holding"]),
    ("b39 any ten letters are a day", E, "date.fromisoformat(value).isoformat() == value", "len(value) == 10",
     [X + "DamagedTests.test_e32_days_and_whole_numbers_are_read_strictly_on_both_sides"]),
    ("b40 the sheet may name a later day", E, '    if fence["slot_since"] > run_day or', '    if False and fence["slot_since"] > run_day or False and',
     [X + "DamagedTests.test_e32_days_and_whole_numbers_are_read_strictly_on_both_sides"]),
    ("b41 a broken recording sheet is silent", D, '(entry["state"] == "on" or entry["status"] != "OK")', 'entry["state"] == "on"',
     [X + "DamagedTests.test_e33_the_alert_names_a_sheet_that_only_records_and_the_share_of_the_slot"]),
    ("b42 a damaged day looks at no stop", E, 'type(stop) is float and 0 < stop <= 0.5 else SLOT_STOP}', 'False else 9.0}',
     [BAD + "test_e34_a_stop_reached_while_the_sheet_is_damaged_is_not_lost"]),
    ("b43 a damaged day drops the earlier stop", E, "slot_state(holdings, before, {", "slot_state(holdings, None, {",
     [BAD + "test_e34_a_stop_reached_while_the_sheet_is_damaged_is_not_lost"]),
    ("b44 the check does not compare the stop day", O, '("state", "pick", "names", "stopped_on")', '("state", "pick", "names")',
     [BAD + "test_e34_a_stop_reached_while_the_sheet_is_damaged_is_not_lost"]),
    ("b45 the check counts an outcome that disagreed", O, ' and not o.get("reconcile_mismatch"):', ":",
     [BAD + "test_e31_a_slot_ticket_left_twice_goes_behind_a_holding"]),
    ("b46 the check leaves a sector ETF out", O, "m == 1 and sym not in NOT_SLOT", "m == 1 and sym not in EXEMPT_FROM_EARNINGS | {\"QQQ\"}",
     [BAD + "test_e35_a_sector_etf_without_leverage_is_a_slot_stock_on_both_sides"]),
]
picked = sys.argv[2:]
survived = 0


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
        survived += 1
        continue
    try:
        path.write_bytes(text.replace(old, new).encode("utf-8"))
        run = run_tests(tests)
    finally:
        path.write_bytes(text.encode("utf-8"))
    bad = set(re.findall(r"^(?:FAIL|ERROR): (\S+)", run.stderr, re.M))
    caught = "_FailedTest" not in run.stderr and bool(bad & {test.rsplit(".", 1)[-1] for test in tests})
    survived += not caught
    print(name, "CAUGHT" if caught else "SURVIVED", sorted(bad), flush=True)
print("not caught:", survived)
