---
id: recon-dt2-report
title: "recon-dt2 Builder 보고 — 주문표 결과를 셀 때 주문일(ord_dt)을 미국 거래일로 읽기"
date: 2026-12-23
class: "K3 수동 경로 Builder(worktree recon-dt2, 브랜치 worktree-recon-dt2). Judge 전, 병합 안 함"
source: "docs/claude/recon-dt2-builder-prompt.md · docs/claude/recon-dt2-proposal-2026-12-23.md(착수 승인 0절, 2026-12-23 00:14:08 KST)"
---

기준 커밋: fc864681988f97302ecd67a008b778b6f502846e (codex/master-recovery-expansion의 끝. 시작할 때 `git diff --stat fc86468 HEAD -- manage-us-stock-strategy`는 빈 출력)

# recon-dt2 Builder 보고

## 결론
- 주문표 결과를 세는 코드가 ust21150의 `ord_dt`를 미국 거래일로 읽는다. 새벽(자정 뒤)에 넣은 주문도 그 주문표의 주문으로 세고, 날짜를 정할 수 없는 주문이 있으면 그 결과를 기록하지 않고 하루 멈춘다.
- 시험 명령 3개에서 **새 실패 0건**. 코드만 고치고 기존 시험을 고치기 전에 돌렸을 때 깨진 기존 시험은 지시문 4절의 25개 메서드와 정확히 같았다(그 밖 0개).
- 권한 표지 4종 줄 변경 없음. 키움 호출·상태·정책·일지·예약 작업에 손대지 않음. auto_core.py를 실행하지 않음.

## (a) 바꾼 파일
지시문 2절의 10개뿐이다(새 파일 2개 포함). 아래는 커밋 직전 `git diff --cached --stat` 출력 그대로다.

```
 docs/claude/recon-dt2-report.md                    | 184 ++++++++++
 .../references/auto-core-decision.md               |  25 +-
 .../schemas/auto-core-decision.schema.json         |   4 +-
 .../scripts/auto_core_decide.py                    |  34 +-
 .../scripts/auto_core_tickets.py                   | 120 ++++---
 .../tests/test_auto_core_decide.py                 |  52 +--
 .../tests/test_auto_core_preon_fix.py              |  49 +--
 .../tests/test_auto_core_t1_safety.py              |   2 +-
 .../tests/test_auto_core_tickets.py                |  63 ++--
 .../tests/test_auto_core_tickets_orddt.py          | 371 +++++++++++++++++++++
 10 files changed, 751 insertions(+), 153 deletions(-)
```

줄바꿈: 기존 8개는 저장소 LF·작업본 CRLF 그대로, 새 2개도 저장소 LF·작업본 CRLF(`git ls-files --eol`로 확인, 섞인 파일 없음).

## (b) 시험
모두 이 worktree에서 지시문 6절의 글자 그대로 돌렸다. '시작 전'은 새 시험 파일을 만들기 전, 기준 커밋 그대로의 결과다.

| 명령 | 시작 전 | 끝난 뒤 | 새 실패 |
|---|---|---|---|
| `-p "test_auto_core*"` | Ran 688 tests in 130.067s · FAILED (failures=1, skipped=1) | Ran 720 tests in 131.186s · FAILED (failures=1, skipped=1) | 0 |
| `-p "test_score_ticket_outcomes.py"` | Ran 14 tests in 0.107s · OK | Ran 14 tests in 0.101s · OK | 0 |
| 전체 | Ran 5411 tests in 1812.301s · FAILED (failures=5, skipped=4) | Ran 5443 tests in 1706.802s · FAILED (failures=5, skipped=4) | 0 |

출력 끝 3줄 — 시작 전:
```
[test_auto_core*]
Ran 688 tests in 130.067s

FAILED (failures=1, skipped=1)
[test_score_ticket_outcomes.py]
Ran 14 tests in 0.107s

OK
```
출력 끝 3줄 — 끝난 뒤:
```
[test_auto_core*]
Ran 720 tests in 131.186s

FAILED (failures=1, skipped=1)
[test_score_ticket_outcomes.py]
Ran 14 tests in 0.101s

OK
```
전체 시험은 시험 하나가 끝난 뒤 자기 출력을 덧붙여 맨 끝 3줄이 요약이 아니다(그 3줄에는 이 보고에 쓰지 않기로 한 권한 표지 글자가 있어 옮기지 않음). 요약 줄은 이렇다.
```
시작 전: Ran 5411 tests in 1812.301s · FAILED (failures=5, skipped=4)
끝난 뒤: Ran 5443 tests in 1706.802s · FAILED (failures=5, skipped=4)
```

