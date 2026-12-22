"""종목 고르기 시합 주간 실행기 (v1.0, 2026-12-22). 순서만 돌린다 — 점수·채점·판정은 잠긴 도구 둘(pick_league.py·pick_league_data.py)이 하고, 주문·수량·정책·코어에 닿지 않는다.
한 회차 = status → start(자료 받기·대조·멈출 까닭 보기) → 새 작업자에게 한 번 묻기(이 파일 밖) → finish(기계 둘 → 대표 → settle → score) → 회사PC에 장부 올리기(밖) → ack. 알릴 것(attention)은 told를 돌릴 때까지 남는다.
명령마다 마지막 줄에 RESULT {...} 하나만 낸다. status 값:
 go 이번 주 회차를 넣을 때 · already 이미 넣음 · outside 넣는 창(금 16:30 ET ~ 월 09:30 ET)이 아님 · missed 창이 닫혔는데 그 주 회차가 없음 · ask 작업자에게 물을 때 · reask 답 모양이 틀려 한 번만 더 물을 때
 hold 살필 것이 있어 넣지 않음(다음 예약이 새로 받아 다시 봄) · retry 받기 실패(다음 예약이 다시) · person 사람이 봐야 함(잠금·장부·모델·휴장표·틀린 답 두 번) · done 넣음
자료 폴더 BASE = /mnt/project-files/pick-league. BASE/live = tools/(잠긴 파일 넷), pick-league-ledger.jsonl(정식 장부), state.json, accept.json(확인한 예외 [{kind: bad|jump|revised|check, s: 종목(check는 멈춘 글의 '예외 이름' 그대로), until: 기준일, why}] — 이 파일은 읽기만).
쓰는 법: status|start --history H --pc-ledger (파일|none)|finish --answer A --model-said M --try 1|2|ack --pc-ledger 파일|told  [--base BASE]"""
import argparse, datetime as dt, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from zoneinfo import ZoneInfo
NY = ZoneInfo('America/New_York'); BASE = '/mnt/project-files/pick-league'; WAIT = 8
LOCK = {'pick_league.py': 'd38ef537c7ccb4eb9ae84bb28784ee550125a59573db73a90e9056297e962882', 'pick_league_data.py': '744314582f6b6f8ee0b0097d583bb9f330cad1e88401d4bb65ac8556560cb875',
        'pick-league-prompt-claude_v1.md': 'd98000d41265cc812280bb213642f941725eee3984e29872b1f2d4173f2e8d19', 'pick-league-prereg-draft-2026-12-22.md': 'ae5fd201fabf5322686efdcd1cde10598b72a97641a411adb2c2a1572437e05a'}
ENTRANT, MODEL, EFFORT, PROMPT = 'claude_v1', 'Opus 5.6', 'high', 'pick-league-prompt-claude_v1.md'
FIRST = dt.date(2026, 12, 25)   # 첫 회차가 든 주의 금요일(그 주는 12/24 목요일 종가)
SHUT = {dt.date(2026, 12, 25), dt.date(2027, 1, 1), dt.date(2027, 3, 26), dt.date(2027, 6, 18), dt.date(2027, 12, 24), dt.date(2028, 4, 14)}; SHUT_END = 2028   # 금요일 휴장(NYSE 2026~2028 달력)
PCDIR = 'E:\\사업\\##금동한\\코덱스저장소\\docs\\claude'

class Stop(Exception):
    def __init__(self, status, reason, **k): self.info = dict(status=status, reason=reason, **k)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
def lines(p): return [json.loads(x) for x in open(p, encoding='utf-8') if x.strip()] if os.path.exists(p) else []
def write(p, text):
    with open(p + '.tmp', 'w', encoding='utf-8', newline='\n') as f: f.write(text)
    os.replace(p + '.tmp', p)
