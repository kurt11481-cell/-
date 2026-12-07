# dev-run core-timeout — NEEDS_APPROVAL

- 시각(UTC): 2026-12-06T22:40:14Z → 2026-12-07T00:34:13Z
- 기준 커밋(base): `919eeac5635a864e2edc9e5cd1ce5341b3613dab` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): authority (사유: AUTHORITY_PATH:manage-us-stock-strategy/scripts/auto_core.py, AUTHORITY_PATH:manage-us-stock-strategy/tests/test_auto_core_core_timeout.py)
- 상태: **NEEDS_APPROVAL** · 재시도: 1
- 테스트: 기준선 Ran 4670 · 실패 4 → 변경 후 Ran 4691 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `0dc59c568ee018fe13f838ba67b5bc2f81bef42ef03d62e79dfaf6a0ce46eda8`
- Judge 파일 sha256: `64f8e47a5f5406e599c4bbb2b6ce655fec7f06c6a519afe323776f10c16407c2`
- 사유: 없음
- 다음: `user decision, then .\tools\dev-merge.ps1 core-timeout -ApproveAuthority`

## 바뀐 파일

- `docs/claude/core-timeout-report.md`
- `manage-us-stock-strategy/scripts/auto_core.py`
- `manage-us-stock-strategy/tests/test_auto_core_core_timeout.py`

