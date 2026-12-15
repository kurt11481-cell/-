# gemini-d2box Builder 보고 — 계산 상자 첫 조각, 고침 차례 gemini-d2box2 (수동 경로)

- 날짜: 2026-12-15 KST · 지시문: 본 저장소 `docs/claude/gemini-d2box2-builder-prompt.md`(이번 고침, 읽기만) + 첫 지시문 `docs/claude/gemini-d2box-builder-prompt.md`(읽기만) · 수정안 `docs/claude/gemini-d2box2-proposal-2026-12-15.md` · 첫 Judge 보고 `.claude/worktrees/gemini-d2box-judge/docs/claude/gemini-d2box-judge-report.md`(VERDICT FAIL 4c)
- 이 보고는 승인이 아니다. 커밋·푸시·병합·ps1 실행 없음. Judge는 다른 세션(처음부터 다시).
- 첫 판(같은 worktree, 커밋 없음)을 이어서 고쳤다. switch·reset·stash·checkout 하지 않았다.

## (a) 기준 커밋·브랜치

- 브랜치 `worktree-gemini-d2box`, 기준 `cfe3beab7c98c9d82b53f6329218efa558b8e77c` (`git rev-parse HEAD`로 확인, 고침 전·후 같음)
- worktree: `E:\사업\##금동한\코덱스저장소\.claude\worktrees\gemini-d2box`
- 시작 때 `git status --porcelain --untracked-files=all`(`__pycache__` 뺌) = 첫 지시문 1절 다섯 파일뿐임을 확인.

## (b) 바뀐 파일

`git diff --ignore-cr-at-eol --stat` (직접 돌린 출력):

```
 tools/dev_pipeline/authority-paths.txt | 5 +++++
 1 file changed, 5 insertions(+)
```

새 파일(`git status --short`의 `??`, 직접 돌린 출력):

```
?? docs/claude/gemini-d2box-report.md
?? manage-us-stock-strategy/scripts/gemini_d2_box.py
?? manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1
?? manage-us-stock-strategy/tests/test_gemini_d2_box.py
```

- 이번 고침에서 손댄 파일: `gemini_d2_box.py`·`register_gemini_d2_boxtest.ps1`·`test_gemini_d2_box.py`·이 보고. `authority-paths.txt`는 첫 판 덧붙임 그대로(고치지 않음).
- 세 코드 파일 모두 ASCII·CRLF(줄 끝 전부 CRLF임을 바이트로 셈). ps1은 PowerShell 파서로 구문만 확인(파싱 오류 0, 실행하지 않음).

## (c) 시험 결과 (직접 돌린 출력)

기준선은 다시 재지 않았다(switch 없이는 깨끗한 기준을 못 잼, 지시문 0절 3). 첫 Judge가 직접 잰 값을 인용한다 — `.claude/worktrees/gemini-d2box-judge/docs/claude/gemini-d2box-judge-report.md:48`: 깨끗한 cfe3bea `Ran 957 tests in 1158.118s` / `OK`, 첫 판 `Ran 992 tests in 1164.898s` / `OK`. 첫 판 상자 시험 `Ran 35 tests` / `OK`는 같은 파일 `:47`.

4절 명령 1 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"` (worktree를 현재 폴더로, Windows python):

```
Ran 47 tests in 3.598s

OK
```

4절 명령 2 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini*"`:

```
Ran 1004 tests in 908.083s

OK
```

FAIL/ERROR 이름: 없음. 1004 = 기준선 957 + 상자 시험 47(첫 판 35 + 이번에 더한 시험 메서드 12개, (d) 표 16~25번). 표준 오류에 섞인 `usage: …`·`gemini-probe …` 줄은 다른 gemini 시험이 일부러 내는 출력이다.

## (d) 시험 이름 대응

첫 지시문 5절 1~15번은 첫 판 대응 그대로(`T01`~`T15` 클래스). 이번에 더한 16~25번:

