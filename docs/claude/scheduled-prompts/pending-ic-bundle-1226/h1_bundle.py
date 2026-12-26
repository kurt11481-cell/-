"""ic-bundle-1226 H1: 묶음 판에서 새로 바뀐 것만 본다(사본만 씀 — 키움·웹·알림·대시보드·예약·저장소 쓰기 없음).
python3 h1_bundle.py <저장소 사본> <새 판 폴더> <지수 엔진만 더한 판 폴더> <ic-since-fix 폴더> <옛 기준표> <NET 피드 30건.json>
옛 규칙·옛 로더는 이 파일 옆의 old-rules.txt·old-loader.txt"""
import datetime as T,glob,hashlib,json,os,re,shutil,subprocess,sys,tempfile
REPO,F,C,SF,OA,NF=[os.path.abspath(x) for x in sys.argv[1:7]];H=os.path.dirname(os.path.abspath(__file__));rd=lambda p:open(p,encoding='utf-8').read()
RN='integrated-check-prompt-v3.12.28-2026-12-26.txt';oR,oL,nR,nL,cR,cL=rd(H+'/old-rules.txt'),rd(H+'/old-loader.txt'),rd(F+'/'+RN),rd(F+'/integrated-check-daily.txt'),rd(glob.glob(C+'/integrated-check-prompt-*.txt')[0]),rd(C+'/integrated-check-daily.txt');res=[]
def ok(n,c,note=''):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n+(' — '+str(note) if note!='' else ''))
S=lambda t:hashlib.sha256(t.encode()).hexdigest();ls=lambda t:t.rstrip('\n').split('\n')
o,n,c=ls(oR),ls(nR),ls(cR)
def sec(t,a,b):x='\n----- '+a+' -----\n';y='\n----- '+b+' -----';i=t.rindex(x)+len(x);return t[i:t.index(y,i)]
# B1 줄 번호·바뀐 행
ok('B1a 1~450행 가운데 바뀐 행 = 미리 적은 11행',[i+1 for i in range(450) if o[i]!=n[i]]==[1,61,71,97,99,100,101,116,134,161,332] and len(n)==460)
ok('B1b 335·336~399·400~407·408~450행 글자까지 같음',o[334:450]==n[334:450]);ok('B1c 파이썬 조각은 2-2)만 다름',[a==b for a,b in zip(re.findall(r"<<'PY'\n(.*?)\nPY",oR,re.S),re.findall(r"<<'PY'\n(.*?)\nPY",nR,re.S))].count(False)==1 and len(re.findall(r"<<'PY'\n",oR))==len(re.findall(r"<<'PY'\n",nR)))
rng=[int(x) for x in re.search(r'지수 엔진 ②-1 (\d+)~(\d+)행',nL).groups()];ok('B1d 로더의 ②-1 줄 구간 = 실제 줄',rng==[451,len(n)] and n[450].startswith(' ②-1 (v3.12.28') ,rng)
# B2 지수 엔진 조각만 더한 판: 붙인 구절을 떼면 옛 판과 글자까지 같음 + 구절마다 조건이 붙어 있음
P=[(99,' 지수 엔진이 켜져 있으면 ②-1 ㉠.'),(100,' (v3.12.28) 같은 python에서 그 파일에 engine 칸이 있는지도 출력하고(없으면 "engine 없음"), 있으면 이 파일 맨 끝 ②-1을 읽고 먼저 따른다.'),(101,' (지수 엔진이 켜져 있으면 엔진 상품은 ②-1 ㉡)'),(116,'지수 엔진이 켜져 있으면 그 3배 상품은 ②-1 ㉢. '),(134,'(지수 엔진이 켜져 있으면 ②-1 ㉠·㉣이 먼저) '),(161,'(지수 엔진이 켜져 있으면 ②-1 ㉤·㉥·㉦이 먼저) '),(161,'(지수 엔진이 켜져 있으면 ②-1 ㉥·㉦이 먼저) '),(332,'(지수 엔진이 켜져 있으면 ②-1) ')]
x=list(c[:450])
for k,t in P:
    want=3 if k==332 else 1;assert x[k-1].count(t)==want,(k,x[k-1].count(t));x[k-1]=x[k-1].replace(t,'')
