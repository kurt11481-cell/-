"""ic-earn-stale-1223 H1 desk test (copies only: no Kiwoom, web, push, dashboard, scheduled run, repo write).
python3 h1_test.py <repo copy root> <old_rules> <old_loader>   (run from the pending folder; h1_data.json beside it)"""
import copy,hashlib,json,os,re,shutil,subprocess,sys,tempfile
REPO,OR,OL=[os.path.abspath(x) for x in sys.argv[1:4]];H=os.path.dirname(os.path.abspath(__file__))
RN='integrated-check-prompt-v3.12.27-2026-12-23.txt';rd=lambda p:open(p,encoding='utf-8').read()
D=json.load(open(H+'/h1_data.json',encoding='utf-8'));nR,nL,oR,oL=rd(H+'/'+RN),rd(H+'/integrated-check-daily.txt'),rd(OR),rd(OL);res=[]
def ok(n,c,note=''):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n+(' — '+str(note) if note!='' else ''))
def sec(t,a,b):x='\n----- '+a+' -----\n';y='\n----- '+b+' -----';i=t.rindex(x)+len(x);return t[i:t.index(y,i)]
def blocks(t):return re.findall(r"python3 - <<'PY'\n(.*?)\nPY",t,re.S)
home=tempfile.mkdtemp();R=home+'/mnt/코덱스저장소/';os.makedirs(R+'docs/claude/scheduled-prompts');os.makedirs(R+'manage-us-stock-strategy')
for x in('scripts','schemas'):shutil.copytree(REPO+'/manage-us-stock-strategy/'+x,R+'manage-us-stock-strategy/'+x)
shutil.copy(REPO+'/docs/claude/earnings-anchors.json',R+'docs/claude/');shutil.copy(H+'/'+RN,R+'docs/claude/');shutil.copy(H+'/integrated-check-daily.txt',R+'docs/claude/scheduled-prompts/')
env=dict(os.environ,HOME=home,PYTHONDONTWRITEBYTECODE='1')
def py(src,*a,**e):
    p=subprocess.run([sys.executable,'-']+list(a),input=src,capture_output=True,text=True,env=dict(env,**e));return p.stdout.strip()+(' ERR '+p.stderr[-300:] if p.returncode else '')
o,n=oR.rstrip('\n').split('\n'),nR.rstrip('\n').split('\n')
ok('T1 규칙 1~407행은 머리말 말고 같음',[i+1 for i in range(407) if o[i]!=n[i]]==[1] and n[0].endswith(o[0]))
b=blocks(nL);ok('T2 로더 1단계 규칙 해시',' MATCH' in py(b[0]),py(b[0])[:60]);r=py(b[1]);ok('T2b build·finalize·fix1 구간 해시 3 MATCH',len(re.findall(r'^\S+ \d+ MATCH$',r,re.M))==3 and 'MISMATCH' not in r)
ok('T2c RESUME 줄 구간이 검증 5와 맞음',f'408~{len(n)}행' in nL and n[407].startswith('기록 전 검증 5') and n[-1]=='PY')
ok('T2d 옛 규칙 파일 이름이 남지 않음','v3.12.26-2026-12-09.txt' not in nL)
import ast,datetime as T
from typing import Any
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
# 코어 원문에서 실적일 판정 함수만 그대로 꺼내 쓴다(다른 모듈 import 없이)
_t=ast.parse(rd(R+'manage-us-stock-strategy/scripts/portfolio_exposure.py'));_w={'_date','_aware_timestamp','_https_url_with_host','_not_announced_check','earnings_blackout','EARNINGS_CHECK_NOT_BEFORE','EARNINGS_CHECK_SOURCE_KINDS','EXCHANGE_TIMEZONE'}
_n=[x for x in _t.body if getattr(x,'name',None) in _w or (isinstance(x,ast.Assign) and x.targets[0].id in _w)];assert len(_n)==len(_w)
_g={'date':T.date,'datetime':T.datetime,'time':T.time,'Any':Any,'urlsplit':urlsplit,'ZoneInfo':ZoneInfo};exec('from __future__ import annotations\n'+'\n'.join(ast.unparse(x) for x in _n),_g);earnings_blackout=_g['earnings_blackout']
CAL=[str(T.date(2026,9,1)+T.timedelta(days=i)) for i in range(200)];CAL=[x for x in CAL if T.date.fromisoformat(x).weekday()<5 and x not in('2026-09-07','2026-11-26','2026-12-25','2027-01-01','2027-01-18','2027-02-15')]
def core(day,ses,E,s):return earnings_blackout(s,E,CAL,CAL[CAL.index(ses)+1],evaluation_session=ses,generated_at=day+'T07:45:00+09:00')[1]
tmp=tempfile.mkdtemp();BLD,FIN,FIX=[sec(nL,*x) for x in(('build','finalize'),('finalize','fix1'),('fix1','끝'))]
def line(s,u,at,note,res='미공지'):return {'symbol':s,'url':u,'opened_at':at,'note':note,'result':res}
def build(day,ses,E,src=None,op=()):
    open(tmp+'/op.jsonl','w').write('깨진 줄\n'+''.join(json.dumps(x)+'\n' for x in op))
    json.dump({'day':day,'session':ses,'earnings':E,'official_facts':[]},open(tmp+'/p.json','w'));out=py(src or BLD,tmp+'/none.json',tmp+'/p.json',tmp+'/r.json',tmp+'/op.jsonl');return json.load(open(tmp+'/r.json')),out
