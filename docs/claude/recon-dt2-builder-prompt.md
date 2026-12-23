---
id: recon-dt2-builder-prompt
title: "주문표 결과를 셀 때 주문일을 미국 날짜로 읽기 — recon-dt2 Builder"
date: 2026-12-23
class: "K3 수동 경로. 회사PC worktree Builder(Opus) → 별도 읽기 전용 Judge(Opus) → 병합은 사장 PowerShell"
source: "docs/claude/recon-dt2-proposal-2026-12-23.md. 착수 승인 기록은 그 문서 0절(기록이 없으면 시작하지 않는다)"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장 파일 쓰기 없음 · auto_core.py 실행 없음"
---

## 1. 목표
주문표 결과를 세는 코드가 ust21150의 `ord_dt`를 미국 거래일로 읽게 한다. 발행·가격·수량·관문은 바꾸지 않는다.

먼저 읽을 것: 제안서 전체 · auto_core_tickets.py 16~34·469~690행 · auto_core_decide.py 1~30·210~286·686~724행 · auto_core_reconcile.py 93~98·261~346행(읽기만) · 아래 4절의 시험들.

기준: 시작할 때 `codex/master-recovery-expansion`의 끝 커밋. 이 글의 행 번호는 fc86468 기준이다. `git diff --stat fc86468 HEAD -- manage-us-stock-strategy`에 아래 파일이 나오면 시작하지 말고 멈춰 보고한다. 기준 커밋을 보고 첫 줄에 적는다.

## 2. 바꿀 파일 (이 10개만)
기존 8개는 저장소 안 LF·작업본 CRLF다(i/lf w/crlf). 한 파일 안에서 줄바꿈을 섞지 않는다.
- manage-us-stock-strategy/scripts/auto_core_tickets.py
- manage-us-stock-strategy/scripts/auto_core_decide.py
- manage-us-stock-strategy/schemas/auto-core-decision.schema.json (설명 글 2곳만)
- manage-us-stock-strategy/references/auto-core-decision.md
- manage-us-stock-strategy/tests/test_auto_core_tickets.py
- manage-us-stock-strategy/tests/test_auto_core_preon_fix.py
- manage-us-stock-strategy/tests/test_auto_core_t1_safety.py
- manage-us-stock-strategy/tests/test_auto_core_decide.py
- manage-us-stock-strategy/tests/test_auto_core_tickets_orddt.py (새)
- docs/claude/recon-dt2-report.md (새)

## 3. 구현 요구
S = `ticket["session"]`, I = `ticket["issued_day"]`.
1. `order_days`: 세션이 달력에 없으면 None, 세션 마감의 KST 날짜 < I이면 None(지금과 같음). 아니면 min(I − 1일, S)부터 S까지의 날짜 목록. 함수 이름을 바꾸지 않는다.
2. `ticket_rows`: auto_core_reconcile의 `ET`·`US_DAY_CLOSE`·`_kst_moment`를 import해서 쓴다(같은 계산을 새로 쓰지 않는다. auto_core_reconcile.py는 고치지 않는다).
   - 후보 = 같은 종목·방향이고 `ord_dt` ≤ S인 행. S보다 늦은 행은 주문번호·시각을 보기 전에 건너뛴다.
   - `ord_dt` < S인 행: 이미 귀속된 행이면 먼저 건너뛴다. 주문번호가 없거나, 같은 번호의 다른 행과 충돌하거나, 주문 시각을 못 읽으면 '날짜 모름'으로 둔다(note를 세우지 않는다).
   - `ord_dt` = S인 행: 주문번호 없음·중복 충돌·같은 행 두 번·이미 귀속된 행 처리는 지금 순서 그대로. 주문 시각을 못 읽으면 `ORD_TIME_UNREADABLE`.
   - 위에서 걸러지지 않은 행이 있는데 발행 시각을 못 읽으면 `ISSUED_AT_UNREADABLE`.
   - 발행 일시 = I + 발행 시각(KST). D = 그 행의 `ord_dt`. 미국 읽기 = `_kst_moment(시계, D, D−1 20:00 ET, D 20:00 ET, low_open=True)`. 한국 읽기 = D + 시계(KST). 미국 읽기가 None이면(서머타임이 바뀌는 일요일에 생김) 창 안에 들지 않은 것으로 보고 한국 읽기만 쓴다.
   - D = S이고 발행 일시 ≤ 미국 읽기 ≤ `close_at`이면 이 주문표 것으로 셈(확실).
   - 세지 않은 행 중 두 읽기의 하나라도 발행 일시 이상 `close_at` 이하면 '날짜 모름'이다.
   - 정상 반환에 `"undated"`(bool)를 더한다: 날짜 모름 행이 있고, 아래 둘 중 하나면 True — ① 센 행이 0개 ② 센 행의 `cntr_qty`가 모두 0인데, 날짜 모름 행 중 `cntr_qty`가 0이 아니거나 못 읽는 것이 있음. note가 있는 반환 모양 `{"rows": [], "orders": [], "note": …}`는 그대로.
