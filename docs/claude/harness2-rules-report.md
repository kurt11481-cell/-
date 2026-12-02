---
id: harness2-rules-report
date: 2026-12-02
role: manual-route Builder report (no commit, push or merge)
base: 78d475885360e4fcbf05524a107456a1abceb337
branch: worktree-harness2-rules
---

# harness2-rules Builder 보고

목표본 2개를 바이트 그대로 복사했고, 두 파일의 sha256이 지시서 값과 같다. 권한 표지 줄은 바뀌지 않았다. 시험 209개 가운데 1개가 실패했는데, 이번 변경과 상관없이 기준 커밋부터 있던 실패다(아래 (d)).

## (a) sha256
- tools/dev_pipeline/builder-rules.md = c2fa4b97f4e27787c35afd64c2fb90aea21239466524f749cb5e463c2f013a09 (지시서 값과 같음)
- tools/dev_pipeline/README.md = 95376034926da2b89c7e0951f22c0358354fc33dd12cec4056cc258b37f4fae7 (지시서 값과 같음)
- 복사 원본: 메인 checkout docs/claude/harness2-rules-target/builder-rules.md.txt, README.md.txt (Copy-Item 사용, 줄바꿈 변환 없음)

## (b) git diff --numstat
```
1	0	tools/dev_pipeline/README.md
2	0	tools/dev_pipeline/builder-rules.md
```
(기대한 값 2 0 / 1 0과 같음)

## (c) git diff --ignore-cr-at-eol --stat
```
 tools/dev_pipeline/README.md        | 1 +
 tools/dev_pipeline/builder-rules.md | 2 ++
 2 files changed, 3 insertions(+)
```

## (d) 시험 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*"` 마지막 3줄
```
Ran 209 tests in 219.395s

FAILED (failures=1)
```
- 실패한 시험: test_dev_pipeline_api_route.PickRouteTests.test_repository_switch_is_off (test_dev_pipeline_api_route.py:259).
- 원인: 이 시험은 docs/claude/devq-api-route.json(경로 정의 tools/dev_pipeline/devpipe.py:112)이 꺼져 있기를 기대한다. 그런데 그 파일은 커밋 63f3819(2026-11-25 16:30 KST, 사장 카드 선택지 A 2026-11-25 16:19:52 KST)에서 켜졌다. 이번 변경은 이 파일을 건드리지 않았고(`git diff 78d4758 -- docs/claude/devq-api-route.json` 결과 비어 있음), 바꾼 두 파일은 문서 파일이다. 따라서 기준 커밋 78d4758부터 있던 실패다.
- 이번 작업 범위 밖이라 시험이나 스위치 파일은 고치지 않았다. 시험 기대값을 바꿀지는 별도 안건으로 다룬다.

## (e) worktree 실제 경로
E:\사업\##금동한\코덱스저장소\.claude\worktrees\harness2-rules