## Judge 보고 원문 (1회차 FAIL)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | 지시문의 여섯 가지를 모두 구현했습니다. 하드코딩이나 TODO는 없습니다.<br>• 종목당 제한 900초 상수: auto_core.py:81-85<br>• daily 수집기 기본값을 partial로 묶음: :562<br>• 파이프 없는 `run_collection`과 `_end_tree`: :232-258<br>• `_page_valid`와 `remove_partial_pages`: :261-306<br>• `collect_bars`가 `time.time()`을 적고, 시간 초과면 정리한 뒤 `StepFailure("BAR_COLLECTION_TIMEOUT:…")`를 `from exc`로 올림: :317-322<br>• docstring에 ASCII 한 문장 추가: :18-20 |
| G2 범위 | PASS | 바뀐 경로 3개(changed-files.txt:1-3)가 allowed_paths(task-prompt.md:13)와 같습니다.<br>`collect_30m.ps1`, `run_auto_core.ps1`, `register_auto_core_task.ps1`, decide, 스키마는 바뀌지 않았습니다. |
| G3 주문·체결 추정 | PASS | 주문 경로 문자열과 키움 주문 도구가 diff에 없습니다(새 테스트 파일 grep 0건, diff.patch 전체).<br>`taskkill`은 그 PID 트리만 끝냅니다(auto_core.py:236). `/IM`은 쓰지 않습니다. |
| G4 정책·상태 쓰기 / fail-closed | PASS | 새로 지우는 곳은 `pages_root/<종목>/*.json` 가운데 이번 호출 뒤에 바뀌고 검사에 떨어진 파일뿐입니다(auto_core.py:282-303). 정책·상태·장부 파일은 아닙니다.<br>시간 초과는 run FAIL입니다(:659-662). 정리가 실패해도 FAIL 이유는 바뀌지 않습니다(:304-305, test:285-293). |
| G5 비밀 | PASS | 새로 내는 출력은 표준 오류 한 줄뿐이고, 종목·파일 이름·예외 이름만 담습니다(auto_core.py:300-301).<br>FAIL 이유에는 종목과 초만 들어갑니다(:322). 명령줄과 프로필은 결과에 남지 않습니다. |
| G6 단언·skip·테스트 | PASS | 기존 테스트 파일은 고치지 않았습니다. skip이나 expectedFailure도 없습니다(새 파일 grep 0건).<br>새 테스트 21개가 지시문의 테스트 1~6을 덮습니다(test_auto_core_core_timeout.py:358-395). `load_tests`로 이 파일의 테스트만 돕니다(:398-406).<br>new_failures는 []입니다(checks.json:159). |
| G7 class | PASS | 권한 표지 4종 줄의 추가·수정·삭제가 없습니다. class_reasons는 AUTHORITY_PATH뿐입니다(checks.json:133-136).<br>한도·주문 단계·대조 불변식·킬 스위치·quantity_authority는 바뀌지 않았습니다. |
| G8-1 diff 구성 | PASS | 위 G2·G3·G7과 같습니다. 키움 호출이나 정책·상태 변경도 없습니다. |
| G8-2 900초·3600·600 | PASS | 900×3 = 2700 ≤ 3600입니다(auto_core.py:85, register_auto_core_task.ps1:25, test:365-374).<br>`collect_bars` 기본값은 3600 그대로입니다(auto_core.py:310). 스윙도 600 그대로입니다(:79, :570).<br>test_auto_core_swing_bars.py:398-399는 새 실패에 없습니다. |
| G8-3 이름 있는 FAIL / 격리 안 됨 | PASS | `ISOLATABLE_REASONS`는 바뀌지 않았습니다(auto_core.py:158). 보유 AAA와 관심 NEWW 모두 FAIL이고 result와 LATEST가 쓰입니다(test:363-395, auto_core.py:646-651·659-662). |
| G8-4 파이프 없음·트리 종료 | PASS | 세 입출력 모두 DEVNULL입니다(auto_core.py:252). taskkill 인자는 `/PID <pid> /T /F`이고 그다음 60초를 기다립니다. 실패하면 kill로 넘어가고, 예외는 모두 삼킨 뒤 원래 예외를 그대로 올립니다(:235-257, test:192-233). |
| G8-5 쓰다 만 페이지 | PASS | `since−2`초 이후에 바뀌었고 검사에 떨어진 파일만 지웁니다(auto_core.py:287).<br>검사 내용은 collect_30m.ps1:54-59와 같고, 지우는 폴더도 :37과 같습니다.<br>(a)(c)(d)는 남고 (b)만 지워집니다(test:253-272). 삭제 재시도 1초×2도 확인했습니다(test:303-317). |
| G8-6 실패 없는 날 출력 같음 | PASS | 기존 test_auto_core*.py에서 새 실패가 없습니다(checks.json:159). |
| G8-7 대상 테스트 | PASS | 새 파일: Ran 21, OK.<br>test_auto_core*.py: Ran 688에 실패 1건이 있습니다(checks.json:163-173). 이 1건은 기준선에도 있던 실패입니다(checks.json:4, 148-153).<br>• 실패한 테스트는 test_auto_core_decide.py:1360-1369입니다. 실제 card-evidence-registry.json:75의 SOXL `trim_target_weight: 0.1`을 읽고 None을 기대합니다.<br>• 이번 diff와 무관한 main 쪽 문제입니다. |
| G8-8 연결표 인용 행 | PASS | 지시문이 적은 행은 모두 원문과 맞습니다.<br>• register_auto_core_task.ps1:25(제한 60분), :86(화~토), :90<br>• auto_core.py 기준 줄 539~555, 562~565, 566~570은 diff 오프셋 +97을 더하면 지금 636-652, 659-662, 663-667과 같습니다.<br>• auto-core-alert.txt:36·37<br>• read.py:17·18<br>• collect_30m.ps1:46·54-59<br>• auto_core_decide.py:470 |
| G9 연결표 ②③⑤ | **FAIL** | 파일:줄도, 예약 trig id도, '끊김(…)'도 없는 칸이 셋 있습니다.<br>• 1행 ⑤ "알림 예약이 안 돌면 사장실 결과 모음이… 새 테스트 5"(task-prompt.md:90)<br>• 2행 ② "같은 run, 시간 초과 때만"(:91)<br>• 2행 ⑤ "새 테스트 4"(:91)<br>보고서 표(core-timeout-report.md:83-84)도 이 칸들을 그대로 옮겼습니다. 게다가 1행 ③의 줄 번호(alert.txt 37, read.py 17·18)와 ②의 except 분기 줄이 빠졌습니다.<br>같은 경우의 선례: docs/claude/dev-runs/bar-isolate.md:37(1회차 FAIL)과 :74(보고서 표를 채워 PASS). |

