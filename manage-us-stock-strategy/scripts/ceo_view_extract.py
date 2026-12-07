#!/usr/bin/env python3
"""ceo_view_extract.py - rebuild the CEO company-operations dashboard data file from the dev board.

Input : a folder written by ArtifactData list/out_dir of the dev board
        (<in>/tasks/<id>.json, optional <in>/meta/board.json).
Output: one JSON file {rows, meta} for the Dashboard artifact dataset "ops".
Read only. Writes only --out. No network, no repo reads, no broker access.
Money amounts, share counts and other bare numbers >= 100 in free text are masked as [\uae08\uc561] / [\uc218\ub7c9] / [\uc22b\uc790].
Design: docs/claude/ceo-view-design-2026-12-01.md sections 4 and 11; dev-queue task ceo-view (docs/claude/ceo-view-builder-prompt.md).
"""
import argparse, datetime as dt, glob, hashlib, json, os, re, sys

LINES = ["\uc2e4\ud589", "\uc804\ub7b5", "\ubc30\uc6c0", "\uccb4\ub825", "\ub208"]
# fallback when a task has no `line` yet (older done tasks): machine stream -> line
STREAM_TO_LINE = {"policy": "\uc804\ub7b5", "recon": "\uc2e4\ud589", "cards": "\uc804\ub7b5",
                  "strategy": "\uc804\ub7b5", "external": "\ub208", "system": "\uccb4\ub825"}
TAGS = ["\uae30\ub300\ub300\ub85c", "\ub2e4\ub984", "\uc544\uc9c1 \ubaa8\ub984"]
OPEN = {"active", "waiting", "decision", "blocked", "planned", "paused", "scheduled"}
KST = dt.timezone(dt.timedelta(hours=9))

MONEY = [
    re.compile(r"[$\u20a9]\s?\d[\d,]*(?:\.\d+)?"),
    re.compile(r"\d[\d,]*(?:\.\d+)?\s?(?:\ub9cc\uc6d0|\uc5b5\uc6d0|\uc5b5|\uc6d0|\ub2ec\ub7ec|USD|KRW)(?:(?=(?:\uc5d0\uc11c|\uc73c\ub85c|\uc774\ub2e4|\uc774\uace0|\uc774\uba70|\uc815\ub3c4|\uac00\ub7c9|\uc5b4\uce58|\uae4c\uc9c0|\uc529|\uc744|\ub97c|\uc774|\uac00|\uc740|\ub294|\uc758|\uc5d0|\ub85c|\uacfc|\uc640|\ub3c4|\ub9cc))|(?![\uac00-\ud7a3]))"),
]
SHARES = re.compile(r"(?<![\d.])(\d{2,}(?:,\d{3})*)\s?\uc8fc(?!\s?(?:\uc2e0\uace0\uac00|\uc2e0\uc800\uac00|\ub3d9\uc548|\ud558\ud55c|\ubbf8\ub2ec|\ub4a4|\ucc3d|\ube48\ub3c4|\uc77c\ubab0|\ub118\uac8c|\uac04|\ucc28|\ub9c8\ub2e4|\uc9f8))")
QTY = re.compile(r"\uc218\ub7c9\s?\d[\d,]*")
MONEYWORD = re.compile(r"(\uc794\uc561|\uc794\uace0|\ud3c9\uac00\uc561|\uc8fc\ubb38\uac00\ub2a5\uc561|\uc608\uc218\uae08|\uace0\uc810|\uae08\uc561|\uc815\uc0b0|\uc6d0\uae08)\s?[:=]?\s?\d[\d,]*(?:\.\d+)?")
# any other bare number >= 100 (balances, prices, share counts) except years, versions and counted units
BIGNUM = re.compile(r"(?<![A-Za-z0-9_.,:/-])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{3,}(?:\.\d+)?)(?![\d.,:/-]?\d)(?![A-Za-z_])(?!\s?(?:\uac74|\uac1c|\ud589|\uc790|\uc138\uc158|\uc77c|\ub144|\uc6d4|%|\ubd84|\ucd08|\uc2dc|\ubc88|\ud68c|\uc904|\ucabd|\ubc14\uc774\ud2b8|B\b|KB|MB|\uc6d0|\uc885\ubaa9|\uba85|\ucc28|\ub2e8\uacc4|\ud310|\ud638|\uc7a5|\uc30d|\uc904\uae30|\uc904\ub85c))")


def _big(m):
    v = m.group(1)
    if re.fullmatch(r"20\d\d", v):
        return v
    return "[\uc22b\uc790]"