STAMP=T.datetime.now(T.timezone.utc).strftime('%Y%m%dT%H%M%S')
def finalize(day,rec,feed=None,src=None):
    W=R+'workspace/outputs/';shutil.rmtree(home+'/mnt/코덱스저장소/workspace',ignore_errors=True)
    for k,(s,e) in D['rec'].items():
        if k<day:os.makedirs(W+'research-records/'+k);json.dump({'earnings':e},open(W+'research-records/'+k+'/research-record.json','w'))
    if feed is not None:
        q=W+'official-event-intake/sec/2026-12-22/sec-scheduled-'+STAMP+'3367033Z';os.makedirs(q);json.dump({'events':feed},open(q+'/normalized-events.json','w'))
    P=W+'research-records/'+day;os.makedirs(P);bb=json.dumps(rec,ensure_ascii=False).encode();open(P+'/research-record.pending.json','wb').write(bb)
    out=py(src or FIN,day,hashlib.sha256(bb).hexdigest());f=P+'/research-record.json';return (json.load(open(f)) if os.path.exists(f) else None),out
OLDCOPY={'2026-12-11':{'PANW':'2026-12-10 14:18'},'2026-12-17':{'BE':'2026-12-15 21:47','LITE':'2026-12-15 21:47','PLTR':'2026-12-15 21:47','DELL':'2026-12-16 20:27'},'2026-12-18':{'PWR':'2026-12-17 15:08','DELL':'2026-12-17 14:13'},'2026-12-19':{'PWR':'2026-12-18 20:18','DELL':'2026-12-17 22:30'},'2026-12-22':{'PLTR':'2026-12-17 21:45','PANW':'2026-12-21 13:14','DELL':'2026-12-21 14:44'},'2026-12-23':{'LITE':'2026-12-21 21:45','BE':'2026-12-21 21:45','PWR':'2026-12-21 21:45','DELL':'2026-12-22 14:40'}}
FEED=list(D['feed'].values())
for day,cp in OLDCOPY.items():
    ses,E=copy.deepcopy(D['rec'][day]);was={s:core(day,ses,E,s) for s in E}
    op=[line(s,x['source_url'],day+'T06:44:00+09:00','[WebFetch note: retrieved_at: %s UTC (stored copy)]'%cp[s] if s in cp else 'none') for s,x in E.items()]
    for x in E.values():x['checked_at']=day+'T06:53:00+09:00'  # 실제 사고처럼 재료에는 한 시각을 몰아 적음
    rec,out=build(day,ses,E,op=op);fr,fo=finalize(day,rec,FEED[1]);now={s:core(day,ses,fr['earnings'],s) for s in fr['earnings']}
    ok('T3 %s 재생: 낡은 사본만 STALE, 나머지 통과, 스키마 통과'%day,set(fr['earnings'])==set(E) and all(now[s]==('EARNINGS_CHECK_STALE' if s in cp else 'EARNINGS_NOT_ANNOUNCED_CHECKED') for s in now) and 'fetch_note' not in json.dumps(fr),'그날 통과였던 낡은 확인 '+str(sorted(s for s in cp if was[s]=='EARNINGS_NOT_ANNOUNCED_CHECKED')))
    if day in D['runs'] and D['runs'][day]['b']:
        doc={'buyReq':{'rows':copy.deepcopy(D['runs'][day]['b'])}};json.dump({'data':doc},open(tmp+'/g.json','w'));json.dump(fr,open(tmp+'/f.json','w'));fx=py(FIX,tmp+'/g.json',tmp+'/f.json',tmp+'/o.json')
        rows=json.load(open(tmp+'/o.json'))['buyReq']['rows'];bad=[r['code'] for r in rows if r['code']!='SOXL' and (r['c'][0]['s']=='ok')!=(core(day,ses,fr['earnings'],r['code'])=='EARNINGS_NOT_ANNOUNCED_CHECKED') and r['c'][0]['s']=='ok']
        ok('T4 %s ① 칸: 코어가 막는데 통과로 남는 칸 0'%day,not bad and fx.startswith('FIX1 ['),fx)
