"""Room digest 3)7: one status line of the Gemini dedicated-account runner (read only).

Reads, under the repository root given by --repo (nothing else, nothing outside it):
  workspace/outputs/gemini-d2/sent.jsonl, workspace/outputs/gemini-d2/jobs/<d2-id>/meta.json,
  workspace/outputs/gemini-d2/logs/<yesterday>.log and <today>.log,
  docs/claude/gemini-d2-review-log.jsonl, docs/claude/_gemini-d2-queue/ (names of STOP and HOLD-* only).
Writes nothing. Prints exactly two lines to stdout: the Korean line and "RESULT OK|YELLOW|RED".
Counts and codes only: never a file name, a job text or a path. Exit 0; a crash prints "RESULT ERROR <type>", exit 2.
Window: sent and finished counts = yesterday (KST date); log codes = yesterday 00:00 KST to now, never before --since
(the switch-on time), shown with the last time seen (not a count: the feeder logs a rest only after 30 minutes and
forgets it when the runner works). Rules mirrored from gemini_d2_feeder.py holds(): 3 unreviewed results of one model
family stop feeding that family; 5+ judged with more than 30% rejected (unreviewed after 72 h counted) stop it too.
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))
ID_RE = re.compile(r"^d2-(\d{8})-(\d{2})$", re.ASCII)
MODEL_RE = re.compile(r"^gemini-4-(hydrogen|neon)-(low|medium|high|xhigh)$", re.ASCII)
LOG_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})\+09:00 ([A-Z0-9_]{1,60})(?: (\S.*))?$", re.ASCII)
CODE_RE = re.compile(r"^[A-Z0-9_]{1,40}$", re.ASCII)
MAX_FILE = 5 * 1024 * 1024
MAX_META = 16 * 1024
UNREVIEWED_WARN_H = 48      # the feeder counts a result unreviewed for 72 h as a reject
UNREVIEWED_REJECT_H = 72    # gemini_d2_common.UNREVIEWED_HOURS
BACKLOG_MAX = 3             # gemini_d2_common.BACKLOG_MAX
REJECT_MIN, REJECT_RATE_MAX = 5, 0.30  # gemini_d2_common
NO_RESULT_H = 24
FEEDER_SILENT_MIN = 30      # the feeder writes a line every 5 minutes
JUDGE_WARN_DAYS = 2
RED_LOG = {"UNSAFE_LEAK"}
YELLOW_LOG = {"RUNNER_STALE", "HOLD_MODEL", "HOLD_KIND", "FEEDER_EXCEPTION", "REVIEW_LOG_INVALID", "KINDS_INVALID"}
INFO_LOG = {"QUEUE_STOP", "DAILY_CAP", "BACKLOG_HOLD", "HOLD_FILE", "IN_EXISTS"}
RED_REST = {"LATCHED", "LATCH_FILE_BAD"}
RED_STATUS = {"TOOL_RAN", "CRASHED"}  # runner: TOOL_RAN latches; CRASHED = a job that never finished (runner 436-442)
INFO_REST = {"D2_APP_RUNNING", "DAILY_CAP"}  # a queue STOP turns into LATCHED (runner gates(): STOP_SEEN latch)


def kst(text, fmt):
    try:
        return datetime.strptime(text, fmt).replace(tzinfo=KST)
    except (TypeError, ValueError):
        return None


def read_text(path, cap):
    if not os.path.isfile(path) or os.path.islink(path) or os.path.getsize(path) > cap:
        return None
    with open(path, "rb") as handle:
        return handle.read().decode("utf-8", "replace")


def jsonl(path):
    text = read_text(path, MAX_FILE)
    rows = []
    for line in (text or "").splitlines():
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if isinstance(obj, dict):
            rows.append(obj)
    return text is not None, rows


def code(value):
    return value if isinstance(value, str) and CODE_RE.fullmatch(value) else "?"


def counted(counter):
    return ",".join("%s×%d" % (key, n) if n > 1 else key for key, n in sorted(counter.items()))


def stamped(last_seen):
    return ",".join("%s(마지막 %s)" % (key, when.strftime("%m/%d %H:%M")) for key, when in sorted(last_seen.items()))


def in_window(job_id, since):
    match = ID_RE.fullmatch(job_id) if isinstance(job_id, str) else None
    if not match:
        return False
    return since is None or match.group(1) >= since.strftime("%Y%m%d")


def bump(counter, key):
    counter[key] = counter.get(key, 0) + 1


def family(model):
    match = MODEL_RE.fullmatch(model) if isinstance(model, str) else None
    return match.group(1) if match else "?"


def build(repo, now, judge, since):
    out = os.path.join(repo, "workspace", "outputs", "gemini-d2")
    yday = (now - timedelta(days=1)).date()
    yday_s = yday.strftime("%Y-%m-%d")
    level = 0  # 0 ok, 1 yellow, 2 red
    parts = []

    have_sent, sent = jsonl(os.path.join(out, "sent.jsonl"))
    sent_n, rej_n, rej_rules = 0, 0, {}
    for row in sent:
        if not str(row.get("kst", "")).startswith(yday_s):
            continue
        if row.get("status") == "SENT":
            sent_n += 1
        elif row.get("status") == "REJECTED":
            rej_n += 1
            for rule in row.get("precheck") or []:
                bump(rej_rules, code(rule))
    if not have_sent:
        level = 1
    parts.append("보냄 %d" % sent_n if have_sent else "보냄 기록 없음")
    parts.append("거부 %d%s" % (rej_n, "(%s)" % counted(rej_rules) if rej_rules else ""))

    metas = {}
    jobs = os.path.join(out, "jobs")
    if os.path.isdir(jobs):
        for name in sorted(os.listdir(jobs)):
            if not ID_RE.fullmatch(name):
                continue
            text = read_text(os.path.join(jobs, name, "meta.json"), MAX_META)
            try:
                meta = json.loads(text) if text is not None else None
            except ValueError:
                meta = None
            if text is None:
                continue  # not brought back yet: "결과 안 옴" below watches it from sent.jsonl
            metas[name] = meta if isinstance(meta, dict) else {"status": "META_UNREADABLE"}
    fails, tokens = {}, 0
    for meta in metas.values():
        ended = kst(meta.get("ended_kst"), "%Y-%m-%d %H:%M:%S KST")
        if ended is None or ended.date() != yday:
            continue
        if meta.get("status") != "SUCCESS":
            bump(fails, code(meta.get("status")))
        usage = meta.get("usage") if isinstance(meta.get("usage"), dict) else {}
        total = usage.get("total_tokens")
        if isinstance(total, int) and not isinstance(total, bool) and total >= 0:
            tokens += total
    odd, latched = 0, {}
    for job_id, meta in metas.items():
        if not in_window(job_id, since):
            continue
        if kst(meta.get("ended_kst"), "%Y-%m-%d %H:%M:%S KST") is None:
            odd += 1
        # a latch is written by the runner whatever the status (runner 655-682 'latched'); it hides behind a
        # limits reason in the heartbeat (gates() returns limits first), so the meta is read directly
        if meta.get("latched") or meta.get("status") in RED_STATUS:
            bump(latched, code(meta.get("latched") or meta.get("status")))
    if latched:
        level = 2
    if fails or odd:
        level = max(level, 1)
    parts.append("실패 %d%s" % (sum(fails.values()), "(%s)" % counted(fails) if fails else ""))
    if odd:
        parts.append("결과 이상 %d" % odd)
    if latched:
        parts.append("걸쇠 건 결과 %d(%s) — 풀기는 새 limits 승인" % (sum(latched.values()), counted(latched)))
    missing = 0
    for row in sent:
        stamp = kst(row.get("kst"), "%Y-%m-%d %H:%M:%S KST")
        if row.get("status") == "SENT" and stamp is not None and now - stamp > timedelta(hours=NO_RESULT_H) \
                and row.get("id") not in metas and in_window(str(row.get("id")), since):
            missing += 1
    if missing:
        level = max(level, 1)
        parts.append("결과 안 옴 %d(24시간 넘음)" % missing)
    parts.append("토큰 %s" % format(tokens, ","))

    have_review, reviews = jsonl(os.path.join(repo, "docs", "claude", "gemini-d2-review-log.jsonl"))
    verdicts = {}
    for row in reviews:
        if isinstance(row.get("id"), str) and row["id"] not in verdicts:
            verdicts[row["id"]] = row.get("verdict")
    waiting, backlog, judged, rejected, kjudged, krejected = [], {}, {}, {}, {}, {}
    for job_id, meta in metas.items():
        if meta.get("status") != "SUCCESS":
            continue
        fam = family(meta.get("model"))
        ended = kst(meta.get("ended_kst"), "%Y-%m-%d %H:%M:%S KST")
        kind = meta.get("kind") if isinstance(meta.get("kind"), str) and re.fullmatch(r"[a-z0-9_]{1,40}", meta["kind"]) else "?"
        if job_id in verdicts:
            outcome = verdicts[job_id] == "REJECT"
        else:
            waiting.append(ended)
            bump(backlog, fam)
            if ended is None or now - ended <= timedelta(hours=UNREVIEWED_REJECT_H):
                continue
            outcome = True  # UNREVIEWED after 72 h counts as a reject (feeder holds())
        for judged_map, rejected_map, key in ((judged, rejected, fam), (kjudged, krejected, kind)):
            bump(judged_map, key)
            if outcome:
                bump(rejected_map, key)
    if waiting:
        known = [w for w in waiting if w is not None]
        oldest = min(known) if known else None
        text = "미검수 %d(가장 오래 %s)" % (len(waiting), oldest.strftime("%m/%d %H:%M") if oldest else "시각 모름")
        if oldest is None or now - oldest >= timedelta(hours=UNREVIEWED_WARN_H):
            level = max(level, 1)
            text += " — 72시간 넘으면 반려로 셈"
        full = sorted(f for f, n in backlog.items() if n >= BACKLOG_MAX)
        if full:
            level = max(level, 1)
            text += " — %s %d건 이상이라 넣기 멈춤(검수 대기)" % ("·".join(full), BACKLOG_MAX)
        parts.append(text)
    else:
        if not have_review:
            level = max(level, 1)
        parts.append("미검수 0" if have_review else "미검수 ?(검수 장부 없음)")

    if judged:
        stopped = sorted(f for f, n in judged.items() if n >= REJECT_MIN and rejected.get(f, 0) / n > REJECT_RATE_MAX)
        stopped += sorted(k for k, n in kjudged.items() if n >= REJECT_MIN and krejected.get(k, 0) / n > REJECT_RATE_MAX
                          and k not in stopped)
        text = "검수 누계 %d(반려 %d)" % (sum(judged.values()), sum(rejected.values()))
        if stopped:
            level = max(level, 1)
            text += " — %s 반려 30%% 넘어 넣기 멈춤" % "·".join(stopped)
        parts.append(text)

    start = datetime.combine(yday, datetime.min.time(), KST)
    if since is not None and since > start:
        start = since
    seen, rests, last = {}, {}, None
    for day in (yday, now.date()):
        text = read_text(os.path.join(out, "logs", day.strftime("%Y%m%d") + ".log"), MAX_FILE) or ""
        for line in text.splitlines():
            match = LOG_RE.fullmatch(line.strip())
            when = kst(match.group(1), "%Y-%m-%dT%H:%M:%S") if match else None
            if when is None or when > now:
                continue
            last = when if last is None or when > last else last
            if when < start:
                continue
            name, detail = match.group(2), match.group(3) or ""
            if name == "RUNNER_RESTING":
                key = code(detail[6:]) if detail.startswith("state=") else "?"
                rests[key] = max(rests.get(key, when), when)
            elif name in RED_LOG | YELLOW_LOG | INFO_LOG:
                seen[name] = max(seen.get(name, when), when)
    if last is None:
        level = max(level, 1)
        parts.append("넣기 도구 기록 없음")
    elif now - last > timedelta(minutes=FEEDER_SILENT_MIN):
        level = max(level, 1)
        parts.append("넣기 도구 멈춤 의심(마지막 %s)" % last.strftime("%m/%d %H:%M"))
    else:
        parts.append("넣기 도구 돎")
    if seen:
        if seen.keys() & RED_LOG:
            level = 2
        elif seen.keys() & YELLOW_LOG:
            level = max(level, 1)
        parts.append("기록 %s" % stamped(seen))
    if rests:
        if rests.keys() & RED_REST:
            level = 2
        elif rests.keys() - INFO_REST:
            level = max(level, 1)
        text = "쉼(30분 넘게) %s" % stamped(rests)
        if "LATCHED" in rests and "QUEUE_STOP" in seen:
            text += " — 큐 STOP 뒤 걸쇠일 수 있음(STOP을 치워도 새 limits 승인 전까지 🔴)"
        parts.append(text)

    queue = os.path.join(repo, "docs", "claude", "_gemini-d2-queue")
    if os.path.isdir(queue):
        names = os.listdir(queue)
        if "STOP" in names:
            parts.append("큐 STOP 있음")
        holds = sum(1 for n in names if n.startswith("HOLD-"))
        if holds:
            parts.append("HOLD 파일 %d" % holds)

    if judge is not None:
        left = (judge.date() - now.date()).days
        if now >= judge:
            level = max(level, 1)
            parts.append("켜기 기간 끝남(%s) — 판정·다시 켜기는 카드" % judge.strftime("%m/%d %H:%M"))
        elif left <= JUDGE_WARN_DAYS:
            parts.append("판정 %s(D-%d) — 판정 카드 준비" % (judge.strftime("%m/%d %H:%M"), left))

    mark = {0: "", 1: "🟡 ", 2: "🔴 "}[level]
    line = "%sGemini 전용 계정(어제 %s): %s" % (mark, yday.strftime("%m/%d"), " · ".join(parts))
    return line, {0: "OK", 1: "YELLOW", 2: "RED"}[level]


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--judge", help="'YYYY-MM-DD HH:MM:SS' KST end of the switched-on period")
    parser.add_argument("--since", help="'YYYY-MM-DD HH:MM:SS' KST switch-on time; log lines and ids before it are left out")
    parser.add_argument("--now", help="'YYYY-MM-DD HH:MM:SS' KST, tests only")
    args = parser.parse_args(argv)
    now = kst(args.now, "%Y-%m-%d %H:%M:%S") if args.now else datetime.now(KST).replace(microsecond=0)
    judge = kst(args.judge, "%Y-%m-%d %H:%M:%S") if args.judge else None
    since = kst(args.since, "%Y-%m-%d %H:%M:%S") if args.since else None
    if now is None or (args.judge and judge is None) or (args.since and since is None) or not os.path.isdir(args.repo):
        sys.stdout.buffer.write(b"RESULT ERROR ARGS\n")
        return 2
    line, result = build(args.repo, now, judge, since)
    sys.stdout.buffer.write((line + "\nRESULT " + result + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001 - one line, never a trace with paths
        sys.stdout.buffer.write(("RESULT ERROR " + type(exc).__name__ + "\n").encode("ascii", "replace"))
        sys.exit(2)
