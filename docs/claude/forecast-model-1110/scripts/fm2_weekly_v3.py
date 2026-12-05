#!/usr/bin/env python3
"""FM-2 weekly forward run, version 3 (display/score only; no orders, no policy/state/core-input change).

The forecasts and the scores are made by the functions of the hash-fixed fm2_weekly.py (version 2), called from
here unchanged: this file holds no model code and no scoring code. A forecast line written here has the fields of
a version-2 line ("v": 2); only "code" differs (the hash of this file, and "weekly_base" = fm2_weekly.py).
Rules: forecast-forward-rule-2026-11-10.md. What is new is the checks a person had to keep by hand
(forecast-ledger.README.md "things to keep"; review3 B-1, B-3, B-5):

  - asof is not typed in. It is the safe_asof of <W>/MANIFEST.json, and that manifest must be one written by
    fetch_weekly_v2.py, marked usable, with every input file still having the hash it had at the fetch.
  - asof must be the newest bar of the US files of that fetch whose days count, with no bar without a close after
    it (review4 1; round 2, C1), the fetch must have begun in a window in which the US market is closed, and the run
    must begin at most MAX_AGE_HOURS after the fetch began, inside the same window (fetch_weekly_v2.closed_window).
    So no US session of which the fetch saw a bar lies between the close of asof and the writing of the lines (the
    README rule "do not type last Friday as asof once the market has reopened"). Not covered: a session that is
    over but had no bar at all yet in any of those files at the fetch (no exchange calendar is used).
  - An asof earlier than the newest start day in the ledger is refused (B-3). There is no --forward-start.
  - A ledger whose last line is cut off, or that holds a line that is not JSON, is refused before anything is
    computed (B-5). Nothing repairs a ledger here: a person looks at it.
  - New lines are added with one write and the file size is checked after it. A ledger that changed while the run
    was computing is refused. The size and the hash of the ledger after the run are in the result ("ledger_bytes",
    "ledger_sha256"): the weekly driver checks before its next run that the ledger still begins with those bytes.
  - A forecast line that stands in the ledger below a line with a later start day ("written out of order", B-3) is
    listed and left out of the forward sums. Lines whose start day is no longer in the target's series are listed
    as unscorable instead of being passed over silently (B-5).
  - The forward sums are also given per target (the plain sum is dominated by the semiconductor index, B-5).
  - The coverage warning of forward rule 4 is put next to the display (B-5). The version on display is FM2: there
    is no code that takes it down (forward rule 3: that code comes with its own independent review).

Nothing is judged here (forward rule 3 and 4): the pool track says 'insufficient_sample' until its weeks are reached.

usage: python3 -I -B fm2_weekly_v3.py <W> <cache_dir> <ledger_jsonl> <runs_dir> [--jobs N]
  writes <runs_dir>/fm2_weekly_<asof>.json (or ..._rerun-<UTC time>.json when that file exists and lines were added)
exit:  0 lines written, or nothing left to write for this asof; 2 refused (nothing was written); 1 error
The last line printed is "RESULT " and one JSON object (status written, nothing_new, refused or error).
"""
import sys, os, json, hashlib, datetime
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fm2
import fm2_weekly as v2
import fetch_weekly_v2 as fw

MAX_AGE_HOURS = 6                 # the run begins at most this long after the fetch began (the shortest time in which
                                  # a US session could pass between two closed windows is 15 hours)
UTC = datetime.timezone.utc


class Refused(Exception):
    pass


def read_ledger(path):
    """(rows, raw bytes). Refuses a ledger that is not whole lines of JSON."""
    if not os.path.exists(path):
        return [], b''
    raw = open(path, 'rb').read()
    if raw and not raw.endswith(b'\n'):
        raise Refused('the ledger does not end with a line break (a cut-off last line?). Nothing repairs it here')
    rows = []
    for n, line in enumerate(raw.decode('utf-8').split('\n')[:-1], 1):
        try:
            r = json.loads(line)
            assert r['type'] in ('forecast', 'score') and (r['type'] == 'score' or r['id'])
        except Exception:
            raise Refused('ledger line %d is not a forecast or score line in JSON. Nothing repairs it here' % n)
        rows.append(r)
    return rows, raw


