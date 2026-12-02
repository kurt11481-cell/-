---
id: harness2-rules-builder-prompt
title: "harness2-rules Builder — tools/dev_pipeline 규칙 3줄 넣기(목표본 복사·해시 대조)"
date: 2026-12-02
class: "비권한 보호 경로 수동 경로. 회사PC worktree Builder(Opus) → 별도 읽기 전용 Judge → 사장 PowerShell 병합"
source: "docs/claude/harness2-rules-proposal-2026-12-02.md, 승인 = 그 수정안 7절의 사장 직접 입력(같은 날 KST)"
---

## 목표
수정안 1절의 3줄을 넣는다. 내용은 이미 확정됐으니 판단하지 않고 목표본을 그대로 옮긴다.

## 할 일
1. 자기 worktree에서 `git switch -C worktree-harness2-rules 78d4758` (기준 커밋). 이미 다른 변경이 있으면 BLOCKED.md.
2. 메인 저장소의 docs/claude/harness2-rules-target/builder-rules.md.txt → worktree tools/dev_pipeline/builder-rules.md, README.md.txt → tools/dev_pipeline/README.md 로 바이트 그대로 복사(Copy-Item, 줄바꿈 변환 금지).
3. sha256 대조: builder-rules.md = c2fa4b97f4e27787c35afd64c2fb90aea21239466524f749cb5e463c2f013a09, README.md = 95376034926da2b89c7e0951f22c0358354fc33dd12cec4056cc258b37f4fae7. 다르면 BLOCKED.md.
4. 시험: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*"` 마지막 3줄.
5. 보고 docs/claude/harness2-rules-report.md(worktree 안): (a) 두 파일 sha256 (b) `git diff --numstat` (2 0 / 1 0 기대) (c) `git diff --ignore-cr-at-eol --stat` (d) 시험 마지막 3줄 (e) worktree 실제 경로.

## 지켜야 할 것
- 위 두 파일과 보고 1개 밖은 손대지 않는다. git commit·push·merge 없음(병합은 사장 스크립트).
- 주문·키움·정책·상태·원장·일지와 무관. auto_core.py·kiwoomcli 실행 금지. 보고에 권한 표지 이름을 쓰지 않는다('권한 표지 줄 변경 없음').
- 판단이 필요하면 worktree 루트 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 연결표
수정안 5절 그대로(② dev-run.ps1:539·devpipe.py:2100 / ④ 끊김: 계획 3절 승인 필요).

## Judge 확인 항목
docs/claude/harness2-rules-judge-prompt.md 1~7.
