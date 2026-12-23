# claude-md-textbook-1223: five wording fixes in CLAUDE.md (byte replace, CRLF kept). SCN-27H1 line is not touched.
# Usage: python claude-md-textbook-1223-apply.py <worktree root>
# Writes nothing unless the input hash, every old text (exactly once) and the output hash all match.
import hashlib, os, sys
PRE = "0b584d372cee2fa91e88e1dbfab84cb1410b06c4775391112c940648f3e4e29a"
POST = "9fc991579f6c1169693d6cface2e84492f2e15945ea796579626f818e9558028"
EDITS = [
("E1", ''' While decision_mode is compare (until the user's "켜"), tickets
are labeled 비교 중 and are not entered.
''', ''' Read the current decision_mode from
workspace/policies/auto_core.json (switched to apply on 2026-11-18); while it is compare (until the user's "켜"), tickets are
labeled 비교 중 and are not entered.
'''),
("E2", '''- Kiwoom acceptance pin: retired by redesign T1 (merged 510961a). manage-us-stock-strategy/assets/kiwoom-acceptance-pin-scope.json
  has status RETIRED and is kept as the list of formerly pinned files. Editing one of them no longer invalidates an
  acceptance; instead every auto-core run records the git commit SHA and dirty paths, and in apply mode an uncommitted edit to a guarded
  file (former pin list, the core's own files, tracked files under manage-us-stock-strategy/scripts, schemas, assets) fails before any read (docs/claude/redesign-t1-builder-report-2026-10-10.md F6).
''', '''- Guarded core files: every auto-core run records the git commit SHA and dirty paths, and in apply mode an uncommitted edit to a guarded
  file (the list in manage-us-stock-strategy/assets/kiwoom-acceptance-pin-scope.json, a retired acceptance pin kept only as this list; the core's own files;
  tracked files under manage-us-stock-strategy/scripts, schemas, assets) fails before any read (docs/claude/redesign-t1-builder-report-2026-10-10.md F6).
'''),
("E3", '''- Handover and review notes: docs/claude/ (read when resuming work)
''', '''- Handover and review notes: docs/claude/ (read when resuming work); entry page 00-home.md, user decisions active-decisions.md (large: search it, do not read it whole), known fixes ops-fixes.md
'''),
("E4", '''on Fable 5.1+, Opus 5.5,
  Sonnet 5.5 and Haiku 5.5 with''', '''on Fable 5.1+, Opus 5.5+,
  Sonnet 5.5+ and Haiku 5.5 with'''),
("E5", '''변화가 없으면 갱신하지 않는다. Judge·예약 작업·하위 에이전트는 갱신하지 않는다.
''', '''변화가 없으면 갱신하지 않는다. 코디네이터가 연 개발 당번 스레드는 변화가 없는 날에도 관제판에 쓰되 그 문서 1절 7번에 적힌 것만 쓴다. Judge·예약 작업·하위 에이전트는 갱신하지 않는다.
'''),
]
root = sys.argv[1]
if os.path.isdir(os.path.join(root, ".git")):
    print("FAIL main-checkout"); sys.exit(4)
p = os.path.join(root, "CLAUDE.md")
with open(p, "rb") as f:
    b = f.read()
if hashlib.sha256(b).hexdigest() != PRE:
    print("FAIL pre-sha", hashlib.sha256(b).hexdigest()); sys.exit(2)
for name, old, new in EDITS:
    old, new = (s.replace("\n", "\r\n").encode("utf-8") for s in (old, new))
    if b.count(old) != 1:
        print("FAIL old-count", name, b.count(old)); sys.exit(3)
    b = b.replace(old, new)
if hashlib.sha256(b).hexdigest() != POST:
    print("FAIL post-sha", hashlib.sha256(b).hexdigest()); sys.exit(5)
with open(p, "wb") as f:
    f.write(b)
print("OK CLAUDE.md", hashlib.sha256(b).hexdigest())
