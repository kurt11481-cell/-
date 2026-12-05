#!/usr/bin/env python3
"""Tests of fetch_weekly_v2.py, fm2_weekly_v3.py and pieces of fm_weekly_run.py on the kept weekly inputs
(no network; the project is only read).

  A  the New York clock, the closed window, safe_asof with bars without a close (US files, rate files, files that
     are not US-listed), the history check (the _VIX response of 2026-11-23 against the one of 2026-11-14; losses
     that add up over several kept folders), cut-off responses, failed fetches
  B  fm2_weekly_v3.py: the nine lines of the 2026-12-05 run are made again from the kept inputs and a copy of the
     ledger as it was before that run, and compared with the lines fm2_weekly.py (version 2) wrote; every refusal
  C  fm_weekly_run.py: a step that runs out of time or is not started, keeping the fetched folder, the order of the
     kept folders, the run lock, the ledger against the last finished run, a finished run of the same closed
     window, the commit list of mirror-ack

A fetch is replayed by giving fetch_weekly_v2.run a function that reads a kept file, and the time of the real fetch.

usage: python3 -I -B fm_weekly_test.py <project_dir> <tmp_dir> [<fm2_cache_dir_of_asof_2026-12-04>]
  without the cache folder the learner stage is run in <tmp_dir> (about two minutes with --jobs 4)
"""
import sys, os, io, json, copy, shutil, hashlib, datetime, contextlib
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fm2
import fm2_weekly as v2
import fetch_weekly_v2 as fw
import fm2_weekly_v3 as v3
import fm_weekly_run as wr

UTC = datetime.timezone.utc
T = lambda s: datetime.datetime.strptime(s, '%Y-%m-%d %H:%M').replace(tzinfo=UTC)
N = [0]


def ok(name, cond, note=''):
    N[0] += 1
    print('%s %2d %s %s' % ('ok  ' if cond else 'FAIL', N[0], name, note))
    if not cond:
        raise SystemExit('test failed: %s %s' % (name, note))


def kept_fetch(week, edit=None):
    """A fetch function that reads the kept file of a stem (pool, idx or extra folder of that week)."""
    def f(stem):
        for sub in ('pool', 'idx', 'extra'):
            p = os.path.join(week, sub, stem + '.json')
            if os.path.exists(p):
                j = json.load(open(p))
                return edit(stem, j) if edit else j
        raise IOError('no kept file for ' + stem)
    return f


def bars(j):
    r = j['chart']['result'][0]
    return r['timestamp'], r['indicators']['quote'][0]['close']


def set_close(j, day, value):
    ts, cl = bars(j)
    for i, t in enumerate(ts):
        if fw.day_of(t) == day:
            cl[i] = value
    return j


def drop_bar(j, day):
    ts, cl = bars(j)
    for i in [i for i, t in enumerate(ts) if fw.day_of(t) == day][::-1]:
        del ts[i]; del cl[i]
    return j


def add_bar(j, day, hour=14, value=None):
    ts, cl = bars(j)
    t = int(datetime.datetime.strptime(day, '%Y-%m-%d').replace(tzinfo=UTC, hour=hour, minute=30).timestamp())
    ts.append(t); cl.append(cl[-1] if value is None else value)
    return j


def fetch(tmp, name, week, now, edit=None, prev=None, extra=(), fetchfn=None):
    out = os.path.join(tmp, name)
    if os.path.exists(out):
        shutil.rmtree(out)
    clock = iter([T(now), T(now) + datetime.timedelta(seconds=47)])
    man = fw.run(out, prev, extra, fetch=fetchfn or kept_fetch(week, edit), now=lambda: next(clock), sleep=lambda s: None, log=lambda *a: None)
    return out, man


