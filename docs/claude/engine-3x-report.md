# engine-3x 지수 엔진 만들기 보고 (2026-12-24)

지수 엔진(추세 위면 TQQQ, 아래면 QQQ)의 **상태 계산 · 할 일 한 줄 · 알림**만 만들었다. 주문표·수량·금액은 만들지 않는다. 시작 기록이 없고 TQQQ를 들고 있지 않으면 엔진은 꺼져 있고, 산출은 지금과 같다(아래 4절). 병합·push·정책 적용·시작·주문은 하지 않았다.

## 1. 자리와 근거

| 항목 | 값 |
|---|---|
| worktree | `E:\사업\##금동한\코덱스저장소\.claude\worktrees\engine-3x` |
| 브랜치 | `worktree-engine-3x` |
| 기준 커밋 | `ed0d9dc001e28406c4fd78c1850bb2b33e04f0df` |
| 착수 승인 | 사장 카드 '지금 착수' 2026-12-24 06:40:55 KST, cmsg_0137MRzn9nuDvvQmVxm6WeX9ChZJX7se2Nrz3Ah4SiWArU (당일만, 만들기와 사본의 정책 파일 2개까지. 반영은 따로 물음) |

본 저장소 작업본(읽기만 함)의 sha256:

| 파일 | sha256 |
|---|---|
| engine-3x-builder-prompt.md | 처음 b8298835…4b4ce79 → 핀 한 줄이 더해진 뒤 `fbe41e53a72995d620d2e3493301b2ea18c6b79fe5aca3b9e857e92ded31a102` |
| engine-3x-proposal-2026-12-22.md | 처음 05512087…1900e0 → `282bee1444273d7bbfd5fd1cfe734403695315b336206915e61ef7c11d952873` |
| engine-3x/growth_engine.py (시제품 5판) | `3d203fc7f7391658ff131b2c78c420282369218b65b2ac35abc4b73383da3ad1` |
| engine-3x/test_growth_engine.py | `a0f8f2df25bf27c9f7dbf619b8ac7280a509763fafda8e79bc1b22c60d48ced9` |
| engine-3x/growth-engine-qqq-closes-2026.json | `4d3f309313521aeb68f345f71ef4ac8b4dab0928c704203cd2ef35e80342bf11` |

## 2. 바뀐 파일

sha256은 worktree의 파일 바이트(CRLF 포함) 기준이다.

