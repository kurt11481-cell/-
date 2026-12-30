---
id: exit-buy-report
title: "팔 종목의 매수 막기, 멈춘 아침의 소식·알림 잇기 (exit-buy) Builder 보고"
date: 2026-12-30
class: "K3 수동 경로 Builder. 별도 읽기 전용 Judge와 사장 병합 전"
source: "docs/claude/exit-buy-builder-prompt.md, docs/claude/exit-buy-proposal-2026-12-25.md 2절"
authority: "권한 표지 줄·정책 숫자·예약·알림 지시문·지수 3배 코드 줄 변경 없음 · 키움 호출 없음 · 상태·원장·일지·대시보드 쓰기 없음 · auto_core 실행 없음"
---

결론: 지시문 3절 A1~A4 · B1~B6 · C1~C4를 만들었다(줄이기 규칙은 ㉮, 3절 E는 하지 않음). 시험은 새 실패 0, 일부러 깨기 25가지는 모두 잡혔다. 시제품과 다르게 한 곳은 셋이다((e)). push·병합은 하지 않았다.

## (a) 기준과 읽은 문서
- 기준 커밋: `05d958974643870206aae025c3ef094650250f3e`(codex/master-recovery-expansion의 끝, 2026-12-30 01:3x KST에 확인). 지시문 0절 표의 blob 8개가 '착수 직전' 칸과 모두 같았다.
- worktree: `E:\사업\##금동한\코덱스저장소\.claude\worktrees\exit-buy`, 브랜치 `worktree-exit-buy`.
- 착수 승인: 수정안 0절 표의 2026-12-30 01:31:33 KST 줄(줄이기 ㉮).

| 읽은 문서(본 저장소) | sha256 |
|---|---|
| docs/claude/exit-buy-proposal-2026-12-25.md | e18e9373b116be1946533c2947925ea367db2886145f430ffa0ab5c45bc63744 |
| docs/claude/exit-buy-builder-prompt.md | 3eab0e3360e905ee90695299033b53e3d391c43b370c74d8217e0cc50907c59e |
| docs/claude/exit-buy/proto-v1.patch.txt | 68784611bd4a760f1db2d7af6a3f68ee2d3503f0e713505471540b3e92afa3f3 |
| docs/claude/exit-buy/break_list.py | 772d5fee6a4fee8458f97c64705b3bac7035ce6d367949877ede197a04313ce7 |

`docs/claude/exit-buy-judge-prompt.md`는 검사가 따로 서도록 읽지 않았다.

`git diff --stat 05d9589`:
```
 docs/claude/exit-buy-report.md                     | 212 +++++++++++++
 docs/claude/t2rc-check-run.ps1                     |   2 +-
 docs/claude/t2rc-oracle.py                         |  61 +++-
 .../references/auto-core-decision.md               |   8 +-
 .../scripts/auto_core_decide.py                    |  21 ++
 .../scripts/auto_core_replay.py                    |  19 +-
 .../scripts/auto_core_tickets.py                   |  22 +-
 .../tests/test_auto_core_decide.py                 |   2 +-
 .../tests/test_auto_core_exit_buy.py               | 344 +++++++++++++++++++++
 .../tests/test_t2rc_exit_buy.py                    | 299 ++++++++++++++++++
 .../tests/test_t2rc_isolate.py                     |   2 +-
 11 files changed, 976 insertions(+), 16 deletions(-)
```
- 고친 t2rc-oracle.py의 LF 정규화 sha256 = `da008b829c5c19b689ec4de0d2b1eabf60fc7f9c0c12e769d8e64a1dd3a66b04` = t2rc-check-run.ps1 16행 값(대조 파일을 마지막으로 고친 뒤 잼).
- 줄바꿈: 바뀐 파일 모두 저장소 LF, 작업본 CRLF, 섞인 줄 0. `scripts/`의 새 줄에 ASCII 아닌 글자 0. 바뀐 줄 가운데 권한 표지 네 가지, `growth_engine`·`engine`이 든 줄 0(`git diff`를 글자로 찾아 확인).

