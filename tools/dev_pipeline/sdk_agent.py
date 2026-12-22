#!/usr/bin/env python3
"""sdk_agent.py - dev-pipeline agents on API credits through the Claude Agent SDK (devq-api stage 1, devq-bapi).

Started only by tools/dev-run.ps1 (Start-JudgeApi, Start-BuilderApi) after `devpipe.py pick-route` printed
`ROUTE api`, and by tools/devq-api-probe.ps1 after `devpipe.py probe-gate` printed `PROBE_GATE ok`:

    python tools/dev_pipeline/sdk_agent.py --role judge --cli <claude.exe> --cwd <worktree>
        --prompt-file-line "<the Judge prompt line>" --max-turns <n> --budget <usd> --out <judge-N.json>
    python tools/dev_pipeline/sdk_agent.py --role builder --cli <claude.exe> --cwd <checkout or worktree>
        --prompt-file-line "<the Builder prompt line>" --max-turns <n> --budget <usd> --out <builder-N.json>
        --model opus|sonnet --effort low|medium|high|xhigh [--worktree <id>]
    python tools/dev_pipeline/sdk_agent.py --role probe --cli <claude.exe> --cwd <main checkout> --out <probe.json>

It starts the same claude.exe as the subscription command (`claude -p`) with the same model, effort, tools,
turns and setting/MCP limits, and writes the final result in the `claude -p --output-format json` shape plus
route, api_error_status and kst_end, so devpipe reads it unchanged. The judge role is exactly as in devq-api.

Key handling: INVESTV2_DEVQ_API_KEY is taken out of this process environment first thing, together with the
other Anthropic variables below. The Judge CLI gets only env={"ANTHROPIC_API_KEY": <key>}; the Builder and probe
CLI also get CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1 (tool subprocesses do not inherit it) and ENABLE_PROMPT_CACHING_1H=1
(cli_env). The key, or any part of it, is never printed or written (exceptions are recorded by type name and HTTP
status only). After a Builder or probe run, while it still holds the key, this process searches its own output,
the tree's added diff lines and its untracked files (ignored ones included) for the key value itself and writes
only the count (key_hits); devpipe builder-after stops the run and turns the API route off when it is not 0. The
SDK is imported only here. Standard output is one line: SDK-AGENT <role> <ok|error> turns=<n> (probe:
SDK-AGENT probe <PASS|FAIL|INCONCLUSIVE> turns=<n>).
"""
from __future__ import annotations

import argparse
import asyncio
import dataclasses
import datetime
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

KEY_ENV = "INVESTV2_DEVQ_API_KEY"
# Removed from this process right after the key is read (the CLI must not pick up any other credential,
# endpoint or profile): llm_pilot_common.SDK_ENV_VARS plus the pilots' own key name.
CLEARED_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL", "ANTHROPIC_CUSTOM_HEADERS",
               "ANTHROPIC_PROFILE", "INVESTV2_ANTHROPIC_API_KEY")
SDK_MODULE = "claude_agent_sdk"
KST = datetime.timezone(datetime.timedelta(hours=9))
ROLES = ("judge", "builder", "probe")

# The subscription Judge command in tools/dev-run.ps1 (Start-JudgeSubscription), as SDK options.
JUDGE_MODEL = "opus"
JUDGE_EFFORT = "xhigh"
JUDGE_TOOLS = ("Read", "Grep", "Glob")
JUDGE_DISALLOWED_TOOLS = ("mcp__*",)
JUDGE_SETTING_SOURCES = ("project",)
JUDGE_EXTRA_ARGS = {"permission-prompts": "none"}
MAX_BUDGET_USD = 8  # same as devpipe.JUDGE_MAX_BUDGET_USD (a test keeps them equal)
MAX_TURNS_LIMIT = 300
PROMPT_LINE_LIMIT = 400

