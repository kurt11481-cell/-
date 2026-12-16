---
id: gemini-d2fix-builder-prompt
title: "gemini-d2 켜기 전 고침 — 걸쇠를 out 쓰기보다 먼저(N1), --preflight 그룹 확인(N2), 실패 길 걸쇠 보강(N3·N4·N5), 설치·넣기 작은 고침(R7·R8·R10) — gemini-d2fix"
date: 2026-12-15
class: "authority(권한 일), 수동 경로(CLAUDE.md 152~155행 Manual route). 사장 착수 카드(같은 날 1회) 뒤 Builder worktree → 별도 읽기 전용 Judge → 사장 PowerShell 병합 → 사장 관리자 창 재등록. Builder는 Windows 작업·계정·ACL·LSA·agy를 실행하거나 바꾸지 않는다(시험은 가짜만)."
source: "Judge 2 보고 docs/claude/gemini-d2-judge2-report.md 4절(N1~N6, R2·R6~R10) · 본 조각 지시문 docs/claude/gemini-d2-builder-prompt.md('## 2판 고침' 우선) · 수정안 docs/claude/gemini-d2fix-proposal-2026-12-15.md · 병합 2721e98(본 조각)"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · Windows 작업 등록·계정·ACL·LSA 변경 없음(스크립트만 고치고 실행하지 않음) · gemini_worker.py 수정 없음"
---

## 목표

본 조각(병합 2721e98)을 켜기(limits.json) 전에, 실패·중단 길에서도 '도구가 돌았을 수 있는 실행'이 반드시 걸쇠로 남고, 전용 계정 로그인에 그룹이 실렸는지 미리 보이게 한다. 동작을 넓히지 않는다(새 kind·새 권한·새 경로 없음).

```
실행기 process()
  RUNNING 쓰기 → 자식 실행 → 검사 → [걸쇠 먼저 기록] → out 쓰기(result·meta·DONE) → 로그
          └ RUNNING 뒤 어디서든 예외 → 걸쇠 CHECK_FAILED 기록 → 다시 던짐(RUNNER_EXCEPTION)
다음 실행(gates 결과와 무관하게 먼저): RUNNING만 남은 폴더 → 나이 무관 걸쇠 CRASHED, 나이 지나면 CRASHED 마감
  → daily_usage → 걸쇠 재확인(있으면 LATCHED, 보냄 0) → process
--preflight → group=OK|MISSING|UNKNOWN 한 줄 더
```

## 기준

- worktree `gemini-d2fix`, 브랜치 `worktree-gemini-d2fix`, 기준 = 본 저장소 codex/master-recovery-expansion `cf68485b7a99a15db6586559af5da062f870eda6`(본 조각 병합 2721e98 포함). 시작 때 `git merge-base --is-ancestor 2721e98 HEAD`가 참인지 먼저 본다. 거짓이면 멈추고 보고.
- 이 지시문·수정안·Judge 2 보고는 본 저장소 경로에서 읽기만 한다(커밋 전일 수 있음).

## 고칠 것 (이 목록 밖은 고치지 않는다)

### F1 (N1) 걸쇠를 out 쓰기보다 먼저 — `gemini_d2_runner.py` `process()`
- 현재: `finish(...)`(598) → `rt.log`(599) → `if latch: add_latch(...)`(600~601).
- 바꿈: 상태·걸쇠가 정해진 바로 뒤(`status, latch = "TOOL_RAN", "TOOL_RAN"` 갈래 다음, meta.update 앞)에 `if latch: add_latch(rt, now, latch)`를 둔다. 뒤쪽 중복 호출은 지운다. `meta["latched"] = latch or None` 한 칸을 meta에 더해도 된다(선택, 하면 base_meta에도 None으로).
- 시험(새로): 가짜 finish(또는 out_write)가 OSError를 내도 걸쇠 파일에 TOOL_RAN(또는 해당 걸쇠)이 남는다. 상태 3가지 이상(SUCCESS 아닌 TOOL_RAN 갈래, NOT_LOW, 깨끗한 실패=걸쇠 없음)으로.

