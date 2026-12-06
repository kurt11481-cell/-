# dev-run sec-feed-sync — READY_TO_MERGE

- 시각(UTC): 2026-12-05T23:30:06Z → 2026-12-06T01:10:06Z
- 기준 커밋(base): `aeb26200032fe9855b2f2a729913d05b80ec3dbb` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 1
- 테스트: 기준선 Ran 4579 · 실패 4 → 변경 후 Ran 4589 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `57343fdfa92f5973430249119f8d44d4ea97a7d874d643dd842ef1cbba4eb6ad`
- Judge 파일 sha256: `df487f51d7d76991d01411e3317c30160643505b4fc4c7fa9af985976cf1088a`
- 사유: 없음
- 다음: `.\tools\dev-merge.ps1 sec-feed-sync`

## 바뀐 파일

- `docs/claude/sec-feed-sync-report.md`
- `manage-us-stock-strategy/assets/sec-official-event-intake-rules-v0.1.json`
- `manage-us-stock-strategy/scripts/sec_official_event_intake.py`
- `manage-us-stock-strategy/scripts/sec_scheduled_shadow.py`
- `manage-us-stock-strategy/tests/test_sec_official_event_intake.py`
- `manage-us-stock-strategy/tests/test_sec_scheduled_shadow.py`

## Judge 보고 원문 (1회차 FAIL)

결론: **FAIL**입니다. 코드는 지시문대로 구현됐고 G1~G8은 모두 통과했습니다. 다만 G9에서 보고서 연결표의 세 칸에 원문 줄 번호가 없습니다. 고칠 곳은 보고서 표 한 군데이고, 고친 뒤 재판정하면 됩니다. class_ok는 true라 사용자 승인은 필요 없습니다.

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | 대상 계산 함수: `sec_official_event_intake.py:392-476`. 실행 시작에서 한 번만 계산하고(1136-1140), 조회(1172-1204)와 대시보드(1248)가 그 결과를 씁니다. 대시보드 기본 경로도 계산을 거칩니다(881). manifest `rules_hashes` 첫 키는 규칙 파일이고 등록부 해시가 뒤에 붙습니다(1340). shadow 쪽은 `sec_scheduled_shadow.py:144-150,153-170,190-193,382,391`입니다. 하드코딩이나 남은 TODO는 없습니다. |
| G2 범위 | PASS | 바뀐 파일 6개가 모두 allowed_paths 안에 있습니다(`changed-files.txt:1-6`, `task-prompt.md:95`). ps1·등록부·상태 파일·통합 점검 지시문은 바뀌지 않았습니다. |
| G3 주문·키움·체결 추정 | PASS | diff의 추가·삭제 줄에서 주문·키움 표지를 찾아보니 0건입니다. 경계 감사는 그대로입니다(`sec_official_event_intake.py:1157-1159`). |
| G4 정책·상태 쓰기 없음, 실패는 막힘 | PASS | 등록부·상태 파일은 `read_bytes`로 읽기만 합니다(`sec_official_event_intake.py:392-402`). 출처가 깨지면 `SEC_SOURCE_INVALID`로 멈추고 고정 목록으로 대신 돌지 않습니다. 이 오류는 출력 폴더 생성(1145)과 SEC 요청(1166)보다 먼저 납니다. 시험: `diff.patch:567-617`. |
| G5 비밀·계좌 식별자 | PASS | 상태 파일에서는 holdings 키와 값의 참/거짓만 씁니다(`diff.patch:106-113`). 오류 문구에는 라벨만 들어갑니다. 보고서에 수량·금액·식별자가 없습니다. |
| G6 시험 | PASS | 기존 단언은 같은 뜻으로 바꿔 유지했습니다(`diff.patch:483-484`, `test_sec_scheduled_shadow.py:442-460`). skip이나 expectedFailure는 새로 없습니다. 새 동작마다 시험이 있습니다(`diff.patch:501-652,758-834`). 대상 시험 99개 중 실패 0, 기준선 대비 새 실패 0입니다(`checks.json:92-105`). 실제 등록부·상태 파일을 읽는 시험은 없습니다. |
| G7 class | PASS | 권한 표지 줄 변경이 0건입니다. quantity_authority 추가도 없습니다. class는 general입니다(`checks.json:68-69`). |
| G8-1 허용 파일·표지 줄 | PASS | 위 G2·G7과 같습니다. |
| G8-2 계산식·always·exclude 값 | PASS | 계산은 지시문 사양 2대로입니다. always → members(정렬) → held(정렬, MVLL 보유 시 MRVL 포함) 순이고 deferred 종목은 뺍니다. 규칙 파일 값(`diff.patch:11-15`)이 `integrated-check-prompt-v3.12.24-2026-12-04.txt:81,83`과 같은 글자입니다. |
| G8-3 막힘·대상 목록 하나 | PASS | 한 실행에서 계산은 1번입니다(spy로 확인, `diff.patch:619-652`). shadow도 한 프로세스에서 1번입니다(`diff.patch:795-834`). |
| G8-4 판정 규칙·접속 범위·시험 | PASS | route_materiality(`sec_official_event_intake.py:479-498`), ALLOWED_HOSTS, 요청 간격은 diff 밖입니다. 새 시험 6종이 모두 있고 대상 시험 실패는 0입니다. |
| G8-5 보고서와 연결표 | PASS | 보고서에 (a)~(d)와 연결표가 있습니다(`sec-feed-sync-report.md:13-94`). |
| G9 연결표 | **FAIL** | 원문 줄도 '끊김(…)'도 없는 칸이 셋입니다. 1행 ②는 파일 이름만 있고 줄 번호가 없습니다(`task-prompt.md:83`). 2행 ②는 '같음'이라 같은 문제를 물려받습니다(`task-prompt.md:84`). 2행 ⑤는 함수 이름만 있습니다(`task-prompt.md:84`). 보고서 표가 이 칸들을 그대로 옮겼습니다(`sec-feed-sync-report.md:92-93`). 앞선 판정 bar-isolate·gemini-hk2a4에서도 같은 경우를 FAIL로 봤습니다. 아래는 원문을 열어 맞는지 확인한 칸입니다: 1행 ③ 통합 점검 지시문 62-96·97행, 1행 ⑤ 85·97·174·195행, 2행 ③ `llm_pilot_srccheck.py:430-460`. 3행은 ⑥에 '끊김'과 메울 변경·승인 경로가 적혀 있어 문제 없습니다. |

