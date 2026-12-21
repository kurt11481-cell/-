---
id: gemini-d2share2-judge-prompt
title: "gemini-d2share2 (넓은 쪽 접은 사본·앞 가림·표지 변형 보완) 독립 Judge (읽기 전용)"
date: 2026-12-21
class: "수동 경로 Judge(CLAUDE.md 152~155행). Builder와 다른 세션, 읽기만(시험·회귀표·반례 스크립트 실행은 가능). 권장 Opus · xhigh"
source: "docs/claude/gemini-d2share2-builder-prompt.md · gemini-d2share-builder-prompt.md · gemini-d2share-proposal-2026-12-21.md 13·14절 · 앞 Judge 보고서 .claude/worktrees/gemini-d2share/docs/claude/gemini-d2share-judge-report.md (본 저장소·옛 worktree에서 읽기만 — 커밋 전일 수 있음)"
---

Builder worktree(브랜치 `worktree-gemini-d2share2`, 기준 `3020bbc558aae9a987ec80913854e36f67b6e44f`, 그 아래 기준 `b98e6bc7ef5df743677ff5fb4cd21c0a75fdde4e` — 경로는 실행 스레드가 알려 줌)의 새 커밋을 읽고, 보완 지시문의 'Judge 확인 항목' 1~9를 항목마다 PASS/FAIL과 근거(파일:행)로 표에 쓴다.

판정 잣대(이번에는 고를 몫을 남기지 않는다 — 보완 지시문 9번):
- FAIL: 1~8의 글자 기준 위반만. 곧 '막을 꼴' 33꼴과 '53꼴 밖에서 함께 정한 것'의 막음 중 하나라도 넓은 쪽(task·excerpt·source_note, '계좌 ' 앞 포함)에서 통과 · 3번 틀(범주 Cf·Me·Zs, TAB·LF·CR 밖 Cc, `FOLD_DROPS`, 물결 대시 U+301C·U+3030을 뺀 범주 Pd, `FOLD_DASHES`, 범주 Nd, `FOLD_MASKS`·`FOLD_MASK_RANGES`)으로 만든 번호가 하나라도 통과 · b98e6bc 또는 3020bbc 거절이 새 판에서 통과(유효한 일감 id 토큰만 예외) · 좁은 쪽 결과가 3020bbc와 다름 · 오탐 막이 ⓞ 중 하나라도 어느 자리에서든 거절 · 회귀표 R에서 3020bbc 대비 새 P3_* 1건 이상 · 시간 절의 세 글 중 3020bbc의 2배와 0.5초를 둘 다 넘는 글 · common 변경이 지시문 diff와 다름(S11 docstring 4곳 제외) · 6~8 위반.
- 권고(FAIL 아님): 받은 틈(지시문 표와 '53꼴 밖' 줄 — 까닭이 사실인지만 확인, 막혀 있어도 FAIL 아님), 3번 틀 밖의 새 꼴(그 꼴과 막을 때의 오탐 예를 함께), 다른 글의 시간 배수.

결과는 그 worktree의 `docs/claude/gemini-d2share2-judge-report.md` 한 파일, 마지막 비지 않은 줄 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`. 보고 파일 밖은 고치지 않는다. 커밋 없음. ps1·스케줄러·agy·icacls 실행 없음. 키움 도구·Spec 조회 없음. `python -c` 쓰지 않음. 반례를 찾는 임시 스크립트는 worktree 밖 임시 폴더에만 두고, 내용과 출력(규칙 이름·참거짓만)을 보고서에 붙인다. 큐 파일 글·숫자는 출력하지 않는다.

다른 조각(gemini-d2he·gemini-d2tools 등)이 먼저 병합되어 이 브랜치를 다시 얹었으면, 기준 해시를 새 기준으로 바꿔 1~9를 모두 다시 본다.
