---
id: gemini-d2fix2-judge-report
title: "gemini-d2fix2 (expect.json 고침) 독립 Judge 보고 (읽기 전용)"
date: 2026-12-16
class: "수동 경로 Judge(CLAUDE.md Manual route). Builder와 다른 세션. 읽기 + 시험 네 명령 실행 + 이 보고 파일 1개 쓰기만"
prompt: "docs/claude/gemini-d2fix2-judge-prompt.md · docs/claude/gemini-d2fix2-builder-prompt.md 'Judge 확인 항목' 1~7 (본 저장소 경로에서 읽기만)"
target: "worktree .claude/worktrees/gemini-d2fix2 · 브랜치 worktree-gemini-d2fix2 · 커밋 3031dd7f7e658c04c6d52f02e4ad2bd8153cf14f · 기준 b0aa64f242d11aaff7350bca8258ed81550e8eb9"
---

# gemini-d2fix2 독립 Judge 보고

결론: **PASS** — 확인 항목 1~8 위반 없음. 고친 등록 스크립트가 만드는 expect.json은 이름이 순수 글자로만 실리고(실측 456자, 옛 식은 같은 폴더에서 11.8M자), 쓴 직후 크기 → 파싱 → schema → 다섯 칸 배열 → 원소 글자 순서로 확인해 하나라도 어긋나면 8-enable 전에 `EXPECT_BAD`로 멈춘다. 실행기는 비문자 원소에서 예외 대신 쉼(EXPECT_MISSING/EXPECT_UNKNOWN)으로 가고, 걸쇠 규칙·판정 순서는 그대로다. 권고 3건(아래 4절, 모두 코드 수정 불필요).

```
등록 ps1 7단계
  ↓ startup = Get-ChildItem -Force | ForEach-Object { [string]$_.Name } | Sort-Object   (ps1 445)  ← -Name 없음
  ↓ Write-JsonFile: ConvertTo-Json -Depth 6, UTF-8 BOM 없음                              (ps1 447~450, 221~222, 65)
  ↓ 크기 먼저: 65,536 넘으면 파싱 없이 EXPECT_BAD                                        (ps1 454~456)
  ↓ ReadAllText($Utf8) | ConvertFrom-Json (try) — 예외·null이면 EXPECT_BAD               (ps1 457~463)
  ↓ schema → 다섯 칸 '-is [array]' 직접 → 원소 '-is [string]' — 아니면 EXPECT_BAD        (ps1 464~475)
  ↓ 'expect.json bytes=… tasks=… run=… runonce=… startup=…' 한 줄 → 8-enable            (ps1 476~480)
실행기
  ↓ read_json_file: 65,536바이트 넘으면 None, utf-8-sig                                  (common 186~194)
  ↓ compare_expect: transient_ok 형 확인이 set() 앞 → 칸마다 비문자 원소면 MISSING/UNKNOWN (runner 296~323)
  ↓ EXPECT_CHANGED만 걸쇠 (gates, 변경 없음)                                             (runner 375~380)
```

## 0. 시작 확인

