---
id: redesign-t2-compare-b7-2026-12-04
title: "T2 비교 모드 미설명 차이(B7) 설명 기록 — 11-19~12-04 (11-17·18 남은 것 포함)"
date: "2026-12-04"
status: "기록 30건(LLM_ERROR) · 미설명 유지 7건(CRWD 분할 의심, 사유 있음) · 코드 수정 필요 0"
authority: "표시·기록 전용 · 주문·정책·상태·관문 무관"
consumers: "auto_core_compare.py R2 연속 일수(다음 decide, 표시) · t2-gate REMOVE-v2 조건 1(차이 분류 의무)"
source: "workspace/outputs/auto-core/2026-11-17~2026-12-04/compare.json·decision.json · workspace/outputs/research-records/같은 날짜/research-record.json integrated_check_run · regular-session-closes/history(SOXL·SOXX) · 규칙 파일 v3.12.17~v3.12.22(같은 문구 행)"
---

## 결론
- 계기: 코어 next_action_for_cowork "판정 차이 N건 — 설명 기록 필요"가 11-18 기록(28934c0) 뒤 처리되지 않아 매일 반복됐다. 사장 지시 2026-12-04 09:15 KST "이어서 적어"(스레드 'NTSK·PANW 급등 경보 검토').
- redesign-t2-compare-explained.json에 **LLM_ERROR 30건** 추가(63 → 93건). 코어 쪽 결함 0건.
- 미분류로 남은 것은 CRWD 7건뿐이고 사유는 아래에 적었다. 12-01~12-04 실행일은 모두 설명됨.

## 분류 (30건, 모두 LLM_ERROR — 코어가 규칙과 같음)
| 유형 | 날짜(실행일) | 건수 | 원인 |
|---|---|---|---|
| buyReq:CRWD:4 | 11-19·20·21·24·25 | 5 | M6 7종목 카드(10-17판)에 CRWD가 있는데(grep -c 1) LLM이 '비교 카드에 없음'. 11-17·18과 같은 원인 |
| buyReq:CRWD:3 | 11-21·25·26·28 | 4 | 카드 표 공식 사실 1개로 ③ 충족인데 LLM이 '지표 모름'으로 막음(카드 표 N 누락 반복 유형) |
| R5:SOXL | 11-21 | 1 | 종가 $30.875 ≤ 0.75×P인데 LLM none(다른 날은 '근접'으로 적음) |
| LITE:new_low | 11-24·25·26·28 | 4 | 신저가 이탈 붕괴선을 규칙 109행대로 고정하면 유지 중(코어), LLM은 매일 바뀌는 20세션 저점을 써서 놓침 |
| SOXL:new_low | 11-24·25·26·28·12-01 | 5 | 위와 같음 |
| MU:crash_alert | 11-25 | 1 | 하루 −11.04% ≤ −10%(U8)인데 LLM quiet |
| MU·SOXL:oversold_rebound | 11-26 | 2 | 11-25 C2+ 사건을 11-26 실행만 놓침(11-28부터 LLM도 hit) |
| RREC:RG4 | 11-28 | 1 | SOXX 5세션 σ 9.9% > 1.5σ60 6.4% → 미충족인데 LLM 충족 |
| SOXL:spike_alert | 12-01·03·04 | 3 | 5세션 +28.3%·+29.2%·+48.7% ≥ 25%(카드 SOXL 5세션 T)인데 LLM이 5세션 조건을 안 봄. 11-13·14와 같은 원인 |
| NTSK:new_high | 12-02·04 | 2 | 돌파선 고정(코어) vs 매일 바뀌는 20세션 고점(LLM) — 신저가 이탈과 같은 해석 차이 |
| buyReq:BE·PWR:5 | 12-04 | 2 | 12-03 SOXX 종가 < EMA50 = DS1 → RG3 처음부터. LLM은 GRID로 RG2만 보고 RG3 충족이라 적음 |

항목별 숫자·원문 행은 redesign-t2-compare-explained.json의 note·rule_quote에 있다.

## 미설명으로 둔 것 (7건)
- **CRWD:trend_break** 11-17·18·24·25·26·28, **CRWD:trend_recover** 11-20: 코어는 CRWD를 SPLIT_SUSPECTED:CRWD:2026-07-02로 판정 안 함(unk), LLM은 ÷4 분할 보정 일봉으로 C3-·C3+를 판정했다. 코어의 fail-closed 처리(입력 이상이면 판정하지 않음)는 설계대로라 CORE_BUG가 아니고, LLM이 규칙을 틀린 것도 아니라 LLM_ERROR로도 적지 않는다. 원인은 입력 상태(분할 기록 전)다. CRWD 분할 기록이 들어오면 사라진다. 그동안 이 날짜들은 R2 하루 통과가 안 된다(표시 전용).

## 같은 실수가 반복된다 — 다음 규칙 개정 후보
- **C5 선을 매일 바꿔 읽음**(LITE·SOXL 신저가, NTSK 신고가 11건): 12-04 실행이 '매일 갱신되는 20세션 종가 고점 기준(어제와 같은 해석)'이라고 스스로 적었다. 109·118행에 "성립 뒤에도 1세션째 선을 그대로 쓴다"를 한 줄 더하면 막힌다.
- **SOXL C8+ 5세션 조건 누락**(11-13부터 5번째): 112행 SOXL 'T = 20%·5세션 25%'를 급등 쪽에도 적용한다는 문장을 분명히 하면 막힌다.
- **DS1 누락**(RG3): 102행 DS1 문장을 RG3 판정 칸 바로 옆에 다시 적는 것이 후보.
- 10-27~11-03 기록의 제안(결정론 값 — 트리거·매수 요건·R5·R-REC1 — 은 코어 decision.json 값을 그대로 옮기고 LLM은 공식 사실·뉴스만)이 여전히 가장 큰 해결책이다. 예약 지시문 변경이라 사장 직접 입력 '예약 작업 변경 승인: 보유·관심 종목 통합 점검'이 필요하다.

## 코드 수정이 필요한 것
- 없음(코어 쪽 결함 0건).

검토 완결: 원문 확인 — 13개 실행일 compare.json unexplained·decision.json(symbols·buy_requirements·shock)·research-record integrated_check_run(triggers·buyReq·needs)·SOXL/SOXX close-history 재계산·규칙 파일 101·102·106·109·112·113·118·126·134행은 사장실 회사PC 스레드가 직접 확인 · 하위 에이전트 0 · 미해결 0(CRWD 7건은 사유와 함께 미분류) · 계좌 금액 없음.
