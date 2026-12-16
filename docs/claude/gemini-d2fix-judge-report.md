---
id: gemini-d2fix-judge-report
title: "gemini-d2fix 독립 Judge 보고 (읽기 전용)"
date: 2026-12-16
class: "수동 경로 Judge(CLAUDE.md Manual route). Builder와 다른 세션. 읽기 + 시험 다섯 명령 실행 + 이 보고 파일 1개 쓰기만"
prompt: "docs/claude/gemini-d2fix-judge-prompt.md · docs/claude/gemini-d2fix-builder-prompt.md 'Judge 확인 항목' 1~12 · docs/claude/gemini-d2fix-proposal-2026-12-15.md (본 저장소 경로에서 읽기만)"
target: "worktree .claude/worktrees/gemini-d2fix · 브랜치 worktree-gemini-d2fix · 커밋 8142530 · 기준 cf68485b7a99a15db6586559af5da062f870eda6"
---

# gemini-d2fix 독립 Judge 보고

결론: **FAIL 1건** — 항목 13(걸쇠가 out 쓰기·로그보다 늦게 쓰이는 곳)에서 F4 하루 1번 usage 자식의 걸쇠가 usage.json 쓰기와 실패 로그 **뒤**에 남아 있다. 나머지 1~12·14·15는 PASS. 고칠 곳은 `daily_usage` 한 함수의 순서와 시험 1개.

```
usage 자식 실행 (runner 701)
  ↓ 무결성 값이 손에 들어옴 (703)
  ↓ usage.json 쓰기 (710) ─ 실패 → except → USAGE_FAILED 로그 (712) ─ 이 로그도 실패하면 예외가 밖으로
  ↓ 걸쇠 (713~715)  ← 여기까지 못 옴: 걸쇠 없음
다음 실행: 표시(usage-date.txt)가 이미 오늘 → usage 다시 안 돎 → 그날은 그 값으로 다시 걸리지 않음
```

## 0. 시작 확인

- `git merge-base --is-ancestor 2721e98 HEAD` = 참. HEAD = 8142530(기준 cf68485 위 1커밋), 작업 트리 깨끗(`git status --short` 빈 줄).
- `git diff cf68485 --numstat`: docs/claude/gemini-d2fix-report.md +89 · scripts/gemini_d2_feeder.py +15 · scripts/gemini_d2_runner.py +121/−14 · scripts/register_gemini_d2_tasks.ps1 +11/−2 · tests/test_gemini_d2.py +362/−1. 그 밖 0.
- 이 세션이 하지 않은 것: ps1·작업 스케줄러·icacls·LSA·agy·whoami 실행 0, `python -c` 0, 커밋 0, 보고 파일 밖 쓰기 0, 키움·주문·계좌·비밀 접근 0.
- 아래 행 번호는 worktree 커밋 8142530 판 기준(runner = manage-us-stock-strategy/scripts/gemini_d2_runner.py, feeder = …/gemini_d2_feeder.py, ps1 = …/register_gemini_d2_tasks.ps1, t = manage-us-stock-strategy/tests/test_gemini_d2.py, gw = …/gemini_worker.py).

## 1. Builder 지시문 'Judge 확인 항목' 1~12

