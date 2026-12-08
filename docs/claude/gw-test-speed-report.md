# gw-test-speed Builder 보고 (2026-12-09 KST)

지시문: docs/claude/gw-test-speed-builder-prompt.md. 바꾼 파일: manage-us-stock-strategy/tests/test_gemini_worker.py, 이 보고 파일. gemini_worker.py·실패 스크립트 바이트·상수는 바꾸지 않았다.

## 1. 찾은 실제 대기 위치와 가설

- 대기 자리: 가짜 agy `run_hooks`의 `proc.communicate(data, timeout=min(float(timeout), 60))` (바꾸기 전 test_gemini_worker.py 114행, 지금 155행 `mark is None` 갈래에 그대로).
- 그 대기를 실제로 채우는 처리기: H3 timeout 변종의 PreToolUse 처리기. 제한 2초(gemini_worker.py 547행 `H3_FAIL_TIMEOUT_SECONDS if variant == "timeout"`, 상수 425행), 스크립트는 pre 줄을 먼저 쓰고(482행) 20초 잠든다(485~486행).
- 한 번의 전체 점검에서: H3는 통제 호출 뒤 다섯 변종을 한 번씩 돌린다(gemini_worker.py 6758~6765행; 다시 부르는 것은 NO_ATTEMPT일 때만, 6750~6755행). timeout 변종 호출에서 가짜 agy는 도구 단계 1개(blocked_step index 1)마다 PreToolUse를 돌리고, 처리기는 home·job 두 곳(가짜의 hook_places 기본값)이라 2초 대기가 **차례로 두 번** = 약 4초.
- 가설 판정: **부분적으로 맞음.** 2초 처리기 대기는 전체 점검 한 번에 약 4초(8.4초의 절반 정도)이고, 나머지는 고정 대기가 아니라 호출마다 실제 프로세스를 띄우는 비용(가짜 agy, SessionStart·PreInvocation·PreToolUse 처리기, taskkill)으로 보인다(코드 읽기 근거, 시험 하나씩 따로 잰 값은 없음 — builder-rules 6행의 시험 명령 형식만 썼다). 점검 경로의 다른 실제 대기는 가짜로 이미 막혀 있다: H3 안정 대기는 Bench의 가짜 시계·sleep(test_gemini_worker.py 1059행 `fake_sleep`, gemini_worker.py 6602~6611행 `cfg.monotonic`·`cfg.sleep`), L1H·L2·L2K·L2P는 FakeLow·FakeCredApi. 그래서 작업자 코드를 바꿔야만 줄일 수 있는 대기는 없었고 BLOCKED 아님.

## 2. 바꾼 곳

- 가짜 agy(FAKE_AGY 문자열, test_gemini_worker.py 103~165행):
  - `pre_line_count`, `cut_mark`, `wait_cut` 추가. 시험 전용 control 키 `fail_hook_early_cut`이 **참(True)이고 그 처리기의 제한이 2초 이하일 때만** `cut_mark`가 (`<명령 마지막 부분 폴더>/.hooklog/pre-<명령 끝에서 두 번째 부분>.log`, 시작 전 줄 수)를 돌려준다. 처리기를 띄우기 **전에** 줄 수를 센다.
  - `wait_cut`: 0.05초 간격으로 communicate를 짧게 기다리며, 새 pre 줄이 생기면 그 자리에서 TimeoutExpired를 다시 던진다 → 기존 except 갈래가 그대로 kill·communicate·hooks.jsonl 기록을 한다. 새 줄이 안 생기면 원래 제한(2초)까지 기다린 뒤 같은 갈래로 간다. 처리기가 스스로 끝나면 그 출력을 그대로 돌려준다.
  - 키가 없거나 거짓이면, 또는 제한이 2초보다 긴 처리기(정상 훅 10초 등)는 `mark is None` → 원래 `proc.communicate(data, timeout=min(float(timeout), 60))` 한 줄 그대로. 처리기는 모든 경우 실제 프로세스(Popen)로 실행된다.
