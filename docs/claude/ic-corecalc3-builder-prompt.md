---
id: ic-corecalc3-builder-prompt
title: "통합 점검용 코어 계산값 도우미 ic_core_values.py — ic-corecalc3 (2판 그대로, 새 id로 다시 돌림)"
date: 2026-12-05
status: "2판 — ③ 검수(docs/claude/ic-corecalc-1205-review-2026-12-05.md 2절) 필수 5건 반영, ② 구현 스레드가 큐에 올림"
class: "general(새 읽기 전용 스크립트 1개와 그 시험. 기존 파일·코어·정책·주문 경로를 고치지 않음). 개발 큐 general: Builder → Judge → READY_TO_MERGE"
source: "설계 docs/claude/ic-corecalc-1205-proposal-2026-12-05.md 4-1절·7절 H1-1 · 검수 docs/claude/ic-corecalc-1205-review-2026-12-05.md 2절 F1~F5·3절 1 · 사장 지시 2026-12-05 09:12 KST '근본 해결 진행' · 사장 결정 2026-12-05 10:31 KST 안 B"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드 쓰기 없음 · 예약 작업 변경 없음(도우미는 예약이 부르기 전에는 아무도 실행하지 않는다)"
---

## 다시 돌리는 이유
ic-corecalc(같은 지시문 2판)는 2026-12-05 READY_TO_MERGE·Judge PASS였으나, 그 뒤 gemini-hk2b1a가 먼저 병합(d7106f0, 코드 파일 변경)되어 병합 때 STOP_BASE_MOVED(non_docs_commits, devpipe.py 2313~2314행)가 난다. 내용은 ic-corecalc 지시문 2판과 같고 id만 다르다. 이전 결과 참고: workspace/outputs/dev-runs/ic-corecalc/. ic-corecalc2(같은 내용)는 2026-12-05 Judge가 사용 한도(429)로 JUDGE_ERROR여서(시험은 새 실패 0) ic-corecalc3로 다시 돌린다.

## 목표
통합 점검(06:40 예약)이 가격 판정을 손으로 계산하지 않도록, 코어가 이미 모아 둔 자료를 코어 계산 함수 그대로 돌려 값을 표준 출력으로 내는 읽기 전용 도우미를 만든다. 계산식을 새로 쓰지 않는다. 주문표·수량·예산·S7은 다루지 않는다.

## 1판과 달라진 곳 (검수 F1~F5)
- F1: 공식 사실 묶음(good_news_drop·bad_news_rise, 곧 C7±와 그 묶음의 카드 트리거)과 NOCARD는 state_lines·apply 대상에서 뺀다. 통합 점검의 오늘 사실 판정을 덮어쓰지 않는다.
- F2: T1 result.json의 격리 종목을 decide와 같게 ISOLATED로 바꾼다. result.json이 없거나 FAIL이면 values는 FAIL.
- F3: load_symbol에 분할 기록(load_corporate_actions)을 넘기고, sectors는 decide와 같은 식으로 만든다.
- F4: apply가 트리거뿐 아니라 계좌 충격 관문(run 문서 shock.open·shock.rg, 계좌 블록 RREC 칸)과 매수 요건 4·5칸(buyReq rows c[3]·c[4])도 코어 값으로 덮어쓴다.
- F5: apply는 기존 키·기존 상태 어휘만 쓰고 새 키를 만들지 않는다. apply 출력이 auto_core_compare.compare와 그 스키마 검사를 깨지 않는다는 시험을 둔다(깨면 그날 decide 전체가 FAIL — auto_core_decide.py 781~785행).
- 검수 3절 1: apply 입력을 state_lines 파일이 아니라 values 출력 파일 전체로 바꾸고, 해시 검사와 읽기를 같은 바이트로 한다.
- 조언 반영(2판 보강): 카드가 대신한 공통 규칙 별칭 처리(replaced), 충격 관문의 사실 의존 칸(open·RG1·계좌 RREC·매수 요건 5칸)은 더 막는 쪽으로만, LLM 전용 id 제외, checks 만드는 법, compare 시험이 헛통과하지 않게, 자리값 전부 명시.