### 실패·오류 이름 전체
전체 시험, 시작 전 (5개):
- test_auto_core_decide.RegistryTests.test_real_registry_is_schema_valid_and_every_hash_matches
- test_dev_pipeline_api_route.BuilderPickRouteTests.test_repository_builder_switch_is_off
- test_dev_pipeline_api_route.PickRouteTests.test_repository_switch_is_off
- test_llm_pilot_pdfcmp.PdfcmpTests.test_script_source_contract
- test_test_only_scheduler_control_plane.TestOnlySchedulerControlPlaneTests.test_os_diagnostic_d_uses_harmless_launcher

전체 시험, 끝난 뒤 (5개):
- test_auto_core_decide.RegistryTests.test_real_registry_is_schema_valid_and_every_hash_matches
- test_dev_pipeline_api_route.BuilderPickRouteTests.test_repository_builder_switch_is_off
- test_dev_pipeline_api_route.PickRouteTests.test_repository_switch_is_off
- test_llm_pilot_pdfcmp.PdfcmpTests.test_script_source_contract
- test_test_only_scheduler_control_plane.TestOnlySchedulerControlPlaneTests.test_os_diagnostic_d_uses_harmless_launcher

`test_auto_core*`, 시작 전 (1개): test_auto_core_decide.RegistryTests.test_real_registry_is_schema_valid_and_every_hash_matches
`test_auto_core*`, 끝난 뒤 (1개): test_auto_core_decide.RegistryTests.test_real_registry_is_schema_valid_and_every_hash_matches

두 번 모두 오류(ERROR)는 0개다. 이름에 `auto_core`가 든 실패 1개(`test_real_registry_is_schema_valid_and_every_hash_matches`, SOXL)는 시작 전에도 있었다. 커밋된 docs/claude/card-evidence-registry.json의 SOXL `trim_target_weight`가 0.1인데 시험은 빈 값을 기대해서 난 것이고, 이 변경과 닿지 않는다.

### 코드를 고치기 전 새 시험 파일
`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_auto_core_tickets_orddt.py"` → Ran 32 tests in 4.513s · FAILED (failures=38) (실패 수는 subTest를 따로 센 값, 메서드로는 26개)

실패한 메서드:
- DecideOrderDayTests.test_e01_a_fill_ordered_after_midnight_is_filled
- DecideOrderDayTests.test_e02_an_unfilled_order_after_midnight_is_unfilled
- DecideOrderDayTests.test_e03_an_undated_order_holds_the_outcome
- DecideOrderDayTests.test_e04_the_hold_is_one_day
- DecideOrderDayTests.test_e05_the_next_sessions_order_is_not_this_tickets_two_days_later
- DecideOrderDayTests.test_e06_a_fill_on_the_day_before_the_issue_day_holds
- DecideOrderDayTests.test_e07_an_undated_fill_beside_an_unfilled_order_holds
- EarlierOrderDayCellTests.test_an_attributed_row_is_left_out_first
- EarlierOrderDayCellTests.test_no_number_or_a_conflict_is_undated_without_a_note
- NewTicketDayTests.test_e08_no_new_ticket_on_a_held_day
- NewTicketDayTests.test_e10_an_unreadable_row_of_the_day_before_holds_one_day
- OrderDayTests.test_n02_an_order_after_midnight_is_the_tickets
- OrderDayTests.test_n03_the_close_itself_counts_and_the_second_after_does_not
- OrderDayTests.test_n05_the_morning_of_the_session_day_is_undated
- OrderDayTests.test_n07_a_later_order_day_is_not_a_candidate
- OrderDayTests.test_n08_an_undated_row_holds_only_with_a_fill_beside_an_unfilled_certain_row
- OrderDayTests.test_n10_weekend_order_days_are_undated
- OrderDayTests.test_n11_saturday_before_the_issue_clock_is_undated_in_the_us_reading
- OrderDayTests.test_n12_monday_after_the_close_clock_is_undated_alone
- OrderDayTests.test_n13_unreadable_clocks
- OrderDayTests.test_n14_winter_time
- OrderDayTests.test_n15_an_early_close
- OrderDayTests.test_n16_the_weekend_daylight_saving_time_ends
- OrderDayTests.test_n18_the_day_before_the_issue_day
- OrderDayTests.test_n19_the_day_before_in_winter
- OrderDayTests.test_n20_the_friday_before_a_saturday_ticket