x[0]=x[0][x[0].index('v3.12.27 ('):] if not x[0].startswith('v3.12.27') and 'v3.12.27 (' in x[0] else x[0]
ok('B2a 엔진 조각만 더한 판에서 구절을 떼면 2~450행이 v3.12.27과 글자까지 같음',x[1:]==o[1:]);ok('B2b 머리말은 앞에 붙기만 함',c[0].endswith(o[0]) and n[0].endswith(o[0]))
ok('B2c 단락 첫 문장이 칸 없음·null이면 건너뜀',' ②에서 고른 S7 파일에 engine 칸이 있고 null이 아닐 때만 이 단락을 쓴다. 없으면 건너뛰고 나머지 규칙을 지금 그대로 쓴다(엔진 문구를 적지 않는다).' in c[450])
ok('B2d 엔진 조각은 build·finalize·fix1을 바꾸지 않음',all(sec(oL,*k)==sec(cL,*k) for k in(('build','finalize'),('finalize','fix1'),('fix1','끝'))))
ok('B2e full의 ②-1 = 엔진만 더한 판의 ②-1',n[450:]==c[450:])
# B3 새 공시
b=rd(SF+'/block-2-2-new.py').rstrip('\n');m=[y for y in re.findall(r"<<'PY'\n(.*?)\nPY",nR,re.S) if 'FEED MISSING' in y];ok('B3a 2-2) 조각 = 앞서 시험한 block-2-2-new.py와 글자까지 같음',m==[b],S(b)[:8])
def feed(evs,since,code):
    h=tempfile.mkdtemp();R=h+'/mnt/코덱스저장소/';os.makedirs(R+'docs/claude');shutil.copy(REPO+'/docs/claude/watchlist-registry.json',R+'docs/claude/')
    for nm,ev in evs:
        p=R+'workspace/outputs/official-event-intake/sec/x/sec-scheduled-'+nm+'0000000Z';os.makedirs(p);json.dump({'run_finished_at':'2026-12-23T13:00:12+00:00','schedule_status':'PASS','pipeline_status':'PASS','freshness_status':'CURRENT_RUN','lookback_days':7,'watchlist':[]},open(p+'/scheduled-dashboard.json','w'));json.dump({},open(p+'/run-manifest.json','w'));json.dump({'events':ev},open(p+'/normalized-events.json','w'))
    r=subprocess.run([sys.executable,'-I','-c',code],capture_output=True,text=True,env={'HOME':h,'SINCE':since});shutil.rmtree(h);return re.findall(r'그 밖 (\d+)건',r.stdout) or r.stderr[-200:]
E1=dict(accession_number='0-26-1',ticker='MRVL',cik='1',form='424B3',filing_date='2026-12-22',accepted_at='2026-12-22T21:10:00Z',materiality='HIGH',decision_impact='x',event_type='E',primary_document='a.htm')
old22=[y for y in re.findall(r"<<'PY'\n(.*?)\nPY",oR,re.S) if 'FEED MISSING' in y][0]
z=[('20261222T130000',[]),('20261223T130000',[E1])];ok('B3b 밤사이 접수: 옛 0건 → 새 1건',(feed(z,'2026-12-22T21:48:00Z',old22),feed(z,'2026-12-22T21:48:00Z',m[0]))==(['0'],['1']))
z2=z+[('20261224T130000',[E1])];ok('B3c 다음 날에는 다시 안 뜸',feed(z2,'2026-12-23T21:48:00Z',m[0])==['0'])
# B4 build 같은 주소 두 줄
BO,BN=sec(oL,'build','finalize'),sec(nL,'build','finalize');tmp=tempfile.mkdtemp();U='https://x.example.com/list';D='2026-12-24'
def one(op,src):
    open(tmp+'/op','w').write(''.join(json.dumps(dict({'symbol':'PWR','url':U,'opened_at':D+'T06:44:00+09:00','note':'none','result':'미공지'},**q))+'\n' for q in op));json.dump({'day':D,'session':'2026-12-23','earnings':{'PWR':{'status':'NOT_ANNOUNCED','source_kind':'COMPANY_IR','source_url':U,'checked_at':D+'T06:50:00+09:00'}},'official_facts':[]},open(tmp+'/p','w'))
    r=subprocess.run([sys.executable,'-',tmp+'/no',tmp+'/p',tmp+'/r',tmp+'/op'],input=src,capture_output=True,text=True);assert not r.returncode,r.stderr;v=json.load(open(tmp+'/r'))['earnings'].get('PWR');return v and v['checked_at'][5:16]
