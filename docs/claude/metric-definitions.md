---
id: metric-definitions
type: registry
status: current
as_of: 2026-12-22
summary: "같은 이름의 숫자(HWM 대비·총자산·현금·R5·카드 낡음)가 어디서 어떻게 계산되는지 가리키는 등록부. 값은 적지 않는다(두 번째 원본 금지). 원본은 코드 상수·계산 함수·규칙 파일 절."
consumers: "사장실 회사PC 스레드·Cowork 세션(숫자를 옮겨 적거나 비교할 때). 자동 코어·예약 작업은 읽지 않음"
authority: "order_authority=false · quantity_authority=none · 표시·참고 전용. 이 문서와 원본이 다르면 원본이 맞다"
source_decision: "video-ideas-1130 안 A 1단계(docs/claude/video-ideas-1130-handoff.md 2-2)"
---

# 지표 정의 등록부

## 쓰는 법
- 숫자를 보고서에 옮길 때 그 숫자가 아래 어느 정의인지 ID(MD-…)를 함께 적는다.
- 값·줄 번호는 적지 않는다. 이름(상수·함수·절)으로 찾는다.
- **카드 본문에는 ID를 넣지 않는다.** 카드 절 글자가 바뀌면 해시가 어긋나 그 종목 주문표가 막힌다(auto_core_inputs.py CARD_SECTION_CHANGED).
- 정의가 바뀌는 변경(코드·규칙 파일)을 하는 세션은 같은 세션에서 이 표의 해당 줄을 고친다.

## 등록부

| ID | 지표 | 코드 원본(이름) | 규칙 원본 | 주의 |
|---|---|---|---|---|
| MD-V6-HWM | V6 계좌 선(HWM·1차선·접근·최대선) | `auto_core_rules.py` 상수 `V6_HWM_USD`·`V6_FIRST_LINE_USD`·`V6_APPROACH_USD`·`V6_MAX_LINE_USD`, 함수 `v6_account` | 통합점검 규칙 파일 V6 줄, `alert_policy.json` `hwm_initial_usd` | 고정값. 같은 값이 세 곳에 있음 |
| MD-S7-HWM | S7 HWM·낙폭 선 | `portfolio_exposure.py` `review_lines.hwm_usd` → `auto_core_tickets.py`가 받아 옮김 | S7 규칙 | V6와 **다른** HWM(이동). `auto_core_decide.py` `s7_hwm_usd`는 옮겨 적는 줄. "HWM 대비 −x%"는 반드시 MD-V6-HWM인지 MD-S7-HWM인지 붙인다 |
| MD-R5-REVIEW | R5 검토 | S7 peak review가 `REVIEW_OPEN`인지(`auto_core_rules.py` 함수 `r5_state`) | 규칙 파일 2-3)(3) | **`R5_REVIEW_FRACTION`(상수)은 검토 정의가 아니다.** `auto_core_compare.py`의 거리 계산에만 쓰인다 |
| MD-R5-NEAR | R5 근접 | `auto_core_rules.py` 상수 `R5_NEAR_FRACTION`, 함수 `r5_state` | 규칙 파일 2-3)(3) | |
| MD-EQ-V6 | 총자산(V6·N용) | `auto_core_tickets.py` `rule_file_nominal`(현금 = `auto_core_decide.py` `equity_cash`) | 규칙 파일 1)·2-3)(1) | |
| MD-EQ-S7 | 총자산(S7용) | `portfolio_exposure.py` `closing_equity` | S7 규칙 | MD-EQ-V6와 계산 경로가 다름. 다른 값이 나온 날이 기록되면 handoff 2-5대로 우선순위를 올린다 |
| MD-CASH-BUY | 매수 현금 | `auto_core_decide.py` `order_available_cash`, 원천 `fc_ord_alowa`(`kiwoom_broker_shadow.py`) | CLAUDE.md Hard safety(현금 = 주문가능금액) | |
| MD-CASH-EQ | 총자산용 현금 | `auto_core_decide.py` `equity_cash` | t2-equity-cash(2026-10-13) | 검사 실패 시 세 현금 값 중 최소(MIN_FALLBACK). MD-CASH-BUY와 다를 수 있음 |
| MD-CARD-STALE | 카드 낡음 | 코드 없음 — 통합점검 규칙 파일 안의 계산 블록("카드 낡음 계산(v3.12.18, 6-C …)" 절, 태그 `CARD_STALE*`) | `pick-6c-h1-result-2026-11-19.md`(v5 정의), `pick-redesign-6c-proposal-2026-11-19.md` | 통합점검이 매일 돌리는 지시문 안 계산. 코어는 계산하지 않음 |

## 한계
- 코드 원본 칸의 이름이 코드에서 사라지면 시험 test_metric_definitions.py가 실패한다. 이름은 그대로인데 뜻·값이 바뀐 것, 규칙 원본·주의 칸은 보지 않는다(handoff 2-4 연결표 ⑤).
