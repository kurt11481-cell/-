# cal-2027 Builder 보고 (K3 수동 경로)

- Builder: 회사PC Claude Code, worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\cal-2027`, 브랜치 `worktree-cal-2027`, HEAD `5601403e53b0729e65e7e70b3ec9423091c367c1`
- 지시문: docs/claude/cal-2027-builder-prompt.md 3절 상자(커밋 1f78336, 줄바꿈 무시 md5 49906099f0887eee4355f2f1e2c2f9f8 — worktree 사본은 CRLF, 원본 폴더 사본은 LF라 원시 md5만 다름)
- 착수 승인: 지시문 7절 기록(결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX92WQYyXuqDoKtG6YuqdxYSs, 2026-12-14 12:37:36 KST)
- 상태: **0·1단계 끝, "진행" 대기.** 이 단계에서 바꾼 파일은 이 보고서 1개뿐(커밋 없음).

## 0. 기준선 (2026-12-14 23:4x KST)

| 항목 | 값 | 근거 |
|---|---|---|
| HEAD | 5601403 = codex/master-recovery-expansion 끝, 지시문·원문 기록 포함(1f78336 이후) | `git rev-parse HEAD`, `git log -1 -- docs/claude/cal-2027-*` |
| worktree 상태 | 깨끗함(보고서 추가 전) | `git status --short` 빈 출력 |
| 운영 manifest 원시 sha256 (원본 폴더, 읽기만) | `c5ee680d47dc04228dc6cb94603650df78dcc02d6bb4a454dcf685d021404e3a` = C1 | `sha256sum E:/…/코덱스저장소/workspace/policies/integrated_identity_session_activation.json` |
| 같은 파일 worktree 사본 | 같은 값 c5ee680d… (C10 우려와 달리 일치) | 같은 명령 |
| 운영 로더 | `load_production_integrated_authority_snapshot(decision_as_of=2026-12-14T14:50Z)` 성공, cohort `identity-confirmation-approved-20260922T234229Z`, 달력 2421eeb7… | worktree 읽기 전용 python |
| 전체 시험 기준선 | 5005개 실행 · 실패 6 · 오류 70 · 건너뜀 3 (합 76 ID, 파일 sha256 f9a4de10…). 오류 대부분은 worktree에 없는 git 무시 파일(stock-strategy-system/portfolio_state.json 약 50건, workspace/outputs/… 과거 스냅샷) 때문인 환경 의존 실패. 달력·통합 권한 시험은 실패 목록에 없음. 4단계 '새 실패'는 이 76개 대비로 잰다 | workspace/outputs/activation/cal-2027/baseline-failures.txt (git 무시) |

## 1. 조사 결과 (읽기만)

### 1-1. R1 원문 확인표

| 원문 | 사장실 기록(cal-2027-sources-20261214.md) | Builder 재확인 | 2026 표 | 2027 표 | 2027 날짜 = C4·C5 |
|---|---|---|---|---|---|
| NYSE https://www.nyse.com/markets/hours-calendars (→ /trade/hours-calendars) | 2026-12-14 11:2x KST / 12-13 21:2x ET | **2026-12-14 23:42 KST / 12-14 09:42 ET**, 사장 PC 내장 브라우저 본문 읽음 | 있음 | 있음(2028도) | 같음. 조기 폐장 2027-11-26 1:00 p.m. = 각주 6. 12/24는 각주 8(Christmas Day observed) |
| Nasdaq https://www.nasdaq.com/market-activity/stock-market-holiday-schedule | 2026-12-14 11:1x KST / 12-13 21:1x ET | **23:42 KST / 09:42 ET** 같은 방법 | 있음 | 있음 | 같음. Early Close 2027-11-26 "1:00 p.m. ET", 12/24 "Christmas Eve" 표기 |
| Cboe https://www.cboe.com/about/hours/ | 2026-12-14 11:2x KST / 12-13 21:2x ET | **23:43 KST / 09:43 ET** 같은 방법 | 있음("2026 Equities Holiday Schedule") | 있음("2027 Equities Holiday Schedule") | 같음. "Thanksgiving Early Close November 26" 시각 없음(C5대로) |

- 2027 휴장 10일: 1/1 · 1/18 · 2/15 · 3/26 · 5/31 · 6/18 · 7/5 · 9/6 · 11/25 · 12/24. 조기 폐장 11/26 13:00 ET 1일. 7/2·12/23·12/31은 세 페이지 모두 조기 폐장 표기 없음.
- 세 페이지 모두 정규장 9:30–16:00 ET.
- 결론: R1 멈춤 조건(기록 없음 / 한 페이지라도 두 해 미표시 / 날짜 불일치) **해당 없음**. 패킷 retrieved_date·authority_as_of는 지시문 R2대로 사장실 기록 값(ET 2026-12-13, `2026-12-13T21:29:59-05:00`)을 쓴다. Builder 재확인 시각은 보고에만 적는다(패킷에 넣지 않음).
- 제3자 달력 안 씀. 원문 바이트 저장 안 함 → NOT_CAPTURED, content_sha256 null.

### 1-2. R5 시점 영향 호출 목록

교체 뒤 `decision_as_of < 새 activated_at`으로 운영 통합 권한을 읽으면 TEMPORAL_VIOLATION(integrated_authority_snapshot.py:210-229).

**A. 매일 도는 자동 경로 — 모두 '실행 시각(now)'으로 읽음 → 교체 뒤 위반 없음**

| 호출 | 시각 출처 | 누가 부르나 |
|---|---|---|
| regular_session_close_history.py:92-99 `load_production_snapshot(now)` (공용 함수) | 호출자가 준 now | 아래 전부 |
| auto_core.py:333 | auto_core.py:578 `now = now or datetime.now(UTC)` (실행 시작 시각) | run_auto_core.ps1:26·109 (Windows 작업, `--now` 인자 없음) |
| auto_core_decide.py:535 | auto_core_decide.py:435-436 clock() | 자동 코어 decide |
| auto_core_reconcile.py:750 | 실행 now | 자동 코어 reconcile |
| run_portfolio_exposure_review.py:454 | :490 `args.now` 없으면 current_time() | 자동 코어 노출 점검 |
| ic_core_values.py:200 | :371-374 `--as-of` 없으면 now(KST) | 통합 점검 integrated-check-daily.txt:64, room/ic-room-body-v4.txt:90 — 둘 다 `[python, S, 'values']`로 `--as-of` 없이 실행 |
| event_calendar.py:337 | :406 datetime.now | event-pre-open-calendar.txt:10 (`--today-et`만 줌, 권한은 now로 읽음) |
| score_decision_journal.py:709 | :817-818 `--evaluation-as-of` 없으면 now | run_journal_score.ps1:127 (`--learning`만, as-of 없음) |
| regular_session_close_history.py:399 | current_time() | 종가 이력 갱신 |
| auto_core_replay.py:412 | datetime.now | 수동 재생(예약 아님) |

남는 위험 1개(이미 지시문 4절 3에 적힘): 자동 코어·decide·reconcile은 **시작 시각을 잡아 두고 뒤에 권한을 읽으므로**, 교체가 실행 중간에 끼면 그 회차만 TEMPORAL_VIOLATION으로 멈춘다(fail-closed, 주문표 안 나옴). → 예약이 돌지 않는 시간에 적용.

같은 원문 대조(운영 manifest를 시각 검사 없이 직접 읽음): docs/claude/t2rc-oracle.py:155 — 새 달력 해시를 따라감, 위반 없음. docs/claude/layer-audit-1125-apply.py:27-29는 문자열 상수뿐.

**B. 과거 시각으로 다시 묶는 수동·재검증 경로 — 교체 뒤 옛 증거는 실패(fail-closed). 매일 예약 경로 아님**

| 호출 | 내용 | 교체 뒤 |
|---|---|---|
| portfolio_decision_dashboard.py:345-351 | 수동 증거의 provenance `snapshot_decision_as_of`(과거)로 운영 권한 재로딩 + provenance 동일성 비교 | 교체 전에 만든 수동 증거는 TEMPORAL_VIOLATION 또는 cohort 불일치 → 다시 만들어야 함 |
| run_manual_portfolio_analysis.py:1031-1035 | `replay_cutoff`(과거)로 재생 검증 | 같음 |
| run_manual_portfolio_analysis.py:1275-1282 | `initial_authority_cutoff = decision_as_of or initial_observation`(:1250) | 과거 decision_as_of를 주면 실패, 없으면 now라 무관 |
| portfolio_decision_order_intent.py:925-928 | `args.now` 있으면 그 시각 | 예약에서 `--now` 주는 곳 없음(scheduled-prompts·tools·scripts 검색 0건) |
| portfolio_decision_dashboard.py:2646 | 생성 시각 now, HISTORICAL_REPLAY면 안 읽음 | 무관 |
| scheduled_input_gate.py:115 · render_beginner_portfolio_report.py:167-175 | 증거의 cohort·달력 해시를 현재 권한과 비교 | 교체 전 증거는 불일치로 거부(fail-closed) |
| validate_integrated_authority_production.py:46-60 | 인자 `--decision-as-of` 그대로 | 수동 도구, 과거 시각을 주면 실패 |
| score_decision_journal.py `--evaluation-as-of` | 과거 시각을 주면 실패 | 예약은 안 줌(위 A) |

**C. 시험** — 운영 root를 과거 시각으로 읽는 시험은 정적 검색으로는 0건(달력 로더를 쓰는 시험 20개 확인: 임시 trusted root로 바꾸거나 고정 fixture·`calendar=` 주입). test_k3_session_calendar_coverage_recovery.py:107-122 test_06은 운영 root를 **now**로 읽고 activated_at > 2026-09-03만 확인 → 교체 뒤에도 통과 예상.

**D. 2026-09-22 cohort 교체 때 선례(git 기록)**: 교체 자체는 9/29 6558eb9 "record current identity/session authority state"로 한꺼번에 커밋됨(쓴 도구는 저장소 기록에 없음 — **확인 필요**). 그 교체 뒤 `test_k3_session_calendar_coverage_recovery`가 09-03 시각으로 운영 root를 읽어 **TEMPORAL_VIOLATION 7건**이 났고, 시험을 고정 fixture로 바꿔 해결함(docs/claude/test-and-policy-review-2026-09-29.md:31, kiwoom-acceptance-pin-diagnosis-2026-09-29.md:85). 그 fixture가 지금 C9의 `integrated_identity_session_activation.20260903.json`.

**R5 판정: 매일 자동 경로(자동 코어 06:15·07:45, 통합 점검, 개장 전 점검, 채점 예약)에 걸리는 호출 없음 → 멈춤 조건 해당 없음.** 다만 정적 검색 결과이므로, 교체 직후 원본 폴더에서 전체 시험 1회와 다음 자동 코어 결과 확인(지시문 4절 4)을 그대로 둔다.

### 1-3. R4 설계 대 코드 현실

충돌 없음(멈출 사유 없음). 구현할 때 아래 4가지를 이렇게 맞춘다.

| # | 지시문 | 코드 현실 | 구현 방법 |
|---|---|---|---|
| a | 신원 블록 불변 | `build_combined_activation_manifest`(integrated_authority_snapshot.py:357-423)는 신원 블록을 artifact에서 다시 만든다. 현재 운영 블록과 같은지 읽기 전용으로 재 봄 → **같음(True)** | 현재 manifest의 active_registry_hash를 넘기고, 만들어진 블록을 현재 블록과 키·값 비교, 다르면 `IDENTITY_BLOCK_CHANGED`로 거부 |
| b | 같은 cohort 거부 | build 함수가 이미 `cohort_id == previous_cohort_id`면 INVALID_INPUT(:373) | 스크립트에서 먼저 `SAME_COHORT`로 거부하고, previous_cohort_id에 현재 cohort를 넘겨 라이브러리 검사도 그대로 |
| c | expected sha 선확인 + T8 재실행은 `PRODUCTION_MANIFEST_STALE` | 라이브러리 `_verify_expected_production_target`(:506-524)도 같은 코드 | 스크립트 선확인도 **같은 사유 코드 `PRODUCTION_MANIFEST_STALE`**을 쓴다(T8 기대값과 일치) |
| d | 새 달력은 스테이징 파일을 load해서 읽음 | `write_staged_production_combined_activation_candidate`(:472-503)는 파일을 먼저 쓰고 검증한다 → coverage·2026 비교는 스테이징을 쓴 뒤에만 가능 | 비교가 실패하면 그 스테이징 파일을 지우고 사유 코드로 끝낸다(운영 manifest는 손대지 않음). 스테이징 경로는 git 무시 폴더 |

그 밖 확인:
- 스테이징 경로 `workspace/outputs/activation/cal-2027/`: `validate_shadow_output_path`(kiwoom_adapter_io.py:13-26)는 workspace/outputs 아래만 허용 → 통과. .gitignore:17 무시 확인.
- 운영 교체 파일은 `atomic_write_json`(재직렬화) 바이트가 된다 → 백업은 R4대로 원시 바이트 복사(C12). 
- 스키마: activation_reason·cohort_id는 minLength 1만, additionalProperties false → 4절 예시 문구 사용 가능.
- `activate_integrated_authority_production.py`는 첫 전환 전용(expected_current_sha256=None, :99)임을 원문으로 재확인 → ADD 판단 유지.

## 2. 2~5단계 결과 (사장실 스레드 "진행" 2026-12-15 00:31 KST 뒤)

### 2-1. 바꾼 파일 (모두 새 파일, 기존 파일 수정 0, 커밋 없음)

`git status --short --untracked-files=all` 출력 그대로:

```
?? docs/claude/cal-2027-builder-report.md
?? manage-us-stock-strategy/scripts/renew_integrated_session_calendar.py
?? manage-us-stock-strategy/tests/fixtures/k3/integrated_identity_session_activation.cal2027-before.json
?? manage-us-stock-strategy/tests/test_cal_2027_renewal.py
?? workspace/calendar-authority/artifacts/9ae0810f4f7cac7be4afbd93fe69d3a77474cb1f721252e32b75122547c3f0c2/us-equities-core-session-v2.calendar.json
?? workspace/calendar-authority/reviewed-inputs/us-equities-core-session-2026-2027-as-of-20261213.reviewed.json
?? workspace/calendar-authority/source-bundles/641b9a92ea9d212d195e847d5b97459d03b780d45aafaa587bbf3112c52be35e/us-equities-core-session-v2.sources.json
```

`git diff --stat`(추적 파일 변경): 빈 출력. `git diff --stat 5601403 -- workspace/policies`: 빈 출력. 운영 manifest(worktree·원본 폴더) sha256 그대로 `c5ee680d…`.

| 파일 | sha256 | 비고 |
|---|---|---|
| reviewed packet | 876efb2d…5158 (CRLF 사본) | 손으로 만든 검토 패킷(스크래치 도우미로 2026 패킷 날짜를 그대로 옮기고 2027 추가) |
| source bundle | **641b9a92ea9d212d195e847d5b97459d03b780d45aafaa587bbf3112c52be35e** | 생성기 산출 그대로 |
| 달력 artifact | **9ae0810f4f7cac7be4afbd93fe69d3a77474cb1f721252e32b75122547c3f0c2** | 생성기 산출 그대로, 71,508 바이트 |
| renew_integrated_session_calendar.py | a107759f…e221 | ASCII·CRLF, 299줄 |
| test_cal_2027_renewal.py | 6ecc6bbf…73f5 | ASCII·CRLF, 시험 20개 |
| fixtures/k3/…cal2027-before.json | c5ee680d… | 지금 운영 manifest 원시 바이트 사본. 시험이 운영 파일 대신 이것을 읽어, 교체 뒤에도 시험이 깨지지 않게 함(9/22 선례 회피) |

### 2-2. 패킷 (R2)

- packet_identity `US_EQUITIES_CORE_SESSION_2026_THROUGH_20271231_V1`, coverage 2026-01-01~2027-12-31, calendar_version `2026-12-13.1`, authority_as_of `2026-12-13T21:29:59-05:00`, generated_at `2026-12-14T10:34:25-05:00`.
- 원문 3개(가족마다 1개, nasdaqtrader 제외): NYSE `https://www.nyse.com/trade/hours-calendars`(effective 2026-01-01~**2028-12-31** — 페이지가 2028까지 보여 줌), Nasdaq `https://www.nasdaq.com/market-activity/stock-market-holiday-schedule`(~2027-12-31), Cboe `https://www.cboe.com/about/hours/`(~2027-12-31). retrieved_date 모두 2026-12-13, NOT_CAPTURED, content_sha256 null.
- 2026 휴장·조기 폐장: 옛 패킷 `…2026-full-year-as-of-20260903.reviewed.json` 각 가족 표를 날짜·라벨 그대로 복사.
- 2027: 휴장 10일 + 조기 폐장 2027-11-26 core_close 13:00:00(세 가족 모두). **Cboe 표는 시각 없이 'Thanksgiving Early Close'만 있어 13:00은 NYSE 각주 6·Nasdaq '1:00 p.m. ET'에서 옮겼다**(2026 패킷과 같은 방식, 넣지 않으면 CALENDAR_CONFLICT).
- dry-run: `status DRY_VALIDATED`, `ready_for_activation false`, sessions 502, closures 20, claims 1566. 실제 실행: `MATERIALIZED_INACTIVE_CANDIDATE`, `activation_unchanged true`, 두 파일 CREATED.