ST={'note':'[WebFetch note: retrieved_at: 2026-12-22 14:40 UTC (stored copy)]'};LT={'opened_at':D+'T06:46:00+09:00'}
for nm,op,eo,en in[('한 줄 새로 연 것',[{}],'12-24T06:44','12-24T06:44'),('한 줄 저장본',[ST],'12-22T23:40','12-22T23:40'),('앞 저장본·뒤 none',[ST,LT],'12-24T06:46','12-22T23:40'),('앞 none·뒤 저장본',[{},dict(LT,**ST)],'12-22T23:40','12-22T23:40'),('두 줄 다 none',[{},LT],'12-24T06:46','12-24T06:46'),('앞 못 엶(빈 메모)·뒤 none',[{'result':'못 엶','note':''},LT],'12-24T06:46','12-24T06:46'),('앞 모르는 메모·뒤 none',[{'note':'???'},LT],'12-24T06:46',None),('어제 저장본 줄·오늘 none',[dict(ST,opened_at='2026-12-23T06:44:00+09:00'),{}],'12-24T06:44','12-24T06:44'),('어제 줄만',[{'opened_at':'2026-12-23T06:44:00+09:00'}],None,None),('앞 공지·뒤 미공지',[{'result':'공지 2027-02-01'},LT],None,None)]:
    g=(one(op,BO),one(op,BN));ok('B4 '+nm+' (옛 → 새)',g==(eo,en),g)
# B5 NET 기준표와 finalize
NA=F+'/earnings-anchors.json';a,b2=json.loads(rd(OA)),json.loads(rd(NA));q=[y['session'] for y in b2['anchors']['NET']];b2['anchors']['NET']=[y for y in b2['anchors']['NET'] if y['session'] not in('2026-02-10','2026-05-07')]
ok('B5a 기준표는 NET 2줄만 더해짐',a==b2 and q==['2026-02-10','2026-05-07','2026-08-06','2026-11-05'],q)
home=tempfile.mkdtemp();R=home+'/mnt/코덱스저장소/';os.makedirs(R+'docs/claude');[shutil.copytree(REPO+'/manage-us-stock-strategy/'+y,R+'manage-us-stock-strategy/'+y) for y in('scripts','schemas')]
FIN=sec(nL,'finalize','fix1')
def fin(day,anc,sym='NET'):
    shutil.copy(anc,R+'docs/claude/earnings-anchors.json');shutil.rmtree(R+'workspace',ignore_errors=True);p=R+'workspace/outputs/research-records/'+day;os.makedirs(p)
    ses=(T.date.fromisoformat(day)-T.timedelta(days=1)).isoformat();url='https://www.cloudflare.net/feed/PressRelease.svc/GetPressReleaseList?pageSize=30'
    rec={'schema_version':'auto-core-research-record-1.0','record_day_kst':day,'evaluation_session':ses,'written_at':day+'T06:50:00+09:00','writer':'integrated-check 06:40 v3.12.15-L+R2','earnings':{sym:{'status':'NOT_ANNOUNCED','source_kind':'COMPANY_PRESS_RELEASE','source_url':url,'checked_at':day+'T06:44:00+09:00'}},'official_facts':[],'integrated_check_run':None,'order_authority':False,'quantity_authority':'none'}
    j=json.dumps(rec).encode();open(p+'/research-record.pending.json','wb').write(j);r=subprocess.run([sys.executable,'-',day,hashlib.sha256(j).hexdigest()],input=FIN,capture_output=True,text=True,env=dict(os.environ,HOME=home,PYTHONDONTWRITEBYTECODE='1'));return r.stdout.strip()+r.stderr[-200:]
