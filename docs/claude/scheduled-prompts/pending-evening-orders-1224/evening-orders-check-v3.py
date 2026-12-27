#!/usr/bin/env python3
"""Read-only evening check: which orders are still to be typed into Kiwoom tonight (order-app-1224, v3 of open-actions-check).

usage: python3 -I evening-orders-check-v3.py <repo_root> <today_kst YYYY-MM-DD> <orders file | none | -> <cards.json | ->
reads : docs/claude/ceo-open-actions.json                          the owner's own order ledger
        workspace/outputs/auto-core/LATEST_DECISION.json           tonight's session, core tickets, index engine cell
        workspace/outputs/auto-core/LATEST_T2RC_CHECK.json         the independent check: may a ticket be entered, card says sell
        workspace/outputs/auto-core/<run day>/s7/<session>/portfolio-exposure-review.*.json   weights (newest session)
        workspace/outputs/pre-open/<day>-monday*.md                weekend GO / hold of a ticket issued on Saturday
        orders file: the dashboard documents of today's session, one JSON object per line ({"id","data":{...}});
                     none = the read worked and found no document, - = the read failed
        cards.json : earlier cards of this reminder [{"date","question","answer"}] (a ledger item rests after 'all entered')
prints: one JSON object {status, tonight, push, post, card, done}. No quantity, price or amount in any text.
Levels: go = enter, check = ask the secretary room first, hold = do not enter. Doubt never becomes "go", and work that
could not be read is said, never dropped. No writes, no network, no broker calls.
"""
import datetime as dt
import glob, json, math, os, re, sys

DASH = "https://claude.ai/artifact/DuS4d8Fa9qZWceBJWjTU6d"
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
SIDE = {"sell": "팔기", "buy": "사기"}
GO, CHECK, HOLD = "go", "check", "hold"
ORDER = (GO, CHECK, HOLD)
OWN = "직접 하실 일: "  # the words in the card question that name its ledger items


