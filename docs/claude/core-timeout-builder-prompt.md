---
id: core-timeout-builder-prompt
title: 자동 코어 — 30분봉 수집 한 종목이 멈추면 작업 제한(60분) 전에 이름 있는 FAIL로 끝내고, 멈춘 프로세스 트리와 쓰다 만 페이지를 치운다
date: 2026-12-07
class: 권한 경로(auto_core.py) 결함 수정(dev-run class authority — 경로 때문. 의미상 권한·한도·주문 단계·대조 불변식·킬 스위치 불변)
source: docs/claude/code-review-2026-12-06.md 1절 N-1·4절 #1
authority: 권한 표지 4종 줄 변경 없음 · 주문 경로 없음 · 정책·상태 파일 쓰기 없음 · 키움 호출 없음 · 스키마 변경 없음
approval: 사장 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX954TPZG1g3WRMxew26BJ7rY "N-1 + N-2 착수" 2026-12-07 00:30:30 KST(code-review-2026-12-06.md 7절)
weekly_user_touch: 1 (병합 1번: .\tools\dev-merge.ps1 core-timeout -ApproveAuthority — 경로 때문에 붙는 플래그. 다른 dev-run이 돌고 있으면(_lock) 병합하지 않는다)
---

```dev-run
{"task_id": "core-timeout", "class": "authority", "builder_model": "opus", "builder_effort": "high", "max_turns": 70, "builder_timeout_min": 45, "allowed_paths": ["manage-us-stock-strategy/scripts/auto_core.py", "manage-us-stock-strategy/tests/test_auto_core_core_timeout.py", "docs/claude/core-timeout-report.md"], "target_tests": ["test_auto_core*.py"], "commit_message": "fix(auto-core): core 30m collection times out per symbol well inside the 60-minute task limit, kills the collection tree and removes half-written pages; a timeout is a named FAIL"}
```

## 목표

자동 코어 daily(예약 InvestmentV2-AutoCore, 화~토 06:15 KST)는 종목마다 `collect_30m.ps1`을 부른다. 지금은 다음 세 가지가 겹친다.

1. 종목당 시간 제한이 `collect_bars`의 기본값 3600초다(`auto_core.py` 219행). 예약 작업 제한도 60분이다(`register_auto_core_task.ps1` 25행 `LimitMinutes = 60`, 90행 `-ExecutionTimeLimit`). 앞 종목 수집과 계좌 읽기 시간이 더해지므로, 한 종목이 멈추면 Windows가 작업을 먼저 끊는다. 그러면 566행의 FAIL 기록이 남지 않는다(이 파일 주석 "the scheduled run must always leave a FAIL record"가 지켜지지 않음). 08:50 알림은 이유 없이 "daily 결과 없음"만 보인다.
2. `collect_bars`는 `capture_output=True`로 부른다. `collect_30m.ps1` 49행 `cmd /c kiwoomcli …`의 손자 프로세스가 표준 오류 파이프를 쥔 채 멈추면, 시간 초과 뒤 `subprocess.run`이 자식만 죽이고 파이프가 닫히기를 기다리며 멈출 수 있다(Windows에서 run은 kill 뒤 communicate를 다시 부른다). 손자 kiwoomcli는 살아남는다.
3. 시간 초과로 kiwoomcli가 중간에 죽으면, 쓰다 만 페이지 파일이 남을 수 있다. `collect_30m.ps1` 46행은 크기가 0보다 크면 '이미 저장됨'으로 다시 쓴다. 그러면 그 페이지는 다음 날부터 계속 재사용된다.

실제 운행 시간(`workspace/outputs/auto-core/logs/auto-core-daily-*.log` 11/02~12/04 수정 시각 − 이름의 시작 시각): 보통 1~3분이었고, 가장 길었던 날은 11/20의 약 11분 42초(스윙 첫 수집이 있던 날)였다.

고칠 것: 종목당 수집 제한을 작업 제한보다 충분히 짧게 한다. 시간 초과는 이름 있는 FAIL(`BAR_COLLECTION_TIMEOUT:<종목>:<초>`)로 남긴다. 멈춘 프로세스 트리를 끝내고, 그 호출이 쓰다 만 페이지를 지운다.

바꾸지 않는 것:
- 관심 전용 종목의 시간 초과는 지금처럼 격리하지 않고 run 전체 FAIL이다. bar-isolate의 설계 선택이다(`bar-isolate-builder-prompt.md` 33·115행). `ISOLATABLE_REASONS`에 새 접두어를 넣지 않는다.
- 매수 문턱·한도·권한·주문 방식·실행 시각, 스윙 단계의 시간 예산(20분)과 종목당 600초.

## 바꿀 것 — `manage-us-stock-strategy/scripts/auto_core.py`만

