# dev-run groom-up — FAIL

- 시각(UTC): 2026-12-14T10:50:19Z → 2026-12-14T11:36:08Z
- 기준 커밋(base): `a5c0657693838220294c52d3ed880bfdf33c3a1a` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): authority
- 상태: **FAIL** · 재시도: 1
- 테스트: 기준선 Ran 5001 · 실패 4 → 변경 후 Ran None · 새 실패 0 · skipped 3->None · 스키마 감사 PASS->PASS
- diff_hash: `None`
- Judge 파일 sha256: `None`
- 사유: judge_fail_after_fix
- 다음: `see docs/claude/dev-runs/groom-up.md`

## 바뀐 파일

- `docs/claude/groom-up-report.md`
- `manage-us-stock-strategy/assets/gemini-room-up-config.json`
- `manage-us-stock-strategy/scripts/gemini_room_unpack.py`
- `manage-us-stock-strategy/scripts/gemini_room_up.py`
- `manage-us-stock-strategy/scripts/register_gemini_room_task.ps1`
- `manage-us-stock-strategy/tests/test_gemini_room_up.py`

## Judge 보고 원문 (1회차 FAIL)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | `gemini_room_up.py:79-136`(틀 11개) · `:818-840`(2~7단계 확인) · `:844-882`(8~14단계) · `:895-922`(RUNNING을 배타적으로 만들고 끝에 고쳐 씀) · `:929-945`(0→1→0-1→0-2 순서) · `:948-1011`(미리 보기) · `:1043-1081`(시작 검사) · `register_gemini_room_task.ps1:95-287`. 빈 함수·하드코딩·TODO 없음 |
| G2 범위 | PASS | `changed-files.txt:1-6`이 allowed_paths와 같음. unpack 변경은 `diff.patch:5-31`뿐(import 1줄·인자 1줄·절대 경로 확인 3줄·`disk_dir` 전달 1줄) |
| G3 주문·체결 추정 | PASS | 틀에는 Hyper-V·Net cmdlet만 있음(`gemini_room_up.py:79-136`). diff에 주문 표지와 키움 호출 0건(diff.patch 검색) |
| G4 정책·상태 쓰기 / fail-closed | PASS | 쓰는 곳은 AdminDir뿐: `:725-740`·`:787`·`:911`·`:921`·`:713-715`. 없는 값·형식 오류는 실패로 처리: `:427-451`·`:392-411`·`:548-577`·`:1043-1081` |
| G5 비밀·계좌 | PASS | 비밀 읽기·출력 없음. 자식 환경은 부모를 복사하지 않는 고정 표(`:310-331`). diff 검색에서 `.env`는 `os.environ`(시험의 가짜 환경 주입 `test:913`) 1건뿐 |
| G6 단언·skip·새 동작 시험 | **FAIL** | skip·단언 약화 0(`checks.json:92-116`). 새로 더한 동작 3개에 시험이 없음(시험 파일에서 `INTERNAL`·`emergency`·`DISK:PATH`·`"Count"` 검색 0건): ① `ABORT:INTERNAL` 경로 `:884-893`·`:903-906` — 켠 뒤 예외가 나면 SYSTEM 권한으로 stop·detach에 닿는 길인데 '켜진 방에서 떼지 않음'이 시험되지 않음 ② PS 5.1 감싸기 풀기 `:407-408` ③ `ABORT:DISK:PATH` `:679-680` |
| G7 class | PASS (class_ok=true) | `task-prompt.md:195`와 `checks.json:76`의 class가 authority. 주문 단계·도구·예산·상한·승인 상품·대조 불변 조건·정지 스위치·quantity_authority 변경 0 |
| G8-1 diff 모양 | PASS | `diff.patch:1-31`, `gemini_room_unpack.py:19,201,203-205,211` |
| G8-2 확인 단계에서 멈추면 바꾸는 틀 0 | PASS | `test:250-262`(run_case가 매번 assert_no_change), `:371-482` |
| G8-3 ACL 8줄·9칸 집합 | PASS | `gemini_room_up.py:72-73,509-512,858-864`, `test:498-518,349-358` |
| G8-4 값 검증·cmdlet·subprocess·환경 | PASS | `:59-61,361-389,349-358,310-331`, `test:749-777,997-1037,902-928` |
| G8-5 stop·떼기 규칙 | PASS(코드) | stop 틀 1곳 `:126`, 부르는 곳 `:654-656` → `:671,880,780`. 켜진 방에서 안 뗌 `:668-673,880-881,779-781`. 뗀 뒤 다시 읽기 `:658-666`. 되돌린 뒤 상태 재확인 `:847-852`. unpack·gate import 없음 `:19-34`. 예외 경로 시험 누락은 G6에서 다룸 |
| G8-6 관리자·사용자 나누기·등록 스크립트 | PASS | `:691-721`, `test:268-308,328-347`. ps1 검사 `:112-128,131-189`, 해시 대조 `:205-218`, 등록 `:261-263`(비밀번호 인자 없음), 동작은 AdminDir 사본만 `:244-250`, `Remove-Item` 없음 |
| G8-7 class authority | PASS | `task-prompt.md:195` |
| G8-8 시험·보고서 | PASS | `checks.json:92-116`(61·77·2 통과, skip 0), `groom-up-report.md:6-146`의 (a)~(e) 있음, 표지 문자열·키·사용자 이름 없음 |
| G9 연결표 | PASS | `task-prompt.md:168-176`. ②③ 칸은 '파일:줄' 대신 '이 작업 파일 + 단계' 꼴이어서 글자 그대로의 형식과는 다름. 대신 가리키는 줄을 diff에서 읽어 맞는지 확인함: up.py `:725-740,907-921`, ps1 `:252-256`, pack.py `:291,296`, up.py `:691-721`, `:111-128`/`:1058-1064`, `:83-84`/`:1103-1105`, `:427-451,838-839,847-852,858-864`, `:534-543,825-826`. 아직 없는 줄(room-io·host-status)은 ⑥에 '끊김(메울 변경·승인)'으로 적혀 있음(`groom-up-xreview-2026-12-14.md:210-212`). 형식만 문제로 막지 않은 것은 판단이다: 지시문은 Builder가 고칠 수 있는 파일 밖이고, 같은 꼴을 쓴 groom-io가 병합됨(`groom-io-builder-prompt.md:208-211`) |

