# 수정안 gemini-d2fix-1215 — Donghan2 일감 자동 실행 켜기 전 고침 (수동 경로)

- 부딪히는 결정(active-decisions 'gemini-d2' 검색 2026-12-15 23시대 KST): `gemini-d2-auto-1215`(254행). 그 결정의 본 조각(병합 2721e98)에 Judge 2 권고를 넣는 고침이라 그 결정을 따른다. 사전 등록 고정값(kind·한도·잣대)은 바꾸지 않는다.
- 근거: Judge 2 보고 `docs/claude/gemini-d2-judge2-report.md` 4절 · 손넘김 /mnt/project-files/handoff/2026-12-15-gemini-d2-tools.md 덧붙임 9 ④(1).
- 일 등급 A(권한 경로·예약 실행 코드). 기준 codex/master-recovery-expansion `cf68485`(2721e98 포함). 이 문서는 승인이 아니다(5절).

## 1. 왜 지금

켜기(limits.json) 전이라 실행기는 STOP·LIMITS_MISSING으로 아무것도 보내지 않는다. 켠 뒤에는 '도구가 돌았을 수 있는데 걸쇠가 안 남는' 길이 하나라도 있으면 다음 일감이 그대로 나간다. 그 길 셋을 켜기 전에 닫는다.

```
지금(본 조각)                         고친 뒤
자식 실행                             자식 실행
  ↓ 검사                                ↓ 검사 ─ 예외 → 걸쇠 CHECK_FAILED
  ↓ out 쓰기 ─ 실패하면 걸쇠 없음         ↓ 걸쇠 먼저
  ↓ 걸쇠                                ↓ out 쓰기
다음 실행: RUNNING만 남음               다음 실행: RUNNING만 남음
  → 15~30분은 그냥 두고 다음 일감 보냄     → 나이 무관 걸쇠 CRASHED, 보냄 0
```

## 2. 넣는 것 (Builder 지시문 docs/claude/gemini-d2fix-builder-prompt.md F1~F10)

| # | 권고 | 고침 | 무게 |
|---|---|---|---|
| F1 | N1 | 걸쇠를 out 쓰기보다 먼저 | 중간 |
| F2 | N1 보강 | RUNNING 뒤 어디서든 예외, 또는 실행 도구가 예외를 삼킨 빈 결과 → 걸쇠 CHECK_FAILED | 중간 |
| F3 | N1 보강 | RUNNING만 남은 폴더(중단·재부팅) → 나이 무관 걸쇠 CRASHED, 보냄 0. 정리는 STOP·LATCHED 중에도 돌아 한 사고에 승인 1번 | 중간 |
| F4 | N3 | 하루 1번 usage 자식 무결성 이상 → 같은 걸쇠 | 낮음 |
| F5 | N4 | 설정·에이전트 파일 바뀜은 실패 길에서도 TOOL_RAN | 낮음 |
| F6 | N5 | 실패 길 시험(AUTH·NO_RESULT·훅 바뀜) | 낮음 |
| F7 | N2 | --preflight `group=OK/MISSING/UNKNOWN`(install.json group_sid) | 낮음 |
| F8 | R7 | 등록 때 bin ACL 읽기 확인, 쓰기 권한 보이면 등록 전 멈춤 | 낮음 |
| F9 | R8 | 실패 줄 이름 REGISTER_FAILED로 통일 | 낮음 |
| F10 | R10 일부 | 시험 한글 단언 고침·0바이트 공개 파일 반려·큐 id 90~99 예약 | 낮음 |

남는 운영 비용: F2·F3 걸쇠가 걸리면 사장이 새 limits(더 늦은 approved_kst)를 쓰기 전까지 멈춘다. 재부팅·로그아웃·Windows 업데이트 때 일감이 돌던 경우도 멈춤에 든다(안전 쪽으로 기움). 그래서 PC를 끄기 전 heartbeat state가 RUNNING이 아닌지 본다.

## 3. 넣지 않는 것과 이유