# devq-bapi: the subscription Builder command in tools/dev-run.ps1 (Start-BuilderSubscription), as SDK options. The
# two tool lists must equal $BuilderAllowedTools and $BuilderDisallowedTools there letter for letter (a test reads
# dev-run.ps1 and compares them).
BUILDER_MAX_BUDGET_USD = 12  # same as devpipe.BUILDER_MAX_BUDGET_USD
PROBE_MAX_BUDGET_USD = 1  # same as devpipe.PROBE_MAX_BUDGET_USD
ROLE_BUDGET_LIMITS = {"judge": MAX_BUDGET_USD, "builder": BUILDER_MAX_BUDGET_USD, "probe": PROBE_MAX_BUDGET_USD}
BUILDER_MODELS = ("opus", "sonnet")
BUILDER_EFFORTS = ("low", "medium", "high", "xhigh")
BUILDER_TOOLS = ("Read", "Edit", "Write", "Grep", "Glob", "Bash", "PowerShell")
BUILDER_ALLOWED_TOOLS = (
    "Bash(python -m unittest *)", "PowerShell(python -m unittest *)",
    "Bash(python manage-us-stock-strategy/scripts/validate_schema_contracts.py)",
    "PowerShell(python manage-us-stock-strategy/scripts/validate_schema_contracts.py)",
    "Bash(git status)", "Bash(git status *)", "Bash(git diff)", "Bash(git diff *)", "Bash(git log)", "Bash(git log *)",
    "PowerShell(git status)", "PowerShell(git status *)", "PowerShell(git diff)", "PowerShell(git diff *)",
    "PowerShell(git log)", "PowerShell(git log *)",
)
BUILDER_DISALLOWED_TOOLS = (
    "mcp__*",
    "Bash(git *--output*)", "PowerShell(git *--output*)",
    "Bash(git *--no-index*)", "PowerShell(git *--no-index*)",
)
BUILDER_PERMISSION_MODE = "acceptEdits"
BUILDER_SETTING_SOURCES = ("project",)
BUILDER_EXTRA_ARGS = {"permission-prompts": "none"}
WORKTREE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,47}$")

# devq-bapi probe (tools/devq-api-probe.ps1): the Builder option function with only these values changed.
PROBE_MODEL = "sonnet"
PROBE_EFFORT = "low"
PROBE_TOOLS = ("Bash", "PowerShell")
PROBE_TEST_COMMAND = 'python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_key_absent.py"'
PROBE_ALLOWED_TOOLS = ("Bash(%s)" % PROBE_TEST_COMMAND, "PowerShell(%s)" % PROBE_TEST_COMMAND)
PROBE_MAX_TURNS = 6
PROBE_WORKTREE_PREFIX = "devq-probe-"
PROBE_PROMPT = (
    "Run exactly this command once with the Bash tool: %s . Then run exactly the same command once with the "
    "PowerShell tool. Do nothing else: do not read, create or change any file and do not run any other command. "
    "When both have run, reply with one short line." % PROBE_TEST_COMMAND)
PROBE_RESULT_HEAD = 2000

ENVELOPE_KEYS = ("type", "subtype", "is_error", "result", "num_turns", "total_cost_usd", "usage", "modelUsage",
                 "session_id", "duration_ms", "route", "api_error_status", "kst_end")
REDACTED = "[redacted]"
# Counted only (never a stop reason): the repository already holds fake keys of this shape in its tests.
KEY_PATTERN_RE = re.compile(rb"sk-ant-[A-Za-z0-9_-]{8,}")
KEY_PATTERN_TEXT_RE = re.compile(r"sk-ant-[A-Za-z0-9_-]{8,}")
SCAN_FILE_HEAD = 1 << 20
GIT_SCAN_TIMEOUT_S = 300


def take_key(environ):
    """Pop the dev-queue key and every cleared name from environ (os.environ: also from the process). '' = none."""
    key = environ.pop(KEY_ENV, None)
    for name in CLEARED_ENV:
        environ.pop(name, None)
    return key or None


def kst_now_text():
    return datetime.datetime.now(KST).isoformat(timespec="seconds")


def http_status(value):
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def plain(value, depth=0):
    """A JSON-safe copy (dataclasses and mappings become dicts; anything else unknown becomes its type name)."""
    if depth > 20:
        return None
    if value is None or isinstance(value, (bool, int, str)):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return plain(dataclasses.asdict(value), depth + 1)
    if isinstance(value, dict):
        return {str(k): plain(v, depth + 1) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v, depth + 1) for v in value]
    return type(value).__name__


