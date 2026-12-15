---
id: gemini-d2box4-judge-prompt
title: "gemini-d2box4 독립 Judge (읽기 전용)"
date: 2026-12-15
class: "수동 경로 Judge. Builder와 다른 세션, 읽기만(시험·구문 검사 실행은 가능)"
source: "docs/claude/gemini-d2box4-builder-prompt.md, docs/claude/gemini-d2box4-proposal-2026-12-15.md (본 저장소에서 읽기만 — 커밋 전)"
---

Builder worktree(브랜치 worktree-gemini-d2box4, 기준 fd53151182d7bd42e5b08f19e12c4800c2acba83 — 경로는 실행 스레드가 알려 줌)의 작업 트리 변경을 읽고 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓴다. 결과는 그 Builder worktree의 `docs/claude/gemini-d2box4-judge-report.md` 한 파일로만 쓰고, 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`.

1. 범위: 바뀐 파일이 지시문 1절 다섯 개뿐(`__pycache__` 뺌), HEAD = 기준, `gemini_worker.py`·`authority-paths.txt` 변경 없음.
2. 모듈: `LAUNCH_ENV_KEYS` 8개만 부모에서 복사(없으면 건너뜀), PATH·그 밖의 부모 키 복사 없음, 필수 2개 규칙 그대로. 상자 성질(능력 0·자식 프로세스 제한·핸들 목록 2개·Job·재개 전 사실 확인) 줄이 `git diff fd53151 -- <모듈>`에서 바뀌지 않음.
3. 보고서 (d) 실측: 고치기 전·뒤 결과가 적혀 있고, 고친 뒤 OK가 아니면 Builder가 멈췄어야 함. 실측 외 실제 호출 흔적(임시 출력·남은 폴더) 없음.
4. 사용자 판: 실패 사유 줄·시작 실패 뒤 Interactive·LastTaskResult 16진수. 계정 확인·인자 검사·결과 7줄·계정 경계 규칙·finally는 `git show fd53151:<사용자 ps1>`과 같음.
5. 관리자 판: 바뀐 곳은 옛 인자 파일 지우기 한 곳뿐.
6. 직접 실행: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"`와 `... -p "test_language_contract*"`(글자 그대로) OK·건너뛰기 아님, 시험 36~42 있음. 두 ps1 `Parser::ParseFile` 오류 0(실행하지 않음).
7. 보고서 (c)(e)가 직접 돌린 출력, `## 연결표` 파일:행이 실제 줄과 맞음.
8. 새 위험은 FAIL 대신 '권고'로. 사장이 감수한 위험(gemini-d2box3 수정안 2절)은 FAIL 사유가 아니다.

보고 파일 밖은 고치지 않는다. 커밋 없음. 상자·ps1·LSA·스케줄러 실행 없음.