ses,E=copy.deepcopy(D['rec']['2026-12-22']);json.dump({'data':{'buyReq':{'rows':copy.deepcopy(D['runs']['2026-12-22']['b'])}}},open(tmp+'/g.json','w'));json.dump({'earnings':E,'evaluation_session':ses},open(tmp+'/f.json','w'))
ok('T4b 12/22 실제 기록 그대로: 옛 fix1은 놓치고 새 fix1은 PANW·DELL·PLTR·NET 고침',"'PANW'" not in py(sec(oL,'fix1','끝'),tmp+'/g.json',tmp+'/f.json',tmp+'/o.json') and set(eval(py(FIX,tmp+'/g.json',tmp+'/f.json',tmp+'/o.json')[5:]))=={'PANW','DELL','PLTR','NET'})
base={'status':'NOT_ANNOUNCED','source_kind':'COMPANY_IR','source_url':'https://investors.quantaservices.com/news-events/press-releases','checked_at':'2026-12-23T06:50:00+09:00'}
U=base['source_url'];AT='2026-12-23T06:44:00+09:00'
def one(op):rec,out=build('2026-12-23','2026-12-22',{'PWR':dict(base)},op=op);x=rec['earnings'].get('PWR');return x and x['checked_at']
for nm,op,exp in[('연 기록 없음(재료만 있음)',[],None),('다른 주소로 연 기록',[line('PWR',U+'?d=1',AT,'none')],None),('못 엶 줄',[line('PWR',U,AT,'none','못 엶')],None),('공지가 보인 줄',[line('PWR',U,AT,'none','공지 2027-02-18')],None),('어제 줄',[line('PWR',U,'2026-12-22T06:44:00+09:00','none')],None),('오프셋 없는 시각',[line('PWR',U,'2026-12-23T06:44:00','none')],None),('빈 메모',[line('PWR',U,AT,'')],None),('모르는 메모',[line('PWR',U,AT,'[WebFetch note: cached]')],None),('사본인데 시각 없음',[line('PWR',U,AT,'(stored copy)')],None),('날짜 오류',[line('PWR',U,AT,'retrieved_at: 2026-13-40 21:45 UTC')],None),('시간대 없음',[line('PWR',U,AT,'retrieved_at: 2026-12-21 21:45')],None),('새로 연 줄은 연 시각',[line('PWR',U,AT,'none')],AT),('마감 뒤 사본',[line('PWR',U,AT,'[WebFetch note: retrieved_at: 2026-12-22 21:30 UTC (stored copy)]')],'2026-12-23T06:30:00+09:00'),('두 메모면 이른 쪽',[line('PWR',U,AT,'retrieved_at: 2026-12-22 21:30 UTC / retrieved_at: 2026-12-21 10:00 UTC')],'2026-12-21T19:00:00+09:00')]:
    v=one(op);ok('T5 build '+nm,v==exp,v)
