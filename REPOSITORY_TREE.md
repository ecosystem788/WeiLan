# Repository Tree

本文件由 generate_repo_tree.py 自动生成。

## Current Root

```
_archive_unused/
checkpoints/
corpus/
legacy/
logs/
memory_store/
specs/
theory/
weilan/
微澜过程代码文件备份/
.gitattributes
.gitignore
CLAUDE.md
DECISIONS.md
PROJECT_CONTROL.json
REPOSITORY_TREE.md
ROADMAP.md
STATE.md
convert_docx.py
generate_repo_tree.py
元寂计划.md
关于微澜内核的讨论.txt
```

## Tree

```
_archive_unused/
├── core_spine_integration_steps/
├── root_text_outputs/
├── CONTINUOUS-LEARNING-CYCLE-11.close.1.py
├── CONTROLLED-SCALE-COMPACT-RECALL-12.3.1.py
└── CONTROLLED-SCALE-COMPACT-RECALL-12.3.py
checkpoints/
└── multi_shard_growth_1/
corpus/
├── controlled_corpus_12_0/
├── controlled_corpus_audit_12_1/
├── controlled_scale_compact_recall_12_3/
├── controlled_scale_dynamics_semantic_12_4/
├── controlled_scale_ingestion_12_2/
├── controlled_scale_stress_12_5/
├── controlled_small_semantic_corpus_20_6/
├── crossdomain_m6b_1/
├── crossdomain_m6b_2/
├── crossdomain_m6b_3/
├── external/
├── generalization_probe_m1/
├── learning_276_m3f/
├── leipzig_slice_1k_m4c/
├── weilan_growth_2_shards_9600/
├── CONTROLLED-CORPUS-AUDIT-12.1.1.py
├── CONTROLLED-CORPUS-GENERATOR-12.0.2.py
├── CONTROLLED-SCALE-COMPACT-RECALL-12.3.2.py
├── CONTROLLED-SCALE-DYNAMICS-SEMANTIC-12.4.py
├── CONTROLLED-SCALE-INGESTION-12.2.py
├── CONTROLLED-SCALE-STRESS-12.5.py
├── README.md
├── external_manifest.json
├── large_corpus_input.jsonl
├── weilan_core_principle_shard_1_220.jsonl
├── weilan_corpus_growth_1_1200.jsonl
├── weilan_growth_2_economics_risk_1200.jsonl
├── weilan_growth_2_engineering_runtime_1200.jsonl
├── weilan_growth_2_health_observation_1200.jsonl
├── weilan_growth_2_language_semantic_1200.jsonl
├── weilan_growth_2_manifest.json
├── weilan_growth_2_robot_embodiment_1200.jsonl
├── weilan_growth_2_rule_conflict_1200.jsonl
├── weilan_growth_2_self_correction_1200.jsonl
├── weilan_growth_2_world_structure_1200.jsonl
└── weilan_literary_prose_shard_1_6.jsonl
legacy/
├── docs/
│   ├── REPOSITORY_TREE.md
│   ├── WEILAN_AGENT_CONTEXT.md
│   ├── WEILAN_AUDIT_LEDGER.md
│   ├── WEILAN_RESOURCE_MAP.md
│   ├── WEILAN_ROADMAP.md
│   ├── WEILAN_STATE.md
│   ├── kernel_README.md
│   ├── language_ingress_README.md
│   ├── logs_README.md
│   ├── weilan_README.md
│   └── wir_README.md
├── feedback/
│   ├── README.md
│   ├── __init__.py
│   ├── closed_loop_effect.py
│   └── shadow.py
├── language_ingress_18x/
│   ├── bundle.py
│   ├── carrier_builder.py
│   ├── kernel_run.py
│   ├── multi_step_kernel_run.py
│   └── wir_ingress.py
├── memory/
│   ├── README.md
│   ├── __init__.py
│   ├── commit.py
│   ├── handoff.py
│   ├── incremental_update.py
│   ├── recall.py
│   ├── semantic.py
│   ├── semantic_candidate.py
│   ├── semantic_candidate_recall.py
│   ├── semantic_candidate_store.py
│   ├── semantic_candidate_strengthening.py
│   ├── semantic_pressure_candidate.py
│   ├── structure.py
│   ├── trace_bias_handoff.py
│   ├── trace_recall.py
│   └── trace_write.py
├── output/
│   ├── README.md
│   ├── __init__.py
│   ├── intent_gate.py
│   ├── readout_shadow.py
│   └── real_output_gate.py
├── percept_frame/
│   ├── README.md
│   ├── __init__.py
│   ├── frame.py
│   └── sensation.py
├── receipts/
│   ├── README.md
│   ├── __init__.py
│   ├── architecture.py
│   ├── closed_loop_effect_15_close.py
│   ├── feedback_shadow_12_close.py
│   ├── frame_safe_language_observation_to_kernel_18_close.py
│   ├── kernel_authority_1_1.py
│   ├── kernel_authority_1_1_close.py
│   ├── kernel_collapse_regroup_path_1_3.py
│   ├── kernel_collapse_regroup_path_1_3_close.py
│   ├── kernel_dynamics_core_3_0.py
│   ├── kernel_dynamics_core_3_1.py
│   ├── kernel_dynamics_core_3_2.py
│   ├── kernel_dynamics_core_3_3.py
│   ├── kernel_dynamics_core_3_4.py
│   ├── kernel_dynamics_core_3_5.py
│   ├── kernel_dynamics_core_3_6.py
│   ├── kernel_dynamics_core_3_close.py
│   ├── kernel_observation_wir_projection_1_5.py
│   ├── kernel_observation_wir_projection_1_5_close.py
│   ├── kernel_observation_wir_verifier_1_6.py
│   ├── kernel_observation_wir_verifier_1_6_close.py
│   ├── kernel_spine_readiness_1_8_close.py
│   ├── kernel_state_machine_1_2.py
│   ├── kernel_state_machine_1_2_close.py
│   ├── kernel_transition_observation_1_4.py
│   ├── kernel_transition_observation_1_4_close.py
│   ├── kernel_verified_wir_handoff_1_7.py
│   ├── kernel_verified_wir_handoff_1_7_close.py
│   ├── language_carrier_builder_18_3.py
│   ├── language_carrier_kernel_run_18_4.py
│   ├── language_ingress_18_1.py
│   ├── mature_llm_library_adapter_boundary_20_5.py
│   ├── memory_5_close.py
│   ├── memory_commit_gate_5_0.py
│   ├── memory_index_5_2.py
│   ├── memory_recall_consumption_5_4.py
│   ├── memory_recall_link_5_3.py
│   ├── memory_runtime_bias_handoff_5_5.py
│   ├── memory_store_5_1.py
│   ├── multi_step_language_carrier_kernel_run_20_4b.py
│   ├── occurrence_type_identity_chain_20_4a.py
│   ├── output_readout_shadow_11_close.py
│   ├── percept_frame_10_0.py
│   ├── percept_frame_10_close.py
│   ├── percept_frame_language_input_10_1.py
│   ├── percept_frame_memory_activation_10_2.py
│   ├── percept_frame_output_residue_10_5.py
│   ├── percept_frame_runtime_state_10_4.py
│   ├── percept_frame_semantic_state_10_3.py
│   ├── real_output_gate_14_close.py
│   ├── runtime_bias_6_close.py
│   ├── runtime_bias_7_close.py
│   ├── runtime_bias_adoption_trace_7_2.py
│   ├── runtime_bias_anti_monopoly_guard_7_3.py
│   ├── runtime_bias_consume_6_1.py
│   ├── runtime_bias_handoff_continuity_7_0.py
│   ├── runtime_bias_multi_cycle_dry_run_7_5.py
│   ├── runtime_bias_next_decision_influence_8_0.py
│   ├── runtime_bias_pressure_candidate_7_4.py
│   ├── runtime_bias_priority_6_3.py
│   ├── runtime_bias_ranking_6_4.py
│   ├── runtime_bias_read_6_0.py
│   ├── runtime_bias_selector_preview_6_5.py
│   ├── runtime_bias_selector_weak_adoption_7_1.py
│   ├── runtime_bias_trace_6_2.py
│   ├── runtime_control_4_0.py
│   ├── runtime_control_4_1.py
│   ├── runtime_control_4_2.py
│   ├── runtime_control_4_close.py
│   ├── runtime_decision_output_intent_gate_13_close.py
│   ├── runtime_memory_9_close.py
│   ├── runtime_memory_derived_bias_handoff_9_2.py
│   ├── runtime_memory_loop_influence_9_3.py
│   ├── runtime_memory_same_trace_recall_9_1.py
│   ├── runtime_memory_trace_write_9_0.py
│   ├── runtime_scheduler_seed_18_6.py
│   ├── semantic_candidate_recall_probe_19_4.py
│   ├── semantic_candidate_store_index_19_2.py
│   ├── semantic_candidate_strengthening_19_3.py
│   ├── semantic_deposition_audit_20_7.py
│   ├── semantic_deposition_memory_admission_19_0.py
│   ├── semantic_deposition_proposal_18_5.py
│   ├── semantic_dynamics.py
│   ├── semantic_dynamics_1_10.py
│   ├── semantic_dynamics_1_11.py
│   ├── semantic_dynamics_1_12.py
│   ├── semantic_dynamics_1_9.py
│   ├── semantic_dynamics_1_close.py
│   ├── semantic_memory_candidate_record_19_1.py
│   ├── semantic_pressure_candidate_19_5.py
│   ├── semantic_pressure_chain_audit_close_19.py
│   ├── semantic_pressure_decision_adjustment_20_2.py
│   ├── semantic_pressure_decision_baseline_20_1.py
│   ├── semantic_pressure_decision_merge_boundary_20_0.py
│   ├── semantic_pressure_decision_merge_close_20.py
│   ├── semantic_pressure_decision_merge_diff_20_3.py
│   ├── semantic_pressure_runtime_influence_19_7.py
│   ├── semantic_pressure_runtime_read_19_6.py
│   ├── semantic_role_candidate_competition_deposition_gate_20_4d.py
│   ├── semantic_trajectory_adapter_validation_close_20_4_20_7.py
│   ├── sensation_frame_reposition_18_0.py
│   ├── small_semantic_corpus_validation_20_6.py
│   ├── wir_coverage_expansion_17_0.py
│   ├── wir_coverage_expansion_17_1.py
│   ├── wir_coverage_expansion_17_2.py
│   ├── wir_coverage_expansion_17_3.py
│   ├── wir_coverage_expansion_17_4.py
│   ├── wir_coverage_expansion_17_close.py
│   ├── wir_incremental_operator_runtime_16_close.py
│   ├── wir_kernel.py
│   ├── wir_language_ingress_18_2.py
│   ├── wir_semantic_spine_2_0.py
│   ├── wir_semantic_spine_2_1.py
│   ├── wir_semantic_spine_2_2.py
│   ├── wir_semantic_spine_2_3.py
│   ├── wir_semantic_spine_2_close.py
│   └── wir_trajectory_projection_dynamic_edge_evidence_20_4c.py
├── runtime/
│   ├── README.md
│   ├── __init__.py
│   ├── bias_adoption_trace.py
│   ├── bias_anti_monopoly.py
│   ├── bias_consume.py
│   ├── bias_handoff_continuity.py
│   ├── bias_multi_cycle_dry_run.py
│   ├── bias_next_decision_influence.py
│   ├── bias_pressure_candidate.py
│   ├── bias_priority.py
│   ├── bias_ranking.py
│   ├── bias_read.py
│   ├── bias_selector_adoption.py
│   ├── bias_selector_preview.py
│   ├── bias_trace.py
│   ├── control.py
│   ├── memory_loop_influence.py
│   ├── memory_trace_write.py
│   ├── scheduler_seed.py
│   ├── semantic_embedding_adapter.py
│   ├── semantic_pressure_decision_adjustment.py
│   ├── semantic_pressure_decision_baseline.py
│   ├── semantic_pressure_decision_merge.py
│   ├── semantic_pressure_decision_merge_diff.py
│   ├── semantic_pressure_influence.py
│   ├── semantic_pressure_read.py
│   ├── semantic_similarity_adapter.py
│   └── semantic_topk_recall_adapter.py
├── semantic_deposition/
│   ├── README.md
│   ├── __init__.py
│   ├── deposition_audit.py
│   ├── deposition_gate.py
│   ├── memory_admission.py
│   ├── proposal.py
│   ├── recall_signature.py
│   ├── role_candidate.py
│   ├── role_competition.py
│   └── small_corpus_validation.py
├── semantic_dynamics/
│   ├── README.md
│   ├── __init__.py
│   ├── carrier.py
│   ├── collapse_apply.py
│   ├── collapse_candidate.py
│   ├── collapse_readout.py
│   ├── collapse_shadow.py
│   ├── cycle_closure.py
│   ├── cycle_control.py
│   ├── kernel_adapter.py
│   ├── multi_cycle.py
│   ├── next_competition.py
│   ├── perturbation.py
│   ├── projection.py
│   ├── readout.py
│   └── regroup_candidate.py
├── wir_overbuild/
│   ├── coverage_expansion.py
│   ├── dynamic_edge_evidence.py
│   ├── incremental_operator_runtime.py
│   ├── kernel_dynamics_projection.py
│   └── trajectory_projection.py
├── README.md
├── agent_gate.py
└── agent_gate_latest.py
logs/
├── 20260529.md
├── 20260530.md
├── 20260531.md
├── 20260601.md
├── 20260602.md
├── 20260603.md
├── 20260610.md
├── 20260611.md
├── 20260612.md
├── 20260613.md
├── 20260614.md
├── 20260615.md
├── 20260616.md
├── 20260617.md
├── 20260618.md
├── 20260619.md
├── 20260620.md
├── 20260621.md
├── 20260622.md
├── 20260623.md
├── 20260626.md
├── m6a_floor_diag.txt
├── m6a_probe_full_run.txt
├── m6a_profdrift_10k.txt
├── m6a_profile_drift_diag.txt
├── run_all_m6a_baseline.txt
├── run_all_m6a_postadd.txt
├── run_all_m6a_profdrift.txt
├── run_all_profdrift_fix.txt
├── run_all_profdrift_formC.txt
├── run_all_wall1a_final.txt
├── run_all_wall1a_refactor.txt
└── wall0_compute_profile.txt
memory_store/
├── m4c_real_cold_snapshot/
│   ├── semantic_store.json
│   └── stream_state.json
├── m4c_real_snapshot/
│   ├── semantic_store.json
│   ├── stream_state.json
│   └── type_store.json
├── m6b_30k_forensic_snapshot/
│   ├── apple_clusters.json
│   ├── apple_occurrences.jsonl.gz
│   ├── apple_vectors.npz
│   ├── assignment_matrix_002_003.json
│   ├── baseline_floor.json
│   ├── integrity.json
│   ├── item_trace_002_003.json
│   ├── lab_sidecar.json
│   ├── manifest.json
│   ├── profiles.json
│   └── watchlist_surface_summary.json
├── m6b_30k_forensic_snapshot_augmentation/
│   ├── diagnostic_vector_refs.json
│   ├── diagnostic_vectors.npz
│   └── manifest.json
├── m6b_forensic_smoke/
│   ├── apple_clusters.json
│   ├── apple_occurrences.jsonl.gz
│   ├── apple_vectors.npz
│   ├── assignment_matrix_002_003.json
│   ├── baseline_floor.json
│   ├── integrity.json
│   ├── item_trace_002_003.json
│   ├── lab_sidecar.json
│   ├── manifest.json
│   ├── profiles.json
│   └── watchlist_surface_summary.json
├── m6b_overmerge_observation_1/
│   ├── states/
│   │   ├── a_then_b/
│   │   │   ├── semantic_store.json
│   │   │   ├── stream_state.json
│   │   │   └── type_store.json
│   │   ├── b_then_a/
│   │   │   ├── semantic_store.json
│   │   │   ├── stream_state.json
│   │   │   └── type_store.json
│   │   ├── interleaved/
│   │   │   ├── semantic_store.json
│   │   │   ├── stream_state.json
│   │   │   └── type_store.json
│   │   └── original_source_order/
│   │       ├── semantic_store.json
│   │       ├── stream_state.json
│   │       └── type_store.json
│   ├── cluster_snapshot.jsonl
│   ├── floor.json
│   ├── growth.jsonl
│   ├── observation_summary.json
│   ├── order_sensitivity.json
│   ├── probe_confusion.jsonl
│   └── scene_receipt.json
├── m6b_overmerge_observation_2/
│   ├── states/
│   │   ├── a_then_b/
│   │   │   ├── semantic_store.json
│   │   │   ├── stream_state.json
│   │   │   └── type_store.json
│   │   ├── b_then_a/
│   │   │   ├── semantic_store.json
│   │   │   ├── stream_state.json
│   │   │   └── type_store.json
│   │   ├── interleaved/
│   │   │   ├── semantic_store.json
│   │   │   ├── stream_state.json
│   │   │   └── type_store.json
│   │   └── original_source_order/
│   │       ├── semantic_store.json
│   │       ├── stream_state.json
│   │       └── type_store.json
│   ├── cluster_snapshot.jsonl
│   ├── floor.json
│   ├── growth.jsonl
│   ├── observation_summary.json
│   ├── order_sensitivity.json
│   ├── probe_confusion.jsonl
│   ├── scene_receipt.json
│   └── sealed_suspects.jsonl
├── m6b_overmerge_observation_2_blocked_20260623_member_surface/
│   ├── states/
│   │   ├── a_then_b/
│   │   │   ├── semantic_store.json
│   │   │   ├── stream_state.json
│   │   │   └── type_store.json
│   │   ├── b_then_a/
│   │   │   ├── semantic_store.json
│   │   │   ├── stream_state.json
│   │   │   └── type_store.json
│   │   ├── interleaved/
│   │   │   ├── semantic_store.json
│   │   │   ├── stream_state.json
│   │   │   └── type_store.json
│   │   └── original_source_order/
│   │       ├── semantic_store.json
│   │       ├── stream_state.json
│   │       └── type_store.json
│   ├── cluster_snapshot.jsonl
│   ├── floor.json
│   ├── growth.jsonl
│   ├── observation_summary.json
│   ├── order_sensitivity.json
│   ├── probe_confusion.jsonl
│   ├── scene_receipt.json
│   └── sealed_suspects.jsonl
├── m6b_overmerge_preflight_0/
│   ├── exposure_matrix.json
│   ├── full_36_baseline.json
│   ├── path_receipts.json
│   ├── preflight_summary.json
│   ├── scene.json
│   └── schema_contract.json
├── m6b_overmerge_preflight_1/
│   ├── exposure_matrix.json
│   ├── full_36_baseline.json
│   ├── path_receipts.json
│   ├── preflight_summary.json
│   ├── scene.json
│   └── schema_contract.json
├── m6b_oversplit_attribution_0/
│   ├── partial/
│   │   ├── order_a_then_b.json
│   │   ├── order_b_then_a.json
│   │   ├── order_interleaved.json
│   │   └── order_original_source_order.json
│   ├── raw/
│   │   ├── semantic_only_same_scale.json
│   │   ├── sweep_symbolic_0.0.json
│   │   ├── sweep_symbolic_0.1.json
│   │   ├── sweep_symbolic_0.2.json
│   │   └── sweep_symbolic_0.3.json
│   ├── attribution_report.json
│   ├── observation_2_crossref.json
│   └── scene_receipt.json
├── m6b_sense_wall_reachability_1/
│   ├── partial/
│   │   ├── order_a_then_b.json
│   │   ├── order_b_then_a.json
│   │   ├── order_interleaved.json
│   │   └── order_original_source_order.json
│   ├── reachability_report.json
│   └── scene_receipt.json
├── m6b_sense_wall_reachability_2/
│   ├── partial/
│   │   ├── order_a_then_b.json
│   │   ├── order_b_then_a.json
│   │   ├── order_interleaved.json
│   │   └── order_original_source_order.json
│   ├── reachability_report.json
│   └── scene_receipt.json
├── answer_cabin.err.txt
├── answer_cabin.out.txt
├── embedding_cache.json
├── m6a_scale_probe.json
├── m6b_30k_forensic_snapshot.err.log
├── m6b_30k_forensic_snapshot.exit_code.txt
├── m6b_30k_forensic_snapshot.out.log
├── m6b_30k_forensic_snapshot.pid
├── m6b_30k_forensic_snapshot.wrapper.ps1
├── m6b_detach_acceptance_20260618_191247_944775.heartbeat.log
├── m6b_detach_acceptance_20260618_191247_944775.json
├── m6b_entry1_20260618_195737_583680.err.log
├── m6b_entry1_20260618_195737_583680.out.log
├── m6b_entry1_20260618_195737_583680.wrapper.ps1
├── m6b_entry1_20260618_233602_950925.err.log
├── m6b_entry1_20260618_233602_950925.exit_code.txt
├── m6b_entry1_20260618_233602_950925.out.log
├── m6b_entry1_20260618_233602_950925.wrapper.ps1
├── m6b_entry1_20260619_014134_301847.err.log
├── m6b_entry1_20260619_014134_301847.out.log
├── m6b_entry1_20260619_014134_301847.wrapper.ps1
├── m6b_entry1_20260619_015210_990534.err.log
├── m6b_entry1_20260619_015210_990534.exit_code.txt
├── m6b_entry1_20260619_015210_990534.out.log
├── m6b_entry1_20260619_015210_990534.wrapper.ps1
├── m6b_entry1_floor_breakdown_30k.json
├── m6b_entry1_probe.json
├── m6b_entry1_run_manifest.json
├── m6b_failure_attribution_0.json
├── m6b_failure_attribution_0_supplement.err.log
├── m6b_failure_attribution_0_supplement.exit_code.txt
├── m6b_failure_attribution_0_supplement.out.log
├── m6b_failure_attribution_0_supplement.pid
├── m6b_failure_attribution_0_supplement.wrapper.ps1
├── m6b_failure_attribution_0_trace.json
├── m6b_floor_repair_1_verify.json
├── m6b_floor_repair_scope_audit.json
├── m6b_perf_stable_base_1_report.json
├── m6b_poly_company_002_attribution.err.log
├── m6b_poly_company_002_attribution.json
├── m6b_poly_company_002_attribution.out.log
├── m6b_poly_company_002_attribution.pid
├── m6b_poly_company_002_attribution.wrapper.ps1
├── m6b_wrapper_acceptance_20260618_191411_898617.err.log
├── m6b_wrapper_acceptance_20260618_191411_898617.exit_code.txt
├── m6b_wrapper_acceptance_20260618_191411_898617.json
├── m6b_wrapper_acceptance_20260618_191411_898617.out.log
├── m6b_wrapper_acceptance_20260618_191411_898617.wrapper.ps1
├── parallel_runner_probe.json
├── post_wall1c_geography.json
├── run_all_perf2.err.txt
├── run_all_perf2.out.txt
├── selftest_m3f_store.json
├── selftest_recall_semantic_store.json
├── selftest_recall_type_store.json
├── selftest_reinforcement_store.json
├── selftest_store.json
├── selftest_type_store.json
├── semantic_store.json
├── type_store.json
├── wall1b2a_lookback.json
├── wall1c_store_breakdown.json
├── wall1f_write_amplification.json
├── wall1g_sql_write_path_probe.json
├── wall2_recall_cost.json
├── wall2c3_geography.json
├── wall2c_adopt_gate_review.json
├── wall2c_shadow.json
├── wall2c_v2_hybrid_review.json
├── wall3a_online_churn.json
└── wall4a_geography.json
specs/
├── CORPUS-2_real_corpus_program.md
├── M2_arbitration_design.md
├── M3_deposition_design.md
├── M3f_corpus_expansion_design.md
├── M4_frame_stream_design.md
├── M5_speech_design.md
├── M6B_30k_forensic_snapshot_design.md
├── M6B_crossdomain_corpus_1_design.md
├── M6B_crossdomain_corpus_2_design.md
├── M6B_crossdomain_corpus_3_design.md
├── M6B_failure_attribution_0_design.md
├── M6B_failure_attribution_and_overmerge_falsification_design.md
├── M6B_floor_repair_1_design.md
├── M6B_floor_repair_1_verify_design.md
├── M6B_floor_repair_scope_audit_design.md
├── M6B_overmerge_label_audit_0_design.md
├── M6B_overmerge_observation_1_design.md
├── M6B_overmerge_observation_2_design.md
├── M6B_overmerge_preflight_0_design.md
├── M6B_overmerge_preflight_1_design.md
├── M6B_oversplit_attribution_0_design.md
├── M6B_perf_stable_base_1_design.md
├── M6B_poly_company_002_attribution_design.md
├── M6B_scale_deathline_pilot_1_design.md
├── M6B_sense_wall_reachability_1_design.md
├── M6B_sense_wall_reachability_2_design.md
├── M6a_parallel_runner_design.md
├── M6a_perf_wall_design.md
├── M6a_post_wall1c_geography_watch_design.md
├── M6a_profile_drift_design.md
├── M6a_scale_probe_design.md
├── M6a_wall1_storage_design.md
├── M6a_wall1b15_checkpoint_cleanup_design.md
├── M6a_wall1b2a_lookback_probe_design.md
├── M6a_wall1b2b_backend_four_anchors_design.md
├── M6a_wall1b2c_active_window_design.md
├── M6a_wall1b2d_recurrence_externalization_design.md
├── M6a_wall1b_delta_stream_design.md
├── M6a_wall1c_type_store_dirty_surface_delta_design.md
├── M6a_wall1d_type_checksum_manifest_design.md
├── M6a_wall1f_type_store_row_diff_design.md
├── M6a_wall1f_write_amplification_probe_design.md
├── M6a_wall1g_sql_write_path_probe_design.md
├── M6a_wall2_recall_index_design.md
├── M6a_wall2a_recall_exact_index_design.md
├── M6a_wall2b_numpy_hot_path_design.md
├── M6a_wall2c3_current_wall_probe_design.md
├── M6a_wall2c_adopt_design.md
├── M6a_wall2c_adopt_gate_review_design.md
├── M6a_wall2c_shadow_design.md
├── M6a_wall2c_v2_hybrid_review_design.md
├── M6a_wall3a_online_vector_churn_probe_design.md
├── M6a_wall3b_centroid_cache_design.md
├── M6a_wall4a_post3b_geography_watch_design.md
├── M6b_entry1_detached_launcher_design.md
├── M6b_entry1_high_freq_collapse_probe_design.md
├── OBS-1_observatory.md
├── OBS-2_observatory_v1.md
├── OBS-3_observatory_m3.md
├── PROJECT_CONTROL_1_design.md
├── QA-1_answer_cabin.md
├── RUN_ALL_39_effectiveness_audit_design.md
└── TYPE-FORMATION-ONLINE_design.md
theory/
├── LLM成熟库利用.md
├── WIR.md
├── 元寂计划.md
└── 感知层和感知帧的相关讨论.md
weilan/
├── kernel/
│   ├── KERNEL-PRINCIPLE-CONTRACT.md
│   ├── __init__.py
│   ├── carrier.py
│   ├── collapse.py
│   ├── collapse_regroup_path.py
│   ├── cycle.py
│   ├── dry_run.py
│   ├── dynamics.py
│   ├── existence.py
│   ├── guards.py
│   ├── kernel_smoke.py
│   ├── observation_wir_projection.py
│   ├── observation_wir_verifier.py
│   ├── operators.py
│   ├── regroup.py
│   ├── regroup_run.py
│   ├── state.py
│   ├── step.py
│   ├── transition_observation.py
│   └── verified_wir_handoff.py
├── lab/
│   ├── __init__.py
│   ├── ablation_20_8e.py
│   ├── ablation_20_8e_check.py
│   ├── answer_cabin.py
│   ├── arbitration_m2_check.py
│   ├── competition_20_8c_check.py
│   ├── corpus_expansion_m3f_check.py
│   ├── crossdomain_corpus_m6b.py
│   ├── crossdomain_corpus_m6b_2.py
│   ├── crossdomain_corpus_m6b_2_check.py
│   ├── crossdomain_corpus_m6b_3.py
│   ├── crossdomain_corpus_m6b_3_check.py
│   ├── crossdomain_corpus_m6b_check.py
│   ├── crossdomain_wikimedia_collect_m6b.py
│   ├── deposition_m3a_check.py
│   ├── doc_check.py
│   ├── embedding_signal_m2a.py
│   ├── eval_20_8d.py
│   ├── eval_20_8d_check.py
│   ├── frame_stream_m4a_check.py
│   ├── generalization_m1_check.py
│   ├── ingress_20_8a_check.py
│   ├── layout_check.py
│   ├── m6a_compute_profile.py
│   ├── m6a_profile_drift_probe.py
│   ├── m6a_scale_probe.py
│   ├── m6b_30k_forensic_snapshot.py
│   ├── m6b_30k_forensic_snapshot_check.py
│   ├── m6b_crossdomain_corpus_quality_audit.py
│   ├── m6b_entry1_detached_launcher.py
│   ├── m6b_entry1_probe.py
│   ├── m6b_failure_attribution_0.py
│   ├── m6b_failure_attribution_0_check.py
│   ├── m6b_floor_repair_1_check.py
│   ├── m6b_floor_repair_1_verify.py
│   ├── m6b_floor_repair_1_verify_check.py
│   ├── m6b_floor_repair_scope_audit.py
│   ├── m6b_floor_repair_scope_audit_check.py
│   ├── m6b_overmerge_label_audit_0.py
│   ├── m6b_overmerge_label_audit_0_check.py
│   ├── m6b_overmerge_observation_1.py
│   ├── m6b_overmerge_observation_1_check.py
│   ├── m6b_overmerge_observation_2.py
│   ├── m6b_overmerge_observation_2_check.py
│   ├── m6b_overmerge_preflight_0.py
│   ├── m6b_overmerge_preflight_0_check.py
│   ├── m6b_overmerge_preflight_1.py
│   ├── m6b_overmerge_preflight_1_check.py
│   ├── m6b_oversplit_attribution_0.py
│   ├── m6b_oversplit_attribution_0_check.py
│   ├── m6b_perf_stable_base_1.py
│   ├── m6b_perf_stable_base_1_check.py
│   ├── m6b_poly_company_002_attribution.py
│   ├── m6b_poly_company_002_attribution_check.py
│   ├── m6b_sense_wall_reachability_1.py
│   ├── m6b_sense_wall_reachability_1_check.py
│   ├── m6b_sense_wall_reachability_2.py
│   ├── m6b_sense_wall_reachability_2_check.py
│   ├── noise_probe_m5c.py
│   ├── noise_probe_m5c_check.py
│   ├── observatory.py
│   ├── online_type_t1_check.py
│   ├── order_audit_t1_check.py
│   ├── overmerge_audit_20_8f.py
│   ├── overmerge_audit_20_8f_check.py
│   ├── parallel_runner_probe.py
│   ├── post_wall1c_geography_watch.py
│   ├── profile_drift_m6a_check.py
│   ├── project_control_check.py
│   ├── question_m5b_check.py
│   ├── readout_m5a_check.py
│   ├── real_stream_m4c_check.py
│   ├── recall_loop_m4b_check.py
│   ├── recall_m3d_check.py
│   ├── reinforcement_m3e_check.py
│   ├── rules_20_8b_check.py
│   ├── run_all.py
│   ├── storage_backend_wall1a_check.py
│   ├── storage_delta_perf_smoke.py
│   ├── storage_delta_wall1b_check.py
│   ├── type_clusters_m3c_check.py
│   ├── wall1b2a_lookback_probe.py
│   ├── wall1b2c_active_window_check.py
│   ├── wall1b2d_recurrence_externalization_check.py
│   ├── wall1c_store_breakdown_probe.py
│   ├── wall1c_type_store_delta_check.py
│   ├── wall1d_type_checksum_manifest_check.py
│   ├── wall1f_type_store_row_diff_check.py
│   ├── wall1f_write_amplification_probe.py
│   ├── wall1g_sql_write_path_probe.py
│   ├── wall2_recall_cost_probe.py
│   ├── wall2a_recall_exact_index_check.py
│   ├── wall2b_numpy_hot_path_check.py
│   ├── wall2c3_current_wall_probe.py
│   ├── wall2c_adopt_check.py
│   ├── wall2c_adopt_gate_review_check.py
│   ├── wall2c_shadow_check.py
│   ├── wall2c_v2_hybrid_review_check.py
│   ├── wall3a_online_churn_probe.py
│   ├── wall3b_centroid_cache_check.py
│   └── wall4a_post3b_geography_watch.py
├── language_ingress/
│   ├── __init__.py
│   ├── corpus_adapter.py
│   ├── distribution_profile.py
│   ├── embedding_provider.py
│   ├── lexicon_zh.py
│   ├── marker_lexicon.py
│   ├── occurrence_carrier.py
│   ├── role_rules.py
│   ├── sentence_occurrences.py
│   ├── symbolic_field_match.py
│   ├── tokenizer.py
│   └── type_carrier.py
├── memory/
│   ├── __init__.py
│   ├── deposition.py
│   ├── online_type.py
│   ├── storage_backend.py
│   ├── store.py
│   ├── type_clusters.py
│   └── working_frame.py
├── runtime/
│   ├── __init__.py
│   └── scheduler.py
├── semantic_competition/
│   ├── __init__.py
│   ├── neighbor_voting.py
│   ├── recurrence.py
│   └── slot_competition.py
├── speech/
│   ├── __init__.py
│   ├── question.py
│   └── readout.py
├── wir/
│   ├── __init__.py
│   ├── dump.py
│   ├── event.py
│   ├── guard.py
│   ├── kernel_projection.py
│   ├── object.py
│   ├── operator.py
│   ├── relation.py
│   ├── semantic_spine_dump.py
│   ├── semantic_spine_plan.py
│   ├── semantic_spine_state.py
│   ├── semantic_spine_verifier.py
│   ├── state.py
│   └── verifier.py
└── __init__.py
微澜过程代码文件备份/
├── AI.N13b.8b-a.py
├── CARE6.48.py
├── COMPACT-ARCHIVE-RECALL-close.py
├── CONTINUOUS-LEARNING-CYCLE-10.close.py
├── CONTINUOUS-LEARNING-CYCLE-11.close.py
├── DYNAMICS-SEMANTIC-CONSUMPTION-6.close.py
├── GENERAL-STORAGE-CHECKPOINT-close.py
├── INCREMENTAL-RUNTIME-DIRECT-8.py
├── INCREMENTAL-RUNTIME-DIRECT-close-2.py
├── LARGE-CORPUS-GENERALIZATION-7.close.py
├── OUTPUT-FEEDBACK-RUNTIME-9.1.2.py
├── OUTPUT-FEEDBACK-RUNTIME-9.close.py
├── OUTPUT-FEEDBACK-SHADOW-8.close.py
├── RUNTIME-DIRECT-DEEPENING-0.py
├── SCALE-EXPANSION-1.1.2.py
├── VECTOR-DEFAULT-RECALL-1.py
├── WIR-PERF-R2b-3.py
├── WIR-RUNTIME-SPINE-close.py
├── 开发历史.md
└── 说明.txt
.gitattributes
.gitignore
CLAUDE.md
DECISIONS.md
PROJECT_CONTROL.json
REPOSITORY_TREE.md
ROADMAP.md
STATE.md
convert_docx.py
generate_repo_tree.py
元寂计划.md
关于微澜内核的讨论.txt
```
