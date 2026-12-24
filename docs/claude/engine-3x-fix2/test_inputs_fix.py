"""입력 쪽 고침의 시험: 실제 장부 모양(거래일마다 확정 한 줄)에서 분할 날과 그 뒤를 하루씩 돌린다. growth_engine 7판에 그대로 이어 본다."""
import json
from decimal import Decimal as D
import growth_engine as g, inputs_fix as f
ok=[]
def t(n,c): ok.append(bool(c)); print(('OK  ' if c else '실패 ')+n,flush=True)
S=['2027-03-%02d'%i for i in (1,2,3,4,5,8,9,10)]; N=("TQQQ","QQQ")
def world(symbol, ratio, lag, move, recorded, last, other=False):
    """symbol을 S[1]부터 들고 있다. S[4]에 ratio:1 분할, 그날 상품은 move만큼 움직임. 증권사 수량은 lag거래일 늦게 바뀜. recorded = 분할을 적은 날의 차례."""
    P=D(90); raw,adj={},{}
    for i,s in enumerate(S): p=P*(D(1)+D(move) if i>=4 else 1); raw[s]=(p/ratio if i>=4 else p); adj[s]=p/ratio
    snaps=[{"as_of":s,"cash_usd":"30","holdings":({} if i==0 else {symbol:100*(ratio if i>=4+lag else 1)})} for i,s in enumerate(S[:last+1])]
    snaps[0]["cash_usd"]="9030"
    act=[{"symbol":symbol,"effective_session":S[4],"new_shares":ratio,"old_shares":1}] if last>=recorded else []
    series=adj if act else raw; pr=f.split_suspects(symbol,{s:series[s] for s in S[:last+1]},S[:last+1])
    days=[dict(f.day_of(s,snaps,{symbol:raw},act,S[last],N),deposit=D(0),tax_due=None,allowed=True) for s in S[:last+1]]
    return days,pr
def chain(symbol,ratio,lag,move,recorded,stop=0.4,n=8):
    R=dict(g.RULES,stop=stop); C=g.clean_rules(R); st={"date":S[0],"goal":D(10**9),"confirms":[],"rules":[{"date":S[0],"values":R}]}; cells=[]
    v=[("2027-02-26","UP" if symbol=="TQQQ" else "DOWN",None)]
    for i in range(1,n):
        days,pr=world(symbol,ratio,lag,move,recorded,i)
        if symbol=="QQQ": days=[dict(d) for d in days]
        x={"session":S[i],"held":[symbol],"cash":D("0.003") if days[-1]["equity"] else None,"gate":True,"pauses":[],"data_problems":pr}
        cells.append(json.loads(json.dumps(g.evaluate(start=st,days=days,verdicts=v,today=x,prev=cells[-1] if cells else None,policy=R,records=g.records_of(cells,C,S[0])))))
    return cells
for ratio in (2,3):
    for lag in (0,1,2):
        for move in ("0","0.02","-0.04","0.08","-0.08"):
            c=chain("TQQQ",ratio,lag,move,5,stop=0.6)          # 끄는 선 0.6으로 두어 2:1에서도 틀린 멈춤이 나오는 모양
            late=c[4:]                                          # 분할을 적은 날부터
            t('TQQQ %d:1, 수량 %d거래일 늦음, 그날 %s: 적은 날부터 멈춤·팔기 없음, 없던 멈춤이 어디에도 안 적힘'%(ratio,lag,move), all(x['state']=='BOOST' and not x['sell_all'] and x['ceiling_total']==3.0 for x in late) and all(x['halted_on'] is None for x in c) and not late[-1]['problems'] and late[-1]['ratio_on']==S[7])
c=chain("TQQQ",2,2,"0",5,stop=0.6); t('분할 날: 의심을 알리고 수량부터 확인하라고 함, 적은 뒤 수량이 올 때까지는 못 잼과 까닭', '분할 의심, 팔기 전에 보유 수량부터 확인' in c[3]['line'] and '끄는 선을 못 잼, 2거래일째(%s 분할 뒤 잔고 대조가 아직 없음)'%S[4] in c[4]['line'] and '못 잼' not in (c[5]['line'] or ''))
c=chain("TQQQ",2,1,"0.08",5,stop=0.6); t('그날 8% 움직여 정수배에서 벗어난 분할도 의심으로 잡힘', any(p.startswith('SPLIT_SUSPECTED:TQQQ') for p in c[3]['problems']))
r=chain("TQQQ",1,0,"-0.44",99,stop=0.6); t('진짜 하루 44% 떨어짐은 의심 없이 멈춤이 적힘', r[3]['halted_on']==S[4] and not r[3]['problems'] and r[4]['sell_all']==['TQQQ'])
r=chain("TQQQ",1,0,"-0.62",99,stop=0.4); t('진짜 하루 62% 떨어짐: 멈춤과 팔기가 나오고 수량 확인을 앞세움(적지는 않음)', all(x['state']=='HALTED' and x['sell_all']==['TQQQ'] and '수량부터 확인' in x['line'] for x in r[3:]))
a={"symbol":"TQQQ","effective_session":S[4],"new_shares":2,"old_shares":1}; q={"symbol":"QQQ","effective_session":S[2],"new_shares":2,"old_shares":1}
sn=[{"as_of":S[0],"cash_usd":"0","holdings":{"QQQ":5,"TQQQ":7}},{"as_of":S[2],"cash_usd":"0","holdings":{"QQQ":10,"TQQQ":7}},{"as_of":S[4],"cash_usd":"0","holdings":{"QQQ":10,"TQQQ":7}}]
d=f.day_of(S[4],sn,{"QQQ":{S[4]:D(1)},"TQQQ":{S[4]:D(1)}},[a,q],S[4],N); t('두 상품이 잇달아 나뉘어도 이미 바뀐 쪽을 두 번 곱하지 않음', d["qty"]=={"QQQ":10,"TQQQ":14} and d["equity"] is None and d["why"]=="SPLIT:"+S[4])
sn[2]["holdings"]={"QQQ":10,"TQQQ":14}; d=f.day_of(S[4],sn,{"QQQ":{S[4]:D(1)},"TQQQ":{S[4]:D(1)}},[a,q],S[4],N); t('그날 바로 바뀌었으면 그대로 잼', d["qty"]=={"QQQ":10,"TQQQ":14} and d["equity"]==24 and d["why"] is None)
sn=[{"as_of":S[2],"cash_usd":"0","holdings":{"TQQQ":8}}]+[{"as_of":x,"cash_usd":"4","holdings":{"TQQQ":8}} for x in (S[4],'2027-03-19','2027-03-20')]
z=[f.day_of(x,sn,{"TQQQ":{x:D(1)}},[a],'2027-03-20',N) for x in (S[4],'2027-03-19','2027-03-20')]; t('분할한 날 반을 팔아 수량이 우연히 같으면 14일 뒤부터는 그 수량으로 잼(영영 못 재지 않음)', [i["equity"] for i in z]==[None,None,12] and z[2]["qty"]=={"TQQQ":8} and z[2]["why"] is None)
print('%d개 가운데 %d개 통과'%(len(ok),sum(ok)))