class Run:
    def __init__(self, base=BASE, now=None, tool=None, wait=WAIT):
        self.base, self.live = base, os.path.join(base, 'live'); self.now = (now or dt.datetime.now(dt.timezone.utc)).astimezone(NY); self.wait = wait
        self.tools = os.path.join(self.live, 'tools'); self.ledger = os.path.join(self.live, 'pick-league-ledger.jsonl'); self.sp = os.path.join(self.live, 'state.json'); self.tool = tool or self.run_tool
        bad = [f for f, h in LOCK.items() if not os.path.exists(os.path.join(self.tools, f)) or sha(os.path.join(self.tools, f)) != h]
        if bad: raise Stop('person', '잠긴 파일이 고정 때와 다름', files=bad)
        self.state = json.load(open(self.sp, encoding='utf-8')) if os.path.exists(self.sp) else {}
        a = os.path.join(self.live, 'accept.json'); self.accept = json.load(open(a, encoding='utf-8')) if os.path.exists(a) else []
        if os.path.exists(self.ledger) and self.tool('pick_league.py', 'verify', '--ledger', self.ledger)[0]: raise Stop('person', '장부 해시 사슬이 끊김')
        if len(lines(self.ledger)) < self.state.get('ledger_lines', 0): raise Stop('person', '장부 줄이 지난번보다 적음')
    def run_tool(self, name, *a):
        try: p = subprocess.run([sys.executable, '-I', '-B', os.path.join(self.tools, name), *a], capture_output=True, text=True, timeout=500)
        except subprocess.TimeoutExpired: return 124, '', '500초 안에 끝나지 않음'
        return p.returncode, p.stdout, (p.stderr.strip().splitlines() or [''])[-1]
    def save(self, **k): self.state.update(k); write(self.sp, json.dumps(self.state, ensure_ascii=False, indent=1, sort_keys=True))
    def basis(self):   # 가장 가까이 끝난 금요일(쉬면 목요일). 창 밖이면 멈춤(월요일이 쉬어도 월요일 09:30까지만)
        n = self.now; f = n.date() - dt.timedelta((n.weekday() - 4) % 7)
        if n < dt.datetime.combine(f, dt.time(16, 30), NY): f -= dt.timedelta(7)
        if f < FIRST: raise Stop('outside', '첫 회차 전')
        if f.year > SHUT_END: raise Stop('person', '휴장표가 %d년까지만 있음' % SHUT_END)
        b = (f - dt.timedelta(1) if f in SHUT else f).isoformat()
        if n >= dt.datetime.combine(f + dt.timedelta(3), dt.time(9, 30), NY): raise Stop('outside', '넣는 창이 아님') if self.issued(b) else Stop('missed', '마감(월 09:30 ET)이 지났는데 회차가 없음', basis=b)
        return b
    def tail(self): r = lines(self.ledger); return r[-1]['sha'] if r else 'START'
    def issued(self, b): return any(r['kind'] == 'issue' and not r['practice'] and r['basis'] == b and r.get('champion') for r in lines(self.ledger))
    def copy(self):   # 회사PC에 올릴 것. 이미 같으면 없음
        n = len(lines(self.ledger))
        if not n or self.state.get('copied_sha') == sha(self.ledger): return []
        k = self.now.astimezone(ZoneInfo('Asia/Seoul')); name = 'pick-league-ledger-%s.txt' % k.strftime('%m%d%H%M'); p = os.path.join(self.live, name)
        write(p, 'docs(claude): pick-league-1222 시합 장부 %d줄(끝 해시 %s)\ndocs/claude/pick-league-ledger.jsonl\n' % (n, self.tail()[:16])); time.sleep(self.wait)
        return [dict(stagedPath=self.ledger, devicePath=PCDIR + '\\pick-league-ledger.jsonl', known='copied_sha' in self.state), dict(stagedPath=p, devicePath=PCDIR + '\\_pending\\' + name, known=False)]
    def status(self):
        b = self.basis()
        return dict(status='already', basis=b, tail=self.tail(), attention=self.state.get('attention', []), copy=self.copy()) if self.issued(b) else dict(status='go', basis=b, first=not self.state.get('copied_sha'), tail=self.tail())
    def witness(self, pc):   # 회사PC 장부(밤마다 git에 남음)가 이 장부의 앞부분 그대로인가
        mine = open(self.ledger, 'rb').read() if os.path.exists(self.ledger) else b''
        if pc == 'none':
            if 'copied_sha' in self.state: raise Stop('person', '회사PC에 올렸던 장부가 없음')
        elif not mine.startswith(open(pc, 'rb').read().replace(b'\r\n', b'\n')): raise Stop('person', '회사PC 장부와 앞부분이 다름')
    def okay(self, kind, s, b): return any(x['kind'] == kind and x['s'] == s and b <= x['until'] for x in self.accept)
    def start(self, hist, pc):
        b = self.basis()
        if self.issued(b): return self.status()
        self.witness(pc); p = self.state.get('ready') or {}
        if p.get('basis') == b and p.get('wrong', 0) > 1: raise Stop('person', '틀린 모양의 답을 두 번 받아 이번 회차는 더 묻지 않음', basis=b)
        if p.get('basis') != b:   # 이미 받아 통과한 자료가 있으면 그대로 씀(같은 회차는 같은 자료)
            tmp = tempfile.mkdtemp(prefix='plw-'); d = os.path.join(tmp, 'd'); prev = self.state.get('last_data')
            c, out, err = self.tool('pick_league_data.py', 'collect', '--out', d, '--ledger', self.ledger, *(['--prev', os.path.join(self.base, prev)] if prev else []))
            if c: raise Stop('retry', '자료 받기 실패: ' + err[-160:], basis=b)
            info = json.load(open(os.path.join(d, 'collect.json'), encoding='utf-8')); k = 0
            while os.path.exists(os.path.join(self.base, b + ('-r%d' % k if k else ''))): k += 1
            name = b + ('-r%d' % k if k else ''); shutil.copytree(d, os.path.join(self.base, name)); shutil.rmtree(tmp); time.sleep(self.wait); data = os.path.join(self.base, name)
            if info['basis'] != b: raise Stop('hold', '받은 종가의 날짜가 %s, 있어야 할 날짜는 %s' % (info['basis'], b), basis=b, data=name)
            c, out, err = self.tool('pick_league_data.py', 'check', '--data', data, '--history', hist)
            if c: raise Stop('retry', '가격 대조 실패: ' + err[-160:], basis=b, data=name)
            g = json.loads(out); write(os.path.join(data, 'check.json'), json.dumps(g, ensure_ascii=False, indent=1)); why, used = [], []
            if g['verdict'] != 'OK':   # 예외는 확인한 어긋남 그대로일 때만. 다른 종목이 더 어긋나면 다시 멈춤
                key = ' '.join([g['verdict']] + sorted(x.split()[0] for x in g['bad']) + ['칸%d' % g['over']]); said = '회사 가격 기록과 대조 %s(견준 종목 %d, 어긋난 종목 %s, 낡은 기록 %s, 예외 이름 "%s")' % (g['verdict'], g['symbols'], g['bad'], g['stale'], key)
                (used if self.okay('check', key, b) else why).append(said)
            for kind, word in (('bad', '못 받음'), ('jump', '하루 40% 넘게 움직임'), ('revised', '지난번과 값이 다름')):
                for x in info[kind]: s = x.split()[0]; used.append('%s %s' % (s, word)) if self.okay(kind, s, b) else why.append('%s: %s' % (word, x))
            if why: raise Stop('hold', ' / '.join(why), basis=b, data=name)
            p = dict(basis=b, data=name, at=self.now.isoformat(timespec='seconds'), accepted=used, no_news=len(info['no_news']), titles=info['titles'], added=info['added'], dropped=info['dropped'], not_ndx=info['not_ndx'], checked=[g['symbols'], g['days'], g['over']]); self.save(ready=p)
        w = os.path.join(tempfile.mkdtemp(prefix='plask-')); shutil.copy(os.path.join(self.tools, PROMPT), w); shutil.copy(os.path.join(self.base, p['data'], 'bundle.txt'), w)
        p['answer'] = os.path.join(w, 'answer.json'); self.save(ready=p)
        ask = '%s 를 읽고 그대로 따른다. 자료 파일은 %s 하나다(길면 나눠서 끝까지 읽는다). 답 JSON은 %s 에 쓴다. 이 두 파일 밖의 파일·웹·메모리는 보지 않는다. 하위 작업자를 부르지 않는다. 다 쓰면 첫 줄에 지금 당신의 모델 이름만, 둘째 줄에 종목 수만 답한다.' % (os.path.join(w, PROMPT), os.path.join(w, 'bundle.txt'), p['answer'])
        return dict(status='ask', basis=b, data=p['data'], answer=p['answer'], accepted=p['accepted'], checked=p['checked'], ask=ask)
    def finish(self, answer, said, nth):
        b = self.basis(); p = self.state.get('ready') or {}
        if self.issued(b): return self.status()
        if p.get('basis') != b: raise Stop('person', 'start가 통과한 자료가 없음', basis=b)
        if answer != p.get('answer'): raise Stop('person', '답 경로가 이번에 준 곳이 아님', basis=b)
        if not os.path.exists(answer): raise Stop('reask' if nth == 1 else 'retry', '작업자가 답 파일을 쓰지 않음', basis=b)
        if not re.search(r'opus[ -]5[.-]6(?!\.?\d)', said, re.I): raise Stop('person', '작업자 모델이 %s가 아니라 %s' % (MODEL, said[:40]), basis=b)
        data = os.path.join(self.base, p['data']); seen_by = os.path.join(os.path.dirname(answer), 'bundle.txt')
        if not os.path.exists(seen_by) or sha(seen_by) != sha(os.path.join(data, 'bundle.txt')): raise Stop('person', '작업자가 본 묶음이 이번 회차 자료가 아님', basis=b)
        before = self.tail(); short = ['--short-week'] if dt.date.fromisoformat(b).weekday() == 3 else []; t = os.path.join(tempfile.mkdtemp(prefix='plfin-'), 'l.jsonl')
        if os.path.exists(self.ledger): shutil.copy(self.ledger, t)
        def again(why):   # 틀린 모양의 답은 한 회차에 두 번까지(규칙 2-1절)
            p['wrong'] = p.get('wrong', 0) + 1; self.save(ready=p); shutil.move(answer, os.path.join(data, 'wrong%d-%s.json' % (p['wrong'], ENTRANT))); return Stop('person' if p['wrong'] > 1 else 'reask' if nth == 1 else 'retry', '답을 받을 수 없음: ' + why[-160:], basis=b)
        try: n = json.load(open(answer, encoding='utf-8')); n['scores'].items()
        except Exception as e: raise again('JSON ' + str(e))
        for m in ('base_mom', 'base_attn'):
            if any(r['kind'] == 'issue' and not r['practice'] and r['basis'] == b and r['entrant'] == m for r in lines(t)): continue
            c, out, err = self.tool('pick_league.py', 'issue', '--data', data, '--ledger', t, '--entrant', m, *short)
            if c: raise Stop('person', '기계 선수 넣기 거부: ' + err[-160:], basis=b)
        c, out, err = self.tool('pick_league.py', 'issue', '--data', data, '--ledger', t, '--entrant', ENTRANT, '--scores', answer, '--model', MODEL, '--effort', EFFORT, '--prompt', os.path.join(self.tools, PROMPT), '--champion', *short)
        if c: raise again(err) if err.split(' ')[0] in ('PARTIAL_SCORES', 'UNKNOWN_SYMBOLS', 'BAD_SCORE') else Stop('person', '대표 넣기 거부: ' + err[-160:], basis=b)
        shutil.copy(answer, os.path.join(data, 'answer-%s.json' % ENTRANT)); look = ['명단에 있으나 finviz 지수 칸에 없음: ' + ' '.join(map(str, p['not_ndx']))] if p.get('not_ndx') else []
        c, out, err = self.tool('pick_league.py', 'settle', '--data', data, '--ledger', t); ended = len([x for x in out.splitlines() if x.strip()]) if not c else sum(r['kind'] == 'result' for r in lines(t)) - sum(r['kind'] == 'result' for r in lines(self.ledger))
        if c: look.append('끝난 회차를 적지 못함: ' + err[-200:])
        c, out, err = self.tool('pick_league.py', 'score', '--ledger', t)
        if c: raise Stop('person', '채점 실패: ' + err[-160:], basis=b)
        L = json.loads(out)['real']['LINE']; seen = self.state.get('look', 0)
        if self.tail() != before: raise Stop('person', '넣는 동안 장부가 바뀜', basis=b)
        if L.get('look', 0) > seen:
            h = (L['history'] or [{}])[-1]; look.append('판정 때가 됨: 끝난 회차 %d, 채점기 판정 %s' % (L['look'], h.get('act') if h.get('look') == L['look'] else '없음(도전자 만들기에만 씀)'))
        look += ['대표를 바꿀 도전자: ' + k for k, v in L['duels'].items() if v['verdict'] == 'swap'] + (['스윙 합격 조건을 채움'] if L.get('swing_pass') and L.get('look', 0) > seen else [])
        miss = L['skipped'] + L['late'] + L['void']
        if miss > self.state.get('miss', 0): look.append('놓친 회차가 늘어남: 건너뜀 %d · 늦음 %d · 무효 %d' % (L['skipped'], L['late'], L['void']))
        look = [x for x in self.state.get('attention', []) if x not in look] + look
        write(self.ledger, open(t, encoding='utf-8').read()); self.save(ledger_lines=len(lines(t)), look=L.get('look', 0), miss=miss, attention=look, last_data=p['data'], ready=None)
        s = json.load(open(answer, encoding='utf-8'))['scores']
        return dict(status='done', basis=b, entrant=ENTRANT, n=len(s), big=sum(abs(v) >= 3 for v in s.values()), tries=p.get('wrong', 0) + 1, ended_now=ended, rounds=L['rounds'], done=L['done'], late=L['late'], void=L['void'], skipped=L['skipped'], ledger_lines=len(lines(self.ledger)), tail_before=before, tail=self.tail(), accepted=p['accepted'], attention=look, copy=self.copy())
    def ack(self, pc):
        for i in range(3):   # 다시 받은 사본이 잠깐 옛것으로 보일 수 있어 세 번까지 봄
            same = os.path.exists(pc) and open(pc, 'rb').read().replace(b'\r\n', b'\n') == open(self.ledger, 'rb').read()
            if same: break
            if i < 2: time.sleep(self.wait)
        if same: self.save(copied_sha=sha(self.ledger), copied_lines=len(lines(self.ledger)))
        return dict(status='copied' if same else 'copy_wait', tail=self.tail())
    def told(self): n = len(self.state.get('attention', [])); self.save(attention=[]); return dict(status='told', cleared=n)
def main():
    a = argparse.ArgumentParser(); a.add_argument('cmd', choices=('status', 'start', 'finish', 'ack', 'told')); a.add_argument('--base', default=BASE)
    for k in ('history', 'pc-ledger', 'answer', 'model-said'): a.add_argument('--' + k)
    a.add_argument('--try', type=int, choices=(1, 2), default=1, dest='nth'); z = a.parse_args()
    try:
        r = Run(z.base); r = r.status() if z.cmd == 'status' else r.start(z.history, z.pc_ledger) if z.cmd == 'start' else r.finish(z.answer, z.model_said, z.nth) if z.cmd == 'finish' else r.told() if z.cmd == 'told' else r.ack(z.pc_ledger)
    except Stop as e: r = e.info
    except Exception as e: r = dict(status='person', reason='실행기 오류 %s: %s' % (type(e).__name__, str(e)[-200:]))
    print('RESULT ' + json.dumps(r, ensure_ascii=False))
if __name__ == '__main__': main()
