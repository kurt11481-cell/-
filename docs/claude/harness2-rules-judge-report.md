---
id: harness2-rules-judge-report
title: "harness2-rules 독립 Judge 보고 (읽기 전용, 회사PC 별도 세션)"
date: 2026-12-02
source: "docs/claude/harness2-rules-judge-prompt.md 1~7 + 8(기존 실패 확인). Judge 세션은 파일을 고치지 않았고, 이 파일은 스레드가 Judge 답을 옮겨 적은 것"
---

| 항목 | 판정 | 근거 파일:행 |
|---|---|---|
| 1 바뀐 경로 3개뿐 | PASS | worktree `git status --porcelain --untracked-files=all`(시험 전·후 같음): tools/dev_pipeline/README.md, tools/dev_pipeline/builder-rules.md 수정, docs/claude/harness2-rules-report.md 새 파일. HEAD 78d4758, 브랜치 worktree-harness2-rules |
| 2 sha256 | PASS | builder-rules.md c2fa4b97…3a09, README.md 95376034…fae7 = 수정안 14-15행 '바꾼 뒤' 값·목표본과 같음. 메인 두 파일은 '지금' 값 그대로 |
| 3 numstat·문장 일치 | PASS | `git diff --numstat` README 1 0, builder-rules 2 0. builder-rules 9·10행, README 19행. 수정안 20-22행 문장과 글자 그대로 같음. 지운 줄 0 |
| 4 CRLF·BOM | PASS | builder-rules 2319B CRLF 12, README 17322B CRLF 105, LF만·CR만 0, BOM 없음, 끝 CRLF |
| 5 권한 표지 없음 | PASS | 넣은 3줄·Builder 보고에 devpipe.py:148-153·README '권한 경로' 절의 이름 없음. 권한·한도·승인 장소를 바꾸는 문장 없음 |
| 6 원문과 일치 | PASS | test_language_contract.py:20-22, test_v2_5_beginner_renderer.py:51-53(scripts/ 바로 아래 .py만). authority-paths.txt:25, devpipe.py:918-921, devpipe.py:492-493. README 지시문 절 44·45행과 모순 없음 |
| 7 test_dev_pipeline* | PASS(기존 실패 1건 제외) | Builder 보고: Ran 209, failures=1(8번의 그 1건). README 문자열 단언 4개(test_dev_pipeline.py:1791-1803) 새 README에 그대로. builder-rules 내용 단언 시험 없음 |
| 8 실패 1건이 원래 있던 것 | PASS | 메인(78d4758)·worktree 모두 `-p "test_dev_pipeline_api_route*"` Ran 47, failures=1, 같은 id test_dev_pipeline_api_route.PickRouteTests.test_repository_switch_is_off(:259, judge_enabled True ≠ False). 스위치는 63f3819(2026-11-25 16:30 KST)에서 켜짐, 78d4758의 조상. diff에 해당 시험·스위치 파일 없음 |

참고(판정 영향 없음): builder-rules 10행 괄호 '추가·수정·삭제한 줄'은 코드(devpipe.py:899-914)보다 넓게 말하지만, 쓰지 말라는 더 조심하는 쪽이라 안전을 약하게 하지 않는다. 기존 실패 1건(스위치를 켠 뒤 시험 기대값 그대로)은 별도 안건.

VERDICT: PASS
