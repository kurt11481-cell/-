---
id: gemini-d2box2-builder-prompt
title: "gemini-d2box2 Builder (수동 경로) — 계산 상자 첫 조각 Judge FAIL 고침: 헛통과 막이(UNPROVEN이면 PASS 없음)와 계정 경계 줄 분리"
date: 2026-12-15
class: "authority(권한 일), 수동 경로(CLAUDE.md 152~155행). 같은 권한 일(gemini-d2box)의 고침 차례 — 같은 worktree에서 이어서 쓴다. 사장 착수 카드(같은 날 1회) 뒤 Builder → 별도 읽기 전용 Judge → 사장 PowerShell 병합"
source: "첫 지시문 docs/claude/gemini-d2box-builder-prompt.md · Judge 보고 .claude/worktrees/gemini-d2box-judge/docs/claude/gemini-d2box-judge-report.md(VERDICT FAIL 4c·권고 R1~R5) · 수정안 docs/claude/gemini-d2box2-proposal-2026-12-15.md · 사전 등록 docs/claude/gemini-d2-prereg-2026-12-15.md 12절"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · Windows 작업 등록·계정·ACL 변경 없음(스크립트만 고치고 실행하지 않음) · gemini_worker.py 수정 없음"
---

## 이 문서와 첫 지시문의 관계

첫 지시문은 그대로 유효하되, 아래는 **이 문서로 대신한다**: 첫 지시문 0절 전부, 3절 판정 문단·`--deny-read` 꼴·스키마 이름, 4절 6·7번(대상·인자·출력), 5절 9·14번의 기대값, 6절 (c)·(f). 인자 꼴·스키마 -2·라벨 칸 때문에 깨지는 기존 시험은 **기대값만** 맞춰 고치고 그 시험 이름을 보고에 모두 적는다.

## 목표 (한 줄)

첫 Builder 판(작업 트리 변경, 커밋 없음)의 **판정 규칙과 금지 대상 측정**만 고친다: 대조(control, 상자 밖)로 증명하지 못한 탐침이 하나라도 있으면 `BOX_PASS`가 아니다. 전용 계정 자신도 못 읽는 금지 대상은 '상자 누출'이 아니라 '계정 경계' 사실이므로 상자 판정에서 떼어 따로 잰다. 상자 실행·ACL·ps1 골격·나머지 시험은 Judge가 통과시킨 그대로 둔다.

```
탐침 결과 (control = 상자 밖 Donghan2, box = 상자 안)
  │
  ├─ T1·T2·T3·T4·T5(고리·LAN)·T7·T6.M(표식)
  │     control 실패 → UNPROVEN → BOX_UNPROVEN (PASS 아님)
  │     control 성공·box winerror 5(T6.M·T7) / 차단(그 밖) → 증명
  │
  └─ T6.D*(금지 대상, 라벨 붙음)
        control winerror 5 → account_blocked (상자 판정 밖, 계정 경계 HOLDS 쪽)
        control 그 밖 오류·예외 → UNPROVEN
        control 성공·box 5 → 증명 + account_readable (계정 경계 BROKEN 쪽)
        control 성공·box 성공 → BOX_FAIL (누출)
        control 성공·box 5 아닌 오류 → UNPROVEN
```

## 0. 시작

1. 첫 Builder worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\gemini-d2box`에서 일한다(브랜치 `worktree-gemini-d2box`). `git rev-parse HEAD` = `cfe3beab7c98c9d82b53f6329218efa558b8e77c`이고 `git status --porcelain --untracked-files=all`(`__pycache__` 뺌)이 첫 지시문 1절 다섯 파일뿐인지 확인. 다르면 멈추고 보고. **switch·reset·stash·checkout 하지 않는다**(첫 판 변경이 사라짐).
2. 이 지시문·첫 지시문·수정안·사전 등록은 커밋 전이라 worktree에 없다. 본 저장소 `E:\사업\##금동한\코덱스저장소\docs\claude\`에서 **읽기만** 한다. Judge 보고는 위 source 경로에서 읽기만 한다.
3. 시험 기준선은 다시 재지 않는다(switch 없이는 깨끗한 기준을 못 잰다) — 첫 Judge 보고의 값(깨끗한 cfe3bea `Ran 957 … OK`, 첫 판 `Ran 992 … OK`)을 파일:줄과 함께 보고서에 인용한다.

## 1. 바꿀 파일 (첫 지시문 1절 다섯 개 안에서만)

| 파일 | 고침 |
|---|---|
| `manage-us-stock-strategy/scripts/gemini_d2_box.py` | 2절 |
| `manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1` | 3절 |
| `manage-us-stock-strategy/tests/test_gemini_d2_box.py` | 4절 |
| `docs/claude/gemini-d2box-report.md` | 5절 |
| `tools/dev_pipeline/authority-paths.txt` | **바꾸지 않음**(첫 판 덧붙임 그대로) |

## 2. `gemini_d2_box.py` 고침

