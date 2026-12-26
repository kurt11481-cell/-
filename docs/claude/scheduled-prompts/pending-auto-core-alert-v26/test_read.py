"""read.py 앞 판과 새 판을 같은 자료로 돌려 견준다. 쓰는 법: python3 -I test_read.py <앞 read.py> <새 read.py> <auto-core 폴더> <core.py>"""
import json,subprocess,sys,tempfile,os,glob
OLD,NEW,ROOT,CORE=sys.argv[1:5]
def run(p,day,d,t='-'):
    if not isinstance(d,str):
        f=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False,encoding='utf-8');json.dump(d,f,ensure_ascii=False);f.close();d=f.name
    if not isinstance(t,str):
        f=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False,encoding='utf-8');json.dump(t,f,ensure_ascii=False);f.close();t=f.name
    r=subprocess.run([sys.executable,'-I',p,day,'-',d,t],capture_output=True,text=True)
    assert r.returncode==0,r.stderr
    return r.stdout.splitlines()
def pick(o,h):return [l for l in o if l.startswith(h)]
n=c1=c2=0;hid=[];quiet=0
for f in sorted(glob.glob(ROOT+'/2026-*/decision.json')):
    day=f.split('/')[-2];a=run(OLD,day,f);b=run(NEW,day,f);n+=1
    keep=lambda o:[l for l in o if not l.startswith(('D PUSH','D NEXT_COWORK'))]
    assert keep(a)==keep(b),day                                 # 다른 줄은 그대로
    assert len(pick(a,'D PUSH'))==len(pick(b,'D PUSH')),day      # 줄 수도 그대로
    x=pick(a,'D NEXT_COWORK')[0];y=pick(b,'D NEXT_COWORK')[0]
    c1+='판정 대조' in x;c2+='판정 대조' in y
    if '판정 차이' in x:assert x==y                              # '판정 차이' 경보는 남는다
    d=json.load(open(f,encoding='utf-8'))
    imp=[q['line'] for q in d.get('alerts') or [] if q.get('push') and (q['code'].startswith(('2:V6','2:R5:','2:EXP','2:RREC')) or '손절 참고선' in q['line'])]
    for l in imp:hid.append((day,l[:22],any(l in z for z in a),any(l in z for z in b)))
print('실제',n,'일: 다른 줄 같음 · 줄 수 같음 | 판정 대조 줄',c1,'→',c2)
print('계좌·고점·노출·관문·손절 참고선 줄',len(hid),'개 중 첫 화면에 보인 것',sum(h[2] for h in hid),'→',sum(h[3] for h in hid));[print('  ',*h) for h in hid]
b=pick(run(NEW,'2026-12-09',ROOT+'/2026-12-09/decision.json'),'D PUSH');assert ['매도 근거' in b[0],'손절 참고선' in b[1],'계좌 점검선' in b[2],b[3].startswith('D PUSH 외')]==[True]*4,b
day='2026-12-24';base=json.load(open(ROOT+'/2026-12-24/decision.json',encoding='utf-8'));base['next_action_for_cowork']=None
def mk(alerts,tickets,**k):
    d=json.loads(json.dumps(base));d['alerts']=alerts;d['tickets']=tickets;d.update(k);return d
