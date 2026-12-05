#!/usr/bin/env python3
"""Fetch daily closes for the FM-2 weekly run, version 2 (cloud only; reference-grade Yahoo data).

The download and the file shape are those of the hash-fixed fetch_weekly.py (this file calls fetch_weekly.fetch).
New here: what a person had to check by hand (forecast-ledger.README.md "things to keep"; review3 B-1 and B-2;
the _VIX response of 2026-11-23) is checked by the code and written into the manifest. A fetch that fails a check
is marked "usable": false and gets no safe_asof, so that nothing downstream can run on it.

  <out_dir>/pool/<stem>.json    20 pool assets (fm2.UNIVERSE)
  <out_dir>/idx/<stem>.json     _TNX _IRX (rates) and _SOX _NDX _GSPC (display targets)
  <out_dir>/extra/<stem>.json   series the registered layer-3 challengers read (--extra)
  <out_dir>/MANIFEST_EXTRA.json the extra files (same fields as fetch_extra.py writes)
  <out_dir>/MANIFEST.json       the fields fetch_weekly.py writes, and the checks (written last)

Checks ("checks" in the manifest; every one must hold for "usable"):
  all_fetched                 every pool and index file was fetched and has a close
  ny_clock_cross_check        the New York clock worked out here agrees with the system time-zone table (when there is one)
  us_market_closed_window     the fetch began and ended on a New York Saturday or Sunday, or before 08:00 New York time
                              on a weekday: the US market cannot be open (README: "fetch between 13:00 and 22:00 KST")
  us_last_bar_before_ny_date  the newest bar of every US file is dated before the New York date at which the fetch began:
                              a bar dated the day of the fetch (a session that is open, or closed that evening) is
                              refused (B-1). A bar of the day before is taken: at 00:05 New York the session closed
                              8 hours ago. An index close was seen to move in the third decimal after that
                              (README, 2026-11-14); the next fetch records such a move under "history" (changed)
  us_days_agree               the US files whose days count (the three target indices and the US-listed pool files:
                              "us_day_files", 18 of them) have a close on the same days over the last US_AGREE_DAYS
                              calendar days. A day that one of them lacks while another has it (a close not filled in
                              yet, or a bar left out of the response) is refused, however old it is: the scores count
                              trading days in the target files, so a lost bar would move a due day (review4 2).
                              The two rate files are not held to this: fm2.py fills a missing rate from the day before,
                              and they have had days without a close (2016-11-11; 2020-03, closes of zero or below)
  history_not_shrunk          none of the 18 lost a day that the newest kept file of it (--prev) has. No other pool
                              file and no rate file lost more than MAX_MISSING_DAYS days against ANY kept file that
                              was handed in: the largest loss counts, so losses cannot add up week by week
  safe_asof_found             there is a day on which every US file (the 18 and the two rate files) has a close
  safe_asof_is_us_last_bar    that day is the newest bar of the 18, and none of the 18 has a bar without a close
                              after it and before the New York date of the fetch ("us_unfilled_days": a session that
                              is over while its close is not filled in yet in any file would otherwise pass as "no
                              bar"). A safe_asof held back to an earlier day would give lines that start on a day
                              whose next session is already over (review4 1)

safe_asof is the newest day on which every US file has a close, as in fetch_weekly.py, with two differences:
  - it is never held back. fetch_weekly.py steps back to the day before a recent bar without a close; here such a
    fetch is not usable when the bar is one of a US file (the next run tries again).
  - a bar without a close in a pool file that is not US-listed (five index files) does not hold it back, whatever its
    age (B-2): at the fetch those markets closed before the US session of safe_asof did, at least 8 hours ago, so the
    bar is taken as a market holiday. The days are written into the manifest ("non_us_null_days") and the weekly
    driver tells them. In the kept files the newest such bar is of 2020-12-22.

Not checked (no exchange calendar is used): a US session that is over but has no bar at all yet, with or without
a close, in any of the 18 files. The checks then see the bar before it as the newest one. And a bar without a close
that Yahoo would give for a US market holiday in one of the 18 files would be refused as an unfilled session until
it is older than the newest bar (the kept files of the 18 hold no bar without a close in their whole history).
A rate file without a close on the newest US day (2016-11-11 was such a Friday) makes the fetch not usable: that
week is then not written.

History (--prev, one or more kept folders, newest first): a file whose days with a close differ from the newest
kept file of it (up to that file's last day) is fetched again, up to HISTORY_TRIES times in all, because Yahoo was
seen to answer the same request with a response of another shape (2026-11-23, _VIX). The first response with the
same days is taken; if none has them, the last one is taken and the difference is written into the manifest
("history"). A pool file that is not US-listed, and a rate file, may differ by up to MAX_MISSING_DAYS lost days
(index series were seen with and without holiday bars; a refusal could then last for good); the difference is told,
and it is counted against every kept folder handed in ("worst_missing"). An extra file that lost more than
MAX_MISSING_DAYS days is not written (it is kept as <stem>.json.rejected): the challenger that reads it is then
skipped by fm3_weekly.py for this run instead of issuing forecasts from a cut-off series.

usage: python3 -I -B fetch_weekly_v2.py <out_dir> [--prev <kept_week_dir> ...] [--extra <stem> ...]
exit:  0 usable, 2 fetched but not usable (the reasons are printed and are in the manifest under "refused")
"""
import sys, os, json, time, hashlib, datetime
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fm2, fetch_weekly

