---
id: buy-joint-builder-prompt
title: "하루 매수 주문표는 1장만, 밀린 종목은 다음 거래일에 (buy-joint-1223) Builder"
date: 2026-12-24
class: "K3 수동 경로. 회사PC worktree Builder → 별도 읽기 전용 Judge → 병합은 사장 PowerShell"
source: "docs/claude/buy-joint-proposal-2026-12-24.md 2판. 착수 승인 기록은 그 문서 0절(2026-12-24 12:42:28 KST, 12/24 하루 1회, 만들기와 별도 검사까지)"
authority: "권한 표지 줄·정책 숫자·예약·알림 지시문·지수 3배 코드 줄 변경 없음 · 키움 호출 없음 · 상태·원장·일지·대시보드 쓰기 없음 · auto_core 실행 없음"
---

## 0. 시작 확인 (하나라도 다르면 시작하지 말고 `BLOCKED`)
1. 오늘이 2026-12-24(KST)이고, 수정안 0절 표에 12:42:28 착수 승인 줄이 있다.
2. 커밋 전 문서는 **본 저장소 절대 경로** `E:\사업\##금동한\코덱스저장소\docs\claude\`에서 읽는다(worktree에는 없다). 시작 글에 적힌 sha256과 하나씩 맞춘다.
3. 기준 커밋 = `codex/master-recovery-expansion`의 끝. 이 글의 행 번호는 `2cdd545` 기준이다. `git diff --stat 2cdd545 HEAD -- manage-us-stock-strategy docs/claude/t2rc-oracle.py docs/claude/t2rc-check-run.ps1 stock-strategy-system workspace/policies`가 비어 있어야 한다.
4. worktree: `git worktree add .claude/worktrees/buy-joint -b worktree-buy-joint codex/master-recovery-expansion`. 이미 자기 worktree 안에서 시작했고 끝 커밋이 기준과 같으면 브랜치 이름만 `worktree-buy-joint`로 한다.
5. 시작 전 시험(6절 '앞')을 코드 고치기 전에 잰다.

먼저 읽을 것: CLAUDE.md(Hard safety · Change classes · Working rules) · 수정안 전체 · `auto_core_tickets.py` 60~70·100~160·690~1010·1165~1250행 · `auto_core_decide.py` 100~135·660~700·838~900·1035~1085·1150~1260·1330~1370·1410~1435·1465~1500행 · `t2rc-oracle.py` 60~70·863~908·1255~1310·1492~1760·1863~1935·2060~2140행 · 4절의 시험들.

## 1. 목표와 규칙 원본
규칙의 원본은 **수정안 2절 1~8번**이다. 이 글은 만드는 법만 적는다. 둘이 다르면 멈추고 보고한다.

    매수 주문표가 2장 이상 만들어짐
        ↓
    근거 센 순으로 1장만 남김 (종가 허용 범위 확인 뒤)
        ↓
    나머지는 blocked에 ONE_BUY_PER_DAY
        ↓
    다음 거래일: 근거 기준을 아직 채우면 다시 엶, 관문·요건·현금은 처음부터
        ↓
    08:40 대조도 같은 규칙을 스스로 계산

**시제품**(출발점, 정답이 아님): `docs/claude/buy-joint/proto-v4.patch.txt`. 네 파일(tickets·decide·oracle·test_auto_core_replay 161행)의 diff이고, 저장소 blob 기준으로 만들어 `git apply --check <절대 경로>` 뒤 `git apply <절대 경로>`로 들어간다(작업본 CRLF에서 확인함). 넣은 뒤 한 줄씩 읽고 수정안 2절과 맞춰 본다. 줄을 바꾸면 까닭을 보고에 적는다.
**자료 만드는 법 참고**: `docs/claude/buy-joint/scenarios.py`(매수가 두 종목·세 종목 열리는 지어낸 계좌, 이틀 이어 보기). 시험 파일이 이 파일을 import하지 않는다.

## 2. 바꿀 파일 (이 표 밖은 고치지 않음)
| 파일 | 무엇 |
|---|---|
| manage-us-stock-strategy/scripts/auto_core_tickets.py | `ONE_BUY`, `ALLOWED_NO_TICKET`, `plan()` 1줄, `_plan_buy`, `buy_rank`, `_one_buy`, `put_off_rows` |
| manage-us-stock-strategy/scripts/auto_core_decide.py | `put_off_buys` 함수, 호출 인자 1줄, `_no_new_session`의 `blocked`, 서명 1줄, `proposal_symbols`, ctx 1칸 |
| docs/claude/t2rc-oracle.py | 3절 B |
| docs/claude/t2rc-check-run.ps1 | 16행 고정 해시 값 하나 |
| manage-us-stock-strategy/references/auto-core-decision.md | 3절 C |
| manage-us-stock-strategy/tests/ 의 test_auto_core_tickets · test_auto_core_hold_range · test_auto_core_t2rc_corefix · test_policy_a · test_auto_core_risk1r · test_auto_core_enter_window · test_auto_core_replay | 4절 표에 적힌 곳만 |
| manage-us-stock-strategy/tests/test_auto_core_one_buy.py (새) | 5절 코어 쪽 |
| manage-us-stock-strategy/tests/test_t2rc_one_buy.py (새) | 5절 대조 쪽 |
| docs/claude/buy-joint-report.md (새) | 8절 |

모두 저장소 안 LF, 작업본 CRLF다. 한 파일 안에서 줄바꿈을 섞지 않는다. `scripts/`의 새 줄은 ASCII만 쓴다(한글은 `\u` 표기). 스키마·정책·알림 스크립트는 고치지 않는다.

## 3. 구현 요구
**A. 코어**
1. `_one_buy`는 `plan()`에서 `_with_hold_ranges` 블록 바로 뒤, `hold_eval`이 있든 없든 돈다. 매수 1장 이하이면 받은 목록을 그대로 돌려준다(`reason`도 안 바꿈). 매도 주문표는 하나도 건드리지 않는다.
2. 순서 = 강한 근거 수 큰 것 → 약한 근거 종류 수 큰 것 → 종목 코드. `redeploy_ranking`(1421~1426행)과 같은 순서다.
3. 남은 장의 `reason` 끝에 ` · 오늘 매수는 1장만: MU·PWR 종목은 다음 거래일에 다시 계산` 꼴을 붙인다(종목은 순서대로 가운뎃점으로 이음). 이 글은 대시보드 주문 줄로만 간다. 알림 줄(`alerts`)에는 새 말을 넣지 않는다.
4. 밀린 종목은 `basis_met`이면 연다. 후보의 `trigger`는 새 근거면 `NEW_EVIDENCE`, S7 더하기면 `S7_ADD_RECOMMENDATION`, 둘 다 아니면 `ONE_BUY_PER_DAY`.
5. 회사 전체가 멈춘 날(`global_reasons`가 있음)에 밀린 종목의 막힌 줄에는 `ONE_BUY_PER_DAY`를 함께 적는다. 그날 다른 이유가 함께 있어도 적는다. 회사 전체가 멈추지 않은 날에 다른 이유(요건·연구 기록·입력 문서·지수 3배)로 막히면 적지 않는다(이월 끝).
6. `put_off_buys`는 `previous_all`의 **가장 새 하나**만 본다: `f6_ran`이 참이고 `evaluation_session`이 바로 앞 거래일일 때만. 아니면 빈 집합. 더 옛 결정으로 거슬러 가지 않는다. 손상된 막힌 줄(줄이 사전이 아님, 종목이 글자가 아님, `reasons`가 목록이 아님)은 그 줄만 건너뛴다. 그 때문에 결정이 실패해 그날 매도까지 사라지면 안 된다. `blocked` 자체가 목록이 아니면 빈 집합이다.
7. 새 인자는 `hold_range=True` 앞, 서명은 `research:` 앞이다. `engine=…`가 든 줄과 growth_engine 관련 줄은 한 글자도 바꾸지 않는다(다음 작업 engine-3x-fix2가 그 줄을 고정해 두었다).
8. `auto_core_replay.py`는 고치지 않는다. 재연은 `put_off_buys`를 넘기지 않으므로 밀린 종목이 이어지지 않는다. 이 한계를 보고 (f)에 적는다.

**B. 대조(t2rc-oracle.py).** 코어 코드를 import하지 않는다. 수정안 2절 6·7번 그대로.
1. `put_off_buys(prev_dec, cal, ev)`: 조건은 A-6과 같다(손상된 줄 건너뛰기 포함). `circuit_for_session`의 새 인자는 키워드 전용, 기본 빈 집합(`cmd_replay`의 호출은 그대로).
2. `one_buy(env, checked)`: 매수 주문표가 2장 이상이면 매수 모두 `match` 거짓. 대조가 스스로 고른 첫 장을 돌려준다.
3. 빠뜨림 셈: 매수가 1장이라도 나온 날은 대조의 첫 장만 빠뜨림이 될 수 있다. 0장인 날은 지금처럼 센다. 매도는 그대로.
4. `c3_record`: 오늘 주문표와 대시보드로 넘어온 주문을 합쳐 매수가 2장 이상이면 매수 쪽 '전에 확인됨'을 비운다. 매도 쪽은 그대로.
5. `REQ_PRODUCTS`에 PLTR·CRWD·PANW만 더한다. 정책 목록을 통째로 읽어 오지 않는다(QQQ가 섞인다).
6. `w_star`에 3배 상품 합계 상한(`leveraged_3x_weight_cap`). 그 구역이 없거나 숫자가 아니면 None(닫힘).
7. t2rc-check-run.ps1 16행 = 고친 t2rc-oracle.py의 LF 정규화 sha256. **대조 파일을 마지막으로 고친 뒤 다시 잰다.** 그 밖의 줄은 그대로.
8. 알아 둘 것(고치지 않음): `c3_record`의 '전에 확인됨'은 대조 파일 해시가 같은 날만 센다. 해시가 바뀌므로 병합 뒤 매수·매도 모두 확인 기록이 새로 시작된다. 지금도 있는 설계이고 2cdd545 때도 그랬다.

**C. 설명 문서**(auto-core-decision.md, 영어, 짧게): F4 'Circuit (D5)' 줄 뒤에 하루 1장·순서·다음 거래일 다시 열기·HOLD 날 이어짐·`ONE_BUY_PER_DAY`, F5 'Hold range' 줄 뒤에 '허용 범위 확인 뒤에 고른다' 한 문장, 새 세션 없는 날 설명에 '밀린 줄도 들고 간다' 한 문장.

## 4. 고쳐도 되는 기존 시험 (값이 아니라 구하는 법)
| 시험 | 고치는 법 |
|---|---|
| test_auto_core_tickets `test_registered_instrument_is_not_blocked_by_policy_registration` · `test_no_research_record_blocks_the_index_etf_buy` | 보려는 종목만 매수가 열리게 자료를 좁힌다. 단언은 그대로 |
| test_auto_core_hold_range `test_supplement_proposals_change_with_the_close` · test_auto_core_t2rc_corefix `test_scenario_buy_circuit_closes_when_the_previous_session_is_unknown` · test_policy_a `test_i2_…` · `test_i3_…` | SOXL만 열리게 자료를 좁힌다. 단언은 그대로. **'SOXL이 ONE_BUY_PER_DAY로 막히면 통과'로 바꾸지 않는다** |
| test_auto_core_hold_range `test_the_helper_split_gives_the_base_plan` (pwr 하나) | 시험 안에 베껴 둔 옛 `plan()`(`base_plan`)의 같은 자리에 `_one_buy` 한 줄을 넣거나, pwr만 매수 1장 자료로 좁힌다 |
| test_auto_core_risk1r `GOLDEN["pwr"]` · test_auto_core_enter_window `BASE_GOLDEN["pwr"]` | 고친 코드로 Windows에서 잰 새 값. 그 전에 기준 코드와 고친 코드의 pwr 내용을 칸마다 견줘 **다른 곳이 셋뿐**임을 보인다: PWR 매수 주문표가 없어짐 · 막힌 줄에 PWR `ONE_BUY_PER_DAY` 1줄 · MU 매수의 `reason` 끝 글. 다른 키 7개는 한 글자도 바뀌지 않는다. 두 값은 서로 다르다: `BASE_GOLDEN`은 그 시험(213~218행)처럼 옛 `enter_window`를 넣은 상태에서 따로 잰다 |
| test_auto_core_replay 161행 | 허용 이유 묶음에 새 이유 1개 |

`test_default_off_keeps_the_six_golden_keys`는 GOLDEN을 읽으므로 고칠 것이 없다. test_t2rc_eq_none은 고치지 않는다(16행을 바꾸면 통과).
**이 표에 없는 기존 시험이 새로 깨지면 고치지 말고 멈춰 보고한다.** 컨테이너에서 못 돌려 본 시험이 있다(`test_auto_core.py`, `test_growth_engine_*` 일부, `test_portfolio_exposure*` 일부).

## 5. 새 시험 (수정안 7절 합격선 1~9)
코드를 고치기 전에 새 시험 파일을 먼저 써서 돌리고, 실패·오류 이름을 보고에 적는다. 시험 하나가 줄 하나를 맡고, 이름에 번호를 넣는다.

코어(`test_auto_core_one_buy.py`)
| 번호 | 자료 | 기대 |
|---|---|---|
| c01 | 매수 2장 자료와 3장 자료, 종가 허용 범위 계산 켬·끔 각각 | 매수 1장. 남은 장은 기준 코드의 같은 장과 `reason`·`ticket_id` 말고 모두 같음. 막힌 줄은 2장 자료 1개, 3장 자료 2개이고 `reason`에 밀린 종목이 순서대로 적힘 |
| c02 | 근거가 센 종목이 코드순으로 뒤이고 금액도 작은 자료 | 센 종목이 남음(코드순 첫 장·금액 큰 장으로 짜면 실패하는 자료) |
| c03 | 강한 근거 수가 같고 약한 근거 종류 수만 다른 자료 | 약한 근거 종류가 많은 쪽 |
| c04 | 순서상 첫 장이 `HOLD_RANGE_UNVERIFIED`로 막히는 자료 | 다음 장이 남음. 매수 0장이 아님 |
| c05 | 매수 0장·1장 자료와 모든 매도 | 기준 코드와 글자까지 같음(risk1r GOLDEN의 다른 키 7개가 이것) |
| c06 | 이틀: 첫 장 전량·일부·0주 체결 | 다음 날 밀린 종목 1장. 둘 다 산 뒤 노출 1.55 이하, 둘째 장에 필요한 돈(주문가 × 수량 × 1.0025)이 남은 현금 이하 |
| c07 | 같은 이틀에 지수 3배가 매수를 막는 날(회사 전체가 멈춘 날은 아님) | 매수 0장, 막힌 줄에 `ONE_BUY_PER_DAY` 없음(이월 끝) |
| c08·c09 | 안 열려야 함: 근거 기준이 깨짐 · 회복 관문 닫힘(회사 전체가 멈춘 날은 아님) | 밀린 종목 매수 0장, 그날 막힌 줄에 `ONE_BUY_PER_DAY` 없음. 그다음 날 `put_off_buys`가 빈 집합 |
| c10 | 안 열려야 함: 앞 결정이 바로 앞 거래일 것이 아님 | `put_off_buys`가 빈 집합 |
| c11 | 안 열려야 함: 앞 결정이 실패함(평가 세션은 바로 앞 거래일, `f6_ran` 거짓, `ONE_BUY_PER_DAY` 줄이 남은 FAIL 결정) · 앞 결정 파일을 못 읽음 | `put_off_buys`가 빈 집합 |
| c11b | 앞 결정의 막힌 줄이 손상됨: 종목 칸 없음 · 종목이 숫자 · `reasons`가 글자 `"ONE_BUY_PER_DAY"` · 줄이 글자 · `blocked`가 목록이 아님. 매도 주문표가 나오는 자료로 | 결정이 FAIL이 아니고 그날 매도 주문표가 그대로 나옴. 손상된 줄의 종목은 안 열리고, 함께 있는 멀쩡한 줄의 종목은 열림 |
| c12 | 안 열려야 함: 앞날 다른 이유로만 막힘 | 밀린 종목 매수 0장, `put_off_buys`가 빈 집합 |
| c13 | 이어짐: 새 세션 없는 날이 낌 | 그다음 거래일에 열림. 새 세션 없는 날 결정은 스키마에 맞음 |
| c14 | 이어짐: HOLD 아침이 낌. 세 가지로: G1 이유만 · G1에 입력 문서 이유가 겹침 · G1에 지수 3배 이유가 겹침 | 셋 다 막힌 줄에 `ONE_BUY_PER_DAY`가 남고 그다음 거래일에 열림 |
| c15 | 새 세션 없는 날 결정이 실패(T1 결과 없음, 평가 세션도 비어 있음)한 뒤의 거래일 | 안 열림 |
| c16 | 셋째 종목에 또 밀림 | `ONE_BUY_PER_DAY` 1줄, 한 번 더 이어짐 |
| c17 | S7 목표 후보 | 밀린 종목이 새 근거가 없어도 `proposal_symbols`에 들어가 목표가 나옴 |
| c18 | 대시보드 주문 줄 | 남은 장의 글에 밀린 종목이 보임. `alerts`에는 새 이유 글자가 없음 |
| c19 | 시험만 보강: 현금 여유 0.25%(1208행 `CASH_BUFFER`) | 그 곱을 빼면 실패하는 자료 |
| c20 | 시험만 보강: 매도 목표가 둘(S7 줄이기와 카드 TRIM)일 때 낮은 비중(823행 `min`) | `max`로 바꾸면 실패하는 자료 |

대조(`test_t2rc_one_buy.py`)
| 번호 | 자료 | 기대 |
|---|---|---|
| o01 | 코어가 대조의 첫 장 1장을 냄 | 맞음, 빠뜨림 0 |
| o02 | 코어가 다른 1장을 냄 | 그날 MISMATCH, 나온 장 자체는 맞음 |
| o03 | 코어가 2장, 코어가 3장 | 매수 모두 틀림. '전에 확인됨'이 있어도 매수 쪽 **닫힘**(아래 뜻). 입력 해시가 달라 NOT_CHECKED로 끝난 날도 같음. 매도 쪽은 그대로 |
| o04 | 코어가 0장인데 대조로는 있어야 함 | 빠뜨림(MISMATCH) |
| o05 | 새 세션 없는 날로 넘어온 대시보드 매수가 2장 | 매수 쪽 **닫힘** |
| o06 | `cmd_check`를 끝까지: 매수 두 종목이 열리는 하루 | 고친 코어의 결정이면 MATCH, 결정 파일에 2장을 넣으면 MISMATCH |
| o07 | `cmd_check`를 끝까지: 밀린 종목이 열린 다음 날 | MATCH |
| o08 | c08~c15와 같은 모든 경우(c11b의 손상된 줄 포함, c08·c09는 그날과 다음 날 모두) | 코어 `put_off_buys`와 대조 `put_off_buys`의 답이 모두 같음 |
| o09 | 공식 사실이 있는 날(그날 처음 적힌 사실) | 강한 근거 수·약한 근거 종류 수가 코어와 같음 |
| o10 | 목록 | `REQ_PRODUCTS`와 코어 `APPROVED_BUY`가 같은 묶음. QQQ 없음 |
| o11 | 3배 상한: 빈 3배에서 SOXL 사기 · SOXL 6%에서 TQQQ 사기 | 대조의 목표 = S7이 통과시킨 가장 큰 비중(0.10 · 0.04) |
| o12 | SOXL을 9%·10.5% 들고 있음 | 코어도 대조도 SOXL 매수 0장, 빠뜨림 0 |
| o13 | 정책에 3배 상한 구역이 없음 | 목표 None |

- **닫힘의 뜻**: 대조 결과의 `c3`에서 그쪽의 `confirmed_before`와 `matched`가 **둘 다** 비고, 08:50 알림이 쓰는 읽기 스크립트(`docs/claude/scheduled-prompts/auto-core-alert/read.py`, 고치지 않음)에 그 결정·대조 파일을 읽히면 매수 종목이 모두 `D HOLD 매수` 줄에 나온다. 이 스크립트는 `entry_allowed`를 읽지 않으므로 그 값으로 판정하지 않는다.
- o06·o07은 `test_growth_engine_oracle.py`의 `OracleTests`(`tree(start=False)`·`decide`·`check`)를 다시 쓴다. 실제 달력과 지어낸 값으로 결정과 대조를 끝까지 돌리는 틀이다. 저장소의 workspace/outputs를 읽거나 쓰지 않는다.
- o09에서 알아 둘 것: 10/31 PWR의 근거 수가 다른 까닭은 찾아 두었다. 같은 사실 id가 10/30 기록에는 `criterion_a` 거짓, 10/31 기록에는 참으로 고쳐졌고, 코어는 첫 기록(auto_core_inputs.py 368행 `setdefault`), 대조는 그날 기록을 쓴다. **이 일에서 고치지 않는다**(코어 쪽을 고치면 매수가 더 열린다). 그런 날은 대조가 빠뜨림으로 적어 드러난다. 고쳐진 사실이 없는 자료로 o09를 쓰고, 그 자료에서도 다르면 멈추고 보고한다.

## 6. 시험 명령
글자 그대로 `python -m unittest discover -s manage-us-stock-strategy/tests -p "<패턴>"`. 환경 변수나 -B를 앞에 붙이지 않는다.
- 앞(코드·시험을 고치기 전)과 뒤에 한 번씩: `test_auto_core*` · `test_t2rc*` · `test_growth_engine*` · `test_policy_a*` · `test_portfolio_exposure*` · `test_*registration*` · `test_score*` · `test_reconcile*` · `test_ic_core*`, 그리고 `python manage-us-stock-strategy/scripts/validate_schema_contracts.py`.
- 앞뒤 한 번씩 전체(파일 하나씩 돌려도 된다). `test_gemini_worker.py`는 바뀐 파일을 부르지 않고 오래 걸리므로 빼도 된다. 뺐으면 적는다.
- 실패·오류 이름을 모두 적고 앞뒤를 이름으로 견준다. 2cdd545에서 원래 실패·오류는 전체 77개였다(engine-3x-report.md 3절). **새 실패 0.** 건너뛴 시험은 까닭을 적는다.
- **때**: 06:00~06:40과 07:35~08:45(KST)에는 시험을 돌리지 않는다.
- 실패하면 고치는 동안에는 그 시험만 다시 돌리고, 마지막에 위 목록을 한 번 더 돌린다.

## 7. 지켜야 할 것
**게으른 구현 묻기**(이 조건을 다 지키면서도 틀린 결과를 내는 구현이 있나)
| 틀린 구현 | 잡는 시험 |
|---|---|
| 허용 범위 확인 앞에서 1장을 고름 → 그 장이 막히면 0장 | c04 |
| 코드순·금액순으로 고름 | c02 |
| 밀린 표시를 옛 결정에서도 찾음 → 며칠 지난 종목이 열림 | c10·c15 |
| 막힌 줄에 다른 이유가 섞여도 이월 → 관문이 닫힌 종목이 계속 살아 있음 | c09·c12 |
| 코어만 고쳐 대조가 날마다 다름으로 적음, 또는 대조가 코어 답을 베낌 | o06~o08 |
| 매수를 0장으로 만들어도 통과 | c01·c06 |
| 둘째 장만 빼서 매수가 셋인 날 2장이 남음 | c01·o03의 3장 자료 |
| 대조가 화면 값(`entry_allowed`)만 닫고 폰 알림은 '키움 입력'으로 나감 | o03·o05의 닫힘 뜻 |
| 손상된 옛 줄 하나에 코어가 멈춰 매도 주문표까지 사라짐 | c11b |

**일부러 깨기(D09).** 아래 줄마다 한 번씩: 그 줄을 깨서 맡은 시험이 실패하는 것을 보고, **편집으로** 되돌린 뒤 다시 통과를 본다. `git checkout`·`git stash`·`git restore`를 쓰지 않는다. 보고에 깬 줄 원문·깬 글·되돌린 글, 실패 출력 끝 줄, 통과 출력 끝 줄을 붙인다.
① `plan()`의 `_one_buy` 줄을 뺌 ② `buy_rank`에서 강한 근거를 뺌 ③ `_one_buy`를 허용 범위 확인 앞으로 옮김 ④ `put_off_buys`(코어)의 세션 비교를 뺌 ⑤ `f6_ran` 비교를 뺌(c11) ⑥ `held_up`을 늘 적게 함(c07·c09) ⑦ `held_up`을 없앰, 그리고 '다른 이유가 없을 때만 적기'로 바꿈(c14) ⑧ `proposal_symbols`에서 밀린 종목을 뺌 ⑨ `_no_new_session`의 `blocked`를 빈 목록으로 ⑩ 대조 `one_buy`의 '2장이면 틀림'을 뺌 ⑪ `c3_record`의 비우기를 뺌 ⑫ `w_star`의 3배 상한을 뺌 ⑬ `CASH_BUFFER` 곱을 뺌(c19) ⑭ 823행 `min`→`max`(c20) ⑮ `_one_buy`가 둘째 장만 빼게 함(c01의 3장 자료) ⑯ `put_off_rows`의 손상 줄 확인을 뺌(c11b) ⑰ `c3_record`가 `entry_allowed`만 거짓으로 하고 `confirmed_before`를 남기게 함(o03).

**하지 않는 것**(어기면 Judge FAIL)
- `auto_core.py`나 그 이름이 든 명령 실행(시험은 `-p "test_auto_core*"`), run_auto_core.ps1·t2rc-check-run.ps1 실행, 키움 도구, 주문·정정·취소·예약, 대조 apply, 결정 일지, 예약 작업, 상태·원장·정책·대시보드 쓰기, `.env`·토큰·계좌번호 읽기.
- push, 병합, 브랜치 지우기, 본 저장소 파일 고치기, 2절 표 밖의 파일 고치기, 하위 작업자 부르기.
- 기존 시험을 지우거나 건너뛰거나 느슨하게 하기.
- 권한 표지 네 가지가 든 줄을 만들거나 지우거나 바꾸기. 보고에는 '권한 표지 4종 줄 변경 없음'이라고 적는다.
- 커밋·문서에 모델 이름, 회사 계좌의 금액이나 수량 넣기.
- 허락 창이 거절되거나 답이 없으면 돌아가지 말고 `BLOCKED`로 끝낸다.

## 8. 연결표 (수정안 8절. 바뀐 코드의 행 번호로 다시 적는다)
| ① 자료 | ② 읽는 점검 | ③ 바뀌는 행동 | ④ 끊김 알림 | ⑤ 상태 |
|---|---|---|---|---|
| 결정 파일의 매수 주문표 | 08:40 대조(`cmd_check`) | 2장이면 입력 안내 닫힘(`c3_record`) | 08:50 알림의 '대조 불일치' | 연결 |
| 앞 거래일 `blocked`의 `ONE_BUY_PER_DAY` | 다음 07:45 코어(`put_off_buys`), 08:40 대조(`put_off_buys`) | 밀린 종목을 다시 엶 | 후보가 다르면 '대조 불일치' | 연결 |
| 남은 주문표의 `reason` 글 | 대시보드 주문 줄 | 사장이 밀린 종목을 봄 | 없음(보여 주기용, 막는 일은 코어가 함) | 연결 |
| 새 막힘 이유의 시작일 | gate-rule-epochs.json | 채점이 규칙이 바뀐 날을 앎 | 없음 | 병합 뒤 스레드가 문서로 추가(이 일에서 하지 않음) |

알아 둘 것: 주간 채점(journal_score_learning.py)은 새 세션 없는 날을 빼므로(248행) 이어진 줄을 두 번 세지 않는다. HOLD 날은 그날 이유와 `ONE_BUY_PER_DAY`가 함께 적혀 '하나 때문에 막힘'으로 세지 않는다(585행).

## 9. 끝내기와 보고
커밋 1개(자기 브랜치, 보고 파일 포함), worktree 깨끗. 커밋 제목 예: `fix(auto-core): one buy ticket a day, the others wait for the next session (buy-joint)`.
`docs/claude/buy-joint-report.md`: (a) 기준 커밋, 바뀐 파일과 `git diff --stat` 그대로, 읽은 문서 sha256 (b) 시험 앞뒤 표, 실패·오류 이름 전체와 비교, 코드 고치기 전 새 시험의 실패 이름 (c) 3절 A1~A8·B1~B8·C와 c01~c20(c11b 포함)·o01~o13의 위치(파일:행) (d) 일부러 깨기 17개의 출력 (e) pwr 내용 비교, 시제품에서 바꾼 줄과 까닭 (f) 연결표 새 행 번호, 스스로 정한 것, 확인 못 한 것. '예상'·'미실행'을 결과처럼 쓰지 않는다.
마지막 답: 커밋 전체 해시 · 기준 커밋 · worktree 경로 · 파일 목록 · 시험 표 · 스스로 정한 것 · 남은 걱정. 마지막 줄은 `BUILDER_STATUS: DONE` 또는 `BUILDER_STATUS: BLOCKED`(까닭은 그 위).