### F2 (N1 보강) 자식 실행 뒤 검사 도중 예외 → 걸쇠 `CHECK_FAILED`
- RUNNING을 쓴 직후(runner 551)부터 `finish` 끝(598)까지를 try로 감싼다(자식 실행·parse_stream·check_settings_after·check_agent_after·run_hook_checks·classify·job_new_files·map_status·finish 포함). 예외면 `add_latch(rt, now, "CHECK_FAILED")`를 먼저 쓰고 같은 예외를 다시 던진다(main이 RUNNER_EXCEPTION·코드 4로 끝냄). 걸쇠 쓰기 자체가 실패하는 경우(디스크 가득 등)는 F3의 '나이 무관 CRASHED 걸쇠'가 다음 실행에서 받는다.
- 실행 도구가 예외를 삼키고 빈 결과로 돌려주는 길(gw 4393~4398 `run_agy_restricted`, gw 1701~1707 `run_piped`): `start_failed` 아님·`timed_out` 아님·`exit_code` None·`integrity_state`가 Low인 Outcome은 CHECK_FAILED 걸쇠(자식이 글을 받았을 수 있는데 종료 코드가 없음). 이 조건을 Builder가 gw 원문으로 확인하고, 다르면 보고 (a)에 적는다.
- `LATCH_REASONS`에 `CHECK_FAILED`를 더한다. 풀림 규칙은 다른 걸쇠와 같다(더 늦은 approved_kst).
- 시험: 가짜 parse_stream(또는 run_hook_checks)이 예외 → CHECK_FAILED 걸쇠 + 예외 전파 + out에 DONE 없음. 가짜 Outcome(exit_code None·Low) → CHECK_FAILED.
- 예외 길의 끝 heartbeat(run_once finally, runner 668·677)는 지금 `latches=[]`라 방금 건 걸쇠가 안 실린다 → finally에서 `active_latches`를 다시 읽어 싣는다(읽기 실패면 빈 목록).

### F3 (N1 보강) `close_stale`의 CRASHED → 걸쇠 `CRASHED`
- RUNNING은 자식 실행 직전에 쓰므로, RUNNING만 남은 폴더는 '자식이 돌았는지 모름'이다. lock을 쥔 실행이 RUNNING만 있는(DONE 없는) 폴더를 보면 **나이와 무관하게** 그 자리에서 `add_latch(rt, now, "CRASHED")`를 건다(같은 걸쇠는 한 줄로 합쳐지므로 반복돼도 파일이 안 커짐). CRASHED **마감**(finish)은 기존 나이 규칙(kind 한도+10분, runner 376) 그대로이고 걸쇠를 finish보다 먼저 쓴다. 기존 마감 단언(t 583~591)은 지우지 않는다. `LATCH_REASONS`에 `CRASHED`를 더한다.
- 이 정리(걸쇠·마감만, 보냄 없음)는 **gates 결과와 무관하게** 매 실행 gates보다 먼저(또는 gates가 코드를 돌려줘도) 돈다 — LATCHED·LIMITS_*·STOP 중에도. 그래야 한 번의 사고에 승인이 두 번 필요하지 않다(새 limits 뒤에 CRASHED가 새로 걸리는 일 없음).
- 걸쇠 재확인은 `daily_usage` 뒤·`process` 앞 한 곳에 둔다(F3·F4 공용): `active_latches`가 있으면 `LATCHED`로 끝, 보냄 0.
- 시험: ⓐ RUNNING만 있는 **새** 폴더(나이 1분) + READY 일감 → CRASHED 걸쇠, 마감 안 함, 보냄 0, heartbeat `LATCHED` ⓑ 낡은 폴더 → 걸쇠 + 마감 ⓒ limits 없음(LIMITS_MISSING) 상태에서도 ⓐ의 걸쇠가 걸림 ⓓ 걸쇠 뒤 더 늦은 approved_kst의 limits → 다음 실행에서 다시 걸리지 않고 보냄.

### F4 (N3) 하루 1번 usage 자식의 무결성 → 걸쇠
- `daily_usage`에서 `outcome.integrity_state`가 일감 자식에서 NOT_LOW·NOT_RESTRICTED 걸쇠를 거는 값과 같으면 같은 이름의 걸쇠를 건다(map_status·gw 쪽 판정 규칙을 그대로 재사용, 새 판정 규칙을 만들지 않음). 이 걸쇠 기록은 `daily_usage`의 넓은 `except Exception`에 먹히지 않게 그 밖(또는 걸쇠 기록 뒤 로그)으로 둔다.
- 시험: 가짜 usage 자식 integrity NOT_LOW → NOT_LOW 걸쇠 + 그 실행 보냄 0(F3 재확인 자리), 정상 값 → 걸쇠 없음.

