---
id: gemini-d2box4-report
title: "gemini-d2box4 Builder 보고 — 상자 생성 실패(오류 203) 고침과 S4U 실패 사유 출력"
date: 2026-12-15
source: "docs/claude/gemini-d2box4-builder-prompt.md · docs/claude/gemini-d2box4-proposal-2026-12-15.md"
---

## (a) 기준

- 기준 커밋 `fd53151182d7bd42e5b08f19e12c4800c2acba83`(codex/master-recovery-expansion, 시작 때 `git rev-parse`로 일치 확인)
- worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\gemini-d2box4`, 브랜치 `worktree-gemini-d2box4`, HEAD 같은 값. 커밋하지 않음.

## (b) 바뀐 파일

`git diff --ignore-cr-at-eol --stat` (일반 `--stat`도 같음 — 줄 끝 CRLF 유지):

```
 manage-us-stock-strategy/scripts/gemini_d2_box.py  |  18 +++-
 .../scripts/gemini_d2_boxtest_user.ps1             |  34 ++++++-
 .../scripts/register_gemini_d2_boxtest.ps1         |   2 +
 .../tests/test_gemini_d2_box.py                    | 104 ++++++++++++++++++++-
 4 files changed, 147 insertions(+), 11 deletions(-)
```

새 파일: `docs/claude/gemini-d2box4-report.md`(이 문서).

## (c) 시험 (직접 돌린 출력, 끝 3줄)

기준선(고치기 전):

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
Ran 57 tests in 3.770s

OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*"
Ran 2 tests in 0.788s

OK
```

끝난 뒤:

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
Ran 64 tests in 3.646s

OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*"
Ran 2 tests in 0.023s

