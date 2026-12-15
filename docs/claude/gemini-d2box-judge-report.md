---
id: gemini-d2box-judge-report
title: "gemini-d2box 독립 Judge 판정 (수동 경로, 읽기 전용)"
date: 2026-12-15
judge_prompt: "docs/claude/gemini-d2box-judge-prompt.md (본 저장소, md5 74698fd2fc67710e7a11912a7031de50)"
target: "Builder worktree .claude/worktrees/gemini-d2box, branch worktree-gemini-d2box, HEAD cfe3beab7c98c9d82b53f6329218efa558b8e77c (작업 트리 변경, 커밋 없음)"
---

# gemini-d2box Judge 판정

Builder와 다른 세션. Builder worktree 파일은 고치지 않았다(아래 '부수 흔적' 참고). 커밋·푸시·병합·ps1·dev-run·키움·주문 없음.

## 판정 표

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | 범위: 바뀐 파일 5개뿐, HEAD = 기준 | PASS | `git rev-parse HEAD` = cfe3bea…; `git status --porcelain --untracked-files=all`(pycache 제외) = authority-paths.txt(M) + 새 4개(report·gemini_d2_box.py·register_gemini_d2_boxtest.ps1·test_gemini_d2_box.py). 시험 뒤 다시 봐도 같음 |
| 1b | authority-paths.txt는 끝에 덧붙임만 | PASS | `git diff`: 74행 뒤 +5줄(빈 줄·주석·세 경로)만 |
| 2a | 능력 0·자식 금지·핸들 목록 2개 | PASS | gemini_d2_box.py:181-191(attribute_plan, 핸들 2개 아니면 ValueError), :1164(능력 0이 아니면 시작 안 함) |
| 2b | 부모 환경 미복사(SystemRoot·SYSTEMDRIVE만 보충) | PASS | :152-169 boxed_env, :308 env_block(boxed_env(env)) |
| 2c | CREATE_SUSPENDED·DETACHED·EXTENDED·UNICODE | PASS | :55 CREATE_FLAGS |
| 2d | Job: KILL_ON_JOB_CLOSE·ACTIVE_PROCESS(1)·메모리·DIE_ON_UNHANDLED, breakaway 없음 | PASS | :69-70, :194-197(assert), :1108-1121 create_job |
| 2e | Assign이 Resume 전, 실패 → Terminate·NOT_BOXED | PASS | :365-368(assign) → :370-378(facts) → :380(resume) |
| 2f | 재개 전 토큰 사실 4가지, 아니면 Terminate·NOT_BOXED | PASS | :230-235 facts_ok, :370-378; ctypes 읽기 경로를 이 PC에서 부작용 없이 확인(자기 프로세스: is_appcontainer 0·capability_count 0·in_job True·sid_match False — 인자 꼴 오류 없음) |
| 2g | 시간·출력 한도 → TerminateJobObject | PASS | :388-412(over → OUTPUT_TOO_LARGE, timed_out → TIMEOUT, 둘 다 terminate_job) |
| 2h | 예외가 밖으로 새지 않음, Windows 아님·api 없음 → 시작 안 함 | PASS | :284-293(예외 → START_FAILED), :297-302 |
| 2i | 상자 길에 subprocess 없음 | PASS | `grep subprocess` = 9행(설명)·510-511행(탐침 상수 473-568 안)뿐; 시험 T11이 AST로 확인 |
| 3a | ACL은 box_dir 하나에만, 상속은 그 아래만 | PASS | :1077-1105 grant_dir(SUB_CONTAINERS_AND_OBJECTS_INHERIT, 그 경로 1개) |
| 3b | 링크·접합점 box_dir 거부 | PASS | :105-125, :316 |
| 3c | 프로필 끝에 지움(만든 경우) | PASS | :447-451 |
| 4a | 탐침 7종이 지시문대로, 내용 출력 없음 | PASS | :473-568(ok/blocked + winerror·예외 이름만) |
| 4b | control 실행·수신기 작동 대조 있음 | PASS | :697 self_check, :797 receiver_ok, :808 control 실행 |
| **4c** | **PASS는 '탐침마다 control 성공·상자 차단 + PROBE_END + 종료 0'일 때만** | **FAIL** | judge():605-655는 control 실패 탐침을 `unproven`에 넣고도(:628·:631) T5~T7 중 하나만 증명되면 `BOX_PASS`(:651-654). 시험 test_gemini_d2_box.py:336-341 `test_control_failure_unproven`이 **T1 UNPROVEN인데 BOX_PASS**를 기대값으로 박음. 따라서 바깥 443(T1)·DNS(T2)를 대조하지 못해도(예: 그 PC에서 1.1.1.1:443이 막힘) PASS가 난다 — 지시문 4번 '탐침마다'(헛통과 막이)와 어긋남. 같은 이유로 T3·T4(agy 파일 없음)·T6 32/2도 PASS를 막지 못함 |
| 4d | T6은 winerror 5만 차단 | PASS | :630-632; 시험 :363-369 |
| 4e | T5~T7 대조 0이면 PASS 아님 | PASS | :651-652; 시험 :343-348 |
| 4f | NOT_CREATED에 stage·win32_error | PASS | :615-617, 기록 :851-852 |
| 4g | 결과 JSON에 경로·IP·계정 글자 없음 | PASS | :835-861(순번·참/거짓·sha256만); 시험 T14 :565-579 |
| 4h | 상자 폴더·표식·T7 파일 지움, JSON 밖 파일 없음 | PASS | :870-876; 시험 T14 `files == [RESULT_NAME]` |
| 5a | ps1 ASCII, `cmd /c` git show 바이트 그대로, hash-object --no-filters = rev-parse | PASS | `file` = ASCII CRLF; ps1:70-77 |
| 5b | S4U·암호 글자 없음·Limited·10분·배터리 | PASS | ps1:119-120 |
| 5c | finally에서 Stop·Unregister, 시작 때 남은 작업 지움 | PASS | ps1:57-60, :150-155 |
| 5d | 일괄 로그온 권한 안 줌 | PASS | ps1:134-138(LastTaskResult만) |
| 5e | ALL APPLICATION PACKAGES RX는 bin\py에만 | PASS | ps1:84(유일한 S-1-15-2-1 줄) |
| 5f | 미리 있는 루트 소유자·접합점 확인 | PASS | ps1:29-40, 65-66; boxtest 접합점 :89-90 |
| 5g | state(boxtest) Donghan2 M, 사장 계정 이름 글자 없음, 관리자 확인 | PASS | ps1:91, :16(Donghan2만), :54-56 |
| 6a | 5절 1~15번 시험이 있고 가짜 api만 | PASS | 클래스 T01~T15(:149-600), FakeApi(:27); 진짜 CreateProcess·스케줄러·PowerShell 호출 없음(T14가 127.0.0.1 시험 수신기 소켓만 실제로 씀 — 부모 쪽 수신기라 허용 범위) |
| 6b | `-p "test_gemini_d2_box*"` | PASS | 직접 돌림: `Ran 35 tests in 2.007s` / `OK`(건너뜀 없음) |
| 6c | `-p "test_gemini*"` 기준선 대비 새 FAIL/ERROR 0 | PASS | 직접 돌림. 기준선(judge worktree, cfe3bea 깨끗한 판): `Ran 957 tests in 1158.118s` / `OK`. Builder worktree: `Ran 992 tests in 1164.898s` / `OK`. 늘어난 35 = 새 시험 |
| 7a | 보고서 (c)가 직접 돌린 출력 | PASS | gemini-d2box-report.md 33-55행, 내 실행 값과 건수 일치 |
| 7b | 연결표 네 칸 `경로:줄번호`와 실제 줄 | PASS | :375 box_facts 기록, :1218 box_facts 함수, :546·:559 T1·T7, :605 judge, :616/650/652/654 판정 줄, ps1:136/140/149, 본 저장소 prereg:155 = '### 12-3. 바꿀 조건' 머리(지시문이 정한 값) — 모두 확인 |
| 7c | 해시 값·권한 표지 4종 글자 없음 | PASS | 보고서에 sha256 값·표지 글자 없음(기준 커밋 id만, (a)가 요구) |
| 8 | 경계(주문·키움·정책·상태·일지·원장·카드·예약·설정·gemini_worker.py 무변경, agy 실행 코드 없음) | PASS | status 5개 파일뿐; 'Kiwoom'은 ps1:103 deny-read 대상 폴더 찾기뿐; agy는 탐침 T4 상자 안 '띄우기 시도'(:553)뿐 |

