# dev-run gemini-sub — READY_TO_MERGE

- 시각(UTC): 2026-12-02T08:40:40Z → 2026-12-02T09:38:39Z
- 기준 커밋(base): `dc0d1294448ebe85ce6e527dd0e04ad6a44bfb6a` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 1
- 테스트: 기준선 Ran 4047 · 실패 4 → 변경 후 Ran 4125 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `7cf5aa99a8bfe4e43d514b14869d39c4863f4a3ea8de4e8d7b802e18bb0b7072`
- Judge 파일 sha256: `2ac8afb8de2e4f0ae9aacbd499f049d8e6e2ab65362c1ea6f7a1a9c3d3b09c75`
- 사유: 없음
- 다음: `.\tools\dev-merge.ps1 gemini-sub`

## 바뀐 파일

- `docs/claude/gemini-job-rules.md`
- `docs/claude/gemini-sub-report.md`
- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/scripts/register_gemini_worker_task.ps1`
- `manage-us-stock-strategy/scripts/run_gemini_worker.ps1`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`

## Judge 보고 원문 (1회차 FAIL)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | gemini_worker.py:1077-1157(run_once가 1~11 순서를 지킴), :1023-1074(검사→샌드박스→SENDING을 먼저 씀→실행→meta), :1240-1348(probe), :1407-1428(login). TODO 없음 |
| G2 범위 | PASS | changed-files.txt:1-6이 allowed_paths 6개와 같음(모두 새 파일 A). checks.json:105 reasons [] |
| G3 주문·키움·체결 추정 없음 | PASS | gemini_worker.py:840-844(agy 고정 인자만), :858(Popen 목록·shell=False). test_gemini_worker.py:1196-1199(kiwoom·auto_core 글자 없음 단언) |
| G4 정책·상태 쓰기 없음·fail-closed | PASS | 쓰는 곳은 workspace/outputs/gemini 아래뿐(gemini_worker.py:68, :238). 멈춤 동작: 켜기 :1084-1087, probe :1089-1091, meta :1095-1097, 검수 기록 없음 :467-468, state :1104-1107 |
| G5 비밀·계정 식별자 | PASS | 로그는 상태 코드만 ASCII로 남김(gemini_worker.py:298-308). meta에는 걸린 규칙 이름만 남음(:1031-1035, test_gemini_worker.py:761-775). 사장 계정 상수는 지시문이 허용한 llm_runner.py:60을 복사한 것이고 출력하지 않음 |
| G6 단언 약화 없음·새 동작마다 시험 | **FAIL** | Builder가 더한 멈춤·실패 코드 3개에 시험이 없음. ① `META_INVALID`(gemini_worker.py:1095-1097, 발생 :389·:394) ② `START_FAILED`(:860-861, :944-945) ③ `WORKER_EXCEPTION`·종료 코드 4(:1446-1451). test_gemini_worker.py에는 이 이름이 0건이고, STATE_INVALID만 :966-970에서 시험함. skip·expectedFailure 추가 없음 |
| G7 class | PASS (class_ok=true) | quantity_authority·주문 단계·예산·상한·대조 불변 조건 변경 없음(grep 0건). checks.json:100-101 class general, class_reasons [] |
| G8 지시문 Judge 확인 항목 1~10 | PASS | 1 changed-files.txt:1-6 · 2 gemini_worker.py:735-759, test:398-444, 두 .ps1에 환경 변수 줄 없음(test:1261) · 3 gemini_worker.py:840-858, test:494-517 · 4 :1079-1091, test:290-392 · 5 :459-544, test:788-1007 · 6 :589-651, :697-701, test:726-783 · 7 :108-114, :777-782, :940-967, test:531-545·624-677 · 8 아래 G9 · 9 checks.json:124 new_failures [], 보고 (a)~(e) 있음 · 10 :767-768, :1351-1402, :358-369, :1415-1422 |
| G9 연결표 | PASS | task-prompt.md:173-183의 모든 행 ⑥에 '끊김 — 메울 변경'이 있음. 보고 (b′)의 코드 행 25곳(gemini_worker.py:183·322·358·459·500·507·524·540·546·568·664·978·988·1023·1035·1083·1090·1101·1103·1113·1121·1129·1145·1148·1156)이 실제 함수·로그 줄과 맞음. gemini-job-rules.md:7·18·53·69 절 제목 맞음. 인용 문서 행도 확인함: external-claims-ledger.md:10, 설계 :210-229, dev-dashboard-protocol.md:16 |