def out_of_order(rows):
    """(ids of forecast lines that stand below a line with a later start day, the newest start day)."""
    late = []; top = ''
    for r in rows:
        if r['type'] != 'forecast':
            continue
        if r['start_day'] < top:
            late.append(r['id'])
        top = max(top, r['start_day'])
    return late, top


def check_inputs(W, now):
    """The manifest of a usable fetch_weekly_v2.py fetch whose files are unchanged, read early enough."""
    mp = os.path.join(W, 'MANIFEST.json')
    if not os.path.exists(mp):
        raise Refused('no MANIFEST.json in %s' % W)
    man = json.load(open(mp))
    if man.get('gate_version') != fw.GATE_VERSION:
        raise Refused('MANIFEST.json was not written by fetch_weekly_v2.py (gate_version %r)' % man.get('gate_version'))
    if not man.get('usable') or not man.get('safe_asof'):
        raise Refused('the fetch is marked not usable: %s' % ', '.join(man.get('refused') or ['no safe_asof']))
    if man['safe_asof'] != man.get('us_last_bar') or man.get('us_unfilled_days'):
        raise Refused('safe_asof %s is not the newest bar of the US files (%s; closes not filled in: %s)'
                      % (man['safe_asof'], man.get('us_last_bar'), man.get('us_unfilled_days')))
    need = ['pool/%s.json' % s for s, _, _ in fm2.UNIVERSE] + ['idx/%s.json' % s for s in fw.IDX]
    for k in need:
        f = man['files'].get(k); p = os.path.join(W, k)
        if f is None or not os.path.exists(p) or v2.sha(p) != f['sha256']:
            raise Refused('input file missing, or changed since the fetch: %s' % k)
    t0 = datetime.datetime.strptime(man['fetch_started_utc'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=UTC)
    age = (now - t0).total_seconds() / 3600.0
    if not (0 <= age <= MAX_AGE_HOURS):
        raise Refused('the fetch began %.1f hours ago (allowed: 0 to %d). Fetch again' % (age, MAX_AGE_HOURS))
    ny, agrees = fw.ny_local(now)
    if agrees is False or not fw.closed_window(ny):
        raise Refused('the US market may be open now (New York %s). Fetch again in a closed window' % ny.strftime('%Y-%m-%d %H:%M'))
    return man, sha_bytes(open(mp, 'rb').read())


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def unscorable(rows, idx_dir, asof):
    """Ids of unscored forecast lines whose start day is not a day of the target's series (as score_matured reads it)."""
    done = {r['ref'] for r in rows if r['type'] == 'score'}
    days = {}; out = []
    for r in rows:
        if r['type'] != 'forecast' or r['id'] in done:
            continue
        if r['target'] not in days:
            d, _ = v2.fm1.load_yahoo(os.path.join(idx_dir, r['target'] + '.json'))
            days[r['target']] = {x for x in d if x <= asof}
        if r['start_day'] not in days[r['target']]:
            out.append(r['id'])
    return out


def append(path, raw, rows_new):
    """Adds the lines with one write. The ledger must still be the bytes read at the start."""
    blob = ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows_new).encode('utf-8')
    now_raw = open(path, 'rb').read() if os.path.exists(path) else b''
    if now_raw != raw:
        raise Refused('the ledger changed while this run was computing (another run?). Nothing was written')
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        done = 0
        while done < len(blob):
            done += os.write(fd, blob[done:])
        os.fsync(fd)
        size = os.fstat(fd).st_size
    finally:
        os.close(fd)
    if size != len(raw) + len(blob):
        raise RuntimeError('ledger size after the write is %d, expected %d: a person must look at the ledger' % (size, len(raw) + len(blob)))
    return sha_bytes(raw + blob), size