```json
{"verdict": "FAIL", "class_ok": true, "items": [
{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_room_up.py:79-136,818-945,1043-1081; register_gemini_room_task.ps1:95-287"},
{"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/groom-up/changed-files.txt:1-6; diff.patch:5-31"},
{"id": "G3", "result": "PASS", "evidence": "gemini_room_up.py:79-136 (Hyper-V/Net cmdlets only); no order markers in diff.patch"},
{"id": "G4", "result": "PASS", "evidence": "gemini_room_up.py:713-715,725-740,787,911,921 (AdminDir only); fail-closed 392-451,548-577,1043-1081"},
{"id": "G5", "result": "PASS", "evidence": "gemini_room_up.py:310-331 fixed env; no secret reads"},
{"id": "G6", "result": "FAIL", "evidence": "untested new behaviors: gemini_room_up.py:884-893,903-906 (ABORT:INTERNAL incl. after-start stop/detach route), 407-408 (PS 5.1 value/Count unwrap), 679-680 (ABORT:DISK:PATH); test_gemini_room_up.py has 0 matches for INTERNAL/emergency/DISK:PATH/Count; no skip or weakened assertion (checks.json:92-116)"},
{"id": "G7", "result": "PASS", "evidence": "task-prompt.md:195 class authority; checks.json:76-77; no order/limit/kill-switch/quantity_authority change"},
{"id": "G8-1", "result": "PASS", "evidence": "diff.patch:1-31; gemini_room_unpack.py:19,201,203-205,211"},
{"id": "G8-2", "result": "PASS", "evidence": "test_gemini_room_up.py:250-262,371-482"},
{"id": "G8-3", "result": "PASS", "evidence": "gemini_room_up.py:509-512,858-864; test_gemini_room_up.py:349-358,498-518"},
{"id": "G8-4", "result": "PASS", "evidence": "gemini_room_up.py:59-61,310-331,349-389; test_gemini_room_up.py:749-777,902-928,997-1037"},
{"id": "G8-5", "result": "PASS", "evidence": "gemini_room_up.py:126,654-673,779-781,847-852,880-881; test_gemini_room_up.py:575-616,630-660,1039-1052"},
{"id": "G8-6", "result": "PASS", "evidence": "gemini_room_up.py:691-721; register_gemini_room_task.ps1:112-218,244-263; test_gemini_room_up.py:268-347,1080-1094"},
{"id": "G8-7", "result": "PASS", "evidence": "task-prompt.md:195"},
{"id": "G8-8", "result": "PASS", "evidence": "checks.json:92-116; docs/claude/groom-up-report.md:6-146"},
{"id": "G9", "result": "PASS", "evidence": "task-prompt.md:170-176; anchors verified in diff (gemini_room_up.py:534-543,691-721,725-740,825-864,907-921,1058-1064,1103-1105; register_gemini_room_task.ps1:83-84,111-128,252-256; gemini_room_pack.py:291,296); breaks declared in col 6 (groom-up-xreview-2026-12-14.md:210-212)"}
], "min_fixes": [
"test_gemini_room_up.py: ABORT:INTERNAL tests - (a) unexpected exception during checks (e.g. common.read_payload raises RuntimeError) -> up-abort record outcome ABORT:INTERNAL, no change template, no up.json; (b) fake ps raises on 'start' with room Running then Off -> names end state, stop, state, detach, disks and outcome ABORT:INTERNAL; same with room staying Running -> detach 0 and ABORT:STOP_FAILED; (c) fake ps raises on 'attach' -> detach and disks called, start 0",
"test_gemini_room_up.py: PS 5.1 wrapper test for _list (gemini_room_up.py:407-408) - {\"vm\": {\"value\": [...], \"Count\": 1}} is read as the list, any other dict shape -> ABORT:PS_OUTPUT",
"test_gemini_room_up.py: ABORT:DISK:PATH test (gemini_room_up.py:679-680) - admin disk path not matching DISK_PATH_RE -> ABORT:DISK:PATH with zero templates",
"docs/claude/groom-up-report.md: add the new tests to (b) and refresh (c) with the re-run outputs"
]}
```
VERDICT: FAIL

