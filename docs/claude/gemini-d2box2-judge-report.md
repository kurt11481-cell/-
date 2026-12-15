---
id: gemini-d2box2-judge-report
title: "gemini-d2box2 독립 Judge 판정 — 고침 차례 재판정 (수동 경로, 읽기 전용)"
date: 2026-12-15
judge_prompt: "docs/claude/gemini-d2box2-judge-prompt.md (본 저장소, md5 d5592ce2e84c48d5c4baf35efc8175f8)"
target: "Builder worktree .claude/worktrees/gemini-d2box, branch worktree-gemini-d2box, HEAD cfe3beab7c98c9d82b53f6329218efa558b8e77c (작업 트리 변경, 커밋 없음)"
---

# gemini-d2box2 Judge 판정

Builder와 다른 세션(첫 Judge와도 다른 세션). Builder worktree를 처음부터 다시 읽었다. Builder 파일은 고치지 않았다. 커밋·푸시·병합·ps1·PowerShell 관리 명령·dev-run·agy·키움·주문 없음. 읽은 지시: 본 저장소 `gemini-d2box2-judge-prompt.md`·`gemini-d2box2-builder-prompt.md`·`gemini-d2box-builder-prompt.md`·`gemini-d2box-judge-prompt.md`·`gemini-d2box2-proposal-2026-12-15.md`, 첫 Judge 보고 `.claude/worktrees/gemini-d2box-judge/docs/claude/gemini-d2box-judge-report.md`.

파일 약칭: `box.py` = `manage-us-stock-strategy/scripts/gemini_d2_box.py`, `ps1` = `manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1`, `test` = `manage-us-stock-strategy/tests/test_gemini_d2_box.py`, `report` = `docs/claude/gemini-d2box-report.md`.

## A. 첫 Judge 지시문 1~9번 다시

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| A1 | 범위: 바뀐 파일 5개뿐, HEAD = 기준 | PASS | `git rev-parse HEAD` = cfe3beab…; `git status --porcelain --untracked-files=all`(pycache 뺌) = ` M tools/dev_pipeline/authority-paths.txt` + `??` report·box.py·ps1·test. 시험 뒤 다시 봐도 같음(아래 A6) |
| A1b | authority-paths.txt 끝 덧붙임만 | PASS | `git diff`: 76행 뒤 +5줄(빈 줄·주석 `# Gemini dedicated account compute box (gemini-d2box, 2026-12-15)`·세 경로)만 |
| A2a | 능력 0·자식 금지·핸들 목록 2개 | PASS | box.py:183-193 attribute_plan(핸들 2개 아니면 ValueError) |
| A2b | 부모 환경 미복사(SystemRoot·SYSTEMDRIVE만 보충) | PASS | box.py:154-171 boxed_env, :310 env_block(boxed_env(env)) |
| A2c | CREATE_SUSPENDED·DETACHED·EXTENDED·UNICODE | PASS | box.py:53-57 |
| A2d | Job 제한, breakaway 없음 | PASS | box.py:65-73, :196-199(assert) |
| A2e | Assign이 Resume 전, 실패 → Terminate·NOT_BOXED | PASS | box.py:366-370(assign) → :371-380(facts) → :382(resume) |
| A2f | 재개 전 토큰 사실 4가지, 아니면 Terminate·NOT_BOXED | PASS | box.py:217-236 facts_record/facts_ok, :372-380 |
| A2g | 시간·출력 한도 → TerminateJobObject | PASS | box.py:390-413 |
| A2h | 예외가 밖으로 새지 않음, Windows 아님·api 없음 → 시작 안 함 | PASS | box.py:286-295, :299-304 |
| A2i | 상자 길에 subprocess 없음 | PASS | `subprocess`는 탐침 상수(PROBE_SCRIPT :475-579) 안 :512-513뿐; T11 시험이 AST로 확인 |
| A3 | ACL box_dir만·링크/접합점 거부·프로필 끝에 지움 | PASS | box.py:107-125, :318-319, :449-453 (ctypes grant_dir는 첫 판 그대로) |
| A4a | 탐침 7종, 내용 출력 없음 | PASS | box.py:553-571(T1~T7), 출력은 이름·ok/blocked·번호/예외 이름뿐(:488-494) |
| A4b | control 실행·수신기 작동 대조 | PASS | box.py:775-787 self_check, :876 receiver_ok, :887-890 control, :949-951 자기 확인 실패면 PASS→UNPROVEN |
| A4c | 판정 규칙 | B1·B2로 대신 | 아래 B |
| A4d | NOT_CREATED에 stage·win32_error | PASS | box.py:681-683, 기록 :938-939 |
| A4e | 결과 JSON: 순번·**라벨**·참/거짓, 경로·IP·계정 글자 없음 | PASS | box.py:919-948(경로 칸 없음, deny는 `D1…`·라벨, LAN은 `receiver_lan_present` 참/거짓); 시험 T14(:566-)·T23ResultLabelsOnly(:739-746) |
| A4f | 상자 폴더·표식·T7 파일 지움, JSON 밖 파일 없음 | PASS | box.py:956-961 finally |
| A5 | ps1 첫 판 성질(ASCII, `cmd /c` git show, hash-object --no-filters = rev-parse, S4U·암호 글자 없음·Limited·10분, finally Stop·Unregister, 시작 때 남은 작업 지움, 일괄 로그온 권한 안 줌, S-1-15-2-1은 bin\py에만, 루트 소유자·접합점, boxtest Donghan2 M, 사장 계정 이름 글자 없음, 관리자 확인) | PASS | `file` = ASCII CRLF; ps1:91-98, :154-155, :208-212, :77-80, :169-178(LastTaskResult만), :105(유일한 S-1-15-2-1 줄), :31-42·:86-87, :109-113, :18(Donghan2만), :74-76. 사장 계정 이름·`C:\Users` 글자 grep 0건 |
| A6 | 시험 1~15번 그대로, 가짜 api만, 두 명령 | PASS | test 클래스 T01~T15(:149-600) 남아 있음; 실행 결과는 B6 |
| A7 | 보고서 (c) 직접 실행·연결표 줄·해시/표지 글자 | PASS | B7 |
| A8 | 경계(주문·키움·정책·상태·일지·원장·카드·예약·설정·gemini_worker.py 무변경, agy 실행 코드 없음) | PASS | status 5개뿐; 'Kiwoom'은 ps1:138-146 금지 대상 고르기뿐; agy는 탐침 T4 상자 안 띄우기 시도(box.py:564)와 ps1:81 파일 있음 확인뿐 |
| A9 | 새 위험 | 권고로 | 아래 C |

