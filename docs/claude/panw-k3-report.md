---
id: panw-k3-report
title: "PANW 신규 매수 상품 승인(K3) — 수동 경로 Builder 보고"
date: 2026-12-01
builder: "수동 경로 Builder (Claude Code, worktree .claude/worktrees/panw-k3, 브랜치 worktree-panw-k3, 기준 4e3bdc1b1a9fd71cfefa062af6069a988923cebc = codex/master-recovery-expansion HEAD)"
instruction: "docs/claude/panw-k3-builder-prompt.md (메인 작업 트리 sha256 f0ff990418daf5166a1aa995a75c833196972de2d358c581a4906f3e22524509; worktree 사본은 줄바꿈만 다르고 내용 같음 — diff --strip-trailing-cr 동일)"
approval: "착수 승인 2026-12-01 09:14:25 KST 사장 결정 카드 '착수 (panw-k3-1128)' — 메인 작업 트리 docs/claude/active-decisions.md 202행에서 확인"
commit: "없음 — 바뀐 파일은 worktree에 커밋하지 않은 채 둔다(병합 스크립트가 해시 확인 뒤 커밋)"
verdict: READY_FOR_JUDGE
---

**READY_FOR_JUDGE.** PANW만 승인 목록·정책 배수·카드 핵심·등록부 신원에 들어갔다. 신원 BLOCKED 없음, 테스트 BLOCKED 없음(허용 밖 테스트 수정 0).

착수 확인(지시 2번):
- (a) worktree 맨 위 CLAUDE.md 있음.
- (b) `git merge-base --is-ancestor 4e3bdc1b… HEAD` 성공, HEAD = 4e3bdc1b1a9fd71cfefa062af6069a988923cebc.
- (c) 메인 작업 트리 active-decisions.md 201행 cyber-lead-1128-accept, 202행 panw-k3-1128 '착수 승인 2026-12-01 09:14:25 KST' 있음.
- 카드 조건: 기준 커밋 안에서 active-decisions.md 201행 · docs/claude/card-evidence-registry.json 1352행 `"PANW": {` 있음(Judge 5번).

## 1. 바뀐 줄 (worktree 기준 행)

| 파일:행 | 앞 | 뒤 |
|---|---|---|
| workspace/policies/instrument_registry.json:204(앞) → 204~225(뒤) | PANW 한 줄 객체: identity_status `user_supplied_pending_primary_verification` · leverage_factor_status `provisional_not_usable_for_live_policy` · portfolio_bucket `historical_research_registry` | CRWD 형식 여러 줄 객체: legal_issuer_name `Palo Alto Networks, Inc.` · security_class `Common stock, $0.0001 par value per share` · exchange `The Nasdaq Stock Market LLC (Nasdaq Global Select Market)` · trading_currency `USD` · identity_status `verified_primary_source` · identity_verification_status `VERIFIED` · official_identity_source_url(2절) · official_identity_source_type `SEC_10_K` · identity_verified_at `2026-12-01T09:17:16+09:00` · leverage_factor 1.0 `verified` · confirmation_proxy null · watchlist_approved false · new_buy false · short false · candidate_status `inactive` · portfolio_bucket `operational_reference` · theme `user_defined_ai_agent` · subtheme `security_data_protection`(그대로) |
| stock-strategy-system/alert_policy.json:177 | `required_canonical_sha256`: `85fb33b3…8bba9` | `fb89b31922a65aa8d8d576b997db2f78786518bc643f55f12dc1fed2e584cf1c` (= validation_common.canonical_hash(새 등록부)) |
| 같은 파일:698 | `… "PLTR": 1, "CRWD": 1, "QQQ": 1, "cash": 0}` | `… "PLTR": 1, "CRWD": 1, "PANW": 1, "QQQ": 1, "cash": 0}` (한 줄 형식 유지) |
| 같은 파일:746 | `card_stock_core` 9종목(…PLTR·CRWD) | 끝에 `"PANW"` |
| manage-us-stock-strategy/scripts/auto_core_tickets.py:60 | 주석 끝 `…; PLTR, CRWD: user approval 2026-11-20 swing-k3-1120).` | `…swing-k3-1120; PANW: user approval 2026-11-28 panw-k3-1128).` |
| 같은 파일:61 | `APPROVED_BUY` 12개 (…"PLTR", "CRWD") | 끝에 `"PANW"` (13개, ASCII) |
| manage-us-stock-strategy/tests/test_swing_k3_registration.py:83 | `section["card_stock_core"] == CARD_STOCK_CORE_BEFORE + list(NEW_APPROVED)` | `section["card_stock_core"][:9] == …` (앞 9가 그 값) |
| 같은 파일:107 | `tickets.APPROVED_BUY == APPROVED_BEFORE + NEW_APPROVED` | `tickets.APPROVED_BUY[:12] == …` (앞 12가 그 값) |
| 같은 파일:148·149 | 대조 기호 `PANW` (승인 밖·미검증 기대) | 대조 기호 `RBRK` — 등록부 177행: identity_status `user_supplied_pending_primary_verification`, new_buy false, APPROVED_BUY 밖. 같은 subtheme(security_data_protection)이라 가장 가까운 대조 |
| manage-us-stock-strategy/tests/test_portfolio_exposure.py:107 | 배수 dict `… "CRWD": 1, "QQQ": 1}` | `… "CRWD": 1, "PANW": 1, "QQQ": 1}` (105~106행은 바꿀 값 없음) |
| 같은 파일:112 | card_stock_core 9종목 | 끝에 `"PANW"` |
| manage-us-stock-strategy/tests/test_panw_k3_registration.py | 없음 | 새 파일(테스트 7개, 4절) |
| docs/claude/panw-k3-report.md | 없음 | 이 보고 |

