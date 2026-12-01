# panw-k3 독립 Judge 보고 (2026-12-01 KST)

- 대상: worktree `.claude/worktrees/panw-k3` · 브랜치 worktree-panw-k3 · HEAD = 기준 커밋 4e3bdc1b1a9fd71cfefa062af6069a988923cebc(새 커밋 없음) · 커밋 안 된 변경
- 기준: 메인 작업 트리 docs/claude/panw-k3-builder-prompt.md(sha256 f0ff990418daf5166a1aa995a75c833196972de2d358c581a4906f3e22524509 — worktree 사본과 줄바꿈만 다르고 내용 같음)의 바꿀 내용·allowed_files·지켜야 할 것·Judge 확인 항목 1~8, swing-k3-builder-prompt.md 55~59행(지켜야 할 것 1~5), panw-k3-proposal-2026-11-28.md 4·5·6절, Builder 보고 worktree docs/claude/panw-k3-report.md
- 이 Judge가 한 일: 파일 읽기, git status·diff·show, 테스트·검증 스크립트 실행(저장소 파일 쓰기 없음), SEC 공개 문서 2쪽 열람(앱 내장 브라우저 — curl 일반 User-Agent는 SEC가 403으로 거절, 개인 정보 보내지 않음)
- 하지 않은 일: 파일 쓰기·수정, 커밋·push·병합·worktree 생성, auto_core.py·run_auto_core.ps1·reconcile apply·키움 호출, 비밀 읽기, 하위 작업자
- 검토 시각: 2026-12-01 09:33~09:41 KST

## 판정: PASS — 확인 항목 8개 모두 통과

## 항목별 근거

### 1. diff 범위·권한 표지·주문 경로·schemas — PASS
- `git -C <worktree> status --porcelain`: 수정(M) 5개(manage-us-stock-strategy/scripts/auto_core_tickets.py · tests/test_portfolio_exposure.py · tests/test_swing_k3_registration.py · stock-strategy-system/alert_policy.json · workspace/policies/instrument_registry.json) + 새 파일(??) 2개(tests/test_panw_k3_registration.py · docs/claude/panw-k3-report.md). 7개 모두 allowed_files.
- `git -C <worktree> diff --ignore-cr-at-eol --stat`: 5 files changed, 33 insertions(+), 12 deletions(−) — Builder 보고 4절과 같음.
- 지정 행만 바뀜(-U0 hunk): test_swing_k3_registration.py 83·107·148~149, test_portfolio_exposure.py 107·112(105~106은 변화 없음, 허용 범위 안), auto_core_tickets.py 60~61, alert_policy.json 177·698·746, instrument_registry.json 204(한 줄 객체 → 204~225).
- registry_version(3행 `2026-09-02-lmt-instrument-registry-v1`) HEAD와 같음. 등록부 JSON 비교: 바뀐 항목은 PANW 하나, 다른 26개 항목·authority 블록·최상위 키·항목 순서 같음.
- 바뀐 줄 안에 권한 표지 낱말(order_authority·quantity_authority·execution_quantity·kill_switch·hard_ceiling·can_place) 0건, 주문 경로 문자열(api/us/ordr·ust2000·kiwoom_order·order_submit) 0건(새 테스트 파일도 0건). `git diff --stat -- manage-us-stock-strategy/schemas` 빈 결과.
- 줄바꿈: 7개 파일 모두 줄 수 = CRLF 수, 홑 LF·홑 CR 0, BOM 없음(등록부 431, 정책 933, auto_core_tickets 1313, 새 테스트 127, test_swing_k3 153, test_portfolio_exposure 881, 보고 140). 추적 5개 `git ls-files --eol` = i/lf w/crlf 그대로. 코드·테스트·JSON 6개 파일 비ASCII 바이트 0.
- 커밋·병합 없음: HEAD = 기준 커밋.

### 2. PANW 법인명·거래소·증권 종류 = SEC 10-K 표지 — PASS (원문 직접 확인 2026-12-01 09:35:04 KST)
https://www.sec.gov/Archives/edgar/data/1327567/000132756726000023/panw-20260731.htm — FORM 10-K, For the fiscal year ended July 31, 2026, Commission File Number 001-35594, 표지:

| 칸 | SEC 원문 | 등록부 값 | 결과 |
|---|---|---|---|
| 법인명 | Palo Alto Networks, Inc. | legal_issuer_name 같은 값 | 일치 |
| 증권 종류 | Common stock, $0.0001 par value per share | security_class 같은 값 | 일치 |
| 거래소 | The Nasdaq Stock Market LLC (Nasdaq Global Select Market) | exchange 같은 값 | 일치 |
| 거래 기호 | PANW | 키 PANW | 일치 |

