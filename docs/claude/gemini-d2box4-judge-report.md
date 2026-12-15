---
id: gemini-d2box4-judge-report
title: "gemini-d2box4 독립 Judge 판정 (읽기 전용)"
date: 2026-12-15
source: "docs/claude/gemini-d2box4-judge-prompt.md · docs/claude/gemini-d2box4-builder-prompt.md · docs/claude/gemini-d2box4-proposal-2026-12-15.md (본 저장소에서 읽기만)"
---

대상: worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\gemini-d2box4`, 브랜치 `worktree-gemini-d2box4`, HEAD `fd53151182d7bd42e5b08f19e12c4800c2acba83`(직접 `git rev-parse HEAD`로 확인). 작업 트리 변경만 판정. 상자·ps1·LSA·스케줄러·icacls·agy 실행 없음, 커밋 없음.

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | 범위 | PASS | `git status --porcelain`: M `gemini_d2_box.py`·`gemini_d2_boxtest_user.ps1`·`register_gemini_d2_boxtest.ps1`·`tests/test_gemini_d2_box.py`, ?? `docs/claude/gemini-d2box4-report.md` — 1절 다섯 개뿐. HEAD = 기준. `gemini_worker.py`·`tools/dev_pipeline/authority-paths.txt` 변경 없음. |
| 2 | 모듈 | PASS | `gemini_d2_box.py:85` `LAUNCH_ENV_KEYS` 8개(지시문 그대로). `boxed_env` `:175-182`: 주어진 env에 같은 이름(대소문자 무시)이 없고 부모 값이 비지 않을 때만 복사, 없으면 건너뜀. PATH·그 밖 부모 키 복사 없음. 필수 2개 루프(`:164-174`)와 `ValueError("ENV_REQUIRED")` 그대로. `git diff --ignore-cr-at-eol` 모듈 변경은 상수 3줄과 `boxed_env` docstring·루프뿐 — 능력 0·자식 프로세스 제한·핸들 목록 2개·Job·재개 전 사실 확인 줄은 바뀌지 않음. |
| 3 | 보고서 (d) 실측 | PASS | 고치기 전 `START_FAILED stage=create win32_error=203`, 고친 뒤 `OK exit_code 0 stdout "ok\r\n"`, 상자 사실 4개 맞음, 남은 프로세스 0 — 고친 뒤 OK라 계속 진행이 맞음. 흔적: `%TEMP%`에 `*d2box4*` 없음, `%LOCALAPPDATA%\Packages\investmentv2.geminid2box*` 없음, worktree에 보고 외 새 파일 없음(직접 확인). |
| 4 | 사용자 판 | PASS | `Format-TaskError`(`:43-55`) hr 8자리·msg 한 줄·native. `:120` `S4U_REGISTER_FAILED`, `:124-130` 시작 예외 → `S4U_START_FAILED` 뒤 `:135` `Remove-BoxTask` → `:138` Interactive. `:78` LastTaskResult `hex=0x<8>`. `Start-ScheduledTask`는 `Wait-BoxResult` 밖으로 옮겨 두 곳(`:125`, `:144`)에서 부름 — Interactive 쪽 동작 같음. diff 밖(계정 확인·인자 검사·결과 줄·계정 경계·finally)은 `fd53151`과 같음(diff에 해당 hunk 없음). |
| 5 | 관리자 판 | PASS | diff는 `register_gemini_d2_boxtest.ps1:217-218` 두 줄(주석+옛 인자 파일 지우기)뿐, 관리자 확인 뒤·`2-roots` 앞. |
| 6 | 직접 실행 | PASS | `-p "test_gemini_d2_box*"` → `Ran 64 tests … OK`, `-p "test_language_contract*"` → `Ran 2 tests … OK`. `-v`에서 T36~T42 일곱 개 모두 `ok`, skip 없음. `Parser::ParseFile` 오류: 사용자 판 0, 관리자 판 0(실행 안 함). |
| 7 | 보고서 (c)(e)·연결표 | PASS | (c)(e) 내 실행 결과와 같음. 연결표 줄: 모듈 `:85` = `LAUNCH_ENV_KEYS`, 사용자 판 `:120`·`:128`·`:133` = 세 실패 줄, `:156`~`:180` = 결과·경계 줄, 수정안 `:26` = `## 3. 결과를 보고 하는 일`(본 저장소에서 확인) — 모두 실제 줄과 맞음. |
| 8 | 기존 시험 기대값 고침(T08·T15·T31) | PASS | T08: 실제 프로세스 환경을 부모로 쓰므로 "주어진 키 + 시작용 키만, PATH 없음"으로 바꿈 — 시작용 키 복사 때문뿐, 다른 부모 키 차단 검사는 남음. T15: 부모의 `APPDATA`·`USERPROFILE`(둘 다 시작용 키)만 추가 기대, PATH 제외와 ValueError 검사 그대로. T31: 줄 글자가 `Format-TaskError` 호출로 바뀐 데 따른 기대값, `hr=0x`는 T40이 함수 안에서 확인. 세 곳 모두 동작 변화에 따른 것뿐이고 시험 뜻을 줄이지 않음. |

## 권고 (FAIL 아님)

1. 상자 환경에 `USERPROFILE`·`APPDATA`·`LOCALAPPDATA` 경로 글자가 들어간다. 값 자체는 비밀이 아니고 읽기는 AppContainer·계정 경계가 막지만, 상자 안 프로그램이 계정 폴더 위치를 알게 된다. 병합 뒤 Donghan2 재시험의 `ACCOUNT_BOUNDARY`가 HOLDS인지로 확인한다.
2. 203 원인 확인은 사장 계정 실측이다. Donghan2에서도 같은 원인인지는 병합 뒤 Donghan2 창 재시험(`verdict`·`stage`)으로 본다(보고서 (d)도 같은 말).
3. Interactive 쪽 `Start-ScheduledTask` 예외는 지금처럼 `FAILED step=3-interactive`로 끝난다 — 지시문 범위대로이며, 그 경우 사유 글자는 catch의 메시지에만 남는다.

VERDICT: PASS
