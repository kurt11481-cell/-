# core-timeout Builder 보고 (2026-12-07)

지시문: docs/claude/core-timeout-builder-prompt.md · 규칙: tools/dev_pipeline/builder-rules.md
결과: 구현 완료, 커밋·병합 없음(작업 트리에만 남김).

## 바꾼 줄 — `manage-us-stock-strategy/scripts/auto_core.py`

| 위치(새 줄) | 내용 |
|---|---|
| 18~21 | 모듈 docstring 실패 설명에 한 문장 추가: 코어 반복의 종목당 제한(CORE_SYMBOL_TIMEOUT_S, 작업 제한 60분 안), 시간 초과는 이름 있는 실패 `BAR_COLLECTION_TIMEOUT:<symbol>:<seconds>`, 프로세스 트리 종료와 쓰다 만 페이지 삭제. ASCII. |
| 41 | `import os` (삭제 함수 기본값 `os.remove`) |
| 81~90 | `CORE_SYMBOL_TIMEOUT_S = 900`(근거 주석: 작업 제한 60분, 실측 최장 run 약 12분 2026-11-20), `KILL_WAIT_S = 60`, `PARTIAL_PAGE_CLOCK_SLACK_S = 2`, `PARTIAL_PAGE_DELETE_RETRIES = 5` |
| 232~245 | 새 `_end_tree(proc, killer)`: `killer(["taskkill", "/PID", str(pid), "/T", "/F"], stdin/stdout/stderr=DEVNULL, check=False, timeout=60)` → `proc.wait(60)`. killer 예외나 둘째 wait 시간 초과면 `proc.kill()` 한 번. 모든 예외 삼킴(지시문의 TimeoutExpired·OSError보다 넓게 Exception — 정리 예외가 원래 예외를 바꾸지 않게). `/IM` 없음. |
| 248~258 | 새 `run_collection(command, *, timeout, popen=subprocess.Popen, killer=subprocess.run, **_ignored)`: 파이프 없이 DEVNULL 3개로 시작, `wait(timeout)` 시간 초과면 `_end_tree` 뒤 원래 `TimeoutExpired`를 그대로 다시 올림. 정상 종료면 `CompletedProcess(command, returncode)`. |
| 261~270 | 새 `_page_valid(path)`: `collect_30m.ps1` 54~59행과 같은 검사(UTF-8(BOM 허용) JSON, `return_code == 0`, `result_list`가 비지 않은 list). `regular_session_close_history.parse_page`(157·168·170행)와 같은 판정 방식. |
| 273~306 | 새 `remove_partial_pages(pages_root, symbol, since_epoch, *, sleeper=time.sleep, remover=os.remove)`: `pages_root/<SYMBOL>/*.json` 중 수정 시각 ≥ `since_epoch - 2`이고 검사를 통과하지 못한 파일만 삭제. OSError면 1초 간격 최대 5번 재시도(총 6번), 끝내 못 지우면 표준 오류 한 줄. FileNotFoundError는 이미 없어진 것으로 보고 멈춤. 모든 예외 삼킴. 지운 파일 이름 목록 반환. |
| 309~324 | `collect_bars`: `runner` 기본값 `subprocess.run` → `run_collection`. 호출 인자에서 `capture_output`·`text`·`encoding`·`errors`를 빼고 `check=False, timeout=timeout`만. 호출 직전 `time.time()` 기록, `TimeoutExpired`면 `remove_partial_pages` 뒤 `StepFailure(f"BAR_COLLECTION_TIMEOUT:{symbol}:{timeout}") from exc`. `timeout` 기본값 3600 그대로. |
| 562~563 | `daily()`의 `collector` 기본값 `collect_bars` → `functools.partial(collect_bars, timeout=CORE_SYMBOL_TIMEOUT_S)`(스윙 `swing_collector`와 같은 방식). |