## (b) 시험
명령은 지시문 6절 글자 그대로다. 앞 = 기준 커밋 그대로인 worktree(2026-12-30 01:35~01:47 KST), 뒤 = 이 커밋의 코드(보고 파일만 빠진 커밋, 01:49 KST부터). 앞의 `test_auto_core*`는 두 번 재어 같은 결과였다.

| 묶음 | 앞 | 뒤 |
|---|---|---|
| `test_auto_core*` | 743개 · 실패·오류 1 (skipped=1) | 761개 · 실패·오류 0 (skipped=1) |
| `test_t2rc*` | 39개 · 실패·오류 0 | 54개 · 실패·오류 0 |
| `test_growth_engine*` | 101개 · 실패·오류 0 (skipped=1) | 101개 · 실패·오류 0 (skipped=1) |
| `test_policy_a*` | 19개 · 실패·오류 0 | 19개 · 실패·오류 0 |
| `test_portfolio_exposure*` | 154개 · 실패·오류 0 | 154개 · 실패·오류 0 |
| `test_*registration*` | 23개 · 실패·오류 0 | 23개 · 실패·오류 0 |
| `test_score*` | 76개 · 실패·오류 0 | 76개 · 실패·오류 0 |
| `test_reconcile*` | 57개 · 실패·오류 0 | 57개 · 실패·오류 0 |
| `test_ic_core*` | 38개 · 실패·오류 0 | 38개 · 실패·오류 0 |
| 전체(파일 하나씩, test_gemini_worker.py는 뺌) | 파일 190개 · 시험 4983개 · 실패·오류 4 | 파일 192개 · 시험 5016개 · 실패·오류 3 |
| validate_schema_contracts.py | PASS | PASS |

앞의 실패·오류 이름 전체(4):
- FAIL: test_os_diagnostic_d_uses_harmless_launcher (test_test_only_scheduler_control_plane.TestOnlySchedulerControlPlaneTests)
- FAIL: test_real_registry_is_schema_valid_and_every_hash_matches (test_auto_core_decide.RegistryTests) (symbol='SOXL')
- FAIL: test_repository_builder_switch_is_off (test_dev_pipeline_api_route.BuilderPickRouteTests)
- FAIL: test_repository_switch_is_off (test_dev_pipeline_api_route.PickRouteTests)

뒤의 실패·오류 이름 전체(3):
- FAIL: test_os_diagnostic_d_uses_harmless_launcher (test_test_only_scheduler_control_plane.TestOnlySchedulerControlPlaneTests)
- FAIL: test_repository_builder_switch_is_off (test_dev_pipeline_api_route.BuilderPickRouteTests)
- FAIL: test_repository_switch_is_off (test_dev_pipeline_api_route.PickRouteTests)

새 실패(0): 없음. 통과로 바뀐 것(1): FAIL: test_real_registry_is_schema_valid_and_every_hash_matches (test_auto_core_decide.RegistryTests) (symbol='SOXL').

- 고정 해시(GOLDEN·BASE_GOLDEN)는 하나도 바뀌지 않았다. 리눅스 복사본에서 실패하던 `test_the_old_enter_window_gives_the_base_golden`과 `test_tickets_without_risk_1r_hash_as_before`는 이 회사PC(Windows)에서 앞뒤 모두 통과한다.
- 남은 실패 셋은 이 일과 닿지 않고 앞에서도 똑같이 실패한다. 하나는 시험이 띄운 파이썬이 시간대 자료(tzdata)를 못 찾아서이고, 둘은 저장소의 개발 파이프라인 스위치가 사장 승인으로 켜져 있어 시험이 기대하는 '꺼짐'과 달라서다. 고치지 않았다(2절 표 밖).
- 06:00~06:40, 07:35~08:45(KST)에는 시험을 돌리지 않았다.