def mask(s):
    if not isinstance(s, str):
        return None
    for rx in MONEY:
        s = rx.sub("[\uae08\uc561]", s)
    s = SHARES.sub(lambda m: "[\uc218\ub7c9]" if int(m.group(1).replace(",", "")) >= 30 else m.group(0), s)
    s = QTY.sub("\uc218\ub7c9 [\uc218\ub7c9]", s)
    s = MONEYWORD.sub(lambda m: m.group(1) + " [\uae08\uc561]", s)
    s = BIGNUM.sub(_big, s)
    return s


def cut(s, n):
    s = mask(s)
    if s is None:
        return None
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "\u2026"


def day(v):
    if not isinstance(v, str) or len(v) < 10:
        return None
    try:
        return dt.date.fromisoformat(v[:10]).isoformat()
    except ValueError:
        return None


def row(tid, t):
    status = t.get("status") or "?"
    line = t.get("line") if t.get("line") in LINES else None
    r = t.get("resume") if isinstance(t.get("resume"), dict) else {}
    tag = t.get("resultTag") if t.get("resultTag") in TAGS else None
    is_open = status in OPEN
    return {
        "id": tid,
        "name": cut(t.get("plain") or t.get("title") or tid, 160),
        "title": cut(t.get("title"), 160),
        "why": cut(t.get("why"), 320),
        "status": status,
        "open": is_open,
        "line": line or STREAM_TO_LINE.get(t.get("stream") or "", "\uccb4\ub825"),
        "lineSet": bool(line),
        "stream": t.get("stream"),
        "doneAt": (day(t.get("doneAt")) or day(t.get("updatedAt"))) if status == "done" else None,
        "doneAtGuess": status == "done" and not day(t.get("doneAt")),
        "updatedAt": day(t.get("updatedAt")),
        "deadline": day(t.get("deadline")),
        "ask": cut(t.get("ask"), 200) if is_open else None,
        "next": cut(t.get("next"), 240) if is_open else None,
        "resumeType": r.get("type"),
        "resumeDate": day(r.get("date")),
        "resumeAfter": ",".join(r.get("after") or []) or None,
        "doc": t.get("doc") if isinstance(t.get("doc"), str) and len(t.get("doc")) < 200 else None,
        "result": cut(t.get("result"), 240) if t.get("resultTag") or t.get("result") else None,
        "resultTag": tag,
        "recheckDate": day(t.get("recheckDate")),
        "recheckWhat": cut(t.get("recheckWhat"), 200),
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--now", help="KST ISO time of the board read (default: now)")
    a = ap.parse_args(argv)
    files = sorted(glob.glob(os.path.join(a.inp, "tasks", "*.json")))
    if not files:
        print("NO_TASKS: " + a.inp, file=sys.stderr)
        return 2
    rows = []
    for f in files:
        with open(f, encoding="utf-8") as fh:
            t = json.load(fh)
        t = t.get("data", t) if isinstance(t.get("data"), dict) else t
        rows.append(row(os.path.basename(f)[:-5], t))
    rows.sort(key=lambda x: x["id"])
    board = {}
    bp = os.path.join(a.inp, "meta", "board.json")
    if os.path.exists(bp):
        with open(bp, encoding="utf-8") as fh:
            board = json.load(fh)
    now = a.now or dt.datetime.now(KST).replace(microsecond=0).isoformat()
    with open(os.path.abspath(__file__), "rb") as fh:
        code = fh.read()
    meta = [
        {"label": "\uae30\uc900 \uc2dc\uac01(KST)", "value": now},
        {"label": "\uad00\uc81c\ud310 \ub9c8\uc9c0\ub9c9 \uac31\uc2e0", "value": board.get("updatedAt") or "\ud655\uc778 \ud544\uc694"},
        {"label": "\uc791\uc5c5 \uc218", "value": str(len(rows))},
        {"label": "\uc5f4\ub9b0 \uc77c", "value": str(sum(r["open"] for r in rows))},
        {"label": "\ubf51\uc740 \uc2a4\ud06c\ub9bd\ud2b8 sha256", "value": hashlib.sha256(code).hexdigest()},
        {"label": "ceo_view_extract.py", "value": code.decode("utf-8"), "type": "code", "lang": "python"},
    ]
    out = {"rows": rows, "meta": meta}
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    print("OK rows=%d open=%d out=%s" % (len(rows), sum(r["open"] for r in rows), a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