```json
{"verdict": "FAIL", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/sec_official_event_intake.py:392-476,881,1136-1140,1248,1340; manage-us-stock-strategy/scripts/sec_scheduled_shadow.py:144-170,190-193,382,391"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/sec-feed-sync/changed-files.txt:1-6; task-prompt.md:95"}, {"id": "G3", "result": "PASS", "evidence": "diff.patch (no added/removed order or kiwoom marker lines); sec_official_event_intake.py:1157-1159 unchanged"}, {"id": "G4", "result": "PASS", "evidence": "sec_official_event_intake.py:392-402,1137-1145; diff.patch:567-617"}, {"id": "G5", "result": "PASS", "evidence": "diff.patch:106-113; docs/claude/sec-feed-sync-report.md (no quantities, amounts or identifiers)"}, {"id": "G6", "result": "PASS", "evidence": "diff.patch:483-484,501-652,758-834; test_sec_scheduled_shadow.py:442-460; checks.json:92-105"}, {"id": "G7", "result": "PASS", "evidence": "diff.patch (0 authority-marker lines changed); checks.json:68-69"}, {"id": "G8", "result": "PASS", "evidence": "items 1-5: diff.patch:11-15 vs integrated-check-prompt-v3.12.24-2026-12-04.txt:81,83; diff.patch:567-652,795-834; sec_official_event_intake.py:479-498 unchanged; docs/claude/sec-feed-sync-report.md:13-94"}, {"id": "G9", "result": "FAIL", "evidence": "task-prompt.md:83 cell 2 (contract file without line), :84 cell 2 ('같음') and cell 5 (function name without line); copied unchanged in docs/claude/sec-feed-sync-report.md:92-93. Verified: integrated-check-prompt-v3.12.24-2026-12-04.txt:62-97,85,174,195; llm_pilot_srccheck.py:430-460; row 3 marked 끊김 with closing change"}], "min_fixes": ["docs/claude/sec-feed-sync-report.md 연결표 1행 ②에 원문 행 추가: manage-us-stock-strategy/assets/sec-scheduled-shadow-contract-v0.1.json:3(task_name GuardedPortfolio-SEC-Shadow-v0.1)·:6-15(triggers, 22:00은 10행, 12:30은 15행). 2행 ②도 같은 행으로 적는다(또는 '1행 ②와 같음 — contract:3·6-15').", "같은 표 2행 ⑤에 줄 번호 추가: manage-us-stock-strategy/scripts/llm_pilot_srccheck.py:442·446(BROKEN_FILE)·:460(BAD_SEC_FIELDS)."]}
```