### 코드 고치기 전에 실패·오류가 난 새 시험
시제품의 두 시험 파일만 기준 코드에 넣어 돌렸다: 31개 가운데 24개 실패·오류.
- ERROR: test_auto_core_exit_buy.CardTests.test_x01_a_sell_card_takes_no_buy_and_leaves_the_day_to_the_next
- ERROR: test_auto_core_exit_buy.CardTests.test_x02_a_trim_card_lets_a_buy_reach_its_size_only
- FAIL: test_auto_core_exit_buy.CardTests.test_x03_a_first_buy_under_a_trim_card_is_half_of_its_size
- FAIL: test_auto_core_exit_buy.CardTests.test_x04_at_or_above_the_size_there_is_no_buy
- ERROR: test_auto_core_exit_buy.CardTests.test_x05_a_size_above_the_s7_target_changes_nothing
- ERROR: test_auto_core_exit_buy.CardTests.test_x06_every_other_card_is_as_before
- ERROR: test_auto_core_exit_buy.CardTests.test_x07_no_symbol_is_sold_and_bought_the_same_day
- FAIL: test_auto_core_exit_buy.CardTests.test_x08_a_closed_card_is_no_place_for_the_sale_money
- FAIL: test_auto_core_exit_buy.LaterRunTests.test_x13_the_facts_the_first_run_used_stay_used
- ERROR: test_auto_core_exit_buy.LaterRunTests.test_x14_only_sound_values_of_earlier_records_are_handed_on
- FAIL: test_auto_core_exit_buy.ReplayTests.test_x15_the_replay_expects_no_buy_of_a_closed_card
- FAIL: test_auto_core_exit_buy.ReplayTests.test_x16_the_buys_one_session_put_off_open_the_next_one_in_the_replay
- FAIL: test_auto_core_exit_buy.SeveralMorningsTests.test_x09_the_fact_of_a_stopped_morning_opens_the_buy_the_next_day
- FAIL: test_auto_core_exit_buy.SeveralMorningsTests.test_x12_the_alert_states_pass_over_a_stopped_morning
- FAIL: test_t2rc_exit_buy.CardTests.test_p01_a_closed_card_is_no_missing_ticket
- ERROR: test_t2rc_exit_buy.CardTests.test_p02_a_buy_of_a_closed_card_is_a_mismatch
- ERROR/FAIL: test_t2rc_exit_buy.CardTests.test_p03_a_trim_card_gives_the_same_quantity_on_both_sides
- FAIL: test_t2rc_exit_buy.CardTests.test_p04_the_sale_money_goes_to_the_same_open_card
- FAIL: test_t2rc_exit_buy.CardTests.test_p06_buys_are_counted_by_number_and_symbol
- FAIL: test_t2rc_exit_buy.EarlierFactTests.test_p07_the_fact_of_a_stopped_morning_opens_the_buy_on_both_sides
- FAIL: test_t2rc_exit_buy.EarlierFactTests.test_p09_two_records_of_one_session_and_the_first_version_of_a_fact
- FAIL: test_t2rc_exit_buy.EarlierFactTests.test_p09b_a_fact_of_the_session_itself_in_an_earlier_record
- FAIL: test_t2rc_exit_buy.ReplayTests.test_p12_the_check_of_a_replay_carries_the_waiting_buys
- FAIL: test_t2rc_exit_buy.WaitTests.test_p11b_a_waiting_buy_whose_card_now_says_sell_does_not_come

고치기 전에도 통과한 것(7, 지금 맞는 동작이 깨지지 않게 지키는 시험): x10, x11, x17, p05, p08, p10, p11.

더한 시험은 시제품 코드에서 따로 확인했다: x16b · p09c · 넓힌 p12는 시제품 코드에서 실패하고 이 커밋에서 통과한다((e)). 기준 코드에서는 x16b와 p12가 실패하고 p09c는 통과한다(기준의 대조는 앞 기록을 아예 안 읽는다).

