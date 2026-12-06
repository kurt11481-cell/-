# scan-1 반도체 장비·테스트 (2026-12-05, D급 조사 원본)

분석 전용이며 매매 권유가 아님. 증거 등급은 D(조사 원본)이고 결론 전에 원문을 다시 확인해야 함.
가격 참고값: 키움 `overseas quotes info`·`yearly-change-rate`를 2026-12-05 KST에 조회함(토요일이므로 미국 12-04 종가로 추정). VICR의 12-04 외부 스냅샷($140.75, -10.35%)과 거의 같음. 연초 대비·6개월 수익률은 키움 월별 수익률을 복리로 곱해 직접 계산함(6개월 = 2026-06-01~12-04). 시가총액이 $5B 미만이면 ⚠.

## 0. 먼저 볼 것 — 부족은 심한데 주가는 업종 전체가 무너짐
- 부족 증거는 강함. ASML은 "2027·2028년 계획 공급이 고객 수요를 다 채우지 못한다"고 밝힘(2026-10-14, [SEC 6-K](https://www.sec.gov/Archives/edgar/data/0000937966/000162828026065813/pressreleasefinancialresul.htm)). FormFactor는 "capacity is the limiting factor"라고 말함. Nova는 "supply chain stretching"이라고 밝힘.
- 그런데 이번에 본 15개 종목은 **모두 6월 말~7월 초 고점 대비 -34~-76%**. 6개월 수익률도 15개 전부 마이너스임.
- 업종 원인(가설 수준): 7-27 '중국 국산 DUV 양산' 보도가 나옴([babypips](https://www.babypips.com/news/headline-ai-chip-stocks-selloff-july-2026-china-lithography-fed)). AI 지출 의구심도 있음. SOX는 10월 -15.4%, 11월 -11.7%로, 2008년 이후 처음 두 달 연속 -10%를 넘김([247wallst 12-01](https://247wallst.com/investing/2026/12/01/chip-stocks-just-fell-more-than-10-for-a-second-straight-month-a-first-since-2008/)).
- 결론: "덜 반영"은 특정 종목의 문제가 아니라 업종 전체가 다시 평가받은 결과임. 시장은 부족을 모르는 것이 아니라 **2028년 이후 사이클 정점**을 가격에 넣고 있을 가능성이 큼. 이 판단이 틀렸다고 볼 증거는 2027 가이던스가 상향되는 것과 TrendForce 2027 가격 경로가 위로 고쳐지는 것임.

## 1. 구간별 요약

### (1) 리소그래피와 그 상류
| 항목 | 내용 |
|---|---|
| (a) 부족 증거 | ASML Q3 매출 €11.7B, Q4 가이던스 €14.2–15.2B. 2027·28 공급 부족을 공식 언급했고, 2029·2030 주문 문의도 받고 있음([6-K, 10-14](https://www.sec.gov/Archives/edgar/data/0000937966/000162828026065813/pressreleasefinancialresul.htm)). Low-NA EUV 2026 출하 약 65대([unite.ai](https://unite.ai/asml-warns-2027-2028-chip-tool-output-will-fall-short-of-ai-demand)) |
| (b) 공급 대응 | 2027년 +30%, 2028년 추가 +30% 검토, Eindhoven 증설 1단계는 2029년. CEO는 "Zeiss가 병목이 아니라 ASML 자체가 병목"이라고 말함([Reuters/Khaleej 10-15](https://www.khaleejtimes.com/business/asmls-sold-out-outlook-forces-investors-to-look-beyond-demand)). Zeiss Oberkochen 증설은 2026-07에 첫 동 입주([Tom's HW 07-26](https://tomshardware.com/tech-industry/zeiss-expands-german-site-that-caps-asmls-euv-scanner-output)). → **2028-06 이후에도 부족이 이어질 가능성이 높음** |
| (c) 가격결정력 | **ASML**. 2027·28 가격 인상을 예상하고, 큰 선수금을 요구하며, 2029~30 주문은 받지 않고 있음(Reuters, 위 링크). Zeiss는 비상장 |
| (d) 미국 상장 수혜 | ASML(ADR) 시총 $511B, 연초 대비 +24%, 고점 대비 -34%. 형제 부품인 포토마스크 PLAB ⚠$1.6B는 연초 대비 -18%, 고점 대비 -53%. 다만 PLAB은 Q3 매출 +3%로 가격 인상 언급이 없음([nasdaq](https://www.nasdaq.com/articles/photronics-q3-earnings-call-highlights)). Lasertec(OTC)은 지표 종목으로만 봄 |
| (e) 인지도 | ASML은 "sold out"이 널리 알려져 혼잡하지만, 선행 PER은 6월 45배 이상에서 약 30배로 낮아짐(Reuters). PLAB은 소외 |

### (2) 계측·검사
| 항목 | 내용 |
|---|---|
| (a) | Nova Q3 $287.8M(+28%), Q4 가이던스 $305–315M, 첨단 패키징·메모리 모두 사상 최대([6-K 11-05](https://www.sec.gov/Archives/edgar/data/0001109345/000117891326005034/zk2636340.htm)). CEO는 공급망이 늘어지고 있으며 대형 메모리 고객의 큰 주문이 있었다고 말함([nasdaq](https://nasdaq.com/articles/nova-q3-earnings-call-highlights)). Camtek Q3 $161.3M, Q4 약 $180M(+40%), **2027 >$800M(+35%), 사상 처음 1년 앞이 보인다고 함**([PR 11-04](https://www.prnewswire.com/il/news-releases/camtek-announces-results-for-the-third-quarter-of-2026-302929209.html)). Onto Q3 $409.7M(+88%), Q4 $430–450M([8-K 11-09](https://www.sec.gov/Archives/edgar/data/0000704532/000119312526453582/onto-ex99_1.htm)). KLA Q1 FY27 $4.14B, Q2 가이던스 $4.7B([PR 10-28](https://www.morningstar.com/news/pr-newswire/20261028cg82952/kla-corporation-reports-fiscal-2027-first-quarter-results)) |
| (b) | Nova 아시아 신규 클린룸이 2026년 말 가동 → 2028-06 전에 완화. Camtek·Onto의 증설 일정은 확인 필요 |
| (c) | 납품업체 쪽. 총마진이 Nova 57.7%, Onto 약 58%, KLA 약 62%로 구조적으로 높음. 다만 명시적인 가격 인상 발표는 없음(확인 필요) |
| (d) | 아래 표 |
| (e) | Nova·Camtek은 고점 대비 -47·-54%로 소외. KLA는 대형 품질주로 혼잡 |

### (3) 장비 서브시스템·RF 전원
| 항목 | 내용 |
|---|---|
| (a) | MKSI Q3 $1,413M(+43%), 반도체 부문 +54%, Q4 $1,490M([8-K 11-04](https://www.sec.gov/Archives/edgar/data/0001049502/000119312526447410/mksi-ex99_1.htm)). AEIS Q3 반도체 +64%, 데이터센터 +49%, Q4 $735M([8-K 11-02](https://www.sec.gov/Archives/edgar/data/0000927003/000092700326000037/aeis-ex99d1.htm)). AEIS는 **IC·특수 세라믹 조달이 어렵다**고 밝힘([stockstory 11-03](https://stockstory.org/us/stocks/nasdaq/aeis/news/earnings-call/aeis-q3-deep-dive-manufacturing-expansions-and-new-product-momentum-drive-robust-growth)). UCTT Q3 $759M(+49%)([8-K 10-27](https://www.sec.gov/Archives/edgar/data/0001275014/000162828026067578/q32026pressrelease.htm)), ICHR Q3 $328.7M(+37%), 2027년까지 시야 확보([PR 11-02](https://www.morningstar.com/news/business-wire/20261102404580/ichor-holdings-ltd-announces-third-quarter-2026-financial-results)) |
| (b) | AEIS 태국 공장 매출 시작, **2028년 생산능력 >$5B로 2028년까지 수요를 충족한다는 회사 발언** → 2028-06 전 해소 쪽 |
| (c) | 고객인 장비 OEM. UCTT 총마진 16.9%, ICHR 15.8%로 가격결정력이 약함. AEIS 41.5%, MKSI 가이던스 47.5% |
| (e) | 모두 고점 대비 -44~-76%. UCTT·ICHR은 연초 대비 +46·+47%였다가 6월 이후 -57·-62% |

### (4) 테스트
| 항목 | 내용 |
|---|---|
| (a) | TER Q3 $1,306M(+70%), Q4 $1.25–1.35B로 횡보 가이던스를 내자 주가가 하락함([8-K 10-27](https://www.sec.gov/Archives/edgar/data/0000097210/000119312526434981/ter-ex99_1.htm), [247wallst](https://247wallst.com/cards/teradyne-q3-2026-earnings-ter-01m60ztabhwe15pys2j1erv5ns)). **FORM Q3 $280.5M(+38%). CFO는 "capacity is the limiting factor… number one company priority"라고 말함**([stockstory 10-29](https://stockstory.org/us/stocks/nasdaq/form/news/earnings-call/form-q3-deep-dive-capacity-constraints-and-photonics-growth-shape-cautious-outlook), 2차 출처라 원고 확인 필요). AEHR Q1 FY27 $33.0M(+200%), 수주 $46.7M, 실효 수주잔고 $109.3M, FY27 $150M([8-K 11-02](https://www.sec.gov/Archives/edgar/data/0001040470/000165495426009385/aehr_ex991.htm)). COHU 수주 +126%, 테스트셀 가동률 82%([panabee](https://www.panabee.com/news/cohu-earnings-q3-2026), AI 생성 페이지라 확인 필요) |
| (b) | FORM Farmers Branch 공장이 2027년 내내 선형으로 증가 → 2027년 말~2028-06 전 완화. AEHR는 대만 OSAT용 FOX-XP를 2027년 초 설치 |
| (c) | FORM은 가격 인상 없음. 마진은 원가 절감·관세 환급(일회성) 덕분 → 가격결정력 증거가 약함 |
| (e) | AEHR는 연초 대비 +152%로 여전히 혼잡. COHU +94%. FORM·TER는 고점 대비 -50%대 |

### (5) AI 서버 전력 모듈
| 항목 | 내용 |
|---|---|
| (a) | VICR Q3 $197.1M(+78.5%), **수주잔고 $406M(전년 대비 +166%)**, 총마진 68.3%, 로열티 $66.6M(전년 $21.7M)([8-K 10-20](https://www.sec.gov/Archives/edgar/data/0000751978/000119312526425697/d153882dex991.htm)) |
| (b) | 부지 2곳을 추가로 사들여 Fab-1 대비 약 5배 생산능력 계획. 가동 시점은 확인 필요 |
| (c) | **Vicor**. VPD 특허 라이선스(Stage-2 로열티)와 ITC 조사가 협상 지렛대. 이 구간에서 가격결정력 증거가 가장 명확한 축 |
| (e) | 고점 대비 -63%, 6개월 -58%. 10-20에 7% 급등한 뒤 모두 반납 |

## 2. 가격 참고값(키움, 12-04 종가 추정)
| 티커 | 시총 | 연초 대비 | 6개월 | 52주 고점 대비 |
|---|---|---|---|---|
| ASML | $511B | +24% | -18% | -34% |
| KLAC | $190B | +20% | -24% | -52% |
| TER | $36.7B | +21% | -37% | -52% |
| MKSI | $14.1B | +31% | -36% | -53% |
| NVMI | $10.4B | -1% | -35% | -47% |
| ONTO | $9.2B | +19% | -27% | -51% |
| AEIS | $8.9B | +6% | -27% | -44% |
| VICR | $6.5B | +28% | -58% | -63% |
| FORM | $6.3B | +44% | -36% | -50% |
| CAMT ⚠ | $4.6B | -7% | -42% | -54% |
| COHU ⚠ | $2.1B | +94% | -14% | -40% |
| UCTT ⚠ | $1.8B | +46% | -57% | -74% |
| AEHR ⚠ | $1.7B | +152% | -45% | -65% |
| PLAB ⚠ | $1.6B | -18% | -19% | -53% |
| ICHR ⚠ | $1.0B | +47% | -62% | -76% |

## 3. 부족 근거는 강하나 덜 오른 후보(가설, 매수 신호 아님)
다음 실적일은 대부분 회사 공지가 없음. 과거 패턴상 2027-01말~02월로 추정하며, 모두 **확인 필요**.

| # | 티커 | 가장 중요한 증거 1개 | 주요 위험 | 다음 실적 |
|---|---|---|---|---|
| 1 | ASML | 2027·28 공급이 수요에 못 미침 + 2027·28 가격 인상 예상(10-14/15) | 중국 국산 DUV, 2028~29 사이클 정점, 대형주라 '다음 샌디스크'형 탄력은 제한적 | 2027-01말 추정(확인 필요). 이때 나오는 2027 가이던스가 점화 촉매 |
| 2 | VICR | 수주잔고 +166%, 총마진 68%, 로열티 3배 | 고객 집중, 특허 소송 결과, 5배 증설 이후 공급 과잉 | 2027-01 하순 추정(확인 필요) |
| 3 | CAMT ⚠ | 2027 >$800M(+35%)을 1년 앞서 제시 | HBM·CoWoS 투자 감속, 이스라엘 지정학 | 2027-02 추정 |
| 4 | NVMI | 대형 메모리 주문 + 공급망 한계 발언 | 2027 하반기 XPS 경쟁 진입(회사 언급), 메모리 투자 정점 | 2027-02 추정 |
| 5 | FORM | 생산능력이 유일한 제약이라는 CFO 발언 | 2027년 증설로 희소성 해소, 일회성 마진 | 2027-02 초 추정 |
| 6 | ONTO | 매출 +88%, 여러 해 앞의 투자 계획이 보임 | 재고 $424M로 증가, 패키징 투자 감속 | 2027-02 추정 |
| 7 | AEIS | IC·세라믹 조달 제약 속 데이터센터 +49% | 2028년까지 생산능력 충분(희소성 약함) | 2027-02 초 추정 |
| 8 | AEHR ⚠ | 실효 수주잔고 $109M = FY27 가이던스의 73% | 단일 하이퍼스케일러 의존, 연초 대비 +152%로 변동성 큼 | FQ2: 2027-01 초 추정 |

2027 상반기 점화 촉매(공식 일정 기반):
- ASML Q4 실적과 2027 가이던스 및 가격 인상 반영(2027-01, 날짜 확인 필요)
- Nova 신규 클린룸 가동(2026년 말)
- AEHR 대만 FOX-XP 설치(2027년 초)
- FORM Farmers Branch 생산 증가 속도
- PLAB FQ4 실적 **2026-12-09**([finviz 헤드라인](https://finviz.com/news/424254/photronics-to-report-fiscal-fourth-quarter-2026-results-on-december-9-2026))

공식적인 '가격 인상 발표'를 확인한 곳은 ASML(Reuters 보도 기준)뿐임. 나머지 회사의 가격 인상은 확인 필요.

## 4. 이미 반영된 혼잡 종목
- **KLAC**: $190B, 품질 프리미엄. 고점 대비 -52%지만 여전히 기관 핵심 보유 종목
- **AEHR**: 연초 대비 +152%, 4월 한 달 +144%. 개인 투자자 테마로 혼잡
- **COHU**: 연초 대비 +94%, 15개 중 6개월 낙폭이 가장 작음(-14%)
- **TER**: 횡보 가이던스에도 높은 기대가 남아 있음(10-28 -6.6%)
- 참고: UCTT·ICHR는 혼잡이라기보다 저마진(16%) 위탁생산형이라 '희소 부품' 조건에 맞지 않음

## 5. 지난 6개월(2026-06-01~12-04) +100% 이상 오른 종목
- 조사한 15개 종목 중 **해당 없음**(전부 -14~-62%).
- 이 구간의 더 넓은 미국 상장 종목은 **확인 필요**: 키움 누적 등락률 순위 조회 결과가 비어 있었음.
- 참고로 연초 대비 +100%를 넘은 종목은 AEHR(+152%)뿐임.

## 6. 메모리 사이클 종료 신호(메모리는 후보에서 제외)
| 신호 | 근거 | 판정 |
|---|---|---|
| 가격 상승률 급감속 | 일반 DRAM 3Q26 +13–18%([TF 07-03](https://www.trendforce.com/presscenter/news/20260703-13134.html)) → 4Q26 +10–15%([TF 09-30](https://www.trendforce.com/presscenter/news/20260930-13258.html)). 11-27 TrendForce 기준 시나리오: 4Q26 초부터 구매 둔화, 2027년 상승폭 축소, 2027 하반기 보합, **1Q28부터 전 품목 하락**. 비관 시나리오는 4Q27부터 하락([TF 11-27](https://trendforce.com/presscenter/news/20261127-13327.html)) | 감속 진행 중 |
| 증설·신규 진입 | 삼성·SK 4개 신규 팹에 800조원, 5년 안에 국내 DRAM 생산능력 2배 목표([TF 06-30](https://trendforce.com/news/2026/06/30/news-samsung-sk-hynix-800-trillion-won-expansion-strains-chipmaking-tool-supply-potentially-pressures-tsmc-and-intel)). 2026~28 비트 공급이 강하게 늘어남(TF 11-27) | 있음 |
| 재고 증가 | TrendForce 비관 시나리오의 '공급망 재고 축소' 가정 외에 공식 재고 데이터는 없음 | 확인 필요 |
| 좋은 실적에도 주가 하락 | 7월 이후 SNDK·WDC -44%, STX -33%, MU -22%. WDC는 실적 상회에도 -3%([TNW 10-27](https://thenextweb.com/news/memory-stocks-slide-despite-blowout-earnings)) | 뚜렷함 |

함의: 장비 쪽의 메모리 노출(NVMI·FORM·TER·CAMT)은 2027년 수주는 강해도 2028년 가격 하락 시나리오가 할인 요인임. 장비 주가 급락과 메모리 정점 우려는 같은 축으로 움직이는 것으로 보임(가설).

## 리스크/미검증
- FORM·AEIS·COHU 발언은 2차 요약 출처임. 원고 원문 확인 필요.
- 시가총액은 키움 '시가총액'(천 USD로 해석). KLAC는 액면분할을 반영한 수정주가로 보임.
- 6개월 수익률은 월별 수익률 복리 계산이라 일별 종가 기준과 약간 다를 수 있음.
