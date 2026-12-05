import json,os,re,sys,copy,datetime as T
W,REG,OUT,TODAY=sys.argv[1:5]
old=json.loads(open(REG,'rb').read());reg=copy.deepcopy(old);td=T.date.fromisoformat(TODAY)
ctx=json.load(open(W+'/ctx.json',encoding='utf-8'))
fund=json.load(open(W+'/fund.json',encoding='utf-8')) if os.path.exists(W+'/fund.json') else {}
CYC={'MU'};LIM={'S1':2,'S2':2,'S3':2,'S4':1,'S5':1,'S7':2};FLAG=[];prev=old.get('weeklyRun') or {}
def load(c):
    try:L=json.load(open(f'{W}/{c}.json'))['result']['result_list']
    except Exception:return None
    R=sorted((r['dt'],float(r['cur_prc'])) for r in L if r.get('cur_prc'))
    D=[d for d,_ in R];C=[x for _,x in R]
    if len(C)<253 or any(not 0.55<C[i]/C[i-1]<1.9 for i in range(1,len(C))):return None
    return D,C
def ema(c,n):
    e=sum(c[:n])/n
    for x in c[n:]:e=x*2/(n+1)+e*(1-2/(n+1))
    return e
M=[]
for m in old['members']:
    e=copy.deepcopy(m);o=(prev.get('memberData') or {}).get(m['code'])
    if o:
        for k in('inputs','detail'):e.setdefault(k,{}).update(o.get(k,{}))
        if 's1Basis' in o:e['s1Basis']=o['s1Basis']
    M.append(e)
CA=reg['candidates']
P={c:load(c) for c in {e['code'] for e in M+CA}|{'SOXX','GRID'}}
last=max([v[0][-1] for v in P.values() if v] or ['없음'])
for c,v in P.items():
    if v and v[0][-1]!=last:P[c]=None;FLAG.append(f'{c} 최신 봉 {v[0][-1]}≠{last}')
B={b:(P[b][1][-1]/P[b][1][-61]-1)*100 for b in('SOXX','GRID') if P[b]}
for c,x in (ctx.get('refClose',{}) if ctx.get('refBasis')==last else {}).items():
    if P.get(c) and abs(P[c][1][-1]/x-1)>0.003:FLAG.append(f'{c} 일봉 종가 {P[c][1][-1]} vs 통합 점검 {x} 차이 0.3% 초과')
KILL=set(ctx.get('kill',[]));PK=prev.get('pendingKill') or {};KILL|={c for c in PK if c in {m['code'] for m in old['members']}};UNV=set()
for e in M:
    if e['code'] in PK:e.setdefault('killBasis',PK[e['code']])