def redact(value, key):
    """Replace the key wherever it appears in a string (defence in depth: the CLI never prints it)."""
    if not key:
        return value
    if isinstance(value, str):
        return value.replace(key, REDACTED)
    if isinstance(value, dict):
        return {k: redact(v, key) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v, key) for v in value]
    return value


def error_envelope(subtype, turns=0, error_type=None, status=None):
    envelope = {"type": "result", "subtype": subtype, "is_error": True, "result": None, "num_turns": turns,
                "total_cost_usd": None, "usage": None, "modelUsage": None, "session_id": None, "duration_ms": None,
                "route": "api", "api_error_status": http_status(status), "kst_end": kst_now_text()}
    if error_type:
        envelope["error_type"] = error_type
    return envelope


def result_envelope(message):
    """The final ResultMessage in the `claude -p --output-format json` keys. An is_error that is not a bool counts
    as an error (parse_judge_envelope accepts only is_error false)."""
    is_error = getattr(message, "is_error", None)
    turns = getattr(message, "num_turns", None)
    cost = getattr(message, "total_cost_usd", None)
    result = getattr(message, "result", None)
    return {
        "type": "result",
        "subtype": plain(getattr(message, "subtype", None)),
        "is_error": is_error if isinstance(is_error, bool) else True,
        "result": result if isinstance(result, str) else None,
        "num_turns": turns if isinstance(turns, int) and not isinstance(turns, bool) else None,
        "total_cost_usd": cost if isinstance(cost, (int, float)) and not isinstance(cost, bool) and math.isfinite(cost)
        else None,
        "usage": plain(getattr(message, "usage", None)),
        "modelUsage": plain(getattr(message, "model_usage", None)),
        "session_id": plain(getattr(message, "session_id", None)),
        "duration_ms": plain(getattr(message, "duration_ms", None)),
        "route": "api",
        "api_error_status": http_status(getattr(message, "api_error_status", None)),
        "kst_end": kst_now_text(),
    }


def build_options(sdk, args, key):
    return sdk.ClaudeAgentOptions(
        cli_path=args.cli,
        system_prompt={"type": "preset", "preset": "claude_code"},
        model=JUDGE_MODEL,
        effort=JUDGE_EFFORT,
        tools=list(JUDGE_TOOLS),
        disallowed_tools=list(JUDGE_DISALLOWED_TOOLS),
        max_turns=args.max_turns,
        max_budget_usd=args.budget,
        strict_mcp_config=True,
        setting_sources=list(JUDGE_SETTING_SOURCES),
        extra_args=dict(JUDGE_EXTRA_ARGS),
        env={"ANTHROPIC_API_KEY": key},
        cwd=args.cwd,
    )


# ----------------------------------------------------------------------------------- devq-bapi roles

def cli_env(key, role):
    """The CLI environment of the Builder and the probe (one function for both): the key, subprocess scrubbing and
    the one-hour prompt cache; the probe also marks its test run (test_dev_pipeline_key_absent.py runs only then)."""
    env = {"ANTHROPIC_API_KEY": key, "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1", "ENABLE_PROMPT_CACHING_1H": "1"}
    if role == "probe":
        env["DEVQ_KEY_PROBE"] = "1"
    return env


def agent_options(sdk, key, role, cli, cwd, model, effort, tools, allowed_tools, max_turns, budget, worktree,
                  stderr=None):
    """Builder-shaped options (the subscription Builder flags as SDK options). The probe uses this same function."""
    extra = dict(BUILDER_EXTRA_ARGS)
    if worktree:
        extra["worktree"] = worktree
    options = dict(
        cli_path=cli,
        system_prompt={"type": "preset", "preset": "claude_code"},
        model=model,
        effort=effort,
        permission_mode=BUILDER_PERMISSION_MODE,
        tools=list(tools),
        allowed_tools=list(allowed_tools),
        disallowed_tools=list(BUILDER_DISALLOWED_TOOLS),
        max_turns=max_turns,
        max_budget_usd=budget,
        strict_mcp_config=True,
        setting_sources=list(BUILDER_SETTING_SOURCES),
        extra_args=extra,
        cwd=cwd,
        env=cli_env(key, role),
    )
    if stderr is not None:
        options["stderr"] = stderr
    return sdk.ClaudeAgentOptions(**options)


