#!/usr/bin/env python3
"""국내 증권사 미국주식 리포트 목록(한국투자증권 '미국주식 투자정보 > 리서치리포트' 화면이 보여 주는 연합인포맥스 공개 목록).

권한: CONTEXT_ONLY. 리포트는 가설 자료다. 주문·수량·정책·코어·카드 판정과 연결이 없다.
저장하는 것: 날짜·증권사·제목·쓴 사람·쪽수·종목·링크. 저장하지 않는 것: 요지 글과 PDF(저작권 — 필요할 때 find로 그 자리에서 읽는다).
로그인·브라우저 흉내·막힌 곳 우회 없음. 목록은 실행마다 최대 4쪽, 1초 간격.

  reports.py collect --day D [--offline DIR]   새 리포트를 data/reports.jsonl에 적고 out/opinion.json을 새로 씀(collect.py numbers가 부름)
  reports.py find --q 글자 [--since D] [--n 5]  목록에서 찾아 요지까지 보여 줌(아무것도 저장하지 않음). 종목은 '(NYS:BE)'처럼 코드로 찾으면 정확하다
"""
import argparse
import datetime as dt
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST_URL = "https://globalmonitor.einfomax.co.kr/bizrpt/reportlist"
PDF_URL = "https://rreport.einfomax.co.kr/report/{}.pdf"
PAGE = "https://www.truefriend.com/main/bond/research/_static/TF03cc030300.jsp"
USA = {"lscCd": 700, "sscCd": "524910,521090,523050,523070"}   # 그 화면의 '전체 리포트' 탭과 같은 값
STOCK = "524910"                                                # 개별 종목 리포트 코드
LOOKBACK, PAGES, PER = 5, 4, 50
SHOW = 7                                                        # daily에 우리 종목·★ 글을 며칠치 늘 보일지(daily를 날마다 읽지는 않으므로)
ALSO = {"MRVL": "MVLL"}                                         # 2배 상품은 밑에 깔린 회사로 찾는다
ROUTINE = ("DB Morning Express", "Global Market Insight")       # 날마다 나오는 시황 모음은 세기만 한다
GUIDE = ("신한투자증권", "김성환")                                # 멈춰 둔 시장 전제(SCN-27H1)의 저자 — 다음 재검토 2027-03-31 자료
KST = dt.timezone(dt.timedelta(hours=9))