```json
{"verdict": "FAIL", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1077-1157"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-sub/changed-files.txt:1-6"}, {"id": "G3", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:840-858"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:68,238,1084-1107,467-468"}, {"id": "G5", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:298-308,1031-1035; manage-us-stock-strategy/tests/test_gemini_worker.py:761-775"}, {"id": "G6", "result": "FAIL", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1095-1097,389,394 (META_INVALID), :860-861,944-945 (START_FAILED), :1446-1451 (WORKER_EXCEPTION) - no test in manage-us-stock-strategy/tests/test_gemini_worker.py"}, {"id": "G7", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-sub/checks.json:100-101"}, {"id": "G8", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-sub/task-prompt.md:185-195; checks.json:124"}, {"id": "G9", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-sub/task-prompt.md:173-183; docs/claude/gemini-sub-report.md:190-202; docs/claude/external-claims-ledger.md:10; docs/claude/dev-dashboard-protocol.md:16"}], "min_fixes": ["manage-us-stock-strategy/tests/test_gemini_worker.py: add a META_INVALID test - put one malformed result meta (broken JSON or non-bool leak_flag) under workspace/outputs/gemini/jobs/<id>/meta.json, run_once -> last log code META_INVALID and zero fake-agy calls (gemini_worker.py:1094-1097, 389, 394)", "manage-us-stock-strategy/tests/test_gemini_worker.py: add a START_FAILED test - inject a launcher that cannot start (nonexistent program or Popen raising OSError) -> meta status START_FAILED, sent true, no result.md, and the same id is not sent on the next run (gemini_worker.py:860-861, 944-945)", "manage-us-stock-strategy/tests/test_gemini_worker.py: add a WORKER_EXCEPTION test - make run_once raise (mock) -> main() returns 4 and the log gets one ASCII WORKER_EXCEPTION line holding only the exception type name (gemini_worker.py:1446-1451)", "docs/claude/gemini-sub-report.md: add the new tests to (b) and refresh the test count and last 3 lines in (c)"]}
```
VERDICT: FAIL

## Judge 보고 원문 (2회차 PASS)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | gemini_worker.py:1077-1157(1절 순서 1~8, 주석 번호와 일치), :1023-1074(검사→샌드박스→SENDING 먼저 쓰기→실행), :1240-1348(probe I1~I7), :1407-1428(--login). TODO·하드코딩 없음, 대상 시험 78개 OK(checks.json:140-148) |
| G2 범위 | PASS | changed-files.txt:1-6(새 파일 6개뿐) = task-prompt.md:198 allowed_paths. 켜기 파일·검수 기록·큐·llm_runner·llm_pilot_common·.gitignore·기존 시험 변경 없음 |
| G3 주문·체결 추정 | PASS | gemini_worker.py:840-844(agy 실행 인자만), :183-195(git은 `show HEAD:` 하나). 주문 경로·키움 호출 없음. test_gemini_worker.py:1255-1258 금지 글자 시험 |
| G4 정책·상태 쓰기 / fail-closed | PASS | 쓰는 곳은 workspace/outputs/gemini뿐(:68, :288, :568, :1072). 없거나 깨진 자료에서 멈추는 자리: 켜기 파일 :324-326 · probe 관문 :358-369 · 검수 기록 :466-468 · state :546-556 · meta :1093-1097 |
| G5 비밀·식별자 | PASS | 자식 환경은 새 dict만(:735-759). 로그는 ASCII 코드만(:298-308), 예외는 형 이름만(:1446-1451). CEO_ACCOUNT_ID(:83)는 지시문이 허용한 llm_runner.py:60 값의 복사이고 계좌 식별자가 아님. 보고서에 사용자 이름 없음 |
| G6 시험 | PASS | 고침 1회차의 시험 3개 확인: test_gemini_worker.py:1076(META_INVALID) · :1097(START_FAILED, 재전송 없음) · :1117(WORKER_EXCEPTION, 종료 코드 4). skip·expectedFailure 없음, new_failures [](checks.json:136) |
| G7 class | PASS | class general, class_reasons [](checks.json:112-113). diff에 권한 표지(README.md:58 목록)나 수량 권한 값 없음 |
| G8 Judge 확인 항목 | PASS | 아래 JSON의 G8-1~G8-10 |
| G9 연결표 | PASS | task-prompt.md:173-183. 보고서 (b′)(gemini-sub-report.md:105-117)가 가리키는 코드 행을 모두 원문과 대조해 일치. 인용 문서 행도 있음: external-claims-ledger.md:10 · 설계 210행(7절) · dev-dashboard-protocol.md:16. 행 번호를 못 단 칸은 ⑥에 '끊김 — 메울 변경·승인'을 적음(analysis-linkage-map:32 규칙과 맞음) |

