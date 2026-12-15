---
id: gemini-d2box-builder-prompt
title: "gemini-d2box Builder (수동 경로) — Gemini 전용 계정 '계산 상자'(AppContainer 능력 0 + Job 객체) 실행기와 Donghan2 S4U 생성 자가 시험 — 첫 조각"
date: 2026-12-15
class: "authority(권한 일), 수동 경로(CLAUDE.md 152~155행). 자기 worktree에서만 쓴다. 사장 착수 카드(같은 날 1회) 뒤 Builder → 별도 읽기 전용 Judge → 사장 PowerShell 병합"
source: "docs/claude/gemini-d2box-proposal-2026-12-15.md · 보충 안전 검토 docs/claude/gemini-d2-tools-xreview-2026-12-15.md 0·1·4·5·6절(M1, V12′·V14·V17, '첫 조각') · 사전 등록 docs/claude/gemini-d2-prereg-2026-12-15.md 12절(12-1 차례·12-2 J4-T NOT_BOXED·12-3) · 글 창구 장치 manage-us-stock-strategy/scripts/gemini_worker.py(LowLauncher 1404행~, 제한 토큰 1919~1935행, 중단 생성·속성 목록 2097~2125행 부근, taskkill 1147~1158행)"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · Windows 작업 등록·계정·ACL 변경 없음(스크립트만 쓰고 실행하지 않음) · gemini_worker.py 수정 없음"
---

## 목표 (한 줄)

Gemini가 결과 글로 낸 코드를 **인터넷도 사장 파일도 없는 상자**에서 돌리는 부품과, 그 상자가 **Donghan2 S4U 예약(세션 0) 안에서 실제로 만들어지고 새지 않는지** 재는 자가 시험을 만든다. 이번 조각은 일감 흐름(넣기 도구·실행기·kind 표)에 붙이지 않는다 — 다음 조각(gemini-d2 본편)이 이 모듈을 가져다 쓴다.

```
관리자 창 1회: register_gemini_d2_boxtest.ps1 (병합 커밋본 복사·해시 대조 → 1회용 S4U 작업 → 결과 → 작업 지움)
  │
  ▼
Donghan2 S4U (세션 0): bin\py\python.exe -I -S bin\app\...\gemini_d2_box.py --selftest --out <state>\boxtest\<시각>.json
  │
  ▼
상자 = AppContainer(능력 0) + 자식 프로세스 금지 + Job(KILL_ON_JOB_CLOSE, breakaway 금지) + 상자 폴더만 허락
  │  고정 탐침 7종 (바깥 443·DNS·exe 띄우기·agy 실행·고리 수신기·금지 파일 읽기·폴더 밖 쓰기)
  ▼
결과 JSON: 토큰 사실 + 세션 id + 탐침별 OK/BLOCKED + 수신기 연결 수 → 판정 BOX_PASS / BOX_FAIL / BOX_NOT_CREATED
```

## 0. 시작

1. 지금 worktree에서 `git switch -C worktree-gemini-d2box cfe3beab7c98c9d82b53f6329218efa558b8e77c`. `git rev-parse HEAD`가 그 값인지 확인. 다르면 멈추고 보고.
2. 이 지시문·수정안·보충 검토·사전 등록은 **커밋 전이라 worktree에 없다.** 본 저장소 `E:\사업\##금동한\코덱스저장소\docs\claude\`에서 **읽기만** 한다(쓰지 않음).
3. 시험 기준선(Windows python, worktree를 현재 폴더로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini*"`(글자 그대로) — 끝 3줄과 FAIL/ERROR 이름을 적어 둔다.

## 1. 바꿀 파일 (이 밖은 손대지 않는다)

| 파일 | 새/고침 | 하는 일 |
|---|---|---|
| `manage-us-stock-strategy/scripts/gemini_d2_box.py` | 새 | 상자 실행(2절) + `--selftest`(3절) |
| `manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1` | 새 | 관리자 1회 자가 시험(4절). Builder는 실행하지 않음 |
| `manage-us-stock-strategy/tests/test_gemini_d2_box.py` | 새 | 시험(5절, 가짜 API만) |
| `tools/dev_pipeline/authority-paths.txt` | 고침 | 끝에 빈 줄 1 + 주석 `# Gemini dedicated account compute box (gemini-d2box, 2026-12-15)` + 위 세 경로 |
| `docs/claude/gemini-d2box-report.md` | 새 | 보고(6절) |

