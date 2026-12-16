---
id: gemini-d2hold-judge-prompt
title: "gemini-d2hold (멈춤 셈 창·도구 묶음, 알림 작업 이름 꼴, projects 파일, 주소 정규식 ASCII) 독립 Judge (읽기 전용)"
date: 2026-12-16
class: "수동 경로 Judge(CLAUDE.md 152~155행). Builder와 다른 세션, 읽기만(시험 실행은 가능). 권장 Opus · xhigh"
source: "docs/claude/gemini-d2hold-builder-prompt.md, docs/claude/gemini-d2hold-proposal-2026-12-16.md 3절 (본 저장소에서 읽기만 — 커밋 전일 수 있음)"
---

Builder worktree(브랜치 `worktree-gemini-d2hold`, 기준 `f42823b7d0ec69c6613bfd215a7e6f785fdb640e` — 경로는 실행 스레드가 알려 줌)의 커밋을 읽고, Builder 지시문의 'Judge 확인 항목' 1~8을 항목마다 PASS/FAIL과 근거(파일:행)로 표에 쓴다. 더해서:

9. 수정안 3절 불변식 1~3을 시험 출력으로 확인한다(이번 시범 창의 Hydrogen 멈춤이 이 고침으로 풀리는 길이 하나라도 있으면 FAIL — 예: approved_kst로 창을 나눔, 창 밖 판정이 시작 시각 없는 결과를 뺌).
10. 넣기 도구(holds)와 결과 모음 거울(`docs/claude/scheduled-prompts/room-digest/gemini_d2_line.py` 185~219행)이 이번 창 자료에서 같은 판정을 내는지 읽어서 확인하고, 다음 창부터 달라지는 점을 '권고'로 적는다(그 스크립트는 고치지 않는다).
11. 새 위험은 '권고'로. 1~10 위반은 FAIL.

결과는 그 worktree의 `docs/claude/gemini-d2hold-judge-report.md` 한 파일, 마지막 비지 않은 줄 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`. 보고 파일 밖은 고치지 않는다. 커밋 없음. ps1·스케줄러·agy·icacls 실행 없음. `python -c` 쓰지 않음.
