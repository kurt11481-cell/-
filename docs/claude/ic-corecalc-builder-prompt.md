---
id: ic-corecalc-builder-prompt
title: "통합 점검용 코어 계산값 도우미 ic_core_values.py — ic-corecalc (초안, 큐 등록 전)"
date: 2026-12-05
status: "초안 — ③ 검수 뒤 ② 구현 스레드가 고쳐서 큐에 올린다. docs/claude/_dev-queue/ 파일을 아직 만들지 않는다"
class: "general(새 읽기 전용 스크립트 1개와 그 시험. 기존 파일·코어·정책·주문 경로를 고치지 않음). 개발 큐 general: Builder → Judge → READY_TO_MERGE"
source: "설계 docs/claude/ic-corecalc-1205-proposal-2026-12-05.md 4-1절·7절 H1-1. 사장 지시 2026-12-05 09:12 KST '근본 해결 진행'"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드 쓰기 없음 · 예약 작업 변경 없음(도우미는 예약이 부르기 전에는 아무도 실행하지 않는다)"
---

## 목표
통합 점검(06:40 예약)이 가격 판정을 손으로 계산하지 않도록, 코어가 이미 모아 둔 자료를 코어 계산 함수 그대로 돌려 값을 표준 출력으로 내는 읽기 전용 도우미를 만든다. 계산식을 새로 쓰지 않는다. 주문표·수량·예산·S7은 다루지 않는다.

## 바꿀 파일 (이 3개만, 모두 새 파일)
- manage-us-stock-strategy/scripts/ic_core_values.py — LF, ASCII만(주석·문자열 포함)
- manage-us-stock-strategy/tests/test_ic_core_values.py — LF
- docs/claude/ic-corecalc-report.md — LF, 보고

## 먼저 읽을 것 (고치지 않는다)
- manage-us-stock-strategy/scripts/auto_core_decide.py 624~640행(연구 기록 읽기·R-REC1 창), 652~672행(대상 종목·봉 읽기), 730행(card_check), 994~1005행(card_accepted_on·portfolio_accepted_on), 1028~1095행(evaluate_session 앞부분 — series 만들기와 judge), 1135~1160행(shock_of·계좌 충격 관문·by_symbol 모양).
- manage-us-stock-strategy/scripts/auto_core_rules.py 220행 build_series, 294행 raw_common, 349행 _hold_state, 388~409행 _event_state·_event_day, 520~641행 c8_thresholds·evaluate_symbol, 796행 rrec1, 991~1003행 rg2_benchmark·m6_listed.
- manage-us-stock-strategy/scripts/auto_core_inputs.py load_registry·load_watchlist·card_check·m6_documents·load_research.
- manage-us-stock-strategy/scripts/auto_core_bars.py load_symbol. manage-us-stock-strategy/scripts/auto_core.py 189~200행(history_path·known_exchange — 모양만 본다).
- manage-us-stock-strategy/tests/test_auto_core_rules.py(가짜 봉 만드는 법 참고만. 이 파일은 고치지 않는다).

## 사양
### 구조
- 맨 위 import는 표준 라이브러리만. 저장소 모듈(auto_core_rules·auto_core_inputs·auto_core_bars·auto_core_decide·auto_core_tickets·regular_session_close_history·run_portfolio_exposure_review)은 `values` 계산 함수 안에서 import한다(뒤의 `apply`가 저장소 없이도 돌게).
- 순수 함수 `compute(*, evaluation_session, calendar, bars, holdings, members, sectors, checks, multipliers, facts, research, ev3, m6_docs, approved_buy) -> dict`: 파일·시계·네트워크를 쓰지 않는다. 안에서 하는 일은 아래뿐이다.
  1. 종목(보유 ∪ 관심)마다 `rules.evaluate_symbol`을 evaluate_session의 judge와 **같은 키워드 인자**로 부른다.
  2. series = status OK이고 split_suspects가 빈 종목만 `rules.build_series(bars[s]["adjusted"], sorted(calendar["sessions"]), evaluation_session)`.
  3. 종목마다 `rules.rrec1`을 shock_of와 같은 인자로, 계좌용은 candidate=None과 portfolio_accepted_on으로 부른다. research_sessions는 research["sessions"]에 evaluation_session을 더한 것(오늘 기록이 써질 것으로 보는 가정 — 출력 `assumed_today_record: true`).
  4. `rules.m6_listed(symbol, m6_docs)`.
  5. 덧붙임(표시용, 판정 아님): 유지 중인 C5+·C5-의 선 값과 1세션째 날짜(raw_common의 C5 목록에서 지금 이어진 pending/hit 구간의 첫 세션, 그 세션의 hi20/lo20), 사건형 묶음이 hit일 때 성립 세션(`rules._event_day`), ret1·ret5와 C8 문턱.