## 바꿀 파일 (이 3개만, 모두 새 파일)
- manage-us-stock-strategy/scripts/ic_core_values.py — LF, ASCII만(주석·문자열 포함. 한글 문자열이 필요하면 \u 이스케이프)
- manage-us-stock-strategy/tests/test_ic_core_values.py — LF
- docs/claude/ic-corecalc-report.md — LF, 보고

## 먼저 읽을 것 (고치지 않는다)
- manage-us-stock-strategy/scripts/auto_core_decide.py 169~207행(snapshot_holdings·t1_isolated), 463~470행(T1 result.json 읽기), 546~560행(달력·평가 세션), 624~640행(연구 기록 읽기·R-REC1 창), 648~680행(대상 종목·sectors·격리·분할 기록·봉 읽기), 730행(card_check), 771~785행(compare와 그 스키마 검사), 994~1003행(card_accepted_on·portfolio_accepted_on), 1028~1095행(evaluate_session 앞부분 — series 만들기와 judge), 1135~1185행(shock_of·계좌 충격 관문·shock 모양·requirement_row).
- manage-us-stock-strategy/scripts/auto_core_rules.py 70~100행(COMMON_RULES·CARD_KINDS), 220행 build_series, 294행 raw_common, 349행 _hold_state, 388~409행 _event_state·_event_day, 520~641행 c8_thresholds·evaluate_symbol, 796행 rrec1, 991~1003행 rg2_benchmark·m6_listed.
- manage-us-stock-strategy/scripts/auto_core_tickets.py 219~290행 buy_requirements(4칸 = m6, 5칸 = 충격 관문).
- manage-us-stock-strategy/scripts/auto_core_compare.py 50~70행(LLM_ONLY_IDS·SEPARATE_IDS·RESEARCH_GROUPS·_llm_hit), 160~300행 compare(트리거·buyReq·RREC 비교), COMPARE_SCHEMA.
- manage-us-stock-strategy/scripts/auto_core_inputs.py load_registry·load_watchlist·card_check·m6_documents·load_research.
- manage-us-stock-strategy/scripts/auto_core_bars.py load_symbol. manage-us-stock-strategy/scripts/run_portfolio_exposure_review.py expected_completed_session·load_corporate_actions. manage-us-stock-strategy/scripts/auto_core.py 189~200행(history_path·known_exchange — 모양만 본다).
- manage-us-stock-strategy/tests/test_auto_core_rules.py·test_auto_core_compare*.py(가짜 봉·가짜 decision 만드는 법 참고만. 고치지 않는다).

