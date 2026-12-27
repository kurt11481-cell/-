"""H1: run the command in the v2.3 prompt, extracted by text, on made-up files. No real account file is read."""
import json,os,re,subprocess,tempfile,datetime as T,sys
from zoneinfo import ZoneInfo as Z
here=os.path.dirname(os.path.abspath(__file__))
p=open(os.path.join(here,'monday-pre-open-check-v2.3.txt'),encoding='utf-8').read()
code=p[p.index("<<'PY'\n")+6:p.index('\nPY\n')+1]
u=T.datetime.now(T.timezone.utc);ny=u.astimezone(Z('America/New_York')).date().isoformat();kr=u.astimezone(Z('Asia/Seoul')).date()
CARDS={'AAA':{'sell_target':False}}
def day(n):return (kr-T.timedelta(days=n)).isoformat()
def tk(i,side,tkr='AAA',s=None):return dict(ticket_id=i,side=side,ticker=tkr,session=s or ny)
def dec(ts=(),orders=(),mode='apply',run=None,g='G1',st='OK'):
    return dict(status=st,run_day_kst=run or day(2),generated_at=g,decision_mode=mode,tickets=list(ts),dashboard=dict(orders=list(orders)))
def chk(buy=(),sell=(),day_=None,g='G1',before=(),v='MATCH',cards=CARDS):
    return dict(verdict=v,circuit_detail=cards,day_kst=day_ or day(2),decision=dict(generated_at=g),
                c3=dict(buy=dict(matched=list(buy),confirmed_before=list(before)),sell=dict(matched=list(sell),confirmed_before=[])))
B,S=tk('b1','buy'),tk('s1','sell','BBB')
order=dict(id='b1',side='buy',ticker='AAA',session=ny)
def buy(x):return f'TICKET AAA 매수 {ny} 오늘 {x}'
def sell(x):return f'TICKET BBB 매도 {ny} 오늘 {x}'
OK,HOLD='OK','HOLD 독립 대조가 안 끝남'
C=[('대조 맞음 매수',dec([B]),chk(['b1']),[buy(OK)]),
('대조 불일치 매수',dec([B]),chk(v='MISMATCH'),[buy(HOLD)]),
('대조 파일 없음',dec([B]),None,[buy(HOLD)]),
('대조 파일 깨짐',dec([B]),'{',[buy(HOLD)]),
('대조 날짜 낡음',dec([B]),chk(['b1'],day_=day(3)),[buy(HOLD)]),
('대조가 다른 실행을 봄',dec([B]),chk(['b1'],g='G0'),[buy(HOLD)]),
('앞서 확인된 방향',dec([B]),chk(before=['2027-01-02']),[buy(OK)]),
('확인된 방향인데 이번 대조 어긋남',dec([B]),chk(before=['2027-01-02'],v='MISMATCH'),[buy('CHECK 독립 대조가 어긋남')]),
('보유 카드가 팔라는 종목 매수',dec([B]),chk(['b1'],cards={'AAA':{'sell_target':True}}),[buy('CHECK 보유 카드는 줄이거나 팔라는 종목')]),
('카드 기록 없는 매수',dec([B]),chk(['b1'],cards={}),[buy('CHECK 보유 카드와 맞대 본 기록 없음')]),
('매도는 카드 기록이 없어도 됨',dec([S]),chk(sell=['s1'],cards={}),[sell(OK)]),
('매도만 맞음',dec([B,S]),chk(sell=['s1']),[buy(HOLD),sell(OK)]),
('매도 확인 대기',dec([S]),chk(),[sell(HOLD)]),
('대시보드 주문만',dec([],[order]),chk(['b1']),[buy(OK)]),
('같은 주문 두 곳',dec([B],[order]),chk(['b1']),[buy(OK)]),
('지난 거래일 주문표',dec([tk('x','buy',s='2020-01-02')]),chk(['x']),['NONE OK']),
('휴장 월요일, 화요일 주문표',dec([tk('b1','buy',s='2099-01-19')]),chk(['b1']),['TICKET AAA 매수 2099-01-19 다음 OK']),
('주문표 없음',dec(),chk(),['NONE OK']),
('코어 HOLD로 빈 결과',dec(st='HOLD'),chk(),['NONE HOLD']),
('코어 FAIL로 빈 결과',dec(st='FAIL'),chk(),['FAIL 토요일 코어 판정이 FAIL']),
('비교 모드',dec([B],mode='compare'),chk(),['COMPARE 1']),
('모르는 모드',dec([B],mode='x'),chk(),['FAIL 주문표 형식이 다름']),
('방향 칸 이상',dec([tk('b1','BUY')]),chk(['b1']),['FAIL 주문표 형식이 다름']),
('토요일 실행 없음',dec([B],run=day(3)),chk(['b1']),[f'FAIL 토요일 코어 결과 없음, 마지막 {day(3)}']),
('결과 파일 없음',None,chk(),['FAIL 코어 결과 파일을 못 읽음']),
('결과 파일 깨짐','{',chk(),['FAIL 코어 결과 파일을 못 읽음']),
('결과가 목록',[],chk(),['FAIL 코어 결과 파일을 못 읽음'])]
bad=n=0
def say(ok,name,more=''):
    global bad,n
    n+=1;bad+=not ok;print('PASS' if ok else 'FAIL',name,'' if ok else more)
for name,d,k,want in C:
    with tempfile.TemporaryDirectory() as t:
        for f,x in (('LATEST_DECISION.json',d),('LATEST_T2RC_CHECK.json',k)):
            if x is not None:open(os.path.join(t,f),'w',encoding='utf-8').write(x if isinstance(x,str) else json.dumps(x))
        r=subprocess.run([sys.executable,'-I','-'],input=code,cwd=t,capture_output=True,text=True)
        got=r.stdout.strip().splitlines()
        say(got==want and not r.stderr and len(os.listdir(t))==(d is not None)+(k is not None),name,(got,r.stderr[-300:]))
# The evening check (evening-orders-check-v3.py weekend_notes) reads the note line; every form must still parse.
rx=re.compile(r"^- (\S+) (매수|매도) 미국 (\d{4}-\d{2}-\d{2}): (GO|재검토|참고)",re.M)
for tail in ('',' · 확인 대기 — 입력 금지(독립 대조가 안 끝남, 사장실 확인)',' · 먼저 확인 — 넣기 전 사장실에 묻기(독립 대조가 어긋남)'):
    for w in ('GO','재검토(매수 입력 보류) — x','참고: x(매도는 막지 않음)'):
        say(bool(rx.search(f'- AAA 매수 미국 {ny}: {w}{tail}')),'저녁 점검이 읽는 줄 '+w+tail)
print(n,'건, 실패',bad);sys.exit(bool(bad))
