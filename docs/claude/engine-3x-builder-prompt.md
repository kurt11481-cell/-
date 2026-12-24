---
id: engine-3x-builder-prompt
title: "지수 엔진(추세 때 지수 3배) — 수동 경로 Builder 지시문"
date: 2026-12-22
status: "승인됨 — 사장 착수 카드 2026-12-24 06:40:55 KST '지금 착수'(cmsg_0137MRzn9nuDvvQmVxm6WeX9ChZJX7se2Nrz3Ah4SiWArU). 2026-12-24(KST)에 시작한 만들기와 따로 검사까지만. 병합·정책 적용·시작·주문 승인이 아니다"
class: "authority(K3 — 노출 한도·정책·자동 코어). 개발 큐에 넣지 않음(정책 파일은 보호 경로). Builder Opus(worktree, 브랜치 worktree-engine-3x) → 따로 읽기 전용 Judge(docs/claude/engine-3x-judge-prompt.md) → 사장 PowerShell 병합 스크립트"
source: "변경안 docs/claude/engine-3x-proposal-2026-12-22.md · 사장 카드 2026-12-22 21:19:00 '3배' · 21:19:36 '꺼내지 않음'(active-decisions.md growth-target-1222) · 착수 카드 2026-12-24 06:40:55 KST '지금 착수'(cmsg_0137MRzn9nuDvvQmVxm6WeX9ChZJX7se2Nrz3Ah4SiWArU, 변경안 11절)"
authority: "주문 권한 없음 · 수량 권한 값 변경 없음 · 키움 호출 없음 · 상태·일지·원장·예약 쓰기 없음"
fill_before_start: "⓪ 시작 배수 = 3배로 정해짐(사장 카드 2026-12-24 00:17:06 KST) ① 착수 카드 = cmsg_0137MRzn9nuDvvQmVxm6WeX9ChZJX7se2Nrz3Ah4SiWArU, 2026-12-24 06:40:55 KST ② 끄는 선 = 0.4로 정해짐(사장 카드 2026-12-24 01:07:53 KST, cmsg_0137MRzn9nuDvvQmVxm6WeX96WnEMMbxo7sVTLTGLLPhgb) ③ 관문 = 빼기로 정해짐, `boost_needs_gate: false`(사장 카드 2026-12-24 01:32:48 KST, cmsg_0137MRzn9nuDvvQmVxm6WeX94szh6TsaKJAKJg6rvgXR29). 엔진이 사는 TQQQ·QQQ만 관문을 안 본다 ④ 기준 커밋 = 착수할 때 codex/master-recovery-expansion의 끝(06:41 KST에 ed0d9dc). 그 뒤 docs/claude 문서만 바뀐 커밋이 더 올라와 있으면 그 끝을 쓰고 보고에 적는다. 아래 행 번호는 9dc6f8f 기준이고, 2026-12-24 02:23 KST의 끝 ed0d9dc까지 코드·정책·t2rc-oracle.py가 바뀐 것은 없다. 착수할 때 `git diff --stat 9dc6f8f..HEAD -- manage-us-stock-strategy stock-strategy-system workspace/policies docs/claude/t2rc-oracle.py docs/claude/recovery-gate-R-REC1-2026-10-09.md`가 비었는지 다시 본다 ⑤ 고정 종가 = 준비됨(docs/claude/engine-3x/growth-engine-qqq-closes-2026.json, 종가 칸 sha256 5847c3f1…0824) ⑥ 3배를 끄는 주문 = `exit_order: MOC`로 정해짐(사장 카드 2026-12-24 02:11:20 KST, cmsg_0137MRzn9nuDvvQmVxm6WeX9GMYiKFmmXWWujRKewzxFBY) ⑦ 착수일 = 2026-12-24로 앞당겨짐(①). 모두 채워짐"
---

## 시작 확인 (하나라도 다르면 시작하지 않고 보고한다)