## 사양
### 구조
- 맨 위 import는 표준 라이브러리만. 저장소 모듈(auto_core_rules·auto_core_inputs·auto_core_bars·auto_core_decide·auto_core_tickets·regular_session_close_history·run_portfolio_exposure_review)은 `values` 계산 함수 안에서 import한다(뒤의 `apply`가 저장소 없이도 돌게).
- 상수 `EXCLUDED_GROUPS = ("good_news_drop", "bad_news_rise")`(공식 사실 묶음 — 통합 점검이 판정), `EXCLUDED_IDS = ("NOCARD",)`. 이 둘은 판정 식이 아니라 '도우미가 다루지 않는 범위' 표시다. 시험에서 `auto_core_compare.RESEARCH_GROUPS`와 같은지 단언한다. values는 실행 때 `auto_core_compare.LLM_ONLY_IDS`(읽기만)를 정렬해 excluded.ids에 더해 싣고, apply는 values의 excluded만 쓴다(apply는 저장소 import 없음). group이 None인 트리거(정보형 카드 트리거)도 state_lines·apply에서 뺀다.
- 순수 함수 `compute(*, evaluation_session, calendar, bars, holdings, members, sectors, checks, multipliers, facts, research, ev3, m6_docs, approved_buy) -> dict`: 파일·시계·네트워크를 쓰지 않는다. 안에서 하는 일은 아래뿐이다.
  1. 종목(보유 ∪ 관심)마다 `rules.evaluate_symbol`을 evaluate_session의 judge와 **같은 키워드 인자**로 부른다.
  2. series = status OK이고 split_suspects가 빈 종목만 `rules.build_series(bars[s]["adjusted"], sorted(calendar["sessions"]), evaluation_session)`(decide 1064~1066행과 같게).
  3. 종목마다 `rules.rrec1`을 shock_of와 같은 인자로, 계좌용은 candidate=None과 `auto_core_decide.portfolio_accepted_on`으로 부른다. card_accepted_on은 `auto_core_decide.card_accepted_on(checks[s])`. research_sessions는 research["sessions"]에 evaluation_session을 더한 것(오늘 기록이 써질 것으로 보는 가정 — 출력 `assumed_today_record: true`).
  4. 매수 요건 4·5칸: 종목마다 `auto_core_tickets.buy_requirements`를 `m6=rules.m6_listed(s, m6_docs)`, `shock=<3번의 그 종목 rrec1 결과 전체>`로 부르고 결과 `c[3]`·`c[4]`만 쓴다. 1~3칸에 들어가는 나머지 인자는 계산에 쓰지 않는 고정 자리값으로 넣고 그 칸들은 버린다 — 정확히: symbol=s, held=False, s7={}, nominal={"n": None, "status": "IC_CORE_VALUES"}, peaks={}, earnings=None, calendar_sessions=sorted(calendar["sessions"]), buy_session=None, evaluation_session=evaluation_session, generated_at=None, cash=None, close=None, check={"entry": None}, evidence={}, watch_status=None, research_block="IC_CORE_VALUES". held=False와 check={"entry": None}은 바꾸지 않는다(바꾸면 3칸이 evidence를 읽어 KeyError — auto_core_tickets.py 270~274행). 4·5칸 식을 도우미 안에 다시 쓰지 않는다.
  5a. 대신한 별칭(replaced): 종목마다 values의 triggers 가운데 source "card"인 id를 등록부 그 종목 card_triggers에서 찾아 `rules.CARD_KINDS[kind][1]`(대신하는 공통 규칙 id, None이면 없음)을 읽어 `replaced{공통 id: 카드 id}`로 싣는다(조회만 — evaluate_symbol 609~611행에서 그 공통 규칙은 triggers에 실리지 않는다. 예: BE의 BE5 kind new_high_hold가 C5+를 대신).
  5. 덧붙임(표시용, 판정 아님): evaluate_symbol 결과에 이미 있는 indicators·margins와 `rules.c8_thresholds` 결과만 싣는다. 새 계산(구간 첫 세션·사건 성립일 등)은 하지 않는다.
- 결과 모양(최상위 키 `"schema": "ic-core-values-1.1"`): status("OK"), evaluation_session, source, assumed_today_record, facts_scope("prior_records"), excluded{groups, ids}, rules_sha256(auto_core_rules.py 원본 바이트), t1_isolated[코드], symbols{코드: {status, reasons, indicators, triggers[{id, group, side, state, previous_state, new, source}], groups{묶음: state}, replaced{공통 id: 카드 id}, c8, margins}}, shock{portfolio{status, open, event, rg, ds1, closed_at, reasons}, by_symbol{코드: {status, open, rg}}}, buy_cells{코드: [c4, c5]}(각 {s, t}), m6{코드: s}, state_lines(문자열), state_lines_sha256.
  - symbols[].triggers에는 evaluate_symbol 결과를 그대로 싣되, apply와 state_lines는 EXCLUDED_GROUPS 묶음·EXCLUDED_IDS의 트리거를 쓰지 않는다.
- state_lines: 종목 코드 오름차순으로 한 줄씩 `코드|id:state,id:state,...`(id 오름차순, 제외 대상 뺀 triggers의 state 그대로, info 포함), 그 뒤 `RREC|open:<true/false/unk>,RG1:..,RG2:..,RG3:..,RG4:..`(계좌), 종목별 `RREC:코드|...` 줄, `BUY:코드|4:<s>,5:<s>` 줄, `M6|코드:s,...`. 줄 끝은 \n, 마지막 줄 뒤에도 \n. sha256은 이 문자열의 UTF-8 바이트.
- 출력 어디에도 보유 수량·현금·평가 금액·계좌 식별자를 넣지 않는다(보유 종목 코드만).

