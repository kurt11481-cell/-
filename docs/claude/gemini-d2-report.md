# gemini-d2 Builder 보고 (2026-12-15, 작업 폴더 `.claude/worktrees/gemini-d2`, 가지 `worktree-gemini-d2`, 기준 e41f258)

커밋·푸시·병합 없음. powershell·schtasks·icacls·agy·Windows 작업 실행 없음(글 시험만). `gemini_worker.py`·`llm_pilot_common.py`·`run_gemini_worker.ps1`·글 창구 큐·장부·스위치 파일 0줄 변경. 권한 표지 4종 줄 변경 없음.

## (a) 함수·상태 코드·걸쇠 (파일:줄)

### 공통 `manage-us-stock-strategy/scripts/gemini_d2_common.py`
- 고정 자리 21~38, 파일 이름 41~58, 스키마 61~72, 모양 규칙 74~79, 꾸러미·job·kind·limits·장부 키 81~94, 한도 100~119(파일 5개·262144바이트, 글 24576바이트, 하루 20, 밀림 3, 반려 5건·30%, 72시간, meta 16KB, 결과 ×1.2, KIND_NOT_YET 시각, 판 1).
- 고정 일감 표 `TRIALS` 122~133 (v3-table→table_extract, v3-ledger→ledger_draft, v11-induce→prompt_lint; 샌드박스 번호 91~93).
- `load_kinds` 253 (kind 표 검사, 판 1: 별표 kind는 manifest만), `check_limits` 288 (LIMITS_MISSING·SCHEMA·EMPTY·KIND_UNKNOWN·KIND_NOT_ALLOWED·TRIAL_UNKNOWN·NOT_YET·EXPIRED), `check_packet` 338 (QUEUE_MODEL_KEY·P5_*·KIND_NOT_YET·PREV_ID_KIND·PREV_ID_BAD·PLACE_KIND·FILE_NAME·FILES_TOO_MANY·P5_SOURCE_NOTE·INPUT_TOO_LARGE), `decode_text` 423, `mask_words` 444, `RecheckContext` 451, `recheck` 462 (재검사 6가지: 글 파일만·P1~P4 넓게/좁게·MANIFEST_SHA·실명 낱말 P1_WIDE/P1_NARROW·크기·KIND_NOT_YET, 실명 낱말 없으면 REALNAME_MISSING), `read_realname` 515, `read_manifest_sha` 527, `parse_manifest_table` 538, `result_cap` 554.

### 실행기 `manage-us-stock-strategy/scripts/gemini_d2_runner.py`
- 걸쇠 목록 `LATCH_REASONS` 41: STOP_SEEN·BIN_CHANGED·AGY_CHANGED·EXPECT_CHANGED·INIT_TOOLS_CHANGED·TOOL_RAN·NOT_LOW·NOT_RESTRICTED (파일을 못 읽으면 LATCH_FILE_BAD, 163).
- 상태 `STATUSES` 43: SUCCESS·AUTH·TIMEOUT·EMPTY_OUTPUT·MODEL_UNKNOWN·INPUT_TOO_LARGE·AGY_ERROR·CRASHED·REJECTED_PRECHECK·NOT_LOW·NOT_RESTRICTED·TOOL_RAN·INIT_TOOLS_CHANGED.
- 쉼(걸쇠 아님): WRONG_ACCOUNT·D2_APP_RUNNING·EXPECT_MISSING·EXPECT_UNKNOWN·DAILY_CAP·LIMITS_*·KIND_NOT_ENABLED·SANDBOX_FAILED·LOCKED.
- `Runtime` 68 (production 84), `default_account_sid` 116, `default_observe` 143, `read_latches` 163, `add_latch` 176, `active_latches` 183 (걸쇠보다 늦은 approved_kst로만 풀림), `write_heartbeat` 199, `check_self` 210, `check_account` 226, `check_app` 238, `compare_expect` 244, `check_expect` 262, `today_count` 286, `gates` 294 (순서: STOP→limits→걸쇠→agy sha→계정→앱→기대 목록→하루 한도; 자기 파일 대조는 `_run_body` 660에서 먼저), `finish` 329 (result→meta→DONE 마지막), `close_stale` 350, `in_candidates` 369, `read_in_job` 385 (FILE_SHA), `trial_job` 405, `prev_text` 415 (PREV_MISSING·PREV_CHAIN), `build_content` 428, `child_argv` 439, `map_status` 466, `process` 495, `daily_usage` 584, `archive_old` 606, `take_lock` 628, `run_once` 638 (heartbeat 시작 640·끝 654), `preflight` 693 (expect 한 줄 714), `main` 723 (`--login`은 계정 확인 737, 예외는 4 반환 743).