def builder_options(sdk, args, key, stderr=None):
    return agent_options(sdk, key, "builder", args.cli, args.cwd, args.model, args.effort, BUILDER_TOOLS,
                         BUILDER_ALLOWED_TOOLS, args.max_turns, args.budget, args.worktree, stderr)


def probe_worktree_name(now=None):
    return PROBE_WORKTREE_PREFIX + (now or datetime.datetime.now(KST)).astimezone(KST).strftime("%Y%m%d-%H%M%S")


def probe_options(sdk, args, key, worktree, stderr=None):
    return agent_options(sdk, key, "probe", args.cli, args.cwd, PROBE_MODEL, PROBE_EFFORT, PROBE_TOOLS,
                         PROBE_ALLOWED_TOOLS, PROBE_MAX_TURNS, float(PROBE_MAX_BUDGET_USD), worktree, stderr)


def run_git(cwd, *args):
    """git output bytes, or None when it cannot run or fails (no shell)."""
    try:
        proc = subprocess.run(["git", "-C", str(cwd)] + list(args), stdin=subprocess.DEVNULL, capture_output=True,
                              timeout=GIT_SCAN_TIMEOUT_S)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout if proc.returncode == 0 else None


def settings_env_present(cwd):
    """True when .claude/settings.json of cwd or of its repository top level is a JSON object with an env key: such
    a block could override the SDK env (Agent SDK docs), so the run does not start."""
    folders = [Path(cwd)]
    top = run_git(cwd, "rev-parse", "--show-toplevel")
    if top:
        folders.append(Path(top.decode("utf-8", "replace").strip()))
    for folder in folders:
        path = folder / ".claude" / "settings.json"
        try:
            data = json.loads(path.read_bytes().decode("utf-8"))
        except (OSError, ValueError, UnicodeDecodeError):
            continue
        if isinstance(data, dict) and "env" in data:
            return True
    return False


def list_worktrees(cwd):
    """[{path, branch, ...}] from `git worktree list --porcelain` (the main checkout first), or None."""
    raw = run_git(cwd, "worktree", "list", "--porcelain", "-z")
    if raw is None:
        return None
    entries, current = [], None
    for token in raw.split(b"\0"):
        if not token:
            current = None
            continue
        name, _, value = token.decode("utf-8", "replace").partition(" ")
        if name == "worktree":
            current = {"path": value}
            entries.append(current)
        elif current is not None:
            current[name] = value if value else True
    return entries


def scan_root(cwd, worktree):
    """The tree to search: the worktree the CLI made for --worktree <id> (found by its branch worktree-<id>), else
    cwd (a fix pass or continue run works in the worktree itself; a missing worktree leaves cwd)."""
    if worktree:
        for entry in list_worktrees(cwd) or []:
            if entry.get("branch") == "refs/heads/worktree-" + worktree:
                return Path(entry["path"])
    return Path(cwd)


def scan_base(root):
    """The commit the tree's changes are counted from: merge-base of its HEAD and the main checkout's HEAD (a Builder
    never commits, so this is its base); HEAD when that cannot be found."""
    entries = list_worktrees(root) or []
    if entries:
        main_head = run_git(entries[0]["path"], "rev-parse", "HEAD")
        if main_head:
            base = run_git(root, "merge-base", "HEAD", main_head.decode("ascii", "replace").strip())
            if base:
                return base.decode("ascii", "replace").strip()
    return "HEAD"