건드리지 않은 것: `registry_version`(3행 `2026-09-02-lmt-instrument-registry-v1` 그대로), 등록부의 다른 항목·`authority` 블록·키 순서·들여쓰기, alert_policy의 `decision_harness.instrument_registry`(정책 사본 — PANW 없음)·add_default·allowed_index_etfs·thresholds·target_exposure·single_stock_*·묶음 A 키, auto_core_tickets.py의 INDEX_ETFS·PARKING_ETFS·ONE_X_UNREGISTERED·AUTHORITY, schemas/.

줄바꿈: 작업 트리 CRLF 유지 — 등록부 431줄 = CRLF 431(앞 410=410), alert_policy 933 = 933, auto_core_tickets 1313 = 1313, test_swing_k3 153 = 153, test_portfolio_exposure 881 = 881, 새 테스트 127 = 127. 바뀐 여섯 파일 모두 ASCII.

## 2. PANW 신원 원문 (SEC EDGAR)

- 문서: https://www.sec.gov/Archives/edgar/data/1327567/000132756726000023/panw-20260731.htm — 10-K, 회계연도 말 2026-07-31.
- 제출일: 제출 색인 https://www.sec.gov/Archives/edgar/data/1327567/000132756726000023/0001327567-26-000023-index.htm 'Filing Date 2026-09-10 · Accepted 2026-09-10 16:19:53 · Period of Report 2026-07-31'.
- 확인 시각: 2026-12-01 09:17:16 KST(10-K 내려받은 시각 = identity_verified_at).
- 표지 원문(그대로 옮김):
  - 법인명: "Palo Alto Networks, Inc." (Exact name of registrant as specified in its charter), Delaware, Commission File Number 001-35594.
  - Securities registered pursuant to Section 12(b) of the Act: Title of each class "Common stock, $0.0001 par value per share" · Trading Symbol "PANW" · Name of each exchange on which registered "The Nasdaq Stock Market LLC (Nasdaq Global Select Market)".
- 조회 방식: SEC 공개 파일 읽기 2회(일반 연구용 User-Agent, 개인 정보 없음). 키움·주문 도구 호출 없음.

## 3. 필드 값과 이유 (swing-k3-report.md 3절 소비자 표와 같은 기준)

| 필드 | 값 | 이유 |
|---|---|---|
| identity_status · identity_verification_status | `verified_primary_source` · `VERIFIED` | 2절 SEC 원문. reconcile_broker_state.py 108~122(`startswith("verified")`)가 보유 PANW를 알아본다 |
| watchlist_approved | false | 유니버스 workspace/policies/tactical_candidate_universe.json 41행 PANW `watchlist_approved: false` — validate_decision_record의 등록부·유니버스 일치 검사(swing-k3 3절)에 맞는 닫힌 값. CRWD와 같음 |
| candidate_status | `inactive` | 등록부 값을 읽는 코드 없음(swing-k3 3절 grep), 닫힌 쪽, 기존 값 그대로. 유니버스 41행도 inactive |
| portfolio_bucket | `operational_reference` | 읽는 코드 없음(swing-k3 3절). 이제 승인 상품의 운영 신원 기록이라 CRWD·PLTR과 같은 값 |
| new_buy_instrument_approved · short_sale_approved · confirmation_proxy | false · false · null | 지시문대로 유지. 등록부 전 항목 new_buy false(새 테스트 a) |
| leverage_factor · leverage_factor_status | 1.0 · `verified` | 보통주(표지 원문). theme `user_defined_ai_agent`는 portfolio_decision_dashboard 묶음 밖 — 새 위험 묶음 없음, 대시보드 위험 매핑이 계산되기 시작할 뿐(읽기 전용) |
| theme · subtheme | 그대로 | 지시문 |

## 4. 테스트

