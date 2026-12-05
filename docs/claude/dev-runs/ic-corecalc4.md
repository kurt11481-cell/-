# dev-run ic-corecalc4 — READY_TO_MERGE

- 시각(UTC): 2026-12-05T11:20:08Z → 2026-12-05T12:21:04Z
- 기준 커밋(base): `8d385a46357ca0ce0f8dceac18b3c9aa58aaa989` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 0
- 테스트: 기준선 Ran 4553 · 실패 5 → 변경 후 Ran 4564 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `7dc9e8082aa63e3bf8888dd4d6d9a4d2de02b6191a12d74cc9e57ed086204677`
- Judge 파일 sha256: `a771a5525d5161bb9bd731e118b8295cd8041f9f937bb0e4785bb67236e444af`
- 사유: 없음
- 다음: `.\tools\dev-merge.ps1 ic-corecalc4`

## 바뀐 파일

- `docs/claude/ic-corecalc4-report.md`
- `manage-us-stock-strategy/scripts/ic_core_values.py`
- `manage-us-stock-strategy/tests/test_ic_core_values.py`

## Judge 보고 원문 (1회차 PASS)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | 빠진 코어 충족 트리거를 그 종목의 첫 블록 items 끝에 더합니다(ic_core_values.py:455-475). values 출력에 name이 들어가고(:169-170), SCHEMA는 1.2입니다(:36). 출력 줄에 added가 있습니다(:653-654). 하드코딩이나 TODO는 없고, 대상 시험 37건 중 36건이 통과합니다(checks.json:117-127). |
| G2 범위 | PASS | 바뀐 파일은 changed-files.txt:1-3의 3개뿐이고 모두 allowed_paths 안에 있습니다. 목표와 상관없는 변경은 없습니다(diff.patch 전체). |
| G3 주문·체결 추정 | PASS | 주문 경로, 키움 호출, 가격으로 체결을 추정하는 코드가 없습니다. 이번 변경은 run 문서 사본의 items 리스트에 항목을 더하는 것뿐입니다(:471-475). |
| G4 정책·상태 쓰기, fail-closed | PASS | 파일을 쓰는 곳은 지금처럼 `--out` 한 곳뿐입니다(:652). 블록이 없거나 items가 리스트가 아니면 지금처럼 missing으로 남기고 새로 만들지 않습니다(:467-470). 시험은 test_ic_core_values.py:863-882에 있습니다. |
| G5 비밀·계좌 식별자 | PASS | diff에 비밀, 토큰, 계좌번호, 수량이 없습니다. 시험 자료는 TEST_ONLY 가짜 자료입니다(test:770-799). |
| G6 시험 | PASS | skip이나 expectedFailure는 없습니다. 기존 시험은 지시문이 허락한 3곳만 고쳤습니다: trimmed에 name 추가(test:159-162), 출력 줄에 added 추가(:567-569), `items[-1]` 대신 id로 찾기(:592-593). 단언 내용은 같고 오히려 더 엄격합니다. 새 동작마다 시험이 있습니다(test:801-992). |
| G7 class | PASS | 주문 단계, 예산, 상한, 승인 상품, 대조 불변 조건, 정지 스위치를 건드리지 않았습니다. quantity_authority 줄을 새로 추가하지 않았습니다. class는 general이고 class_reasons는 비어 있습니다(checks.json:88-89). |
| G8-1 파일 3개, 권한 표지 없음 | PASS | diff에는 파일 3개만 있습니다. authority, quantity, order_를 grep하면 보고서 머리말의 `authority:` 키 한 줄만 나옵니다(diff.patch:386). 이 줄은 표지 이름이 아니라 '권한 표지 4종 줄 변경 없음'이라는 문구입니다. |
| G8-2 다섯 키, 새 블록·키 없음, 제외 규칙 유지 | PASS | 더하는 항목의 키는 id·label·name·note·state 다섯 개뿐입니다(:471-473). 제외 판정은 기존 `_excluded_trigger`를 그대로 씁니다(:463, :64-66). 시험은 다섯 키(test:815), 새 키 없음(:925), 제외 대상 C7-·NOCARD·S2·group None(:884-901), 별칭·replaced(:903-916)를 확인합니다. |
| G8-3 판정 식·문턱 없음, name 그대로 | PASS | name은 evaluate_symbol이 돌려준 값(auto_core_rules.py:589, GROUP_NAMES)을 그대로 옮깁니다(:169). state는 기존 STATE_MAP을 씁니다(:46). 시험은 test:974-983입니다. |
| G8-4 기존 시험 유지, 새 시험 4종, 새 실패 0 | PASS | 새 시험 4종이 있습니다: 더하기(test:801-860), 안 더하기(:862-926), compare 안전(:928-971, B1 SAME, COMPARE_SCHEMA 오류 0), 스키마(:973-992). 기준선 대비 새 실패는 0건입니다(checks.json:113). |
| G8-5 보고 (a)~(d)와 연결표 | PASS | docs/claude/ic-corecalc4-report.md에 (a)~(d)와 연결표가 있습니다(diff.patch:389-460). |
| G9 연결표 | PASS | ②③⑤ 칸은 모두 '끊김 — …' 형식이고, trig_01YWzNq847nJfNgDUnnukBqP는 `trig_`로 시작합니다. 인용한 줄을 열어 확인했습니다: integrated-check-prompt-v3.12.24:176은 기록 전 검증, auto_core_decide.py:771은 compare 호출, :783은 COMPARE_SCHEMA 검사입니다. 다만 :778은 인용과 2줄 어긋납니다(아래 참고 1). |