통과한 메서드: test_e09, test_n01, test_n04, test_n06, test_n09, test_n17.
지시문 5절의 조건(N2·E1·E8 실패, N1·N6·N17 통과)과 맞다. E8은 새 주문표가 1장·상태 `OK`로 나와서 실패했다(제안서 표의 "고치기 전 코드에서는 1장"과 같음).

## (c) 구현 위치
scripts = manage-us-stock-strategy/scripts, tests = manage-us-stock-strategy/tests

| 요구 | 위치 |
|---|---|
| 1. `order_days` | scripts/auto_core_tickets.py:522~537 (마감이 발행일보다 이르면 None 534~535, min(발행일−1, S)~S 536~537) |
| 2. import | scripts/auto_core_tickets.py:27 (`ET`·`US_DAY_CLOSE`·`_kst_moment`) |
| 2. S보다 늦은 행 건너뜀 | 같은 파일 594~596 |
| 2. S보다 이른 행(귀속 먼저, 못 읽으면 '날짜 모름') | 599~604 |
| 2. S 행의 주문번호·충돌·중복·귀속·시각 | 605~616 |
| 2. 발행 시각 못 읽음 | 617~618 |
| 2. 미국 읽기·한국 읽기·확실·날짜 모름 | 619~628 |
| 2. `undated` 반환 | 629~631 |
| 3. `read_outcomes`의 이유·note·불일치 처리 | scripts/auto_core_decide.py:283~285 |
| 3. 푸시 글(종류 그대로 1건) | 같은 파일 711~719 |
| 4. 설명 글 | auto_core_tickets.py 523~529·541~544·563~580·652 · auto_core_decide.py 17~22·221~232·695~696·713~714 · references/auto-core-decision.md 30~44·202~207 · schemas/auto-core-decision.schema.json 95·109(바뀐 스키마 경로는 두 description뿐임을 옛·새 JSON 비교로 확인) |
| 5. 바꾸지 않은 것 | `update_keys`·`attribute_orders`·`reconcile_mismatch`·`issue_time`은 글자도 그대로. `session_close`·`classify_outcome`은 독스트링만. auto_core_reconcile.py·auto_core_replay.py는 diff에 없음 |

새 시험(tests/test_auto_core_tickets_orddt.py)의 줄:

| N | 줄 | N | 줄 | N | 줄 | N | 줄 | E | 줄 |
|---|---|---|---|---|---|---|---|---|---|
| N1 | 88 | N6 | 108 | N11 | 133 | N16 | 161 | E1 | 287 |
| N2 | 91 | N7 | 111 | N12 | 136 | N17 | 173 | E2 | 294 |
| N3 | 94 | N8 | 115 | N13 | 141 | N18 | 177 | E3 | 297 |
| N4 | 99 | N9 | 127 | N14 | 148 | N19 | 183 | E4 | 300 |
| N5 | 104 | N10 | 130 | N15 | 154 | N20 | 187 | E5 | 306 |

E6 312 · E7 315 · E8 350 · E9 354 · E10 362.

표에 없는 시험 2개를 더 넣었다(요구 2의 'S보다 이른 행' 처리: 201행 주문번호 없음·충돌은 note 없이 날짜 모름, 208행 이미 귀속된 행은 먼저 건너뜀). E3·E4·E6·E7은 바뀐 푸시 글이 1건인지도 본다.

