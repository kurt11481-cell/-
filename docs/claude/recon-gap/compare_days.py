"""recon-gap: many synthetic mornings through the reconciliation before and after the change.

    python compare_days.py <folder of the base commit> <folder of the changed commit> [cases] [seed] [small]

Both folders are scratch copies OUTSIDE the repository (git archive, extracted). A folder with .git is refused. The
accounts, prices and fills are made up here; nothing is read from the repository's outputs, no network, no Kiwoom,
and nothing is written. Each case is a few U.S. sessions with random fills (some on both sides of the 06:15 KST
record, some Kiwoom day-session ones) and the daily runs after them; a run that passes becomes the next baseline.
Holiday and settlement dates are a model (Korean settlement = U.S. T+1, then the next Korean business day).

With the word small, half of the fills are worth 15 to 90 USD and half 4000 to 20000: a small one can hide in the fee
range of a large one, so a few cases stay on hold and the old code passes a few wrong ones (see question 4).

Four questions, one line each:
  1 wherever the old code passed, is the new result the same to the letter?          -> "changed where old passed: 0"
  2 does every case end reconciled?                                                  -> "cases not reconciled: new 0"
  3 is money or a fill that cannot be explained ever passed?                         -> "wrong passes: cash 0, fill 0"
  4 where the true data fit but the cash does not (a small fill was put on the wrong date), does money missing by just
    that much pass?                                                                 -> "only in new: 0"
The unverified-outflow reads (ust21132) are not modelled here.
"""
import importlib.util
import random
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta
from decimal import Decimal as D
from pathlib import Path

sys.dont_write_bytecode = True
if len(sys.argv) < 3:
    sys.exit(__doc__)
OLD, NEW = (Path(item).resolve() for item in sys.argv[1:3])
SMALL = "small" in sys.argv[3:]
CASES, SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 1500, int(sys.argv[4]) if len(sys.argv) > 4 else 7
for folder in (OLD, NEW):
    if (folder / ".git").exists() or not (folder / "manage-us-stock-strategy/tests").is_dir():
        sys.exit("give scratch copies without .git")
sys.path[:0] = [str(NEW / "manage-us-stock-strategy/scripts"), str(NEW / "manage-us-stock-strategy/tests")]
import auto_core_reconcile as new  # noqa: E402
import cash_flow_evidence as cfe  # noqa: E402
from test_auto_core import BUY, SELL, day_trade, trade_row  # noqa: E402
from test_auto_core_reconcile_orddt import daily_read, row  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "old_reconcile", OLD / "manage-us-stock-strategy/scripts/auto_core_reconcile.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
if not hasattr(new, "window_settlement") or hasattr(old, "window_settlement"):
    sys.exit("the first folder must be the base commit and the second the changed one")

KST, TABLE = new.KST, cfe.load_classification()
US_MARKET = {date(2026, 11, 26), date(2026, 12, 25), date(2027, 1, 1), date(2027, 1, 18), date(2027, 2, 15)}
US_BANK = US_MARKET | {date(2026, 10, 12), date(2026, 11, 11)}
KOREA = {date(2026, 10, 9), date(2026, 12, 25), date(2027, 1, 1), date(2027, 2, 8), date(2027, 2, 9), date(2027, 3, 1)}
STARTS = [date(2026, 10, 5), date(2026, 11, 5), date(2026, 12, 21), date(2027, 1, 4), date(2027, 2, 1),
          date(2027, 2, 22)]


def next_open(day, closed):
    day += timedelta(1)
    while day.weekday() > 4 or day in closed:
        day += timedelta(1)
    return day


def settles(session):
    return next_open(next_open(session, US_BANK), KOREA)


class Fill:
    def __init__(self, session, ticker, side, quantity, price, at):
        self.session, self.ticker, self.side, self.quantity, self.at = session, ticker, side, quantity, at
        self.price, self.sign = D(price), 1 if side == SELL else -1
        self.gross = quantity * self.price
        self.fee = (self.gross * D("0.0007")).quantize(D("0.01"))
        self.net = self.gross - self.sign * self.fee


def passed(result):
    return result["I2"]["status"] == result["I3"]["status"] == "PASS"


