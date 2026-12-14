---
id: groom-p1-judge-prompt
title: "groom-p1 독립 Judge (읽기 전용)"
date: 2026-12-14
class: "수동 경로 Judge. Builder와 다른 세션, 읽기만(시험 1줄은 실행 가능)"
source: "docs/claude/groom-p1-builder-prompt.md, docs/claude/groom-p1-proposal-2026-12-14.md"
---

Builder worktree(브랜치 worktree-groom-p1, 기준 d04e7637d0966f877103b7430709ec6c3181c24a — 경로는 실행 스레드가 알려 줌)의 작업 트리 변경을 읽고 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓴다. 결과는 자기 worktree의 docs/claude/groom-p1-judge-report.md 한 파일로만 쓰고, 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`이다.

1. Builder worktree에서 바뀐 파일은 tools/dev_pipeline/authority-paths.txt와 docs/claude/groom-p1-report.md 둘뿐(`git status --porcelain --untracked-files=all`), HEAD = 기준 커밋.
2. 내용: `git diff --ignore-cr-at-eol --numstat -- tools/dev_pipeline/authority-paths.txt` = `8 0`, 덧붙인 8줄이 아래와 글자 그대로(빈 줄 1 + 7줄), 기존 68행 그대로. ASCII만.

```

# Gemini room launcher, run by an elevated Windows task (groom-up, 2026-12-14)
manage-us-stock-strategy/scripts/gemini_room_up.py
manage-us-stock-strategy/scripts/gemini_room_common.py
manage-us-stock-strategy/scripts/register_gemini_room_task.ps1
manage-us-stock-strategy/assets/gemini-room-config.json
manage-us-stock-strategy/assets/gemini-room-up-config.json
manage-us-stock-strategy/tests/test_gemini_room_up.py
```

3. 줄 끝은 바이트로 본다: CR = LF = 76이고 4,544바이트 sha256 706bd6bd7dec8040384a22551f4de52f503b1ec1470f6c59b0d74bc032124a09, 또는 CR 0·LF 76이고 4,468바이트 sha256 46111fc75f21963e167259a441c8de427ed1c5639ef411e0739db50e51a46de1. 섞이면 FAIL.
4. 6개 경로 각각이 기준 커밋에 실제 파일로 있다(`git ls-tree`).
5. 시험은 Builder worktree를 현재 폴더로 해서 돌린다: `python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*"` — Builder 보고 (c) 기준선 대비 새 실패 0. 끝난 뒤 1번 status를 다시 보고 두 파일뿐인지 확인.
6. 관리자 작업이 복사·해시 대조하는 파일(register_gemini_room_task.ps1 34~39행, gemini_room_up.py의 해시 대조)이 6줄 안에 있는지. 빠진 것이 있으면 FAIL 대신 '권고'로 적는다.
7. 주문·키움·정책·상태·예약과 무관, 커밋 없음.
보고 파일 밖은 고치지 않는다.