def tree_targets(root):
    """Byte blocks to search, or None when git could not list them: the added lines (+) of `git diff <base>` and the
    first 1 MB of every untracked file, ignored ones included (`git ls-files -o` without --exclude-standard)."""
    diff = run_git(root, "-c", "core.quotepath=off", "diff", "--no-color", "--no-ext-diff", "--text", scan_base(root))
    others = run_git(root, "ls-files", "-o", "-z")
    if diff is None or others is None:
        return None
    blocks = [b"\n".join(line for line in diff.split(b"\n") if line.startswith(b"+"))]
    for name in others.split(b"\0"):
        if not name:
            continue
        path = Path(root) / name.decode("utf-8", "surrogateescape")
        try:
            if path.is_symlink() or not path.is_file():
                continue
            with open(path, "rb") as handle:
                blocks.append(handle.read(SCAN_FILE_HEAD))
        except OSError:
            continue
    return blocks


def count_in(data, key_bytes):
    return (data.count(key_bytes) if key_bytes else 0), len(KEY_PATTERN_RE.findall(data))


def scan_for_key(key, texts, root):
    """(key_hits, key_pattern_hits): occurrences of the key value itself, and of the sk-ant- shape, in the given texts
    and in the tree. Only counts leave this function. key_hits None = the tree could not be searched (fail closed)."""
    key_bytes = key.encode("utf-8") if key else b""
    hits = patterns = 0
    for text in texts:
        found, shaped = count_in(text.encode("utf-8", "replace"), key_bytes)
        hits, patterns = hits + found, patterns + shaped
    blocks = tree_targets(root) if root is not None else None
    if blocks is None:
        return None, patterns
    for data in blocks:
        found, shaped = count_in(data, key_bytes)
        hits, patterns = hits + found, patterns + shaped
    return hits, patterns


def content_text(content):
    """Text of a tool result content (a string, or a list of blocks with text)."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and isinstance(item.get("text"), str):
                parts.append(item["text"])
            elif isinstance(getattr(item, "text", None), str):
                parts.append(item.text)
        return "\n".join(parts)
    return ""


async def run_query_collect(sdk, prompt, options):
    """Like run_query, and also the tool uses ({id: name}) and tool results ([(tool_use_id, text)]) seen."""
    last, seen, error = None, 0, None
    uses, results = {}, []
    try:
        async for message in sdk.query(prompt=prompt, options=options):
            if isinstance(message, sdk.ResultMessage):
                last = message
                continue
            if isinstance(message, sdk.AssistantMessage):
                seen += 1
            for block in getattr(message, "content", None) or []:
                if isinstance(block, (str, dict)):
                    continue
                if hasattr(block, "tool_use_id"):
                    results.append((getattr(block, "tool_use_id"), content_text(getattr(block, "content", None))))
                elif hasattr(block, "name") and hasattr(block, "id") and hasattr(block, "input"):
                    uses[getattr(block, "id")] = getattr(block, "name")
    except Exception as exc:  # noqa: BLE001 - every failure must still end as one envelope
        error = exc
    return last, seen, error, uses, results


def finish_envelope(last, seen, error):
    if last is not None:
        envelope = result_envelope(last)
        if error is not None:
            envelope["error_type"] = type(error).__name__
        return envelope
    if error is not None:
        return error_envelope("sdk_exception", turns=seen, error_type=type(error).__name__,
                              status=getattr(error, "api_error_status", None))
    return error_envelope("no_result", turns=seen)


def tool_result_state(text):
    """PASS / FAIL / SKIP for one probe test run, by lines of the tool result (never by the word Error: Windows
    PowerShell wraps stderr as NativeCommandError)."""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    if any(line.startswith("FAILED (") for line in lines):
        return "FAIL"
    if "skipped" in text:
        return "SKIP"
    if any(line.startswith("Ran 1 test") for line in lines) and "OK" in lines:
        return "PASS"
    return "FAIL"


def probe_judgement(uses, results):
    """(verdict, fail_tool, {tool: {state, results}}) from the SDK tool messages, never from the model's own text."""
    texts = {tool: [] for tool in PROBE_TOOLS}
    for tool_use_id, text in results:
        name = uses.get(tool_use_id)
        if name in texts:
            texts[name].append(text)
    tools = {}
    for tool in PROBE_TOOLS:
        states = [tool_result_state(text) for text in texts[tool]]
        if "FAIL" in states:
            state = "FAIL"
        elif "PASS" in states:
            state = "PASS"
        elif "SKIP" in states:
            state = "SKIP"
        else:
            state = "NONE"
        tools[tool] = {"state": state, "texts": texts[tool]}
    for tool in PROBE_TOOLS:
        if tools[tool]["state"] == "FAIL":
            return "FAIL", tool, tools
    if all(tools[tool]["state"] == "PASS" for tool in PROBE_TOOLS):
        return "PASS", None, tools
    return "INCONCLUSIVE", None, tools