| # | 판정 | 근거 |
|---|---|---|
| 1 F1 | PASS | 걸쇠가 정해진 직후 `if latch: add_latch(rt, now, latch)`(runner 656~657)가 meta.update(658)·`finish`(674)·`rt.log`(675)보다 앞. 옛 뒤쪽 호출(옛 600~601)은 지워짐(diff `-    if latch:` 두 줄). `meta["latched"]`(666)·base_meta None(395). 시험 `test_latch_written_before_out_write_on_three_states`(t 1032): 가짜 finish가 OSError를 내는 순간 걸쇠 파일 = TOOL_RAN / NOT_LOW / 깨끗한 실패는 빈 목록, 셋 다 단언 |
| 2 F2 | PASS | RUNNING 쓰기(runner 597) 바로 뒤 `try: return _send_and_record(...)`(598~599)가 자식 실행(627)부터 finish·로그(674~675)까지 전부 감쌈. `except BaseException`에서 `add_latch(..., "CHECK_FAILED")`를 먼저(605, 그 쓰기 실패는 삼킴) 뒤 `raise`(608) → main `RUNNER_EXCEPTION`·4(873~878). 삼킨 예외 Outcome: `swallowed_outcome`(611~615) = start_failed 아님·timed_out 아님·exit_code None·integrity_state "LOW" → 다른 걸쇠가 없으면 CHECK_FAILED(654~655). gw 원문과 맞음: `run_piped` except 갈래가 `PipedRun(process is not None, False, None, b"", b"", level, record)`(gw 1701~1707), `run_agy_restricted`가 그대로 `Outcome(False, False, None, …, level, state)`로 옮김(gw 4382~4405). 예외 길 끝 heartbeat: `if state == "ERROR": latches = error_latches(rt, end)`(766~767), `error_latches`는 limits를 다시 읽어 `active_latches`, 실패면 `[]`(772~778). 시험 t 1044(parse_stream·run_hook_checks 예외 → CHECK_FAILED·코드 4·RUNNING 있음·DONE 없음·heartbeat 걸쇠), t 1059(가짜 Outcome → CHECK_FAILED, 다음 일감 안 보냄) |
| 3 F3 | PASS | `close_stale`(410~426)이 DONE 없는 RUNNING 폴더마다 나이와 무관하게 `latch_crashed`(419) → 나이 규칙(`kind 한도 + STALE_EXTRA_MINUTES`, 420~422, 옛 374~376과 같음)을 넘은 것만 finish(425). 걸쇠가 finish보다 앞. `_run_body`에서 gates(788)보다 **앞**(787) → STOP·LIMITS_*·LATCHED 중에도 돎. 재확인은 `daily_usage`(793) 뒤·process(803·808) 앞 한 곳(794~797). 한 사고 승인 1번: `latch_crashed`(399~407)가 이미 있는 CRASHED 줄의 latched_kst ≥ 그 폴더 started면 다시 찍지 않음. 이 건너뜀이 새 사고를 놓칠 수 없는 이유: limits는 `now < approved`면 LIMITS_NOT_YET(common 320~321)이라 승인 뒤에 보낸 일감의 started(= 그 실행의 now, runner 394·597)는 늘 승인 시각 이상 > 걸쇠 시각. 시험 ⓐ t 1087·ⓑ t 1097·ⓒ t 1104(LIMITS_MISSING 중 걸림)·ⓓ t 1113(더 늦은 approved 한 번으로 보냄, 걸쇠 시각 다시 안 찍힘, 낡은 뒤 마감)·뒤 사고는 다시 걸림 t 1130. 옛 단언 `test_stale_running_closed_as_crashed`(t 629~637) 그대로 |
| 4 F4·F5 | PASS | F4 `integrity_latch`(681~687)는 새 판정 없이 `map_status(state, outcome, "")[1]`을 그대로 씀(classify가 그 상태에 같은 코드를 냄 — gw 4685~4688, map_status runner 530~533). `INTEGRITY_LATCH_STATES`(47)는 옛 글자 `("NOT_LOW", "NOT_RESTRICTED")`(651, 옛 580)를 이름만 붙인 것. F5 `not files_ok`를 TOOL_RAN 조건에 더함(650~653), NOT_LOW·NOT_RESTRICTED 제외 그대로, meta `settings_after_ok`·`agent_after_ok`(666, base_meta 395~396). 시험 t 1143·1158·1168(F4), t 571(F5: EXIT_NONZERO·TIMEOUT × 설정·에이전트). **단, F4의 쓰기 순서는 항목 13에서 FAIL** |
| 5 F6 | PASS | t 534~540 옛 시험·단언 그대로(diff에서 지운 줄은 t 227의 한 줄뿐). 새 t 542: AUTH(가짜 stderr `authentication required`)·NO_RESULT(result 줄 뺌) 각 1개는 `run_child` 감싸기(지시문의 t 513~516 방식), `hooks_after_ok` False 1개 |
| 6 F7 | PASS | preflight `group=` 한 줄(runner 842, account 841 다음). `check_group`(정의 269~283)은 preflight에서만 불림(grep: 호출은 842 한 곳) → gates(342~367) 변경 0(diff에 gates 덩어리 없음). install.json은 끝에 `group_sid = $GroupSid` 한 칸만(ps1 406~408). `default_groups_text`(132~138)는 `_hidden_run`·`_system32` 재사용, ASCII replace, 칸 나누기 없음. Runtime 주입 칸(75·85). 판정: SID 모양 확인 뒤 앞이 숫자·`-` 아님, 뒤가 숫자 아님(283), 속성 안 봄. 시험 t 1218(영어·한국어 cp949 바이트를 같은 풀이로, 다른 SID → MISSING), t 1227(뒤에 숫자 더 붙은 SID → MISSING, 목록 못 읽음·SID 없음 → UNKNOWN), t 1234(MISSING이어도 보냄 = 문 아님) |
| 7 F8·F9 | PASS | F8(ps1 358~366): `Get-Acl` + 상속 포함 `GetAccessRules($true, $true, …)` + Allow·`$TrustedSids` 밖·`$WriteMask` → `Stop-Install 'BIN_WRITABLE'` — PY 검사 규칙 줄(283~287)과 같은 꼴, 읽기만(Set-Acl·icacls 새 호출 0, 시험 t 1259가 단언). 위치: 그룹 RX 더하기(356) 뒤·첫 복사(370) 앞·`Enable-ScheduledTask`(461) 앞. 실행기 작업은 4단계에서 `-Disable`로 `-Force` 재등록(318~322)이라 멈추면 꺼진 채. F9: catch 줄이 `REGISTER_FAILED step=`(478). `'FAILED step=`로 시작하는 출력 0(325·478 둘 다 REGISTER_FAILED, t 1276) |
| 8 F10 | PASS | ⓐ t 227~229 `\u` 이스케이프(값 같음), 시험·실행기·넣기·ps1 파일 비ASCII 줄 0(이 세션에서 grep). ⓑ feeder 292~294(공개·캐시 최종 글)·307~309(승인 명단 파일)에서 빈 글(공백뿐 포함) → `FILE_EMPTY`, `dc.recheck` 변경 0(common diff 없음), 시험 t 1288. ⓒ `reserved_id`(feeder 399~403) 90~99 → `ID_RESERVED`(418~419), 실행기 ID_RE 변경 0, 시험 t 1297 |
| 9 범위 | PASS | 0절 numstat대로 실행기·넣기·등록 ps1·시험·보고서만. gemini_worker.py·gemini_d2_box.py·gemini_d2_common.py·kinds·tools/dev_pipeline/authority-paths.txt 변경 0, 새 파일 0(보고서 제외) |
| 10 풀림·덜 걸림 | PASS | `active_latches`(214~221)·`add_latch`(191~211)·`dc.check_limits` 변경 0. 걸쇠가 줄어든 길 없음: F1은 같은 값을 앞으로, F5·삼킨 예외·F2·F3·F4는 더하기만, 재확인(794~797)은 멈춤을 더함. `latch_crashed`의 건너뜀은 옛 판에 없던 CRASHED 걸쇠 안에서의 중복 막기(3번 근거). 예외로 인한 기록 이름 차이는 권고 A |
| 11 시험 | PASS | 다섯 명령 직접 실행 모두 OK(3절). 지운 시험·skip 0(diff의 `-` 줄은 t 227 한 줄, `skip`·`expectedFailure` 추가 0) |
| 12 절대 안전 | PASS | 새 코드가 여는 곳: latches.json·install.json·RUNNING.json·out 폴더(기존 경로), `whoami.exe /groups`(preflight만). 주문·키움·계좌·정책·상태·일지·원장·비밀 경로 0(diff grep). agy 호출은 기존 `gw.run_child` 두 곳(627·701)뿐이고 `run_child` → `cfg.agy_runner or run_agy_restricted`(gw 4344~4345) |

