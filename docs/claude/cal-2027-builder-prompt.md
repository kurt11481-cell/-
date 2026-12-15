# cal-2027 Builder 지시문 — 2026~2027 세션 달력을 통합 권한에 올리기 (K3 수동 경로)

- 작성: 2026-12-14 KST, 사장실 회사PC 스레드 '2027 휴장 달력 개발 지시문 준비'
- 근거 결정: cal-2027-wait-1214 (active-decisions.md 223행, 결정 카드 2026-12-14 11:02:57 KST '준비해 두고 12/28까지 대기')
- 상태: **초안 · 착수 승인 전**. 이 문서는 착수 승인이 아니다. 착수는 사장의 당일 승인(이 스레드의 결정 카드 탭 또는 직접 입력, CLAUDE.md Change classes 'Authority/limit change')이 있어야 한다.
- 성격: 권한(K3). 마지막 적용이 `workspace/policies/integrated_identity_session_activation.json`(보호 경로)을 바꾼다. 주문·수량 권한 없음. `order_authority=false`, `quantity_authority=none`, `execution_quantity=null` 유지.
- 기본 처분: 12/28까지 착수·병합이 안 되면 NO_CHANGE — 2027-01-01(미국)부터 노출 점검이 `SESSION_CALENDAR_DOES_NOT_COVER_TODAY`로 실패하고(run_portfolio_exposure_review.py:434-435), 자동 코어는 `EXPOSURE_REVIEW_FAILED`(auto_core.py:463-468)로, 결정 단계도 같은 실행을 불러(auto_core_decide.py:307) 멈춘다. **매수·매도 주문표 모두 안 나오고 알림만** 남는다(fail-closed).
- 시한: 생성기는 원문 하나가 2026~2027 전체를 덮어야 받는다(C3). 세 페이지가 2026 표를 내리기 전(늦어도 2026-12-31 ET)에 원문 확인과 패킷 마감을 끝내야 한다.
- 전제: 권한 자리(동시 1건, CLAUDE.md Working rules 'Concurrency cap')가 비어 있어야 한다 — 순번 정책 묶음 A(11/28 병합) → PANW K3(12/01 병합 2a7bd9d) → cal-2027(active-decisions.md 193·201행). 착수 직전에 관제판으로 다른 권한 작업이 진행 중이 아닌지 확인한다.

## 0. 왜 개발 큐가 아니라 수동 경로인가 (NO_CHANGE → REUSE → ADD 순서로 본 결과)

| 단계 | 판단 | 근거 |
|---|---|---|
| NO_CHANGE | 안 됨: 현재 달력 `2421eeb7…`은 2026-12-31까지 | `workspace/policies/integrated_identity_session_activation.json` session_calendar.coverage_end · s7-calendar-binding-builder-prompt-2026-10-02.md:113 (X2) |
| REUSE ① | 달력 만들기는 기존 도구 그대로 쓴다: `materialize_session_calendar_artifact.py`(검토 패킷 → 원문 묶음 + 비활성 후보, create-only) | materialize_session_calendar_artifact.py:458-495 |
| REUSE ② | 활성화 도구 `activate_integrated_authority_production.py`는 **첫 전환 전용**이라 못 쓴다: 옛 두 activation 파일이 같은 cohort여야 하고(25-56행), 운영 manifest가 이미 있으면 `PRODUCTION_MANIFEST_ALREADY_ACTIVE`로 거부(integrated_authority_snapshot.py:506-525, `expected_current_sha256=None`으로 부름 activate…:99) | 원문 |
| ADD | 작은 갱신 스크립트 1개(`renew_integrated_session_calendar.py`)를 더한다. 라이브러리 함수 `write_production_combined_activation_manifest(expected_current_sha256=…)`가 이미 교체를 지원(527-570행)하므로 새 계산은 없다 | 원문 |
| 경로 | 개발 큐 불가: ① 최종 적용 파일이 보호 경로(devpipe.py:131-139 `workspace/policies/`) ② Builder가 달력 생성기를 실행해야 하는데 큐 Builder는 `python -m unittest`·git 읽기만 허용(builder-rules.md) | 원문 |

## 1. 사장 조작 순서 (착수 승인 뒤)

