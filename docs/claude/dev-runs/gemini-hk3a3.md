# dev-run gemini-hk3a3 — READY_TO_MERGE

- 시각(UTC): 2026-12-07T10:00:11Z → 2026-12-07T12:51:33Z
- 기준 커밋(base): `797c215d3c37df9d1d00e1e26bf1278ac953bd55` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 1
- 테스트: 기준선 Ran 4753 · 실패 4 → 변경 후 Ran 4759 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `e5f6238e9f83a8a044b8b77b0126c95a37dd41461257409f9812c9bb97383d51`
- Judge 파일 sha256: `b47844f2a36beb425a16295c85a24076603e3f45f2a083f69704bd14c6d78b83`
- 사유: 없음
- 다음: `.\tools\dev-merge.ps1 gemini-hk3a3`

## 바뀐 파일

- `docs/claude/gemini-hk3a3-report.md`
- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`

## Judge 보고 원문 (1회차 FAIL)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | `gemini_worker.py:1675~1681`(restrict_user가 `_logon_default_dacl` 부름, True가 아니거나 예외면 `_close` 후 None), `:1684~1722`(TokenLogonSid 28·GroupCount==1·S-1-5-18·ACL 크기 8+2×8+두 SID를 4바이트 맞춤·InitializeAcl·ACE 2번·SetTokenInformation 6·finally에서 LocalFree). TODO나 하드코딩 없음 |
| G2 범위·부수 변경 | **FAIL** | 바뀐 경로는 허용된 3개뿐(changed-files.txt:1~3). 그러나 `gemini_worker.py:1407`의 `FACT_KEYS =("has_restrictions", …)`에서 `=` 뒤 공백이 빠졌다(기준은 `FACT_KEYS = (`, diff.patch:20→26). 목표와 무관한 서식 변경이다 |
| G3 주문·체결 추정 | PASS | diff 전체가 토큰 기본 DACL 관련 ctypes 코드와 그 시험뿐. 주문 경로·키움 호출 없음 |
| G4 정책·상태 쓰기·fail-closed | PASS | 정책·상태 쓰기 경로 없음. 실패하면 `restrict_user`가 None을 돌려주고 `run`도 None(`:1477~1478`)이라 아무것도 띄우지 않는다 |
| G5 비밀·식별자 | PASS | SID 값은 호출 인자로만 넘어감(`:1702~1715`). 기록·출력 없음, `FACT_KEYS` 값 불변 |
| G6 단언·skip·새 시험 | PASS | 기존 단언 변경은 `test_gemini_worker.py:11126~11127` 주입 2줄뿐(허용 목록). 새 시험 `:11134~11332`. checks.json:91~96(634건 OK, skip 0), new_failures [] |
| G7 class | PASS | 주문 단계·예산·상한·대조 불변 조건·quantity_authority 변경 없음. checks.json:61 general |
| G8-1 허용 3파일·무관한 서식 변경 0 | **FAIL** | `gemini_worker.py:1407` 공백 삭제(위 G2) |
| G8-2 제한 길에만 DACL·소유자 등 불변·실패면 안 띄움·CreateProcessAsUserW 1곳 | PASS | `:1671`(인자 글자 그대로), `duplicate_primary` `:1771~1778` 변경 없음, `run` `:1453~` 변경 없음, `:1590` 1곳, 소유자 관련 낱말 없음(`test_gemini_worker.py:11325~11326`) |
| G8-3 SID·이름 미기록·FACT_KEYS·기록 꼴 | PASS | 값은 불변(`test_gemini_worker.py:11332`). 다만 그 줄의 서식이 바뀐 것은 G8-1 |
| G8-4 r1·운영·ps1·보조·훅 불변·`Popen(` 2 | PASS | diff에 해당 덩어리가 없다(diff.patch:5~119). 대상 시험 통과 |
| G8-5 허용된 단언만 변경·skip 0·새 실패 0 | PASS | checks.json:85, 91~96 |
| G8-6 연결표·보고 (a)~(e) | PASS(보고 문장 1건은 고쳐야 함) | 연결표 셀 확인: `:6791`·`:6607`·`:7219`·`:7221`·`ps1:38`·`:68~69`·`:1657`·`:1676`·`:1684`·`:1477~1478` 모두 원문과 맞음. 그러나 보고서 `gemini-hk3a3-report.md:22`의 "`FACT_KEYS` … diff에 없다"는 사실과 다르다 |
| G9 연결표 | PASS | task-prompt.md:60~67에 절이 있음. ②는 파일:줄, ③⑤는 '끊김(메울 변경 · 승인 경로)'이며 위 행 대조에서 일치 |

```json
{"verdict": "FAIL", "class_ok": true, "items": [
{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1675-1722"},
{"id": "G2", "result": "FAIL", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1407 (FACT_KEYS line reformatted: space after '=' removed; base 'FACT_KEYS = (', diff.patch:20->26)"},
{"id": "G3", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk3a3/diff.patch:1-332"},
{"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1679-1681,1477-1478"},
{"id": "G5", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1702-1715"},
{"id": "G6", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_gemini_worker.py:11126-11127,11134-11332; checks.json:85,91-96"},
{"id": "G7", "result": "PASS", "evidence": "checks.json:61-62"},
{"id": "G8-1", "result": "FAIL", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1407"},
{"id": "G8-2", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1671,1590,1771-1778; tests/test_gemini_worker.py:11325-11329"},
{"id": "G8-3", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_gemini_worker.py:11332"},
{"id": "G8-4", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk3a3/diff.patch:5-119"},
{"id": "G8-5", "result": "PASS", "evidence": "checks.json:85,91-96"},
{"id": "G8-6", "result": "PASS", "evidence": "docs/claude/gemini-hk3a3-report.md:22 (claim 'FACT_KEYS not in diff' is false until G8-1 is fixed)"},
{"id": "G9", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:6607,6791,7219,7221,1657,1676,1684,1477-1478; manage-us-stock-strategy/scripts/run_gemini_worker.ps1:38,68-69"}],
"min_fixes": [
"manage-us-stock-strategy/scripts/gemini_worker.py:1407 - restore the base text exactly: '    FACT_KEYS = (\"has_restrictions\", \"user_attributes\", \"user_enabled\", \"level\")' (space after '=')",
"docs/claude/gemini-hk3a3-report.md (c) lines 46-58 - after the fix, rerun the target tests and git diff --ignore-cr-at-eol --stat and paste the new output as printed (deletions drop from 3 to 2), so the report:22 claim that FACT_KEYS is not in the diff is true"]}
```

VERDICT: FAIL

## Judge 보고 원문 (2회차 PASS)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | `gemini_worker.py:1675-1681`: `restrict_user`가 새 토큰을 만든 뒤 `_logon_default_dacl`을 부르고, 값이 True가 아니거나 예외면 새 핸들을 닫고 None을 돌려줌. `gemini_worker.py:1684-1722`: 로그온 SID를 TokenLogonSid=28로 읽고 GroupCount==1과 빈 Sid를 확인한 뒤 SYSTEM SID, InitializeAcl(rev 2), ACE 2개(GENERIC_ALL), SetTokenInformation(6, 포인터 크기) 차례로 진행하고 finally에서 LocalFree. 빈 껍데기·하드코딩·TODO 없음 |
| G2 범위 | PASS | `changed-files.txt:1-3`의 3개 파일이 모두 allowed_paths 안. diff 한 덩어리마다 목표와 관련됨. 1차 Judge가 지적한 FACT_KEYS 줄은 원문대로 되돌림(`gemini_worker.py:1407`, diff에 없음). 두 파일 모두 `\r` 없이 끝나는 줄 0개(CRLF 유지) |
| G3 주문·체결 추정 | PASS | `diff.patch:1-333`: 토큰 DACL ctypes 호출만 있고 주문 도구·체결 추정 코드 없음 |
| G4 정책·상태 쓰기와 fail-closed | PASS | 새 파일 쓰기 경로 없음. 어느 단계든 실패·예외면 False가 되고 핸들을 닫은 뒤 None이 됨(`gemini_worker.py:1679-1681`). 이어서 `run`이 아무것도 띄우지 않음(`:1477-1478`) |
| G5 비밀·식별자 | PASS | 로그온 SID는 호출 인자로만 넘기고 저장·출력하지 않음(`gemini_worker.py:1702`, `:1710-1711`). `FACT_KEYS` 그대로(`:1407`). 보고서에 계정·사용자 이름 없음 |
| G6 단언·시험 | PASS | 바꾼 기존 단언은 주입 2줄뿐(`test_gemini_worker.py:11126-11127`). 기존 `seen` 단언·`len(seen)==1` 단언은 그대로(`:11129`, `:11132`). 새 시험 6개(`:11163`, `:11168`, `:11275`, `:11291`, `:11306`, `:11319`). skip·expectedFailure 0건. `checks.json:99` new_failures [], 대상 시험 634개 OK, 전체 시험 실패 4건은 기준선과 같음 |
| G7 class | PASS | `checks.json:75-76` class general, class_reasons []. 주문 단계·예산·상한·quantity_authority 변경 없음 |
| G8-1 허용 파일 3개, 무관한 서식 변경 0 | PASS | `changed-files.txt:1-3`, `diff.patch` 덩어리 5개(워커) + 2개(시험) |
| G8-2 제한 길에만 기본 DACL, 소유자 불변 | PASS | 제한 길에만 기본 DACL을 넣음(`gemini_worker.py:1702-1715`: 로그온 SID·SYSTEM, GENERIC_ALL, 개정 2). `CreateRestrictedToken` 인자는 원문 그대로(`:1671`). `duplicate_primary` 불변(`:1771-1778`), `run` 불변(`:1453-1527`). TokenOwner 관련 낱말 0개. `CreateProcessAsUserW` 바인딩은 1곳(`:1590`) |
| G8-3 SID·이름 미기록, FACT_KEYS 불변 | PASS | `gemini_worker.py:1407`. 시험이 단언함(`test_gemini_worker.py:11330`) |
| G8-4 측정·운영 길·ps1 불변, `Popen(` 2개 | PASS | diff에 `run_r1_trial`(`:6607`)·`run_r1_hook`(`:6791`)·main·ps1이 없음. `Popen(`는 2곳뿐(`gemini_worker.py:3857`, `:6331`). 워커에 ASCII 밖 문자와 `kiwoom` 0건 |
| G8-5 바꾼 단언·skip·새 실패 | PASS | 바꾼 단언은 허용 목록 안이고(보고서 `diff.patch:376-378`) 새 실패 0(`checks.json:99`). 전체 시험 수는 4753→4759로 늘었고 새 시험 6개와 일치 |
| G8-6 연결표와 보고 (a)~(e) | PASS | 보고서 연결표(`diff.patch:421-424`)의 ②는 `:6791`, `:6607`, `:7219`/`:7221`, ps1 `:38`, `:68~69`, `:1657`, `:1676`, `:1684`, `:1477~1478`을 가리키며, 실제 줄을 읽어 모두 맞음을 확인. ③⑤는 '끊김(메울 변경 · 승인 경로)' 형식. (a)~(e)가 모두 있음 |
| G9 연결표(지시문) | PASS | `task-prompt.md:64-67`. 기준선 행 번호도 맞음: restrict_user 1634, main 7123(현재 줄 − diff로 늘어난 줄 수 23·72로 계산), ps1 `:38`, `:64~69`. ③⑤는 끊김 형식 |

```json
{"verdict": "PASS", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1675-1722"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk3a3/changed-files.txt:1-3; gemini_worker.py:1407 FACT_KEYS restored"}, {"id": "G3", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk3a3/diff.patch:1-333"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1679-1681,1477-1478"}, {"id": "G5", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1702,1710-1711,1407"}, {"id": "G6", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_gemini_worker.py:11126-11132,11163-11330; checks.json:99"}, {"id": "G7", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk3a3/checks.json:75-76"}, {"id": "G8", "result": "PASS", "evidence": "gemini_worker.py:1590,1671,1771-1778,3857,6331; diff.patch:376-378,421-424"}, {"id": "G9", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk3a3/task-prompt.md:64-67; gemini_worker.py:1657,1676,1684,6607,6791,7219,7221; run_gemini_worker.ps1:38,64-69"}], "min_fixes": []}
```

VERDICT: PASS

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/gemini-hk3a3/ 의 원본 기록입니다.)