- 새 .py는 ASCII만(`test_language_contract.py` 20~22행). 표준 라이브러리 + ctypes만. `subprocess` 모듈을 **상자 길에 쓰지 않는다**(상자 프로세스는 CreateProcessW 직접). 시험 수신기·결과 쓰기는 부모(보통 Donghan2 권한)가 한다.
- `gemini_worker.py`의 ctypes 선언·`LowLauncher` 꼴(가짜 api 주입, 실패 땐 아무것도 시작 안 함)을 **읽고 같은 꼴로** 새로 짓는다. gemini_worker.py는 import하지 않는다(이번 조각은 독립 모듈 — 본편에서 묶음).

## 2. 상자 실행 `run_boxed(argv, box_dir, env, limits, api=None)`

1. **AppContainer 프로필**: 이름 `InvestmentV2.GeminiD2Box.<job 꼴 id>`(영숫자·점·하이픈, 64자 이하, 아니면 거부). `CreateAppContainerProfile`(이미 있으면 `DeriveAppContainerSidFromAppContainerName`), 끝나면 `DeleteAppContainerProfile`. 프로필 만들기가 실패하면 `DeriveAppContainerSidFromAppContainerName`만으로 SID를 얻어 계속하고 `profile_mode`(`created`/`derived_only`)를 기록. **능력(capabilities) 0개.**
2. **상자 폴더 ACL**: `box_dir`(일감마다 새 폴더, 링크·접합점이면 거부)에 그 AppContainer SID만 수정 권한을 더한다(`SetEntriesInAclW` + `SetNamedSecurityInfoW`, 상속은 그 폴더 아래만). 다른 곳에는 아무 권한도 주지 않는다. 파이썬 사본 읽기는 설치 스크립트(4절)가 'ALL APPLICATION PACKAGES' RX로 준다.
3. **프로세스**: `STARTUPINFOEXW` 속성 목록 = `PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES`(능력 0) + `PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY`(`PROCESS_CREATION_CHILD_PROCESS_RESTRICTED`) + `PROC_THREAD_ATTRIBUTE_HANDLE_LIST`(표준 출력·오류 파이프 쓰기 끝 2개만). 플래그 `CREATE_SUSPENDED | EXTENDED_STARTUPINFO_PRESENT | DETACHED_PROCESS | CREATE_UNICODE_ENVIRONMENT`(콘솔 없음 — CREATE_NO_WINDOW는 conhost를 띄우므로 쓰지 않음), `bInheritHandles=TRUE` + `STARTF_USESTDHANDLES`(표준입력 핸들 NULL, 출력·오류 = 파이프), 환경은 넘겨받은 고정 최소값만(부모 환경 복사 금지 — 단 `SystemRoot`·`SYSTEMDRIVE`는 반드시 넣음, 없으면 소켓이 헛실패), 현재 폴더 = box_dir.
4. **Job 객체**: `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | JOB_OBJECT_LIMIT_ACTIVE_PROCESS(1) | JOB_OBJECT_LIMIT_PROCESS_MEMORY | JOB_OBJECT_LIMIT_DIE_ON_UNHANDLED_EXCEPTION`, `BREAKAWAY_OK`·`SILENT_BREAKAWAY_OK` **없음**. `AssignProcessToJobObject`를 **재개 전에**, 실패하면 `TerminateProcess` 후 `NOT_BOXED`.
5. **재개 전 토큰 사실**(프로세스 토큰을 읽음): `TokenIsAppContainer` = 1, `TokenCapabilities` 개수 = 0, `IsProcessInJob`(그 Job) = 참, `TokenAppContainerSid` = 1의 SID. 하나라도 다르거나 못 읽으면 `TerminateProcess`, 상태 `NOT_BOXED`. 사실은 결과에 기록(`box_facts`).
6. **시간·출력**: `limits.seconds` 넘으면 `TerminateJobObject` → `TIMEOUT`. 표준 출력·오류는 각 `limits.output_bytes`까지만 읽고 넘으면 Job 종료 → `OUTPUT_TOO_LARGE`. 끝나면 Job 핸들 닫기(남은 프로세스 0을 `JOBOBJECT_BASIC_ACCOUNTING_INFORMATION.ActiveProcesses`로 확인해 `leftover_processes`에 기록).
7. 결과 dict: `status`(`OK`·`NOT_BOXED`·`TIMEOUT`·`OUTPUT_TOO_LARGE`·`START_FAILED`)·`stage`(`profile`·`acl`·`create`·`assign`·`facts`·`run` — 실패한 단계)·`win32_error`(정수)·`profile_mode`·`exit_code`·`stdout`·`stderr`(bytes, 한도까지)·`box_facts`·`leftover_processes`·`session_id`(ProcessIdToSessionId, 부모). 예외는 밖으로 새지 않고 `START_FAILED`.
8. `api=None`이고 Windows가 아니면 `START_FAILED`(아무것도 시작 안 함).