if ctx.get('killUnknown'):FLAG.append('강제 제외 확인 불가(통합 점검 기록 미접근) — 다음 실행에서 재확인')
def upd(e):
    c=e['code'];d=e.setdefault('detail',{});i0=e.setdefault('inputs',{});v=P.get(c);bm=d.get('bm','SOXX');f=fund.get(c) or {};it=dict(e['items'])
    if f.get('newQuarter'):
        for k in('yoy','prevYoy','reactDate'):
            if k in f:d[k]=f[k]
        d['fundAt']=TODAY
    if 'pe' in f:d['pe']=f['pe'];d['peBaseClose']=v[1][-1] if v and f['pe'] is not None else None
    if 'guideRaised' in f:i0['guideRaised']=f['guideRaised']
    if 's1' in f:i0['s1']=f['s1'];e['s1Basis']=f.get('s1Basis') or ''
    if f.get('kill'):KILL.add(c);e['killBasis']=f['kill']
    it['S1']={'강':2,'약':1}.get(i0.get('s1'),0) if e.get('s1Basis') else 0
    it['S2']=int(d.get('yoy') is not None and d.get('prevYoy') is not None and d['yoy']>d['prevYoy'])+int(i0.get('guideRaised') is True)
    if not v or bm not in B:e['weekly']={'date':TODAY,'status':'가격 실패 — 가격 항목 유지'};e['items']=it;e['score']=sum(it.values());return False
    D,C=v;x=C[-1];hi=max(C[-252:]);r60=(x/C[-61]-1)*100;e50=ema(C,50)
    d.update(close=x,closeDate=D[-1],r60=round(r60,1),b60=round(B[bm],1),fromHi252=round((x/hi-1)*100,1),ema50=round(e50,2),closeVsEma50=round((x/e50-1)*100,1))
    it['S3']=int(r60>B[bm])+int(x>=0.85*hi);it['S5']=int(x>e50)
    rd=d.get('reactDate')
    if rd in D:
        i=D.index(rd);p0=C[i-1];j=min(i+10,len(C)-1);dr=(C[j]/p0-1)*100
        d.update(p0=p0,react=round((C[i]/p0-1)*100,1),c10=C[j],c10Date=D[j],drift10=round(dr,1),s7prov=i+10>len(C)-1)
        it['S7']=2 if dr>=5 else 1 if dr>=0 else 0
    else:it['S7']=0;UNV.add(c);FLAG.append(f'{c} 실적 반응일 {rd} 봉 없음 — S7 확인 필요(0점)')
    bc=d.get('peBaseClose') or i0.get('close');pe=d.get('pe')
    d['peNow']=round(pe*x/bc,2) if pe and bc else None
    it['S4']=0 if c in CYC or d['peNow'] is None or d.get('yoy') is None else int(d['peNow']<=d['yoy'])
    if i0.get('mcapUsd') and i0.get('close'):d['mcapNow']=round(i0['mcapUsd']*x/i0['close'])
    e['items']=it;e['score']=sum(it.values());e['scoredAt']=TODAY;e['weekly']={'date':TODAY,'status':'갱신'};return True
okM=all([upd(e) for e in M]);ok={e['code']:upd(e) for e in CA}
HELD=set(ctx.get('held') or old.get('held',[]));held=HELD|{x['code'] for x in old.get('excluded',[])}
key=lambda e:e['sector'].split()[0];cnt={}
for e in M:cnt[key(e)]=cnt.get(key(e),0)+1
mc=lambda e:e.get('detail',{}).get('mcapNow') or e.get('inputs',{}).get('mcapUsd') or 0
capok=lambda e:mc(e)<old['capUsd'] or e['code'] in old['capExempt']
WK=lambda e:(e['score'],e['items']['S1'],e['items']['S2'],-mc(e))
w=min(M,key=WK);thr=w['score']+2
age=lambda e:(td-T.date.fromisoformat(e['since'])).days
elig=lambda e:e['code'] not in held and mc(e)>=old['minMcapUsd'] and capok(e)
rank=lambda e:(-e['score'],-e['items']['S1'],-e['items']['S2'],mc(e))
cyl=lambda e:e['code'] not in CYC and (key(e)=='B1' or any(k in e['sector'] for k in('메모리','스토리지','NAND','DRAM','HDD')))
for e in M+CA:
    if cyl(e):FLAG.append(f"{e['code']} 사이클 업종 의심 — S4 기준 확인 필요(CYC={{MU}} 유지, 결정 대기)")
miss=ctx.get('cardsMissing',[]);capbad=[e['code'] for e in M if not capok(e)];r6=ctx.get('rule6Fail',{});CK=ctx.get('card',{});RU=ctx.get('reuse',{})
hold=[]
if not okM:hold.append('관심 종목 가격 실패 '+','.join(e['code'] for e in M if e['weekly']['status']!='갱신'))
if not B or len(B)<2:hold.append('기준 ETF 가격 실패')
if miss:hold.append('카드 경로 없음 '+','.join(miss))
if capbad:hold.append('관심 종목 시총 상한 초과 '+','.join(capbad))
same=(prev.get('weakest') or {}).get('code')==w['code']
if prev.get('basis')==last:FLAG.append(f"같은 기준일({last}) 재실행 — 연속 횟수 그대로(v3.7)")
else:
    if not same and prev.get('weakest'):FLAG.append(f"최약 {(prev.get('weakest') or {}).get('code')} → {w['code']}, 연속 1부터(v3.7)")
    for e in CA:
        if not hold and ok[e['code']]:e['aboveStreak']=((e.get('aboveStreak',0) if same else 0)+1) if e['score']>=thr else 0
        elif not same:e['aboveStreak']=0