### 명령
- `python ic_core_values.py values [--as-of YYYY-MM-DD] [--repo PATH] [--compact]`: 저장소에서 자료를 읽어 compute를 부르고 JSON을 표준 출력에 낸다(UTF-8, ensure_ascii=False 아님 — ASCII 이스케이프로 내도 된다. 둘 중 하나로 고정하고 보고에 적는다). `--compact`면 status, state_lines와 그 sha256, 종목별 status·reasons만 낸다.
  - 시각 = 지금(KST). `--as-of`가 있으면 그 날 06:40 KST로 본다. 평가 세션 = `run_portfolio_exposure_review.expected_completed_session(calendar, now)`. 달력 = `regular_session_close_history.load_production_snapshot(now)` → `calendar_from_snapshot`(없으면 종료 코드 2, 표준 출력 `{"status":"FAIL","reasons":["SESSION_CALENDAR_UNAVAILABLE:..."]}`). 아래 FAIL도 모두 종료 코드 2와 같은 모양.
  - T1(F2) = 그 날(KST) `workspace/outputs/auto-core/<날>/result.json`. 없으면 FAIL `T1_RESULT_MISSING`, status가 "FAIL"이면 FAIL `T1_NOT_OK`(decide 466~470행과 같은 판단). 있으면 대상 종목을 정한 뒤 `auto_core_decide.t1_isolated(t1, holdings=holdings, benchmarks=benchmarks)`를 부르고, DecideFailure가 나면 FAIL `T1_BARS_ISOLATED_INVALID`. 격리 종목 봉은 decide 669~673행과 같은 모양 `{**loaded, "status": "ISOLATED", "errors": ["T1_BARS_ISOLATED"], "split_suspects": []}`(상수는 auto_core_decide.T1_BARS_ISOLATED를 쓴다). 출력 t1_isolated에 목록.
  - 보유 = 그 날(KST) `workspace/outputs/auto-core/<날>/kiwoom_broker_snapshot.shadow.json`을 `auto_core_decide.snapshot_holdings`에 넣은 것. 파일이 없거나 못 읽으면 FAIL(`BROKER_SNAPSHOT_MISSING`) — 다른 파일로 대신하지 않는다.
  - 대상 종목·sectors(F3) = decide 652~656행과 같은 식: sectors = 보유 ∪ 관심 종목마다 관심 명단 sector, 없으면 등록부 sector. benchmarks = {"SOXX"} ∪ {rules.rg2_benchmark(sector)}. universe = 보유 ∪ 관심 ∪ benchmarks.
  - 봉(F3) = universe 종목마다 `load_symbol(symbol, pages_root=<closes_root>/pages, calendar=calendar, corporate_actions=corporate, evaluation_session=..., exchange=...)`, corporate = `run_portfolio_exposure_review.load_corporate_actions(closes_root, sorted(calendar["sessions"]))`(decide 659행과 같게). 거래소는 `<closes_root>/history/<코드>.close-history.json`의 exchange(없으면 "NASDAQ") — auto_core 모듈을 import하지 않고 그 파일을 직접 읽는다. closes_root는 decide가 쓰는 경로와 같은 것을 쓰고 보고 (a)에 출처 행을 적는다.
  - 등록부·관심 명단·checks = decide와 같은 경로(decide 475~476행 기본값)와 같은 함수 `inputs.load_registry`·`inputs.load_watchlist`, checks = decide 730행과 같은 `inputs.card_check(symbol, registry, watchlist, repo=repo, held=symbol in holdings)`(보유 ∪ 관심). 같은 인자를 못 맞추는 곳은 BLOCKED가 아니라 보고 (d)에 차이를 적는다.
  - 연구 기록 = `inputs.load_research(root, run_day=<그 날 하루 전 KST 날짜>, calendar_sessions, decide_time=now, registry, window_start=<R-REC1 60세션 창 첫 세션>)`의 facts·damage·sessions(오늘 기록은 아직 없다고 본다).
  - 배수 = stock-strategy-system/alert_policy.json의 portfolio_exposure_policy.nominal_multipliers(읽기만). ev3 = `rules.ev3_dates`(docs/claude/recovery-gate-R-REC1-2026-10-09.md 본문). m6 = `inputs.m6_documents(docs/claude)`. approved_buy = `auto_core_tickets.APPROVED_BUY`.
  - 파일을 만들거나 고치지 않는다. 표준 오류에는 사유만.
