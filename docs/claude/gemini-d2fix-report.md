---
id: gemini-d2fix-report
title: "gemini-d2fix Builder 보고 — 켜기 전 고침(F1~F10)"
date: 2026-12-16
class: "authority(권한 일), 수동 경로 Builder(worktree gemini-d2fix, 브랜치 worktree-gemini-d2fix, 기준 cf68485)"
prompt: docs/claude/gemini-d2fix-builder-prompt.md (본 저장소 경로에서 읽음, 커밋 전 사본)
---

# gemini-d2fix Builder 보고

시작 확인: `git merge-base --is-ancestor 2721e98 HEAD` = 참(worktree 만든 직후, 기준 cf68485).
실행하지 않은 것: ps1·작업 스케줄러·icacls·LSA·agy·whoami 실제 실행 0(시험은 가짜 주입만), `python -c` 0, dev-run·dev-merge·dev-queue 0.

## (a) 항목별 고친 자리 (이 커밋 판 기준 행)

| 항목 | 파일:행 | 내용 |
|---|---|---|
| F1 | scripts/gemini_d2_runner.py:654-657 | 상태·걸쇠가 정해진 직후(TOOL_RAN 갈래·CHECK_FAILED 판정 다음, `meta.update` 앞) `add_latch(rt, now, latch)`. 뒤쪽(옛 600~601) 중복 호출 지움. meta에 `latched`(base_meta None, 395행) |
| F2 | scripts/gemini_d2_runner.py:597-608 | RUNNING 쓴 직후부터 `_send_and_record`(자식 실행·parse_stream·설정/에이전트 확인·훅 확인·classify·job_new_files·map_status·init-tools 쓰기·finish 전부) 를 try로 감쌈. 예외(BaseException)면 `add_latch(..., "CHECK_FAILED")`(그 쓰기가 실패해도 삼키고) 뒤 같은 예외를 다시 던짐 → main RUNNER_EXCEPTION·코드 4 |
| F2 삼킨 예외 | scripts/gemini_d2_runner.py:611-615, 654-655 | `swallowed_outcome`: start_failed 아님·timed_out 아님·exit_code None·integrity_state "LOW" → 다른 걸쇠가 없을 때 CHECK_FAILED. gw 원문 확인: `LowLauncher.run_piped` except 갈래(gemini_worker.py 1701~1707)가 `PipedRun(process is not None, False, None, b"", b"", level, record)`를 돌려주고, `run_agy_restricted`(4382~4406)가 이를 `Outcome(False, False, None, b"", b"", level, state)`로 옮김(지시문의 4393~4398 위치는 같은 함수 안). 지시문 조건과 같음. 덧붙임: `run_agy_restricted` 자체의 `except Exception: result = None`(4394~4395)은 start_failed=True Outcome이 되어 이 조건에 안 걸림 — 그 길은 run_piped가 내부에서 예외를 거의 다 삼키므로 시작 전 실패만 해당(차이로 보고) |
| F2 끝 heartbeat | scripts/gemini_d2_runner.py:765-779 (error_latches 772-779) | run_once finally에서 state가 ERROR면 `error_latches`(limits 다시 읽어 `active_latches`, 실패면 빈 목록)로 싣는다 |
| F2·F3 이름 | scripts/gemini_d2_runner.py:44-47 | `LATCH_REASONS`에 CHECK_FAILED·CRASHED 추가, `INTEGRITY_LATCH_STATES`(NOT_LOW·NOT_RESTRICTED) |
| F3 | scripts/gemini_d2_runner.py:399-426, 781-797 | `close_stale`이 RUNNING만 있는(DONE 없는) 폴더마다 나이와 무관하게 `latch_crashed` → 나이 규칙(기존 그대로, 종류 한도+10분)이 지난 것만 CRASHED 마감(걸쇠가 finish보다 먼저). `_run_body`에서 gates **앞**으로 옮김(LATCHED·LIMITS_*·STOP 중에도 돎). 이미 있는 CRASHED 줄의 latched_kst ≥ 그 폴더 started_kst면 다시 찍지 않음(한 사고에 승인 1번). 걸쇠 재확인은 `daily_usage` 뒤·process 앞 한 곳(794~797) |
| F4 | scripts/gemini_d2_runner.py:681-716 | `integrity_latch`: integrity_state가 NOT_LOW·NOT_RESTRICTED면 `map_status(그 값, outcome, "")`의 걸쇠(새 판정 없음, classify가 같은 이름을 돌려주는 것과 같음). `daily_usage`는 Outcome을 잡아 두고 넓은 except **밖**에서 걸쇠를 씀(usage.json 쓰기 실패여도 걸림) |
| F5 | scripts/gemini_d2_runner.py:648-653, 666 | TOOL_RAN 갈래 조건에 `not (after["ok"] and agent_ok)` 추가(NOT_LOW·NOT_RESTRICTED 제외는 그대로). meta `settings_after_ok`·`agent_after_ok`(base_meta None) |
| F6 | tests (아래 b) | 실패 길 시험만 추가, 기존 단언 그대로 |
| F7 | scripts/gemini_d2_runner.py:132-138, 269-283, 842 · scripts/register_gemini_d2_tasks.ps1:408 | `default_groups_text`(whoami.exe /groups /fo csv /nh, `_hidden_run`·`_system32`, ASCII replace, 칸 나누지 않음) · Runtime 주입 칸 `groups_text`(75, 85) · `check_group`(SID 경계: 앞에 숫자·`-` 없음, 뒤에 숫자 없음, 속성 안 봄) · preflight `group=` 줄(account 다음). gates 변경 0. ps1 install.json 끝에 `group_sid = $GroupSid` |
| F8 | scripts/register_gemini_d2_tasks.ps1:357-366 | bin 루트 icacls(그룹 RX 더하기) 뒤·파일 복사 전: `Get-Acl $BinRoot` + 상속 포함 Allow 규칙 중 `$TrustedSids` 밖에 `$WriteMask` → `Stop-Install 'BIN_WRITABLE'`, 통과면 `bin-acl check=OK`. 권한 빼기 없음, icacls 글자 판정 없음 |
| F9 | scripts/register_gemini_d2_tasks.ps1:478 | catch의 `FAILED step=` → `REGISTER_FAILED step=` |
| F10a | tests/test_gemini_d2.py:227-229 | 한글 값 단언을 `\u` 이스케이프로(뜻 그대로). 시험 파일 전체 ASCII |
| F10b | scripts/gemini_d2_feeder.py:290-294, 305-308 | `read_files` 최종 글이 비었거나 공백뿐이면 `FILE_EMPTY`(공개·캐시 글, 원장 파일 둘 다). `dc.recheck` 변경 0 |
| F10c | scripts/gemini_d2_feeder.py:399-403, 418-419 | `reserved_id`: 큐 id 번호 90~99 → `ID_RESERVED` 반려. 실행기 ID_RE 변경 0 |

