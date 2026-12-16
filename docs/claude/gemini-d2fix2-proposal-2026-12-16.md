# 수정안 gemini-d2fix2-1216 — 기대 목록(expect.json) 고침 (수동 경로, 작은 조각)

- 부딪히는 결정(active-decisions 'gemini-d2' 검색 2026-12-16 09시대 KST): `gemini-d2-auto-1215`(254행). 그 결정의 본 조각 설치 스크립트 버그 고침이라 그 결정을 따른다. 사전 등록 고정값·kind·한도는 바꾸지 않는다.
- 근거: 2026-12-16 09:49 KST 전용 계정 창 `--preflight` → `expect=EXPECT_MISSING`. `C:\gemini-d2-bin\expect.json` 3,949,101바이트(12/15 23:02 재등록 때 생성), startup 칸이 PowerShell 객체째로 직렬화됨. 실행기는 65,536바이트 넘는 파일을 읽지 않음(gemini_d2_common.py 186~194행).
- 영향: 켜도 실행기는 EXPECT_MISSING으로 쉼(보냄 0, 닫힌 쪽 실패). 그러나 이 상태로는 켤 수 없고 V 실측도 못 함. V0 때는 한도 검사(LIMITS_MISSING)에서 먼저 멈춰 드러나지 않았음.
- 일 등급 A(권한 경로 설치 스크립트). 기준 b0aa64f. 이 문서는 승인이 아니다(3절).

## 1. 고칠 것 (Builder 지시문 docs/claude/gemini-d2fix2-builder-prompt.md G1~G4)

| # | 고침 |
|---|---|
| G1 | 등록 스크립트가 시작 폴더 이름(필요하면 작업·Run 이름도)을 순수 글자로 적음 |
| G2 | 쓴 직후 크기 64KB 이하·형식·원소 글자 확인, 아니면 EXPECT_BAD로 켜기 전 멈춤 |
| G3 | 실행기 비교가 글자 아닌 원소(transient_ok 포함)에서 예외·잘못된 걸쇠 대신 EXPECT_MISSING/UNKNOWN 쉼 |
| G4 | 시험 |

## 2. 길·순서

```
착수 카드 탭 → Builder(worktree-gemini-d2fix2, 기준 b0aa64f) → 별도 Judge → 사장 병합 1줄
  → 관리자 창 재등록(전용 계정 로그인 상태, 새 병합 해시) → 출력에 'expect.json bytes=… startup=…' 줄
  → 전용 계정 창 --preflight: group=OK · expect=OK (R2: 관리자와 전용 계정이 같은 작업 목록을 보는지 여기서 판정)
  → V1~V11 실측, 24시간 EXPECT_CHANGED 0(재등록 시각부터) → 켜기 카드
```

expect=EXPECT_CHANGED가 나오면 R2(작업 목록 보이는 범위 차이) 또는 Run/RunOnce 기본값 이름 차이(PowerShell `(default)` 대 실행기 `''`, ps1 237행·runner 149행) 중 하나이니, 어느 칸이 다른지 먼저 보고 멈춘다. 지금 기대 목록의 run 칸에는 기본값이 없다(12/16 09:5x 읽은 파일).

## 3. 결정 기록

| 카드 메시지 id | 제안 id | 고른 선택지 | 탭 계정 id | 탭 시각(KST) |
|---|---|---|---|---|
| cmsg_0137MRzn9nuDvvQmVxm6WeX9PPQLNJokYwQtM23KsWbRdq | gemini-d2fix2-1216 | 0 '승인하고 착수 (권장)' — 질문 '재등록 전에 기대 목록 파일 버그 고침(작은 조각)을 착수할까요?' | user_01KuMGKfZu1SBYxtMmg4vAiH | 2026-12-16 10:19:40 |

뜻: Builder·별도 Judge·병합 스크립트 준비까지. 병합은 사장 PowerShell, 재등록은 사장 관리자 창.

## 4. 재검토 기록

- [등급 A] 조언(Fable · medium) 1번 6건 — 결론 바뀜 1(transient_ok 방어) · 정정 5(크기→파싱 순서·ReadAllText, `-is [array]` 직접, 나머지 칸 안전 근거, Judge 8 보강·ASCII, EXPECT_CHANGED 원인 둘) · 미반영 0. 원문 확인: runner 297행, ps1 446~447행.
