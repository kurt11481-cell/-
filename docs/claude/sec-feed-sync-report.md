---
id: sec-feed-sync-report
title: "SEC 공시 수집 대상을 관심 명단·보유에서 실행 때마다 계산하기 (sec-feed-sync) — Builder 보고"
date: 2026-12-06
source: docs/claude/sec-feed-sync-builder-prompt.md
class: general
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드·관심 명단 쓰기 없음(읽기만) · 예약 작업·Windows 작업 스케줄러 변경 없음 · run_sec_scheduled_shadow.ps1 변경 없음"
---

## 요약
SEC 섀도 수집기가 규칙 파일의 고정 목록 대신, 실행할 때마다 `MRVL·NBIS` → 관심 명단 members(정렬) → 실제 보유(ETF 5종 제외, MVLL 보유 시 MRVL 포함, 정렬) 순으로 대상을 계산한다. 통합 점검 80~83행의 `exp` 식과 같은 집합이다(시험으로 확인). 출처가 깨지면 `SEC_SOURCE_INVALID`(`DYNAMIC_WATCHLIST_SOURCE_INVALID:<이유>`)로 네트워크 요청·출력 폴더 만들기 전에 멈추고, 고정 목록으로 대신 돌지 않는다.

## (a) 바꾼 함수와 행
manage-us-stock-strategy/assets/sec-official-event-intake-rules-v0.1.json
- 3~7행: `corporate_watchlist`·`holdings`·`watch` 세 키 삭제, `dynamic_watchlist` 블록(사양 1 글자 그대로) 추가. 나머지 키 그대로.

manage-us-stock-strategy/scripts/sec_official_event_intake.py (ASCII·CRLF 유지)
- 53행: 새 상수 `DEFAULT_REGISTRY_PATH`.
- 368~370행: `DYNAMIC_WATCHLIST_MODE`·`DYNAMIC_WATCHLIST_KEYS`·`DYNAMIC_SYMBOL_PATTERN`(`^[A-Z][A-Z0-9.\-]{0,9}$`).
- 373~402행: 도움 함수 `_dynamic_source_error`·`_dynamic_symbol`·`_dynamic_symbol_list`·`_read_dynamic_json`(파일을 한 번 읽고 그 바이트의 sha256을 함께 돌려줌).
- 405~465행: `_resolve_watchlist_rules` — 사양 2 계산식, 사양 3 실패 처리. 결과는 기존 `validated_watchlist_groups`(바꾸지 않음)로 검사. 상태 파일은 holdings 키와 값의 참/거짓만 쓰고 아무 값도 옮겨 쓰지 않는다.
- 468~476행: 공개 함수 `resolve_watchlist_rules(rules, *, registry_path=DEFAULT_REGISTRY_PATH, portfolio_path=DEFAULT_PORTFOLIO_PATH) -> dict`. `dynamic_watchlist`가 없으면 rules를 그대로(같은 객체) 돌려준다.
- 881행 `_dashboard_symbol_groups`: rules가 없을 때 기본 규칙 파일도 계산을 거친다.
- 1114~ `run_pipeline`: 새 인자 `registry_path`(기본 상수), 1136~1140행에서 한 번 계산 → 대상 조회·`normalize_submissions`(route_materiality)·대시보드 모델(1248행 `"rules": rules`)이 모두 그 결과를 쓴다. 출력 폴더 만들기(1145행 mkdir)와 SEC 요청보다 앞.
- 1340행: `rules_hashes` = 규칙 파일(첫 키) + 등록부 파일 이름·sha256(계산할 때 읽은 바이트 기준). 고정 모드에서는 등록부를 읽지 않으므로 규칙 파일 하나만. 상태 파일 해시는 기존 protected_input_hashes에 있으므로 더하지 않음.
- 판정 규칙 글자(route_materiality·8-K 항목 표), ALLOWED_HOSTS·요청 간격, main() 인자 줄, 권한 표지 이름이 든 기존 줄은 손대지 않았다.

