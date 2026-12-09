---
id: cyber-bench-preregistration-2026-12-09
type: preregistration (고정)
status: 고정 — 이 파일의 sha256은 cyber-bench-preregistration-2026-12-09.sha256에 있고, 계산 파일이 --run 전에 대조한다
decision: cyber-bench-1209 — 2026-12-09 10:23:05 KST 사장 결정 카드 'CIBR 시험 먼저'(카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9FY7xqbH3dJ8mBD7zzftSUp, 질문 "보안 종목 기준선을 CIBR로 바꾸는 일, 어떻게 진행할까요?", 누른 계정 = 사장, 사장실 회사PC 스레드 '보안 테마 회복 기준선 적정성 검토'). 카드 문구에 'D3·SOXX 시험 예외 1건'이 있었으므로 이 문서·사이드카·계산 파일·결과 파일 = 아래 conflicts ①~④의 예외 1건
as_of: 2026-12-09 KST
trigger: 사장 직접 입력 2026-12-09 10:11 KST (사장실 회사PC 스레드 '보안 테마 회복 기준선 적정성 검토', cmsg_0137MRzn9nuDvvQmVxm6WeX9CXT9tWCsUoHq92tcAoke7L) "전력종목처럼 보안종목도 별도의 기준선으로 삼을 지표를 찾아라. 반도체 soxx보다 더 적절하게 반영하는 기준선을 보안종목에 적용하라"
conflicts: ① rgate-e1-fix-1126(active-decisions.md 196행 'SOXX 2011~ 과거 시험은 열지 않음' — V0가 SOXX 사건을 다시 씀) ② recovery-gate-1126(195행 '본 관문 NO_CHANGE · r3 재개는 ③ 1회 한정 · D3 예외 3건' — 이번이 추가 예외) ③ r-rec1-r3-replay-results-2026-10-16.md 103행(같은 가격 자료 재시험 안 함, 기본 처분) ④ D3 동결(시험 1건 = 예외 1건) ⑤ buylow a(327행, 관문 완화 안 함 — VC는 기준 지수 교체지만 보안 종목에서 관문이 더 자주 열릴 수 있음) ⑥ R-REC1(113행 '이벤트 줄을 지우면 관문이 풀림' · 규칙 문서 28~29·38~39·51행 — VC는 보안 종목에서 SOXX 포트폴리오 사건을 뗀다) ⑦ t2rc-corefix 1('benchmark is SOXX for every candidate', auto_core_rules.py 802행 — 색인 행 확인 필요). 사장 카드가 이 시험 1건의 예외가 된다
default: NO_CHANGE(현행 R-REC1·코어 그대로). '후보'여도 규칙은 바뀌지 않고 K3 안건으로만 올라간다
authority: order_authority=false · quantity_authority=none · execution_quantity=null
review: 조언(Fable) 8건 — 결론 바뀜 3(VR 성질·판정 지표·판정 3) · 정정 5 · 미반영 0
---

# 보안 종목 회복 관문 기준 지수 — SOXX 대신 사이버 보안 ETF(CIBR) 과거 자료 1회 시험 사전 등록

## 1. 질문과 가설
- 질문: 사이버 보안 종목(관심 명단 섹터 'N1 사이버보안')의 R-REC1 회복 관문을 SOXX 대신 CIBR로 재면, 막을 때 막고 열 때 여는 관문이 되는가.
- H1: CIBR 기준(VC)과 SOXX 기준(V0)이 엇갈린 날, VC만 연 날의 60세션 수익이 V0만 연 날보다 낫고 꼬리 손실은 비슷하다.
- H0(기본): 차이가 없거나 V0만 연 날이 더 낫다.
- 한계: H0의 '계좌 전체 위험(반도체 쏠림)을 막는 효과'는 종목 수익으로 잴 수 없다. 계좌 하락은 S7 검토선 몫이다(R-REC1 문서 45행).

