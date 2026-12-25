# buy-joint 만들기 보고 — 하루 매수 주문표 1장, 나머지는 다음 거래일 (2026-12-24)

결론: 지시문 3절 A·B·C를 구현했다. 새 실패는 0개이고, 원래 있던 실패·오류 77개는 이름까지 같다. 병합·push는 하지 않았다. 대조 검토(Judge)는 아직이다.

```
앞 거래일 결정: 매수 여러 장이 열림
   ↓ 종가 허용 범위 확인 뒤, 근거가 센 순서로 1장만 남김
나머지 = 막힌 줄 ONE_BUY_PER_DAY
   ↓ 다음 거래일 07:45 코어가 다시 열어 봄(남은 현금으로 다시 계산)
08:40 대조가 같은 규칙을 스스로 계산해 맞춰 봄
   ↓ 매수가 2장이면 입력 안내를 닫음
```

권한 표지 4종 줄 변경 없음.

## (a) 기준과 바뀐 파일

- 기준 커밋: `2cdd545fb91f4573a70bb8b4c1589974644ae3c0`, 브랜치 `worktree-buy-joint`
- 승인 기록: active-decisions.md `buy-joint-start-1224`(사장 카드 '고친 안으로 착수', 2026-12-24 12:42:28 KST, 만들기와 따로 확인까지. 병합·push 아님)

`git diff --stat`(커밋 직전, 이 보고서 빼고 새 파일 포함):

```
 docs/claude/t2rc-check-run.ps1                     |   2 +-
 docs/claude/t2rc-oracle.py                         |  71 ++-
 .../references/auto-core-decision.md               |  11 +-
 .../scripts/auto_core_decide.py                    |  19 +-
 .../scripts/auto_core_tickets.py                   |  45 +-
 .../tests/test_auto_core_enter_window.py           |   4 +-
 .../tests/test_auto_core_hold_range.py             |   3 +-
 .../tests/test_auto_core_one_buy.py                | 636 +++++++++++++++++++++
 .../tests/test_auto_core_replay.py                 |   2 +-
 .../tests/test_auto_core_risk1r.py                 |   4 +-
 .../tests/test_auto_core_t2rc_corefix.py           |   2 +-
 .../tests/test_auto_core_tickets.py                |   6 +-
 manage-us-stock-strategy/tests/test_policy_a.py    |   9 +-
 .../tests/test_t2rc_one_buy.py                     | 356 ++++++++++++
 14 files changed, 1141 insertions(+), 29 deletions(-)
```

읽은 문서 sha256(본 저장소의 커밋 안 된 문서, 지시서에 적힌 값과 같음):

```
fdc204d535f6aa0ffc4c78aba4f05e5a815f0016e1ae4acaa71f0109ff7f02f5  docs/claude/buy-joint-builder-prompt.md
0bf9fa76384c29d69edd59732e81147c361b6b4bb5d9e7836ba4325deb273b0c  docs/claude/buy-joint-proposal-2026-12-24.md
21104212759b1fabef7ac6cce31aae5e7cb4af19abef3afbc386d821b6386222  docs/claude/buy-joint/proto-v4.patch.txt
22129b6c1e34712f997e6fe3d3cfbca827435ebc3e99833b52302db7c71cbf7b  docs/claude/buy-joint/scenarios.py
```

## (b) 시험 앞뒤

명령은 `python -m unittest discover -s manage-us-stock-strategy/tests -p "<패턴>"` 그대로다. 앞은 하나씩, 뒤는 같은 명령을 여섯 개씩 함께 돌렸다. '마지막'은 일부러 깨기까지 끝난 뒤 목록을 한 번 더 돌린 것이다.

| 패턴 | 앞(고치기 전) | 뒤 | 마지막 |
|---|---|---|---|
| `test_auto_core*` | 720개 · FAILED (failures=1, skipped=1) | 743개 · FAILED (failures=1, skipped=1) | 743개 · FAILED (failures=1, skipped=1) |
| `test_t2rc*` | 23개 · OK | 38개 · OK | 39개 · OK |
| `test_growth_engine*` | 101개 · OK (skipped=1) | 101개 · OK (skipped=1) | 101개 · OK (skipped=1) |
| `test_policy_a*` | 19개 · OK | 19개 · OK | 19개 · OK |
| `test_portfolio_exposure*` | 154개 · OK | 154개 · OK | 154개 · OK |
| `test_*registration*` | 23개 · OK | 23개 · OK | 23개 · OK |
| `test_score*` | 76개 · OK | 76개 · OK | 76개 · OK |
| `test_reconcile*` | 57개 · OK | 57개 · OK | 57개 · OK |
| `test_ic_core*` | 38개 · OK | 38개 · OK | 38개 · OK |
| validate_schema_contracts.py | rc=0 | rc=0 | rc=0 |
| 그 밖의 시험 파일(하나씩) | 135개 파일, 3625개 | 135개 파일, 3625개 | 다시 돌리지 않음 |

- 실패·오류: 앞 77개, 뒤 77개. 새로 생긴 이름 0개, 없어진 이름 0개. 앞의 수는 engine-3x-report.md 3절의 77개와 같다.
- 건너뛴 시험: `test_gemini_worker.py`는 지시문 6절대로 뺐다(바뀐 파일을 부르지 않고 오래 걸림). 표 안의 `skipped`는 앞에서도 같은 수로 건너뛰던 것이다.

<details><summary>앞뒤가 같은 실패·오류 이름 전체</summary>

