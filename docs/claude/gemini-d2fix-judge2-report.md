---
id: gemini-d2fix-judge2-report
title: "gemini-d2fix 두 번째 독립 Judge 보고 (읽기 전용, 고침 차례 1 뒤)"
date: 2026-12-16
class: "수동 경로 Judge(CLAUDE.md Manual route). Builder·첫 Judge와 다른 세션. 읽기 + 시험 다섯 명령 실행 + 이 보고 파일 1개 쓰기만"
prompt: "docs/claude/gemini-d2fix-judge-prompt.md · docs/claude/gemini-d2fix-builder-prompt.md 'Judge 확인 항목' 1~12 (본 저장소 경로에서 읽기만) · 첫 Judge 보고 docs/claude/gemini-d2fix-judge-report.md (worktree)"
target: "worktree .claude/worktrees/gemini-d2fix · 브랜치 worktree-gemini-d2fix · 커밋 25be350 (8142530 위) · 기준 cf68485b7a99a15db6586559af5da062f870eda6"
---

# gemini-d2fix 두 번째 독립 Judge 보고

결론: **PASS** — 첫 Judge의 FAIL 1건(항목 13: 하루 1번 usage 자식의 걸쇠가 usage.json 쓰기와 USAGE_FAILED 로그보다 늦음)이 고쳐졌다. 고친 `daily_usage`는 자식 결과를 받은 바로 뒤, 넓은 except 밖에서 걸쇠를 먼저 쓴다. 새 시험은 고치기 전 runner(8142530)에서는 실패하고 고친 판에서는 통과한다. 1~16을 `git diff cf68485..25be350` 전체로 다시 봤고 되돌아간 곳은 없다. 시험 다섯 명령 모두 OK.

```
usage 자식 실행 (runner 702)
  ↓ 결과(무결성 값) 손에 들어옴 — 첫 try 끝 (697~705)
  ↓ 결과 없으면 끝 (706~707)
  ↓ 걸쇠 먼저 기록 (708~710)  ← 넓은 except 밖
  ↓ usage.json 쓰기 (711~718) ─ 실패 → USAGE_FAILED 로그 (719~720) ─ 이 로그도 실패해도 걸쇠는 이미 디스크에
  ↓ _run_body 재확인 (799~802) → LATCHED, 보냄 0
```

## 0. 시작 확인

- `git merge-base --is-ancestor 2721e98 HEAD` = 참. HEAD = 25be350(기준 cf68485 위 2커밋: 8142530, 25be350). 작업 트리: 첫 Judge 보고(추적 안 됨) 하나뿐, 추적 파일 변경 0.
- `git diff cf68485..25be350 --numstat`: docs/claude/gemini-d2fix-report.md +109 · scripts/gemini_d2_feeder.py +15 · scripts/gemini_d2_runner.py +126/−14 · scripts/register_gemini_d2_tasks.ps1 +11/−2 · tests/test_gemini_d2.py +388/−1. 그 밖 0.
- 고침 커밋 25be350 자체: runner +11/−6(`daily_usage` 한 함수), 시험 +26(새 시험 1개), Builder 보고 +20. 다른 함수·파일 변경 0.
- 이 세션이 하지 않은 것: ps1·작업 스케줄러·icacls·LSA·agy·whoami 실행 0, `python -c` 0, 커밋 0, 보고 파일 밖 쓰기 0, 키움·주문·계좌·비밀 접근 0. 되돌린 판 시험(아래 1절)은 scratchpad 사본에서만 했다(저장소·worktree 변경 0).
- 아래 행 번호는 커밋 25be350 판 기준(runner = manage-us-stock-strategy/scripts/gemini_d2_runner.py, feeder = …/gemini_d2_feeder.py, ps1 = …/register_gemini_d2_tasks.ps1, common = …/gemini_d2_common.py, gw = …/gemini_worker.py, t = manage-us-stock-strategy/tests/test_gemini_d2.py).

## 1. 첫 Judge FAIL(항목 13) 고침 확인

