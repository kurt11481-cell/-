---
id: gemini-d2-judge-prompt
title: "gemini-d2 (Donghan2 일감 자동 실행 본 조각) 독립 Judge (읽기 전용)"
date: 2026-12-15
class: "수동 경로 Judge(CLAUDE.md 152~155행). Builder와 다른 세션, 읽기만(시험 실행은 가능). 권장 Opus · xhigh"
source: "docs/claude/gemini-d2-builder-prompt.md('## 2판 고침' 절 우선), docs/claude/gemini-d2main-proposal-2026-12-15.md, docs/claude/gemini-d2-prereg-2026-12-15.md 1·3·4절 (본 저장소에서 읽기만 — 커밋 전일 수 있음)"
---

Builder worktree(브랜치 `worktree-gemini-d2`, 기준 = 본 저장소 codex/master-recovery-expansion `e41f2587d4b1999312bc11f89cd7855415444b6b` — 경로는 실행 스레드가 알려 줌)의 작업 트리 변경을 읽고, Builder 지시문의 'Judge 확인 항목' 1~10을 항목마다 PASS/FAIL과 근거(파일:행)로 표에 쓴다. 더해서 아래를 본다.

11. 2판 고침 1: 등록 스크립트 전체에 `S4U`·`-Password`·`Get-Credential` 글자 0, 실행기 작업 LogonType Interactive·Limited·트리거 2개(5분 반복·Donghan2 로그온). 등록 실패는 `REGISTER_FAILED step=` 한 줄로 멈추고 limits.json을 만들지 않음.
12. 2판 고침 2: `D2_SESSION_PRESENT` 쉼이 코드에 없음, `WRONG_ACCOUNT`·`D2_APP_RUNNING`은 걸쇠가 아닌 쉼, `app_running(HOME_ROOT)` 재사용.
13. 2판 고침 4·5·6: 권한 회수는 Donghan2 SID 하나에만 Remove, 다른 SID 쓰기 0. `-Remove`는 두 작업 이름만 지우고 in\STOP을 만듦. 자가 시험 ps1에서 S4U 블록이 사라지고 판정·출력 줄(`logon=`·`verdict=`·`ACCOUNT_BOUNDARY`)은 그대로, 등록 ps1에서 6b 부여 단계 사라짐.
14. 2판 고침 7: `t1_target` 변경이 `is_global` 거르기 한 가지뿐(`git diff <기준> -- manage-us-stock-strategy/scripts/gemini_d2_box.py`에서 판정 규칙·탐침 목록·상자 성질 줄 변경 0).
15. 직접 실행(글자 그대로, 각각 OK·건너뛰기 아님): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"`, `... -p "test_gemini_d2_box*"`, `... -p "test_gemini_worker.py"`, `... -p "test_dev_pipeline.py"`, `... -p "test_language_contract.py"`. 지운 시험·skip 0.
16. 절대 안전: 주문·키움·계좌·정책·상태·일지·원장 접근 0, 비밀·토큰 파일 경로를 여는 코드가 실행기·넣기 도구에 없음(미끼 경로 설정만 예외), agy를 `run_agy_restricted` 밖에서 부르는 곳 0.
17. 새 위험은 FAIL 대신 '권고'로 쓴다. 단 11~16 위반은 FAIL.

결과는 그 Builder worktree의 `docs/claude/gemini-d2-judge-report.md` 한 파일로만 쓰고, 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`. 보고 파일 밖은 고치지 않는다. 커밋 없음. ps1·스케줄러·agy·icacls·LSA 실행 없음. `python -c` 쓰지 않음.
