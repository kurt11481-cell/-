#!/usr/bin/env python3
"""SessionStart hook (wtwarn-1127): warn when the session's work folder has no CLAUDE.md at its top.

It only warns (context for Claude + one line for the owner); it never blocks, refuses or changes anything.
The exit code is always 0 and stderr stays empty, whatever the input.
It reads only stdin, path existence checks and the CLAUDE_PROJECT_DIR environment variable.
"""

import json
import os
import re
import sys

CONTEXT_TEMPLATE = (
    "[wt-base-warn v1 · {source}] 투자_V2 작업 폴더 기준 점검 (SessionStart 훅 .claude/hooks/worktree_base_warn.py)\n"
    "- 사실: 이 세션의 작업 폴더 {root} 맨 위에 CLAUDE.md가 없다. 투자_V2 저장소에는 2026-09-29부터 CLAUDE.md가 있으므로 이 작업 폴더는 그보다 옛 기준(보통 로컬 main 41f7b3f, 2026-08-15)에서 잘렸고, 안의 코드·문서도 그 시점 것이다.\n"
    "- 사실: 그래서 이 세션에는 옛 AGENTS.md(2026-08)만 실렸다. 옛 규칙은 현재 규칙보다 느슨한 곳이 있다(예: 보유·현금을 바꾸는 근거).\n"
    "- 현재 규칙 원문: {main_claude}. 읽기만 한다.\n"
    "- 사장 결정(2026-11-27, docs/claude/wtwarn-1127-design.md 3절): 이런 작업 폴더의 세션은 읽기 전용 검토만 한다. 코드·문서 수정, 커밋·push, 카드 수락, 일지·장부·등록부 기록은 하지 않는다. 현재 규칙을 읽은 뒤에도 같다. 메인 체크아웃이나 다른 폴더의 파일을 절대 경로로 고치는 것도 하지 않는다.\n"
    "- 수정·커밋·기록이 필요한 일은 사장에게 새 세션을 요청한다: 문서·검토·운영은 Worktree 끔, 코드 분리가 필요하면 기준 브랜치 codex/master-recovery-expansion.\n"
    "- 이런 세션은 첫 답 첫 줄에서 이 상황을 사장에게 한 줄로 알린다."
)
SYSTEM_MESSAGE = (
    "[주의] 옛 기준 작업 폴더입니다(맨 위에 CLAUDE.md 없음, 옛 main 41f7b3f 계열). 이 세션은 읽기 전용 검토만 합니다. 고치거나 커밋할 일은 새 세션에서: Worktree 끔, 또는 기준 브랜치 codex/master-recovery-expansion."
)
FALLBACK_MAIN = "메인 체크아웃(이 worktree가 든 저장소의 맨 위 폴더)의 CLAUDE.md"

MAX_STDIN = 1048576
MAX_DEPTH = 64
MAX_SHOWN = 200
SOURCES = ("startup", "resume", "clear", "compact", "fork")
DRIVE_PATH = r"^/([A-Za-z])(/.*)?$"
ELLIPSIS = "\u2026"


def to_native(path):
    # Git Bash style /e/... becomes E:/... on Windows; other paths are left as they are.
    if os.name == "nt":
        match = re.match(DRIVE_PATH, path, re.DOTALL)
        if match:
            return match.group(1).upper() + ":" + (match.group(2) or "/")
    return path


def find_root(start):
    current = os.path.abspath(start)
    for _ in range(MAX_DEPTH):
        if os.path.exists(os.path.join(current, ".git")):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            return None
        current = parent
    return None


def shown(text):
    if len(text) > MAX_SHOWN:
        return ELLIPSIS + text[-(MAX_SHOWN - 1):]
    return text


def main_claude_path(root):
    project = os.environ.get("CLAUDE_PROJECT_DIR")
    if not isinstance(project, str) or not project:
        return FALLBACK_MAIN
    folder = os.path.abspath(to_native(project))
    candidate = os.path.join(folder, "CLAUDE.md")
    if not os.path.isfile(candidate):
        return FALLBACK_MAIN
    if os.path.normcase(folder) == os.path.normcase(root):
        return FALLBACK_MAIN
    return shown(candidate)


def build_output(raw):
    if len(raw) > MAX_STDIN:
        return None
    payload = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(payload, dict):
        return None
    cwd = payload.get("cwd")
    if not isinstance(cwd, str) or not cwd:
        return None
    cwd = to_native(cwd)
    if not os.path.isdir(cwd):
        return None
    root = find_root(cwd)
    if root is None:
        return None
    if os.path.isfile(os.path.join(root, "CLAUDE.md")):
        return None
    source = payload.get("source")
    if not isinstance(source, str) or source not in SOURCES:
        source = "unknown"
    # Slots become NUL / SOH first, so a path that itself contains "{root}" or "{main_claude}" is never
    # filled again; main_claude (never holds NUL) goes in before root, and root is inserted last.
    context = CONTEXT_TEMPLATE.replace("{source}", source).replace("{root}", "\x00").replace("{main_claude}", "\x01")
    context = context.replace("\x01", main_claude_path(root)).replace("\x00", shown(root))
    return json.dumps({"systemMessage": SYSTEM_MESSAGE,
                       "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}},
                      ensure_ascii=True)


def run():
    try:
        text = build_output(sys.stdin.buffer.read(MAX_STDIN + 1))
        if text is not None:
            sys.stdout.write(text)
            sys.stdout.flush()
    except BaseException:
        pass
    try:
        sys.stdout.flush()
    except BaseException:
        pass
    os._exit(0)


if __name__ == "__main__":
    run()