- R2(기대 목록을 전용 계정이 같게 보나) = 코드 아님 → V 실측 첫 줄에서 `--preflight`의 `expect=OK`로 판정.
- R9(켜기 전 heartbeat 상태 문구) = 코드 아님 → V 실측 문구를 `LIMITS_MISSING`·`LATCHED`·`STOP_SEEN` 모두 정상으로.
- R6(넣기 도구 IN_EXISTS 반복) = 로그 소음, 보낸 것 없음. V 실측에서 한 번 보고 다시 판단.
- R10 나머지(archive_old 범위, prev 5개 한도) = 7일 뒤 일·설계 값이라 켜기와 무관. N6(보고서 정리) = 문서.

## 4. 길·순서와 사장 할 일

```
착수 카드 탭 (사장)
  ↓
Builder (Opus, worktree-gemini-d2fix, 기준 cf68485) → 별도 Judge (Opus · xhigh)
  ↓ PASS
사장 PowerShell 병합 1줄 (gemini-d2fix-merge-<날짜>.ps1)
  ↓
전용 계정 창: --preflight 1줄 → expect=OK 먼저 확인 (재등록이 기대 목록을 그 순간 상태로 다시 굽기 때문)
  ↓
사장 관리자 창 1줄 (전용 계정 로그인 상태): register_gemini_d2_tasks.ps1 -MergeCommit <새 병합>
  (실행기 bin 사본·install.json·expect.json 다시 씀, STOP 2개 그대로, limits.json 안 씀. 중간 실패면 실행기 작업은 꺼진 채 남음)
  ↓
전용 계정 창: --preflight 1줄 → group= 줄이 나오면 새 판, group=OK·expect=OK 확인
  ↓
V1~V11 실측 + 24시간 EXPECT_CHANGED 0(재등록 시각부터 다시 셈) → 켜기 카드
```

실행기는 `git show <MergeCommit>`로 만든 bin 사본이라 재등록을 건너뛰면 옛 코드로 돈다 — 그래서 재등록은 필수. 넣기 도구는 저장소 작업 트리에서 돌아 F10ⓑⓒ는 병합 즉시 적용된다. 되돌리기: `git revert -m 1 <병합>` + 재등록(옛 판으로).

## 5. 결정 기록

| 카드 메시지 id | 제안 id | 고른 선택지 | 탭 계정 id | 탭 시각(KST) |
|---|---|---|---|---|
| cmsg_0137MRzn9nuDvvQmVxm6WeX9QfpfVX1QkmFuttV5PcoLBt | gemini-d2fix-1215 | 0 '승인하고 착수 (권장)' — 질문 'Gemini 자동 실행 켜기 전 고침(걸쇠 보강 10건) 개발을 착수할까요?' | user_01KuMGKfZu1SBYxtMmg4vAiH | 2026-12-16 00:12:33 |

뜻: Builder·별도 Judge·병합 스크립트 준비까지. 병합은 사장 PowerShell, 재등록은 사장 관리자 창, 켜기는 V1~V11 뒤 따로 카드.

## 6. 연결표 (지침 8절)

| 칸 | 내용 | 상태 |
|---|---|---|
| 자료 | 실행기 meta·걸쇠 파일·heartbeat | 연결(본 조각 그대로) |
| 읽는 점검 | gates의 active_latches(걸쇠 → 보냄 0) | 연결 |
| 바뀌는 행동 | 새 걸쇠 3종(CHECK_FAILED·CRASHED·usage 무결성)도 같은 길로 보냄 0 | 연결 |
| 끊김 알림 | 걸쇠·heartbeat → 사장실 | 끊김(본 조각과 같음: 결과 모음 heartbeat 1줄, 켜기 카드와 같은 날 예약 변경 카드) |

## 7. 재검토 기록

- [등급 A] 조언(Fable · high) 1번 8건(지시문·Judge 지시문과 함께) — 결론 바뀜 2(RUNNING-only 폴더는 나이 무관 걸쇠·정리는 gates와 무관하게 돎) · 정정 6(걸쇠 재확인 자리, F7 판정을 SID 문자열로, F8을 PY 검사 꼴·8-enable 전으로, 재등록 사실 3개, 삼킨 예외 Outcome 걸쇠, 작은 문안) · 미반영 0. 원문 확인: runner 376·687~691, ps1 279~286·311~322·435~452, gw 4393~4398. (작업자 약 21만 토큰, 약 7.9분)