## 2. 전력 방식(RG2 지수 다리만 바꾸기)의 성질
- 전력 종목은 RG2 지수 다리만 GRID이고, 사건·C0·L0·RG3·RG4·DS1은 SOXX다(auto_core_rules.py 802~805·991~993행).
- DS1(SOXX 종가 < EMA50 또는 < L0)이 없어야 RG3·시간 소멸이 차므로(925~926·937~954·975행), 관문이 열리는 날은 이미 SOXX ≥ EMA50이다. 그래서 보안 종목에 'RG2 지수 다리 = CIBR'(VR)을 넣으면 모든 날 V0와 같거나 더 막는다(조이기만). 더 일찍 열리지는 않는다.
- GRID는 성과 시험 없이 규칙 문안으로 들어갔다(recovery-gate-R-REC1 29행). VR도 조이기만이라 buylow a와 충돌하지 않는다. 그래서 VR은 이 시험 판정과 별개의 선택지로 사장 카드에 올리고, 이 시험에서는 기록만 한다.
- 선례 수치(보고만): PWR을 GRID 전체 기준으로 잰 fx5b S5 b +0.14 · c −1.14(fx5b 결과 100행), 운영 정의 r3 S2 b −3.03 · c −3.80(r3 결과 80~82행). 비교 대상과 정의가 달라 직접 비교는 확인 필요.

## 3. 지수 고르기 (관문 결과를 보기 전, 가격 상관만 봄)
- 후보: CIBR(2015-07-07 상장, 47종목, 상위 CRWD·PANW·FTNT·CSCO·AVGO, 운용 자산 약 $10~13B 확인 필요) · HACK(2014-11, 23종목, AVGO·방산 포함) · BUG(2019-11, 30종목) · IHAK(2019-06) · IGV(소프트웨어 전체).
- 일간 로그수익 상관(Yahoo 수정 종가, 2024-12~2026-12): PANW — SOXX 0.34 · QQQ 0.48 · IGV 0.71 · CIBR 0.84 · HACK 0.83 · BUG 0.85. CRWD — SOXX 0.37 · CIBR 0.86. NET — SOXX 0.39 · CIBR 0.71 · HACK 0.74. 선례 PWR — SOXX 0.67 · GRID 0.76. 전체 표: /mnt/project-files/cyber-bench-1209/index_corr_output.txt.
- CIBR을 고른 이유: 상관이 BUG·HACK과 같은 수준이고 자료가 길며(BUG는 6년) 자산이 가장 크다. 반도체(AVGO 약 7~8%, 확인 필요)가 조금 섞인다. 평가 종목 다수가 CIBR 구성 종목이라 지수 사건이 종목 자체 하락과 일부 겹친다.
- HACK은 기록용(VH).

## 4. 비교 규칙
| id | 정의 | 역할 |
|---|---|---|
| V0 | 운영 auto_core_rules.rrec1 그대로, benchmark = SOXX, rg2 기본, candidate = 종목 | 기준(현행) |
| VC | 같은 함수, benchmark = CIBR(EV1·EV2·C0·L0·RG2 지수 다리·RG3·RG4·DS1 모두 CIBR), candidate = 종목. 코드는 그대로, 입력만 바꿈 | 유일한 채택 후보 |
| VR | benchmark = SOXX, rg2_series = CIBR(전력 방식) | 기록만 |
| VH | benchmark = HACK | 기록만 |
- EV3(b)·연구 기록 공백 검사는 이 시험에서 꺼져 있다(thesis_damage=[]·research_sessions=None). 운영에서 이것을 CIBR로 옮길지(SOXX 유지 포함)는 범위 밖이며 K3 안건에서 따로 정한다.