- HEAD = 3031dd7f7e658c04c6d52f02e4ad2bd8153cf14f, 기준 b0aa64f 위 커밋 1개. 이 보고를 쓰기 전 `git status --short` 빈 상태(추적 파일 변경 0).
- `git diff b0aa64f --numstat`: docs/claude/gemini-d2fix2-report.md +62 · scripts/gemini_d2_runner.py +17/−1 · scripts/register_gemini_d2_tasks.ps1 +32/−2 · tests/test_gemini_d2.py +99/−0. 그 밖 0.
- 커밋 메시지: 제목 96자 + Co-Authored-By 줄, 전체 155바이트, 비ASCII 0.
- 줄 끝: ps1·runner·tests 모두 CRLF 그대로(`file` 확인), numstat가 고친 줄만이라 일괄 변환 없음. ps1·runner 비ASCII 바이트 0.
- 행 번호는 커밋 3031dd7 판 기준. ps1 = manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1, runner = …/scripts/gemini_d2_runner.py, common = …/scripts/gemini_d2_common.py, t = manage-us-stock-strategy/tests/test_gemini_d2.py.
- 이 세션이 하지 않은 것: ps1·작업 스케줄러·icacls·LSA·agy·whoami 실행 0, `python -c` 0, 커밋 0, 이 보고 밖 쓰기 0, 키움·주문·계좌·정책·상태·일지·원장·비밀 접근 0.
- 이 세션이 더 한 읽기 전용 확인 두 가지:
  ① 실제 `C:\gemini-d2-bin\expect.json`(3,949,101바이트, 2026-12-15 23:02, 지난 등록이 만든 것)의 칸 머리만 읽음 — 5.1이 실제로 어떻게 썼는지의 증거.
  ② Windows PowerShell 5.1.26100 안에서 메모리로만 확인(파일 쓰기 없음, .ps1 실행 아님): 이 PC 사장 계정의 Startup 폴더를 7단계와 같은 식으로 읽어 ConvertTo-Json → ConvertFrom-Json 왕복, 그리고 `-is [array]` 판정 표본.

## 1. 확인 항목 표

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | G1: 7단계 원소가 모두 순수 [string], 다른 단계 변경 0 | PASS | ps1 445: `-Name` 없이 `ForEach-Object { [string]$_.Name }`. 원소 출처가 FileInfo.Name(파일 공급자가 PSPath 등을 붙이는 대상은 FileInfo 객체 자체이지 그 Name 글자가 아님). 실측 ②: 새 식 이름 3개 → JSON 456자, `PSPath` 0, `"value"` 키 0. 같은 폴더를 옛 `-Name` 식으로 → 11,843,897자(원인 재현). diff는 ps1 443~477만(7단계 안). Get-AccountTasks(229~233)·Get-ValueNames(235~238)는 그대로이고, 실측 ①에서 그 두 길로 만든 tasks 7개·run 4개가 이미 순수 글자 배열로 실려 있음(expect.json 4~18행) — Builder 보고 (e)의 근거와 맞음. |
| 2 | G2: 쓴 직후 크기·schema·다섯 칸 배열·원소 글자 확인, 실패면 8-enable 전 EXPECT_BAD | PASS | ps1 454~456 크기(`(Get-Item).Length`, `-gt 65536`)가 457~462 파싱보다 앞. 파싱은 try 안, 예외면 `$expectObj = $null` → 463 EXPECT_BAD. 464 schema. 466~470 다섯 칸 `$expectObj.<칸> -is [array]` 직접. 471~475 원소 `-is [string]`. Stop-Install 호출은 모두 안쪽 try 밖이라 안쪽 catch에 삼켜지지 않고 바깥 catch(505~511)로 가서 `EXPECT_BAD` 한 줄 + 종료 1, REGISTER_FAILED 줄 없음. 모두 480 `$Step = '8-enable'`·491 Enable-ScheduledTask 앞. 재등록 때도 4단계가 실행기 작업을 `-Disable` 설정으로 다시 등록(318~322)하므로 7단계에서 멈추면 실행기 작업은 '사용 안 함'. |
| 3 | G3: 예외 대신 MISSING/UNKNOWN, transient_ok 방어가 set() 앞, 걸쇠·순서 변경 0 | PASS | runner 292~293 `_all_str`(list이고 원소 모두 str). 304~309: transient_ok 없음/null → 빈 목록, 그 밖에 글자 list가 아니면 EXPECT_MISSING, 그 뒤에야 `set()`. 315~318: 칸마다 기대 쪽 비문자 → MISSING, 관측 쪽 비문자 → UNKNOWN, 그 다음 집합 비교. 칸 순서(tasks·run·runonce·startup)·앞선 형 검사(313~314)·EXPECT_CHANGED 이름 그대로. gates(358~383)·check_expect(326~332) diff 0 → EXPECT_CHANGED만 걸쇠. |
| 4 | G4: 새 시험 존재·통과, 지운 시험·skip 0 | PASS | t 1339 `D2Fix2ExpectGuardTests` 5개(1356 기대 쪽 dict → MISSING, 1364 관측 쪽 dict → UNKNOWN, 1370 65,536 넘는 파일 → MISSING, 1377 transient_ok 문자열 하나·dict 원소·숫자·dict → MISSING, 1387 없음/null → 빈 목록). 각 시험이 run 경로에서도 heartbeat 쉼·agy 호출 0·out 0·걸쇠 0을 단언(1349~1354). t 1400 `D2Fix2RegisterTextTests` 2개(1407 `-Name` 0·`[string]$_.Name`, 1412 쓰기 → 크기 → 파싱 순서·65536·JOB_FILE_MAX_BYTES 주석·Get-Content 0·`@($expectObj` 0·EXPECT_BAD 9곳 이상·Enable 앞). 시험 diff에 지운 줄 0, skip·expectedFailure 0. 기준 코드라면 dict 원소는 `set()`에서 TypeError, transient_ok 문자열은 글자 집합이 되어 EXPECT_CHANGED → 새 시험이 기준 판에서는 실패하는 꼴(정적 확인). |
| 5 | 범위: 등록 ps1·실행기·시험·보고서 밖 0 | PASS | 0절 numstat 4파일뿐. gemini_worker.py·gemini-d2-kinds.json·limits·authority-paths 변경 0. |
| 6 | 시험 네 명령 직접 실행 | PASS | 3절. 네 명령 모두 OK. |
| 7 | 절대 안전 | PASS | 바뀐 코드는 compare_expect(순수 함수)와 7단계의 expect.json 한 파일 읽기뿐. 주문·키움·계좌·정책·상태·일지·원장 접근 0, 비밀·토큰 경로를 여는 새 코드 0, 권한 표지 줄 변경 0. |
| 8 | expect.json 정적 추적(5.1) + ⓐ~ⓓ | PASS | 2절. 1개짜리 배열이 글자 하나로 풀리는 길 0. ⓐ~ⓓ 모두 충족. |
| 9 | 새 위험 | 권고 3건 | 4절. 1~8 위반 아님. |