## 2. 더한 항목 13~16

| # | 판정 | 근거 |
|---|---|---|
| 13 걸쇠가 out 쓰기·로그보다 늦은 곳 | **FAIL** | 걸쇠 길을 다시 따라감. ① map_status·TOOL_RAN 조건·삼킨 예외(F1·F5): 자식 실행(627)과 걸쇠(657) 사이에 out 쓰기·`rt.log` 0(그 사이 호출은 gw 판정 함수뿐). ② F2: except에서 걸쇠가 첫 줄(605). ③ F3: `latch_crashed`(419)가 finish(425)·로그(426) 앞. ④ gates: STOP_SEEN(345)·AGY_CHANGED(354)·EXPECT_CHANGED(361)가 그 갈래의 첫 쓰기, 로그는 `_run_body` 791. BIN_CHANGED(784)도 앞. ⑤ **F4 `daily_usage`(690~715): 무결성 값은 703에서 손에 들어오는데 usage.json 쓰기(710, out\_runner)와 실패 로그 `USAGE_FAILED`(712)가 먼저고 걸쇠는 713~715.** usage.json 쓰기가 실패하고 그 로그 쓰기(`dc.log_line`, common 211~218 — 예외를 삼키지 않음)도 실패하면 예외가 `daily_usage` 밖으로 나가 걸쇠가 안 남는다. 표시 파일은 자식 실행 전에 이미 오늘로 쓰였으므로(699) 그날 다시 돌지 않아 그 값은 다시 걸리지 않는다. 시험 t 1168은 usage.json 쓰기 실패만 덮고 로그 실패는 덮지 않음. 실제 글 새는 길은 아님(일감 자식은 매번 따로 무결성을 보고, Low가 아니면 글을 넣기 전에 끝냄 — gw 1663~1665) — 그래도 이 항목의 기준(늦게 쓰이는 곳이 남으면 FAIL)에 걸림 |
| 14 새 걸쇠 이름이 풀림 규칙·heartbeat에 실림 | PASS | `active_latches`는 이름으로 거르지 않음(214~221), `LATCH_REASONS`(44~45)는 선언뿐(grep: 다른 사용처 0). heartbeat 끝 칸: gates 코드로 끝 = gates의 `active_latches`(349·352·355·362), 재확인 LATCHED(794~797), 정상 끝 `gates_latches_only`(814·818~819), 예외로 끝 `error_latches`(766~767). 새 이름(CHECK_FAILED·CRASHED·usage의 NOT_LOW·NOT_RESTRICTED)만 따로 빠지는 길 0. 시험: t 1032·1044(ERROR heartbeat에 실림), t 1087(LATCHED), t 1143(LATCHED). LOCKED·시작 heartbeat가 걸쇠를 안 싣는 것은 옛 판부터 모든 걸쇠 공통(권고 B) |
| 15 재등록 | PASS | limits.json을 쓰는 줄 0(ps1 grep: 11·468 문구뿐). STOP은 있으면 `EXISTS`만(Write-Stop 198~202, 298~299), 지우는 줄 0(`Remove-Item`·`Delete(` 0). install.json `group_sid` 추가는 `check_self`(schema·files만 읽음, 241~250)·`check_account`(`account_sid`만, 257~266)와 충돌 없음, install.json을 키 목록으로 엄격히 읽는 곳 0(grep: runner·common·ps1·시험만). 새 BIN_WRITABLE 멈춤은 6-bin(364)이라 8-enable(461) 전 |
| 16 새 위험 | — | 4절 권고로 씀 |