- 결과 모양(schema "ic-core-values-1.0"): evaluation_session, source, assumed_today_record, facts_scope("prior_records"), rules_sha256(auto_core_rules.py 원본 바이트), symbols{코드: {status, reasons, indicators, triggers[{id, group, side, state, previous_state, new, source}], groups{묶음: state}, hold{}, event_days{}, margins}}, shock{portfolio{status, open, event, rg, ds1, closed_at, reasons}, by_symbol{코드: {status, open, rg}}}, m6{코드: s}, state_lines(문자열), state_lines_sha256.
- state_lines: 종목 코드 오름차순으로 한 줄씩 `코드|id:state,id:state,...`(id 오름차순, triggers의 state 그대로), 그 뒤 `RREC|open:<true/false/unk>,RG1:..,RG2:..,RG3:..,RG4:..`(계좌), 종목별 `RREC:코드|...` 줄, `M6|코드:s,...`. 줄 끝은 \n, 마지막 줄 뒤에도 \n. sha256은 이 문자열의 UTF-8 바이트.
- 출력 어디에도 보유 수량·현금·평가 금액·계좌 식별자를 넣지 않는다(보유 종목 코드만).

### 명령
- `python ic_core_values.py values [--as-of YYYY-MM-DD] [--repo PATH] [--compact]`: 저장소에서 자료를 읽어 compute를 부르고 JSON을 표준 출력에 낸다. `--compact`면 state_lines와 그 sha256, 종목별 status·reasons만 낸다.
  - 시각 = 지금(KST). `--as-of`가 있으면 그 날 06:40 KST로 본다. 평가 세션 = `run_portfolio_exposure_review.expected_completed_session(calendar, now)`. 달력 = `regular_session_close_history.load_production_snapshot(now)` → `calendar_from_snapshot`(없으면 종료 코드 2, 표준 출력 `{"status":"FAIL","reasons":["SESSION_CALENDAR_UNAVAILABLE:..."]}`).
  - 보유 = 그 날(KST) `workspace/outputs/auto-core/<날>/kiwoom_broker_snapshot.shadow.json`을 `auto_core_decide.snapshot_holdings`에 넣은 것. 파일이 없거나 못 읽으면 FAIL(`BROKER_SNAPSHOT_MISSING`) — 다른 파일로 대신하지 않는다.
  - 봉 = decide 652~672행과 같은 대상 종목(보유 ∪ 관심 ∪ SOXX ∪ rg2_benchmark들)에 `load_symbol`. 거래소는 `<closes_root>/history/<코드>.close-history.json`의 exchange(없으면 "NASDAQ") — auto_core 모듈을 import하지 않고 그 파일을 직접 읽는다.
  - 연구 기록 = `inputs.load_research(root, run_day=<그 날 하루 전 KST 날짜>, calendar_sessions, decide_time=now, registry, window_start=<R-REC1 60세션 창 첫 세션>)`의 facts·damage·sessions(오늘 기록은 아직 없다고 본다).
  - 배수 = stock-strategy-system/alert_policy.json의 portfolio_exposure_policy.nominal_multipliers(읽기만). ev3 = `rules.ev3_dates`(docs/claude/recovery-gate-R-REC1-2026-10-09.md 본문). m6 = `inputs.m6_documents(docs/claude)`. approved_buy = `auto_core_tickets.APPROVED_BUY`.
  - 파일을 만들거나 고치지 않는다. 표준 오류에는 사유만.