for e in CA:e['sectorFull']=cnt.get(key(e),0)>=2
base={m['code']:(m.get('items') or {}).get('S1',0)+(m.get('items') or {}).get('S2',0) for m in old['members']}
PR={}
for c,s in (prev.get('protect') or {}).items():
    e=next((x for x in M if x['code']==c),None)
    if e is None:continue
    s=dict(s)
    if s.get('status')=='active':
        d=e.get('detail',{});end=''
        if not all(x in s for x in('start','cap','s7Base','entryS12')):end='보호 기록 형식 오류'
        elif c in KILL:end='철회 기준 공식 확인'
        elif e['items']['S1']+e['items']['S2']<s['entryS12']:end='S1+S2가 편입 때 미만'
        elif TODAY>=s['cap']:end='13주 상한'
        elif d.get('reactDate')!=s['s7Base'] and P.get(c) and d.get('reactDate') in P[c][0] and d.get('s7prov') is False:end='S7 재측정'
        if end:s.update(status='ended',endDate=TODAY,endReason=end)
    PR[c]=s
act,i_,o_,why,need='none','','','','';note=[]
if hold:act,why='hold','판단 보류 — '+' / '.join(hold)
else:
    out=[e for e in M if e['code'] in KILL|held]
    fill=sorted([e for e in CA if elig(e) and e['score']>=6 and cnt.get(key(e),0)<2],key=rank)
    pS={c:(prev.get('memberData') or {}).get(c,{}).get('score') for c in base};OSc={e['code']:e.get('score') for e in old['candidates']}
    if out:act,o_,why='remove',out[0]['code'],f"강제 제외: {out[0]['code']} {'철회 기준 공식 확인' if out[0]['code'] in KILL else '보유 전환'}"
    elif len(M)<old['slots'] and fill:act,i_,why='add',fill[0]['code'],f"빈 슬롯: {fill[0]['code']} {fill[0]['score']}점"
    else:
        why=f"변경 없음 — 최약 {w['code']} {w['score']}점, 기준선 {thr}"
        for t in sorted(M,key=WK):
            Q=sorted([e for e in CA if elig(e) and e['aboveStreak']>=2 and e['score']>=t['score']+2 and cnt.get(key(e),0)-(key(e)==key(t))<2 and (t is w or (OSc.get(e['code']) is not None and pS.get(t['code']) is not None and OSc[e['code']]>=pS[t['code']]+2))],key=rank)
            if not Q:break
            if age(t)<28:
                OF=lambda x:x['items']['S1']+x['items']['S2'];TD=t.get('detail',{});FX=OF(t)<base[t['code']] and str(TD.get('fundAt') or '')>t['since'] and TD.get('yoy') is not None and TD.get('prevYoy') is not None and 'https://' in (t.get('s1Basis') or '');QX=[e for e in Q if FX and OF(e)>=OF(t)+2]
                if not QX:why=f"교체 조건 후보 {Q[0]['code']} — {'최약 ' if t is w else ''}{t['code']} 편입 {age(t)}일(28일 전){' (공식 칸 하락 — 면제 조건 미충족)' if OF(t)<base[t['code']] else ''}, 교체 평가 보류";break
                XO=[e['code'] for e in Q if e not in QX];note.append(f"{t['code']} 공식 칸 하락(편입 {base[t['code']]} → {OF(t)}) — 28일 면제(v3.7)"+(f", 면제 조건 밖 후보 {','.join(XO)}" if XO else ''));Q=QX
            s=PR.get(t['code'])
            if s and s.get('status')=='active':note.append(f"{t['code']} 조정 중(테제 유지, 보호 {s['start']}~{s['cap']})");continue
            if not s and t['items']['S1']+t['items']['S2']>=base[t['code']] and t['code'] not in KILL:
                PR[t['code']]={'status':'active','start':TODAY,'cap':(td+T.timedelta(days=91)).isoformat(),'s7Base':t.get('detail',{}).get('reactDate'),'entryS12':base[t['code']]}
                note.append(f"{t['code']} 조정 중(테제 유지) — 교체 대신 보호 시작, 다음 실적 반응 재측정 또는 {PR[t['code']]['cap']}까지");continue
            act,i_,o_,why='swap',Q[0]['code'],t['code'],f"교체: {Q[0]['code']} {Q[0]['score']}점 ≥ {t['code']} {t['score']}+2, 2주 연속"+('' if t is w else ' (더 약한 종목은 보호 중)');break
        else:why='변경 없음 — 교체 대상 관심 종목 전원 보호 중'
    if note:why=' · '.join(note)+' → '+why
    if act in('add','swap'):
        ce=next(e for e in CA if e['code']==i_);ck=CK.get(i_) or {}
        BAD=('확인 필요','UNKNOWN','NOT VERIFIED','미확인','TBD');KS=ck.get('kill');SR=ck.get('src')
        if not ok.get(i_):act,why='hold',f"판단 보류 — {i_} 이번 주 일봉 없음(가격 실패) — 지난 값으로 편입하지 않음"
        elif act=='swap' and o_ in UNV:act,why='hold',f"판단 보류 — {o_} S7 확인 필요(실적 반응일 봉 없음) — 확인 안 된 0점으로 교체하지 않음"
        elif i_ in r6:act,why='hold',f"판단 보류 — {i_} 편입 조건(철회 기준 공식 출처) 못 채움: {r6[i_]}"
        elif cyl(ce):act,why='hold',f"판단 보류 — {i_} 사이클 업종 S4 기준 미정(CYC 결정 대기)"
        elif i_ not in RU and not(isinstance(KS,list) and len(KS)==3 and all(isinstance(x,str) and len(x.strip())>=6 and not any(b in x.upper() for b in BAD) for x in KS) and isinstance(SR,list) and SR and all(isinstance(u,str) and u.startswith('https://') for u in SR)):need,act,why=i_,'hold',f"판단 보류 — {i_} 새 카드(철회 기준 ①~③·공식 출처) 없음 — 카드 없는 편입 금지"
        if act=='hold' and note:why=' · '.join(note)+' → '+why