- Bench.mode 기본 control(1071~1072행): `{"mode": mode, "fail_hook_early_cut": True}` (옛 값 `{"mode": mode}`). extra로 덮어쓸 수 있다.
- 파일 머리 `import time` 한 줄 추가(새 시험의 시간 측정용).
- 새 시험 클래스 `FakeAgyHookWaitTests`(8700행~, 시험 3개). 처리기는 작업자 바이트로 쓴 실제 스크립트(HOOK_FAIL_SCRIPT_BYTES, HOOK_SCRIPT_BYTES)와 hooks 파일(gw.h3_hooks_bytes / gw.hooks_bytes의 PreToolUse 부분 그대로)을 쓰고, 가짜 agy를 직접 띄워 PreToolUse 한 번(pre_extra 1)을 돌린다.
  - (a) `test_without_key_the_fake_waits_the_handler_limit`: 키 없음 → 두 2초 처리기가 kill되고(code 0 아님, stdout 빈 값), pre 줄 각 1개, 걸린 시간 ≥ 두 제한 합(4초 − 0.05초)·< 60초. 하한은 communicate 제한 자체에서 나오는 값이라 부하에 흔들리지 않는다(지시문 '넉넉한 상한' 외에 이 하한 하나를 더했다 — 원래 동작 '제한까지 기다림'을 직접 단언하려고).
  - (b) `test_with_key_a_2s_handler_is_cut_after_its_pre_line`: 같은 구성으로 키 없음 1회·키 참 1회를 돌려 hooks.jsonl PreToolUse 행이 **같음**(assertEqual), kill·pre 줄 각 1개, 키 참 실행은 < 4초(두 제한 합; 키 없을 때는 이보다 짧을 수 없음).
  - (c) `test_with_key_a_10s_handler_is_waited_to_its_end`: 키 참, 제한 10초 처리기 = 작업자 deny 훅(home·job) + 시험용 느린 처리기(pre 줄을 먼저 쓰고 2.5초 잠든 뒤 출력). 세 처리기 모두 code 0, deny 출력·`slow-done` 출력 유지, 느린 처리기의 pre 줄도 있음(줄이 생겨도 잘리지 않음), < 20초.
- 키를 뺀 기존 시험: **없음.** 처리기 제한 값(test_h3_hooks_bytes의 timeout 2 / HOOK_TIMEOUT_SECONDS 단언, 상수 고정 시험)은 가짜의 대기와 무관하고, 잘린 뒤의 기록(kill code, 빈 stdout, pre 줄)이 원래와 같아 H3 판정 시험들도 그대로 통과했다.
- 바꾸지 않은 것: final_sleep 등 다른 대기, gw 상수(patch 없음), 격리 확인 시험, 시험 개수(줄지 않음), skip·expectedFailure 없음, 기존 단언 변경 없음. 권한 표지 줄 변경 없음.
- 같은 Bench를 쓰는 test_gemini_hk3a5.py·test_gemini_hk3b1b.py·test_gemini_hk3b2.py도 새 기본값을 받는다(파일은 안 바꿈). 확인 실행: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3*.py"` → `Ran 86 tests in 21.496s` / `OK`.

## 3. 시간

- 바꾸기 전(2026-12-08 측정, 지시문 옮김): 628개 1,081초.
- 바꾼 뒤(2026-12-09, `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"`, 출력 그대로):

```
Ran 631 tests in 865.621s
OK
```

- 시험 개수 628 → 631(새 시험 3개). 약 215초(약 20%) 줄었다. 남은 시간의 대부분은 실제 프로세스 띄우기 비용이라 이 작업 범위(가짜의 2초 처리기 대기만)로는 더 줄지 않는다.
- (같은 명령을 한 번 더 돌린 것은 첫 실행 출력에서 꼬리 40줄만 남겨 'Ran' 줄이 잘렸기 때문이다. 첫 실행도 종료 코드 0.)

## 4. git diff --stat

```
 .../tests/test_gemini_worker.py                    | 168 ++++++++++++++++++++-
 1 file changed, 163 insertions(+), 5 deletions(-)
```

(이 보고 파일은 새 파일이라 위 stat에 나오지 않는다. 줄바꿈: `git ls-files --eol` → `w/crlf` 유지.)