3. `read_outcomes`: `chosen["undated"]`이면 outcome의 `note`를 `ORDER_DATE_UNRESOLVED`로, reasons에 `ORDER_DATE_UNRESOLVED:<ticket_id>`를 더하고, `reconcile_mismatch`를 True로 둔다. 그 뒤는 지금의 대조 불일치 처리(reasons·일지 제외·열쇠·원장)가 그대로 한다. 푸시 종류는 `OUTCOME_MISMATCH_WITH_RECONCILE` 그대로 1건이고, reasons에 `ORDER_DATE_UNRESOLVED`가 있을 때만 글을 "주문 날짜를 정하지 못함 — 그 주문표 결과는 기록 안 함, 오늘 새 주문표 없음. 그 종목 주문을 키움에서 확인"으로 바꾼다(그 파일의 \u 표기 관례대로). `timedelta`를 쓰지 않는다(test_auto_core_replay.py 166~184행).
4. 설명 글: 두 파일의 독스트링·주석에서 "KST order day"·"KST day of its session's close"라고 적힌 주문일 설명(tickets 521~534·537~541·557~570·634행 근처, decide 17·217~227·687~689행 근처), references 29~38행과 189~194행(`ORDER_DATE_UNRESOLVED`도 일지에 쓰지 않고 열쇠를 그대로 둔다는 말), 스키마 95·109행의 description. 스키마에서 description 글자 말고는 바꾸지 않는다.
5. 바꾸지 않는 것: `classify_outcome`·`update_keys`·`reconcile_mismatch`·`attribute_orders`·`session_close`의 계산, G0~G5, 스키마의 enum·required, auto_core_reconcile.py, auto_core_replay.py.

## 4. 고쳐도 되는 기존 단언 (25개 메서드. 이 값으로만, 느슨하게 하지 않음)
메서드 이름이 옛 규칙을 말하면(예: `reads_saturday_to_tuesday`) 이름과 주석도 새 규칙대로 고친다. 고친 이름은 보고에 옛 이름과 나란히 적는다.

test_auto_core_tickets.py
| 메서드 | 새 값 |
|---|---|
| OrderWindowTests.test_weekday_ticket_reads_its_issue_day_and_the_next | `["2026-10-13", "2026-10-14"]` |
| …test_saturday_ticket_for_monday_reads_saturday_to_tuesday | 10-16·17·18·19 |
| …test_winter_close_is_six_kst_the_next_day | 11-06·07·08·09 |
| …test_early_close_uses_the_calendar_close | 차례로 11-26·27, 11-24·25·26·27, 11-26·27 |
| OrderAttributionTests.test_issue_day_rows_before_the_issue_time_are_left_out | 5번 행의 ord_dt를 2026-10-14로, 4번 행 시각을 `173000`으로(붙여 쓴 꼴 확인 유지). 남는 것은 4·5번(둘 다 2026-10-14). 3번(074500)은 빠짐 |
| …test_attributed_rows_are_left_out | 행 1개(2026-10-14 · 00:30:00). 원장에 (2026-10-13, 같은 번호)가 있으면 남고, (2026-10-14, 같은 번호)가 있으면 빠져 `not_entered` |
| …test_unreadable_cells_fail_closed | 첫 행 ord_dt 2026-10-14. 마지막 단언: ord_dt 2026-10-14 · 00:30이고 발행 시각을 못 읽으면 note `ISSUED_AT_UNREADABLE`, orders `[]` |

test_auto_core_preon_fix.py
| 메서드 | 새 값 |
|---|---|
| SessionCloseBoundTests.test_a_row_after_the_summer_close_is_left_out | 행과 기대 ord_dt를 2026-10-14로(시각·결과 그대로) |
| …test_the_winter_close_is_06_00 | ord_dt 2026-11-04로 |
| …test_an_early_close_uses_its_own_time | ord_dt 2026-11-27로 |
| …test_an_unreadable_order_time_on_the_last_day_is_unknown | ord_dt 2026-10-14로 |
| …test_the_issue_day_bound_is_unchanged | 07:44:59·07:45:00·23:30:00 중 `["0000003"]`만 남음 |
| …test_issue_day_and_last_day_the_same_applies_both_bounds | `order_days` = `["2026-10-14"]`, 행 ord_dt 2026-10-14로, 결과 `["0000002"]` 그대로 |
| ReadOutcomesCloseTests.test_a_row_after_the_close_is_not_the_tickets | 가짜 읽기 키 `20261001`, 귀속 ord_dt 2026-10-01 |
| …test_an_unreadable_last_day_time_leaves_the_ticket_open | 가짜 읽기 키 `20261001` |

test_auto_core_t1_safety.py
| 메서드 | 새 값 |
|---|---|
| DuplicateOrderNumberTests.test_f2_same_number_on_another_day_is_not_a_duplicate | note None 그대로, orders 개수 2 → 1(다음 주문일 행은 후보가 아님) |