GATE_VERSION = 4          # 3: us_days_agree, safe_asof_is_us_last_bar, no lost day in a US file (review4)
                          # 4: unfilled US sessions, rate files not held to the day checks, losses counted against
                          #    every kept folder, bars without a close outside the US never hold back (review4 round 2)
IDX = list(fetch_weekly.IDX)
RATES = ('_TNX', '_IRX')  # filled from the day before by fm2.py (lag_fill): their days need not be those of the other US files
OPEN_HOUR_NY = 8          # weekdays from this New York hour on, the fetch is refused (the US market opens at 09:30)
HISTORY_TRIES = 3         # fetches of one file when its past days differ from the kept file
MAX_MISSING_DAYS = 5      # an extra file, a rate file, or a pool file that is not US-listed, that lost more past days than this
                          # (against any kept file handed in) is refused
US_AGREE_DAYS = 400       # calendar days back from the fetch over which the 18 US day files must have a close on the same days
                          # (the longest horizon, 250 trading days, spans about 365)
REL_TOL = 1e-6            # a past close counts as changed beyond this relative difference (as fm2_weekly.py start_close_revised)
NET_TRIES = 4             # as fetch_weekly.py: waits of 2, 4, 8, 16 seconds
UTC = datetime.timezone.utc


def day_of(t):
    return datetime.datetime.fromtimestamp(t, UTC).strftime('%Y-%m-%d')


def _sunday(year, month, n):
    d = datetime.date(year, month, 1)
    d += datetime.timedelta(days=(6 - d.weekday()) % 7)             # the first Sunday of the month
    return d + datetime.timedelta(days=7 * (n - 1))


def ny_offset(utc):
    """Hours from UTC to New York time: -4 in daylight time, -5 otherwise (the US rule since 2007:
    second Sunday of March 02:00 local to first Sunday of November 02:00 local)."""
    start = datetime.datetime.combine(_sunday(utc.year, 3, 2), datetime.time(7, 0), UTC)
    end = datetime.datetime.combine(_sunday(utc.year, 11, 1), datetime.time(6, 0), UTC)
    return -4 if start <= utc < end else -5


def ny_local(utc):
    """(New York local time without a zone, cross-check). The cross-check is True or False when the system
    time-zone table could be read (it agrees or not) and None when there is no table."""
    loc = (utc + datetime.timedelta(hours=ny_offset(utc))).replace(tzinfo=None)
    try:
        import zoneinfo
        return loc, utc.astimezone(zoneinfo.ZoneInfo('America/New_York')).replace(tzinfo=None) == loc
    except Exception:
        return loc, None


def closed_window(ny):
    """True when the US stock market cannot be open at this New York local time (holidays are not needed for that)."""
    return ny.weekday() >= 5 or ny.hour < OPEN_HOUR_NY


def window_start(ny):
    """The New York local time at which the closed window that holds this time began, as counted here: Saturday
    00:00 for a time from Saturday to Monday before OPEN_HOUR_NY, 00:00 of the same day for a time before
    OPEN_HOUR_NY from Tuesday to Friday. None when the time is in no closed window. No US session can end between
    two times of one window."""
    if not closed_window(ny):
        return None
    back = {5: 0, 6: 1, 0: 2}.get(ny.weekday(), 0)
    return datetime.datetime.combine(ny.date() - datetime.timedelta(days=back), datetime.time(0, 0))