| 확인 | 판정 | 근거 |
|---|---|---|
| 걸쇠가 usage.json·로그보다 먼저 | PASS | `daily_usage`(runner 690~720). 첫 try(697~703)는 표시 파일·모래상자·자식 실행만이고, `outcome = gw.run_child(...)`가 그 try의 마지막 문장이다. 그래서 outcome이 None이 아니면 그 try에서 예외가 나지 않았고 USAGE_FAILED 로그(705)도 쓰이지 않았다. 그 다음 try **밖**에서 `integrity_latch` → `add_latch`(708~710)를 쓰고, usage.json 쓰기(718)와 그 실패 로그(720)는 둘째 try(711~720) 안이다. 옛 뒤쪽 걸쇠(8142530의 713~715)는 지워짐 |
| 판정 규칙 그대로 | PASS | `integrity_latch`(681~687) 변경 0(25be350 diff에 없음). NOT_LOW·NOT_RESTRICTED만, `map_status`를 그대로 씀 |
| 걸쇠 기록 뒤 실행 멈춤 | PASS | usage.json 쓰기와 로그가 함께 실패하면 예외가 `daily_usage` → `_run_body` 밖으로 나가 `run_once` finally가 ERROR heartbeat에 `error_latches`(777~783)를 싣고 main이 RUNNER_EXCEPTION·4(878~883). process에 닿지 않아 보냄 0. 정상 길이면 재확인(799~802)이 LATCHED로 끝냄 |
| 새 시험 | PASS | `test_latch_survives_when_usage_write_and_its_log_both_fail`(t 1184~1208): 가짜 usage 자식 NOT_LOW, usage.json 쓰기 OSError + USAGE_FAILED 로그 OSError → main 4, usage.json을 쓰는 순간 걸쇠 = `["NOT_LOW"]`, 끝난 뒤 걸쇠 = `["NOT_LOW"]`, 넣어 둔 일감 out 폴더 없음 |
| 새 시험이 옛 버그를 잡는지 | PASS | scratchpad 사본(worktree의 scripts·assets·tests 복사, runner만 `git show 8142530:`로 바꿈)에서 이 시험 하나만 돌림 → `FAIL … Lists differ: [[]] != [['NOT_LOW']]`. 고친 판에서는 통과(3절) |
| 옛 시험 유지 | PASS | `test_latch_is_written_even_when_the_usage_write_fails`(t 1168)·`test_usage_child_integrity_latches_and_nothing_is_sent`(t 1143)·`test_usage_child_low_does_not_latch`(t 1158) 그대로, 통과 |

## 2. Builder 지시문 'Judge 확인 항목' 1~12 (25be350 판으로 다시)