## B. 고친 판정 (gemini-d2box2 지시문 2절)

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| B1 | PASS = 증명 대상 전부 'control 성공·상자 차단' + PROBE_END + 종료 0 + 수신기 0 + box_facts + leftover 0 + is_expected_user. PASS로 새는 길 없음 | PASS | box.py:667-733 judge: 증명 대상(T6.D 아님)은 control ≠ ok → unproven(:703-705), T6.M·T7 상자 ≠ 5 → unproven(:706-708, STRICT_FIVE :617), 상자 ok → leaked(:690-692), 결과 없음 → missing(:687-689); 실패 사유 있으면 BOX_FAIL(:710-727); 그다음 unproven 비지 않음·expected_user 가 `True`가 아님 → BOX_UNPROVEN(:728-732). 기대 탐침 목록은 늘 T1~T4·T5.L(+LAN 있으면 T5.N)·T6.D*·T6.M·T7(:608-613, :869-879, :903). control 예외 → 빈 출력 → 전부 unproven(:887-890). 수신기 자기 확인 실패 → PASS 아님(:949-951). 직접 호출 확인: control 전부 실패·D만 5 → BOX_UNPROVEN, control 비어 있음 → BOX_UNPROVEN, expected_user=1(참 같은 값) → BOX_UNPROVEN, exit_code False → BOX_FAIL |
| B2 | T6.D\* 5갈래, control 차단 예외가 T6.D 밖으로 안 번짐 | PASS | box.py:693-702: control blocked5 → account_blocked, control 그 밖 → unproven, control ok·상자 5 → proven+account_readable, control ok·상자 그 밖 → unproven, 상자 ok → leaked(:690, BOX_FAIL). 예외는 `is_denied_target`(:620-622, `T6.D` 접두)만; T6.M(표식)은 해당 없음. 시험 T19~T22(:659-706) |
| B3 | 파일 읽기·쓰기 탐침이 Win32 오류 번호 길이고 판정에 씀 | PASS | box.py:534-541 `_winapi.CreateFile`(GENERIC_READ·share read·OPEN_EXISTING)+`ReadFile(1)`, :544-550 `CreateFile`(GENERIC_WRITE·CREATE_NEW)+`WriteFile`; 번호는 code_of(:481-485, `winerror`)로 출력 → `_side`(:646-654)가 '5'만 blocked5로 셈 → judge·account_boundary가 씀. 탐침 안 `open(` 없음(T24 :749-761). (모듈의 다른 `open(`은 부모 쪽 표식·결과 쓰기 :867·:893·:952와 해시 읽기 :590뿐) |
| B4 | `--deny-read <라벨>=<경로>` 검사(틀리면 종료 2·상자 안 만듦), JSON 라벨만 | PASS | box.py:616 `[a-z0-9]{1,16}`, :625-643 parse_deny_read(꼴·라벨·빈 경로·중복 거부), main :1393-1397(selftest 전 종료 2, 오류 코드만 출력), selftest :851(어떤 폴더도 만들기 전). 시험 T23(:709-736: 6가지 틀린 꼴 → 종료 2, selftest·run_boxed 안 불림, out 폴더 없음) |
| B5 | ps1: Leaf·1바이트 읽어지는 파일, 라벨 9종·자리, agy 확인이 등록보다 앞, NO_RESULT·ACCOUNT_READABLE·ACCOUNT_BOUNDARY 규칙, 경로·계정 이름 글자 없음, 첫 판 성질 | PASS | Test-ReadOne ps1:44-54(`-PathType Leaf`+`[IO.File]::OpenRead`+ReadByte, finally Close); 라벨 자리 ps1:120-146(token·brain = `C:\gemini-work\home` 아래, z6work는 home 제외 :124, z6room·z6backup, repo = `$PSScriptRoot` 기준 CLAUDE.md :28·:127-130, owner = `$env:USERPROFILE\Documents` :131, npki 3곳 `signPri.key` :133-136, kiwoom `C:\Program Files*` 아래 `*Kiwoom*`·`*OpenAPI*` :137-146, 없으면 `ABSENT <라벨>` :68-70); agy :81 < Register :156; NO_RESULT+LastTaskResult :171-178; ACCOUNT_READABLE :191-192; BROKEN(읽힌 라벨 하나라도) :200, UNMEASURED(필수 라벨 대상 없음·control이 ok/blocked5 아님) :194-201, HOLDS(둘 다 아님 = 필수 7종 모두 control blocked5) :202. 출력은 라벨·판정 값뿐 |
| B6 | 시험 16~25, 고친 두 시험 기대값, 기대값만 고친 목록, 두 명령 직접 실행 | PASS | 16~25: test:616-775(T16~T25, subTest 포함). `test_control_failure_unproven` :337-342 기대 BOX_UNPROVEN·unproven [T1]; `test_t6_other_error_unproven` :364-371 `assertNotEqual(verdict, "BOX_PASS")`. report:73-79 목록(T09.maps·fake_probe_text T7 10013→5, run_selftest `token=` 꼴, T14 스키마 -2)과 test 본문 일치. 실행 결과·기준선 대비는 아래 '시험 실행' |
| B7 | 보고서 판정 풀이가 B와 같음, '대리 증명' 문장, 연결표 줄 번호, '바뀌는 행동' 두 줄 | PASS | report:83-103 판정 그림·풀이가 B1·B2와 같음(T1~T5 상자 쪽은 번호 무관 차단 — 지시문 2절 2 '첫 판 그대로'). 대리 증명 문장 report:101 글자 그대로. 연결표 report:127-132 줄 확인: box.py:373(box_facts 읽기)·:1304(box_facts 함수)·:557-570(T1~T7)·:534/:544(파일 탐침)·:657(account_boundary)·:927-928(결과 칸)·:667(judge)·:682/:726/:732(판정 줄), ps1:200-202·:180·:192·:176-177·:206·:207 — 모두 그 내용. '바뀌는 행동' ① 본 저장소 `docs/claude/gemini-d2-prereg-2026-12-15.md:155` = `### 12-3. 바꿀 조건` ② `docs/claude/gemini-d2box2-proposal-2026-12-15.md:28` = `## 3. BOX_UNPROVEN일 때 (Judge 권고 R2)` — 둘 다 맞음. 보고서에 해시 값(기준 커밋 id 말고)·권한 표지 4종 글자 없음 |
| B8 | 바뀐 파일 5개 안, authority-paths.txt 첫 판 그대로 | PASS | A1·A1b |