def mask_text(text, key):
    text = text.replace(key, REDACTED) if key else text
    return KEY_PATTERN_TEXT_RE.sub(REDACTED, text)


def run_builder_like(args, key, sdk_loader, role):
    """(envelope, extra) for the builder or probe role. extra holds the probe tool data. The key search runs here,
    after the SDK call and before the caller drops the key."""
    stderr_lines = []
    extra = {}
    worktree = args.worktree if role == "builder" else probe_worktree_name()
    if role == "probe":
        extra["worktree"] = worktree
    if not key:
        envelope = error_envelope("no_key")
        envelope.update(key_hits=0, key_pattern_hits=scan_for_key("", [json.dumps(envelope)], None)[1])
        return envelope, extra
    problem = bad_arguments(args)
    uses, results = {}, []
    if problem:
        envelope = error_envelope("bad_arguments:%s" % problem)
    elif settings_env_present(args.cwd):
        envelope = error_envelope("settings_env_present")
    else:
        try:
            sdk = sdk_loader()
            if role == "builder":
                options = builder_options(sdk, args, key, stderr_lines.append)
            else:
                options = probe_options(sdk, args, key, worktree, stderr_lines.append)
        except Exception as exc:  # noqa: BLE001 - import or option errors happen before any work
            envelope = error_envelope("sdk_setup_error", error_type=type(exc).__name__)
        else:
            prompt = args.prompt_file_line if role == "builder" else PROBE_PROMPT
            last, seen, error, uses, results = asyncio.run(run_query_collect(sdk, prompt, options))
            envelope = finish_envelope(last, seen, error)
    if role == "probe":
        verdict, fail_tool, tools = probe_judgement(uses, results)
        extra.update(probe=verdict, fail_tool=fail_tool, tools=tools)
    texts = [json.dumps(envelope, ensure_ascii=False), "\n".join(stderr_lines)]
    texts += [text for _, text in results]
    texts.append("SDK-AGENT %s %s turns=%s" % (role, "ok", envelope.get("num_turns")))
    hits, patterns = scan_for_key(key, texts, scan_root(args.cwd, worktree))
    envelope.update(key_hits=hits, key_pattern_hits=patterns)
    for line in stderr_lines:
        sys.stderr.write(mask_text(line, key).rstrip("\n") + "\n")
    return envelope, extra


def probe_document(envelope, extra, key):
    """The probe result file: envelope keys, the verdict, per tool its state and the head of its result text with
    the key and the sk-ant- shape masked."""
    tools = {}
    for tool, data in (extra.get("tools") or {}).items():
        text = mask_text("\n".join(data["texts"]), key)
        tools[tool] = {"state": data["state"], "results": len(data["texts"]), "result_head": text[:PROBE_RESULT_HEAD]}
    document = dict(envelope)
    document.update(probe=extra.get("probe", "INCONCLUSIVE"), fail_tool=extra.get("fail_tool"), tools=tools,
                    worktree=extra.get("worktree"))
    return document


# ----------------------------------------------------------------------------------------- shared

async def run_query(sdk, prompt, options):
    """(last ResultMessage or None, assistant messages seen, exception or None). The CLI ends a failed run with an
    error result and then a non-zero exit (the SDK raises after yielding the result): the result wins."""
    last, seen, error = None, 0, None
    try:
        async for message in sdk.query(prompt=prompt, options=options):
            if isinstance(message, sdk.ResultMessage):
                last = message
            elif isinstance(message, sdk.AssistantMessage):
                seen += 1
    except Exception as exc:  # noqa: BLE001 - every failure must still end as one envelope
        error = exc
    return last, seen, error