def forward_sums(allrows, late):
    """Sums over scored forward lines per horizon, written-out-of-order lines left out; and the same per target."""
    scores = [r for r in allrows if r['type'] == 'score']
    fwd = {r['id']: r for r in allrows if r['type'] == 'forecast' and r['forward'] and r['id'] not in late}
    led = {}
    cell = lambda ss: {'n': len(ss), **{nm: {'crps_sum': sum(s['models'][nm]['crps'] for s in ss),
                                             'hit80': sum(s['models'][nm]['hit80'] for s in ss)} for nm in ('FM2', 'F0', 'B3')}}
    for h in fm2.HORIZONS:
        ss = [s for s in scores if s['ref'] in fwd and s['ref'].endswith('|%d' % h)]
        if ss:
            led[str(h)] = cell(ss)
            led[str(h)]['by_target'] = {t: cell([s for s in ss if fwd[s['ref']]['target'] == t])
                                        for t in v2.TARGETS if any(fwd[s['ref']]['target'] == t for s in ss)}
    return led, scores


def main(argv=None, now=None):
    argv = sys.argv[1:] if argv is None else argv
    W, cache, ledger_path, runs_dir = argv[:4]
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 1
    now = now or datetime.datetime.now(UTC)
    here = os.path.dirname(os.path.abspath(__file__))
    code = {'fm2': v2.sha(os.path.join(here, 'fm2.py'))[:16], 'fm1': v2.sha(os.path.join(here, 'fm1.py'))[:16],
            'weekly': v2.sha(os.path.abspath(__file__))[:16], 'weekly_base': v2.sha(os.path.join(here, 'fm2_weekly.py'))[:16]}
    pool_dir = os.path.join(W, 'pool'); idx_dir = os.path.join(W, 'idx')
    # ---- checks before anything is computed ----
    ledger, raw = read_ledger(ledger_path)
    man, man_sha = check_inputs(W, now)
    asof = man['safe_asof']
    late, top = out_of_order(ledger)
    if asof < top:
        raise Refused('asof %s is earlier than the newest start day in the ledger (%s)' % (asof, top))
    # ---- the fixed learner on the pool (as fm2_weekly.py main) ----
    dig = v2.inputs_digest(pool_dir, idx_dir)
    ix = os.path.join(cache, 'INDEX.json'); dg = os.path.join(cache, 'INPUTS.sha256')
    fresh = (os.path.exists(ix) and json.load(open(ix)).get('asof') == asof
             and os.path.exists(dg) and open(dg).read().strip() == dig)
    if not fresh:
        fm2.stage_experts(pool_dir, idx_dir, asof, cache, jobs)
        with open(dg, 'w') as f:
            f.write(dig + '\n')
    idx, pool, states = v2.pool_scores(cache)
    # ---- this week's lines ----
    have = {r['id'] for r in ledger if r['type'] == 'forecast'}
    issued = v2.issue(idx_dir, asof, states, code)
    wrong = [r['id'] for r in issued if r['start_day'] != asof]
    if wrong:
        raise Refused('a target has no close on asof %s (lines would start on another day: %s)' % (asof, ', '.join(wrong)))
    new_fc = [r for r in issued if r['id'] not in have]
    new_sc = v2.score_matured(ledger + new_fc, idx_dir, asof)
    new = new_fc + new_sc
    ledger_sha, ledger_bytes = append(ledger_path, raw, new) if new else (sha_bytes(raw), len(raw))
    allrows = ledger + new
    late, top = out_of_order(allrows)
    led, scores = forward_sums(allrows, set(late))
    lost = unscorable(allrows, idx_dir, asof)
    latest = {}
    for r in allrows:
        if r['type'] == 'forecast':
            k = r['target'] + '|' + str(r['h'])
            if k not in latest or r['start_day'] >= latest[k]['start_day']:
                latest[k] = r
    keys = ('q10', 'q50', 'q90', 'p_below_minus20pct')
    warn = {str(h): bool(pool[str(h)].get('coverage_warning', False)) for h in v2.MIN_WEEKS}
    warnings = ['h=%s: the 80%% range of the version on display (FM2) held %.0f%% of the outcomes over %d scored weeks, outside '
                '%d-%d%% (forward rule 4): write it next to the display and tell the CEO room in one line'
                % (h, 100 * pool[h]['cov80_FM2'], pool[h]['weeks'], 100 * v2.COV_BAND[0], 100 * v2.COV_BAND[1]) for h in warn if warn[h]]
    if late:
        warnings.append('%d forecast lines were written out of order and are left out of the forward sums' % len(late))
    if lost:
        warnings.append('%d forecast lines cannot be scored: their start day is not in the series now' % len(lost))
    res = {'version': 3, 'asof': asof, 'run_at': v2.kst_now(), 'forward_start': v2.FORWARD_START, 'code': code, 'inputs_digest': dig,
           'rule': 'forecast-forward-rule-2026-11-10.md',
           'inputs': {'manifest_sha256': man_sha, 'fetch_started_utc': man['fetch_started_utc'], 'ny_started': man['ny_started'],
                      'us_last_bar': man['us_last_bar'], 'history': man.get('history', {})},
           'pool_forward': pool, 'states': {str(h): states[h] for h in states},
           'state_note': 'state.date is the last pool grid day the learner had seen; it can be earlier than the start day of a line',
           'displayed': 'FM2',
           'ledger': {'path': os.path.basename(ledger_path), 'sha256': ledger_sha, 'bytes': ledger_bytes,
                      'forecast_lines': len([r for r in allrows if r['type'] == 'forecast']),
                      'score_lines': len(scores), 'new_forecasts': len(new_fc), 'new_scores': len(new_sc),
                      'forward_scored_by_h': led, 'out_of_order_ids': late, 'unscorable_ids': lost},
           'display': {k: {'start_day': r['start_day'], 'status': r['status'], 'forward': r['forward'],
                           **({'coverage_warning': warn[str(r['h'])]} if str(r['h']) in warn else {}),
                           **{nm: {kk: round(m[kk], 4) for kk in keys} for nm, m in r['models'].items()}}
                       for k, r in sorted(latest.items())},
           'warnings': warnings}
    os.makedirs(runs_dir, exist_ok=True)
    outp = os.path.join(runs_dir, 'fm2_weekly_%s.json' % asof)
    if os.path.exists(outp):                    # a result of this asof is kept as it was written,
        try:                                    # unless it cannot be read (a run that stopped while writing it)
            json.load(open(outp, encoding='utf-8')); whole = True
        except ValueError:
            whole = False
        if whole:
            outp = os.path.join(runs_dir, 'fm2_weekly_%s_rerun-%s.json' % (asof, now.strftime('%Y%m%dT%H%M%SZ'))) if new else None
    if outp:
        fw.write_atomic(outp, json.dumps(res, ensure_ascii=False, indent=1).encode('utf-8'))
    print('asof', asof, '| new forecast lines', len(new_fc), '| new score lines', len(new_sc))
    for h in fm2.HORIZONS:
        print(' pool forward h=%d' % h, pool[str(h)])
    for w in warnings:
        print(' WARNING', w)
    print('written', outp)
    return {'status': 'written' if new else 'nothing_new', 'asof': asof, 'new_forecasts': len(new_fc), 'new_scores': len(new_sc),
            'ledger_lines': len(allrows), 'ledger_sha256': ledger_sha, 'ledger_bytes': ledger_bytes, 'out': outp, 'warnings': warnings}


if __name__ == '__main__':
    try:
        out = main()
        print('RESULT ' + json.dumps(out, ensure_ascii=False))
    except Refused as ex:
        print('REFUSED:', ex)
        print('RESULT ' + json.dumps({'status': 'refused', 'reason': str(ex)}, ensure_ascii=False))
        sys.exit(2)
    except Exception as ex:                     # a fault: say so in the same form (lines may or may not have been added)
        import traceback
        traceback.print_exc(file=sys.stdout)
        print('RESULT ' + json.dumps({'status': 'error', 'reason': '%s: %s' % (type(ex).__name__, ex)}, ensure_ascii=False))
        sys.exit(1)