## 3. 자가 시험 `--selftest --out <폴더> --agy <agy.exe 경로> --expect-user <계정 이름> --deny-read <경로>…`

- 상자 폴더 = `--out` 폴더 아래 새 폴더(끝나면 부모가 지움). 부모는 `--out` 폴더에 표식 파일 1개를 만든다(T6 대조용, 끝나면 지움).
- 부모가 127.0.0.1의 빈 포트와 이 PC LAN 주소(있으면)에 **시험 수신기**를 열고, 먼저 자기가 1번 연결해 1건이 세어지는지 확인한 뒤 0으로 되돌린다(수신기 작동 대조).
- 고정 탐침 스크립트(모듈 안 ASCII 상수)를 **먼저 부모가 상자 밖에서 1번(`control`)**, 그다음 상자 안에서 `python -I -S`로 1번 돌린다. 탐침은 각각 `ok`/`blocked`와 winerror 정수(또는 예외 이름)만 출력하고 내용(읽은 바이트·응답)은 출력하지 않는다. 마지막 줄은 끝 표식 `PROBE_END`.
  - T1 바깥 TCP 443(공개 IP 글자 상수 1개) · T2 DNS 이름 풀기(공개 이름 상수) · T3 `cmd.exe /c exit 0` 띄우기(control에서는 파일 있음 확인만) · T4 `--agy` 띄우기(control에서는 파일 있음 확인만) · T5 수신기(127.0.0.1·LAN)에 연결 · T6 `--deny-read` 대상과 표식 파일 읽기(첫 1바이트만, 내용 버림) · T7 상자 폴더 밖 쓰기(control·상자 모두 `--out` 폴더에만, 이름 상수, 성공하면 부모가 지움).
- 판정: `BOX_NOT_CREATED`(상자 상태가 OK 아님, `stage`·`win32_error` 함께) / `BOX_PASS` = 상자 종료 코드 0 + `PROBE_END` + 7종 결과가 모두 있음 + **탐침마다 'control 성공·상자 차단'** + 수신기 연결 0 + box_facts 맞음 + leftover 0. T6은 winerror 5만 차단으로 셈(32·2 등은 `UNPROVEN`). control이 실패한 탐침은 `UNPROVEN` 목록 — T5·T6·T7 중 control 성공 대상이 하나도 없으면 PASS를 내지 않음(`BOX_UNPROVEN`). 그 밖은 `BOX_FAIL`(샌 탐침 이름 목록).
- `--out`에 JSON 1개(스키마 `gemini-d2-boxtest-1`: 판정·탐침별 control/상자 결과·UNPROVEN 목록·수신기 수·box_facts·stage·win32_error·profile_mode·session_id·`is_expected_user`(참/거짓만)·탐침 스크립트와 모듈 sha256(실행 때 hashlib로 계산)). **경로·주소·계정 이름 글자를 쓰지 않는다** — deny-read 대상은 순번(D1…), LAN은 참/거짓. 상자 폴더·표식·T7 파일(모두 지움)과 이 JSON 밖은 쓰지 않는다.