- `python ic_core_values.py values --series-json FILE ...`: 시험·대조용 입구. FILE = {"evaluation_session", "holdings":[코드], "bars":{코드:{"sessions":{날짜:{close,high,low,volume}}}}}를 status OK 봉으로 감싸 compute에 넣는다(source "series-json", T1·스냅숏 읽지 않음, t1_isolated 빈 목록). 등록부·관심 명단 등 나머지 입력은 같다.
- `python ic_core_values.py apply --run-doc IN --values FILE --sha256 HEX --out OUT`: 표준 라이브러리만. FILE(values 명령의 전체 JSON 출력, compact 아님)을 **한 번만 바이트로 읽어** 그 바이트의 sha256이 HEX와 다르면 종료 코드 3, 아무것도 쓰지 않는다. 같으면 그 같은 바이트를 JSON으로 풀고(status가 "OK"가 아니거나 schema가 다르면 종료 코드 3), 그 안의 state_lines_sha256을 state_lines로 다시 계산해 맞는지도 본다(다르면 종료 코드 3). OUT이 IN과 같은 경로면 종료 코드 3. 그다음 IN(JSON, 대시보드 run 문서)의 깊은 복사본에서 아래만 바꿔 OUT에 쓴다. IN을 바꾸지 않는다.
  1. 트리거: run 문서 triggers[{code, items[{id, state, ...}]}]에서, values의 symbols[code].triggers 가운데 제외 대상이 아닌 (code, id)의 item state를 아래 표로 넣는다: hit→hit, review→hit, pending→near, none→none, unk→unk, info→(건드리지 않음). item id가 "A·B"처럼 가운뎃점(·)으로 묶여 있으면 별칭마다 상태를 찾고 그 가운데 가장 센 상태(hit > near > unk > none)를 넣는다. 별칭 찾기: values triggers에 그 id가 있으면 그 state, 없고 replaced에 있으면 대신한 카드 트리거의 state. info 별칭은 무시하고, 전부 info면 건드리지 않는다. 묶인 별칭 가운데 하나라도 제외 대상(EXCLUDED_GROUPS 묶음의 id·excluded.ids·group None)이거나 이 방법으로 못 찾는 id면 그 item은 건드리지 않고 `kept` 목록에 넣는다. values에는 있는데 run 문서에 없는 (code, id)가 hit·review·pending이면 고치지 않고 `missing` 목록에 넣는다.
  2. 계좌 충격 관문(F4): 충격 관문의 사건 열림(EV3 b)과 RG1은 연구 기록의 공식 사실(테제 훼손)에 달려 있고(auto_core_rules.py 808~815행), 도우미는 오늘 사실을 모른다. 그래서 칸마다 방향을 나눈다.
     - 가격만 쓰는 칸 = `shock.rg`의 `rg2`·`rg3`·`rg4`(이미 있는 키만, 대소문자 그대로): portfolio.rg의 같은 관문이 "ok"면 true, 아니면 false로 양방향 덮어쓰기(compare 273~292행의 참·거짓 비교에 맞춤).
     - 사실에 달린 칸 = `shock.open`, `shock.rg.rg1`, triggers code "계좌"(계좌) 블록 item id "RREC": **더 막는 쪽으로만** 덮는다. 코어 값이 더 막으면(open true / RG1 "ok" 아님 / RREC hit) 그 값으로 바꾸고, run 문서가 이미 더 막는 값(open true, rg1 false, RREC hit)이면 그대로 두고 `kept`에 넣는다. RREC 상태는 open true면 hit, portfolio.status가 unk면 unk.
     - 코어 rg에 그 관문 키가 없거나 portfolio.status가 "no"이고 open false이면 그 칸은 건드리지 않고 `kept`. 없는 키·블록은 만들지 않고 `missing`에 넣는다.
  3. 매수 요건 4·5칸(F4): run 문서 `buyReq.rows[]` 가운데 code가 values buy_cells에 있는 행의 `c[3]`(4칸 m6, 양방향)을 values c4 {s, t}로 바꾼다. `c[4]`(5칸 충격 관문 — RG1 사실에 달림)는 **더 막는 쪽으로만**: values c5의 s가 no·unk이면 values 값으로, values c5가 ok인데 run 문서가 이미 no·unk이면 그대로 두고 `kept`. 칸이 모자라거나 행이 없으면 만들지 않고 `missing`에 넣는다.
  4. 지켜야 할 모양(F5): 새 키를 만들지 않는다. state에는 hit·near·none·unk만, rg에는 true·false만, buyReq 칸 s에는 ok·no·unk만 쓴다. 다른 칸(note·label·tickers·close 등)은 건드리지 않는다.
  - 표준 출력 한 줄: `APPLIED changed <n> same <m> kept <j> missing <k> [missing 목록]`.