```
ERROR: setUpClass (test_holding_baseline_observation_audit.HoldingBaselineObservationAuditTests)
ERROR: setUpClass (test_mvll_canonical_volume_lineage.MvllCanonicalVolumeLineageTests)
ERROR: setUpClass (test_provider_limitation_audit.ProviderLimitationAuditTests)
ERROR: setUpClass (test_v2_6_3_free_web_new_buy.V263FreeWebNewBuyTests)
ERROR: test_03_broker_system_divergence_is_ephemeral_and_canonical_unchanged (test_manual_portfolio_analysis.ManualPortfolioAnalysisTest.test_03_broker_system_divergence_is_ephemeral_and_canonical_unchanged)
ERROR: test_05_materialized_candidate_passes_binding_validator (test_materialize_kiwoom_session_aware_acceptance_candidate.KiwoomAcceptanceCandidateMaterializationTest.test_05_materialized_candidate_passes_binding_validator)
ERROR: test_05_protected_state_hashes_are_unchanged (test_manual_portfolio_analysis.ManualPortfolioAnalysisTest.test_05_protected_state_hashes_are_unchanged)
ERROR: test_act_01_atomic_per_ticker (test_v2_6_12_holding_valuation_shadow.ActivationObservationTests.test_act_01_atomic_per_ticker)
ERROR: test_act_02_wrong_prior_hash_rejected (test_v2_6_12_holding_valuation_shadow.ActivationObservationTests.test_act_02_wrong_prior_hash_rejected)
ERROR: test_act_03_old_baseline_remains (test_v2_6_12_holding_valuation_shadow.ActivationObservationTests.test_act_03_old_baseline_remains)
ERROR: test_act_04_soxl_independent (test_v2_6_12_holding_valuation_shadow.ActivationObservationTests.test_act_04_soxl_independent)
ERROR: test_act_05_nbis_incomplete_candidate_only (test_v2_6_12_holding_valuation_shadow.ActivationObservationTests.test_act_05_nbis_incomplete_candidate_only)
ERROR: test_act_06_mvll_block_survives (test_v2_6_12_holding_valuation_shadow.ActivationObservationTests.test_act_06_mvll_block_survives)
ERROR: test_act_07_baseline_path_traversal_rejected (test_v2_6_12_holding_valuation_shadow.ActivationObservationTests.test_act_07_baseline_path_traversal_rejected)
ERROR: test_act_08_baseline_path_is_portable_and_relative (test_v2_6_12_holding_valuation_shadow.ActivationObservationTests.test_act_08_baseline_path_is_portable_and_relative)
ERROR: test_auto_10_portfolio_hash_remains_unchanged (test_v2_6_8_finalized_postmarket_automation.V268FinalizedPostMarketAutomationTests.test_auto_10_portfolio_hash_remains_unchanged)
ERROR: test_build_report_does_not_change_portfolio_or_operational_progress (test_continuous_improvement_sidecar.ContinuousImprovementSidecarTests.test_build_report_does_not_change_portfolio_or_operational_progress)
ERROR: test_cli_writes_valid_report_runtime_and_manifest (test_v2_4_preopen_refresh.V24PreopenRefreshTests.test_cli_writes_valid_report_runtime_and_manifest)
ERROR: test_comp_01_incomplete_cannot_hold (test_v2_6_12_holding_valuation_shadow.CompileTests.test_comp_01_incomplete_cannot_hold)
ERROR: test_comp_02_unverified_cannot_add (test_v2_6_12_holding_valuation_shadow.CompileTests.test_comp_02_unverified_cannot_add)
ERROR: test_comp_03_technical_from_overlay (test_v2_6_12_holding_valuation_shadow.CompileTests.test_comp_03_technical_from_overlay)
ERROR: test_comp_04_portfolio_fit_from_overlay (test_v2_6_12_holding_valuation_shadow.CompileTests.test_comp_04_portfolio_fit_from_overlay)
ERROR: test_comp_05_hard_risk_priority (test_v2_6_12_holding_valuation_shadow.CompileTests.test_comp_05_hard_risk_priority)
ERROR: test_comp_06_raw_llm_signal_rejected (test_v2_6_12_holding_valuation_shadow.CompileTests.test_comp_06_raw_llm_signal_rejected)
ERROR: test_comp_07_live_strategy_preserved (test_v2_6_12_holding_valuation_shadow.CompileTests.test_comp_07_live_strategy_preserved)
ERROR: test_comp_08_no_notification_runtime_input (test_v2_6_12_holding_valuation_shadow.CompileTests.test_comp_08_no_notification_runtime_input)
ERROR: test_comp_09_stateless_ticker_isolation (test_v2_6_12_holding_valuation_shadow.CompileTests.test_comp_09_stateless_ticker_isolation)
ERROR: test_comp_10_quantity_null (test_v2_6_12_holding_valuation_shadow.CompileTests.test_comp_10_quantity_null)
ERROR: test_comp_11_order_false (test_v2_6_12_holding_valuation_shadow.CompileTests.test_comp_11_order_false)
ERROR: test_duplicate_scheduled_run_does_not_double_count (test_continuous_improvement_sidecar.ContinuousImprovementSidecarTests.test_duplicate_scheduled_run_does_not_double_count)
ERROR: test_event_10_portfolio_immutable_and_hash_recorded (test_v2_6_9_current_event_risk.CurrentEventRiskTests.test_event_10_portfolio_immutable_and_hash_recorded)
ERROR: test_event_completion_12_portfolio_and_authority_immutable (test_v2_6_13_holding_event_completion.HoldingEventCompletionTests.test_event_completion_12_portfolio_and_authority_immutable)
ERROR: test_hrb_22_portfolio_hash_unchanged (test_v2_6_holding_research_baseline.V26HoldingResearchBaselineTests.test_hrb_22_portfolio_hash_unchanged)
ERROR: test_independent_judge_recomputes_all_required_gates (test_portfolio_reallocation_shadow.PortfolioReallocationShadowTests.test_independent_judge_recomputes_all_required_gates)
ERROR: test_int_10_portfolio_immutable_integrated_pipeline (test_v2_6_integration.V26IntegrationTests.test_int_10_portfolio_immutable_integrated_pipeline)
ERROR: test_inv_01_portfolio_hash_unchanged (test_v2_6_12_holding_valuation_shadow.InvariantTests.test_inv_01_portfolio_hash_unchanged)
ERROR: test_inv_01_to_05_strategy_and_threshold_files_unchanged_by_helpers (test_v2_6_7_session_aware_kiwoom_priority.InvariantAndContractTests.test_inv_01_to_05_strategy_and_threshold_files_unchanged_by_helpers)
ERROR: test_inv_02_strategy_version_unchanged (test_v2_6_12_holding_valuation_shadow.InvariantTests.test_inv_02_strategy_version_unchanged)
ERROR: test_inv_09_no_order_endpoint (test_v2_6_12_holding_valuation_shadow.InvariantTests.test_inv_09_no_order_endpoint)
ERROR: test_inv_10_no_fill_inference (test_v2_6_12_holding_valuation_shadow.InvariantTests.test_inv_10_no_fill_inference)
ERROR: test_link_02_stale_bundle_only_invalidates_link (test_v2_6_12_holding_valuation_shadow.ProductAndLinkTests.test_link_02_stale_bundle_only_invalidates_link)
ERROR: test_link_05_ticker_local_failure (test_v2_6_12_holding_valuation_shadow.ProductAndLinkTests.test_link_05_ticker_local_failure)
ERROR: test_link_06_link_change_does_not_mutate_portfolio (test_v2_6_12_holding_valuation_shadow.ProductAndLinkTests.test_link_06_link_change_does_not_mutate_portfolio)
ERROR: test_live_price_artifact_schema_and_semantics (test_nbis_v4_kiwoom_price_authority.NBISV4KiwoomPriceAuthorityTests.test_live_price_artifact_schema_and_semantics)
ERROR: test_lmt_candidate_classification_is_verified_but_non_actionable (test_portfolio_decision_order_intent.OrderIntentOnlyTests.test_lmt_candidate_classification_is_verified_but_non_actionable)
ERROR: test_manual_cannot_spoof_scheduled_eligibility (test_continuous_improvement_sidecar.ContinuousImprovementSidecarTests.test_manual_cannot_spoof_scheduled_eligibility)
ERROR: test_missing_deployment_provenance_is_unverified (test_continuous_improvement_sidecar.ContinuousImprovementSidecarTests.test_missing_deployment_provenance_is_unverified)
ERROR: test_mvll_04_mrvl_times_two_prohibited (test_v2_6_12_holding_valuation_shadow.IssuerSpecificTests.test_mvll_04_mrvl_times_two_prohibited)
ERROR: test_mvll_07_complete_product_keeps_boundary_block (test_v2_6_12_holding_valuation_shadow.IssuerSpecificTests.test_mvll_07_complete_product_keeps_boundary_block)
ERROR: test_mvll_08_boundary_conflict_exact (test_v2_6_12_holding_valuation_shadow.IssuerSpecificTests.test_mvll_08_boundary_conflict_exact)
ERROR: test_mvll_09_valuation_cannot_bypass_boundary (test_v2_6_12_holding_valuation_shadow.IssuerSpecificTests.test_mvll_09_valuation_cannot_bypass_boundary)
ERROR: test_no_fill_inference_or_auto_apply (test_kiwoom_broker_shadow.KiwoomBrokerShadowTests.test_no_fill_inference_or_auto_apply)
ERROR: test_non_manual_grade_contracts_are_unchanged (test_continuous_improvement_sidecar.ContinuousImprovementSidecarTests.test_non_manual_grade_contracts_are_unchanged)
ERROR: test_pit_08_schema_and_portfolio_immutability (test_v2_6_5_kiwoom_replay_hardening.PointInTimeTests.test_pit_08_schema_and_portfolio_immutability)
ERROR: test_portfolio_state_remains_immutable (test_v2_4_dual_phase.V24DualPhaseTests.test_portfolio_state_remains_immutable)
ERROR: test_portfolio_state_remains_unchanged (test_v2_6_4_kiwoom_adapter.KiwoomAdapterTests.test_portfolio_state_remains_unchanged)
ERROR: test_preopen_scheduled_provenance_never_counts (test_continuous_improvement_sidecar.ContinuousImprovementSidecarTests.test_preopen_scheduled_provenance_never_counts)
ERROR: test_price_evidence_preserves_same_session_kiwoom_conflict (test_nbis_v3_shadow_activation.NbisV3ShadowActivationTests.test_price_evidence_preserves_same_session_kiwoom_conflict)
ERROR: test_quantity_authority_and_portfolio_are_immutable (test_event_resolution_integration.EventResolutionIntegrationTests.test_quantity_authority_and_portfolio_are_immutable)
ERROR: test_quantity_order_and_portfolio_immutability (test_portfolio_reallocation_shadow.PortfolioReallocationShadowTests.test_quantity_order_and_portfolio_immutability)
ERROR: test_schemas_and_portfolio_state_immutability (test_v2_3_portfolio_strategy.V23PortfolioStrategyTests.test_schemas_and_portfolio_state_immutability)
ERROR: test_snapshot_fixture_declares_contract_version (test_validate_research_packet.ResearchPacketHardeningTests.test_snapshot_fixture_declares_contract_version)
ERROR: test_soxl_03_soxx_times_three_prohibited (test_v2_6_12_holding_valuation_shadow.ProductAndLinkTests.test_soxl_03_soxx_times_three_prohibited)
ERROR: test_soxl_05_complete_valid_inputs_compile (test_v2_6_12_holding_valuation_shadow.ProductAndLinkTests.test_soxl_05_complete_valid_inputs_compile)
ERROR: test_soxl_06_activation_does_not_wait_for_other_tickers (test_v2_6_12_holding_valuation_shadow.ProductAndLinkTests.test_soxl_06_activation_does_not_wait_for_other_tickers)
ERROR: test_soxl_07_activation_never_replays_historical_alerts (test_v2_6_12_holding_valuation_shadow.ProductAndLinkTests.test_soxl_07_activation_never_replays_historical_alerts)
ERROR: test_state_revision_is_bound (test_kiwoom_broker_shadow.KiwoomBrokerShadowTests.test_state_revision_is_bound)
ERROR: test_val_10_stale_snapshot_cannot_activate (test_v2_6_12_holding_valuation_shadow.ValuationTests.test_val_10_stale_snapshot_cannot_activate)
ERROR: test_valid_postclose_scheduled_provenance_is_eligible (test_continuous_improvement_sidecar.ContinuousImprovementSidecarTests.test_valid_postclose_scheduled_provenance_is_eligible)
ERROR: test_valuation_uses_kiwoom_and_no_double_count (test_nbis_v4_kiwoom_price_authority.NBISV4KiwoomPriceAuthorityTests.test_valuation_uses_kiwoom_and_no_double_count)
FAIL: test_12_allowed_drift_is_recorded_and_validates (test_materialize_kiwoom_session_aware_acceptance_candidate.SyntheticPredecessorDriftTest.test_12_allowed_drift_is_recorded_and_validates)
FAIL: test_os_diagnostic_d_uses_harmless_launcher (test_test_only_scheduler_control_plane.TestOnlySchedulerControlPlaneTests.test_os_diagnostic_d_uses_harmless_launcher)
FAIL: test_real_historical_grade_b_fixture_is_schema_valid_but_has_no_plan (test_portfolio_decision_dashboard.PortfolioDecisionDashboardTests.test_real_historical_grade_b_fixture_is_schema_valid_but_has_no_plan)
FAIL: test_real_registry_is_schema_valid_and_every_hash_matches (test_auto_core_decide.RegistryTests.test_real_registry_is_schema_valid_and_every_hash_matches) (symbol='SOXL')
FAIL: test_repository_builder_switch_is_off (test_dev_pipeline_api_route.BuilderPickRouteTests.test_repository_builder_switch_is_off)
FAIL: test_repository_switch_is_off (test_dev_pipeline_api_route.PickRouteTests.test_repository_switch_is_off)
FAIL: test_script_source_contract (test_llm_pilot_pdfcmp.PdfcmpTests.test_script_source_contract)
```
</details>

