#!/usr/bin/env python3
"""python3 -I test_evening_orders.py  — made-up tickers and numbers only, no account data."""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "evening-orders-check-v3.py")
MON, TUE, WED, THU, HOL = "2027-01-04", "2027-01-05", "2027-01-06", "2027-01-07", "2027-01-18"
SAT = "2027-01-02"


def ticket(i, tk, side, session, issued):
    return {"ticket_id": i, "ticker": tk, "side": side, "session": session, "issuedAt": issued + " 07:45 KST",
            "qty": 12345, "price": 678.9}


def order(t, state="pending", **x):
    return {"id": t["ticket_id"], "data": {"ticker": t["ticker"], "side": t["side"], "session": t["session"],
            "issuedAt": t["issuedAt"], "status": "official", "source": "auto-core", "qty": t["qty"], "price": t["price"],
            "outcome": {"state": state}, **x}}


def decision(run, buy, tickets=(), **x):
    return {"run_day_kst": run, "generated_at": run + "T00", "buy_session": buy, "decision_mode": "apply", "status": "OK",
            "tickets": list(tickets), "dashboard": {"orders": []}, **x}


def check(dec, ok=("buy", "sell"), verdict="MATCH", detail=("EXQQ", "EXTQ"), sell=(), **x):
    return {"day_kst": dec["run_day_kst"], "decision": {"generated_at": dec["generated_at"]}, "verdict": verdict,
            "c3": {s: {"confirmed_before": s in ok, "matched": []} for s in ("buy", "sell")},
            "circuit_detail": {k: {"sell_target": k in sell} for k in detail}, **x}


def engine(sell=(), buy=None, **x):
    return {"switch_due": True, "sell_all": list(sell), "buy": buy, "fresh": True, "near_average": False, "problems": [],
            "holding_boost": True, "names": {"boost": "EXTQ"}, "line": "지수 엔진: 할 일(주문 아님)", **x}


def item(i="L1", sym="EXSX", side="sell", kind="weight_le", v=0.0, **x):
    return {"id": i, "status": "open", "side": side, "symbol": sym, "title": f"{sym} 모두 팔기", "decision_short": "12/06 결정",
            "opened": "2026-12-09", "done": {"kind": kind, "value": v}, **x}


def card(day, answer, own="EXSX 팔기"):
    return {"date": day, "answer": answer, "question": "저녁 주문, 키움에 넣으셨나요?" + (f" (직접 하실 일: {own})" if own else "")}


