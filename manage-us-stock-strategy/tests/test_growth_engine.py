"""engine-3x test 1: the prototype's checks (docs/claude/engine-3x/test_growth_engine.py, edition 6) on the ported module.

The check lines are the prototype's, word for word, so the two files can be compared; only the frame is unittest and
RULES (the prototype's example values) lives here, not in the company code. The two checks on real prices since 1995
need price files that are not in the repository: set GROWTH_ENGINE_PRICE_DATA to their folder (px/_SOX.json,
px/_NDX.json, gate_sox.npy), otherwise they are skipped. All other inputs are synthetic. TEST_ONLY.
"""

from __future__ import annotations

import io
import json
import os
import random
import sys
import tokenize
import unittest
from decimal import Decimal as D
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import growth_engine as g  # noqa: E402

RULES = {"boost": "TQQQ", "base": "QQQ", "ceiling_total": 3.0, "sma_sessions": 200, "near_average": 0.005,
         "cash_left": 0.02, "freed_days": 5, "due_limit": 3, "exit_order": "MOC", "stop": 0.4}
PRICE_DATA = os.environ.get("GROWTH_ENGINE_PRICE_DATA")

S=['2027-01-%02d'%i for i in range(4,30)]
RU=lambda **k: dict(RULES,**k)
def st(stop=0.4,rules=None,**k): return dict({"date":S[0],"goal":D(1000),"confirms":[],"rules":rules or [{"date":S[0],"values":RU(stop=stop)}]},**k)
def day(i,q,eq=100,**k): return dict({"session":S[i],"qty":q,"equity":None if eq is None else D(eq),"deposit":D(0),"tax_due":D(0),"allowed":True},**k)   # allowed 기본값 = 할 일대로 산 것
def to(i,w=None,cash=0,gate=True,pauses=(),**k): return dict({"session":S[i],"held":sorted(w or {}),"cash":None if cash is None else D(str(cash)),"gate":gate,"pauses":list(pauses),"data_problems":[]},**k)
U=[("2026-12-31","UP",None)]; DN=[("2026-12-31","DOWN",None)]; NO=[("2026-11-30","UP",None),("2026-12-31",None,"CLOSE_MISSING")]
def ev(s,d,v,x,p=None,u=None):   # u = 정책 값. 안 주면 시작 기록과 같은 것(바꾼 적 없음)
    same=RULES if s is None or g.start_problems(s) else s["rules"][-1]["values"]
    return g.evaluate(start=s,days=d,verdicts=v,today=x,prev=p,policy=u or same)
CR=g.clean_rules(RULES)
def ev6(s,d,v,x,cells=(),u=None):
    same=RULES if s is None or g.start_problems(s) else s["rules"][-1]["values"]
    return g.evaluate(start=s,days=d,verdicts=v,today=x,prev=cells[-1] if cells else None,policy=u or same,records=g.records_of(cells,CR))
AB={"AA":.5,"BB":.4}
NR = [("2026-12-31", "DOWN", None, True)]  # a DOWN close near the average