def load(*parts):
    try:
        with open(os.path.join(*parts), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def md(day):
    return f"{int(day[5:7])}/{int(day[8:10])}"


def is_day(x):
    return isinstance(x, str) and DAY.fullmatch(x) is not None


def date(day):
    return dt.date.fromisoformat(day)


def row(src, ticker, side, text, level=GO, why=None):
    return {"src": src, "ticker": str(ticker), "side": side, "text": text, "level": level, "why": [why] if why else []}


def raise_to(r, level, why):
    r["level"] = max(r["level"], level, key=ORDER.index)
    if why not in r["why"]:
        r["why"].append(why)


def name(r):
    return f"{r['ticker']} {SIDE.get(r['side'], '방향 확인 필요')}"


# --- sources -----------------------------------------------------------------------------------------------------

def read_orders(path):
    """Dashboard order documents, or None when they could not be read."""
    if path == "none":
        return {}
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return None
    out = {}
    for line in text.splitlines():
        try:
            x = json.loads(line[line.index("{"):])
        except ValueError:
            continue
        if isinstance(x, dict) and isinstance(x.get("data"), dict) and x.get("id"):
            out[str(x["id"])] = x["data"]
    return out or None  # a file without a readable document is a failed read, not "no orders"


def weekend_notes(root, today):
    """{(ticker, side): {words}} for tonight's session, from every weekend note of the last 3 days."""
    out = {}
    for back in range(4):
        p = os.path.join(root, "workspace", "outputs", "pre-open", f"{date(today) - dt.timedelta(days=back)}-monday*.md")
        for f in glob.glob(p):
            try:
                with open(f, encoding="utf-8") as h:
                    text = h.read()
            except OSError:
                continue
            for m in re.finditer(r"^- (\S+) (매수|매도) 미국 (\d{4}-\d{2}-\d{2}): (GO|재검토|참고)", text, re.M):
                if m.group(3) == today:
                    out.setdefault((m.group(1), "buy" if m.group(2) == "매수" else "sell"), set()).add(m.group(4))
    return out


def this_run(dec, today):
    """The newest core run belongs to tonight: today's, or on a Monday (no run) the weekend's."""
    day = dec.get("run_day_kst")
    gap = (date(today) - date(day)).days if is_day(day) else -1
    return gap == 0 or date(today).weekday() == 0 and 0 < gap <= 2


def tonight_of(dec, today):
    b = dec.get("buy_session")
    if not is_day(b) or b < today:
        return "UNKNOWN"
    return "OPEN" if b == today else "CLOSED"


def core_rows(dec, orders, t2rc, notes, today):
    if dec.get("buy_session") != today or dec.get("decision_mode") != "apply" or dec.get("status") == "FAIL":
        return []
    # The independent check counts only when it looked at this very decision (the rule of auto-core-alert/core.py).
    same = (t2rc.get("day_kst") == dec.get("run_day_kst")
            and (t2rc.get("decision") or {}).get("generated_at") == dec.get("generated_at"))
    chk = t2rc if same else {}
    items = {str(o.get("id")): o for o in (dec.get("dashboard") or {}).get("orders") or [] if isinstance(o, dict)}
    items.update({str(t.get("ticket_id")): t for t in dec.get("tickets") or [] if isinstance(t, dict)})
    out = []
    for i, t in items.items():
        side, tk = t.get("side"), str(t.get("ticker"))
        if t.get("session") != today or side not in SIDE:
            continue
        doc = (orders or {}).get(i)
        if doc is not None and ((doc.get("outcome") or {}).get("state") or "pending") != "pending":
            continue
        r = row("core", tk, side, "자동 주문표")
        c3 = (chk.get("c3") or {}).get(side) or {}
        if not (c3.get("confirmed_before") or i in (c3.get("matched") or [])):
            raise_to(r, HOLD, "주문표 확인 대기, 입력 금지")
        elif doc is None:
            raise_to(r, CHECK, "화면에 올라온 주문을 못 읽음" if orders is None else "확인은 끝났는데 화면에 안 올라옴")
        if chk.get("verdict") in ("MISMATCH", "ERROR"):
            raise_to(r, CHECK, "독립 대조 결과가 어긋남")
        if not this_run(dec, today):
            raise_to(r, CHECK, "오늘 아침 자동 판단이 안 돌았음")
        if str(t.get("issuedAt") or "")[:10] != today:
            words = notes.get((tk, side), set())
            if side == "buy" and "재검토" in words:
                raise_to(r, HOLD, "주말 소식 때문에 넣기 보류")
            elif side == "buy" and "GO" not in words:
                raise_to(r, CHECK, "주말 소식 확인 기록이 없음")
            elif side == "sell" and "참고" in words:
                r["why"].append("주말 소식 있음, 팔기는 막지 않음")
        if side == "buy":
            detail = chk.get("circuit_detail") or {}
            if (detail.get(tk) or {}).get("sell_target") is True:
                raise_to(r, CHECK, "보유 카드는 줄이거나 팔라는 종목")
            elif tk not in detail:
                raise_to(r, CHECK, "보유 카드와 맞대 본 기록이 없음")
        out.append(r)
    return out


def user_rows(orders, dec, today):
    """Orders the owner decided (documents not made by the core), and core documents the decision does not know."""
    known = {str(t.get("ticket_id")) for t in dec.get("tickets") or []}
    known |= {str(o.get("id")) for o in (dec.get("dashboard") or {}).get("orders") or []}
    out = []
    for i, o in (orders or {}).items():
        if i in known or o.get("session") != today or o.get("status") == "shadow" or o.get("type") == "지시 없음":
            continue
        if ((o.get("outcome") or {}).get("state") or "pending") != "pending":
            continue
        side = str(o.get("side") or "").lower()
        r = row("user", o.get("ticker"), side, "직접 정하신 주문")
        if side not in SIDE:
            raise_to(r, CHECK, "사는지 파는지 적혀 있지 않음")
        if i.startswith("AT-"):
            r["text"] = "자동 주문표"
            raise_to(r, CHECK, "자동 판단 기록에 없는 주문표")
        out.append(r)
    return out


def engine_rows(dec, today, says):
    """The index engine's to-do. Its own warnings, a carried result or an unsettled account turn 'enter' into 'check'."""
    e = dec.get("growth_engine")
    e = e if isinstance(e, dict) else {}
    now = this_run(dec, today) or dec.get("buy_session") == today
    boost = (e.get("names") or {}).get("boost")
    sells, buy = list(e.get("sell_all") or []), e.get("buy")
    if not now:  # only the exit of the 3x product outlives its own day
        sells, buy = [s for s in sells if s == boost], None
    first = [(s, "sell") for s in sells] or ([(buy, "buy")] if buy else [])
    if not e.get("switch_due") or not first:
        line = e.get("line") or next((a.get("line") for a in dec.get("alerts") or [] if a.get("code") == "ENGINE"), None)
        if line and now and dec.get("status") != "OK":
            says.append(str(line))
        return []
    if e.get("line"):
        says.append(str(e["line"]))
    if sells and buy:
        says.append(f"오늘은 팔기만 넣습니다. {buy} 사기는 체결을 확인한 다음 날입니다.")
    rows = [row("engine", s, side, "지수 3배 할 일") for s, side in first]
    for bad, why in ((e.get("near_average"), "월말 종가가 평균에 가까움, 공식 종가부터 확인"),
                     (e.get("problems"), "엔진이 상태를 다 모름, 보유 수량부터 확인"),
                     (e.get("fresh") is False or not this_run(dec, today), "오늘 계산이 아니라 앞 계산을 옮긴 것"),
                     (dec.get("status") != "OK", "계좌 기록이 다 안 맞음, 키움에 이미 체결됐는지 확인")):
        for r in rows if bad else []:
            raise_to(r, CHECK, why)
    return rows


# --- ledger ------------------------------------------------------------------------------------------------------

def newest_s7(root):
    best = None
    for p in glob.glob(os.path.join(root, "workspace", "outputs", "auto-core", "*", "s7", "*",
                                    "portfolio-exposure-review.*.json")):
        sess = os.path.basename(os.path.dirname(p))
        if is_day(sess) and (best is None or (sess, os.path.basename(p)) > best[0]):
            best = ((sess, os.path.basename(p)), p)
    return (best[1], best[0][0]) if best else (None, None)


def entered_on(cards, item, label, today):
    """The day of the newest earlier card that named this item, when its answer was 'all entered'."""
    mine = [c for c in cards or [] if isinstance(c, dict) and is_day(c.get("date")) and c["date"] < today
            and (label in str(c.get("question")).partition(OWN)[2] or str(item.get("id")) in str(c.get("question")))]
    last = max(mine, key=lambda c: c["date"], default=None)
    return last["date"] if last and str(last.get("answer")).strip() in ("다 넣었음", "주문 넣었음") else None


def weekdays_after(day, today):
    return sum((date(day) + dt.timedelta(days=n)).weekday() < 5 for n in range(1, (date(today) - date(day)).days + 1))


def ledger_rows(root, today, cards, says, done):
    led = load(root, "docs", "claude", "ceo-open-actions.json")
    if not isinstance(led, dict) or not isinstance(led.get("items"), list):
        return [], "LEDGER_UNREADABLE"
    status, (path, sess), pos = "OK", newest_s7(root), None
    s7 = load(path) if path else None
    if isinstance(s7, dict) and isinstance(s7.get("positions"), list) and s7["positions"]:
        pos = {x["symbol"]: x.get("weight") for x in s7["positions"] if isinstance(x, dict) and x.get("symbol")}
    out = []
    for it in led["items"]:
        if it.get("status") in ("done", "closed"):
            continue
        if it.get("status") != "open":  # a typo must not hide an order
            status = "LEDGER_FORMAT"
            continue
        sym, side, rule, opens = it.get("symbol"), it.get("side"), it.get("done") or {}, it.get("opens_on")
        if side not in SIDE or opens is not None and not is_day(opens):
            status = "LEDGER_FORMAT"
            continue
        if opens and today < opens:
            continue
        w = None if pos is None else pos.get(sym, 0.0)  # a readable file without the symbol: not held
        known = type(w) in (int, float) and math.isfinite(w)
        kind, v = rule.get("kind"), rule.get("value")
        good = known and isinstance(v, (int, float))
        title = it.get("title", sym)
        if good and (kind == "weight_le" and w <= v or kind == "weight_gt" and w > v):
            done.append({"id": it.get("id"), "line": f"✅ 완료 확인: {title}"})
            continue
        now = f"지금 비중 {w * 100:.1f}%({md(sess)} 종가)" if known else "지금 비중 확인 필요"
        r = row("ledger", sym, side, f"{title}. {now}. {it.get('decision_short', '')}".rstrip(". "))
        if it.get("postponed"):
            raise_to(r, CHECK, "다시 정하기로 한 일이라 결정 카드가 먼저")
        if not known:
            raise_to(r, CHECK, "계좌 비중을 못 읽음, 이미 넣으셨는지부터 확인")
        said = entered_on(cards, it, name(r), today)
        if said and kind == "manual":
            says.append(f"{title}: {md(said)}에 넣었다고 하셨습니다. 체결 기록을 확인한 뒤 장부에서 닫습니다.")
            continue
        if said and weekdays_after(said, today) <= 1:
            says.append(f"{title}: {md(said)}에 넣었다고 하셔서 오늘은 쉽니다. 체결을 확인하는 중입니다.")
            continue
        if said:
            raise_to(r, CHECK, f"{md(said)}에 넣었다고 하셨는데 계좌 기록은 아직 그대로")
        out.append(r)
    return out, "S7_MISSING" if pos is None and status == "OK" else status


# --- one message -------------------------------------------------------------------------------------------------

def cross_checks(rows):
    buys = [r for r in rows if r["level"] != HOLD and r["side"] == "buy"]
    for r in buys if len(buys) > 1 else []:
        raise_to(r, CHECK, f"사는 주문이 {len(buys)}건이라 돈이 모자랄 수 있음")
    for r in rows:
        if sum(x["ticker"] == r["ticker"] for x in rows) > 1:
            raise_to(r, CHECK, "같은 종목이 두 곳에서 나옴, 하나만")


def message(rows, says, today, missing, urgent):
    """missing: what could not be read (post). urgent: ... and an order may be hiding there (phone too)."""
    live, held = [r for r in rows if r["level"] != HOLD], [r for r in rows if r["level"] == HOLD]
    notes = list(dict.fromkeys(says + missing))
    if not rows and not notes:
        return None, None, None

    def item(r):
        return f"- **{name(r)}** ({r['text']})" + (f": {', '.join(r['why'])}" if r["why"] else "")

    count = len({name(r) for r in live})
    parts = [f"[통합점검 화면 열기]({DASH})",
             f"🔴 **오늘({md(today)}) 저녁 키움 주문 {count}건.** 이미 넣었으면 다시 넣지 마세요." if live
             else f"🟡 오늘({md(today)}) 저녁에 넣을 주문이 있는지 다 확인하지 못했습니다." if missing
             else f"🟢 오늘({md(today)}) 저녁에 넣을 주문은 없습니다."]
    for level, head in ((GO, "넣을 주문"), (CHECK, "넣기 전에 사장실에 먼저 물어보세요"), (HOLD, "넣지 마세요")):
        some = [r for r in rows if r["level"] == level]
        if some:
            parts.append(f"**{head}**\n" + "\n".join(map(item, some)))
    if any(r["src"] in ("ledger", "engine") for r in live):
        notes.append("직접 하실 일과 지수 3배 할 일은 통합점검 화면에 안 나옵니다. 이 글에서만 보입니다.")
    if notes:
        parts.append("\n".join("- " + n for n in notes))
    push = card = None
    if live:
        names = list(dict.fromkeys(name(r) + ("(먼저 확인)" if r["level"] == CHECK else "") for r in live))
        push = (f"🔴 오늘 저녁 키움 주문 {count}건: {' · '.join(names[:4])}" + (f" 외 {len(names) - 4}건" if len(names) > 4 else "")
                + ". 이미 넣었으면 다시 넣지 마세요")
        own = list(dict.fromkeys(name(r) for r in live if r["src"] == "ledger"))
        card = {"question": f"{md(today)} 저녁 주문, 키움에 넣으셨나요?" + (f" ({OWN}{', '.join(own)})" if own else ""),
                "recommended": 0, "options": [
            {"label": "다 넣었음", "consequence": "직접 하실 일은 하루 쉬고 계좌에 들어왔는지 봅니다. 자동 주문표는 날마다 새로 나옵니다."},
            {"label": "일부만 넣었거나 안 넣음", "consequence": "직접 하실 일은 다음 개장일 저녁에 다시 알립니다. 자동 주문표는 오늘로 끝납니다."}]}
    elif urgent:
        push = "🟡 오늘 저녁 넣을 주문이 있는지 다 확인하지 못했습니다. 사장실 글을 열어 보세요"
    return push, "\n\n".join(parts), card


def main():
    root, today, orders_path, cards_path = sys.argv[1:5]
    core = os.path.join(root, "workspace", "outputs", "auto-core")
    dec, t2rc = load(core, "LATEST_DECISION.json"), load(core, "LATEST_T2RC_CHECK.json")
    dec, t2rc = dec if isinstance(dec, dict) else {}, t2rc if isinstance(t2rc, dict) else {}
    out = {"schema": "evening-orders-check-3.0", "today_kst": today, "status": "OK", "tonight": tonight_of(dec, today),
           "push": None, "post": None, "card": None, "done": []}
    if out["tonight"] != "CLOSED":  # a market holiday stays silent
        says, missing, urgent = [], [], False
        orders, cards = read_orders(orders_path), load(cards_path) if cards_path != "-" else None
        ledger, out["status"] = ledger_rows(root, today, cards if isinstance(cards, list) else [], says, out["done"])
        rows = (core_rows(dec, orders, t2rc, weekend_notes(root, today), today) + user_rows(orders, dec, today)
                + engine_rows(dec, today, says) + ledger)
        cross_checks(rows)
        if not this_run(dec, today):
            urgent = True
            missing.append("오늘 자동 판단 결과가 없어, 밤에 장이 열리는지와 자동 주문표를 확인하지 못했습니다.")
        elif dec.get("status") != "OK":
            # The morning alert already told it; the phone rings again only while the 3x product is held.
            urgent = bool((dec.get("growth_engine") or {}).get("holding_boost"))
            missing.append("오늘 자동 판단이 끝까지 돌지 못했습니다. 아침에 알린 것과 같은 일입니다.")
        if orders is None:
            urgent = True
            missing.append("화면에 올라온 주문을 읽지 못했습니다. 직접 정하신 주문이 있으면 화면에서 확인해 주세요.")
        if out["status"] in ("LEDGER_UNREADABLE", "LEDGER_FORMAT"):
            urgent = True
            missing.append("직접 하실 주문 장부에 읽지 못한 곳이 있습니다. 사장실에서 확인하겠습니다.")
        out["push"], out["post"], out["card"] = message(rows, says, today, missing, urgent)
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