## (b) 새·바뀐 시험 (manage-us-stock-strategy/tests/test_gemini_d2.py)

- 바뀜: `F1PacketAndKindTests.test_kind_table_matches_prereg_section_one`(F10a, 이스케이프만)
- F6·F5 (F7ToolTests에 추가): `test_hook_mismatch_on_auth_and_no_result_and_hooks_file_changed_latches_tool_ran`, `test_settings_or_agent_file_changed_on_failed_paths_latches_tool_ran`
- F1·F2 `D2FixLatchOrderTests`: `test_latch_written_before_out_write_on_three_states`(TOOL_RAN·NOT_LOW·깨끗한 실패, finish OSError — out 쓰는 순간 걸쇠 파일에 상태 걸쇠가 이미 있음, 깨끗한 실패는 그 순간 없음; 예외 뒤 F2의 CHECK_FAILED가 더해지고 끝 heartbeat ERROR에 실림), `test_exception_in_the_checks_latches_check_failed_and_is_raised`(parse_stream·run_hook_checks), `test_swallowed_exception_outcome_latches_check_failed`
- F3 `D2FixCrashedTests`: `test_a_fresh_running_folder_latches_without_closing`(ⓐ), `test_b_stale_running_folder_latches_and_closes`(ⓑ), `test_c_latch_set_while_limits_are_missing`(ⓒ), `test_d_one_crash_needs_one_later_approval`(ⓓ), `test_a_later_crash_latches_again`
- F4 `D2FixUsageTests`: `test_usage_child_integrity_latches_and_nothing_is_sent`(NOT_LOW·NOT_RESTRICTED), `test_usage_child_low_does_not_latch`, `test_latch_is_written_even_when_the_usage_write_fails`
- F7 `D2FixPreflightGroupTests`: `test_english_and_korean_lists`(한국어는 cp949 바이트를 같은 ASCII replace로), `test_longer_sid_is_missing_and_unknowns`, `test_group_missing_is_not_a_gate`, `test_production_runtime_reads_groups_through_whoami_only`
- F7·F8·F9 `D2FixRegisterTextTests`(정적 글자 검사): `test_install_json_records_group_sid`, `test_bin_root_acl_checked_before_the_copy`, `test_failed_line_is_register_failed_only`
- F10 `D2FixFeederTests`: `test_empty_file_rejected`, `test_reserved_ids_rejected`
- 지운 시험·skip 0. 기존 `test_stale_running_closed_as_crashed`는 그대로 통과(이제 CRASHED 걸쇠도 걸림 — 단언은 바꾸지 않음).