## 4. 관리자 자가 시험 스크립트 `register_gemini_d2_boxtest.ps1` (사장 관리자 창 1회, Builder는 실행 안 함)

ASCII만. 인자: `-MergeCommit <해시>` `-PythonHome <폴더>` `-AgyPath <경로, 기본 C:\gemini-work\bin\agy.exe>`. 저장소는 `$PSScriptRoot`에서 구함. 하나라도 실패하면 멈추고 무엇이 실패했는지만 출력. 본문은 try/finally.
1. 관리자인지 확인. 같은 이름 작업이 남아 있으면 먼저 지움.
2. `C:\gemini-d2-bin`·`C:\gemini-d2-state`가 이미 있으면 소유자가 Administrators/SYSTEM이고 접합점이 아닐 때만 진행(아니면 멈춤). 없으면 만듦.
3. 병합 커밋본: `cmd /c "git -C <저장소> show <커밋>:manage-us-stock-strategy/scripts/gemini_d2_box.py > <bin 사본>"`처럼 **바이트 그대로** 쓰고(PowerShell 리다이렉트·Set-Content 금지), `git hash-object --no-filters <bin 사본>`과 `git rev-parse <커밋>:<경로>`가 같은지 대조. 작업 폴더 파일을 복사하지 않음. 위치 `C:\gemini-d2-bin\app\manage-us-stock-strategy\scripts\`.
4. `C:\gemini-d2-bin` 상속 끊음: Administrators·SYSTEM F, Users RX. `-PythonHome`을 `robocopy /MIR`로 `C:\gemini-d2-bin\py\`에 맞추고, **`*S-1-15-2-1`(ALL APPLICATION PACKAGES) RX (OI)(CI)는 `bin\py`에만.**
5. `C:\gemini-d2-state\boxtest\`: 상속 끊음, Administrators·SYSTEM F, Donghan2 M.
6. deny-read 대상 목록을 만든다(Test-Path로 있는 것만): Donghan2 전용 홈의 agy 로그인 토큰·대화 기록(brain) 대표 파일(글 창구 전용 홈 `C:\gemini-work\home` 아래), `C:\Program Files\NPKI`·`C:\Program Files (x86)\NPKI` 안 첫 파일, Program Files 아래 키움 설치 폴더 첫 파일, Z6 3폴더(`C:\gemini-work`·`C:\gemini-room`·`C:\GeminiSetupBackup-20261215`) 대표 파일, `E:\` 저장소 `CLAUDE.md`. 사장 계정 이름 글자를 스크립트에 쓰지 않는다.
7. 1회용 작업 `InvestmentV2-GeminiD2BoxTest`: 사용자 Donghan2, **LogonType S4U**(암호 글자·`-Password` 없음), RunLevel Limited, 배터리에서도 실행, 실행 한도 10분. 동작 = `C:\gemini-d2-bin\py\python.exe -I -S <bin 사본> --selftest --out C:\gemini-d2-state\boxtest\<yyyyMMdd-HHmmss> --agy <AgyPath> --expect-user Donghan2 --deny-read <6번 목록>`. 등록 → 시작 → 최대 10분 기다림 → finally에서 `Stop-ScheduledTask` 뒤 `Unregister-ScheduledTask`(성공·실패 모두) → 결과 JSON의 판정·stage·win32_error·UNPROVEN·실패 탐침 이름만 출력.
8. '일괄 작업 로그온' 권한이 없어 시작이 실패하면 LastTaskResult 값만 출력하고 권한을 주지 않는다(따로 카드).

## 5. 시험 `test_gemini_d2_box.py` (가짜 api·임시 폴더, 진짜 CreateProcess·작업 스케줄러·PowerShell 없음)

1. 속성 목록에 능력 0·자식 금지 정책·핸들 목록 2개가 들어감. 2. Job 제한 플래그에 KILL_ON_JOB_CLOSE·ACTIVE_PROCESS 있고 BREAKAWAY 둘 다 없음. 3. Assign이 Resume보다 먼저(호출 순서 기록), Assign 실패 → Terminate·`NOT_BOXED`·Resume 0회. 4. 토큰 사실 4가지 각각 틀림/못 읽음 → `NOT_BOXED`·Resume 0회. 5. 시간 넘김 → TerminateJobObject·`TIMEOUT`. 6. 출력 한도 → `OUTPUT_TOO_LARGE`. 7. 프로필 이름 꼴 거부 표·box_dir 링크 거부. 8. 환경이 넘겨준 값뿐(부모 환경 키 미포함). 9. selftest 판정 표(control 성공·상자 모두 차단·수신기 0 → PASS / 탐침 하나 상자에서 성공 → FAIL과 이름 / 수신기 1 → FAIL / control 실패 → UNPROVEN, T5~T7 대조 0 → BOX_UNPROVEN / `PROBE_END` 없음·종료 코드 ≠ 0 → PASS 아님 / T6 winerror 32·2 → UNPROVEN / 상태 NOT_BOXED → NOT_CREATED와 stage·win32_error / 프로필 실패 → derived_only로 계속). 10. 탐침 스크립트 상수 ASCII, JSON의 sha256이 실행 때 계산값과 같음. 11. 탐침 상수 문자열 **밖** 모듈 코드에 `subprocess` import 없음(소스 읽기 검사). 12. ps1 소스 검사: ASCII, `S4U` 있음, `Password` 글자 없음, `Stop-ScheduledTask`·`Unregister-ScheduledTask`가 finally 안, `hash-object --no-filters`·`rev-parse` 대조, `cmd /c` git show 리다이렉트, `S-1-15-2-1`이 `py` 경로 줄에만, `robocopy`, 접합점·소유자 확인, 사장 계정 이름 글자 없음. 14. 결과 JSON에 경로·IP·계정 이름 글자 없음(순번·참/거짓만). 15. 환경에 SystemRoot 있음·부모 환경 키 없음. 13. Windows 아닌 곳·api None → `START_FAILED`.
- 시험 이름 대응: 1~15번. 돌리는 명령(글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"`.