1. 상수 `CORE_SYMBOL_TIMEOUT_S = 900`(코어 반복의 종목당 제한)을 더한다. 주석에 근거를 적는다: 작업 제한 60분, 실측 최장 run 약 12분.
2. `daily()`의 `collector` 기본값을 `functools.partial(collect_bars, timeout=CORE_SYMBOL_TIMEOUT_S)`로 바꾼다. 스윙 단계의 `swing_collector` 기본값(473행 부근)과 같은 방식이다.
   - `collect_bars` 자체의 `timeout` 기본값 3600은 바꾸지 않는다. `test_auto_core_swing_bars.py` 398~399행이 `[600, 3600]`을 고정한다.
   - 테스트가 넘기는 `collector`는 그대로 쓰인다.
3. 새 함수 `run_collection(command, *, timeout, popen=subprocess.Popen, killer=subprocess.run, **_ignored)`를 만들고 `collect_bars`의 `runner` 기본값으로 쓴다.
   - `popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)`로 시작한다. 파이프를 쓰지 않는다. 출력은 지금도 읽지 않는다.
   - `wait(timeout)`이 시간 초과면 `killer(["taskkill", "/PID", str(pid), "/T", "/F"], stdin=DEVNULL, stdout=DEVNULL, stderr=DEVNULL, check=False, timeout=60)`를 부른다. 그다음 `wait(60)`을 한 번 더 한다. killer가 예외를 내거나 둘째 `wait(60)`도 시간 초과면 `proc.kill()`을 한 번 부른다(선례 `tools/dev_pipeline/devpipe.py` 252~257행 `kill_tree`). 이 단계들의 예외(TimeoutExpired·OSError)는 모두 삼키고, 원래의 `subprocess.TimeoutExpired`를 다시 올린다.
   - 정상 종료면 `subprocess.CompletedProcess(command, returncode)`를 돌려준다.
   - `taskkill`은 그 PID의 트리만 끝낸다. 이미지 이름(`/IM`)으로 끝내지 않는다. 다른 작업의 kiwoomcli를 건드리면 안 된다.
4. `collect_bars`의 `runner` 호출에서 `capture_output`·`text`·`encoding`·`errors`를 빼고 `check=False, timeout=timeout`만 넘긴다. 테스트의 가짜 runner는 `**kwargs`를 받으므로 그대로 동작해야 한다.
   - `subprocess.TimeoutExpired`를 받으면 아래 5의 정리를 한 뒤 `StepFailure(f"BAR_COLLECTION_TIMEOUT:{symbol}:{timeout}")`를 올린다(`from exc`).
   - 스윙 단계 `_swing_reason`은 StepFailure의 문자열을 그대로 쓰므로, 기록 글자는 지금의 `BAR_COLLECTION_TIMEOUT:<종목>:600`과 같다. `_swing_reason`의 TimeoutExpired 분기는 지우지 않는다(테스트가 가짜 collector로 직접 올림).
5. 시간 초과 정리(새 함수, 예: `remove_partial_pages(pages_root, symbol, since_epoch)`): `collect_bars`가 시작 직전에 `time.time()`을 적어 둔다. 시간 초과 때 `pages_root/<SYMBOL>/` 아래 `*.json` 가운데 수정 시각이 `그 값 - 2`초 이상인 파일만 본다(Python 정밀 시계와 NTFS 수정 시각의 차이 여유).
   - 그 파일이 `collect_30m.ps1` 54~59행과 같은 검사(UTF-8로 읽어 JSON, `return_code == 0`, `result_list`가 비지 않은 list)를 통과하지 못하면 지운다.
   - 검사를 통과한 파일, 시작 전에 있던 파일, 다른 종목 폴더는 건드리지 않는다.
   - 삭제가 OSError(손자 kiwoomcli가 아직 파일 핸들을 쥔 경우 등)면 1초 간격으로 최대 5번 다시 시도한다. 기다리는 함수는 주입(`sleeper=time.sleep`)해 테스트는 가짜로 한다. 끝내 못 지우면 표준 오류에 한 줄 남긴다.
   - 정리 중 예외는 모두 삼킨다. 정리 실패가 FAIL 이유를 바꾸면 안 된다.
6. 모듈 docstring의 실패 설명(15~22행 부근)에 한 문장을 더한다: 코어 수집의 종목당 제한, 시간 초과는 이름 있는 FAIL, 트리 종료와 쓰다 만 페이지 삭제. ASCII.

그 밖은 바꾸지 않는다. `collect_30m.ps1`·`run_auto_core.ps1`·`register_auto_core_task.ps1`·decide·스키마 모두 그대로다.