## 2. 항목 8 자세히 (Windows PowerShell 5.1)

- **인코딩**: `$Utf8 = New-Object Text.UTF8Encoding($false)`(ps1 65) — BOM 없는 UTF-8로 쓰고(222) 같은 `$Utf8`로 다시 읽음(459). 실행기는 `decode("utf-8-sig")`(common 191)라 BOM 있든 없든 읽힘. `Get-Content` 사용 0(시험 1412가 단언).
- **크기**: ps1 상한 `-gt 65536`과 실행기 `os.path.getsize(path) > max_bytes`(common 189, JOB_FILE_MAX_BYTES = 65536, common 104)가 같은 경계(65,536바이트는 둘 다 통과, 65,537부터 둘 다 거부).
- **깊이**: `ConvertTo-Json -Depth 6`. 이제 칸 값이 글자 배열이라 필요한 깊이는 2. 깊이 6이 3.9MB를 만든 것은 붙은 PSDrive·Provider 객체 때문이었고 그 객체가 없어짐(실측 ②).
- **1개짜리·빈 배열**: 파이프로 넘기는 것은 `[ordered]@{...}`(IDictionary — 파이프가 펼치지 않음) 하나이고, 배열은 그 속성값이라 5.1에서도 배열로 남는다. 증거: 실측 ①의 transient_ok(원소 1개) → `["InvestmentV2-GeminiD2BoxTest"]`, startup(원소 1개) → `[ {...} ]`, runonce(빈 배열) → `[ ]`. 실측 ②에서도 tasks 1개 → `[ "…" ]`, runonce `[ ]`. `{"value":…,"Count":…}` 꼴 감싸기 0.
- **다시 읽기**: 실측 ② ConvertFrom-Json 뒤 tasks(1개)·run(0)·runonce(0)·startup(3)·transient_ok(1) 모두 `-is [array]` = True, 비문자 원소 0. 표본 `{"a":["x"],"b":[],"c":"x","d":null}`에서 a·b True, c(글자 하나)·d(null)·없는 칸 False, dict 원소 `-is [string]` False — 막아야 할 꼴은 모두 EXPECT_BAD로 간다. 같은 표본을 `@()`로 감싸면 c·d도 True(그래서 감싸기 금지가 맞음).
- **ⓐ transient_ok 방어와 시험**: runner 304~309가 set() 앞, 시험 t 1377·1387. 충족.
- **ⓑ 크기 → 파싱 순서, 파싱 예외 → EXPECT_BAD**: ps1 455~456이 459보다 앞, 458~463. 충족.
- **ⓒ 배열 확인이 @()·파이프로 가려지지 않음**: ps1 466~470 속성에 직접 `-is [array]`. 471의 `@(...)`는 칸 이름 목록일 뿐이고 472 `foreach ($element in $expectObj.$field)`도 감싸기 없음. 충족.
- **ⓓ ps1 ASCII**: 비ASCII 바이트 0, 시험 t 1404가 ascii로 읽어 통과. 충족.

