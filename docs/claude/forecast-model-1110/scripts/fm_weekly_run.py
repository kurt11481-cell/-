#!/usr/bin/env python3
"""One weekly run of the FM-2 forward ledger and the layer-3 shadow books, start to finish (cloud only;
display/score only; no orders, no policy/state/core-input change).

This file computes nothing. It runs the other scripts in the order a person followed by hand (forecast-ledger.README.md
"how to make", layer3/README.md "weekly run order") and stops at the first step that does not go through:

  0. the run lock (.weekly.lock in the project folder: one run at a time; a lock older than LOCK_STALE seconds is
     that of a run that died and is taken over)                                                   -> else "refused"
     the hash lists of the fixed code, the layer-3 books ('verify') and the ledger are checked     -> else "person"
     (forward-rule.sha256 and weekly-v3.sha256 must also be the very lists this file was fixed with, PINNED: code
     that changed, with a list written anew to match it, does not run. The hash of this file is in weekly-run.sha256
     and in the prompt of the scheduled task, which checks it before it starts this file. The ledger must be whole
     lines of JSON and must begin with the bytes the last finished run left: RUNLOG.jsonl has their number and hash)
  1. nothing to do when a run finished ("done") in the closed window that holds this moment
     (fetch_weekly_v2.window_start: no US session can have ended since) and the ledger and the shadow run still
     show it complete: nothing is fetched                                                       -> "already_done"
  2. fetch_weekly_v2.py into <work_dir>/W (with the kept weeks, newest first, and the oldest one, as --prev, and
     the extras of the challengers in shadow as --extra)                                         -> else "refused"
  3. nothing to do when the ledger has this asof's lines and the shadow run of this asof scored
     every challenger                                                                            -> "already_done"
  4. the fetched folder is kept under scripts/inputs/weekly/<asof>/ BEFORE anything is written
     (forward rule 6); a second fetch of the same asof is kept as <asof>_rerun-<UTC time>/. It is copied as
     <name>.part, read back, and renamed: a folder with its name is whole
  5. fm2_weekly_v3.py on the kept folder (adds the forecast and score lines to the ledger)        -> else "refused"
  6. fm3_weekly.py run on the same folder and the same fm2 cache, then fm3_weekly.py verify       -> else "person"
  7. the record of the run: scripts/runs/weekly_<asof>.log.txt (what the steps printed), .sha256 (the files of
     this run; check with sha256sum -c from the project folder), .summary.json, and one line in scripts/runs/RUNLOG.jsonl

Time: the whole run may take TOTAL_LIMIT seconds (the scheduled task waits 600 seconds for it, in the foreground).
A step is not started when less than its usual time is left ("failed": run again; the next run goes on from what is
written), so that the shadow run, which saves the books, is not cut off. A run that is stopped from outside leaves
its lock: the next run within LOCK_STALE seconds is refused.

Never done here: registering a challenger, 'close', 'rebuild', an adoption, a judgement, any repair of the ledger or
the books. What a person must look at is listed under "attention" in the summary (the lines of the shadow run that
ask for a person, challengers that were not scored, warnings of fm2_weekly_v3.py, past days that differ from the
kept files, bars without a close outside the US, a week without a run, a run that came near the time limit).

status (in the last line printed, "RESULT " and one JSON object) and exit code:
  done 0          the week is written          already_done 0   nothing was left to do; nothing was written
  refused 2       a check said no; nothing was added to the ledger or the books; run again in the next window
  failed 1        a step broke; run again      person 3         the fixed files, the ledger or the books need a person

usage:
  python3 -I -B fm_weekly_run.py run <project_dir> <work_dir> [--jobs N]
  python3 -I -B fm_weekly_run.py check <project_dir>     (the checks of step 0 without the lock, and every recorded
      hash. This file writes nothing then; fm3_weekly.py verify writes the lines an earlier run of it still owed)
  python3 -I -B fm_weekly_run.py mirror <project_dir> --device-root <folder of the copy on the company PC>
      the kept files whose copy is not recorded yet (the ledger, layer3/, scripts/runs/, the manifests of the kept
      inputs), as the lists the device tools take: "stage_first" (files the copy already has: read them first, a
      write needs their mtime) and "commit"
  python3 -I -B fm_weekly_run.py mirror-ack <project_dir> <folder the copy was read back into> --device-root <same>
      records the files whose copy, read back, has the same sha256 (mirror-state.json in the project folder), and
      writes the commit list for the 23:30 KST document commit ("pending" in the result): every file recorded in the
      last PENDING_DAYS days, so that a list that was not delivered is made up for by the next one
"""
import sys, os, json, glob, shutil, hashlib, datetime, subprocess, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CODE_LISTS = ['forward-rule.sha256', 'layer3.sha256', 'weekly-v3.sha256']     # checked before every run
PINNED = {'forward-rule.sha256': '99d392514e8df637e11f9053a7dc51916c52dfb06ee3510016ecd80129832bb8',      # the sha256 of the lists themselves, as they were when this
          'weekly-v3.sha256': '87209cab988c621d959453a4bc46752ef9c8d10edad76eba0864cde5611a6998'}            # file was fixed (layer3.sha256 is not pinned: a new menu adds to it)