def part_a(P, tmp):
    wk = lambda d: os.path.join(P, 'scripts', 'inputs', 'weekly', d)
    # --- the New York clock ---
    ok('clock: winter and summer offsets at the 2026 and 2027 changes',
       [fw.ny_offset(T(s)) for s in ('2026-03-08 06:59', '2026-03-08 07:00', '2026-11-01 05:59', '2026-11-01 06:00',
                                     '2027-03-14 06:59', '2027-03-14 07:00', '2027-11-07 05:59', '2027-11-07 06:00')]
       == [-5, -4, -4, -5, -5, -4, -4, -5])
    try:
        import zoneinfo
        z = zoneinfo.ZoneInfo('America/New_York'); t = T('2026-01-01 00:00'); diff = 0; n = 0
        while t < T('2036-01-01 00:00'):
            diff += (t.astimezone(z).replace(tzinfo=None) != fw.ny_local(t)[0]); n += 1
            t += datetime.timedelta(minutes=30)
        ok('clock: equals the system time-zone table every half hour 2026-2035', diff == 0, '(%d times)' % n)
    except ImportError:
        print('skip: no zoneinfo')
    ny = lambda s: datetime.datetime.strptime(s, '%Y-%m-%d %H:%M')
    ok('window: Friday 23:59 closed-window is False, Saturday 00:00 True, Sunday 23:59 True, Monday 07:59 True, Monday 08:00 False',
       [fw.closed_window(ny(s)) for s in ('2026-12-04 23:59', '2026-12-05 00:00', '2026-12-06 23:59', '2026-12-07 07:59', '2026-12-07 08:00')]
       == [False, True, True, True, False])
    ok('window start: Saturday 00:00 from Saturday to Monday 07:59, the day itself before 08:00 Tuesday to Friday, none outside',
       [str(fw.window_start(ny(s))) for s in ('2026-12-04 23:59', '2026-12-05 00:05', '2026-12-06 00:05', '2026-12-07 07:59', '2026-12-07 08:00',
                                               '2026-12-08 00:10', '2026-12-11 07:59')]
       == ['None', '2026-12-05 00:00:00', '2026-12-05 00:00:00', '2026-12-05 00:00:00', 'None', '2026-12-08 00:00:00', '2026-12-11 00:00:00'])
    # --- the real fetch of 2026-12-05 14:03 KST, replayed ---
    v1 = json.load(open(os.path.join(wk('2026-12-04'), 'MANIFEST.json')))
    W, man = fetch(tmp, 'a1', wk('2026-12-04'), '2026-12-05 05:03', prev=wk('2026-11-27'), extra=['_VIX', '_GSPC'])
    ok('replay 12-05: usable, safe_asof 2026-12-04', man['usable'] and man['safe_asof'] == '2026-12-04' == v1['safe_asof'], man['ny_started'])
    same = all({k: v for k, v in man['files'][f].items() if k != 'tz'} == v1['files'][f] for f in v1['files'])
    ok('replay 12-05: every file entry equals the entry fetch_weekly.py wrote (rows, days, hashes)', same and set(man['files']) == set(v1['files']))
    x1 = json.load(open(os.path.join(wk('2026-12-04'), 'MANIFEST_EXTRA.json')))
    mx = json.load(open(os.path.join(W, 'MANIFEST_EXTRA.json')))
    ok('replay 12-05: the extra entries equal those fetch_extra.py wrote',
       all({k: v for k, v in mx['files'][f].items() if k != 'tz'} == x1['files'][f] for f in x1['files']) and set(mx['files']) == set(x1['files']))
    ok('replay 12-05: no past day missing or added against the kept week 2026-11-27',
       all(d['missing'] == 0 and d['added'] == 0 for d in man['history'].values()), 'changed closes: %s' % {k: d['changed'] for k, d in man['history'].items()})
    ok('replay 12-05: US files are the 20 of the fetch_weekly.py rule', len(man['us_files']) == 20 and man['us_last_bar'] == '2026-12-04')
    # --- too early: 13:05 KST in winter is Friday 23:05 in New York (the fetch thrown away on 2026-11-14) ---
    _, man = fetch(tmp, 'a2', wk('2026-12-04'), '2026-12-05 04:05')
    ok('fetch at Friday 23:05 New York: refused, no safe_asof', not man['usable'] and man['safe_asof'] is None
       and man['refused'] == ['us_last_bar_before_ny_date', 'us_market_closed_window'], str(man['refused']))
    # --- a bar of a session that is open ---
    us = lambda stem: stem in fw.IDX or not stem.startswith('_')
    live = lambda stem, j: add_bar(j, '2026-12-07') if us(stem) else j
    _, man = fetch(tmp, 'a3', wk('2026-12-04'), '2026-12-07 15:00', edit=live)
    ok('fetch Monday 10:00 New York with a Monday bar: refused', not man['usable'] and 'us_last_bar_before_ny_date' in man['refused']
       and 'us_market_closed_window' in man['refused'] and man['safe_asof_unchecked'] == '2026-12-07')
    _, man = fetch(tmp, 'a4', wk('2026-12-04'), '2026-12-07 12:30', edit=live)
    ok('fetch Monday 07:30 New York with a Monday bar already there: refused by the date check alone',
       man['refused'] == ['us_last_bar_before_ny_date'])
    _, man = fetch(tmp, 'a5', wk('2026-12-04'), '2026-12-08 05:10', edit=lambda s, j: add_bar(j, '2026-12-07'))
    ok('fetch Tuesday 00:10 New York with the Monday bar: usable, safe_asof Monday', man['usable'] and man['safe_asof'] == '2026-12-07')
    _, man = fetch(tmp, 'a6', wk('2026-12-04'), '2026-12-07 05:10')
    ok('fetch Monday 14:10 KST (a missed Saturday): usable, safe_asof Friday', man['usable'] and man['safe_asof'] == '2026-12-04')
    # --- bars without a close (B-2) ---
    v1rule = lambda m: ([d for d in sorted(set.intersection(*[set(m['files'][k]['recent_valid']) for k in m['us_files']]))
                         if not m['recent_null_days'] or d < m['recent_null_days'][0]] or [None])[-1]
    _, man = fetch(tmp, 'a7', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: set_close(j, '2026-12-01', None) if s == '_N225' else j)
    ok('a 4-day-old bar without a close (Asia): does not hold safe_asof back, and is told', man['usable'] and man['safe_asof'] == '2026-12-04'
       and man['non_us_null_days'] == {'pool/_N225.json': ['2026-12-01']} and v1rule(man) == '2026-11-30', 'fetch_weekly.py rule would give %s' % v1rule(man))
    _, man = fetch(tmp, 'a8', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: set_close(j, '2026-12-01', None) if s == '_TNX' else j)
    ok('a 4-day-old bar without a close in a rate file: taken (fm2.py fills a rate from the day before; round 2, C6)',
       man['usable'] and man['safe_asof'] == '2026-12-04' and man['recent_null_days'] == ['2026-12-01'] and not man['us_days_differ']
       and not man['non_us_null_days'] and len(man['us_day_files']) == 18 and 'idx/_TNX.json' not in man['us_day_files'], str(man['refused']))
    _, man = fetch(tmp, 'a8b', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: set_close(j, '2026-12-04', None) if s == '_TNX' else j)
    ok('the newest close of a rate file missing (as on 2016-11-11): not usable, no stepping back',
       man['refused'] == ['safe_asof_is_us_last_bar'] and man['safe_asof_unchecked'] == '2026-12-03' and man['us_last_bar'] == '2026-12-04', str(man['refused']))
    _, man = fetch(tmp, 'a9', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: set_close(j, '2026-12-02', None) if s == '_HSI' else j)
    ok('a 3-day-old bar without a close (Asia): no longer waited for (round 2, C7); told',
       man['usable'] and man['safe_asof'] == '2026-12-04' and man['non_us_null_days'] == {'pool/_HSI.json': ['2026-12-02']}, str(man['refused']))
    _, man = fetch(tmp, 'a9b', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: set_close(j, '2026-12-04', None) if s in ('_HSI', '_KS11') else j)
    ok('Friday bars without a close in two Asian files: the Saturday run is not blocked; told',
       man['usable'] and man['safe_asof'] == '2026-12-04' and man['non_us_null_days'] == {'pool/_HSI.json': ['2026-12-04'], 'pool/_KS11.json': ['2026-12-04']})
    _, man = fetch(tmp, 'a10', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: set_close(j, '2026-12-04', None) if s == 'XLE' else j)
    ok('the newest close of one US pool file not filled yet: refused (it would step back to 12-03 with Friday known)',
       man['refused'] == ['safe_asof_is_us_last_bar', 'us_days_agree'] and man['safe_asof_unchecked'] == '2026-12-03'
       and man['us_last_bar'] == '2026-12-04' and man['us_unfilled_days'] == ['2026-12-04'], str(man['refused']))
    us0 = lambda stem: stem in fw.IDX or not stem.startswith('_')
    _, man = fetch(tmp, 'a10x', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: set_close(j, '2026-12-04', None) if us0(s) else j)
    ok('the Friday close not filled in yet in ANY US file (bars are there, without a close): refused, not asof Thursday (round 2, C1)',
       man['refused'] == ['safe_asof_is_us_last_bar'] and man['safe_asof_unchecked'] == '2026-12-03' == man['us_last_bar']
       and man['us_unfilled_days'] == ['2026-12-04'] and man['safe_asof'] is None, str(man['refused']))
    _, man = fetch(tmp, 'a10y', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: set_close(j, '2026-11-26', None) if us0(s) else j)
    ok('a bar without a close in every US file BEFORE the newest bar (as a holiday row would be): not an unfilled session',
       man['usable'] and man['safe_asof'] == '2026-12-04' and man['us_unfilled_days'] == [])
    _, man = fetch(tmp, 'a10z', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: drop_bar(j, '2026-12-04') if us0(s) else j)
    ok('known limit, written in the header: no Friday bar at all in any US file is not seen (asof Thursday)',
       man['usable'] and man['safe_asof'] == '2026-12-03')
    # --- review4: runs that would have written a line after its first day was known, or a wrong score ---
    monday = lambda s, j: set_close(add_bar(j, '2026-12-07'), '2026-12-07', None) if s == '_SOX' else add_bar(j, '2026-12-07')
    _, man = fetch(tmp, 'a10b', wk('2026-12-04'), '2026-12-08 05:10', edit=monday)
    ok('Tuesday 00:10 New York, the Monday close of one index missing: refused (not asof Friday)',
       man['refused'] == ['safe_asof_is_us_last_bar', 'us_days_agree'] and man['us_last_bar'] == '2026-12-07' and man['safe_asof_unchecked'] == '2026-12-04', str(man['refused']))
    _, man = fetch(tmp, 'a10c', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: set_close(j, '2026-11-30', None) if s == '_SOX' else j)
    ok('a 5-day-old bar without a close in a target index: refused (a score would count one day too far)',
       man['refused'] == ['us_days_agree'] and man['us_days_differ'] == {'idx/_SOX.json': ['2026-11-30']}, str(man['refused']))
    _, man = fetch(tmp, 'a10d', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: drop_bar(j, '2026-11-30') if s == '_SOX' else j, prev=wk('2026-11-27'))
    ok('a bar left out of a target index after the kept week: refused', man['refused'] == ['us_days_agree'] and not man['history'].get('idx/_SOX.json', {}).get('missing'), str(man['refused']))
    _, man = fetch(tmp, 'a10e', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: drop_bar(j, '2026-11-24') if s == '_SOX' else j, prev=wk('2026-11-27'))
    ok('a bar left out of a target index inside the kept week: refused by both checks',
       man['refused'] == ['history_not_shrunk', 'us_days_agree'] and man['history']['idx/_SOX.json']['missing_days'] == ['2026-11-24'], str(man['refused']))
    _, man = fetch(tmp, 'a10f', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: drop_bar(j, '2025-06-02') if s == 'NVDA' else j, prev=wk('2026-11-27'))
    ok('one old day lost in a US pool file (outside the 400 days): refused', man['refused'] == ['history_not_shrunk'] and man['history']['pool/NVDA.json']['missing'] == 1, str(man['refused']))
    d1 = sorted(fw.valid(json.load(open(os.path.join(wk('2026-12-04'), 'pool', '_N225.json')))))
    _, man = fetch(tmp, 'a10g', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: drop_bar(j, d1[-30]) if s == '_N225' else j, prev=wk('2026-11-27'))
    ok('one past day lost in a pool file that is not US-listed: taken, and told', man['usable'] and man['history']['pool/_N225.json']['missing_days'] == [d1[-30]]
       and man['history']['pool/_N225.json']['fetches'] == fw.HISTORY_TRIES)
    def six(s, j):
        for d in d1[-40:-34]:
            if s == '_N225':
                drop_bar(j, d)
        return j
    _, man = fetch(tmp, 'a10h', wk('2026-12-04'), '2026-12-05 05:03', edit=six, prev=wk('2026-11-27'))
    ok('six past days lost in a pool file that is not US-listed: refused', man['refused'] == ['history_not_shrunk'] and man['history']['pool/_N225.json']['missing'] == 6)
    wkA = os.path.join(tmp, 'prev_minus3')                 # a kept week in which _N225 had already lost three days
    if os.path.exists(wkA):
        shutil.rmtree(wkA)
    os.makedirs(os.path.join(wkA, 'pool'))
    jA = json.load(open(os.path.join(wk('2026-11-27'), 'pool', '_N225.json')))
    for d in d1[-40:-37]:
        drop_bar(jA, d)
    json.dump(jA, open(os.path.join(wkA, 'pool', '_N225.json'), 'w'))
    _, man = fetch(tmp, 'a10i', wk('2026-12-04'), '2026-12-05 05:03', edit=six, prev=[wkA, wk('2026-11-27')])
    h = man['history']['pool/_N225.json']
    ok('three days lost last week and three more this week: six against the week before, refused (round 2, C2)',
       man['refused'] == ['history_not_shrunk'] and h['missing'] == 3 and h['prev'] == 'prev_minus3' and h['worst_missing'] == 6
       and h['worst_prev'] == '2026-11-27' and len(h['worst_missing_days']) == 6, str(h))
    _, man = fetch(tmp, 'a10j', wk('2026-12-04'), '2026-12-05 05:03', edit=lambda s, j: [drop_bar(j, d) for d in d1[-40:-37]] and j if s == '_N225' else j,
                   prev=[wkA, wk('2026-11-27')])
    ok('the same three days still lost, none new: taken, and told with the week it is counted from',
       man['usable'] and man['history']['pool/_N225.json']['missing'] == 0 and man['history']['pool/_N225.json']['worst_missing'] == 3)
    r1 = sorted(fw.valid(json.load(open(os.path.join(wk('2026-12-04'), 'idx', '_IRX.json')))))
    def rate(n):
        return lambda s, j: [drop_bar(j, d) for d in r1[-40:-40 + n]] and j if s == '_IRX' else j
    _, man = fetch(tmp, 'a10k', wk('2026-12-04'), '2026-12-05 05:03', edit=rate(2), prev=wk('2026-11-27'))
    ok('two past days lost in a rate file: taken, and told', man['usable'] and man['history']['idx/_IRX.json']['worst_missing'] == 2)
    _, man = fetch(tmp, 'a10l', wk('2026-12-04'), '2026-12-05 05:03', edit=rate(6), prev=wk('2026-11-27'))
    ok('six past days lost in a rate file: refused', man['refused'] == ['history_not_shrunk'] and man['history']['idx/_IRX.json']['missing'] == 6)
    # --- history: the _VIX response of 2026-11-23 ---
    odd = json.load(open(os.path.join(wk('2026-11-20'), 'extra', '_VIX.json'))); good = json.load(open(os.path.join(wk('2026-11-13'), 'extra', '_VIX.json')))
    d = fw.history_diff(good, odd)
    ok('the 2026-11-23 _VIX response lacks two days the 2026-11-14 one has', d['missing'] == 2 and d['missing_days'] == ['2026-05-25', '2026-09-07'] and d['added'] == 0)
    later = os.path.join(wk('2026-11-27'), 'extra', '_VIX.json')

    def flaky(n_odd):
        calls = {'_VIX': 0}
        base = kept_fetch(wk('2026-11-20'))
        def f(stem):
            if stem != '_VIX':
                return base(stem)
            calls['_VIX'] += 1
            return copy.deepcopy(odd) if calls['_VIX'] <= n_odd else json.load(open(later))
        return f, calls
    f, calls = flaky(1)
    W, man = fetch(tmp, 'a11', None, '2026-11-23 05:04', prev=wk('2026-11-13'), extra=['_VIX', '_GSPC'], fetchfn=f)
    ok('odd response once: fetched again, the response with the same days is taken',
       calls['_VIX'] == 2 and 'extra/_VIX.json' not in {k for k, d in man['history'].items() if d['missing'] or d['added']}
       and fw.history_diff(good, json.load(open(os.path.join(W, 'extra', '_VIX.json'))))['missing'] == 0 and man['usable'])
    f, calls = flaky(99)
    W, man = fetch(tmp, 'a12', None, '2026-11-23 05:04', prev=wk('2026-11-13'), extra=['_VIX', '_GSPC'], fetchfn=f)
    ok('odd response every time: three fetches, taken, the difference is in the manifest',
       calls['_VIX'] == fw.HISTORY_TRIES and man['history']['extra/_VIX.json']['missing'] == 2 and man['history']['extra/_VIX.json']['fetches'] == 3
       and os.path.exists(os.path.join(W, 'extra', '_VIX.json')) and man['usable'] and man['safe_asof'] == '2026-11-20')
    empty = os.path.join(tmp, 'prev_without_vix'); os.makedirs(os.path.join(empty, 'extra'), exist_ok=True)
    open(os.path.join(empty, 'extra', '_VIX.json.rejected'), 'w').write('{}')
    f, calls = flaky(99)
    W, man = fetch(tmp, 'a12b', None, '2026-11-23 05:04', prev=[empty, wk('2026-11-13')], extra=['_VIX', '_GSPC'], fetchfn=f)
    ok('the newest kept folder has no _VIX file (rejected last week): compared with the folder before it (review4 5)',
       man['history']['extra/_VIX.json']['missing'] == 2 and man['history']['extra/_VIX.json']['prev'] == '2026-11-13'
       and man['prev'] == ['prev_without_vix', '2026-11-13'])

    def cut(stems):
        def e(stem, j):
            if stem in stems:
                ts, cl = bars(j); del ts[:-300]; del cl[:-300]
            return j
        return e
    W, man = fetch(tmp, 'a13', wk('2026-12-04'), '2026-12-05 05:03', edit=cut(['_VIX']), prev=wk('2026-11-27'), extra=['_VIX', '_GSPC'])
    ok('a cut-off extra response: the file is not written, the run stays usable', man['usable'] and man['extra']['rejected'] == ['extra/_VIX.json']
       and not os.path.exists(os.path.join(W, 'extra', '_VIX.json')) and os.path.exists(os.path.join(W, 'extra', '_VIX.json.rejected')))
    _, man = fetch(tmp, 'a14', wk('2026-12-04'), '2026-12-05 05:03', edit=cut(['NVDA']), prev=wk('2026-11-27'))
    ok('a cut-off pool response: refused', man['refused'] == ['history_not_shrunk'] and man['safe_asof'] is None)

    def failing(stems):
        base = kept_fetch(wk('2026-12-04'))
        def f(stem):
            if stem in stems:
                raise IOError('HTTP Error 429')
            return base(stem)
        return f
    _, man = fetch(tmp, 'a15', None, '2026-12-05 05:03', fetchfn=failing(['MU']))
    ok('a pool file that cannot be fetched: refused', man['refused'] == ['all_fetched', 'safe_asof_found', 'safe_asof_is_us_last_bar'] and man['failed'] == ['MU'], str(man['refused']))
    _, man = fetch(tmp, 'a16', None, '2026-12-05 05:03', extra=['_VIX', '_GSPC'], fetchfn=failing(['_VIX']))
    ok('an extra file that cannot be fetched: the run stays usable, the failure is in the manifest', man['usable'] and man['extra']['failed'] == ['_VIX'])