## 5. 자료
- 출처: Yahoo Finance chart API 일봉(외부 참고 자료 — 키움 아님, 한 번 하는 분석이며 정기 수집 출처로 쓰지 않음). 2026-12-09 받은 원본 JSON만 읽는다(다시 받으면 배당으로 adjclose가 바뀜). 위치 /mnt/project-files/cyber-bench-1209/yahoo_raw/ (SHA256SUMS). open·high·low·close에 adjclose/close 비율을 곱해 수정 주가로 쓴다. close가 null인 행(파일마다 1행)은 적재 때 빼고 뺀 날짜를 결과에 적는다.
- 지수: SOXX · CIBR · HACK. 종목(고정, 10개): PANW · NET · CRWD(회사 관심·후보) + FTNT · ZS · OKTA · CHKP · QLYS · TENB · S(회사 밖 사이버 보안 상장사). NTSK는 상장 1년 남짓이라 뺀다(현재 상태만 보고).
- 종목 첫 날(받은 자료): PANW 2012-07-20 · NET 2019-09-13 · CRWD 2019-06-12 · FTNT 2009-11-18 · ZS 2018-03-16 · OKTA 2017-04-07 · CHKP 1996-06-28 · QLYS 2012-09-28 · TENB 2018-07-26 · S 2021-06-30(SentinelOne — 옛 Sprint 이력 아님).
- 입력 sha256(원시 바이트): SOXX 5ce1bbf8bda1906900ff07370c259be7191c936245f538126d36ac5a96483dbf · CIBR b4242e75332a2d0989d231e769d78bd14067f7cbf84776050154eb12beae06e8 · HACK 783ef49b98cacce0c39b16be065762e4fa1b7eadf04549cfa91267ef688a8c13 · PANW 4a612b650437bc5875ae775a2fc7a2b2e1bbb3985c5e0b84062fbfd9f8f21467 · NET 6b7a82e66fe58bcc28474a7a97afc0744b70e5904cced9894c7798cbfe366968 · CRWD f613d6c2987fe19d9e7aa3d99aa0f9e00dedc9ab54dfc18746ee179d436b5e09 · FTNT 7012d53075e96d7a2fda659d22f37d78cb331aee22039d52ba37843cf5977864 · ZS 261d9d6963c8c29678d65431a5802f90c30727ed0ac225944c70eac57f914fd1 · OKTA f9fbf368fe1124aa846b0344c9ca87f0cc701c8b5b01d098597c123a3079431d · CHKP f49056f366a90caf63dbec5ac79d84dceb7b5a37bb5d816a71f101aa44e78cc4 · QLYS aed56824703ec9edb0e882bcdc430e0a678a123ff49a31da327deaabf87956af · TENB dc5a75f48c31ca6441b7523f7d2b9ba9d54140ba10f8577e5d63d9fa67b393c2 · S acebd9ee42632afb869c87fed4d1ce69087379c3b55c729f9972b54385825cf7 · NTSK 20f633d2684933c04fea28098700fd6e47d97b8f5eecad7698742f192d87e969.
- 날 집합: 종목마다 SOXX ∩ CIBR ∩ HACK ∩ 종목의 공통 날짜 하나로 네 변형을 모두 만든다. 평가는 그 공통 날짜의 131번째 세션부터(지표 130세션), t+61세션이 자료 안에 있는 날까지, 자료 끝 2026-12-07.
- 생존 편향: 상장 폐지·인수된 보안 종목(예: CyberArk, 확인 필요)은 빠진다. 두 변형이 같은 종목을 사므로 차이보다 수준에 더 영향을 준다.
- 운영 코드: auto_core_rules.py(sha256 ba979d234ea95644c6bb78456e8f500974060ab96c23f8dafe97281acaa4ea6a) · portfolio_exposure.py의 _sample_std만(sha256 e0b59e7cd238ba6e477f29c39e7113b94b172d4bafde2ffef165e745c4cb0b90). 지표 계열은 soxl_rg2_leg_replay.py와 같게 한 번 만들고 세션마다 최근 130세션만 넘긴다.
- 입력 단순화: thesis_damage=[], ev3_user_dates=[], research_sessions=None, card_accepted_on=None → RG1 = 2세션 경과만.