def ask(text, since, until, page=1, per=PER):
    body = dict(USA, targetPeriodCheck=False, targetPeriodDate=None, page=page, pagePerItem=per, sortType="latest", authLscCd=0, authSscCd=0,
                cmd="rl_011", searchItem="title", searchStr=text, startDate=since, endDate=until)
    req = urllib.request.Request(LIST_URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def symbols(title):
    return sorted({s.upper().replace("/", ".") for s in re.findall(r"\((?:NAS|NYS|AMS|AMX|ASE)[A-Z]*:\s*([A-Z./]{1,7})\)", title, re.I) + re.findall(r"\(([A-Z]{1,6})\.US\)", title, re.I)})


def row(x):
    """목록 한 줄에서 사실 칸만. 요지(summary)는 일부러 옮기지 않는다."""
    return {"id": str(x["rptId"]), "date": x["writeDate"].replace("/", "-"), "broker": x["auth"], "writer": x.get("writer") or "", "title": " ".join(x["title"].split()),
            "pages": x.get("pagecount") or "", "kind": "종목" if STOCK in x.get("rptClsCd", []) else "시장", "symbols": symbols(x["title"]), "url": PDF_URL.format(x["secureId"])}


def read_rows(say=False):
    """깨진 줄은 건너뛴다(say=True일 때 한 번 알림). 한 줄 때문에 전체가 멈추지 않게."""
    p, out, bad = ROOT / "data" / "reports.jsonl", [], 0
    for s in p.read_text(encoding="utf-8").splitlines() if p.exists() else []:
        try:
            out += [json.loads(s)] if s.strip() else []
        except ValueError:
            bad += 1
    if bad and say:
        print("JSONL_BAD_LINE reports.jsonl", bad)
    return out


def watch():
    """tickers.txt에서 {코드: '보유'|'관심'}. 명단의 주인은 월요일 대조 절차 그대로다."""
    out = {}
    for s in (ROOT / "tickers.txt").read_text(encoding="utf-8").splitlines():
        code, _, note = s.partition("#")
        if code.strip():
            out[code.strip().upper()] = "보유" if "holding" in note else "관심"
    for real, held in ALSO.items():
        if held in out:
            out.setdefault(real, out[held])
    return out


def put(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(p)


def state(new=None):
    p = ROOT / "data" / "reports-state.json"
    if new is not None:
        put(p, json.dumps(new, ensure_ascii=False))
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"fail_streak": 0, "last_ok": None}


def collect(day, offline=None):
    """새 리포트를 적는다. 못 읽으면 True. 두 번 연속 못 읽으면 REPORTS_STREAK(그 뒤 6번마다)."""
    have, got, why, seen, bad, total = {r["id"] for r in read_rows(say=True)}, [], None, 0, 0, 0
    since = (dt.date.fromisoformat(day) - dt.timedelta(days=LOOKBACK)).isoformat()
    try:
        for page in range(1, PAGES + 1):
            d = json.loads((Path(offline) / "reports.json").read_text(encoding="utf-8")) if offline else ask("", since, day, page)
            for x in d["reportlist"]:
                try:
                    got.append(row(x))
                except (KeyError, AttributeError, TypeError):
                    bad += 1
            seen, total = seen + len(d["reportlist"]), d["nav"]["totalCount"]   # nav.totalPage는 늘 10건 기준이라 쓰지 않는다
            if offline or not d["reportlist"] or seen >= total:
                break
            time.sleep(1)
    except Exception as e:  # noqa: BLE001 — 부르는 쪽(숫자 수집)을 멈추지 않는다
        why = type(e).__name__
    if not why and not got:
        why = "빈 목록"                                          # 닷새 동안 한 건도 없는 일은 없다 — 화면이 바뀐 것으로 본다
    if bad:
        print("REPORTS_SKIP", bad, "건 — 칸이 비었거나 꼴이 다름")
    if not why and seen < total:
        print("REPORTS_TRUNCATED", f"{seen}/{total}")
    st, live = state(), bool(offline) or day == dt.datetime.now(KST).date().isoformat()
    if why:
        st["fail_streak"] += 1
        print("reports", day, f"STALE({why})")
        n = st["fail_streak"]
        if n == 2 or n > 2 and (n - 2) % 6 == 0:
            print("REPORTS_STREAK", n, f"마지막 성공 {st['last_ok'] or '없음'}")
    else:
        fresh = {r["id"]: dict(r, day=day) for r in got if r["id"] not in have}
        if fresh:
            p = ROOT / "data" / "reports.jsonl"
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("a", encoding="utf-8") as f:
                f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in reversed(fresh.values()))
        st.update(fail_streak=0, last_ok=day)
        print("reports", day, "OK", f"새 {len(fresh)}건")
    if live:                                                     # 지난 날짜를 다시 돌릴 때는 지금 상태와 의견 쪽지를 덮지 않는다
        state(st)
        put(ROOT / "out" / "opinion.json", json.dumps(opinion(day, st), ensure_ascii=False, indent=1))
    return bool(why)


def ours(rows, names):
    return [(s, r) for r in rows for s in r["symbols"] if s in names]


def recent(rows, day, back):
    return [r for r in rows if (dt.date.fromisoformat(day) - dt.timedelta(days=back)).isoformat() <= r["date"] <= day]


def unread(rows):
    """종목 리포트인데 제목에서 코드를 못 읽은 것. 제목 꼴이 바뀌면 여기로 모인다."""
    return [r for r in rows if r["kind"] == "종목" and not r["symbols"]]


def opinion(day, st):
    """종합 판정에 내는 의견 쪽지(opinion/1). 리포트는 방향을 내지 않으므로 늘 '의견 없음'이다."""
    rows, n = recent(read_rows(), day, 2), st["fail_streak"]
    mine, blind = sorted({s for s, _ in ours(rows, watch())}), len(unread(rows))
    say = f"사흘 안에 나온 보유·관심 종목의 증권사 리포트: {', '.join(mine)}" if mine else "사흘 안에 나온 보유·관심 종목의 증권사 리포트 없음"
    if blind:
        say += f" · 종목 코드를 못 읽은 리포트 {blind}건"
    if n:
        say = "증권사 리포트 목록을 못 읽음"
    return {"schema": "opinion/1", "module": "kr-report", "made_at": dt.datetime.now(KST).isoformat(timespec="seconds"),
            "until": (dt.date.fromisoformat(day) + dt.timedelta(days=2)).isoformat(), "trust": "가설", "proof": "시험 전", "side": "의견 없음",
            "say": say, "fired": [], "missing": [f"증권사 리포트 목록을 {n}번 연속 못 읽음"] if n else [],
            "order_authority": False, "quantity_authority": "none", "execution_quantity": None}