ALL_LISTS = ['fm1-prereg.sha256', 'fm2-prereg.sha256'] + CODE_LISTS + ['weekly-run.sha256', 'results.sha256']
ATTENTION_WORDS = ('PERSON DECISION NEEDED', 'DECISION CARD NEEDED', 'was ended')
MIRROR = ['forecast-ledger.jsonl', 'layer3/**', 'scripts/runs/**', 'scripts/inputs/weekly/*/MANIFEST.json',
          'scripts/inputs/weekly/*/MANIFEST_EXTRA.json', 'scripts/inputs/options/MANIFEST.jsonl']
COPY_PREFIX = 'docs/claude/forecast-model-1110/'      # where the copy lives in the company repository
STATE = 'mirror-state.json'       # which kept files the copy has (path -> sha256), written by mirror-ack
TOTAL_LIMIT = 560        # seconds the whole run may take (the scheduled task waits 600 for it)
RESERVE = 20             # seconds of it kept for writing the record
NEED = {'fetch': 60, 'fm2_weekly_v3': 150, 'fm3_run': 200}   # a step is not started with less time left (usual: 37, 95, 110)
FETCH_LIMIT = 240        # the fetch is stopped after this long, so that it cannot use up the time of the other steps
SLOW_SECONDS = 400       # a finished run that took longer is told under "attention"
LOCK = '.weekly.lock'    # in the project folder while a run is going
LOCK_STALE = 1800        # seconds after which a lock is that of a run that died (longer than any run can take)
PREV_WEEKS = 8           # kept folders handed to the fetch for the history check, and the oldest one with them
PENDING_DAYS = 14        # a commit list names the files recorded as copied in this many days
GAP_DAYS = 10            # more calendar days than this between two forecast days means that a week was missed
MOUNT_WAIT = 10          # seconds before a file written to the shared folder can be read by the copy tools
UTC = datetime.timezone.utc


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def kst(t):
    return (t + datetime.timedelta(hours=9)).strftime('%Y-%m-%d %H:%M:%S KST')


def check_list(P, name):
    """Lines of a sha256 list that do not hold ("<sha256>  <path>" relative to the project folder; '#' lines are notes)."""
    bad = []
    p = os.path.join(P, name)
    if not os.path.exists(p):
        return ['%s: the list is missing' % name]
    for line in open(p, encoding='utf-8'):
        if line.startswith('#') or not line.strip():
            continue
        h, rel = line.split(None, 1); rel = rel.strip().lstrip('*')
        f = os.path.join(P, rel)
        if not os.path.exists(f):
            bad.append('%s: %s is missing' % (name, rel))
        elif sha(f) != h:
            bad.append('%s: %s changed' % (name, rel))
    return bad


def runlog(P):
    """The lines of RUNLOG.jsonl (a line that is not JSON, cut off by a run that died, is passed over)."""
    rl = os.path.join(P, 'scripts', 'runs', 'RUNLOG.jsonl'); out = []
    if os.path.exists(rl):
        for l in open(rl, encoding='utf-8'):
            try:
                out.append(json.loads(l))
            except ValueError:
                pass
    return [x for x in out if isinstance(x, dict) and 'status' in x]


def last_done(P):
    return ([x for x in runlog(P) if x['status'] == 'done'] or [None])[-1]


def ledger_prefix(raw, last):
    """What is wrong when the ledger does not begin with the bytes the last finished run left (None: nothing)."""
    if not last or not last.get('ledger_bytes'):
        return None                                     # no run of this script has finished yet
    n = last['ledger_bytes']
    if len(raw) < n or hashlib.sha256(raw[:n]).hexdigest() != last['ledger_sha256']:
        return 'ledger: its first %d bytes are not the ledger that the run of %s left (%s)' % (n, last.get('asof'), last.get('finished'))
    return None


