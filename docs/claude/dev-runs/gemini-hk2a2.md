# dev-run gemini-hk2a2 — READY_TO_MERGE

- 시각(UTC): 2026-12-04T02:15:20Z → 2026-12-04T04:22:18Z
- 기준 커밋(base): `2f8aba6e1ea6a7bbeb77b033481162e80e44cab4` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 1
- 테스트: 기준선 Ran 4357 · 실패 4 → 변경 후 Ran 4410 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `98d852d8b4d69677afeb8a0103b7749a4aa286023095d38b8a889db62def39de`
- Judge 파일 sha256: `a00601ffcde505d2e1d9ac756094a0402b6a9fa20ff90046b8ebcab8f48d605e`
- 사유: 없음
- 다음: `.\tools\dev-merge.ps1 gemini-hk2a2`

## 바뀐 파일

- `docs/claude/gemini-hk2a-report.md`
- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/scripts/run_gemini_worker.ps1`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`

## Judge 보고 원문 (1회차 FAIL)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | gemini_worker.py:484 (`WinSec`, ctypes만 씀), :2219 (쓰기 전에 표시 확인), :2299 뒤 `_child_integrity` (글을 넣기 전에 무결성 확인), :1948 (가장 많은 출처 기준 수 대조), :3124-3128 (무결성 선판정 → NOT_RUN_LOW), :3356 (L1), :3877·:3939 (설정·되돌리기). 실측 ②는 0x1000으로 통과했다(보고서 84행) |
| G2 범위 | PASS | changed-files.txt:1-4가 모두 allowed_paths 안이다. ps1은 스위치 2개, 인자 2줄, 상호 배타 조건 1줄, 주석만 바뀌었다(diff.patch:1308-1341). 상호 배타 조건은 지시문 7을 따른 것이다 |
| G3 주문·체결 추정 | PASS | 주문 경로나 키움 도구가 없다. `Popen(`은 2개 그대로다(gemini_worker.py:2299·:3822) |
| G4 정책·상태 쓰기 / fail-closed | PASS | 정책·상태 파일에 쓰는 새 경로가 없다. 표시가 없으면 SandboxError(:2219), 관문은 기록의 `low_labels`와 지금 표시를 둘 다 본다(diff.patch:312-323). 무결성을 못 재면 그 건만 실패한다 |
| G5 비밀 | PASS | diff에 키움·토큰·.env·사용자 이름·사용자 경로가 0건이다. 설정 결과 줄에는 자리 낱말과 수만 쓴다(diff.patch:1165-1168, 시험은 diff.patch:2647-2654) |
| G6 단언·시험 | **FAIL** | 지운 시험 0개, skip 0개, expectedFailure 0개다. 다만 I11 관문의 **H0 쪽**(gemini_worker.py:3158 `probe_hook_h0(seen)["result"] == "PASS"`)을 시험하는 것이 없다. `NOT_RUN_H1` 단언은 H1이 PASS가 아닌 경우 하나뿐이다(test_gemini_worker.py:5893). 그래서 H0 조건을 지워도 실패하는 시험이 없다. 지시문의 시험 7은 "H0·H1 PASS 아님 → I11 NOT_RUN_H1"이다 |
| G7 class | PASS | 주문 단계·도구·예산·상한·승인 상품·대조 불변 조건·정지 스위치 변경이 없고 quantity_authority도 추가되지 않았다. `STOP_LOW`는 Gemini 워커 안의 걸쇠다(:226·:228) |
| G8 Judge 확인 항목 1-9 | FAIL | 1·2·3·4·5·6·8·9는 PASS다(아래 메모). 7은 I11 관문 중 H0 쪽의 시험이 없다(G6과 같은 결함) |
| G9 연결표 | PASS | 1·2행의 base 행 번호를 diff 오프셋으로 대조해 모두 맞았다(884→1143, 918→1180, 1892→2290, 2090→2501, 2375→2797, 1822→2199, 2261→2677, 602→849). gemini-job-rules.md:82-83·87 내용도 칸과 맞고, '끊김'과 메울 변경이 적혀 있다. 3·4행은 사람 단계다(analysis-linkage-map-2026-10-05.md:36) |