VERDICT: FAIL

## Judge 보고 원문 (2회차 PASS)

## 독립 Judge 판정 — sec-feed-sync (2회차)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | `sec_official_event_intake.py:405-476`: `_resolve_watchlist_rules`와 `resolve_watchlist_rules`를 실제로 구현했습니다. 대상은 always(MRVL·NBIS) → 관심 members(공백 제거·대문자·정렬) → 보유(ETF 5종 제외, 기초 종목 파생 포함, 정렬) 순서로 모이고, 중복은 처음 것만 남기며 deferred 종목은 빠집니다. 호출 자리는 `:881`, `:1137-1140`, `:1248`, `:1340` 네 곳입니다. 빈 껍데기·하드코딩·TODO는 없습니다. |
| G2 범위 | PASS | `changed-files.txt:1-6`의 6개 경로가 모두 allowed_paths 안에 있습니다. `checks.json`은 status OK, changes.added/deleted가 비어 있습니다. 목표와 무관한 부수 변경도 없습니다. |
| G3 주문·체결 추정 | PASS | diff에 주문 표지, 키움 도구, 체결 추정 코드가 없습니다. `audit_static_boundaries` 검사(`sec_official_event_intake.py:1157-1159`)는 그대로입니다. |
| G4 정책·상태 쓰기·fail-closed | PASS | 등록부와 상태 파일은 읽기만 합니다(`:392-402`, `:430-445`). 새 쓰기 경로는 시험 임시 폴더뿐입니다. 출처가 깨지면 `SEC_SOURCE_INVALID`로 멈추고, 네트워크 요청·폴더 만들기(`:1145`)보다 먼저 실패합니다(`:1137`). 고정 목록으로 대신 돌지 않습니다. |
| G5 비밀·계좌 식별자 | PASS | 상태 파일에서는 holdings 키와 값의 참/거짓만 씁니다(`:443-446`). manifest에도 상태 파일 해시를 더하지 않습니다(`:1340`, 시험 `test_sec_official_event_intake.py:651`). 보고서에 수량·금액이 없습니다. |
| G6 단언·skip·새 시험 | PASS | 지운 단언은 3줄(diff 483, 725-726)입니다. 모두 같은 강도의 단언으로 바뀌었습니다: 그 실행이 실제로 쓴 rules 파일의 해시와 비교, 기본 경로를 바꿔 끼운 같은 두 단언. skip이나 expectedFailure 추가는 없습니다. 새 시험은 intake 6개(`:501-652`)와 shadow 4개(17d~17g)입니다. 대상 시험 99개 실행, 실패 0입니다(`checks.json:109-117`). |
| G7 class | PASS | 주문 단계·도구·예산·상한·승인 상품·대조 불변 조건·정지 스위치를 바꾸지 않았습니다. 권한 표지 낱말이 든 추가·삭제 줄도 diff에 없습니다(Grep 0건). class_reasons는 비어 있습니다. |
| G8-1 허용 파일·표지 줄·보호 파일 | PASS | `changed-files.txt:1-6`. 등록부, 상태 파일, 통합 점검 지시문, ps1은 바뀐 목록에 없습니다. |
| G8-2 계산식·값 | PASS | 규칙 파일 `sec-official-event-intake-rules-v0.1.json:3-7`이 사양 1과 같습니다. exclude 목록은 통합 점검 `integrated-check-prompt-v3.12.24-2026-12-04.txt:81`, always는 `:83`과 글자가 같습니다. 계산식은 `sec_official_event_intake.py:434-463`입니다. |
| G8-3 fail-closed·한 실행 한 목록 | PASS | `sec_official_event_intake.py:414-465`, `:1137-1140`. intake 시험이 실패 10가지 경우에 전송 0회·출력 폴더 없음을 확인하고(`:567-617`), 계산 1회·조회 종목 = manifest = 대시보드도 확인합니다(`:619-652`). shadow 쪽은 프로세스당 1회 계산합니다(`sec_scheduled_shadow.py:382`, `:190-193`). |
| G8-4 판정 글자·접속 범위·시험 | PASS | route_materiality, 8-K 항목 표, ALLOWED_HOSTS는 diff에 없습니다. 기존 시험은 고정 상수나 가짜 등록부·상태를 씁니다(`test_sec_official_event_intake.py:360-369`, `:467`; `test_sec_scheduled_shadow.py:667-673`). subprocess 시험은 모두 임시 루트에서 돕니다(`:228`, `:291`, `:799` 등). 실제 등록부나 상태 파일을 읽는 시험은 없습니다. |
| G8-5 보고서·연결표 | PASS | `docs/claude/sec-feed-sync-report.md`에 (a) 13행, (b) 43행, (c) 75행, (d) 79행, 연결표 88행이 있습니다. |
| G9 연결표 | PASS | 표의 인용 줄을 원문과 대조했고 모두 맞습니다. ② `sec-scheduled-shadow-contract-v0.1.json:3`, `:6-15`(10행 22:00, 15행 12:30). ③ 통합 점검 지시문 62~96행(파이썬), 97행. ⑤ 85행(WATCHLIST 출력), 97행 ④, 174행(filings.watchlistMismatch), 195행(filings.status). 2행 ⑤는 `llm_pilot_srccheck.py:442`, `:446`(BROKEN_FILE), `:460`(BAD_SEC_FIELDS)입니다. 3행은 ⑥에 '끊김(…)'과 그것을 닫을 제안·승인이 적혀 있어, CLAUDE.md의 끊김 표기 규칙을 충족합니다. 1회차 Judge의 min_fixes 2건은 모두 반영됐습니다. |

