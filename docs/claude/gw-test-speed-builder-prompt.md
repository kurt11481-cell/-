# gw-test-speed — test_gemini_worker.py 가짜 agy의 훅 처리기 대기를 시험에서만 짧게 (시험 시간 줄이기)

부딪히는 결정: 없음(active-decisions.md 'devq-speed'·'gw-test-speed' 검색 0건, 2026-12-09 KST). Gemini 관련 결정(gemini-sub-1202-hookdeny 226행·procrisk 228행)의 **하지 않음**은 그대로 — 실제 작업자 코드·점검 판정·관문은 바꾸지 않는다.
근거: docs/claude/dev-queue-speed-proposal-2026-12-08.md 8절(A0 측정). 필요한 수치는 아래 '확인된 사실'에 모두 옮겼다.
고정 확인: `git grep -n "FAKE_AGY\|hooks.jsonl\|control.json" -- manage-us-stock-strategy/tests tools`에서 test_gemini_worker.py 밖 0건(2026-12-09 00시대 KST) — 이 파일 밖에 가짜 agy를 고정한 시험은 없다.

## 목표 (한 줄)
manage-us-stock-strategy/tests/test_gemini_worker.py 한 파일의 실행 시간을 줄인다. 시험 개수·단언·실제 실행되는 작업자 코드는 그대로 두고, **시험 전용 가짜 agy가 훅 처리기 제한 시간까지 실제로 기다리는 부분만** 짧게 한다.

## 확인된 사실 (2026-12-08 측정, HEAD e1b8112 무렵)
- 이 파일: 628개 1,081초. 가장 느린 60개 합계 700초, 60개 모두 8.3초 이상이며 약 8.4초의 배수(17·25·34초)로 몰린다 → '전체 점검(probe) 한 번'에 약 8.4초 고정 비용.
- 가짜 agy의 run_hooks(test_gemini_worker.py 101~119행 무렵)는 훅 처리기를 실제 프로세스로 띄우고 `proc.communicate(data, timeout=min(float(timeout), 60))`로 처리기 제한까지 기다린다.
- H3 'timeout' 변종은 처리기 제한 H3_FAIL_TIMEOUT_SECONDS = 2(gemini_worker.py 425·547행)에, 20초 잠드는 실제 실패 스크립트(gemini_worker.py 484~486행 HOOK_FAIL_SCRIPT)를 건다. 그래서 그 변종의 도구 단계마다 약 2초를 실제로 기다린다(가설: 8.4초의 대부분).
- Bench의 기본 control은 1032행 무렵 `control = {"mode": mode}`이고 1034행 무렵 control.json으로 쓰인다. 가짜 agy는 54행에서 읽는다.

## 바꿀 내용
1. 먼저 원인을 확인한다: 코드를 읽어 '전체 점검 한 번 ≈ 8.4초'를 만드는 실제 대기가 어디인지 찾는다. 위 가설이 맞으면 2로, 다른 곳이면(예: 다른 실제 timeout·sleep) 그 대기에 같은 방식(시험 전용 control 값으로 대기 상한)을 쓴다. 실제 작업자 코드(gemini_worker.py)를 바꿔야만 줄일 수 있으면 바꾸지 말고 보고에 적고 멈춘다(BLOCKED).
2. 가짜 agy(이 시험 파일 안의 FAKE_AGY 문자열, run_hooks)에 시험 전용 control 키 하나를 더한다(예: `fail_hook_early_cut`, 참/거짓). 키가 참이고 **그 처리기의 제한이 2초 이하일 때만**(H3 timeout 변종, gemini_worker.py 547행) 다음처럼 기다린다: 그 처리기가 job 폴더에 남기는 `pre-<source>.log` 기록 줄(gemini_worker.py 482행, 잠들기 전에 씀)이 생길 때까지 짧게 확인하며 기다리고(최대 원래 제한 2초), 생기면 바로 kill한다. 안 생기면 원래 제한까지 기다린다. 제한이 2초보다 긴 처리기(정상 훅 10초 등, gemini_worker.py 300행)의 대기는 한 글자도 바꾸지 않는다. 키가 없으면 지금과 똑같다.
3. Bench.mode 기본 control(1032행 무렵)에 그 키를 참으로 넣는다. 잘린 뒤의 동작(처리기 kill, hooks.jsonl에 code 기록)은 그대로다.
4. 처리기 제한 '값'을 확인하는 시험(예: 8654행 handler timeout 2, 9240행 상수 고정)과 대기 자체·잘림 동작을 확인하는 시험은 그대로 통과해야 한다. 필요한 시험에서만 키를 빼서 원래 대기를 쓰게 한다.