OK
```

## (d) 실측 (2절 1·3번, 사장 계정 일반 창, Python 3.15.2, 같은 호출 두 번만)

호출: `run_boxed([r"C:\Windows\System32\cmd.exe", "/c", "echo", "ok"], <%TEMP% 아래 새 빈 폴더>, {}, None, job_id="d2box4-probe")`. 폴더는 `check_box_dir` True 확인 뒤 쓰고, 끝나고 지움(두 번 모두 `box_dir_removed True`).

고치기 전:

```
{"status": "START_FAILED", "stage": "create", "win32_error": 203, "profile_mode": "created", "exit_code": null, "stdout": "", "stderr": "", "box_facts": null, "leftover_processes": null, "session_id": 2}
```

고친 뒤:

```
{"status": "OK", "stage": null, "win32_error": null, "profile_mode": "created", "exit_code": 0, "stdout": "ok\r\n", "stderr": "", "box_facts": {"is_appcontainer": 1, "capability_count": 0, "in_job": true, "sid_match": true}, "leftover_processes": 0, "session_id": 2}
```

- 결론: 오류 203은 사장 계정에서도 재현되었고, 시작용 환경값을 넣자 상자가 만들어져 `ok`를 출력했다 → 원인 확인(환경 블록에 시작용 값 없음). Donghan2에서도 같은 원인인지는 병합 뒤 Donghan2 창 재시험으로 확인한다.
- 상자 사실 4개(AppContainer 1·능력 0·Job 안·SID 일치) 모두 맞고 남은 프로세스 0.
- AppContainer 프로필 정리: 실측 뒤 `%LOCALAPPDATA%\Packages\investmentv2.geminid2box*` 폴더 없음, HKCU AppContainer Mappings에 `GeminiD2Box` 이름 없음 → `run_boxed` finally의 `delete_profile`대로 지워짐.
- 실측용 스크립트는 세션 임시 폴더(scratchpad)에만 있고 저장소에 넣지 않음. 임시 `_note()` 출력은 쓰지 않음(203이 풀려 좁힐 필요 없음).

## (e) ParseFile

Windows PowerShell `[System.Management.Automation.Language.Parser]::ParseFile` 구문 검사만(실행 안 함):

- `gemini_d2_boxtest_user.ps1` 오류 0
- `register_gemini_d2_boxtest.ps1` 오류 0

## (f) 고친 내용과 시험 대응

| 번호 | 시험 클래스 | 확인하는 것 |
|---|---|---|
| 36 | `T36LaunchKeysCopied` | parent에 있는 시작용 키 8개가 담기고, `PATH`·`SECRET_X`는 안 담김 |
| 37 | `T37LaunchKeysMissing` | parent에 없는(또는 빈) 시작용 키는 오류 없이 빠짐, SystemRoot 없으면 ValueError |
| 38 | `T38GivenEnvWins` | 주어진 값이 parent보다 우선(대소문자 무시, 중복 키 안 생김) |
| 39 | `T39EnvBlockRule` | 정렬(대소문자 무시)·NUL 끝 규칙 그대로, 기존 기대값 `A=1\0b=2\0\0` |
| 40 | `T40UserS4UFailureText` | `Format-TaskError`(hr·msg·native), `S4U_START_FAILED`, `S4U_NO_RESULT` 16진수, 시작 실패 뒤 작업 지우고 throw 없이 Interactive로 감, `Wait-BoxResult`는 시작하지 않음 |
| 41 | `T41AdminRemovesOldArgs` | 관리자 확인 뒤 1단계 안에서 옛 인자 파일 지움, `2-roots`·`6b`보다 앞 |
| 42 | `T42AsciiNoOwnerNameStill` | 두 ps1 ASCII, 사장 계정 이름 글자 없음 |

동작이 바뀌어 기존 시험의 기대값만 고친 곳(시험 뜻은 그대로):

- `T08EnvOnlyGiven`: 실제 이 프로세스 환경을 parent로 쓰므로, "주어진 키 + 시작용 키만, PATH 없음"으로 바꿈.
- `T15EnvSystemRoot`: parent에 있던 `APPDATA`·`USERPROFILE`이 이제 담김(PATH는 여전히 안 담김).
- `T31UserS4UFirst`: 실패 줄이 `'S4U_REGISTER_FAILED ' + (Format-TaskError $_)`로 바뀌어 그 글자를 찾음(`hr=0x`는 T40이 함수 안에서 확인).

모듈: `gemini_d2_box.py`에 `LAUNCH_ENV_KEYS`(TEMP·TMP·LOCALAPPDATA·APPDATA·USERPROFILE·ComSpec·PATHEXT·windir), `boxed_env`가 주어진 env에 없고 부모에 값이 있을 때만 복사. 필수 2개와 ValueError 규칙, 상자 성질(능력 0·자식 프로세스 제한·핸들 목록 2개·Job·재개 전 사실 확인)은 바꾸지 않음.

사용자 판: `S4U_REGISTER_FAILED hr=0x<8자리> msg=<한 줄> [native=<NativeErrorCode>/<StatusCode>]`, 등록은 됐지만 `Start-ScheduledTask`가 예외면 `S4U_START_FAILED …` 뒤 `Remove-BoxTask` → Interactive, `S4U_NO_RESULT LastTaskResult=<10진> hex=0x<8자리>`. Interactive 쪽 시작 실패는 지금처럼 `FAILED step=3-interactive`. 계정 확인·인자 검사·결과 줄·계정 경계·finally 그대로.

관리자 판: 1단계 끝(관리자·agy·커밋·python 확인 뒤)에 `boxtest-args.json`이 있으면 지움. 7단계의 원래 지우기·쓰기는 그대로.

## (g) 하지 않은 것

커밋·푸시·병합·dev-run·dev-merge·dev-queue·예약·설정 변경 없음. 2절 1·3번 실측 두 번 외에 상자·ps1·LSA·작업 스케줄러·icacls·관리자 명령 실행 없음(ps1은 ParseFile만). agy 실행 없음. 주문·키움 도구 없음. 토큰 파일 열지 않음. Donghan2 읽기 차단(Z6 ACL 스크립트)은 이 Builder 범위 밖. 바꾼 파일은 1절 다섯 개뿐. 전체 시험 묶음은 돌리지 않음(지시문 두 명령만).

## 연결표

| 칸 | 내용 | 원문 | 상태 |
|---|---|---|---|
| 자료 | 상자 시작용 환경값과 사용자 판 S4U 실패 줄 | `manage-us-stock-strategy/scripts/gemini_d2_box.py:85` · `manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1:120`, `:128`, `:133` | 연결 |
| 읽는 점검 | 사용자 판 결과 줄(logon·verdict·계정 경계) | `manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1:156`~`:180` | 연결 |
| 바뀌는 행동 | 본 조각 착수 / 설계 바꾸기 카드 / 켜기 멈춤 | `docs/claude/gemini-d2box4-proposal-2026-12-15.md:26` | 연결 |
| 끊김 알림 | 관리자 창·Donghan2 창 출력 → 실행 스레드가 사장실 보고 | 위 두 ps1 출력 | 연결(1회, 사람 보고) |