```json
{"verdict": "PASS", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/sec_official_event_intake.py:405-476,881,1137-1140,1248,1340"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/sec-feed-sync/changed-files.txt:1-6; checks.json:17-24,87"}, {"id": "G3", "result": "PASS", "evidence": "diff.patch (no order markers); manage-us-stock-strategy/scripts/sec_official_event_intake.py:1157-1159"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/sec_official_event_intake.py:392-402,430-445,1137-1145"}, {"id": "G5", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/sec_official_event_intake.py:443-446,1340; manage-us-stock-strategy/tests/test_sec_official_event_intake.py:651"}, {"id": "G6", "result": "PASS", "evidence": "diff.patch:483-484,725-734; manage-us-stock-strategy/tests/test_sec_official_event_intake.py:501-652; manage-us-stock-strategy/tests/test_sec_scheduled_shadow.py:758-834(diff); checks.json:105-117"}, {"id": "G7", "result": "PASS", "evidence": "diff.patch (no authority-marker lines added/removed); checks.json:81-82"}, {"id": "G8-1", "result": "PASS", "evidence": "workspace/outputs/dev-runs/sec-feed-sync/changed-files.txt:1-6"}, {"id": "G8-2", "result": "PASS", "evidence": "manage-us-stock-strategy/assets/sec-official-event-intake-rules-v0.1.json:3-7; docs/claude/integrated-check-prompt-v3.12.24-2026-12-04.txt:81,83; manage-us-stock-strategy/scripts/sec_official_event_intake.py:434-463"}, {"id": "G8-3", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/sec_official_event_intake.py:414-465,1137-1145; manage-us-stock-strategy/scripts/sec_scheduled_shadow.py:190-193,382; manage-us-stock-strategy/tests/test_sec_official_event_intake.py:567-652"}, {"id": "G8-4", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_sec_official_event_intake.py:360-369,467; manage-us-stock-strategy/tests/test_sec_scheduled_shadow.py:443-450,667-673; checks.json:109-117"}, {"id": "G8-5", "result": "PASS", "evidence": "docs/claude/sec-feed-sync-report.md:13,43,75,79,88"}, {"id": "G9", "result": "PASS", "evidence": "manage-us-stock-strategy/assets/sec-scheduled-shadow-contract-v0.1.json:3,6-15; docs/claude/integrated-check-prompt-v3.12.24-2026-12-04.txt:62-97,174,195; manage-us-stock-strategy/scripts/llm_pilot_srccheck.py:430-460,442,446,460"}], "min_fixes": []}
```

VERDICT: PASS

## 병합

- 병합 시각(UTC): 2026-12-06T03:52:05Z
- 병합 커밋: `3f18fe7f7ececd4d018578f6d2feac5f792d2bcf` · 방식: ff

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/sec-feed-sync/ 의 원본 기록입니다.)