F={e['code']:e for e in M+CA};CP=''
if act in('add','swap','remove'):
    ms=reg['members']
    if act!='add':k=next(n for n,m in enumerate(ms) if m['code']==o_)
    if act in('add','swap'):
        ce=F[i_];ck=CK.get(i_) or {'kill':[],'src':[],'thesis':''};CP='' if i_ in RU else f'docs/claude/watch-card-{i_}-{TODAY}.md';d=ce.get('detail',{});it=ce['items']
        nm={x:copy.deepcopy(ce[x]) for x in('code','sector','score','items','inputs','s1Basis','r1Score') if x in ce}
        nm.update(since=TODAY,card=CP,triggerSet=i_,capExempt=i_ in old['capExempt'],cardStatus=f'자동 작성 초안(미수락, {TODAY})',scoredAt=TODAY)
        if i_ in RU:nm.update(card=RU[i_]['card'],triggerSet=RU[i_]['triggerSet'],cardStatus=f"수락({RU[i_]['accepted']}, 수락 카드 재사용 — {TODAY} 자동 편입)")
        CA.remove(ce)
        if act=='swap':ms[k]=nm
        else:ms.append(nm)
        g=lambda x:'확인 필요' if d.get(x) is None else d[x]
        tw=[(f'{i_}1','일정','다음 실적일 공지(IR 보도자료)','일정 알림 + 금지 구간 달력(2세션 전~발표 뒤 첫 세션)','정보'),(f'{i_}2','테제(긍정)','카드 테제 종류의 회사 공식 발표(구속력·금액 확인)','카드 재작성 → 매수 근거 후보(테제) 갱신','강 후보'),(f'{i_}3','테제(부정)','kill ①~③ 해당 공식 발표','카드 재작성 → 관심 철회 검토','강 후보'),(f'{i_}4','이벤트 반응','회사 공식 호재 발표 뒤 2세션 안에 종가가 발표 전일 종가 아래로 복귀','매수 근거 약화 1개','약'),(f'{i_}5','기술(추세)','종가가 직전 20세션 종가 고점을 넘고 EMA10 위 2세션 연속','매수 근거 후보 1개(약)','약'),(f'{i_}6','기술(눌림)','종가가 EMA20 위 1.5% 이내까지 눌린 뒤 반등 마감','매수 근거 후보 1개(약)','약'),(f'{i_}7','기술(약화)','종가가 EMA20 아래로 2회 연속 마감','매수 근거 약화 1개','약'),(f'{i_}8','변동성','하루 −10% 이하 종가','카드 재작성(검토 개시)','검토'),('M6','상대 비교','ADD 판정 전 필수','카드 작성','필수')]
        card='\n'.join([f'---\nid: watch-card-{i_}-{TODAY}\ntype: card\nstatus: draft\nas_of: {TODAY}\nvalid_until: 확인 필요\ntickers: [{i_}]\nevidence_grade: D\nsummary: {i_} 관심 카드 v0 — 관심 명단 주간 재채점 자동 모드가 쓴 초안(사용자 미수락). 관심 편입은 매수 승인이 아니다.\n---\n',
         f'# {i_} 관심 카드 v0 (자동 작성 초안, {TODAY}, 미보유)\n',
         f"- 상태: **자동 작성 초안(미수락)** — 관심 명단 주간 재채점 자동 모드(재설계 A6, 2026-10-10)가 '{why}'로 편입하며 작성. 사용자 수락 전에는 통합 점검이 가격·트리거만 표시하고 매수 요건 ③을 '확인 필요(카드 미수락)'로 둔다.",
         '- 등급: D(자동 초안·미검증). order_authority=false, quantity_authority=none. 매매 지시·수량 없음. 신규 매수 상품 승인은 별도(사용자 결정).',
         f'- 트리거 세트: 공통 틀 W1~W8(관심 명단 설계 3-7) → ID {i_}1~{i_}8.\n',
         '## 1. 매수 근거 후보 현황 (E1 근거 5종)\n','| 근거 종류 | 현재 상태 | 강도 | 비고 |','|---|---|---|---|',
         f"| 테제·실적/가이던스 | {ce.get('s1Basis') or '확인 필요'} · 최신 분기 매출 YoY {g('yoy')}%(직전 {g('prevYoy')}%) · 가이던스 상향 {'예' if ce.get('inputs',{}).get('guideRaised') is True else '아니오·확인 필요'} · {ck.get('thesis','')} | {ce.get('inputs',{}).get('s1') or '확인 필요'} | 공식 출처는 4절 |",
         f"| 밸류에이션 | 예상 PER {g('peNow')}(외부 참고, 종가 비율 환산) | 확인 필요 | stockanalysis 참고값 |",
         f"| 이벤트 반응 | 실적 반응일 {g('reactDate')}: 발표 직전 종가 대비 10세션 {g('drift10')}%{'(잠정)' if d.get('s7prov') else ''} | S7 {it['S7']}/2 | 키움 일봉 |",
         f"| 기술 신호 | 종가 {g('close')}({g('closeDate')}), EMA50 대비 {g('closeVsEma50')}%, 252세션 고점 대비 {g('fromHi252')}%, 60세션 {g('r60')}% vs {d.get('bm','SOXX')} {g('b60')}% | S3 {it['S3']}/2 · S5 {it['S5']}/1 | 키움 일봉(수정주가) |",
         '| 상대 비교(Champion vs Challenger vs Cash) | 미작성 | - | ADD 판정 전 필수(M6) |\n',
         '## 2. 카드\n','| 칸 | 내용 |','|---|---|',
         f"| 규칙 결과 | 미보유. R2.1 {ce['score']}/10 (S1 {it['S1']} · S2 {it['S2']} · S3 {it['S3']} · S4 {it['S4']} · S5 {it['S5']} · S7 {it['S7']}), 가격 기준 {last} 키움 일봉 종가. 신규 매수 상품 승인 없음. |",
         '| 판단 | WATCH(자동 편입) · ADD 판정 아님 · 확신도 낮음. 사용자 수락 전 초안. |',
         f"| kill(관심 철회) 기준 | 자동 초안(D, 사용자 수락 전): {' '.join(ck['kill'])} |",
         '| 다음 이벤트 | 다음 실적일: 확인 필요 |',
         '| 데이터 상태 | 키움 일봉 300개(수정주가) · 회사 공식 자료(4절) · 예상 PER 외부 참고. 자동 작성 — 사람 검토 전. |\n',
         f'## 3. {i_} 트리거 표 (W 공통 틀, 자동 초안, D등급, 미검증)\n','| # | 구분 | 조건 | 발생 시 | 강도 |','|---|---|---|---|---|']+['| '+' | '.join(r)+' |' for r in tw]+['\n## 4. 출처\n']+[f'- {u}' for u in ck.get('src',[]) if str(u).startswith('http')])+'\n'
    else:ms.pop(k)
    if act=='swap':
        oe=F[o_];CA.append({**{x:copy.deepcopy(oe[x]) for x in('code','sector','score','items','inputs','s1Basis','detail','r1Score') if x in oe},'aboveStreak':0,'scoredAt':TODAY,'weekly':{'date':TODAY,'status':'관심에서 교체되어 후보로'}})
    if act=='remove' and o_ in KILL:reg.setdefault('excluded',[]).append({'code':o_,'filter':'kill','reason':F[o_].get('killBasis') or '철회 기준 공식 확인(통합 점검 기록)','date':TODAY})
    reg['history'].append({'date':TODAY,'action':act,'in':i_,'out':o_,'reason':f"{why} (가격 기준 {last} 일봉 종가, 주간 재채점, 자동 적용)",'mode':'auto','by':'weekly'})
    PR.pop(o_,None)