class PrototypeChecks(unittest.TestCase):
    """The prototype's t(name, condition) as one subTest each."""

    def t(self, name, condition):
        with self.subTest(name):
            self.assertTrue(condition)

    def test_state_table_todo_words_and_month_verdicts(self):
        t = self.t
        r=ev(None,[],U,to(0,AB,.1)); t('시작 기록 없고 산 적 없음 = 꺼짐, 아무것도 안 바꿈', r['state']=='OFF' and not (r['suppress_new_buys'] or r['qqq_cap_exempt'] or r['ceiling_total'] or r['switch_due'] or r['line'] or r['measured_apart']))
        r=ev(None,[],U,to(0,{"TQQQ":1.})); none=lambda r: not (r['ceiling_total'] or r['qqq_cap_exempt'] or r['gate_exempt_buy'] or r['measured_apart'] or r['buy'])
        t('시작 기록 없이 3배를 들고 있으면 상태 모름, 예외를 하나도 안 줌(지금 경보가 그대로 울림)', r['state']=='UNKNOWN' and not r['switch_due'] and none(r) and '시작 기록 없이' in r['line'])
        r=ev(None,[],DN,to(0,{"TQQQ":1.},gate=False,pauses=['x'])); t('시작 기록이 없어도 월말 아래면 3배 팔기만 알림(QQQ 관문 예외는 없음)', r['sell_all']==['TQQQ'] and r['switch_due'] and none(r))
        d0=[day(0,{"AA":1,"BB":1})]
        r=ev(st(),d0,U,to(0,AB,.1)); t('조건이 다 맞으면 다른 것 모두 팔고 3배, 새 매수 멈춤', r['state']=='BOOST' and r['sell_all']==['AA','BB'] and r['buy']=='TQQQ' and r['suppress_new_buys'] and r['ceiling_total'] is None)
        for n,v,k in (('월말 아래',DN,{}),('월말 못 잼',NO,{}),('관문 닫힘',U,dict(gate=False)),('관문 못 잼',U,dict(gate=None)),('검토선 멈춤',U,dict(pauses=['L6'])),('멈춤을 못 읽음',U,dict())):
            x=to(0,AB,.1,**k)
            if n=='멈춤을 못 읽음': x['pauses']=None
            r=ev(st(),d0,v,x); t('%s이면 대기, 지금 규칙 그대로'%n, r['state']=='WAIT' and not r['switch_due'] and not r['suppress_new_buys'] and not r['qqq_cap_exempt'])
        sold=[day(0,{"AA":1}),day(1,{},None)]
        r=ev(st(),sold,U,to(1,{},1)); t('판 다음 날 = 3배 살 차례', r['buy']=='TQQQ' and not r['sell_all'])
        r=ev(st(),sold,U,to(1,{},1,gate=False)); t('첫 켜기에서 팔고 관문이 닫히면 현금으로 대기(예외 안 씀)', r['state']=='WAIT' and r['gate_exempt_buy'] is None and not r['switch_due'])
        H=[day(0,{"AA":1}),day(1,{},None),day(2,{"TQQQ":10})]
        r=ev(st(),H,U,to(2,{"TQQQ":.99},.01,gate=False,pauses=['x'])); t('켠 뒤에는 관문이 닫혀도 그대로 듦', r['state']=='BOOST' and not r['switch_due'] and r['ceiling_total']==3.0)
        r=ev(st(),H,U,to(2,{"TQQQ":.5,"AA":.4},.1)); t('다른 것이 남으면 안 갈아탐', r['sell_all']==['AA'] and r['buy']=='TQQQ')
        r=ev(st(),H,U,to(2,{"TQQQ":.5,"AA":.4},.1,gate=False)); t('일부만 산 뒤 관문이 닫히면 산 것은 두고 더 팔지도 사지도 않음', not r['switch_due'] and r['ceiling_total']==3.0)
        r=ev(st(),H,DN,to(2,{"TQQQ":1.},gate=False,pauses=['x'],data_problems=['CLOSE_MISSING'])); t('월말 아래면 관문·멈춤·자료 이상이 있어도 QQQ로', r['sell_all']==['TQQQ'] and r['buy']=='QQQ' and r['gate_exempt_buy']=='QQQ' and r['ceiling_total'] is None)
        B=H+[day(3,{},None)]
        r=ev(st(),B,DN,to(3,{},1,gate=False)); t('갈아타는 중(현금) = QQQ 살 차례, 관문 예외', r['state']=='SWITCHING' and r['buy']=='QQQ' and r['gate_exempt_buy']=='QQQ')
        C=B+[day(4,{"QQQ":5})]
        r=ev(st(),C,DN,to(4,{"QQQ":1.},gate=False)); t('1배, 할 일 없음', r['state']=='BASE' and not r['switch_due'] and r['gate_exempt_buy'] is None and r['suppress_new_buys'])
        r=ev(st(),C,U,to(4,{"QQQ":1.},gate=False)); t('위로 돌아와도 관문이 닫혀 있으면 1배', r['state']=='BASE' and not r['switch_due'])
        r=ev(st(),C,U,to(4,{"QQQ":1.})); t('위 + 관문 열림 = 다시 3배로', r['sell_all']==['QQQ'] and r['buy']=='TQQQ')
        r=ev(st(),C+[day(5,{},None)],U,to(5,{},1,gate=False)); t('QQQ를 팔았는데 관문이 닫히면 QQQ로 돌아감', r['buy']=='QQQ' and r['gate_exempt_buy']=='QQQ')
        L=H+[day(3,{"TQQQ":1})]+[day(4,{"TQQQ":1,"QQQ":5})]
        r=ev(st(),L,DN,to(4,{"TQQQ":.1,"QQQ":.9})); t('찌꺼기가 1주라도 남으면 매일 안 갈아탐', r['sell_all']==['TQQQ'] and r['switch_due'])
        r=ev(st(),H[:2]+[day(2,{"TQQQ":10}),day(3,{"TQQQ":10},39)],U,to(3,{"TQQQ":1.})); t('끄는 선(기준의 0.4 이하)에 닿으면 멈춤, QQQ로', r['state']=='HALTED' and r['buy']=='QQQ')
        Z=H+[day(3,{"TQQQ":10},39),day(4,{},None),day(5,{"QQQ":9},200),day(6,{"QQQ":9},300)]
        r=ev(st(),Z,U,to(6,{"QQQ":1.})); t('멈춘 뒤 돈이 다시 늘어도 스스로 안 풀림', r['state']=='HALTED' and not r['switch_due'])
        r=ev(st(confirms=[{"kind":"REARM_NEW_BASE","date":S[6]}]),Z,U,to(6,{"QQQ":1.})); t('사장이 새 기준으로 풀면 다시 켤 수 있음', r['state']=='BOOST' and r['stop_ratio']==1.0)
        r=ev(st(confirms=[{"kind":"REARM_NEW_BASE","date":S[2]}]),Z,U,to(6,{"QQQ":1.})); t('멈추기 전 날짜의 확인으로는 안 풀림', r['state']=='HALTED')
        W=[d for d in Z if d["session"]!=S[4]]; W[-2]=day(5,{"QQQ":9},None)
        r=ev(st(confirms=[{"kind":"REARM_NEW_BASE","date":S[4]}]),W,U,to(6,{"QQQ":1.})); t('휴장일에 푼 것도, 다음 날 총자산이 미확정이어도 그다음 확정일에 풀림', r['state']=='BOOST' and r['stop_ratio']==1.0)
        r=ev(st(stop=None),H+[day(3,{"TQQQ":10},5)],U,to(3,{"TQQQ":1.})); t('끄는 선이 없음이면 멈추지 않음', r['state']=='BOOST')
        r=ev(st(),H+[day(3,{"TQQQ":10},60,deposit=D(60))],U,to(3,{"TQQQ":1.})); t('입금은 기준에 더함(60/160 → 멈춤)', r['state']=='HALTED')
        r=ev(st(),H+[day(3,{"TQQQ":10},None)],U,to(3,{"TQQQ":1.})); t('총자산 미확정인 날은 끄는 선을 안 재고 알림', r['state']=='BOOST' and '끄는 선을 못 잼' in r['line'])
        r=ev(st(),H+[day(3,{"TQQQ":10},1100,tax_due=D(200))],U,to(3,{"TQQQ":1.})); t('세금 빼면 모자라면 목표 도달 아님', r['state']=='BOOST')
        r=ev(st(),H+[day(3,{"TQQQ":10},1100,tax_due=None)],U,to(3,{"TQQQ":1.})); t('세금을 못 구하면 근처라고만', r['state']=='BOOST' and '세금' in r['line'])
        r=ev(st(),H+[day(3,{"TQQQ":10},1300,tax_due=D(200)),day(4,{"TQQQ":10},700)],U,to(4,{"TQQQ":1.})); t('목표에 닿으면 다시 내려와도 도달로 남고 배수 끄기', r['state']=='GOAL' and r['buy']=='QQQ')
        r=ev(st(stopped=S[3]),H+[day(3,{"TQQQ":10})],U,to(3,{"TQQQ":1.},gate=False)); t('정지 = QQQ로 돌아오라고 함', r['state']=='OFF' and r['buy']=='QQQ' and r['gate_exempt_buy']=='QQQ')
        r=ev(st(stopped=S[3]),H+[day(3,{"TQQQ":10}),day(4,{},None),day(5,{"QQQ":9}),day(6,{"AA":3})],U,to(6,{"AA":1.})); t('정지 뒤 한 번 돌아왔으면 엔진은 끝(예외도 끝)', r['state']=='OFF' and not r['switch_due'] and not r['qqq_cap_exempt'] and not r['suppress_new_buys'])
        for b in ({"date":S[0]},st(goal=D(0)),st(stop=2),st(rules=[{"date":S[3],"values":RU()}]),st(rules=[{"date":S[0],"values":{}}]),st(confirms=[{"kind":"X","date":S[0]}]),[]):
            r=ev(b,d0,U,to(0,AB,.1)); t('시작 기록이 이상하면 켜지 않고 상태 모름', r['state']=='UNKNOWN' and not r['switch_due'] and not r['suppress_new_buys'])
        r=ev(st(),H+[dict(day(3,{}),qty=None),day(4,{"TQQQ":10})],U,to(4,{"TQQQ":1.})); t('하루 못 읽었어도 다음 날 수량이 나오면 이어 감', r['state']=='BOOST' and not r['problems'])
        r=ev(st(),H+[dict(day(3,{}),qty=None)],U,to(3,{"TQQQ":1.},.5)); t('마지막 날 장부를 못 읽으면 상태 모름, 든 것은 그대로, 더 안 삼', r['state']=='UNKNOWN' and not r['switch_due'] and r['ceiling_total']==3.0)
        a=lambda d: g.standing(start=st(confirms=[{"kind":"THESIS_OK","date":S[2]},{"kind":"THESIS_OK","date":S[4]}]),days=C,verdicts=U,held=[],session=S[d],policy=RULES)['thesis_ok_on']
        t('테제 훼손 확인은 날짜로만 넘김(오늘까지의 가장 늦은 것), 관문은 rrec1이 정함', (a(1),a(3),a(5))==(None,S[2],S[4]))
        G2=H+[day(3,{"TQQQ":10},1100,tax_due=None),day(4,{"TQQQ":10},900,tax_due=None)]
        r=ev(st(confirms=[{"kind":"GOAL_OK","date":S[4]}]),G2,U,to(4,{"TQQQ":1.})); a=r['state']=='GOAL' and r['buy']=='QQQ'
        r=ev(st(confirms=[{"kind":"GOAL_OK","date":S[1]}]),G2,U,to(4,{"TQQQ":1.})); t('목표 근처에서 사장이 세금을 확인하면 도달, 닿기 전 날짜의 확인은 안 통함', a and r['state']=='BOOST')
        r=ev(st(),H,U,to(2,{"TQQQ":.5,"AA":.4},.1)); t('알림 글에 다른 종목 이름이 없음', '다른 종목(종가 지정가) 모두 팔기 뒤 TQQQ 사기(종가 지정가)' in r['line'] and 'AA' not in r['line'])
        # 2판에서 더한 것(검토 10건)
        r=ev(st(),H,U,to(2,{"TQQQ":1.},None)); a=ev(st(),H,DN,to(2,{"TQQQ":1.},None)); t('총자산 미확정인 날: 든 것은 그대로, 끄기는 팔 것만 알림', not r['switch_due'] and r['ceiling_total']==3.0 and a['sell_all']==['TQQQ'] and a['buy'] is None and '확정된 뒤' in a['line'])
        r=ev(st(),d0,U,to(0,AB,None)); t('총자산 미확정인 날에는 새로 켜지 않음', r['state']=='WAIT' and not r['switch_due'])
        no=lambda i,q,eq=100,**k: day(i,q,eq,allowed=False,**k)
        X=[no(0,{"AA":1}),no(1,{"AA":1,"TQQQ":5}),no(2,{"AA":1,"TQQQ":5})]
        r=ev(st(),X,U,to(2,{"AA":.5,"TQQQ":.5})); t('할 일에 없이 산 3배: 상태 모름, 예외 0, 끄는 선도 안 셈', r['state']=='UNKNOWN' and not r['switch_due'] and none(r) and r['stop_ratio'] is None and '할 일에 없던' in r['line'])
        r=ev(st(),X,DN,to(2,{"AA":.5,"TQQQ":.5})); t('그 3배도 월말 아래면 팔기만', r['sell_all']==['TQQQ'] and none(r))
        r=ev(st(),X+[no(3,{"AA":1})],U,to(3,{"AA":.5},.5,gate=False)); t('그 3배를 다 팔면 스스로 풀려 대기로', r['state']=='WAIT' and not r['problems'])
        r=ev(st(confirms=[{"kind":"UNKNOWN_OK","date":S[2]}]),X[:2]+[no(2,{"AA":1,"TQQQ":5},None),no(3,{"AA":1,"TQQQ":5},50),no(4,{"AA":1,"TQQQ":5},30)],U,to(4,{"AA":.5,"TQQQ":.5},gate=False)); t('사장이 받아들이면 그 뒤 첫 확정 총자산이 기준(30/50)', r['state']=='BOOST' and r['stop_ratio']==.6 and r['ceiling_total']==3.0)
        r=ev(st(confirms=[{"kind":"UNKNOWN_OK","date":S[0]}]),X,U,to(2,{"AA":.5,"TQQQ":.5})); t('사기 전 날짜의 확인으로는 안 받아들임', r['state']=='UNKNOWN' and none(r))
        r=ev(st(),[no(0,{"TQQQ":5}),no(1,{"TQQQ":5})],U,to(1,{"TQQQ":1.})); t('시작 전부터 든 3배도 같음', r['state']=='UNKNOWN' and none(r))
        r=ev(st(),H+[no(3,{"TQQQ":14})],U,to(3,{"TQQQ":1.})); t('이미 3배로 서 있을 때 더 산 것은 문제로 안 침', r['state']=='BOOST' and not r['problems'])
        V2=[("2026-12-31","UP",None),(S[4],"DOWN",None),(S[8],"UP",None)]
        Y=H+[day(i,{"TQQQ":10}) for i in range(3,5)]+[no(i,{"TQQQ":1,"QQQ":5}) for i in range(5,10)]
        r=ev(st(),Y,V2,to(9,{"TQQQ":.01,"QQQ":.98},gate=False)); t('찌꺼기 1주를 든 채 다음 월말이 위로 바뀌어도 3배로 치지 않음', r['sell_all']==['TQQQ'] and r['ceiling_total'] is None)
        Y2=H+[day(i,{"TQQQ":10}) for i in range(3,5)]+[no(i,{"TQQQ":10}) for i in range(5,9)]
        r=ev(st(),Y2,V2,to(8,{"TQQQ":1.})); a=ev(st(),Y2+[day(9,{"TQQQ":10})],V2,to(9,{"TQQQ":1.},gate=False)); t('안 팔고 버티다 위로 바뀌고 관문도 열리면 다음 날부터 다시 3배', r['target']=='TQQQ' and r['ceiling_total'] is None and a['ceiling_total']==3.0)
        P1=[day(0,{"AA":1}),day(1,{}),day(2,{"TQQQ":5})]
        r=ev(st(),P1,U,to(2,{"TQQQ":.5},.5,gate=False)); t('첫 켜기에서 절반만 사고 관문이 닫힘: 현금으로 기다리고 매일 알림', r['buy'] is None and r['idle_cash'] and '남은 현금' in r['line'])
        P2=C+[day(5,{}),day(6,{"TQQQ":5})]
        r=ev(st(),P2,U,to(6,{"TQQQ":.5},.5,gate=False)); a=ev(st(),P2,U,to(6,{"TQQQ":.5},.5,gate=None)); t('QQQ에서 갈아타다 절반만 샀으면 남은 돈은 QQQ로, 관문을 못 잰 날은 기다림', r['buy']=='QQQ'==r['gate_exempt_buy'] and r['ceiling_total']==3.0 and a['buy'] is None)
        P3=H+[day(3,{"TQQQ":4,"QQQ":3}),day(4,{"QQQ":3})]
        r=ev(st(),P3,DN,to(4,{"QQQ":.6},.4,gate=False)); a=ev(st(),P3+[day(i,{"QQQ":3}) for i in range(5,10)],DN,to(9,{"QQQ":.6},.4,gate=False)); t('끄기를 두 번에 나눠 팔아도 뒤에 판 돈까지 QQQ로, 닷새가 지나면 예외 끝', r['buy']=='QQQ' and a['buy'] is None and a['idle_cash'])
        r=ev(st(),B,U,to(3,{},1,gate=None)); t('현금인데 관문을 못 잰 날은 QQQ를 사지 않고 기다림', r['state']=='SWITCHING' and not r['switch_due'] and '기다림' in r['line'])
        o=ev(st(),H,DN,to(2,{"TQQQ":1.})); c=g.carry(o,S[3]); e=g.carry(ev(st(),C,U,to(4,{"QQQ":1.})),S[5]); t('계산이 실패한 날: 끄기만 옮기고 사기·예외는 뺌', c['switch_due'] and c['sell_all']==['TQQQ'] and none(c) and not c['fresh'] and 'TQQQ' in c['line'] and not e['switch_due'] and 'TQQQ 사기를 미룸' in e['line'] and not g.carry(e,S[6])['line'] and g.carry(None,S[0]) is None)
        # 3판에서 더한 것(둘째 검토 8건 가운데 시제품 몫)
        on=ev(st(),d0,U,to(0,AB,.1)); r=ev(st(),sold,U,to(1,{},1,gate=False),on); a=ev(st(),sold,U,to(1,{},1,gate=False),r); t('어제 알린 켜기를 거두면 그날 한 번 알림', r['line'].startswith('지수 엔진: 켜기 거둠') and '관문 닫힘' in r['line'] and a['line'] is None)
        o=ev(st(),C,U,to(4,{"QQQ":1.})); r=ev(st(),C+[day(5,{"QQQ":5})],U,to(5,{"QQQ":1.},gate=False),o); t('QQQ에서 켜려다 거둔 것도 알림', '켜기 거둠' in r['line'] and not r['switch_due'])
        r=ev(st(),H,U,to(2,{"TQQQ":.99},.01,gate=False),ev(st(),sold,U,to(1,{},1))); t('다 산 뒤에는 거뒀다고 하지 않음', r['line'] is None)
        Q=H+[day(3,{},39),day(4,{"QQQ":5},39)]
        r=ev(st(),Q,DN,to(4,{"QQQ":1.}),o); a=ev(st(),Q+[day(5,{"QQQ":5},39)],DN,to(5,{"QQQ":1.}),r); t('판 날 값이 늦게 확정돼 멈춤이 잡혀도 처음 한 번은 알림', '멈춤' in r['line'] and r['state']=='HALTED' and a['line'] is None)
        r=ev(st(confirms=[{"kind":"UNKNOWN_OK","date":S[6]}]),H+[day(3,{},50),day(4,{"QQQ":5},50),no(5,{"TQQQ":5},50),no(6,{"TQQQ":5},50),no(7,{"TQQQ":5},38)],U,to(7,{"TQQQ":1.})); t('받아들임은 이미 있는 기준을 안 지움(38/100 → 멈춤)', r['state']=='HALTED' and r['stop_ratio']==.38)
        r=ev(st(confirms=[{"kind":"UNKNOWN_OK","date":S[5]}]),Z,U,to(6,{"QQQ":1.})); t('받아들임으로는 멈춤이 안 풀림', r['state']=='HALTED')
        G0=[dict(day(0,{}),qty=None)]+[day(i,{"QQQ":5}) for i in range(1,4)]
        r=ev(st(),G0,U,to(3,{"QQQ":1.})); a=ev(st(),[day(i,{"QQQ":5}) for i in range(2,4)],U,to(3,{"QQQ":1.})); c=ev(st(confirms=[{"kind":"UNKNOWN_OK","date":S[3]}]),G0,U,to(3,{"QQQ":1.},gate=False)); t('장부 앞부분이 비면 멈췄던 것을 모르므로 켜지 않고 상태 모름, 사장이 받아들이면 풀림', r['state']==a['state']=='UNKNOWN' and not r['switch_due'] and not a['switch_due'] and c['state']=='BASE' and not c['problems'])
        P4=B+[day(4,{"QQQ":5}),day(5,{"QQQ":5},150,deposit=D(50))]
        r=ev(st(),P4,DN,to(5,{"QQQ":.67},.33,gate=False)); t('새로 넣은 돈에는 관문 예외가 없음, 남은 현금은 한 번 알림', r['buy'] is None and r['idle_cash'] and '기다림' in r['line'])
        r=ev(st(),B+[day(4,{},150,deposit=D(50))],DN,to(4,{},1,gate=False)); t('갈아타는 중에 넣은 돈은 빼고 사라고 함', r['buy']=='QQQ' and '새로 넣은 돈은 빼고' in r['line'])
        r=ev(st(),C+[no(5,{"QQQ":5,"TQQQ":2}),no(6,{"QQQ":5})],DN,to(6,{"QQQ":.8},.2,gate=False)); t('할 일 없이 산 3배를 판 돈에는 예외가 없음', r['buy'] is None)
        o=ev(st(),H,U,to(2,{"TQQQ":1.})); n2=ev(st(),H+[day(3,{"TQQQ":10})],V2[:1]+[(S[3],"DOWN",None)],to(3,{"TQQQ":1.}),o); t('오늘 계산이 나온 뒤 실패하면 오늘 것을 옮겨야 끄기가 남음', g.carry(n2,S[3])['switch_due'] and not g.carry(o,S[3])['switch_due'])
        # 월말 판정
        ss=['%03d'%i for i in range(400)]; cl={s:D(100) for s in ss}; c2=dict(cl,**{'399':D('100.01')}); c3={k:v for k,v in c2.items() if k!='250'}
        t('같으면 아래, 조금이라도 높으면 위, 하루 빠지면 못 잼, 200일이 안 되면 못 잼', [g.month_verdicts(c,ss,['100','399'],'399',CR) for c in (cl,c2,c3)]==[[('100',None,'HISTORY_SHORT',False),('399',x,y,z)] for x,y,z in (('DOWN',None,True),('UP',None,True),(None,'CLOSE_MISSING',False))])
        # 4판에서 더한 것: 할 일 글(끄는 주문, 며칠째, 종가 확인)과 설정값
        n5=lambda p: g.month_verdicts(dict(cl,**{'399':D(p)}),ss,['399'],'399',CR)[0]
        t('0.5% 경계: 평균에서 0.5% 안이면 확인 필요, 넘으면 아님(위·아래 양쪽)', [n5(p)[1::2] for p in ('100.50','100.51','99.50','99.49')]==[('UP',True),('UP',False),('DOWN',True),('DOWN',False)])
        NR=[("2026-12-31","DOWN",None,True)]
        r=ev(st(),H,NR,to(2,{"TQQQ":1.})); a=ev(st(),H,DN,to(2,{"TQQQ":1.})); t('평균에 가까우면 할 일은 그대로 내고 종가 확인을 붙임', r['near_average'] and '종가 확인 필요' in r['line'] and r['sell_all']==['TQQQ']==a['sell_all'] and not a['near_average'] and '확인 필요' not in a['line'])
        w={k:ev(st(rules=[{"date":S[0],"values":RU(exit_order=k)}]),H,DN,to(2,{"TQQQ":1.}))['line'] for k in g.EXIT_WORDS}; t('끄는 주문 글 셋, 영문 주문 이름 없음, 켜기에는 안 붙음', all(g.EXIT_WORDS[k] in v and not any(z in v for z in ('MOC','LOC')) for k,v in w.items()) and '무조건' not in ev(st(),d0,U,to(0,AB,.1))['line'])
        p,seq=None,[]
        for i in range(2,7): p=ev(st(),H+[day(j,{"TQQQ":10}) for j in range(3,i+1)],DN,to(i,{"TQQQ":1.}),p); seq.append((p['due_day'],'기한 지남' in p['line'],'일째' in p['line']))
        same=ev(st(),H+[day(j,{"TQQQ":10}) for j in range(3,7)],DN,to(6,{"TQQQ":1.}),p); t('1·2·3·4·5일째, 넷째 날부터 기한 지남, 같은 날 다시 돌리면 안 올라감', seq==[(1,False,False),(2,False,True),(3,False,True),(4,True,True),(5,True,True)] and same['due_day']==5)
        c=g.carry(p,S[7]); e=g.carry(c,S[8]); a=ev(st(),C,U,to(4,{"QQQ":1.}),ev(st(),H,DN,to(2,{"TQQQ":1.}))); t('실패한 날에도 며칠째와 끄는 주문이 남고, 끄기에서 켜기로 바뀌면 1부터', (c['due_day'],e['due_day'],a['due_day'])==(6,7,1) and '종가에 무조건' in c['line'] and '6일째 3거래일 기한 지남' in c['line'])
        # 5판에서 더한 것(조언 8건 가운데 시제품 몫)
        HB=ev(st(),H,U,to(2,{"TQQQ":1.})); c=g.carry(HB,S[3]); e=g.carry(c,S[4]); t('3배를 든 날 계산이 실패하면 판정을 못 했다고 날마다 알림(팔라고는 안 함), 1배면 조용함', HB['line'] is None and all('판정을 못 함' in q['line'] and '200일 평균을 직접' in q['line'] and not q['switch_due'] for q in (c,e)) and g.carry(ev(st(),C,DN,to(4,{"QQQ":1.})),S[5])['line'] is None)
        r=ev(st(paused=S[1]),d0,U,to(0,AB,.1)); a=ev(st(paused=S[1]),H,DN,to(2,{"TQQQ":1.})); b=ev(st(paused=S[1]),B,DN,to(3,{},1,gate=False)); c=ev(st(paused=S[1]),H,U,to(2,{"TQQQ":1.})); t('엔진만의 새로 사기 멈춤: 3배를 안 사고, 끄기와 QQQ로 돌아가기는 그대로, 든 것은 안 팖', r['state']=='WAIT' and a['sell_all']==['TQQQ'] and a['buy']=='QQQ'==b['buy'] and c['state']=='BOOST' and not c['switch_due'])
        r=ev(st(paused=S[1]),sold,U,to(1,{},1),ev(st(),sold,U,to(1,{},1))); t('멈춤을 누르면 켜기를 거뒀다고 알림', '켜기 거둠' in r['line'] and '사장이 새로 사기를 멈춤' in r['line'])
        LG=lambda *x: [{"date":S[i],"values":RU(**v)} for i,v in x]
        Z5=H+[day(3,{"TQQQ":10},39),day(4,{},None),day(5,{"QQQ":9},45),day(6,{"QQQ":9},45)]
        r=[ev(st(),Z5,U,to(6,{"QQQ":1.}),None,RU(stop=k)) for k in (0.3,None)]; t('끄는 선을 정책에서만 바꾸면 멈춤이 안 풀리고 상태 모름', all(x['state']=='HALTED' and x['buy'] is None and 'RULES_CHANGED' in x['problems'] and '설정값이' in x['line'] for x in r))
        r=ev(st(rules=LG((0,{}),(6,dict(stop=0.3)))),Z5,U,to(6,{"QQQ":1.})); a=ev(st(rules=LG((0,{}),(6,dict(stop=0.3))),confirms=[{"kind":"REARM_NEW_BASE","date":S[6]}]),Z5,U,to(6,{"QQQ":1.})); t('사장이 새 선을 확인해도 지난 멈춤은 남고, 다시 켜기는 따로 확인해야 함', r['state']=='HALTED' and not r['problems'] and a['state']=='BOOST')
        r=ev(st(rules=LG((0,dict(stop=0.3)),(3,dict(stop=0.4)))),H+[day(3,{"TQQQ":10},39)],U,to(3,{"TQQQ":1.})); a=ev(st(rules=LG((0,dict(stop=0.3)),(4,dict(stop=0.4)))),H+[day(3,{"TQQQ":10},39)],U,to(3,{"TQQQ":1.}),None,RU(stop=0.3)); t('새 선은 확인한 날부터 잼', r['state']=='HALTED' and a['state']=='BOOST')
        RQ=RU(boost="QLD"); r=ev(st(),H,DN,to(2,{"TQQQ":1.}),None,RQ); a=ev(st(),H,U,to(2,{"TQQQ":1.}),None,RQ); b=ev(st(rules=LG((0,{}),(2,dict(boost="QLD")))),H,DN,to(2,{"TQQQ":1.})); t('든 채로 상품 이름을 바꿔도 옛 상품 팔기는 나오고, 새 상품은 안 삼', r['sell_all']==b['sell_all']==['TQQQ'] and r['buy']=='QQQ' and a['state']=='UNKNOWN' and a['buy'] is None and a['ceiling_total']==3.0 and b['problems']==['RULES_CHANGED'])
        r=ev(st(),d0,U,to(0,AB,.1),None,RU(stop=0.3)); t('설정값이 다르면 켜지 않음', r['state']=='UNKNOWN' and not r['switch_due'])
        def bad_(v):
            try: g.clean_rules(v); return False
            except ValueError: return True
        t('정책 값: 실수도 받고, 하나라도 빠지거나 이상하면 기본값 없이 멈춤', all(bad_({a:b for a,b in RULES.items() if a!=k}) for k in RULES) and all(bad_(RU(**v)) for v in (dict(stop=1.2),dict(stop=0),dict(exit_order='MOCX'),dict(ceiling_total=0),dict(ceiling_total='nan'),dict(sma_sessions=200.0),dict(due_limit=True),dict(boost='QQQ'),dict(boost=None))) and g.clean_rules(json.loads(json.dumps(RULES)))==CR and g.clean_rules(g.plain(CR))==CR)
        a=ev(st(),H,DN,to(2,{"TQQQ":1.})); b=ev(st(),B,DN,to(3,{},1),a); c=g.carry(b,S[4]); d=ev(st(),B+[day(4,{}),day(5,{})],DN,to(5,{},1),c); e=ev(st(),B+[day(4,{},None)],DN,to(4,{},None),b); f=ev(st(),B+[day(4,{},None),day(5,{"QQQ":5})],DN,to(5,{"QQQ":1.}),e)
        t('사는 중에 실패한 날이나 총자산 미확정이 끼어도 며칠째가 안 끊기고, 다 옮기면 끝', [x['due_day'] for x in (a,b,c,d,e,f)]==[1,2,3,4,3,0] and c['line'].endswith('QQQ 사기를 미룸'))
        o=ev(st(),d0,U,to(0,AB,.1)); c=g.carry(o,S[1]); r=ev(st(),[day(i,{"AA":1}) for i in range(3)],U,to(2,AB,.1,gate=False),c); a=ev(st(),[day(i,{"AA":1}) for i in range(4)],U,to(3,AB,.1,gate=False),r); t('켜기 할 일 뒤에 실패한 날이 끼어도 거둔 것을 한 번 알림', '켜기 거둠' in r['line'] and a['line'] is None)
        LP={"TQQQ":2.9,"QQQ":1.3,"AA":4.1}; r=ev(st(),C,U,to(4,{"QQQ":1.},limit_pct=LP)); a=ev(st(),B,DN,to(3,{},1,limit_pct=LP)); b=ev(st(),H,DN,to(2,{"TQQQ":1.},limit_pct=LP)); c=ev(st(),d0,U,to(0,{"AA":.9},.1,limit_pct=LP)); t('살 값·팔 값의 폭을 비율로만 적음, 무조건 파는 상품에는 안 적음, 다른 종목은 칸에만', '전날 종가 -1.3%까지' in r['line'] and '전날 종가 +2.9%까지' in r['line'] and '전날 종가 +1.3%까지' in a['line'] and set(b['limit_pct'])=={"QQQ"} and c['limit_pct']=={"AA":4.1,"TQQQ":2.9} and '4.1' not in c['line'])
        q=[100.0]
        for i in range(60): q.append(q[-1]*(1.01 if i%2 else .99))
        t('폭 = 60일 하루 흔들림 x 배수, 자료가 모자라면 안 냄', g.limit_pct(q,1)==1.0 and g.limit_pct(q,.5)==.5 and g.limit_pct(q[1:],1) is None)

    def test_what_was_announced_stays_when_its_data_goes_missing(self):
        t = self.t
        none=lambda r: not (r['ceiling_total'] or r['qqq_cap_exempt'] or r['gate_exempt_buy'] or r['measured_apart'] or r['buy'])
        sold=[day(0,{"AA":1}),day(1,{},None)]
        H=[day(0,{"AA":1}),day(1,{},None),day(2,{"TQQQ":10})]
        # 6판에서 더한 것(따로 검사에서 나온 M1): 이미 나온 판정·멈춤·도달·팔기는 자료가 뒤에 빠져도 남는다
        UD=[("2026-11-30","UP",None),("2026-12-31","DOWN",None)]; UX=[("2026-11-30","UP",None),("2026-12-31",None,"CLOSE_MISSING")]; XX=[("2026-11-30",None,"CLOSE_MISSING"),("2026-12-31",None,"CLOSE_MISSING")]
        H3=H+[day(3,{"TQQQ":10})]; H4=H3+[day(4,{"TQQQ":10})]
        c1=ev6(st(),H,UD,to(2,{"TQQQ":1.}))
        for n,v in (('지난 종가 하나가 빠짐',UX),('종가 파일 전체를 못 씀',XX)):
            r=ev6(st(),H3,v,to(3,{"TQQQ":1.},data_problems=['CLOSE_MISSING:QQQ']),[c1]); a=ev6(st(),H4,UD,to(4,{"TQQQ":1.}),[c1,r])
            t('어제 월말 아래로 팔기가 나온 뒤 %s: 팔기·며칠째가 남고 상한 3.0이 안 열림, 돌아오면 3일째'%n, r['sell_all']==['TQQQ'] and r['due_day']==2 and r['ceiling_total'] is None and '앞서 나온 판정(아래)을 그대로' in r['line'] and a['due_day']==3 and a['sell_all']==['TQQQ'])
        r=ev6(st(),H3,UX,to(3,{"TQQQ":1.}),[]); t('한 번도 못 잰 월말은 지금처럼 들고 기다리며 알림', r['ceiling_total']==3.0 and not r['switch_due'] and '월말 판정 없음' in r['line'])
        DU=[("2026-11-30","DOWN",None),("2026-12-31","UP",None)]; DX=[("2026-11-30","DOWN",None),("2026-12-31",None,"CLOSE_MISSING")]
        c2=ev6(st(),H,DU,to(2,{"TQQQ":1.})); r=ev6(st(),H3,DX,to(3,{"TQQQ":1.}),[c2]); a=ev6(st(),H3+[],DX,to(3,{"TQQQ":1.},.5),[c2])
        t('앞달 아래, 지난달 위로 켠 뒤 지난 종가가 빠짐: 앞달 판정으로 잘못 팔지 않고, 더 사지도 않음', r['ceiling_total']==3.0 and not r['switch_due'] and '판정(위)을 그대로' in r['line'] and a['buy'] is None)
        ZZ=lambda e:[day(0,{"AA":1}),day(1,{},None),day(2,{"TQQQ":10}),day(3,{"TQQQ":10},e)]
        c3=ev6(st(),ZZ(39),U,to(3,{"TQQQ":1.})); r=ev6(st(),ZZ(None)+[day(4,{"TQQQ":10},45)],U,to(4,{"TQQQ":1.}),[c3])
        t('끄는 선에 닿은 날의 총자산이 뒤에 빠져도 멈춤과 팔기가 남음', c3['halted_on']==S[3] and r['state']=='HALTED' and r['sell_all']==['TQQQ'] and r['due_day']==2 and r['ceiling_total'] is None)
        Q9=[day(5,{},None),day(6,{"QQQ":9},45),day(7,{"QQQ":9},45)]
        r=ev6(st(),ZZ(None)+[day(4,{"TQQQ":10},45)]+Q9,U,to(7,{"QQQ":1.}),[c3]); a=ev6(st(confirms=[{"kind":"REARM_NEW_BASE","date":S[7]}]),ZZ(None)+[day(4,{"TQQQ":10},45)]+Q9,U,to(7,{"QQQ":1.}),[c3])
        t('판 뒤에 그날 총자산이 빠져도 3배를 다시 사라고 하지 않음, 사장이 새 기준으로 풀면 풀림', r['state']=='HALTED' and r['buy'] is None and a['buy']=='TQQQ' and a['stop_ratio']==1.0)
        r=ev6(st(),ZZ(90)+[day(4,{"TQQQ":10},90)],U,to(4,{"TQQQ":1.}),[c3]); t('그날 값이 고쳐져 선 위가 되어도 멈춤은 사장이 풀 때까지 남음', r['state']=='HALTED')
        GD=lambda e:[day(0,{"AA":1}),day(1,{},None),day(2,{"TQQQ":10}),day(3,{"TQQQ":10},e,tax_due=None),day(4,{"TQQQ":10},900,tax_due=None)]
        sg=st(confirms=[{"kind":"GOAL_OK","date":S[4]}]); c4=ev6(sg,GD(1100),U,to(4,{"TQQQ":1.})); r=ev6(sg,GD(None)+[day(5,{"QQQ":9},900,tax_due=None)],U,to(5,{"QQQ":1.}),[c4]); t('목표 도달도 그날 값이 빠졌다고 풀리지 않음', c4['goal_on']==S[4] and r['state']=='GOAL' and r['buy'] is None)
        r=ev6({"date":S[0]},[],UD[:1],to(4,{"TQQQ":1.}),[c3]); a=ev6(st(),[day(4,{"TQQQ":10})],U,to(4,{"TQQQ":1.}),[c3]); b=ev6(None,[],U,to(4,{"TQQQ":1.}),[c3]); t('시작 기록이 깨지거나 없어지거나 장부 앞부분을 못 읽어도 나온 팔기는 남고 상한 3.0도 3배 사기도 없음', none(r) and none(b) and all(x['sell_all']==['TQQQ'] and x['ceiling_total'] is None and x['buy']!='TQQQ' for x in (r,a,b)))
        NU=UD+[(S[4],"UP",None)]; r=ev6(st(),H4,NU,to(4,{"TQQQ":1.}),[c1]); t('자료가 다 있는 새 판정이 위면 팔기를 거두고 그 말을 함', not r['sell_all'] and '팔기를 거둠' in r['line'])
        sp=['SPLIT_SUSPECTED:TQQQ:'+S[3]]; c5=ev6(st(),ZZ(33),U,to(3,{"TQQQ":1.},data_problems=sp)); r=ev6(st(),ZZ(99)+[day(4,{"TQQQ":30},99)],U,to(4,{"TQQQ":1.}),[c5])
        t('분할이 의심되는 날의 멈춤은 수량 확인을 앞세우고 굳히지 않음(분할을 적으면 풀림)', c5['state']=='HALTED' and c5['halted_on'] is None and '수량부터 확인' in c5['line'] and r['state']=='BOOST' and r['ceiling_total']==3.0)
        on=ev(st(),sold,U,to(1,{},1)); xo=ev(st(),H,DN,to(2,{"TQQQ":1.}))
        t('휴장 다음 날: 그 사이 멈춤·정지를 적었으면 사기를 거두고, 아니면 그대로, 팔기는 언제나 그대로', g.hold_over(on,st()) is on and all((lambda x: x['buy'] is None and not x['switch_due'] and '켜기 거둠' in x['line'])(g.hold_over(on,s)) for s in (st(paused=S[1]),st(stopped=S[1]),None,"UNREADABLE")) and g.hold_over(xo,st(stopped=S[2])) is xo and g.hold_over(None,None) is None)
        c=g.carry(c3,S[4]); r=ev6(st(),ZZ(None)+[day(4,{"TQQQ":10},45),day(5,{"TQQQ":10},45)],U,to(5,{"TQQQ":1.}),[c]); t('계산을 마친 뒤 실패해 옮긴 칸의 멈춤도 이어 감', r['state']=='HALTED' and r['halted_on']==S[3])
        BD=lambda es,lost=(): [day(0,{"AA":1})]+[day(j+1,{"TQQQ":10},None if j in lost else e) for j,e in enumerate(es)]     # 1일째에 산 것이 기준
        def run6(es,lost,frm,s=None):   # frm일째부터 lost의 총자산이 빠짐
            cc=[]
            for k in range(1,len(es)+1): cc.append(ev6(s or st(),BD(es[:k],lost if k>=frm else ()),U,to(k,{"TQQQ":1.}),cc))
            return cc
        a=run6([100,70,55,39],(0,),3); b=run6([100,70,55,39],(0,1),4); z=run6([100,70,55,39],(),9)
        t('끄는 선의 기준을 잡은 날의 총자산이 뒤에 빠져도 적힌 비율로 기준을 되살려 같은 날 멈춤', a[2]['stop_ratio']==.55 and all(x[3]['state']=='HALTED' and x[3]['stop_ratio']==.39 and x[3]['base_on']==S[1] for x in (a,b,z)))
        a=run6([100,120,50,45,46],(0,),3); t('기준일이 빠졌다고 다른 날을 기준으로 삼아 잘못 멈추지 않음', all(x['state']=='BOOST' for x in a) and a[-1]['stop_ratio']==.46)
        r=ev6(st(),BD([100,39],(0,)),U,to(2,{"TQQQ":1.}),[ev6(st(),BD([100]),U,to(1,{"TQQQ":1.}))]); t('기준도 비율도 되살릴 수 없으면 재지 않고 끄는 선을 못 잼을 알림', r['state']=='BOOST' and r['stop_ratio'] is None and '끄는 선을 못 잼' in r['line'])
        sr=st(confirms=[{"kind":"REARM_NEW_BASE","date":S[4]}]); a=run6([100,39,40,50,45,19],(3,),6,sr); t('새 기준으로 다시 켠 날의 총자산이 빠져도 그 기준을 되살림', a[3]['base_on']==S[4] and a[5]['state']=='HALTED' and a[5]['stop_ratio']==.38)
        GN=lambda e:[day(0,{"AA":1}),day(1,{"TQQQ":10},900,tax_due=None),day(2,{"TQQQ":10},e,tax_due=None)]
        c6=ev6(st(),GN(1100),U,to(2,{"TQQQ":1.})); r=ev6(st(confirms=[{"kind":"GOAL_OK","date":S[3]}]),GN(None)+[day(3,{"TQQQ":10},950,tax_due=None)],U,to(3,{"TQQQ":1.}),[c6]); t('목표 근처였던 날의 총자산이 빠져도 사장의 세금 확인이 먹힘', c6['goal_near_on']==S[2] and r['state']=='GOAL' and r['sell_all']==['TQQQ'])
        c7=ev6(None,[],DN,to(1,{"TQQQ":1.})); NW=DN+[(S[2],"UP",None)]; r=ev6(None,[],NW,to(2,{"TQQQ":1.}),[c7]); a=ev6(None,[],DN+[(S[2],None,"CLOSE_MISSING")],to(2,{"TQQQ":1.}),[c7]); b=ev6(None,[],U,to(4,{"TQQQ":1.}),[c3])
        t('시작 기록 없이 든 3배: 새 월말이 위면 팔기를 거두고, 못 쟀거나 멈춤이 적혀 있으면 팔기가 남음', c7['sell_all']==['TQQQ'] and not r['sell_all'] and none(r) and a['sell_all']==b['sell_all']==['TQQQ'])
        c8=ev6(st(),ZZ(39),U,to(3,{"TQQQ":1.},data_problems=['SPLIT_SUSPECTED:QQQ:'+S[2]])); c9=ev6(st(),ZZ(39),U,to(3,{"TQQQ":1.},data_problems=['CORPORATE_ACTIONS_INVALID'])); t('QQQ 분할 의심은 진짜 멈춤을 적는 것을 막지 않고, 분할 기록이 이상한 날은 굳히지 않음', c8['halted_on']==S[3] and c9['state']=='HALTED' and c9['halted_on'] is None)
        r=ev6(st(),H,UX,to(2,{"TQQQ":1.}),[c1]); t('휴장 다음 날처럼 같은 세션을 다시 재는데 종가가 빠졌어도 앞 실행의 팔기가 남음', c1['session']==r['session'] and r['sell_all']==['TQQQ'] and r['due_day']==1 and r['ceiling_total'] is None)

    def test_3000_runs_day_after_day_with_and_without_missing_data(self):
        t = self.t
        # 하루씩 이어 돌리기: 자료가 온전하면 기록이 있든 없든 같고, 뒤에 무작위로 빠져도 나온 팔기·멈춤이 안 사라지고 멈춘 엔진이 3배를 사라고 하지 않음
        P6=random.Random(6); same6=bad6=seen6=blind6=0
        for k in range(3000):
            n=14; q,eq={"AA":1},100.0; full=[]; ms=[("2026-12-31",P6.choice(["UP","UP","DOWN"]),None),(S[5],P6.choice(["UP","DOWN"]),None),(S[10],P6.choice(["UP","DOWN"]),None)]
            cells,plain_prev,gone_q,gone_m=[],None,set(),set(); lossy=k%2; s6=st()
            for i in range(n):
                eq=max(5.0,eq*P6.choice([1,1,1.05,.9,.75])); full.append(day(i,dict(q),round(eq,2)))
                vs=[m for m in ms if m[0]<=S[i]]
                if lossy and i>3 and P6.random()<.5: gone_q.add(P6.randrange(1,i)); gone_m.add(P6.choice(ms)[0])
                if lossy and P6.random()<.2: gone_q,gone_m=set(),set()
                old=[m for m in vs if m[0]!=S[i]]
                ds=[dict(d,equity=None) if j in gone_q and j<i else d for j,d in enumerate(full)]; vv=[(m[0],None,"CLOSE_MISSING") if m in old and m[0] in gone_m else m for m in vs]
                x=to(i,{a:.98 for a in q},.02 if q else 1); r=ev6(s6,ds,vv,x,cells)
                if not lossy:
                    z=ev(s6,ds,vv,x,plain_prev); plain_prev=z; same6+=json.dumps(z,sort_keys=True)!=json.dumps(r,sort_keys=True)
                elif cells:
                    w=cells[-1]; fresh_up=vs and vs[-1][0]==S[i]
                    if 'TQQQ' in w['sell_all'] and 'TQQQ' in q and not fresh_up: seen6+=1; back=vv[-1][1]=='UP' and not w['halted_on']; bad6+='TQQQ' not in r['sell_all'] and not back
                    if any(c['halted_on'] for c in cells): bad6+=r['buy']=='TQQQ' or r['ceiling_total'] is not None
                    z=ev(s6,full,vs,x); near4=z['stop_ratio'] is not None and abs(z['stop_ratio']-.4)<.001                    # z = 자료가 하나도 안 빠졌을 때의 답
                    if not near4: bad6+=bool(r['halted_on']) and not z['halted_on']; miss=bool(z['halted_on']) and not r['halted_on']; blind6+=miss; bad6+=miss and r['ceiling_total'] is not None and '끄는 선을 못 잼' not in (r['line'] or '')
                    own=ev6(s6,ds,vv,x,cells+[json.loads(json.dumps(r))]); bad6+=any(own[f]!=r[f] for f in ('state','target','sell_all','buy','ceiling_total','halted_on','stop_ratio','base_on'))      # 같은 날 다시 돌려도 같음
                cells.append(json.loads(json.dumps(r)))
                if r['switch_due'] and P6.random()<.5:                         # 사장이 할 일대로 함(하루에 다 옮김)
                    q={r['buy']:9} if r['buy'] else {a:b for a,b in q.items() if a not in r['sell_all']}
        t('3천 번 이어 돌리기: 온전한 자료에서는 앞 판과 같고, 빠진 자료로는 나온 팔기·멈춤이 안 사라짐·없던 멈춤이 안 생김, 같은 날 두 번 돌려도 같음(팔기 이어진 날 %d, 끄는 선을 못 재 알린 날 %d)'%(seen6,blind6), same6==0 and bad6==0 and seen6>500)

    def test_renamed_products_and_ceiling_change_only_the_names(self):
        t = self.t
        RX=dict(boost="ZZUP",base="YYDN",ceiling_total=2.0); re_=lambda s: s and dict(s,rules=[dict(e,values=dict(e["values"],**RX)) for e in s["rules"]]); swap=lambda o: json.loads(json.dumps(o,ensure_ascii=False).replace('TQQQ','ZZUP').replace('QQQ','YYDN')); MR=random.Random(9); diff=0; tops=set()
        for k in range(5000):
            n=MR.randint(1,8); ds=[]; q={"AA":1}
            for i in range(n):
                if MR.random()<.5: q=MR.choice([{"AA":1},{},{"TQQQ":10},{"TQQQ":1,"QQQ":5},{"QQQ":5}])
                ds.append(day(i,q,MR.choice([None,100,60,39,1200]),tax_due=MR.choice([None,D(0)]),allowed=MR.random()<.7))
            s=MR.choice([None,st(),st(stop=None),st(stopped=S[2])]); v=MR.choice([U,DN,NR,NO]); x=to(n-1,{a:.98 for a in q},.02 if q else 1,gate=MR.choice([True,False]))
            dz=[dict(z,qty={{"TQQQ":"ZZUP","QQQ":"YYDN"}.get(a,a):b for a,b in z["qty"].items()}) for z in ds]; xz=dict(x,held=sorted({"TQQQ":"ZZUP","QQQ":"YYDN"}.get(a,a) for a in x["held"]))
            a=swap(ev(s,ds,v,x)); b=json.loads(json.dumps(ev(re_(s),dz,v,xz,None,None if s else RU(**RX)),ensure_ascii=False)); tops.add(b['ceiling_total']); a['ceiling_total']=b['ceiling_total'] if a['ceiling_total']==3.0 and b['ceiling_total']==2.0 else a['ceiling_total']; b['sell_all'].sort(); a['sell_all'].sort()
            aw,bw=a.pop('line'),b.pop('line'); diff+=a!=b or (aw is None)!=(bw is None) or bool(bw) and 'QQQ' in bw
        t('상품 이름과 상한을 설정에서 바꾸면 5천 번 모두 이름만 바뀌고 판단은 같음(코드에 박힌 이름 없음)', diff==0 and tops=={None,2.0})

    def test_random_20000_nothing_leaks(self):
        t = self.t
        # ② 무작위
        R=random.Random(3); bad=dict(gate=0,off=0,halt=0,exempt=0,neutral=0,money=0,leak=0,two=0,alien=0,words=0); seen=set()
        for k in range(20000):
            n=R.randint(1,8); ds=[]; q={"AA":1}
            for i in range(n):
                if R.random()<.5: q=R.choice([{"AA":1},{},{"TQQQ":10},{"TQQQ":3},{"TQQQ":1,"QQQ":5},{"QQQ":5},{"QQQ":5,"AA":1}])
                ds.append(day(i,None if R.random()<.02 else q,R.choice([None,100,60,39,20,1200]),tax_due=R.choice([None,D(0),D(300)]),deposit=D(R.choice([0,0,0,50])),allowed=R.random()<.7))
            s=R.choice([None,st(),st(stop=None),st(stopped=S[R.randint(0,7)]),st(confirms=[{"kind":R.choice(sorted(g.CONFIRMS)),"date":S[R.randint(0,7)]}]),st(goal=D(-1))])
            v=R.choice([U,DN,NO]); last=ds[-1]["qty"] or {}; w={a:1/len(last)*.98 for a in last}
            x=to(n-1,w,R.choice([.02,.02,.4,None]) if w else R.choice([1,1,None]),gate=R.choice([True,False,None]),pauses=R.choice([[],[],['L6']]),data_problems=R.choice([[],[],['X']])); r=ev(s,ds,v,x); seen.add(r['state'])
            q2=g.standing(start=s,days=ds,verdicts=v,held=x['held'],session=x['session'],data_problems=x['data_problems'],policy=s['rules'][0]['values'] if s else RULES); bad['two']+=g.todo(json.loads(json.dumps(q2)),x)!=json.loads(json.dumps(r)) or r['ceiling_total'] is not None and v==DN
            held=last.get('TQQQ',0)>0; clean=x['gate'] is True and not x['pauses'] and not x['data_problems'] and v==U and x['cash'] is not None
            bad['gate']+=r['buy']=='TQQQ' and not clean
            bad['off']+=held and v==DN and not(r['sell_all']==['TQQQ'] and r['buy'] in ('QQQ',None))
            bad['halt']+=r['state'] in('HALTED','GOAL') and r['buy']=='TQQQ'
            bad['exempt']+=r['gate_exempt_buy'] is not None and not(r['buy']=='QQQ' and (held or any((d['qty'] or {}).get('TQQQ') for d in ds) or ds[0]['qty'] is None and any(c['kind']=='UNKNOWN_OK' for c in s['confirms'])))   # 앞부분을 모르는 장부를 사장이 받아들인 때는 뺌
            told=type(s) is dict and s['goal']>0 and (any((d['qty'] or {}).get('TQQQ') and d['allowed'] for d in ds) or any(c['kind']=='UNKNOWN_OK' for c in s['confirms']))   # 시킨 적이 있나(따로 셈)
            bad['alien']+=not told and bool(r['ceiling_total'] or r['qqq_cap_exempt'] or r['gate_exempt_buy'] or r['measured_apart'])
            bad['words']+=r['line'] is not None and any(z in r['line'] for z in ('BE','_','AA','MISSING','START')) or r['switch_due'] and not (r['line'] or '').startswith('지수 엔진: 할 일')
            bad['neutral']+=s is None and not held and (r['state']!='OFF' or r['suppress_new_buys'] or r['qqq_cap_exempt'] or r['ceiling_total'] is not None or r['switch_due'])
            bad['money']+=any(z in json.dumps(r,ensure_ascii=False) for z in ('1200','quantity": 1'))
            bad['leak']+=r['ceiling_total'] is not None and not held
        t('무작위 2만: 관문 밖 3배 매수·막힌 끄기·풀린 멈춤·새는 예외·꺼짐인데 바뀜·금액·3배 없이 상한·JSON을 거치면 달라짐·시킨 적 없는데 예외·알림 글자 = 모두 0 %s'%bad, not any(bad.values()) and seen=={'OFF','WAIT','BOOST','BASE','SWITCHING','HALTED','GOAL','UNKNOWN'})

    @unittest.skipUnless(PRICE_DATA, "GROWTH_ENGINE_PRICE_DATA is not set (price files are not in the repository)")
    def test_real_prices_since_1995(self):
        t = self.t
        # ③ 실제 자료: 종가 뒤 할 일을 보고 다음 거래일 종가에 팔고 그다음 거래일 종가에 삼
        import numpy as np, pandas as pd; P=PRICE_DATA
        ld=lambda s: pd.DataFrame(json.load(open(P+'/px/%s.json'%s)),columns=['d','c','l','a']).drop_duplicates('d').set_index('d')
        sox,n=ld('_SOX'),ld('_NDX'); ix=list(sox.index.intersection(n.index)); G=np.load(P+'/gate_sox.npy'); allc={k:D(repr(float(v))) for k,v in n.c.items()}; ns=list(n.index)
        ms=pd.Series([x[:7] for x in ns]); ends=[x for x,e in zip(ns,(ms!=ms.shift(-1)).values) if e][:-1]; V=g.month_verdicts(allc,ns,ends,ix[-1],CR)
        sma=n.c.rolling(200).mean(); want={e:('UP' if n.c[e]>sma[e] else 'DOWN') for e in ends if np.isfinite(sma[e])}
        t('월말 판정이 따로 계산한 것과 같음(%d번, 1995-05 뒤 %d번)'%(len(want),sum(e>='1995-05' for e in want)), all(b==want[a] for a,b,*_ in V if a in want) and sum(v[1] is not None for v in V)==len(want))
        r=n.c.reindex(ix).pct_change().fillna(0).values; tot=dict(on=0,off=0,abort=0,days=0,boost=0,wrong=0)
        for a in range(260,len(ix)-1260,630):
            seg=range(a,a+1260); past=[]; vs=[x for x in V if x[0]>=ix[a-30]]; q={}; val=1.; ds=[]; todo=None; start={"date":ix[a],"goal":D(10**9),"confirms":[],"rules":[{"date":ix[a],"values":RU(stop=None)}]}
            for i in seg:
                val*=1+(3*r[i] if q.get('TQQQ') else r[i] if q.get('QQQ') else 0)
                if todo and todo[0]=='sell': q={}; todo=('buy',)
                elif todo and todo[0]=='buy' and out['buy']: q={out['buy']:1}; tot['on']+=out['buy']=='TQQQ'; tot['off']+=out['buy']=='QQQ'; todo=None
                ds.append({"session":ix[i],"qty":dict(q),"equity":None if not q else D(repr(float(val))),"deposit":D(0),"tax_due":D(0),"allowed":bool(past) and past[-1]=='TQQQ'})
                vv=[x for x in vs if x[0]<=ix[i]]
                out=g.evaluate(start=start,days=ds,verdicts=vv,today={"session":ix[i],"held":list(q),"cash":D(0 if q else 1),"gate":bool(G[i]),"pauses":[],"data_problems":[]},policy=RU(stop=None)); past.append(out['target'])
                if out['sell_all']: todo=('sell',)
                elif out['buy']: todo=('buy',)
                else: todo=None
                up=vv[-1][1]=='UP'; tot['days']+=1; tot['boost']+=out['ceiling_total'] is not None; tot['wrong']+=(out['ceiling_total'] is not None and not up)+(out['buy']=='TQQQ' and not (G[i] and up))+bool(out['problems'])+(bool(q.get('TQQQ')) and up and out['ceiling_total'] is None)
        print('   되돌려 본 것:',tot); t('5년 창 %d개를 하루씩: 규칙과 다른 날 0'%len(range(260,len(ix)-1260,630)), tot['wrong']==0 and tot['on']>10)


