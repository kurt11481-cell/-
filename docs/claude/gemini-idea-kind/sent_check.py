"""Sample of the sent-record check of the idea gate (gemini-idea-kind-0102, 6th edition, IDEA_SENT_BAD).

check(...) returns (why, rows, prints): why = None or one plain word pair for the log, rows = the SENT lines,
prints = {id: fingerprints of the text}. dc stands for gemini_d2_common. Every line is looked at, whatever its kind;
only idea packets wait for it. The time of a line counts as true when the sent copy tells the same; only a line
without a copy has to be in order and not in the future (a clock that jumped must not stop the gate for good)."""
import json
import os
from datetime import timedelta

REJECTED_KEYS = frozenset("schema id kst kind model status precheck".split())
SENT_KEYS = REJECTED_KEYS | {"sent_sha256", "files"}
IDEA_SENT_KEYS = SENT_KEYS | {"text_sha256"}


def line_ok(dc, row, kinds):
    """The form of one line: the exact keys of its status and the values the gate relies on."""
    if not isinstance(row, dict) or row.get("schema") != dc.SENT_SCHEMA or not isinstance(row.get("id"), str):
        return False
    if row.get("status") == "REJECTED":
        return set(row) == REJECTED_KEYS
    kind = row.get("kind")
    if row.get("status") != "SENT" or not isinstance(kind, str) or kind not in kinds or row.get("precheck") != [] \
            or not isinstance(row.get("model"), str) or not isinstance(row.get("files"), list):
        return False
    idea = kind == dc.IDEA_KIND
    if idea and row["files"] != []:
        return False
    return set(row) == (IDEA_SENT_KEYS if idea else SENT_KEYS) and bool(dc.ID_RE.fullmatch(row["id"])) and all(
        isinstance(row[key], str) and bool(dc.HEX64_RE.fullmatch(row[key]))
        for key in (("sent_sha256", "text_sha256") if idea else ("sent_sha256",)))


def copy_print(dc, row, path):
    """Fingerprint of the text in the sent copy when the copy belongs to this line, else None."""
    if dc.is_link(path) or not os.path.isfile(path):
        return None
    with open(path, "rb") as handle:
        raw = handle.read(2 * dc.JOB_FILE_MAX_BYTES + 1)  # the sent form is a little longer than the queue file
    if dc.sha256_bytes(raw) != row["sent_sha256"]:
        return None
    try:
        job = json.loads(raw.decode("utf-8"))
    except (ValueError, RecursionError):
        return None
    if not isinstance(job, dict) or (job.get("id"), job.get("kind"), job.get("feeder_kst")) != \
            (row["id"], row["kind"], row["kst"]) or not isinstance(job.get("task"), str) \
            or not isinstance(job.get("excerpt", ""), str):
        return None
    sha = dc.idea_text_sha(job["task"], job.get("excerpt", ""))
    return sha if row.get("text_sha256", sha) == sha else None


def result_ok(dc, name, path):
    """A result brought back is a readable record of this id. No file = no result yet."""
    if not os.path.lexists(path):
        return True
    meta = dc.read_json_file(path, max_bytes=dc.META_MAX_BYTES)
    return isinstance(meta, dict) and meta.get("id") == name and isinstance(meta.get("status"), str)


def check(dc, now, kinds, out, share_in, share_out):
    jobs, archive = out / "jobs", share_out / dc.ARCHIVE_DIR
    edge = timedelta(minutes=dc.FUTURE_MINUTES)
    why, rows, prints, seen, last = None, [], {}, set(), None
    path = out / "sent.jsonl"
    lines = path.read_bytes().split(b"\n") if os.path.lexists(path) else []
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            text = line.decode("utf-8")
            row = json.loads(text) if len(text.splitlines()) == 1 else None  # the daily count would not see it
        except (ValueError, RecursionError):
            row = None
        moment = dc.parse_kst_seconds(row.get("kst")) if isinstance(row, dict) else None
        if moment is None or not line_ok(dc, row, kinds) or row["id"] in seen:
            why = why or "LINE %d" % number
            continue
        seen.add(row["id"])
        if row["status"] != "SENT":
            continue
        odd = moment - now > edge or (last is not None and last - moment > edge)
        last = moment if last is None else max(last, moment)
        rows.append(row)
        name = row["id"]
        copy = jobs / name / "sent" / dc.JOB_NAME
        sha = copy_print(dc, row, copy)
        if sha is None and (odd or row["kind"] != dc.IDEA_KIND or any(os.path.lexists(trace) for trace in (
                copy, share_in / name / dc.READY_NAME, share_out / name, archive / name, jobs / name / dc.META_NAME))):
            why = why or "COPY " + name
        if not result_ok(dc, name, jobs / name / dc.META_NAME):
            why = why or "RESULT " + name
        prints[name] = {sha or row.get("text_sha256")} - {None}
    for base in (jobs, share_in, share_out, archive):
        if base.is_dir():
            for name in sorted(os.listdir(base)):
                if name.startswith("d2-") and name not in prints:
                    why = why or "FOLDER " + dc.ascii_token(name, 60)
    return why, rows, prints