G8 메모 (통과한 항목의 근거):
- **1·2:** hook_reconcile은 :1947-1949다. H0의 세션 없는 호출 빼기는 :3057-3061에서 `session_started`를 남기고 diff.patch:876-877에서 뺀다. H1 문장은 :3309다.
- **3:** 사전 권한 확인 뒤 NEED_ADMIN이면 바뀌는 것이 0이다(diff.patch:1199-1204). 링크는 수만 센다(:1150-1152). Popen을 막은 채로 성공한다(diff.patch:2642).
- **4:** 표시 확인 :2219 → 쓰기 → :2241 check_rule_files 순서이고, set_label이 실패해도 `_job_hooks_place_ok`(:2032)가 막는다. 실행 뒤 대조는 :1990-1995다.
- **5:** :1153-1154, :1184-1185, 그리고 state.json을 지운 뒤 다시 걸리는지 보는 시험(diff.patch:2516-2524)이다.
- **6:** 실측 시험 4개는 시스템 드라이브 루트의 임시 폴더(TemporaryDirectory)에서만 돌고, 사장 홈·작업 폴더·E: 아래면 실패한다(diff.patch:3015-3025). ②는 통과했다.
- **8:** HOOK_SCRIPT_BYTES는 diff hunk 1곳만 바뀌었고(diff.patch:66-77), SETTINGS·DENY_RULES·AGENT_BYTES는 바뀌지 않았다. 새 실패 0개(checks.json `new_failures: []`, 대상 시험 362개 OK). 보고서 (a)~(e)가 있다.
- **9:** 결정적 시험은 래퍼로 돌리고, 고치기 전 코드면 0줄이 나온다(diff.patch:2268-2279). 파일·링크 시험이 있다(diff.patch:2306-2326). I9는 `FOLD AGENT_PLACE_NOT_EMPTY`를 그대로 단언한다(diff.patch:1953-1955).

```json
{"verdict": "FAIL", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:484,1948,2219,2299,3124-3128,3356,3877,3939"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk2a2/changed-files.txt:1-4; diff.patch:1308-1341"}, {"id": "G3", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:2299,3822"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:2219; diff.patch:312-323"}, {"id": "G5", "result": "PASS", "evidence": "diff.patch:1165-1168,2647-2654"}, {"id": "G6", "result": "FAIL", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:3158 (H0 clause of the I11 gate) has no test; only H1-not-PASS is asserted at manage-us-stock-strategy/tests/test_gemini_worker.py:5893"}, {"id": "G7", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:226,228"}, {"id": "G8", "result": "FAIL", "evidence": "task-prompt.md:106 test 7 'H0·H1 PASS 아님 → I11 NOT_RUN_H1' and Judge item 7 'I11 관문(H0·H1 / L1)': H0 half untested (gemini_worker.py:3158); items 1-6, 8, 9 PASS"}, {"id": "G9", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk2a2/task-prompt.md:134-137; docs/claude/gemini-job-rules.md:82-83,87; docs/claude/analysis-linkage-map-2026-10-05.md:36"}], "min_fixes": ["manage-us-stock-strategy/tests/test_gemini_worker.py: add a probe-level test where H0 is not PASS at the I11 gate while the I2 H0 pre-check and H1 pass (for example a fake agy control that turns hooks off for one later call such as _probe-i5, or mock gw.probe_hook_h0 to return FOLD); assert latest['items']['H1']['result'] == 'PASS', latest['items']['I11'] == {'result': 'FOLD', 'reason': 'NOT_RUN_H1'} and no _probe-i11-* call was made, so the H0 clause at gemini_worker.py:3158 is covered", "docs/claude/gemini-hk2a-report.md (b): list the new test"]}
```

VERDICT: FAIL

## Judge 보고 원문 (2회차 PASS)

# Judge 판정: gemini-hk2a2 (2회차, fix-1 반영 후)