코드를 고치기 전 새 시험의 실패·오류(고치지 않은 코드에서 먼저 돌림). 통과한 것은 c04·c19·c20(시험만 보강, 또는 첫 장이 막히면 원래도 한 장만 남는 자료)과 o09(근거 수가 원래 같음)뿐이다. c04는 (d) ③에서 깨지는 것을 보았다. o07b는 이 뒤에 더한 시험이라 여기에 없다.

```
test_auto_core_one_buy.py (39)
ERROR: test_c01_one_buy_is_left_and_the_others_are_put_off  (symbols=('DELL', 'MU'), hold=True)
ERROR: test_c01_one_buy_is_left_and_the_others_are_put_off  (symbols=('DELL', 'MU'), hold=False)
ERROR: test_c01_one_buy_is_left_and_the_others_are_put_off  (symbols=('DELL', 'MU', 'PWR'), hold=True)
ERROR: test_c01_one_buy_is_left_and_the_others_are_put_off  (symbols=('DELL', 'MU', 'PWR'), hold=False)
ERROR: test_c02_the_stronger_evidence_wins_over_the_code_and_the_amount
ERROR: test_c05_no_buy_or_one_buy_and_every_sell_are_as_before  (name='none', hold=True)
ERROR: test_c05_no_buy_or_one_buy_and_every_sell_are_as_before  (name='none', hold=False)
ERROR: test_c05_no_buy_or_one_buy_and_every_sell_are_as_before  (name='sell', hold=True)
ERROR: test_c05_no_buy_or_one_buy_and_every_sell_are_as_before  (name='sell', hold=False)
ERROR: test_c05_no_buy_or_one_buy_and_every_sell_are_as_before  (name='one', hold=True)
ERROR: test_c05_no_buy_or_one_buy_and_every_sell_are_as_before  (name='one', hold=False)
ERROR: test_c05_no_buy_or_one_buy_and_every_sell_are_as_before
ERROR: test_c17_a_put_off_buy_without_new_evidence_gets_its_s7_target
ERROR: test_c17b_the_trigger_names_new_evidence_first_then_the_s7_add
ERROR: test_c06b_two_buys_of_one_day_would_have_used_the_same_money_twice
ERROR: test_c07_an_index_engine_day_ends_the_wait
ERROR: test_c11b_a_damaged_row_neither_opens_a_buy_nor_stops_the_sells  [no symbol]
ERROR: test_c11b_a_damaged_row_neither_opens_a_buy_nor_stops_the_sells  [a number]
ERROR: test_c11b_a_damaged_row_neither_opens_a_buy_nor_stops_the_sells  [reasons is a text]
ERROR: test_c11b_a_damaged_row_neither_opens_a_buy_nor_stops_the_sells  [a text row]
ERROR: test_c11b_a_damaged_row_neither_opens_a_buy_nor_stops_the_sells  [blocked is not a list]
ERROR: test_c12_a_buy_blocked_for_another_reason_does_not_open
FAIL: test_c01_one_buy_is_left_and_the_others_are_put_off
FAIL: test_c03_weak_kinds_break_a_tie_of_strong_evidence
FAIL: test_c06_the_waiting_buy_comes_the_next_day_on_what_is_left  (filled='1')
FAIL: test_c06_the_waiting_buy_comes_the_next_day_on_what_is_left  (filled='0.5')
FAIL: test_c06_the_waiting_buy_comes_the_next_day_on_what_is_left  (filled='0')
FAIL: test_c08_evidence_that_no_longer_meets_the_basis_does_not_open
FAIL: test_c09_a_closed_recovery_gate_blocks_and_ends_the_wait
FAIL: test_c10_an_older_decision_does_not_open
FAIL: test_c11_a_failed_or_unreadable_decision_does_not_open  (unreadable=False)
FAIL: test_c11_a_failed_or_unreadable_decision_does_not_open  (unreadable=True)
FAIL: test_c13_a_day_without_a_new_session_keeps_the_wait
FAIL: test_c14_a_morning_on_hold_keeps_the_wait  [G1]
FAIL: test_c14_a_morning_on_hold_keeps_the_wait  [G1 and an input document]
FAIL: test_c14_a_morning_on_hold_keeps_the_wait  [G1 and the index engine]
FAIL: test_c15_a_failed_day_without_a_new_session_ends_the_wait
FAIL: test_c16_put_off_again_by_a_third_symbol_waits_once_more
FAIL: test_c18_the_order_line_names_the_waiting_buys_and_no_alert_does
```