## 6. 측정
- 날마다(종목 s, 평가 세션 t): 허용 = status == "ok", 막힘 = no 또는 unk.
- 매수가 = t+1 종가 × 1.001. F60 = t+61 종가 ÷ 매수가 − 1. MAE60 = (t+2 ~ t+61 최저 저가) ÷ 매수가 − 1.
- 종목 효과 빼기: F60d = F60 − 그 종목 전체 평가 날 평균 F60(전체 기간 한 값 — 해·반쪽 J1에도 같은 값을 쓴다). MAE60은 그대로.
- 단위: 이 절과 7절의 '일'은 (종목, 평가 세션) 행이다. 단 7절 판정 불가의 '서로 다른 날짜'는 날짜 수다. %p는 소수(0.02 = 2%p)로 비교하고, '> 0'은 엄격한 부등호다.
- 엇갈린 날: S+ = VC 허용 · V0 막힘, S− = VC 막힘 · V0 허용.
- J1 = 평균 F60d(S+) − 평균 F60d(S−). J2 = MAE60 10번째 백분위수(S+) − 같은 값(S−) (numpy percentile, linear).
- 해마다(2016~2026 달력 연도, S+·S− 각 20일 이상인 해만) J1 값을 낸다. 반쪽: t < 2021-01-01 / ≥ 2021-01-01(S는 앞 반쪽 0일, NET·CRWD는 2020년분만).
- 날들은 겹치는 60세션 창이라 독립 표본이 아니다. 유의성 검정은 하지 않는다.

## 7. 판정 (결과 3종 — 처분은 모두 NO_CHANGE, '후보'만 K3 안건)
- **판정 불가**: S+ 또는 S−의 서로 다른 날짜 < 100, J1을 낼 수 있는 해 < 5, 또는 8절 자체 시험 실패.
- **후보(VC)**: 넷 모두.
  1. J1 ≥ +2.0%p.
  2. J2 ≥ −2.0%p.
  3. J1을 낸 해의 60% 이상에서 그해 J1 > 0.
  4. 두 반쪽 각각 J1 > 0(반쪽 S+·S− 각 50일 미만이면 그 반쪽은 미충족).
- **기준 미달**: 그 밖.
- 읽는 법: 현행 관문 자체의 가르는 힘이 약하다(r3 결과 96행, b +0.28 · c +1.14). 그래서 기준 미달·판정 불가는 'SOXX가 더 적절하다'는 근거가 아니다.
- 보고 전용(판정에 안 씀): 변형별 허용 비율 · Q(허용 날 평균 F60 − 막힌 날 평균 F60, 원래 F60) · 허용 날 MAE60 10번째 백분위수 · 수익을 쓰지 않는 적합도(종목 종가 ≤ 자기 20세션 종가 고점 × (1 − 3σ60)인 날 가운데 관문이 막은 비율 ÷ 전체 막힘 비율) · VR·VH 값 · CIBR·HACK 저가 의심일 수(r3 F2 기준) · 2026-12-07 기준 PANW·NET·NTSK의 변형별 상태.
- 결과를 본 뒤 기준·변형·자료·종목을 바꾸지 않는다.

## 8. 자체 시험 (하나라도 실패하면 멈추고 결과 파일을 쓰지 않음)
1. 입력·코드 해시가 5절과 같다. 사이드카 형식은 soxl-rg2-leg와 같다.
2. 네 변형 모두 운영 rrec1을 그대로 부르고 입력만 다르다. 변형 간 (종목, t) 집합이 같다. unk 0건(있으면 수를 적고 멈춤).
3. 합성 ① SOXX만 EV2로 떨어지고 CIBR·종목은 50일선 위 → V0 막힘·VC 허용. 합성 ② CIBR만 EV1이고 SOXX·종목은 평온 → VC 막힘·V0 허용.
4. 모든 세션에서 VR 허용 ⇒ V0 허용.
5. 합성 가격 1건에서 손으로 계산한 F60·MAE60(t+1·t+2·t+61 자리)과 일치.
6. 표본 20세션에서 't까지 자른 자료로 새로 만든 상태' = '전체 계열을 잘라 넘긴 상태'.
7. 종목 첫 날이 5절 표와 같고, 공통 날짜에서 빠진 SOXX 세션 수를 적는다.
8. 결과 파일이 이미 있으면 실행하지 않는다(1회). 성과 계산 전에 멈춘 실행은 1회에 넣지 않는다.
9. 고정 전 독립 대조 기록(2026-12-09, Fable 별도 작업자 — 계산 파일 미열람): 합성 난수 자료 3,600행(/mnt/project-files/cyber-bench-1209/xcheck/synthetic_rows.json, sha256 d07c83419283ece76eb28018c0aed682bc1a42e1c6b3f3a4686c42f67a22aec8)에서 S+·S− 행·날짜 수, J1·J2, 해마다 J1 10개, 반쪽 J1, 판정 네 조건, 보고 전용 Q·꼬리·적합도가 계산 파일 값과 소수 12자리까지 일치. 작업자가 짚은 모호점(단위·종목 평균 범위·엄격 부등호·Q는 원래 F60)은 6·7절에 문안으로 고정했다.
10. 계산 파일 자체 시험(--self-test, 2026-12-09) 통과: 합성 ①② · F60·MAE 손 계산 · PANW 자른 자료 대조 20세션 · PANW 7세션 간격 unk 없음·VR ⇒ V0.