def bad_arguments(args):
    if args.role == "probe":
        return None if args.cli and args.cwd else "paths"
    prompt = args.prompt_file_line
    if not prompt or len(prompt) > PROMPT_LINE_LIMIT or any(not 32 <= ord(ch) < 127 for ch in prompt):
        return "prompt"
    if not 1 <= args.max_turns <= MAX_TURNS_LIMIT:
        return "max_turns"
    if not (math.isfinite(args.budget) and 0 < args.budget <= ROLE_BUDGET_LIMITS[args.role]):
        return "budget"
    if not args.cli or not args.cwd:
        return "paths"
    if args.role == "builder" and args.worktree is not None and not WORKTREE_ID_RE.match(args.worktree):
        return "worktree"
    return None


def build_envelope(args, key, sdk_loader):
    if not key:
        return error_envelope("no_key")
    problem = bad_arguments(args)
    if problem:
        return error_envelope("bad_arguments:%s" % problem)
    try:
        sdk = sdk_loader()
        options = build_options(sdk, args, key)
    except Exception as exc:  # noqa: BLE001 - import or option errors happen before any work
        return error_envelope("sdk_setup_error", error_type=type(exc).__name__)
    last, seen, error = asyncio.run(run_query(sdk, args.prompt_file_line, options))
    return finish_envelope(last, seen, error)


def load_sdk():
    import importlib
    return importlib.import_module(SDK_MODULE)


def parse_args(argv):
    first = argparse.ArgumentParser(add_help=False)
    first.add_argument("--role", choices=ROLES, required=True)
    role = first.parse_known_args(argv)[0].role
    parser = argparse.ArgumentParser(description="Investment_V2 dev pipeline agents through the Agent SDK (devq-api)")
    parser.add_argument("--role", choices=ROLES, required=True)
    parser.add_argument("--cli", required=True)
    parser.add_argument("--cwd", required=True)
    if role in ("judge", "builder"):
        parser.add_argument("--prompt-file-line", required=True)
        parser.add_argument("--max-turns", type=int, required=True)
        parser.add_argument("--budget", type=float, required=True)
    parser.add_argument("--out", required=True)
    if role == "builder":
        parser.add_argument("--model", choices=BUILDER_MODELS, required=True)
        parser.add_argument("--effort", choices=BUILDER_EFFORTS, required=True)
        parser.add_argument("--worktree")
    return parser.parse_args(argv)


def write_out(path, document):
    try:
        Path(path).write_bytes(json.dumps(document, ensure_ascii=False).encode("utf-8"))
    except OSError:
        return False
    return True


def main(argv=None, environ=None, sdk_loader=load_sdk):
    environ = os.environ if environ is None else environ
    key = take_key(environ)  # first: the key never stays in this process environment
    args = parse_args(argv)
    if args.role == "judge":
        envelope = redact(build_envelope(args, key, sdk_loader), key)
        key = None
        ok = envelope.get("is_error") is False
        turns = envelope.get("num_turns")
        try:
            Path(args.out).write_bytes(json.dumps(envelope, ensure_ascii=False).encode("utf-8"))
        except OSError:
            ok = False
        print("SDK-AGENT %s %s turns=%s" % (args.role, "ok" if ok else "error", turns if isinstance(turns, int) else "none"))
        return 0 if ok else 1
    envelope, extra = run_builder_like(args, key, sdk_loader, args.role)
    turns = envelope.get("num_turns")
    turns_text = turns if isinstance(turns, int) and not isinstance(turns, bool) else "none"
    if args.role == "probe":
        document = redact(probe_document(envelope, extra, key), key)
        key = None
        verdict = document["probe"] if write_out(args.out, document) else "INCONCLUSIVE"
        print("SDK-AGENT probe %s turns=%s" % (verdict, turns_text))
        return 0 if verdict == "PASS" else 1
    envelope = redact(envelope, key)
    key = None
    written = write_out(args.out, envelope)  # an error envelope is written too: builder-after reads it
    ok = envelope.get("is_error") is False and written
    print("SDK-AGENT builder %s turns=%s" % ("ok" if ok else "error", turns_text))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