## (c) 지시문 3절과 시험의 위치(이 커밋의 행 번호)
짧은 이름: tickets = manage-us-stock-strategy/scripts/auto_core_tickets.py · decide = …/auto_core_decide.py · replay = …/auto_core_replay.py · 대조 = docs/claude/t2rc-oracle.py · 코어 시험 = manage-us-stock-strategy/tests/test_auto_core_exit_buy.py · 대조 시험 = …/tests/test_t2rc_exit_buy.py

| 요구 | 위치 | 시험 |
|---|---|---|
| A1 `card_buy_limit` | tickets:70, 804~813 | x01 x02 x06 |
| A2 막는 이유를 다른 이유 뒤에 | tickets:864~865 | x01 |
| A3 `ALLOWED_NO_TICKET` 그대로 | tickets:69(바뀌지 않음) | x15 |
| A4 상한은 S7 목표보다 작을 때만, 글 | tickets:1177~1180, 1246~1247 | x02~x05 |
| B1 `known_before` | decide:135~147, 부르는 곳 574(엔진 줄 뒤, try 앞) | x13 x14 |
| B2 HOLD의 `facts_seen` / `_settle` | decide:912 / 1542~1544 | x09 x12 x13 |
| B3 판정용 `seen`은 앞날 기록만 | decide:866~868(바뀌지 않음) | x17 |
| B4 `_finish`·`_rerun` 그대로 | 바뀐 줄 없음 | x13 |
| B5 재연이 밀린 매수를 넘김 | replay:220, 222, 261, 267~270 | x16 x16b |
| B6 재연 `oracle`의 `no_buy` | replay:120, 123, 154~157 | x15 |
| C1 대조의 `card_buy_limit` | 대조:1983~1992, 쓰는 곳 2015 · 2196~2197 · 2267 | p01~p04 p11b |
| C2 `facts_missed` | 대조:1493~1517, 부르는 곳 1625 | p07 p08 p09 p09b p09c |
| C3 `buys_shown` / `cmd_replay` | 대조:1772~1777 / 2324~2329, 2352~2353 | p06 / p12 |
| C4 고정 해시 | t2rc-check-run.ps1:16 | — |
| 갈아탈 종목(수정안 2절 3번) | decide:1453 | x08 p04 |
| 설명 문서 | references/auto-core-decision.md:66~68, 154~156, 169 | — |

| 코어 시험 | 행 | 대조 시험 | 행 |
|---|---|---|---|
| x01 | 51 | p01 | 58 |
| x02 | 66 | p02 | 67 |
| x03 | 83 | p03 | 79 |
| x04 | 89 | p04 | 95 |
| x05 | 97 | p05 | 116 |
| x06 | 103 | p06 | 129 |
| x07 | 131 | p07 | 167 |
| x08 | 149 | p08 | 177 |
| x09 | 193 | p09 | 187 |
| x10 | 206 | p09b | 213 |
| x11 | 213 | p09c(더함) | 200 |
| x12 | 220 | p10 | 238 |
| x13 | 254 | p11 | 246 |
| x14 | 269 | p11b | 253 |
| x15 | 291 | p12(넓힘) | 270 |
| x16 | 298 | | |
| x16b(더함) | 305 | | |
| x17 | 234 | | |

고친 기존 시험은 지시문 4절의 둘뿐이다: test_auto_core_decide.py:1369, test_t2rc_isolate.py:235.