## 9. 하지 않음 · '후보'일 때 경로
- 하지 않음: 다른 ETF를 채택 후보로 추가, 이동평균 길이·σ 배수 변경, NTSK 넣기, 2026-12-07 뒤 자료, 코어·정책·예약·카드·통합 점검 변경, 주문·수량·가격 제안.
- '후보'일 때 K3 안건 범위: ① auto_core_rules.rg2_benchmark를 섹터별 '전체 기준 지수'로 넓힘('N1 사이버보안' → CIBR), EV3(b)·기록 공백 검사 지수는 따로 정함 ② auto_core_decide.py 655행 기준 지수 수집·종가 수집(closes pages)·T1 격리·권리락 자료에 CIBR 추가와 과거분 채우기(운영 전 CIBR 일봉 121세션 이상 끊김 없이) ③ 키움 CIBR 30분봉·일봉 조회 가능 여부(확인 필요) ④ R-REC1 규칙 문서 28~29·38~39·51행 개정 ⑤ 통합 점검 규칙 해당 행·독립 계산기(예약 작업 변경 승인) ⑥ 진행 중 전향 기록(e1-forward·swing-gate-tag)이 관문 정의 변경을 어떻게 적을지 ⑦ R2.1 기준 ETF의 다른 사용처(관심 점수표) 확인 ⑧ Builder(worktree)·독립 Judge → 사장 PowerShell `-ApproveAuthority` 병합. 권한 자리 순번은 그때 결정 색인 끝 행을 다시 읽어 정한다.
- '후보'는 종목 단위 결과일 뿐이고, SOXX 포트폴리오 사건을 보안 종목에서 떼는 것은 K3에서 따로 판단한다.

## 10. 실행
- 계산 파일 docs/claude/cyber_bench_replay.py(soxl_rg2_leg_replay.py 구조 재사용, sha256은 사이드카 runner 줄). 사장실 회사PC 스레드가 입력 사본(/mnt/project-files/cyber-bench-1209/yahoo_raw/)과 저장소 코드 사본으로 클라우드 컨테이너에서 `--self-test` 뒤 `--run` 1회. 결과 docs/claude/cyber-bench-results.json · cyber-bench-results-2026-12-09.md.
- 결과 한 줄을 active-decisions.md 새 행(cyber-bench-1209)에 적는다.

## 11. 연결표 (analysis-linkage-map-2026-10-05.md 1절 8번)
| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| cyber-bench-results-2026-12-09.md | 사장실 회사PC 스레드, 1회(10절) | active-decisions.md cyber-bench-1209 행 · 사장 결정 카드 | '후보'면 K3 안건(9절), 아니면 NO_CHANGE 기록 | 결과가 없으면 색인 행이 '결과 대기'로 남아 그 행을 읽는 세션이 본다 | 연결(결과와 같은 날 색인 행을 쓴다) |
| VC 채택 뒤 코어 shock.by_symbol(PANW·NET) | 07:45 코어 | 매수 요건 ⑤(auto_core_tickets) | 보안 종목 매수 관문이 CIBR로 열리고 닫힘 | 코어 알림·통합 점검 | 끊김(K3 병합 전에는 없음 — 9절 경로가 메움) |