제출 색인 0001327567-26-000023-index.htm(09:35:11 KST): Form 10-K · Filing Date 2026-09-10 · Accepted 2026-09-10 16:19:53 · Period of Report 2026-07-31 — 지시문 'SEC 10-K(2026-09-10 제출)'와 같음. 등록부 official_identity_source_url = 위 URL, official_identity_source_type SEC_10_K. Builder 보고 2절 인용과 글자 일치.

### 3. new_buy false·PANW 다른 필드·새 경로 — PASS
- 등록부 27개 항목 모두 new_buy_instrument_approved false(새 테스트 a도 같은 검사).
- PANW: watchlist_approved false · candidate_status inactive · short_sale_approved false · confirmation_proxy null · theme·subtheme 그대로 · portfolio_bucket operational_reference · leverage_factor 1.0 · verified — CRWD·PLTR과 같은 값, 같은 키 순서. 보고 3절 이유와 맞음.
- 소비자 대조: workspace/policies/tactical_candidate_universe.json 41행 PANW inactive·watchlist false·new_buy false·short false → screen_tactical_candidates.py 62~66(active만)·run_tactical_opportunity_radar.py 45~47(active이고 watchlist true만)에 들어가지 않음. validate_decision_record.py 183~190 등록부·유니버스 일치 검사 false = false. portfolio_bucket을 읽는 .py·.ps1·.js 0건.
- 새로 계산되기 시작하는 것(읽기 전용): portfolio_decision_dashboard.py 1023~1045 `_instrument_mapping`이 PANW를 RISK_MAPPING_UNVERIFIED 대신 NORMAL_STOCK·1.0으로 매핑(order_intent도 같은 함수 사용, 210·286·379행). portfolio_decision_order_intent.py는 order_authority False·execution_quantity None(803~804·853~854행)이고, PANW가 workspace/policies/integrated_identity_session_activation.json에 없어(0건) 215~225행 신원 스냅숏 검사에서 INSTRUMENT_IDENTITY_NOT_VERIFIED로 막힘 → 주문·수량 경로는 새로 열리지 않음. reconcile_broker_state.py 119~121 보유 PANW 신원 인식은 의도한 변화.

### 4. required_canonical_sha256 = 실제 canonical_hash — PASS
- `python manage-us-stock-strategy/scripts/validate_registry_consistency.py --registry workspace/policies/instrument_registry.json --policy stock-strategy-system/alert_policy.json` → status VALIDATED, errors [], warnings [], canonical_sha256 fb89b31922a65aa8d8d576b997db2f78786518bc643f55f12dc1fed2e584cf1c, exit 0.
- 같은 정규화(validation_common.py 35~37행: json.dumps ensure_ascii=False·sort_keys·separators(",",":") → sha256)를 이 Judge가 따로 코드로 다시 계산: fb89b31922a65aa8d8d576b997db2f78786518bc643f55f12dc1fed2e584cf1c = alert_policy.json 177행 값.
- HEAD 등록부 canonical_hash 85fb33b34eb1713c32fa10f4d5cf04061a509963da4f02ba8b391a3509e8bba9 = HEAD 정책 값(바꾸기 전). 정책 사본 decision_harness.instrument_registry(BE·DRAM·MVLL·NBIL·NBIS·SOXL)는 HEAD와 같음.

### 5. 카드 수락 행·card-evidence-registry PANW 항목 — PASS
- 기준 커밋 4e3bdc1: docs/claude/active-decisions.md 201행 cyber-lead-1128-accept(2026-11-28 15:08:45 KST '셋 다 수락'), docs/claude/card-evidence-registry.json 1352행 `"PANW": {`(role watch, card_doc watch-card-PANW-2026-11-28.md, accepted 15:08:45 KST).
- 메인 작업 트리에도 있음(active-decisions.md 202행, card-evidence-registry.json 1352행 — 기준 커밋과 같은 파일).

### 6. 정책 문턱·목록·다른 종목 배수·순서 — PASS
- alert_policy.json 전체를 JSON 경로별로 HEAD와 비교: 바뀐 곳 3개뿐(required_canonical_sha256 · nominal_multipliers.PANW 새로 1 · card_stock_core 끝 PANW).
- thresholds {reduce 1.85, add_when_lte 1.25, exposure_increasing_projected_lte 1.55, hard_ceiling 1.9} · target_exposure 1.55 · single_stock_nominal_cap 0.4 · add_default card_add_stock_only · allowed_index_etfs [SOXL, TQQQ, DRAM, QQQ] · order_authority false · quantity_authority none · execution_quantity null 그대로.
- nominal_multipliers: CRWD 다음·QQQ 앞에 PANW만 끼움, 다른 15개 값·순서 같음(한 줄 형식 유지). card_stock_core 앞 9개 순서 같음.
- auto_core_tickets.py: APPROVED_BUY = 기존 12 + PANW(61행), INDEX_ETFS 62행·PARKING_ETFS 64행·ONE_X_UNREGISTERED 66행·AUTHORITY 68행·POLICY_EXPECTED가 HEAD와 같음.

