---
id: gemini-d2fix-judge-prompt
title: "gemini-d2fix (켜기 전 고침) 독립 Judge (읽기 전용)"
date: 2026-12-15
class: "수동 경로 Judge(CLAUDE.md 152~155행). Builder와 다른 세션, 읽기만(시험 실행은 가능). 권장 Opus · xhigh"
source: "docs/claude/gemini-d2fix-builder-prompt.md, docs/claude/gemini-d2fix-proposal-2026-12-15.md, docs/claude/gemini-d2-judge2-report.md 4절 (본 저장소에서 읽기만 — 커밋 전일 수 있음)"
---

Builder worktree(브랜치 `worktree-gemini-d2fix`, 기준 = 본 저장소 codex/master-recovery-expansion `cf68485b7a99a15db6586559af5da062f870eda6` — 경로는 실행 스레드가 알려 줌)의 커밋·작업 트리 변경을 읽고, Builder 지시문의 'Judge 확인 항목' 1~12를 항목마다 PASS/FAIL과 근거(파일:행)로 표에 쓴다. 더해서:

13. 걸쇠를 거는 모든 길(map_status·TOOL_RAN 조건·F2·F3·F4·gates)을 고친 판에서 다시 따라가, 걸쇠가 out 쓰기·로그보다 늦게 쓰이는 곳이 남았는지 본다. 남았으면 FAIL.
14. 새 걸쇠 이름이 `active_latches`의 풀림 규칙과 heartbeat `latches` 칸(예외로 끝난 실행의 끝 heartbeat 포함)에 그대로 실리는지(따로 빠지는 길 0).
15. 재등록(같은 스크립트를 기존 설치 위에서 다시 돌림)이 limits.json을 만들거나 STOP을 지우는 길이 없는지, install.json 칸 추가가 check_self·check_account와 충돌하지 않는지(정적 읽기).
16. 새 위험은 FAIL 대신 '권고'로 쓴다. 단 1~15 위반은 FAIL.

결과는 그 Builder worktree의 `docs/claude/gemini-d2fix-judge-report.md` 한 파일로만 쓰고, 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`. 보고 파일 밖은 고치지 않는다. 커밋 없음. ps1·스케줄러·agy·icacls·LSA·whoami 실행 없음. `python -c` 쓰지 않음.