```
test_t2rc_one_buy.py (18)
ERROR: test_o02_another_buy_than_the_first_is_a_mismatch
ERROR: test_o03_two_or_three_buys_are_all_wrong_and_close_the_buy_side  (codes=('DELL', 'MU'))
ERROR: test_o03_two_or_three_buys_are_all_wrong_and_close_the_buy_side  (codes=('DELL', 'MU', 'PWR'))
ERROR: test_o03c_two_buys_on_an_index_engine_day_are_wrong_too
ERROR: test_o04_no_buy_where_one_belongs_is_a_leak
ERROR: test_o06_two_buys_written_into_the_decision_are_seen
ERROR: test_o05_two_buys_carried_to_a_day_without_a_session_close_the_buy_side  (one_buy=False)
ERROR: test_o05_two_buys_carried_to_a_day_without_a_session_close_the_buy_side  (one_buy=True)
FAIL: test_o10_the_approved_products_are_the_same
FAIL: test_o01_the_first_buy_matches_and_nothing_is_missing
FAIL: test_o03b_one_buy_keeps_the_earlier_confirmation
FAIL: test_o07_the_waiting_buy_matches_the_next_day
FAIL: test_o12_a_full_3x_cell_leaves_no_index_buy_on_either_side  (held=90)
FAIL: test_o12_a_full_3x_cell_leaves_no_index_buy_on_either_side  (held=105)
FAIL: test_o08_both_sides_open_the_same_waiting_buys
FAIL: test_o11_the_largest_weight_is_the_one_s7_lets_through  (symbol='SOXL')
FAIL: test_o11_the_largest_weight_is_the_one_s7_lets_through  (symbol='TQQQ')
FAIL: test_o13_without_the_cap_section_there_is_no_target
```

## (c) 위치

| 지시문 | 위치 |
|---|---|
| A1 `_one_buy`는 허용 범위 확인 바로 뒤 | auto_core_tickets.py:782 · auto_core_tickets.py:1249 |
| A2 순서 | auto_core_tickets.py:1244 |
| A3 남은 장의 글 | auto_core_tickets.py:1259 |
| A4 다시 열기와 trigger | auto_core_tickets.py:838 · auto_core_tickets.py:843 |
| A5 회사 전체가 멈춘 날 | auto_core_tickets.py:848 |
| A6 `put_off_buys`·손상된 줄 | auto_core_decide.py:125 · auto_core_tickets.py:1266 |
| A7 새 인자 자리 | auto_core_decide.py:880 · auto_core_decide.py:1171 · auto_core_decide.py:1252 · auto_core_decide.py:1356 · 새 세션 없는 날 auto_core_decide.py:1076 |
| A8 재연 | auto_core_replay.py는 고치지 않음((f) 참고) |
| B1 | t2rc-oracle.py:1712 · t2rc-oracle.py:1261 · t2rc-oracle.py:1615 |
| B2 | t2rc-oracle.py:1726 |
| B3 | t2rc-oracle.py:1651 · t2rc-oracle.py:1655 |
| B4 | t2rc-oracle.py:1744 · t2rc-oracle.py:1773 |
| B5 | t2rc-oracle.py:67 |
| B6 | t2rc-oracle.py:1925 · t2rc-oracle.py:1938 |
| B7 | t2rc-check-run.ps1:16 |
| B8 | 고치지 않음((f) 참고) |
| C | auto-core-decision.md:55 · auto-core-decision.md:146 · auto-core-decision.md:180 |