1. **읽는 곳은 본 저장소 작업본의 절대 경로다**(`E:\사업\##금동한\코덱스저장소\docs\claude\`). 이 지시문, 변경안, 시제품과 시험, 고정 종가 파일은 아직 커밋 전일 수 있다. worktree 안의 사본은 옛 판(시제품 3판)이거나 없으니 읽지 않는다.
2. 그 다섯 파일의 sha256이 시작 글에 적힌 값과 같다. 이 지시문의 status가 '승인됨'이고 착수 카드 id가 있다. 시제품 첫 줄이 '시제품 5판'이다.
3. `stock-strategy-system/`·`workspace/policies/`·`.gitignore` 고치기와 `git commit`은 이 저장소 설정에서 **허락 물음이 뜬다**(.claude/settings.json 16~19행). 모두 네 worktree 안의 사본에만 한다. 거절되거나 답을 못 받으면 다른 명령으로 돌아 쓰지 말고 그 자리에서 멈춰 BLOCKED로 보고한다.

## 목표

추세 위에서는 TQQQ, 아래에서는 QQQ를 드는 '지수 엔진'의 **상태와 할 일을 계산해 알리는 것**까지 만든다. 주문표는 내지 않는다. 병합해도 시작 기록이 없으면 아무것도 달라지지 않는다(꺼짐).

규칙의 뜻은 변경안 2절이 원본이다. 계산은 시제품 5판 `docs/claude/engine-3x/growth_engine.py`(시험 `test_growth_engine.py`)를 그대로 옮기는 데서 시작한다. **바꿀 수 있는 값은 모두 정책 구역에서 읽는다**(`clean_rules`: 숫자는 `Decimal(str())`로 바꾸고, 하나라도 빠지거나 이상하면 오류). 함수 안에 상품 이름, 배수, 날 수를 적지 않는다. 시제품의 `RULES`는 시험용 보기라 회사 코드에는 옮기지 않는다. 옮기며 규칙을 바꿔야 하면 멈추고 `docs/claude/engine-3x-BLOCKED.md`에 적는다.

## 흐름(차례가 중요하다)

```
시작 기록 + 대조 장부 + QQQ 종가
        ↓  growth_engine_inputs.py (읽어서 모양만 맞춤)
① standing: 산 적·끄는 선·목표·3배로 서 있는지      ← 노출 검토(S7) 안에서, 관문을 모르는 채
        ↓  밴드·종목 상한·고점 검토의 예외만 바꿈
S7 검토 결과(engine 칸, 멈춤 까닭)
        ↓
회복 관문 rrec1(QQQ를 후보로)                         ← 자동 코어 안에서
        ↓
② todo: 오늘 할 일
        ↓
decision.json growth_engine 칸 + 알림 맨 앞 줄
```

노출 검토는 관문보다 먼저 돌고, 할 일은 노출 검토의 멈춤 까닭을 봐야 나온다. 그래서 둘로 나눈다. ①은 관문과 멈춤을 입력으로 받지 않는다. ②는 ①의 결과를 S7 검토 파일의 `engine` 칸에서 읽는다(월말 판정 목록 `verdicts`까지 그 칸에 있어야 ②가 돈다. 시제품은 JSON으로 적었다 읽어도 같은 답이 나오는 것을 시험한다).

## 바꿀 파일

`scripts/`·`schemas/`·`tests/`로 시작하는 경로는 `manage-us-stock-strategy/` 아래다. `stock-strategy-system/`·`workspace/`·`docs/`·`.gitignore`는 **저장소 맨 위** 기준이다(`manage-us-stock-strategy/workspace/policies/`도 있으니 헷갈리지 말 것. auto_core.json은 맨 위 `workspace/policies/`). 여기 없는 파일이 필요하면 멈춘다.

| 파일 | 할 일 |
|---|---|
| `stock-strategy-system/alert_policy.json` | `portfolio_exposure_policy.growth_engine` 구역 하나(A절). 기존 값은 한 글자도 안 바꿈 |
| `scripts/growth_engine.py` 새 파일 | 순수 함수(시제품). 파일·네트워크·시계 안 씀 |
| `scripts/growth_engine_inputs.py` 새 파일 | 시작 기록·고정 종가·월말 목록·날마다의 사실(days)·`allowed` 만들기, 시작 기록을 만들고 고치는 명령(C절) |
| `scripts/portfolio_exposure.py` | ① 붙이기(B절) |
| `scripts/run_portfolio_exposure_review.py` | 시작 기록과 QQQ·TQQQ 종가를 읽어 넘김. 이 `run()` 하나로 T1 노출 검토와 decide가 같은 예외를 받는다 |
| `scripts/auto_core_decide.py` | ② 붙이기(D절) |
| `schemas/portfolio-exposure-review.schema.json` | band 값(123행)에 `ENGINE_BOOST`, 선택 칸 `engine` |
| `schemas/auto-core-decision.schema.json` | 선택 칸 `growth_engine`(맨 위가 additionalProperties false라 안 넣으면 코어가 FAIL) |
| `workspace/policies/auto_core.json` | symbols_extra 끝에 `"TQQQ"` |
| `workspace/policies/growth-engine-qqq-closes-2026.json` 새 파일 | `docs/claude/engine-3x/growth-engine-qqq-closes-2026.json`을 그대로 옮긴다(QQQ 2026-02-02~2026-06-09, 89일). 정책 구역에는 그 파일의 `closes_sha256`을 적는다. **지문은 파일 바이트가 아니라 `closes` 칸을 `json.dumps(closes, sort_keys=True, separators=(',', ':'))`로 적은 글의 sha256이다**(PC에서는 줄바꿈이 CRLF로 바뀌어 파일 바이트가 저장소와 다르다) |
| `docs/claude/t2rc-oracle.py`(저장소 맨 위 기준 경로) | 독립 대조가 엔진 때문에 안 낸 주문표를 틀림으로 세지 않게(E절) |
| `docs/claude/t2rc-check-run.ps1`(저장소 맨 위 기준 경로) | **16행의 고정 해시 값 하나만** 새 t2rc-oracle.py의 LF sha256으로 바꾼다. 안 바꾸면 08:40 독립 대조가 ORACLE_SHA_MISMATCH로 안 돌고 `test_t2rc_eq_none.py`가 깨진다. 두 파일은 같은 커밋에 넣는다. 다른 줄은 그대로(2026-12-24 착수 뒤 Builder 물음으로 더함) |
| `docs/claude/recovery-gate-R-REC1-2026-10-09.md`(저장소 맨 위 기준) | 4절 '적용 범위' 줄 끝에 이 문장만 더함: "예외: 지수 엔진(정책 `growth_engine`, `boost_needs_gate` false)의 할 일대로 사는 TQQQ·QQQ는 이 관문을 보지 않는다(사장 카드 2026-12-24 01:32:48 KST). 개별 종목·SOXL·할 일에 없는 매수는 그대로." **07:45 코어가 읽는 입력이라 병합 커밋에 꼭 함께 들어가야 한다**(커밋 안 된 채 남으면 그날 매수 주문표가 막힘, auto_core_inputs.py 208행). 다른 줄, 특히 사건 줄은 건드리지 않는다 |
| `.gitignore` | `stock-strategy-system/growth_engine_start.json` 한 줄 |
| `docs/claude/engine-3x-report.md`(저장소 맨 위 기준) 새 파일 | 보고. 커밋에 함께 넣는다 |
| `tests/test_growth_engine*.py` 새 파일 · `tests/test_qqq_registration.py` 84행만 | 아래 시험 |

- `auto_core_tickets.py`·`auto_core_rules.py`·`auto_core.py`는 고치지 않는다.
- 기존 시험은 고치지 않는다. 깨지면 멈추고 BLOCKED에 적는다(예외 한 곳: symbols_extra 목록을 그대로 단언하는 tests/test_qqq_registration.py 84행에 TQQQ를 더함).

### A. 정책 구역

`status: unvalidated_user_accepted_risk` · `boost` TQQQ · `base` QQQ · 판정(QQQ 정규장 종가, `sma_sessions` 200 단순 평균, 매달 마지막 거래일, 같으면 아래) · `near_average` 0.005 · `ceiling_total` 3.0 · `cash_left` 0.02 · `freed_days` 5 · `due_limit` 3 · `stop` 0.4(사장 카드 2026-12-24 01:07:53 KST. 모양으로는 null도 받는다) · `gate_exempt`: 산 적이 있는 엔진이 QQQ로 돌아가는 매수만(관문과 새 매수 멈춤 둘 다 안 막음) · `boost_needs_gate` false(사장 카드 2026-12-24 01:32:48 KST. 모양으로는 true도 받는다) · `exit_order` `MOC`(사장 카드 2026-12-24 02:11:20 KST. 모양으로는 `LOC3_THEN_MOC` · `LOC1`도 받는다) · 고정 종가 파일 경로와 `closes_sha256` · 출처.

키 이름은 시제품 `RULES`와 같게 한다. **계산은 시작 기록에 베껴 둔 값으로 한다**(시제품 `rules_in_force`). 정책이 그 값과 다르면 `RULES_CHANGED`(상태 모름, 새로 안 삼, 옛 상품 팔기는 계속). `boost_needs_gate`는 상태를 다시 셀 때 쓰지 않으므로 베끼지 않고 정책에서 바로 읽는다. 목록에 없는 상품 이름, 0 이하의 상한, 모르는 주문 이름은 ExposureError다. 1·1.5·2배로 바꾸는 단계(상품 둘을 몫으로 나눠 드는 것)는 만들지 않는다. 자리만 남긴다. `exposure_config`가 구역을 읽고, 구역이 없으면 엔진 없음(지금과 같음), 있는데 모양이 틀리면 ExposureError.

### B. portfolio_exposure.py

- `build_exposure_review`에 선택 인자 하나(기본 None). None이면 산출이 바이트까지 지금과 같다(`engine` 칸도 안 만듦, review_id 같음).
- `lines`를 구한 뒤 `standing`을 부르고, `band`는 그 뒤에 정한다.
- 날마다의 확정 총자산: `lines["revalued_sessions"]`에 있는 날은 그 `closing_equity_usd`(599~603행)를 쓴다. 거기 없고 `lines["skipped_sessions"]`(772행)에 있거나 `lines["evaluated_through"]` 뒤면 None, 나머지는 `closing_equity`. 대기가 풀려 값이 생기면 다음 계산이 그날까지 거슬러 잰다.
- 입금은 `lines["cash_flow"]["adjustments"]`의 양수만. `lines["cash_flow"]`는 None일 수 있다(710~729행) → 0.
- 수량은 그날 `snapshot_for`의 수량을 **as_of 기준으로** 분할에 맞춰 넘긴다(그대로 넘기면 분할이 '더 산 것'이 된다). 이미 맞춘 값을 한 번 더 맞추지 않는다.
- `held`는 마지막으로 확정된 수량이 0보다 큰 종목 이름이다. 비중에서 구하지 않는다(총자산이 미확정인 날 비중이 없다고 '안 들고 있음'이 되면 끄기 알림이 사라진다).
- `data_problems`에는 QQQ·TQQQ 종가 이상, 분할 의심, 고정 종가 파일의 해시 불일치만 넣는다. 다른 종목의 자료 이상은 넣지 않는다(그것은 `pause_reasons`로 간다).
- `ceiling_total`이 있을 때(엔진 할 일대로 산 3배로 서 있을 때)만:
  - 엔진 밖 몫(TQQQ를 뺀 비중의 N·V)으로 `band_state`를 구한다. ABOVE_BAND·HARD_CEILING이면 그 값을 쓰고, 줄이기 권고도 엔진 밖 비중으로 만든다.
  - 아니고 전체 E가 3.0을 넘으면 HARD_CEILING, 그 밖은 `ENGINE_BOOST`(새 매수 멈춤도 채우기 권고도 만들지 않는 값).
- `qqq_cap_exempt`면 이번 실행의 config 사본에서만 `cap_exempt`에 QQQ를 더한다.
- **시작 기록이 없거나 할 일에 없이 산 TQQQ는 아무 예외도 받지 못한다**(시제품 `alien`). 지금 경보가 그대로 울린다. 월말 판정이 '아래'면 TQQQ 팔기만 더 알리고 QQQ 관문 예외는 없다.
- `apart`면 TQQQ·QQQ를 고점 −30% 검토 항목에서 뺀다. 단 그 항목이 UNVERIFIED면 자료 이상 까닭(1482행)은 남긴다.
- `projected_increase_reasons`·`leveraged_weight_sum`은 **고치지 않는다**. 엔진 매수는 S7 제안을 거치지 않으므로 예외가 필요 없고, 그대로 두면 3배로 서 있는 동안 다른 3배 매수가 더 단단히 막힌다.
- `engine` 칸에 낼 것: standing 결과 그대로(금액·수량 없음, `verdicts` 포함), `exposure_outside`(엔진 밖 E. `apart`가 아니면 null), `pause_reasons`.
- `pause_reasons` = 자료 이상 까닭 + 열린 검토선. 두 가지를 뺀다.
  - 매도 대금 대기: `SALE_PROCEEDS_PENDING_CASH_CONFIRMATION`(1479행)과 `LINE_EVALUATION_ON_HOLD`(822·1468행). 입출금 보류(`cash_flow.hold_active`)가 함께 있으면 빼지 않는다.
  - 밴드 까닭(1497행). 다른 종목은 모두 팔 것이므로 3배를 막지 않는다.

### C. growth_engine_inputs.py

- 시작 기록 `stock-strategy-system/growth_engine_start.json`: `date`, `goal`(금액), `confirms`(종류와 날짜), `stopped`(날짜 또는 없음), `paused`(새로 사기 멈춤, 날짜 또는 없음), `rules`(`[{date, values}]`, 엔진 설정값의 사본. `start`가 정책에서 베껴 첫 줄을 쓴다). 노출 검토의 `watched`(507행)에 넣는다.
- 명령: `start` · `confirm <종류>` · `pause` · `resume` · `stop` · `show`. 쓰기 명령은 바꾸기 전후를 보이고 확인 글자를 받는다. `show`와 모든 산출은 금액을 안 찍는다. **사장만 실행한다**(Claude 세션과 예약은 부르지 않음, 파일 머리말에 적음).
- 확인 종류: `REARM_NEW_BASE`(멈춘 뒤 새 기준으로 다시 켬) · `THESIS_OK`(공식 테제 훼손을 보고 지수는 괜찮다고 확인) · `UNKNOWN_OK`(할 일에 없이 산 3배를 엔진 것으로 받아들임. 끄는 선의 기준은 그날 뒤 첫 확정 총자산) · `GOAL_OK`(세금을 확인했고 목표에 닿음) · `RULES_OK`(지금 정책 값을 `rules`에 한 줄 더 베낌. 오늘 날짜부터 씀. 상품이 바뀌었으면 거절하고 '다 판 뒤 새 시작 기록으로'라고 알린다. `confirms`에는 안 적음).
- `allowed`(그날 산 것이 엔진 할 일이었나): 그 세션보다 앞선 3세션 안에서 가장 최근의 정상 결과(`workspace/outputs/auto-core/<날짜>/decision.json`의 `growth_engine`, `fresh` 참)의 `target`이 `TQQQ`면 참. 없거나 못 읽으면 거짓. TQQQ를 든 날만 읽는다.
- days는 시작일이나 그 바로 앞 거래일부터 빠짐없이 만든다. 장부 앞부분이 비면 시제품이 '상태 모름'으로 둔다(멈췄던 것을 모르고 다시 켜는 일을 막음). `UNKNOWN_OK`는 이미 있는 기준값과 멈춤을 지우지 않는다.
- 월말 판정의 날 수는 `rules_in_force`가 돌려준 값으로 센다.
- QQQ·TQQQ 종가와 고정 파일은 시작 기록이 있거나 장부에 TQQQ가 있을 때만 읽는다. 둘 다 없으면 아무것도 안 읽고 None을 돌려준다(꺼짐 = 지금과 같음).
- `tax_due`는 구할 자료가 없으므로 None으로 넘긴다. 그래서 '목표 근처, 세금 확인 필요'까지만 스스로 알리고, 도달은 `GOAL_OK`로만 정해진다.
- 월말 = 달력에서 다음 거래일이 다른 달인 날(조기 폐장일도 거래일로 셈). 200일 창에 빠진 날이 있으면 '판정 없음'. **시작일 바로 앞에서 마지막으로 잰 월말 판정부터** 평가일까지 모두 넘긴다(replay가 그날그날의 판정을 쓴다. 시작일 뒤 것만 넘기면 첫 달에는 켜지도 끄지도 못한다). 시작 기록이 없으면 평가일 앞에서 마지막으로 잰 것부터. 종가는 고정 파일 것까지 QQQ 분할에 맞춘다.
- QQQ 종가는 키움 종가를 먼저 쓰고, 없는 날만 고정 파일. 고정 파일의 종가 칸 지문(다시 계산한 것)이 정책과 다르면 '판정 없음'. 키움 종가가 있는 날의 검증 안 됨 표시도 '판정 없음'.

### D. auto_core_decide.py

- `evaluate_session`에 선택 인자 하나(기본 None, replay는 그대로 None).
- 관문: `shock_of`와 같은 `rules.rrec1`을 `candidate_symbol="QQQ"`, candidate = QQQ 시계열, `card_accepted_on` = `standing.thesis_ok_on`으로 한 번 더 부른다. 결과 `status`가 `ok`면 True, `no`면 False, `unk`면 None. rrec1은 고치지 않는다. QQQ 시계열이 universe(663행)에 들어가게 한다. **QQQ 시계열이 없거나 그 세션 종가가 없으면 rrec1을 부르지 않고 None**이다(candidate가 None이면 rrec1은 후보 조건을 건너뛰고 통과시킨다, auto_core_rules.py 890·944~948행). **정책 `boost_needs_gate`가 false여도(회사 값) QQQ 시계열이 없거나 그 마지막 날이 평가 세션이 아니면 `gate`는 None이다.** 시계열이 맞을 때만 rrec1을 건너뛰고 True를 넘긴다. None이면 사기만 막히고 TQQQ 팔기와 QQQ로 돌아가기는 그대로 나온다. 검토선 멈춤은 `pauses`로 계속 막는다. QQQ를 universe에 넣는 것과 QQQ·TQQQ 시계열 읽기는 시작 기록이 있거나 TQQQ를 든 때만 한다(꺼짐 = 지금과 같음). `THESIS_OK`는 쓰지 않는다. 다른 종목의 관문 계산(`shock_of`)은 건드리지 않는다.
- `todo`에 넘기는 `pauses` = S7 `pause_reasons` + 오늘 연구 기록 이상(매수표를 막는 `RESEARCH_RECORD_NOT_OK`, auto_core_tickets.py 841행) + `core_input_guard` 까닭(613행) + `G1_RECONCILE_NOT_OK`·`G1_BROKER_SNAPSHOT_MISSING`·`G1_STATE_NOT_EQUAL_BROKER`(594~602행). 코어가 다른 매수를 모두 막는 날에 엔진만 3배를 사라고 하지 않게 한다. 끄기는 `pauses`에 막히지 않는다.
- `todo`의 `prev`에는 `growth_engine` 칸이 있는 가장 최근 앞 decision의 그 칸을 넘긴다(어제 알린 켜기를 거뒀거나 처음 멈춘 것을 알리는 데만 쓴다).
- `todo`에 넘기는 `limit_pct` = {종목: 폭%}. 사는 상품은 60일 하루 흔들림 × 0.5, 파는 종목은 × 1(auto_core_tickets.py 49·50행과 같은 배수, 흔들림은 이미 있는 `sigmas`). **`sigmas`는 보유·관심 종목에만 있으므로(1108·1221행) TQQQ·QQQ의 폭은 저장된 종가 61개와 시제품 함수 `limit_pct`로 구한다.** 못 구하면 그 종목을 빼고, 글에는 '종가 지정가'까지만 나온다. **비율만 넘기고 값(달러)과 수량은 어디에도 만들지 않는다.**
- `todo`에 넘기는 `cash`는 S7의 현금 비중, S7이 비중을 못 낸 날은 None(그날은 팔 것만 알린다).
- `todo`의 `suppress_new_buys`가 참이면 까닭 `GROWTH_ENGINE_ACTIVE`를 `input_block`(1228행)에 더한다. 매수를 모두 막고 재배치 후보를 빼는, 이미 있는 길이다. gate0·gate1에는 넣지 않는다(매도까지 막힘).
- 알림: `line`(한 줄, 할 일이 맨 앞)이 있으면 목록 **맨 앞**에, push 참, 되풀이 끄기 없이. 폰에는 앞 3줄만 나간다(auto-core-alert/read.py 44행)라서 엔진은 한 줄만 쓴다. 줄에 다른 종목 이름과 영문 까닭을 넣지 않는다(read.py 43행은 확인 대기 주문표가 있는 종목의 글자가 **들어 있기만 하면** 줄을 지운다. 두 글자 종목은 영문 단어 속에도 걸린다).
- **FAIL·HOLD·kill switch로 끝나는 길(457~499행)에서도** `growth_engine`을 `carry`로 옮긴다. **이번 실행에서 이미 나온 칸이 있으면 그것을**, 없을 때만 앞 결과를 쓴다. 칸이 나온 뒤에도 FAIL이 날 수 있고(797·816·855행), 그때 어제 것을 옮기면 오늘의 팔기가 사라진다. 앞 결과는 바로 전날이 아니라 그 칸이 있는 가장 최근 decision이다. `line`이 있으면 맨 앞에 push로 낸다. `carry`는 TQQQ 팔기만 남기고 사기·예외를 모두 뺀다. **3배를 들고 있던 앞 결과(`holding_boost`)면 팔 것이 없어도 '끌지 판정을 못 함, 월말이면 직접 확인' 줄을 날마다 낸다.** kill switch(460행)와 T1 실패는 종가를 모으기 전에 끝나 새 월말 판정이 나올 수 없기 때문이다. `carry`는 정책을 읽지 않는다(이름과 글은 앞 결과의 `names`에 있음). 정책이 깨진 날에도 팔기 줄이 남아야 한다. 이 길에서 엔진 계산이 오류를 내도 원래 FAIL 기록이 그대로 남아야 한다.
- `measured_apart`면 `alert_candidates`에서 TQQQ·QQQ 줄(1·2·9·10번)을 만들지 않는다.
- 새 거래일이 없는 날(`_no_new_session` 916행)은 앞 결과의 `growth_engine`을 그대로 옮기고 그 줄을 다시 낸다(미국 휴장 다음 날 저녁에도 할 일이 남아 있다).
- 엔진 구역도 시작 기록도 없고 TQQQ도 안 들었으면 `growth_engine` 칸을 만들지 않는다.
- ASCII만(한글은 지금처럼 \u 표기).

### E. docs/claude/t2rc-oracle.py(독립 대조)

- `growth_engine.suppress_new_buys`가 참인 날: 매수 쪽 '빠진 주문표'를 `ticket_leaks`(1646~1650행)로 세지 않고, 매도 수량을 다시 잴 때 재배치 후보를 없음으로 놓는다(2114~2117행). 결과에 `growth_engine_suppressed: true`를 적는다.
- 그 칸이 없거나 거짓이면 산출이 지금과 같다. 나머지 계산은 고치지 않는다.
- 이 파일이 바뀌면 `oracle_sha256`이 달라져 '전에 확인됨' 기록(1720행)이 새로 시작한다. 병합 뒤 첫 매수·첫 매도 주문표는 그날 대조가 맞아야 입력 안내가 나간다. 이상이 아니라 정해진 동작이며 보고에 적는다. 알림 예약 지시문은 이 파일의 해시를 박아 두지 않았다(auto-core-alert.txt 16행은 read·host·core 셋뿐, 12/22 확인).

### F. 할 일 글에 더하는 것(변경안 2-7절 ㄴ·ㄷ, 시제품 5판에 있음)

판정은 안 바꾸고 `line`에만 더한다. 영문 주문 이름은 쓰지 않는다(D절의 read.py 43행 까닭).

- TQQQ 팔기 옆에 `exit_order`를 한글로: `MOC` = '종가에 무조건', `LOC3_THEN_MOC` = '종가 지정가(3배 폭), 안 되면 다음 날 무조건', `LOC1` = '종가 지정가'. `carry`가 옮기는 팔기 줄에도 넣는다.
- TQQQ 사기, QQQ 사고팔기 옆에 '(종가 지정가, 전날 종가 +x%까지)'처럼 폭을 적는다. 다른 종목은 '다른 종목(종가 지정가)'까지만 쓰고 종목별 폭은 `limit_pct` 칸에만 둔다.
- 며칠째: `due_day` = 앞 결과(`prev`)의 `due_day`가 0이 아니고 `target`이 같으면 앞 값 + 1, 아니면 1. 다 옮기면 0. 새 거래일이 없는 날에는 안 올린다. 실패한 날이나 총자산 미확정인 날이 끼어도 이어 센다. 4 이상이면 '3거래일 기한 지남'. 표시에만 쓴다.
- `near_average`: 마지막 월말 종가가 200일 평균에서 0.5% 안(같음 포함)이면 참. 할 일이 있는 날과 월말 판정 날에 '종가 확인 필요'를 붙인다. 판정과 할 일은 그대로 낸다.

## 결과 칸 `growth_engine` (schema `growth-engine/v1`)

개장 전 도우미 후보가 이 이름으로 읽는다. 이름을 바꾸지 않는다.

`schema · session · fresh · state · target · sell_all · buy · switch_due · blocked · last_month_end · stop_ratio · problems · idle_cash · ceiling_total · measured_apart · exposure_outside · gate_exempt_buy · suppress_new_buys · qqq_cap_exempt · due_day · near_average · limit_pct · holding_boost · pending_buy · names · line` 과 권한 표지 셋(값은 거짓·none·null). 금액과 수량은 없다.

## 시험

1. 시제품 시험 97개를 옮긴다: 상태표, 할 일 글, 상품 이름과 상한을 바꿔도 판단이 같은지 5천 가지, 무작위 2만 가지, 1995년 뒤 월말 판정, 하루씩 되돌리기. 가격 자료는 저장소에 넣지 않고 경로로 받으며, 없으면 그 시험만 건너뛰고 보고에 적는다.
2. **꺼짐 = 지금과 같음**: ㉠ 함수 시험 — 같은 inputs로 `build_exposure_review`와 `evaluate_session`의 산출이 글자까지 같음(review_id 포함). ㉡ 실행 시험 — 최근 20거래일을 앞뒤로 돌려, 정책 파일과 종가 목록이 바뀌어 저절로 달라지는 것(생성 시각 · 정책 해시 · 종가 목록 · review_id · `decision.inputs`의 해시)을 뺀 나머지가 같음. 뺀 칸의 이름을 보고에 모두 적는다. '대기'에서는 새 칸까지 빼고 같을 것.
3. 3배로 서 있고 TQQQ 100%: 줄이기 권고·상한 경보·카드 없음·−30% 검토·매도 근거 알림이 없고, SOXL 매수 제안은 막힘.
4. TQQQ가 1주라도 남은 1배·멈춤·목표·정지: '안 갈아탐'이 둘째 날에도 맨 앞.
5. 판 다음 날: 매도 대금 대기만 있으면 켜기가 취소되지 않고, 끄는 선을 재지 않음. 입출금 보류가 함께 있으면 멈춤으로 셈.
6. 끄기는 관문·멈춤·자료 이상에 막히지 않음. 관문 예외가 산 적 없는 엔진이나 다른 종목으로 새지 않음.
7. 할 일이 뜬 날 매수 근거가 갖춰진 다른 종목이 있어도 매수 주문표 0. 카드 EXIT 매도 주문표는 **재배치 후보가 없는 날의 매도 주문표와 같음**(후보가 있던 날의 것과는 수량이 다를 수 있다). 그 decision을 t2rc-oracle.py로 돌리면 MATCH, 엔진 칸을 지우고 돌리면 빠진 주문표를 잡음.
8. 산출물에 목표 금액·계좌 금액·수량이 없고 권한 표지 셋이 그대로.
9. 휴장일(`_no_new_session`), 같은 날 다시 돌림(`_rerun`), 고정 종가 해시가 다름, 시작 기록이 깨짐, TQQQ 분할, QQQ 종가 없음(관문 None).
10. 총자산 미확정인 날 끄기 할 일이 사라지지 않음. FAIL·HOLD·kill switch로 끝난 날에도 TQQQ 팔기 줄이 폰 첫 줄에 나감(read.py를 그 decision.json으로 돌려 확인). 두 글자 종목이 확인 대기여도 엔진 줄이 안 지워짐.
11. 할 일 없이 산 TQQQ, 시작 전부터 든 TQQQ, decision.json이 없어진 날 산 TQQQ: 예외 0, 지금 경보 그대로.
12. 평가를 마친 뒤 FAIL(스키마 오류, 일지 쓰기 거절)이 난 날에도 오늘의 TQQQ 팔기가 나감. 연구 기록이 없거나 잔고가 어긋난 날에는 TQQQ 사기가 안 나감. 어제 알린 켜기를 거두면 그날 '켜기 거둠'이 나감.
13. 거슬러 재기: 매도 대금 대기로 비었던 날의 값이 뒤에 생기면 그날의 끄는 선 판정이 달라짐.
14. `boost_needs_gate`가 false(회사 정책 값): SOXX 관문이 닫힌 날에도 월말 '위'면 TQQQ 사기가 나오고, 같은 날 다른 종목의 매수 관문은 닫힌 그대로다. QQQ 종가가 없는 날·검토선이 열린 날에는 TQQQ 사기가 안 나온다. true면 산출이 시제품과 같다. 회복 관문 문서에 한 문장을 더하기 앞뒤로 코어가 그 문서에서 읽는 사건 결과가 같다.
15. F절: 끄는 주문 글 셋, 1·3·4일째, 휴장일에 안 올라감, 켜기에서 끄기로 바뀌면 1부터, 0.5% 경계 양쪽. 줄에 영문 주문 이름이 없음.
16. 설정값: 시작 기록에 베낀 `boost`·`base`·`ceiling_total`을 시험용 이름과 값으로 바꾸면 산출과 알림에서도 그것만 바뀐다. growth_engine.py에 `TQQQ`·`QQQ`·`3.0`·`200`이 주석 말고는 글자로 남아 있지 않다(시험이 소스에서 찾는다). 정책에서 키 하나를 빼면 조용히 기본값을 쓰지 않고 ExposureError가 난다. 정책 JSON의 실수(0.4, 0.005)를 그대로 읽어도 돈다.
17. 끄는 선만 정책에서 바꾸면(0.4 → 0.3, 없음) 지난 멈춤이 안 풀리고 `RULES_CHANGED`. `RULES_OK` 뒤에도 지난 멈춤은 남고 `REARM_NEW_BASE`가 따로 있어야 풀림. 든 채로 상품 이름을 바꿔도 옛 상품 팔기가 나옴.
18. 3배를 든 채 kill switch·T1 FAIL·정책 파일 깨짐으로 끝난 날, 폰 첫 줄에 '판정을 못 함'이 나감(앞 결과에 팔기가 있으면 팔기). `pause` 중에는 TQQQ 사기만 사라지고 월말 '아래'의 팔기와 QQQ 사기는 그대로.
19. `limit_pct`에 달러 값과 수량이 없고, 폭이 주문표 식(auto_core_tickets.py `loc_price`)과 0.1%p 안에서 같음.
20. **실제 종가로 한 번**: 본 저장소의 저장 종가(`workspace/outputs/regular-session-closes/history/`)를 읽기만 하고, 임시 폴더의 시작 기록으로 돌려 2026-11-30 월말 판정이 '아래'(657.98 대 683.96)로 나오는지 본다. worktree에는 저장 종가가 없다. 본 저장소에는 아무것도 쓰지 않는다. 꺼진 동안에는 엔진 계산이 돌지 않아 병합 뒤 며칠을 지내도 이 부분은 확인되지 않기 때문이다.

실행은 `python -m unittest discover -s manage-us-stock-strategy/tests -p "<패턴>"` 글자 그대로. 바꾸기 전에 `test_portfolio_exposure*.py`·`test_run_portfolio_exposure_review*.py`·`test_auto_core*`·전체를 한 번씩 돌려 기준선을 재고, 바꾼 뒤 다시 돌려 새 실패가 0인지 본다. `python manage-us-stock-strategy/scripts/validate_schema_contracts.py`도 돌린다.

## 지킬 것

1. 실행 금지: auto_core.py나 그 이름이 든 명령, run_auto_core.ps1, 키움 호출, 대조 apply, 시작 기록 쓰기 명령(시험의 임시 폴더는 됨).
2. 상태·일지·원장·예약·대시보드 쓰기 없음. push·병합 없음. **자기 브랜치에 커밋 1개**를 만든다(recon-dt2와 같은 길. Judge가 그 커밋을 보고 병합도 그 커밋으로 한다). 자동 검사가 커밋을 막으면 돌아가지 말고 커밋하지 않은 채 두고 그렇게 보고한다.
3. 바꾸지 않음: 1.55·1.85·1.25·1.9 · 종목 상한 0.4 · 3배 합 0.10 · 줄이기 순서 · 검토선 · 회복 관문의 값과 코드(문서의 예외 한 문장만 더함) · 주문표 · 권한 표지.
4. 파일마다 원래 줄바꿈 유지. scripts는 ASCII.

## 보고 `docs/claude/engine-3x-report.md`

worktree 경로·브랜치·기준 커밋 · 이 지시문(본 저장소 작업본)의 sha256 · 바뀐 줄 표 · 시험 전후 수 · 시제품과 달라진 곳과 까닭 · 바뀐 파일 sha256 · 병합 뒤 첫 07:45에 볼 것(FAIL 아님, `growth_engine` 칸 없음, S7 review가 앞날과 같은 모양). **검토할 커밋의 전체 해시는 보고 파일에 적을 수 없으므로 마지막 답에 적는다.** 마지막 줄 `BUILDER_STATUS: DONE` 또는 `BLOCKED`.

## 연결표

| ① 자료·산출 | ② 만드는 주체·때 | ③ 읽는 점검 | ④ 바뀌는 행동 | ⑤ 끊기면 | ⑥ 상태 |
|---|---|---|---|---|---|
| QQQ·TQQQ 종가 | 코어 06:15(auto_core.py 631·640행, symbols_extra) | growth_engine_inputs.py(새) | 월말 판정·상태 | 수집 실패는 T1 FAIL. symbols_extra 종목은 따로 떼어 놓지 못하므로(auto_core.py 200행) TQQQ 하나가 실패해도 그날 코어가 선다(지금 QQQ와 같음) | QQQ 연결, TQQQ 병합 뒤 |
| 시작 기록 | 사장 PowerShell | run_portfolio_exposure_review.py `run`(495행) | 꺼짐 → 대기 | 깨지면 '상태 모름' 맨 앞 알림 | 병합 뒤 연결 |
| 엔진 할 일 | 코어 07:45 decision.json(실패한 날은 앞 결과를 옮김) | auto-core-alert/read.py 30·43·44행 | 폰 첫 줄 → 주문 할 일 장부 → 사장 키움 입력 | 코어 결과 없음 알림 `D NO_FILE`(read.py 23행) | 병합 뒤 연결 |
| 안 낸 매수 주문표 | 코어 07:45 | t2rc-oracle.py 1646·2114행(08:40) | 틀림으로 세지 않음 | MISMATCH 알림 | 병합 뒤 연결(E절) |
| 노출 E 1.9 | 코어 | docs/claude/event-calendar-today.py(REDUCE_E) | 저녁 '줄이기 적기' 알림 | 3배 상태에서 거짓 경보 | **끊김** — 후보와 시험 17개가 `docs/claude/scheduled-prompts/pending-engine-3x/`에 있음. 병합 뒤, 시작 카드 전에 바꿈 |
| 엔진 할 일의 상품·방향·폭 | 코어 07:45 decision.json | 주문 전 점검(docs/claude/order-process-2026-10-27.md 22·23행) | 엔진 매수에 헛경고를 안 냄 | TQQQ를 살 때마다 경고 | **끊김** — 문서 한 줄(변경안 2-9절 9번). 이 지시문에서는 고치지 않음. 시작 카드 전 |
| QQQ 보관·개별주 재원·카드 없음 | 통합 점검 규칙(116·134·161행) | 통합 점검 | QQQ를 0.4까지만 권함 | 엔진과 다른 권고 | **끊김** — 규칙 판 1개, `예약 작업 변경 승인: 보유·관심 종목 통합 점검`. 시작 카드 전 |