바꾸지 않은 것: `ISOLATABLE_REASONS`(144행 그대로, 새 접두어 없음), `_swing_reason`의 TimeoutExpired 분기, 스윙 20분 예산·종목당 600초, `collect_30m.ps1`·`run_auto_core.ps1`·`register_auto_core_task.ps1`·decide·스키마. 권한 표지 4종(주문 권한·수량 권한·실행 수량·정지 스위치 키) 글자가 있는 줄은 추가·수정·삭제 없음. 주문 경로 문자열 추가 없음.

스윙 단계 기록 글자: 스윙 collector도 같은 `collect_bars`를 쓰므로 시간 초과는 이제 StepFailure `BAR_COLLECTION_TIMEOUT:<종목>:600`으로 오고 `_swing_reason`이 문자열을 그대로 쓴다 — 지금 기록 글자와 같다.

## 새 테스트 — `manage-us-stock-strategy/tests/test_auto_core_core_timeout.py` (21개)

`load_tests`로 이 파일의 테스트만 돈다(상속한 DailyTests 테스트는 test_auto_core에서만 돈다). 실제 powershell·taskkill·kiwoomcli 호출 없음(가짜 popen·killer·runner).

| # | 테스트 | 되돌리면 실패하는 것 |
|---|---|---|
| 1 | `test_daily_default_collector_is_collect_bars_with_the_core_limit` | daily `collector` 기본값을 `collect_bars`로 되돌리거나 timeout을 바꿈, 900을 바꿈, `register_auto_core_task.ps1`의 InvestmentV2-AutoCore 줄 `LimitMinutes = 60`이 바뀌거나 `900*3 > 제한*60`이 됨 |
| 1 | `test_collect_bars_and_swing_limits_are_unchanged` | `collect_bars` 기본 3600 변경, runner 기본값이 `run_collection`이 아님, 스윙 600 변경 |
| 1 | `test_timeout_is_not_isolatable` | `ISOLATABLE_REASONS` 변경(시간 초과 접두어 추가 포함) |
| 2 | `test_collect_bars_timeout_is_a_named_step_failure` | TimeoutExpired를 StepFailure로 바꾸지 않음, 글자 형식 변경, `from exc` 제거 |
| 2 | `test_collect_bars_passes_only_check_and_timeout` | runner에 `capture_output` 등을 다시 넘김 |
| 2 | `test_nonzero_exit_is_still_collection_failed` | 비정상 종료 코드 처리 변경 |
| 3 | `test_normal_exit_returns_the_return_code` | 정상 종료 returncode 전달, popen에 DEVNULL 3개 외 인자(파이프 등) |
| 3 | `test_timeout_ends_that_pid_tree_and_raises_the_original` | taskkill 인자(`/PID <pid> /T /F`, `/IM` 없음, timeout 60, check False, DEVNULL), 둘째 wait(60), 원래 예외 객체가 아닌 것을 올림 |
| 3 | `test_taskkill_error_falls_back_to_kill` | killer OSError 때 `proc.kill()` 1번 안 부름 / 예외가 바뀜 |
| 3 | `test_taskkill_timeout_falls_back_to_kill` | killer 자체 시간 초과 때 kill 대체 없음 |
| 3 | `test_still_running_after_taskkill_is_killed_and_errors_are_swallowed` | 둘째 wait 시간 초과 때 kill 없음, kill의 OSError가 원래 예외를 바꿈 |
| 4 | `test_timeout_removes_only_this_calls_invalid_pages` | (a) 시작 전 깨진 파일·(c) 시작 뒤 정상 파일·(d) 다른 종목 폴더 파일을 지우거나 (b) 시작 뒤 깨진 파일을 안 지움 |
| 4 | `test_rejected_pages_match_the_collector_check` | 검사 기준(JSON·return_code 0·비지 않은 list·객체·BOM 허용) 변경 |
| 4 | `test_clock_slack_is_two_seconds` | 2초 여유 변경 |
| 4 | `test_locked_page_is_retried_every_second` | 삭제 OSError 재시도 없음 — 처음 2번 실패, 3번째 삭제, sleeper 1초×2 |
| 4 | `test_page_never_released_is_reported_and_kept` | 재시도 횟수(1+5), 표준 오류 한 줄, 예외가 밖으로 나감 |
| 4 | `test_missing_folder_removes_nothing` | 폴더 없을 때 예외 |
| 4 | `test_cleanup_error_keeps_the_timeout_reason` | 정리 중 예외가 FAIL 이유를 바꿈 |
| 5 | `test_held_symbol_timeout_fails_the_run_with_a_record` | daily 기본 collector(가짜 runner만 끼움)로 보유 AAA 시간 초과 → status FAIL, reasons에 `BAR_COLLECTION_TIMEOUT:AAA:900`, UNEXPECTED_ERROR 아님, bars 없음, 노출 검토 0회, result.json·LATEST.json이 결과와 같음 |
| 6 | `test_watch_only_timeout_is_not_isolated` | 관심 전용 NEWW(격리 가능 집합 patch) 시간 초과가 격리됨(steps에 bars 키가 생김) |
| 6 | `test_watch_only_timeout_from_a_test_collector_is_not_isolated` | 같은 것을 가짜 collector가 StepFailure를 직접 올리는 형태로 |