### 넣기 도구 `manage-us-stock-strategy/scripts/gemini_d2_feeder.py`
- `check_heartbeat` 77 (RUNNER_STALE 83, RUNNER_RESTING 95, 첫 본 시각은 `feeder-state.json`), `local_metas` 100, `bring_back` 116, `read_review_log` 146, `holds` 189 (HOLD_FILE·HOLD_MODEL·HOLD_KIND·BACKLOG_HOLD), `read_files` 256 (cache·public·manifest; MANIFEST_SHA·PUBLIC_*), `masked` 308, `queue_candidates` 318, `write_stop` 339, `run_once` 347 (QUEUE_STOP·KINDS_INVALID·UNSAFE_LEAK 360·REVIEW_LOG_INVALID 363·DAILY_CAP·QUEUE_EMPTY), `feed_one` 393 (REJECTED 411·IN_EXISTS·SENT 431, READY 마지막 426), `main` 442 (늘 0).

### 등록 `manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1`
- 1 관리자·`C:\gemini-d2-bin\py` 검사(PY_MISSING·PY_OWNER·PY_WRITABLE)·계정·agy 있음 → 2 STOP 2개 → 3 전용 계정 로그인(D2_NOT_SIGNED_IN) → 4 Runner 작업 '사용 안 함' 등록(REGISTER_FAILED step=… hr=0x…) → 5 SeBatchLogonRight에서 전용 계정 SID만 회수(BATCH_RIGHT=absent/removed, 인라인 `GeminiD2LsaRevoke`, Holders 읽기·Remove 하나) → 6 그룹 GeminiD2Users·bin(더하기만, `git show <MergeCommit>` 복사·해시 대조, 고친 boxtest_user.ps1 다시 복사, install.json·manifest-sha.json·realname.json)·home(Administrators/SYSTEM F, 그룹 M, secret-paths.txt)·state(Administrators/SYSTEM F, 전용 계정 M)·share in/out·`--setup-low` → 7 expect.json(transient_ok에 BoxTest 한 이름) → 8 Feeder 등록·Runner 사용 → `NEXT:` 줄. `-Remove`는 두 작업만 지우고(REMOVED/ABSENT) in\STOP. `-PlanOnly`는 바꾸지 않음. limits.json은 만들지 않음.

## (b) gemini_worker에서 가져다 쓴 것 (이름:줄) 과 D2 Config 값

`Config`:2317 · `prepare_sandbox`:4241 · `hook_nonce`:3870 · `stdin_payload`:3356 · `run_child`:4332 · `parse_stream`:4531 · `check_settings_after`:3415 · `check_agent_after`:4167 · `run_hook_checks`:4027 · `hook_status`:4020 · `classify`:4668 · `_usage_numbers`:4734 · `check_app`:2548 · `precheck_text`:3028 · `narrow_check_text`:3277 · `_public_folder`:3229 · `_read_public_file`:3240 · `_cache_text`:3261 · `_is_link`:3195 · `run_login`:6978 · `run_setup_low`:7630 · `default_hook_python`:1162 · `default_kill_tree`:1147 · `sha256_file`:2402 · `kst_stamp`:2389 · `ascii_token`:2409 · `now_kst`:1128 · 상수 `HEADER_TEMPLATE`:1074 · `JOB_GEMINI_BYTES`:1069 · `TEXT_AGENT`:144 · `EXPECTED_PERMISSION_MODE`:102 · `HARD_TIMEOUT_SECONDS`:83 · `DRIVE_ROOT`:70 · `HOOK_NONCE_FILE`:318 · `HOOK_LOG_DIR`:319 · `IMAGE_READ_PREFIX`:213 · `PUBLIC_CACHE_ROOT`:203 · `PUBLIC_INDEX_NAME`:206 · `REJECT_REASONS`:113 · `SandboxError`:1111 · `KST`(llm_pilot_common에서 가져옴, gemini_worker.py:57).