```json
{"verdict": "FAIL", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/auto_core.py:18-20,81-90,232-322,562"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/core-timeout/changed-files.txt:1-3; task-prompt.md:13"}, {"id": "G3", "result": "PASS", "evidence": "diff.patch (no order-path strings); auto_core.py:236 taskkill /PID /T /F only"}, {"id": "G4", "result": "PASS", "evidence": "auto_core.py:282-303 (deletes only pages_root/<symbol> partial pages),659-662; test_auto_core_core_timeout.py:285-293"}, {"id": "G5", "result": "PASS", "evidence": "auto_core.py:300-301,322"}, {"id": "G6", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_auto_core_core_timeout.py:358-406; checks.json:159"}, {"id": "G7", "result": "PASS", "evidence": "checks.json:133-136 AUTHORITY_PATH only; no authority-marker lines in diff"}, {"id": "G8", "result": "PASS", "evidence": "auto_core.py:79,85,158,252-257,287,310,562,570,646-651,659-662; register_auto_core_task.ps1:25,86,90; collect_30m.ps1:37,46,54-59; auto-core-alert.txt:36-37; read.py:17-18; auto_core_decide.py:470; test_auto_core_core_timeout.py:192-233,253-272,303-317,363-395; checks.json:4,148-153,159,163-173 (1 target failure is baseline: test_auto_core_decide.py:1360-1369 vs card-evidence-registry.json:75)"}, {"id": "G9", "result": "FAIL", "evidence": "task-prompt.md:90 row1 cell5, :91 row2 cells 2 and 5 have no file:line/trig id/끊김; copied to docs/claude/core-timeout-report.md:83-84, which also drops alert.txt:37/read.py:17-18 and the except-StepFailure line; precedent docs/claude/dev-runs/bar-isolate.md:37,74"}], "min_fixes": ["docs/claude/core-timeout-report.md:83 (연결표 1행): cell 5 - cite who notices as source lines: room digest docs/claude/scheduled-prompts/room-digest.txt:2,12,22 with trig_01DakfxnSdXaZHyx3dZriQpE / trig_0134esEM427fZYuUo8QwMtFu (docs/claude/scheduled-prompts/README.md:28), and test 5 as manage-us-stock-strategy/tests/test_auto_core_core_timeout.py:375-380 (asserts :363-372); if not citable write '끊김 — 메울 변경 · 승인 경로'. Same row: cell 2 add auto_core.py:659-662 for the except StepFailure record; cell 3 restore docs/claude/scheduled-prompts/auto-core-alert.txt:37 and auto-core-alert/read.py:17-18", "docs/claude/core-timeout-report.md:84 (연결표 2행): cell 2 cite manage-us-stock-strategy/scripts/auto_core.py:317-322 and :273-306; cell 5 cite manage-us-stock-strategy/tests/test_auto_core_core_timeout.py:253-272 (retry :303-317)", "leave code and tests unchanged"]}
```

VERDICT: FAIL

## Judge 보고 원문 (2회차 PASS)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | auto_core.py:85 `CORE_SYMBOL_TIMEOUT_S = 900`, :562 collector 기본값이 partial(timeout=900), :248-258 `run_collection`(파이프 없이 실행, 시간 초과 때 트리 종료 뒤 원래 예외를 다시 올림), :232-245 `_end_tree`, :273-306 `remove_partial_pages`, :317-322 이름 있는 `BAR_COLLECTION_TIMEOUT`, docstring :18-20. 빈 껍데기·하드코딩·TODO 없음 |
| G2 범위 | PASS | changed-files.txt:1-3 = allowed_paths 3개뿐. checks.json `status OK`, `reasons []`. 목표와 무관한 변경 없음(diff.patch:1-153) |
| G3 주문 경로·체결 추정 | PASS | 새 문자열은 `taskkill /PID <pid> /T /F`(auto_core.py:236)뿐. NoOrderPathTests 정규식(test_auto_core.py:1578-1579)에 걸리는 문자열 없음. 키움 호출 추가 없음(collect_bars 명령 :313-316 그대로) |
| G4 정책·상태 쓰기 / fail-closed | PASS | 지우는 대상은 `pages_root/<symbol>/*.json`뿐(auto_core.py:282-293). 정책·상태 쓰기 경로 추가 없음. 시간 초과는 run FAIL(:659-662). 정리 예외는 FAIL 이유를 바꾸지 않음(:304-305, 테스트 :341-348) |
| G5 비밀 | PASS | stderr에는 종목/파일명·예외 종류만 씀(auto_core.py:300-301). StepFailure 글자에 명령줄·profile 없음(:322) |
| G6 단언·skip·새 동작 테스트 | PASS | 기존 테스트 파일 변경 없음(changed-files.txt). skip·expectedFailure 추가 없음. checks.json `new_failures []`. 새 동작별 테스트 21개(test_auto_core_core_timeout.py:114-395) |
| G7 class | PASS | 권한 표지 줄(auto_core.py:586·592)은 diff 밖. 주문 단계·도구·예산·상한·대조 불변식·정지 스위치 변경 없음. quantity_authority 새 값 없음. class "authority"는 경로 때문(checks.json class_reasons) |
| G8-1 diff 범위·금지 변경 없음 | PASS | changed-files.txt:1-3. 스키마 감사 PASS(checks.json `schema`) |
| G8-2 900초 ≤ 60분의 1/3, 3600·600 유지 | PASS | auto_core.py:85, :310 `timeout: int = 3600`, :79·:570 600. register_auto_core_task.ps1:25 `LimitMinutes = 60`. test_auto_core_swing_bars.py:398-399 통과 |
| G8-3 이름 있는 FAIL, 격리 안 됨 | PASS | auto_core.py:158 `ISOLATABLE_REASONS` 그대로. 테스트 :375-395(NEWW는 격리 가능 집합 patch 상태, bar_isolate:87과 같음) |
| G8-4 파이프 없음·PID 트리만 종료 | PASS | auto_core.py:252 DEVNULL 3개, :236 `/PID … /T /F`(`/IM` 없음), :255-257 bare `raise`. 테스트 :192-233 |
| G8-5 쓰다 만 페이지만 삭제 | PASS | auto_core.py:285-303. 검사는 collect_30m.ps1:54-59와 같음(:261-270). 테스트 :253-272, 재시도 :303-317 |
| G8-6 실패 없는 날 T1 출력 동일 | PASS | daily 본문은 collector 기본값 한 줄만 바뀜(diff.patch:144-150). checks.json 새 실패 없음 |
| G8-7 대상 테스트 | PASS | 새 파일 21개 통과. test_auto_core* 실패 1건(test_auto_core_decide RegistryTests SOXL `trim_target_weight 0.1`, attempt-1/target-1.err:3-9)은 기준선에 이미 있는 실패이고, 실제 card-evidence-registry 자료 때문이며 이번 diff와 무관(checks.json `new_failures []`, baseline failure_count 4) |
| G8-8 / G9 연결표 | PASS | 지시문 칸 대조: register_auto_core_task.ps1:25·86, 기준 auto_core 539-555·562-565·566-570 → 새 636-652·659-662·663-667, auto-core-alert.txt:36·37, read.py:17·18, collect_30m.ps1:46·54-59 모두 일치. 지시문 ⑤칸(줄 위치 없음)은 보고서 core-timeout-report.md:83-84가 원문 위치로 채움: README.md:28 trig_01DakfxnSdXaZHyx3dZriQpE·trig_0134esEM427fZYuUo8QwMtFu, room-digest.txt:2·12·22, 테스트 :375-380·:363-372·:253-272·:303-317 모두 일치 |