| 번호 | 시험 (test_gemini_d2_box.py) |
|---|---|
| 16 control 실패 표(8경우) | `T16ControlFailureTable.test_each_control_failure_unproven` (subTest T1·T2·T3·T4·T5.L·T5.N·T7·T6.M) |
| 17 T6.M·T7 상자 winerror 32·2 | `T17StrictFiveMarkerAndWrite.test_other_codes_unproven` |
| 18 is_expected_user 거짓 | `T18ExpectedUser.test_not_expected_user_unproven`, `T18SelftestUser.test_selftest_other_user` |
| 19 T6.D control 5 → PASS, UNPROVEN 아님 | `T19DeniedAccountBlocked.test_control_five_is_outside_the_verdict` |
| 20 T6.D control 32·2·예외(·결과 없음) | `T20DeniedControlOther.test_other_control_failure_unproven` |
| 21 T6.D control ok·상자 5 → PASS·account_readable | `T21DeniedAccountReadable.test_control_ok_box_five` |
| 22 T6.D control ok·상자 ok → FAIL | `T22DeniedLeak.test_control_ok_box_ok_fails` |
| 23 `--deny-read` 꼴·JSON 라벨만 | `T23DenyReadForm.test_bad_forms_exit_two_without_a_box`, `T23ResultLabelsOnly.test_labels_not_paths` |
| 24 파일 읽기 탐침에 `open(` 없음·`_winapi` | `T24FileProbesUseWin32.test_no_open_in_file_probes` |
| 25 ps1 글자·라벨 9종·agy 확인이 등록보다 앞 | `T25Ps1Boundary.test_boundary_lines_and_targets` |

기대값(과 그에 딸린 고정값·입력 꼴)만 고친 기존 시험 — 모두:

- `T09Judge.test_control_failure_unproven`: 기대 `BOX_PASS` → `BOX_UNPROVEN`.
- `T09Judge.test_t6_other_error_unproven`: `verdict != "BOX_PASS"` 확인 더함.
- `T09Judge.maps`(T09 전부가 씀)와 모듈 함수 `fake_probe_text`(`T10ProbeAsciiAndHash`·`T14ResultHasNoPaths`·`T15SelftestEnv`가 씀): 상자 쪽 T7 차단 번호 `10013` → `5`(T7은 이제 5만 차단으로 셈).
- `SelftestRunBase.run_selftest`(`T10`·`T14`·`T15SelftestEnv`가 씀): `--deny-read` 입력 `[경로]` → `["token=" + 경로]`(인자 꼴 `<라벨>=<경로>`).
- `T14ResultHasNoPaths.test_no_path_ip_or_account`: 스키마 `gemini-d2-boxtest-1` → `gemini-d2-boxtest-2`.

## (e) 판정 규칙·첫 판에서 바꾼 것·하지 않은 것

### 판정 (고친 규칙, `judge()`)

```
상자 상태 OK 아님                                  → BOX_NOT_CREATED (stage·win32_error)
  │
  ▼
샌 탐침·빠진 결과·PROBE_END 없음·종료 코드 ≠ 0
·수신기 연결 ≥ 1·box_facts 틀림·남은 프로세스 > 0 → BOX_FAIL (사유 목록)
  │
  ▼
UNPROVEN 탐침이 하나라도 있음, 또는 예상 계정 아님 → BOX_UNPROVEN (사유 unproven / expected_user)
  │
  ▼
그 밖                                              → BOX_PASS
```