D2 실행기 Config (`gemini_d2_runner.py:86~93`): repo_root = `C:\gemini-d2-state`(로그 자리), work_root = `C:\gemini-d2-home`(jobs·tmp·bin·home 파생), agy_exe = launcher = `C:\gemini-d2-bin\agy.exe`, user_name = 빈 값(실명 낱말은 realname.json), private_root = realname.json의 값(없으면 state), hook_python = `default_hook_python()`, hard_timeout = 글 창구 값(일감마다 kind 표 `hard_timeout_s`를 run_child에 직접 줌). agy 자식은 `run_child`→`run_agy_restricted`(제한 토큰·사용자 SID deny-only·Low) 한 길뿐, 인자 순서는 `agy_argv`와 같고 모델·print-timeout만 kind 표 값(`child_argv` 439).

## (c) 시험 (`manage-us-stock-strategy/tests/test_gemini_d2.py`, 54개, 가짜만)

- F1 `F1PacketAndKindTests`: model·effort·모르는 키 거부, 표 밖 kind·kind 한도 넘는 글자 수 거부, argv에 kind 표의 모델·print-timeout·`--agent text-only`, kind 표 10줄이 사전 등록 1절과 같음(도구 kind 3종 없음, hard_timeout = 한도+300초).
- F2 `F2RecheckTests`: P1~P4가 task·excerpt·파일 글에서 각각 걸림, PDF 이름·NUL·UTF-8 아님 거부, .py는 manifest만, manifest sha 다르면 거부, 파일 6개·262144바이트 초과·24576바이트 경계, 실명 낱말 없음 REALNAME_MISSING, 실행기 안 재검사로 REJECTED_PRECHECK·INPUT_TOO_LARGE(agy 호출 0), 파일 sha 바뀜 FILE_SHA.
- F3 `F3KindNotYetTests`: pub_summary·counter 14:42:29 KIND_NOT_YET, 14:42:30 통과, 고정 일감 kind는 규칙 밖.
- F4 `F4LimitsAndStopTests`: limits 없음·견본(빈 값)·만료·kind 목록 밖·별표 kind → 0건, 견본 파일 내용 그대로, STOP 본 뒤 STOP 지워도 0건·같은 초 approved도 0건·더 늦은 approved로만 풀림.
- F5 `F5LatchAndRestTests`: agy sha·자기 파일·기대 목록 다름 → 걸쇠, BoxTest 이름은 있어도 보냄, 세션 있음 → 보냄, 앱 밖에서 돎(True·None) → D2_APP_RUNNING 쉼(걸쇠 없음), 다른 계정 → WRONG_ACCOUNT(걸쇠 없음, `--login`은 3), `--preflight`가 expect 줄을 찍고 아무것도 안 보냄, EXPECT_MISSING·EXPECT_UNKNOWN 쉼.
- F6 `F6IntegrityTests`: Medium 자식 → NOT_LOW 걸쇠, 가짜 agy가 받은 표준입력 0바이트, 결과 없음; 가짜 제한 실행기 NOT_RESTRICTED → 걸쇠, 다음 일감 시작 안 함.
- F7 `F7ToolTests`: 도구 출력·훅 대조 실패 → TOOL_RAN 걸쇠·결과 없음, 첫 SUCCESS가 init tools 저장, 다르면 INIT_TOOLS_CHANGED 걸쇠.
- F8 `F8OrderTests`: 쓰기 순서 RUNNING→result→meta→DONE, meta 칸, heartbeat 끝; 낡은 RUNNING(16분) CRASHED·14분은 그대로; 하루 한도; 예외 → 4.
- F9 `F9FeederTests`: 보냄(실명 [NAME] 가림, job.json sha가 가린 사본, READY, sent 사본, sent.jsonl SENT, 두 번 안 보냄, 실행기가 그대로 받음), 거부 줄은 규칙 이름만, 밀림 3건 → 그 계열만 BACKLOG_HOLD, kind 반려 40% → HOLD_KIND, 72시간 넘은 미검수 → HOLD_MODEL, 장부 형식 오류 → 전체 멈춤, UNSAFE_LEAK → in\STOP, 큐 STOP → in\STOP, 되가져오기 19200자 자름·다른 파일·링크 폴더 무시, heartbeat 29분 줄 없음·31분 `RUNNER_STALE age_min=31`·같은 걸쇠 31분 `RUNNER_RESTING state=LATCHED`, 하루 20건.
- F10 `F10TrialTests`: trial_ids 모드는 고정 일감만(in 일감 안 가져감, 한 번씩), 고정 일감 3개 재검사 통과, bin 깊이 사본(`app\manage-us-stock-strategy\scripts`)에서 `python -I -S gemini_d2_runner.py --help` 성공.
- F11 `F11RegisterTextTests`: Interactive·Limited 2번, 두 작업 이름·로그온 트리거·pythonw `-I -S`, `S4U`·`-Password`·`Get-Credential`·`-PythonHome` 없음, ASCII, 작업 이름은 셋(Runner·Feeder·BoxTest transient)뿐, `-Remove`는 두 이름만, 순서(STOP 2개→로그인 확인→사용 안 함 등록→권한 회수→그룹→git show 복사→boxtest_user 다시 복사→--setup-low→expect→사용→NEXT), 권한은 전용 계정 SID 하나에서 Remove 1번·부여 없음, limits.json 안 만듦, bin ACL 더하기만, 자가 시험 ps1에 S4U·SeBatchLogonRight 부여 없음(2판 9 ⓓ).
- F12 `F12SourceTests`: 새 .py ASCII·상자 모듈·키움 글자 없음, 실행기는 `gw.run_child`만(Popen 없음), 넣기 도구는 agy·subprocess 안 부름.
- 2판 9 ⓔ(`t1_target`)는 `test_gemini_d2_box.py`의 `T47T1TargetPublicOnly`(10.0.0.5·127.0.0.1·192.168.0.10 → PUBLIC_IP, 104.76.80.143 그대로)에 있다(이 파일은 상자 모듈을 import하지 않음 — 2판 11).