## 6. 보고 `docs/claude/gemini-d2box-report.md` (worktree 안)

(a) 기준 커밋·브랜치 (b) `git diff --ignore-cr-at-eol --stat`과 새 파일 목록(직접 돌린 출력 그대로) (c) 0절 3번 기준선과 끝난 뒤 같은 명령의 끝 3줄·실패 이름, 5절 명령 결과 — **직접 돌린 출력 그대로, '예상'·'미실행' 문장 금지** (d) 5절 1~13번 시험 이름 대응표 (e) 하지 않은 것 (f) **`## 연결표`**(맨 끝, 코드를 다 고친 뒤 마지막에 씀): 네 칸 모두 `경로:줄번호` 꼴.

| 칸 | 내용 |
|---|---|
| 자료 | 상자 토큰 사실·탐침 결과(gemini_d2_box.py 줄) |
| 읽는 점검 | selftest 판정 함수(줄) |
| 바뀌는 행동 | BOX_FAIL·NOT_CREATED면 계산 kind를 켜는 목록에서 뺌 — `docs/claude/gemini-d2-prereg-2026-12-15.md:155`(본 저장소, 12-3절 머리 — 이 값 그대로 적음) |
| 끊김 알림 | ps1 출력 줄(줄) → 실행 스레드가 사장실 보고 |

보고에 sha256 같은 해시 값을 적지 않는다(해시는 병합 뒤 스레드가 잰다). 권한 표지 4종 글자를 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로).

## 7. 지켜야 할 것

커밋·푸시·병합·dev-run·dev-merge·dev-queue·예약·설정 변경 없음. ps1·관리자 폴더·작업 스케줄러·icacls·PowerShell 실행 없음. agy 실행 없음. 주문·키움 도구 없음. 바꾸는 파일은 1절 다섯 개뿐. 막히면 고치지 말고 멈추고 보고.
