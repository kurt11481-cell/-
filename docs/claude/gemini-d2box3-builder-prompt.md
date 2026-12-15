---
id: gemini-d2box3-builder-prompt
title: "gemini-d2box3 Builder (수동 경로) — 계산 상자 자가 시험을 Donghan2 자기 등록 방식으로"
date: 2026-12-15
class: "authority(권한 일), 수동 경로(CLAUDE.md 152~155행). 사장 승인(19:49 직접 입력) 뒤 Builder → 별도 읽기 전용 Judge → 사장 PowerShell 병합"
source: "docs/claude/gemini-d2box3-proposal-2026-12-15.md · docs/claude/gemini-d2box2-builder-prompt.md · 2026-12-15 19:36 KST 자가 시험 출력"
authority: "키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · 스크립트를 만들기만 하고 실행하지 않음 · gemini_worker.py·gemini_d2_box.py 수정 없음"
---

## 목표 (한 줄)

관리자가 Donghan2 작업을 등록하면 암호가 필요해 막혔다. 관리자 스크립트는 **준비만**(권한·복사·금지 대상·인자 파일·일괄 로그온 권한) 하고, 새 사용자 스크립트를 **Donghan2가 직접** 돌려 자기 S4U 작업을 암호 없이 등록·실행·지운다. 상자 모듈 `gemini_d2_box.py`는 바꾸지 않는다.

```
관리자 창: register_gemini_d2_boxtest.ps1 -MergeCommit <병합> -PythonHome <폴더>
  1 관리자 → 2 루트 → 3 모듈·사용자 스크립트 복사(해시) → 4 bin·py → 5 boxtest → 6 금지 대상
  → 6b 일괄 로그온 권한(확인 / 거부면 멈춤 / 없으면 Donghan2 SID에만 부여 → 다시 확인)
  → 7 인자 파일(bin) → NEXT 줄 출력
  ▼
Donghan2 창: powershell -NoProfile -ExecutionPolicy Bypass -File C:\gemini-d2-bin\app\manage-us-stock-strategy\scripts\gemini_d2_boxtest_user.ps1
  1 계정·비관리자 확인 → 2 인자 파일 읽기·경로 검사 → 3 S4U 자기 작업 등록·시작·대기
  → (등록 실패나 결과 없음이면 그 줄을 찍고 Interactive로 1회 더) → 4 결과 줄 → 5 계정 경계 줄 → finally 작업 지움
```

## 0. 시작

1. `git -C <본 저장소> rev-parse codex/master-recovery-expansion`(작업 브랜치, `main`은 다른 옛 줄기라 보지 않음)이 `1bb9494a1e17e3a8e8770768e2268ad82fc73645`인지 확인(다르면 멈추고 보고). 지금 worktree에서 `git switch -C worktree-gemini-d2box3 1bb9494a1e17e3a8e8770768e2268ad82fc73645`, `git rev-parse HEAD` 확인.
2. 이 지시문·수정안은 커밋 전이다. 본 저장소 `E:\사업\##금동한\코덱스저장소\docs\claude\`에서 **읽기만** 한다.
3. 기준선(Windows python, worktree를 현재 폴더로, 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"` 와 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*"` — 각 끝 3줄을 적는다(두 번째 패턴에 시험이 없으면 그 출력 그대로 적는다).

## 1. 바꿀 파일 (이 밖은 손대지 않는다)

| 파일 | 하는 일 |
|---|---|
| `manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1` | 2절 |
| `manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1` | 새 파일, 3절 |
| `manage-us-stock-strategy/tests/test_gemini_d2_box.py` | 4절(소스 검사 더함, 기존 시험은 바뀐 출력에 맞춰 기대값만) |
| `authority-paths.txt` | 새 사용자 스크립트 경로 한 줄을 기존 `register_gemini_d2_boxtest.ps1` 줄 바로 아래에 더함 |
| `docs/claude/gemini-d2box3-report.md` | 새 보고(5절) |

## 2. 관리자 스크립트 고침