### 같은 자리에서 반대 뜻으로 다시 쓴 시험 (`test_gemini_d2_box.py`, 지운 시험·skip 0)
`T12Ps1Source.test_rules`(S4U 없음) · `T27AdminRegistersNoTask.test_no_task_creation_and_args_after_batch_right`(6b-batchright·BATCH_RIGHT 없음) · `T28AdminBatchRight.test_deny_first_and_grant_to_account_sid_only`(부여·LSA 글자 없음) · `T29AdminFailedStepAndCopy.test_step_names_and_user_script_copy`(단계 목록에 6b 없음) · `T31UserS4UFirst.test_s4u_before_interactive_limited_only`(S4U 없음, Interactive·Limited 1번, out_dir 그대로) · `T32UserResultLines.test_result_boundary_logon_and_finally`(S4U 로그온 값·3-s4u 없음) · `T40UserS4UFailureText.test_register_and_start_failure_lines_then_interactive`(S4U 실패 줄 없음, Start 1번) · `T41AdminRemovesOldArgs.test_old_args_file_removed_in_step_one`(6b 없음). 더함: `T47T1TargetPublicOnly`.

## (d) 시험 명령 결과 (작업 폴더 루트에서 직접 돌린 출력, 마지막 3줄)

1. `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"`
```
Ran 54 tests in 5.090s

OK
```
2. `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"`
```
Ran 71 tests in 4.805s

OK
```
3. `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"` (요약 줄 3개; 그 뒤에 시험이 찍는 표준출력 줄 `gemini-probe …`·`gemini-login STOPPED_FILE`이 이어짐)
```
Ran 631 tests in 701.006s

OK
```
4. `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`
```
Ran 174 tests in 233.423s

OK
```
5. `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"`
```
Ran 2 tests in 0.021s

OK
```