def valid(obj):
    """{day: close} of the bars with a close, the way fm1.load_yahoo reads a file."""
    res = obj['chart']['result'][0]
    return {day_of(t): float(c) for t, c in zip(res['timestamp'], res['indicators']['quote'][0]['close'])
            if c is not None and c > 0}


def entry(obj, b):
    """The manifest fields of fetch_weekly.py for one file, and the exchange time zone."""
    res = obj['chart']['result'][0]
    ts = res['timestamp']; cl = res['indicators']['quote'][0]['close']
    ok = [(t, c) for t, c in zip(ts, cl) if c is not None and c > 0]
    null = [day_of(t) for t, c in zip(ts[-10:], cl[-10:]) if c is None or not (c > 0)]
    return {'rows': len(ok), 'first': day_of(ok[0][0]), 'last': day_of(ok[-1][0]), 'last_close': ok[-1][1],
            'recent_valid': [day_of(t) for t, _ in ok[-10:]], 'recent_null': null,
            'sha256': hashlib.sha256(b).hexdigest(), 'tz': res['meta'].get('exchangeTimezoneName')}


def history_diff(prev_obj, new_obj):
    """How the days with a close differ from the kept file, up to the kept file's last day."""
    P = valid(prev_obj)
    if not P:
        return None
    cut = max(P)
    N = {d: c for d, c in valid(new_obj).items() if d <= cut}
    missing = sorted(set(P) - set(N)); added = sorted(set(N) - set(P))
    rel = [abs(N[d] / P[d] - 1) for d in P if d in N]
    return {'prev_last': cut, 'missing': len(missing), 'added': len(added),
            'changed': sum(1 for r in rel if r > REL_TOL), 'max_rel_change': max(rel) if rel else 0.0,
            'missing_days': missing[:10], 'added_days': added[:10]}


def get(stem, fetch, sleep):
    """One file, with the waits of fetch_weekly.py on errors. Returns (object or None, error text)."""
    err = None
    for attempt in range(NET_TRIES):
        try:
            j = fetch(stem)
            if not valid(j):
                raise ValueError('no bar with a close')
            return j, None
        except Exception as e:                                  # network errors: wait and retry
            err = '%s %s' % (type(e).__name__, e); sleep(2 ** (attempt + 1))
    return None, err


def fetch_checked(stem, prev_obj, fetch, sleep, log):
    """(object or None, error text, number of fetches). Fetches again while the past days differ from the kept file;
    takes the first response with the same days, else the last one that came."""
    obj = None; err = None; n = 0
    while n < HISTORY_TRIES:
        j, e = get(stem, fetch, sleep)
        n += 1
        if j is None:
            err = e; break                                      # an earlier response of this run, if any, is kept
        obj = j
        d = history_diff(prev_obj, obj) if prev_obj is not None else None
        if d is None or d['missing'] + d['added'] == 0:
            break
        log('DIFFERS', stem, 'past days differ from the kept file: missing %d, added %d (fetch %d of %d)'
            % (d['missing'], d['added'], n, HISTORY_TRIES))
        if n < HISTORY_TRIES:
            sleep(5)
    return obj, err, n


def last_common_day(main, files):
    """The newest day on which every one of these files has a close (among the last 10 bars with a close of each)."""
    sets = [set(main[k]['recent_valid']) for k in files]
    days = sorted(set.intersection(*sets)) if sets else []
    return days[-1] if days else None


def us_files(main):
    """The US-listed files: the rule of fetch_weekly.py (index files and pool files whose name has no '_'),
    and any other file whose exchange time zone is American."""
    return sorted(k for k, f in main.items() if k.startswith('idx/') or not os.path.basename(k).startswith('_')
                  or (f.get('tz') or '').startswith('America/'))


def day_files(us):
    """The US files whose days count: all but the rate files."""
    return [k for k in us if os.path.basename(k)[:-5] not in RATES]