```json
{"verdict": "PASS", "class_ok": true, "items": [
{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1077-1157, :1023-1074, :1240-1348, :1407-1428; checks.json:140-148"},
{"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-sub/changed-files.txt:1-6; task-prompt.md:198"},
{"id": "G3", "result": "PASS", "evidence": "gemini_worker.py:840-844, :183-195; test_gemini_worker.py:1255-1258"},
{"id": "G4", "result": "PASS", "evidence": "gemini_worker.py:68, :324-326, :358-369, :466-468, :546-556, :1093-1107"},
{"id": "G5", "result": "PASS", "evidence": "gemini_worker.py:735-759, :298-308, :1446-1451, :83 (= llm_runner.py:60); test_gemini_worker.py:425-444, :761-775"},
{"id": "G6", "result": "PASS", "evidence": "test_gemini_worker.py:1076, :1097, :1117; checks.json:136"},
{"id": "G7", "result": "PASS", "evidence": "checks.json:112-113; tools/dev_pipeline/README.md:58"},
{"id": "G8-1", "result": "PASS", "evidence": "changed-files.txt:1-6 (all A)"},
{"id": "G8-2", "result": "PASS", "evidence": "gemini_worker.py:735-759; test_gemini_worker.py:398-444, :1313-1324; run_gemini_worker.ps1 (no environment-variable read or write)"},
{"id": "G8-3", "result": "PASS", "evidence": "gemini_worker.py:840-844, :855-859; test_gemini_worker.py:494-517, :1274-1284"},
{"id": "G8-4", "result": "PASS", "evidence": "gemini_worker.py:322-353, :1080-1091; test_gemini_worker.py:290-392"},
{"id": "G8-5", "result": "PASS", "evidence": "gemini_worker.py:459-541, :572-584, :1104-1132; test_gemini_worker.py:788-1007"},
{"id": "G8-6", "result": "PASS", "evidence": "gemini_worker.py:148-156, :589-715; test_gemini_worker.py:701-783"},
{"id": "G8-7", "result": "PASS", "evidence": "gemini_worker.py:108-114, :777-782, :940-967; test_gemini_worker.py:531-545, :624-677"},
{"id": "G8-8", "result": "PASS", "evidence": "gemini-sub-report.md:105-117; external-claims-ledger.md:10; gemini-sub-design-2026-12-02.md:210; dev-dashboard-protocol.md:16"},
{"id": "G8-9", "result": "PASS", "evidence": "checks.json:136; gemini-sub-report.md:7, :57, :79, :105, :119, :128"},
{"id": "G8-10", "result": "PASS", "evidence": "gemini_worker.py:525-526, :574, :1351-1402, :358-369, :1407-1428; test_gemini_worker.py:903-939, :1171-1183, :1224-1236"},
{"id": "G9", "result": "PASS", "evidence": "task-prompt.md:173-183; gemini-sub-report.md:105-117; gemini-job-rules.md:7, :18, :53, :69; analysis-linkage-map-2026-10-05.md:32"}
], "min_fixes": []}
```

VERDICT: PASS

## 병합

- 병합 시각(UTC): 2026-12-02T23:51:04Z
- 병합 커밋: `5acd0d5d86719af9d2133c4d300c576709e344c4` · 방식: rebase

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/gemini-sub/ 의 원본 기록입니다.)