- `python ic_core_values.py values --series-json FILE ...`: 시험·대조용 입구. FILE = {"evaluation_session", "holdings":[코드], "bars":{코드:{"sessions":{날짜:{close,high,low,volume}}}}}를 status OK 봉으로 감싸 compute에 넣는다(source "series-json"). 등록부·관심 명단 등 나머지 입력은 같다.
- `python ic_core_values.py apply --run-doc IN --state-lines FILE --sha256 HEX --out OUT`: 표준 라이브러리만. FILE의 sha256이 HEX와 다르면 종료 코드 3, 아무것도 쓰지 않는다. 같으면 IN(JSON, 대시보드 run 문서 — triggers[{code, items[{id, state, ...}]}])의 복사본에서, state_lines에 있는 (코드, id)의 item state를 아래 표로 바꿔 넣고 OUT에 쓴다: hit→hit, review→hit, pending→near, none→none, unk→unk, info→(건드리지 않음). item id가 "A·B"처럼 가운뎃점으로 묶여 있으면 묶인 별칭 가운데 가장 센 상태(hit > near > unk > none)를 넣는다. state_lines에 없는 id(공식 사실 등)는 건드리지 않는다. state_lines에는 있는데 run 문서에 없는 (코드, id)가 hit·review·pending이면 고치지 않고 `missing` 목록에 넣는다. 표준 출력 한 줄: `APPLIED changed <n> same <m> missing <k> [목록]`. IN을 덮어쓰지 않는다(OUT이 IN과 같은 경로면 종료 코드 3).

## 지켜야 할 것
1. 허용 파일 3개 밖은 만들지도 고치지도 않는다. auto_core*.py·시험 test_auto_core*·정책·상태·tools·CLAUDE.md는 읽기만.
2. 판정 식·문턱·상수를 도우미 안에 다시 쓰지 않는다. `rules.C`·`rules.COMMON_RULES` 등은 읽기만. evaluate_session·plan·주문표 함수를 부르지 않는다.
3. 권한 표지 이름 글자를 새 파일(스크립트·시험·보고)에 쓰지 않는다(시험에 필요하면 "order_" + "authority"처럼 이어 붙이지 말고 그 단언 자체를 빼고 보고에 적는다).
4. 스크립트를 실제 저장소 자료에 대고 돌리지 않는다(시험은 임시 폴더와 가짜 자료만). 키움·네트워크·pip 없음. git은 status·diff·log만. `python -c` 쓰지 않음.
5. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 시험 (test_ic_core_values.py — 임시 폴더·가짜 자료만)
- compute 충실도: 가짜 달력·봉(80세션 이상, 신고가 돌파 유지·가짜 돌파·눌림 반등·5세션 급등이 각각 나오는 종목)으로 compute 결과의 triggers·groups가 같은 인자로 직접 부른 `rules.evaluate_symbol` 결과와 같고, shock이 직접 부른 `rules.rrec1`의 status·open·rg와 같다.
- 자료 없음: 평가 세션 봉이 없는 종목·split_suspects가 있는 종목은 status UNK와 사유, 모든 트리거 unk. 다른 종목은 영향 없음.
- state_lines: 줄 순서·모양 고정, sha256 = 문자열 바이트 해시, 같은 입력 두 번이면 같은 값.
- 출력 계약: 결과 JSON 글자에 holdings 수량이 없다(가짜 보유 수량 987654를 주고 그 숫자가 출력에 없음).
- apply: 해시 불일치면 종료 3·OUT 없음 · 상태 덮어쓰기(손으로 틀리게 넣은 state가 고쳐지고 changed 수가 맞음) · "C5+·BE5" 묶음 id 처리 · 공식 사실 id는 그대로 · missing 목록 · IN 바이트 불변.
- 소스 계약: 스크립트가 ASCII뿐이고, 글자 "evaluate_session("·"write_json"·"bridge"·"kiwoom_query"가 없다(스냅숏 파일 이름의 kiwoom_broker_snapshot은 허용).
- values CLI: 임시 저장소 모양(달력 로더·스냅숏을 가짜로 바꿔 끼우는 인자나 monkeypatch)으로 스냅숏 없음 → FAIL BROKER_SNAPSHOT_MISSING, 달력 없음 → FAIL.
- Builder 시험 명령(이 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_ic_core_values*.py"`. 전체 시험은 돌리지 않는다(파이프라인이 한다).

## 보고 docs/claude/ic-corecalc-report.md
- (a) 만든 함수·명령 목록과 각 함수가 부르는 코어 함수(파일:행) · (b) 시험 이름과 결과 마지막 3줄 · `git diff --stat`
- (c) 병합 뒤 할 일: 사장실 스레드가 H1-2(과거 재현)·H1-4(아침 1회)를 읽기 전용으로 돌린다. 예약 지시문은 이 작업으로 바뀌지 않는다.
- (d) 확인 필요: decide와 인자가 어긋날 수 있는 곳(오늘 연구 기록 가정·보유 스냅숏 시각)을 숨기지 않고 적는다.
- 수량·금액·계좌 식별자를 적지 않는다. 표지 문자열 대신 '권한 표지 4종 줄 변경 없음'.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| `ic_core_values.py values` 표준 출력(코어 계산값·state_lines). 파일 산출 없음 | 끊김 — 지금은 아무도 실행하지 않는다. 메울 변경: 통합 점검 예약 trig_01YWzNq847nJfNgDUnnukBqP 새 로더(설계 4-2절), 승인 경로 = 사장 직접 입력 `예약 작업 변경 승인: 보유·관심 종목 통합 점검`(docs/claude/active-decisions.md:33-34) | 끊김 — 새 로더가 들어오면 통합 점검 3)·기록 전 검증(docs/claude/integrated-check-prompt-v3.12.24-2026-12-04.txt:176) → 연구 기록 integrated_check_run → manage-us-stock-strategy/scripts/auto_core_decide.py:771 비교 | 대시보드 가격 트리거·충격 관문·매수 요건 4·5 표시와 통합 점검 알림이 코어 값 기준이 됨. 선: 판정 차이 가격 항목 0건 | 끊김 — 새 로더의 도우미 해시 대조·실행 실패 푸시(설계 4-2절 1), 값 어긋남은 manage-us-stock-strategy/scripts/auto_core_decide.py:778 판정 차이 문구(기존 길) | 끊김(예약 변경 전까지 의도된 대기 — 같은 제안 ic-corecalc-1205에 메울 변경·승인 경로를 붙임) |