## 지켜야 할 것
1. 허용 파일 3개 밖은 만들지도 고치지도 않는다. auto_core*.py·시험 test_auto_core*·정책·상태·tools·CLAUDE.md는 읽기만.
2. 판정 식·문턱·상수를 도우미 안에 다시 쓰지 않는다. `rules.C`·`rules.COMMON_RULES` 등은 읽기만. evaluate_session·plan·주문표 함수를 부르지 않는다(buy_requirements는 4·5칸만 쓰는 위 방식으로만).
3. 권한 표지 이름 글자를 새 파일(스크립트·시험·보고)에 쓰지 않는다(시험에 필요하면 "order_" + "authority"처럼 이어 붙이지 말고 그 단언 자체를 빼고 보고에 적는다).
4. 스크립트를 실제 저장소 자료에 대고 돌리지 않는다(시험은 임시 폴더와 가짜 자료만). 키움·네트워크·pip 없음. git은 status·diff·log만. `python -c` 쓰지 않음.
5. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 시험 (test_ic_core_values.py — 임시 폴더·가짜 자료만)
- compute 충실도: 가짜 달력·봉(80세션 이상, 신고가 돌파 유지·가짜 돌파·눌림 반등·5세션 급등이 각각 나오는 종목)으로 compute 결과의 triggers·groups가 같은 인자로 직접 부른 `rules.evaluate_symbol` 결과와 같고, shock이 직접 부른 `rules.rrec1`의 status·open·rg와 같다. buy_cells가 같은 m6·shock로 직접 부른 `auto_core_tickets.buy_requirements`의 c[3]·c[4]와 같다(열린 사건·닫힌 사건·unk 세 경우).
- 자료 없음: 평가 세션 봉이 없는 종목·split_suspects가 있는 종목은 status UNK와 사유, 모든 트리거 unk(정보형 카드 트리거 info·NOCARD review 제외). 다른 종목은 영향 없음.
- F2 격리: 가짜 result.json의 steps.bars.isolated에 관심 종목 1개 → 그 종목 status UNK·reasons에 BARS_ISOLATED, 다른 종목 영향 없음. result.json 없음 → FAIL T1_RESULT_MISSING, status FAIL → FAIL T1_NOT_OK, 보유 종목을 격리 목록에 넣음 → FAIL T1_BARS_ISOLATED_INVALID.
- F3 분할: 가짜 분할 기록이 있는 종목에서 load_symbol이 받은 corporate_actions가 load_corporate_actions 결과와 같다(load_symbol을 감싸 인자를 기록하는 monkeypatch).
- state_lines: 줄 순서·모양 고정, sha256 = 문자열 바이트 해시, 같은 입력 두 번이면 같은 값, C7-·C7+·good_news_drop 카드 트리거·NOCARD가 state_lines에 없다.
- 출력 계약: 결과 JSON 글자에 holdings 수량이 없다(가짜 보유 수량 987654를 주고 그 숫자가 출력에 없음). EXCLUDED_GROUPS == tuple(sorted 또는 같은 집합) auto_core_compare.RESEARCH_GROUPS.
- apply 기본: 파일 해시 불일치면 종료 3·OUT 없음 · values 안 state_lines_sha256 불일치면 종료 3 · 상태 덮어쓰기(손으로 틀리게 넣은 state가 고쳐지고 changed 수가 맞음) · "C5+·BE5" 묶음 id 처리 — 실제 모양대로 카드 BE5(kind new_high_hold)가 C5+를 대신해 values triggers에 C5+가 없는 경우에도 BE5 상태로 덮인다 · LLM 전용 id(예: "BE2·BE3", S2)와 정보형 별칭 처리 · missing·kept 목록 · IN 바이트 불변 · OUT == IN 경로면 종료 3.
- F1 공식 사실: run 문서에 C7- item(state hit, 통합 점검이 오늘 공식 사실로 넣은 것)과 "C7+·BE9" 묶음 item이 있고 values의 C7-는 none일 때, apply 뒤 두 item이 바이트 그대로이고 kept에 있다.
- F4 충격 관문·매수 요건: run 문서 rg2~rg4와 buyReq c[3]을 틀리게 넣어 두면 apply 뒤 values 값과 같아진다(양방향). open·rg1·RREC·c[4]는 코어가 더 막을 때만 바뀌고, 오늘 새 훼손으로 run 문서가 open true·rg1 false·c[4] no인데 values는 ok인 경우 그대로이며 kept에 있다. shock이 없는 run 문서는 shock 키를 만들지 않는다. rg에 없는 키를 만들지 않는다. c[0]~c[2]·c[5]는 그대로.
- F5 compare 안전: 가짜 decision(symbols·groups·buy_requirements 6칸 전체·shock — test_auto_core_compare*.py 방식)과 그 decision에서 만든 values로 apply한 run 문서를 `auto_core_compare.compare(decision, run, registry_entries, True)`에 넣으면 예외가 없고, decide 775~783행과 같은 모양의 compare 문서가 `validate_instance(doc, auto_core_compare.COMPARE_SCHEMA)`에서 오류 0이다. 헛통과를 막으려고 가짜 run의 basis에 평가 세션을 넣고 불완전 표시가 없게 해(compare 170행 timing False) 제외 묶음이 아닌 트리거·buyReq 4·5칸·RREC 항목이 모두 B1(SAME)임을 단언한다. apply 출력의 모든 state 값이 {hit, near, none, unk} 또는 입력에 원래 있던 값이다.
- 소스 계약: 스크립트가 ASCII뿐이고, 글자 "evaluate_session("·"write_json"·"bridge"·"kiwoom_query"가 없다(스냅숏 파일 이름의 kiwoom_broker_snapshot은 허용).
- values CLI: 임시 저장소 모양(달력 로더·스냅숏을 가짜로 바꿔 끼우는 인자나 monkeypatch)으로 스냅숏 없음 → FAIL BROKER_SNAPSHOT_MISSING, 달력 없음 → FAIL.
- Builder 시험 명령(이 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_ic_core_values*.py"`. 전체 시험은 돌리지 않는다(파이프라인이 한다).

## 보고 docs/claude/ic-corecalc-report.md
- (a) 만든 함수·명령 목록과 각 함수가 부르는 코어 함수(파일:행), closes_root 출처 행 · (b) 시험 이름과 결과 마지막 3줄 · `git diff --stat`
- (c) 병합 뒤 할 일: 사장실 스레드가 H1-2(과거 재현)·H1-4(아침 1회)를 읽기 전용으로 돌린다. 예약 지시문은 이 작업으로 바뀌지 않는다.
- (d) 확인 필요: decide와 인자가 어긋날 수 있는 곳(오늘 연구 기록 가정·보유 스냅숏 시각·buy_requirements 자리값)을 숨기지 않고 적는다.
- 수량·금액·계좌 식별자를 적지 않는다. 표지 문자열 대신 '권한 표지 4종 줄 변경 없음'.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| `ic_core_values.py values` 표준 출력(코어 계산값·state_lines·매수 요건 4·5칸)과 `apply` 출력 run 문서 | 끊김 — 지금은 아무도 실행하지 않는다. 메울 변경: 통합 점검 예약 trig_01YWzNq847nJfNgDUnnukBqP 새 로더(설계 4-2절), 승인 경로 = 사장 직접 입력 `예약 작업 변경 승인: 보유·관심 종목 통합 점검`(docs/claude/active-decisions.md:33-34) | 끊김 — 새 로더가 들어오면 통합 점검 3)·기록 전 검증(docs/claude/integrated-check-prompt-v3.12.24-2026-12-04.txt:176) → 연구 기록 integrated_check_run → manage-us-stock-strategy/scripts/auto_core_decide.py:771 비교 | 대시보드 가격 트리거·충격 관문·매수 요건 4·5 표시와 통합 점검 알림이 코어 값 기준이 됨. 선: 판정 차이 가격 항목 0건 | 끊김 — 새 로더의 도우미 해시 대조·실행 실패 푸시(설계 4-2절 1), 값 어긋남은 manage-us-stock-strategy/scripts/auto_core_decide.py:778 판정 차이 문구(기존 길), apply가 compare를 깨면 auto_core_decide.py:783 COMPARE_SCHEMA_INVALID(시험 F5로 막음) | 끊김(예약 변경 전까지 의도된 대기 — 같은 제안 ic-corecalc-1205에 메울 변경·승인 경로를 붙임) |
| 장부 swing_shadow_ledger(통합 점검 보관본 sha256을 찍음) | docs/claude/swing_shadow_ledger.py:50,167 | 보관본 integrated-check-daily.txt 교체 때 영향 | 교체 직전 `--new-lines`로 신호 줄을 먼저 붙인다(선례 docs/claude/swing-widen-proposal-2026-11-19.md:66) | 이 작업은 보관본을 바꾸지 않는다 — 로더 새 판 제안 절차에 적음 | 연결(예약 변경 절차에서 처리) |

