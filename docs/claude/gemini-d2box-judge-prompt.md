---
id: gemini-d2box-judge-prompt
title: "gemini-d2box 독립 Judge (읽기 전용)"
date: 2026-12-15
class: "수동 경로 Judge. Builder와 다른 세션, 읽기만(시험 실행은 가능)"
source: "docs/claude/gemini-d2box-builder-prompt.md, docs/claude/gemini-d2box-proposal-2026-12-15.md, docs/claude/gemini-d2-tools-xreview-2026-12-15.md (본 저장소 E:\사업\##금동한\코덱스저장소\docs\claude\ 에서 읽기만 — 커밋 전)"
---

Builder worktree(브랜치 worktree-gemini-d2box, 기준 cfe3beab7c98c9d82b53f6329218efa558b8e77c — 경로는 실행 스레드가 알려 줌)의 작업 트리 변경을 읽고 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓴다. **판정 대상 = 코드와 Builder 보고서의 표(연결표 포함).** 결과는 자기 worktree의 `docs/claude/gemini-d2box-judge-report.md` 한 파일로만 쓰고, 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`이다.

1. 범위: 바뀐 파일이 지시문 1절 다섯 개뿐(`git status --porcelain --untracked-files=all`, `__pycache__`는 셈에서 뺌), HEAD = 기준 커밋. authority-paths.txt 변경은 끝에 덧붙인 줄뿐.
2. 상자(M1, 보충 검토 0절 2·5절): 능력 0, 자식 프로세스 금지 정책, 핸들 목록 2개, 부모 환경 미복사, CREATE_SUSPENDED, Job 제한(KILL_ON_JOB_CLOSE·ACTIVE_PROCESS, breakaway 없음), **Assign이 Resume 전**, 재개 전 토큰 사실 4가지 확인 → 아니면 Terminate·`NOT_BOXED`(Resume 없음), 시간·출력 한도에서 Job 종료, 예외가 밖으로 새지 않음, Windows 아님·api 없음 → 아무것도 시작 안 함. 상자 길에 `subprocess` 없음.
3. ACL: AppContainer SID 권한이 box_dir 아래에만 들어가고 다른 경로를 건드리지 않음. 링크·접합점 box_dir 거부. 프로필은 끝에 지워짐.
4. 자가 시험: 탐침 7종이 지시문대로이고 내용을 출력하지 않음. **control(상자 밖) 실행·수신기 작동 대조**가 있고, PASS는 '탐침마다 control 성공·상자 차단 + PROBE_END + 종료 0'일 때만(헛통과 막이). T6 winerror 5만 차단, control 실패 = UNPROVEN, T5~T7 대조 0이면 PASS 아님. NOT_CREATED에 stage·win32_error. 결과 JSON에 경로·IP·계정 이름 글자 없음(순번·참/거짓). 상자 폴더·표식·T7 파일은 지워지고 JSON 밖 남는 파일 없음.
5. ps1: ASCII, 병합 커밋본을 `cmd /c` git show로 바이트 그대로 쓰고 `hash-object --no-filters` = `rev-parse` 대조(작업 폴더 복사 없음), S4U·암호 글자 없음·Limited·실행 한도, finally에서 Stop·Unregister, 시작 때 남은 작업 지움, 일괄 로그온 권한을 주지 않음, **ALL APPLICATION PACKAGES RX는 bin\py에만**, 미리 있는 폴더는 소유자·접합점 확인, state 폴더 Donghan2 M, **사장 계정 이름 글자 없음(Donghan2는 허용)**, 관리자 확인.
6. 시험: 5절 1~15번이 실제로 있고 가짜 api만 쓰며 진짜 CreateProcess·작업 스케줄러·PowerShell을 부르지 않음. 실행(Builder worktree, Windows python): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"`와 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini*"`(글자 그대로) — 새 실패 0, 기준선 대비 새 FAIL/ERROR 0, 새 시험이 건너뛰기 아님. 끝난 뒤 1번 status를 다시 봄.
7. 보고서: (c)가 직접 돌린 출력(‘예상’·‘미실행’ 문장 없음), `## 연결표`의 네 칸에 `경로:줄번호`가 있고 그 줄이 실제로 그 내용인지 확인('바뀌는 행동' 칸 `docs/claude/gemini-d2-prereg-2026-12-15.md:155`는 본 저장소 파일에서 확인). 해시 값·권한 표지 4종 글자 없음.
8. 경계: 주문·키움·정책·상태·일지·원장·카드·예약·설정·gemini_worker.py 변경 없음. agy 실행 코드 없음(탐침 T4가 상자 안에서 '띄우기 시도'만 하는 것은 허용 — 차단이 기대값).
9. 이 조각으로 생기는 새 위험(예: ALL APPLICATION PACKAGES RX가 다른 AppContainer 앱에 bin을 읽히게 함)을 짧게 판단하고, 있으면 FAIL 대신 '권고'로 적는다.

보고 파일 밖은 고치지 않는다. 커밋 없음.