실행 형식 `python -m unittest discover -s manage-us-stock-strategy/tests -p "<패턴>"` 글자 그대로. 기준선 = 같은 worktree 수정 전(4e3bdc1).

| 패턴 | 기준선 | 최종 |
|---|---|---|
| test_panw_k3_registration.py | (없음) | Ran 7 · OK |
| test_swing_k3_registration.py | Ran 8 · OK | Ran 8 · OK |
| test_portfolio_exposure*.py | Ran 154 · OK | Ran 154 · OK |
| test_qqq_registration.py | Ran 8 · OK | Ran 8 · OK |
| test_policy_a.py | Ran 19 · OK | Ran 19 · OK |
| test_auto_core*.py | Ran 667 · failures 1 · skipped 1 | Ran 667 · failures 1(같은 것) · skipped 1 |
| test_reconcile_broker_state.py | Ran 57 · OK | Ran 57 · OK |
| test_validate_decision_record.py | Ran 3 · OK | Ran 3 · OK |
| test_v2_2_tactical_radar.py | Ran 17 · OK | Ran 17 · OK |
| test_instrument_identity_authority.py | Ran 24 · OK | Ran 24 · OK |
| test_portfolio_decision_order_intent.py | Ran 73 · OK | Ran 73 · OK |
| validate_schema_contracts.py | exit 0 · PASS · errors [] | exit 0 · PASS · errors [] |

기준선 실패(고치지 않음): test_auto_core_decide RegistryTests.test_real_registry_is_schema_valid_and_every_hash_matches (symbol='SOXL'). 기준선 밖 새 실패 0.

새 테스트(지시문 D a~f): a PANW verified·SEC 10-K URL·필드 값·전 항목 new_buy false·registry_version 그대로 / b validate_registry_consistency VALIDATED·해시 일치 / c 배수 1·card_stock_core = 앞 9 + PANW·문턱 1.9·1.85·1.55·0.4·allowed_index_etfs·add_default card_add_stock_only, 실적 기록 없으면 `EARNINGS_DATE_UNVERIFIED` / d APPROVED_BUY = 앞 12 + PANW·INDEX_ETFS·PARKING_ETFS·AUTHORITY 그대로 / e canonical_identity_errors({"PANW"}) == [] / f NOW·NTSK는 APPROVED_BUY 밖, RBRK는 미검증 오류.

`git diff --ignore-cr-at-eol --stat` (미추적 새 테스트·이 보고 제외):
```
 .../scripts/auto_core_tickets.py                   |  4 ++--
 .../tests/test_portfolio_exposure.py               |  4 ++--
 .../tests/test_swing_k3_registration.py            |  8 ++++----
 stock-strategy-system/alert_policy.json            |  6 +++---
 workspace/policies/instrument_registry.json        | 23 +++++++++++++++++++++-
 5 files changed, 33 insertions(+), 12 deletions(-)
```

## 5. 바뀐 파일 sha256 (작업 트리 바이트, CRLF)

| 파일 | sha256 |
|---|---|
| workspace/policies/instrument_registry.json | 28ecf478760518d2d0a89128232fdab6d5087101c7f5653a11ef19e7977b46cb |
| stock-strategy-system/alert_policy.json | 584b6dd7d4a113d2606b15ab3f1bad14185e4daca40b04cb3daca6503edb568f |
| manage-us-stock-strategy/scripts/auto_core_tickets.py | 6cdd3edc4f2a636bebe2666d7a477236ccf24d8304f06d0f1fb7ba823def44a4 |
| manage-us-stock-strategy/tests/test_panw_k3_registration.py | 18d70529172ebb99307f09e46a2b597b04393b6ec5ee6351b10e528ece2a309e |
| manage-us-stock-strategy/tests/test_swing_k3_registration.py | 46874d563a0f1d193feb4faa85337270febaf2f6c300965f000b5e492aa68912 |
| manage-us-stock-strategy/tests/test_portfolio_exposure.py | 093f27482c188ab075935952d8336a36363527782db17e7e03560292e0578ec4 |

등록부 canonical_hash(정규화 JSON) = fb89b31922a65aa8d8d576b997db2f78786518bc643f55f12dc1fed2e584cf1c = alert_policy.json 177행.

## 6. 병합 뒤 첫 06:15·07:45 실행에서 볼 것

1. 등록부 해시: validate_registry_consistency가 VALIDATED. 두 파일(등록부·alert_policy)은 반드시 한 커밋으로 — 하나만 들어가면 POLICY_REGISTRY_MISMATCH → 실행 검토 fail-closed.
2. 06:15 노출 검토: PANW를 보유하지 않으면 변화 없음. 보유하면 `unregistered_instrument_held`에 나오지 않고 1배로 E에 들어간다.
3. 07:45 코어 result.json: PANW 매수 요건 ②가 '상품 승인 없음'에서 풀림(auto_core_tickets.py 264). 그 밖의 막힘(R-REC1, ③ 단계 상한, 새 단서)은 그대로 보여야 한다. 코어 알림 '매수 근거 후보 충족(신규) PANW'는 요건 ①③④⑤가 모두 통과한 날만.
4. warnings에 PANW 신원 줄(`PANW: canonical instrument registry record is missing or unverified`)이 없다.