## 시험
- 대상: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"` (builder-rules.md 6행 글자 그대로). 바꾸기 전 수치는 다시 돌리지 않고 위 측정값(628개 1,081초, 2026-12-08)을 보고에 옮긴다. 바꾼 뒤 1번 돌려 'Ran N tests in X s' 줄을 그대로 붙인다.
- 새 시험 1개 이상: (a) 키가 없을 때 가짜 agy가 처리기 제한까지 기다리는 원래 동작, (b) 키가 있을 때 2초 처리기는 pre 기록 줄이 생긴 뒤 잘리고 kill·hooks.jsonl 기록이 같으며 그 기록 줄이 있음, (c) 키가 있어도 제한 10초 처리기는 끝까지 기다림(정상 처리기 code 0·출력 유지). 시간은 넉넉한 상한으로만 단언한다.
- 시험 개수는 줄이지 않는다(파일별 def test_ 수 감소는 TEST_DEFS_DECREASED로 막힌다). 시험을 다른 파일로 옮기거나 파일을 나누지 않는다.

## 지켜야 할 것
- target_tests에 큰 파일(test_gemini_worker.py)을 적은 것은 이 작업의 목적(그 파일 시간 측정)이라 교훈 D04의 예외다.
- 바꾸는 파일은 allowed_paths 2개뿐. gemini_worker.py·실패 스크립트 바이트·그 sha256·상수 값은 바꾸지 않는다.
- 시험에서 gw 상수(H3_FAIL_TIMEOUT_SECONDS·H3_SETTLE_*·HOOK_TIMEOUT_SECONDS)를 patch하지 않는다. final_sleep 등 다른 대기는 그대로 둔다.
- 실제 격리를 확인하는 시험(낮은 무결성·제한 토큰·ACL·훅 실제 실행·프로세스 트리 종료)을 가짜로 바꾸거나 건너뛰지 않는다. 훅 처리기는 계속 실제 프로세스로 실행된다.
- skip·expectedFailure·시험 끄기 금지. 단언을 느슨하게 바꾸지 않는다(시간 상한 단언을 새로 더하는 것만 허용).
- 보고·주석에 권한 표지 이름을 글자 그대로 쓰지 않는다('권한 표지 줄 변경 없음'처럼 풀어 쓴다). 해시 값을 계산해 보고하라는 요구는 없다.
- 대상 시험 결과와 `git diff --stat`은 직접 돌린 출력 그대로 붙인다. '예상'·'미실행' 문장 금지.

## 보고 docs/claude/gw-test-speed-report.md
1. 찾은 실제 대기 위치(파일:행)와 가설이 맞았는지.
2. 바꾼 곳 요약(가짜 agy 키, Bench 기본값, 키를 뺀 시험 목록과 이유).
3. 바꾸기 전 측정값(628개 1,081초)과 바꾼 뒤 'Ran … in …s' 줄, 시험 개수 비교.
4. git diff --stat 출력.

## 연결표
새 산출 없음(시험 파일·보고 파일만) — 연결표 해당 없음.

## Judge 확인 항목
1. 바뀐 파일이 allowed_paths 2개뿐이고 gemini_worker.py는 바뀌지 않았다.
2. test_gemini_worker.py의 def test_ 수가 줄지 않았고, skip·expectedFailure·단언 완화가 없다.
3. 새 control 키가 없을 때 가짜 agy 동작이 바뀌기 전과 같다(새 시험 (a)가 이를 단언한다).
4. 키가 있을 때도 훅 처리기는 실제 프로세스로 실행되고, 잘린 뒤 kill·hooks.jsonl 기록이 같다(새 시험 (b)).
5. 처리기 제한 값(2초·10초)과 실패 스크립트 바이트를 확인하는 기존 시험이 그대로 있고 통과한다.
6. 보고에 바꾼 뒤 대상 시험 'Ran' 줄이 실제 출력으로 있고, 그 시간이 측정값 1,081초보다 짧다.
7. 실제 격리 확인 시험을 가짜로 바꾸거나 건너뛴 곳이 없다.
8. diff가 FAKE_AGY의 run_hooks, Bench.mode 기본값, 새 시험에만 있고 final_sleep 등 다른 대기는 그대로다.
9. 상한은 제한 2초 이하 처리기에만 적용되고, 시험에서 gw 상수를 patch하지 않는다.
10. 보고·주석의 추가된 줄에 권한 표지 이름이 글자 그대로 없다.

```dev-run
{"task_id": "gw-test-speed", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 150, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/tests/test_gemini_worker.py", "docs/claude/gw-test-speed-report.md"], "target_tests": ["test_gemini_worker.py"], "commit_message": "test(gemini): fake agy caps hook handler waits in tests only (test_gemini_worker run time down, no worker code change)"}
```