if not hold:
    for c in list(PR):
        t=F[c] if c in [m['code'] for m in reg['members']] else None
        if t is None or not any(e['score']>=t['score']+2 for e in CA if e['code']!=c):PR.pop(c)
reg['mode']='auto'
push=act in('add','swap','remove') or (act=='hold' and prev.get('reason')!=why)
NC=[m['code'] for m in reg['members']];left=[c for c in NC if c in HELD|KILL]
if left:FLAG.append('보유·철회 종목 관심 잔류 '+','.join(left)+' — 다음 실행에서 제외(실행당 1건)')
reg['weeklyRun']={'date':TODAY,'basis':last,'action':act,'in':i_,'out':o_,'reason':why,'weakest':{'code':w['code'],'score':w['score'],'threshold':thr,'ageDays':age(w)},'pushed':push,'protect':PR if not hold else {c:s for c,s in (prev.get('protect') or {}).items() if c in NC},'pendingKill':{c:F[c].get('killBasis') or '철회 기준 공식 확인(통합 점검 기록)' for c in NC if c in KILL},
 'memberData':{c:{'score':F[c]['score'],'items':F[c]['items'],'detail':F[c].get('detail',{}),'inputs':{k:F[c]['inputs'][k] for k in('s1','guideRaised') if k in F[c].get('inputs',{})},**({'s1Basis':F[c]['s1Basis']} if 's1Basis' in F[c] else {})} for c in NC}}