## 7. 남은 위험

- **R-REC1**: 11/28 코어 기준 공통 관문 RG1~RG4가 모든 매수를 막는다(수정안 0절) — 승인돼도 당장 주문표 없음. 12/01 이후 상태는 확인 필요.
- **PANW 종가 이력 없음**: 관심 명단 구성원이라 코어가 첫 수집 때 최대 150일을 받는다(수정안 0절 인용 auto_core.py 64~67·137~139행 — 이 세션은 그 파일을 열지 않음, 확인 필요). PA 트리거가 모두 계산되는지는 확인 필요.
- **M6 글자 일치**: auto_core_rules.py의 m6_listed는 m6-relative-comparison-7stock*.md 본문에 기호 문자열이 있으면 ④ 통과(swing-k3 6절). docs/claude/m6-relative-comparison-7stock-2026-11-28.md에 NTSK 13건·NET 3건(grep -c, 2026-12-01 09시대 KST)이 있어 실제 비교 판정(NTSK 보류)과 무관하게 ④가 통과로 읽힌다. 지금은 ② 상품 승인이 없어 그 종목들은 막히지만, 나중에 상품 승인을 넓힐 때 ④가 근거 없이 통과할 수 있다 — 범위 밖, 보고만.
- **auto_core_replay.py 155행**도 APPROVED_BUY를 읽는다(재생 전용, 읽기). 수정안 5절 연결표에 없던 소비자 — 재생 결과에 PANW가 승인 상품으로 들어간다.
- **ONE_X_UNREGISTERED**: PANW는 정책 배수에 들어가므로 해당 없음, 바꾸지 않음.

## 8. 연결표 (수정안 5절) — 원문 행 대조 (Judge 8번)

| ① 자료·산출 | ③ 읽는 점검 — 이 worktree에서 연 원문 행 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|
| APPROVED_BUY(PANW) | auto_core_tickets.py 61(정의)·264(`if symbol not in APPROVED_BUY:`) · auto_core_decide.py 1085(`buy_approved=symbol in tickets_module.APPROVED_BUY`) · (추가) auto_core_replay.py 155 | 새 테스트 d · 코어 result.json | 연결(병합 뒤) |
| 정책 배수·card_stock_core | portfolio_exposure.py 209(card_stock_core 읽기)·1250(UNREGISTERED_INSTRUMENT)·1253~1254(NOT_AN_S5_NEW_BUY_INSTRUMENT)·1258(실적 판정 대상) · auto_core_decide.py 1191(policy_instruments)·1268~1278(redeploy_ranking) | 06:15 노출 검토 · 새 테스트 c | 연결(병합 뒤) — 수정안 행 번호와 일치 |
| 등록부 PANW 신원 | reconcile_broker_state.py 108~122(canonical_identity_errors) · validate_registry_consistency.py 38(해시 비교) | 06:15 코어 warnings · 새 테스트 b·e | 연결(병합 뒤) |
| 통합 점검 승인 목록 | docs/claude/integrated-check-prompt-v3.12.21-2026-11-24.txt 134행 매수 요건 ② 목록(…PLTR·CRWD(2026-11-20 사장 결정 swing-k3…) — PANW 없음(파일 안 PANW 0건) | 통합 점검 자기 검사 · 코어 vs 통합 점검 ② 비교 | 끊김 — 메울 변경: 규칙 134행 1줄 + H1 시험 + 독립 검토 · 승인 경로: 병합 뒤 사장 직접 입력 `예약 작업 변경 승인: 보유·관심 종목 통합 점검` |
| 이 수정안 | 사장 착수 확인 | 관제판 | 연결 — 2026-12-01 09:14:25 KST 착수 카드 |

## 9. 지킨 것

- 실행하지 않음: auto_core.py·run_auto_core.ps1·reconcile apply·키움 호출·dev-run/dev-merge/dev-queue. 상태·런타임·일지·원장·예약·대시보드 쓰기 없음. 비밀(.env·토큰·계좌) 읽기 없음. 하위 작업자 없음.
- 권한 표지 줄(order_authority·quantity_authority·execution_quantity·kill_switch·hard_ceiling)과 registry_version은 diff에 없음, 주문 경로 문자열 추가 없음(diff 검색 0건), schemas/ 무변경.
- 통합 점검 규칙·예약 지시문 무변경. 메인 작업 트리 쓰기 없음.
- git commit·push·병합 없음. worktree 생성만(EnterWorktree, baseRef head → 4e3bdc1).