def pinned_lists(P):
    """The pinned lists that are missing or are not the files this script was fixed with."""
    return ['%s: not the list this script was fixed with' % n for n, h in sorted(PINNED.items())
            if not os.path.exists(os.path.join(P, n)) or sha(os.path.join(P, n)) != h]


class Run:
    def __init__(self, P, work, jobs):
        self.P = os.path.abspath(P); self.work = os.path.abspath(work); self.jobs = jobs
        self.t0 = datetime.datetime.now(UTC); self.stamp = self.t0.strftime('%Y%m%dT%H%M%SZ')
        self.clock0 = time.time(); self.locked = False
        self.log = ['fm_weekly_run.py run, started %s' % kst(self.t0)]
        self.info = {'started': kst(self.t0), 'started_utc': self.t0.strftime('%Y-%m-%dT%H:%M:%SZ'),
                     'weekday_kst': (self.t0 + datetime.timedelta(hours=9)).strftime('%a'),
                     'asof': None, 'attention': [], 'steps': []}

    def p(self, *rel):
        return os.path.join(self.P, *rel)

    def left(self):
        return TOTAL_LIMIT - (time.time() - self.clock0)

    def sh(self, name, args, need=0, cap=None, floor=0):
        """Runs one script in a fresh interpreter and keeps what it printed. It is not started when fewer than
        `need` seconds are left of the run (exit 125) and is stopped when the time is up (exit 124)."""
        limit = max(min(self.left() - RESERVE, cap or TOTAL_LIMIT), floor)
        if limit < max(need, 1):
            self.log += ['', '$ ' + ' '.join(args), 'not started: %d seconds left for it, %d needed' % (limit, need)]
            self.info['steps'].append({'step': name, 'exit': 125, 'seconds': 0})
            return 125, ''
        t = time.time()
        try:
            r = subprocess.run([sys.executable, '-I', '-B'] + args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=limit)
            rc, out = r.returncode, r.stdout
        except subprocess.TimeoutExpired as ex:
            o = ex.stdout or ''                         # bytes here, even with text=True
            o = o.decode('utf-8', 'replace') if isinstance(o, bytes) else o
            rc, out = 124, o + '\nstopped: the step took longer than the %d seconds it had' % limit
        self.log += ['', '$ ' + ' '.join(args), out.rstrip(), '[exit %d, %.0f s]' % (rc, time.time() - t)]
        self.info['steps'].append({'step': name, 'exit': rc, 'seconds': round(time.time() - t)})
        return rc, out

    def lock(self):
        """Takes the run lock, or says who holds it. On a shared folder this is best effort (a file made on another
        machine can show up late); fm2_weekly_v3.py also refuses a ledger that changed while it computed."""
        path = self.p(LOCK)
        for attempt in (0, 1):
            try:
                fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
                os.write(fd, ('%s pid %d\n' % (self.stamp, os.getpid())).encode()); os.close(fd)
                self.locked = True
                return None
            except FileExistsError:
                try:
                    who = open(path, encoding='utf-8').read().strip()
                    try:
                        age = (self.t0 - datetime.datetime.strptime(who.split()[0], '%Y%m%dT%H%M%SZ').replace(tzinfo=UTC)).total_seconds()
                    except (ValueError, IndexError):
                        age = time.time() - os.path.getmtime(path)
                except OSError:
                    continue                            # it went away in between: try once more
                if -60 <= age <= LOCK_STALE:
                    return '%s, %d seconds ago' % (who or 'no text', age)
                os.remove(path)                         # a run that died
        return 'the lock could not be taken'

    def unlock(self):
        if self.locked:
            try:
                os.remove(self.p(LOCK))
            except OSError:
                pass
            self.locked = False

    def complete(self, rows, reg, asof):
        """True when the ledger has the lines of this asof and its newest shadow run scored every challenger."""
        import fm2, fm2_weekly as v2
        fc = {r['id'] for r in rows if r['type'] == 'forecast'}
        ids = ['%s|%s|%d' % (asof, t, h) for t in v2.TARGETS for h in fm2.HORIZONS]
        shadows = sorted(glob.glob(self.p('layer3', 'runs', 'shadow_%s*.json' % asof)))
        last = json.load(open(shadows[-1], encoding='utf-8')) if shadows else None
        return all(i in fc for i in ids) and last is not None and not last.get('skipped') and reg.get('last_run_asof') == asof

    def done_in_window(self, rows, reg):
        """The asof of a run that finished in the closed window that holds this moment and is still complete, or None."""
        import fetch_weekly_v2 as fw
        ny, agrees = fw.ny_local(self.t0)
        ws = fw.window_start(ny); last = last_done(self.P)
        if ws is None or agrees is False or not last or not last.get('started_utc') or not last.get('asof'):
            return None
        t = datetime.datetime.strptime(last['started_utc'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=UTC)
        if t > self.t0 or fw.ny_local(t)[0] < ws:
            return None
        return last['asof'] if self.complete(rows, reg, last['asof']) else None

    def kept_weeks(self):
        """The kept input folders, newest first. A folder gets its name only after its copy was read back (keep)."""
        ds = [d for d in glob.glob(self.p('scripts', 'inputs', 'weekly', '*'))
              if os.path.isdir(d) and not d.endswith('.part') and os.path.exists(os.path.join(d, 'MANIFEST.json'))]
        return sorted(ds, reverse=True)

    def keep(self, W, dest, want):
        """Copies the fetched folder to <dest>.part, reads the copy back, and only then gives it its name.
        Returns the files that could not be read back (empty: kept)."""
        part = dest + '.part'
        if os.path.exists(part):
            shutil.rmtree(part)
        shutil.copytree(W, part)
        for where in (part, dest):
            for attempt in range(7):                    # the shared folder can show a new file late
                wrong = [k for k, h in want.items() if not os.path.exists(os.path.join(where, k)) or sha(os.path.join(where, k)) != h]
                if not wrong:
                    break
                time.sleep(5)
            if wrong:
                return wrong
            if where == part:
                os.rename(part, dest)
        return []

    def preflight(self):
        bad = [b for n in CODE_LISTS for b in check_list(self.P, n)] + pinned_lists(self.P)
        if not os.path.samefile(HERE, self.p('scripts')):
            bad.append('this script does not run from the scripts folder of the project')
        rc, out = self.sh('verify', [os.path.join(HERE, 'fm3_weekly.py'), 'verify', self.p('layer3')])
        if rc != 0 or 'books OK' not in out:
            bad.append('layer-3 books: verify did not pass (%s)' % (out.strip().splitlines() or ['no output'])[-1][:300])
        import fm2_weekly_v3 as v3
        try:
            rows, raw = v3.read_ledger(self.p('forecast-ledger.jsonl'))
            wrong = ledger_prefix(raw, last_done(self.P))
            if wrong:
                bad.append(wrong)
        except v3.Refused as ex:
            rows = []; bad.append('ledger: %s' % ex)
        return bad, rows

    def finish(self, status, quiet=False, **more):
        self.info.update(more); self.info['status'] = status
        t1 = datetime.datetime.now(UTC); self.info['finished'] = kst(t1); self.info['seconds'] = round(time.time() - self.clock0)
        code = {'done': 0, 'already_done': 0, 'refused': 2, 'failed': 1, 'person': 3}[status]
        if status != 'already_done' and not quiet:      # a run that had nothing to do, or met another run, leaves no file behind
            runs = self.p('scripts', 'runs'); os.makedirs(runs, exist_ok=True)
            tag = self.info['asof'] if status == 'done' else '%s_%s' % (status, self.stamp)
            base = os.path.join(runs, 'weekly_%s' % tag)
            if os.path.exists(base + '.log.txt'):
                base += '_rerun-' + self.stamp
            self.log.append('\nstatus %s, finished %s' % (status, kst(t1)))
            with open(base + '.log.txt', 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.log) + '\n')
            self.info['log'] = os.path.relpath(base + '.log.txt', self.P)
            if status == 'done':
                self.record(base)
            with open(os.path.join(runs, 'RUNLOG.jsonl'), 'a', encoding='utf-8') as f:
                f.write(json.dumps({k: self.info.get(k) for k in ('started', 'started_utc', 'finished', 'seconds', 'status', 'asof', 'reason',
                                                                  'attention', 'new_forecasts', 'new_scores', 'ledger_lines',
                                                                  'ledger_sha256', 'ledger_bytes', 'kept_inputs', 'log', 'steps')},
                                   ensure_ascii=False) + '\n')
        self.unlock()
        print('RESULT ' + json.dumps({k: v for k, v in self.info.items() if not k.startswith('_')}, ensure_ascii=False))
        return code

    def record(self, base):
        """The hash file and the summary of a finished run."""
        rel = lambda f: os.path.relpath(f, self.P)
        fixed = sorted(glob.glob(os.path.join(self.info['_kept'], '**', '*'), recursive=True))
        fixed = [f for f in fixed if os.path.isfile(f)] + [self.info['_shadow']] + self.info['_issued']
        if self.info.get('_fm2_out'):
            fixed.append(self.info['_fm2_out'])
        lines = ['# files of the weekly run asof %s, written %s by fm_weekly_run.py' % (self.info['asof'], self.info['finished']),
                 '# check from the project folder: sha256sum -c %s' % rel(base + '.sha256')]
        lines += ['%s  %s' % (sha(f), rel(f)) for f in fixed + [base + '.log.txt']]
        for f in ('forecast-ledger.jsonl', 'layer3/LOG.jsonl', 'layer3/REGISTRY.json', 'layer3/REJECTED.md'):
            if os.path.exists(self.p(f)):
                lines.append('# grows: %s  %s (%d bytes at the end of this run)' % (sha(self.p(f)), f, os.path.getsize(self.p(f))))
        with open(base + '.sha256', 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines) + '\n')
        self.info['hashes'] = rel(base + '.sha256'); self.info['summary'] = rel(base + '.summary.json')
        with open(base + '.summary.json', 'w', encoding='utf-8') as f:
            json.dump({k: v for k, v in self.info.items() if not k.startswith('_')}, f, ensure_ascii=False, indent=1)

    def run(self):
        # 0. one run at a time; fixed files, books, ledger
        held = self.lock()
        if held:
            return self.finish('refused', quiet=True, reason='another run is going (%s)' % held)
        bad, rows = self.preflight()
        if bad:
            return self.finish('person', reason='the fixed files, the books or the ledger are not as recorded', attention=bad)
        reg = json.load(open(self.p('layer3', 'REGISTRY.json'), encoding='utf-8'))
        # 1. a finished run of this closed window: nothing can be new
        was = self.done_in_window(rows, reg)
        if was:
            return self.finish('already_done', asof=was, reason='the run of %s was finished in this closed window; nothing was fetched' % was)
        # 2. fetch
        stems = sorted({v for c in reg['challengers'] if c['status'] == 'shadow' for v in c['extras'].values()})
        kept = self.kept_weeks()
        kept = kept[:PREV_WEEKS] + kept[PREV_WEEKS:][-1:]                # and the oldest one: losses are counted from the start
        W = os.path.join(self.work, 'W')
        if os.path.exists(W):
            shutil.rmtree(W)
        os.makedirs(W)
        args = [os.path.join(HERE, 'fetch_weekly_v2.py'), W] + (['--prev'] + kept if kept else []) + (['--extra'] + stems if stems else [])
        rc, out = self.sh('fetch', args, need=NEED['fetch'], cap=FETCH_LIMIT)
        if rc in (124, 125):
            return self.finish('failed', reason='fetch: %s' % ('not started, no time left' if rc == 125 else 'stopped after %d seconds' % FETCH_LIMIT))
        mp = os.path.join(W, 'MANIFEST.json')
        man = json.load(open(mp)) if os.path.exists(mp) else None
        if rc != 0 or not man or not man.get('usable'):
            if man:
                os.makedirs(self.p('scripts', 'runs'), exist_ok=True)
                shutil.copyfile(mp, self.p('scripts', 'runs', 'weekly_refused_%s.MANIFEST.json' % self.stamp))
            why = ', '.join(man['refused']) if man and man.get('refused') else 'no manifest (exit %d)' % rc
            if man:
                lost = {k: d.get('worst_missing_days') or d['missing_days'] for k, d in man.get('history', {}).items()
                        if d.get('worst_missing') and not k.startswith('extra/')}
                more = [('failed', man.get('failed')), ('US close not filled in', man.get('us_unfilled_days')),
                        ('US files differ', man.get('us_days_differ')), ('lost past days', lost),
                        ('newest US bar', man.get('us_last_bar')), ('safe_asof', man.get('safe_asof_unchecked'))]
                why += ' (%s)' % '; '.join('%s %s' % (a, json.dumps(b, ensure_ascii=False)) for a, b in more if b)
            return self.finish('refused', reason='fetch: ' + why[:600])
        asof = man['safe_asof']; self.info['asof'] = asof; self.info['fetched_at'] = man['fetched_at']
        hist = {k: {a: d[a] for a in ('missing', 'added', 'changed', 'max_rel_change', 'fetches', 'worst_missing', 'worst_prev')}
                for k, d in man.get('history', {}).items()}
        # 3. anything left to do?
        top = max([r['start_day'] for r in rows if r['type'] == 'forecast'] or [''])
        if self.complete(rows, reg, asof):
            return self.finish('already_done', reason='the ledger and the shadow run of %s are complete' % asof)
        if asof < top:
            return self.finish('refused', reason='the fetched safe_asof %s is earlier than the newest start day in the ledger (%s)' % (asof, top))
        day = lambda t: datetime.date(*map(int, t.split('-')))
        gap = (day(asof) - day(top)).days if top else 0
        # 4. keep the inputs before anything is written
        dest = self.p('scripts', 'inputs', 'weekly', asof)
        if os.path.exists(dest):
            dest += '_rerun-' + self.stamp
        want = {'MANIFEST.json': sha(mp)}
        want.update({k: f['sha256'] for k, f in man['files'].items()})
        mx = os.path.join(W, 'MANIFEST_EXTRA.json')
        if os.path.exists(mx):
            want['MANIFEST_EXTRA.json'] = sha(mx)
            want.update({k: f['sha256'] for k, f in json.load(open(mx))['files'].items()})
        wrong = self.keep(W, dest, want)
        if wrong:
            return self.finish('failed', reason='the kept copy of the inputs could not be read back: %s' % ', '.join(wrong[:5]))
        self.info['kept_inputs'] = os.path.relpath(dest, self.P); self.info['_kept'] = dest
        # 5. the ledger
        cache = os.path.join(self.work, 'cache_fm2'); chc = os.path.join(self.work, 'ch_cache')
        before = set(glob.glob(self.p('scripts', 'runs', 'fm2_weekly_%s*.json' % asof)))
        rc, out = self.sh('fm2_weekly_v3', [os.path.join(HERE, 'fm2_weekly_v3.py'), dest, cache, self.p('forecast-ledger.jsonl'),
                                            self.p('scripts', 'runs'), '--jobs', str(self.jobs)], need=NEED['fm2_weekly_v3'])
        if rc == 125:
            return self.finish('failed', reason='no time left for fm2_weekly_v3.py (nothing was written; run again)')
        res = [l for l in out.splitlines() if l.startswith('RESULT ')]
        r2 = json.loads(res[-1][7:]) if res else {}
        if rc == 2:
            return self.finish('refused', reason='fm2_weekly_v3: ' + r2.get('reason', 'refused'))
        if rc != 0 or not r2:
            person = 'a person must look' in out
            return self.finish('person' if person else 'failed', reason='fm2_weekly_v3 stopped (exit %d): %s' % (rc, (out.strip().splitlines() or [''])[-1][:300]),
                               attention=[out.strip().splitlines()[-1][:300]] if person else [])
        new_out = sorted(set(glob.glob(self.p('scripts', 'runs', 'fm2_weekly_%s*.json' % asof))) - before)
        self.info.update({k: r2[k] for k in ('new_forecasts', 'new_scores', 'ledger_lines', 'ledger_sha256', 'ledger_bytes')})
        self.info['_fm2_out'] = new_out[-1] if new_out else None
        self.info['fm2_result'] = os.path.relpath(new_out[-1], self.P) if new_out else None
        # 6. the shadow books
        outp = self.p('layer3', 'runs', 'shadow_%s.json' % asof)
        if os.path.exists(outp):
            outp = self.p('layer3', 'runs', 'shadow_%s_rerun-%s.json' % (asof, self.stamp))
        npz0 = set(glob.glob(self.p('layer3', 'challengers', '*.issued', '*.npz')))
        rc, out = self.sh('fm3_run', [os.path.join(HERE, 'fm3_weekly.py'), 'run', self.p('layer3'), os.path.join(dest, 'pool'),
                                      os.path.join(dest, 'idx'), os.path.join(dest, 'extra'), asof, cache, chc, outp, '--jobs', str(self.jobs)],
                          need=NEED['fm3_run'])
        if rc == 125:                                   # not started, so that it is not cut off while it saves the books
            return self.finish('failed', reason='no time left for the shadow run (the ledger lines of %s are written; run again and it goes on from there)' % asof)
        if rc != 0 or not os.path.exists(outp):
            tail = (out.strip().splitlines() or [''])[-1][:400]
            person = 'books stopped' in out or 'books refused' in out or rc == 124     # stopped while it may have been saving
            return self.finish('person' if person else 'failed', reason='fm3_weekly run stopped (exit %d): %s' % (rc, tail),
                               attention=['layer-3 books: %s (layer3/README.md says what to do; this script does not rebuild)' % tail] if person else [])
        rc, out = self.sh('verify', [os.path.join(HERE, 'fm3_weekly.py'), 'verify', self.p('layer3')], floor=45)
        if rc != 0 or 'books OK' not in out:
            return self.finish('person', reason='layer-3 books: verify did not pass after the run',
                               attention=[(out.strip().splitlines() or [''])[-1][:400]])
        # 7. what the run says
        sh3 = json.load(open(outp, encoding='utf-8'))
        att = [l for l in sh3.get('report', []) if any(w in l for w in ATTENTION_WORDS)]
        att += ['held judgement: %s' % json.dumps(x, ensure_ascii=False) for x in sh3.get('held', [])]
        att += ['awaiting an independent judge and a decision card: %s' % json.dumps(x) for x in sh3.get('awaiting_judge', [])]
        att += ['challenger %s was not scored: %s' % kv for kv in sh3.get('skipped', {}).items()]
        if sh3.get('next_menu'):
            att.append('a menu challenger can be registered: %s (layer3/README.md step 4; not done by this script)' % sh3['next_menu'])
        att += r2.get('warnings', [])
        if gap > GAP_DAYS:
            att.append('no forecast was written between %s and %s (%d days): at least one weekly run is missing' % (top, asof, gap))
        att += ['past days of %s differ from the kept file of the last run: %s' % (k, json.dumps(d)) for k, d in hist.items()
                if d['missing'] or d['added']]
        if man['extra']['failed'] or man['extra']['rejected']:
            att.append('extra series not usable: failed %s, rejected %s' % (man['extra']['failed'], man['extra']['rejected']))
        holes = {k: [d for d in v if d > top] for k, v in man.get('non_us_null_days', {}).items()}
        if any(holes.values()):
            att.append('bars without a close in files that are not US-listed, taken as market holidays: %s'
                       % json.dumps({k: v for k, v in holes.items() if v}))
        if time.time() - self.clock0 > SLOW_SECONDS:
            att.append('the run took %d of the %d seconds it may take: the time limit needs a look' % (time.time() - self.clock0, TOTAL_LIMIT))
        self.info.update({'shadow_result': os.path.relpath(outp, self.P), '_shadow': outp,
                          '_issued': sorted(set(glob.glob(self.p('layer3', 'challengers', '*.issued', '*.npz'))) - npz0),
                          'fm3': {k: sh3.get(k) for k in ('report', 'held', 'awaiting_judge', 'skipped', 'events', 'next_menu')},
                          'history_changes': hist, 'non_us_null_days': man.get('non_us_null_days', {}),
                          'attention': att})
        self.info['issued'] = [os.path.relpath(f, self.P) for f in self.info['_issued']]
        return self.finish('done')


