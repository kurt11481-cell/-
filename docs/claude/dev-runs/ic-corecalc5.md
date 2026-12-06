# dev-run ic-corecalc5 — READY_TO_MERGE

- 시각(UTC): 2026-12-05T14:45:07Z → 2026-12-05T16:22:41Z
- 기준 커밋(base): `45866ecf1010bdd0415653dc38f3d66e5ecd154f` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 1
- 테스트: 기준선 Ran 4567 · 실패 5 → 변경 후 Ran 4579 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `ad8bab578b354960783fb11ee1dc9418cd0e59dd1b43d31d4dbf8340d7ba48aa`
- Judge 파일 sha256: `3740397ee55a96621ed49ce496044252375c2cdc4f09ef9592211a1d1f9b5ad0`
- 사유: 없음
- 다음: `.\tools\dev-merge.ps1 ic-corecalc5`

## 바뀐 파일

- `docs/claude/ic-corecalc5-report.md`
- `manage-us-stock-strategy/scripts/ic_core_values.py`
- `manage-us-stock-strategy/tests/test_ic_core_values.py`

## Judge 보고 원문 (1회차 FAIL)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | ic_core_values.py:458-473 — 첫 블록의 items 리스트 끝에 item을 더하고 블록이 없거나 items가 리스트가 아니면 missing으로 남김 · :170 name 추가 · :37 SCHEMA 1.2 · :651-652 출력 줄 · test_ic_core_values.py:304-307 줄바꿈 단언. 하드코딩·TODO 없음 |
| G2 범위 | PASS | changed-files.txt:1-3이 allowed_paths 3개와 같음. checks.json:17-21, reasons [] |
| G3 주문·체결 추정 | PASS | diff에 주문·키움 호출 없음. 금지 문자열 단언은 그대로 둠(test_ic_core_values.py:302-303) |
| G4 정책·상태 쓰기·fail-closed | PASS | 쓰는 곳은 기존 `--out` 하나뿐(ic_core_values.py:650). 블록이 없거나 items가 리스트가 아니면 missing으로 보이고 블록을 만들지 않음(:467-469) |
| G5 비밀·계좌 식별자 | PASS | 새 줄에 비밀·계좌번호 없음. 보고서에 수량·금액 없음 |
| G6 단언·시험 | PASS | 303행은 사양 5 그대로 바꿈(:304-307). items[-1] 단언은 id로 찾게 바꿨는데 같은 내용에 중복 금지까지 더해져 오히려 강해짐(:595-596). skip·expectedFailure 없음. 대상 시험 38개 OK, 새 실패 0(checks.json:112-124). 전체 실패는 기준선 5개에서 4개로 줄었고 test_source_contract가 빠짐 |
| G7 class | PASS | 권한 표지 이름이 든 추가 줄 없음(diff 검색 0건). 한도·주문 단계·대조 불변 조건 변경 없음 |
| G8-1 허용 파일 3개·표지 줄 없음 | PASS | changed-files.txt:1-3 |
| G8-2 키 다섯 개·새 블록 없음·제외 규칙 유지 | PASS | ic_core_values.py:463(_excluded_trigger·ADDED_STATES), :470-471(키 다섯 개) |
| G8-3 판정 식 없음·name 원값 | PASS | auto_core_rules.py:589와 :637의 name을 ic_core_values.py:170이 그대로 옮김 |
| G8-4 시험 | PASS | 더하기·안 더하기는 ApplyAddTests(test_ic_core_values.py:637-777), 스키마·출력 줄은 SchemaAndLineTests(:780-812), compare 안전은 :980-1024 |
| G8-5 보고서 (a)~(d)·연결표 | PASS | ic-corecalc5-report.md:9-64, :66-73 |
| G9 연결표 | **FAIL** | task-prompt.md:63과 report.md:70의 ⑤칸이 "auto_core_decide.py:778 판정 차이 문구"를 인용하지만, 778행은 "판정 대조 5일 — 완료 판정 필요"(streak 완료 문구)임. 판정 차이 문구는 780행, COMPARE_SCHEMA_INVALID 발생은 783-785행. ②칸의 승인 문구 `예약 작업 변경 승인: <이름>`은 active-decisions.md:33-34가 아니라 35행에 있음(33행은 "사장 직접 입력만"만 뒷받침). 보고서 :73도 "인용 행을 새로 열어 확인하지 않았다"고 적음. ③칸 인용(prompt-v3.12.24:176, auto_core_decide.py:771)과 trig id 형식은 맞음 |