class SourceTests(unittest.TestCase):
    def test_no_product_name_or_number_is_left_in_the_module(self):
        text = (SCRIPTS / "growth_engine.py").read_text(encoding="utf-8")
        self.assertTrue(text.isascii())
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type != tokenize.COMMENT:
                for word in ("TQQQ", "QQQ", "3.0", "200"):
                    self.assertNotIn(word, token.string, token.line)

    def test_widths_equal_the_order_tickets_formula(self):
        import auto_core_tickets as tickets

        generator = random.Random(5)
        for _ in range(500):
            closes = [100.0]
            for _ in range(60):
                closes.append(closes[-1] * (1 + generator.gauss(0, generator.choice((0.01, 0.03, 0.06)))))
            returns = [b / a - 1 for a, b in zip(closes, closes[1:])]
            mean = sum(returns) / 60
            sigma = (sum((item - mean) ** 2 for item in returns) / 59) ** 0.5
            for side, times in (("buy", 0.5), ("sell", 1)):
                mult = tickets.loc_price(side, D("100"), sigma)["calc"]["mult"]
                self.assertLessEqual(abs(abs(mult - 1) * 100 - g.limit_pct(closes, times)), 0.1 + 0.01 + 1e-6)


if __name__ == "__main__":
    unittest.main()