## 새 테스트 — `manage-us-stock-strategy/tests/test_auto_core_core_timeout.py`

- 기존 fixture가 필요하면 `test_auto_core_bar_isolate.py`처럼 `test_auto_core.DailyTests`를 상속한다. `load_tests`로 이 파일의 테스트만 돌게 한다(상속한 테스트가 두 번 돌지 않게).
- 실제 `powershell.exe`·`taskkill`·kiwoomcli를 부르지 않는다. 모두 가짜 popen·killer·runner로 한다.

1. `daily`의 `collector` 기본값이 `collect_bars`를 `timeout=CORE_SYMBOL_TIMEOUT_S`로 묶은 partial이다. 그리고 `CORE_SYMBOL_TIMEOUT_S * 3 <= 60 * 60`이다. 60은 `register_auto_core_task.ps1`을 텍스트로 읽어 InvestmentV2-AutoCore 줄의 `LimitMinutes = 60`에서 뽑는다(파일이 바뀌면 테스트가 알게).
2. `collect_bars`에 TimeoutExpired를 올리는 가짜 runner를 주면 `StepFailure("BAR_COLLECTION_TIMEOUT:AAA:900")`이 난다(timeout=900을 넘겨서).
3. `run_collection`: 가짜 popen의 `wait`가 첫 번째에 TimeoutExpired를 내면 killer가 `["taskkill", "/PID", "<pid>", "/T", "/F"]`로 한 번 불리고 TimeoutExpired가 다시 올라온다. killer가 OSError를 내면 `proc.kill()`이 한 번 불리고 TimeoutExpired가 올라온다. 정상 종료면 returncode가 그대로 돌아온다. popen에 넘긴 stdin·stdout·stderr가 모두 DEVNULL이다.
4. 쓰다 만 페이지 정리: 임시 pages 폴더에 (a) 시작 전 파일(내용 깨짐), (b) 시작 뒤 깨진 파일, (c) 시작 뒤 정상 파일(return_code 0, result_list 1행), (d) 다른 종목 폴더의 시작 뒤 깨진 파일을 둔다. 수정 시각은 `os.utime`으로 직접 정한다((a)는 시작 −3600초, (b)(c)(d)는 시작 +1초). 시간 초과가 나면 (b)만 지워지고 (a)(c)(d)는 남는다. 삭제가 처음 2번 OSError를 내는 경우(가짜 삭제 함수 또는 patch)에도 3번째에 지워지고, 가짜 sleeper가 2번 불린다.
5. daily에서 보유 종목 AAA의 collector가 `BAR_COLLECTION_TIMEOUT:AAA:900` StepFailure를 내면 status FAIL, reasons에 그 글자가 있고, result.json과 LATEST.json이 쓰인다.
6. daily에서 관심 전용 NEWW(격리 가능 집합을 `test_auto_core_bar_isolate.py`처럼 patch)의 collector가 `BAR_COLLECTION_TIMEOUT:NEWW:900`을 내면 격리되지 않고 FAIL이다(steps에 bars 키가 없다 — `test_auto_core_bar_isolate.py` 82행 `assert_fail`과 같은 단언).

테스트 명령은 `python -m unittest discover -s manage-us-stock-strategy/tests -p "<패턴>"` 형식 그대로만 쓴다. 앞에 환경 변수나 플래그를 붙이지 않는다. 명령에 auto_core.py 글자를 넣지 않는다(`-p "test_auto_core*"` 사용). 전체 테스트는 돌리지 않는다(파이프라인이 돌린다).

## 지켜야 할 것 (어기면 Judge FAIL)

