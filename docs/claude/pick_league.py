"""종목 고르기 시합 채점기 (v0.5, 2026-12-22). 표시·채점 전용 — 주문·수량·정책·코어에 닿지 않는다.
매주 한 번(금요일 종가), 선수(모델·지시문 판·기계 선수)가 나스닥100 종목마다 -5~+5 점수를 낸다. 점수 = 앞으로 20거래일 동안 이 묶음 안에서 얼마나 앞설지.
장부 한 파일에 세 가지 줄만 덧붙인다(줄마다 앞 줄의 해시를 묾):
 issue  = 선수의 점수(다음 거래일 개장 09:30 ET 전)     result = 끝난 회차의 종목별 수익(한 번만)     card = 사장이 승인한 칸
끝날 값이 없거나 하루 40% 넘게 움직인 종목이 있으면 settle은 적지 않고 HOLD로 멈춘다(가격을 잠깐 못 받았거나 분할이 아직 반영되지 않은 값을 굳히지 않으려는 것). 사람이 확인한 뒤 사라진 종목은 --gone, 진짜 움직임은 --ok로 하나씩 넣는다.
대표는 판정이 swap인 도전자(둘이면 t가 큰 쪽)로만, 나온 다음 회차에 바뀐다. 대표나 swap이 난 도전자의 모델을 더는 쓸 수 없을 때만 --handover(그때부터 견주기를 새로 셈).
넣는 순서: 기계 선수 둘 → 대표 → 도전자.
판정은 장부만 읽는다. 가격은 issue와 settle 때만 읽으므로, 나중에 가격 자료가 바뀌거나 사라져도 지난 판정이 변하지 않는다.
 skill  = 3달 오름폭과 60일 흔들림에 기댄 몫을 뺀 순위 상관(주 판정값)      ic = 빼지 않은 순위 상관(표시)
 basket = 위 10종목을 들고 20위 밖으로 밀린 것만 매주 바꾸는 바구니 − QQQ, 왕복 0.5% 비용 뒤(동점이면 들고 있던 종목 먼저, 그다음 기준일+기호의 해시 순서)
 swing  = 위 5종목 20거래일 − QQQ, 비용 뒤(동점은 같은 비중으로 나눔)
판정값은 끝난 회차 13과 26의 배수에서만 보인다(연습 제외). learn은 회차별 맞음·틀림만 낸다.
자료 폴더 D = pick_league_data.py collect가 만든 것(D/px/<종목>.json [[날짜, 종가, 종가, 거래량], ...], D/members.json, D/bundle.txt)
쓰는 법: issue --data D --ledger L --entrant NAME [--scores answer.json --model M --effort E --prompt P.md] [--champion [--handover 까닭]] [--short-week] [--practice]
 settle --data D --ledger L [--gone 종목]... [--ok 종목]... / score --ledger L / card --ledger L --look N --rung K --ref 카드ID / learn --ledger L --entrant NAME / verify --ledger L / --selftest"""
import argparse, datetime as dt, hashlib, json, math, os, sys, tempfile
from zoneinfo import ZoneInfo
H, TOP, BUF, SWING, COST, NWLAG, STEP, WINDOW = 20, 10, 20, 5, 0.005, 4, 26, 104
MAXFROZEN, MAXGAP, MAXMISS, MAXPROMPT, JUMP, MOM, VOL = 0.05, 4, 2, 4000, 0.4, 63, 60
MACHINES = ('base_mom', 'base_attn')
RUNGS = ((26, 2.3, None), (52, 2.3, 0.0), (104, 2.6, 0.05))   # 끝난 회차, skill t, 바구니−QQQ 비용 뒤 연 수익(초과)
SWAP_T, SWING_T = 1.65, 2.3   # 대표 바꾸기, 스윙 합격
NY = ZoneInfo('America/New_York'); day = dt.date.fromisoformat

