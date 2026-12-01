import json,glob,os,re,sys,datetime as dt
K=dt.timezone(dt.timedelta(hours=9))
mode,tdir=sys.argv[1],sys.argv[2]
T={}
for f in glob.glob(tdir+'/*.json'):
    d=json.load(open(f,encoding='utf-8')); T[f.replace('\\','/').split('/')[-1][:-5]]=d.get('data',d)
def iso(s):
    try: return dt.datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(K) if s else None
    except (ValueError,AttributeError,TypeError): return None
def nm(k): return T[k].get('plain') or T[k].get('title') or k
if mode=='docs':
    S=set()
    for k,t in T.items():
        if t.get('status')!='done':
            m=re.search(r'docs/claude/([^\s()]+)',t.get('doc') or '')
            if m: S.add(m.group(1))
    print(' '.join(sorted(S))); sys.exit()
I=json.load(open(sys.argv[3],encoding='utf-8'))
TODAY=dt.date.fromisoformat(I['today']); NOW=dt.datetime.combine(TODAY,dt.time(12,0),K)
F=[]
# R1 예약 작업 vs 저장소 예약 장부 (v1.2 board-ledger-1201: 관제판 schedules 대신 scheduled-prompts/README.md 표 + room-migrated.json)
VER=re.compile(r'v\d+(?:\.\d+)*')
C=I.get('complete',{}); N=[]; skipO=0
def ledger():
    L={}; mig=set()
    rp,mp=I.get('readme_path'),I.get('migrated_path')
    if not rp: return None,None
    try:
        for l in open(rp,encoding='utf-8'):
            if not l.startswith('| `'): continue
            c=[x.strip() for x in l.split('|')]
            if len(c)<4 or c[2].startswith('(이전판') or '형식 표본' in c[2]: continue  # 이전판·형식 표본 행은 장부 밖
            for tid in re.findall(r'trig_[A-Za-z0-9]+',c[3]): L.setdefault(tid,c[2])
    except (OSError,UnicodeDecodeError): return None,None
    if mp:
        try:
            for t in json.load(open(mp,encoding='utf-8')).get('tasks') or []:
                if t.get('trigger_id'): mig.add(t['trigger_id']); L.setdefault(t['trigger_id'],t.get('name') or '')
        except (OSError,ValueError,AttributeError): N.append('R1 일부 미점검(room-migrated.json 읽기 실패 — 이관 예약은 README 표로만 대조)')
    return L,mig
LG,MIG=ledger()
if C.get('trig') is False or LG is None:
    N.append('R1 미점검(예약 작업 목록 또는 저장소 예약 장부를 끝까지 읽지 못함)')
else:
    ids={tr['id'] for tr in I['trig']}
    for tr in I['trig']:
        if not (tr.get('enabled') and tr.get('recurring')):
            skipO+=1; continue
        nm_=LG.get(tr['id'])
        if nm_ is None:
            F.append(('R1',f"{tr['id']} 저장소 예약 장부(README 표·room-migrated.json)에 없는 반복 예약: {tr['name']}")); continue
        if tr['id'] in MIG: continue
        a=VER.search(tr.get('head') or ''); b=VER.search(nm_)
        if a and b and a.group()!=b.group(): F.append(('R1',f"{tr['id']} 지시문 {a.group()} ≠ README 표 {b.group()}: {tr['name']}"))
    for tid,nm_ in LG.items():
        if tid not in ids: F.append(('R1',f"{tid} README 표·room-migrated.json의 예약이 목록에 없음: {nm_[:40]}"))
# R2 일을 했는데 관제판 작업이 그대로 (v1.2: 문서 수정 시각 대신, 작업 갱신 날(KST) 다음 날 이후 커밋 중 작업 id를 적은 것)
GL=I.get('gitlog')
if GL is None and I.get('commitlog_dir'):
    # 23:30 문서 자동 커밋 기록(workspace/outputs/docs-commit/<YYYY-MM-DD>.log)의 'PLAN <목록 파일>: "<커밋 메시지>"' 줄 중
    # 같은 목록 파일의 'OK <목록 파일> -> <커밋>' 줄이 뒤따른 것만(실패·STOP·SKIP은 커밋이 아님). 날짜는 파일 이름(KST)
    try:
        GL=[]; nlog=0
        for f in sorted(glob.glob(str(I['commitlog_dir']).rstrip('/')+'/*.log')):
            dd=os.path.basename(f)[:10]
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',dd): continue
            nlog+=1; pend={}
            for l in open(f,encoding='utf-8',errors='replace'):
                m=re.match(r'PLAN\s+(\S+?):\s*(.*)$',l)
                if m: pend[m.group(1)]=m.group(1)+': '+m.group(2).strip(); continue
                m=re.match(r'OK\s+(\S+)\s+->',l)
                if m and m.group(1) in pend: GL.append([dd+'T23:30:00+09:00',pend.pop(m.group(1))])
        if nlog==0 or not GL: GL=None  # 기록이 하나도 없거나 성공 커밋이 0건이면 읽기 실패로 본다
    except (OSError,TypeError): GL=None
