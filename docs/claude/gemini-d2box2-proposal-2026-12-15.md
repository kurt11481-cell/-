# 수정안 gemini-d2box2-1215 — 계산 상자 첫 조각 Judge FAIL 고침 (수동 경로)

- 부딪히는 결정(active-decisions 'gemini-d2' 검색 2026-12-15 18시대 KST): `gemini-d2-auto-1215`(254행) 하지 않음 'agy 자식 안 run_command, V12′~V19 통과·도구 켜기 카드 전 도구 kind 켜기' — 이 고침은 켜기가 아니라 상자 자가 시험의 판정 규칙이라 부딪히지 않는다.
- 근거: 첫 조각 수정안 `gemini-d2box-proposal-2026-12-15.md` 5절 첫 줄('Judge FAIL이면 병합하지 않고 지적만 고친 새 id(gemini-d2box2)로'), 첫 Judge 보고(VERDICT FAIL 4c, 2026-12-15 17:58 KST 무렵, `.claude/worktrees/gemini-d2box-judge/docs/claude/gemini-d2box-judge-report.md`).
- 일 등급 A. 수동 경로(CLAUDE.md 152~155행), 같은 권한 일의 고침 차례(새 권한 일 아님 — 첫 판은 병합·커밋하지 않았다).
- 이 문서는 승인이 아니다.

## 1. 무엇이 틀렸나

첫 판은 '대조(상자 밖 실행)로 증명하지 못한 탐침'이 있어도 T5~T7 중 하나만 증명되면 PASS를 냈다. 그러면 인터넷 차단(T1)·DNS 차단(T2)을 재지 못했는데 PASS가 날 수 있다. 사전 등록 12-3의 V12′(바깥 443·DNS)를 재지 못한 채 넘어가는 헛통과다.

## 2. 고치는 것

```
증명이 필요한 탐침(T1~T5·T7·표식 읽기) 하나라도 대조 실패
  │
  ▼
BOX_UNPROVEN (PASS 아님) → 계산 kind 켜기 카드 못 올림, 원인 고쳐 재측정
```

- **금지 대상 읽기(T6.D)만 예외**: 전용 계정 자신이 '접근 거부(5)'로 못 읽는 대상은 상자도 못 읽는다(상자 권한은 계정 권한의 부분). 그래서 상자 판정에서 떼어 `계정 경계` 줄로 따로 잰다. 잠긴 파일·없는 파일 같은 다른 오류는 예외가 아니다(UNPROVEN). 대신 표식 파일 읽기는 꼭 증명해야 PASS(Judge 권고 R1).
- **PASS의 뜻(적어 둠)**: 첫 조각 BOX_PASS는 V14 중 '계정이 읽는 파일을 상자가 못 읽음'을 표식 파일로 **대리 증명**한 것이다. 본편 설치로 전용 홈(`C:\gemini-d2-home`)이 생기면 그 토큰·brain을 대조 성공 대상으로 다시 재고, 그 전에는 도구 켜기 카드에 V14를 '통과'로 적지 않는다.
- **계정 경계 줄**(Judge 권고 R3): 자가 시험이 `ACCOUNT_READABLE`·`ACCOUNT_BOUNDARY: HOLDS / BROKEN / UNMEASURED`를 출력. 대상 9종(글 창구 홈 토큰·brain, Z6 세 폴더, E:\ 저장소, 사장 문서 폴더, 있으면 NPKI 개인키·키움 설치) 중 하나라도 전용 계정이 읽으면 BROKEN. 필수 대상을 못 쟀으면 UNMEASURED. 3-2절.
- 파일 읽기 탐침은 Win32 오류 번호를 그대로 얻는 길로(파이썬 `open()`은 '거부'와 '잠김'을 구별 못 함).
- agy 실행 파일이 없으면 시험을 걸지 않고 `AGY_NOT_FOUND`로 멈춤. 결과 파일이 없으면 `NO_RESULT`.
- 시험 고침 2 + 더함 10(16~25).

## 3. BOX_UNPROVEN일 때 (Judge 권고 R2)

사전 등록은 도구 kind 켜기 카드에 V12′~V19 결과를 요구한다(12-2 마지막 줄, 12-7 '도구 kind 켜기는 V12′~V19 뒤 따로 켜기 카드', 결정 색인 gemini-d2-auto-1215 '하지 않음'). UNPROVEN은 결과가 없는 것이므로 **켜기 카드를 올리지 않는다**. 사전 등록 글자는 바꾸지 않는다(새 조건이 아니라 기존 조건의 적용 — 사전 등록 8절 '그 밖의 이유로는 바꾸지 않는다'). 실행 스레드는 UNPROVEN 탐침 이름으로 원인(예: 그 PC에서 바깥 443이 원래 막힘)을 보고하고, 고친 뒤 관리자 창 재측정 1회를 안내한다. 같은 원인으로 2번 UNPROVEN이면 측정 방법을 바꾸는 새 보충 검토.