### 2-3. 갱신 스크립트 (R4)

- 인자: `--trusted-root`(기본 ROOT), `--session-calendar-artifact-sha256`, `--cohort-id`, `--activated-at`, `--activation-reason`, `--expected-current-manifest-sha256`(필수), `--stage-output`(필수, 기본값 없음 — 4절 줄이 항상 줌), `--apply-production-cutover`. 신원 해시 인자 없음.
- 순서: 입력 형식 → activated_at(미래·10분 초과 거부) → 현재 manifest 원시 sha = expected(아니면 `PRODUCTION_MANIFEST_STALE`) → 현재 운영 권한 로딩 → 같은 cohort 거부 → 기존 `build_combined_activation_manifest`(신원 해시는 현재 manifest에서) → 신원 블록 키·값 비교(`IDENTITY_BLOCK_CHANGED`) → 기존 `write_staged_production_combined_activation_candidate` → 스테이징을 `load_integrated_authority_snapshot`으로 읽어 coverage·옛 구간 비교(`COVERAGE_START_NOT_COVERED` / `COVERAGE_END_NOT_EXTENDED` / `OLD_COVERAGE_SESSIONS_CHANGED` / `OLD_COVERAGE_CLOSURES_CHANGED`) — 실패하면 **스테이징 파일이 git 무시 폴더 `workspace/outputs/activation/` 안일 때만 지우고** 사유 코드를 출력.
- `--apply-production-cutover`일 때만: 스테이징 폴더에 `previous-manifest.json`을 원시 바이트로 배타 생성(이미 있으면 sha = expected일 때만 두고 진행, 아니면 `BACKUP_MISMATCH`) → 기존 `write_production_combined_activation_manifest(expected_current_sha256=…)` → 스테이징 해시와 같은지 확인. 자동 되돌리기 없음.
- 출력에 `order_authority false`, `execution_quantity null`, `automatic_order false`, `broker_submission "disabled"`, `automatic_rollback false`(성공·실패 모두). 로더·검증 규칙 새로 만들거나 완화한 곳 없음(라이브러리 함수만 부름).
- **worktree 실제 root로 스테이징만 1회 실행**(교체 없음): PASS, 스테이징 sha256 `c6dc2b41…2fc2`, 신원 4664e82b… 그대로, 옛 달력 2421eeb7… → 새 9ae0810f…, 운영 manifest 그대로 c5ee680d…. `--apply-production-cutover`는 실제 root에서 한 번도 실행하지 않음(시험의 임시 root만).

