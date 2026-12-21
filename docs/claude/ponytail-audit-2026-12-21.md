---
id: ponytail-audit-2026-12-21
type: report
status: current
as_of: 2026-12-21
summary: "관제판 f-ponytail-audit — 저장소 군살 점검 1회(보고만, 파일 수정 없음). 자동 운영 어디에서도 불리지 않는 스크립트 104개(약 2.2만 줄) 중 지울 후보 약 1.66만 줄, 중복 도우미 3종. 기본 처분 NO_CHANGE, 재설계 T4 착수 때 입력."
consumers: "재설계 T4(관제판 redesign-t4) 착수 세션 · 사장실 코디네이터"
authority: "order_authority=false · quantity_authority=none · 보고만. 이 문서는 어떤 삭제도 승인하지 않는다"
---

# 저장소 군살 점검 (f-ponytail-audit) — 2026-12-21

부딪히는 결정(지침 3절): **test-audit-1210**(하지 않음: 시험 삭제·시험 수 검사 완화 — 범위는 test_gemini_worker.py) · 개발 파이프라인의 시험 감소 차단(tools/dev_pipeline/devpipe.py 722·729행 `TEST_FILE_DELETED`·`TEST_DEFS_DECREASED`) · **llm-wiki-1202**(파일 이동·archive 없음 — 이 보고는 이동을 제안하지 않음). 아래 후보를 지우려면 딸린 시험도 고쳐야 하므로 일반 개발 큐로는 못 지운다. 권한 경로 7개는 K3 수동 경로다.

기본 처분(사전 등록): **NO_CHANGE** — 지금은 아무것도 지우지 않는다. 이 목록은 재설계 T4(옛 경로 은퇴·정리) 착수 때 입력으로 쓰고, 항목별 채택/기각은 그때 사장 승인으로 정한다(관제판 f-ponytail-audit doneWhen).

## 1. 방법