## (d) 일부러 깨기
이 커밋의 코드(보고 파일만 빠진 커밋)를 `git archive`로 저장소 밖 임시 폴더에 풀고 `python <본 저장소>\docs\claude\exit-buy\break_list.py <임시 폴더>`를 한 번에 돌렸다. 출력 전체:
```
unbroken: OK
m01 no blocked reason CAUGHT ['test_x01_a_sell_card_takes_no_buy_and_leaves_the_day_to_the_next']
m02 no cap CAUGHT ['test_x02_a_trim_card_lets_a_buy_reach_its_size_only', 'test_x04_at_or_above_the_size_there_is_no_buy']
m03 first buy to the whole size CAUGHT ['test_x03_a_first_buy_under_a_trim_card_is_half_of_its_size']
m04 size-less trim is free CAUGHT ['test_x01_a_sell_card_takes_no_buy_and_leaves_the_day_to_the_next']
m05 redeploy keeps closed CAUGHT ['test_p04_the_sale_money_goes_to_the_same_open_card', 'test_x08_a_closed_card_is_no_place_for_the_sale_money']
m06 hold uses facts CAUGHT ['test_x09_the_fact_of_a_stopped_morning_opens_the_buy_the_next_day']
m07 stop forgets facts CAUGHT ['test_x09_the_fact_of_a_stopped_morning_opens_the_buy_the_next_day']
m08 stop forgets alerts CAUGHT ['test_x12_the_alert_states_pass_over_a_stopped_morning']
m09 a later run forgets the facts of the first CAUGHT ['test_x13_the_facts_the_first_run_used_stay_used']
m10 a hold hands on the earlier days only CAUGHT ['test_x13_the_facts_the_first_run_used_stay_used']
m11 the oldest alert states CAUGHT ['test_x14_only_sound_values_of_earlier_records_are_handed_on']
m12 oracle ignores closed CAUGHT ['test_p01_a_closed_card_is_no_missing_ticket', 'test_p02_a_buy_of_a_closed_card_is_a_mismatch']
m13 oracle ignores size CAUGHT ['test_p03_a_trim_card_gives_the_same_quantity_on_both_sides']
m14 oracle redeploys closed CAUGHT ['test_p04_the_sale_money_goes_to_the_same_open_card']
m15 oracle reuses facts CAUGHT ['test_p08_a_fact_the_last_decision_used_stays_used']
m16 last version wins CAUGHT ['test_p09_two_records_of_one_session_and_the_first_version_of_a_fact']
m17 count by number CAUGHT ['test_p06_buys_are_counted_by_number_and_symbol']
m18 replay forgets the wait CAUGHT ['test_x16_the_buys_one_session_put_off_open_the_next_one_in_the_replay']
m19 check of replay forgets CAUGHT ['test_p12_the_check_of_a_replay_carries_the_waiting_buys']
m20 replay expects closed CAUGHT ['test_x15_the_replay_expects_no_buy_of_a_closed_card']
m21 oracle does not round CAUGHT ['test_p03_a_trim_card_gives_the_same_quantity_on_both_sides']
m22 core does not round CAUGHT ['test_x02_a_trim_card_lets_a_buy_reach_its_size_only']
m23 sells use the card size too CAUGHT ['test_x01_a_sell_card_takes_no_buy_and_leaves_the_day_to_the_next']
m24 session facts missed CAUGHT ['test_p09b_a_fact_of_the_session_itself_in_an_earlier_record']
m25 the judgment reads the file of the same day CAUGHT ['test_x17_the_same_day_twice_judges_the_same']
not caught: 0
```

## (e) 시제품과 다르게 한 줄과 까닭
1. **대조 `facts_missed`: 먼저 적힌 판을 새것인지와 상관없이 쓴다**(대조:1511~1516). 시제품은 먼저 적힌 판이 새것 기준(사건이 이번 또는 바로 앞 거래일)에 안 맞으면 그냥 지나가고, 같은 id의 뒤 판이 기준에 맞으면 그것을 더했다. 코어는 첫 판만 둔다(auto_core_inputs.py:368 `setdefault`). 그래서 앞 기록에서 사건 날짜가 뒤로 고쳐 적힌 사실이 있으면 코어는 안 사고 대조는 사야 한다고 보아 거짓 '대조 불일치'가 났다. 시제품 위에서 p09c로 재현했고(MISMATCH, 빠진 매수 1건) 고친 뒤 MATCH다. 지시문 C2의 '같은 사실 id는 먼저 적힌 판을 쓰고'에 맞춘 것이다.
2. **재연: 자료가 없는 세션 뒤에는 밀린 매수를 넘기지 않는다**(replay:269). 지시문 B5에 적힌 말인데, 시제품은 예외로 끝난 세션만 끊고 그날 봉이 없는 세션(`no_data`)은 상태가 OK라서 넘겼다.
3. **대조의 재연도 같게**(대조:2325, 2329). `replay.json`의 `no_data`에 든 세션은 넘기지 않는다. 한쪽만 고치면 둘이 어긋난다.

