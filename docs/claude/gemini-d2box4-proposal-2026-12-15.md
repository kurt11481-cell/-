# 수정안 gemini-d2box4-1215 — 상자 생성 실패 고침 + Donghan2 읽기 차단(Z6) (수동 경로)

- 부딪히는 결정(active-decisions 'gemini-d2' 검색 2026-12-15 20시대 KST): `gemini-d2-auto-1215`(254행) — 켜기가 아니라 측정·차단 고침이라 부딪히지 않는다.
- 근거: 2026-12-15 20:18 KST 사장 자가 시험 출력. 관리자 창 `ABSENT kiwoom`·`BATCH_RIGHT=granted`. Donghan2 창 `S4U_REGISTER_FAILED hr=0x80131500` → `logon=Interactive`, `verdict=BOX_NOT_CREATED stage=create win32_error=203`, `ACCOUNT_BOUNDARY: BROKEN token,brain,z6work,z6room,z6backup`(repo·owner는 막힘).
- 일 등급 A. 기준 codex/master-recovery-expansion fd53151. 이 문서는 승인이 아니다(6절).

## 1. 무엇이 틀렸나

1. 상자 생성 오류 203(ERROR_ENVVAR_NOT_FOUND): 상자에 넘기는 환경 블록이 SystemRoot·SYSTEMDRIVE뿐이다. 사용자 지정 환경 블록에서 TEMP·TMP 같은 값이 없으면 203이 난다는 기록이 있다(rappct 개발 노트, https://docs.rs/crate/rappct/latest/source/CLAUDE.md) — 원인은 **확인 필요**, Builder가 실제 호출 한 번으로 확인한다.
2. S4U 등록 실패: 사유 글자를 찍지 않아 원인을 모른다(hr=0x80131500은 일반 예외 코드).
3. 계정 경계 깨짐(설계 xreview Z6가 이미 짚은 것): Donghan2가 기존 글 창구 워커의 agy 로그인 토큰(`C:\gemini-work\home\...\antigravity-oauth-token`), brain 기록, `C:\gemini-work\secret-paths.txt`, `C:\gemini-room`, `C:\GeminiSetupBackup-20261215`를 읽는다.

## 2. 고치는 것

```
(지금 바로) 관리자 창: gemini-d2-z6-acl-2026-12-15.ps1
  → Donghan2 SID 하나에 읽기 거부: C:\gemini-work\home, C:\gemini-work 안 bin·home 밖 항목, C:\gemini-room, C:\GeminiSetupBackup-20261215
  → 바꾸기 전 ACL을 C:\gemini-d2-state\z6-acl-backup-<시각>\ 에 저장
(개발) d2box4: 상자 환경에 시작용 값 8개 · S4U 실패 사유 출력 · 시작 실패도 Interactive로 · 옛 인자 파일 지움
(병합 뒤) 관리자 창 1줄 + Donghan2 창 1줄 다시
```

- `C:\gemini-work\bin`(agy.exe)은 막지 않는다(자가 시험 T4 대조가 Donghan2로 agy를 시작해 봄).
- 되돌리기: 대상마다 `icacls <대상> /remove:d *<Donghan2 SID>`(스크립트가 줄을 출력). 코드는 `git revert -m 1 <병합>`.

## 3. 결과를 보고 하는 일

- `BOX_PASS` + `ACCOUNT_BOUNDARY: HOLDS` → 본 자동화 조각 착수.
- `BOX_UNPROVEN`·`BROKEN`·`UNMEASURED` → gemini-d2box2-proposal 3절·3-2절 그대로(켜기 카드 없음).
- S4U 실패 사유가 '사용자 자신은 S4U 등록 불가' 종류면, 본 조각은 Interactive 작업 + Donghan2 로그온 유지(연결 끊김 상태)로 설계를 바꾸는 카드를 올린다.

## 4. 길·조건

Builder → 새 Judge → 사장 PowerShell 병합(`gemini-d2box4-merge-2026-12-15.ps1`, Judge 뒤 씀, 같은 날 잠금). 하지 않음: 켜기, 일감 연결, 암호 설정, bin 차단.

## 5. 연결표 (지침 8절)

| 칸 | 내용 | 원문 | 상태 |
|---|---|---|---|
| 자료 | ACL 스크립트 출력·두 창 결과 줄 | gemini-d2-z6-acl-2026-12-15.ps1·두 ps1(줄은 Builder 보고) | 연결(구현 뒤) |
| 읽는 점검 | 이 문서 3절 | 이 문서 | 연결 |
| 바뀌는 행동 | 본 조각 착수 / 설계 바꾸기 카드 / 켜기 멈춤 | 이 문서 3절·gemini-d2box2-proposal 3절 | 연결 |
| 끊김 알림 | 출력 → 실행 스레드가 사장실 보고 | 같은 파일 | 연결(1회, 사람 보고) |

## 6. 결정 기록

| 카드 메시지 id | 제안 id | 고른 선택지 | 탭 계정 id | 탭 시각(KST) |
|---|---|---|---|---|
| cmsg_0137MRzn9nuDvvQmVxm6WeX9Pqsqw2eXCwrQQPn87aq3Nn | gemini-d2box4-1215 | 0 '승인하고 오늘 진행 (권장)' — 질문 '상자 생성 고침(d2box4)과 Donghan2 읽기 차단을 오늘 진행할까요?' | user_01KuMGKfZu1SBYxtMmg4vAiH | 2026-12-15 20:22:51 |

## 7. 재검토 기록

- 조언 생략(이유: 사장 19:49 '낭비 없게' 지시, 원인이 실측 출력으로 좁혀짐, 독립 Judge가 점검). 등급 A.