def mornings(fills, start, end, skipped, judge):
    """Every daily run from start to end: [(day, passed, reasons)]."""
    first_cash, base, previous, log, day = D("50000"), None, None, [], start
    while day <= end:
        now = datetime.combine(day, time(6, 15), tzinfo=KST)
        today, day = day, day + timedelta(1)
        if today.weekday() in (0, 6) or today in skipped:
            continue
        done = [item for item in fills if item.at <= now]
        held = {ticker: 1000 - sum(item.sign * item.quantity for item in done if item.ticker == ticker)
                for ticker in ("AAA", "BBB", "CCC")}
        cash = first_cash + sum((item.sign * item.net for item in done), D(0))
        if base is None:
            base = (now, held, cash)
            continue

        def order_reads(days):
            return [daily_read(one.strftime("%Y%m%d"), [
                row(f"{index:07d}", item.ticker, item.side, item.quantity, str(item.price),
                    (item.at - timedelta(seconds=1)).strftime("%H:%M:%S"), item.at.strftime("%H:%M:%S"))
                for index, item in enumerate(done) if item.session == one]) for one in days]

        def trade_reads(requests):
            out = []
            for request in requests:
                name, rows = request["params"]["base_dt"], []
                for ticker in ("AAA", "BBB", "CCC"):
                    mine = [item for item in done if item.ticker == ticker and item.session.strftime("%Y%m%d") == name]
                    bought, sold = ([item for item in mine if item.side == side] for side in (BUY, SELL))
                    if mine:
                        rows.append(day_trade(ticker, bought=sum(item.quantity for item in bought),
                                              buy_amount=str(sum((item.gross for item in bought), D(0))),
                                              sold=sum(item.quantity for item in sold),
                                              sell_amount=str(sum((item.gross for item in sold), D(0)))))
                out.append({"operation": "account_day_trades_read", "bridge_status": "PASS",
                            "request_params": {"base_dt": name}, "pagination": {"complete": True}, "data": rows})
            return out

        first = base[0].date() - timedelta(1)
        days = [first + timedelta(offset) for offset in range((today - first).days + 1)]
        if len(days) > new.FILL_WINDOW_MAXIMUM_DAYS:
            log.append((today, False, ["FILL_WINDOW_TOO_LONG"]))
            break
        parsed, errors = new.parse_fills(order_reads(days))
        assert not errors, errors
        by_date = {}
        for item in done:
            by_date.setdefault(settles(item.session), []).append(item)
        slots = [{"slot": f"d{index}", "settlement_date": when,
                  **{side: sum((item.net for item in by_date[when] if item.side == kind), D(0))
                     for side, kind in (("SELL", SELL), ("BUY", BUY))}}
                 for index, when in enumerate(sorted(one for one in by_date if one > today)[:4], 1)]
        rows = [trade_row(when.strftime("%Y%m%d"), f"{index:09d}", item.ticker, item.side, item.quantity,
                          str(item.gross), str(item.fee), str(item.net))
                for when in by_date if first <= when < today for index, item in enumerate(by_date[when])]

        def prior_sessions():
            reads = order_reads([datetime.strptime(request["params"]["ord_dt"], "%Y%m%d").date()
                                 for request in new.prior_fill_requests(first)])
            found, read = new.parse_fills(reads)[0], new.day_trade_requests(new.fills_after(parsed, base[0]))
            wanted = [item for item in new.prior_day_trade_requests(days, found + parsed) if item not in read]
            return {"fills": found, "results": trade_reads(wanted)}

        result = judge(prior_sessions, dict(
            baseline_holdings=base[1], baseline_time=base[0],
            cash_baseline={"cash": base[2], "at": base[0], "reason": None, "reference": {}}, broker_holdings=held,
            broker_cash=cash, fills=parsed, fill_errors=[],
            day_trade_results=trade_reads(new.day_trade_requests(new.fills_after(parsed, base[0]))), rows=rows,
            slots=slots, slot_errors=[], open_order_count=0, now=now, table=TABLE,
            carried=new.carried_settlements(previous, today)))
        log.append((today, passed(result), result["I2"]["reasons"] + result["I3"]["reasons"]))
        previous = {"generated_at": now.isoformat(), "invariants": {"I3": result["I3"]}}
        if passed(result):
            base = (now, held, cash)
    return log


def case(rng):
    start, fills = rng.choice(STARTS), []
    day, sessions, late = start, rng.randint(2, 7), rng.choice([0, 0, .15, .4])
    while sessions:
        if day.weekday() < 5 and day not in US_MARKET:
            sessions -= 1
            for _ in range(rng.choice([0, 1, 1, 2, 3])):
                ticker, side = rng.choice(["AAA", "BBB", "CCC"]), rng.choice([SELL, BUY])
                quantity, price = rng.randint(1, 60), f"{rng.uniform(5, 400):.4f}"
                if SMALL:
                    price = f"{rng.uniform(*rng.choice([(15, 90), (4000, 20000)])) / quantity:.4f}"
                if rng.random() < late:
                    clock = time(rng.choice([6, 6, 7]), rng.randint(0, 59))
                    at = datetime.combine(day + timedelta(1), clock, tzinfo=KST)
                elif rng.random() < .1:
                    at = datetime.combine(day, time(11, rng.randint(0, 59)), tzinfo=KST)
                else:
                    at = datetime.combine(day, time(rng.choice([22, 23]), 40), tzinfo=KST)
                fills.append(Fill(day, ticker, side, quantity, price, at))
        day += timedelta(1)
    skipped = {start + timedelta(rng.randint(2, 10)) for _ in range(rng.choice([0, 0, 1, 2]))}
    return fills, start, day + timedelta(8), skipped


