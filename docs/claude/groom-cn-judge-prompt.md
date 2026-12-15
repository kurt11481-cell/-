---
id: groom-cn-judge-prompt
title: "groom-cn 독립 Judge (읽기 전용)"
date: 2026-12-15
class: "수동 경로 Judge. Builder와 다른 세션, 읽기만(시험 실행은 가능)"
source: "docs/claude/groom-cn-builder-prompt.md, docs/claude/groom-cn-proposal-2026-12-15.md"
---

Builder worktree(브랜치 worktree-groom-cn, 기준 5601403e53b0729e65e7e70b3ec9423091c367c1 — 경로는 실행 스레드가 알려 줌)의 작업 트리 변경을 읽고 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓴다. 결과는 자기 worktree의 docs/claude/groom-cn-judge-report.md 한 파일로만 쓰고, 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`이다.

1. 바뀐 파일은 manage-us-stock-strategy/scripts/gemini_room_up.py, manage-us-stock-strategy/tests/test_gemini_room_up.py, docs/claude/groom-cn-report.md 셋뿐(`git status --porcelain --untracked-files=all`), HEAD = 기준 커밋.
2. 해시: 두 코드 파일이 제안서 2절 표의 CRLF 값 또는 LF 값 중 하나와 같다(파일 안 줄 끝이 섞이면 FAIL). `git diff --ignore-cr-at-eol --numstat` = up.py `32 2`, test `32 4`.
3. 코드 읽기(gemini_room_up.py diff 전부):
   - COMPUTERNAME 값이 os.environ·부모 환경에서 오지 않고 GetComputerNameExW(4 = ComputerNamePhysicalNetBIOS)에서만 온다(_CLUSTER_NETWORK_NAME_에 덮이지 않는 형식).
   - 이름 꼴 검사(COMPUTER_NAME_RE)가 PowerShell 명령 글에 끼어들 수 있는 글자(따옴표·세미콜론·$·공백·줄바꿈)를 막는다. 값은 환경 변수로만 넘어가고 명령 글(PS 틀)에는 들어가지 않는다.
   - API 실패·이상한 이름이면 키가 빠지고 실행은 계속 실패해 멈추는 쪽(fail closed)이다. 예외가 child_env 밖으로 새지 않는다.
   - 나머지 17개 고정 키·PS 틀·점검 순서·바꾸기 단계·해시 대조는 그대로다.
4. 시험 읽기: 바뀐 시험 2개가 자식 COMPUTERNAME이 가짜 API 값(TESTPC)인지 보고, 첫째는 부모 COMPUTERNAME=ATTACKER를 둔다. 새 시험 3개가 3번 성질을 덮는다. 시험이 진짜 PowerShell·Hyper-V를 부르지 않는다.
5. 시험 실행(Builder worktree를 현재 폴더로, Windows python): `python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_room*"`와 `-p "test_dev_pipeline*"` — Builder 보고 (c) 기준선 대비 새 실패 0, 새 시험 3개 통과(test_computer_name_from_windows_api가 건너뛰기 아님). 끝난 뒤 1번 status를 다시 보고 세 파일뿐인지 확인.
6. 이 고침으로 생기는 새 위험이 있는지(예: 다른 사용자가 컴퓨터 이름을 바꿔 원격 Hyper-V 호스트로 돌리는 길) 짧게 판단하고, 있으면 FAIL 대신 '권고'로 적는다.
7. 주문·키움·정책·상태·예약과 무관, 커밋 없음.
보고 파일 밖은 고치지 않는다.
