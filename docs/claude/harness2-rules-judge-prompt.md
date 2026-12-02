---
id: harness2-rules-judge-prompt
title: "harness2-rules 독립 Judge (읽기 전용)"
date: 2026-12-02
class: "수동 경로 Judge. Builder와 다른 세션. 파일을 고치지 않는다"
source: "docs/claude/harness2-rules-proposal-2026-12-02.md, docs/claude/harness2-rules-builder-prompt.md"
---

Builder worktree(브랜치 worktree-harness2-rules)의 기준 78d4758 대비 변경을 읽고 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓴다. 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`.

1. 바뀐 경로가 tools/dev_pipeline/builder-rules.md, tools/dev_pipeline/README.md, docs/claude/harness2-rules-report.md 셋뿐이다(git status --porcelain --untracked-files=all).
2. 두 파일 sha256이 수정안 1절 '바꾼 뒤' 값과 같다(작업 트리 바이트).
3. `git diff --numstat` = builder-rules 2 0, README 1 0. 기존 줄 변경·삭제 없음. 넣은 줄이 수정안 1절 문장과 글자 그대로 같다.
4. 두 파일 모든 줄이 CRLF(bare LF 0), BOM 없음, 끝 CRLF.
5. 넣은 3줄에 권한 표지 문자열(devpipe.py ORDER_MARKERS, README '권한 경로' 절의 키 이름)이 글자 그대로 없다. 권한·한도·승인 장소를 바꾸는 문장이 없다.
6. 넣은 3줄이 원문과 맞다: ASCII 시험 범위(test_language_contract.py:20-22, test_v2_5_beginner_renderer.py:51-53), 권한 경로 테스트 파일(authority-paths.txt의 tests/test_auto_core*.py), 보호 경로 거절(devpipe.py validate_block), README 지시문 절의 다른 줄과 모순 없음.
7. test_dev_pipeline* 통과(보고 (d)). 직접 확인이 필요하면 이 한 줄만: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*"`.