# ---- 장부
def rows(path): return [json.loads(x) for x in open(path, encoding='utf-8') if x.strip()] if os.path.exists(path) else []
def digest(row): return hashlib.sha256(json.dumps({k: v for k, v in row.items() if k != 'sha'}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
def verify(ledger):
    prev = 'START'
    for i, r in enumerate(ledger):
        if r['prev'] != prev or r['sha'] != digest(r): raise SystemExit('LEDGER_BROKEN line %d' % (i + 1))
        prev = r['sha']
    return prev
def append(path, row):
    row['prev'] = verify(rows(path)); row['sha'] = digest(row)
    with open(path, 'a', encoding='utf-8', newline='\n') as f: f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n')
    return row
def pick(led, kind, practice): return [r for r in led if r['kind'] == kind and r['practice'] == bool(practice)]
def stamp(now): return now.astimezone(dt.timezone.utc).isoformat(timespec='seconds')
def myself(): return hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()

# ---- 가격과 점수 내기
def load(folder):
    px, dv = {}, {}; folder = os.path.join(folder, 'px')
    for f in sorted(os.listdir(folder)):
        if f.endswith('.json'):
            d = json.load(open(os.path.join(folder, f), encoding='utf-8')); s = f[:-5]
            px[s] = {r[0]: r[2] for r in d if r[2]}; dv[s] = {r[0]: r[1] * r[3] for r in d if r[1] and len(r) > 3 and r[3]}
    return px, dv
def universe(px, basis, mem=None): return sorted(s for s in px if s != 'QQQ' and px[s] and max(px[s]) == basis and (mem is None or s in mem))
def datasha(px, syms): return hashlib.sha256(json.dumps({s: sorted(px[s].items())[-253:] for s in list(syms) + ['QQQ'] if s in px}, sort_keys=True).encode()).hexdigest()
def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2
        i = j + 1
    return r
def spread(m):   # 순위를 -5~+5 점수로. 값이 없으면 0
    g = sorted(s for s in m if m[s] is not None); rk = rank([m[s] for s in g]); out = {s: 0 for s in m}
    out.update({s: round(-5 + 10 * r / (len(g) - 1), 2) for s, r in zip(g, rk)}); return out
def base_mom(px, dv, basis, mem=None):   # 최근 한 달을 뺀 1년 오름폭
    def f(p): d = sorted(p); return p[d[-22]] / p[d[-253]] - 1 if len(d) > 253 else None
    return spread({s: f(px[s]) for s in universe(px, basis, mem)})
def base_attn(px, dv, basis, mem=None):   # 거래대금 5일 평균 ÷ 그 앞 15일 평균
    def f(p): d = sorted(p); a = [p[t] for t in d[-20:]]; return (sum(a[15:]) / 5) / (sum(a[:15]) / 15) if len(a) == 20 and d[-1] == basis and sum(a[:15]) else None
    return spread({s: f(dv.get(s, {})) for s in universe(px, basis, mem)})
def tape(px, basis, mem=None):   # 장세 꼬리표: 판정에 쓰지 않고 나눠 보기만
    q = [px['QQQ'][d] for d in sorted(px['QQQ']) if d <= basis]; ab = []
    for s in universe(px, basis, mem):
        v = [px[s][d] for d in sorted(px[s])][-20:]
        if len(v) == 20: ab.append(v[-1] > sum(v) / 20)
    return dict(qqq_vs_200=round(q[-1] / (sum(q[-200:]) / 200) - 1, 4) if len(q) >= 200 else None, above20=round(sum(ab) / len(ab), 3) if ab else None)
def issue(px, path, entrant, scores, practice, now, meta, short_week=False, champion=False, mem=None, handover=None):
    led = rows(path); verify(led); basis = max(px['QQQ']); uni = universe(px, basis, mem); miss = sorted(set(mem or []) - set(uni)); mine = pick(led, 'issue', practice)
    if [s for s in scores if s not in uni]: raise SystemExit('UNKNOWN_SYMBOLS %s' % [s for s in scores if s not in uni])
    if [s for s in uni if s not in scores]: raise SystemExit('PARTIAL_SCORES %s' % [s for s in uni if s not in scores])
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not abs(v) <= 5 for v in scores.values()): raise SystemExit('BAD_SCORE')
    same = [r for r in mine if r['basis'] == basis]; old = [r for r in mine if r['entrant'] == entrant]
    if any(r['basis'] == basis for r in old): raise SystemExit('ALREADY_ISSUED')
    if champion and (entrant in MACHINES or any(r.get('champion') for r in same)): raise SystemExit('BAD_CHAMPION')
    line = [r for r in mine if r.get('champion')]
    if champion and line and not practice and not handover:   # 판정 없이 대표를 바꾸거나, 바꿀 때가 됐는데 안 바꾸는 것을 막음
        g = report(path)['LINE']; due = {k: v['t'] for k, v in g['duels'].items() if v['verdict'] == 'swap'}; want = max(due, key=due.get) if due else g['champion']
        if entrant != want: raise SystemExit('BAD_CHAMPION want %s' % want)
    if not practice:
        d = day(basis); ai = entrant not in MACHINES; last = max((r['basis'] for r in mine if r['basis'] != basis), default=None)
        if d.weekday() != 4 and not (d.weekday() == 3 and short_week): raise SystemExit('NOT_FRIDAY %s' % basis)
        if last and (d - day(last)).days < 5: raise SystemExit('TOO_SOON %s' % last)
        if len(miss) > MAXMISS: raise SystemExit('MISSING_PRICE %s' % miss)
        if champion and not all(any(r['entrant'] == m for r in same) for m in MACHINES): raise SystemExit('MACHINES_FIRST')
        if any(r['data_sha'] != datasha(px, uni) for r in same): raise SystemExit('DATA_DIFFERS')
        if ai and not all(meta.get(k) for k in ('model', 'effort', 'prompt_sha', 'bundle_sha')): raise SystemExit('META_MISSING')
        if ai and any(r['meta'][k] != meta[k] for r in old for k in ('model', 'effort', 'prompt_sha')): raise SystemExit('ENTRANT_CHANGED')
        if ai and any(r['meta']['bundle_sha'] != meta['bundle_sha'] for r in same if r['entrant'] not in MACHINES): raise SystemExit('DATA_DIFFERS')
        if ai and not champion and line and not any(r.get('champion') for r in same): raise SystemExit('CHAMPION_FIRST')
    row = dict(kind='issue', v='0.5', entrant=entrant, basis=basis, issued_at=stamp(now), practice=bool(practice), n=len(uni), missing=miss, data_sha=datasha(px, uni), scores={s: scores[s] for s in sorted(scores)}, tape=tape(px, basis, mem), meta=meta)
    if champion: row['champion'] = True
    if champion and handover: row['handover'] = handover
    return append(path, row)

# ---- 끝난 회차의 수익을 장부에 한 번만 적기
def settle(px, path, now, ok=(), gone=()):
    led = rows(path); verify(led); cal = sorted(px['QQQ']); out = []
    for practice in (False, True):
        iss, done = pick(led, 'issue', practice), {r['basis'] for r in pick(led, 'result', practice)}; bases = sorted({r['basis'] for r in iss})
        for i, b in enumerate(bases):
            after = [d for d in cal if d > b]
            if b in done or len(after) < H + 1: continue
            if b not in px['QQQ']: raise SystemExit('BASIS_NOT_IN_PRICES %s' % b)
            e, x = after[0], after[H]; nxt = next((d for d in cal if i + 1 < len(bases) and d > bases[i + 1]), None); z = min(nxt, x) if nxt else x   # 다음 회차가 20거래일 안에 없으면 거기서 끝냄
            ret, frozen, jump = {}, [], []; syms = sorted({s for r in iss if r['basis'] == b for s in r['scores']})
            for s in syms:
                p = px.get(s, {}); past = [d for d in sorted(p) if d <= b]
                if e not in p or len(past) < 2: frozen.append(s); continue
                at = lambda t: p[max(d for d in p if d <= t)]; w = [p[d] for d in sorted(p) if e <= d <= x]
                if x not in p: frozen.append(s)
                if any(abs(k / j - 1) > JUMP for j, k in zip(w, w[1:])): jump.append(s)
                c = [p[d] for d in past[-VOL - 1:]]; g = [k / j - 1 for j, k in zip(c, c[1:])]; a = sum(g) / len(g)
                ret[s] = [round(v, 6) for v in (at(x) / p[e] - 1, at(z) / p[e] - 1, p[past[-1]] / p[past[-min(MOM + 1, len(past))]] - 1, math.sqrt(sum((k - a) ** 2 for k in g) / len(g)))]
            if set(frozen) - set(gone) or set(jump) - set(ok): raise SystemExit('HOLD %s 값없음 %s 움직임 %s' % (b, sorted(set(frozen) - set(gone)), sorted(set(jump) - set(ok))))
            q = px['QQQ']; out.append(append(path, dict(kind='result', v='0.5', practice=practice, basis=b, entry=e, exit=x, week_end=z, days=cal.index(z) - cal.index(e), qqq=[round(q[x] / q[e] - 1, 6), round(q[z] / q[e] - 1, 6)], ret=ret, frozen=frozen, jump=jump, state='VOID' if len(frozen) > MAXFROZEN * len(syms) else 'DONE', settled_at=stamp(now), data_sha=datasha(px, syms), tool_sha=myself())))
    return out

# ---- 채점(장부만 읽음)
def corr(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b); x = sum((p - ma) * (q - mb) for p, q in zip(a, b)); y = math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)); return x / y if y > 1e-12 else 0.0
def strip(a, f):   # a에서 f에 기댄 몫을 뺀 나머지
    ma, mf = sum(a) / len(a), sum(f) / len(f); v = sum((x - mf) ** 2 for x in f); b = sum((x - ma) * (y - mf) for x, y in zip(a, f)) / v if v > 1e-9 else 0.0
    return [x - ma - b * (y - mf) for x, y in zip(a, f)]