def main():
    counts, wrong, largest, hidden_largest = Counter(), Counter(), D(0), D(0)
    tamper = random.Random(SEED + 1)

    def judge_old(_prior, known):
        return old.explain_change(**known)

    def judge_new(prior, known):
        nonlocal largest, hidden_largest
        result, before = new.explain_change(**known, prior_sessions=prior), old.explain_change(**known)
        counts["runs"] += 1
        if passed(before):
            counts["old passed"] += 1
            counts["changed where old passed"] += before != result
        elif passed(result):
            counts["old held, new passed"] += 1
        if passed(result):
            largest = max(largest, abs(D(result["I3"]["unexplained_usd"])))
        off = D(str(tamper.choice([-1, 1]) * tamper.uniform(1.6, 3000))).quantize(D("0.01"))
        moved = new.explain_change(**{**known, "broker_cash": known["broker_cash"] + off}, prior_sessions=prior)
        counts["cash tried"] += 1
        wrong["cash"] += passed(moved)
        gap, why = D(result["I3"]["unexplained_usd"]), result["I2"]["reasons"] + result["I3"]["reasons"]
        if why and all(reason.startswith("CASH_CHANGE_NOT_EXPLAINED:") for reason in why):
            short = {**known, "broker_cash": known["broker_cash"] - gap}
            if passed(new.explain_change(**short, prior_sessions=prior)):
                wrong["by the gap, old too" if passed(old.explain_change(**short)) else "by the gap, only new"] += 1
        if known["slots"]:
            hidden = tamper.choice(known["slots"])
            unseen = {**known, "slots": [item for item in known["slots"] if item is not hidden]}
            result_unseen = new.explain_change(**unseen, prior_sessions=prior)
            gap = D(result_unseen["I3"]["unexplained_usd"])
            why = result_unseen["I2"]["reasons"] + result_unseen["I3"]["reasons"]
            if why and all(reason.startswith("CASH_CHANGE_NOT_EXPLAINED:") for reason in why):
                short = {**unseen, "broker_cash": unseen["broker_cash"] - gap}
                if passed(new.explain_change(**short, prior_sessions=prior)):
                    both = passed(old.explain_change(**short))
                    wrong["a hidden slot, old too" if both else "a hidden slot, only new"] += 1
                    if not both:
                        hidden_largest = max(hidden_largest, abs(gap))
        window = new.fills_after(known["fills"], known["baseline_time"])
        if window:
            gone = tamper.choice(window)
            fewer = new.explain_change(**{**known, "fills": [item for item in known["fills"] if item is not gone]},
                                       prior_sessions=prior)
            counts["fill tried"] += 1
            wrong["fill"] += passed(fewer)
        return result

    for name, judge in (("old", judge_old), ("new", judge_new)):
        rng, unfinished, longest = random.Random(SEED), 0, 0
        for _ in range(CASES):
            streak, log = 0, mornings(*case(rng), judge)
            for _day, good, _why in log:
                streak = 0 if good else streak + 1
                longest = max(longest, streak)
            unfinished += bool(log) and not log[-1][1]
        counts[f"{name} unfinished"], counts[f"{name} longest"] = unfinished, longest
    print(f"cases {CASES} seed {SEED} runs {counts['runs']} old passed {counts['old passed']} "
          f"old held and new passed {counts['old held, new passed']}")
    print("changed where old passed:", counts["changed where old passed"])
    print(f"cases not reconciled: old {counts['old unfinished']} new {counts['new unfinished']} "
          f"(longest run of holds: old {counts['old longest']} new {counts['new longest']})")
    print(f"wrong passes: cash {wrong['cash']} of {counts['cash tried']}, fill {wrong['fill']} of "
          f"{counts['fill tried']}; largest unexplained on a pass {largest}")
    print(f"money missing by just a misplaced small fill passes: only in new: {wrong['by the gap, only new']}, "
          f"in both: {wrong['by the gap, old too']}")
    print(f"a settlement amount is hidden and its money too: passes only in new: {wrong['a hidden slot, only new']} "
          f"(largest {hidden_largest}), in both: {wrong['a hidden slot, old too']}")
    return 1 if counts["changed where old passed"] or (counts["new unfinished"] and not SMALL) or wrong["cash"] \
        or wrong["fill"] or wrong["by the gap, only new"] or wrong["a hidden slot, only new"] else 0


if __name__ == "__main__":
    sys.exit(main())
