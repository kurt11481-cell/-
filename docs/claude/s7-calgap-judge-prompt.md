---
id: s7-calgap-judge-prompt
title: "s7-calgap (달력 해시만 다른 종가 기록 다시 만들기 대조) 독립 Judge (읽기 전용)"
date: 2026-12-17
class: "수동 경로 Judge(CLAUDE.md 152~155행). Builder와 다른 세션, 읽기만(시험 실행은 가능). 권장 Opus · xhigh"
source: "docs/claude/s7-calgap-builder-prompt.md (본 저장소에서 읽기만)"
---

Builder worktree(브랜치 `worktree-s7-calgap` — 경로와 기준 해시는 실행 스레드가 알려 줌)의 커밋을 읽고, Builder 지시문의 'Judge 확인 항목' 1~6을 항목마다 PASS/FAIL과 근거(파일:행)로 표에 쓴다. 더해서:

7. 반례를 만들어 본다: 저장 페이지에서 이 실행의 달력으로 다시 만들 수 없는 종가(바뀐 종가·빠진 세션·더한 세션·다른 꼬리표)가 해시만 다른 기록을 통해 OK로 들어오는 길이 하나라도 있으면 FAIL. 반례는 worktree 밖 임시 폴더의 임시 시험 파일로 unittest를 돌려 확인하고 끝나면 지운다(worktree 변경 0). 못 돌린 반례는 코드 추적 근거(파일:행)로 적는다.
8. `score_decision_journal.py`가 같은 함수를 쓰므로 그쪽 판정이 같은 방향으로만 바뀌는지(검사 약화 0) 확인한다.
9. 고점 규칙 D5(portfolio_exposure.py 787~805행: 빠진 종가는 건너뛰지 않음)와 `_sold_symbol_gap` 조건이 그대로인지 확인한다.
10. 새 위험은 '권고'로. 1~9 위반은 FAIL.

결과는 그 worktree의 `docs/claude/s7-calgap-judge-report.md` 한 파일, 마지막 비지 않은 줄 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`. 보고 파일 밖은 고치지 않는다. 커밋 없음. `python -c` 쓰지 않음.

## 조언 기록
- [등급 A] 조언(Fable) 8건 — 결론 바뀜 0 · 정정 8 · 미반영 0 (2026-12-17, 작업자 약 15만 토큰·5.6분). 반영 위치: builder 지시문 source·기준·R2 달력 B·ⓖⓗ·시험 명령·연결표 ③④·H1·병합 뒤 확인, 이 파일 7번.