### F5 (N4) 설정·에이전트 파일이 바뀐 것은 상태와 무관하게 걸쇠
- TOOL_RAN으로 바꾸는 조건(현재 `new_files or TOOL_OUTPUT or hook_latch or mode_latch`)에 `not (after["ok"] and agent_ok)`를 더한다. 그 경우 상태·걸쇠는 TOOL_RAN이다(SUCCESS 길의 `SETTINGS_CHANGED`가 이미 TOOL_RAN_CODES로 TOOL_RAN 걸쇠가 되는 것과 같은 뜻 — runner 46~48행. LATCH_REASONS는 선언뿐이라 새 이름을 더하지 않음). meta에 `settings_after_ok`·`agent_after_ok` 두 칸을 적는다(base_meta에도 None).
- 시험: EXIT_NONZERO·TIMEOUT 길에서 설정 바뀜 → 걸쇠, 에이전트 파일 바뀜 → 걸쇠.

### F6 (N5) 실패 길 시험 더하기
- 기존 `test_hook_mismatch_on_timeout_and_nonzero_exit_latches_tool_ran`(tests 532 부근)의 갈래에 AUTH(가짜 stderr)와 NO_RESULT 1개씩, 그리고 `hooks_after_ok` False(훅 파일 바뀜) 1개를 더한다. 가짜 agy에 그 조합 칸이 없으면 `run_failed`의 run_child 감싸기(t 513~516)에서 Outcome을 바꾸는 방식을 쓴다. 기존 단언은 지우지 않는다.

### F7 (N2) `--preflight` 그룹 확인
- `register_gemini_d2_tasks.ps1`가 install.json에 `group_sid`(이미 구하는 `$GroupSid`)를 더 적는다. 다른 칸·순서는 그대로.
- 실행기에 `default_groups_text()`: `whoami.exe /groups /fo csv /nh`(이미 있는 `_hidden_run`·`_system32` 사용) 출력을 ASCII(replace)로 푼 글을 돌려준다. 못 읽으면 None. CSV를 칸으로 나누지 않는다(속성 칸 따옴표 안 쉼표 — `default_account_sid`의 rsplit 꼴 못 씀). Runtime에 주입 칸(`groups_text`)을 두어 시험에서 가짜로 바꾼다(`account_sid`와 같은 꼴).
- `preflight()`에 `group=OK|MISSING|UNKNOWN` 한 줄(account 줄 다음). install.json에 group_sid가 없거나 목록을 못 읽으면 UNKNOWN. **gates에는 넣지 않는다**(그룹이 없으면 모래상자가 이미 닫힌 쪽으로 실패 — 쉼 코드를 늘리지 않음).
- 판정: 그 글에 install.json `group_sid` 문자열(경계 포함 — 뒤에 숫자가 이어지지 않음)이 있으면 OK, 없으면 MISSING. 속성(Enabled 등)은 보지 않는다(표시 언어별 글자, 실행기 소스는 ASCII만 — t 953~956). 시험은 영어 출력과 한국어 출력(cp949 바이트를 같은 풀이로) 둘 다, 그리고 비슷한 SID(뒤에 숫자 더 붙음)는 MISSING.

### F8 (R7) bin 루트 ACL 다시 확인 — `register_gemini_d2_tasks.ps1`
- 356행(그룹 RX 더하기) 뒤·파일 복사 전에, 기존 PY 검사 꼴(ps1 279~286: Get-Acl + `$TrustedSids` 밖 Allow 규칙에 `$WriteMask`)을 `$BinRoot`(루트 한 개, 상속 포함)에 재사용해 `Stop-Install 'BIN_WRITABLE'`로 멈춘다. icacls 출력 글자로 판정하지 않는다(표시 언어별 이름). 실행기 작업은 4단계에서 이미 '사용 안 함'으로 등록돼 있고 8-enable 전이라 꺼진 채 남는다. 권한을 빼는 동작은 하지 않는다(보고만).
- ps1은 실행하지 않는다. 시험은 기존 ps1 글자 검사 꼴(정적)로: 그 줄 존재, 멈춤 문구 존재.

### F9 (R8) 실패 줄 이름 맞추기
- catch 블록의 `FAILED step=` 출력을 `REGISTER_FAILED step=`으로 바꾼다(2판 고침 1 문구와 같게). 다른 출력 줄은 바꾸지 않는다. 시험: ps1 안에 `'FAILED step='`로 시작하는 출력이 `REGISTER_FAILED` 말고는 없음.

