#!/usr/bin/env python3
"""jsonl_to_dir.py - turn db_list(as_file) JSONL pages of the dev board into the folder layout
ceo_view_extract.py reads (<out>/tasks/<id>.json, <out>/meta/board.json).
Usage: python3 -I jsonl_to_dir.py --tasks PAGE1.txt [PAGE2.txt ...] [--board BOARD.json] --out DIR
Read only except --out. Each JSONL line: {"id":..., "data":{...}, "version":..., "updatedAt":...}.
Prints 'OK tasks=<n> board=<0|1>' or exits 2. Ids must fully match [A-Za-z0-9._-]+ and not start with '.' (else exit 3).
Design: /mnt/project-files/ceo-view-autorefresh-1209/proposal-2026-12-09.md 3절.
"""
import argparse, json, os, re, sys

ID = re.compile(r"[A-Za-z0-9._-]{1,200}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", nargs="+", required=True)
    ap.add_argument("--board")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if os.path.exists(a.out) and os.listdir(a.out):
        print("OUT_NOT_EMPTY", file=sys.stderr); return 2
    os.makedirs(os.path.join(a.out, "tasks"), exist_ok=True)
    seen = set()
    for p in a.tasks:
        with open(p, encoding="utf-8") as fh:
            for ln in fh:
                ln = ln.strip()
                if not ln:
                    continue
                o = json.loads(ln)
                i, d = o.get("id"), o.get("data")
                if not isinstance(i, str) or not ID.fullmatch(i) or i.startswith("."):
                    print("BAD_ID", file=sys.stderr); return 3
                if not isinstance(d, dict):
                    print("NO_DATA " + i, file=sys.stderr); return 2
                if i in seen:
                    print("DUP_ID " + i, file=sys.stderr); return 2
                seen.add(i)
                with open(os.path.join(a.out, "tasks", i + ".json"), "w", encoding="utf-8") as w:
                    json.dump({"data": d}, w, ensure_ascii=False)
    if not seen:
        print("NO_TASKS", file=sys.stderr); return 2
    got_board = 0
    if a.board:
        with open(a.board, encoding="utf-8") as fh:
            txt = fh.read().strip()
        b = None
        for ln in txt.splitlines():
            ln = ln.strip()
            if ln.startswith("{"):
                o = json.loads(ln)
                if isinstance(o.get("data"), dict):
                    b = o["data"]; break
                if "updatedAt" in o and "notice" not in o:
                    b = o; break
        if isinstance(b, dict):
            os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
            with open(os.path.join(a.out, "meta", "board.json"), "w", encoding="utf-8") as w:
                json.dump(b, w, ensure_ascii=False)
            got_board = 1
    print("OK tasks=%d board=%d" % (len(seen), got_board))
    return 0

if __name__ == "__main__":
    sys.exit(main())