새 시험 `manage-us-stock-strategy/tests/test_auto_core_one_buy.py`:

| 번호 | 행 | 시험 |
|---|---|---|
| c01 | 99 | test_c01_one_buy_is_left_and_the_others_are_put_off |
| c02 | 119 | test_c02_the_stronger_evidence_wins_over_the_code_and_the_amount |
| c03 | 132 | test_c03_weak_kinds_break_a_tie_of_strong_evidence |
| c04 | 141 | test_c04_a_first_ticket_without_a_verified_hold_range_gives_way |
| c05 | 155 | test_c05_no_buy_or_one_buy_and_every_sell_are_as_before |
| c06 | 486 | test_c06_the_waiting_buy_comes_the_next_day_on_what_is_left |
| c06b | 510 | test_c06b_two_buys_of_one_day_would_have_used_the_same_money_twice |
| c07 | 517 | test_c07_an_index_engine_day_ends_the_wait |
| c08 | 529 | test_c08_evidence_that_no_longer_meets_the_basis_does_not_open |
| c09 | 537 | test_c09_a_closed_recovery_gate_blocks_and_ends_the_wait |
| c10 | 545 | test_c10_an_older_decision_does_not_open |
| c11 | 552 | test_c11_a_failed_or_unreadable_decision_does_not_open |
| c11b | 565 | test_c11b_a_damaged_row_neither_opens_a_buy_nor_stops_the_sells |
| c12 | 576 | test_c12_a_buy_blocked_for_another_reason_does_not_open |
| c13 | 582 | test_c13_a_day_without_a_new_session_keeps_the_wait |
| c14 | 592 | test_c14_a_morning_on_hold_keeps_the_wait |
| c15 | 605 | test_c15_a_failed_day_without_a_new_session_ends_the_wait |
| c16 | 614 | test_c16_put_off_again_by_a_third_symbol_waits_once_more |
| c17 | 191 | test_c17_a_put_off_buy_without_new_evidence_gets_its_s7_target |
| c17b | 202 | test_c17b_the_trigger_names_new_evidence_first_then_the_s7_add |
| c18 | 623 | test_c18_the_order_line_names_the_waiting_buys_and_no_alert_does |
| c19 | 210 | test_c19_the_cash_buffer_is_part_of_the_affordable_quantity |
| c20 | 217 | test_c20_two_sell_targets_use_the_lower_weight |

새 시험 `manage-us-stock-strategy/tests/test_t2rc_one_buy.py`:

| 번호 | 행 | 시험 |
|---|---|---|
| o01 | 137 | test_o01_the_first_buy_matches_and_nothing_is_missing |
| o02 | 146 | test_o02_another_buy_than_the_first_is_a_mismatch |
| o03 | 155 | test_o03_two_or_three_buys_are_all_wrong_and_close_the_buy_side |
| o03b | 176 | test_o03b_one_buy_keeps_the_earlier_confirmation |
| o03c | 185 | test_o03c_two_buys_on_an_index_engine_day_are_wrong_too |
| o04 | 195 | test_o04_no_buy_where_one_belongs_is_a_leak |
| o05 | 301 | test_o05_two_buys_carried_to_a_day_without_a_session_close_the_buy_side |
| o06 | 203 | test_o06_two_buys_written_into_the_decision_are_seen |
| o07 | 223 | test_o07_the_waiting_buy_matches_the_next_day |
| o07b | 232 | test_o07b_an_index_engine_day_ends_the_wait_on_both_sides |
| o08 | 332 | test_o08_both_sides_open_the_same_waiting_buys |
| o09 | 243 | test_o09_the_rank_reads_the_same_evidence |
| o10 | 349 | test_o10_the_approved_products_are_the_same |
| o11 | 285 | test_o11_the_largest_weight_is_the_one_s7_lets_through |
| o12 | 252 | test_o12_a_full_3x_cell_leaves_no_index_buy_on_either_side |
| o13 | 292 | test_o13_without_the_cap_section_there_is_no_target |

고친 기존 시험(지시문 4절 표의 것만): test_auto_core_tickets 2곳, test_auto_core_hold_range 2곳, test_auto_core_t2rc_corefix 1곳, test_policy_a(`run_soxl`에 인자 1개, i2·i3), 두 `pwr` 값, test_auto_core_replay 1줄. 단언은 바꾸지 않았다. 자료를 좁힌 법은 모두 같다: MU의 새 사실을 빼서 보려는 종목만 열리게 했다.

## (d) 일부러 깨기 17개

worktree에서 한 줄씩 편집으로 깨고, 맡은 시험을 돌리고, 편집으로 되돌린 뒤 다시 돌렸다. 되돌린 파일은 깨기 전과 바이트까지 같다(모두 확인). ⑦은 둘로 나눠 했다.

**①** `manage-us-stock-strategy/scripts/auto_core_tickets.py` 782행 · 시험 test_c01

```
원문·되돌린 글:
    tickets = _one_buy(ctx, tickets, blocked)
    reduce_plan
깬 글:
    reduce_plan
깼을 때: Ran 1 test in 13.274s | FAILED (failures=4)
  FAIL: test_c01_one_buy_is_left_and_the_others_are_put_off  (symbols=('DELL', 'MU'), hold=True)
  FAIL: test_c01_one_buy_is_left_and_the_others_are_put_off  (symbols=('DELL', 'MU'), hold=False)
  FAIL: test_c01_one_buy_is_left_and_the_others_are_put_off  (symbols=('DELL', 'MU', 'PWR'), hold=True)
  AssertionError: Lists differ: ['DELL', 'MU'] != ['DELL']
  AssertionError: Lists differ: ['DELL', 'MU'] != ['DELL']
되돌린 뒤: Ran 1 test in 12.910s | OK
```

**②** `manage-us-stock-strategy/scripts/auto_core_tickets.py` 1246행 · 시험 test_c02

```
원문·되돌린 글:
    return -len(evidence["strong"]), -len(evidence["weak_kinds"]), symbol
깬 글:
    return 0, -len(evidence["weak_kinds"]), symbol
깼을 때: Ran 1 test in 0.293s | FAILED (failures=1)
  FAIL: test_c02_the_stronger_evidence_wins_over_the_code_and_the_amount
  AssertionError: Lists differ: ['DELL'] != ['MU']
되돌린 뒤: Ran 1 test in 0.277s | OK
```

**③** `manage-us-stock-strategy/scripts/auto_core_tickets.py` 780행 · 시험 test_c04