A=lambda c,l:{'code':c,'line':l,'push':True}
T=lambda i,s,t:{'ticket_id':i,'side':s,'ticker':t}
# ㉠ QQQ 주문표 확인 대기 + 엔진 줄(TQQQ)
d=mk([A('ENGINE','지수 엔진: TQQQ 모두 팔기 1일째'),A('TICKET:q1','주문표 QQQ 1주'),A('4:QQQ','매수 근거 후보 충족(추가) QQQ')],[T('q1','buy','QQQ')])
a,b=run(OLD,day,d),run(NEW,day,d)
assert not any('TQQQ' in l for l in pick(a,'D PUSH')) and any('TQQQ' in l for l in pick(b,'D PUSH'))
assert not any('주문표 QQQ' in l for l in pick(b,'D PUSH')) and pick(b,'D HOLD')==pick(a,'D HOLD')==['D HOLD 매수 QQQ']
assert pick(b,'D PUSH')[0]=='D PUSH 지수 엔진: TQQQ 모두 팔기 1일째'
d['alerts'][0]['line']='지수 엔진: 할 일(주문 아님) QQQ 모두 팔기 뒤 TQQQ 사기';b=run(NEW,day,d);assert pick(b,'D PUSH')[0]=='D PUSH 지수 엔진: 할 일(주문 아님) QQQ 모두 팔기 뒤 TQQQ 사기 (QQQ 주문표는 확인 대기 — 넣기 전 사장실 확인)' and pick(b,'D HOLD')==['D HOLD 매수 QQQ'],b
# ㉡ 신호가 많은 날 확인된 주문표 줄
sig=[A(f'9:S{i}:C1+',f'과매도 S{i}') for i in range(6)]
d=mk(sig+[A('TICKET:b1','주문표 PWR 3주')],[T('b1','buy','PWR')]);t={'day_kst':base['run_day_kst'],'decision':{'generated_at':base['generated_at']},'c3':{'buy':{'confirmed_before':True}}}
a,b=run(OLD,day,d,t),run(NEW,day,d,t)
assert not any('주문표 PWR' in l for l in pick(a,'D PUSH')) and pick(b,'D PUSH')[0]=='D PUSH 주문표 PWR 3주'
# ㉢ 확인 대기 종목의 분할 의심은 가리지 않음 / 비교 모드의 판정 대조 줄은 그대로
d=mk([A('SPLIT_SUSPECTED','PWR 분할 의심')],[T('b1','buy','PWR')]);assert pick(run(NEW,day,d),'D PUSH')==['D PUSH PWR 분할 의심']
d=mk([],[],next_action_for_cowork='판정 대조 5일 — 완료 판정 필요',decision_mode='compare');assert '판정 대조' in pick(run(NEW,day,d),'D NEXT_COWORK')[0]
# ㉣ 주문표 3장이어도 계좌선·노출 줄 2개는 남는다 / 등록부 줄 8개가 매도 근거를 밀지 않는다
def T2(**k):return {'day_kst':base['run_day_kst'],'decision':{'generated_at':base['generated_at']},'c3':{s:{'confirmed_before':True} for s in k}}
S3=('BE','LITE','SOXL');tk=[A('TICKET:'+s,'주문표 %s 5주'%s) for s in S3];ts=[T(s,'sell',s) for s in S3]
d=mk([A('2:V6','계좌선'),A('2:EXP','노출')]+tk,ts);b=pick(run(NEW,day,d,T2(sell=1)),'D PUSH');assert len(b)==5 and b[3:]==['D PUSH 계좌선','D PUSH 노출'],b
d=mk([A('REGISTRY_UNCOMMITTED','등록부 %d'%i) for i in range(8)]+[A('1:BE','BE 매도 근거'),A('2:V6','계좌선'),A('2:EXP','노출')],[]);b=pick(run(NEW,day,d),'D PUSH');assert b[:3]==['D PUSH BE 매도 근거','D PUSH 계좌선','D PUSH 노출'] and b[3]=='D PUSH 외 8 건',b
# ㉤ 확인 대기 종목의 다른 줄(손절 참고선·상한)은 남고 그 주문표 줄만 빠진다
d=mk([A('2:SOXL:S8','SOXL 손절 참고선(S8) — 검토 개시(근거 아님)'),A('2:CAP:SOXL','SOXL 상한'),A('TICKET:SOXL','주문표 SOXL 5주')],[T('SOXL','sell','SOXL')]);b=run(NEW,day,d);assert pick(b,'D PUSH')==['D PUSH SOXL 손절 참고선(S8) — 검토 개시(근거 아님)','D PUSH SOXL 상한'] and pick(b,'D HOLD')==['D HOLD 매도 SOXL'] and pick(b,'D NEXT_USER')[0].strip()=='D NEXT_USER'
# ㉥ 일부만 확인 대기: 입력 시각과 '이미 입력했으면' 말이 남는다
q='주문표 2건 — 12/23 발행분과 같은 주문표: 이미 입력했으면 다시 넣지 않음'
d=mk([],[T('a','buy','PWR'),T('b','sell','BE')],next_action_for_user=q);assert pick(run(NEW,day,d,T2(buy=1)),'D NEXT_USER')==['D NEXT_USER '+q+' (그중 확인 대기 1건은 입력 금지)'] and '이미 입력' not in pick(run(OLD,day,d,T2(buy=1)),'D NEXT_USER')[0]
# ㉦ 모두 확인 / code 없는 줄 / 비교 모드 주문표
assert pick(run(NEW,day,d,T2(buy=1,sell=1)),'D NEXT_USER')==['D NEXT_USER '+q]
assert len(pick(run(NEW,day,mk([{'line':'a','push':True},{'code':None,'line':'b','push':True},{'code':3,'line':'c','push':True}],[])),'D PUSH'))==3
# ㉧ 갈린 체결로 멈춘 날: 그 까닭이 맨 앞에 오고 안내가 붙는다 / 까닭 하나면 앞 판과 같음 / 어제 파일이면 머리 줄만
import datetime as DT
KST=DT.timezone(DT.timedelta(hours=9));now=DT.datetime.now(KST)
def t1(p,rs,back=0):
    f=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False,encoding='utf-8');json.dump({'generated_at':(now-DT.timedelta(days=back)).isoformat(),'status':'HOLD','reasons':rs,'mode':'apply','next_action_for_user':'x'},f);f.close()
    return pick(subprocess.run([sys.executable,'-I',p,now.date().isoformat(),f.name,'-','-'],capture_output=True,text=True).stdout.splitlines(),'T1 ')