UNTOUCHED = []                      # one entry per refusal: the ledger it ran on is byte for byte as before


def run_v3(W, cache, ledger, runs, now, jobs=4):
    before = open(ledger, 'rb').read()
    try:
        return v3.main([W, cache, ledger, runs, '--jobs', str(jobs)], now=T(now)), None
    except v3.Refused as ex:
        UNTOUCHED.append(open(ledger, 'rb').read() == before)
        return None, str(ex)


def part_b(P, tmp, cache):
    wk = lambda d: os.path.join(P, 'scripts', 'inputs', 'weekly', d)
    real = open(os.path.join(P, 'forecast-ledger.jsonl'), 'rb').read().split(b'\n')
    rows = [json.loads(l) for l in real if l]
    n0 = min(i for i, r in enumerate(rows) if r['type'] == 'forecast' and r['start_day'] == '2026-12-04')
    ok('the real ledger has the nine lines of 2026-12-04 after %d earlier lines' % n0,
       [r['start_day'] for r in rows[n0:n0 + 9]] == ['2026-12-04'] * 9 and all(r['code']['weekly'] == '47562537698602c0' for r in rows[n0:n0 + 9]))
    led = os.path.join(tmp, 'ledger.jsonl'); runs = os.path.join(tmp, 'runs')
    if os.path.exists(runs):
        shutil.rmtree(runs)
    before = b'\n'.join(real[:n0]) + b'\n'
    open(led, 'wb').write(before)
    W, man = fetch(tmp, 'b1', wk('2026-12-04'), '2026-12-05 05:03', prev=wk('2026-11-27'), extra=['_VIX', '_GSPC'])
    # --- every refusal comes before the ledger is touched ---
    r, why = run_v3(wk('2026-12-04'), cache, led, runs, '2026-12-05 05:05')
    ok('a folder fetched by fetch_weekly.py (no checks): refused', r is None and 'fetch_weekly_v2' in why, why)
    W2, _ = fetch(tmp, 'b2', wk('2026-12-04'), '2026-12-05 04:05')
    r, why = run_v3(W2, cache, led, runs, '2026-12-05 04:07')
    ok('a fetch marked not usable: refused', r is None and 'not usable' in why, why)
    r, why = run_v3(W, cache, led, runs, '2026-12-05 11:04')
    ok('the run begins more than 6 hours after the fetch: refused', r is None and 'hours ago' in why, why)
    W3, _ = fetch(tmp, 'b3', wk('2026-12-04'), '2026-12-07 12:30')
    r, why = run_v3(W3, cache, led, runs, '2026-12-07 13:05')
    ok('fetched Monday 07:30 New York, run begins 08:05: refused', r is None and 'may be open' in why, why)
    W4, _ = fetch(tmp, 'b4', wk('2026-12-04'), '2026-12-05 05:03')
    with open(os.path.join(W4, 'pool', 'XLE.json'), 'ab') as f:
        f.write(b' ')
    r, why = run_v3(W4, cache, led, runs, '2026-12-05 05:05')
    ok('an input file changed after the fetch: refused', r is None and 'pool/XLE.json' in why, why)
    open(led, 'wb').write(before[:-80])
    r, why = run_v3(W, cache, led, runs, '2026-12-05 05:05')
    ok('a ledger whose last line is cut off: refused', r is None and 'line break' in why, why)
    open(led, 'wb').write(before[:-80] + b'\n')
    r, why = run_v3(W, cache, led, runs, '2026-12-05 05:05')
    ok('a ledger with a line that is not JSON: refused', r is None and 'line %d' % n0 in why, why)
    full = os.path.join(tmp, 'ledger_full.jsonl'); open(full, 'wb').write(b'\n'.join(real[:n0 + 9]) + b'\n')
    W5, m5 = fetch(tmp, 'b5', wk('2026-11-27'), '2026-11-28 05:03')
    r, why = run_v3(W5, cache, full, runs, '2026-11-28 05:05')
    ok('asof 2026-11-27 on a ledger that has 2026-12-04: refused (B-3)', m5['safe_asof'] == '2026-11-27' and r is None and 'earlier than the newest start day' in why, why)
    W6 = os.path.join(tmp, 'b6')
    if os.path.exists(W6):
        shutil.rmtree(W6)
    shutil.copytree(W, W6)
    m6 = json.load(open(os.path.join(W6, 'MANIFEST.json'))); m6['us_last_bar'] = '2026-12-07'
    json.dump(m6, open(os.path.join(W6, 'MANIFEST.json'), 'w'))
    open(led, 'wb').write(before)
    r, why = run_v3(W6, cache, led, runs, '2026-12-05 05:05')
    ok('a manifest whose safe_asof is not the newest US bar: refused', r is None and 'newest bar of the US files' in why, why)
    m6 = json.load(open(os.path.join(W, 'MANIFEST.json'))); m6['us_unfilled_days'] = ['2026-12-04']
    json.dump(m6, open(os.path.join(W6, 'MANIFEST.json'), 'w'))
    r, why = run_v3(W6, cache, led, runs, '2026-12-05 05:05')
    ok('a manifest that lists a US close not filled in: refused', r is None and 'not filled in' in why, why)
    ok('no refusal wrote anything (each ledger is as before, no result file)', len(UNTOUCHED) == 10 and all(UNTOUCHED) and not os.path.exists(runs), str(UNTOUCHED))
    # --- the run of 2026-12-05 again ---
    open(led, 'wb').write(before)
    if not cache:
        cache = os.path.join(tmp, 'cache_fm2')
    r, why = run_v3(W, cache, led, runs, '2026-12-05 05:05')
    ok('the 2026-12-05 run again: nine forecast lines, no score line', r is not None and r['status'] == 'written' and r['new_forecasts'] == 9 and r['new_scores'] == 0, str(why))
    mine = [json.loads(l) for l in open(led, 'rb').read().split(b'\n')[n0:] if l]
    strip = lambda x: {k: v for k, v in x.items() if k not in ('code', 'written_at')}
    ok('the nine lines equal the lines fm2_weekly.py wrote, field by field (all but code and written_at)',
       len(mine) == 9 and all(strip(a) == strip(b) for a, b in zip(mine, rows[n0:n0 + 9])))
    ok('the lines before them are untouched, byte by byte', open(led, 'rb').read().startswith(before))
    ok('the result gives the size and the hash of the ledger after the run',
       r['ledger_bytes'] == os.path.getsize(led) and r['ledger_sha256'] == hashlib.sha256(open(led, 'rb').read()).hexdigest())
    ok('code says which files made a line', all(m['code']['weekly'] == v2.sha(v3.__file__)[:16] and m['code']['weekly_base'] == '47562537698602c0'
                                                 and m['code']['fm2'] == rows[n0]['code']['fm2'] for m in mine))
    res = json.load(open(os.path.join(runs, 'fm2_weekly_2026-12-04.json')))
    old = json.load(open(os.path.join(P, 'scripts', 'runs', 'fm2_weekly_2026-12-04.json')))
    ok('the result equals the version-2 result: pool forward rows, learner states, display, inputs digest',
       all(res[k] == old[k] for k in ('pool_forward', 'states', 'inputs_digest', 'asof', 'forward_start'))
       and all({a: b for a, b in res['display'][k].items() if a != 'coverage_warning'} == old['display'][k] for k in old['display'])
       and res['ledger']['forecast_lines'] == old['ledger']['forecast_lines'] and res['ledger']['forward_scored_by_h'] == old['ledger']['forward_scored_by_h'] == {})
    ok('the fm2 cache is the one fm3_weekly.py asks for (asof and inputs digest)',
       json.load(open(os.path.join(cache, 'INDEX.json')))['asof'] == '2026-12-04'
       and open(os.path.join(cache, 'INPUTS.sha256')).read().strip() == v2.inputs_digest(os.path.join(W, 'pool'), os.path.join(W, 'idx')))
    size = os.path.getsize(led); stat = os.stat(os.path.join(runs, 'fm2_weekly_2026-12-04.json')).st_mtime_ns
    r, why = run_v3(W, cache, led, runs, '2026-12-05 05:20')
    ok('the same run a second time: nothing is written', r is not None and r['status'] == 'nothing_new' and os.path.getsize(led) == size
       and os.stat(os.path.join(runs, 'fm2_weekly_2026-12-04.json')).st_mtime_ns == stat and len(os.listdir(runs)) == 1)
    rp = os.path.join(runs, 'fm2_weekly_2026-12-04.json'); whole = open(rp, 'rb').read()
    open(rp, 'wb').write(whole[:len(whole) // 2])
    r, why = run_v3(W, cache, led, runs, '2026-12-05 05:25')
    again = json.load(open(rp))
    ok('a result file that was cut off while it was written: written again by the next run (review4 6)',
       r is not None and r['status'] == 'nothing_new' and r['out'] == rp and os.path.getsize(led) == size
       and all(again[k] == res[k] for k in ('pool_forward', 'states', 'display', 'inputs_digest')) and len(os.listdir(runs)) == 1)
    # --- a ledger that changes while the run computes ---
    raw = open(led, 'rb').read(); open(led, 'ab').write(b'')
    try:
        v3.append(led, raw[:-1], [{'type': 'score'}]); hit = False
    except v3.Refused:
        hit = True
    ok('the ledger changed since it was read: the write is refused', hit and open(led, 'rb').read() == raw)
    # --- scoring, lines out of order, lines that cannot be scored (made-up lines; the scoring itself is fm2_weekly.py) ---
    base = [r for r in rows[:n0] if r['type'] == 'forecast' and r['start_day'] == '2026-11-11' and r['target'] == '_SOX' and r['h'] == 20][0]
    d, c = v2.fm1.load_yahoo(os.path.join(W, 'idx', '_SOX.json'))
    def made(start):
        x = copy.deepcopy(base); x.update({'id': '%s|_SOX|20' % start, 'start_day': start, 'forward': True})
        if start in d:
            x['start_close'] = float(c[d.index(start)])
        return x
    ok('2026-11-26 is no trading day of the index; 2026-11-05 is 20 trading days before 2026-12-04', '2026-11-26' not in d and d[d.index('2026-11-05') + 20] == '2026-12-04')
    lines = [made('2026-11-03'), made('2026-11-05'), made('2026-11-04'), base, made('2026-11-26')]
    led2 = os.path.join(tmp, 'ledger_made.jsonl')
    open(led2, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in lines))
    runs2 = os.path.join(tmp, 'runs2')
    if os.path.exists(runs2):
        shutil.rmtree(runs2)
    r, why = run_v3(W, cache, led2, runs2, '2026-12-05 05:05')
    res = json.load(open(r['out']))
    L = res['ledger']
    ok('made-up ledger: three lines whose 20 days have passed are scored, the nine new lines are added', r['new_scores'] == 3 and r['new_forecasts'] == 9, str(why))
    ok('made-up ledger: the line written below a later start day is listed', L['out_of_order_ids'] == ['2026-11-04|_SOX|20'], str(L['out_of_order_ids']))
    ok('made-up ledger: the line whose start day is no trading day is listed as unscorable', L['unscorable_ids'] == ['2026-11-26|_SOX|20'], str(L['unscorable_ids']))
    sc = {x['ref']: x for x in [json.loads(l) for l in open(led2, encoding='utf-8')] if x['type'] == 'score'}
    want = sum(sc[i]['models']['FM2']['crps'] for i in ('2026-11-03|_SOX|20', '2026-11-05|_SOX|20'))
    F = L['forward_scored_by_h']['20']
    ok('made-up ledger: the forward sum leaves the out-of-order line out, and is given per target',
       F['n'] == 2 and abs(F['FM2']['crps_sum'] - want) < 1e-12 and F['by_target']['_SOX']['n'] == 2 and list(F['by_target']) == ['_SOX'] and len(sc) == 3, str(F['n']))
    i = d.index('2026-11-03'); y = __import__('math').log(c[i + 20] / c[i])
    ok('made-up ledger: the score is the one of fm2_weekly.py (outcome 20 trading days on)',
       abs(sc['2026-11-03|_SOX|20']['y'] - y) < 1e-12 and sc['2026-11-03|_SOX|20']['due_day'] == d[i + 20] and set(sc['2026-11-03|_SOX|20']['models']) == {'FM2', 'F0', 'B3'})
    ok('made-up ledger: two warnings (out of order, unscorable)', len(res['warnings']) == 2, str(res['warnings']))
    ok('display carries the coverage warning field for the judged horizons', res['display']['_SOX|20']['coverage_warning'] is False
       and res['display']['_SOX|60']['coverage_warning'] is False and 'coverage_warning' not in res['display']['_SOX|250'])


def part_c(tmp):
    P = os.path.join(tmp, 'c_project'); wkd = os.path.join(P, 'scripts', 'inputs', 'weekly')
    if os.path.exists(P):
        shutil.rmtree(P)
    for name, man in (('2026-01-02', True), ('2026-01-02_rerun-20260104T050500Z', True), ('2026-01-09', True), ('2026-01-16.part', True), ('2026-01-23', False)):
        os.makedirs(os.path.join(wkd, name))
        if man:
            open(os.path.join(wkd, name, 'MANIFEST.json'), 'w').write('{}')
    r = wr.Run(P, os.path.join(tmp, 'c_work'), 1)
    ok('kept folders: newest first, a second fetch after the first, no folder without a manifest, no unfinished copy',
       [os.path.basename(d) for d in r.kept_weeks()] == ['2026-01-09', '2026-01-02_rerun-20260104T050500Z', '2026-01-02'])
    W = os.path.join(tmp, 'c_W'); os.makedirs(os.path.join(W, 'pool'), exist_ok=True)
    open(os.path.join(W, 'MANIFEST.json'), 'w').write('{"a": 1}'); open(os.path.join(W, 'pool', 'X.json'), 'w').write('{"b": 2}')
    want = {'MANIFEST.json': wr.sha(os.path.join(W, 'MANIFEST.json')), 'pool/X.json': wr.sha(os.path.join(W, 'pool', 'X.json'))}
    dest = os.path.join(wkd, '2026-01-16')
    wrong = r.keep(W, dest, want)
    ok('keeping the fetched folder: an unfinished copy of an earlier run is replaced, the folder gets its name after it was read back',
       wrong == [] and os.path.exists(os.path.join(dest, 'pool', 'X.json')) and not os.path.exists(dest + '.part')
       and [os.path.basename(d) for d in r.kept_weeks()][0] == '2026-01-16')
    dest2 = os.path.join(wkd, '2026-01-30')
    real_sleep = wr.time.sleep; wr.time.sleep = lambda s: None          # the waits for a late file are not needed here
    wrong = r.keep(W, dest2, dict(want, **{'pool/Y.json': '0' * 64}))
    wr.time.sleep = real_sleep
    ok('keeping: a file that cannot be read back leaves no folder with the name', wrong == ['pool/Y.json'] and not os.path.exists(dest2))
    r.clock0 = wr.time.time() - (wr.TOTAL_LIMIT - wr.RESERVE - 2)       # two seconds of the run are left for a step
    rc, out = r.sh('slow', ['-c', 'import time; print("begun", flush=True); time.sleep(30)'])
    ok('a step that runs out of time: stopped, what it printed is kept, exit 124 (review4 4)', rc == 124 and 'begun' in out and 'stopped: the step took longer' in out, repr(out[:60]))
    r.clock0 = wr.time.time() - (wr.TOTAL_LIMIT - wr.RESERVE - 100)
    rc, out = r.sh('long', ['-c', 'print("begun")'], need=wr.NEED['fm3_run'])
    ok('a step with less time left than it needs is not started (exit 125): the shadow run is not cut off (round 2, C5)',
       rc == 125 and out == '' and r.info['steps'][-1] == {'step': 'long', 'exit': 125, 'seconds': 0})
    r.clock0 = wr.time.time() - wr.TOTAL_LIMIT
    rc, out = r.sh('verify', ['-c', 'print("books OK")'], floor=45)
    ok('the check after the shadow run is given time even at the limit', rc == 0 and 'books OK' in out)
    # --- the run lock (round 2, C4) ---
    os.makedirs(P, exist_ok=True)
    r1 = wr.Run(P, os.path.join(tmp, 'c_work'), 1); r2 = wr.Run(P, os.path.join(tmp, 'c_work'), 1)
    first = r1.lock(); second = r2.lock()
    ok('lock: the first run takes it, a second run is told who holds it', first is None and second is not None and 'seconds ago' in second, str(second))
    r1.unlock()
    ok('lock: given back at the end, the next run takes it', not os.path.exists(os.path.join(P, wr.LOCK)) and r2.lock() is None)
    r2.unlock()
    old = (r2.t0 - datetime.timedelta(seconds=wr.LOCK_STALE + 60)).strftime('%Y%m%dT%H%M%SZ')
    open(os.path.join(P, wr.LOCK), 'w').write('%s pid 1\n' % old)
    ok('lock: the lock of a run that died (older than LOCK_STALE) is taken over', r2.lock() is None and open(os.path.join(P, wr.LOCK)).read().startswith(r2.stamp))
    r2.unlock()
    # --- the ledger against the last finished run (round 2, D6) ---
    raw = b'{"a": 1}\n{"b": 2}\n'; h = lambda b: hashlib.sha256(b).hexdigest()
    last = {'asof': '2026-01-09', 'finished': 'x', 'ledger_bytes': 9, 'ledger_sha256': h(raw[:9])}
    ok('ledger: begins with the bytes the last finished run left (lines added after it are fine); no finished run yet: nothing to compare',
       wr.ledger_prefix(raw, last) is None and wr.ledger_prefix(raw, None) is None and wr.ledger_prefix(raw, {'asof': 'x'}) is None)
    ok('ledger: an earlier line changed, or the ledger got shorter: a person must look',
       'first 9 bytes' in wr.ledger_prefix(b'{"a": 7}\n{"b": 2}\n', last) and 'first 9 bytes' in wr.ledger_prefix(raw[:5], last))
    # --- a finished run of the same closed window (round 2, C3) ---
    asof = '2026-12-04'
    rows = [{'type': 'forecast', 'id': '%s|%s|%d' % (asof, t, hz), 'start_day': asof} for t in v2.TARGETS for hz in fm2.HORIZONS]
    os.makedirs(os.path.join(P, 'layer3', 'runs'), exist_ok=True); os.makedirs(os.path.join(P, 'scripts', 'runs'), exist_ok=True)
    shp = os.path.join(P, 'layer3', 'runs', 'shadow_%s.json' % asof)
    json.dump({'skipped': {}}, open(shp, 'w'))
    with open(os.path.join(P, 'scripts', 'runs', 'RUNLOG.jsonl'), 'w') as f:
        f.write(json.dumps({'status': 'refused', 'started_utc': '2026-12-05T04:05:00Z'}) + '\n')
        f.write(json.dumps({'status': 'done', 'asof': asof, 'started_utc': '2026-12-05T05:05:00Z'}) + '\n{"status": "do')   # and a cut-off line
    reg = {'last_run_asof': asof}
    def at(now, rows=rows, reg=reg):
        x = wr.Run(P, os.path.join(tmp, 'c_work'), 1); x.t0 = T(now)
        return x.done_in_window(rows, reg)
    ok('done on Saturday: the Sunday and the Monday 14:05 KST runs have nothing to do and fetch nothing',
       at('2026-12-06 05:05') == asof and at('2026-12-07 05:05') == asof and at('2026-12-05 05:30') == asof)
    ok('done on Saturday: a run on Tuesday (another window), or while the market may be open, fetches', at('2026-12-08 05:10') is None and at('2026-12-07 14:00') is None)
    ok('done on Saturday, but lines of that day are not in the ledger, or the books say another day: fetches',
       at('2026-12-06 05:05', rows=rows[:-1]) is None and at('2026-12-06 05:05', reg={'last_run_asof': '2026-11-27'}) is None)
    json.dump({'skipped': {'c01': 'no extra file'}}, open(shp, 'w'))
    ok('done on Saturday with a challenger that was not scored: the Sunday run fetches and tries again', at('2026-12-06 05:05') is None)
    # --- the commit list of mirror-ack (round 2, D5) ---
    M = os.path.join(tmp, 'c_mirror'); S = os.path.join(tmp, 'c_staged')
    for d in (M, S):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(os.path.join(d, 'layer3'))
    for name, text in (('forecast-ledger.jsonl', 'L'), ('layer3/LOG.jsonl', 'A'), ('layer3/REGISTRY.json', 'B')):
        for d in (M, S):
            open(os.path.join(d, name), 'w').write(text)
    now = datetime.datetime.now(UTC); iso = lambda t: t.strftime('%Y-%m-%dT%H:%M:%SZ')
    json.dump({'copied': {'layer3/LOG.jsonl': h(b'A'), 'layer3/REGISTRY.json': h(b'B'), 'old/file': 'x'},
               'recorded_at': {'layer3/LOG.jsonl': iso(now - datetime.timedelta(days=3)), 'layer3/REGISTRY.json': iso(now - datetime.timedelta(days=20))}},
              open(os.path.join(M, wr.STATE), 'w'))
    wait = wr.MOUNT_WAIT; wr.MOUNT_WAIT = 0; buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        wr.cmd_mirror_ack(M, S, 'E:\\repo\\docs\\claude\\forecast-model-1110', os.path.join(tmp, 'c_pending'))
    wr.MOUNT_WAIT = wait
    res = json.loads(buf.getvalue().strip().splitlines()[-1][7:])
    listed = open(res['pending']['stagedPath'], encoding='utf-8').read().splitlines()[1:]
    ok('mirror-ack: the commit list names the file recorded now and the one recorded 3 days ago, not the one of 20 days ago',
       res['recorded'] == 1 and listed == [wr.COPY_PREFIX + 'forecast-ledger.jsonl', wr.COPY_PREFIX + 'layer3/LOG.jsonl']
       and res['pending']['devicePath'] == 'E:\\repo\\docs\\claude\\_pending\\' + os.path.basename(res['pending']['stagedPath']), str(listed))


def main():
    P = os.path.abspath(sys.argv[1]); tmp = os.path.abspath(sys.argv[2]); cache = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else None
    os.makedirs(tmp, exist_ok=True)
    part_a(P, tmp)
    part_b(P, tmp, cache)
    part_c(tmp)
    print('all %d tests passed' % N[0])


if __name__ == '__main__':
    main()