## 시험 실행 (Builder worktree를 현재 폴더로, Windows python 3.15.2, 글자 그대로)

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"`:

```
Ran 47 tests in 3.703s

OK
```

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini*"`:

```
Ran 1004 tests in 846.573s

OK
```

기준선(첫 Judge 보고 `.claude/worktrees/gemini-d2box-judge/docs/claude/gemini-d2box-judge-report.md:48`): 깨끗한 cfe3bea `Ran 957 tests in 1158.118s` / `OK`. 1004 = 957 + 상자 시험 47, FAIL/ERROR 0건(출력에서 `FAIL:`·`ERROR:` 줄 0) → 새 FAIL/ERROR 0. Builder 보고 (c)의 `Ran 1004` / `OK`와 건수 일치. 건너뛰기 표시 없음(OK 줄에 skipped 없음).

## C. 권고 (FAIL 아님)

- R1 (출력 글자): ps1 catch는 `FAILED: ` + 예외 글을 그대로 찍는다(ps1:207). 지금 스크립트가 던지는 글은 고정 문구나 `C:\gemini-d2-bin`·`C:\gemini-d2-state` 같은 고정 경로뿐이지만, cmdlet 자체 예외(예: Resolve-Path·New-Item 실패)는 사장 프로필 경로가 든 글을 낼 수 있다. 실행 스레드가 사장실에 옮길 때 `FAILED:` 줄의 경로는 가리도록 권함.
- R2 (kiwoom 대상 자리): ps1은 `C:\Program Files*` 아래에서만 찾는다(ps1:138). 키움 OpenAPI는 흔히 `C:\OpenAPI` 같은 다른 자리에 깔리므로 `ABSENT kiwoom`이 날 수 있다. 선택 라벨이라 HOLDS 판정에는 영향 없음 — 본편 전에 실제 설치 자리를 확인해 더할지 정하기를 권함.
- R3 (owner 대상): `owner`는 관리자 창의 `$env:USERPROFILE\Documents`(ps1:131). 관리자 창을 사장 계정이 아닌 별도 관리자 계정으로 열면 다른 사람 문서를 고른다(Builder도 report:117에 적음). 실행 스레드 안내에 '사장 계정으로 연 관리자 창'을 넣기를 권함.
- R4 (해석 확인): T6.D에서 control 5·상자 5 아닌 번호(예: 32)는 지시문대로 판정 밖(account_blocked)이라 PASS가 날 수 있다(직접 호출로 확인). 계정이 이미 못 읽는 대상이라 상자 누출 위험은 아니며 지시문 그림과 같다 — 고칠 것 없음, 기록만.
- R5 (첫 Judge R4·R5 그대로): `bin\py` ALL APPLICATION PACKAGES RX는 공개 파이썬 사본이라 위험 작음. `C:\gemini-d2-state` 루트 ACL 정리는 수정안 4절대로 본편 몫.

## 부수 흔적

- 시험 실행이 Builder worktree의 `__pycache__`를 만들거나 갱신했을 수 있다(셈에서 빠지는 캐시). 그 밖의 Builder 파일은 손대지 않았다.
- 이 보고를 쓰려고 자기 worktree `.claude/worktrees/gemini-d2box2-judge`(cfe3bea, detached)를 만들었다. 커밋 없음.

검토 완결: 원문 확인 34/34 · 내장 재검토 0회(Judge 세션, 재검토 대상 아님) · 미해결 0 · 자료 시점 2026-12-15 KST 시험 실행 · 바뀔 조건: Builder 파일이 이 판정 뒤 바뀌거나, 사장이 판정 규칙(지시문 2절)을 다르게 고르면 다시 판정

VERDICT: PASS
