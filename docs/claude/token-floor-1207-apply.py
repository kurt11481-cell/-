# token-floor-1207: CLAUDE.md Session hygiene effort/fallback wording (byte replace, CRLF kept).
# Usage: python token-floor-1207-apply.py <worktree root>
import hashlib, os, sys
root = sys.argv[1]
p = os.path.join(root, "CLAUDE.md")
b = open(p, "rb").read()
PRE = "5239f2e9b034a942fff57c102beb6b286b17af7632c1a9c923c5a6c29dd385ff"
if hashlib.sha256(b).hexdigest() != PRE:
    print("FAIL pre-sha", hashlib.sha256(b).hexdigest()); sys.exit(2)
old = (b"  or Judge work runs on a non-Opus model; otherwise proceed (redesign 2026-10-10). Never suggest switching model\r\n"
       b"  mid-session (it rebuilds the prompt cache). Effort may change mid-session only in Claude Code on Opus 5.5 /\r\n"
       b"  Sonnet 5.5 (`/effort`, cache kept); elsewhere restart (docs/claude/prompt-caching-review-2026-10-09.md).\r\n")
new = (b"  or Judge work runs on a non-Opus model; otherwise proceed (redesign 2026-10-10). Never suggest switching model\r\n"
       b"  mid-session (it rebuilds the prompt cache); an automatic model fallback also counts as a switch (the session\r\n"
       b"  continues on the fallback model). Effort may change mid-session in Claude Code on Fable 5.1+, Opus 5.5,\r\n"
       b"  Sonnet 5.5 and Haiku 5.5 with a subscription or API key (`/effort`, cache kept; Fable needs v2.1.260+);\r\n"
       b"  elsewhere restart (docs/claude/prompt-caching-review-2026-10-09.md, docs/claude/token-tips-review-2026-12-04.md).\r\n")
if b.count(old) != 1:
    print("FAIL old-count", b.count(old)); sys.exit(3)
out = b.replace(old, new)
open(p, "wb").write(out)
print("OK CLAUDE.md", hashlib.sha256(out).hexdigest())