def tstat(x):
    n = len(x); m = sum(x) / n; e = [v - m for v in x]; g = sum(v * v for v in e) / n
    for k in range(1, min(NWLAG, n)): g += 2 * (1 - k / NWLAG) * sum(e[i] * e[i - k] for i in range(k, n)) / n
    return m / math.sqrt(g / n) if g > 0 and n > 2 else None
def late(row, res):   # 개장 뒤에 냈거나, 금요일이 열렸는데 목요일로 낸 회차
    b, e = day(row['basis']), day(res['entry'])
    return dt.datetime.fromisoformat(row['issued_at']) >= dt.datetime.combine(e, dt.time(9, 30), NY) or (not row['practice'] and b.weekday() == 3 and (e - b).days == 1)
def score_row(row, res):
    if res is None: return dict(state='OPEN')
    if late(row, res): return dict(state='LATE')
    if res['state'] != 'DONE': return dict(state='VOID')
    S = sorted(s for s in row['scores'] if s in res['ret']); sc = [row['scores'][s] for s in S]; rv, mom, vol = ([res['ret'][s][k] for s in S] for k in (0, 2, 3)); left, tot = SWING, 0.0
    for v in sorted(set(sc), reverse=True):   # 동점은 같은 비중으로 나눔
        g = [r for r, c in zip(rv, sc) if c == v]; take = min(left, len(g)); tot += take * sum(g) / len(g); left -= take
        if not left: break
    f1 = rank(mom); f2 = strip(rank(vol), f1)
    return dict(state='DONE', basis=row['basis'], ic=corr(rank(sc), rank(rv)), skill=corr(strip(strip(rank(sc), f1), f2), rank(rv)), swing=tot / SWING - res['qqq'][0] - COST)
def basket(rs, results):   # 끝난 회차마다 [다음 회차까지의 수익 − QQQ − 비용, 바꾼 비율, 거래일 수]
    hold, out = [], []
    for r in rs:
        x = results[r['basis']]; o = sorted((s for s in r['scores'] if s in x['ret']), key=lambda s: (-r['scores'][s], s not in hold, hashlib.sha256((r['basis'] + s).encode()).hexdigest()))
        top = set(o[:BUF]); keep = [s for s in hold if s in top]; new = [s for s in o if s not in keep][:TOP - len(keep)]; hold = keep + new
        out.append((sum(x['ret'][s][1] for s in hold) / len(hold) - x['qqq'][1] - COST * len(new) / TOP, len(new) / TOP, x['days']))
    return out
