---
id: gemini-d2box3-judge-prompt
title: "gemini-d2box3 독립 Judge (읽기 전용)"
date: 2026-12-15
class: "수동 경로 Judge. Builder와 다른 세션, 읽기만(시험·구문 검사 실행은 가능)"
source: "docs/claude/gemini-d2box3-builder-prompt.md, docs/claude/gemini-d2box3-proposal-2026-12-15.md (본 저장소에서 읽기만 — 커밋 전)"
---

Builder worktree(브랜치 worktree-gemini-d2box3, 기준 1bb9494a1e17e3a8e8770768e2268ad82fc73645 — 경로는 실행 스레드가 알려 줌)의 작업 트리 변경을 읽고 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓴다. 판정 대상은 코드와 보고서 표 둘 다. 결과는 그 Builder worktree의 `docs/claude/gemini-d2box3-judge-report.md` 한 파일로만 쓰고, 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`.

1. 범위: 바뀐 파일이 지시문 1절 다섯 개뿐(`__pycache__` 뺌), HEAD = 기준, `gemini_d2_box.py`·`gemini_worker.py` 변경 없음, `authority-paths.txt`는 한 줄 더함만.
2. 관리자 판: 작업 등록·시작이 없음. token = 정확한 파일 하나, 내용을 출력·기록하지 않음. kiwoom 후보 넓힘.
3. 6b: 거부 목록 확인이 부여보다 앞이고 거부면 부여 없이 종료 1. 부여는 Donghan2 SID 하나에만, 부여 뒤 다시 열거해 확인. 그룹 SID·다른 권한 부여 없음. LSA 핸들 닫음·메모리 해제.
4. 인자 파일: bin 아래, BOM 없음, 지시문 키 그대로, 6b 뒤에 씀, bin ACL로 Donghan2가 못 고침(4단계 ACL 바뀌지 않음).
5. 사용자 판: 계정·비관리자 확인과 인자 경로 검사가 등록보다 앞. S4U(암호 인자 없음, Limited, 10분) 먼저, 실패·무결과면 그 줄을 찍고 Interactive 1회. `logon=` 줄. 결과 7줄·계정 경계 규칙이 1bb9494 관리자 판 8·9단계와 같음(`git show 1bb9494:<관리자 ps1>`과 견줌). finally 작업 지움. 결과 폴더 밖 쓰기·토큰 열기·Highest 없음.
6. `FAILED step=<단계> hr=0x…`가 두 파일 모두 지시문대로이고 단계 값이 실제로 바뀜.
7. 그대로 둘 성질(관리자 확인·소유자/접합점·`cmd /c` git show·`hash-object --no-filters`=`rev-parse`(사용자 스크립트 포함)·상속 끊음·`S-1-15-2-1`은 `bin\py`에만·사장 계정 이름 글자 없음·ASCII). `git diff 1bb9494 -- <관리자 ps1>`로 바뀐 줄 확인.
8. 직접 실행: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"`와 `... -p "test_language_contract*"`(글자 그대로) OK·건너뛰기 아님, 시험 26~35 있음. 두 ps1을 `Parser::ParseFile`로 구문 검사해 오류 0(실행하지 않음).
9. 보고서 (c)(d)가 직접 돌린 출력, `## 연결표` 파일:행이 실제 줄과 맞음('바뀌는 행동' 칸은 본 저장소 수정안 '## 3.' 줄에서 확인).
10. 새 위험이 보이면 FAIL 대신 '권고'로. 사장이 감수한 위험(수정안 2절)은 FAIL 사유가 아니다.

보고 파일 밖은 고치지 않는다. 커밋 없음. ps1·LSA·스케줄러 실행 없음.