1. diff는 `auto_core.py`, 새 테스트 파일, 보고뿐이다. 기존 테스트 파일은 고치지 않는다. 기존 테스트가 실패하면 고치지 말고 BLOCKED로 보고한다.
2. 권한 표지 4종(주문 권한·수량 권한·실행 수량·킬 스위치) 글자가 들어간 줄을 만들거나 바꾸거나 지우지 않는다. 테스트 표식으로도 쓰지 않는다. 주문 경로 문자열(`/api/us/ordr`, `ust2000x`, `overseas orders`, `kiwoom_order`, `place_order`, `order_submit`, `kt1000x`)을 넣지 않는다(`test_auto_core.py` 1573~1582행 NoOrderPathTests).
3. 실행하지 않는다: 키움·kiwoomcli, `auto_core.py` 자체, `run_auto_core.ps1`, `collect_30m.ps1`, `taskkill`.
4. `auto_core.py`는 git i/lf · 작업 트리 CRLF다. 줄바꿈을 지키고, 보고에 `git diff --ignore-cr-at-eol --stat`을 싣는다. scripts/*.py는 ASCII 전용이다.

## 보고 `docs/claude/core-timeout-report.md`

- 바꾼 줄(파일:줄), 새 테스트 목록과 각 테스트가 무엇을 되돌리면 실패하는지.
- 대상 테스트 결과(Ran 수, 실패 0)와 `git diff --ignore-cr-at-eol --stat`.
- 남은 위험:
  - Task Scheduler가 작업을 끊을 때 자식 Python이 함께 끝나는지는 여전히 모른다. 이번 변경은 그 상황에 닿기 전에 끝내는 쪽이다.
  - 스윙 단계는 코어 결과를 쓴 뒤 최대 약 20분을 더 쓴다. 코어가 이례적으로 길면 스윙 단계가 작업 제한에 걸릴 수 있다. 이때 코어 결과는 이미 쓰여 있다.
  - taskkill이 실패해 kiwoomcli만 살아남으면 정리 뒤에 페이지를 쓸 수 있다. 근본 해결은 `collect_30m.ps1` 46행의 재사용 검사를 '크기 > 0'에서 '검사 통과'로 바꾸는 것이다(이번 범위 밖, 권한 경로).
  - 900초는 실측 최장 run(약 12분)에서 정했다. 한 종목의 첫 수집(150일)이 900초를 넘으면 그날은 이름 있는 FAIL이 되고 다음 run이 저장된 페이지부터 이어 받는다.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| T1 결과 `status FAIL`·`reasons ["BAR_COLLECTION_TIMEOUT:<종목>:900"]` — workspace/outputs/auto-core/<날짜>/result.json·LATEST.json | 예약 InvestmentV2-AutoCore 06:15 KST·제한 60분(`register_auto_core_task.ps1` 25행), 화~토(같은 파일 86행) → `auto_core.py` daily 수집 반복(539~555행, 이번 변경)과 562~565행 StepFailure FAIL 기록(지금 시간 초과는 566~570행 UNEXPECTED_ERROR로 감) | 자동 운영 코어 결과 알림 08:50(`docs/claude/scheduled-prompts/auto-core-alert.txt` 37행 ② "daily <STATUS> — <T1 REASONS 첫 항목>", `auto-core-alert/read.py` 17·18행) | 사장 폰·사장실에 '어느 종목이 멈춰서 FAIL'이 이름으로 보임 → 사장실이 그 종목 수집 원인 확인. 지금은 같은 상황이 ①(36행) "daily 결과 없음(미실행·진행 중)"으로만 보임. 같은 날 decide는 HOLD `T1_NOT_OK`(`auto_core_decide.py` 470행)라 그날 주문표가 없는 것은 지금과 같다 | 알림 예약이 안 돌면 사장실 결과 모음이 실행 기록 없음으로 봄. FAIL 기록이 안 남는 회귀는 새 테스트 5 | 연결 |
| 지운 쓰다 만 페이지(pages/<종목>/*.json) | 같은 run, 시간 초과 때만 | 다음 run의 `collect_30m.ps1` 46행 '이미 저장됨' 검사 — 지워졌으므로 다시 받음 | 깨진 페이지가 decide `load_symbol`로 계속 읽히는 일 없음 | 새 테스트 4 | 연결 |

## Judge 확인 항목

1. diff가 `auto_core.py`, 새 테스트 파일, 보고뿐이다. 기존 테스트·스키마·권한 표지 줄·주문 경로 변경이 없고, 키움 호출과 정책·상태 파일 변경도 없다.
2. 코어 반복의 종목당 제한이 900초이고 작업 제한 60분의 1/3 이하다. 그리고 `collect_bars` 기본 3600과 스윙 600이 그대로다(test_auto_core_swing_bars 398~399행 통과).
3. 시간 초과가 이름 있는 StepFailure로 바뀌고, 보유·관심 종목 모두 run FAIL이며 기록이 남는다. `ISOLATABLE_REASONS`가 바뀌지 않았다.
4. `run_collection`이 파이프를 쓰지 않고, 시간 초과 때 그 PID의 트리만 `taskkill /T /F`로 끝낸다(`/IM` 없음). 정리 예외가 원래 예외를 바꾸지 않는다.
5. 쓰다 만 페이지 정리는 그 종목 폴더에서 호출 시작 뒤 수정됐고 검사를 통과하지 못한 파일만 지운다(테스트 4).
6. 실패 없는 날의 T1 출력이 지금과 같다(기존 test_auto_core*.py 통과).
7. 대상 테스트가 전부 통과한다.
8. G9: 연결표 ②③⑤의 원문 행 대조 — register_auto_core_task.ps1 25·86행, auto_core.py 변경 위치와 562~565·566~570행, auto-core-alert.txt 36·37행, read.py 17·18행, collect_30m.ps1 46·54~59행.