```
원문·되돌린 글:
    if ctx.get("hold_eval") is not None:
        tickets = _with_hold_ranges(ctx, tickets, blocked)
    tickets = _one_buy(ctx, tickets, blocked)
깬 글:
    tickets = _one_buy(ctx, tickets, blocked)
    if ctx.get("hold_eval") is not None:
        tickets = _with_hold_ranges(ctx, tickets, blocked)
깼을 때: Ran 1 test in 0.058s | FAILED (failures=1)
  FAIL: test_c04_a_first_ticket_without_a_verified_hold_range_gives_way
  AssertionError: Lists differ: [] != ['MU']
되돌린 뒤: Ran 1 test in 2.274s | OK
```

**④** `manage-us-stock-strategy/scripts/auto_core_decide.py` 129행 · 시험 test_c10

```
원문·되돌린 글:
 or previous_session is None \
            or newest.get("evaluation_session") != previous_session:
깬 글:
 or previous_session is None:
깼을 때: Ran 1 test in 2.608s | FAILED (failures=1)
  FAIL: test_c10_an_older_decision_does_not_open
  AssertionError: frozenset({'MU'}) != set() : 2026-10-13
되돌린 뒤: Ran 1 test in 2.580s | OK
```

**⑤** `manage-us-stock-strategy/scripts/auto_core_decide.py` 129행 · 시험 test_c11_

```
원문·되돌린 글:
    if newest is None or newest.get("f6_ran") is not True or previous_session is None
깬 글:
    if newest is None or previous_session is None
깼을 때: Ran 1 test in 5.247s | FAILED (failures=1)
  FAIL: test_c11_a_failed_or_unreadable_decision_does_not_open  (unreadable=False)
  AssertionError: frozenset({'MU'}) != set() : 2026-10-12
되돌린 뒤: Ran 1 test in 5.231s | OK
```

**⑥** `manage-us-stock-strategy/scripts/auto_core_tickets.py` 848행 · 시험 test_c07, test_c09

```
원문·되돌린 글:
    held_up = [ONE_BUY] if put_off and global_reasons else []
깬 글:
    held_up = [ONE_BUY] if put_off else []
깼을 때: Ran 2 tests in 2.668s | FAILED (failures=2)
  FAIL: test_c07_an_index_engine_day_ends_the_wait
  FAIL: test_c09_a_closed_recovery_gate_blocks_and_ends_the_wait
  AssertionError: Lists differ: ['ONE_BUY_PER_DAY', 'GROWTH_ENGINE_ACTIVE'] != ['GROWTH_ENGINE_ACTIVE']
  AssertionError: 'ONE_BUY_PER_DAY' unexpectedly found in ['ONE_BUY_PER_DAY', 'REQ5_RREC1:no']
되돌린 뒤: Ran 2 tests in 5.354s | OK
```

**⑦-1 없앰** `manage-us-stock-strategy/scripts/auto_core_tickets.py` 848행 · 시험 test_c14

```
원문·되돌린 글:
    held_up = [ONE_BUY] if put_off and global_reasons else []
깬 글:
    held_up = []
깼을 때: Ran 1 test in 7.926s | FAILED (failures=3)
  FAIL: test_c14_a_morning_on_hold_keeps_the_wait  [G1]
  FAIL: test_c14_a_morning_on_hold_keeps_the_wait  [G1 and an input document]
  FAIL: test_c14_a_morning_on_hold_keeps_the_wait  [G1 and the index engine]
  AssertionError: 'ONE_BUY_PER_DAY' not found in ['G1_STATE_NOT_EQUAL_BROKER']
  AssertionError: 'ONE_BUY_PER_DAY' not found in ['G1_STATE_NOT_EQUAL_BROKER', 'CORE_INPUT_UNCOMMITTED:docs/claude/m6-relative-comparison-7stock-TEST.md']
되돌린 뒤: Ran 1 test in 11.190s | OK
```

**⑦-2 다른 이유가 없을 때만** `manage-us-stock-strategy/scripts/auto_core_tickets.py` 848행 · 시험 test_c14

```
원문·되돌린 글:
    held_up = [ONE_BUY] if put_off and global_reasons else []
깬 글:
    held_up = [ONE_BUY] if put_off and global_reasons and not research and not ctx.get("input_block") else []
깼을 때: Ran 1 test in 8.857s | FAILED (failures=2)
  FAIL: test_c14_a_morning_on_hold_keeps_the_wait  [G1 and an input document]
  FAIL: test_c14_a_morning_on_hold_keeps_the_wait  [G1 and the index engine]
  AssertionError: 'ONE_BUY_PER_DAY' not found in ['G1_STATE_NOT_EQUAL_BROKER', 'CORE_INPUT_UNCOMMITTED:docs/claude/m6-relative-comparison-7stock-TEST.md']
  AssertionError: 'ONE_BUY_PER_DAY' not found in ['G1_STATE_NOT_EQUAL_BROKER', 'GROWTH_ENGINE_ACTIVE']
되돌린 뒤: Ran 1 test in 11.167s | OK
```

**⑧** `manage-us-stock-strategy/scripts/auto_core_decide.py` 1252행 · 시험 test_c17_

```
원문·되돌린 글:
or (((add_supplement is not None and symbol == add_supplement) or symbol in put_off_buys)
깬 글:
or ((add_supplement is not None and symbol == add_supplement)
깼을 때: Ran 1 test in 0.021s | FAILED (failures=1)
  FAIL: test_c17_a_put_off_buy_without_new_evidence_gets_its_s7_target
  AssertionError: [] is not true
되돌린 뒤: Ran 1 test in 0.041s | OK
```

**⑨** `manage-us-stock-strategy/scripts/auto_core_decide.py` 1076행 · 시험 test_c13

```
원문·되돌린 글:
        blocked=tickets_module.put_off_rows(source),
깬 글:
        blocked=[],
깼을 때: Ran 1 test in 2.410s | FAILED (failures=1)
  FAIL: test_c13_a_day_without_a_new_session_keeps_the_wait
  AssertionError: Lists differ: [] != [{'symbol': 'MU', 'side': 'buy', 'reasons': ['ONE_BUY_PER_DAY']}]
되돌린 뒤: Ran 1 test in 3.682s | OK
```

**⑩** `docs/claude/t2rc-oracle.py` 1731행 · 시험 test_o03_, test_o06

```
원문·되돌린 글:
    if len(buys) > 1:
        for x in buys:
            x.setdefault("items", {})["one_buy"] = {"core_buys": len(buys), "match": False}
            x["match"] = False
깬 글:
(줄을 뺌)
깼을 때: Ran 2 tests in 12.483s | FAILED (failures=3)
  FAIL: test_o03_two_or_three_buys_are_all_wrong_and_close_the_buy_side  (codes=('DELL', 'MU'))
  FAIL: test_o03_two_or_three_buys_are_all_wrong_and_close_the_buy_side  (codes=('DELL', 'MU', 'PWR'))
  FAIL: test_o06_two_buys_written_into_the_decision_are_seen
  AssertionError: 'MATCH' != 'MISMATCH'
  AssertionError: 'MATCH' != 'MISMATCH'
되돌린 뒤: Ran 2 tests in 12.769s | OK
```