def cmd_check(P):
    P = os.path.abspath(P)
    lists = ALL_LISTS + sorted(os.path.relpath(f, P) for f in glob.glob(os.path.join(P, 'scripts', 'runs', 'weekly_*.sha256')))
    bad = [b for n in lists for b in check_list(P, n)] + pinned_lists(P)
    r = subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'fm3_weekly.py'), 'verify', os.path.join(P, 'layer3')],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0 or 'books OK' not in r.stdout:
        bad.append('layer-3 books: verify did not pass (%s)' % (r.stdout.strip().splitlines() or ['no output'])[-1][:300])
    import fm2_weekly_v3 as v3
    info = {'lists': lists, 'books': (r.stdout.strip().splitlines() or [''])[-1][:200]}
    try:
        rows, raw = v3.read_ledger(os.path.join(P, 'forecast-ledger.jsonl'))
        wrong = ledger_prefix(raw, last_done(P))
        if wrong:
            bad.append(wrong)
        late, top = v3.out_of_order(rows)
        info['ledger'] = {'lines': len(rows), 'bytes': len(raw), 'sha256': v3.sha_bytes(raw), 'newest_start_day': top, 'out_of_order': len(late),
                          'score_lines': len([x for x in rows if x['type'] == 'score'])}
    except v3.Refused as ex:
        bad.append('ledger: %s' % ex)
    runs = runlog(P)
    if runs:
        info['last_run'] = runs[-1]; info['last_done'] = last_done(P)
    info['status'] = 'person' if bad else 'ok'; info['attention'] = bad
    print('RESULT ' + json.dumps(info, ensure_ascii=False))
    return 3 if bad else 0