## Judge 보고 원문 (2회차 FAIL)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | 지시문의 실행 순서가 모두 실제 코드로 있다. 시작 검사 `gemini_room_up.py:1043-1081`, `up` 929-945, 죽은 실행 정리 763-788, job 고르기 792-814, 확인 단계 818-840, 바꾸는 단계 844-882, 비상 처리 884-893, 미리 보기 948-1011. 틀 11개는 80-136, 고정 환경 표는 310-331이다. 빈 껍데기·하드코딩·TODO는 없다. 등록 스크립트는 `register_gemini_room_task.ps1:96-287`이다. |
| G2 범위 | PASS | 바뀐 파일은 허용된 6개뿐이다(`changed-files.txt:1-6`). `gemini_room_unpack.py`는 지시문이 허용한 네 곳만 바뀌었다: import 1줄, argparse 1줄, 절대 경로 확인, `disk_dir` 전달(`diff.patch:5-28`). 줄바꿈은 CRLF 그대로다(221줄 모두 CRLF). |
| G3 주문·키움·체결 추정 | PASS | 새 파일 네 개에서 kiwoom·quantity_authority·order_ticket을 찾았고 0건이다. 틀 안의 cmdlet은 Hyper-V·네트워크 읽기와 방 조작뿐이다(`gemini_room_up.py:79-136`). |
| G4 정책·상태 쓰기 / fail-closed | PASS | 쓰는 곳은 AdminDir 안뿐이다: 기록(`gemini_room_up.py:725-735`, 787, 907-921)과 관리자 디스크(706-721). 사용자 쪽은 읽기만 한다(`gemini_room_common.py:408,413`; `record_dir`는 경로 계산만, 169-172). 확인이 하나라도 어긋나면 방을 켜지 않는다(548-577, 427-451, 1046-1081). |
| G5 비밀·식별자 | PASS | 부모 환경을 읽지 않고 고정 표로 새로 만든다(`gemini_room_up.py:310-331`). 기록에는 정해진 칸만 들어가고 해시는 남지 않는다(시험 `test_gemini_room_up.py:406-412`). 보고서에 사용자 이름이나 실제 경로의 사용자 부분이 없다. |
| G6 시험 | PASS | 시험 67개 OK, skip 0, 새 실패 0이다(`checks.json:106-131`). skip·expectedFailure·vault·`fake-`는 0건이다. 지시문 시험 목록이 모두 있고(`test_gemini_room_up.py:267-1195`), 1회차 고칠 항목도 들어갔다: INTERNAL 435-446·647-685, PS 5.1 감싼 배열 448-470, DISK:PATH 422-433. |
| G7 class | PASS (class_ok true) | class는 authority이고 class_reasons는 비어 있다(`checks.json:90-91`, `task-prompt.md:195`). 주문 단계·도구·예산·상한·승인 상품·대조 불변 조건·정지 스위치는 바뀌지 않았고, quantity_authority도 더해지지 않았다. |
| G8-1 바뀐 범위 | PASS | `changed-files.txt:1-6`, `diff.patch:1-31` |
| G8-2 확인 단계에서 바꾸는 틀 0 | PASS | `run_case`가 바꾸는 틀이 하나도 없음을 단언한다(`test_gemini_room_up.py:250-262`). 시험은 371-532행이다. |
| G8-3 ACL 8줄·9칸 집합 | PASS | 대조는 `gemini_room_up.py:509-512`, 어긋나면 start 전에 멈춘다(859-864). 시험은 548-568행이다. |
| G8-4 틀 값·cmdlet·금지 낱말·subprocess·환경 | PASS | 값 검증 `gemini_room_up.py:361-389`. 시험: 소스 계약 1087-1127, 환경 992-1018, 값 거부 839-867. |
| G8-5 stop 틀·떼기 | PASS | stop 틀은 하나다(126). stop을 부르는 곳은 `after_start_failure`·시간 초과(change)·`_close_stale` 셋이다(668-673, 880-882, 776-781; 시험 1129-1142). 떼기 뒤 다시 읽는다(658-666). 되돌린 뒤 상태를 다시 본다(848-852). |
| G8-6 관리자·사용자 나누기·등록 스크립트 | PASS | stage는 쓴 뒤 해시를 다시 본다(706-721). 사용자 쪽 파일은 실행 전후 같다(시험 305). 등록 스크립트는 python 폴더 검사(112-128)와 AdminDir 검사(132-189)를 하고, 복사 뒤 해시 대조(205-218)를 한 다음에야 등록한다(262). 주체 줄은 261행, `Remove-Item`은 없다. |
| G8-7 class authority | PASS | `task-prompt.md:195` |
| G8-8 시험·보고·연결표 꼴 | **FAIL** | 새 실패 0이고 보고 (a)~(e)도 있다(`groom-up-report.md:6-147`). 그러나 연결표 ②③⑤ 칸이 형식을 지키지 않았다. G9를 보라. |
| G9 연결표 ②③⑤ | **FAIL** | 지시문 표(`task-prompt.md:172-176`)의 ②③⑤ 칸에 파일:줄이 하나도 없다. "이 작업 `gemini_room_up.py` 4단계·stage", "`gemini_room_pack.py`(groom-io)", "설계 4-1절", "room-io(새…)", "host-status WARN(새 줄)"처럼 서술뿐이다. 칸 안에 '끊김(…)' 표시도 없다(⑥에만 있음). 보고서에도 연결표가 없다(`groom-up-report.md:147`, 한 줄 언급뿐). 같은 날 groom-io 1회차 Judge가 같은 종류를 FAIL로 판정했고, 2회차는 보고서 표의 파일:줄로 고친 뒤 PASS했다(`docs/claude/dev-runs/groom-io.md:43,87`). |