def ladder(rec, cards):   # 26회차마다 한 칸 오르거나 내림. 오르는 것은 그 회차의 사장 카드가 장부에 있을 때만
    k, hist = 0, []
    for n in range(STEP, len(rec) + 1, STEP):
        w, r = rec[max(0, n - WINDOW):n], rec[n - STEP:n]; t = tstat([x['skill'] for x in w]); y = sum(x['basket'] for x in w) / sum(x['days'] for x in w) * 252
        beat = all(all(m in x['mach'] for x in w) and sum(x['skill'] - x['mach'][m][0] for x in w) > 0 for m in MACHINES)
        a = day(rec[n - STEP - 1]['basis']) if n > STEP else day(r[0]['basis']) - dt.timedelta(7); gap = round((day(r[-1]['basis']) - a).days / 7) - STEP; act = 'stay'
        if sum(x['skill'] for x in r) <= 0: act = 'down' if k else 'stay'; k = max(0, k - 1)
        elif k < len(RUNGS) and n >= RUNGS[k][0] and t is not None and t >= RUNGS[k][1] and beat and (RUNGS[k][2] is None or y > RUNGS[k][2]):
            if gap > MAXGAP: act = 'show_only'
            elif cards.get(n) == k + 1: k += 1; act = 'up'
            else: act = 'card_needed'
        hist.append(dict(look=n, rung=k, act=act, skill_t=t, basket_year=y, beats_machines=beat, gap=gap))
    return hist
def duel(new, old, first):   # 같은 회차에서 skill 차이. new·old = {basis: skill}
    b = sorted(x for x in set(new) & set(old) if x >= first); n = len(b) // STEP * STEP
    if not n: return dict(common=len(b), verdict='wait')
    d = [new[x] - old[x] for x in b[:n]][-WINDOW:]; t = tstat(d); return dict(common=len(b), look=n, diff=sum(d) / len(d), t=t, verdict='swap' if t is not None and t >= SWAP_T else 'keep')
