---
id: groom-cn-builder-prompt
title: "groom-cn Builder (수동 경로, 띄우기 고정 환경에 COMPUTERNAME)"
date: 2026-12-15
class: "수동 경로 Builder. 자기 worktree에서만 쓴다"
source: "docs/claude/groom-cn-proposal-2026-12-15.md"
---

1. 지금 worktree에서 `git switch -C worktree-groom-cn 5601403e53b0729e65e7e70b3ec9423091c367c1`. `git rev-parse HEAD`가 그 값인지 확인.
2. 시험 기준선(Windows python, 이 worktree를 현재 폴더로):
   - `python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_room*"`
   - `python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*"`
   각각 끝 3줄과 FAIL/ERROR 이름을 적어 둔다.
3. 패치 스크립트는 본 저장소의 `docs/claude/groom-cn-patch.py`(커밋 전이라 worktree에 없음)다. 실행 전 sha256이 6db8cdfeee108045ec747a07796a8f14e212a2c550749f2ffe0b1df9ac7bd77d인지 python hashlib로 확인하고, 다르면 멈추고 보고. 같으면 worktree 루트에서 한 번만: `python -I -B <본 저장소>\docs\claude\groom-cn-patch.py .` 손으로 고치지 않는다. 스크립트가 STOP을 내면 멈추고 보고.
4. 결과는 아래 중 하나여야 한다(파일마다 sha256, python hashlib로 바이트). 아니면 멈추고 보고.
   - gemini_room_up.py: CRLF 48,368바이트 ba93a5c974ba60cf67de35338cb6218554e1a885e8ffdb5e402818fd627f6dc6 / LF 47,236바이트 3b8aa37f84ce51643c29593f4be465407df80b27e698138bbb23bf4ecf712e2e
   - test_gemini_room_up.py: CRLF 62,249바이트 f8d2cd3667e17673284c7a544b9ae12158ef2cfbc5cc554337b7daecd12063b9 / LF 60,896바이트 7bf74ea622b940e34555a6dd0e3bcc8fc1f729042338c9b1361d5ced6172f4fc
5. 2번 시험 둘을 다시 돌린다. 새 FAIL/ERROR가 0이어야 하고, test_gemini_room_up.py의 새 시험 test_child_env_without_computer_name · test_computer_name_shape · test_computer_name_from_windows_api가 돌고 통과해야 한다(-v 또는 -k로 이름 확인). 있으면 고치지 말고 멈추고 보고.
6. 보고 `docs/claude/groom-cn-report.md`(worktree 안): (a) 기준 커밋·브랜치 (b) `git diff --ignore-cr-at-eol --numstat`(기대 up.py 32 2, test 32 4)와 `git diff --ignore-cr-at-eol` 전문 (c) 시험 전후 끝 3줄·실패 이름·새 시험 3개 결과 (d) 두 파일의 sha256·바이트 수·CR 수·LF 수 (e) 하지 않은 것. 보고 파일 자기 해시는 적지 않는다.
7. 바꾸는 파일은 이 세 개뿐이다(두 코드 파일 + 보고). 커밋·푸시·병합·dev-run·dev-merge·dev-queue·예약·설정 변경·관리자 폴더·Hyper-V·PowerShell 실행 없음. 주문·키움 도구 없음.