**[Claude Code 실행] Builder: Opus · high · 새 worktree `cal-2027` / Judge: Opus · xhigh · 별도 세션(파일 수정 금지)**

0. 착수 전날 또는 당일(12/14·12/15 착수면 이미 있는 cal-2027-sources-20261214.md를 쓴다): 이 스레드가 ① 세 공식 페이지를 사장 PC 내장 브라우저로 열어 원문 기록 파일 `docs/claude/cal-2027-sources-<YYYYMMDD>.md`에 조회 시각(KST·ET)과 2026·2027 표를 적고 ② 이 지시문과 원문 기록을 docs/claude/에 두고 `_pending`에 등록해 커밋된 것을 확인한 뒤(worktree는 커밋된 HEAD에서 만들어짐) ③ 착수 승인 카드를 낸다. 승인은 worktree를 띄우는 그날 1회(CLAUDE.md Change classes).
1. 착수 승인 뒤 이 스레드(또는 Cowork)가 회사PC에서 worktree Builder를 띄운다(CLAUDE.md 'After the user's approval, the interactive Claude Code project thread may also start the manual-route Builder'). 사장이 직접 띄울 때는 아래.
   - `cd "E:\사업\##금동한\코덱스저장소"` → `claude --worktree cal-2027` → `/model` Opus, `/effort` high
   - 붙여 넣기: `docs/claude/cal-2027-builder-prompt.md 3절 상자 안의 지시를 그대로 따르는 Builder로 일해라. 그 밖의 절은 참고만 한다.`
2. 권한 창: 허용 = 파일 읽기, git status/log/diff/show, python 테스트, `materialize_session_calendar_artifact.py`(worktree 안), worktree 안 파일 쓰기. 거부 = 키움 도구 전부, `.env*`, worktree 밖 쓰기, `workspace/policies/*` 쓰기, apply 류, 커밋·push·merge. "이 스레드 전체 허용"은 고르지 않는다.
3. Builder 1단계 정지(조사) → 이 스레드가 검토 → "진행".
4. Builder 완료 → 별도 Judge(5절) → PASS면 이 스레드 지시로 Builder가 허용 파일만 커밋(push 없음)하고 Judge 판정에 그 커밋 SHA를 적는다 → 병합은 사장 PowerShell 한 줄(이 스레드가 정확한 줄을 준다).
5. 병합 뒤 활성화(4절)도 사장 터미널 한 줄. Claude는 줄을 정확히 적어 주기만 한다.

## 2. 사전 확인 (2026-12-14 KST, 원본 폴더 읽기 전용 — Builder가 다시 확인)

| # | 사실 | 근거 |
|---|---|---|
| C1 | 운영 manifest 원시 sha256 `c5ee680d47dc04228dc6cb94603650df78dcc02d6bb4a454dcf685d021404e3a`, ACTIVE, cohort `identity-confirmation-approved-20260922T234229Z`, activated_at `2026-09-22T23:42:29.180887+00:00`. 신원 artifact `4664e82b3c89…`(scope 14개), 달력 `2421eeb7e115…`(2026-09-03.1, 2026-01-01~2026-12-31), source_bundle `2bc12127…` | `workspace/policies/integrated_identity_session_activation.json` (12/14 sha256sum), git 6558eb9 |
| C2 | 달력 artifact 스키마: source_families = NYSE_GROUP·NASDAQ·CBOE 셋, operating_mic XNYS·XNAS·XCBO, `operating_mic_agreement_status` const VERIFIED, 평일은 세션 또는 휴장으로 빠짐없이 분류 | schemas/session-calendar-artifact.schema.json · session_calendar_artifact.py:70-136 |
| C3 | 생성기 규칙: 원문 3개 이상, 공식 호스트만(nyse.com · nasdaq.com/nasdaqtrader.com · cboe.com), **원문마다 effective_from ≤ coverage_start, effective_to ≥ coverage_end**, 세 가족 판정이 하루라도 다르면 `CALENDAR_CONFLICT`, 원문 바이트를 저장하지 않으면 `NOT_CAPTURED` + `content_sha256 null` | materialize_session_calendar_artifact.py:37-41, 140-178, 223-240, 340-365 |
| C4 | **Nasdaq 공식 2027 공지 확인(2026-12-14 11:1x KST, 사장 PC 내장 브라우저로 nasdaq.com 일정 페이지 본문 읽음)**: 한 페이지에 2026·2027 두 해가 함께 있다. 2027 휴장 1/1 · 1/18 · 2/15 · 3/26 · 5/31 · 6/18 · 7/5 · 9/6 · 11/25 · 12/24(Christmas Eve 표기), 조기 폐장 11/26 1:00 p.m. ET. U.S. Trading Session 9:30 am – 4:00 pm ET | https://www.nasdaq.com/market-activity/stock-market-holiday-schedule (같은 날 클라우드 조회는 503, 내장 브라우저는 열림) |
| C5 | NYSE·Cboe도 12/14 11:2x KST(12/13 21:2x ET) 다시 열어 봄: 둘 다 2026·2027(NYSE는 2028까지) 표를 한 페이지에 보여 주고 2027 날짜 = C4. 조기 폐장 11/26 13:00은 NYSE 각주 6, Cboe 표엔 시각 없음 | docs/claude/cal-2027-sources-20261214.md · cal-2027-holidays-source-2026-11-03.md 2·2-1절 |
| C6 | `nasdaqtrader.com/Trader.aspx?id=Calendar`는 12/14 기준 404 페이지로 넘어간다 → 이번 패킷 원문에서 뺀다(2026 패킷은 이 주소를 썼음) | 12/14 클라우드 조회 302 → ErrorPage404 |
| C7 | Nasdaq 페이지는 'Global Trading Session 9:00 pm – 9:30 am & 4:00 pm – 8:00 pm ET'도 적는다. 회사 달력은 core 세션(09:30–16:00)만 다루므로 범위 밖. 패킷 regular_open/close는 09:30:00/16:00:00 | C4 같은 페이지 |
| C8 | 로더는 `activated_at`·artifact `authority_as_of`·`generated_at` 중 하나라도 decision_as_of보다 늦으면 `TEMPORAL_VIOLATION` | integrated_authority_snapshot.py:210-229 |
| C9 | 2421eeb7을 박아 둔 시험 5개는 운영 manifest가 아니라 고정 artifact 파일·fixture를 읽는다(옛 artifact는 create-only라 남는다) | tests/test_k3_session_calendar_coverage_recovery.py:26-35 · test_run_portfolio_exposure_review.py:36 · test_regular_session_close_history.py:30 · test_portfolio_exposure.py:596 · test_s7_calendar_binding.py:29 |
| C10 | 달력·신원 artifact는 `-text`라 worktree에서도 바이트가 같다. 운영 manifest(`workspace/policies/…`)는 지정이 없어 worktree에서 원시 해시가 안 맞을 수 있다 → 운영 권한 확인은 병합 뒤 원본 폴더에서, 시험은 임시 trusted root 픽스처로 | .gitattributes:3-4 · s7-calendar-binding-builder-prompt-2026-10-02.md:39 |
| C12 | `atomic_write_json`은 JSON을 다시 직렬화한다 → 운영 manifest 백업을 이 함수로 쓰면 원래 바이트(sha `c5ee680d…`)가 보장되지 않는다 | kiwoom_adapter_io.py:29-35 |
| C13 | 생성기는 원문 retrieved_date가 authority_as_of의 날짜보다 늦으면 거부한다 → 날짜는 모두 ET 기준(12월 -05:00) | materialize_session_calendar_artifact.py:165-166 |
| C14 | 운영 manifest는 git 추적 파일이다 → 활성화 뒤 명시 커밋 줄이 필요(docs/claude 밖) | git 6558eb9 · CLAUDE.md 'Doc-only commits' |
| C11 | 2027 평일 261일 − 휴장 10일 = 세션 251개(조기 폐장 1개 포함) | 계산(12/14) |

## 3. Builder 지시 (이 상자만 따른다)

```
역할: 투자_V2 Builder (K3 수동 경로 + 별도 Judge). 범위 = 2026-01-01~2027-12-31 세션 달력 후보를 만들고,
운영 통합 권한의 달력만 바꿔 끼우는 갱신 스크립트를 더한다. 운영 manifest는 이 세션에서 바꾸지 않는다.
주문·수량 권한 없음. 키움 도구 호출 금지. 비밀(.env*, 토큰, 계좌번호) 읽기 금지. 인증·로그인 금지.

바꿔도 되는 파일(이것만):
- 새 파일 workspace/calendar-authority/reviewed-inputs/us-equities-core-session-2026-2027-as-of-<YYYYMMDD>.reviewed.json
- 생성기가 만드는 새 파일 2개(손으로 쓰지 않음):
  workspace/calendar-authority/source-bundles/<hash>/us-equities-core-session-v2.sources.json
  workspace/calendar-authority/artifacts/<hash>/us-equities-core-session-v2.calendar.json
- 새 파일 manage-us-stock-strategy/scripts/renew_integrated_session_calendar.py
- 새 파일 manage-us-stock-strategy/tests/test_cal_2027_renewal.py
- 새 파일 manage-us-stock-strategy/tests/fixtures/k3/ 아래 시험 픽스처(필요할 때만, 이름에 cal2027)
- 새 파일 docs/claude/cal-2027-builder-report.md (보고)
그 밖은 고치지 않는다. 특히 workspace/policies/*(두 옛 activation 파일 포함), 기존 artifact·source-bundle·reviewed-input,
integrated_authority_snapshot.py, session_calendar_artifact.py, materialize_session_calendar_artifact.py,
activate_integrated_authority_production.py, 스키마, 상태·원장·journal, tools/**, .claude/**.
이 목록 밖을 바꿔야 하면 멈추고 묻는다.

요구:
R1 원문: 착수 전날 또는 당일 사장실 스레드가 만든 원문 기록(HEAD에 포함돼 있으면 됨, 날짜가 다르면 보고에 적고 멈추지 않음) docs/claude/cal-2027-sources-<YYYYMMDD>.md(NYSE·Nasdaq
   nasdaq.com·Cboe 세 페이지, 조회 시각 KST·ET, 두 해 표)를 쓴다. Builder가 웹으로 직접 열 수 있으면 한 번 더 열어
   대조하고, 못 열면 보고에 '직접 확인 못 함'으로 적는다(멈출 이유 아님). 기록이 없거나, 한 페이지라도 두 해를 다
   보여 주지 않거나, 2027 날짜가 2절 C4·C5와 다르면 멈추고 묻는다(C3: 원문 하나가 두 해를 다 덮어야 함).
   제3자 달력은 쓰지 않는다.
R2 검토 패킷: packet_identity US_EQUITIES_CORE_SESSION_2026_THROUGH_20271231_V1, coverage 2026-01-01~2027-12-31,
   calendar_version "<원문 기록 ET 날짜>.1", authority_as_of = 원문 기록의 마지막 조회 ET 시각(-05:00, 미래 금지; 기록이 분 단위가 아니면 그 구간의 끝,
   예 '21:1x~21:2x ET' → 2026-12-13T21:29:59-05:00),
   retrieved_date = 각 원문 조회 ET 날짜(≤ authority_as_of 날짜, C13), generated_at ≥ authority_as_of. 원문은 가족마다 1개(NASDAQ은 nasdaq.com만, nasdaqtrader 제외 — C6).
   content_capture_status NOT_CAPTURED, content_sha256 null(바이트를 저장하지 않았으면 정직하게).
   effective_from/to는 그 페이지가 실제로 보여 주는 범위만 적는다.
   2026 휴장·조기 폐장은 기존 패킷 us-equities-core-session-2026-full-year-as-of-20260903.reviewed.json에서 날짜를 그대로 옮긴다.
   2027: 휴장 10일 + 조기 폐장 2027-11-26 core_close 13:00:00. 2027-07-02, 2027-12-23, 2027-12-31은 정규장.
   CBOE 달력에도 2027-11-26 13:00:00을 넣는다(Cboe 표는 'Thanksgiving Early Close' 표기만, 시각은 NYSE 각주 6·Nasdaq
   1:00 p.m.에서 옮김 — 2026 패킷과 같은 방식). 넣지 않으면 materialize:346-353이 CALENDAR_CONFLICT를 낸다. 보고에 적는다.
R3 후보 만들기: 먼저 --dry-run, 그다음 실제 실행(worktree 안, 기본 trusted root).
   python manage-us-stock-strategy/scripts/materialize_session_calendar_artifact.py --packet <패킷> --dry-run
   dry-run 출력은 ready_for_activation=false, 실제 실행 출력은 activation_unchanged=true여야 한다(478-495, 517-533행).
R4 갱신 스크립트 renew_integrated_session_calendar.py:
   - 입력: --session-calendar-artifact-sha256, --cohort-id, --activated-at, --activation-reason,
     --expected-current-manifest-sha256(필수), --stage-output, --apply-production-cutover(선택), --trusted-root(기존 도구와 같은 기본값).
   - 신원은 바꾸지 않는다: 현재 운영 manifest의 instrument_identity.active_registry_hash를 읽어 그대로 쓴다
     (신원 해시를 받는 인자를 만들지 않는다). 새 manifest의 instrument_identity 블록은 현재 것과 키·값이 같아야 하고, 다르면 거부.
   - 새 달력은 옛 달력을 덮어야 한다: new.coverage_start ≤ old.coverage_start, new.coverage_end > old.coverage_end,
     옛 coverage 안의 sessions·closures가 옛 artifact와 하나도 다르지 않아야 한다. 아니면 거부(사유 코드 고정).
   - cohort_id는 현재 cohort와 달라야 하고, activated_at은 실행 시각보다 미래면 거부.
   - 기본은 스테이징만(write_staged_production_combined_activation_candidate). --apply-production-cutover일 때만
     write_production_combined_activation_manifest(expected_current_sha256=<입력값>)로 교체.
   - 옛·새 달력은 load_production_integrated_authority_snapshot(현재)과 스테이징 파일의 load_integrated_authority_snapshot
     결과로 읽는다(파일 경로를 따로 받지 않음).
   - 현재 manifest 원시 바이트의 sha256이 --expected-current-manifest-sha256과 같은지 먼저 확인한다(다르면 거부).
   - 백업 previous-manifest.json은 --apply-production-cutover일 때만, 모든 사전 검사가 통과한 뒤 교체 직전에 만든다.
     원시 바이트 그대로(재직렬화 금지, C12). 이미 있으면 그 원시 sha256이 expected와 같을 때만 두고 진행하고,
     다르면 거부한다(교체가 중간에 실패해도 같은 줄로 다시 실행할 수 있게). sha256을 출력. 자동 되돌리기는 없다.
   - --activated-at은 실행 시각보다 미래이거나 10분 넘게 지났으면 거부.
   - 스테이징 기본 경로는 git 무시 폴더 workspace/outputs/activation/cal-2027/(.gitignore:17).
   - 이 세션(worktree)에서는 기본 root로 --apply-production-cutover를 절대 실행하지 않는다(시험은 임시 root만). 출력 JSON에 order_authority false, execution_quantity null, automatic_order false,
     broker_submission "disabled"를 기존 도구와 같은 모양으로 넣는다.
   - 기존 라이브러리 함수만 쓴다. 로더·검증 규칙을 새로 만들거나 느슨하게 하지 않는다.
R5 시점 영향 조사(멈춤 조건): 운영 통합 권한을 decision_as_of < 새 activated_at으로 부르는 곳(재생·채점·백필·오라클·
   docs/claude/*.py 포함)을 file:line으로 모두 찾는다. 교체 뒤 그런 호출은 TEMPORAL_VIOLATION(C8)이 된다.
   매일 도는 자동 경로(자동 코어 06:15·07:45, 통합 점검, 개장 전 점검, 채점 예약)에 하나라도 걸리면 멈추고 묻는다.
   2026-09-22 cohort 교체 때 같은 문제가 어떻게 처리됐는지 git 기록에서 찾아 적는다(못 찾으면 '확인 필요').
R6 줄바꿈·글자: 기존 파일은 손대지 않는다. 새 .py는 저장소 관례(CRLF)를 따른다. scripts/ 바로 아래 새 .py는
   주석·문자열까지 ASCII만(test_python_core_is_ascii_only, builder-rules.md). 생성기 산출물은 생성기가 쓴 바이트 그대로.

단계:
0. 기준선: git status, HEAD(이 지시문과 원문 기록을 담은 커밋이어야 함, 아니면 멈춤), C1 운영 manifest sha256은
   원본 폴더 파일(읽기만)로 재서 c5ee680d와 맞춘다(worktree·git blob 사본은 LF라 375578e3… 등으로 달라도 멈추지 않음).
   전체 시험을 test-runner 하위 작업자로 1회, 실패 ID 목록은 git 무시 경로 workspace/outputs/activation/cal-2027/baseline-failures.txt.
1. 조사(읽기만) → 보고 1절 → 멈춘다: R1 세 원문 확인표(조회 시각 KST·ET), R5 호출 목록, R4 설계에서 코드 현실과
   충돌하는 것(있으면 대안 1개). 이 스레드가 "진행"이라고 할 때까지 멈춘다.
2. 시험 먼저: test_cal_2027_renewal.py
   T1 새 artifact가 스키마·로더 검증 통과, coverage 2026-01-01~2027-12-31
   T2 2026 구간 sessions·closures가 2421eeb7 artifact와 완전히 같다
   T3 2027 세션 251개, 휴장 10개(C4 날짜), 조기 폐장 1개(2027-11-26 13:00 ET), 7/2·12/23·12/31 REGULAR
   T4 갱신 스크립트 스테이징: 임시 root에서 성공, 신원 블록 불변, 새 manifest로 2027-01-04 세션이 REGULAR로 나온다
   T5 거부: 옛 coverage를 못 덮음 / 2026 구간 하나라도 다름 / 같은 cohort / 미래·10분 넘은 activated_at /
       expected sha 불일치 / mock으로 신원 블록을 바꾼 manifest
   T6 --apply-production-cutover 없이는 운영 manifest 바이트가 그대로다(임시 root)
   T7 argparse에 신원 해시 인자가 없다
   T8 임시 root에서 --apply-production-cutover 성공: 새 달력 해시·같은 신원 해시, 백업 원시 sha = expected,
       교체 성공 뒤 같은 줄 재실행은 PRODUCTION_MANIFEST_STALE로 거부되고 백업 바이트 불변,
       교체가 중간에 실패한(mock) 뒤 같은 줄 재실행은 성공
   T9 교체 뒤 now 2027-01-01 20:00 ET·2027-01-05 09:00 ET에서 최근 완료 세션이 2026-12-31·2027-01-04로 나온다
   고치기 전 상태에서 실패하는지 확인(보고에 수).
3. 패킷 → dry-run → 후보 생성(R2·R3) → 구현(R4) → 대상 시험:
   python -m unittest discover -s manage-us-stock-strategy/tests -p "test_cal_2027_renewal.py"
   같은 방식으로 test_integrated_authority_snapshot.py, test_k3_session_calendar_coverage_recovery.py,
   test_s7_calendar_binding.py, test_run_portfolio_exposure_review.py, test_regular_session_close_history.py
4. 전체 시험은 test-runner 하위 작업자로 1회, 기준선 대비 '새 실패'만(목표 0). 기존 시험 단언은 바꾸지 않는다.
5. 보고: 바꾼 파일 목록과 git diff --stat(직접 돌린 출력 그대로), 새 artifact·source-bundle 해시, R1 확인표,
   R5 목록(수동 분석 경로 portfolio_decision_dashboard.py:345-351, run_manual_portfolio_analysis.py:1031-1033 포함 —
   교체 전에 만든 증거를 교체 뒤 다시 묶으면 실패), 시험 결과, 4절 활성화 줄에 넣을 값(artifact sha256·제안 cohort id).
   커밋하지 않는다(Judge PASS 뒤 사장실 스레드가 지시하면 허용 파일만 커밋, push 금지).
```

## 4. 병합 뒤 활성화 (사장 터미널, 한 번)

1. 병합 직후 원본 폴더에서 이 스레드가 읽기만으로 확인: 새 artifact 파일 원시 sha256 = 보고 값, 운영 manifest sha256 = `c5ee680d…`(그새 바뀌었으면 멈춤).
2. 이 스레드가 사장에게 정확한 한 줄을 준다(스테이징 먼저, 그다음 `--apply-production-cutover`). 형식:
   `python manage-us-stock-strategy/scripts/renew_integrated_session_calendar.py --session-calendar-artifact-sha256 <새 해시> --cohort-id identity-session-cal2027-<YYYYMMDD>-v1 --activated-at ((Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')) --activation-reason "cal-2027: 2026-2027 calendar, identity unchanged (cal-2027-wait-1214)" --expected-current-manifest-sha256 c5ee680d47dc04228dc6cb94603650df78dcc02d6bb4a454dcf685d021404e3a --stage-output workspace/outputs/activation/cal-2027/manifest.json [--apply-production-cutover]`
3. 적용 시각: 자동 코어는 시작 때 잡은 시각으로 나중에 권한을 읽으므로(auto_core.py:578·333) 교체가 실행 중간에 끼면 그 회차가 TEMPORAL_VIOLATION으로 멈춘다(fail-closed). 그래서 예약 작업이 하나도 돌지 않는 KST 낮(미국장 닫힘)에, 직전에 실행 중인 예약이 없는지 확인하고 적용한다. 예약 시각표는 착수 때 list_triggers·Windows 작업 목록으로 확인(확인 필요). 12/31(미국) 전 — 빠를수록 여유.
3-1. 적용 직후 manifest 한 파일 커밋 줄(사장 터미널, `git add workspace/policies/integrated_identity_session_activation.json` + 커밋 메시지)을 이 스레드가 주고, 새 sha256을 이 문서 7절과 결정 색인에 기록한다.
4. 확인(읽기만): 운영 manifest가 새 artifact·같은 신원을 가리킴, 다음 자동 코어 결과에 SESSION_CALENDAR 경고 없음, 2027-01-04(미국) 첫 세션 다음 날 결과 확인.
5. 되돌리기: 스테이징 폴더의 previous-manifest.json을 사장이 운영 경로로 되돌려 쓰고 sha256 `c5ee680d…` 확인(같은 터미널 한 줄을 이 스레드가 준다).

## 5. Judge 점검 (별도 세션, 파일 수정 금지, Opus xhigh)

J1 원문 3개가 공식 호스트이고 조회 당일 두 해를 보여 줬다는 Builder 기록 · Judge도 한 번 연다(못 열면 '확인 필요'로 FAIL 아님, 사유 기록)
J2 2026 구간 무변경(T2) · J3 2027 날짜 = Nasdaq·NYSE·Cboe 원문(T3, Cboe 조기 폐장 시각은 다른 두 원문에서 옮김) · J4 신원 블록 무변경
J0 판정 대상 커밋 SHA 기록 · J5 브랜치 diff에 workspace/policies/** 변경 0, 운영 manifest 바이트 무변경 · J6 갱신 스크립트가 로더 규칙을 우회·완화하지 않음
J7 R5 호출 목록이 빠짐없고 매일 경로에 TEMPORAL_VIOLATION이 없음 · J8 새 실패 0 · J9 권한 표지 4종 변화 없음
끝줄 `VERDICT: PASS|FAIL`.

## 6. 연결표 (analysis-linkage-map-2026-10-05.md 1절 8번)

| 칸 | 내용 | 상태 · 근거 |
|---|---|---|
| ① 자료 | NYSE·Nasdaq·Cboe 공식 일정 → 검토 패킷 → 달력 artifact | 연결 · 이 지시문 R1~R3 |
| ② 읽는 점검 | 통합 권한 로더 `load_production_integrated_authority_snapshot` → 노출 점검·종가 이력·자동 코어 | 연결 · run_portfolio_exposure_review.py:435 · integrated_authority_snapshot.py:306 |
| ③ 바뀌는 행동 | 2027 세션에서 자동 코어가 멈추지 않고 주문표·경보를 계속 낸다 | 연결 · run_portfolio_exposure_review.py:435(바뀌기 전엔 여기서 멈춤) |
| ④ 소비자 | 자동 코어, 통합 점검, 채점(journal_score_common.py:75 CALENDAR_DOES_NOT_COVER_HORIZON) | 연결 |
| ⑤ 끊김 알림 | 달력이 덮지 못하면 `SESSION_CALENDAR_DOES_NOT_COVER_TODAY` → 자동 코어 `EXPOSURE_REVIEW_FAILED` 단계 실패로 표시 | 연결 · run_portfolio_exposure_review.py:434-435 · auto_core.py:463-468 (사장 알림까지 가는 줄은 Builder가 R5 보고에 file:line으로 확인) |
| ⑥ 다음 갱신 | 2028 달력 — 자동 알림 없음. 게다가 원문이 2026 표를 더 보여 주지 않으면 'coverage 덮기' 규칙(R4)과 생성기 규칙(C3)이 부딪힌다 | **끊김** · 메울 변경: 활성화 끝나는 날 관제판에 `cal-2028`(설계 결정 기한 2027-10-31) 작업 추가(관제판 갱신, 승인 불필요) |

## 7. 진행 기록

- 2026-12-14 11:02 KST 사장 카드 '준비해 두고 12/28까지 대기'(cal-2027-wait-1214).
- 2026-12-14 11:1x KST Nasdaq 공식 페이지에 2027 표 확인(C4). 지시문 초안 작성.
- 2026-12-14 [등급 A] 조언(Fable, high) 8건 — 결론 바뀜 1(R1 원문 확인 주체를 사장실 스레드로) · 정정 7(기본 처분 문구=매도표도 안 나옴, 지시문 커밋·기준선, 적용 경로 시험 T8·T9·원시 바이트 백업, 커밋 단계, 적용 시각, 시한·2028, 권한 자리 전제) · 미반영 0. 원문 확인: auto_core.py:463-468, auto_core_decide.py:307, kiwoom_adapter_io.py:29-35, .gitattributes:3, .gitignore:17, materialize…:165-166. (작업자 약 22만 토큰·8.5분)
- 2026-12-14 [등급 A] 재검토(Opus, high, CLAUDE.md V5) 6건 — 결론 바뀜 0 · 정정 6(백업 생성 시점·재실행, Cboe 조기 폐장 시각, authority_as_of 분 단위, 원문 기록 날짜, 기준선 sha 재는 곳·실패 목록 경로, activated_at 입력·T9 시각) · 미반영 0. 인용 C1~C14 원문 일치 확인. (작업자 약 19만 토큰·7.6분)
- 남은 확인 필요(V5 2회차는 결론 변화 없어 생략): 예약 시각표, 9/22 교체 때 쓴 도구.
- **착수 승인 기록** — 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX92WQYyXuqDoKtG6YuqdxYSs(이 스레드가 게시, 수정안 = 이 지시문 cal-2027) · 고른 항목 A '오늘 밤 착수' · 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH(프로젝트 주인) · 2026-12-14 12:37:36 KST. 하네스 wake에서 옮김. 당일 1회, Builder는 2026-12-14 안에 띄운다(23:30 문서 커밋 뒤). 날짜를 넘기면 같은 지시문으로 카드를 다시 받는다.
- 상태(12/14): 착수 승인됨 · 23:30 문서 커밋 대기 → 커밋됨.
- 2026-12-14 Builder(worktree-cal-2027) 커밋 a87174672fe84784183fcbe1e507586fc833b18f — 7파일, 새 시험 20/20, 기준선 실패 76건 전후 같음(새 실패 0). 달력 9ae0810f4f7cac7be4afbd93fe69d3a77474cb1f721252e32b75122547c3f0c2(2026-01-01~2027-12-31, 502 세션), 원문 묶음 641b9a92ea9d212d195e847d5b97459d03b780d45aafaa587bbf3112c52be35e.
- 2026-12-14 Judge(읽기 전용, 별도 세션) J0~J9 PASS, 필수 수정 0 — 요약 docs/claude/cal-2027-judge-report.md.
- 2026-12-15 09:09 KST 사장 "병합 완료" — 병합 커밋 a6e6c29(사장 터미널).
- 2026-12-15 10:03 KST 미리 보기 PASS(staged ff3bb3a1…, 운영 파일과 9칸만 다름 확인).
- 2026-12-15 10:06 KST 활성화(사장 터미널, --apply-production-cutover) PASS — activated_at 2026-12-15T01:06:05Z, cohort identity-session-cal2027-20261215-v1, 운영 manifest c5ee680d → d765a184625a8ce83915928b13ed1bd20fe59ac76def33dd92c7db655e13c629, 백업 workspace/outputs/activation/cal-2027/previous-manifest.json(c5ee680d, .gitignore:17로 git 밖). 신원 4664e82b·order_authority false·execution_quantity null 그대로.
- 2026-12-15 11:36 KST 사장 터미널 커밋 cfe3bea(운영 manifest 1파일).
- 상태: 활성화 끝. 남은 확인 = 12/16 06:15 KST 자동 코어 SESSION_CALENDAR 경고 없음 · 2027-01-04(미국) 첫 2027 세션 뒤 결과. 관제판 cal-2028(설계 결정 기한 2027-10-31) 추가.