1. **복사(3단계)**: 모듈과 같은 방식(`cmd /c` git show 바이트 그대로 → `rev-parse <병합>:<경로>` = `hash-object --no-filters`)으로 `manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1`도 `$AppDir`에 복사·대조.
2. **token 대상**: `C:\gemini-work\home\.gemini\antigravity-cli\antigravity-oauth-token` 파일 하나를 `Test-ReadOne`으로 확인해 넘긴다(폴더 훑기 아님, 내용은 읽은 1바이트 외 다루지 않음). 없거나 안 읽히면 `ABSENT token`.
3. **kiwoom 후보**: 지금 Program Files 두 곳에 더해 `C:\OpenAPI`, 그리고 `C:\` 바로 아래 이름이 `Kiwoom*`인 폴더. 고르는 법은 그대로(첫 번째 읽히는 파일).
4. **6b 일괄 로그온 권한**(새 단계, 6 뒤 7 앞): `Add-Type` C#로 advapi32 LSA를 부른다(`LsaOpenPolicy`(POLICY_LOOKUP_NAMES|POLICY_CREATE_ACCOUNT|POLICY_VIEW_LOCAL_INFORMATION), `LsaEnumerateAccountsWithUserRight`, `LsaAddAccountRights`, `LsaFreeMemory`, `LsaClose`, `LsaNtStatusToWinError`). `STATUS_NO_MORE_ENTRIES`(0x8000001A)는 빈 목록.
   - 대상 SID 묶음 = Donghan2 SID(`NTAccount` 변환) + `Get-LocalGroup`마다 `Get-LocalGroupMember`에 Donghan2 SID가 있는 그룹 SID + 고정 `S-1-1-0`·`S-1-5-11`·`S-1-5-32-545`·`S-1-5-113`.
   - `SeDenyBatchLogonRight` 목록에 묶음 중 하나라도 있으면 `BATCH_DENIED` 출력, 종료 1(부여 안 함, 인자 파일 안 씀).
   - `SeBatchLogonRight` 목록에 묶음 중 하나라도 있으면 `BATCH_RIGHT=present`.
   - 없으면 **Donghan2 SID 하나에만** `LsaAddAccountRights(SeBatchLogonRight)`, 다시 열거해 Donghan2 SID가 있으면 `BATCH_RIGHT=granted`, 없으면 throw. 그룹·다른 계정에는 주지 않는다. 다른 권한은 건드리지 않는다.
5. **7단계 = 인자 파일**(작업 등록·시작·대기·8·9단계는 이 파일에서 뺀다): `$BinRoot\boxtest-args.json`을 UTF-8(BOM 없음, `[IO.File]::WriteAllText`)으로 쓴다. 키: `schema`="gemini-d2-boxtest-args-1", `merge_commit`, `python`=`$PyExe`, `module`=`$BinCopy`, `out_dir`=`$TestRoot\<yyyyMMdd-HHmmss>`, `agy`, `expect_user`=`Donghan2`, `deny_read`=라벨=경로 목록, `required`=필수 라벨 7개, `result_name`. 쓰기 전 같은 파일이 있으면 지운다. bin ACL 상속으로 Donghan2는 읽기만(4단계 ACL 그대로).
6. 끝 줄: `NEXT: sign in as Donghan2, open PowerShell (not elevated), run:` 다음 줄에 Donghan2 창 명령 한 줄(위 그림 그대로, 경로는 `$AppDir` 값).
7. **실패 단계 표시**: 단계마다 `$Step`(`1-admin`·`2-roots`·`3-copy`·`4-bin`·`5-boxtest`·`6-targets`·`6b-batchright`·`7-args`)을 바꾸고, catch 출력을 `FAILED step=<$Step> hr=0x<8자리> <메시지>`로(`$_.Exception.HResult`). `AGY_NOT_FOUND`·`BATCH_DENIED`는 그 글자만.
8. 1단계의 '남은 작업 지움'은 그대로 둔다(작업 이름 같음). finally는 남은 작업이 있으면 지우는 것 그대로.
9. 그대로 둘 성질: 관리자 확인·소유자/접합점 검사·상속 끊음·`S-1-15-2-1`은 `bin\py`에만·boxtest는 Donghan2 수정·사장 계정 이름 글자 없음·ASCII 파일.

## 3. 새 사용자 스크립트 `gemini_d2_boxtest_user.ps1` (ASCII, 매개변수 없음)

1. 현재 계정 이름 끝이 `\Donghan2`가 아니거나 관리자 그룹 활성(`IsInRole(Administrator)`)이면 `WRONG_ACCOUNT` 출력, 종료 1.
2. `C:\gemini-d2-bin\boxtest-args.json`(고정 경로)을 읽는다. 없으면 `NO_ARGS`. `schema` 확인. `python`·`module`은 `C:\gemini-d2-bin\` 아래, `out_dir`는 `C:\gemini-d2-state\boxtest\` 아래가 아니면 `BAD_ARGS`(대소문자 무시, `..` 금지). `expect_user`가 Donghan2가 아니면 `BAD_ARGS`.
3. 작업 이름 `InvestmentV2-GeminiD2BoxTest`. 남은 같은 이름 작업은 먼저 지운다. 인자는 지금 관리자 판과 같은 꼴(`-I -S <module> --selftest --out <out_dir> --agy <agy> --expect-user Donghan2 --deny-read <라벨=경로...>`, 각각 따옴표), 작업 폴더 `C:\gemini-d2-bin`, `-RunLevel Limited`, 실행 한도 10분, 배터리 설정 그대로.
4. **먼저 S4U**: `New-ScheduledTaskPrincipal -UserId <현재 계정 전체 이름> -LogonType S4U -RunLevel Limited`로 등록(암호 인자 없음)·시작·대기(5초마다, 결과 파일 생기면 끝, 30초 뒤 Running 아니면 끝, 최대 10분). 등록 실패면 `S4U_REGISTER_FAILED hr=0x<8자리>`, 결과 없으면 `S4U_NO_RESULT LastTaskResult=<값>`을 찍고 작업을 지운 뒤 **Interactive로 한 번 더**(`-LogonType Interactive`, out_dir 끝에 `-i`). 결과가 나온 쪽을 `logon=S4U` 또는 `logon=Interactive`로 찍는다. 둘 다 없으면 `NO_RESULT`, 종료 1.
5. 결과 줄: 지금 관리자 판 8단계와 같은 7줄(`verdict=`·`stage=`·`win32_error=`·`unproven=`·`leaked=`·`missing=`·`reasons=`).
6. 계정 경계: 지금 관리자 판 9단계 규칙 그대로(필수 라벨은 인자 파일 `required`).
7. finally: 남은 작업 Stop+Unregister. catch: `FAILED step=<단계> hr=0x<8자리> <메시지>`(단계 `1-account`·`2-args`·`3-s4u`·`3-interactive`·`4-result`·`5-boundary`).
8. 쓰지 않는 것: 암호 인자, `-RunLevel Highest`, 관리자 명령, 결과 폴더 밖 쓰기, 토큰 파일 열기.

## 4. 시험 (가짜만 — 진짜 스케줄러·PowerShell·LSA 실행 없음, 소스 글자 검사)

번호 26~35를 이름에 넣어 더한다.
26. 관리자 판: `antigravity-oauth-token` 정확한 경로가 token 대상, `C:\OpenAPI`·`Kiwoom*` 후보.
27. 관리자 판: `Register-ScheduledTask`·`Start-ScheduledTask`·`New-ScheduledTaskPrincipal` 글자 없음, `boxtest-args.json` 쓰기가 6b 뒤.
28. 관리자 판: `SeDenyBatchLogonRight` 확인이 `LsaAddAccountRights`보다 앞, `BATCH_DENIED`·`BATCH_RIGHT=present`·`BATCH_RIGHT=granted` 글자, 부여 대상이 Donghan2 SID 변수 하나(`S-1-5-32-545` 등 그룹 SID를 `LsaAddAccountRights`에 넘기지 않음), `secedit /configure`·`ntrights` 글자 없음.
29. 관리자 판: `FAILED step=`·`hr=0x`와 단계 이름 8개, 사용자 스크립트 복사·해시 대조.
30. 사용자 판: `WRONG_ACCOUNT`·`NO_ARGS`·`BAD_ARGS` 검사가 등록보다 앞, 경로 접두 검사 3개.
31. 사용자 판: S4U 등록이 Interactive보다 앞, `-Password` 글자 없음, `Highest` 글자 없음, `Limited` 있음.
32. 사용자 판: 결과 7줄·`ACCOUNT_BOUNDARY: HOLDS/BROKEN/UNMEASURED`·`logon=` 글자, finally Unregister.
33. 두 파일 모두 ASCII 바이트만, 사장 계정 이름 글자 없음.
34. `authority-paths.txt`에 새 경로 줄이 정확히 하나.
35. 기존 시험 중 관리자 판 작업 등록을 기대하던 것은 사용자 판을 보도록 기대값만 옮긴다(옮긴 시험 이름을 보고서에 적음).
- 돌리는 명령(글자 그대로): 0절 3번 두 줄.

## 5. 보고 `docs/claude/gemini-d2box3-report.md`

(a) 기준 커밋·브랜치·`rev-parse codex/master-recovery-expansion` 값 (b) `git diff --ignore-cr-at-eol --stat`과 새 파일 목록(직접 돌린 출력) (c) 0절 3번 기준선과 끝난 뒤 같은 두 명령의 끝 3줄 — 직접 돌린 출력, '예상'·'미실행' 문장 금지 (d) PowerShell 구문 검사: `[System.Management.Automation.Language.Parser]::ParseFile(<경로>, [ref]$null, [ref]$errors)` 두 파일 각각 오류 수(실행 아님, 구문만) (e) 시험 26~35 대응표 (f) 하지 않은 것 (g) `## 연결표`(맨 끝, 파일:행): 자료 = 관리자 판 6b·7 줄과 사용자 판 결과 줄, 읽는 점검 = 사용자 판 5·6단계 줄, 바뀌는 행동 = `docs/claude/gemini-d2box3-proposal-2026-12-15.md:<'## 3.' 줄>`(본 저장소 그 파일에서 줄 번호를 읽어 적음), 끊김 알림 = 두 창 출력 → 실행 스레드가 사장실 보고. 해시 값은 쓰지 않는다.

## 6. 지켜야 할 것

커밋·푸시·병합·dev-run·dev-merge·dev-queue·예약·설정 변경 없음. 두 ps1·LSA·작업 스케줄러·icacls·관리자 명령 실행 없음(ParseFile 구문 검사만). agy 실행 없음. 주문·키움 도구 없음. 토큰 파일 내용을 읽지 않는다(경로 글자만). 바꾸는 파일은 1절 다섯 개뿐. 막히면 고치지 말고 멈추고 보고.