`git status --short` (보고서 쓴 뒤):
```
 M manage-us-stock-strategy/scripts/gemini_d2_box.py
 M manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1
 M manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1
 M manage-us-stock-strategy/tests/test_gemini_d2_box.py
 M tools/dev_pipeline/authority-paths.txt
?? docs/claude/gemini-d2-report.md
?? manage-us-stock-strategy/assets/gemini-d2-kinds.json
?? manage-us-stock-strategy/assets/gemini-d2-limits.example.json
?? manage-us-stock-strategy/assets/gemini-d2-trials/
?? manage-us-stock-strategy/scripts/gemini_d2_common.py
?? manage-us-stock-strategy/scripts/gemini_d2_feeder.py
?? manage-us-stock-strategy/scripts/gemini_d2_runner.py
?? manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1
?? manage-us-stock-strategy/tests/test_gemini_d2.py
```

`git diff --ignore-cr-at-eol --stat` (추적 파일만; 새 파일은 위 `??` 줄):
```
 manage-us-stock-strategy/scripts/gemini_d2_box.py  |  15 +-
 .../scripts/gemini_d2_boxtest_user.ps1             |  71 ++--------
 .../scripts/register_gemini_d2_boxtest.ps1         | 152 +--------------------
 .../tests/test_gemini_d2_box.py                    |  89 ++++++------
 tools/dev_pipeline/authority-paths.txt             |  10 ++
 5 files changed, 89 insertions(+), 248 deletions(-)
```

## (e) 설치 때 bin에 복사할 파일 (import 줄 근거)

| bin 안 자리 | 원본 | 근거 |
|---|---|---|
| `app\manage-us-stock-strategy\scripts\gemini_d2_runner.py` | 같은 이름 | 작업 동작(등록 스크립트 `$RunnerPath`) |
| `app\...\scripts\gemini_d2_common.py` | 같은 이름 | `gemini_d2_runner.py:38` `import gemini_d2_common` |
| `app\...\scripts\gemini_worker.py` | 같은 이름(0줄 변경) | `gemini_d2_runner.py:39`, `gemini_d2_common.py:18` |
| `app\...\scripts\llm_pilot_common.py` | 같은 이름(0줄 변경) | `gemini_worker.py:56` `from llm_pilot_common import`; `llm_pilot_common.py:46` parents[2] = `C:\gemini-d2-bin\app` |
| `app\manage-us-stock-strategy\assets\gemini-d2-kinds.json` | 같은 이름 | `gemini_d2_runner.py:290` (assets = scripts의 형제) |
| `app\...\assets\gemini-d2-trials\v3-table.md`·`v3-ledger.md`·`v11-induce.md` | 같은 이름 | `gemini_d2_runner.py:407` |
| `app\...\scripts\gemini_d2_boxtest_user.ps1` | 고친 판 | 2판 12(옛 S4U 사본이 남지 않게) |
| `agy.exe` | `C:\gemini-work\bin\agy.exe` 사본 | limits `agy_sha256`·install.json과 대조 |
| `install.json`·`manifest-sha.json`·`realname.json`·`expect.json` | 등록 스크립트가 씀 | `gemini_d2_runner.py:212·491~492·263` |

## (f) 남는 한계