for d,e in(('2026-12-30','anchor-missing'),('2027-01-15','anchor-missing')):g=fin(d,OA);ok(f'B5b 옛 기준표 {d}: 주소만 바꿔서는 막힘',e in g,g[-70:])
for d,e in(('2026-12-30',None),('2027-01-16',None),('2027-01-19','anchor-window 2027-02-09'),('2027-02-05','anchor-window 2027-02-09')):g=fin(d,NA);ok(f'B5c 새 기준표 {d}: '+('통과' if not e else '예상일 창이라 막힘'),(e in g) if e else ("anchor_dropped []" in g and 'earnings 1' in g),g[-90:])
ok('B5d 다른 종목 결과는 기준표를 바꿔도 같음',all(fin('2026-12-30',OA,s)==fin('2026-12-30',NA,s) for s in a['anchors'] if s!='NET'),len(a['anchors'])-1)
L=json.load(open(NF,encoding='utf-8'))['GetPressReleaseListResult'];i=[k for k,y in enumerate(L) if re.search(r'Announces (First|Second|Third|Fourth) Quarter .*Financial Results',y['Headline'])];ok('B5e NET 피드 실물: 30건 안에 지난 실적이 보이고 뒤에 날짜 공지 없음, 맨 위 45일 안',i and i[0]<30 and not[y for y in L[:i[0]] if 'Date of' in y['Headline']] and L[0]['PressReleaseDate'][:10]=='12/23/2026',i)
ok('B5f 로더의 NET 주소·건수',nL.count('NET www.cloudflare.net(NET만 pageSize=30')==1 and 'PLTR·LITE·BE·NET은 위 피드' in nL)
# B6 QQQ 줄
q1=lambda t:re.search(r'"이미 정한 일: 판 몫 현금 → QQQ — 관문 통과.*?" Q2',t[160]).group(0);tl=' · 오늘 07:45 코어가 매수 주문표를 내면 그 주문표만 넣고 QQQ는 다음 날 이 줄을 다시 봄'
ok('B6a Q1 문장은 끝에만 덧붙음(⑬이 보는 앞부분 그대로)',q1(n).replace(tl,'')==q1(o) and q1(n).startswith('"이미 정한 일: 판 몫 현금 → QQQ — 관문 통과') and q1(n).endswith(tl+'" Q2'))
ok('B6b Q2~Q4는 글자까지 같음',n[160].split('" Q2',1)[1]==o[160].split('" Q2',1)[1]);ok('B6c ⑬ 비교 글은 그대로','"이미 정한 일: 판 몫 현금 → QQQ — 관문 통과"로 시작하지 않았으면' in n[331])
# B8 엔진 상품 기록과 검증 5
v5=[y for y in re.findall(r"<<'PY'\n(.*?)\nPY",'\n'.join(n[407:450]),re.S)][0]
def ver5(pk,trg):
    json.dump({'peakReviews':[pk],'triggers':trg,'buyReq':{'rows':[{'code':'TQQQ','name':'TQQQ(추가)','c':[{'s':'ok','t':'해당 없음'},{'s':'no','t':'막힘 — 지수 엔진 상품(카드 매수 길 아님)'}]}]},'account':{'holdings':[{'code':'TQQQ'}]}},open(tmp+'/run-doc.json','w'));return subprocess.run([sys.executable,'-'],input=v5,capture_output=True,text=True,env=dict(os.environ,DIR=tmp)).stdout.strip()
g=ver5({'code':'TQQQ','state':'none','note':'지수 엔진 상품'},[]);ok('B8a TQQQ 고점 −32%인 날 ②-1 ㉡대로 적으면 검증 5 통과',g.startswith('OK') and "없는 보유 []" in g,g)
g=ver5({'code':'TQQQ','state':'none','peak':100,'close':68},[{'code':'TQQQ','items':[{'id':'R5','state':'none'}]}]);ok('B8b 초안 문구 그대로(고점·종가도 적음)였으면 검증 5가 되돌렸을 것 → 문구를 고친 까닭',g.startswith('FAIL'),g[:120])
lite=lambda st,tx:(json.dump({'peakReviews':[{'code':'LITE','state':st,'peak':100,'close':68}],'triggers':[{'code':'LITE','items':[{'id':'R5','state':'hit'}]}],'buyReq':{'rows':[{'code':'LITE','name':'LITE(추가)','c':[{'s':'ok','t':''},{'s':'no','t':tx}]}]},'account':{'holdings':[{'code':'LITE'}]}},open(tmp+'/run-doc.json','w')),subprocess.run([sys.executable,'-'],input=v5,capture_output=True,text=True,env=dict(os.environ,DIR=tmp)).stdout.strip())[1]
tx='막힘 — 지수 엔진이 새 매수를 멈춤 · R5 추가 매수 멈춤(fail-closed)';ok('B8c 엔진 문구 뒤에 R5 멈춤을 이어 적으면 hit은 통과, none·near는 hit으로 고침',lite('hit',tx).startswith('OK') and all('→ hit' in lite(y,tx) for y in('none','near')))
# B7 로더
ok('B7a 로더 60,000바이트 아래',len(nL.encode())<60000,len(nL.encode()));ok('B7b 규칙 해시 적힘·옛 파일 이름 없음',S(nR) in nL and 'v3.12.27-2026-12-23.txt' not in nL)
o2,n2=oL.split('\n'),nL.split('\n');ch=[k+1 for k in range(min(len(o2),len(n2))) if o2[k]!=n2[k]];print('INFO 로더 바뀐 행(build 앞):',[k for k in ch if k<=110],'줄 수',len(o2),len(n2))
ok('B7c finalize·fix1 구간은 글자까지 같음',all(sec(oL,*k)==sec(nL,*k) for k in(('finalize','fix1'),('fix1','끝'))))
print('합계',sum(res),'/',len(res),'PASS' if all(res) else 'FAIL');print('sha256 rules',S(nR)[:16],'loader',S(nL)[:16],'anchors',S(rd(NA))[:16])