| 파일 | 더함 | 뺌 | sha256 |
|---|---|---|---|
| .gitignore | 1 | 0 | 345213007eb890fd902f38daf59846998c8401dd943f367802c4355d1dc4364f |
| docs/claude/recovery-gate-R-REC1-2026-10-09.md | 1 | 1 | b66c177c8b7ac716da3c58f3546353c73b2e3d4c5405b2de82895f5edbfff61c |
| docs/claude/t2rc-check-run.ps1 | 1 | 1 | f4503160bdf197aca49a3fb5b91c7b89d9cd837af41c0df030b30b1fd3cfcc9a |
| docs/claude/t2rc-oracle.py | 12 | 1 | a5ebf2888d521c38f0e9762fa148304269ee43fc3c18c70831a601aad7aad28e |
| manage-us-stock-strategy/schemas/auto-core-decision.schema.json | 62 | 0 | f0ba9cb1433296d2eb5eec184994f4a6260fac78ca41dd359ffd7192e0b1a8a1 |
| manage-us-stock-strategy/schemas/portfolio-exposure-review.schema.json | 29 | 1 | 70eeb8eec2ac1c078728f053dba082eaaedf20f1cbefaeba760d75e99c34cb36 |
| manage-us-stock-strategy/scripts/auto_core_decide.py | 131 | 4 | a90e106713bc218a83a8f808deb273a1ee65c4738d3a6a9f3e488c5387fad690 |
| manage-us-stock-strategy/scripts/portfolio_exposure.py | 67 | 4 | dbe5bf4effc40173fc6d53d3892f3997d96a823ec6eb426ccb2609af9c0e6913 |
| manage-us-stock-strategy/scripts/run_portfolio_exposure_review.py | 19 | 4 | b59b6db112aec611df3109837cca3664afcaffd3791fb39e00a88745e61eb1c1 |
| manage-us-stock-strategy/tests/test_qqq_registration.py | 1 | 1 | 32731e49153b93e54403bd210b7cf0ba02d2844feee473362b77a45e5ecd6166 |
| stock-strategy-system/alert_policy.json | 34 | 0 | fd54dd711f5a5c001b405fe89f990fcca0c5d3b3b4b78ab5a3cf570b8b876ea9 |
| workspace/policies/auto_core.json | 2 | 1 | b317991b8c71911dad2c1ac43652eb0f0f74e741cbb0a6dd48cdec9aa9a1d262 |
| manage-us-stock-strategy/scripts/growth_engine.py (새) | 429 | 0 | 52987f726775cd0b7f99677b69448f49963f2100c5cb444357a5f665b1451573 |
| manage-us-stock-strategy/scripts/growth_engine_inputs.py (새) | 408 | 0 | ad2bd51b69b9b942d2f6ae9ed61f32de66acc4be7a22ec6db79c1de239557142 |
| manage-us-stock-strategy/tests/test_growth_engine.py (새) | 274 | 0 | 7c467b66c4a201bee0f1a74db5ccb6f7167f3461f67b60f0168f3b1980db76ed |
| manage-us-stock-strategy/tests/test_growth_engine_decide.py (새) | 562 | 0 | 4ad7b20c197e8c93282daa7d155230a4facfd47fb3405246db8e1231bf0d2579 |
| manage-us-stock-strategy/tests/test_growth_engine_oracle.py (새) | 147 | 0 | c055503c97bf682d55007c527c179dc057184b7729950297a6febb98a09bc2f8 |
| manage-us-stock-strategy/tests/test_growth_engine_review.py (새) | 584 | 0 | cff0ef5fdf0213019335103624dbe4ef6cb9e2aa4aabcb69ca06bfdbd43640cc |
| workspace/policies/growth-engine-qqq-closes-2026.json (새) | 112 | 0 | 4d3f309313521aeb68f345f71ef4ac8b4dab0928c704203cd2ef35e80342bf11 |
| docs/claude/engine-3x-report.md (이 파일) | — | — | 자기 해시는 적을 수 없음 |

## 3. 시험

명령은 모두 `python -m unittest discover -s manage-us-stock-strategy/tests -p "<패턴>"`.

| 범위 | 바꾸기 전 | 바꾼 뒤 | 새 실패 |
|---|---|---|---|
| `test_portfolio_exposure*.py` | OK | 154개 OK | 0 |
| `test_run_portfolio_exposure_review*.py` | OK | 36개 OK | 0 |
| `test_auto_core*` (6묶음) | 720개, 실패 1 · 건너뜀 1 | 720개, 실패 1 · 건너뜀 1 | 0 |
| `test_t2rc*` | OK | 23개 OK | 0 |
| `test_growth_engine*.py` (새) | 없음 | 74개, 통과 73 · 건너뜀 1 | 0 |
| 전체 | 5,366개, 실패·오류 77 · 건너뜀 4 | 5,440개, 실패·오류 77(이름이 모두 같음) · 건너뜀 5 | 0 |
| `validate_schema_contracts.py` | PASS | PASS | — |