V=[];oc=[m['code'] for m in old['members']];ocd=[c['code'] for c in old['candidates']]
if NC!={'add':oc+[i_],'remove':[c for c in oc if c!=o_],'swap':[i_ if c==o_ else c for c in oc]}.get(act,oc):V.append('members 변경 규칙 위반')
if any(m!=next(x for x in old['members'] if x['code']==m['code']) for m in reg['members'] if m['code'] in oc):V.append('기존 관심 칸 변경')
if act in('add','swap'):
    nm=next(m for m in reg['members'] if m['code']==i_)
    if ((nm.get('card')!=RU[i_]['card'] or not nm.get('cardStatus','').startswith('수락')) if i_ in RU else (not re.fullmatch(r'docs/claude/watch-card-[A-Z.]+-\d{4}-\d{2}-\d{2}\.md',nm.get('card','')) or nm.get('cardStatus','').startswith('수락'))) or nm.get('since')!=TODAY:V.append(i_+' 새 관심 칸 형식')
if [e['code'] for e in CA]!=[c for c in ocd if not(act in('add','swap') and c==i_)]+([o_] if act=='swap' else []):V.append('candidates 목록 변경 규칙 위반')
if reg.get('excluded',[])!=old.get('excluded',[])+([{'code':o_,'filter':'kill','reason':F[o_].get('killBasis') or '철회 기준 공식 확인(통합 점검 기록)','date':TODAY}] if act=='remove' and o_ in KILL else []):V.append('excluded 변경 규칙 위반')
NH=reg['history'][len(old['history']):]
if reg['history'][:len(old['history'])]!=old['history'] or len(NH)!=(1 if act in('add','swap','remove') else 0) or any(h.get('action')!=act or h.get('mode')!='auto' or h.get('by')!='weekly' for h in NH):V.append('history 규칙 위반')
for e in list(F.values())+[x for x in CA if x['code'] not in F or x is not F[x['code']]]:
    if set(e['items'])!=set(LIM) or any(not isinstance(e['items'][k],int) or not 0<=e['items'][k]<=LIM[k] for k in LIM) or e['score']!=sum(e['items'].values()):V.append(e['code']+' 점수 형식')
    if e['items']['S1']>0 and not e.get('s1Basis'):V.append(e['code']+' S1 출처 없음')