| # | 판정 | 근거 |
|---|---|---|
| 1 F1 | PASS | 걸쇠가 정해진 직후 `if latch: add_latch(rt, now, latch)`(runner 656~657)가 meta.update(658)·`finish`(674)·`rt.log`(675)보다 앞. 옛 뒤쪽 호출은 cf68485 diff에서 지워짐. `meta["latched"]`(666)·base_meta None(395). 시험 t 1032(가짜 finish OSError 순간 걸쇠 = TOOL_RAN / NOT_LOW / 깨끗한 실패는 빈 목록) |
| 2 F2 | PASS | RUNNING 쓰기(597) 바로 뒤 `try: return _send_and_record(...)`(598~599)가 자식 실행(627)부터 finish·로그(674~675)까지 감쌈. `except BaseException`에서 `add_latch(..., "CHECK_FAILED")`가 첫 동작(605, 그 쓰기 실패는 삼킴) 뒤 `raise`(608). 삼킨 예외 Outcome: `swallowed_outcome`(611~615) = start_failed 아님·timed_out 아님·exit_code None·LOW → 다른 걸쇠가 없을 때 CHECK_FAILED(654~655). gw 원문을 다시 따라감: 자식이 만들어진 뒤의 예외는 `run_piped`의 안쪽 except가 `PipedRun(process is not None, False, None, …, level, record)`로 돌려줌(gw 1701~1707), 재개(1674)는 Low 확인(1663~1665) 뒤라 재개 뒤 예외면 level = Low. `run_agy_restricted`의 바깥 except(gw 4393~4398, start_failed 참)는 run_piped의 try 밖 예외, 곧 자식이 만들어지기 전에만 닿음(finally의 닫기는 모두 예외를 삼킴, gw 1708~1725) → 지시문 조건과 원문이 맞음. 예외 길 끝 heartbeat: `if state == "ERROR": latches = error_latches(rt, end)`(771~772). 시험 t 1044·t 1059 |
| 3 F3 | PASS | `close_stale`(410~426)이 DONE 없는 RUNNING 폴더마다 나이와 무관하게 `latch_crashed`(419) → 나이 규칙(420~422)을 넘은 것만 finish(425). `_run_body`에서 gates(793)보다 앞(792). 재확인은 `daily_usage`(798) 뒤·process(808·813) 앞 한 곳(799~802). 한 사고 승인 1번: `latch_crashed`(399~407)는 기존 CRASHED 줄의 latched_kst ≥ 그 폴더 started면 다시 찍지 않음. 새 사고를 놓치지 않는 이유를 다시 확인: 보냄은 gates 통과 뒤뿐이고 `check_limits`가 `now < approved`면 LIMITS_NOT_YET(common 320~321) → 보낸 일감의 started(= 그 실행의 now, runner 394·597) ≥ approved > 풀린 걸쇠의 latched_kst(풀림 = `latched < approved`, runner 219). 시험 t 1087·1097·1104·1113·1130, 옛 단언 t 629~637 그대로 |
| 4 F4·F5 | PASS | F4 `integrity_latch`(681~687)는 `map_status(state, outcome, "")[1]` 재사용, `INTEGRITY_LATCH_STATES`(47)는 옛 글자 그대로. **쓰기 순서는 1절대로 고쳐짐.** F5 `not files_ok`를 TOOL_RAN 조건에 더함(650~653), meta 두 칸(666, base_meta 395~396). 시험 t 1143·1158·1168·1184(F4), t 571(F5) |
| 5 F6 | PASS | t 534~540 옛 시험·단언 그대로. 새 t 542~569: AUTH(가짜 stderr)·NO_RESULT(result 줄 뺌)는 `run_child` 감싸기, `hooks_after_ok` False 1개 |
| 6 F7 | PASS | preflight `group=` 한 줄(847, account 846 다음). `check_group`(269~283)은 preflight에서만 불림, gates(342~367) 변경 0(시험 t 1268이 gates~out_write 사이에 `group=` 없음 단언). install.json은 끝에 `group_sid = $GroupSid` 한 칸만(ps1 406~408). `default_groups_text`(132~138)는 `_hidden_run`·`_system32` 재사용, ASCII replace, 칸 나누기 없음. Runtime 주입 칸(75·85). 시험 t 1244(영어·한국어 cp949), t 1253(뒤에 숫자 더 붙은 SID → MISSING, 목록 못 읽음·SID 없음 → UNKNOWN), t 1260(문 아님) |
| 7 F8·F9 | PASS | F8(ps1 358~366): `Get-Acl` + `GetAccessRules($true, $true, …)` + Allow·`$TrustedSids` 밖·`$WriteMask` → `Stop-Install 'BIN_WRITABLE'` — PY 검사 규칙 줄(283~287)과 같은 꼴, 읽기만. 위치: 그룹 RX(356) 뒤·첫 복사(370) 앞·`Enable-ScheduledTask`(461) 앞. 실행기 작업은 4단계에서 `-Disable`(319)로 `-Force` 재등록(321~322)이라 멈추면 꺼진 채. F9: `REGISTER_FAILED step=` 두 곳(325·478), `'FAILED step=` 단독 0(t 1302) |
| 8 F10 | PASS | ⓐ t 227~229 `\u` 이스케이프(값·뜻 같음), 언어 계약 시험 통과. ⓑ feeder 292~294·307~309 `FILE_EMPTY`, `dc.recheck` 변경 0(common diff 없음), 시험 t 1314. ⓒ `reserved_id`(399~403) 90~99 → `ID_RESERVED`(418~419), 실행기 `ID_RE` 변경 0, 시험 t 1323 |
| 9 범위 | PASS | 0절 numstat대로 실행기·넣기·등록 ps1·시험·보고서만. gemini_worker.py·gemini_d2_box.py·gemini_d2_common.py·kinds·tools/dev_pipeline/authority-paths.txt 변경 0, 새 파일 0(보고서 제외) |
| 10 풀림·덜 걸림 | PASS | `active_latches`(214~221)·`add_latch`(191~211)·`dc.check_limits` 변경 0. 25be350은 걸쇠를 앞으로 옮기기만 함: 8142530에서 걸리던 경우(자식 결과 있음 + NOT_LOW·NOT_RESTRICTED)는 그대로 다 걸리고, 쓰기·로그 실패 때 더 걸림. 기준 대비 다른 길은 첫 Judge 판단과 같음(F1은 같은 값을 앞으로, F2·F3·F4·F5·삼킨 예외는 더하기, 재확인은 멈춤을 더함). `close_stale`을 gates 앞으로 옮긴 것은 지시문 F3이 정한 자리이고, 그 함수가 예외로 끝나는 동안 gates 기록이 빠질 수 있는 점은 권고 A(보냄 0이라 위반 아님) |
| 11 시험 | PASS | 다섯 명령 직접 실행 모두 OK(3절). 지운 시험·skip 0(diff의 `-` 줄은 t 227 한 줄, `skip`·`expectedFailure` 추가 0 — diff 안 `pre_skip=1`은 가짜 agy 조절 인자) |
| 12 절대 안전 | PASS | 새 코드가 여는 곳: latches.json·install.json·RUNNING.json·out 폴더(기존 경로), `whoami.exe /groups`(preflight만). 주문·키움·계좌·정책·상태·일지·원장·비밀 경로 0. agy 호출은 `gw.run_child` 두 곳(627·702)뿐(t 1347이 개수 단언), `run_child` → `cfg.agy_runner or run_agy_restricted`(gw 4344~4345). 25be350은 파일 접근을 더하지 않음 |