**⑪** `docs/claude/t2rc-oracle.py` 1773행 · 시험 test_o03_, test_o05

```
원문·되돌린 글:
        closed = side == "buy" and len(buys_shown(dec)) > 1
깬 글:
        closed = False
깼을 때: Ran 2 tests in 13.608s | FAILED (failures=3)
  FAIL: test_o03_two_or_three_buys_are_all_wrong_and_close_the_buy_side  (codes=('DELL', 'MU'))
  FAIL: test_o03_two_or_three_buys_are_all_wrong_and_close_the_buy_side  (codes=('DELL', 'MU', 'PWR'))
  FAIL: test_o05_two_buys_carried_to_a_day_without_a_session_close_the_buy_side  (one_buy=False)
  AssertionError: Tuples differ: (['2026-10-08'], []) != ([], [])
  AssertionError: Tuples differ: (['2026-10-08'], []) != ([], [])
되돌린 뒤: Ran 2 tests in 14.716s | OK
```

**⑫** `docs/claude/t2rc-oracle.py` 1938행 · 시험 test_o11, test_o12

```
원문·되돌린 글:
            if m >= bound and sum(x for s, x in ww.items() if mult_of(s) >= bound) > lev_cap + 1e-12:
                break
깬 글:
(줄을 뺌)
깼을 때: Ran 2 tests in 1.191s | FAILED (failures=4)
  FAIL: test_o12_a_full_3x_cell_leaves_no_index_buy_on_either_side  (held=90)
  FAIL: test_o12_a_full_3x_cell_leaves_no_index_buy_on_either_side  (held=105)
  FAIL: test_o11_the_largest_weight_is_the_one_s7_lets_through  (symbol='SOXL')
  AssertionError: Tuples differ: ('MISMATCH', [{'symbol': 'SOXL', 'side': 'buy', 'qty': 142, 'price': '100.6'}]) != ('MATCH', [])
  AssertionError: Tuples differ: ('MISMATCH', [{'symbol': 'SOXL', 'side': 'buy', 'qty': 136, 'price': '100.6'}]) != ('MATCH', [])
되돌린 뒤: Ran 2 tests in 0.910s | OK
```

**⑬** `manage-us-stock-strategy/scripts/auto_core_tickets.py` 1214행 · 시험 test_c19

```
원문·되돌린 글:
    affordable = int(math.floor(cash / (price_info["price"] * (1 + S["CASH_BUFFER"]))))
깬 글:
    affordable = int(math.floor(cash / price_info["price"]))
깼을 때: Ran 1 test in 0.067s | FAILED (failures=1)
  FAIL: test_c19_the_cash_buffer_is_part_of_the_affordable_quantity
  AssertionError: Tuples differ: (10, 'cash_capped:10') != (9, 'cash_capped:9')
되돌린 뒤: Ran 1 test in 0.060s | OK
```

**⑭** `manage-us-stock-strategy/scripts/auto_core_tickets.py` 825행 · 시험 test_c20

```
원문·되돌린 글:
    source, target = min(gap_sources, key=lambda item: item[1])
깬 글:
    source, target = max(gap_sources, key=lambda item: item[1])
깼을 때: Ran 1 test in 0.057s | FAILED (failures=2)
  FAIL: test_c20_two_sell_targets_use_the_lower_weight  (trim=0.05)
  FAIL: test_c20_two_sell_targets_use_the_lower_weight  (trim=0.9)
  AssertionError: 0.516 != 0.05
  AssertionError: 0.9 != 0.516
되돌린 뒤: Ran 1 test in 0.056s | OK
```

**⑮** `manage-us-stock-strategy/scripts/auto_core_tickets.py` 1256·1263행 · 시험 test_c01

```
원문·되돌린 글:
for ticket in buys[1:]]
깬 글:
for ticket in buys[1:2]]
원문·되돌린 글:
            if ticket["side"] != "buy" or ticket is buys[0]]
깬 글:
            if ticket is not buys[1]]
깼을 때: Ran 1 test in 12.518s | FAILED (failures=2)
  FAIL: test_c01_one_buy_is_left_and_the_others_are_put_off  (symbols=('DELL', 'MU', 'PWR'), hold=True)
  FAIL: test_c01_one_buy_is_left_and_the_others_are_put_off  (symbols=('DELL', 'MU', 'PWR'), hold=False)
  AssertionError: Lists differ: ['DELL', 'PWR'] != ['DELL']
  AssertionError: Lists differ: ['DELL', 'PWR'] != ['DELL']
되돌린 뒤: Ran 1 test in 12.690s | OK
```

**⑯** `manage-us-stock-strategy/scripts/auto_core_tickets.py` 1271행 · 시험 test_c11b

```
원문·되돌린 글:
            if isinstance(row, dict) and row.get("side") == "buy" and isinstance(row.get("symbol"), str)
            and isinstance(row.get("reasons"), list) and ONE_BUY in row["reasons"]]
깬 글:
            if row.get("side") == "buy" and ONE_BUY in row["reasons"]]
깼을 때: Ran 1 test in 12.959s | FAILED (failures=2, errors=2)
  ERROR: test_c11b_a_damaged_row_neither_opens_a_buy_nor_stops_the_sells  [no symbol]
  ERROR: test_c11b_a_damaged_row_neither_opens_a_buy_nor_stops_the_sells  [a text row]
  FAIL: test_c11b_a_damaged_row_neither_opens_a_buy_nor_stops_the_sells  [a number]
  KeyError: 'symbol'
  AttributeError: 'str' object has no attribute 'get'
되돌린 뒤: Ran 1 test in 20.468s | OK
```

**⑰** `docs/claude/t2rc-oracle.py` 1777행 · 시험 test_o03_

```
원문·되돌린 글:
        if closed:
            before = []
깬 글:
(줄을 뺌)
깼을 때: Ran 1 test in 8.819s | FAILED (failures=2)
  FAIL: test_o03_two_or_three_buys_are_all_wrong_and_close_the_buy_side  (codes=('DELL', 'MU'))
  FAIL: test_o03_two_or_three_buys_are_all_wrong_and_close_the_buy_side  (codes=('DELL', 'MU', 'PWR'))
  AssertionError: Tuples differ: (['2026-10-08'], []) != ([], [])
  AssertionError: Tuples differ: (['2026-10-08'], []) != ([], [])
되돌린 뒤: Ran 1 test in 9.358s | OK
```

## (e) pwr 값과 시제품에서 바꾼 줄

