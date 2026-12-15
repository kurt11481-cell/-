---
id: gemini-d2box3-report
title: "gemini-d2box3 Builder 보고 — 계산 상자 자가 시험을 Donghan2 자기 등록 방식으로"
date: 2026-12-15
class: "authority(권한 일), 수동 경로. Builder 결과. 승인·병합 아님"
source: "docs/claude/gemini-d2box3-builder-prompt.md · docs/claude/gemini-d2box3-proposal-2026-12-15.md"
---

## (a) 기준

- worktree: `E:\사업\##금동한\코덱스저장소\.claude\worktrees\gemini-d2box3`
- 브랜치: `worktree-gemini-d2box3`, 기준 커밋 `1bb9494a1e17e3a8e8770768e2268ad82fc73645`
- `git rev-parse codex/master-recovery-expansion` = `1bb9494a1e17e3a8e8770768e2268ad82fc73645` (지시문 0절 값과 같음)
- 커밋하지 않음.

## (b) 바뀐 파일 (직접 돌린 출력)

`git diff --ignore-cr-at-eol --stat`:

```
 .../scripts/register_gemini_d2_boxtest.ps1         | 299 +++++++++++++++------
 .../tests/test_gemini_d2_box.py                    | 174 +++++++++++-
 tools/dev_pipeline/authority-paths.txt             |   1 +
 3 files changed, 386 insertions(+), 88 deletions(-)
```

새 파일: `manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1`, `docs/claude/gemini-d2box3-report.md`(이 문서).
줄 끝: 두 ps1·시험·authority-paths 모두 기존처럼 CRLF, ps1 두 개는 ASCII 바이트만.

## (c) 시험 (직접 돌린 출력, 끝 3줄)

기준선(고치기 전):

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
Ran 47 tests in 3.644s

OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*"
Ran 2 tests in 1.130s

OK
```

끝난 뒤:

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
Ran 57 tests in 3.646s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*"
Ran 2 tests in 0.022s
OK
```

(끝난 뒤 출력은 PowerShell `Select -Last 3`로 받아 빈 줄이 빠짐.)

## (d) PowerShell 구문 검사 (ParseFile, 실행 아님)

| 파일 | 오류 수 |
|---|---|
| manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1 | 0 |
| manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1 | 0 |

덧붙임: 관리자 판에 든 C# 원문(`GeminiD2Lsa`)만 떼어 별도 Windows PowerShell 5.1 프로세스에서 `Add-Type`으로 **컴파일만** 했다(메서드 호출 없음, LSA 호출 없음). 컴파일 성공, 공개 메서드 `Holders`·`Grant`. 사장 실행 때 6b에서 컴파일 오류로 멈추는 일을 막으려는 확인이다.

## (e) 시험 26~35 대응표

| 번호 | 시험(클래스) | 확인하는 것 |
|---|---|---|
| 26 | T26AdminTargets | token = `antigravity-oauth-token` 정확한 파일(`Test-ReadOne`), `C:\OpenAPI`·`C:\Kiwoom*`·Program Files 후보 |
| 27 | T27AdminRegistersNoTask | 관리자 판에 `Register-/Start-ScheduledTask`·`New-ScheduledTaskPrincipal` 없음, `boxtest-args.json` 쓰기가 6b 뒤, 키 10개, BOM 없는 UTF-8, NEXT 줄 |
| 28 | T28AdminBatchRight | 거부 목록 확인(`BATCH_DENIED`)이 부여보다 앞, `BATCH_RIGHT=present/granted`, 부여 줄은 `$AccountSid` 하나뿐, 고정 SID 4개, `secedit`·`ntrights` 없음, LSA 함수 6개 |
| 29 | T29AdminFailedStepAndCopy | `FAILED step=… hr=0x`, 단계 8개, 사용자 스크립트 git show 복사·해시 대조 |
| 30 | T30UserChecksBeforeTask | `WRONG_ACCOUNT`·`NO_ARGS`·`BAD_ARGS`가 등록보다 앞, 경로 접두 검사 3개, `..` 금지, 매개변수 없음 |
| 31 | T31UserS4UFirst | S4U 등록이 Interactive보다 앞, `-Password`·`Highest` 없음, `Limited`, 실패 줄 2종, `-i` 폴더 |
| 32 | T32UserResultLines | 결과 7줄·`logon=`·`ACCOUNT_BOUNDARY` 3종, 단계 6개, finally Stop+Unregister, 토큰 경로·icacls 없음 |
| 33 | T33AsciiNoOwnerName | 두 ps1 ASCII, 사장 계정 이름 없음 |
| 34 | T34AuthorityPath | authority-paths에 새 줄 정확히 1개, 관리자 판 줄 바로 아래 |
| 35 | T35MovedExpectations + 옮긴 기존 시험 | 작업 설정 줄이 사용자 판에 있음 |

35번으로 기대값만 옮긴 기존 시험:
- `T12Ps1Source.test_rules`: `-LogonType S4U`·`-RunLevel Limited`·`-AllowStartIfOnBatteries`·`New-TimeSpan -Minutes 10`을 사용자 판에서 찾음. `password` 없음 검사는 두 판 모두.
- `T25Ps1Boundary.test_boundary_lines_and_targets`: `NO_RESULT`·`ACCOUNT_READABLE`·`ACCOUNT_BOUNDARY`·`UNMEASURED`·`HOLDS`는 사용자 판에서 찾음. 'agy 검사가 작업 등록보다 앞'은 'agy 검사가 인자 파일 쓰기보다 앞'으로 옮김(관리자 판은 작업을 등록하지 않음).

## (f) 하지 않은 것

- 두 ps1 실행, LSA 호출, 작업 스케줄러, icacls, 관리자 명령 — 하지 않음(ParseFile과 C# 컴파일만).
- agy 실행, 키움 도구, 주문 — 없음. 토큰 파일 내용 — 읽지 않음(경로 글자만 씀).
- `gemini_d2_box.py`·`gemini_worker.py` — 바꾸지 않음.
- 커밋·푸시·병합·dev-run·dev-merge·dev-queue·예약·설정 변경 — 없음.
- 지시문에 없던 작은 더함(판단): 사용자 판이 인자 파일의 `agy`·`deny_read`·경로에 큰따옴표가 있거나 `result_name`에 경로 글자가 있으면 `BAD_ARGS`로 멈춘다(작업 인자 따옴표가 깨지는 것을 막음). 관리자 판에서 그룹 구성원 읽기가 실패한 그룹은 묶음에서 빠진다(그 그룹이 거부 목록에 있으면 S4U 실행이 실패해 `S4U_NO_RESULT`로 드러난다).

## (g) 연결표

| 칸 | 내용 | 원문 | 상태 |
|---|---|---|---|
| 자료 | 관리자 판 6b 일괄 로그온 권한 줄·7 인자 파일, 사용자 판 결과 줄 | `manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1:291`(6b), `:313`·`:318`(BATCH_RIGHT), `:321`·`:338`(7 인자 파일), `:339`(NEXT); `manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1:130`·`:132`(결과 줄·logon) | 연결 |
| 읽는 점검 | 사용자 판 4단계 결과 줄·5단계 계정 경계 | `manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1:130`(4), `:141`~`:156`(5) | 연결 |
| 바뀌는 행동 | 켜기 카드 올림/멈춤, 재측정 | `docs/claude/gemini-d2box3-proposal-2026-12-15.md:30` | 연결 |
| 끊김 알림 | 두 창 출력 → 실행 스레드가 사장실 보고 | 같은 제안 3절(사람 보고, 1회 측정) | 연결 |