rec,out=build('2026-12-23','2026-12-22',{'MVLL':dict(base)},op=[line('MRVL',U,AT,'none')]);ok('T5 MVLL은 MRVL 줄을 씀','MVLL' in rec['earnings'])
V=lambda d,**k:dict({'status':'VERIFIED','announcement_session':d,'timing':'AFTER_CLOSE','source_kind':'COMPANY_IR','source_url':'https://investors.example.com/a'},**k)
def car(day,ses,E,feed):rec,out=build(day,ses,E);assert set(rec['earnings'])==set(E),out;return finalize(day,rec,feed)
f,out=car('2026-11-03','2026-11-02',{'LITE':V('2026-11-05'),'DELL':V('2026-11-24')},FEED[0]);ok('T6 LITE 11/02 조기 발표(실제 피드): 11/05 이월을 뺌, DELL은 남음',set(f['earnings'])=={'DELL'},out)
EV=lambda t,d,i=('2.02',),form='8-K':[{'ticker':t,'form':form,'filing_date':d,'items_if_available':list(i)}]
for nm,E,fd,keep in[('발표 당일 8-K는 남김',V('2026-11-24'),EV('DELL','2026-11-24'),1),('90일 뒤 다음 분기 날짜는 남김',V('2027-02-25'),EV('DELL','2026-11-24'),1),('45일은 뺌',V('2027-01-08'),EV('DELL','2026-11-24'),0),('2.02 없는 8-K는 남김',V('2026-12-01'),EV('DELL','2026-11-23',('8.01',)),1),('다른 종목 8-K는 남김',V('2026-12-01'),EV('PWR','2026-11-23'),1),('피드 없음이면 지금처럼 이월',V('2026-12-01'),None,1)]:
    f,out=car('2026-11-25','2026-11-24',{'DELL':E},fd);ok('T6 '+nm,('DELL' in f['earnings'])==bool(keep),out[-90:])
f,out=car('2026-11-25','2026-11-24',{'MVLL':V('2026-12-01'),'MRVL':V('2026-12-01')},EV('MRVL','2026-11-23'));ok('T6 MVLL은 MRVL 공시로 봄',not f['earnings'],out[-90:])
f,out=car('2026-11-24','2026-11-23',{'CRWD':V('2026-12-01')},[]);print('한계 확인: CRWD는 그때 피드 명단 밖이라 finalize 검사로는 안 걸림(목록 다시 열기가 맡음) —','남음' if 'CRWD' in f['earnings'] else '빠짐')
# 연속 이틀: 조기 발표를 빼기만 하면 다음 날 미공지가 기준표에서 막히는지(검토 지적 1)
D0=copy.deepcopy(D['rec']);na=lambda:{'LITE':dict(base)};day,ses='2026-11-04','2026-11-03'
def two(prev):
    D['rec']=copy.deepcopy(D0);D['rec']['2026-11-03']=['2026-11-02',prev];rec,_=build(day,ses,na(),op=[line('LITE',U,day+'T06:44:00+09:00','none')]);f,o=finalize(day,rec,FEED[0]);D['rec']=D0;return core(day,ses,f['earnings'],'LITE'),o[-90:]