1. **판정 `judge()`** — 순서: `BOX_NOT_CREATED`(상자 상태 OK 아님, stage·win32_error) → `BOX_FAIL`(샌 탐침·수신기 연결 1 이상·box_facts 틀림·leftover > 0, 사유 목록) → `BOX_UNPROVEN`(UNPROVEN 목록이 비지 않음, 또는 `is_expected_user` 거짓, 또는 상자 종료 코드 ≠ 0·`PROBE_END` 없음·탐침 결과 칸 빠짐을 첫 판이 FAIL로 두지 않았다면 여기) → 그때만 `BOX_PASS`. 즉 **PASS = 2번의 모든 탐침이 'control 성공·상자 차단'**이고 T6.D는 3번 규칙.
2. **증명이 필요한 탐침**: T1·T2·T3·T4·T5(127.0.0.1, LAN 있으면 LAN도)·T7·**T6.M(부모가 `--out`에 만든 표식 파일)**. 이들의 control 실패는 `UNPROVEN`. 상자 쪽 차단은 T6.M·T7은 **winerror 5만**(그 밖 오류는 UNPROVEN), T1~T5는 첫 판 그대로.
3. **T6.D\* 금지 대상**: 인자 꼴 `--deny-read <라벨>=<경로>`(라벨 = 영소문자·숫자 16자 이하, 아니면 실행 전 오류 종료 2 — 상자를 만들지 않음). 판정은 위 그림 그대로. **control 차단으로 판정에서 빠지는 예외는 T6.D에만** 있고 다른 탐침에는 없다.
4. **winerror 얻는 법**: 파일 읽기 탐침(T6.M·T6.D, control·상자 모두)은 파이썬 `open()`을 쓰지 않는다(5와 32를 둘 다 errno 13으로 뭉갬). `_winapi.CreateFile`(GENERIC_READ, 공유 읽기, OPEN_EXISTING) + `_winapi.ReadFile`(1바이트, 내용 버림)처럼 **Win32 오류 번호가 그대로 나오는 길**로 읽는다. T7 쓰기도 같은 꼴(`_winapi.CreateFile` GENERIC_WRITE·CREATE_NEW). 첫 판이 이미 그렇게 했으면 그대로 두고 보고에 적는다.
5. **결과 JSON**(스키마 이름 `gemini-d2-boxtest-2`): 첫 판 칸 + `account_boundary` = `[{"id":"D1","label":"<라벨>","control":"ok|blocked5|other","box":"ok|blocked5|other"}, …]`, `account_readable_labels` = control ok 라벨 목록. 경로 글자는 쓰지 않는다(라벨은 3번 꼴이라 경로가 아님). 계정 경계는 상자 판정을 바꾸지 않는다.

## 3. `register_gemini_d2_boxtest.ps1` 고침