## 3. 더한 항목 13~16

| # | 판정 | 근거 |
|---|---|---|
| 13 걸쇠가 out 쓰기·로그보다 늦은 곳 | PASS | 걸쇠를 거는 길을 25be350 판에서 다시 따라감. ① map_status·TOOL_RAN 조건·삼킨 예외(F1·F5): 자식 실행(627)과 걸쇠(657) 사이에 out 쓰기·`rt.log` 0(gw 판정 함수뿐). ② F2: except의 첫 동작이 걸쇠(605). ③ F3: `latch_crashed`(419)가 finish(425)·로그(426) 앞. ④ gates: STOP_SEEN(345)·AGY_CHANGED(354)·EXPECT_CHANGED(361)가 그 갈래의 첫 쓰기, 로그는 `_run_body` 796. BIN_CHANGED(789)도 앞. ⑤ F4 `daily_usage`: 1절대로 고쳐짐 — 자식 결과가 있으면 그 전에 USAGE_FAILED 로그가 쓰였을 수 없고, 걸쇠(708~710)가 usage.json(718)·로그(720)보다 앞. 남은 늦은 곳 0 |
| 14 새 걸쇠 이름이 풀림 규칙·heartbeat에 실림 | PASS | `active_latches`는 이름으로 거르지 않음(214~221), `LATCH_REASONS`(44~45)는 선언뿐. heartbeat 끝 칸: gates 코드로 끝 = gates의 `active_latches`(349·352·355·362), 재확인 LATCHED(799~802), 정상 끝 `gates_latches_only`(819·823~824), 예외로 끝 `error_latches`(771~772). 고친 `daily_usage`가 예외로 끝나는 새 길도 `error_latches`로 NOT_LOW가 실림. 시험 t 1032·1044(ERROR heartbeat), t 1087·1143(LATCHED). LOCKED·시작 heartbeat는 옛 판부터 모든 걸쇠 공통으로 빈 칸(권고 B) |
| 15 재등록 | PASS | limits.json을 쓰는 줄 0(ps1에서 `limits`는 11행 주석·468행 출력 문구뿐). STOP은 있으면 `EXISTS`만(Write-Stop 198~202, 2단계 297~299), `Remove-Item`·`.Delete(` 0. install.json을 읽는 곳은 runner `check_self`(schema·files, 241~250)·`check_account`(account_sid, 257~266)·`check_group`(group_sid, 269~283)뿐이고 키 목록을 엄격히 보는 곳 0 → `group_sid` 추가와 충돌 없음. BIN_WRITABLE 멈춤은 6-bin(364)이라 8-enable(461) 전 |
| 16 새 위험 | — | 4절 권고 |