- 점검 지침: 공식 저장소 DietrichGebert/ponytail @ e15862b `skills/ponytail-audit/SKILL.md`(raw.githubusercontent.com에서 읽기만, 1,979바이트). 플러그인·훅 설치 안 함(future-tools-roadmap-2026-10-05.md 85행대로). 태그 delete·stdlib·native·reuse·yagni·shrink, 보고만.
- 대상: 저장소 HEAD b98e6bc(codex/master-recovery-expansion), 추적 파일 3,302개 중 manage-us-stock-strategy/scripts 바로 아래 .py 205개(83,194줄).
- "살아 있음" 판정: (1) 시작점 = 스크립트 폴더 밖의 코드·설정 파일(.py·.ps1·.cmd·.xml, docs/claude/scheduled-prompts/, .claude/, workspace/policies/, SKILL.md)과 scripts/*.ps1이 이름으로 부르는 모듈 (2) 거기서 이름으로 닿는 모듈을 따라감. 시험 파일은 시작점에서 뺌. 닿지 않으면 "안 불림".
- 확인한 실행 입구: 회사PC Windows 작업 스케줄러 전체(2026-12-21 KST 읽기 조회) — InvestmentV2-* 11개 + GuardedPortfolio-SEC-Shadow-v0.1 모두 저장소 안 .ps1/.py를 부르고, 위 시작점에 들어 있음. Cowork 예약 백업(/mnt/project-files/board-ledger-1201/backup-1206/sch-*.json)에 나오는 .py는 check.py·score_decision_journal.py·oracle.py·ceo.py뿐(후보와 겹치지 않음).
- 한계(결론을 바꿀 조건): 이름 문자열 기준이라 과하게 "살아 있음"으로 잡을 수는 있어도 놓치지는 않는다. 단 사람이 문서를 보고 손으로 돌리는 CLI는 코드에서 안 보이므로, references/*.md·docs/claude/*.md가 부르는 것은 따로 표시했다(2절 '남김'). 삭제 전에는 SKILL 지침대로 전체 트리(시험·고정 자료·문자열 참조 포함) grep을 항목마다 다시 한다.

## 2. 지울 후보 (큰 것부터)

`<N>. <태그> <자를 것>. <대체>. [경로]` — 경로는 모두 manage-us-stock-strategy/scripts/. 줄 수는 HEAD 기준, '마지막 커밋'은 2026-08-01 이후 git log.

1. delete 보유 연구·기준선 그림자(NBIS·MVLL 활성화 포함) CLI 23개, 3,425줄. 대체 없음 — 8월 그림자 시범용, 마지막 커밋 08-13~08-14, docs 언급 09-30 이후 없음. [build_nbis_v3_shadow_activation.py, build_nbis_v4_shadow_successor.py, activate_nbis_v4_shadow.py, judge_nbis_v4_preactivation.py, build_mvll_v2_shadow_activation.py, activate_mvll_v3_shadow.py, build_mvll_canonical_volume_lineage.py, complete_holding_event_coverage.py, point_in_time_context.py, audit_holding_baseline_observations.py, compile_candidate_holding_baseline_shadow.py, build_holding_research_baseline.py, record_holding_baseline_shadow_observation.py, compile_holding_research_context.py, activate_holding_baseline_shadow.py, activate_holding_research_baseline.py, build_holding_research_overlay.py, link_holding_baseline_event_bundle.py, evaluate_holding_research_freshness.py, validate_holding_research_baseline.py, validate_issuer_valuation_snapshot.py, build_mrvl_valuation_snapshot.py, build_nbis_valuation_snapshot.py] — 2차: 이걸 지운 뒤 holding_research.py·holding_baseline_operationalization.py 본체의 남는 사용처(shadow_acceptance.py·workspace/policies/shadow_acceptance_policy.json) 확인 필요.
2. delete 옛 v2.x 수동 운용 도구 12개, 3,533줄. 대체 = 자동 코어(auto_core*.py, 재설계 T1·T2). [run_portfolio_strategy_orchestrator.py, run_preopen_portfolio_refresh.py, run_tactical_opportunity_radar.py, screen_tactical_candidates.py, build_capital_redeployment_plan.py, build_candidate_discovery_proposal.py, validate_new_buy_strategy_draft.py, render_beginner_portfolio_report.py, render_holding_cards.py, run_llm_decision_stability.py, check_decision_stability.py, resolve_leveraged_quote.py] — 이 중 5개(run_tactical_opportunity_radar·screen_tactical_candidates·build_capital_redeployment_plan·build_candidate_discovery_proposal·validate_new_buy_strategy_draft)는 권한 경로(tools/dev_pipeline/authority-paths.txt 40·47·55·56·60행) → K3 수동 경로.
3. delete 전략 진화·재배분 그림자·이벤트 해석 묶음 11개, 3,042줄. 대체 없음 — 마지막 커밋 08-15~08-26. [strategy_evolution.py, build_strategy_evolution_state.py, judge_strategy_evolution.py, judge_strategy_evolution_hardening.py, judge_continuous_improvement_sidecar.py, ingest_manual_learning_run.py, portfolio_reallocation_shadow.py, judge_portfolio_reallocation_shadow.py, build_manual_degraded_event_replay.py, event_resolution_engine.py, judge_event_resolution_integration.py] — schemas/strategy-evolution-report.schema.json도 함께. continuous_improvement_sidecar.py 본체는 run_manual_portfolio_analysis.py가 import하므로 남김.
4. delete 키움 수용 후보(수용 핀은 T1에서 RETIRED, CLAUDE.md 'Kiwoom acceptance pin' 줄)·후보 발굴 리플레이 9개, 2,594줄. 대체 = 코어 실행마다 커밋 SHA·dirty 경로 기록(T1). [validate_kiwoom_session_aware_acceptance_candidate.py, materialize_kiwoom_session_aware_acceptance_candidate.py, validate_kiwoom_session_aware_acceptance.py, run_kiwoom_candidate_primary_replay.py, run_kiwoom_replay_fault_injection.py, kiwoom_candidate_discovery_bridge.py, run_kiwoom_candidate_discovery.py, compare_kiwoom_yfinance.py, build_yfinance_replay_evidence.py]
5. delete 시험 전용 스케줄러 모의 2개, 1,122줄. 대체 없음 — 마지막 커밋 08-28, 운영 코드가 안 부름. [test_only_scheduler_control_plane.py, test_only_runtime_preflight.py]
6. delete 기타 작은 검증·스냅샷 CLI 26개, 2,196줄. 대체 없음 — 대부분 08-11~08-15 이후 손 안 댐. [build_holding_strategy_review.py, verify_market_session.py, runtime_contract_suite.py, web_route_acceptance.py, provider_limitation_audit.py, broker_visibility_audit.py, run_broker_visibility_audit.py, evaluate_broker_snapshot_request.py, validate_source_capabilities.py, build_premarket_snapshot.py, validate_premarket_snapshot.py, build_event_snapshot.py, dual_phase_event_pipeline.py, build_post_market_baseline.py, point_in_time_guard.py, audit_hard_risk_policy.py, validate_independent_close_snapshot.py, audit_independent_close_provider.py, validate_broker_snapshot_extraction.py, build_broker_reconciliation_proposal.py, ingest_broker_snapshot.py, validate_reflection.py, validate_canonical_market_record.py, resolve_completed_close.py, validate_web_route_registry.py, validate_web_close_evidence.py]
7. delete 통합 권한 1회성 활성화·옛 그림자 이주 도구 7개, 644줄. 대체 없음 — 활성화는 2026-09-29에 끝남. [activate_integrated_authority_production.py, validate_integrated_authority_production.py, materialize_integrated_authority_activation.py, run_integrated_shadow_pipeline.py, migrate_integrated_shadow_cohort.py, migrate_v2_5_shadow_runtime.py, record_integrated_shadow_attempt.py]
8. reuse 원자적 JSON 쓰기를 20개 파일이 각자 정의(`_atomic_write`·`atomic_write_json` 등). 대체 = kiwoom_adapter_io.py 29행 `atomic_write_json` 하나. [apply_user_confirmed_broker_snapshot.py:103, automation_delivery.py:85, continuous_improvement_sidecar.py:63, holding_research.py:130, portfolio_review_journal.py:490 외 15곳] — 줄바꿈(CRLF)·newline 인자가 다른 판이 있고 일부는 코어 보호 파일이라 하나씩 같은 동작 시험과 함께.
9. reuse JSON 읽기 도우미를 16개 파일이 각자 정의(`read_json`/`load_json`). 대체 = validation_common.py 24행 `load_json`.
10. reuse 파일 sha256 함수가 scripts 쪽 9곳에 따로 있음(gemini_d2_common.py:183, gemini_worker.py:2402, save_daily_pipeline.py:89 등). 대체 = 한 곳(gemini_d2_common.sha256_file 또는 hashlib.file_digest — Python 3.11+ stdlib). docs/claude 고정 시험 스크립트 13곳의 sha256 함수는 재현 고정용이라 **의도적, 대상 아님**.

net: −16,556 lines(1~7번 스크립트만, 딸린 시험 수정 별도), −0 deps possible. 8~10번 줄 수 감소는 확인 필요(파일마다 5~15줄 추정).

## 3. 안 불리지만 남김 (지우지 말 것)

| 파일 | 줄 | 이유 |
|---|---|---|
| renew_integrated_session_calendar.py · materialize_session_calendar_artifact.py | 300 · 545 | 해마다 달력 갱신 때 손으로 돌림(cal-2027-builder-prompt.md). 다음 cal-2028 |
| materialize_instrument_identity_artifact.py | 999 | 종목 정체성 산출물 재생성용 — 새 종목 등록 때 필요한지 **확인 필요**(마지막 커밋 09-29) |
| gemini_room_pack.py | 354 | Gemini 작업방 넣기, 사장 손 1줄 단계(groom-up-report.md). 12/14 커밋 |
| future_order_shadow.py | 115 | 주문 2단계 안건의 '보내지 않는 관문'(order-stage2-agenda-2026-11-17.md 1절), 권한 경로 30행 |
| validate_research_packet.py · build_holding_fact_pack.py · portfolio_status.py · build_run_manifest.py · build_independent_close_snapshot.py · provider_preflight.py · run_evaluation.py · validate_event_snapshot.py · verify_kiwoom_spec_mcp.py | 2,727 | references/*.md 절차가 부름 — 그 절차 문서가 아직 쓰이는지 T4에서 함께 판단(validate_research_packet은 권한 경로 49행) |

## 4. 이번 범위 밖으로 넘긴 것

- gemini_worker.py 7,926줄 한 파일: 나누기는 이미 12/23 15:30 KST 확인 예약으로 잡힘(시범 판정 뒤, build-scale-1210). 새 항목 아님.
- docs/claude 안 .py 162개(고정 시험·점검 스크립트): 옮기기는 닫힌 질문(obs-tidy B·llm-wiki-1202), 해시로 묶인 것이 많아 대상 아님.
- 정확성·보안·성능은 ponytail 지침상 범위 밖.

## 5. 연결표 (analysis-linkage-map 1절 8번)

| 칸 | 내용 | 상태 |
|---|---|---|
| 자료 | 이 문서 | 연결 |
| 읽는 점검 | 재설계 T4 착수 세션(관제판 redesign-t4 next ⑤ '입력: f-ponytail-audit 군살 목록') | 연결 |
| 바뀌는 행동 | T4에서 항목별 삭제 제안 → 사장 승인 → 개발 큐(시험 동반) 또는 K3 수동 경로 | 끊김 — T4가 waiting(재개 조건 T2·T3 뒤 충족, 착수 미정). 메울 승인: T4 착수 결정 |
| 끊김 알림 | 관제판 f-ponytail-audit을 T4 뒤로 묶어 둠(resume.after redesign-t4) | 연결 |