### 2-4. 시험

- 고치기 전: test_cal_2027_renewal.py 20개 중 실패 16 · 오류 4(20개 모두 실패).
- 고친 뒤 대상 시험(각각 `python -m unittest discover -s manage-us-stock-strategy/tests -p <파일>`): test_cal_2027_renewal OK(20) · test_integrated_authority_snapshot OK · test_k3_session_calendar_coverage_recovery OK · test_s7_calendar_binding OK · test_run_portfolio_exposure_review OK · test_regular_session_close_history OK · test_language_contract OK(ASCII 규칙). validate_schema_contracts.py errors [].
- T1 재현성(패킷 → 같은 artifact 해시)·스키마·로더 / T2 2026 구간 = 2421eeb7 / T3 2027 세션 251·휴장 10·조기 폐장 1·7/2·12/23·12/31 REGULAR / T4 스테이징·신원 불변·2027-01-04 REGULAR / T5 거부 9가지(coverage 끝·시작, 2026 세션·조기 폐장 변경, 같은 cohort, 미래·11분 전 activated_at, expected 불일치·형식 오류, 신원 블록 변조) / T6 교체 없으면 바이트 불변 / T7 신원 인자 없음 / T8 교체 성공·같은 줄 재실행 `PRODUCTION_MANIFEST_STALE`·백업 불변·중간 실패 뒤 재실행 성공·남의 백업 거부 / T9 2027-01-01 20:00 ET → 2026-12-31, 2027-01-05 09:00 ET → 2027-01-04.
- 전체 시험(test-runner 1회, 결과를 Builder가 diff로 재확인): 5025개 실행(기준선 5005 + 새 20) · 실패 6 · 오류 70 · 건너뜀 3. 실패 ID 76개가 기준선 목록과 완전히 같음 → **새 실패 0**, 기준선 실패 중 새로 통과한 것 0. 목록: workspace/outputs/activation/cal-2027/after-failures.txt(git 무시). 기존 시험 단언은 바꾸지 않음.

