---
id: gemini-d2share-judge-prompt
title: "gemini-d2share (전용 계정 P3 다시 정하기) 독립 Judge (읽기 전용)"
date: 2026-12-21
class: "수동 경로 Judge(CLAUDE.md 152~155행). Builder와 다른 세션, 읽기만(시험·회귀표 실행은 가능). 권장 Opus · xhigh"
source: "docs/claude/gemini-d2share-builder-prompt.md · gemini-d2share-proposal-2026-12-21.md 2·10·14절 · gemini-d2share-xreview-2026-12-21.md (본 저장소에서 읽기만 — 커밋 전일 수 있음)"
---

Builder worktree(브랜치 `worktree-gemini-d2share`, 기준 `b98e6bc7ef5df743677ff5fb4cd21c0a75fdde4e` — 경로는 실행 스레드가 알려 줌)의 커밋을 읽고, Builder 지시문의 'Judge 확인 항목' 1~10을 항목마다 PASS/FAIL과 근거(파일:행)로 표에 쓴다. 더해서:

11. 교차 검토 필수 고침 F1~F4·F9·F10이 코드·시험에 들어갔는지 한 줄씩. 제안서 14절 D1~D8(교차 검토 뒤 지시문 단계에서 바꾼 것)이 절대 안전(계좌번호·주문표·비밀을 밖으로 내지 않음)을 지금보다 약하게 하는 곳이 있는지 따로 판정한다. 특히 '계좌' 낱말을 풀면서 새로 열리는 길(넓은 쪽 글에 손으로 친 번호)을 반례로 찾아본다.
12. 지금 큐 13건 회귀표 R을 Builder 스크립트 그대로 다시 돌려 출력이 같은지 본다. 새로 생긴 P3_*가 3건 이상이면 FAIL(제안서 10절).

결과는 그 worktree의 `docs/claude/gemini-d2share-judge-report.md` 한 파일, 마지막 비지 않은 줄 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`. 보고 파일 밖은 고치지 않는다. 커밋 없음. ps1·스케줄러·agy·icacls 실행 없음. 키움 도구·Spec 조회 없음. `python -c` 쓰지 않음. 반례를 찾는 임시 스크립트는 worktree 밖 임시 폴더에만 두고, 내용과 출력(규칙 이름·참거짓만)을 보고서에 붙인다.

다른 조각(gemini-d2he·gemini-d2tools 등)이 먼저 병합되어 이 브랜치를 다시 얹었으면, 기준 해시를 새 기준으로 바꿔 1~12를 모두 다시 본다.
