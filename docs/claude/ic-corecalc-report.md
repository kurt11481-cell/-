# ic-corecalc3 Builder 보고 — 통합 점검용 코어 계산값 도우미 ic_core_values.py

- 지시문: docs/claude/ic-corecalc3-builder-prompt.md (2판 그대로, 새 id)
- 만든 파일(새 파일 3개, 기존 파일 변경 0): `manage-us-stock-strategy/scripts/ic_core_values.py`(LF, ASCII만), `manage-us-stock-strategy/tests/test_ic_core_values.py`(LF), 이 보고(LF)
- 권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드 쓰기 없음 · 예약 작업 변경 없음 · 실제 저장소 자료에 대고 돌리지 않음(시험은 임시 폴더·가짜 자료만)

## (a) 함수·명령과 부르는 코어 함수

| 도우미 함수 (ic_core_values.py 행) | 하는 일 | 부르는 코어 함수 (파일:행) |
|---|---|---|
| `compute` (93) | 순수 계산(파일·시계·네트워크 없음) | `auto_core_rules.evaluate_symbol`(auto_core_rules.py:531) — decide judge(auto_core_decide.py:1076~1085)와 같은 키워드 인자 · `build_series`(rules:220) — decide 1065~1068과 같게 · `rrec1`(rules:796) — 종목은 shock_of(decide:1141~1147), 계좌는 decide:1151~1154와 같은 인자 · `rg2_benchmark`(rules:991) · `m6_listed`(rules:996) · `c8_thresholds`(rules:520, 표시만) · `CARD_KINDS`(rules:88, replaced 조회만) · `auto_core_decide.card_accepted_on`(decide:994)·`portfolio_accepted_on`(decide:999) · `auto_core_tickets.buy_requirements`(auto_core_tickets.py:219) — c[3]·c[4]만 씀 · `auto_core_compare.LLM_ONLY_IDS`(auto_core_compare.py:53, 읽기만) |
| `state_lines` (74) | 고정 모양 문자열 | 없음 |
| `collect` (232) | values 입력 읽기 | `run_portfolio_exposure_review.expected_completed_session`(:410)·`load_corporate_actions`(:365) · `auto_core_decide.snapshot_holdings`(decide:169)·`t1_isolated`(decide:183) · `auto_core_bars.load_symbol`(auto_core_bars.py:171) · `auto_core_inputs.load_registry`(:116)·`load_watchlist`(:148)·`m6_documents`(:195)·`card_check`(:160)·`load_research`(:339) · `rules.ev3_dates`(rules:736) |
| `_load_calendar` (193) | 달력 | `regular_session_close_history.load_production_snapshot`(:83)·`calendar_from_snapshot`(:139) — decide `_calendar`(decide:532~538)와 같음 |
| `_exchange` (206) | 거래소 | 없음 — `<closes_root>/history/<코드>.close-history.json`의 exchange를 직접 읽음(auto_core.py:189~199 `history_path`·`known_exchange`와 같은 파일, 없으면 "NASDAQ" = decide:669) |
| `_ok_bars` (214) | --series-json 봉을 status OK 봉으로 감쌈 | 없음 |
| `render` (355)·`compact` (360)·`run_values` (373) | 출력 | 없음 |
| `apply_values` (590)·`load_values` (600)·`run_apply` (617) | apply (표준 라이브러리만, 저장소 import 없음) | 없음 |

- 경로 출처(모두 decide 기본값을 `--repo` 아래로 옮긴 것): closes_root = `auto_core_decide.CLOSES_ROOT`(auto_core_decide.py:63, decide 기본값 425행) · T1·스냅숏 폴더 = `AUTO_OUTPUT_ROOT`(reconcile_broker_state.py:52)/<KST 날>, 파일 이름 `T1_RESULT_FILE`(decide:69)·`SNAPSHOT_FILE`(decide:70) · 등록부·관심 명단·연구 기록 = `inputs.REGISTRY_PATH`·`WATCHLIST_PATH`·`RESEARCH_ROOT`(auto_core_inputs.py:31·37·35, decide 426~427행) · docs = `DOCS_DIR`(decide:64), R-REC1 문서 이름 `RECOVERY_GATE_DOC`(decide:65) · 정책 = `POLICY_PATHS["alert"]`(decide:80).
- 명령:
  - `values [--as-of D] [--repo P] [--compact] [--series-json F]` — 파일을 쓰지 않는다. 출력은 **ASCII 이스케이프 JSON 고정**(`ensure_ascii=True`, `sort_keys=True`, `indent=1`, 끝 줄바꿈 1개, `render` 355행). FAIL은 `{"status":"FAIL","reasons":[...]}`(공백 없음) + 종료 코드 2, 표준 오류에는 사유만. 예상하지 못한 예외도 `UNEXPECTED_ERROR:<형>` FAIL(부분 문서를 내지 않음).
  - `apply --run-doc IN --values FILE --sha256 HEX --out OUT` — FILE을 한 번만 바이트로 읽어 그 바이트로 해시 검사와 JSON 풀기를 함께 한다(`load_values`). 거부(종료 3, 아무것도 안 씀): 파일 해시 불일치, JSON 아님, status OK 아님·schema 다름, state_lines_sha256 불일치, OUT == IN, IN 못 읽음. 파일을 쓰는 곳은 `run_apply`의 OUT 한 곳뿐(634행). 표준 출력 한 줄 `APPLIED changed n same m kept j missing k`, missing이 있으면 그 뒤에 JSON 목록(ASCII 이스케이프).