### F10 (R10 일부) 작은 고침
- ⓐ `tests/test_gemini_d2.py` 227행 한글 문자열 단언: 시험 파일 언어 계약(test_language_contract)에 맞게, 값을 직접 쓰지 말고 kinds 파일에서 읽은 값과 같다는 꼴 또는 `\u` 이스케이프로. 단언의 뜻(입력 설명 값 확인)은 그대로.
- ⓑ 넣기 도구 `read_files`(feeder 256~305)에서 최종 글이 빈 파일이면 반려 규칙 `FILE_EMPTY`(precheck 목록, 일감 REJECTED). 공용 `dc.recheck`(common 462~506)는 바꾸지 않는다(bin에 복사되는 실행기 동작 불변). 시험 1개.
- ⓒ 고정 일감 모래상자 번호 91~93과 겹치지 않게, 큐 id 번호 `90`~`99`는 넣기 도구가 `ID_RESERVED`로 반려(실행기 쪽 ID_RE는 그대로 — 실행기는 in에 READY가 있는 것만 봄). 시험 1개.
- 손대지 않음(수정안 3절에 이유): R6(넣기 IN_EXISTS 반복 — 로그 소음만), archive_old 범위, prev 5개 한도, N6(보고서 정리).

## 하지 않는 것

- gemini_worker.py·gemini_d2_box.py·kinds 표·limits 형식 변경, 새 kind, 새 쉼 코드(F7 gates 미반영), 걸쇠 풀림 규칙 변경, 시험 지우기·skip.
- ps1·작업 스케줄러·icacls·LSA·agy·whoami 실제 실행(시험은 가짜 주입만). `python -c` 쓰지 않음.
- 커밋 메시지·주석에 사장 실명 없음(전용 계정은 '전용 계정' 또는 기존 코드 표기).

## 시험 (worktree 루트에서 글자 그대로, 모두 OK)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
```

## 보고 (worktree `docs/claude/gemini-d2fix-report.md`)

(a) F1~F10 항목별 고친 자리(파일:행, 현재 판 기준) (b) 새·바뀐 시험 이름 (c) 시험 다섯 명령 결과 줄 (d) 재등록 때 달라지는 출력 줄(install.json group_sid, REGISTER_FAILED 이름, bin-acl 확인 줄) (e) 재등록이 기존 설치 위에서 다시 돌아도 되는지(그룹 EXISTS·STOP 유지·limits.json 안 씀·expect.json 다시 구움·중간 실패 시 실행기 작업 꺼진 채) 원문 근거 (f) 하지 않은 것과 이유. 마지막에 커밋 1개(메시지 ASCII, 200자 이내, `feat(gemini-d2): fail-closed latches before out writes and preflight group check (gemini-d2fix)` 꼴).

## Judge 확인 항목

1. F1: `add_latch`가 `finish`보다 앞, 뒤쪽 중복 없음. OSError 시험 존재·통과.
2. F2: RUNNING 뒤~finish 끝 예외 → CHECK_FAILED 걸쇠가 먼저, 예외 전파, DONE 없음. 삼킨 예외 Outcome(exit_code None·Low) → 걸쇠. 예외 길 끝 heartbeat에 걸쇠가 실림.
3. F3: RUNNING-only 폴더는 나이 무관 걸쇠, gates 코드(LATCHED·LIMITS_*·STOP)와 무관하게 정리가 돎, 마감은 기존 나이 규칙, 걸쇠 재확인이 daily_usage 뒤·process 앞, 한 사고에 승인 1번(시험 ⓓ).
4. F4·F5: 새 판정 규칙을 만들지 않고 기존 규칙 재사용. 실패 길 걸쇠 시험.
5. F6: 기존 단언 유지 + AUTH·NO_RESULT·훅 바뀜 갈래.
6. F7: preflight 줄만, gates 변경 0. install.json 다른 칸 변경 0. 언어별 가짜 출력 시험.
7. F8·F9: 권한을 바꾸는 새 호출 0(Get-Acl 읽기만, PY 검사 꼴 재사용), 멈춤은 8-enable 전. `FAILED step=` 단독 출력 0.
8. F10: 언어 계약 통과, FILE_EMPTY·ID_RESERVED 반려 시험.
9. 범위: `git diff cf68485 --stat`이 실행기·넣기·common(필요 시)·등록 ps1·시험·보고서 밖을 건드리지 않음. gemini_worker.py·gemini_d2_box.py·kinds·authority-paths 변경 0(새 파일이 없으면 authority-paths 줄 추가도 없음).
10. 걸쇠 풀림 규칙(`active_latches`)·limits 검사 변경 0. 걸쇠를 줄이는 변경 0(어느 길도 전보다 덜 걸리면 FAIL).
11. 시험 다섯 명령 직접 실행 OK, 지운 시험·skip 0.
12. 절대 안전: 주문·키움·계좌·정책·상태·일지·원장 접근 0, 비밀·토큰 파일 경로를 여는 새 코드 0, agy를 `run_agy_restricted` 밖에서 부르는 곳 0.

## 재검토 기록

- 조언 기록: docs/claude/gemini-d2fix-proposal-2026-12-15.md 7절(이 지시문·Judge 지시문 함께).