기준 코드와 고친 코드를 Windows에서 칸마다 견준 결과다(위 = `GOLDEN`, 아래 = 옛 `enter_window`를 넣은 `BASE_GOLDEN`). 다른 곳은 셋뿐이고 다른 키 7개는 같다. 자료는 모두 지어낸 값이다.

```
== views
default same
g2b same
cash5 same
research_block same
sell same
pwr DIFFERENT
  order ['MU/buy', 'PWR/buy'] -> ['MU/buy']
  /blocked/{"reasons": ["ONE_BUY_PER_DAY"], "side": "buy", "symbol": "PWR"} : (none) -> 1
  /tickets/MU/buy/reason : '매수 근거 카드 표 1 + 새 1 · S7 목표 0.4' -> '매수 근거 카드 표 1 + 새 1 · S7 목표 0.4 · 오늘 매수는 1장만: PWR 종목은 다음 거래일에 다시 계산'
  /tickets/PWR/buy : 주문표 -> (gone)
decide_compare same
decide_apply same
== old_views
default same
g2b same
cash5 same
research_block same
sell same
pwr DIFFERENT
  order ['MU/buy', 'PWR/buy'] -> ['MU/buy']
  /blocked/{"reasons": ["ONE_BUY_PER_DAY"], "side": "buy", "symbol": "PWR"} : (none) -> 1
  /tickets/MU/buy/reason : '매수 근거 카드 표 1 + 새 1 · S7 목표 0.4' -> '매수 근거 카드 표 1 + 새 1 · S7 목표 0.4 · 오늘 매수는 1장만: PWR 종목은 다음 거래일에 다시 계산'
  /tickets/PWR/buy : 주문표 -> (gone)
decide_compare same
decide_apply same
digest pwr 2aabe270157c4d8a401b10d1606874ccba4220a2206e1c7728614653595404c1 -> 502f33a76d9d9a182b3228573e7ae6ea2b520ecd3f608d3671b6ce757c95b4e3
old_digest pwr cb46340d4e5c08df3a793fff727dc1c3537fb084f57a0b413d50dd82f7fda807 -> 3265d007eb1a034dc886872991b7b2f5e430b05c04224ec657e886aa2c81f247
```

시제품(proto-v4.patch.txt)에서 바꾼 줄:

| 바꾼 것 | 까닭 |
|---|---|
| `_one_buy`: 매수가 1장 이하인지 먼저 보고, 그 뒤에 순서를 매김 | 1장 이하인 날에는 근거 칸을 읽지 않고 받은 목록을 그대로 돌려주게 함(지시문 A1) |
| 대조 `cmd_check`: 지수 3배가 매수를 막는 날에도 `one_buy`를 부름 | 시제품은 그날 매수가 2장 나와도 틀림으로 적지 않았다. 지시문 B2는 날을 가리지 않는다. 시험 o03c |
| 대조 `c3_record`: 닫힌 날에는 `confirmed_before`뿐 아니라 `matched`·`today_all_match`·`entry_allowed`도 닫음 | 넘어온 주문 1건과 새 주문표 1장이 겹친 날에도 둘 다 비게 하고, 화면 값이 서로 어긋나지 않게 함. 시험 o03·o05 |
| 설명 문서 3곳 | 시제품에는 없었음(지시문 C) |

## (f) 연결표, 스스로 정한 것, 확인 못 한 것

| ① 자료 | ② 읽는 점검 | ③ 바뀌는 행동 | ④ 끊김 알림 | ⑤ 상태 |
|---|---|---|---|---|
| 결정 파일의 매수 주문표 | 08:40 대조(t2rc-oracle.py:1493, t2rc-oracle.py:1651) | 2장이면 입력 안내 닫힘(t2rc-oracle.py:1773) | 08:50 알림의 '대조 불일치'·'확인 대기'(auto-core-alert/read.py `D HOLD`) | 연결 |
| 앞 거래일 `blocked`의 `ONE_BUY_PER_DAY` | 다음 07:45 코어(auto_core_decide.py:125), 08:40 대조(t2rc-oracle.py:1712) | 밀린 종목을 다시 엶(auto_core_tickets.py:838) | 후보가 다르면 '대조 불일치' | 연결 |
| 남은 주문표의 `reason` 글(auto_core_tickets.py:1259) | 대시보드 주문 줄(auto_core_decide.py:1486) | 사장이 밀린 종목을 봄 | 없음(보여 주기용, 막는 일은 코어가 함) | 연결 |
| 새 막힘 이유의 시작일 | gate-rule-epochs.json | 채점이 규칙이 바뀐 날을 앎 | 없음 | 끊김: 병합 뒤 스레드가 문서로 추가(이 일에서 하지 않음) |

스스로 정한 것:
- 커밋에 모델 이름이 든 공동 작성 줄을 넣지 않았다(지시문 7절이 모델 이름을 금지).
- 표에 없던 시험 5개를 더했다: c06b(두 장을 한날 사면 같은 돈을 두 번 쓰는 자료임을 확인), c17b(trigger 순서), o03b(1장이면 전에 확인됨이 그대로), o03c(지수 3배 날 2장), o07b(진짜 지수 3배 계산으로 이월이 끝남).
- c11의 '앞 결정 파일을 못 읽음'에서는 밀린 표시로는 열리지 않지만, 앞서 본 사실 목록도 함께 잃어 앞날 사실이 다시 새 사실로 세어진다. 그날은 `G0_PREVIOUS_DECISION_UNREADABLE`로 회사 전체가 멈추므로 매수는 0장이다. 원래 있던 동작이라 고치지 않고 시험에 그대로 적었다.
- 뒤 시험은 시간을 줄이려고 같은 명령을 여섯 개씩 함께 돌렸다.

확인 못 한 것·남는 한계:
- 재연(auto_core_replay.py)은 `put_off_buys`를 넘기지 않는다. 재연에서는 매수가 1장으로 줄기만 하고 밀린 종목이 다음 날로 이어지지 않는다.
- 대조 파일 해시가 바뀌므로 병합 뒤 매수·매도 모두 '전에 확인됨' 기록이 새로 시작된다(B8, 원래 있던 설계).
- 앞 결정 파일을 못 읽는 날은 코어는 빈 집합으로 계속하지만 대조는 파일을 읽다가 멈춘다(원래 있던 동작). o08은 그 자료에서 대조 함수에 '기록 없음'을 넣어 견주었다.
- 고쳐 적힌 공식 사실이 있는 날(10/31 PWR 같은 날)은 코어와 대조의 근거 수가 다를 수 있고, 그날은 대조가 빠뜨림으로 적는다. 지시문대로 고치지 않았다.
- 실제 계좌·실제 결정 파일로는 돌리지 않았다. run_auto_core.ps1과 t2rc-check-run.ps1도 실행하지 않았다(금지). 16행 값은 test_t2rc_eq_none이 맞음을 확인했다.