### 3-2. ACCOUNT_BOUNDARY가 BROKEN·UNMEASURED일 때

실행 스레드가 측정 직후 🔴로 보고하고 **글·도구 어느 켜기 카드도 올리지 않는다** → 사장 관리자 창에서 경계 고침(Z6 읽기 거부·사장 프로필 권한 제거 — 첫 보충 검토 8절 Z6 '늦어도 S6 전', 결정 색인 253행) → 재측정 HOLDS로만 푼다. 본편 Builder 지시문 0절 선행 조건에 'HOLDS 결과 줄'을 둔다. 글 kind가 이미 켜져 있는 때에 BROKEN이 나오면 멈출지는 따로 카드(지금은 켜진 kind 없음).

## 4. 길·조건

- 같은 worktree(`.claude/worktrees/gemini-d2box`)에서 이어서 고침. 기준 cfe3bea 그대로. Judge는 새 세션(`gemini-d2box2-judge-prompt.md`)으로 처음부터 다시.
- 착수 카드는 탭한 날(KST)에만. 병합은 Judge PASS 뒤 사장 PowerShell 한 줄(`gemini-d2box-merge-<날짜>.ps1`, Judge 뒤 씀). 자정을 넘기면 다음 날 새 카드.
- 하지 않음: 첫 수정안 3절 그대로(켜기·일감·agy 실행·kind 표·일괄 로그온 권한·계정 속성). 상태 폴더 루트 `C:\gemini-d2-state` ACL 정리(Judge 권고 R5)는 본편 지시문에 넣음. ALL APPLICATION PACKAGES RX(R4)는 위험 작아 그대로. T1~T5 상자 쪽 차단 판정은 첫 판 그대로(T6.M·T7만 5로 엄격).
- 되돌리는 법: 첫 수정안 3절 그대로.

## 5. 연결표 (지침 8절)

| 칸 | 내용 | 원문 | 상태 |
|---|---|---|---|
| 자료 | 탐침 결과(대조·상자)·표식·계정 경계 라벨 | gemini_d2_box.py(줄은 Builder 보고 연결표) | 연결(구현 뒤 줄 확정) |
| 읽는 점검 | judge() BOX_PASS/FAIL/UNPROVEN/NOT_CREATED, ps1 ACCOUNT_BOUNDARY | 같은 파일·register_gemini_d2_boxtest.ps1 | 연결 |
| 바뀌는 행동 | FAIL·NOT_CREATED → 계산 kind 뺌 / UNPROVEN → 켜기 카드 못 올림·재측정 / BROKEN·UNMEASURED → 모든 켜기 카드 멈춤·경계 고침·재측정 | gemini-d2-prereg-2026-12-15.md:155(12-3) · 이 문서 3절·3-2절 | 연결 |
| 끊김 알림 | ps1 출력(판정·UNPROVEN·ACCOUNT_BOUNDARY·NO_RESULT) → 실행 스레드가 사장실 보고 | register_gemini_d2_boxtest.ps1 | 연결(1회 측정, 사람 보고) |

## 6. 결론을 바꿀 조건

- Judge FAIL이면 병합하지 않고 다시 고침(같은 날이면 새 카드, 같은 문제 2번 실패라 Fable 조언 먼저).
- 자가 시험이 BOX_UNPROVEN이면 3절, BROKEN·UNMEASURED면 3-2절. BOX_FAIL·NOT_CREATED면 첫 수정안 5절 그대로.

## 7. 결정 기록 (CLAUDE.md 93~95행 5칸, 카드 탭 뒤 하네스 원문에서 적음)

| 카드 메시지 id | 제안 id | 고른 선택지 | 탭 계정 id | 탭 시각(KST) |
|---|---|---|---|---|
| cmsg_0137MRzn9nuDvvQmVxm6WeX98BNXHtdr7h5SUkE7aBUzcs | gemini-d2box2-1215 | 0 '승인하고 오늘 진행'(권장) | user_01KuMGKfZu1SBYxtMmg4vAiH | 2026-12-15 18:35:41 |

## 8. 재검토 기록

- [등급 A] 조언(Fable · high) 1번 8건 — 결론 바뀜 5(계정 경계 대상을 9종 전부·UNMEASURED, T6.D 예외는 winerror 5만, NPKI 개인키·사장 문서 대상과 읽어지는 파일 고르기, PASS를 '대리 증명'으로 적음, BROKEN 행동 3-2절) · 정정 3(연결표 '바뀌는 행동' 두 줄, 첫 지시문 대신하는 범위 명시, 시험 범위·is_expected_user·NO_RESULT·T7 5) · 미반영 0. 키움 자리: 회사PC C:\ 바로 아래에 OpenAPI 폴더 없음(18시대 목록) → Program Files 이름 검색·없으면 ABSENT. (작업자 약 16만 토큰, 약 6.8분)