## (b) 시험

명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_ic_core_values*.py"`

| 시험 (test_ic_core_values.py 행) | 보는 것 |
|---|---|
| ComputeFidelityTests (168~) 4건 | triggers·groups·status·indicators·margins = 직접 부른 evaluate_symbol · 패턴이 실제로 나옴(BE5 신고가 돌파 유지 hit·C5+ 대신됨, C4- 가짜 돌파 hit, C6+ 눌림 반등 hit, C8+ 5세션 급등 review) · shock(계좌·종목) = 직접 부른 rrec1, buy_cells = decide 같은 실제 인자로 직접 부른 buy_requirements c[3]·c[4] (열린 사건·닫힌 사건·unk 세 경우) · research_sessions에 평가 세션 더함 |
| MissingDataTests (220~) | 봉 없음(BARS_MISSING)·분할 의심(SPLIT_SUSPECTED) 종목 UNK, 트리거 전부 unk(info·NOCARD 제외), 다른 종목 영향 없음 |
| StateLinesTests (237~) 2건 | 작은 입력의 글자 그대로 고정 출력 · 실제 입력의 줄 순서·sha256·반복 동일·C7-/C7+/카드 good_news_drop(BE9)/정보형(BE8)/NOCARD 없음 |
| OutputContractTests (281~) 3건 | EXCLUDED_GROUPS = RESEARCH_GROUPS, excluded.ids = NOCARD + LLM_ONLY_IDS · 가짜 보유 수량 987654가 출력에 없음 · 소스 ASCII·LF, 금지 글자 4종 없음 |
| ValuesCommandTests (367~) 5건 | F2 격리(FB UNK·BARS_ISOLATED·t1_isolated, 다른 종목 OK) · result.json 없음/FAIL/보유 종목 격리 → T1_RESULT_MISSING/T1_NOT_OK/T1_BARS_ISOLATED_INVALID · 스냅숏 없음 → BROKER_SNAPSHOT_MISSING, 달력 없음 → SESSION_CALENDAR_UNAVAILABLE:<사유> · F3 load_symbol이 받은 corporate_actions = load_corporate_actions 결과(status OK인 가짜 분할 기록) · --series-json·--compact |
| ApplyBasicTests (506~) 5건 | 파일 해시 불일치 종료 3·OUT 없음 · state_lines_sha256 불일치 종료 3 · status FAIL 종료 3 · OUT == IN 종료 3·IN 불변 · 상태 덮어쓰기와 changed 수 · "C5+·BE5"(카드 BE5 new_high_hold가 C5+를 대신) · 맨 "C5+"도 replaced로 덮임 · "BE2·BE3"·S2(LLM 전용)·모르는 id kept · 정보형 별칭 무시·전부 정보형이면 그대로 · missing 목록 · IN 바이트 불변 |
| ApplyOfficialFactTests (577~) | F1: 통합 점검이 넣은 C7- hit·"C7+·BE9" item이 바이트 그대로이고 kept에 있음 |
| ApplyShockAndBuyTests (603~) 4건 | F4: rg2~rg4·c[3] 양방향 · open·rg1·계좌 RREC·c[4]는 코어가 더 막을 때만 바뀜 · 오늘 새 훼손(run 문서 open true·rg1 false·RREC hit·c[4] no, 코어 ok)은 그대로이고 kept · shock 없으면 만들지 않음 · rg에 없는 키·짧은 행 만들지 않고 missing · t 키가 없는 칸에 t를 만들지 않음 · c[0]~c[2]·c[5] 불변 |
| CompareSafetyTests (678~) | F5: 가짜 decision과 그 입력의 values로 apply한 run 문서 → `auto_core_compare.compare` 예외 없음, 제외 묶음이 아닌 트리거·buyReq 4·5·RREC 항목 전부 B1(열린 사건·unk 두 경우, 항목 20개 넘게 확인, basis에 평가 세션·점검 상태 정상으로 timing False), apply 전 문서는 B1이 아닌 항목이 있음(헛통과 방지), decide 781~783행 모양 compare 문서가 COMPARE_SCHEMA 오류 0, apply 출력 state ∈ {hit, near, none, unk} 또는 원래 값, 키 집합 불변, rg 값 true/false |