- 전체는 바꾸기 전에는 이름 패턴 18묶음, 바꾼 뒤에는 파일 189개를 하나씩 돌렸다. 실패는 시험 이름으로 견주었다. 77개는 바꾸기 전에도 있던 것이다(가장 많은 것은 `test_v2_6_12_holding_valuation_shadow` 35개, 코어 쪽은 `test_auto_core_decide`의 SOXL 등록부 해시 1개).
- 때: 188개 파일은 07:28~07:34, 오래 걸리는 `test_gemini_worker.py`(631개)는 08:45 뒤에 시험 묶음별로 나눠 돌려 실패 0. 07:35~08:45에는 시험을 돌리지 않았다.
- 188개를 돌린 뒤 새 시험 파일 2개에서 안 쓰는 import를 지우고 변수 이름 하나를 바꿨다. 08:45 뒤 새 시험·`test_t2rc*`·`test_portfolio_exposure*`·`test_run_portfolio_exposure_review*`·`test_auto_core_d*`·`test_qqq*`·스키마 점검을 다시 돌려 새 실패 0.
- 건너뛴 시험 5개
  - `test_growth_engine.test_real_prices_since_1995`(새, 시제품 97개 중 2개 확인): 가격 파일이 저장소에 없다. 경로는 환경 변수 `GROWTH_ENGINE_PRICE_DATA`로 받는다. **이 2개는 이번에 확인하지 못했다.** 나머지 95개는 옮긴 코드에서 통과했다.
  - 원래 건너뛰던 4개: `test_auto_core_replay`(30분봉이 본 저장소에만 있음), `test_dev_pipeline_key_absent`(환경 변수가 있을 때만), `test_save_daily_pipeline`(외부 PDF 없음), `test_sec_scheduled_shadow`(저장된 산출물 없음).
- 시험 20(실제 종가): 본 저장소의 저장 종가를 읽기만 해서 2026-11-30 판정 '아래', 657.98 대 683.96 확인.

## 4. 꺼짐 = 지금과 같음 (시험 2)

함수 시험은 글자까지 같음(review_id 포함)을 `test_growth_engine_review.py`·`test_growth_engine_decide.py`가 본다.

실행 시험은 스크래치 폴더에 세 벌을 두고 decide를 돌렸다: 기준 커밋, 바꾼 뒤, 바꾼 뒤 + 임시 시작 기록(2026-11-25). 상태·원장·일지·종가·대조 기록은 본 저장소에서 베낀 것이다. KST 11/24~12/23의 실행일 22일이다. 11/27은 새 거래일이 없던 날, 12/08은 계산 전에 끝난 날이라 S7 review까지 견준 것은 20일이다.

| 비교 | 결과 |
|---|---|
| 상태 | 세 벌 모두 같음. 22일 중 OK 18일, HOLD 4일(11/24·11/25·11/26·12/08) |
| 기준 ↔ 바꾼 뒤(꺼짐) | 아래 뺀 칸 말고는 모두 같음. `growth_engine` 칸 없음 |
| 기준 ↔ 대기(임시 시작 기록) | 아래 뺀 칸과 새 칸 말고는 모두 같음. `ENGINE` 알림을 빼면 알림도 22일 모두 같음 |

**뺀 칸의 이름(전부)**

- decision.json, 꺼짐: `inputs.alert_policy.sha256` · `inputs.s7_review.review_id` · `inputs.recovery_gate_doc.sha256` · `inputs.core_input_guard.sha256["docs/claude/recovery-gate-R-REC1-2026-10-09.md"]`. 뒤의 둘은 회복 관문 문서에 한 문장을 더해서 바뀐다.
- S7 review, 꺼짐: `review_id` · `inputs.policy_canonical_sha256`.
- 대기에서 더 뺀 것: decision의 `growth_engine` 칸과 `ENGINE` 알림 줄, S7 review의 `engine` · `inputs.close_histories.QQQ` · `inputs.close_histories.TQQQ`.
- 생성 시각은 세 벌에 같은 시각을 넣어서 다르지 않았고, 꺼진 동안에는 종가 목록도 달라지지 않았다.

**실제 실행과 다른 점**