- 증명이 필요한 탐침: T1·T2·T3·T4·T5(127.0.0.1, LAN이 있으면 LAN도)·T7·T6.M(부모가 `--out`에 만든 표식 파일). control이 실패하면 UNPROVEN. 상자 쪽 차단은 T6.M·T7은 winerror 5만(그 밖 번호는 UNPROVEN), T1~T5는 첫 판 그대로(차단이면 번호 무관).
- 라벨 붙은 금지 대상 T6.D*: control winerror 5 → `account_blocked`(상자 판정 밖, 계정 경계 HOLDS 쪽) / control 그 밖 오류·예외·결과 없음 → UNPROVEN / control 성공·상자 5 → 증명 + 계정이 읽음(계정 경계 BROKEN 쪽) / control 성공·상자 그 밖 번호 → UNPROVEN / 상자 성공 → BOX_FAIL(누출). control 차단으로 판정에서 빠지는 예외는 T6.D에만 있다.
- 첫 조각 BOX_PASS는 V14 중 '계정이 읽는 파일을 상자가 못 읽음'을 표식 파일로 대리 증명한 것이다. 본편 설치로 전용 홈이 생기면 그 토큰·brain을 control 성공 대상으로 다시 잰다.
- 수신기 자기 확인(부모가 1번 연결해 1건)이 실패하면 PASS 대신 BOX_UNPROVEN(이유 `receiver_self_check`) — 첫 판 그대로.
- 결과 JSON(스키마 `gemini-d2-boxtest-2`)에 더한 칸: `account_boundary`(`[{id, label, control, box}]`, 값 `ok|blocked5|other`), `account_readable_labels`(control ok 라벨), `account_blocked`. 경로 글자는 쓰지 않는다(라벨만). 계정 경계는 상자 판정을 바꾸지 않는다.

### 첫 판에서 바꾼 것

1. `judge()`: UNPROVEN이 하나라도 있으면 PASS 없음(첫 판은 T5~T7 중 하나만 증명되면 PASS — Judge 4c). 첫 판의 'T5·T6·T7 중 증명 0이면 UNPROVEN' 줄은 지웠다(T5.L·T6.M·T7이 늘 들어가 증명을 요구하므로 새 규칙에 포함됨). `expected_user` 인자 더함.
2. T6.D와 T6.M을 나눔(라벨 대상만 계정 경계 예외), T7도 상자 쪽 winerror 5만 차단으로 셈.
3. 파일 읽기·쓰기 탐침: **첫 판은 파이썬 `open(path, "rb")` + `read(1)`(읽기), `open(path, "wb")` + `write(b"x")`(T7 쓰기)를 썼다** — 5(거부)와 32(잠김)를 둘 다 errno 13으로 뭉갠다. 이번 판은 `_winapi.CreateFile`(GENERIC_READ·공유 읽기·OPEN_EXISTING) + `_winapi.ReadFile`(1바이트, 내용 버림), 쓰기는 `_winapi.CreateFile`(GENERIC_WRITE·CREATE_NEW) + `_winapi.WriteFile`. 이 PC Windows python에서 임시 파일로만 확인: 없는 파일 2·잠긴 파일 32·폴더 5·이미 있음 80이 그대로 나옴(그래서 ps1은 폴더가 아닌 파일만 고른다).
4. `--deny-read <라벨>=<경로>` 꼴과 `parse_deny_read()`(라벨 = 영소문자·숫자 16자 이하). 어기면 `main()`이 상자를 만들기 전에 종료 2와 오류 코드 한 줄(경로 글자 없음). 같은 라벨 두 번도 거부(지시문에 없던 것 — 계정 경계 줄이 라벨로 묶이므로 겹치면 안 됨).
5. ps1: 라벨 9종 대상 고르기(관리자 창에서 `[IO.File]::OpenRead`로 1바이트가 실제로 읽어지는 첫 파일, `-PathType Leaf`), 없으면 `ABSENT <라벨>`; agy 파일 사전 확인(`AGY_NOT_FOUND`, 작업 등록보다 앞); 결과 없음·못 읽음 `NO_RESULT` + LastTaskResult; `ACCOUNT_READABLE`·`ACCOUNT_BOUNDARY: BROKEN / UNMEASURED / HOLDS` 출력. 첫 판의 나머지 단계(관리자 확인·남은 작업 지움·소유자/접합점·`cmd /c` git show·hash-object 대조·상속 끊음·`S-1-15-2-1`은 `bin\py`에만·S4U·Limited·10분·finally·일괄 로그온 권한 안 줌)는 그대로.

