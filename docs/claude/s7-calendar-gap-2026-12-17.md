---
id: s7-calgap-1217
date: 2026-12-17 KST
type: 진단(읽기만) — 고침 안건
grade: A(코어 입력에 닿음)
---

# 새 매수 멈춤(S7 fail-closed)의 진짜 원인 — 2027 달력 교체 뒤 '판 종목' 종가 기록 2개가 옛 달력에 묶임

## 1. 결론
- 12/16·12/17 자동 코어 결과가 HOLD(`G1_S7_FAIL_CLOSED:hwm_line_or_pause_state_missing_or_corrupt`)로 바뀐 것은 계좌 하락·상태 파일 손상이 아니다.
- 12/15 10:06 KST 2027 달력 활성화(커밋 cfe3bea, 달력 2421eeb7… → 9ae0810f…) 뒤, 이미 판 종목 MVLL·NBIS의 종가 기록 파일이 옛 달력 해시를 그대로 갖고 있어 `CLOSE_HISTORY_CALENDAR_MISMATCH`로 무효 처리됐다.
- 그 결과 고점 기준일 10/01(당시 MVLL·NBIS 보유)의 계좌 평가액을 못 구해 `EQUITY_GAP:2026-10-01:MVLL,NBIS` → 검토선 상태 UNVERIFIED → 새 매수·추가 멈춤(안전 쪽으로 닫힘).
- 지금 돈 영향: 없음에 가깝다. 매수 후보(BE·DELL 등)는 회복 관문(RG2·RG3 미충족)에도 막혀 있어 이 멈춤이 없어도 오늘 매수 주문표는 나오지 않는다(LATEST_DECISION.json buy_requirements). 단 관문이 열리는 날엔 이 멈춤이 매수를 막는다.

## 2. 근거(원문 위치)
- workspace/outputs/auto-core/2026-12-15/decision.json status OK / 2026-12-16·12-17 HOLD.
- workspace/outputs/auto-core/2026-12-15/s7/2026-12-14/portfolio-exposure-review.20261214T224511329905Z.json: 달력 2026-09-03.1(2421eeb7…), MVLL·NBIS 종가 기록 OK, 검토선 EVALUATED.
- workspace/outputs/auto-core/2026-12-17/s7/2026-12-16/portfolio-exposure-review.20261216T224515706452Z.json: 달력 2026-12-13.1(9ae0810f…), MVLL·NBIS `INVALID CLOSE_HISTORY_CALENDAR_MISMATCH`, review_lines.reasons `EQUITY_GAP:2026-10-01:MVLL,NBIS`.
- manage-us-stock-strategy/scripts/run_portfolio_exposure_review.py 340~341행(달력 해시가 다르면 무효), 344행(다시 만들기는 해시가 같을 때만 시도).
- manage-us-stock-strategy/scripts/auto_core.py 327~345행 update_history: 코어는 지금 보유·대상 종목만 새 달력으로 다시 만든다 → 판 종목은 남는다.
- portfolio_exposure.py 787~805행: 빠진 종가는 건너뛰지 않음(D5, 고점을 낮춰 보지 않기 위함) — 설계대로 닫힌 것.

```
2027 달력 켜짐 (12/15 10:06)
  │
  ▼
보유 종목 종가 기록 = 새 달력으로 다시 만들어짐
판 종목 MVLL·NBIS 기록 = 옛 달력 그대로
  │
  ▼
10/01 계좌 평가액 계산 불가
  │
  ▼
새 매수·추가 멈춤 (안전 쪽 닫힘)
```

- 12/17 09:5x KST 종가 기록 23개 대조: 옛 달력(2421eeb7)에 묶인 것은 MVLL(마지막 10/20)·NBIS(10/21)·NTSK(12/04, 관심 명단에서 빠진 뒤 갱신 안 됨) 3개. 나머지 20개는 새 달력(9ae0810f). 저장 페이지 MVLL 40개·NBIS 41개 있음. NTSK는 지금 멈춤 원인은 아니나 다시 쓰일 때 같은 문제.

## 3. 고칠 길(제안)
- 길 1(권장): 저장된 키움 페이지(workspace/outputs/regular-session-closes/pages/MVLL·NBIS)로 두 기록을 새 달력으로 다시 만든다(`regular_session_close_history.py build --update`와 같은 함수, 종가 값은 바뀌지 않아야 함 — 바뀌면 멈추고 보고). 그리고 같은 일이 다음 달력 교체(cal-2028) 때 또 생기지 않게, 코어가 '검토 기간 안에 보유했던 판 종목' 기록도 함께 다시 만들도록 고친다. 코어 입력에 닿으므로 수동 경로(지시문 → Builder → 별도 Judge → 사장 터미널 병합) + H1 시험.
- 길 2: 두 파일만 손으로 다시 만들기(코드 고침 없음). 빠르지만 cal-2028 때 반복.
- 길 3: 그대로 둠. 관문이 열리기 전까지 실제 영향 없음. 관문 열리는 날 막힘 위험.

## 4. 결론을 바꿀 조건
- 페이지로 다시 만든 MVLL·NBIS 종가가 옛 기록과 1건이라도 다르면 이 진단은 '달력만의 문제'가 아니므로 멈추고 다시 본다.

## 5. 하지 않은 것
- 파일 쓰기·스크립트 실행·코어 실행 없음(읽기만).

## 6. 사장 결정 기록
- 2026-12-17 09:45:24 KST 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9NTRL63VSxDe3hgbcFDow3P 선택지 0 '근본 고침 지시문 준비'(누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH). 범위 = 지시문 쓰기까지. 착수·병합은 각각 다시 카드.
- 지시문을 쓰며 고치는 자리를 정함: 종가 기록 파일을 다시 쓰는 대신, 읽는 쪽(run_portfolio_exposure_review.py)이 달력 해시만 다르면 저장 페이지로 새 달력으로 다시 만들어 같을 때만 쓴다(파일 쓰기 0, 다음 달력 교체에도 자동 적용). 지시문 docs/claude/s7-calgap-builder-prompt.md · s7-calgap-judge-prompt.md.
- 근거 보강(12/17): 두 달력 조각의 2026 세션 251행 동일.
- 착수 승인(CLAUDE.md 85~101행 카드 탭 기록): 2026-12-17 09:55:13 KST 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9T4SgsPo1jgg3k5seEK28ar, 제안 s7-calgap(docs/claude/s7-calgap-builder-prompt.md), 고른 항목 0 '오늘 착수', 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH(프로젝트 주인). 같은 날 1회. 범위 = 이 스레드가 Builder worktree와 별도 읽기 전용 Judge를 띄움. 병합은 사장 PowerShell 한 줄.
- Builder c34f306(worktree-s7-calgap, 기준 02047d9) → 별도 Judge PASS(10항목, 권고 A1 폴더 확인 한 번만·A2 넷째 시험 명령 고침·A3 다시 만듦 표시). Judge 운영 자료 읽기 대조(10:07 KST): 고친 코드에서 MVLL·NBIS·NTSK 모두 OK, 미확인 0.
- 병합 승인: 2026-12-17 10:10:52 KST 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9WprVkBtcHsA3ADyQw1HtKR '오늘 병합', 같은 계정. 병합 = 사장 PowerShell 한 줄 docs/claude/s7-calgap-merge-2026-12-17.ps1(sha256 b117662f…, 오늘 KST만).
