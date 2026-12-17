---
id: s7-calgap-judge-report
title: "s7-calgap 독립 Judge 보고 (읽기 전용)"
date: 2026-12-17
judge_worktree: "E:/사업/##금동한/s7-calgap-judge-wt (detached c34f306, 이 보고 파일 밖 변경 0, 커밋 없음)"
target: "Builder worktree E:/사업/##금동한/s7-calgap-wt · 브랜치 worktree-s7-calgap · 기준 02047d9abf30900abce116033cf38bb1add7aa9a · 커밋 c34f306eeba0a96bbb2475ee3228fd49f3065c2d"
source: "docs/claude/s7-calgap-builder-prompt.md 68~74행(확인 1~6) · docs/claude/s7-calgap-judge-prompt.md 9~13행(확인 7~10) — 본 저장소에서 읽기만"
---

## 결론

PASS. 해시만 다른 종가 기록은 이제 "저장 페이지 + 이 실행의 달력"으로 다시 만든 것과 같을 때만 쓰이고, 쓰이는 종가·미확인 꼬리표도 다시 만든 쪽(rebuilt)에서 나온다. 해시가 같을 때와 같은 세기다. 파일 내용으로 만든 반례 13개는 모두 막히거나 다시 만든 값만 나왔다. 동시 쓰기 경쟁(race) 1건은 권고로 둔다(아래 A1).

## 판정표

| # | 항목 | 판정 | 근거 (파일:행은 커밋 c34f306 기준) |
|---|---|---|---|
| 1 | R1: 해시 다름 경로의 source = rebuilt, 해시 같을 때와 같은 세기, 페이지 없음·key 다름·기록 변조·페이지 더함 INVALID, 비활성 달력 미확인 약화 0 | PASS | run_portfolio_exposure_review.py:342~343 `calendar_mismatch`는 앞 검사가 깨끗할 때만 참 · :345~349 해시와 상관없이 `reproduce_history(history, pages_dir, calendar)`, :349 `source = rebuilt` · :350~351 해시 다름 + (오류 또는 페이지 폴더 없음) → `CLOSE_HISTORY_CALENDAR_MISMATCH` 앞붙임 · 대조 key :305~310과 `reproduce_history`·`build_history`·`history_errors` 본문 변경 0(diff) · :356~358 `SESSION_CALENDAR_NOT_ACTIVE`·`CLOSE_HISTORY_PAGES_NOT_VERIFIED` 처리 그대로. 시험 ⓑⓒⓓⓕⓗ와 반례 K2·K4·K5·K7·K8a·K8b·K9 통과 |
| 2 | 파일 쓰기 0, report 칸 수 변화 0 | PASS | 스크립트 diff에 쓰기 호출 없음(+줄의 write_text·rmtree는 모두 시험 파일, 임시 폴더) · report :364~367 변경 0, 시험 ⓐ가 칸 6개와 기록·페이지 바이트 동일을 단언 · 실데이터 읽기 실행 전후 MVLL·NBIS·NTSK·SOXL·SOXX·SPY 기록 sha256 같음, 페이지 파일 수 같음 |
| 3 | R2 ⓐ~ⓗ 존재·통과, 지운 시험·skip 0 | PASS | test_run_portfolio_exposure_review.py:367~498 `CalendarRenewalTests` 7개(ⓐ·ⓔ 한 시험). numstat 시험 파일 +132/−0 · diff에 skip·expectedFailure 0 · 변이 시험: 같은 7개를 기준 코드(02047d9)의 `load_close_histories`로 돌리면 `Ran 7 tests` `FAILED (failures=7)` — 시험이 변경을 실제로 가려냄 |
| 4 | 범위: 두 파일 + 보고서 밖 0 | PASS | `git diff --numstat 02047d9 c34f306`: docs/claude/s7-calgap-report.md 91/0 · run_portfolio_exposure_review.py 9/3 · test_run_portfolio_exposure_review.py 132/0 |
| 5 | 시험 여섯 명령 직접 실행 OK, 소스 ASCII | PASS (넷째 명령은 지시문 결함) | 아래 '시험 실행' 출력. 넷째 명령은 이름 맞는 파일이 없어 0개(지시문 결함, Builder 잘못 아님) → 같은 소비자를 덮는 `test_score*.py` 76 OK · `test_journal_score*.py` 21 OK로 대신함. 스크립트 비ASCII 줄 0, 새로 더한 줄 비ASCII 0(시험 파일 비ASCII 14줄은 기준에도 그대로 14줄) · 줄 끝 CRLF 0 → 0(일괄 변환 없음) |
| 6 | 절대 안전 | PASS | 스크립트 변경은 읽기 경로 1곳뿐, 새 import·네트워크·키움 호출·쓰기 0 · 권한 표지(order_authority·quantity_authority·execution_quantity) 줄 diff 0 · 비밀·토큰 경로를 여는 새 코드 0 · tools/dev_pipeline/authority-paths.txt diff 0 |
| 7 | 반례: 이 실행의 달력으로 다시 만들 수 없는 종가가 해시만 다른 기록으로 OK 진입 | PASS (파일 내용 반례 0) · 동시 쓰기 경쟁 1건은 권고 A1 | 아래 '반례' 표. 고정된 파일 상태에서는 진입 길 없음 |
| 8 | score_decision_journal.py 판정이 같은 방향으로만 바뀜(검사 약화 0) | PASS | score_decision_journal.py diff 0 · :149(SPY 기준 종가)·:717이 같은 함수를 부름 · 반례 K10: 해시가 같으면 기준 코드와 새 코드 결과 완전 동일 · 해시 다름에서 바뀌는 것은 INVALID→OK(다시 만든 것과 같을 때만)와 INVALID 오류 목록이 길어지는 것뿐 · `CLOSE_HISTORY_CALENDAR_MISMATCH`를 그대로 비교하는 소비자는 scripts·tests에 없음(기준 02047d9 git grep) · `test_score*.py`·`test_journal_score*.py` OK |
| 9 | 고점 규칙 D5·`_sold_symbol_gap` 그대로 | PASS | portfolio_exposure.py diff 0 · :797~804(`_sold_symbol_gap` 조건 뒤 "D5: a missing close is never skipped" → EQUITY_GAP) · `_sold_symbol_gap` 정의 :638 그대로 |
| 10 | 새 위험 | 권고 3건 | A1~A3 (아래) |