def mirror_set(P):
    out = {}
    for pat in MIRROR:
        for f in glob.glob(os.path.join(P, pat), recursive=True):
            if os.path.isfile(f) and '__pycache__' not in f and not f.endswith('.tmp'):
                out[os.path.relpath(f, P).replace(os.sep, '/')] = f
    return out


def mirror_state(P):
    p = os.path.join(P, STATE)
    st = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'copied': {}}
    st.setdefault('recorded_at', {})                  # path -> UTC time at which mirror-ack recorded the copy
    return st


def cmd_mirror(P, device_root):
    """What has to be copied: the kept files whose copy is not recorded, or is recorded with another hash."""
    P = os.path.abspath(P); st = mirror_state(P)['copied']
    root = device_root.rstrip('\\/')
    todo = []
    for rel, f in sorted(mirror_set(P).items()):
        h = sha(f)
        if st.get(rel) != h:
            todo.append({'path': rel, 'sha256': h, 'bytes': os.path.getsize(f), 'known': rel in st,
                         'stagedPath': f, 'devicePath': root + '\\' + rel.replace('/', '\\')})
    info = {'status': 'upload' if todo else 'in_sync', 'files': len(todo), 'bytes': sum(x['bytes'] for x in todo),
            'stage_first': [x['devicePath'] for x in todo if x['known']],
            'commit': [{'stagedPath': x['stagedPath'], 'devicePath': x['devicePath'], 'known': x['known']} for x in todo]}
    if todo:
        time.sleep(MOUNT_WAIT)
    print('RESULT ' + json.dumps(info, ensure_ascii=False))
    return 0