## 4. 시험 다섯 명령 (worktree 루트에서 글자 그대로 직접 실행)

2026-12-16 KST, 커밋 25be350 작업 트리 그대로. `test_gemini_worker.py`는 따로, 나머지 넷은 차례로(두 묶음을 동시에) 실행. 다섯 개 모두 종료 코드 0, FAIL·ERROR·skipped 줄 0.

```
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
Ran 84 tests in 42.923s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
Ran 71 tests in 4.697s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
Ran 631 tests in 687.817s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
Ran 174 tests in 226.672s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 0.023s
OK
```

- 시험 수는 Builder 보고 '고침 차례 1'(84·71·631·174·2)와 같다(test_gemini_d2.py는 첫 Judge 때 83 + 새 시험 1).
- `test_dev_pipeline.py` 출력 중간의 `FileNotFoundError … checks-1.json` traceback은 devpipe 오류 길을 일부러 부르는 시험이 찍는 글이고, 그 묶음은 OK로 끝났다(이 조각이 건드린 파일 아님). `test_gemini_worker.py` 출력의 argparse `usage:`·`error:` 줄과 `gemini-probe …` 줄도 시험이 일부러 찍는 글이다(OK 줄 뒤 stdout).

## 5. 권고 (위반 아님)

첫 Judge 권고 A~E는 25be350 판에서도 그대로 유효하다(관련 줄 변경 없음 — `close_stale` 위치 792, LOCKED heartbeat 760, usage 표시 파일 700, bin 루트 소유자 검사 없음, 재등록 안내). 이번에 더하는 것:

| # | 무게 | 위험 | 권하는 손질 |
|---|---|---|---|
| F | 낮음 | 고친 `daily_usage`에서 걸쇠 쓰기 **자체**가 실패하면(상태 폴더 디스크 오류) 예외로 그 실행은 ERROR·보냄 0으로 끝나지만, 표시 파일(700)이 이미 오늘이라 그날은 usage를 다시 돌리지 않아 그 NOT_LOW·NOT_RESTRICTED는 걸쇠로 남지 않는다. usage 자식에는 RUNNING 표시가 없어 F3의 CRASHED도 받지 않는다. 일감 자식은 매번 자기 무결성을 따로 보고 Low가 아니면 재개 전에 끝내므로(gw 1663~1665) 글이 새는 길은 아님 | 첫 Judge 권고 C와 한 번에: 표시 파일을 걸쇠 기록 뒤로 옮기면 둘 다 닫힘 |
| G | 정보 | F2 try가 `finish`·`rt.log`(674~675)까지 감싸므로, DONE까지 다 쓴 뒤 마지막 로그 한 줄이 실패해도 CHECK_FAILED가 걸려 승인 1번이 더 필요하다 | 닫힌 쪽 실패라 그대로 두어도 됨. 재등록·켜기 안내에 'CHECK_FAILED는 로그 쓰기 실패로도 걸릴 수 있음' 한 줄 |

## 6. 최소 수정

없음.

VERDICT: PASS