## 시험 실행 (Judge worktree 루트, 2026-12-17 10:0x KST, Python 3.15.2, 출력 그대로)

```
=== test_run_portfolio_exposure_review*.py
Ran 36 tests in 4.276s
OK
=== test_portfolio_exposure*.py
Ran 154 tests in 1.478s
OK
=== test_regular_session_close_history.py
Ran 21 tests in 0.603s
OK
=== test_score_decision_journal*.py
Ran 0 tests in 0.000s
NO TESTS RAN
=== test_s7_calendar_binding*.py
Ran 10 tests in 0.938s
OK
=== test_language_contract.py
Ran 2 tests in 0.735s
OK
=== test_score*.py
Ran 76 tests in 0.997s
OK
=== test_journal_score*.py
Ran 21 tests in 4.038s
OK
```

Builder 보고 (c)의 시험 개수(36·154·21·0·10·2·76·21)와 같다.

## 반례 (worktree 밖 임시 폴더의 임시 시험 파일, unittest 실행 뒤 삭제)

준비: 기존 도우미로 달력 A(SESSION_2026, ACTIVE)에서 SOXL 기록·페이지를 만든 뒤 달력 B(9ae0810f…, 저장소 조각)를 ACTIVE로 켜고, B를 고친 사본 달력 또는 고친 기록으로 `runner.load_close_histories`를 직접 부름. 16개 + Builder 시험 7개 = `Ran 23 tests` `OK`.

| 반례 | 내용 | 결과 |
|---|---|---|
| K0 | 고치지 않은 B (대조군) | OK, 미확인 0, 종가 70 |
| K1 | 바뀐 종가: 기록 한 종가를 바꾸고 해시 다시 계산 | INVALID [MISMATCH, NOT_REPRODUCIBLE] |
| K2 | 빠진 세션: B에서 기록 범위 안 세션 하나 지움 | INVALID (NOT_REPRODUCIBLE) |
| K3 | 더한 세션: B에 기록 범위 안 주말 날짜를 더함(그날 봉 없음) | OK이지만 그 날짜 종가는 없음 · 나온 종가 = rebuilt 종가와 동일 → 다시 만들 수 없는 종가 진입 아님(빠진 종가는 하류 D5가 EQUITY_GAP으로 막음, portfolio_exposure.py:800~804). 해시 같은 경로와 같은 처리 |
| K4 | 다른 꼬리표(달력): 한 세션 close_type 바꿈 | INVALID [MISMATCH, NOT_REPRODUCIBLE] |
| K5 | 조기 마감: 한 세션 core_close_at 16:00→13:00 | INVALID (첫 오류 MISMATCH) |
| K6 | 시간대만 바꿈(봉 이름 같음) | OK, 그 세션에 BAR_LABEL_TIMEZONE_UNVERIFIED_FOR_UTC_OFFSET 꼬리표 유지(rebuilt에서 옴) |
| K7 | B가 비활성 | OK, 70세션 모두 SESSION_CALENDAR_NOT_ACTIVE |
| K8a | 빠진 세션(기록): 기록에서 세션 하나 빼고 개수·해시 다시 맞춤 | INVALID [MISMATCH, NOT_REPRODUCIBLE] |
| K8b | 다른 꼬리표(기록): 기록의 close_type 바꾸고 해시 다시 계산 | INVALID |
| K8c | 기록에 미확인 꼬리표를 덧붙이고 해시 다시 계산 | OK, 미확인 0 — 꼬리표는 저장 파일이 아니라 이 실행 달력의 rebuilt에서 정함(:319~320 docstring, 해시 같은 경로와 동일). 종가 진입 아님 |
| K9 | pages/SOXL이 폴더가 아니라 파일 | INVALID [MISMATCH] |
| K10 | 해시 같은 경로에서 기준 코드 vs 새 코드 | 결과 세 값(closes·unverified·report) 완전 동일 |
| R1~R3 | 경쟁: pages 폴더가 is_dir() 두 번째와 세 번째 호출 사이에 생김(Path.is_dir 흉내) + 기록 종가 변조 | 새 코드 해시 다름 경로: OK·변조 종가 사용·reproduced_from_pages True (R1) / 기준 코드 해시 다름: INVALID (R2) / 기준 코드 해시 같음: OK·변조 종가 사용 (R3, 기존부터 있던 같은 종류) → 권고 A1 |