- 실제 Windows API(Interactive 작업 등록·로그온 트리거·LSA 회수·그룹 ACL·제한 토큰 자식이 그룹 ACL로 home을 읽는지·`app_running`이 다른 계정 앱을 '밖'으로 세는지·Limited 사용자에게 작업 목록이 보이는지·pythonw가 agy 자식에 창을 띄우지 않는지)는 가짜로만 시험했다 — V1~V11이 첫 실측.
- NOT_RESTRICTED는 가짜 실행기로만(진짜 `run_agy_restricted`가 글을 넣지 않는 것은 글 창구 시험 몫).
- 내 해석(Judge 확인 바람): ① `.py`는 manifest 자리만 허용 ② `hard_timeout_s` = 한도 + 300초(글 창구 10분/900초 관계를 그대로) ③ 고정 일감 out 폴더 이름 = trial 이름(`v3-table` 등), 샌드박스 이름은 `gq-<오늘>-91~93` ④ 넣기 도구의 밀림·HOLD_MODEL은 모델 계열(hydrogen/neon) 단위 ⑤ 실행기에서 `--login`·`--setup-low`가 부르는 글 창구 함수의 로그는 `C:\gemini-d2-state\workspace\outputs\gemini\logs`에, 실행기 자신의 로그는 `C:\gemini-d2-state\logs`에 남는다.
- 설계 문서(사전 등록·수정안·지시문)는 본 저장소에 아직 커밋되지 않아 본 경로에서 읽었다.
- G절 상자 파일 4개(`gemini_d2_box.py`·`gemini_d2_boxtest_user.ps1`·`register_gemini_d2_boxtest.ps1`·`test_gemini_d2_box.py`)는 이미 `tools/dev_pipeline/authority-paths.txt`에 있어 더하지 않았다. 새 8줄만 끝에 더함.

## (g) 연결표

| ① 자료·산출 | ② 만드는 주체 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 큐 `_gemini-d2-queue/<id>.json` | 끊김(쓰는 규칙 없음 · 메울 변경: `docs/claude/gemini-job-rules.md` 5절 '전용 계정 일감' 병합 뒤 추가 · 승인 경로: 문서 변경, 켜기 카드 전) | `gemini_d2_feeder.py:318`(큐 읽기) · `gemini_d2_feeder.py:393`(검사) | in 쓰기 / 거부 | `gemini_d2_feeder.py:411`(REJECTED 로그) · `gemini_d2_feeder.py:247`(sent.jsonl); 넣은 스레드 send_later | 연결 |
| `in\<id>` | `gemini_d2_feeder.py:393`(in 쓰기, READY 426) | `gemini_d2_runner.py:385`(일감 고르기) · `gemini_d2_runner.py:529`(재검사) | agy 자식 → out | `gemini_d2_runner.py:215`(heartbeat) | 연결 |
| `out\<id>`·되가져온 사본 | `gemini_d2_runner.py:345`(결과 쓰기); `gemini_d2_feeder.py:116`(되가져오기) | `docs/claude/gemini-d2-prereg-2026-12-15.md:70`(검수 장부 절) | 반영·반려 → 장부 | 끊김(검수 안 됨 → 밀림은 `gemini_d2_feeder.py:223`이 잡지만 사장실 알림 없음 · 메울 변경: 결과 모음 예약 지시문에 heartbeat·sent 1줄 · 승인 경로: 지침 4절 예약 변경 카드, 켜기와 같은 묶음) | 끊김(메울 변경 명시) |
| heartbeat·usage | `gemini_d2_runner.py:215`(heartbeat) · `gemini_d2_runner.py:624`(usage) | 끊김(일 없을 때 읽는 점검 없음 — 넣기 도구 `gemini_d2_feeder.py:77`은 로그만 · 메울 변경: 결과 모음 heartbeat 1줄 · 승인 경로: 같은 예약 변경 카드) | 30분 넘게 낡으면 🟡 | 끊김(같은 빠짐 · 메울 변경: 결과 모음 heartbeat 1줄 · 승인 경로: 예약 변경 카드) | 끊김(메울 변경 명시) |
| limits.json(관리자) | `docs/claude/gemini-d2-prereg-2026-12-15.md:85`(켜기 카드에 적는 limits 값) | `gemini_d2_runner.py:314`(limits 검사) | 기간·kind·한도 | `gemini_d2_runner.py:677`(걸쇠·heartbeat 상태) | 연결 |
| 장부 `gemini-d2-review-log.jsonl` | `docs/claude/gemini-d2-prereg-2026-12-15.md:70`(검수 장부 형식) | `gemini_d2_feeder.py:146`(장부) · `gemini_d2_feeder.py:189`(반려율) | 밀림·HOLD | `gemini_d2_feeder.py:363`(REVIEW_LOG_INVALID 로그) | 연결 |

## 고침 차례 1 (2026-12-15 KST, Judge FAIL 1건 + 권고 R1·R3·R4·R5)

