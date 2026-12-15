# 수정안 gemini-d2box-1215 — Gemini 전용 계정 '계산 상자' 첫 조각 (수동 경로)

- 부딪히는 결정(active-decisions 'gemini-d2' 검색 2026-12-15 16시대 KST): `gemini-d2-auto-1215`(254행) 하지 않음 'agy 자식 안 run_command, V12′~V19 통과·도구 켜기 카드 전 도구 kind 켜기' — 이 조각은 켜기가 아니라 상자 부품과 자가 시험이라 부딪히지 않는다. 사전 등록 12-3절('첫 조각 시험에서 상자가 S4U 세션 0 안에서 안 만들어지면 계산 2종 뺌')을 재는 도구다.
- 근거: 보충 안전 검토 `gemini-d2-tools-xreview-2026-12-15.md` 5절 첫 줄('첫 조각을 떼어 먼저: 상자 실행기 + Donghan2 S4U 예약(세션 0) 안 생성 시험'), 사장 카드 ㉯ 2026-12-15 16:25:41 KST '넣기, 코드 초안 큰 값'(계산 상자 방식), 사장 16:31 '오늘 개발 가능해?'·16:32 '다음 작업 계속 진행해줘'.
- 일 등급 A(권한·안전 경계). 수동 경로(CLAUDE.md 152~155행): 권한 경로 새 파일(authority-paths.txt에 같은 변경으로 올림, 안전 검토 Z10).
- 이 문서는 승인이 아니다.

## 1. 왜 먼저 떼는가

계산 kind 2종의 안전은 'Windows가 Donghan2 S4U 예약(세션 0) 안에서 능력 0 AppContainer + Job 객체 상자를 만들어 주는가'에 걸려 있다(보충 검토 6절 첫 줄, 확인 못 한 것 7절). 안 되면 본편 설계가 바뀐다. 그래서 상자 부품과 자가 시험만 먼저 짓고, 사장 관리자 창 1회로 실제 자리에서 잰 뒤 본편(gemini-d2)을 짓는다.

```
착수 카드 (오늘 1회) → Builder(worktree-gemini-d2box, 기준 cfe3bea)
  │
  ▼
Judge (다른 세션, 읽기 전용) → VERDICT
  │
  ▼
사장 PowerShell 병합 한 줄 (병합 스크립트는 Judge 뒤 만듦)
  │
  ▼
사장 관리자 창 한 줄: register_gemini_d2_boxtest.ps1 -MergeCommit <병합> -PythonHome <폴더>
  │
  ▼
BOX_PASS → 본편 gemini-d2 지시문에 상자 붙이기 / BOX_FAIL·NOT_CREATED → 계산 2종 빼는 카드
```

## 2. 바꾸는 것

지시문 `gemini-d2box-builder-prompt.md` 1절 표 그대로: `gemini_d2_box.py`(새)·`register_gemini_d2_boxtest.ps1`(새)·`test_gemini_d2_box.py`(새)·`authority-paths.txt`(덧붙임)·보고서. gemini_worker.py·글 창구·작업 등록·계정은 그대로.

## 3. 길·조건