g=['I2:QUANTITY_X:BE','I3:FILL_SOURCES_DISAGREE:2027-01-04:SOXL'];z=t1(NEW,g)[2];assert z.startswith('T1 REASONS I3:FILL_SOURCES_DISAGREE:2027-01-04:SOXL (그 거래일 체결이 06:15') and z.endswith('사람 대조 1회) 외 1건'),z
assert t1(NEW,g[:1])==t1(OLD,g[:1]) and t1(NEW,[])==t1(OLD,[])
z=t1(NEW,g,1);assert len(z)==1 and z[0].startswith('T1 STALE') and len(t1(OLD,g,1))==5,z
# ㉨ 요건 차이: 지금 계산기 둘(12/23·12/24 판)이면 안 냄, 계산기가 바뀐 뒤에는 냄, 차이가 없으면 안 냄
def rd(sha,q):return pick(run(NEW,day,mk([],[]),{'day_kst':day,'verdict':'MATCH','oracle_sha256':sha,'requirements':{'diffs':q}}),'R REQDIFF')
q=[['PANW','req2','ok','no'],['PLTR','req2','ok','no']]
assert rd('bc867a17'+'0'*56,q)==rd('678c19cc'+'0'*56,q)==rd('f'*64,[])==[]
assert rd('f'*64,q)==['R REQDIFF PANW 요건2(코어 ok·대조 no), PLTR 요건2(코어 ok·대조 no)'] and rd('f'*64,q*2)[0].endswith(' 외 1건')
# ㉩ 실제 독립 대조 파일: 앞 판과 같은 줄
import re
for f in sorted(glob.glob(ROOT+'/2026-*/t2rc-check.json')):
    y=f.split('/')[-2];assert pick(run(OLD,y,'-',f),'R ')==pick(run(NEW,y,'-',f),'R '),y;print('  독립 대조',y,'같음')
# ㉪ 이월일(새 세션 없음, 주문표는 dashboard.orders): 모두 대기 / 일부 대기 / 모두 확인
import shutil
O=lambda i,s,t:{'id':i,'side':s,'ticker':t}
q='주문표 %d건 — 12/24 발행분과 같은 주문표: 이미 입력했으면 다시 넣지 않음(안 넣었으면 12/28(월) 18:00 이후 키움 입력)'
def carry(os_,t):
    d=mk([],[],no_new_session=True,next_action_for_user=q%len(os_));d['dashboard']=dict(d.get('dashboard') or {},orders=os_);return d,run(OLD,day,d,t),run(NEW,day,d,t)