근거: `docs/claude/gemini-d2-judge-report.md` 1절 2행·4절·5절. 같은 승인(사장 카드 2026-12-15 21:12:35 KST)의 고침 차례. Judge 보고서는 손대지 않았다. 위 (a)~(e)의 실행기 줄 번호는 1차 판 기준이다(실행기 176행 뒤 +16줄, 572행 뒤 +22줄 밀림). (g) 연결표는 이 판 줄로 다시 맞췄다.

### 바뀐 것 (파일:줄)

| # | 고친 것 | 자리 |
|---|---|---|
| FAIL | 훅 기록 대조 실패(글 창구 `gemini_worker.meta_hook_latch` 그대로 부름)와 strict 아닌 권한 모드를 실행 상태와 상관없이(TIMEOUT·AUTH·BAD_OUTPUT·NO_RESULT·EXIT_NONZERO·CRASHED 포함) `TOOL_RAN` 걸쇠로 잇는다. 걸쇠 뒤 다음 실행은 아무것도 보내지 않음(기존 gates) | `manage-us-stock-strategy/scripts/gemini_d2_runner.py:574-582` |
| R1 | Donghan2를 그룹에 **새로** 넣었을 때만 `$relogonNeeded`, 끝에 `RELOGON_NEEDED Donghan2`를 NEXT 앞에 찍고 NEXT = 로그아웃 → 다시 로그인 → `--login` → 사용자 전환으로 돌아오기. 이미 구성원이면 NEXT에 "그룹에 든 뒤 한 번 다시 로그인한 상태" 조건을 적음. 머리 주석 2줄 | `manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1:12-13`, `347-351`, `460-465` |
| R3 | manifest 표를 `git show`로 읽는 동안 `[Console]::OutputEncoding` = 엄격 UTF-8(`UTF8Encoding($false, $true)`, 잘못된 바이트면 예외), 끝나면 원래 값으로. 표 행이 29개가 아니면 `MANIFEST_ROWS found=… expected=29`로 멈춤(manifest-sha.json 쓰기 전). Python 쪽은 이미 명시 UTF-8 엄격: `gemini_d2_feeder.py:296`·`437`(`read_text(encoding="utf-8")`), JSON은 `gemini_d2_common.py:191`(`utf-8-sig` 엄격), 글 파일은 `gemini_d2_common.py:434`(strict) — 바꾸지 않음 | `register_gemini_d2_tasks.ps1:44`, `368-376`, `386` |
| R4 | 걸쇠 파일은 reason마다 한 줄(`first_kst` 첫 시각 유지, `latched_kst` 마지막 시각). 풀림 규칙은 `latched_kst`(마지막 시각)를 읽으므로 마지막 발생보다 늦은 승인만 풀어 줌 — 더 엄격. 읽을 수 없던 파일은 `LATCH_FILE_BAD` 줄(지금 시각)을 남기고 다시 씀 | `gemini_d2_runner.py:176-196` |
| R5 | 실행 본문 예외면 끝 heartbeat state = `ERROR`(초깃값을 ERROR로, 정상 끝은 본문이 돌려준 값). `ERROR`는 넣기 도구 `REST_OK` 밖이라 30분 넘으면 `RUNNER_RESTING state=ERROR` | `gemini_d2_runner.py:668` |

`gemini_worker.py` 0줄 변경, 새 .py는 ASCII만(언어 계약 시험 통과), 지운 시험·skip 0.

### 더한 시험 (`manage-us-stock-strategy/tests/test_gemini_d2.py`, 54 → 61개)