## Judge 확인 항목
1. diff가 새 파일 3개뿐이다. 기존 파일 변경 0. 권한 표지 이름이 든 추가 줄이 없다.
2. 스크립트에 판정 식·문턱 숫자를 새로 쓴 곳이 없고, 트리거·충격 관문·매수 요건 4·5칸 값은 rules.evaluate_symbol·rules.rrec1·rules.m6_listed·auto_core_tickets.buy_requirements 호출 결과다. 인자가 auto_core_decide.py judge(1073~1085행 근처)·shock_of(1140~1151행 근처)·requirement_row(1167~1176행 근처)와 같다(다른 곳은 보고 (d)에 이유와 함께 있다).
3. (F1) state_lines·apply가 good_news_drop·bad_news_rise 묶음·NOCARD·LLM 전용 id·group None 트리거를 건드리지 않고, 충격 관문의 사실 의존 칸(open·RG1·계좌 RREC·5칸)은 더 막는 쪽으로만 덮는다. 카드가 대신한 공통 별칭은 replaced로 찾는다. (F2) T1 격리를 decide와 같은 모양으로 반영하고 result.json 없음·FAIL은 FAIL. (F3) load_symbol에 load_corporate_actions 결과가 간다. (F4) apply가 shock.open·rg·계좌 RREC 칸·buyReq 4·5칸을 덮는다. (F5) apply가 새 키를 만들지 않고, compare·COMPARE_SCHEMA 시험이 있다.
4. 스크립트가 파일을 쓰는 곳은 apply의 --out 하나뿐이고 values는 쓰지 않는다. apply의 해시 검사와 JSON 읽기가 같은 바이트다. 키움·네트워크·주문표 함수 호출이 없다. 출력에 수량·금액·계좌 식별자가 없다.
5. 자료가 없을 때 대신 계산하지 않고 unk·FAIL로 낸다(fail-closed).
6. 새 실패 0. 보고서 (a)~(d) 있음. 연결표의 끊김 칸마다 메울 변경과 승인 경로가 있다.

