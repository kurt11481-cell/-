---
id: s7-calgap-report
title: "s7-calgap Builder 보고 — 달력 해시만 다를 때 저장 페이지로 다시 만들어 맞으면 쓰기"
date: 2026-12-17
source: "docs/claude/s7-calgap-builder-prompt.md (본 저장소, 읽기만)"
---

권한 표지 4종 줄 변경 없음. 주문·키움 호출·정책·상태·일지·원장·종가 기록·페이지·달력 파일 쓰기 없음.

## (a) 고친 자리

- R1 `manage-us-stock-strategy/scripts/run_portfolio_exposure_review.py`
  - 320~322행: docstring에 "A calendar-hash mismatch is resolved only by reproducing the history from the saved pages with this run's calendar; without pages, or when the rebuilt history differs, the history stays invalid." 추가.
  - 342~343행: 달력 해시 다름을 바로 오류로 넣지 않고 `calendar_mismatch`로 표시(앞선 `history_errors`·기호 대조가 깨끗할 때만 참).
  - 345~349행: 해시가 같든 다르든 같은 경로로 `reproduce_history(history, pages_dir, calendar)`(이 실행의 달력)를 부르고 `source = rebuilt`(349행). 대조는 기존 `key()`(305~310행) 그대로.
  - 350~351행: 해시 다름 + (다시 만들기 오류 또는 페이지 폴더 없음) → `["CLOSE_HISTORY_CALENDAR_MISMATCH"] + <reproduce 오류>`로 INVALID. 페이지 없으면 `["CLOSE_HISTORY_CALENDAR_MISMATCH"]`.
  - 그 아래(종가·미확인 이유·`SESSION_CALENDAR_NOT_ACTIVE`·`CLOSE_HISTORY_PAGES_NOT_VERIFIED`·report 칸 6개)는 바꾸지 않음. `reproduce_history`·`build_history`·`history_errors` 본문 변경 없음. 소스 ASCII.
- R2 `manage-us-stock-strategy/tests/test_run_portfolio_exposure_review.py` 367~496행: 새 클래스 `CalendarRenewalTests(RunnerCase)`.
  - 달력 B = 저장소 조각 `SESSION_RENEWED`(9ae0810f…, git 추적). `test_s7_calendar_binding.build_authority_root(..., session_hash=<B>, extra_calendars=(SESSION_2026,))`로 켬.
  - 달력 B 조각의 `generated_at`이 2026-12-14라서, 이 클래스만 활성 시각을 2026-12-15, 실행 시계와 `rsch.load_production_snapshot`의 시각을 2026-12-16으로 둔다(그 전 시각이면 통합 권한 로더가 TEMPORAL_VIOLATION). 평가 세션은 기존과 같은 2026-09-30.
  - `test_s7_calendar_binding.py`는 고치지 않음. 기존 도우미(`write_state`·`write_default_histories`·`run_review`)를 재사용.

## (b) 새 시험

| 지시문 | 시험 이름 |
|---|---|
| ⓐ·ⓔ | `test_a_history_from_the_previous_calendar_is_reproduced_with_the_renewed_calendar` (OK·종가 같음·`required_price_missing` 사유 없음·report 칸 6개·기록/페이지 바이트 같음) |
| ⓑ | `test_calendar_mismatch_without_pages_stays_invalid` |
| ⓒ | `test_calendar_mismatch_with_an_edited_history_is_invalid` |
| ⓓ | `test_calendar_mismatch_with_an_extra_page_is_invalid` |
| ⓕ | `test_renewed_calendar_that_is_not_active_leaves_closes_unverified` |
| ⓖ | `test_a_calendar_with_other_sessions_cannot_reproduce_the_history` |
| ⓗ | `test_rebuilt_history_is_the_source_when_the_calendar_hash_differs` |

고치기 전 코드(기준 커밋의 run_portfolio_exposure_review.py)로 이 7개를 돌리면 7개 모두 FAIL(`Ran 7 tests` / `FAILED (failures=7)`) — 고친 코드로는 7개 OK.

## (c) 시험 여섯 명령 결과 (worktree 루트에서 직접 실행)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_run_portfolio_exposure_review*.py"
Ran 36 tests in 3.822s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_portfolio_exposure*.py"
Ran 154 tests in 1.243s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_regular_session_close_history.py"
Ran 21 tests in 0.502s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_score_decision_journal*.py"
Ran 0 tests in 0.000s
NO TESTS RAN
(종료 코드 5)
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_s7_calendar_binding*.py"
Ran 10 tests in 0.757s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 0.855s
OK
```

지시문 넷째 명령은 이름이 맞는 시험 파일이 없어 0개가 돌았다(`tests/`에 `test_score_decision_journal*.py` 파일 없음 — 지시문 결함). 같은 소비자(score_decision_journal.py 149·717행)를 덮는 시험을 덧붙여 직접 돌렸다:

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_score*.py"
Ran 76 tests in 0.807s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_journal_score*.py"
Ran 21 tests in 3.563s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_decision_journal_cards.py"
Ran 36 tests in 0.941s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_auto_core_tickets.py"
Ran 63 tests in 2.635s
OK
```

## (d) 기준과 범위

기준 = `02047d9abf30900abce116033cf38bb1add7aa9a` (본 저장소 codex/master-recovery-expansion HEAD가 시작 때 이 값 그대로).

```
 docs/claude/s7-calgap-report.md                    |  91 ++++++++++++++
 .../scripts/run_portfolio_exposure_review.py       |  12 +-
 .../tests/test_run_portfolio_exposure_review.py    | 132 +++++++++++++++++++++
 3 files changed, 232 insertions(+), 3 deletions(-)
```

## (e) 바꾼 기존 단언

없음. grep(`CLOSE_HISTORY_CALENDAR_MISMATCH`·`load_close_histories`·`reproduce_history`, scripts·tests): scripts 소비자는 run_portfolio_exposure_review.py와 score_decision_journal.py(141·149·703·717행, 같은 함수 호출)뿐이고, tests에는 이 세 이름을 쓰는 기존 단언이 없었다.