- decision_mode는 세 벌 모두 `compare`로 두었다. `apply`는 커밋 안 된 파일을 막고 일지를 쓰기 때문이다. 그래서 일지 쓰기 길은 이 비교에 없다(임시 폴더 시험에는 있다).
- 거래일 달력은 지금 쓰는 것을 모든 날에 썼다. 지금 달력은 12/15에 켜져서 그 앞 날짜로는 읽히지 않는다.
- 11/24·11/25는 실제로는 OK였는데 비교에서는 HOLD다. 베낀 상태가 지금 것이라 그날 잔고와 맞지 않는다(`G1_STATE_NOT_EQUAL_BROKER`). 12/16·12/17은 반대로 실제 HOLD, 비교에서 OK다.
- **22일 모두 주문표가 0건이다**(실제 실행도 그 22일은 0건). 그래서 이 비교는 주문표가 나오는 날을 보지 못했다. 그 경우는 가짜 자료 시험 `test_growth_engine_decide.py`의 OffTests가 본다: 매수 주문표가 나온 날, 정책 칸이 있고 없고가 같고(정책 해시와 시각 말고), 대기에서도 주문표가 같다(review_id 말고).

## 5. 시제품과 달라진 곳과 까닭

| 달라진 곳 | 까닭 |
|---|---|
| 예시 값 묶음(RULES)을 시험으로 옮김 | 코드에 상품 이름과 숫자를 남기지 않기 위해(시험 16) |
| `sigma_pct`를 `limit_pct`에서 떼어 냄 | 엔진이 파는 개별 종목은 코어가 이미 잰 60일 변동폭을 그대로 쓴다. 값은 같다 |
| 영어 설명 · 이스케이프한 한글 | scripts는 ASCII |
| 판단 규칙 | 달라진 곳 없음(옮긴 확인 95개 통과) |

## 6. 지시문이 모호해서 스스로 정한 곳

1. **켜짐의 뜻**: 정책 칸이 있고, 시작 기록이 있거나 최근 확정 보유에 TQQQ가 있을 때.
2. **시작 기록 자리**: 상태 파일 옆 `growth_engine_start.json`. 깨지면 '상태 모름'.
3. **분할 의심**: 코어의 기존 봉 점검(`auto_core_bars.split_suspects`)을 다시 썼다. 처음 쓴 비율 울타리는 2:1 분할과 작은 등락이 겹친 날(0.501배)을 놓쳤고, 새 시험이 잡아 바꿨다. 의심되는 QQQ 종가는 판정에서 뺀다.
4. **확인 안 된 저장 종가**는 빠진 날로 세고 고정 파일로 메우지 않는다.
5. **총자산**: 검토선을 한 번도 재지 않았으면 모든 날을 '모름'으로 둔다.
6. **폭(limit_pct)**: 할 일을 먼저 정한 뒤 그 종목만 폭을 재서 다시 넣는다(사기 0.5배, 팔기 1배, 주문표와 같은 식).
7. **앞 결과 옮기기**: 실패했거나 계산 전에 끝난 날에만 옮긴다. 정상으로 끝난 HOLD는 그날 결과를 쓴다. 앞 결과가 망가져 못 옮기면 '앞 결과를 옮기지 못함, 할 일을 직접 확인'이 나간다.
8. **S7 review에 `engine`이 없는데 decide는 켜짐으로 본 날**에는 칸을 만들지 않는다.

## 7. 해시 고정과 독립 대조

- `t2rc-check-run.ps1` 16행만 새 oracle의 LF sha256 `678c19cc0aeb5cebc833d2983d31eb407930b17b6fa59a2c80257941048ba8ff`로 바꿨다. 옛 값 bc867a17…은 저장소에서 이 파일과 지난 기록 `docs/claude/t2rc-isolate-report.md`에만 있었다(기록은 그대로 둠).
- 계산기 해시가 바뀌므로 병합하면 독립 대조의 '전에 확인됨'이 처음부터 다시 쌓인다.
- 엔진이 매수를 막은 날: 엔진 칸이 있으면 MATCH, 칸을 지우면 빠진 매수를 잡아 MISMATCH, 꺼진 날은 MATCH(`test_growth_engine_oracle.py`).