## Judge 확인 항목
1. diff가 새 파일 3개뿐이다. 기존 파일 변경 0. 권한 표지 이름이 든 추가 줄이 없다.
2. 스크립트에 판정 식·문턱 숫자를 새로 쓴 곳이 없고, 트리거·충격 관문 값은 rules.evaluate_symbol·rules.rrec1·rules.m6_listed 호출 결과다. 인자가 auto_core_decide.py judge(1073~1085행 근처)·shock_of(1140~1151행 근처)와 같다(다른 곳은 보고 (d)에 이유와 함께 있다).
3. 스크립트가 파일을 쓰는 곳은 apply의 --out 하나뿐이고 values는 쓰지 않는다. 키움·네트워크·주문표 함수 호출이 없다. 출력에 수량·금액·계좌 식별자가 없다.
4. 자료가 없을 때 대신 계산하지 않고 unk·FAIL로 낸다(fail-closed).
5. 새 실패 0. 보고서 (a)~(d) 있음. 연결표의 끊김 칸마다 메울 변경과 승인 경로가 있다.

```dev-run
{"task_id": "ic-corecalc", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 120, "builder_timeout_min": 60, "allowed_paths": ["manage-us-stock-strategy/scripts/ic_core_values.py", "manage-us-stock-strategy/tests/test_ic_core_values.py", "docs/claude/ic-corecalc-report.md"], "target_tests": ["test_ic_core_values*.py"], "commit_message": "feat(ic-corecalc): read-only helper that returns the core's own trigger and R-REC1 values for the integrated check (values, apply); no schedule or core change"}
```

조언 기록: 초안은 Fable 세션이 썼다(같은 모델 조언 생략 — 지침 7절). 큐에 올리기 전 ③ 검수 스레드가 독립 점검한다.