## 테스트 결과

- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_auto_core_core_timeout.py"` → Ran 21, OK.
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_auto_core*"` → Ran 688, failures=1, skipped=1.
  - 실패 1건: `test_auto_core_decide.RegistryTests.test_real_registry_is_schema_valid_and_every_hash_matches (symbol='SOXL')` — `entry["trim_target_weight"]`가 0.1. 이 테스트는 실제 `docs/claude/card-evidence-registry.json`을 읽는다. 75행 `"trim_target_weight": 0.1`은 커밋된 자료이고(이 파일의 마지막 커밋 1c081fd 2026-12-05), 이 작업 트리에서 바뀌지 않았다(`git status`: 바뀐 파일은 auto_core.py와 새 테스트뿐). 이번 변경과 무관한 기준선 실패로 보고 고치지 않았다. 파이프라인 기준선 측정에서 같은 실패가 나와야 한다 — 다르면 확인 필요.
  - 이번 변경 관련 테스트(test_auto_core_swing_bars 398~399행 `[600, 3600]` 포함)는 모두 통과.
- 스키마 감사 `python manage-us-stock-strategy/scripts/validate_schema_contracts.py` → PASS, errors [].

`git diff --ignore-cr-at-eol --stat` (새 테스트·보고는 추적 전이라 미포함):

```
 manage-us-stock-strategy/scripts/auto_core.py | 109 ++++++++++++++++++++++++--
 1 file changed, 103 insertions(+), 6 deletions(-)
```

`git diff --stat`(CR 포함) 결과도 같은 109줄 — 작업 트리 CRLF 유지. `auto_core.py`의 LF 단독 줄·비ASCII 문자 0건(검색 확인).

## 남은 위험