## (d) 연결표 새 행 번호 (제안서 10절과 같은 내용, 바뀐 코드에서 다시 확인)
| ① 자료·산출 | ② 만드는 주체 | ③ 읽는 점검 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 |
|---|---|---|---|---|
| ust21150 주문 행 → `outcomes`·`attributed_orders` | scripts/register_auto_core_task.ps1:27 → auto_core_decide.py:217~292 | auto_core_decide.py:731~737(열쇠·원장), portfolio_review_journal.py:644~653(일지) | auto_core_tickets.py:1007~1019 `reissue_block` | auto_core_decide.py:720~721 → docs/claude/scheduled-prompts/auto-core-alert.txt 14·23행(→ auto-core-alert/read.py 30행이 push 줄을 읽음) |
| 일지 `ticket_outcome` | 위와 같음 | score_decision_journal.py:366~371 | '안 넣음'·'미체결' 구분 | 제안서와 같음(이 변경으로 바뀐 행 없음) |
| `ORDER_DATE_UNRESOLVED` 이유 | auto_core_decide.py:283~285 | 같은 파일 711~719 푸시 → auto-core-alert.txt 14·23행 | 그날 새 주문표 없음(708행에서 이유가 `gate0`에 들어감) | 다음 날 decision.json `reasons`, room-digest.txt 24행(이유 첫 항목: 글자 순서라 `ORDER_DATE_UNRESOLVED`가 `OUTCOME_…`보다 먼저 나옴) |

## (e) 이름을 고친 메서드
| 파일 | 옛 이름 | 새 이름 |
|---|---|---|
| test_auto_core_tickets.py OrderWindowTests | test_weekday_ticket_reads_its_issue_day_and_the_next | test_weekday_ticket_reads_the_day_before_and_its_session |
| 같음 | test_saturday_ticket_for_monday_reads_saturday_to_tuesday | test_saturday_ticket_for_monday_reads_friday_to_monday |
| 같음 | test_winter_close_is_six_kst_the_next_day | test_winter_ticket_reads_the_same_days |
| 같음 | test_early_close_uses_the_calendar_close | test_early_close_reads_the_same_days |
| test_auto_core_preon_fix.py SessionCloseBoundTests | test_the_issue_day_bound_is_unchanged | test_the_issue_day_morning_is_not_counted |
| 같음 | test_issue_day_and_last_day_the_same_applies_both_bounds | test_issued_after_midnight_of_its_session_applies_both_bounds |
| test_auto_core_decide.py OrderWindowTests | test_saturday_ticket_for_monday_reads_saturday_to_tuesday | test_saturday_ticket_for_monday_reads_friday_to_monday |
| 같음 | test_weekday_ticket_reads_its_issue_day_and_the_next | test_weekday_ticket_reads_the_day_before_and_its_session |

나머지 17개 메서드는 이름 그대로 값(과 옛 규칙을 말하던 주석)만 고쳤다. 고친 메서드는 합계 25개(test_auto_core_tickets.py 7 · test_auto_core_preon_fix.py 8 · test_auto_core_t1_safety.py 1 · test_auto_core_decide.py 9)이고, 메서드 수는 네 파일 모두 앞뒤가 같다(지운 것·건너뛰게 한 것 없음). 메서드 밖에서는 옛 규칙을 말하던 클래스·모듈 설명 글만 고쳤다.

## (f) 확인 못 한 것
- 00:00~05:00에 넣은 주문이 실제로 어느 주문일로 조회되는지, 예약 주문이 어느 주문일로 찍히는지는 이 작업에서 볼 수 없었다(키움 조회 금지). 제안서 1·7절의 한계 그대로다.
- 실제 decide 실행(auto_core.py)으로는 확인하지 않았다. 모두 가짜 읽기로 돌린 시험 결과다.
- 저장된 30분봉이 worktree에 없어 `test_auto_core*`의 재생 시험 1개(RealDataSmokeTests)는 앞뒤 모두 건너뛰었다. 재생 코드는 이번에 바뀐 함수를 부르지 않는다(auto_core_replay.py에 `classify_outcome`·`read_outcomes`·`ord_dt`가 없음을 기존 시험이 본다).