def daily_lines(day):
    """daily 파일의 '증권사 리포트' 절. 보유 → 관심 → ★ 글은 최근 7일치를 늘, 시장 전망과 명단 밖은 이날 새로 본 것만."""
    every, names, st = read_rows(), watch(), state()
    week, new = recent(every, day, SHOW - 1), [r for r in every if r.get("day") == day]
    star = lambda r: r["broker"] == GUIDE[0] and GUIDE[1] in r["writer"]
    L = ["", "## 국내 증권사 미국주식 리포트 (가설 · 제목만 · 매매 근거 아님 — 요지는 `reports.py find`로 그 자리에서)", ""]
    if st["fail_streak"]:
        L += [f"- **이번 실행 못 읽음(연속 {st['fail_streak']}번, 마지막 성공 {st['last_ok'] or '없음'})**"]
    def line(tag, r):
        return f"| {tag} | {r['date']}{' 새' if r.get('day') == day else ''} | {r['broker']} | [{r['title'].replace('|', '/')}]({r['url']}) |"
    mine = sorted(sorted(ours(week, names), key=lambda x: x[1]["date"], reverse=True), key=lambda x: (names[x[0]] != "보유", x[0]))
    rows = [line(f"{names[s]} {s}{'(' + ALSO[s] + ')' if s in ALSO else ''}", r) for s, r in mine]
    rows += [line("시장 전망 ★", r) for r in week if star(r)]
    rows += [line("시장 전망", r) for r in new if r["kind"] == "시장" and not star(r) and not r["title"].startswith(ROUTINE)]
    L += ["| 구분 | 날짜 | 증권사 | 제목 |", "|---|---|---|---|"] + rows if rows else ["- 보유·관심 종목 리포트 없음(최근 7일), 새 시장 전망 없음"]
    L += ["", f"- 이날 새로 본 것 {len(new)}건 · 명단 밖 종목: {', '.join(sorted({s for r in new for s in r['symbols'] if s not in names})) or '없음'}"
          f" · 날마다 나오는 시황 모음 {sum(r['title'].startswith(ROUTINE) for r in new)}건은 뺌"]
    if unread(week):
        L += [f"- **종목 코드를 못 읽은 리포트 {len(unread(week))}건**: " + " / ".join(r["title"] for r in unread(week)[:5])]
    if any(star(r) for r in week):
        L += ["- ★ = 멈춰 둔 시장 전제(SCN-27H1)의 저자. 전제를 되살리는 신호가 아니고 2027-03-31 재검토 자료다"]
    return L


def find(q, since, n):
    d = ask(q, since, dt.datetime.now(KST).date().isoformat(), per=max(1, min(n, PER)))
    if not d["reportlist"]:                                      # 0건이면 이 주소는 nav 칸 없이 답한다
        print(f"'{q}' {since} 뒤 찾은 리포트 없음")
        return 0
    print(f"'{q}' {since} 뒤 모두 {d['nav']['totalCount']}건, 최근 {len(d['reportlist'])}건 (가설 자료 · 저장 안 함 · 원문을 다른 곳에 다시 싣지 않음)")
    for x in d["reportlist"]:
        r = row(x)
        print(f"\n{r['date']} {r['broker']} {r['writer']} {r['pages']}쪽 · {r['title']}\n  {x.get('summary', '')}\n  {r['url']}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("collect"); p.add_argument("--day", required=True); p.add_argument("--offline")
    p = sub.add_parser("find"); p.add_argument("--q", required=True); p.add_argument("--since"); p.add_argument("--n", type=int, default=5)
    a = ap.parse_args(argv)
    today = dt.datetime.now(KST).date()
    if a.cmd == "find":
        return find(a.q, a.since or (today - dt.timedelta(days=365)).isoformat(), a.n)
    return 2 if collect(today.isoformat() if a.day == "today" else dt.date.fromisoformat(a.day).isoformat(), a.offline) else 0


if __name__ == "__main__":
    sys.exit(main())