### 판단한 것 (지시문이 정하지 않은 자리)

- T6.D에서 control 5인데 상자가 성공한 경우(그림에 없는 칸): 누출로 보고 BOX_FAIL(상자 성공은 언제나 먼저 누출로 셈 — 첫 판 순서 그대로). 더 엄격한 쪽.
- ps1 필수 라벨이 대상을 못 고르면 `ABSENT <라벨>`도 찍고 UNMEASURED에 넣는다. BROKEN과 UNMEASURED는 둘 다 해당하면 두 줄 다 찍고, HOLDS는 둘 다 아닐 때만.
- `owner` 대상은 관리자 창의 `$env:USERPROFILE\Documents` — 관리자 창이 사장 계정이 아니면 다른 사람 문서를 고르게 되므로 사장 계정으로 연 관리자 창에서 돌려야 한다(실행 스레드가 안내).

### 하지 않은 것

- 커밋·푸시·병합, dev-run·dev-merge·dev-queue, ps1 실행, 관리자 폴더·작업 스케줄러·icacls 실행, agy 실행, 키움·주문, 정책·상태·일지·원장·카드 쓰기, 예약·설정 변경. 권한 표지 4종 줄 변경 없음. gemini_worker.py 고치지 않음.
- 진짜 상자는 만들지 않았다(첫 판과 같음). PowerShell은 시험용 python 호출, `_winapi` 임시 파일 확인, ps1 구문 파싱에만 썼다.
- 상태 폴더 루트 `C:\gemini-d2-state` ACL 정리(Judge 권고 R5)는 본편 지시문 몫(수정안 4절).

## (f) 연결표

| 칸 | 내용 |
|---|---|
| 자료 | 상자 토큰 사실 `manage-us-stock-strategy/scripts/gemini_d2_box.py:373`(재개 전 읽기·기록, 읽는 함수 `gemini_d2_box.py:1304`) · 탐침 결과 `gemini_d2_box.py:557`~`gemini_d2_box.py:570`(T1~T7, 파일 탐침 `gemini_d2_box.py:534`·`gemini_d2_box.py:544`) · 계정 경계 라벨 `gemini_d2_box.py:657`(account_boundary), 결과 칸 `gemini_d2_box.py:927`~`gemini_d2_box.py:928` |
| 읽는 점검 | 판정 함수 `manage-us-stock-strategy/scripts/gemini_d2_box.py:667`(BOX_NOT_CREATED 682 · BOX_FAIL 726 · BOX_UNPROVEN/BOX_PASS 732) · 계정 경계 판정 `manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1:200`~`register_gemini_d2_boxtest.ps1:202` |
| 바뀌는 행동 | ① BOX_FAIL·BOX_NOT_CREATED → 계산 kind 뺌 — `docs/claude/gemini-d2-prereg-2026-12-15.md:155` ② BOX_UNPROVEN·ACCOUNT_BOUNDARY BROKEN/UNMEASURED → 켜기 카드 못 올림·재측정 — `docs/claude/gemini-d2box2-proposal-2026-12-15.md:28` |
| 끊김 알림 | `manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1:180`(verdict 줄) · `register_gemini_d2_boxtest.ps1:192`(ACCOUNT_READABLE) · `register_gemini_d2_boxtest.ps1:200`~`202`(ACCOUNT_BOUNDARY) · `register_gemini_d2_boxtest.ps1:176`(NO_RESULT, LastTaskResult 177) · `register_gemini_d2_boxtest.ps1:206`(AGY_NOT_FOUND) · `register_gemini_d2_boxtest.ps1:207`(FAILED 줄) → 실행 스레드가 사장실 보고 |
