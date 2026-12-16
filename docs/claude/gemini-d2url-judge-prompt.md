---
id: gemini-d2url-judge-prompt
title: "gemini-d2url (재검사 웹 주소 숫자) 독립 Judge (읽기 전용)"
date: 2026-12-16
class: "수동 경로 Judge(CLAUDE.md 152~155행). Builder와 다른 세션, 읽기만(시험 실행은 가능). 권장 Opus · xhigh"
source: "docs/claude/gemini-d2url-builder-prompt.md (본 저장소에서 읽기만 — 커밋 전일 수 있음)"
---

Builder worktree(브랜치 `worktree-gemini-d2url`, 기준 `6095cc704ef3bb0c15d59c3f8a2054c2ad797cd3` — 경로는 실행 스레드가 알려 줌)의 커밋을 읽고, Builder 지시문의 'Judge 확인 항목' 1~6을 항목마다 PASS/FAIL과 근거(파일:행)로 표에 쓴다. 더해서:

7. 반례를 직접 만들어 본다('주소 밖' = U2 토큰에 들지 않은 글자): 계좌번호 꼴 숫자(8자리 이상 또는 하이픈 묶음)가 주소 **밖**에 있는데 고친 재검사를 통과하는 글이 하나라도 있으면 FAIL. 시험 파일에 그 반례를 더하지 말고 보고서에 글과 결과만 적는다(시험 실행은 기존 명령으로).
8. 실행기(gemini_d2_runner.py 591행)와 넣기 도구(gemini_d2_feeder.py 416행)가 같은 `recheck`를 쓰므로 두 쪽 판정이 같아지는지 확인한다.
9. 새 위험은 '권고'로. 1~8 위반은 FAIL.

결과는 그 worktree의 `docs/claude/gemini-d2url-judge-report.md` 한 파일, 마지막 비지 않은 줄 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`. 보고 파일 밖은 고치지 않는다. 커밋 없음. ps1·스케줄러·agy·icacls 실행 없음. `python -c` 쓰지 않음.
