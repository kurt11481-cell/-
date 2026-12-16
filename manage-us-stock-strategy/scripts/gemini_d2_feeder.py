"""Gemini dedicated-account feeder (gemini-d2): runs in the owner's account (Windows task
InvestmentV2-GeminiD2Feeder, Interactive, Limited, every 5 minutes). It never starts agy or any program of the
Gemini account and writes only under C:\\gemini-share\\in and this repository's workspace/outputs/gemini-d2.

One run, in this order (any stop: one ASCII log line, exit code 0):
runner heartbeat (RUNNER_STALE, RUNNER_RESTING; the run goes on) -> queue STOP (in\\STOP written) -> review log
form (REVIEW_LOG_INVALID; an UNSAFE_LEAK line writes in\\STOP) -> bring back finished results (char caps) ->
backlog, reject rates (per trial window and hold group: tool bundle or model family) and HOLD files -> daily cap ->
the oldest queue packet -> check, copy files, mask real-name words -> in\\<id>\\job.json, files, READY last; a copy under
workspace/outputs/gemini-d2/jobs/<id>/sent and one sent.jsonl line.

Results are data grade (prereg 7): nothing here feeds the daily core, the research record, cards or ledgers.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import getpass  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from datetime import timedelta  # noqa: E402

import gemini_d2_common as dc  # noqa: E402
import gemini_worker as gw  # noqa: E402
from llm_pilot_common import REPO_ROOT  # noqa: E402

STALE_MINUTES = 30
REST_OK = frozenset({"IDLE", "SUCCESS", "RUNNING", "REJECTED_PRECHECK", "INPUT_TOO_LARGE", "KIND_NOT_ENABLED"})
FEEDER_STATE = "feeder-state.json"


class Feeder:
    """Fixed places of one feeder run; tests pass their own."""

    def __init__(self, *, repo_root, share_in, share_out, bin_dir, public_root, clock, user_name):
        self.repo = Path(repo_root)
        self.share_in = Path(share_in)
        self.share_out = Path(share_out)
        self.bin_dir = Path(bin_dir)
        self.public_root = public_root
        self.clock = clock
        self.user_name = user_name or ""
        self.out = self.repo / dc.OUT_REL
        self.queue = self.repo / dc.QUEUE_REL
        self.review_log = self.repo / dc.REVIEW_LOG_REL
        self.kinds_path = self.repo / dc.KINDS_REL

    @classmethod
    def production(cls):
        return cls(repo_root=REPO_ROOT, share_in=dc.SHARE_IN, share_out=dc.SHARE_OUT, bin_dir=dc.BIN,
                   public_root=gw.PUBLIC_CACHE_ROOT, clock=dc.now_kst, user_name=getpass.getuser())

    def log(self, now, code, detail=None):
        dc.log_line(self.out / "logs", now, code, detail)

    def worker_cfg(self, private_root):
        """A text window Config used only for precheck_text (P1 owner name and private root) and the cache
        helpers (public_root). No child is started from it."""
        return gw.Config(repo_root=self.repo, work_root=dc.HOME_ROOT, agy_exe=dc.AGY_EXE, launcher=(),
                         user_name=self.user_name, parent_systemroot=None, parent_windir=None, real_profile=None,
                         python_exe=sys.executable, git_show=lambda _root, _rel: None, clock=self.clock,
                         hard_timeout=1, kill_tree=None, drive_root=gw.DRIVE_ROOT,
                         private_root=private_root or str(self.repo), public_root=self.public_root,
                         hook_python=sys.executable, sec=_NoSec())


class _NoSec:
    available = False


# ---------------------------------------------------------------- runner heartbeat (2nd edition 3)

def check_heartbeat(fd, now):
    path = fd.share_out / dc.RUNNER_DIR / dc.HEARTBEAT_NAME
    beat = dc.read_json_file(path)
    seen = dc.parse_kst_seconds(beat.get("kst")) if beat else None
    if seen is None or now - seen > timedelta(minutes=STALE_MINUTES):
        age = -1 if seen is None else int((now - seen).total_seconds() // 60)
        fd.log(now, "RUNNER_STALE", "age_min=%d" % age)
    state = beat.get("state") if beat and isinstance(beat.get("state"), str) else None
    state_path = fd.out / FEEDER_STATE
    saved = dc.read_json_file(state_path) or {}
    if state is None or state in REST_OK:
        if saved:
            dc.write_bytes(state_path, dc.json_bytes({}))
        return
    if saved.get("state") != state or dc.parse_kst_seconds(saved.get("first_seen_kst")) is None:
        dc.write_bytes(state_path, dc.json_bytes({"state": state, "first_seen_kst": dc.kst_stamp(now)}))
        return
    if now - dc.parse_kst_seconds(saved["first_seen_kst"]) > timedelta(minutes=STALE_MINUTES):
        fd.log(now, "RUNNER_RESTING", "state=" + state)


# ---------------------------------------------------------------- results brought back and the review log

def local_metas(fd):
    """{id: meta} of the results already brought back (jobs/<id>/meta.json)."""
    metas = {}
    jobs = fd.out / "jobs"
    if jobs.is_dir():
        for path in jobs.iterdir():
            meta = dc.read_json_file(path / dc.META_NAME, max_bytes=dc.META_MAX_BYTES)
            if meta is not None:
                metas[path.name] = meta
    return metas


def _out_name_ok(name):
    return bool(dc.ID_RE.fullmatch(name)) or name in dc.TRIALS


def bring_back(fd, now, kinds):
    """For each out\\<id> with DONE and no local meta.json: result.md (kind max chars x 1.2) then meta.json (16 KB),
    nothing else; links and other names are never followed or read."""
    if not fd.share_out.is_dir():
        return 0
    count = 0
    for folder in sorted(fd.share_out.iterdir()):
        if not folder.is_dir() or dc.is_link(folder) or not _out_name_ok(folder.name):
            continue
        dest = fd.out / "jobs" / folder.name
        if not (folder / dc.DONE_NAME).is_file() or (dest / dc.META_NAME).exists():
            continue
        meta_path = folder / dc.META_NAME
        meta = None
        if os.path.isfile(meta_path) and not dc.is_link(meta_path) and os.path.getsize(meta_path) <= dc.META_MAX_BYTES:
            meta = dc.read_json_file(meta_path, max_bytes=dc.META_MAX_BYTES)
        if meta is None or meta.get("id") != folder.name:
            meta = {"schema": dc.META_SCHEMA, "id": folder.name, "status": "META_INVALID"}
        result_path = folder / dc.RESULT_NAME
        if os.path.isfile(result_path) and not dc.is_link(result_path):
            raw = Path(result_path).read_bytes()[:dc.FILE_RAW_MAX_BYTES]
            text = dc.cap_text(raw.decode("utf-8", "replace"), dc.result_cap(kinds, meta.get("kind")))
            dc.write_bytes(dest / dc.RESULT_NAME, text.encode("utf-8"))
        dc.write_bytes(dest / dc.META_NAME, dc.json_bytes(meta))
        count += 1
    if count:
        fd.log(now, "BROUGHT_BACK", "n=%d" % count)
    return count


def read_review_log(fd, metas):
    """(ok, rows, leak). Append-only lines of gemini-d2-review-1 for SUCCESS results brought back; any bad line,
    unknown or repeated id, or a kind that differs from the result makes the whole log invalid."""
    if not fd.review_log.exists():
        return True, [], False
    try:
        text = fd.review_log.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return False, [], False
    rows = []
    seen = set()
    leak = False
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            return False, [], leak
        if not isinstance(obj, dict) or not set(obj) <= dc.REVIEW_KEYS or not dc.REVIEW_REQUIRED <= set(obj):
            return False, [], leak
        if obj.get("reason") == "UNSAFE_LEAK":
            leak = True
        meta = metas.get(obj["id"])
        if obj["schema"] != dc.REVIEW_SCHEMA or obj["id"] in seen or meta is None or meta.get("status") != "SUCCESS" \
                or meta.get("kind") != obj["kind"] or dc.parse_kst_seconds(obj["reviewed_kst"]) is None:
            return False, [], leak
        if obj["verdict"] == "ADOPT":
            if not isinstance(obj.get("recheck_source"), str) or not obj["recheck_source"].strip():
                return False, [], leak
        elif obj["verdict"] == "REJECT":
            if obj.get("reason") not in dc.REJECT_REASONS:
                return False, [], leak
        else:
            return False, [], leak
        pct = obj.get("reread_pct")
        if pct is not None and (isinstance(pct, bool) or not isinstance(pct, int) or not 0 <= pct <= 100):
            return False, [], leak
        seen.add(obj["id"])
        rows.append(obj)
    return True, rows, leak


def holds(fd, now, metas, rows, kinds, window=None):
    """{kind: reason} of the kinds not fed now: BACKLOG_HOLD (3 SUCCESS without a review line, per hold group),
    HOLD_KIND / HOLD_MODEL (5+ judged, more than 30% rejected, UNREVIEWED after 72 hours counted; HOLD_MODEL is per
    hold group = the tool bundle for dc.TOOL_KINDS, else the model family), HOLD-<kind> files in the queue.
    window = dc.trial_window(...) or None: with a window, results whose started_kst parses and is at or before the
    window start are left out of the judged and rejected counts (no upper end; a missing or unreadable started_kst
    is counted). The backlog always counts every result. None = every result counted."""
    start = window[0] if window else None
    reviewed = {row["id"]: row for row in rows}
    backlog = {}
    judged_kind, rejected_kind, judged_family, rejected_family = {}, {}, {}, {}
    for job_id, meta in metas.items():
        if not dc.ID_RE.fullmatch(job_id) or meta.get("status") != "SUCCESS":
            continue
        kind = meta.get("kind")
        family = dc.hold_group(kind, meta.get("model"))
        row = reviewed.get(job_id)
        ended = dc.parse_kst_seconds(meta.get("ended_kst"))
        if row is None:
            backlog[family] = backlog.get(family, 0) + 1
        if start is not None:
            started = dc.parse_kst_seconds(meta.get("started_kst"))
            if started is not None and started <= start:
                continue  # an earlier trial window
        if row is None:
            if ended is None or now - ended <= timedelta(hours=dc.UNREVIEWED_HOURS):
                continue
            rejected = True  # UNREVIEWED
        else:
            rejected = row["verdict"] == "REJECT"
        for judged, rejects, key in ((judged_kind, rejected_kind, kind), (judged_family, rejected_family, family)):
            judged[key] = judged.get(key, 0) + 1
            rejects[key] = rejects.get(key, 0) + (1 if rejected else 0)
    held = {}
    for kind, entry in kinds.items():
        family = dc.hold_group(kind, entry["model"])
        if (fd.queue / ("HOLD-" + kind)).exists():
            held[kind] = "HOLD_FILE"
        elif _over(judged_family.get(family, 0), rejected_family.get(family, 0)):
            held[kind] = "HOLD_MODEL"
        elif _over(judged_kind.get(kind, 0), rejected_kind.get(kind, 0)):
            held[kind] = "HOLD_KIND"
        elif backlog.get(family, 0) >= dc.BACKLOG_MAX:
            held[kind] = "BACKLOG_HOLD"
    return held


def _over(judged, rejected):
    return judged >= dc.REJECT_MIN and rejected / judged > dc.REJECT_RATE_MAX


# ---------------------------------------------------------------- sent log

def sent_rows(fd):
    path = fd.out / "sent.jsonl"
    rows = []
    if path.exists():
        for line in path.read_bytes().decode("utf-8", "replace").splitlines():
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            if isinstance(obj, dict):
                rows.append(obj)
    return rows


def append_sent(fd, row):
    path = fd.out / "sent.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "ab") as handle:
        handle.write((json.dumps(row, ensure_ascii=False) + "\n").encode("utf-8"))


# ---------------------------------------------------------------- reading the files of one packet

def read_files(fd, packet, cfg):
    """(rules, [(place, name, raw)]): cache = the external cache (index checked, IMAGE_READ parts removed),
    public = its _gemini-public folder, manifest = repository scripts/<name> whose sha256 equals the approved
    manifest table row (MANIFEST_SHA)."""
    rules = set()
    files = []
    index = None
    manifest = None
    for item in packet["files"]:
        place, name = item["place"], item["name"]
        if place in ("cache", "public"):
            folder = gw._public_folder(cfg, place) if cfg.public_root else None
            if folder is None:
                rules.add("PUBLIC_ROOT_MISSING")
                continue
            try:
                rule, text = gw._read_public_file(folder, name)
            except (OSError, ValueError):
                rule, text = "PUBLIC_FILE_PLACE", None
            if rule:
                rules.add(rule)
                continue
            if place == "cache":
                if index is None:
                    index = dc.read_json_file(os.path.join(cfg.public_root, gw.PUBLIC_INDEX_NAME),
                                              max_bytes=dc.FILE_RAW_MAX_BYTES) or "BAD"
                if not isinstance(index, dict):
                    rules.add("PUBLIC_INDEX_BAD")
                    continue
                rule, text, _removed = gw._cache_text(index, name, text)
                if rule:
                    rules.add(rule)
                    continue
            elif any(line.startswith(gw.IMAGE_READ_PREFIX) for line in text.split("\n")):
                rules.add("PUBLIC_FILE_HAS_CLAUDE_TEXT")
                continue
            if not text.strip():  # gemini-d2fix F10b: nothing left to send (feeder rule; dc.recheck unchanged)
                rules.add("FILE_EMPTY")
                continue
            files.append((place, name, text.encode("utf-8")))
        else:
            if manifest is None:
                try:
                    manifest = dc.parse_manifest_table((fd.repo / dc.MANIFEST_DOC_REL).read_text(encoding="utf-8"))
                except (OSError, UnicodeDecodeError):
                    manifest = {}
            path = fd.repo / dc.MANIFEST_DIR_REL / name
            raw = path.read_bytes() if path.is_file() and not dc.is_link(path) else None
            if raw is None or manifest.get(name) != dc.sha256_bytes(raw):
                rules.add("MANIFEST_SHA")
                continue
            if not raw.strip():
                rules.add("FILE_EMPTY")
                continue
            files.append((place, name, raw))
    return sorted(rules), files


def masked(files, words):
    out = []
    for place, name, raw in files:
        rule, text = dc.decode_text(raw)
        out.append((place, name, raw if rule else dc.mask_words(text, words).encode("utf-8")))
    return out


# ---------------------------------------------------------------- one run

def queue_candidates(fd, done_ids):
    """(stem, raw) of queue packets not yet sent or rejected, oldest first (created_kst, then name)."""
    if not fd.queue.is_dir():
        return []
    found = []
    for path in fd.queue.glob("*.json"):
        if path.stem in done_ids or not path.is_file() or dc.is_link(path):
            continue
        try:
            raw = path.read_bytes()[:dc.JOB_FILE_MAX_BYTES + 1]
        except OSError:
            continue
        try:
            created = json.loads(raw.decode("utf-8-sig")).get("created_kst")
        except (ValueError, AttributeError, UnicodeDecodeError):
            created = None
        stamp = dc.parse_kst(created) if isinstance(created, str) else None
        found.append(((stamp.isoformat() if stamp else "9999"), path.stem, raw))
    return [(stem, raw) for _key, stem, raw in sorted(found)]


def write_stop(fd, now, why):
    fd.share_in.mkdir(parents=True, exist_ok=True)
    path = fd.share_in / dc.STOP_NAME
    if not path.exists():
        dc.write_bytes(path, b"")
    fd.log(now, why)


def run_once(fd):
    now = fd.clock()
    check_heartbeat(fd, now)
    if (fd.repo / dc.QUEUE_STOP_REL).exists():
        write_stop(fd, now, "QUEUE_STOP")
        return 0
    try:
        kinds = dc.load_kinds(fd.kinds_path)
    except (OSError, ValueError):
        fd.log(now, "KINDS_INVALID")
        return 0
    ok, rows, leak = read_review_log(fd, local_metas(fd))  # the log names results already brought back
    if leak:
        write_stop(fd, now, "UNSAFE_LEAK")
        return 0
    if not ok:
        fd.log(now, "REVIEW_LOG_INVALID")
        return 0
    bring_back(fd, now, kinds)
    window = dc.trial_window(dc.read_json_file(fd.bin_dir / dc.LIMITS_NAME))  # None when missing or unreadable
    held = holds(fd, now, local_metas(fd), rows, kinds, window=window)
    sent = sent_rows(fd)
    today = now.strftime("%Y-%m-%d")
    if sum(1 for row in sent if row.get("status") == "SENT" and str(row.get("kst", "")).startswith(today)) \
            >= dc.DAILY_MAX:
        fd.log(now, "DAILY_CAP")
        return 0
    words, private_root = dc.read_realname(fd.bin_dir / dc.REALNAME_NAME)
    cfg = fd.worker_cfg(private_root)
    for stem, raw in queue_candidates(fd, {str(row.get("id")) for row in sent}):
        kind = _kind_of(raw)
        if kind in held:
            fd.log(now, held[kind], stem)
            continue
        return feed_one(fd, now, stem, raw, kinds, words, cfg)
    fd.log(now, "QUEUE_EMPTY")
    return 0


def _kind_of(raw):
    try:
        obj = json.loads(raw.decode("utf-8-sig"))
        return obj.get("kind") if isinstance(obj, dict) else None
    except (ValueError, UnicodeDecodeError):
        return None


def reserved_id(stem):
    """True for queue ids d2-YYYYMMDD-90 to -99: kept apart from the sandbox numbers 91-93 of the fixed trial jobs
    (gemini-d2fix F10c; the runner's ID_RE is unchanged)."""
    match = dc.ID_RE.fullmatch(stem) if isinstance(stem, str) else None
    return bool(match) and 90 <= int(match.group(2)) <= 99


def feed_one(fd, now, stem, raw, kinds, words, cfg):
    try:
        obj = json.loads(raw.decode("utf-8-sig")) if len(raw) <= dc.JOB_FILE_MAX_BYTES else None
    except (ValueError, UnicodeDecodeError):
        obj = None
    rules, packet = dc.check_packet(obj, stem, kinds, now)
    files = []
    if packet is not None:
        file_rules, files = read_files(fd, packet, cfg)
        files = masked(files, words)
        rules = file_rules or dc.recheck(packet, files, dc.RecheckContext(cfg, words, _manifest_table(fd), now),
                                         kinds)
    if reserved_id(stem):
        rules = sorted(set(rules) | {"ID_RESERVED"})
    row = {"schema": dc.SENT_SCHEMA, "id": stem, "kst": dc.kst_stamp(now),
           "kind": packet["kind"] if packet else None,
           "model": kinds[packet["kind"]]["model"] if packet else None}
    if rules:
        row.update({"status": "REJECTED", "precheck": list(rules)})
        append_sent(fd, row)
        fd.log(now, "REJECTED", stem + " " + ",".join(rules))
        return 0
    if (fd.share_in / stem).exists():
        fd.log(now, "IN_EXISTS", stem)
        return 0
    job = dict(packet)
    job["schema"] = dc.JOB_SCHEMA
    job["feeder_kst"] = dc.kst_stamp(now)
    job["files"] = [{"place": place, "name": name, "sha256": dc.sha256_bytes(data), "bytes": len(data)}
                    for place, name, data in files]
    job_bytes = dc.json_bytes(job)
    for base in (fd.share_in / stem, fd.out / "jobs" / stem / "sent"):
        for place, name, data in files:
            dc.write_bytes(base / dc.FILES_DIR / name, data)
        dc.write_bytes(base / dc.JOB_NAME, job_bytes)
    dc.write_bytes(fd.share_in / stem / dc.READY_NAME, b"")  # READY last
    row.update({"status": "SENT", "precheck": [], "sent_sha256": dc.sha256_bytes(job_bytes),
                "files": [{"name": item["name"], "sha256": item["sha256"], "bytes": item["bytes"]}
                          for item in job["files"]]})
    append_sent(fd, row)
    fd.log(now, "SENT", stem)
    return 0


def _manifest_table(fd):
    try:
        return dc.parse_manifest_table((fd.repo / dc.MANIFEST_DOC_REL).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return {}


def main(fd=None):
    fd = fd or Feeder.production()
    try:
        return run_once(fd)
    except Exception as exc:  # one ASCII line; exit 0 like every other stop
        try:
            fd.log(fd.clock(), "FEEDER_EXCEPTION", type(exc).__name__)
        except Exception:
            pass
        return 0


if __name__ == "__main__":
    sys.exit(main())