### 2-5. 4절 활성화 줄에 넣을 값

- 새 artifact sha256: `9ae0810f4f7cac7be4afbd93fe69d3a77474cb1f721252e32b75122547c3f0c2`
- 제안 cohort id: `identity-session-cal2027-<적용일 YYYYMMDD>-v1`(worktree 스테이징 확인에는 `identity-session-cal2027-20261214-v1` 사용)
- expected: `c5ee680d47dc04228dc6cb94603650df78dcc02d6bb4a454dcf685d021404e3a` · stage-output `workspace/outputs/activation/cal-2027/manifest.json` · 백업은 같은 폴더 `previous-manifest.json`

### 2-6. 남은 문제

1. **교체 전에 만든 수동 증거를 다시 묶는 경로는 교체 뒤 거부된다 — 교체 뒤 다시 만들면 됨**: portfolio_decision_dashboard.py:345-351, run_manual_portfolio_analysis.py:1031-1035·1275-1282, scheduled_input_gate.py:115, render_beginner_portfolio_report.py:167-175.
2. 자동 코어가 실행 중일 때 교체하면 그 회차만 TEMPORAL_VIOLATION으로 멈춘다(fail-closed) → 지시문 4절 3대로 예약이 없는 시간에 적용.
3. 사장 PowerShell 줄의 `--activated-at ((Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ'))`는 회사PC Windows PowerShell 5.1에서 `2026-12-14T15:36:51Z`를 낸다(Builder 확인, 2026-12-15 00:36 KST) → 스크립트가 받는 형식. 10분 넘게 지나면 거부되므로 스테이징·교체는 각 줄을 새로 친다.
4. (기존 동작, 이번 변경 아님) source-bundles 폴더는 .gitattributes에 `-text`가 없어 CRLF 체크아웃에서 원시 해시가 주소와 달라진다(기존 2bc12127도 체크아웃 사본 원시 sha가 df33bf94…). 이 묶음을 해시로 다시 읽는 실행 코드는 없음(검색 0건). artifacts는 `-text`라 무관. 바꾸려면 .gitattributes(보호 경로) 별도 작업.
5. 9/22 교체에 쓴 도구: 저장소 기록 없음(확인 필요, 결론에 영향 없음).
6. 2028 달력 갱신 알림 없음(지시문 6절 ⑥ 끊김, 관제판 cal-2028 추가로 메우기로 되어 있음).

## 3. 다음

Judge(별도 세션, 파일 수정 금지) → PASS면 사장실 스레드 지시로 허용 파일만 커밋(push 없음) → 병합 사장 PowerShell → 4절 활성화. 커밋하지 않았다.