**병합은 막지 않지만 알아 둘 점**
1. **연결표 ⑤ 칸 인용이 2줄 어긋남:** `auto_core_decide.py:778`은 '판정 대조 5일 — 완료 판정 필요' 문구가 있는 줄입니다. 칸이 말하는 '판정 차이 n건 — 설명 기록 필요' 문구는 같은 if/elif 안의 780행입니다. 이 표는 기준 커밋의 지시문에 있어 Builder가 이 worktree에서 고칠 수 없습니다. ic-corecalc3 Judge도 같은 점을 적었고, 이번 지시문에도 그대로 다시 들어왔습니다(ic-corecalc4-builder-prompt.md:59). 다음 지시문을 쓸 때 문서만 :780으로 고치면 됩니다.
2. **active-decisions.md:33-34 인용:** 이 두 줄은 '사장 직접 입력'과 예약 작업 변경 절차를 뒷받침합니다. 다만 승인 문구 형식 `예약 작업 변경 승인: <이름>`은 35행에 있습니다.
3. **test_source_contract 실패 1건:** 원인은 이 worktree 체크아웃의 CRLF 줄바꿈이고, 기준선에서도 실패하던 시험입니다. new_failures는 비어 있습니다(checks.json:113). CRLF 단언(test:304)보다 앞에 있는 ASCII 단언과 금지 문자열 단언(:301-303)은 실패에 가려지지 않고 통과합니다. diff에는 줄바꿈 변경이 없습니다.

```json
{"verdict": "PASS", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:36,169-170,455-475,653-654; checks.json:117-127"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/ic-corecalc4/changed-files.txt:1-3"}, {"id": "G3", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:471-475 (run-document copy only); no order or Kiwoom call in diff.patch"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:652 (only write, --out), :467-470 (no block/list stays missing); manage-us-stock-strategy/tests/test_ic_core_values.py:863-882"}, {"id": "G5", "result": "PASS", "evidence": "diff.patch (no secrets, account ids or quantities); test_ic_core_values.py:770-799 TEST_ONLY data"}, {"id": "G6", "result": "PASS", "evidence": "test_ic_core_values.py:159-162,567-569,592-593 (spec-allowed edits, same content), 801-992 new tests; no skip/expectedFailure"}, {"id": "G7", "result": "PASS", "evidence": "checks.json:88-89; no quantity_authority or limit/kill-switch change in diff.patch"}, {"id": "G8-1", "result": "PASS", "evidence": "changed-files.txt:1-3; diff.patch:386 is the 'authority:' front-matter key only, no marker name"}, {"id": "G8-2", "result": "PASS", "evidence": "ic_core_values.py:463,471-473,64-66; test_ic_core_values.py:815,884-926"}, {"id": "G8-3", "result": "PASS", "evidence": "auto_core_rules.py:589; ic_core_values.py:46,169; test_ic_core_values.py:974-983"}, {"id": "G8-4", "result": "PASS", "evidence": "test_ic_core_values.py:801-992; checks.json:113 new_failures []"}, {"id": "G8-5", "result": "PASS", "evidence": "docs/claude/ic-corecalc4-report.md (diff.patch:389-460)"}, {"id": "G9", "result": "PASS", "evidence": "task-prompt.md:55-59; docs/claude/integrated-check-prompt-v3.12.24-2026-12-04.txt:176; auto_core_decide.py:771,783; trig_01YWzNq847nJfNgDUnnukBqP (non-blocking note: :778 is the streak-complete line, the judgment-difference text is :780; approval phrase format is active-decisions.md:35)"}], "min_fixes": []}
```

VERDICT: PASS

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/ic-corecalc4/ 의 원본 기록입니다.)