## 8. 병합 뒤 첫 07:45에 볼 것

1. 상태가 FAIL이 아님.
2. decision.json에 `growth_engine` 칸이 없음.
3. S7 review가 앞날과 같은 모양(`engine` 칸 없음).
4. 그 앞 06:15에 TQQQ 종가가 수집됨. `symbols_extra`는 떼어 놓지 못하므로 TQQQ 하나가 실패해도 그날 코어가 선다(지금 QQQ와 같음).
5. 08:40 독립 대조가 ORACLE_SHA_MISMATCH가 아님.

## 9. 남은 걱정

1. 달력은 2027-12-31까지 있어 **2026-12-31을 월말로 센다.** 첫 판정은 2027-01-01 07:45 KST 실행에서, 엔진이 켜져 있을 때만 나온다. 달력 끝이라 못 세는 날은 2027-12-31이다. (고침 1에서 바로잡음)
2. **실제 코어 실행으로는 확인하지 않았다**(실행 금지). 임시 폴더 시험과 스크래치 비교까지다. 새 가격 수집(TQQQ)도 돌려 보지 않았다.
3. 앞 결과 찾기는 날짜 제한이 없다. 엔진을 끈 뒤 실패한 날에 아주 오래된 결과가 옮겨질 수 있다.
4. 연결표의 끊김 세 줄(저녁 '줄이기 적기' 알림, 주문 전 점검 문서, 통합 점검 규칙)은 이 지시문 밖이라 그대로다. 시작 카드 전에 메워야 한다.
5. 1995년 뒤 가격 확인 2개는 자료가 없어 건너뛰었다.

# 고침 1 (2026-12-24)

따로 한 검사가 FAIL로 낸 것(M1)과 같은 뿌리의 구멍(1b·2b·3b·4b·5b)을 고쳤다. **이미 나온 월말 판정·멈춤·목표 도달·TQQQ 팔기는 앞 결과(decision.json의 `growth_engine` 칸)에서 읽는다.** 그래서 지난 종가가 뒤에 빠져도 사라지지 않는다. 지시문은 `docs/claude/engine-3x-fix1-prompt.md` 1부, 부모 커밋은 `e50adaef84b37232dd56fc9aff8b41ee20536971`이다. 위 1~9절의 숫자와 해시는 그 커밋 때 것이다(9절 1번만 바로잡았다).

## A. 바뀐 파일

줄 수는 부모 커밋과 견준 것, sha256은 worktree의 파일 바이트(CRLF 포함) 기준이다.

| 파일 | 더함 | 뺌 | sha256 |
|---|---|---|---|
| manage-us-stock-strategy/schemas/auto-core-decision.schema.json | 7 | 1 | 32efe9cb6b1fa966a2563618da622fb130de62786db1629a972e09087e98f85d |
| manage-us-stock-strategy/schemas/portfolio-exposure-review.schema.json | 10 | 2 | 0958bb8fc52bc6fb7b46b487945f6f30abfb00dc9275b5b795dd30e450baee4a |
| manage-us-stock-strategy/scripts/auto_core_decide.py | 13 | 7 | 7672aefbadce62f4f052f65dbe1f1accd253401806dfe8c1fbd679b7bd6336c8 |
| manage-us-stock-strategy/scripts/growth_engine.py | 114 | 20 | cceebb7042beb40e8145a9a872c313ff8e366f6ee5ecf0f6f717958d46d116e4 |
| manage-us-stock-strategy/scripts/growth_engine_inputs.py | 64 | 18 | 912ab9433eff7b3673019f422da27b82bc1495532a70edd0b621ceb2d12beee4 |
| manage-us-stock-strategy/scripts/portfolio_exposure.py | 4 | 3 | 343c9363856af417d293232aced0ab9d85a88deaaf887e127c81c6584d33921c |
| manage-us-stock-strategy/tests/test_growth_engine.py | 82 | 1 | 9c7b8cbdd274ba64775baebab9f9e353aef95299daad7df70e0d39be13f02dad |
| manage-us-stock-strategy/tests/test_growth_engine_decide.py | 554 | 5 | 12a0055ef3971fc67efa79beff2affccd6f752275130dfefd66453d933262915 |
| manage-us-stock-strategy/tests/test_growth_engine_review.py | 10 | 0 | 396e061ac27a042dd4316b3e5a5066e687a4d9d6e0e1e9b8b81359cda209dd82 |
| docs/claude/engine-3x-report.md (이 파일) | — | — | 자기 해시는 적을 수 없음 |