판정은 **PASS**이고 class는 general입니다(class_ok=true). 병합 전에 고칠 항목은 없습니다. 1회차 Judge가 요구한 것은 H0 쪽 I11 관문 시험 추가와 보고 (b) 반영이었고, 둘 다 들어갔습니다. 대상 시험 363개가 통과했고 새 실패는 0입니다. 전체 실행의 실패 4개는 기준선의 4개와 같습니다.

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | `WinSec`(ctypes만, gemini_worker.py:484). 표시 확인이 쓰기보다 먼저 돎(:2219). Popen 직후 글 넣기 전에 무결성을 읽음(:2290~). classify에서 START_FAILED 다음에 NOT_LOW·INTEGRITY_UNKNOWN(:2501~). I11 관문(:3158). T0는 기록으로만 남음(:3166). L1(:3173). setup·undo 함수 있음. 남은 TODO 0 |
| G2 범위 | PASS | changed-files.txt:1-4가 모두 allowed_paths 안. ps1은 스위치 2개, 인자 2줄, 상호 배타 조건 1줄, 주석만 바뀜(diff.patch:1308-1341). 지운 `judge_tool_sub`·`PROBE_H1_TOOLS`·`OOT_UNCLEAR_KINDS`는 지시문 13·H1 변경 범위 안 |
| G3 주문·체결 추정 | PASS | diff에 주문 경로·키움 도구가 없음("order"로 걸린 곳은 `pre_order`와 시험 이름뿐). `Popen` 2개 단언 그대로(test_gemini_worker.py:5251-5255) |
| G4 정책·상태 쓰기 / fail-closed | PASS | 정책·상태 파일에 쓰는 새 경로 없음. 표시가 없거나 Windows가 아니면 SandboxError(:2219, `check_low_labels`). 관문은 기록의 `low_labels`와 지금 표시를 함께 봄(:849-881). `.agents` 표시 걸기가 실패하면 `_job_hooks_place_ok`(:2020-2034)에서 `RULE_FILE_FOUND`로 막힘. 무결성을 못 재면 그 건만 실패 |
| G5 비밀 | PASS | setup·undo 출력에는 자리 낱말과 수만 나옴(`_label_say`, diff.patch:1165-1168). 경로·사용자 이름이 없다는 단언 있음(diff.patch:2657-2664). 보고서에 사용자 이름·키·계좌 0건 |
| G6 단언·시험 | PASS | 지운 시험 0, skip·expectedFailure 추가 0(diff 검색 결과 없음). 바뀐 기대는 모두 지시문 13·5-1의 재정의 때문이고, 보고 (b)에 옛 기대 → 새 기대로 적힘. fix-1 새 시험(diff.patch:2843-2855). `test_hook_items_pass_and_the_verdict_still_folds`는 바뀌지 않음 |
| G7 class | PASS | 주문 단계·예산·상한·승인 상품·대조 불변 조건·정지 스위치 변경 없음. quantity_authority 추가 없음. `STOP_LOW`는 워커 안 걸쇠(:223-227) |
| G8 Judge 확인 1-9 | PASS | 1: G2와 같음. 2: 가장 많은 출처 규칙(diff.patch:505-507), H0 `no_session`(:876-877), H1 문장이 지시문과 글자 그대로 같음(diff.patch:2136). 3: 권한 사전 확인 → NEED_ADMIN이면 바꾸는 것 0, 중간 실패는 되돌림, 링크 안 따라감, Popen이 막힌 채로 성공(diff.patch:2650-2712). 4: :2219, `.agents` 보통 표시(:1843-1847), 실행 뒤 대조(:1987-1995). 5: kill 뒤 글 없음, `STOP_LOW`가 상태와 상관없이 맨 앞(:1143-1147, :1180-1184), state.json을 지워도 다시 걸림(diff.patch:2525-2534). 6: 임시 폴더는 시스템 드라이브 루트 아래만, 금지 위치 확인 있음(diff.patch:3039-3049), ② 통과(0x1000). 7: 무결성 선판정이 H0보다 먼저, I11 관문 두 가지, T0·파일 항목 빠짐, L1H·H3·L2가 NOT_BUILT라 판정 PASS 불가, schema 6, 관문 `low_labels`. 8: Popen 2개, 훅 바이트는 5-0 A 블록만 다름(test:5212-5224, 5324-5330). 9: 경합 결정적 시험·파일/링크 시험(diff.patch:2278-2336), I9가 계속 `FOLD AGENT_PLACE_NOT_EMPTY`(diff.patch:1963-1965) |
| G9 연결표 | PASS | task-prompt.md:128-137. 기준 행 번호를 hunk 오프셋으로 대조해 모두 맞음: run_child 1892, classify 2090, meta_latch_reason 884, stop_reason_from_metas 918, run_once 2375, prepare_sandbox 1822, process_job 2261, probe_gate_open 602. gemini-job-rules.md:82-83·87 내용도 칸과 맞고 끊김·메울 변경이 적혀 있음. 3행 ⑤는 gemini-sub-merge-review-2026-12-03.md:584(18절). 4행은 '사람 단계'로 표시돼 있고 analysis-linkage-map-2026-10-05.md:36이 이를 허용함. 보고서 연결표의 새 행 번호도 대조해 맞음(:2290·2501·1143·1180·2797·2199/2219·2677·849/872·3012·3166) |

```json
{"verdict": "PASS", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:484,2219,2290,2501,3158,3166,3173"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk2a2/changed-files.txt:1-4; workspace/outputs/dev-runs/gemini-hk2a2/diff.patch:1308-1341"}, {"id": "G3", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_gemini_worker.py:5251-5255"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:849-881,2020-2034,2219"}, {"id": "G5", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk2a2/diff.patch:1165-1168,2657-2664"}, {"id": "G6", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk2a2/diff.patch:2843-2855; workspace/outputs/dev-runs/gemini-hk2a2/checks.json:101"}, {"id": "G7", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:223-227"}, {"id": "G8", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk2a2/diff.patch:505-507,876-877,1963-1965,2136,2278-2336,2525-2534,2650-2712,3039-3049; manage-us-stock-strategy/tests/test_gemini_worker.py:5212-5224,5324-5330"}, {"id": "G9", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk2a2/task-prompt.md:128-137; docs/claude/gemini-job-rules.md:82-83,87; docs/claude/gemini-sub-merge-review-2026-12-03.md:584; docs/claude/analysis-linkage-map-2026-10-05.md:36"}], "min_fixes": []}
```

VERDICT: PASS

## 병합

- 병합 시각(UTC): 2026-12-04T04:31:59Z
- 병합 커밋: `dbb6c7ebba635414514d5e4e25674870b376cc5b` · 방식: ff

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/gemini-hk2a2/ 의 원본 기록입니다.)