결과 마지막 3줄:

```
Ran 26 tests in 0.485s

OK
```

함께 돌린 것(기존 시험, 고치지 않음): `-p "test_language_contract.py"` 2건 OK, `-p "test_v2_5_beginner_renderer.py"` 43건 OK(scripts 폴더 ASCII 검사 포함), `validate_schema_contracts.py` PASS. 전체 시험은 돌리지 않았다(파이프라인이 돌림).

`git diff --stat`: 출력 없음(기존 추적 파일 변경 0). `git status --short`는 새 파일만 보인다:

```
?? manage-us-stock-strategy/scripts/ic_core_values.py
?? manage-us-stock-strategy/tests/test_ic_core_values.py
?? docs/claude/ic-corecalc-report.md
```

## (c) 병합 뒤 할 일

- 사장실 스레드가 H1-2(과거 재현)·H1-4(아침 1회)를 읽기 전용으로 돌린다(`values --as-of <날>`, 결과를 그날 통합 점검 run 문서와 대조).
- 예약 지시문(통합 점검 trig_01YWzNq847nJfNgDUnnukBqP)은 이 작업으로 바뀌지 않는다. 새 로더는 별도 제안·승인(`예약 작업 변경 승인: 보유·관심 종목 통합 점검`, docs/claude/active-decisions.md:33-34) 뒤에만 들어간다. 그 전에는 아무도 이 도우미를 실행하지 않는다.

## (d) 확인 필요 — decide와 어긋날 수 있는 곳

1. **오늘 연구 기록 가정**: values는 그날 하루 전 KST 날짜까지의 기록만 읽고(`load_research(run_day=<전날>)`), research_sessions에 평가 세션을 더한다(`assumed_today_record: true`). decide는 07:45에 오늘 기록을 읽으므로 (가) 오늘 기록이 그 세션을 담지 않거나 무효면 decide의 RG1·EV3(b) 기록 공백 판정이 달라지고, (나) 오늘 기록의 새 공식 사실(훼손·C7)은 도우미가 모른다. 그래서 사실에 달린 칸(open·RG1·계좌 RREC·5칸)은 더 막는 쪽으로만 덮는다. 또 decide는 오늘 기록이 OK가 아니면 facts=None(C7 unk)인데 도우미는 이전 기록의 facts를 넣는다(`facts_scope: prior_records`) — C7 묶음은 state_lines·apply에서 빠지므로 쓰이는 값에는 영향 없음.
2. **보유 스냅숏 시각**: 그날 06:15 T1이 남긴 `kiwoom_broker_snapshot.shadow.json`을 그대로 쓴다(decide:573~579와 같은 파일). T1이 06:40 전에 끝나지 않았으면 values는 FAIL(T1_RESULT_MISSING 또는 BROKER_SNAPSHOT_MISSING)이고 다른 파일로 대신하지 않는다. 보유 수량은 읽지만 출력하지 않는다(코드만).
3. **buy_requirements 자리값**: 4·5칸 외 인자는 지시문 그대로의 고정 자리값(held=False, s7={}, nominal={"n": None, "status": "IC_CORE_VALUES"}, peaks={}, earnings=None, buy_session=None, generated_at=None, cash=None, close=None, check={"entry": None}, evidence={}, watch_status=None, research_block="IC_CORE_VALUES"). 4칸은 m6, 5칸은 shock만 읽으므로(auto_core_tickets.py:276~288) 값은 decide requirement_row(decide:1167~1175)와 같다 — 시험에서 decide 같은 실제 인자로 부른 결과와 대조함. 1~3칸은 버린다.
4. **등록부 커밋 검사**: values는 decide와 같은 `inputs.registry_committed`(git ls-files·status, 읽기 전용)를 쓴다. 커밋 상태는 card_check의 eligible·reasons에만 들고 트리거 판정(entry)에는 들지 않는다.
5. **판정 해석 두 곳**(지시문 문장끼리 겹친 곳, 판정 식은 아님):
   - state_lines의 "info 포함"과 "group None 트리거는 state_lines·apply에서 뺀다"가 겹친다. 정보형 카드 트리거(earnings_notice·log_only·display_only)는 모두 group None이라 **state_lines에서 뺐다**(구조 절의 명시 규칙을 따름). state 값으로 거르지는 않는다.
   - apply 별칭: 값이 info인 별칭은 **먼저 무시**하고(전부 info면 그 item은 그대로, kept·missing에도 안 넣음), 남은 별칭 가운데 하나라도 제외 대상(제외 묶음·excluded.ids·group None)이거나 못 찾으면 그 item은 그대로 두고 kept. 그래서 "C5+·BE8"(BE8 정보형)은 C5+(→BE5) 값으로 덮이고, "BE8" 하나뿐인 item은 그대로다.