### 7. 대상 테스트 통과·기준선 밖 새 실패 0 — PASS
worktree에서 지시문 명령 글자 그대로 `python -m unittest discover -s manage-us-stock-strategy/tests -p "<패턴>"` (Python 3.15.2, C:\Python315):

| 패턴 | 결과 |
|---|---|
| test_panw_k3_registration.py | Ran 7 · OK |
| test_swing_k3_registration.py | Ran 8 · OK |
| test_portfolio_exposure*.py | Ran 154 · OK |
| test_qqq_registration.py | Ran 8 · OK |
| test_policy_a.py | Ran 19 · OK |
| test_auto_core*.py | Ran 667 · FAILED (failures=1, skipped=1) |
| test_reconcile_broker_state.py | Ran 57 · OK |
| test_validate_decision_record.py | Ran 3 · OK |
| test_v2_2_tactical_radar.py | Ran 17 · OK |
| test_instrument_identity_authority.py | Ran 24 · OK |
| test_portfolio_decision_order_intent.py | Ran 73 · OK |
| `python manage-us-stock-strategy/scripts/validate_schema_contracts.py` | exit 0 · status PASS · errors [] |

- 실패 1건 = 기준선 실패: test_auto_core_decide RegistryTests.test_real_registry_is_schema_valid_and_every_hash_matches (symbol='SOXL') `AssertionError: 0.1 is not None`. 근거 ① 메인 작업 트리(HEAD 0942b3e, 대상 7개 파일 무변경, card-evidence-registry.json = 기준 커밋)에서 `-p "test_auto_core_decide.py"` → Ran 70 · failures 1, 같은 실패 ② 원인 값은 기준 커밋 docs/claude/card-evidence-registry.json SOXL trim_target_weight 0.1(테스트 1369행이 None 요구) — 이번 변경 파일과 무관. 기준선 밖 새 실패 0. 수치는 Builder 보고 4절과 모두 같음.
- 테스트 뒤 `git status --porcelain` 7줄 그대로(테스트가 추적 파일·새 파일을 만들지 않음).
- 새 테스트가 지시문 D a~f를 모두 포함: a(PANW verified·전 항목 new_buy false·registry_version) · b(VALIDATED·해시 일치) · c(배수 1·앞 9 + PANW·문턱·add_default, 실적 기록 없으면 EARNINGS_DATE_UNVERIFIED) · d(앞 12 + PANW·INDEX_ETFS·PARKING_ETFS·AUTHORITY) · e(canonical_identity_errors({"PANW"}) == []) · f(NOW·NTSK는 APPROVED_BUY 밖, RBRK 미검증 오류). 대조 기호 RBRK = 등록부 177행 user_supplied_pending_primary_verification·APPROVED_BUY 밖 — 지시문 '등록부 원문으로 고름'과 맞음.

### 8. 연결표(수정안 5절) ③⑤ 원문 행 — PASS
worktree 코드에서 직접 열어 확인:
- auto_core_tickets.py 61(APPROVED_BUY)·264(`if symbol not in APPROVED_BUY:`) · auto_core_decide.py 1085(buy_approved)·342~344(과매도 C1+/C2+ 알림, buy_approved 조건)·377~380('매수 근거 후보 충족' 알림, buy_approved 조건).
- portfolio_exposure.py 209(card_stock_core 읽기)·1249~1250(UNREGISTERED_INSTRUMENT)·1253~1254(NOT_AN_S5_NEW_BUY_INSTRUMENT)·1258(실적 금지 구간 판정) · auto_core_decide.py 1191(policy_instruments)·1268~1280(redeploy_ranking).
- reconcile_broker_state.py 108~122(canonical_identity_errors, startswith("verified")) · validate_registry_consistency.py 38(해시 비교).
- 통합 점검 규칙 docs/claude/integrated-check-prompt-v3.12.21-2026-11-24.txt(scheduled-prompts/README.md 12행의 현행): 134행 ② 승인 목록 '…PLTR·CRWD(2026-11-20 사장 결정 swing-k3-1120…)'에 PANW 없음(파일 안 PANW 0건), 324행 '상품 승인 없음' 자기 검사 있음. 규칙 파일은 기준 커밋과 같고 worktree에서 규칙·scheduled-prompts 무변경. 이 행은 수정안 68행에 '끊김'으로 적혀 있고 메울 변경(규칙 1줄 + 시험 + 독립 검토)과 승인 경로(사장 직접 입력 `예약 작업 변경 승인: 보유·관심 종목 통합 점검`)가 붙어 있음.
- 연결표에 없던 소비자(Builder 보고 7·8절이 찾음, 확인): auto_core_replay.py 155행(재생 전용 읽기).
- 수정안 69행 '이 수정안 — 끊김, 사장 확인 대기'는 수정안 78행 착수 승인(2026-12-01 09:14:25 KST)으로 닫힘.