if len(reg['members'])>old['slots']:V.append('관심 수 초과')
if set(reg)-set(old)-{'weeklyRun'}:V.append('허용 밖 최상위 칸')
if [k for k in reg if k in old and reg[k]!=old[k] and k not in('members','candidates','excluded','history','weeklyRun','mode')]:V.append('허용 밖 최상위 칸 변경')
OS={**{e['code']:e['score'] for e in old['candidates']},**{e['code']:(prev.get('memberData') or {}).get(e['code'],{}).get('score',e.get('score')) for e in old['members']}}
CO=os.path.join(os.path.dirname(OUT),os.path.basename(CP)) if CP else ''
if not V:
    open(OUT,'w',encoding='utf-8',newline='\n').write(json.dumps(reg,ensure_ascii=False,indent=1)+'\n')
    if CP:open(CO,'w',encoding='utf-8',newline='\n').write(card)
print(json.dumps({'basis':last,'b60':{k:round(v,1) for k,v in B.items()},'weakest':[w['code'],w['score'],thr,age(w)],'action':[act,i_,o_,why],'needCard':need,'card':[CO,CP] if CP and not V else [],'reuseCard':RU[i_]['card'] if act in('add','swap') and i_ in RU else '','push':push,'protect':{c:[s.get('status'),s.get('start'),s.get('cap'),s.get('endReason','')] for c,s in reg['weeklyRun']['protect'].items()},'flags':FLAG,'validation':V or 'OK','written':not V,'members':NC},ensure_ascii=False))
def edge(d):
    g=[]
    if d.get('closeVsEma50') is not None and abs(d['closeVsEma50'])<=1:g.append('S5')
    if d.get('fromHi252') is not None and -16<=d['fromHi252']<=-14:g.append('S3고점')
    if d.get('r60') is not None and d.get('b60') is not None and abs(d['r60']-d['b60'])<=1:g.append('S3상대')
    if d.get('drift10') is not None and (abs(d['drift10'])<=1 or abs(d['drift10']-5)<=1):g.append('S7')
    if d.get('peNow') and d.get('yoy') and abs(d['peNow']/d['yoy']-1)<=0.05:g.append('S4')
    return g
for e in sorted(F.values(),key=rank):
    d=e.get('detail',{});print(e['code'],'관심' if e['code'] in NC else '후보',key(e),f"{OS.get(e['code'])}→{e['score']}",''.join(str(e['items'][k]) for k in LIM),'연속',e.get('aboveStreak','-'),'S7잠정' if d.get('s7prov') else '','경계:'+','.join(edge(d)) if edge(d) else '','' if e['code'] in NC or elig(e) else '입장불가(시총·보유)','분야한도' if e['code'] not in NC and e.get('sectorFull') else '','조정 중(보호)' if (reg['weeklyRun']['protect'].get(e['code']) or {}).get('status')=='active' else '',e['weekly']['status'])