```json
{"verdict": "FAIL", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:458-473, :170, :37, :651-652; manage-us-stock-strategy/tests/test_ic_core_values.py:304-307"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/ic-corecalc5/changed-files.txt:1-3; checks.json:17-21"}, {"id": "G3", "result": "PASS", "evidence": "diff.patch (no order/kiwoom lines); test_ic_core_values.py:302-303"}, {"id": "G4", "result": "PASS", "evidence": "ic_core_values.py:650 (only --out written), :467-469 (missing stays visible, nothing created)"}, {"id": "G5", "result": "PASS", "evidence": "diff.patch added lines; docs/claude/ic-corecalc5-report.md:1-73"}, {"id": "G6", "result": "PASS", "evidence": "test_ic_core_values.py:304-307, :595-596, :570-572; checks.json:112-124 (target 38 OK, new_failures [])"}, {"id": "G7", "result": "PASS", "evidence": "diff.patch: no authority-marker, budget, cap, order-stage or reconciliation-invariant lines"}, {"id": "G8", "result": "PASS", "evidence": "ic_core_values.py:463, :470-471, :170; auto_core_rules.py:589, :637; test_ic_core_values.py:637-812, :980-1024; ic-corecalc5-report.md:9-73"}, {"id": "G9", "result": "FAIL", "evidence": "task-prompt.md:63 and docs/claude/ic-corecalc5-report.md:70 cell 5 cites auto_core_decide.py:778 as the decision-difference message, but :778 is the 5-day completion message; the difference message is :780 and COMPARE_SCHEMA_INVALID is :783-785. Cell 2 cites active-decisions.md:33-34, but the approval phrase is at :35. report.md:73 says the cited rows were not opened."}], "min_fixes": ["docs/claude/ic-corecalc5-report.md:70, cell 5: change auto_core_decide.py:778 to auto_core_decide.py:780 (decision-difference message) and auto_core_decide.py:783 to auto_core_decide.py:783-785 (COMPARE_SCHEMA_INVALID)", "docs/claude/ic-corecalc5-report.md:70, cell 2: change docs/claude/active-decisions.md:33-34 to docs/claude/active-decisions.md:33-35 (the approval phrase is on line 35)", "docs/claude/ic-corecalc5-report.md:73: replace the 'cited rows not opened' note with one line saying the rows were opened and corrected, and that the prompt's own table (docs/claude/ic-corecalc5-builder-prompt.md:63, outside allowed_paths) still has the old line numbers"]}
```

VERDICT: FAIL

## Judge 보고 원문 (2회차 PASS)

## Judge 판정: ic-corecalc5 (2회차)