## 바뀐 파일 sha256 (worktree 작업 트리 바이트 그대로, CRLF, 2026-12-01 09:3x KST 계산)

| 파일 | sha256 | Builder 보고 5절 |
|---|---|---|
| workspace/policies/instrument_registry.json | 28ecf478760518d2d0a89128232fdab6d5087101c7f5653a11ef19e7977b46cb | 같음 |
| stock-strategy-system/alert_policy.json | 584b6dd7d4a113d2606b15ab3f1bad14185e4daca40b04cb3daca6503edb568f | 같음 |
| manage-us-stock-strategy/scripts/auto_core_tickets.py | 6cdd3edc4f2a636bebe2666d7a477236ccf24d8304f06d0f1fb7ba823def44a4 | 같음 |
| manage-us-stock-strategy/tests/test_panw_k3_registration.py | 18d70529172ebb99307f09e46a2b597b04393b6ec5ee6351b10e528ece2a309e | 같음 |
| manage-us-stock-strategy/tests/test_swing_k3_registration.py | 46874d563a0f1d193feb4faa85337270febaf2f6c300965f000b5e492aa68912 | 같음 |
| manage-us-stock-strategy/tests/test_portfolio_exposure.py | 093f27482c188ab075935952d8336a36363527782db17e7e03560292e0578ec4 | 같음 |
| docs/claude/panw-k3-report.md | b49b22435080552f2ac89f5c234808f310afcfd09bdfffe45b6d3d654a4105d5 | (보고 자신이라 표에 없음) |

## 남은 위험 (판정 영향 없음)
1. 병합 스크립트가 멈출 수 있음: 기준 커밋 4e3bdc1 뒤 메인이 0942b3e(evcal-path)로 움직였고 docs/claude 밖 파일 2개(manage-us-stock-strategy/scripts/event_calendar.py · tests/test_event_calendar.py)가 바뀜. policy-a-merge-2026-11-28.ps1 117~119행처럼 'docs/claude 밖 변경이면 멈춤' 검사를 그대로 쓰면 멈춘다. 대상 7개 파일과 겹치지는 않지만, 0942b3e와 이번 변경을 합친 상태의 테스트는 이 Judge가 돌리지 않았다. 병합 스크립트에서 허용할 경로를 이름으로 적고 병합 뒤 대상 테스트를 다시 돌릴지, 새 기준에서 Builder·Judge를 다시 할지 정해야 한다.
2. 등록부와 alert_policy.json은 한 커밋으로 넣어야 한다(해시가 묶여 있어 하나만 들어가면 POLICY_REGISTRY_MISMATCH → 실행 검토 fail-closed). 병합 스크립트는 위 sha256 표로 다시 대조한다.
3. Builder 보고 정정: 보고 7·17행은 '메인 작업 트리 active-decisions.md 202행에 착수 승인 2026-12-01 09:14:25 KST가 있다'고 쓰지만, 지금 메인 작업 트리 panw-k3-1128 행(203행)에는 그 문구가 없다(행 안에 '착수·병합 아님'). 착수 승인 기록은 panw-k3-proposal-2026-11-28.md 78행(카드 id·수정안 id·선택지·누른 계정 id·KST 시각)에 있다. 결정 색인 행 갱신은 그 결정을 기록한 세션의 몫이다. 카드 탭을 하네스 원문과 대조하는 일은 이 Judge 범위 밖이다.
4. 승인돼도 당장 주문표는 없다: R-REC1 관문, 새 단서 조건, PANW 종가 이력(첫 수집 150일로 PA 트리거가 다 계산되는지는 확인 필요).
5. M6 글자 일치: m6-relative-comparison-7stock-2026-11-28.md에 NTSK·NET 기호가 있어, 나중에 상품 승인을 넓히면 ④가 근거 없이 통과로 읽힐 수 있다(범위 밖).
6. 통합 점검 134행 승인 목록은 병합 뒤 따로 바꾼다(끊김 행의 승인 경로).

## 판정을 바꿀 조건
worktree 대상 파일이 위 sha256과 달라짐 · SEC 10-K/A 등으로 표지 정정 · 병합 전에 메인이 대상 7개 파일을 바꿈.

검토 완결: 원문 확인 8/8 항목(SEC 표지·제출 색인 직접 열람) · 미해결 0 · 자료 시점 2026-12-01 09:33~09:41 KST · 기준 커밋 4e3bdc1b1a9fd71cfefa062af6069a988923cebc

VERDICT: PASS