manage-us-stock-strategy/scripts/sec_scheduled_shadow.py (ASCII·CRLF 유지)
- 20~33행: 가져오기에 `DEFAULT_PORTFOLIO_PATH`·`DEFAULT_REGISTRY_PATH`·`resolve_watchlist_rules` 추가.
- 144행 새 `load_canonical_rules()` — 규칙 파일 + 등록부 + 상태로 계산(모듈 상수를 써서 시험에서 바꿔 끼울 수 있음).
- 153행 `canonical_watchlist(rules=None)`, 162행 `is_canonical_successful_run(run, watchlist=None)` — 넘겨받은 값을 쓴다. 실패 코드는 기존대로 `SEC_SOURCE_INVALID`/`CANONICAL_WATCHLIST_INVALID`.
- 173행 `discover_latest_compatible_successful_run(..., rules=None)` — 비교할 SEC 실행이 처음 나올 때 한 번만 계산(192행), 후보마다 다시 읽지 않는다.
- 350·375행 `build_scheduled_dashboard_model(current, summary, rules=None)` → 모델의 `rules`.
- 379~391행 `write_scheduled_artifacts(output_root, current_run_id, rules=None)` — 시작에서 한 번 계산(파일 쓰기 전)해 대시보드 모델로 넘김.
- 398행 `latest_known_summary(..., rules=None)` → discover로 전달.
- 한 프로세스는 성공 경로(`--current-run-id`) 또는 실패 경로(`--failure-code`) 하나만 타므로 계산은 프로세스당 최대 한 번. 증분 비교 `runs_are_compatible`(137행 비교)은 바꾸지 않음(사양 7).

시험 파일
- test_sec_official_event_intake.py: 저장소 규칙 파일 대신 시험 안 고정 상수 `FIXED_RULES`(세 고정 키, 이전 값 그대로)를 쓰게 함 — `setUpClass`, `run_mock_pipeline`(임시 rules.json을 쓰고 `rules_path`·없는 `registry_path`를 넘김), `dashboard_outputs`(`"rules": self.rules`), `test_artifact_provenance_and_schemas`(비교 대상 = 그 실행이 쓴 임시 rules.json 해시). 단언은 빼지 않았다.
- test_sec_scheduled_shadow.py: `write_scheduled_artifacts`·`latest_known_summary`·`discover_latest_compatible_successful_run`을 부르는 시험(14·15·16·17c·24·25·26·27·28·36)에 `FIXED_RULES`를 넘김. 17b는 고정 상수와 임시 규칙 파일로 기본 경로 읽기를 확인(같은 단언 유지).
- 새 fixture 파일 없음. 실제 등록부·상태 파일을 읽는 시험 없음(가짜 등록부·상태는 임시 폴더).

## (b) 시험
새 시험
- intake `test_repo_rules_file_uses_dynamic_watchlist_block` — 저장소 규칙 파일이 JSON으로 읽히고 `dynamic_watchlist`가 사양 1과 같고 세 고정 키가 없음.
- intake `test_dynamic_watchlist_matches_integrated_check_expression` — members [PANW, DELL, PWR, PLTR, NET] + holdings {BE, LITE, SOXL 참} → 집합 {MRVL, NBIS, PANW, DELL, PWR, PLTR, NET, BE, LITE}, holdings [BE, LITE], 첫 두 개 MRVL·NBIS. 통합 점검 79~83행 식을 시험 안에 옮겨 같은 입력에서 같은 집합. route_materiality가 계산된 구분(BE=HOLDING, MRVL=WATCHLIST)을 따름.
- intake `test_dynamic_watchlist_derived_vehicle_overlap_order_and_deferred` — MVLL 참 → MRVL holdings 쪽, 0 → watch 쪽. members의 MRVL·" nbis "(공백·소문자)가 한 번만. deferred SOXL 제외. 등록부 순서만 뒤집으면 결과 리스트 같음.
- intake `test_fixed_watchlist_rules_are_unchanged_without_dynamic_block` — 고정 모드는 같은 객체·같은 값, 없는 등록부·상태 경로도 읽지 않음.
- intake `test_dynamic_watchlist_bad_sources_fail_closed_before_network_or_output` — 등록부 없음·깨진 JSON·members 아님·code 숫자·code 모양 틀림·상태 없음·holdings 리스트·holdings 키 모양 틀림·dynamic_watchlist 키 빠짐·mode 틀림 → 각각 `SEC_SOURCE_INVALID`(detail `DYNAMIC_WATCHLIST_SOURCE_INVALID:`), 가짜 전송 호출 0, 출력 폴더 없음.
- intake `test_dynamic_run_resolves_once_and_uses_one_target_list` — 가짜 전송으로 한 번 실행: 계산 호출 1회, 조회 종목 = manifest watchlist = 대시보드(HTML) 종목, BE·LITE HOLDING / MRVL·NBIS WATCHLIST, rules_hashes 첫 키 규칙 파일 + 등록부 해시, 상태 파일 이름 없음, manifest 스키마 통과.
- shadow `test_17d_canonical_watchlist_is_computed_from_registry_and_state`, `test_17e_canonical_watchlist_fails_closed_on_bad_dynamic_source`(write_scheduled_artifacts도 파일 쓰기 전 실패), `test_17f_scheduled_dashboard_uses_one_computed_rules_per_process`(계산 1회, 대시보드 보유/관심 줄이 계산 결과), `test_17g_failure_summary_computes_canonical_rules_once`(SEC 실행 3개에도 계산 1회, LAST_KNOWN 선택 정상).