6. **계좌 충격 관문의 'status no·open false'(근본 테제 훼손만 남은 날)**: 지시문 F4 2의 마지막 줄대로 그날은 rg2~rg4뿐 아니라 open·rg1·계좌 RREC도 건드리지 않고 kept에 넣는다. 5칸은 별도 규칙(3)이라 values c5가 no면 run 문서에 no로 덮인다. compare의 RREC:RG1은 그날 run 문서 값에 따라 B1이 아닐 수 있다(통합 점검이 훼손 사실을 반영하면 B1).
7. **state_lines의 없는 관문**: 사건이 없어 rrec1 rg에 키가 없으면 그 자리를 `na`로 쓴다(예: `RG2:na`). open이 None이면 `unk`.
8. **run 문서에 values에 없는 종목 블록**: 건드리지도 세지도 않는다(계좌 블록은 RREC item만 다룸).
9. **apply OUT 형식**: `json.dumps(ensure_ascii=False, indent=2)` + 줄바꿈, UTF-8. IN의 원래 들여쓰기·키 순서 외 서식은 보존하지 않는다(값과 키는 바뀐 칸 말고 그대로).

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| `ic_core_values.py values` 표준 출력(코어 계산값·state_lines·매수 요건 4·5칸)과 `apply` 출력 run 문서 | 끊김 — 지금은 아무도 실행하지 않는다. 메울 변경: 통합 점검 예약 trig_01YWzNq847nJfNgDUnnukBqP 새 로더(설계 4-2절), 승인 경로 = 사장 직접 입력 `예약 작업 변경 승인: 보유·관심 종목 통합 점검`(docs/claude/active-decisions.md:33-34) | 끊김 — 새 로더가 들어오면 통합 점검 3)·기록 전 검증(docs/claude/integrated-check-prompt-v3.12.24-2026-12-04.txt:176) → 연구 기록 integrated_check_run → manage-us-stock-strategy/scripts/auto_core_decide.py:771 비교 | 대시보드 가격 트리거·충격 관문·매수 요건 4·5 표시와 통합 점검 알림이 코어 값 기준이 됨. 선: 판정 차이 가격 항목 0건 | 끊김 — 새 로더의 도우미 해시 대조·실행 실패 푸시(설계 4-2절 1), 값 어긋남은 manage-us-stock-strategy/scripts/auto_core_decide.py:778 판정 차이 문구(기존 길), apply가 compare를 깨면 auto_core_decide.py:783 COMPARE_SCHEMA_INVALID(시험 CompareSafetyTests로 막음) | 끊김(예약 변경 전까지 의도된 대기 — 같은 제안 ic-corecalc-1205에 메울 변경·승인 경로를 붙임) |
| 장부 swing_shadow_ledger(통합 점검 보관본 sha256을 찍음) | docs/claude/swing_shadow_ledger.py:50,167 | 보관본 integrated-check-daily.txt 교체 때 영향 | 교체 직전 `--new-lines`로 신호 줄을 먼저 붙인다(선례 docs/claude/swing-widen-proposal-2026-11-19.md:66) | 이 작업은 보관본을 바꾸지 않는다 — 로더 새 판 제안 절차에 적음 | 연결(예약 변경 절차에서 처리) |

(연결표 행 번호는 지시문의 것을 옮겨 적었다. 이 Builder 세션에서 그 원문 행을 다시 열어 보지는 않았다.)