## (c) 시험 다섯 명령 결과 (worktree 루트, 글자 그대로)

```
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
Ran 83 tests in 42.090s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
Ran 71 tests in 4.671s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
Ran 631 tests in 637.255s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
Ran 174 tests in 201.705s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 0.021s
OK
```
(2026-12-16 KST, 최종 파일로 다시 돌린 결과. 지운 시험·skip 0)

## (d) 재등록 때 달라지는 출력·파일

- install.json: 끝에 `group_sid` 칸 하나 더(다른 칸·순서 그대로). 실행기 `--preflight`에 `gemini-d2-preflight group=OK|MISSING|UNKNOWN` 줄(account 다음). 재등록 전 옛 install.json이면 `group=UNKNOWN`.
- 6-bin 단계: `bin-acl check=OK` 한 줄이 새로 나옴. 쓰기 권한이 신뢰 SID 밖에 있으면 `BIN_WRITABLE` 줄과 함께 멈춤(exit 1, 'STOP ' 예외라 REGISTER_FAILED 줄 없음).
- 예상치 못한 예외: 마지막 catch가 `FAILED step=…` 대신 `REGISTER_FAILED step=…`(4단계 줄과 같은 이름).

## (e) 기존 설치 위에서 다시 돌려도 되는지 (원문 근거, 이 판 행)

- 그룹: 6-group이 있으면 `EXISTS <group>`만 쓰고 새로 만들지 않음, 이미 구성원이면 더하지 않고 RELOGON_NEEDED 안 나옴 — register_gemini_d2_tasks.ps1:342-351.
- STOP: 2단계 `Write-Stop`이 있으면 `EXISTS` 쓰고 둠(지우지 않음) — 200-204, 297-300.
- limits.json: 스크립트가 만들지 않음(`LIMITS not written (switch-on card)` 출력, 시험 `test_no_limits_file_and_secret_list`) — 468.
- expect.json: 7단계가 매번 그 순간의 목록으로 다시 씀 — 437-449.
- 중간 실패 때 실행기 작업: 4단계가 `-Disable`로 `-Force` 재등록(312-323, -Disable 319)하므로, 그 뒤 어느 단계에서 멈춰도 8단계 `Enable-ScheduledTask`(461)에 닿지 않아 꺼진 채 남음. 새 BIN_WRITABLE 멈춤도 6-bin(364)이라 8-enable 전.
- 주의(확인 필요): 새 F8 검사는 PY 검사와 같은 규칙이라 bin 루트에 상속된 쓰기 규칙(예: 드라이브 루트에서 내려온 Authenticated Users 수정, CREATOR OWNER)이 있으면 멈춘다. 기존 설치에서 PY 검사(`$PyDir` 자신 포함, 상속 포함 — 276-289)가 통과했으므로 같은 루트 상속은 없을 가능성이 높으나, 실제 ACL은 이 세션에서 보지 않았다(Get-Acl 실행 안 함).