정책 파일 두 개, `.gitignore`, 회복 관문 문서, t2rc 두 파일은 그대로다.

## B. 시험

| 범위 | 앞 커밋 | 고친 뒤 | 새 실패 |
|---|---|---|---|
| `test_growth_engine*.py` | 74개, 통과 73 · 건너뜀 1 | 101개, 통과 100 · 건너뜀 1 | 0 |
| `test_portfolio_exposure*.py` | 154개 OK | 154개 OK | 0 |
| `test_run_portfolio_exposure_review*.py` | 36개 OK | 36개 OK | 0 |
| `test_auto_core*` | 720개, 실패 1 · 건너뜀 1 | 720개, 실패 1 · 건너뜀 1 | 0 |
| `test_t2rc*` | 23개 OK | 23개 OK | 0 |
| `test_qqq_registration.py` | OK | 8개 OK | 0 |
| `validate_schema_contracts.py` | PASS | PASS | — |

- 실패 1개는 앞 커밋에도 있던 SOXL 등록부 해시(`test_real_registry_is_schema_valid_and_every_hash_matches`)다. 전체 시험은 2부 검사의 몫이라 돌리지 않았다. 1995년 뒤 가격 확인 2개는 여전히 자료가 없어 건너뛰었다.
- 돌린 때는 10:13 KST, 파일별로 나란히 돌렸다.
- **시제품 6판과 견줌**: 무작위 입력 288,000번에서 `evaluate`·`standing`·`carry`·`hold_over`·`records_of`의 산출이 모두 같았다.
- **일부러 깨 보기**: 고친 곳을 한 줄씩 되돌린 사본 11벌을 새 시험이 모두 잡았다(처음에 놓친 하나, 시작일 앞 월말 판정의 시작점은 시험을 더한 뒤 다시 깨 보아 잡는 것을 확인했다).

지시문의 '시험' 번호와 보는 곳(`test_growth_engine_decide.py`는 실제 decide를 실행일마다 이어 돌리고 실제 폰 알림 스크립트로 읽는다):

| 번호 | 시험 |
|---|---|
| 1 (C1·C3·C4·C6·S2) | ExitStaysTests: `test_a_down_month_end_stays_when_its_closes_go_missing` · `test_a_touched_stop_line_stays_when_that_close_goes_missing` |
| 2 (1b) | StaysAsItWasTests: `test_1b_*` 3개 |
| 3 (2b·3b·4b, 표의 5b) | StaysAsItWasTests: `test_2b_*` · `test_3b_*` · `test_4b_*` 2개 · `test_5b_*` |
| 4 | ExitStaysTests: `test_the_exit_goes_on_after_a_failed_day_and_a_missing_close` |
| 5 | ExitStaysTests: `test_a_corrected_close_that_makes_the_month_end_up_withdraws_the_exit` |
| 6 | HolidayTests 3개, `test_growth_engine_review.py`의 `test_the_later_run_of_the_same_session_counts` |
| 7 | SuspectedSplitTests |
| 8 | BrokenResultTests 2개 |
| 9 | OffStaysOffTests 3개, 있던 OffTests |
| 10 | WithoutStartTests 2개 |
| 11 | `test_growth_engine.py`의 `test_3000_runs_day_after_day_with_and_without_missing_data`, `test_with_complete_data_the_records_change_nothing` |