## 보충 — 실제 운영 폴더 읽기 전용 대조 (판정 근거 아님, 병합 뒤 확인의 예측)

2026-12-17 10:07:56 KST, Judge worktree 코드 + 본 저장소 통합 권한(활성 달력 9ae0810f ACTIVE) + workspace/outputs/regular-session-closes 읽기만(전후 sha256 같음):

| 기호 | 저장 기록 달력 | 기준 코드 | 새 코드 |
|---|---|---|---|
| MVLL | 2421eeb7 | INVALID [CLOSE_HISTORY_CALENDAR_MISMATCH] | OK · 140세션(마지막 2026-10-20) · 미확인 0 |
| NBIS | 2421eeb7 | INVALID [CLOSE_HISTORY_CALENDAR_MISMATCH] | OK · 141세션(마지막 2026-10-21) · 미확인 0 |
| NTSK | 2421eeb7 | INVALID [CLOSE_HISTORY_CALENDAR_MISMATCH] | OK · 116세션(마지막 2026-12-04) · 미확인 0 |
| SOXL·SOXX·SPY | 9ae0810f | OK 180세션 | OK 180세션 (변화 없음) |

판 종목 세 기록 모두 새 달력으로 페이지에서 다시 만든 것과 같다. 병합 뒤 다음 자동 코어에서 close_histories OK가 예상된다(검토선 EVALUATED 여부는 그 실행 결과로 확인 — 확인 필요).

## 권고 (FAIL 아님)

- A1 (경쟁): `pages_dir.is_dir()`를 한 기호에 최대 5번(:339·:345·:350·:356·:367) 따로 부른다. 폴더가 :345와 :350 사이에 생기면 해시 다른 기록이 다시 만들기 없이 OK로 들어간다(R1). 같은 종류의 경쟁은 해시 같은 경로에 기준 코드부터 있었다(R3, :345와 :356 사이). 운영에서는 자동 코어가 수집(collect_30m.ps1) → 기록 갱신 → 검토를 한 프로세스에서 차례로 하므로(auto_core.py:8~10·:310~321·:327~347·:463) 이 틈에 폴더를 만드는 쓰기 주체가 없어 판정에 넣지 않았다. 다음 일반 변경 때 반복문 첫머리에서 `has_pages = pages_dir.is_dir()` 한 번만 읽어 다섯 곳에 쓰면 두 경로 모두 닫힌다(한 줄 수준, 권한 등급 파일이라 수동 경로).
- A2 (지시문 결함): Builder 지시문 60행 넷째 시험 명령 `-p "test_score_decision_journal*.py"`는 맞는 파일이 없어 0개를 돌린다(종료 코드 5). 다음 지시문부터 `test_score*.py`·`test_journal_score*.py`로 바꾼다.
- A3 (보이기): review의 close_histories 칸에는 "옛 달력 기록을 이 실행 달력으로 다시 만들어 맞춤"이라는 표시가 없다(history_hash는 옛 값 그대로, 지시문 34행이 칸 추가를 막음). 판 종목 기록 파일은 다시 쓰지 않으므로 이 상태가 계속된다. 필요하면 별도 안건으로 표시 칸을 검토한다.

## 하지 않은 것

Builder worktree·본 저장소 파일 수정 0(본 저장소에는 `git worktree add --detach`로 이 Judge worktree 메타데이터만 생김) · 커밋·병합·push 0 · `python -c` 0 · 주문·키움 도구 0 · 비밀 읽기 0 · 정책·상태·일지·종가 기록 쓰기 0 · auto_core.py 실행 0 · 임시 시험 파일은 실행 뒤 삭제.

VERDICT: PASS
