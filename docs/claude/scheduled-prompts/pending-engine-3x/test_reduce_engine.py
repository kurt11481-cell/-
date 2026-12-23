"""개장 전 도우미 후보 시험: ① 엔진 칸이 없거나 산 적이 없으면 옛 판과 글자까지 같다 ② 엔진 칸이 있을 때의 행동. 임시 폴더에만 쓴다.
실행: python -I test_reduce_engine.py <docs/claude/event-calendar.json>. 옛 판 = 곁의 old.py, 없으면 저장소의 지금 도우미(바꾸기 전)."""
import importlib.util, itertools, json, os, random, sys, tempfile, datetime as dt
H=os.path.dirname(os.path.abspath(__file__))
def mod(n,f):
    s=importlib.util.spec_from_file_location(n,os.path.join(H,f)); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
old,new=mod('old','old.py' if os.path.exists(os.path.join(H,'old.py')) else os.path.join('..','..','event-calendar-today.py')),mod('new','event-calendar-today.py')
CAL=json.load(open(sys.argv[1],encoding='utf-8')); rng=random.Random(7)
def days(end,n):
    o=[end]
    while len(o)<n: o.append(old.prev_session(CAL,o[-1]))
    return o[::-1]
def dec(s,E,g='none',fresh=True,close=50.,low=44.,bad=None):
    j={"evaluation_session":s,"exposure":{"S7":{"session":s,"fresh":fresh,"E":E}},"symbols":{"SOXL":{"indicators":{"session":s,"close":close,"close_low_20":low}}}}
    if g!='none': j["growth_engine"]=g
    return j
def eng(s,outside,cap=3.0,due=False,**k): return dict({"schema":"growth-engine/v1","session":s,"fresh":True,"state":"BOOST","exposure_outside":outside,"ceiling_total":cap,"switch_due":due},**k)
def world(decs,recs={}):
    t=tempfile.mkdtemp(); c,p=os.path.join(t,'c'),os.path.join(t,'p'); os.makedirs(c); os.makedirs(p)
    for s,j in decs.items(): os.makedirs(os.path.join(c,s)); json.dump(j,open(os.path.join(c,s,'decision.json'),'w'))
    json.dump(decs[max(decs)],open(os.path.join(c,'LATEST_DECISION.json'),'w'))
    for s,x in recs.items(): open(os.path.join(p,s+'-events.md'),'w',encoding='utf-8').write(x)
    return c,p
day=dt.date(2026,12,22); S=[d.isoformat() for d in days(old.prev_session(CAL,day),12)]; ok=[]
def t(n,c): ok.append(bool(c)); print(('OK  ' if c else '실패 ')+n)
# ① 옛 판과 같음: 노출·신선도·가격·지난 기록을 무작위로 섞은 600가지 × (칸 없음 / 산 적 없는 엔진 칸)
same=0; states=set()
for k in range(600):
    hi=rng.random()<.5; es=[rng.choice([1.9,1.95,2.4] if hi else [.4,1.2,1.85,1.8999999,1.9,1.95,2.4,None]) for _ in S]; fr=[rng.random()>.1 for _ in S]; cl=rng.choice([44.,50.,48.4,30.,None]); lo=rng.choice([44.,None])
    rec={s:rng.choice(['','줄이기 적기(반등·표시만): x\n','줄이기 기한(표시만): x\n','- 줄이기 확인 필요: 개장 전 값 버림: a\n']) for s in S[-4:]}
    now,base=rng.choice([(None,None),('49.0','50.0'),('55','50'),('48.4','44'),('20','50'),('x','50'),('55','40')])
    r=[]
    for m,g in ((old,'none'),(new,'none'),(new,{"schema":"growth-engine/v1","session":None,"fresh":True,"state":"OFF","exposure_outside":None,"ceiling_total":None,"switch_due":False})):
        c,p=world({s:dec(s,e,g,f,cl,lo) for s,e,f in zip(S,es,fr)},rec); r.append(json.dumps(m.reduce_window(CAL,day,c,p,now,base),ensure_ascii=False,sort_keys=True))
    states.add(json.loads(r[0])['state']); same+=r[0]==r[1]==r[2]
t('엔진이 없으면 600가지 모두 옛 판과 같음(나온 상태 %s)'%sorted(states), same==600 and states=={'none','wait','rebound','deadline','unknown'})
def run(gs,E=2.9,now='55',base='50',m=new,recs={}):
    c,p=world({s:dec(s,E,g) for s,g in zip(S,gs)},recs); return m.reduce_window(CAL,day,c,p,now,base)
x=run([eng(s,0.) for s in S]); y=run([eng(s,0.) for s in S],m=old)
t('3배 켜짐: 옛 판은 거짓 알림, 새 판은 해당 없음·알림 없음', y['notify'] and x['state']=='none' and not x['notify'] and x['check'] is None and '전체 2.9000' in x['line'])
x=run([eng(s,0.) for s in S],E=3.05); t('전체 3.0 넘으면 확인 필요가 새로 뜸', x['state']=='none' and '상한 넘음' in x['check'] and x['check_new'])
x=run([eng(s,2.0) for s in S]); t('엔진 밖이 1.9를 넘으면 예전처럼 줄이기 알림', x['state']=='rebound' and x['notify'] and x['E']==2.0)
x=run([eng(s,0.,cap=None,due=True,state='BASE') for s in S]); t('갈아타기가 남았으면 반등 기다리라는 말 대신 확인 필요', x['state']=='none' and not x['notify'] and '갈아타기' in x['check'] and x['check_new'])
x=run([eng(s,0.,cap=None,due=True,state='BASE') for s in S],recs={S[-1]:'- 줄이기 확인 필요: 지수 엔진 갈아타기가 남음(코어 알림의 할 일이 먼저)\n'})
t('같은 확인 필요는 다음 날 다시 알리지 않음', x['check'] and not x['check_new'])
for n,g in (('세션 다름',lambda s:eng('2026-01-02',0.)),('낡음',lambda s:eng(s,0.,fresh=False)),('엔진 밖 값이 전체보다 큼',lambda s:eng(s,9.)),('엔진 밖 값 글자',lambda s:eng(s,'x')),('엔진 밖 칸 빠짐',lambda s:{k:v for k,v in eng(s,0.).items() if k!='exposure_outside'}),('형식 이름 다름',lambda s:eng(s,0.,schema='x')),('칸이 목록',lambda s:[1]),('상한 글자',lambda s:eng(s,0.,cap='x')),('할 일 표시 빠짐',lambda s:eng(s,0.,due=None))):
    x=run([g(s) for s in S]); t('못 읽는 엔진 칸(%s): 알림을 숨기지 않고 확인 필요'%n, x['state']=='rebound' and x['notify'] and '지수 엔진 칸' in x['check'])
x=run([eng(s,0.,cap=None,state='BOOST') for s in S]); y=run([eng(s,1.,cap=None,state='BASE') for s in S],E=1.)
t('3배를 들고 있는데 상한도 할 일도 없으면 전체 노출로 보고 확인 필요, 1배로 돌아온 뒤에는 조용', x['state']=='rebound' and x['notify'] and '상한도 할 일도 없음' in x['check'] and y['state']=='none' and y['check'] is None)
x=run([eng(s,0.) for s in S[:-1]]+[eng(S[-1],2.0)]); t('엔진 밖이 오늘 처음 1.9를 넘으면 1세션째로 셈', x['sessions_above']==1)
print('%d개 가운데 %d개 통과'%(len(ok),sum(ok))); sys.exit(0 if all(ok) else 1)