## Builder 판정 해석에 대한 판단 (실행 스레드 질문)

- Builder 해석: '새어 나간 탐침 없고 T5~T7 중 하나라도 대조 확인되면 BOX_PASS, 대조 실패 탐침은 UNPROVEN 목록'.
- Builder 지시문 3절은 두 문장이 함께 있다: "BOX_PASS = … **탐침마다 'control 성공·상자 차단'** …" 과 "control이 실패한 탐침은 UNPROVEN 목록 — T5·T6·T7 중 control 성공 대상이 하나도 없으면 PASS를 내지 않음". 앞 문장(정의)은 모든 탐침을 요구하고, 뒤 문장은 그 위의 추가 조건으로 읽으면 두 문장이 함께 성립한다. Builder 해석은 앞 문장과 정면으로 어긋난다.
- Judge 지시문 4번은 "PASS는 '탐침마다 control 성공·상자 차단 + PROBE_END + 종료 0'일 때만(헛통과 막이)"로 굵게 못 박았다 → **FAIL로 판정**.
- 실제 영향: T1·T2가 UNPROVEN이어도 PASS 가능(시험 :336-341이 그대로 확인). 사전 등록 12-3(prereg:157)의 V12′ '바깥 443·DNS가 새면 계산 kind 뺌'을 재지 못한 채 PASS로 넘어갈 수 있다.