## 3. 시험 출력 (worktree 루트, 2026-12-16 KST, 이 세션이 직접 실행)

```
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
Ran 91 tests in 41.758s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
Ran 71 tests in 4.801s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
Ran 174 tests in 224.656s
OK
== python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 0.075s
OK
```

참고: `test_dev_pipeline.py` 실행 중 `FileNotFoundError … checks-1.json` traceback 한 덩이가 찍히지만 실패가 아니다. 다시 돌려 출처를 보니 시험이 임시 폴더에서 일부러 checks 파일 없이 부른 `tools/dev_pipeline/devpipe.py` `cmd_check_full`(2018행)이 main(2628행)에서 잡아 찍은 것이다. 이번 diff는 tools/와 그 시험을 건드리지 않았다(0절 numstat). 결과 OK.

## 4. 권고 (1~8 위반 아님, 코드 수정 불필요)

| # | 무게 | 내용 | 할 일 |
|---|---|---|---|
| A | 정보 | 사장이 2026-12-16 09:49 KST에 붙인 `--preflight` 출력에 `group=` 줄이 없다. `group=`은 gemini-d2fix(b0aa64f)에서 생긴 줄(runner 863)이라, 지금 bin의 실행기 사본은 gemini-d2fix 병합 전 것이다. | 이번 병합 뒤 새 병합 커밋으로 재등록하면 사본이 바뀐다. 재등록 출력에 `expect.json bytes=…`(수 KB 이하 예상) 줄이, 그 뒤 preflight에 `group=` 줄과 `expect=OK`가 나오는지 본다. 관리자 창과 전용 계정이 보는 작업 목록 차이(R2)는 그때 실측. |
| B | 낮음(기존, 이번 변경 밖) | 관측 쪽 tasks는 powershell.exe 콘솔 출력(5.1 기본은 OEM 코드 페이지)을 utf-8로 푼다(runner 161~165). 작업 이름에 한글 등 비ASCII가 들어가면 기대 쪽(UTF-8 JSON)과 글자가 달라 EXPECT_CHANGED 걸쇠가 날 수 있다. 지금 이름 7개는 모두 ASCII라 영향 없고, 실패해도 닫힌 쪽(걸쇠)이다. | 지금은 그대로. 비ASCII 이름의 작업이 생기면 그때 다룬다. |
| C | 정보 | transient_ok가 `""`·`{}`처럼 '거짓 값'이면 예전에는 빈 목록으로 지나갔고 이제는 EXPECT_MISSING이다. 지시문 G3('null 아닌 다른 꼴은 EXPECT_MISSING')대로이고, ps1은 늘 글자 배열을 쓰므로(58, 450) 운영 영향 없음. | 없음. |

## 5. 최소 수정

없음.

VERDICT: PASS
