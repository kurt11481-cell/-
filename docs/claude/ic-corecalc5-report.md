---
id: ic-corecalc5-report
title: "ic-corecalc5 Builder 보고 — apply가 빠진 코어 충족 트리거를 run 문서에 더함 · values 1.2(name) · 줄바꿈 시험 고침"
date: 2026-12-05
prompt: docs/claude/ic-corecalc5-builder-prompt.md
class: general
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드 쓰기 없음 · 예약 작업 변경 없음"
---

## (a) 바꾼 함수와 행

manage-us-stock-strategy/scripts/ic_core_values.py (작업 트리 CRLF 유지, ASCII만)
- 모듈 docstring 11~17행: apply가 더하는 유일한 경우(코어 hit·review·pending인데 그 종목 첫 블록에 item이 없을 때, 기존 "items" 리스트 끝에 다섯 키 item)를 적음.
- 37행 `SCHEMA = "ic-core-values-1.2"` (사양 1). apply는 지금처럼 이 상수와 같은 값만 받는다(load_values 616행~ 그대로).
- 50~51행 새 상수 `ADDED_STATES = ("hit", "review", "pending")`, `ADDED_LABEL`(소스는 `\uXXXX` 이스케이프, 출력 JSON에는 "코어 계산 추가").
- compute 170~171행: symbols[코드].triggers 키 목록에 "name" 추가 — evaluate_symbol 결과의 "name" 그대로(auto_core_rules.py:589 `GROUP_NAMES.get(group, rule_id)`, NOCARD는 637행 고정 이름).
- `_counts` 403행: `"added": 0` 추가.
- `_apply_triggers` 423행~: 첫 반복에서 code별 문서 순서상 첫 블록을 `first_block`에 기억(427·433행). 끝 반복(458행~)에서 제외 규칙(`_excluded_trigger`: 제외 묶음·excluded.ids(NOCARD·LLM 전용 id)·group None)과 상태(ADDED_STATES)는 전과 같게 거르고, present(별칭·replaced 포함)에 있으면 건너뜀. 없으면 첫 블록의 "items"가 리스트일 때만 `{"id","label","name","note":"","state":STATE_MAP[...]}`를 끝에 붙이고 present에 넣고 `added` +1. 블록이 없거나 items가 리스트가 아니면 전처럼 `missing`(블록·키를 만들지 않음). name이 비면 id.
- `apply_values` 606행 docstring: counts 키에 added.
- `run_apply` 651행: 출력 줄 `APPLIED changed <n> same <m> added <a> kept <j> missing <k> [missing 목록]`.
- 판정 식·문턱·STATE_MAP·해시·OUT==IN·충격 관문·매수 요건 칸 규칙은 바꾸지 않음.

manage-us-stock-strategy/tests/test_ic_core_values.py (작업 트리 CRLF 유지)
- `trimmed`(159행): 키 목록에 name 추가.
- `test_source_contract`(299행): `assertNotIn(b"\r\n", ...)` 한 줄을 사양 5의 두 단언(홀로 선 CR 없음 · CRLF가 있으면 모든 LF가 CRLF)으로 바꿈. isascii·금지 문자열 단언은 그대로.
- `test_states_aliases_kept_and_missing`: 출력 줄 startswith 단언에 `added` 칸을 더함(단언 유지).
- `test_official_fact_items_are_left_byte_for_byte`: BE 블록 `items[-1]` 대신 id "C7-"로 찾아 같은 내용 단언(뒤에 코어 추가 item이 붙을 수 있으므로).
- 새 도우미 `wanted`·`core_trigger`·`added_items`·`fb_run_with_all_but_c4`(611~635행), 새 시험은 (b).

## (b) 시험

새 시험
- ApplyAddTests: `test_missing_core_hit_is_appended_with_five_keys`(FB C4- hit → 끝에 다섯 키 item state hit, added 1, missing에 없음, name = evaluate_symbol name, 블록 키·quiet 그대로) · `test_pending_is_added_as_near_and_review_as_hit` · `test_name_falls_back_to_the_id` · `test_no_block_or_no_items_list_stays_missing`(블록 없음·items 문자열/None/dict·items 키 없음 → missing, 블록·키 안 만듦) · `test_first_block_only_and_no_duplicates` · `test_excluded_groups_ids_and_ungrouped_triggers_are_not_added`(C7±·NOCARD·S2·BE2·group None) · `test_aliases_and_replaced_ids_already_present_are_not_added`("C5+·BE5"·"C5+"·"BE5") · `test_quiet_string_is_left_byte_for_byte`.
- SchemaAndLineTests: `test_values_schema_and_trigger_names`(schema "ic-core-values-1.2", 모든 trigger에 name) · `test_apply_refuses_the_previous_schema`("ic-core-values-1.1" → 종료 코드 3, 출력 파일 없음) · `test_output_line_shape`.
- CompareSafetyTests: `test_added_items_compare_as_same_and_schema_valid`(FB·PR·SP 블록을 비운 가짜 run, basis에 평가 세션 → timing False; apply 뒤 compare 예외 없음, 더한 트리거 묶음 B1, 다른 묶음도 B1, 더하기 전에는 B1 아닌 항목이 있음, COMPARE_SCHEMA 오류 0).

