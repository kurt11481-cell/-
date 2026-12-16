---
id: gemini-d2fix2-judge-prompt
title: "gemini-d2fix2 (expect.json 고침) 독립 Judge (읽기 전용)"
date: 2026-12-16
class: "수동 경로 Judge(CLAUDE.md 152~155행). Builder와 다른 세션, 읽기만(시험 실행은 가능). 권장 Opus · xhigh"
source: "docs/claude/gemini-d2fix2-builder-prompt.md (본 저장소에서 읽기만 — 커밋 전일 수 있음)"
---

Builder worktree(브랜치 `worktree-gemini-d2fix2`, 기준 `b0aa64f242d11aaff7350bca8258ed81550e8eb9` — 경로는 실행 스레드가 알려 줌)의 커밋을 읽고, Builder 지시문의 'Judge 확인 항목' 1~7을 항목마다 PASS/FAIL과 근거(파일:행)로 표에 쓴다. 더해서:

8. 고친 ps1로 만들 expect.json이 실행기 `read_json_file`(65,536바이트·utf-8-sig)과 `compare_expect`에 그대로 읽히는지 정적으로 따라간다(인코딩 `$Utf8`, ConvertTo-Json 깊이, 빈 배열·원소 1개 배열이 배열로 남는지 — Windows PowerShell 5.1 기준). 1개짜리 배열이 글자 하나로 풀리는 길이 있으면 FAIL. 또 ⓐ transient_ok 방어와 그 시험 ⓑ 자가 확인이 크기→파싱 순서이고 파싱 예외가 `EXPECT_BAD`로 감 ⓒ 배열 확인이 `@()`·파이프로 가려지지 않음 ⓓ ps1이 ASCII로 남음 — 하나라도 아니면 FAIL.
9. 새 위험은 '권고'로. 1~8 위반은 FAIL.

결과는 그 worktree의 `docs/claude/gemini-d2fix2-judge-report.md` 한 파일, 마지막 비지 않은 줄 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`. 보고 파일 밖은 고치지 않는다. 커밋 없음. ps1·스케줄러·agy·icacls·LSA·whoami 실행 없음. `python -c` 쓰지 않음.