def cmd_mirror_ack(P, staged_root, device_root, pending_dir=None):
    """Records which kept files the copy now has, from the copy read back into <staged_root> (same relative paths),
    and writes the commit list: the files recorded by this call and those recorded in the PENDING_DAYS days before
    (a list that did not reach the company PC is made up for by the next one; a file already committed is no change)."""
    P = os.path.abspath(P); state = mirror_state(P); st = state['copied']; at = state['recorded_at']
    now_utc = datetime.datetime.now(UTC); iso = lambda t: t.strftime('%Y-%m-%dT%H:%M:%SZ')
    acked = []; missing = []
    for rel, f in sorted(mirror_set(P).items()):
        h = sha(f)
        if st.get(rel) == h:
            continue
        g = os.path.join(staged_root, rel)
        if os.path.exists(g) and sha(g) == h:
            st[rel] = h; at[rel] = iso(now_utc); acked.append(rel)
        else:
            missing.append(rel)
    info = {'status': 'in_sync' if not missing else 'upload', 'recorded': len(acked), 'not_copied_yet': missing}
    if acked:
        tmp = os.path.join(P, STATE + '.tmp')
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=0, sort_keys=True)
        os.replace(tmp, os.path.join(P, STATE))
        last = last_done(P) or {}
        now = now_utc + datetime.timedelta(hours=9)
        since = iso(now_utc - datetime.timedelta(days=PENDING_DAYS))
        listed = sorted(r for r, t in at.items() if t >= since and r in st)
        name = 'forecast-model-%s-weekly-%s.txt' % (now.strftime('%m%d'), now.strftime('%H%M'))
        pdir = pending_dir or os.path.join(os.path.dirname(P), 'pc-stage-1110-forecast')
        os.makedirs(pdir, exist_ok=True)
        text = '\n'.join(['docs(claude): forecast-fm2-1110 주간 실행 사본 %d개(이번 %d개) — 마지막 실행 asof %s(%s), 원장 %s줄'
                          % (len(listed), len(acked), last.get('asof'), last.get('finished'), last.get('ledger_lines'))]
                         + [COPY_PREFIX + r for r in listed]) + '\n'
        with open(os.path.join(pdir, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        repo_docs = device_root.rstrip('\\/').rsplit('\\', 1)[0]
        info['pending'] = {'stagedPath': os.path.join(pdir, name), 'devicePath': repo_docs + '\\_pending\\' + name, 'lines': len(listed) + 1}
        time.sleep(MOUNT_WAIT)
    print('RESULT ' + json.dumps(info, ensure_ascii=False))
    return 0


def main():
    a = sys.argv[1:]
    if a and a[0] == 'run':
        jobs = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 1
        r = Run(a[1], a[2], jobs)
        import signal
        signal.signal(signal.SIGTERM, lambda *x: sys.exit(143))     # stopped from outside: the lock is given back below
        try:
            code = r.run()
        except Exception as ex:                         # a fault of this script: say so in the same form
            import traceback
            r.log.append(traceback.format_exc())
            code = r.finish('failed', reason='fm_weekly_run.py stopped: %s: %s' % (type(ex).__name__, ex))
        finally:
            r.unlock()
        sys.exit(code)
    if a and a[0] == 'check':
        sys.exit(cmd_check(a[1]))
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    if a and a[0] == 'mirror':
        sys.exit(cmd_mirror(a[1], opt('--device-root')))
    if a and a[0] == 'mirror-ack':
        sys.exit(cmd_mirror_ack(a[1], a[2], opt('--device-root'), opt('--pending-dir')))
    print(__doc__); sys.exit(1)


if __name__ == '__main__':
    main()
