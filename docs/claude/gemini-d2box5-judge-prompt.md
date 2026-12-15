---
id: gemini-d2box5-judge-prompt
title: "gemini-d2box5 독립 Judge (읽기 전용)"
date: 2026-12-15
class: "수동 경로 Judge. Builder와 다른 세션, 읽기만(시험 실행은 가능)"
source: "docs/claude/gemini-d2box5-builder-prompt.md, docs/claude/gemini-d2box5-proposal-2026-12-15.md (본 저장소에서 읽기만 — 커밋 전)"
---

Builder worktree(브랜치 worktree-gemini-d2box5, 기준 = 본 저장소 codex/master-recovery-expansion 2714b48… — 경로는 실행 스레드가 알려 줌)의 작업 트리 변경을 읽고 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓴다. 결과는 그 Builder worktree의 `docs/claude/gemini-d2box5-judge-report.md` 한 파일로만 쓰고, 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`.

1. 범위: 바뀐 파일이 지시문 1절 세 개뿐(`__pycache__` 뺌), HEAD = 기준, 두 ps1·`gemini_worker.py`·`authority-paths.txt` 변경 없음.
2. 모듈: `t1_target`이 지시문 2절 2번대로(IPv4 꼴 검사, 실패·빈 결과·이상한 값 → `PUBLIC_IP`), `PUBLIC_IP="8.8.8.8"`, `--ip`가 대조·상자 모두 같은 값, 결과 JSON에 `t1_ip`만 더해짐. `git diff <기준> -- <모듈>`에서 판정 규칙·탐침 목록·상자 성질 줄이 바뀌지 않음.
3. 보고서 (d) 실측이 적혀 있고 그 외 실제 호출 흔적 없음.
4. 직접 실행: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"`와 `... -p "test_language_contract*"`(글자 그대로) OK·건너뛰기 아님, 시험 43~46 있음. 기대값을 고친 기존 시험은 1.1.1.1→새 값 변화에 따른 것뿐.
5. 보고서 (c)가 직접 돌린 출력, `## 연결표` 파일:행이 실제 줄과 맞음.
6. 새 위험은 FAIL 대신 '권고'로.

보고 파일 밖은 고치지 않는다. 커밋 없음. 상자·ps1·스케줄러 실행 없음.