## C. 꺼짐 = 지금과 같음

스크래치에 앞 커밋과 고친 판을 두 벌 두고, 본 저장소에서 베낀 자료로 decide를 `compare` 모드로 돌렸다. 실행일은 지시문의 3일(12/22·12/23·12/24)에 12/16~12/19를 더한 7일이다. 두 벌에 같은 시각을 넣었고, **decision.json과 S7 검토 파일이 7일 모두 바이트까지 같았다.** `growth_engine` 칸은 없다.

- 7일 모두 주문표가 0건이라 주문표가 나오는 날은 이 비교에 없다(가짜 자료 시험 OffTests가 본다).
- 12/16·12/17은 실제로는 HOLD였는데 비교에서는 두 벌 다 OK다. 베낀 상태가 지금 것이라서다.
- 커밋 확인·키움 읽기·점수 매기기는 가짜로 넣었다. `apply` 길은 이 비교에 없다.

## D. 시제품 6판과 달라진 곳

판단 규칙은 달라진 곳이 없다. 앞 판과 같이 영어 설명과 이스케이프한 한글(scripts는 ASCII)로 옮겼고, 예시 값 묶음은 시험 파일에 있다.

## E. 스스로 정한 곳

1. **앞 결과는 시작일 당일 실행부터 읽는다.** 지시문 글자는 '시작일 뒤 실행일'이다. 당일 07:45에 나온 월말 판정을 빼면 다음 날 종가가 빠졌을 때 1b가 다시 생긴다. 옛 시작 기록의 멈춤·도달·기준은 날짜(`since`)로 걸러진다.
2. **모양 확인**은 지시문의 다섯 칸에 `stop_ratio`와 날짜 칸 다섯을 더했다. 하나라도 이상하면 그 칸 전체를 건너뛴다.
3. 시작 기록이 이상하고 TQQQ도 없으면 앞 결과를 읽지 않는다(지킬 팔기가 없다).
4. 새 칸은 스키마에서 모두 필수다. 엔진이 실제로 켜진 적이 없어 옛 모양의 칸이 운영에 없다.
5. 30일 제한은 정확히 30일 전 실행일까지 쓴다. 9절 3번의 걱정(날짜 제한 없음)은 이것으로 없어졌다.

## F. 검사와 사장이 알아야 할 것

1. **TQQQ를 들고 있는 동안 TQQQ의 지난 종가가 하나 빠지면, 그날 뒤로 끄는 선과 목표를 재지 못한다**(4b·5b). 기존 S7 검토선이 들고 있는 종목의 빠진 종가에서 멈추고(`portfolio_exposure.py`의 D5 규칙), 만들기 지시문 78행이 그 뒤 날의 총자산을 '모름'으로 두게 하기 때문이다. 이때는 적힌 비율이 있어도 기준을 되살릴 수 없다.
   - 폰에는 날마다 '총자산 미확정이라 끄는 선을 못 잼'이 나간다. 종가가 돌아오면 그날로 거슬러 잰다. 그 사이 끄는 선에 닿아도 팔기는 늦게 나온다. 이미 적힌 멈춤·도달과 월말 '아래'의 팔기는 그대로 나온다.
   - 그래서 지시문 시험 3의 '같은 날 멈춤'은 실제 decide로는 **TQQQ를 판 뒤**에만 성립한다. 시험은 두 경우를 나눠 적었다. 규칙은 바꾸지 않았다.
2. 앞 결과 파일을 통째로 지우면 지킬 기록도 없어진다. TQQQ를 산 날 앞 3세션의 칸이 없으면 '할 일에 없던 3배'가 되는 것은 승인된 규칙 그대로다.
3. 실제 코어 실행으로는 확인하지 않았다(실행 금지). 9절 2·4·5번은 그대로 남아 있다.

BUILDER_STATUS: DONE
