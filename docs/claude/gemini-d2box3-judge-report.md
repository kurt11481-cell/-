---
id: gemini-d2box3-judge-report
title: "gemini-d2box3 독립 Judge 보고 (읽기 전용)"
date: 2026-12-15
class: "수동 경로 Judge. Builder와 다른 세션. 이 파일 밖은 고치지 않음, 커밋 없음"
source: "docs/claude/gemini-d2box3-judge-prompt.md · gemini-d2box3-builder-prompt.md · gemini-d2box3-proposal-2026-12-15.md (본 저장소, 읽기만)"
---

판정 대상: worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\gemini-d2box3`, 브랜치 `worktree-gemini-d2box3`, HEAD `1bb9494a1e17e3a8e8770768e2268ad82fc73645`(= 기준, `codex/master-recovery-expansion`도 같은 값). 줄 번호는 작업 트리 파일 기준. 이하 A = `manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1`, U = `manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1`, T = `manage-us-stock-strategy/tests/test_gemini_d2_box.py`.

## 항목별 판정

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | 범위 | PASS | `git status --porcelain`: M A·T·`tools/dev_pipeline/authority-paths.txt`, ?? U·`docs/claude/gemini-d2box3-report.md` — 지시문 1절 다섯 개뿐. HEAD = 기준. `git diff --quiet 1bb9494 -- gemini_d2_box.py gemini_worker.py` 변경 없음(모듈 blob `adc14fb3…` 같음). authority-paths는 `+gemini_d2_boxtest_user.ps1` 한 줄(81행, 관리자 판 줄 바로 아래)만 |
| 2 | 관리자 판: 작업 없음·token·kiwoom | PASS | A에 `Register-/Start-ScheduledTask`·`New-ScheduledTaskPrincipal` 없음(남은 작업 지움 1단계 A:210-213·finally A:347-352는 지시문 2-8대로 유지). token = A:255 정확한 파일 하나를 `Test-ReadOne`(1바이트, A:176-186)으로만 확인, 내용 출력·기록 없음. kiwoom 후보 A:273-289: Program Files 두 곳 + `C:\OpenAPI` + `C:\Kiwoom*`, 고르는 법(첫 번째 읽히는 파일) 그대로 |
| 3 | 6b 일괄 로그온 권한 | PASS | A:296-319. 거부 목록 열거(A:309)·`throw 'BATCH_DENIED'`(A:310)가 `Grant`(A:315)보다 앞, 거부면 catch가 `BATCH_DENIED`만 찍고 exit 1(A:345·353), 인자 파일 안 씀. 부여는 `$AccountSid` 하나에만(A:315, 코드상 유일한 `::Grant(` 호출), 다시 열거해 없으면 throw(A:316-317). 그룹·고정 SID는 판정용 묶음에만 쓰이고 부여에 넘어가지 않음. 다른 권한 건드림 없음. C#: `LsaFreeMemory`(A:119)·`LsaClose`(A:125·145)·`FreeHGlobal`(A:124·144) finally에서 해제. `STATUS_NO_MORE_ENTRIES`=빈 목록(A:108). 열거 버퍼를 포인터 배열로 읽는 방식(A:115)은 LSA_ENUMERATION_INFORMATION(포인터 1개 구조체)과 맞음 |
| 4 | 인자 파일 | PASS | A:323-338. 경로 `$BinRoot\boxtest-args.json`(A:30), `UTF8Encoding($false)`=BOM 없음, 키 10개 지시문 그대로, 쓰기 전 기존 파일 지움(A:336), 6b 뒤. 4단계 bin ACL(A:230-236)은 `$Step` 한 줄 외 변경 없음 → 상속 끊음 + Users RX라 Donghan2는 읽기만. PS 5.1에서 한 원소 배열·한글 경로 JSON 왕복이 배열로 남는 것 별도 확인(파일 안 씀) |
| 5 | 사용자 판 | PASS | 계정 끝 `\Donghan2`·비관리자(U:74-75), 인자 파일 고정 경로·schema·접두 3개·`..` 금지·expect_user(U:79-91)가 첫 등록(U:103)보다 앞. S4U 먼저(U:102, 암호 인자 없음·Limited·10분 U:96), 등록 실패 `S4U_REGISTER_FAILED hr=0x…`(U:106)/무결과 `S4U_NO_RESULT LastTaskResult=`(U:110) 뒤 작업 지우고 Interactive 1회(U:116-128, out_dir `-i`). `logon=`(U:132). 결과 7줄(U:133-139)·계정 경계(U:145-156)는 `git show 1bb9494:<A>`의 8·9단계(옛 A:180-202)와 글자 단위로 같은 규칙(필수 라벨만 인자 파일 `required`로). finally 작업 지움(U:164-168). 결과 폴더 밖 쓰기·토큰 열기·`Highest`·관리자 명령 없음 |
| 6 | `FAILED step=… hr=0x…` | PASS | A:346 / U:162, `{0:X8}` 음수 HResult → `80070005` 꼴 확인. 단계 값: A 8개(A:206·219·224·230·239·250·295·322), U 6개(U:70·78·94·117·131·144)가 실제로 바뀜. `AGY_NOT_FOUND`·`BATCH_DENIED`(A), `WRONG_ACCOUNT`·`NO_ARGS`·`BAD_ARGS`(U)는 그 글자만 |
| 7 | 그대로 둘 성질 | PASS | `git diff 1bb9494 -- A`: 관리자 확인·`Assert-SafeRoot`(소유자/접합점)·boxtest 접합점·`cmd /c` git show·`rev-parse`=`hash-object --no-filters`(함수 `Copy-FromMerge` A:164-174로 옮겨 모듈·사용자 스크립트 둘 다 적용)·상속 끊음 그대로. `S-1-15-2-1`은 `$PyDir`에만(A:235, 1건). 두 ps1 ASCII·사장 계정 이름 없음(T33 통과) |
| 8 | 직접 실행 | PASS | 아래 '직접 돌린 출력'. 57건 OK·건너뛰기 없음, T26~T35 10개 클래스 모두 ok. ParseFile 오류 0·0 |
| 9 | 보고서 | PASS | (c) 끝난 뒤 수치(57/2, OK)가 내가 돌린 결과와 같음(빈 줄 빠진 이유 적음). (d) 0·0 같음. `## 연결표` 줄 확인: A:291(6b 주석)·313·318(BATCH_RIGHT)·321·338(인자 파일)·339(NEXT), U:130·132·141~156 모두 실제 줄과 맞음. 본 저장소 수정안 `## 3.`은 30행 — 보고서 `:30`과 맞음 |
| 10 | Builder가 더한 두 가지 | PASS(권고만) | 아래 '더한 것 판정' |

## 더한 것 판정 (지시문 밖)

1. **인자에 큰따옴표·`result_name`에 경로 글자면 `BAD_ARGS`**(U:24, U:86-89): 거부만 늘리는 좁힘이다. 인자 파일은 관리자 판이 실제 파일 경로로 만들고 Windows 파일 이름에는 `"`가 올 수 없어 정상 실행을 막지 않는다. 작업 인자 따옴표 깨짐(인자 끼워 넣기)을 막는다. **위험 없음.**
2. **구성원을 못 읽은 그룹은 묶음에서 건너뜀**(A:300-307): 부여 대상은 여전히 Donghan2 SID 하나뿐이라 권한이 넓어지지 않는다. 놓친 그룹이 거부 목록에 있으면 Windows에서 거부가 이기므로 S4U가 `S4U_NO_RESULT`로 드러나고 Interactive로 측정은 이어진다. 놓친 그룹이 허용 목록에 있으면 Donghan2에 중복 부여될 뿐이다. **보안 약화 없음.** 다만 건너뛴 사실이 출력에 안 남는다 → 권고 R2.

## 권고 (FAIL 사유 아님)

- R1. 관리자 판이 1~6b에서 멈추면(예: `BATCH_DENIED`) 전 실행의 `boxtest-args.json`이 남아 사용자 판이 옛 인자로 돌 수 있다. 1단계에서 인자 파일을 먼저 지우면 깔끔하다. 내용은 관리자만 쓴 파일이라 안전 문제는 아니고, 수정안 3절이 `BATCH_DENIED`면 Donghan2 창을 돌리지 않는다고 정한다.
- R2. 구성원 읽기 실패로 건너뛴 그룹은 `GROUP_UNREAD <이름>` 한 줄을 찍으면 `S4U_NO_RESULT` 원인 찾기가 빨라진다.
- R3. S4U 등록 뒤 `Start-ScheduledTask` 자체가 예외를 내면(U:45) Interactive 재시도 없이 `FAILED step=3-s4u`로 끝난다. 드문 경우이며 줄이 단계를 알려 준다.

## 직접 돌린 출력

```
> python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
Ran 57 tests in 3.668s

OK
> python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*"
Ran 2 tests in 0.021s

OK
> -v 중 26~35: T26AdminTargets · T27AdminRegistersNoTask · T28AdminBatchRight · T29AdminFailedStepAndCopy ·
  T30UserChecksBeforeTask · T31UserS4UFirst · T32UserResultLines · T33AsciiNoOwnerName · T34AuthorityPath ·
  T35MovedExpectations — 모두 ok, skip 없음
> [System.Management.Automation.Language.Parser]::ParseFile (실행 아님)
manage-us-stock-strategy\scripts\register_gemini_d2_boxtest.ps1 errors=0
manage-us-stock-strategy\scripts\gemini_d2_boxtest_user.ps1 errors=0
> A의 $LsaSource만 AST로 떼어 별도 powershell 프로세스에서 Add-Type 컴파일(메서드 호출·LSA 호출 없음)
compile ok; methods: Holders,Grant
```

## 하지 않은 것

두 ps1 실행·LSA 호출·작업 스케줄러·icacls·관리자 명령·agy 실행 없음. 키움 도구·주문 없음. 토큰 파일 내용 읽지 않음. 이 파일 밖 수정·커밋·병합·dev-run 없음.

VERDICT: PASS