for k,t in T.items():
    if t.get('status')=='done': continue
    m=re.search(r'docs/claude/([^\s()]+)',t.get('doc') or '')
    if m and m.group(1) not in I['mtimes'] and C.get('docs') is not False: F.append(('R2',f"{k} {nm(k)}: 문서를 찾지 못함 {m.group(1)} (확인 필요)"))
    if not isinstance(GL,list): continue
    u=iso(t.get('updatedAt'))
    if not u: continue
    pat=re.compile(r'(?<![A-Za-z0-9_-])'+re.escape(k)+r'(?![A-Za-z0-9_])')
    longer=[re.compile(r'(?<![A-Za-z0-9_-])'+re.escape(k2)+r'(?![A-Za-z0-9_])') for k2 in T if k2!=k and k2.startswith(k+'-')]
    def has(s):
        for q in longer: s=q.sub(' ',s)  # 더 긴 다른 작업 id(예 k-2)는 이 작업 언급이 아님
        return pat.search(s)
    hits=[(iso(d),s) for d,s in GL if isinstance(s,str) and has(s) and iso(d) and iso(d).date()>u.date()]  # 23:30 자동 커밋이 같은 날 일을 묶으므로 날짜(KST)로 비교
    if hits:
        d0,s0=max(hits,key=lambda x:x[0])
        F.append(('R2',f"{k} {nm(k)}: 작업 갱신 {u:%m/%d %H:%M} 뒤 이 작업 id를 적은 커밋 {len(hits)}건(최근 {d0:%m/%d} {s0.split(':')[0][:50]})"))
if not isinstance(GL,list): N.append('R2 커밋 대조 미점검(문서 자동 커밋 기록 읽기 실패 — 문서 없음 줄만 봄)')
# 상태 계산(관제판 화면과 같은 규칙)
def met(t):
    r=t.get('resume') or {}
    if r.get('type')=='date' and r.get('date'): return TODAY>=dt.date.fromisoformat(r['date'])
    if r.get('type')=='after' and r.get('after'): return all(T.get(i,{}).get('status')=='done' for i in r['after'])
    return False
def eff(t): return 'ready' if t.get('status')=='waiting' and met(t) else t.get('status')
def act(t):
    e=eff(t); r=t.get('resume') or {}
    return e in('ready','active','decision','blocked') or (e=='planned' and t.get('priority') is not None and not (r.get('type') and r['type']!='manual'))
# R4 재개 조건·마감
for k,t in T.items():
    s=t.get('status'); r=t.get('resume') or {}
    if s=='waiting':
        if not r.get('type'): F.append(('R4',f"{k} {nm(k)}: 기다리는 중인데 재개 조건 없음"))
        elif r['type']=='date' and r.get('date') and (TODAY-dt.date.fromisoformat(r['date'])).days>=3: F.append(('R4',f"{k} {nm(k)}: 재개일 {r['date']} 3일 이상 지났는데 아직 대기"))
    if s in('waiting','planned') and t.get('deadline'):
        d=(dt.date.fromisoformat(t['deadline'])-TODAY).days
        queued=r.get('type')=='date' and r.get('date') and dt.date.fromisoformat(r['date'])<=dt.date.fromisoformat(t['deadline'])
        if d<=3 and not queued: F.append(('R4',f"{k} {nm(k)}: 마감 {t['deadline']}까지 {d}일, 상태 {s}"))
# R5 지금 할 일 후보
rec=[(k,t) for k,t in T.items() if t.get('status')!='done' and act(t)]
if not rec: F.append(('R5','지금 할 수 있는 일이 없음'))
g={}
for k,t in rec: g.setdefault((eff(t) in('ready','active','blocked'),t.get('priority')),[]).append(k)
for (b,p),ks in g.items():
    if len(ks)>1 and p is not None: F.append(('R5',f"순서 숫자 {p} 동률: {', '.join(ks)}"))
# R6 진행 중 방치
for k,t in T.items():
    if t.get('status')=='active' and iso(t.get('updatedAt')) and (NOW-iso(t['updatedAt'])).days>=7: F.append(('R6',f"{k} {nm(k)}: 진행 중인데 7일 넘게 갱신 없음"))
print(f"RESULT {len(F)}건 | 검사한 작업 {len(T)}개 · 지금 할 수 있는 일 {len(rec)}개")
for r,x in F: print(r,x)
if not any(x.startswith('R1 미점검') for x in N): print(f"R1 제외: 반복이 아니거나 꺼진 예약 {skipO}건")
for x in N: print("미점검",x)
