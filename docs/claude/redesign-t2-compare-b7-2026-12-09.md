---
id: redesign-t2-compare-b7-2026-12-09
title: "T2 비교 모드 미설명 차이(B7) 설명 기록 — 12-05·12-09 실행"
date: "2026-12-09"
status: "기록 4건(LLM_ERROR) · 미설명 0 · 코드 수정 필요 0"
authority: "표시·기록 전용 · 주문·정책·상태·관문 무관"
consumers: "auto_core_compare.py R2 연속 일수(다음 decide, 표시)"
source: "workspace/outputs/auto-core/2026-12-02~2026-12-09/compare.json·decision.json · research-records/2026-12-05·2026-12-09/research-record.json integrated_check_run · regular-session-closes/history/BE.close-history.json · 규칙 파일 v3.12.24 101·108·110행"
---

## 결론
- 계기: 12-09 07:45 코어 next_action_for_cowork "판정 차이 2건 — 설명 기록 필요". 12-05 실행의 2건도 적지 않은 채였다(12-08 실행은 코어 HOLD로 비교 없음). 사장 결정 카드 '적어 (권장)' 2026-12-09 10:08 KST(스레드 '아침 코어 판정 차이·백업 경고 점검').
- redesign-t2-compare-explained.json에 **LLM_ERROR 4건** 추가(93 → 97건). 코어 쪽 결함 0건. 12-05·12-09 실행일 모두 설명됨.

## 분류 (4건, 모두 LLM_ERROR — 코어가 규칙과 같음)
| 항목 | 실행일 | 원인 |
|---|---|---|
| BE:false_breakout | 12-05 | 12-03 종가 $227.25 > 돌파선 $227.205 → 12-04 $215.58 아래 = C4- 성립. LLM이 BE에서 놓침(같은 실행이 PWR의 같은 C4-는 잡음) |
| PWR:pullback_rebound | 12-05 | LLM 'C6+ 12/01 성립'. 11-27 종가가 EMA20 아래였고 11-30은 눌림이 아니라 상승 → 12-01은 추세 회복(C3+)이지 C6+ 아님. 12-02~12-04 실행은 LLM도 false(코어와 같음) |
| BE:false_breakout | 12-09 | 12-04 C4-가 5세션 창(12-04·07·08) 안이라 유지 hit. LLM은 창 유지 누락 |
| R5:SOXL | 12-09 | 종가가 0.70×P 아래지만 S7 검토 완료·멈춤 없음 → peakReviews state = near(101행). LLM은 같은 실행에서 '검토 완료·멈춤 없음'이라 쓰고 state만 hit로 적음 — triggers R5(가격 상태)와 peakReviews(멈춤 상태) 칸 혼동 |

항목별 숫자·원문 행은 redesign-t2-compare-explained.json의 note·rule_quote에 있다.

## 같은 실수가 반복된다 — 다음 규칙 개정 후보
- **이벤트 규칙 5세션 창**(C4-): 이벤트 성립 당일이나 창 유지를 놓침. 108행 끝에 "성립 뒤 그날 포함 5세션 동안 hit로 적는다"를 한 줄 더하면 막힌다.
- **R5 두 칸 혼동**: 101행의 peakReviews state(멈춤 상태)와 triggers R5 state(가격 상태)가 다른 뜻이라는 것을 기록 직전 검증 항목으로 두면 막힌다.
- 근본 해결은 12-04 기록과 같다: 결정론 값은 코어 계산 함수 값을 그대로 옮기기(ic-corecalc-1205 설계). 규칙 개정은 예약 지시문 변경이라 사장 직접 입력 승인이 필요하다.

## 함께 확인한 것(기록 아님)
- BE 매도 근거 충족(C3-·BE7 + C4- 약 2개)인데 주문표 0건: 매도 회로는 S7 줄이기 권고나 카드 EXIT/TRIM이 있어야 열린다(auto_core_tickets.py _sell_gap_sources·_plan_sell). 12-09에 둘 다 없음 — 설계대로.

검토 완결: 원문 확인 — compare.json(12-02~12-05·12-09)·decision.json PWR·BE indicators(11-25~12-08 세션)·BE close-history·research-record 12-05·12-09·규칙 파일 101·108·110행·auto_core_rules.py 327~340행·auto_core_compare.py 256~269행은 사장실 회사PC 스레드가 직접 확인 · 하위 에이전트 0 · 미해결 0 · 계좌 금액 없음.
