---
id: gemini-d2he-judge-prompt
title: "gemini-d2he (모델 이름 규칙 헬륨 계열, 1단계) 독립 Judge (읽기 전용)"
date: 2026-12-21
class: "수동 경로 Judge(CLAUDE.md 152~155행). Builder와 다른 세션, 읽기만(시험 실행은 가능). 권장 Opus · xhigh"
source: "docs/claude/gemini-d2he-builder-prompt.md, docs/claude/gemini-d2he-proposal-2026-12-21.md 3절 (본 저장소에서 읽기만 — 커밋 전일 수 있음)"
---

Builder worktree(브랜치 `worktree-gemini-d2he`, 기준 `b98e6bc7ef5df743677ff5fb4cd21c0a75fdde4e` — 경로는 실행 스레드가 알려 줌)의 커밋을 읽고, Builder 지시문의 'Judge 확인 항목' 1~8을 항목마다 PASS/FAIL과 근거(파일:행)로 표에 쓴다. 더해서:

9. 수정안 3절 불변식 1~4를 시험 출력과 코드 읽기로 확인한다. 지금 kind 표(`gemini-d2-kinds.json`, 바뀌지 않음)로 넣기 도구의 멈춤 판정이 기준과 달라지는 입력이 하나라도 있으면 FAIL.
10. 이 커밋이 병합되면 즉시 바뀌는 것(넣기 도구는 저장소 파일을 그대로 씀)과 재등록 때 바뀌는 것(runner는 bin 사본)을 한 줄씩 적는다. 지금 kind 표로는 둘 다 '없음'이어야 한다.
11. 새 위험은 '권고'로. 1~10 위반은 FAIL.

결과는 그 worktree의 `docs/claude/gemini-d2he-judge-report.md` 한 파일, 마지막 비지 않은 줄 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`. 보고 파일 밖은 고치지 않는다. 커밋 없음. ps1·스케줄러·agy·icacls 실행 없음. `python -c` 쓰지 않음. 반례를 찾는 임시 스크립트는 worktree 밖 임시 폴더에만 두고, 내용과 출력을 보고서에 붙인다.

다른 조각(gemini-d2tools 등)이 먼저 병합되어 이 브랜치를 다시 얹었으면, 기준 해시를 새 기준으로 바꿔 1~6·9를 모두 다시 본다.