a,b1=two({}),two({'LITE':V('2026-11-02')});ok('T6d 11/03에 빼면 11/04 미공지도 막힘(과거 날짜로 적으면 열렸을 것 → 새 지시문은 과거 날짜 쓰기 금지)',a[0]=='EARNINGS_DATE_UNVERIFIED' and b1[0]=='EARNINGS_NOT_ANNOUNCED_CHECKED',(a[0],b1[0]))
STAMP='20261218T130001'
f,out=car('2026-11-25','2026-11-24',{'DELL':V('2026-12-01')},[]);ok('T6e 피드가 48시간보다 낡으면 feed-old 표시','feed-old' in out,out[-60:]);STAMP=T.datetime.now(T.timezone.utc).strftime('%Y%m%dT%H%M%S')
U2='https://investors.quantaservices.com/news-events/press-releases?d=20261223'
def mix(E,op):rec,out=build('2026-12-23','2026-12-22',E,op=op);return 'PWR' in rec['earnings'],out
P=lambda r,u=U,n='none':line('PWR',u,AT,n,r)
for nm,E,op,exp in[('날짜 주소 못 엶 뒤 원래 주소',dict(base),[P('못 엶',U2),P('미공지')],True),('공지 줄 뒤 미공지 줄',dict(base),[P('공지 2027-01-05'),P('미공지')],False),('이월인데 다른 날짜 공지',V('2027-01-05'),[P('공지 2026-12-24')],False),('이월인데 결과 발표됨',V('2027-01-05'),[P('결과 발표됨 2026-12-22')],False),('이월, 같은 날짜 공지',V('2027-01-05'),[P('공지 2027-01-05')],True),('이월, 못 엶',V('2027-01-05'),[P('못 엶')],True)]:
    v,out=mix({'PWR':E},op);ok('T5c '+nm,v==exp,v)
v,out=mix({'PWR':V('2027-01-05')},[]);ok('T5d 연 기록 없는 이월은 남기고 드러냄',v and "'carry_noline', ['PWR']" in out.replace("carry_noline [","'carry_noline', ["),out[-60:])
open(tmp+'/op.jsonl','wb').write(b'\xff\xfe bad');json.dump({'day':'2026-12-23','session':'2026-12-22','earnings':{'PWR':dict(base)},'official_facts':[]},open(tmp+'/p.json','w'));out=py(BLD,tmp+'/none.json',tmp+'/p.json',tmp+'/r.json',tmp+'/op.jsonl');ok('T5e 깨진 연 기록 파일이어도 기록은 만들어지고 미공지만 빠짐',out.startswith('RR_BUILT') and 'ERR' not in out and "earnings:PWR" in out)
V5,O5=blocks('\n'.join(n[407:]).replace('DIR="<0단계 out_dir>" ',''))[0],blocks('\n'.join(o[407:]).replace('DIR="<0단계 out_dir>" ',''))[0]
def v5(doc,src=V5):json.dump(doc,open(tmp+'/run-doc.json','w'));return py(src,DIR=tmp)
al=[]
prev={}
EXP5={'2026-12-%02d'%d:('none',l,'hit') for d,l in((10,'hit'),(11,'hit'),(12,'hit'),(15,'hit'),(16,'hit'),(17,'hit'),(18,'none'),(19,'none'),(22,'none'),(23,'hit'))}  # BE·LITE·SOXL, 종가와 선을 손으로 비교한 표
for day,x in D['runs'].items():
    if not x['peak'] or day<'2026-12-10':continue
    doc={'peakReviews':x['peak'],'buyReq':{'rows':x['b']},'triggers':[{'code':i['code'],'items':[{'id':'R5','state':i['state']}]} for i in x['r5']],'account':{'holdings':[]}};out=v5(doc);px={p['code']:p for p in x['peak']};want={}
    want=dict(zip(('BE','LITE','SOXL'),EXP5[day]))
    for g in doc['triggers']:g['items'][0]['state']=want[g['code']]
    exp={i['code'] for i in x['r5'] if i['state']!=want[i['code']]};got=set(re.findall(r'(\w+) triggers R5 state',out))
    ok('T7 %s R5: 틀린 칸만 잡고, 고치면 OK'%day,got==exp and v5(doc).startswith('OK') and v5(doc,O5).startswith('OK'),want)
    al+=[day[5:]+' '+c+' '+prev[c]+'→'+s for c,s in want.items() if prev.get(c) and prev[c]!=s and s!='none'];prev=want
print('INFO 새 칸대로였으면 12/11~12/23 알림 ②가 나갔을 R5 변화:',al)
print('합계',sum(res),'/',len(res),'PASS' if all(res) else 'FAIL')
print('sha256 loader',hashlib.sha256(nL.encode()).hexdigest(),'rules',hashlib.sha256(nR.encode()).hexdigest())