def summary(v, sc, results, practice):
    st = [sc[r['sha']] for r in v]; ok = [(r, x) for r, x in zip(v, st) if x['state'] == 'DONE']; n = len(ok); weeks = round((day(v[-1]['basis']) - day(v[0]['basis'])).days / 7)
    c = dict(rounds=len(v), done=n, late=sum(x['state'] == 'LATE' for x in st), void=sum(x['state'] == 'VOID' for x in st), skipped=max(0, weeks + 1 - len(v)), jump=sorted({s for r, _ in ok for s in results[r['basis']]['jump']}))
    look = n if practice else (n // STEP * STEP or (13 if n >= 13 else 0)); rec = [dict(x, basket=b[0], turn=b[1], days=b[2]) for (_, x), b in zip(ok, basket([r for r, _ in ok], results))][:look]   # 정해 둔 때의 값만
    if look:
        u = rec[-WINDOW:]; c.update(look=look, basket_year=sum(x['basket'] for x in u) / sum(x['days'] for x in u) * 252, turnover=sum(x['turn'] for x in u) / len(u))
        for f in ('skill', 'ic', 'swing'): a = [x[f] for x in u]; c[f] = sum(a) / len(a); c[f + '_t'] = tstat(a)
    return c, rec
def report(path, practice=False):
    all_ = rows(path); verify(all_); led = sorted(pick(all_, 'issue', practice), key=lambda r: r['basis']); results = {r['basis']: r for r in pick(all_, 'result', practice)}; by = {}
    for r in led: by.setdefault(r['entrant'], []).append(r)
    sc = {r['sha']: score_row(r, results.get(r['basis'])) for r in led}; done = {k: {r['basis']: sc[r['sha']] for r in v if sc[r['sha']]['state'] == 'DONE'} for k, v in by.items()}
    line = [r for r in led if r.get('champion')]; res = {k: summary(v, sc, results, practice)[0] for k, v in by.items()}
    if not line or practice: return res
    c, rec = summary(line, sc, results, False)
    for x in rec: x['mach'] = {m: (done[m][x['basis']]['skill'], done[m][x['basis']]['swing']) for m in MACHINES if x['basis'] in done.get(m, {})}
    hist = ladder(rec, {r['look']: r['rung'] for r in pick(all_, 'card', False)}); now = line[-1]['entrant']; run = list(line)
    while len(run) > 1 and run[-2]['entrant'] == now and not run[-1].get('handover'): run.pop()
    first = run[-1]['basis']; val = lambda k: {b: x['skill'] for b, x in done[k].items()}; u = rec[-WINDOW:]
    c.update(champion=now, since=first, rung=hist[-1]['rung'] if hist else 0, history=hist, duels={k: duel(val(k), val(now), first) for k in by if k not in MACHINES and k != now})
    c['swing_pass'] = c.get('look', 0) >= STEP and c['swing_t'] is not None and c['swing_t'] >= SWING_T and all(all(m in x['mach'] for x in u) and sum(x['swing'] - x['mach'][m][1] for x in u) > 0 for m in MACHINES)
    res['LINE'] = c; return res
def card(path, look, rung, ref, now):   # 사장 카드로 승인된 칸을 적음. 채점기가 card_needed를 낸 마지막 판정에만
    h = report(path).get('LINE', {}).get('history', [])
    if not ref or not h or h[-1]['look'] != look or h[-1]['act'] != 'card_needed' or rung != h[-1]['rung'] + 1: raise SystemExit('NO_PROPOSAL')
    return append(path, dict(kind='card', v='0.5', practice=False, look=look, rung=rung, ref=ref, at=stamp(now)))
def learn(path, entrant):   # 배우는 데 쓰는 값: 마지막으로 끝난 회차의 크게 맞은 5·틀린 5. 평균·t는 내지 않음
    led = rows(path); verify(led); d = [(r['basis'], r, x) for p in (False, True) for x in pick(led, 'result', p) for r in pick(led, 'issue', p) if r['entrant'] == entrant and r['basis'] == x['basis'] and score_row(r, x)['state'] == 'DONE']
    if not d: return dict(state='NONE')
    b, r, x = max(d, key=lambda q: q[0]); S = sorted(s for s in r['scores'] if s in x['ret']); got = spread({s: x['ret'][s][0] for s in S}); fit = sorted(S, key=lambda s: -r['scores'][s] * got[s])
    f = lambda q: [dict(s=s, score=r['scores'][s], came=got[s], tag=r['meta'].get('tags', {}).get(s)) for s in q]; return dict(basis=b, entrant=entrant, right=f(fit[:5]), wrong=f(fit[:-6:-1]))

# ---- 자체 시험
def selftest():
    import random
    rnd = random.Random(3); days = []; d = dt.date(2025, 1, 3); ok = []; T = lambda n, v: ok.append((n, bool(v)))
    while len(days) < 760:
        if d.weekday() < 5: days.append(d.isoformat())
        d += dt.timedelta(1)
    names = ['S%02d' % i for i in range(60)]; full = {'QQQ': {}}; al = {}; v = 100.0
    for t in days: v *= 1 + rnd.gauss(.0004, .012); full['QQQ'][t] = v
    for s in names:
        v = 50.0; full[s] = {}; a = 0
        for i, t in enumerate(days):
            if i % 20 == 0: a = rnd.gauss(0, .002); al[(s, i // 20)] = a
            v *= 1 + a + rnd.gauss(0, .015); full[s][t] = v
    vol = {s: {t: 1e6 * (3 if s == 'S07' and i >= 755 else 1) for i, t in enumerate(days)} for s in names}
    cut = lambda j, src=full: {s: {t: src[s][t] for t in days[max(0, j - 270):j + 1] if t in src[s]} for s in src}
    at = lambda i, h='T22:00:00+00:00': dt.datetime.fromisoformat(days[i] + h); fri = [i for i in range(300, 755) if day(days[i]).weekday() == 4]
    M = dict(model='m', effort='e', prompt_sha='p', bundle_sha='b'); good = lambda i: {s: max(-5, min(5, round(al[(s, (i + 5) // 20)] * 1500))) for s in names}; dice = lambda i=0: {s: rnd.randint(-5, 5) for s in names}; one = {s: 1 for s in names}
    def refuse(name, code, f):
        try: f(); T(name, False)
        except SystemExit as e: T(name, str(e).startswith(code))
    def play(path, weeks, champ, machine=dice):   # champ(q) = 그 회차 대표 이름. 바뀌는 때는 handover로 넣음
        for q, i in weeks:
            c = cut(i); ho = '시험' if q and champ(q) != champ(q - 1) else None
            for m in MACHINES: issue(c, path, m, machine(i), False, at(i), {})
            for e, g in sorted((('good', good), ('rand', dice)), key=lambda x: x[0] != champ(q)): issue(c, path, e, g(i), False, at(i), M, champion=champ(q) == e, handover=ho if champ(q) == e else None)
        settle(full, path, at(759))
    with tempfile.TemporaryDirectory() as tmp:
        P = lambda n: os.path.join(tmp, n + '.jsonl'); L = P('main'); play(L, list(enumerate(fri[:31])), lambda q: 'good'); r = report(L); led = rows(L); row = led[2]; res = next(x for x in led if x['kind'] == 'result'); e = [t for t in days if t > row['basis']]
        T('실력 있는 선수 skill > 0.1', r['good']['skill'] > .1); T('무작위 선수 |skill| < 0.08', abs(r['rand']['skill']) < .08); T('26회차 값만 보임', r['good']['look'] == 26 and r['good']['done'] == 31); T('무작위 도전자는 대표를 못 바꿈', r['LINE']['duels']['rand']['verdict'] == 'keep'); T('빠진 회차 0', r['good']['skipped'] == 0)
        T('카드 없이는 칸이 안 오르고 카드를 부름', r['LINE']['rung'] == 0 and r['LINE']['history'][-1]['act'] == 'card_needed'); refuse('부르지 않은 칸은 카드로도 못 적음', 'NO_PROPOSAL', lambda: card(L, 26, 2, 'x', at(700))); card(L, 26, 1, 'cmsg_x', at(700)); T('사장 카드를 적으면 칸 1', report(L)['LINE']['rung'] == 1); refuse('같은 카드 두 번 거부', 'NO_PROPOSAL', lambda: card(L, 26, 1, 'x', at(700)))
        T('다시 settle해도 줄이 늘지 않음', settle(full, L, at(759)) == []); S = names; hand = {s: full[s][e[20]] / full[s][e[0]] - 1 for s in S}; T('수익 손계산(다음 거래일 종가 → 20거래일 뒤)', res['entry'] == e[0] and res['exit'] == e[20] and all(abs(res['ret'][s][0] - hand[s]) < 1e-6 for s in S)); T('바구니 구간은 다음 회차 들어가는 날까지', res['days'] == 5 and res['week_end'] == e[5])
        z = score_row(row, res); top = sorted(set(row['scores'].values()), reverse=True); flat = score_row(dict(row, scores={s: 0 for s in S}), res); T('모두 같은 점수면 ic = 0, 위 5 = 묶음 평균', flat['ic'] == 0 and abs(flat['swing'] - (sum(res['ret'][s][0] for s in S) / 60 - res['qqq'][0] - COST)) < 1e-9)
        k = {s: res['ret'][s] for s in S}; T('오름폭 순위·흔들림 순위·둘을 섞은 순위를 그대로 낸 점수의 skill = 0', all(abs(score_row(dict(row, scores=q), res)['skill']) < 1e-9 for q in (spread({s: k[s][2] for s in S}), spread({s: k[s][3] for s in S}))) and abs(score_row(dict(row, scores={s: 0 for s in S}), res)['skill']) < 1e-9)
        two = [x for x in led if x.get('entrant') == 'rand'][:2]; R = {x['basis']: x for x in led if x['kind'] == 'result'}; od = lambda x: sorted(S, key=lambda s: (-x['scores'][s], hashlib.sha256((x['basis'] + s).encode()).hexdigest())); o1 = od(two[0]); o2 = sorted(S, key=lambda s: (-two[1]['scores'][s], s not in o1[:10], hashlib.sha256((two[1]['basis'] + s).encode()).hexdigest())); b = basket(two, R); T('바구니 손계산: 첫 회차 수익·비용, 둘째 회차 바꾼 비율', abs(b[0][0] - (sum(full[s][e[5]] / full[s][e[0]] - 1 for s in o1[:10]) / 10 - (full['QQQ'][e[5]] / full['QQQ'][e[0]] - 1) - COST)) < 1e-5 and abs(b[1][1] - len([s for s in o1[:10] if s not in o2[:20]]) / 10) < 1e-12)
        T('개장 뒤에 낸 점수는 LATE, 개장 전은 받음', score_row(dict(row, issued_at=e[0] + 'T15:00:00+00:00'), res)['state'] == 'LATE' and score_row(dict(row, issued_at=e[0] + 'T12:00:00+00:00'), res)['state'] == 'DONE'); T('금요일이 열렸는데 목요일로 낸 회차는 LATE', score_row(dict(row, basis=days[fri[0] - 1], issued_at=days[fri[0] - 1] + 'T22:00:00+00:00'), dict(res, entry=days[fri[0]]))['state'] == 'LATE')
        # 가격이 끊기거나 사라진 종목
        def once(src, nm, okay=(), gone=()):
            q = P(nm); issue(cut(fri[0]), q, 'x', one, True, at(fri[0]), {}); got = settle(src, q, at(759), okay, gone); return got[0] if got else None
        T('20거래일 전이면 적지 않음(OPEN)', once({s: {t: p for t, p in q.items() if t <= e[19]} for s, q in full.items()}, 'open') is None and report(P('open'), True)['x']['done'] == 0)
        G1 = dict(full, S01={t: p for t, p in full['S01'].items() if t <= e[5]}); G2 = dict(full, S02={t: p / (3 if t >= e[4] else 1) for t, p in full['S02'].items()})
        refuse('끝날 값이 없으면 적지 않고 멈춤', 'HOLD', lambda: once(G1, 'h1')); refuse('하루 40% 넘게 뛰면 적지 않고 멈춤', 'HOLD', lambda: once(G2, 'h2')); refuse('움직임 확인(ok)으로 빠진 값은 못 넣음', 'HOLD', lambda: once(G1, 'h3', ['S01'])); T('멈춘 회차는 장부에 없고, 가격을 다시 받으면 적힘', len(rows(P('h1'))) == 1 and settle(full, P('h1'), at(759))[0]['frozen'] == [])
        g = once(G1, 'one', (), ['S01']); T('사라진 1종목은 마지막 값으로 넣고 표시', g['frozen'] == ['S01'] and g['state'] == 'DONE' and abs(g['ret']['S01'][0] - (full['S01'][e[5]] / full['S01'][e[0]] - 1)) < 1e-6)
        g = once({s: ({t: p for t, p in q.items() if t <= e[5]} if s in names[:4] else q) for s, q in full.items()}, 'four', (), names[:4]); T('5% 넘게 사라지면 VOID', g['state'] == 'VOID'); g = once(G2, 'split', ['S02']); T('확인한 큰 움직임은 표시하고 적음', g['jump'] == ['S02'])
        T('한 번 적은 회차는 가격이 사라져도 판정이 그대로', settle({s: {t: p for t, p in full[s].items() if t > days[650]} for s in ['QQQ'] + names[:30]}, L, at(759)) == [] and report(L)['good'] == r['good'])
        # 거부
        K = fri[31]; c = cut(K); N = P('new'); refuse('빠진 종목 있으면 거부', 'PARTIAL_SCORES', lambda: issue(c, L, 'good', {s: 1 for s in names[:15]}, False, at(K), M)); refuse('금요일이 아니면 거부', 'NOT_FRIDAY', lambda: issue(cut(K - 1), L, 'good', one, False, at(K), M)); refuse('같은 회차 두 번 거부', 'ALREADY_ISSUED', lambda: issue(cut(fri[30]), L, 'good', one, False, at(K), M)); refuse('숫자 아닌 점수 거부', 'BAD_SCORE', lambda: issue(c, L, 'good', dict(one, S00=float('nan')), False, at(K), M))
        refuse('기계 선수보다 먼저 대표를 넣으면 거부', 'MACHINES_FIRST', lambda: issue(c, N, 'good', one, False, at(K), M, champion=True)); issue(c, N, 'base_mom', one, False, at(K), {}); refuse('기계 선수는 대표가 못 됨', 'BAD_CHAMPION', lambda: issue(c, N, 'base_attn', one, False, at(K), {}, champion=True))
        refuse('가격이 다르면 거부', 'DATA_DIFFERS', lambda: issue(dict(c, S05={t: p * (1.01 if t == days[K - 3] else 1) for t, p in c['S05'].items()}), N, 'good', one, False, at(K), M)); refuse('AI인데 모델·노력·지시문이 없으면 거부', 'META_MISSING', lambda: issue(c, N, 'good', one, False, at(K), {})); refuse('지시문이 바뀌면 새 선수', 'ENTRANT_CHANGED', lambda: issue(c, L, 'good', one, False, at(K), dict(M, prompt_sha='q')))
        half = {s: 1 for s in names[:50]}; mm = names[:50] + ['GONE']; w = issue(c, P('mm'), 'x', half, True, at(K), {}, mem=mm); refuse('명단 가격이 셋 넘게 빠지면 거부', 'MISSING_PRICE', lambda: issue(c, P('mm'), 'y', half, False, at(K), M, mem=mm + ['G2', 'G3'])); T('명단 밖 종목은 빼고, 빠진 종목은 적음', w['n'] == 50 and w['missing'] == ['GONE'])
        few = P('few'); [issue(cut(fri[i]), few, 'x', one, False, at(fri[i]), M) for i in (0, 1, 3)]; settle(full, few, at(759)); f = report(few)['x']; T('13회차 전에는 판정값 숨김', 'skill' not in f and f['done'] == 3); T('건너뛴 회차 셈', f['skipped'] == 1); R3 = [x for x in rows(few) if x['kind'] == 'result']; T('건너뛴 주가 있으면 바구니 거래일 수가 늘어남', [x['days'] for x in R3] == [5, 10, 20])
        am = base_attn(full, vol, days[-1]); T('거래대금이 뛴 종목이 관심비 1등', max(am, key=am.get) == 'S07' and am['S07'] == 5); tp = tape(full, days[-1]); T('장세 꼬리표 손계산', abs(tp['qqq_vs_200'] - round(full['QQQ'][days[-1]] / (sum(full['QQQ'][t] for t in days[-200:]) / 200) - 1, 4)) < 1e-9)
        # 사다리
        def rec(xs, bk=.003, m=0.0, gap=0, where=10): return [dict(basis=(dt.date(2027, 1, 8) + dt.timedelta(7 * (i + (gap if i >= where else 0)))).isoformat(), skill=x, basket=bk, days=5, mach={k: (m, 0) for k in MACHINES}) for i, x in enumerate(xs)]
        up = [.1 + (.02 if i % 2 else -.02) for i in range(200)]; yes = {26: 1, 52: 2, 104: 3}; ru = lambda q, c=yes: [h['rung'] for h in ladder(q, c)]
        T('카드가 있으면 칸은 26·52·104회차에서 1·2·3', ru(rec(up[:104])) == [1, 2, 2, 3]); T('26회차 카드를 거절하면 52회차에도 칸 1만 부름', ladder(rec(up[:52]), {})[1]['act'] == 'card_needed' and ru(rec(up[:52]), {52: 2}) == [0, 0] and ru(rec(up[:52]), {52: 1}) == [0, 1]); T('104회차 뒤 거꾸로 맞히면 카드 없이도 26회차마다 한 칸씩 내려감', ru(rec(up[:104] + [-x for x in up[:78]])) == [1, 2, 2, 3, 2, 1, 0])
        T('5번 건너뛰면 표시만', ladder(rec(up[:26], gap=5), yes)[0]['act'] == 'show_only' and ru(rec(up[:26], gap=4)) == [1]); T('26회차 사이의 빈 5주도 셈', [h['act'] for h in ladder(rec(up[:52], gap=5, where=26), yes)] == ['up', 'show_only']); T('기계 선수보다 낮으면 못 오름', ru(rec(up[:52], m=.2)) == [0, 0]); T('바구니가 QQQ에 지면 칸 1에서 멈춤', ru(rec(up[:104], bk=-.001)) == [1, 1, 1, 1])
        # 대표 바꾸기: 처음 30회차는 무작위가 대표, 뒤는 good
        L2 = P('swap'); play(L2, list(enumerate(fri[:62])), lambda q: 'good' if q >= 30 else 'rand'); z = report(L2)['LINE']; T('대표가 바뀌어도 줄은 이어짐', z['rounds'] == 62 and z['champion'] == 'good' and z['since'] == days[fri[30]] and z['duels']['rand']['verdict'] == 'keep')
        L3 = P('back'); play(L3, list(enumerate(fri[:40])), lambda q: 'good' if q < 8 else 'rand'); T('더 나은 도전자(옛 대표 포함)는 26회차 뒤 swap', report(L3)['LINE']['duels']['good']['verdict'] == 'swap')
        c = cut(fri[40]); [issue(c, L3, m, one, False, at(fri[40]), {}) for m in MACHINES]; refuse('바꿀 때가 됐는데 옛 대표를 넣으면 거부', 'BAD_CHAMPION want good', lambda: issue(c, L3, 'rand', one, False, at(fri[40]), M, champion=True)); issue(c, L3, 'good', one, False, at(fri[40]), M, champion=True); T('swap이면 다음 회차부터 도전자가 대표', report(L3)['LINE']['champion'] == 'good')
        L4 = P('retire'); play(L4, list(enumerate(fri[:40])), lambda q: 'good' if q < 8 else 'rand'); [issue(c, L4, m, one, False, at(fri[40]), {}) for m in MACHINES]; refuse('도전자를 대표보다 먼저 넣으면 거부', 'CHAMPION_FIRST', lambda: issue(c, L4, 'good', one, False, at(fri[40]), M)); issue(c, L4, 'rand', one, False, at(fri[40]), M, champion=True, handover='good 종료'); c = cut(fri[41]); [issue(c, L4, m, one, False, at(fri[41]), {}) for m in MACHINES]; issue(c, L4, 'rand', one, False, at(fri[41]), M, champion=True); T('swap 난 도전자가 끝나면 handover 한 번으로 이어지고 견주기를 새로 셈', report(L4)['LINE']['since'] == days[fri[40]])
        c = cut(K); [issue(c, L, m, one, False, at(K), {}) for m in MACHINES]; refuse('판정 없이 대표를 바꾸면 거부', 'BAD_CHAMPION want good', lambda: issue(c, L, 'rand', one, False, at(K), M, champion=True))
        le = learn(L, 'good'); T('learn은 맞음·틀림 5개씩만, 평균 없음', len(le['right']) == 5 and len(le['wrong']) == 5 and set(le) == {'basis', 'entrant', 'right', 'wrong'})
        led = rows(L); led[1]['scores']['S00'] = 5 if led[1]['scores']['S00'] != 5 else 4; open(L, 'w', encoding='utf-8').write('\n'.join(json.dumps(x, ensure_ascii=False, sort_keys=True) for x in led) + '\n'); refuse('고친 줄 잡기', 'LEDGER_BROKEN', lambda: verify(rows(L)))
    for k, v in ok: print('PASS' if v else 'FAIL', k)
    print('%d/%d' % (sum(v for _, v in ok), len(ok))); return all(v for _, v in ok)

if __name__ == '__main__':
    if '--selftest' in sys.argv: sys.exit(0 if selftest() else 1)
    a = argparse.ArgumentParser(); a.add_argument('cmd', choices=('issue', 'settle', 'score', 'card', 'learn', 'verify')); a.add_argument('--ledger', required=True)
    for k in ('data', 'entrant', 'scores', 'model', 'effort', 'prompt', 'ref', 'handover'): a.add_argument('--' + k)
    for k in ('look', 'rung'): a.add_argument('--' + k, type=int)
    for k in ('practice', 'short-week', 'champion'): a.add_argument('--' + k, action='store_true')
    [a.add_argument('--' + k, action='append', default=[]) for k in ('ok', 'gone')]; z = a.parse_args(); now = dt.datetime.now(dt.timezone.utc); show = lambda x: print(json.dumps(x, ensure_ascii=False, indent=1)); sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    if z.cmd == 'verify': print('OK', len(rows(z.ledger)), verify(rows(z.ledger)))
    elif z.cmd == 'issue':
        px, dv = load(z.data); mem = json.load(open(os.path.join(z.data, 'members.json'), encoding='utf-8')); meta = {}
        if z.entrant in MACHINES: sc = dict(base_mom=base_mom, base_attn=base_attn)[z.entrant](px, dv, max(px['QQQ']), mem)
        else:
            got = json.load(open(z.scores, encoding='utf-8')); sc = got['scores']
            if len(open(z.prompt, encoding='utf-8').read()) > MAXPROMPT: raise SystemExit('PROMPT_TOO_LONG')
            meta = dict(model=z.model, effort=z.effort, prompt_sha=sha(z.prompt), bundle_sha=sha(os.path.join(z.data, 'bundle.txt')), tags=got.get('tags', {}))
        r = issue(px, z.ledger, z.entrant, sc, z.practice, now, meta, z.short_week, z.champion, mem, z.handover); print(r['basis'], r['entrant'], r['n'], r['missing'], r['tape'], r['sha'])
    elif z.cmd == 'settle': [print(r['basis'], r['state'], r['entry'], r['exit'], 'frozen', r['frozen'], 'jump', r['jump'], r['sha']) for r in settle(load(z.data)[0], z.ledger, now, z.ok, z.gone)]
    elif z.cmd == 'card': show(card(z.ledger, z.look, z.rung, z.ref, now))
    elif z.cmd == 'learn': show(learn(z.ledger, z.entrant))
    else: show(dict(real=report(z.ledger), practice=report(z.ledger, True)))