```json
{"verdict": "FAIL", "class_ok": true, "items": [
{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_room_up.py:79-136,310-331,763-814,818-893,929-1011,1043-1081; register_gemini_room_task.ps1:96-287"},
{"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/groom-up/changed-files.txt:1-6; diff.patch:5-28 (unpack: import, argparse, abs check, disk_dir pass only; CRLF kept 221/221)"},
{"id": "G3", "result": "PASS", "evidence": "grep kiwoom|quantity_authority|order_ticket over 4 new files = 0; gemini_room_up.py:79-136 Hyper-V/net cmdlets only"},
{"id": "G4", "result": "PASS", "evidence": "gemini_room_up.py:706-735,787,907-921 (writes only AdminDir); gemini_room_common.py:169-172,408,413 (user side read only); fail-closed gemini_room_up.py:427-451,548-577,1046-1081"},
{"id": "G5", "result": "PASS", "evidence": "gemini_room_up.py:310-331 (fixed env, no parent copy); test_gemini_room_up.py:406-412 (no hash in abort record); docs/claude/groom-up-report.md no user name/path"},
{"id": "G6", "result": "PASS", "evidence": "checks.json:106-131 (67 ran, 0 skipped, new_failures []); test_gemini_room_up.py:267-1195; fix-1 tests at 422-470,647-685"},
{"id": "G7", "result": "PASS", "evidence": "checks.json:90-91; task-prompt.md:195 class authority; no order stage/tool/budget/cap/invariant/kill switch/quantity_authority change"},
{"id": "G8", "result": "FAIL", "evidence": "items 1-7 PASS (changed-files.txt:1-6; test_gemini_room_up.py:250-262,548-568,839-867,992-1018,1087-1142; gemini_room_up.py:126,361-389,509-512,658-673,706-721,848-864; register_gemini_room_task.ps1:112-218,261-262); item 8 FAIL via G9 (linkage cell form)"},
{"id": "G9", "result": "FAIL", "evidence": "task-prompt.md:172-176 cells 2/3/5 narrative only (no file:line, no '끊김(...)' in the cell); docs/claude/groom-up-report.md:147 has no linkage table; precedent docs/claude/dev-runs/groom-io.md:43,87"}],
"min_fixes": [
"docs/claude/groom-up-report.md: add a '## 연결표' section with the five rows of task-prompt.md:172-176, each cell 2/3/5 written as file:line or '끊김(메울 변경 · 승인 경로)'. Suggested cites: row 관리자 기록 - 2 gemini_room_up.py:725-735 and 907-921, register_gemini_room_task.ps1:252-256; 3 끊김(room-io 없음 · 메울 변경 room-io · 승인 경로 큐 한도 카드·병합); 5 gemini_room_up.py:1113 end line + 끊김(host-status 줄 없음 · H1). Row 사용자 in.vhdx·pack.json - 2 gemini_room_pack.py:189; 3 gemini_room_up.py:548,691-704,706-721; 5 끊김(같은 H1). Row python 폴더 - 2 원문 행 for the install step or 끊김; 3 register_gemini_room_task.ps1:112-128, gemini_room_up.py:1058-1064; 5 register_gemini_room_task.ps1:275-287, gemini_room_up.py:1104 + 끊김(H1). Row 방 정비 - 2 docs/claude/gemini-room-impl-design-2026-12-14.md 4-1 line or 끊김(P2); 3 gemini_room_up.py:427-451,838,848-852,863; 5 끊김(H1). Row 시간대 - 2 gemini-room-up-config.json:3, register_gemini_room_task.ps1:252-256; 3 gemini_room_up.py:534-543,825; 5 끊김(H1). Re-open each cited line to confirm it matches the cell"]}
```

VERDICT: FAIL

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/groom-up/ 의 원본 기록입니다.)