test_auto_core_decide.py
| 메서드 | 새 값 |
|---|---|
| OrderWindowTests.test_saturday_ticket_for_monday_reads_saturday_to_tuesday | 읽은 날 20261016·17·18·19 |
| …test_weekday_ticket_reads_its_issue_day_and_the_next | `["20261013", "20261014"]` |
| …test_monday_holiday_is_a_no_new_session_day_then_wednesday_classifies | 20261016·17·18·19·20 |
| …test_a_ticket_left_by_a_failed_read_waits_for_the_next_new_session | 20261015·16·17·18·19·20 |
| OrderAttributionTests.test_a_row_entered_after_midnight_counts_only_for_its_ticket | 새벽 행의 읽기 키 `20261014`, 귀속 ord_dt 2026-10-14, 읽은 날 `["20261013", "20261014"]`·`["20261014", "20261015"]` |
| …test_the_ledger_alone_keeps_a_later_row_out_across_a_hold_day | 읽기 키 `20261014`, 귀속 ord_dt 2026-10-14, 읽은 날 `["20261014", "20261015"]` |
| …test_compare_mode_keeps_no_list | 주문 시각 08:10:00 → 18:10:00(08:10은 이제 '날짜 모름') |
| …test_within_one_run_a_row_counts_once_in_both_modes | 읽기 키 `20261013`, 귀속 ord_dt 2026-10-13 |
| …test_an_outcome_that_disagrees_with_t1_adds_nothing | 읽기 키 `20261014` |

이 표에 없는 기존 단언이 깨지면 고치지 말고 멈춰 보고한다.

## 5. 새 시험
제안서 5절 표 N1~N20·E1~E10을 하나씩 `test_auto_core_tickets_orddt.py`에 쓴다. 표의 줄마다 메서드 1개 이상, 이름은 `test_n01_…`~`test_n20_…`, `test_e01_…`~`test_e10_…`. 보류 여부는 `bool(결과.get("undated"))`로 읽는다. 기대값을 바꾸지 않는다. 기대대로 안 나오면 시험을 고치지 말고 멈춰 보고한다. decide를 거치는 E1~E10은 test_auto_core_decide.py의 `Env`·`FakeReader`를 재사용한다(실제 키움·네트워크 없음).

순서: 새 시험 파일을 먼저 쓰고, **코드를 고치기 전에** 한 번 돌려 실패·오류 이름을 보고 (b)에 적는다(N2·E1·E8은 여기서 실패하고 N1·N6·N17은 통과해야 시험이 새 규칙을 보는 것이다. 다르면 멈춰 보고한다).

## 6. 지킬 것 (어기면 Judge FAIL)
- `auto_core.py`·`reconcile_broker_state.py apply`·작업 등록 스크립트·`kiwoomcli`를 실행하지 않는다. 예약 작업을 만들거나 바꾸거나 돌리지 않는다. 키움 도구를 부르지 않는다.
- 상태·정책·일지 파일을 쓰지 않고, 비밀(.env·토큰·계좌번호)을 읽지 않는다.
- 권한 표지 4종이 든 줄을 만들거나 지우거나 바꾸지 않는다. 보고에도 그 글자를 쓰지 않고 '권한 표지 4종 줄 변경 없음'이라고 적는다.
- 기존 시험을 지우거나 건너뛰지 않는다.
- push·병합·브랜치 삭제를 하지 않는다. 커밋은 자기 worktree 브랜치 `worktree-recon-dt2`에만 1개.
- 검사: 시작 전과 끝난 뒤에 아래를 글자 그대로 돌려 실패 이름을 견준다. 새 실패 0이어야 한다. 환경 변수나 -B를 앞에 붙이지 않는다. 시작 전 결과는 새 시험 파일을 만들기 전에 잰다.
  - `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_auto_core*"`
  - `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_score_ticket_outcomes.py"`
  - `python -m unittest discover -s manage-us-stock-strategy/tests` (전체. 앞뒤 한 번씩, 실패·오류 이름을 보고에 모두 적는다 — Judge가 이 목록을 기준으로 쓴다)

## 7. 연결표
제안서 10절과 같다. ②③⑤의 파일:행이 바뀐 코드에서도 맞는지 보고 (d)에 새 행 번호로 적는다.

## 8. 보고 docs/claude/recon-dt2-report.md
(a) 바꾼 파일과 `git diff --stat` 출력 그대로 (b) 세 시험 명령의 앞뒤 출력 끝 3줄, 실패·오류 이름 전체와 비교, 코드 고치기 전 새 시험 파일의 실패 이름 (c) 구현 요구 1~5와 N1~N20·E1~E10의 위치(파일:행) (d) 연결표 새 행 번호 (e) 고친 메서드의 옛 이름·새 이름 (f) 확인 못 한 것. '예상'·'미실행' 문장을 쓰지 않는다. 커밋 번호 말고는 해시를 쓰지 않고, 계좌 금액·보유 수량도 쓰지 않는다.