## 3. 시험 다섯 명령 (worktree 루트에서 글자 그대로 직접 실행)

2026-12-16 KST, 커밋 8142530 작업 트리 그대로, 차례로 실행. 다섯 개 모두 종료 코드 0, FAIL·ERROR·skipped 줄 0.

```
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
Ran 83 tests in 42.583s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
Ran 71 tests in 4.719s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
Ran 631 tests in 660.283s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
Ran 174 tests in 202.546s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 0.969s
OK
```

Builder 보고 (c)의 시험 수(83·71·631·174·2)와 같다.

## 4. 권고 (위반 아님)

| # | 무게 | 위험 | 권하는 손질 |
|---|---|---|---|
| A | 낮음 | `close_stale`이 gates 앞으로 오면서(787), 이 함수가 예외로 끝나는 실행(예: 낡은 폴더의 finish가 계속 실패)에서는 gates가 돌지 않아 STOP_SEEN·AGY_CHANGED·EXPECT_CHANGED **기록**이 그 동안 안 남는다. 보냄은 0이고 CRASHED 걸쇠가 finish 앞에서 이미 걸리므로(419) 멈춤은 그대로다. 그 동안 생겼다 사라진 STOP·목록 변화만 기록에서 빠질 수 있다 | 다음 조각에서 `close_stale`을 try로 감싸 예외면 CRASHED를 걸고 로그만 남긴 뒤 gates를 계속 돌리기(보냄은 재확인 794가 막음) |
| B | 낮음 | 잠금에 막힌 실행의 끝 heartbeat(`LOCKED`, 755)와 시작 heartbeat(752)는 걸쇠 칸이 빈 목록이다(옛 판부터, 모든 걸쇠 공통). 잠금을 쥔 실행이 죽어 잠금 파일이 남으면 최대 40분(LOCK_MINUTES 60행) 동안 heartbeat가 `LOCKED`·걸쇠 없음으로 보인다 | heartbeat를 사장실에 이을 때(연결표 4칸 '끊김') `LOCKED`는 걸쇠 칸을 믿지 말고 latches.json을 읽거나, 다음 조각에서 LOCKED 줄에도 `active_latches`를 싣기 |
| C | 낮음 | usage 표시 파일을 자식 실행 **전**에 오늘로 쓴다(699). usage 자식이 도는 중 실행이 죽으면 그날은 usage 무결성을 다시 보지 않고, usage 자식에는 RUNNING 표시가 없어 F3도 받지 않는다. 글은 안 들어가고 일감 자식은 따로 무결성을 본다 | 다음 조각에서 표시를 자식 결과 뒤에 쓰거나, 표시가 있는데 usage.json이 없으면 다음 실행에서 다시 돌리기 |
| D | 낮음 | F8은 PY 검사(279~287)의 규칙 절반만 옮겼고 소유자 절반(`GetOwner`가 `$TrustedSids` 안인지, PY_OWNER)은 bin 루트에 없다. 지시문 F8 문구(규칙 검사)대로라 위반 아님. bin 루트 소유자가 일반 계정이면 그 계정의 관리자 아닌 프로세스가 ACL을 바꿀 수 있다 | 다음 조각에서 같은 소유자 검사를 `$BinRoot`에도. 상자 조각이 bin 루트 상속을 끊었으므로(register_gemini_d2_boxtest.ps1 118) 지금 규칙 검사는 통과할 가능성이 높다 — 재등록 출력의 `bin-acl check=OK` 줄로 확인 |
| E | 정보 | Builder 보고 (e)의 '확인 필요'(bin 루트에 상속 쓰기 규칙이 있으면 재등록이 BIN_WRITABLE로 멈춤)는 맞다. 그때 실행기 작업은 4단계에서 '사용 안 함'으로 다시 등록된 채 남는다(켜기 전이라 안전, 사장 관리자 창에 `BIN_WRITABLE` 한 줄로 보임) | 재등록 안내 문구에 'BIN_WRITABLE이 나오면 멈춘 그대로 두고 알림' 한 줄 |

## 5. 최소 수정 (항목 13)

1. `daily_usage`(runner 690~715): usage 자식 결과를 받은 직후(703 다음), usage.json 쓰기(710)와 `USAGE_FAILED` 로그(712)보다 **먼저**, 넓은 `except Exception` **밖**에서 `integrity_latch` → `add_latch`를 쓴다(예: try를 ① 표시·모래상자·자식 실행 ② usage.json 쓰기 둘로 나누고 그 사이에 걸쇠).
2. 시험 1개: 가짜 usage 자식 NOT_LOW에서 usage.json을 쓰는 순간 걸쇠 파일에 NOT_LOW가 이미 있음, 그리고 usage.json 쓰기와 그 로그 쓰기가 함께 실패해도 NOT_LOW가 남고 그 실행 보냄 0.

VERDICT: FAIL — daily_usage에서 usage 자식 무결성 걸쇠를 usage.json 쓰기·USAGE_FAILED 로그보다 먼저(넓은 except 밖) 쓰고, usage.json 쓰기와 로그가 함께 실패해도 걸쇠가 남는 시험 1개 추가
