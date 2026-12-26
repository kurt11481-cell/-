import json,os,re,sys,datetime as T
K=T.timezone(T.timedelta(hours=9));today=sys.argv[1];lp=sys.argv[2];dp=sys.argv[3];tp=sys.argv[4];rr=sys.argv[5:]
now=T.datetime.now(K).date().isoformat()
print('TODAY',today,'OK' if today==now else 'MISMATCH '+now)
def load(p):
    if p=='-':return None
    try:return json.load(open(p,encoding='utf-8'))
    except Exception:return None
d=load(lp)
if d is None:print('T1 NO_FILE')
else:
    g=d.get('generated_at') or ''
    try:t=T.datetime.fromisoformat(g.replace('Z','+00:00')).astimezone(K)
    except Exception:t=None
    c=d.get('compare') or {}
    F=bool(t) and t.date().isoformat()==today
    print('T1','FRESH' if F else 'STALE',t.isoformat() if t else g)
    if F:
        Y=[str(y) for y in d.get('reasons') or []];Y.sort(key=lambda y:'FILL_SOURCES_DISAGREE' not in y)
        if Y and 'FILL_SOURCES_DISAGREE' in Y[0]:Y[0]+=' (그 거래일 체결이 06:15 앞뒤로 갈렸으면 기다려도 안 풀림 — 그 거래일 시간외까지 끝난 뒤 사람 대조 1회)'
        print('T1 STATUS',d.get('status'),'MODE',d.get('mode'),'APPLIED',bool(d.get('applied')),'STREAK',c.get('streak'))
        print('T1 REASONS',(Y or [''])[0]+(' 외 %d건'%(len(Y)-1) if len(Y)>1 else ''))
        print('T1 WARNINGS',' | '.join(str(x) for x in (d.get('warnings') or [])[:2]))
        print('T1 NEXT',d.get('next_action_for_user') or '')
x=load(dp)
if x is None or x.get('run_day_kst')!=today:print('D NO_FILE' if x is None else 'D STALE '+str(x.get('run_day_kst')))
else:
    r=(x.get('inputs') or {}).get('research_record') or {};c=x.get('compare') or {}
    print('D FRESH STATUS',x.get('status'),'MODE',x.get('decision_mode'),'NO_NEW_SESSION',x.get('no_new_session'),'SESSION',x.get('evaluation_session'))
    print('D REASONS',' | '.join(str(y) for y in (x.get('reasons') or [])[:2]))
    print('D RESEARCH',r.get('status'),' | '.join(str(y) for y in (r.get('reasons') or [])[:1]))
    print('D COMPARE',c.get('status'),'STREAK',c.get('streak'),'/',c.get('required'),'UNEXPLAINED',len(c.get('unexplained') or []))
    print('D TICKETS',len(x.get('tickets') or []),'ORDERS',len((x.get('dashboard') or {}).get('orders') or []))
    def rank(c):
        c=str(c)
        if c=='ENGINE':return 0
        if c.startswith('TICKET:'):return 1
        if c.startswith(('1:','2:V6','2:EXP','2:CAP:','2:R5:','2:RREC','2:RG1DMG')):return 3
        if c.startswith(('SPLIT_','T1_BARS','CARD_','REGISTRY_')) or c.endswith(('C1-','C2-')):return 4
        if c.startswith(('4:','6:','9:','10:')):return 6
        return 5 if c.startswith('2:') else 2
    P=sorted([a for a in (x.get('alerts') or []) if a.get('push')],key=lambda a:3 if '손절 참고선' in str(a.get('line')) else rank(a.get('code')))
    k=load(tp);c3=(k or {}).get('c3') if (k or {}).get('day_kst')==today and ((k or {}).get('decision') or {}).get('generated_at')==x.get('generated_at') else None
    def allow(t):
        c=(c3 or {}).get(t.get('side')) or {}
        return bool(c.get('confirmed_before')) or t.get('ticket_id') in (c.get('matched') or [])
    E=[{'ticket_id':t.get('ticket_id'),'side':t.get('side'),'ticker':t.get('ticker')} for t in x.get('tickets') or []]
    I={e['ticket_id'] for e in E}
    E+=[{'ticket_id':o.get('id'),'side':o.get('side'),'ticker':o.get('ticker')} for o in (x.get('dashboard') or {}).get('orders') or [] if o.get('id') not in I]
    H={}
    if x.get('decision_mode')=='apply':
        for t in E:
            if not allow(t):H.setdefault(str(t.get('side')),[]).append(str(t.get('ticker')))
    B=[c for v in H.values() for c in v]
    W={'TICKET:'+str(t.get('ticket_id')) for t in E if x.get('decision_mode')=='apply' and not allow(t)}
    P=[a for a in P if a.get('code') not in W];z=max(3,sum(rank(a.get('code'))<2 for a in P)+2)
    for a in P[:z]:
        M=[c for c in dict.fromkeys(B) if a.get('code')=='ENGINE' and re.search(r'(?<![A-Z])%s(?![A-Z])'%re.escape(c),str(a.get('line')))]
        print('D PUSH',str(a.get('line'))+(' (%s 주문표는 확인 대기 — 넣기 전 사장실 확인)'%'·'.join(M) if M else ''))
    if len(P)>z:print('D PUSH 외',len(P)-z,'건')
    for s,v in sorted(H.items()):print('D HOLD',{'buy':'매수','sell':'매도'}.get(s,s),','.join(v))
    n=x.get('next_action_for_user') or ''
    if B and n:
        m=len(E)-len(B)
        n=n+' (그중 확인 대기 %d건은 입력 금지)'%len(B) if m>0 else '앞서 알린 주문표 %d건 모두 확인 대기 — 새로 넣지 않음, 이미 넣었으면 사장실 확인'%len(B) if x.get('no_new_session') else ''
    print('D NEXT_USER',n)
    q=x.get('next_action_for_cowork') or ''
    print('D NEXT_COWORK','' if x.get('decision_mode')=='apply' and q.startswith('판정 대조') else q)
k=load(tp)
if k is None:print('R NO_FILE')
elif k.get('day_kst')!=today:print('R STALE',k.get('day_kst'))
else:
    c=k.get('c1') or {}
    print('R FRESH VERDICT',k.get('verdict'),'REASON',k.get('reason') or '-','C1',c.get('match'),'MISSING',len(c.get('missing_in_core') or []),'EXTRA',len(c.get('extra_in_core') or []),'LEAKS',len(k.get('ticket_leaks') or []),'TICKETS_MATCH',sum(1 for t in k.get('tickets') or [] if t.get('match')),'/',len(k.get('tickets') or []))
    # 요건 차이: 아래 두 계산기는 매수 승인 종목 3개를 몰라 날마다 같은 차이를 낸다(code-review-1224 4-1). 계산기가 바뀐 뒤부터 낸다
    q=(k.get('requirements') or {}).get('diffs') or []
    if q and str(k.get('oracle_sha256'))[:8] not in ('bc867a17','678c19cc'):print('R REQDIFF',', '.join('%s 요건%s(코어 %s·대조 %s)'%(str(v[0]),str(v[1])[3:],v[2],v[3]) for v in q[:3])+(' 외 %d건'%(len(q)-3) if len(q)>3 else ''))
for p in sorted(rr):
    for a in [a for a in ((load(p) or {}).get('alerts') or []) if a.get('push')][:1]:print('D RERUN',os.path.basename(p),a.get('line'))