```json
{"verdict": "PASS", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/auto_core.py:85,232-258,273-322,562"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/core-timeout/changed-files.txt:1-3; checks.json status OK"}, {"id": "G3", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/auto_core.py:236,313-316; manage-us-stock-strategy/tests/test_auto_core.py:1578-1579"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/auto_core.py:282-305,659-662"}, {"id": "G5", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/auto_core.py:300-301,322"}, {"id": "G6", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_auto_core_core_timeout.py:114-395; checks.json new_failures []"}, {"id": "G7", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/auto_core.py:586,592 unchanged; diff.patch:1-153"}, {"id": "G8-1", "result": "PASS", "evidence": "changed-files.txt:1-3; checks.json schema PASS"}, {"id": "G8-2", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/auto_core.py:79,85,310,570; manage-us-stock-strategy/scripts/register_auto_core_task.ps1:25; manage-us-stock-strategy/tests/test_auto_core_swing_bars.py:398-399"}, {"id": "G8-3", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/auto_core.py:158,646-651; manage-us-stock-strategy/tests/test_auto_core_core_timeout.py:375-395"}, {"id": "G8-4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/auto_core.py:236,252,255-257"}, {"id": "G8-5", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/auto_core.py:261-303; manage-us-stock-strategy/tests/test_auto_core_core_timeout.py:253-317"}, {"id": "G8-6", "result": "PASS", "evidence": "diff.patch:144-150; checks.json new_failures []"}, {"id": "G8-7", "result": "PASS", "evidence": "checks.json tests.targets (only baseline failure test_auto_core_decide RegistryTests SOXL); attempt-1/target-1.err:3-9"}, {"id": "G9", "result": "PASS", "evidence": "docs/claude/core-timeout-report.md:83-84; docs/claude/scheduled-prompts/auto-core-alert.txt:36-37; docs/claude/scheduled-prompts/auto-core-alert/read.py:17-18; docs/claude/scheduled-prompts/room-digest.txt:2,12,22; docs/claude/scheduled-prompts/README.md:28; manage-us-stock-strategy/scripts/collect_30m.ps1:46,54-59"}], "min_fixes": []}
```

VERDICT: PASS

## 병합

- 병합 시각(UTC): 2026-12-07T00:36:10Z
- 병합 커밋: `43d3d1a8eacc311548ab90c3016446a27b914450` · 방식: ff
- 사용자 승인(-ApproveAuthority): 2026-12-07T00:36:05Z

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/core-timeout/ 의 원본 기록입니다.)