명령(지시문 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_sec_*.py"`
결과 마지막 3줄:
```
Ran 99 tests in 8.631s

OK (skipped=1)
```
skip 1건은 기존 `test_19_existing_live_artifact_offline_radar_regression`(실제 산출물이 이 worktree에 없을 때 skip — 이번 변경 전과 같음).
스키마 감사 `python manage-us-stock-strategy/scripts/validate_schema_contracts.py` → `"status": "PASS"`, errors 없음.
고친 .py 4개·규칙 JSON 모두 CRLF 유지(LF 단독 줄 0), scripts 두 파일 비ASCII 0.

`git diff --stat`
```
 .../sec-official-event-intake-rules-v0.1.json      |   8 +-
 .../scripts/sec_official_event_intake.py           | 122 +++++++++-
 .../scripts/sec_scheduled_shadow.py                |  43 +++-
 .../tests/test_sec_official_event_intake.py        | 247 ++++++++++++++++++++-
 .../tests/test_sec_scheduled_shadow.py             | 140 ++++++++++--
 5 files changed, 524 insertions(+), 36 deletions(-)
```
(위 수치는 이 보고 파일 작성 전 측정. 이 보고 파일은 새 파일이라 diff --stat에 나오지 않는다.)

## (c) 병합 뒤 할 일
- 다음 Windows 수집 실행(월~금 22:00·화~토 12:30 KST, GuardedPortfolio-SEC-Shadow-v0.1)의 run-manifest `watchlist`와 `company_source_status`, 그리고 다음 06:40 통합 점검 연구 기록의 `filings.watchlistMismatch`가 빈 값이고 `filings.status`가 OK인지 사장실 스레드가 확인한다.
- 예약 지시문·Windows 작업은 바뀌지 않는다(사람 손 필요 없음).

## (d) 확인 필요
- SEC 티커표에 없는 종목(새 ETF·해외 종목)이 보유·관심에 들어오면 매 실행 PARTIAL → 통합 점검이 피드 전체를 STALE_OR_FAILED로 보고 웹 검색으로 돌아간다. 풀려면 `exclude_holdings` 수정(개발 큐).
- 명단이 수집 실행 뒤~다음 통합 점검 전에 바뀌면 하루 한 번 WATCHLIST 불일치가 난다.
- 명단이 바뀐 첫 실행은 직전 실행과 `watchlist`가 달라 증분 비교가 끊긴다(PREVIOUS_RUN_INCOMPATIBLE, 사양 7 — 바꾸지 않음). 등록부 순서만 바뀐 경우는 정렬로 끊기지 않는다.
- PowerShell 전용 대체 경로: 규칙 파일에 `corporate_watchlist`가 없어져 `Get-CanonicalWatchlist`(run_sec_scheduled_shadow.ps1 71~79행)가 `$null`을 돌려 PS 전용 대체 기록은 LAST_KNOWN을 내지 않는다(python이 없거나 후처리 실패 때만 타는 경로). ps1은 바꾸지 않았다.
- 보유/관심 구분이 실제 보유로 바뀌어(지금 BE·LITE = 보유, MRVL·NBIS = 관심 — MVLL 보유 여부에 따라 MRVL은 보유 쪽) 그 종목들의 portfolio_relevance·decision_impact·대시보드 줄이 달라진다(의도된 변화, 통합 점검은 HIGH만 씀).
- 추가로 본 것: 후처리(`sec_scheduled_shadow.py --current-run-id`)는 수집과 별도 프로세스라 대시보드 보유/관심 줄을 다시 계산한다. 수집과 후처리 사이 몇 초 안에 등록부·상태가 바뀌면 그 대시보드 줄과 run-manifest watchlist가 어긋날 수 있다(공시 데이터·manifest는 수집 쪽 한 계산만 씀). 사양 4대로 두었다.
- 시험 test_35·test_37(가짜 intake 모듈로 PS 래퍼 후처리 실패를 흉내)은 전부터 가짜 모듈에 없는 이름을 가져오다 실패하는 경로를 쓰고, 이번에 가져오는 이름이 늘어도 같은 경로다(결과 동일, 통과).

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| SEC 피드 산출(workspace/outputs/official-event-intake/sec/&lt;날짜&gt;/&lt;run&gt;/ normalized-events·run-manifest·scheduled-dashboard), 대상 = 관심 members ∪ 보유 ∪ MRVL·NBIS | Windows 작업 GuardedPortfolio-SEC-Shadow-v0.1, 월~금 22:00·화~토 12:30 KST — manage-us-stock-strategy/assets/sec-scheduled-shadow-contract-v0.1.json:3(task_name GuardedPortfolio-SEC-Shadow-v0.1)·:6-15(triggers, 22:00은 10행, 12:30은 15행) | 통합 점검 2-2) — integrated-check-prompt-v3.12.24-2026-12-04.txt 62~96행(파이썬), 97행 규칙 ①~⑦ | 새 공시(8-K 2.02 등) → 3)에서 본문 확인 → 공식 사실·earnings VERIFIED → 연구 기록 → 코어 매수 요건(실적 금지 구간). 선: 관심·보유 종목 공시를 웹 검색 없이 피드로 잡음 | 연구 기록 filings.status·filings.watchlistMismatch(같은 지시문 85·97행 ④, 기록 칸 174·195행) | 연결 |
| 같은 산출 normalized-events.json | 1행 ②와 같음 — contract:3·6-15 | manage-us-stock-strategy/scripts/llm_pilot_srccheck.py 430~460행(_sec_targets) | 출처 점검 시범의 SEC 대상 | 그 시범의 skipped 목록 — manage-us-stock-strategy/scripts/llm_pilot_srccheck.py:442·446(BROKEN_FILE)·:460(BAD_SEC_FIELDS) | 연결 |
| 다음 일: 실적일 이월 규칙 고치기(관제판 tasks/ic-earn-carry-fix, resume.after = 이 작업) | 사장실 스레드(예약 작업 변경 제안) | 통합 점검 규칙 파일 4단계 ㉯(행은 그 제안서에서 인용) | 조기 발표 8-K 2.02를 피드에서 보고 이월하지 않음 | — | 끊김(이 작업 병합 뒤 별도 제안·사장 직접 입력 '예약 작업 변경 승인: 보유·관심 종목 통합 점검' 필요) |

(연결표는 지시문의 표를 옮긴 것이다. Builder는 ③·⑤ 행 번호 중 통합 점검 지시문 62~97행을 직접 열어 확인했고, 수정 1회차에서 contract:3·6-15와 llm_pilot_srccheck.py:442·446·460을 열어 확인했다. 기록 칸 174·195행은 열지 않았다 — 지시문 인용 그대로.)
