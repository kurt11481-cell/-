"""exit-buy: break one line at a time and see the named test fail.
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
T='manage-us-stock-strategy/scripts/auto_core_tickets.py';D='manage-us-stock-strategy/scripts/auto_core_decide.py';R='manage-us-stock-strategy/scripts/auto_core_replay.py';O='docs/claude/t2rc-oracle.py'
C='test_auto_core_exit_buy.';P='test_t2rc_exit_buy.'
M=[
('m01 no blocked reason',T,'    reasons += [closed] if closed else []\n','',[C+'CardTests.test_x01_a_sell_card_takes_no_buy_and_leaves_the_day_to_the_next']),
('m02 no cap',T,'target = limit_weight if trimmed else target','target = target',[C+'CardTests.test_x02_a_trim_card_lets_a_buy_reach_its_size_only',C+'CardTests.test_x04_at_or_above_the_size_there_is_no_buy']),
('m03 first buy to the whole size',T,'goal = target if held else floor_to_step(target * S["FIRST_ENTRY"])','goal = target if held or trimmed else floor_to_step(target * S["FIRST_ENTRY"])',[C+'CardTests.test_x03_a_first_buy_under_a_trim_card_is_half_of_its_size']),
('m04 size-less trim is free',T,'(None, "CARD_TRIM_SIZE_MISSING") if size is None','(None, None) if size is None',[C+'CardTests.test_x01_a_sell_card_takes_no_buy_and_leaves_the_day_to_the_next']),
('m05 redeploy keeps closed',D,'                     and tickets_module.card_buy_limit(checks.get(row["code"]))[1] is None  # exit-buy\n','',[C+'CardTests.test_x08_a_closed_card_is_no_place_for_the_sale_money',P+'CardTests.test_p04_the_sale_money_goes_to_the_same_open_card']),
('m06 hold uses facts',D,'        decision["facts_seen"] = list(carry["known"]["facts_seen"])  # exit-buy: no ticket used the new facts of today\n','',[C+'SeveralMorningsTests.test_x09_the_fact_of_a_stopped_morning_opens_the_buy_the_next_day']),
('m07 stop forgets facts',D,'the next run compares with what was known before this one.\n        decision["facts_seen"] = list(carry["known"]["facts_seen"])\n','the next run compares with what was known before this one.\n        decision["facts_seen"] = []\n',[C+'SeveralMorningsTests.test_x09_the_fact_of_a_stopped_morning_opens_the_buy_the_next_day']),
('m08 stop forgets alerts',D,'        decision["alert_states"] = decision["alert_states"] or dict(carry["known"]["alert_states"])\n','',[C+'SeveralMorningsTests.test_x12_the_alert_states_pass_over_a_stopped_morning']),
('m09 a later run forgets the facts of the first',D,'        runs.append(load_json(Path(output_directory) / DECISION_FILE))\n','        load_json(Path(output_directory) / DECISION_FILE)\n',[C+'LaterRunTests.test_x13_the_facts_the_first_run_used_stay_used']),
('m10 a hold hands on the earlier days only',D,'        decision["facts_seen"] = list(carry["known"]["facts_seen"])  # exit-buy: no ticket','        decision["facts_seen"] = sorted(seen)  # exit-buy: no ticket',[C+'LaterRunTests.test_x13_the_facts_the_first_run_used_stay_used']),
('m11 the oldest alert states',D,'states[-1] if states','states[0] if states',[C+'LaterRunTests.test_x14_only_sound_values_of_earlier_records_are_handed_on']),
('m12 oracle ignores closed',O,' and not kill and not card_closed',' and not kill',[P+'CardTests.test_p01_a_closed_card_is_no_missing_ticket',P+'CardTests.test_p02_a_buy_of_a_closed_card_is_a_mismatch']),
('m13 oracle ignores size',O,'        best = best if limit is None else min(best, limit)\n','',[P+'CardTests.test_p03_a_trim_card_gives_the_same_quantity_on_both_sides']),
('m14 oracle redeploys closed',O,'        if card_buy_limit(env, c)[1]:   # exit-buy: no buy of it tomorrow either\n            continue\n','',[P+'CardTests.test_p04_the_sale_money_goes_to_the_same_open_card']),
('m15 oracle reuses facts',O,' and fid not in prev_seen)):\n                continue\n            known','))):\n                continue\n            known'.replace(')))','))'),[P+'EarlierFactTests.test_p08_a_fact_the_last_decision_used_stays_used']),
('m16 last version wins',O,'"workspace/outputs/research-records/*/research-record.json"))):\n        try:\n            r = load_json(p)\n        except Exception:\n            continue\n        rd, sess','"workspace/outputs/research-records/*/research-record.json")), reverse=True):\n        try:\n            r = load_json(p)\n        except Exception:\n            continue\n        rd, sess',[P+'EarlierFactTests.test_p09_two_records_of_one_session_and_the_first_version_of_a_fact']),
('m17 count by number',O,'    return {key for key, side in rows if side == "buy"}','    return {key[0] for key, side in rows if side == "buy"}',[P+'CardTests.test_p06_buys_are_counted_by_number_and_symbol']),
('m18 replay forgets the wait',R,'input_hashes={}, put_off_buys=waiting)','input_hashes={}, put_off_buys=frozenset())',[C+'ReplayTests.test_x16_the_buys_one_session_put_off_open_the_next_one_in_the_replay']),
('m19 check of replay forgets',O,'            put_off = put_off_buys(before, cal, d)\n','            put_off = frozenset()\n',[P+'ReplayTests.test_p12_the_check_of_a_replay_carries_the_waiting_buys']),
('m20 replay expects closed',R,'if not opened or no_buy or symbol','if not opened or symbol',[C+'ReplayTests.test_x15_the_replay_expects_no_buy_of_a_closed_card']),
('m21 oracle does not round',O,'    return float((Decimal(repr(size)) / WEIGHT_STEP).to_integral_value(rounding=ROUND_FLOOR) * WEIGHT_STEP), False','    return size, False',[P+'CardTests.test_p03_a_trim_card_gives_the_same_quantity_on_both_sides']),
('m22 core does not round',T,'(floor_to_step(Decimal(str(size))), None)','(Decimal(str(size)), None)',[C+'CardTests.test_x02_a_trim_card_lets_a_buy_reach_its_size_only']),
('m23 sells use the card size too',T,'    if action == "EXIT":\n        return None, CARD_EXIT_NO_BUY','    if action == "EXIT" and size is None:\n        return None, CARD_EXIT_NO_BUY',[C+'CardTests.test_x01_a_sell_card_takes_no_buy_and_leaves_the_day_to_the_next']),
("m24 session facts missed",O,"not (event == ev or (event == prev and fid not in prev_seen))","not (event == prev and fid not in prev_seen)",[P+"EarlierFactTests.test_p09b_a_fact_of_the_session_itself_in_an_earlier_record"]),
('m25 the judgment reads the file of the same day',D,'    seen: set[str] = set()\n    for _day, item in previous_all:\n        seen.update((item or {}).get("facts_seen") or [])\n','    seen = set(carry["known"]["facts_seen"])\n',[C+'SeveralMorningsTests.test_x17_the_same_day_twice_judges_the_same']),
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