| 시험 | 단언 |
|---|---|
| `F7ToolTests.test_hook_mismatch_on_timeout_and_nonzero_exit_latches_tool_ran` (532) | 가짜 agy `tool_blocked2`+`pre_skip=1`(훅 줄 모자람)을 종료 코드 1·시간 초과(6초로 줄임) 두 갈래로: `worker_status` = EXIT_NONZERO/TIMEOUT, `hook_status` = HOOK_COUNT_UNDER, status `TOOL_RAN`, 걸쇠 `TOOL_RAN`, 다음 일감은 가짜 호출 0회(표준입력 0바이트)·out 폴더 없음 |
| `F7ToolTests.test_permission_mode_not_strict_on_timeout_and_nonzero_exit_latches_tool_ran` (540) | 권한 모드 `default` + 종료 코드 1·시간 초과: 같은 단언 |
| `F7ToolTests.test_clean_failed_exit_does_not_latch` (548) | 대조군: strict·훅 깨끗한 종료 코드 1 실행은 걸쇠 없음 |
| `F5LatchAndRestTests.test_same_reason_is_one_row_and_an_older_tool_ran_stays` (375) | TOOL_RAN 1번 + STOP_SEEN 1000번(예전엔 64KB 넘던 양) → 2줄·2KB 미만, first/last 시각, 중간 시각 승인은 STOP_SEEN을 풀지 않음 |
| `F8OrderTests.test_exception_in_the_run_leaves_heartbeat_error` (608) | 본문 예외 → 종료 코드 4, heartbeat `end`/`ERROR`, `ERROR`는 `REST_OK` 밖 |
| `F11RegisterTextTests.test_new_group_member_must_sign_out_and_in_before_login` (917) | `$relogonNeeded = $true`는 그룹 추가 줄 뒤 1곳, `RELOGON_NEEDED`가 NEXT 앞, NEXT 두 줄 모두 `--login, then switch user back` |
| `F11RegisterTextTests.test_manifest_table_read_as_strict_utf8_and_row_count_checked` (931) | 엄격 UTF-8 설정이 `git show` 앞, 원래 값 되돌림, `MANIFEST_ROWS` 검사가 manifest-sha.json 쓰기 앞, 실제 명단 문서가 29행으로 파싱됨 |

고침 확인: FAIL 고침 조건(`or hook_latch or mode_latch`)을 잠시 빼고 새 시험 2개를 돌리면 `FAILED (failures=4)`(하위 시험 4개), 되돌린 뒤 통과.

### 시험 명령 다섯 개 (작업 폴더 루트에서 글자 그대로 직접 실행, 마지막 3줄)

| 명령 `python -m unittest discover -s manage-us-stock-strategy/tests -p …` | 마지막 3줄(구분선 · Ran · 결과) |
|---|---|
| `"test_gemini_d2.py"` | `----------------------------------------------------------------------` · `Ran 61 tests in 23.561s` · `OK` |
| `"test_gemini_d2_box*"` | `----------------------------------------------------------------------` · `Ran 71 tests in 4.832s` · `OK` |
| `"test_gemini_worker.py"` | `----------------------------------------------------------------------` · `Ran 631 tests in 750.253s` · `OK` (종료 코드 0; 그 뒤에 시험 안 가짜 자식이 찍는 `gemini-probe …` 줄이 붙어 나옴 — 실패 줄 아님) |
| `"test_dev_pipeline.py"` | `----------------------------------------------------------------------` · `Ran 174 tests in 244.186s` · `OK` |
| `"test_language_contract.py"` | `----------------------------------------------------------------------` · `Ran 2 tests in 0.089s` · `OK` |

다섯 모두 실패 0, skipped 0.

### 남는 권고 (이번에 고치지 않음, Judge 4절 그대로)

- R2 expect.json을 관리자가 만들어 Limited Donghan2와 목록이 다를 수 있음 → 켜기 전 `--preflight` expect 대조 줄로 확인(V0).
- R6 feeder가 in 쓰기 뒤 `append_sent` 전에 멈추면 그 이름이 `IN_EXISTS`로 막힘.
- R7 bin 루트 ACL을 d2 스크립트가 다시 확인하지 않음.
- R8 Feeder 등록 실패 출력 이름(`FAILED step=8-…`)이 `REGISTER_FAILED`와 다름.
- R9 켜기 전 heartbeat state가 `LIMITS_MISSING`일 수 있음(V0 문구는 `STOP_SEEN`).
- R10 시험 파일 한글 1줄, feeder 빈 공개 파일 거부 없음, `archive_old`가 안 가져간 out도 옮김, prev가 5개 파일 한도에 듦, 해석 ③ 이름 겹침.