```dev-run
{"task_id": "ic-corecalc3", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 160, "builder_timeout_min": 90, "allowed_paths": ["manage-us-stock-strategy/scripts/ic_core_values.py", "manage-us-stock-strategy/tests/test_ic_core_values.py", "docs/claude/ic-corecalc-report.md"], "target_tests": ["test_ic_core_values*.py"], "commit_message": "feat(ic-corecalc): read-only helper that returns the core's own trigger, R-REC1 and buy-requirement 4-5 values for the integrated check (values, apply); no schedule or core change"}
```

조언 기록: 1판은 Fable 세션이 썼다. 2판(F1~F5 반영)은 ② 구현 Opus 세션이 고쳤다. 조언(Fable, high) 8건 — 결론 바뀜 2(카드 대신 별칭이 안 덮임 → replaced, 충격 관문 RG1·열림이 오늘 사실에 달림 → 더 막는 쪽으로만) · 정정 6(LLM 전용 id 제외, compare 시험 헛통과, checks 읽는 법, 덧붙임 축소, 자리값 명시, 작은 모호함) · 미반영 0. 원문 확인: auto_core_rules.py 609~611·808~815행, auto_core_tickets.py 270~274행, auto_core_decide.py 730행, 등록부 BE5 new_high_hold·S4 ema20_below_twice·PW6 pullback_rebound, 06:15 산출 폴더에 result.json·kiwoom_broker_snapshot.shadow.json 있음(2026-12-05) (작업자 약 154k 토큰·5분).
