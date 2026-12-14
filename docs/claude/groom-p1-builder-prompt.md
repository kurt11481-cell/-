---
id: groom-p1-builder-prompt
title: "groom-p1 Builder (수동 경로, 권한 경로 8줄)"
date: 2026-12-14
class: "수동 경로 Builder. 자기 worktree에서만 쓴다"
source: "docs/claude/groom-p1-proposal-2026-12-14.md, docs/claude/groom-up-xreview-2026-12-14.md 200~206행"
---

1. 지금 worktree에서 `git switch -C worktree-groom-p1 d04e7637d0966f877103b7430709ec6c3181c24a`. `git rev-parse HEAD`가 그 값인지 확인.
2. 시험 기준선: `python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*"` 끝 3줄과 FAIL/ERROR 이름을 적어 둔다.
3. `tools/dev_pipeline/authority-paths.txt`의 CR 개수·LF 개수를 먼저 센다(68·68이면 CRLF, 0·68이면 LF). 그 줄 끝 그대로 바이트 모드로(예: python `open(p,'ab')`) 아래 8줄을 끝에 덧붙인다 — 빈 줄 1개, 그다음 7줄. 편집 도구로 파일 전체를 다시 쓰지 않는다. ASCII만, 마지막 줄도 줄바꿈으로 끝낸다.

```

# Gemini room launcher, run by an elevated Windows task (groom-up, 2026-12-14)
manage-us-stock-strategy/scripts/gemini_room_up.py
manage-us-stock-strategy/scripts/gemini_room_common.py
manage-us-stock-strategy/scripts/register_gemini_room_task.ps1
manage-us-stock-strategy/assets/gemini-room-config.json
manage-us-stock-strategy/assets/gemini-room-up-config.json
manage-us-stock-strategy/tests/test_gemini_room_up.py
```

4. 결과는 둘 중 하나여야 한다. 아니면 멈추고 보고한다.
   - CRLF: 76행 4,544바이트 sha256 706bd6bd7dec8040384a22551f4de52f503b1ec1470f6c59b0d74bc032124a09
   - LF: 76행 4,468바이트 sha256 46111fc75f21963e167259a441c8de427ed1c5639ef411e0739db50e51a46de1
5. 2번 시험을 다시 돌린다. 새 FAIL/ERROR가 0이어야 한다. 있으면 고치지 말고 멈추고 보고.
6. 보고 `docs/claude/groom-p1-report.md`: (a) 기준 커밋·브랜치 (b) `git diff --ignore-cr-at-eol --numstat`와 `git diff --ignore-cr-at-eol` 전문 (c) 시험 전후 끝 3줄·실패 이름 (d) authority-paths.txt의 sha256·바이트 수·CR 수·LF 수 (e) 하지 않은 것. 보고 파일 자기 해시는 적지 않는다.
7. 바꾸는 파일은 이 두 개뿐이다. 커밋·푸시·병합·dev-run·dev-merge·예약·설정 변경 없음. 주문·키움 도구 없음.