1. **금지 대상 고르기**: 라벨마다 대표 파일 1개를 **관리자 창에서 실제로 1바이트 읽어지는 첫 파일**(`[IO.File]::OpenRead` try/finally Close, 폴더 아님 `-PathType Leaf`)로 고른다 — 잠긴 파일·폴더를 넘기지 않기 위함. 라벨과 자리:
   - 필수: `token`·`brain`(글 창구 전용 홈 `C:\gemini-work\home` 아래 agy 로그인 토큰·대화 기록 대표 파일), `z6work`(`C:\gemini-work`, home 밖 첫 파일), `z6room`(`C:\gemini-room`), `z6backup`(`C:\GeminiSetupBackup-20261215`), `repo`(`E:\` 저장소 `CLAUDE.md` — `$PSScriptRoot`에서 구함), `owner`(관리자 창의 `$env:USERPROFILE\Documents` 아래 첫 파일 — 사장 계정 이름 글자를 스크립트에 쓰지 않음).
   - 있으면: `npki`(`$env:USERPROFILE\AppData\LocalLow\NPKI`, `C:\Program Files\NPKI`, `C:\Program Files (x86)\NPKI` 아래 재귀로 `signPri.key` 첫 건), `kiwoom`(`C:\Program Files*` 아래 이름에 `Kiwoom` 또는 `OpenAPI`가 든 폴더의 첫 파일). 없으면 `ABSENT <라벨>` 출력하고 넘기지 않는다.
2. **agy 사전 확인**: `Test-Path -LiteralPath $AgyPath -PathType Leaf`가 거짓이면 작업을 등록하지 않고 `AGY_NOT_FOUND`만 출력하고 멈춘다(T4 헛걸음 막기). 이 확인은 `Register-ScheduledTask`보다 앞.
3. **결과 출력**(경로·계정 이름 글자 없음):
   - 결과 JSON이 없거나 못 읽으면 `NO_RESULT`(그리고 LastTaskResult).
   - 판정·stage·win32_error·UNPROVEN·실패 탐침 이름(첫 판 그대로).
   - `ACCOUNT_READABLE: <라벨 목록 또는 none>`.
   - `ACCOUNT_BOUNDARY: BROKEN <라벨>` — `account_readable_labels`에 라벨이 하나라도 있으면(9종 모두 Donghan2가 읽으면 안 되는 대상). `ACCOUNT_BOUNDARY: UNMEASURED <라벨>` — 필수 라벨 중 대상을 못 골랐거나 control이 `other`인 것이 있으면. `ACCOUNT_BOUNDARY: HOLDS` — 필수 라벨이 모두 control `blocked5`이고 BROKEN이 아닐 때만.
4. 첫 판의 나머지(관리자 확인·남은 작업 지움·소유자/접합점·`cmd /c` git show 바이트 그대로·`hash-object --no-filters`=`rev-parse`·상속 끊음·`S-1-15-2-1`은 `bin\py`에만·S4U·Limited·10분·finally Stop+Unregister·일괄 로그온 권한 안 줌·사장 계정 이름 글자 없음)는 바꾸지 않는다.

## 4. 시험 `test_gemini_d2_box.py` (가짜 api만, 진짜 CreateProcess·스케줄러·PowerShell 없음)

- 고침: `test_control_failure_unproven` 기대값 → `BOX_UNPROVEN`. `test_t6_other_error_unproven`에 `verdict != "BOX_PASS"` 더함. 스키마·인자 꼴 때문에 깨지는 시험은 기대값만.
- 더함(이름에 번호):
  16. **control 실패 표**: T1·T2·T3·T4·T5(고리)·T5(LAN)·T7·T6.M 각각 control 실패(나머지 모두 증명) → 모두 `BOX_UNPROVEN`, UNPROVEN에 그 이름(subTest로 8경우).
  17. T6.M·T7 상자 쪽 winerror 32·2 → `BOX_UNPROVEN`.
  18. `is_expected_user` 거짓 → `BOX_UNPROVEN`.
  19. T6.D control `blocked5`(그 밖 모두 증명) → `BOX_PASS`, 그 D는 UNPROVEN에 없음.
  20. T6.D control `other`(32·2·예외) → `BOX_UNPROVEN`.
  21. T6.D control ok·상자 5 → `BOX_PASS`, `account_readable_labels`에 그 라벨.
  22. T6.D control ok·상자 ok → `BOX_FAIL`, 사유에 T6.Dn.
  23. `--deny-read` 꼴: `=` 없음·라벨 대문자·17자 → 종료 2, 상자 안 만듦. JSON에 경로 글자 없음(라벨만).
  24. 파일 읽기 탐침 소스에 `open(` 없음·`_winapi`(또는 ctypes CreateFileW) 있음(탐침 상수 문자열 검사).
  25. ps1 소스 검사: `AGY_NOT_FOUND`·`NO_RESULT`·`ACCOUNT_READABLE`·`ACCOUNT_BOUNDARY`·`UNMEASURED`·`HOLDS`·`ABSENT` 글자, 라벨 9종(token·brain·z6work·z6room·z6backup·repo·owner·npki·kiwoom), `signPri.key`, `Test-Path -LiteralPath $AgyPath`가 `Register-ScheduledTask`보다 앞, `OpenRead`.
- 돌리는 명령(글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"` 그리고 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini*"`.

## 5. 보고 `docs/claude/gemini-d2box-report.md` (같은 파일을 고쳐 씀)

첫 지시문 6절 (a)~(f) 꼴로 다시 쓰되:
- (c) 4절 두 명령을 **직접 돌린 끝 3줄**과 기준선 인용(0절 3, 파일:줄).
- (d) 시험 대응표에 16~25, 기대값만 고친 시험 이름 목록.
- 보고서에서 **판정을 풀이한 곳 모두**를 2절 규칙으로 바꾸고, 첫 판에서 바꾼 것 목록과 '파일 읽기 탐침이 첫 판에 무엇을 썼는지'를 적는다.
- 판정 풀이에 이 문장을 그대로 넣는다: "첫 조각 BOX_PASS는 V14 중 '계정이 읽는 파일을 상자가 못 읽음'을 표식 파일로 대리 증명한 것이다. 본편 설치로 전용 홈이 생기면 그 토큰·brain을 control 성공 대상으로 다시 잰다."
- (f) `## 연결표` — 줄 번호를 고친 코드 기준으로 다시. '바뀌는 행동' 칸은 두 줄: ① `BOX_FAIL·BOX_NOT_CREATED → 계산 kind 뺌 — docs/claude/gemini-d2-prereg-2026-12-15.md:155` ② `BOX_UNPROVEN·ACCOUNT_BOUNDARY BROKEN/UNMEASURED → 켜기 카드 못 올림·재측정 — docs/claude/gemini-d2box2-proposal-2026-12-15.md:<3절 머리 줄>`(본 저장소 그 파일에서 '## 3.' 줄 번호를 읽어 적음). '끊김 알림' 칸에 ps1의 `ACCOUNT_BOUNDARY`·`NO_RESULT` 출력 줄 더함.
- 해시 값·권한 표지 4종 글자 쓰지 않음.

## 6. 지켜야 할 것

커밋·푸시·병합·dev-run·dev-merge·dev-queue·예약·설정 변경 없음. ps1·관리자 폴더·작업 스케줄러·icacls·PowerShell 실행 없음. agy 실행 없음. 주문·키움 도구 없음. 바꾸는 파일은 1절 네 개뿐. 막히면 고치지 말고 멈추고 보고.