## (f) 하지 않은 것과 이유

- ps1·작업 스케줄러·icacls·LSA·agy·whoami 실제 실행: 지시문 '하지 않는 것'. 시험은 가짜 주입·글자 검사만.
- gemini_worker.py·gemini_d2_box.py·gemini_d2_common.py·kinds 표·limits 형식·authority-paths: 변경 0(새 파일 없음).
- 걸쇠 풀림 규칙(`active_latches`)·limits 검사(`dc.check_limits`)·gates 단계 순서: 변경 0(F3 정리만 gates 앞으로, F7은 preflight 줄만).
- R6(넣기 IN_EXISTS 반복)·archive_old 범위·prev 5개 한도·N6: 지시문 F10 '손대지 않음'.
- 지시문과 다르게 한 것: F1 시험의 '깨끗한 실패 = 걸쇠 없음'은 out 쓰는 순간 기준으로 단언했다. finish가 OSError를 내면 F2가 CHECK_FAILED를 더하므로 실행 뒤 걸쇠 목록은 ['CHECK_FAILED']다(F1·F2를 함께 만족시키는 유일한 뜻).
- 병합·재등록: 사장 PowerShell 몫(이 Builder는 커밋 1개만).

## 고침 차례 1 (Judge FAIL)

Judge 보고 13번 FAIL(F4 usage 자식 걸쇠가 usage.json 쓰기·USAGE_FAILED 로그보다 늦음)만 고침. Judge 4절 권고 A·B는 범위 밖(손대지 않음).

바뀐 줄 (manage-us-stock-strategy/scripts/gemini_d2_runner.py, `daily_usage`):
- 692~693: docstring에 순서(자식 결과 직후, usage.json·USAGE_FAILED 로그 전) 한 줄 더함.
- 696: `seen = []` → `outcome = None`.
- 697~705: 첫 try = 표시 파일·모래상자·자식 실행만. 실패면 USAGE_FAILED 로그(자식 결과 없음 → 걸쇠 없음, 옛 판과 같음).
- 706~710: try **밖**에서 `if outcome is None: return` → `latch = integrity_latch(outcome)` → `add_latch(rt, now, latch)`. 판정 규칙(`integrity_latch`, NOT_LOW·NOT_RESTRICTED)은 그대로.
- 711~720: 둘째 try = usage.json 내용 만들기·쓰기, 실패면 USAGE_FAILED 로그. 옛 713~715(뒤쪽 걸쇠)는 지움.

새 시험 (manage-us-stock-strategy/tests/test_gemini_d2.py:1184) `D2FixUsageTests.test_latch_survives_when_usage_write_and_its_log_both_fail`: 가짜 usage 자식 NOT_LOW, usage.json 쓰기와 USAGE_FAILED 로그 쓰기가 함께 실패 → main 종료 4, usage.json을 쓰는 순간 걸쇠 파일 = ['NOT_LOW'], 실행 뒤 걸쇠 = ['NOT_LOW'], 넣어 둔 일감 d2-20261224-01의 out 폴더 없음(보냄 0). 이 시험은 커밋 8142530의 runner로 돌리면 실패, 고친 runner로는 통과(이 세션에서 확인).

다섯 시험 명령 (2026-12-16 KST, 작업 트리 루트, 모두 종료 코드 0):
- `test_gemini_d2.py`: Ran 84 tests in 42.245s / OK
- `test_gemini_d2_box*`: Ran 71 tests in 4.766s / OK
- `test_gemini_worker.py`: Ran 631 tests in 651.533s / OK
- `test_dev_pipeline.py`: Ran 174 tests in 201.312s / OK
- `test_language_contract.py`: Ran 2 tests in 0.023s / OK