까닭이 된 시험: x16b(새), p12(예외 뒤, 자료 없는 세션 뒤 두 경우를 더함), p09c(새). x16은 같은 확인을 그대로 두고 틀을 `replayed`로 묶어 x16b와 함께 쓴다. 이 셋은 해당 코드 줄 없이 시제품만 넣은 복사본에서 실패하는 것을 먼저 확인했다. break_list.py의 글자(m15 · m16 · m18 · m19 · m24)는 그대로 들어맞아 고칠 것이 없었다.

지금 있는 재연 기록(workspace/outputs/auto-core/replay/prereg1009/replay.json)에는 `no_data` 세션이 없어 2·3번으로 달라지는 결과는 없다.

## (f) 연결표, 스스로 정한 것, 확인 못 한 것
| 자료 | 읽는 점검 | 바뀌는 행동 | 끊김 알림 | 상태 |
|---|---|---|---|---|
| 카드 등록부의 `card_action`·`trim_target_weight` | 07:45 코어 tickets:804(부르는 곳 864 · 1178, decide:1453), 08:40 대조:1983(부르는 곳 2015 · 2196) | 팔기 종목 매수 없음(tickets:865), 줄이기는 카드 비중까지(tickets:1180) | 둘이 다르면 08:50 알림의 '대조 불일치' | 이 고침으로 연결 |
| 멈춘 날 결정의 `facts_seen`(decide:912, 1543) | 다음 07:45 코어 decide:866~868, 08:40 대조:1493(부르는 곳 1625) | 하루 늦게 근거로 셈 | 다르면 '대조 불일치' | 이 고침으로 연결 |
| 멈춘 날 결정의 `alert_states`(decide:1544) | 다음 07:45 코어의 알림 견줌 | 묵은 알림이 다시 안 감 | 없음(다시 가면 폰에 보임) | 이 고침으로 연결 |
| 새 막힘 이유의 시작일 | gate-rule-epochs.json | 채점이 규칙이 바뀐 날을 앎 | 없음 | 병합 뒤 스레드가 문서로 추가 |

스스로 정한 것
- (e)의 세 곳과 그 시험. 새 시험은 31개에서 33개가 됐다.
- 시험은 한 묶음·한 파일을 각각 따로 띄워 여럿을 나란히 돌렸다. 명령 글자는 지시문 6절 그대로다.
- 막는 이유 `CARD_EXIT_NO_BUY`는 채점 쪽 `_blocked_gate`(journal_score_learning.py:538)가 이름 그대로 받는다. 그쪽 코드는 고치지 않았다.

확인 못 한 것·남은 걱정
- 회사PC의 실제 결정 기록으로 앞뒤 대조를 견주는 일은 하지 않았다(Judge 몫). 실제 기록은 최근 6일의 상태만 읽었다(모두 OK, `f6_ran` 참).
- 휴일 다음 아침처럼 두 날의 평가 세션이 같으면, 사건이 그 세션인 소식은 `facts_seen`에 있어도 새것으로 본다(코어와 대조가 같음, 고치기 전과 같은 동작). 기록 모드에서는 결정 일지의 '이미 기록됨'이 막는다.
- 대조 `facts_missed`는 지시문대로 평가 세션이 이번 또는 바로 앞 거래일인 기록만 읽는다. 첫 판이 그보다 오래된 기록에 있고 뒤 판에서 사건 날짜가 바뀐 사실은 코어(최근 10개 기록)와 다를 수 있다. 그때 나오는 것은 '대조 불일치'이고 매수가 늘지는 않는다.
- 수정안 4절의 남는 한계 ㉠~㉦은 그대로다.