def us_days_differ(objs, us, today):
    """{file: days on which another of these files has a close and this one has none}, over the last US_AGREE_DAYS days."""
    lo = (today - datetime.timedelta(days=US_AGREE_DAYS)).isoformat()
    sets = {k: {d for d in valid(objs[k]) if d >= lo} for k in us if k in objs}
    union = set().union(*sets.values()) if sets else set()
    return {k: sorted(union - s) for k, s in sets.items() if union - s}


def write_atomic(path, data):
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)


def run(out, prev=None, extra=(), fetch=fetch_weekly.fetch, now=None, sleep=time.sleep, log=print):
    now = now or (lambda: datetime.datetime.now(UTC))
    prevs = [prev] if isinstance(prev, str) else list(prev or [])
    t0 = now()
    here = os.path.dirname(os.path.abspath(__file__))
    sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    groups = (('pool', [s for s, _, _ in fm2.UNIVERSE]), ('idx', IDX), ('extra', list(extra)))
    got = {}; files = {}; bad = []; hist = {}; rejected = []; objs = {}
    for sub, stems in groups:
        if stems:
            os.makedirs(os.path.join(out, sub), exist_ok=True)
        for stem in stems:
            key = sub + '/' + stem + '.json'
            pq = [(os.path.basename(os.path.normpath(d)), q) for d, q in ((d, os.path.join(d, sub, stem + '.json')) for d in prevs)
                  if os.path.exists(q)]                          # the kept files of this series, newest first
            prev_obj = json.load(open(pq[0][1])) if pq else None
            if stem in got:                                     # fetched in this run already (a series kept in two folders)
                obj, err, n = got[stem], None, 0
            else:
                obj, err, n = fetch_checked(stem, prev_obj, fetch, sleep, log)
            if obj is None:
                bad.append(key); log('FAIL', stem, err); continue
            got[stem] = obj
            b = json.dumps(obj, separators=(',', ':')).encode()
            e = entry(obj, b)
            d = history_diff(prev_obj, obj) if prev_obj is not None else None
            if d is not None:
                d['fetches'] = n; d['prev'] = pq[0][0]; d['worst_missing'] = d['missing']; d['worst_prev'] = pq[0][0]
                if sub == 'extra' or key not in day_files(us_files({key: e})):  # a file that may lose days: counted against every kept file
                    for name, q in pq[1:]:
                        w = history_diff(json.load(open(q)), obj)
                        if w is not None and w['missing'] > d['worst_missing']:
                            d['worst_missing'] = w['missing']; d['worst_prev'] = name; d['worst_missing_days'] = w['missing_days']
                if d['missing'] or d['added'] or d['changed'] or d['worst_missing']:
                    hist[key] = d
            p = os.path.join(out, sub, stem + '.json')
            if sub == 'extra' and d is not None and d['worst_missing'] > MAX_MISSING_DAYS:
                write_atomic(p + '.rejected', b); rejected.append(key)
                log('REJECTED', key, 'lost %d past days' % d['worst_missing']); continue
            write_atomic(p, b)
            files[key] = e; objs[key] = obj
            log('OK', key, e['rows'], e['first'], e['last'], ('| no close on ' + ','.join(e['recent_null'])) if e['recent_null'] else '',
                ('| past days differ: %s' % {k: d[k] for k in ('missing', 'added', 'changed')}) if key in hist else '')
            if n:
                sleep(1)
    t1 = now()
    main = {k: v for k, v in files.items() if not k.startswith('extra/')}
    bad_main = [k for k in bad if not k.startswith('extra/')]
    (ny0, x0), (ny1, x1) = ny_local(t0), ny_local(t1)
    today_ny = ny0.date().isoformat()
    us = us_files(main); strict = day_files(us)
    nulls = sorted({d for f in main.values() for d in f['recent_null']})
    safe = last_common_day(main, us) if us and not bad_main else None
    us_last = max(main[k]['last'] for k in strict) if strict else None       # the newest bar of the files whose days count
    us_newest = max(main[k]['last'] for k in us) if us else None            # and of all US files (a rate file can be later)
    unfilled = sorted({d for k in strict for d in main[k]['recent_null'] if safe is not None and safe < d < today_ny})
    non_us_null = {k: f['recent_null'] for k, f in sorted(main.items()) if k not in us and f['recent_null']}
    differ = us_days_differ(objs, strict, t0.date())
    lost_ok = lambda k, d: d['missing'] == 0 if k in strict else d['worst_missing'] <= MAX_MISSING_DAYS
    checks = {'all_fetched': not bad_main,
              'ny_clock_cross_check': x0 is not False and x1 is not False,
              'us_market_closed_window': closed_window(ny0) and closed_window(ny1),
              'us_last_bar_before_ny_date': us_newest is not None and us_newest < today_ny,
              'us_days_agree': not differ,
              'history_not_shrunk': all(lost_ok(k, d) for k, d in hist.items() if not k.startswith('extra/')),
              'safe_asof_found': safe is not None,
              'safe_asof_is_us_last_bar': safe is not None and safe == us_last and not unfilled}
    refused = sorted(k for k, v in checks.items() if not v)
    usable = not refused
    kst = lambda t: (t + datetime.timedelta(hours=9)).strftime('%Y-%m-%d %H:%M:%S KST')
    iso = lambda t: t.strftime('%Y-%m-%dT%H:%M:%SZ')
    ex = {'fetched_at': kst(t1), 'source': 'Yahoo chart API, daily (reference grade)',
          'files': {k: v for k, v in files.items() if k.startswith('extra/')},
          'failed': [os.path.basename(k)[:-5] for k in bad if k.startswith('extra/')],
          'rejected': rejected, 'gate_version': GATE_VERSION}
    exb = json.dumps(ex, indent=1).encode()
    if extra:
        write_atomic(os.path.join(out, 'MANIFEST_EXTRA.json'), exb)
    man = {'fetched_at': kst(t0), 'source': 'Yahoo chart API, daily, price basis (reference grade)', 'files': main,
           'failed': [os.path.basename(k)[:-5] for k in bad_main], 'recent_null_days': nulls,
           'safe_asof': safe if usable else None,
           'gate_version': GATE_VERSION, 'usable': usable, 'refused': refused, 'checks': checks,
           'safe_asof_unchecked': safe, 'us_unfilled_days': unfilled, 'non_us_null_days': non_us_null,
           'fetch_started_utc': iso(t0), 'fetch_finished_utc': iso(t1),
           'ny_started': ny0.strftime('%Y-%m-%d %H:%M:%S'), 'ny_finished': ny1.strftime('%Y-%m-%d %H:%M:%S'),
           'ny_clock_cross_check': {True: 'agrees', False: 'DIFFERS', None: 'no time-zone table'}[x0 if x0 is not True else x1],
           'us_files': us, 'us_day_files': strict, 'us_last_bar': us_last, 'us_newest_bar': us_newest,
           'us_days_differ': {k: v[:10] for k, v in differ.items()},
           'prev': [os.path.basename(os.path.normpath(d)) for d in prevs], 'history': hist,
           'extra': {'stems': list(extra), 'failed': ex['failed'], 'rejected': rejected,
                     'manifest_sha256': hashlib.sha256(exb).hexdigest() if extra else None},
           'settings': {'RATES': list(RATES), 'OPEN_HOUR_NY': OPEN_HOUR_NY, 'HISTORY_TRIES': HISTORY_TRIES,
                        'MAX_MISSING_DAYS': MAX_MISSING_DAYS, 'REL_TOL': REL_TOL, 'US_AGREE_DAYS': US_AGREE_DAYS},
           'code': {'fetch_weekly_v2': sha(os.path.abspath(__file__))[:16], 'fetch_weekly': sha(os.path.join(here, 'fetch_weekly.py'))[:16]}}
    write_atomic(os.path.join(out, 'MANIFEST.json'), json.dumps(man, indent=1).encode())
    log('written', os.path.join(out, 'MANIFEST.json'), '| usable', usable, '| safe_asof', man['safe_asof'],
        '| refused', refused, '| failed', bad, '| US close not filled', unfilled, '| no close outside the US', non_us_null,
        '| past days differ', sorted(hist))
    return man


def main():
    a = sys.argv[1:]
    out = a[0]
    def after(opt):
        got = []
        if opt in a:
            for s in a[a.index(opt) + 1:]:
                if s.startswith('--'):
                    break
                got.append(s)
        return got
    prev = after('--prev'); extra = after('--extra')
    man = run(out, prev, extra)
    sys.exit(0 if man['usable'] else 2)


if __name__ == '__main__':
    main()