- Task Scheduler가 작업을 끊을 때 자식 Python이 함께 끝나는지는 여전히 모른다. 이번 변경은 그 상황에 닿기 전에 끝내는 쪽이다.
- 스윙 단계는 코어 결과를 쓴 뒤 최대 약 20분을 더 쓴다. 코어가 이례적으로 길면 스윙 단계가 작업 제한에 걸릴 수 있다. 이때 코어 결과는 이미 쓰여 있다.
- taskkill이 실패해 kiwoomcli만 살아남으면 정리 뒤에 페이지를 쓸 수 있다. 근본 해결은 `collect_30m.ps1` 46행의 재사용 검사를 '크기 > 0'에서 '검사 통과'로 바꾸는 것이다(이번 범위 밖, 권한 경로).
- 900초는 실측 최장 run(약 12분)에서 정했다. 한 종목의 첫 수집(150일)이 900초를 넘으면 그날은 이름 있는 FAIL이 되고 다음 run이 저장된 페이지부터 이어 받는다.
- 시간 초과 최악 시간: 종목당 900초 + taskkill 60초 + wait 60초 + 삭제 재시도 5초 ≈ 1,025초. 실패 첫 종목에서 run이 멈추므로 한 run에 한 번뿐이다.
- 파이프를 없앴으므로 `collect_30m.ps1`의 화면 출력(SKIP/OK/STOP 줄)은 어디에도 남지 않는다. 지금도 읽지 않았으므로 기록 내용은 같다.
- 새 Popen 호출에 창 숨김 플래그는 넣지 않았다(지시문의 호출 형식 그대로). 예약 작업은 지금도 콘솔 없이 돈다.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| T1 결과 `status FAIL`·`reasons ["BAR_COLLECTION_TIMEOUT:<종목>:900"]` — workspace/outputs/auto-core/<날짜>/result.json·LATEST.json | 예약 InvestmentV2-AutoCore 06:15 KST·제한 60분(`register_auto_core_task.ps1` 25행), 화~토 → `manage-us-stock-strategy/scripts/auto_core.py` daily 수집 반복(collector 기본값 :562, `collect_bars` :317-322)과 StepFailure FAIL 기록(daily의 `except StepFailure` 분기 :659-662 — status FAIL, reasons에 추가, `_finish`로 기록) | 자동 운영 코어 결과 알림 08:50 — `docs/claude/scheduled-prompts/auto-core-alert.txt:37` ② "daily <STATUS> — <T1 REASONS 첫 항목> (비교 <STREAK>/3)", 값은 `docs/claude/scheduled-prompts/auto-core-alert/read.py:17-18`(T1 STATUS·T1 REASONS 첫 두 항목) | 어느 종목이 멈춰서 FAIL인지 이름으로 보임. 같은 날 decide는 HOLD `T1_NOT_OK`라 주문표 없음은 지금과 같음 | 사장실 결과 모음(월~토 09:35·일 10:05 KST, trig_01DakfxnSdXaZHyx3dZriQpE · trig_0134esEM427fZYuUo8QwMtFu — `docs/claude/scheduled-prompts/README.md:28`): `docs/claude/scheduled-prompts/room-digest.txt:2`(예약이 돌았는지·남긴 것을 사장실에서 봄), :12(코어 daily·decide 화~토 06:15·07:45 → workspace/outputs/auto-core/<TODAY>/ 폴더), :22(파일이 없거나 낡으면 "안 돎·늦음"). FAIL 기록이 안 남는 회귀는 새 테스트 5 `manage-us-stock-strategy/tests/test_auto_core_core_timeout.py:375-380`(단언 :363-372 — status FAIL, 이름 있는 이유, UNEXPECTED_ERROR 아님, bars 없음, 노출 검토 0회, result.json·LATEST.json 기록) | 연결 |
| 지운 쓰다 만 페이지(pages/<종목>/*.json) | 같은 run, 시간 초과 때만 — `manage-us-stock-strategy/scripts/auto_core.py:317-322`(호출 전 시각 기록, TimeoutExpired면 `remove_partial_pages` 뒤 StepFailure)와 :273-306(`remove_partial_pages` — 그 호출 뒤 수정된 검사 불통과 파일만 삭제, 1초 간격 재시도) | 다음 run의 `collect_30m.ps1` 46행 '이미 저장됨' 검사 — 지워졌으므로 다시 받음 | 깨진 페이지가 decide `load_symbol`로 계속 읽히는 일 없음 | 새 테스트 4 `manage-us-stock-strategy/tests/test_auto_core_core_timeout.py:253-272`(이 호출의 깨진 페이지만 지움; 재시도 :303-317) | 연결 |

연결표의 행 번호는 fix-1에서 이 작업 트리의 원문을 다시 열어 대조했다(auto_core.py :273-306·:317-322·:562·:659-662, 새 테스트 :253-272·:303-317·:363-372·:375-380, auto-core-alert.txt:37, auto-core-alert/read.py:17-18, room-digest.txt:2·:12·:22, scheduled-prompts/README.md:28). `collect_30m.ps1` 46행과 `register_auto_core_task.ps1` 25행은 이번 수정 대상이 아니어서 처음 보고의 인용 그대로다.
