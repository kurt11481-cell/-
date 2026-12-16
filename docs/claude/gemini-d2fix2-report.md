---
id: gemini-d2fix2-report
title: "gemini-d2fix2 Builder 보고 — expect.json 이름 글자화·쓴 뒤 자가 확인·실행기 비교 방어"
date: 2026-12-16
base: b0aa64f242d11aaff7350bca8258ed81550e8eb9
branch: worktree-gemini-d2fix2
prompt: docs/claude/gemini-d2fix2-builder-prompt.md
---

## (a) 고친 자리

- G1 `manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1:443-445` — 7단계 startup 목록에서 `-Name`을 없애고 `Get-ChildItem -LiteralPath $startupDir -Force | ForEach-Object { [string]$_.Name } | Sort-Object`로 순수 글자 배열을 만든다. 다른 단계·출력 줄 변경 없음.
- G2 `register_gemini_d2_tasks.ps1:446-477` — expect.json 경로를 `$expectPath`로 받아 쓴 직후: ⓐ `(Get-Item).Length`가 65536(`$ExpectMaxBytes`, 실행기 JOB_FILE_MAX_BYTES와 같은 값이라는 ASCII 주석) 넘으면 파싱 없이 `Stop-Install 'EXPECT_BAD'` ⓑ `[IO.File]::ReadAllText($expectPath, $Utf8) | ConvertFrom-Json`을 try로 감싸고 실패·null이면 `EXPECT_BAD` ⓒ schema가 `gemini-d2-expect-1` 아니면 `EXPECT_BAD` ⓓ tasks·run·runonce·startup·transient_ok를 `$expectObj.<칸> -is [array]`로 속성에 직접 묻고(@() 감싸기 없음), 원소는 `foreach`로 `-is [string]`. 통과하면 `expect.json bytes=… tasks=… run=… runonce=… startup=…` 한 줄. 모두 8-enable 앞이라 실패 시 실행기 작업은 '사용 안 함'으로 남는다.
- G3 `manage-us-stock-strategy/scripts/gemini_d2_runner.py:292-323` — `_all_str` 도우미 추가. `transient_ok`는 `set()` 앞에서 없음/null이면 빈 목록, 그 밖에 '글자 원소만 든 list'가 아니면 `EXPECT_MISSING`. 각 칸에서 기대 쪽 비문자 원소 → `EXPECT_MISSING`, 관측 쪽 비문자 원소 → `EXPECT_UNKNOWN`. 판정 순서·이름·걸쇠 규칙(EXPECT_CHANGED만 걸쇠) 변경 없음.
- G4 `manage-us-stock-strategy/tests/test_gemini_d2.py:1339-1434` — 새 시험 두 묶음(아래 b). 기존 단언 삭제·skip 없음.

## (b) 새 시험 이름

- `D2Fix2ExpectGuardTests.test_dict_element_on_the_expected_side_is_missing` (ⓐ)
- `D2Fix2ExpectGuardTests.test_dict_element_on_the_observed_side_is_unknown` (ⓑ)
- `D2Fix2ExpectGuardTests.test_oversize_expect_file_is_missing` (ⓒ, 지금 동작 고정)
- `D2Fix2ExpectGuardTests.test_transient_ok_not_a_list_of_strings_is_missing` (ⓓ: 문자열 하나·dict 원소·숫자·dict)
- `D2Fix2ExpectGuardTests.test_transient_ok_absent_or_null_is_an_empty_list` (없음/null은 지금처럼 빈 목록)
- `D2Fix2RegisterTextTests.test_startup_names_are_plain_strings` (7단계 `-Name` 쓴 Get-ChildItem 0, `[string]$_.Name` 있음)
- `D2Fix2RegisterTextTests.test_self_check_after_write_and_before_enable` (쓰기 → 크기 → 파싱 순서, 65536, EXPECT_BAD 9곳, Get-Content 0, `@($expectObj` 0, 8-enable 앞)

각 ExpectGuard 시험은 run_once 경로에서도 상태가 쉼(heartbeat state)이고, agy 호출 0·out 폴더 0·걸쇠 0인지 확인한다.

## (c) 시험 네 명령 결과 (worktree 루트, 2026-12-16 KST 직접 실행)

```
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
Ran 91 tests in 40.898s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
Ran 71 tests in 4.718s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
Ran 174 tests in 224.347s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 0.020s
OK
```

진행 중 한 번 실패: 내가 쓴 첫 시험 입력(tasks 빈 목록)이 startup에 닿기 전에 EXPECT_CHANGED가 나서 시험 입력을 고쳤다(코드 변경 아님). 또 그 수정 때 시험 파일 줄 끝이 LF로 바뀐 것을 CRLF로 되돌렸다(세 파일 모두 CRLF 전 줄 확인).

## (d) 재등록 때 새로 나오는 출력 줄

- 정상: `expect.json bytes=<크기> tasks=<수> run=<수> runonce=<수> startup=<수>` (7단계 끝, 8-enable 앞)
- 이상: `EXPECT_BAD` 한 줄 뒤 종료 코드 1(REGISTER_FAILED 줄 없음 — STOP 경로). 실행기 작업은 '사용 안 함' 그대로.

## (e) Get-AccountTasks·Get-ValueNames를 바꾸지 않은 이유

- `Get-AccountTasks`는 `ForEach-Object { $_.TaskName }`으로 CIM 인스턴스의 속성값(.NET string)을 꺼낸다. 파일 공급자가 붙이는 PSPath 같은 노트 속성은 `Get-ChildItem -Name`처럼 공급자 cmdlet이 직접 내보낸 글자에만 붙는다.
- `Get-ValueNames`는 `(Get-Item).Property`(레지스트리 키의 string[])를 돌려준다. 역시 공급자 출력 객체가 아니라 그 속성값이라 노트 속성이 없다.
- 둘 다 446~447행(지금 449~450행) `@()`로 다시 감싸 배열로 넣는다. 그리고 G2 자가 확인이 다섯 칸 모든 원소를 `-is [string]`으로 보고, 크기를 65536으로 막으므로 혹시 글자 아닌 것이 실리면 8-enable 전에 `EXPECT_BAD`로 멈춘다.
- `$TransientOk`는 58행 `@('InvestmentV2-GeminiD2BoxTest')` 리터럴 글자 배열.

## 하지 않은 것

ps1·작업 스케줄러·icacls·LSA·agy·whoami 실행, `python -c`, 병합, 키움·주문·계좌·정책·상태·일지·원장 접근, gemini_worker.py·kinds·limits·authority-paths 변경 — 모두 없음.