판정은 PASS이고, 권한 등급 변경도 없습니다(class_ok=true). 1회차 Judge가 지적한 보고서 연결표의 인용 행 번호 3곳은 고쳐졌고, 고친 줄을 원문과 다시 대조해 맞는 것을 확인했습니다.

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | ic_core_values.py:458-473에서 run 문서에 없는 코어 hit·review·pending 트리거를 그 종목 첫 블록의 items 끝에 더함. values 출력에 name 추가(170-171), SCHEMA 1.2(37), 출력 줄에 added 칸(651-652). 하드코딩·TODO 없음 |
| G2 범위 | PASS | changed-files.txt:1-3의 3개 파일이 allowed_paths와 같음. 모듈 설명문 수정(11-17)도 목표와 관련된 변경 |
| G3 주문·체결 추정 | PASS | diff.patch 안에 주문 도구·주문 경로·체결 추정 코드 없음(주문 표지 문자열 검색 0건) |
| G4 정책·상태 쓰기, fail-closed | PASS | 새 쓰기 경로 없음. 쓰기는 기존 `--out` 1곳뿐(ic_core_values.py:650). 블록이 없거나 items가 리스트가 아니면 지금처럼 missing으로 남고 블록·키를 만들지 않음(467-469) |
| G5 비밀·계좌 식별자 | PASS | diff에 .env·토큰·계좌번호 읽기나 출력 없음 |
| G6 단언 약화·skip, 새 시험 | PASS | 303행은 사양 5대로만 바뀜(test_ic_core_values.py:304-307). C7- 단언은 끝 위치 대신 id로 찾되 내용은 같음(595-596, 사양에서 허용). trimmed에 name 추가(160), 출력 줄 단언에 added 추가(570-572). skip·expectedFailure 없음. 새 시험: ApplyAddTests·SchemaAndLineTests(198-373)와 compare 안전 시험(980-1024) |
| G7 class | PASS | 권한 표지 문자열 검색 0건, quantity_authority 추가 없음, checks.json:101-102는 class general |
| G8-1 허용 파일 3개, 표지 줄 없음 | PASS | changed-files.txt:1-3, 표지 문자열 검색 0건 |
| G8-2 다섯 키만, 새 블록·키 없음, 제외 규칙 유지 | PASS | ic_core_values.py:470-471(id·label·name·note·state), 463(`_excluded_trigger`와 ADDED_STATES), 시험 test_no_block_or_no_items_list_stays_missing·test_excluded_groups…(252-308) |
| G8-3 판정 식·문턱 새로 없음, name은 코어 값 그대로 | PASS | name은 auto_core_rules.py:589의 GROUP_NAMES 값과 NOCARD 고정 이름(637)을 그대로 씀. 상태 변환은 기존 STATE_MAP(ic_core_values.py:47) |
| G8-4 시험 약화 없음, 새 시험, 대상 실패 0 | PASS | checks.json:129-137(대상 시험 38개 실행, 실패 0), new_failures 없음(125). 전체 기준선 실패 5→4(4, 111) |
| G8-5 보고서 (a)~(d)와 연결표 | PASS | docs/claude/ic-corecalc5-report.md: (a)~(c) 11-56행, (d) 58-64행, 연결표 66-73행 |
| G9 연결표 | PASS | 첫 행(새 산출)의 ②③⑤를 원문과 대조함. ② 끊김 형식, trig_ 확인, active-decisions.md:35에 승인 문구가 있음. ③ integrated-check-prompt-v3.12.24:176은 '기록 전 검증', auto_core_decide.py:771은 compare 호출. ⑤ auto_core_decide.py:780은 '판정 차이 … 설명 기록 필요', 783-785는 COMPARE_SCHEMA_INVALID. 둘째 행은 시험 결과라 G9 대상(새 산출)에서 빠지며, 그 행의 ⑤가 가리키는 사유 문자열은 devpipe.py:664에 있음 |

참고로 병합을 막지는 않는 점 두 가지가 있습니다.
- 지시문 자체의 연결표(task-prompt.md:63)에는 옛 행 번호(active-decisions.md:33-34, auto_core_decide.py:778·783)가 남아 있습니다. 이 파일은 allowed_paths 밖이라 이 worktree에서 고칠 수 없고, 보고서 연결표는 바른 행으로 고쳐져 있습니다.
- 지시문은 두 파일을 LF로 두라고 했지만, 작업 트리는 처음부터 CRLF였고 Builder 규칙대로 CRLF를 유지했습니다. git 원본이 LF로 남는지는 병합 쪽에서 확인할 일로 보고서 (d)에 적혀 있습니다.

```json
{"verdict": "PASS", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:458-473"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/ic-corecalc5/changed-files.txt:1-3"}, {"id": "G3", "result": "PASS", "evidence": "workspace/outputs/dev-runs/ic-corecalc5/diff.patch:1-511"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:467-469"}, {"id": "G5", "result": "PASS", "evidence": "workspace/outputs/dev-runs/ic-corecalc5/diff.patch:1-511"}, {"id": "G6", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_ic_core_values.py:304-307"}, {"id": "G7", "result": "PASS", "evidence": "workspace/outputs/dev-runs/ic-corecalc5/checks.json:101-102"}, {"id": "G8-1", "result": "PASS", "evidence": "workspace/outputs/dev-runs/ic-corecalc5/changed-files.txt:1-3"}, {"id": "G8-2", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:470-471"}, {"id": "G8-3", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/auto_core_rules.py:589"}, {"id": "G8-4", "result": "PASS", "evidence": "workspace/outputs/dev-runs/ic-corecalc5/checks.json:129-137"}, {"id": "G8-5", "result": "PASS", "evidence": "docs/claude/ic-corecalc5-report.md:11-73"}, {"id": "G9", "result": "PASS", "evidence": "docs/claude/ic-corecalc5-report.md:70"}], "min_fixes": []}
```

VERDICT: PASS

## 병합

- 병합 시각(UTC): 2026-12-05T23:28:22Z
- 병합 커밋: `aeb26200032fe9855b2f2a729913d05b80ec3dbb` · 방식: ff

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/ic-corecalc5/ 의 원본 기록입니다.)