## FAIL 최소 수정 목록

1. gemini_d2_box.py judge(): `unproven`이 하나라도 있으면 `BOX_PASS`를 내지 않고 `BOX_UNPROVEN`(reasons에 `unproven`)으로. 순서는 지금처럼 BOX_FAIL 사유가 먼저.
2. test_gemini_d2_box.py `test_control_failure_unproven`(:336-341) 기대값을 `BOX_UNPROVEN`으로 바꾸고, T1·T2 각각 control 실패 → `BOX_UNPROVEN` 경우를 더함. `test_t6_other_error_unproven`에 verdict ≠ BOX_PASS 확인을 더함.
3. 보고서 (e) '판정 해석' 줄을 고친 규칙으로 바꾸고, 줄 번호가 움직이면 연결표 줄 번호를 다시 맞춤.

## 권고 (FAIL 아님)

- R1 (수정 1의 부작용, 결정 필요): 엄격 규칙에서는 Donghan2 자신도 못 읽는 deny-read 대상(예: 사장 전용 폴더, `E:\` 저장소)이 control 실패 → UNPROVEN이 되어 PASS가 사실상 안 날 수 있다. 그런 대상은 '계정 권한으로 이미 막힘'이라 상자 누출 위험은 아니다. 고르는 법 두 가지 — (가) ps1이 넘기는 대상을 Donghan2가 읽을 수 있는 것으로만 고르기, (나) T6.D*만 UNPROVEN을 허용하는 규칙을 지시문에 명시. 어느 쪽이든 제안자·사장 결정이며 Judge가 정하지 않는다.
- R2 (연결 끊김): `BOX_UNPROVEN`일 때의 행동이 사전 등록 12-3(prereg:155-157)과 연결표 '바뀌는 행동' 칸에 없다(BOX_FAIL·NOT_CREATED만). 본편 켜기 카드 전에 'BOX_UNPROVEN = 켜지 않음(재측정)'처럼 정해 두기를 권함.
- R3 (정보 노출 확인): control T6이 deny-read 대상(NPKI·키움 설치·E:\ CLAUDE.md)을 **Donghan2 권한으로 실제로 읽을 수 있으면** 그것은 상자 밖(글 kind agy)에서 이미 읽힌다는 뜻이다. ps1은 control 결과를 출력하지 않는다(ps1:140-146). JSON의 probes.*.control 값을 실행 스레드가 함께 보고하도록 권함.
- R4 (새 위험 판단, 지시문 9번): ALL APPLICATION PACKAGES RX가 `C:\gemini-d2-bin\py`에 붙으면 이 PC의 다른 AppContainer 앱도 이 파이썬 사본을 읽고 실행할 수 있다. 내용은 공개 배포본이고 실행돼도 그 앱의 상자 안이라 위험은 작다. bin 루트 Users RX(ps1:80)도 공개 코드라 작음. 별도 조치 불요.
- R5: `C:\gemini-d2-state` 루트 자체 ACL은 C:\ 상속 그대로(Builder도 (e)에 적음, Authenticated Users 수정 가능). boxtest는 상속을 끊어 이번 측정 영향은 작음. 본편 전 루트 ACL 정리 권함.

## 부수 흔적

- ctypes 확인과 시험 실행이 Builder worktree `manage-us-stock-strategy/scripts/__pycache__/gemini_d2_box.cpython-315.pyc`를 만들거나 갱신했을 수 있다(셈에서 빠지는 캐시, 시험 실행이면 어차피 생김). 그 밖의 Builder 파일은 손대지 않았다.

검토 완결: 원문 확인 29/29 · 내장 재검토 0회(Judge 세션, 재검토 대상 아님) · 미해결 0 · 자료 시점 2026-12-15 17:38~17:58 KST 시험 실행 · 바뀔 조건: Builder가 수정 1~3을 반영하거나, 제안자가 3절 판정 규칙을 Builder 해석대로 다시 적어 사장이 고르면 4c는 PASS로 바뀜

VERDICT: FAIL — (1) judge()에서 UNPROVEN이 하나라도 있으면 BOX_PASS 대신 BOX_UNPROVEN (2) test_control_failure_unproven 기대값을 BOX_UNPROVEN으로 고치고 T1·T2 control 실패 경우 추가 (3) 보고서 (e) 판정 해석·연결표 줄 번호 갱신