명령(지시문 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_ic_core_values*.py"`
결과 마지막 3줄:
```
Ran 38 tests in 0.605s

OK
```
test_source_contract는 이 작업 트리(두 파일 모든 줄 CRLF)에서 통과.

`git diff --stat` (보고 파일은 새 파일이라 미포함):
```
 manage-us-stock-strategy/scripts/ic_core_values.py |  42 +++-
 .../tests/test_ic_core_values.py                   | 270 ++++++++++++++++++++-
 2 files changed, 296 insertions(+), 16 deletions(-)
```

## (c) 병합 뒤 할 일
- 사장실 스레드가 H1-3을 다시 돌린다(새 apply 출력 줄의 added 칸과 run 문서에 더해진 "코어 계산 추가" item 확인).
- 예약 지시문은 이 작업으로 바뀌지 않는다(통합 점검 로더 연결은 연결표 ②③의 별도 예약 변경·승인 경로).
- 기준선 실패가 하나 줄어야 한다(test_ic_core_values OutputContractTests.test_source_contract).
- values 출력 schema가 1.2로 올라가므로, 1.1로 만든 values 파일은 apply가 거절한다(종료 코드 3). values를 다시 만든 뒤 apply.

## (d) 확인 필요
- quiet 문자열과 더한 item이 함께 보일 수 있다: 블록의 "quiet"(예: "해당 없음" 류 문구)는 바이트 그대로 두므로, 코어 item이 더해진 블록에서 화면이 서로 어긋나 보일 수 있다.
- LLM 전용 id와 묶인 item(예: "C4-·S2")은 kept로 남고 그 별칭의 코어 id(C4-)는 present로 잡혀 더하지 않는다. 그 item의 state를 LLM이 틀리게 적었다면 compare에서 B7이 남을 수 있다.
- items 리스트가 없는(키 없음·문자열·dict) 블록, 그리고 블록 자체가 없는 종목은 missing으로 남는다. code가 같은 블록이 여럿일 때는 문서 순서상 첫 블록만 보므로, 첫 블록의 items가 리스트가 아니면 뒤 블록에 리스트가 있어도 missing이다(시험 `test_first_block_only_and_no_duplicates`로 고정).
- 줄바꿈 시험은 체크아웃 파일이 한 가지 줄바꿈인지만 본다. git 원본이 LF인지는 확인하지 않는다(저장소 쪽 정규화 문제). 지시문 '바꿀 파일'에는 "LF"라고 적혀 있으나, 작업 트리 두 파일은 처음부터 모든 줄이 CRLF였고 Builder 규칙(고치는 기존 파일은 원래 줄바꿈 유지)대로 CRLF로 두었다. 커밋 때 git 정규화로 원본이 LF로 남는지는 병합 쪽에서 확인 필요.
- 작업 메모: 줄바꿈을 셀 때 쓴 Bash 명령 2개와 문자열 치환용 PowerShell 명령 1개는 승인 화면이 없는 세션이라 자동 거절되었다. 줄바꿈은 검색 도구로 확인했고(두 파일 모두 CR 없는 줄 0), 치환은 편집 도구로 했다.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| `ic_core_values.py apply` 출력 run 문서(빠진 코어 충족 트리거 item 더함) | 끊김 — 지금은 아무도 실행하지 않는다. 메울 변경: 통합 점검 예약 trig_01YWzNq847nJfNgDUnnukBqP 새 로더(설계 docs/claude/ic-corecalc-1205-proposal-2026-12-05.md 4-2절), 승인 경로 = 사장 직접 입력 `예약 작업 변경 승인: 보유·관심 종목 통합 점검`(docs/claude/active-decisions.md:33-35) | 끊김 — 새 로더가 들어오면 기록 전 검증(docs/claude/integrated-check-prompt-v3.12.24-2026-12-04.txt:176) → 연구 기록 integrated_check_run → manage-us-stock-strategy/scripts/auto_core_decide.py:771 비교 | 대시보드에 코어 충족 트리거가 빠짐없이 보이고 compare 가격 항목 B7이 0이 됨. 선: 가격 항목 B7 0건 | 끊김 — 값 어긋남은 manage-us-stock-strategy/scripts/auto_core_decide.py:780 판정 차이 문구(기존 길), apply가 compare를 깨면 auto_core_decide.py:783-785 COMPARE_SCHEMA_INVALID(시험으로 막음) | 끊김(예약 변경 전까지 의도된 대기 — 같은 제안 ic-corecalc-1205에 메울 변경·승인 경로를 붙임) |
| test_source_contract 결과 | 개발 큐 검사(기준선) | 기준선 실패 목록(dev-runs/<id>/checks-1.json) | 기준선 실패 5→4. 선: 이 시험 실패 0 | 다음 개발 실행의 BASELINE_FAILURES_ROSE 줄 | 연결 |

(인용 행은 수정 1회차에서 원문을 열어 확인하고 고쳤다(active-decisions.md:33-35, auto_core_decide.py:780·783-785). 지시문 자체의 표(docs/claude/ic-corecalc5-builder-prompt.md:63, allowed_paths 밖)에는 옛 행 번호가 그대로 남아 있다.)