- 권한 일 동시 1건(CLAUDE.md 140행): 2026-12-15 16:3x KST 확인 — HEAD cfe3bea, 개발 큐 파일 0건, 진행 중 다른 권한 일 없음(groom-cn·cal-2027 병합 끝). 카드 직전에 다시 확인.
- 날짜: 착수 카드 승인은 탭한 날(KST)에만. 병합은 Judge PASS 뒤 사장 PowerShell 한 줄(병합 스크립트 = 이 문서 이름 꼴 `gemini-d2box-merge-<날짜>.ps1`, Judge 뒤 해시가 정해지면 씀). 자정을 넘기면 다음 날 새 제안 id로 끝난 단계 해시를 적어 새 카드.
- 자가 시험 실행(관리자 창)은 병합 뒤 따로 안내한다 — `C:\gemini-d2-bin`·`C:\gemini-d2-state` 만들기, 파이썬 사본 복사, 1회용 S4U 작업(끝나면 지움). 사장 손 단계라 이 카드와 별도. 이 카드 승인은 병합까지.
- 하지 않음: 켜기·일감 넣기·agy 실행·kind 표·넣기 도구·실행기 본편·일괄 로그온 권한 주기·Donghan2 계정 속성 바꾸기. dev-run·dev-merge·dev-queue는 세션이 돌리지 않음. 주문·키움 없음.
- 되돌리는 법: `git revert -m 1 <병합>`(같은 수동 경로). 자가 시험이 남기는 것: `C:\gemini-d2-bin`(복사본·파이썬 사본)·`C:\gemini-d2-state\boxtest\*.json` — 작업은 스스로 지움. 지우려면 관리자 창 `Remove-Item C:\gemini-d2-bin,C:\gemini-d2-state -Recurse`, Donghan2 프로필 `AppData\Local\Packages\InvestmentV2.GeminiD2Box.*` 잔여 확인. 본편이 같은 자리를 쓰므로 보통은 두면 됨.
- 상자 파이썬 읽기 권한(ALL APPLICATION PACKAGES RX)은 `C:\gemini-d2-bin\py`에만 준다 — 다른 AppContainer 앱이 파이썬 사본을 읽을 수 있게 되는 것은 남는 위험(공개 프로그램 사본이라 작음).

## 4. 연결표 (지침 8절)

| 칸 | 내용 | 원문 | 상태 |
|---|---|---|---|
| 자료 | 상자 토큰 사실·탐침 7종 결과·수신기 연결 수 | gemini_d2_box.py(새, 줄은 Builder 보고 연결표) | 연결(구현 뒤 줄 확정) |
| 읽는 점검 | selftest 판정 BOX_PASS/FAIL/NOT_CREATED | 같은 파일 | 연결(구현 뒤) |
| 바뀌는 행동 | FAIL·NOT_CREATED면 계산 kind 2종을 켜는 목록에서 뺌 | gemini-d2-prereg-2026-12-15.md 12-3절 | 연결 |
| 끊김 알림 | ps1 출력 → 실행 스레드가 사장실 보고(사장 관리자 창 1회라 예약 없음) | register_gemini_d2_boxtest.ps1(새) | 의도적 없음 아님 — 1회 측정이라 사람 보고로 닫음 |

## 5. 결론을 바꿀 조건

- Judge FAIL이면 병합하지 않고 지적만 고친 새 id(gemini-d2box2)로.
- 자가 시험이 BOX_NOT_CREATED면 → 계산 kind 2종 빼는 카드(사전 등록 12-3). 다른 장치(예: 로그인 유지 세션)는 새 보충 검토.
- BOX_FAIL이면 샌 탐침 이름으로 원인 보고, 계산 kind 켜지 않음.
- 일괄 로그온 권한이 없어 작업이 안 돌면 → 권한 부여 카드(안전 검토 5절, 따로).

## 6. 결정 기록 (CLAUDE.md 93~95행 5칸, 카드 탭 뒤 하네스 원문에서 적음)

| 카드 메시지 id | 제안 id | 고른 선택지 | 탭 계정 id | 탭 시각(KST) |
|---|---|---|---|---|
| cmsg_0137MRzn9nuDvvQmVxm6WeX9QyPSzf3ATy9VbV7utzY5Up | gemini-d2box-1215 | 승인하고 오늘 진행 (option_index 0) | user_01KuMGKfZu1SBYxtMmg4vAiH (프로젝트 소유자) | 2026-12-15 16:57:37 |

## 7. 재검토 기록

- [등급 A] 조언(Fable · high) 1번 8건 — 결론 바뀜 3(대조 실행·UNPROVEN으로 헛통과 막기, 금지 읽기 대상을 토큰·brain·NPKI·키움 설치로, 실패 단계·오류 번호·derived_only로 헛실패 가르기) · 정정 5(DETACHED_PROCESS·핸들 상속, 연결표 줄 번호 미리 박기, 해시 상수 없애고 시험 명령 글자, ps1 바이트 그대로 복사·finally·실행 한도, py에만 RX·폴더 소유자·JSON 개인정보·되돌리기) · 미반영 0. (작업자 약 158k 토큰, 약 8.3분)