class T(unittest.TestCase):
    def run_it(self, today, dec=None, orders="none", ledger=(), weights=None, notes=(), t2rc="same", cards=None, raw=None):
        with tempfile.TemporaryDirectory() as d:
            def put(rel, x):
                p = os.path.join(d, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False))
                return p
            if ledger is not None:
                put("docs/claude/ceo-open-actions.json", {"items": list(ledger)})
            if dec is not None:
                put("workspace/outputs/auto-core/LATEST_DECISION.json", dec)
                if t2rc == "same":
                    t2rc = check(dec)
            if isinstance(t2rc, dict):
                put("workspace/outputs/auto-core/LATEST_T2RC_CHECK.json", t2rc)
            w = {"EXSX": 0.06} if weights is None else weights
            if w is not False:
                put("workspace/outputs/auto-core/2027-01-02/s7/2026-12-31/portfolio-exposure-review.1.json",
                    {"positions": [{"symbol": k, "weight": v} for k, v in w.items()]})
            for file, text in notes:
                put(f"workspace/outputs/pre-open/{file}.md", text)
            if isinstance(orders, list):
                orders = put("orders.txt", "\n".join(json.dumps({"notice": "data {x}", **o}, ensure_ascii=False) for o in orders))
            if raw is not None:
                orders = put("orders.txt", raw)
            a = [sys.executable, "-I", TOOL, d, today, orders, "-" if cards is None else put("cards.json", cards)]
            r = subprocess.run(a, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
            out = json.loads(r.stdout)
            for k in ("push", "post"):                      # never a quantity, price or amount
                self.assertNotRegex(out[k] or "", r"12345|678\.9|\$|\d+주")
            self.assertNotRegex(out["push"] or "", r"%")
            for o in (out["card"] or {"options": []})["options"]:
                self.assertLessEqual(len(o["label"].encode()), 40); self.assertLessEqual(len(o["consequence"].encode()), 200)
            if out["card"]:
                self.assertIn("🔴", out["push"])
            return out

    def silent(self, o):
        self.assertEqual((o["push"], o["post"], o["card"]), (None, None, None))

    def asks(self, o, who):
        self.assertIn(who + "(먼저 확인)", o["push"]); self.assertNotIn("**넣을 주문**", o["post"])

    # nights without work
    def test_nothing_to_do_is_silent(self):
        self.silent(self.run_it(TUE, decision(TUE, TUE)))

    def test_holiday_is_silent_even_with_open_work(self):
        t = ticket("AT-1", "EXQQ", "buy", "2027-01-19", "2027-01-16")
        o = self.run_it(HOL, decision("2027-01-16", "2027-01-19", [t], growth_engine=engine(["EXTQ"])), [order(t)], [item()])
        self.assertEqual(o["tonight"], "CLOSED"); self.silent(o)
        self.silent(self.run_it("2027-01-01", decision("2027-01-01", MON), "none", [item()]))

    # core tickets
    def test_normal_ticket(self):
        t = ticket("AT-1", "EXQQ", "sell", TUE, TUE)
        o = self.run_it(TUE, decision(TUE, TUE, [t]), [order(t)])
        self.assertEqual(o["push"], "🔴 오늘 저녁 키움 주문 1건: EXQQ 팔기. 이미 넣었으면 다시 넣지 마세요")
        self.assertIn("**넣을 주문**", o["post"]); self.assertEqual(len(o["card"]["options"]), 2)

    def test_unconfirmed_ticket_is_never_an_order(self):
        t = ticket("AT-1", "EXQQ", "sell", TUE, TUE); d = decision(TUE, TUE, [t])
        old = check(d); old["decision"]["generated_at"] = "earlier"
        for c in (check(d, ok=()), check(d, ok=("buy",)), old, None):
            for docs in ("none", [order(t)]):               # a document on the screen does not prove the check
                o = self.run_it(TUE, d, docs, t2rc=c)
                self.assertIsNone(o["push"]); self.assertIsNone(o["card"])
                self.assertIn("**넣지 마세요**", o["post"]); self.assertIn("입력 금지", o["post"])
        c = check(d, ok=()); c["c3"]["sell"]["matched"] = ["AT-1"]
        self.assertIn("**넣을 주문**", self.run_it(TUE, d, [order(t)], t2rc=c)["post"])

    def test_confirmed_ticket_missing_on_the_screen_still_rings(self):
        t = ticket("AT-1", "EXQQ", "sell", TUE, TUE)
        self.asks(self.run_it(TUE, decision(TUE, TUE, [t]), "none"), "EXQQ 팔기")
        for raw in (None, "", "not json", '{"count": 1}'):
            self.asks(self.run_it(TUE, decision(TUE, TUE, [t]), "-", raw=raw), "EXQQ 팔기")

    def test_independent_check_disagrees(self):
        t = ticket("AT-1", "EXQQ", "sell", TUE, TUE); d = decision(TUE, TUE, [t])
        for v in ("MISMATCH", "ERROR"):
            self.asks(self.run_it(TUE, d, [order(t)], t2rc=check(d, verdict=v)), "EXQQ 팔기")

    def test_entered_or_filled_order_is_left_out(self):
        t = ticket("AT-1", "EXQQ", "sell", TUE, TUE)
        for state in ("filled", "partial", "unfilled", "not_entered"):
            self.silent(self.run_it(TUE, decision(TUE, TUE, [t]), [order(t, state)]))

    def test_stale_ticket_is_not_repeated(self):
        t = ticket("AT-1", "EXQQ", "sell", MON, SAT)
        o = self.run_it(TUE, decision(SAT, MON, [t]), [order(t)])               # Tuesday's run is missing
        self.assertEqual(o["tonight"], "UNKNOWN"); self.assertIn("🟡", o["push"]); self.assertNotIn("EXQQ", o["post"])

    def test_monday_weekend_note(self):
        b, s = ticket("AT-1", "EXQQ", "buy", MON, SAT), ticket("AT-2", "EXSL", "sell", MON, SAT)
        d, docs = decision(SAT, MON, [b, s]), [order(b), order(s)]
        line = "- EXQQ 매수 미국 2027-01-04: %s\n- EXSL 매도 미국 2027-01-04: GO(매도)\n"
        go, stop = line % "GO", line % "재검토(매수 입력 보류) — 회사 공시"
        self.assertIn("2건: EXQQ 사기 · EXSL 팔기.", self.run_it(MON, d, docs, notes=[(MON + "-monday", go)])["push"])
        for notes in ([(MON + "-monday", stop)], [(MON + "-monday", go), (MON + "-monday-2", stop)],
                      [(MON + "-monday", stop), (MON + "-monday-2", go)]):
            o = self.run_it(MON, d, docs, notes=notes)
            self.assertIn("1건: EXSL 팔기.", o["push"]); self.assertIn("넣기 보류", o["post"])
        o = self.run_it(MON, d, docs)
        self.assertIn("EXQQ 사기(먼저 확인)", o["push"]); self.assertNotIn("EXSL 팔기(먼저", o["push"])
        o = self.run_it(MON, d, docs, notes=[("2026-12-28-monday", go.replace(MON, "2026-12-28"))])
        self.assertIn("EXQQ 사기(먼저 확인)", o["push"])                        # last week's GO does not count

    def test_after_a_monday_holiday(self):
        day = "2027-01-19"
        b, s = ticket("AT-1", "EXQQ", "buy", day, "2027-01-16"), ticket("AT-2", "EXSL", "sell", day, "2027-01-16")
        d = decision(day, day, dashboard={"orders": [{**b, "id": "AT-1"}, {**s, "id": "AT-2"}]})
        o = self.run_it(day, d, [order(b), order(s)])
        self.assertIn("EXQQ 사기(먼저 확인) · EXSL 팔기.", o["push"])
        old = decision("2027-01-16", day, [s])                                   # Tuesday's run is missing
        self.asks(self.run_it(day, old, [order(s)]), "EXSL 팔기")

    def test_buys_need_the_card_and_the_cash(self):
        a, b = ticket("AT-1", "EXQQ", "buy", TUE, TUE), ticket("AT-2", "EXTQ", "buy", TUE, TUE)
        self.assertEqual(self.run_it(TUE, decision(TUE, TUE, [a, b]), [order(a), order(b)])["push"].count("(먼저 확인)"), 2)
        d = decision(TUE, TUE, [a])
        self.assertIn("EXQQ 사기.", self.run_it(TUE, d, [order(a)])["push"])
        self.asks(self.run_it(TUE, d, [order(a)], t2rc=check(d, sell=("EXQQ",))), "EXQQ 사기")
        self.asks(self.run_it(TUE, d, [order(a)], t2rc=check(d, detail=())), "EXQQ 사기")

    def test_same_symbol_twice(self):
        t = ticket("AT-1", "EXSX", "sell", TUE, TUE)
        o = self.run_it(TUE, decision(TUE, TUE, [t], growth_engine=engine(["EXSX"])), [order(t)], [item()])
        self.assertIn("1건: EXSX 팔기(먼저 확인).", o["push"]); self.assertEqual(o["post"].count("하나만"), 3)

    def test_compare_mode_and_failed_run_give_no_ticket(self):
        t = ticket("AT-1", "EXQQ", "sell", TUE, TUE)
        self.silent(self.run_it(TUE, decision(TUE, TUE, [t], decision_mode="compare")))
        for s in ("FAIL", "HOLD"):
            o = self.run_it(TUE, decision(TUE, TUE, status=s))
            self.assertIsNone(o["push"]); self.assertIn("🟡", o["post"]); self.assertNotIn("🟢", o["post"])

    # index engine
    def test_engine_sells_first(self):
        o = self.run_it(TUE, decision(TUE, TUE, growth_engine=engine(["EXTQ"], "EXQQ")))
        self.assertIn("1건: EXTQ 팔기.", o["push"]); self.assertIn("EXQQ 사기는 체결을 확인한 다음 날", o["post"])
        self.assertIn("화면에 안 나옵니다", o["post"])

    def test_engine_doubts_ask_first(self):
        for x in ({"near_average": True}, {"problems": ["SPLIT_SUSPECTED:EXTQ:1"]}, {"fresh": False}):
            self.asks(self.run_it(TUE, decision(TUE, TUE, growth_engine=engine(["EXTQ"], **x))), "EXTQ 팔기")
        self.asks(self.run_it(TUE, decision(TUE, TUE, status="HOLD", growth_engine=engine((), "EXQQ"))), "EXQQ 사기")
        day = "2027-01-19"
        self.asks(self.run_it(day, decision("2027-01-16", day, growth_engine=engine((), "EXQQ"))), "EXQQ 사기")

    def test_engine_exit_is_never_lost(self):
        for today, dec in ((TUE, decision(TUE, None, status="FAIL")), (MON, decision(SAT, None, status="FAIL")),
                           (THU, decision(TUE, TUE)), (TUE, decision(SAT, MON))):
            dec["growth_engine"] = engine(["EXTQ"], "EXQQ")
            self.asks(self.run_it(today, dec), "EXTQ 팔기")
        o = self.run_it(THU, decision(TUE, TUE, growth_engine=engine(["EXBE"], "EXTQ")))   # an old switch-on is dropped
        self.assertNotIn("EXBE", o["post"]); self.assertNotIn("EXTQ", o["post"]); self.assertIn("🟡", o["push"])

    def test_engine_could_not_judge(self):
        e = engine(switch_due=False, line="지수 엔진: 3배를 끌지 판정을 못 함")
        o = self.run_it(TUE, decision(TUE, TUE, status="FAIL", growth_engine=e))
        self.assertIn("🟡", o["push"]); self.assertIn("판정을 못 함", o["post"])
        o = self.run_it(TUE, decision(TUE, TUE, status="FAIL", alerts=[{"code": "ENGINE", "line": "지수 엔진: 옮기지 못함"}]))
        self.assertIn("옮기지 못함", o["post"])

    # owner's orders and the ledger
    def test_owner_order_and_unknown_core_order(self):
        def doc(i, **x):
            return {"id": i, "data": {"ticker": "EXLM", "side": "sell", "session": TUE, "status": "user", **x}}
        o = self.run_it(TUE, decision(TUE, TUE), [doc("UD-1"), doc("AT-9", ticker="EXZZ", status="official"),
                        doc("OI-1", ticker="EXAA·EXBB", side=None, status="shadow", type="지시 없음")])
        self.assertIn("2건: EXLM 팔기 · EXZZ 팔기(먼저 확인).", o["push"]); self.assertNotIn("EXAA", o["post"])
        self.assertIn("EXLM 팔기.", self.run_it(TUE, decision(TUE, TUE), [doc("UD-1", side="SELL")])["push"])
        self.assertIn("방향 확인 필요(먼저 확인)", self.run_it(TUE, decision(TUE, TUE), [doc("UD-1", side=None)])["push"])

    def test_unread_sources_ring(self):
        o = self.run_it(TUE, decision(TUE, TUE), "-")
        self.assertIn("🟡", o["push"]); self.assertIsNone(o["card"])
        o = self.run_it(TUE, decision(TUE, TUE), ledger=None)
        self.assertEqual(o["status"], "LEDGER_UNREADABLE"); self.assertIn("🟡", o["push"]); self.assertIn("장부", o["post"])
        self.assertIn("🟡", self.run_it(TUE, None)["push"])

    def test_ledger_keeps_v2_rules(self):
        d = decision(TUE, TUE)
        self.assertIn("EXSX 팔기.", self.run_it(TUE, d, ledger=[item()])["push"])
        self.silent(self.run_it(TUE, d, ledger=[item(opens_on=WED)]))
        self.assertIn("EXSX", self.run_it(TUE, d, ledger=[item(opens_on=TUE)])["push"])
        self.assertEqual(self.run_it(TUE, d, ledger=[item(opens_on="1/6")])["status"], "LEDGER_FORMAT")
        o = self.run_it(TUE, d, ledger=[item()], weights={"EXQQ": 0.2})          # sold out
        self.silent(o); self.assertEqual(len(o["done"]), 1)

    def test_ledger_without_a_weight_asks_first(self):
        d, buy = decision(TUE, TUE), item(sym="EXNW", side="buy", kind="weight_gt", title="EXNW 새로 사기")
        for w in (False, {}, {"EXSX": None}, {"EXSX": "0.06"}, {"EXSX": True}, {"EXSX": float("nan")}):
            o = self.run_it(TUE, d, ledger=[item()], weights=w)                  # no file, an empty file, not a number
            self.asks(o, "EXSX 팔기"); self.assertEqual(o["done"], []); self.assertIn("비중 확인 필요", o["post"])
            self.assertEqual(o["status"], "S7_MISSING" if not w else "OK")
        self.asks(self.run_it(TUE, d, ledger=[buy], weights=False), "EXNW 사기")
        o = self.run_it(TUE, d, ledger=[buy])                                    # readable file, not held yet: 0%
        self.assertIn("EXNW 사기.", o["push"]); self.assertIn("**넣을 주문**", o["post"]); self.assertIn("0.0%", o["post"])

    def test_ledger_status_typo_is_told(self):
        d = decision(TUE, TUE)
        for s in ("opne", "Open", None):
            o = self.run_it(TUE, d, ledger=[item(status=s)])
            self.assertEqual(o["status"], "LEDGER_FORMAT"); self.assertIn("🟡", o["push"]); self.assertIn("장부", o["post"])
        for s in ("done", "closed"):
            self.silent(self.run_it(TUE, d, ledger=[item(status=s)]))

    def test_postponed_item_waits_for_its_decision(self):
        self.asks(self.run_it(TUE, decision(TUE, TUE), ledger=[item(postponed="1/4까지 미룸")]), "EXSX 팔기")

    def test_answer_rests_one_evening_only(self):
        yes, other = card(MON, "다 넣었음"), card(TUE, "다 넣었음", own="")
        o = self.run_it(TUE, decision(TUE, TUE), ledger=[item()], cards=[yes])
        self.assertIsNone(o["push"]); self.assertIn("오늘은 쉽니다", o["post"]); self.assertIn("🟢", o["post"])
        for today in (WED, THU):                              # later cards that did not name the item do not hush it
            o = self.run_it(today, decision(today, today), ledger=[item()], cards=[yes, other, card(WED, "다 넣었음", "EXZZ 팔기")])
            self.asks(o, "EXSX 팔기"); self.assertIn("아직 그대로", o["post"]); self.assertIn("EXSX 팔기", o["card"]["question"])
        o = self.run_it(WED, decision(WED, WED), ledger=[item()], cards=[yes, card(TUE, "일부만 넣었거나 안 넣음")])
        self.assertIn("EXSX 팔기.", o["push"])
        o = self.run_it("2027-01-11", decision("2027-01-09", "2027-01-11"), ledger=[item()], cards=[card("2027-01-08", "다 넣었음")])
        self.assertIsNone(o["push"])                          # Friday -> Monday
        o = self.run_it(TUE, decision(TUE, TUE), ledger=[item()], cards=[{"date": MON, "question": "L1 오늘 주문", "answer": "주문 넣었음"}])
        self.assertIsNone(o["push"])                          # a card of v2
        o = self.run_it(TUE, decision(TUE, TUE), ledger=[item()], cards=[card(TUE, "다 넣었음")])
        self.assertIn("EXSX 팔기.", o["push"])                # today's own card does not count

    def test_mixed_holding_rests_until_closed(self):
        c = [card(MON, "다 넣었음"), card(TUE, "", own="EXZZ 팔기"), card(WED, "", own="")]
        self.assertIsNone(self.run_it(THU, decision(THU, THU), ledger=[item(kind="manual")], cards=c)["push"])

    def test_answer_does_not_hush_todays_ticket(self):
        t = ticket("AT-1", "EXQQ", "sell", TUE, TUE)
        self.assertIn("EXQQ", self.run_it(TUE, decision(TUE, TUE, [t]), [order(t)], cards=[card(MON, "다 넣었음", "")])["push"])


if __name__ == "__main__":
    unittest.main()