os2=[O('x1','sell','SOXL'),O('x2','buy','PWR')]
d,a,b=carry(os2,T2());assert pick(a,'D HOLD')==pick(b,'D HOLD')==['D HOLD 매수 PWR','D HOLD 매도 SOXL'] and pick(a,'D NEXT_USER')==['D NEXT_USER '] and pick(b,'D NEXT_USER')==['D NEXT_USER 앞서 알린 주문표 2건 모두 확인 대기 — 새로 넣지 않음, 이미 넣었으면 사장실 확인'],b
d,a,b=carry(os2,T2(sell=1));assert pick(b,'D NEXT_USER')==['D NEXT_USER '+q%2+' (그중 확인 대기 1건은 입력 금지)'] and pick(b,'D HOLD')==['D HOLD 매수 PWR']
d,a,b=carry(os2,T2(sell=1,buy=1));assert pick(a,'D NEXT_USER')==pick(b,'D NEXT_USER')==['D NEXT_USER '+q%2] and not pick(b,'D HOLD')
# ㉫ core.py(그대로 씀)가 대시보드에 쓰는 주문표 = read.py가 막지 않은 주문표 (방향·확인 여부 모든 조합)
def core(d,t):
    w=tempfile.mkdtemp();fs=[]
    for x in(d,t):f=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False,encoding='utf-8');json.dump(x,f,ensure_ascii=False);f.close();fs.append(f.name)
    r=subprocess.run([sys.executable,'-I',CORE,fs[0],w,fs[1]],capture_output=True,text=True);assert r.returncode==0,r.stderr
    o={n[:-5] for n in os.listdir(w+'/orders')};shutil.rmtree(w);return o
import itertools
os4=[O('s1','sell','SOXL'),O('s2','sell','BE'),O('b1','buy','PWR'),O('b2','buy','CRWD')];k=0
for nn,sb,bb,ms,mb in itertools.product((True,False),(False,True),(False,True),([],['s1'],['s1','s2']),([],['b2'],['b1','b2'])):
    d=mk([A('TICKET:'+o['id'],'주문표 '+o['ticker']) for o in os4] if not nn else [],[] if nn else [T(o['id'],o['side'],o['ticker']) for o in os4],no_new_session=nn,status='OK',next_action_for_user=q%4);d['dashboard']=dict(d.get('dashboard') or {},orders=os4)
    t={'day_kst':base['run_day_kst'],'decision':{'generated_at':base['generated_at']},'c3':{'sell':{'confirmed_before':sb,'matched':ms},'buy':{'confirmed_before':bb,'matched':mb}}}
    ok={o['id'] for o in os4 if (sb if o['side']=='sell' else bb) or o['id'] in ms+mb};b=run(NEW,day,d,t);held={c for l in pick(b,'D HOLD') for c in l.split(' ',3)[3].split(',')}
    assert held=={o['ticker'] for o in os4 if o['id'] not in ok},(held,ok);assert core(d,t)==ok
    if not nn:assert {l.split('주문표 ')[1] for l in pick(b,'D PUSH') if '주문표 ' in l}=={o['ticker'] for o in os4 if o['id'] in ok},b
    u=pick(b,'D NEXT_USER')[0];assert ('입력 금지' in u)==(0<len(ok)<4) and ('새로 넣지 않음' in u)==(nn and not ok) and (u.strip()=='D NEXT_USER')==(not nn and not ok),u;k+=1
# ㉬ 실제 daily 결과 파일: 그날로 돌리면(시각은 파일 그대로) 까닭 줄 모양만 다르다
m=0
for f in sorted(glob.glob(ROOT+'/2026-*/result.json')):
    y=f.split('/')[-2];o=[pick(subprocess.run([sys.executable,'-I',p,y,f,'-','-'],capture_output=True,text=True).stdout.splitlines(),'T1 ') for p in(OLD,NEW)];assert [l for l in o[0] if 'REASONS' not in l]==[l for l in o[1] if 'REASONS' not in l] and len(o[1])==5,o;m+=1
    rs=json.load(open(f,encoding='utf-8')).get('reasons') or []
    if len(rs)<2:assert o[0]==o[1],o
    else:print('  daily',y,'까닭',len(rs),'개:',o[1][2][:150])
print('실제 daily 결과',m,'일 · 주문표 조합',k,'가지 · 만든 자료 모두 PASS')
