"""Agent-first verification gate for WeiLan development.

This module checks live invariants directly instead of trusting historical
receipt ready flags. It is intentionally small and fast so an agent can run it
after local edits.
"""

import time
from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseGateDecision
from weilan.kernel.collapse_regroup_path import (
    KernelCollapseRegroupPathConfig,
    apply_kernel_collapse_regroup_path,
)
from weilan.kernel.cycle import KernelCycleInput, build_kernel_competition_field
from weilan.kernel.dynamics import HolderState
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.operators import RegroupContract
from weilan.receipts.runtime_bias_anti_monopoly_guard_7_3 import (
    build_runtime_bias_anti_monopoly_guard_7_3_sample,
)
from weilan.receipts.runtime_bias_next_decision_influence_8_0 import (
    generate_runtime_bias_next_decision_influence_8_0_receipt,
)
from weilan.receipts.runtime_memory_trace_write_9_0 import (
    generate_runtime_memory_trace_write_9_0_receipt,
)
from weilan.receipts.runtime_memory_same_trace_recall_9_1 import (
    generate_runtime_memory_same_trace_recall_9_1_receipt,
)
from weilan.receipts.runtime_memory_derived_bias_handoff_9_2 import (
    generate_runtime_memory_derived_bias_handoff_9_2_receipt,
)
from weilan.receipts.runtime_memory_loop_influence_9_3 import (
    generate_runtime_memory_loop_influence_9_3_receipt,
)
from weilan.receipts.runtime_memory_9_close import (
    generate_runtime_memory_9_close_receipt,
)
from weilan.receipts.percept_frame_10_0 import (
    generate_percept_frame_10_0_receipt,
)
from weilan.receipts.percept_frame_language_input_10_1 import (
    generate_percept_frame_language_input_10_1_receipt,
)
from weilan.receipts.percept_frame_memory_activation_10_2 import (
    generate_percept_frame_memory_activation_10_2_receipt,
)
from weilan.receipts.percept_frame_semantic_state_10_3 import (
    generate_percept_frame_semantic_state_10_3_receipt,
)
from weilan.receipts.percept_frame_runtime_state_10_4 import (
    generate_percept_frame_runtime_state_10_4_receipt,
)
from weilan.receipts.percept_frame_output_residue_10_5 import (
    generate_percept_frame_output_residue_10_5_receipt,
)
from weilan.receipts.percept_frame_10_close import (
    generate_percept_frame_10_close_receipt,
)
from weilan.receipts.output_readout_shadow_11_close import (
    generate_output_readout_shadow_11_close_receipt,
)
from weilan.receipts.feedback_shadow_12_close import (
    generate_feedback_shadow_12_close_receipt,
)
from weilan.receipts.runtime_decision_output_intent_gate_13_close import (
    generate_runtime_decision_output_intent_gate_13_close_receipt,
)
from weilan.receipts.real_output_gate_14_close import (
    generate_real_output_gate_14_close_receipt,
)
from weilan.receipts.closed_loop_effect_15_close import (
    generate_closed_loop_effect_15_close_receipt,
)
from weilan.receipts.wir_incremental_operator_runtime_16_close import (
    generate_wir_incremental_operator_runtime_16_close_receipt,
)
from weilan.receipts.wir_coverage_expansion_17_close import (
    generate_wir_coverage_expansion_17_close_receipt,
)
from weilan.receipts.sensation_frame_reposition_18_0 import (
    generate_sensation_frame_reposition_18_0_receipt,
)
from weilan.receipts.language_ingress_18_1 import (
    generate_language_ingress_18_1_receipt,
)
from weilan.receipts.wir_language_ingress_18_2 import (
    generate_wir_language_ingress_18_2_receipt,
)
from weilan.receipts.language_carrier_builder_18_3 import (
    generate_language_carrier_builder_18_3_receipt,
)
from weilan.receipts.language_carrier_kernel_run_18_4 import (
    generate_language_carrier_kernel_run_18_4_receipt,
)
from weilan.receipts.semantic_deposition_proposal_18_5 import (
    generate_semantic_deposition_proposal_18_5_receipt,
)
from weilan.receipts.runtime_scheduler_seed_18_6 import (
    generate_runtime_scheduler_seed_18_6_receipt,
)
from weilan.receipts.frame_safe_language_observation_to_kernel_18_close import (
    generate_frame_safe_language_observation_to_kernel_18_close_receipt,
)
from weilan.receipts.semantic_deposition_memory_admission_19_0 import (
    generate_semantic_deposition_memory_admission_19_0_receipt,
)
from weilan.receipts.semantic_memory_candidate_record_19_1 import (
    generate_semantic_memory_candidate_record_19_1_receipt,
)
from weilan.receipts.semantic_candidate_store_index_19_2 import (
    generate_semantic_candidate_store_index_19_2_receipt,
)
from weilan.receipts.memory_5_close import generate_memory_5_close_receipt
from weilan.runtime.bias_anti_monopoly import build_runtime_bias_anti_monopoly_signal
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier


@dataclass(frozen=True)
class AgentGateResult:
    gate_id: str
    wir_valid_state_passed: bool
    wir_dangling_relation_blocked: bool
    void_guard_prevents_invalid_holder: bool
    regroup_invalid_distribution_blocked: bool
    anti_monopoly_repeated_promotion_detected: bool
    runtime_bias_8_0_next_decision_influence_ready: bool
    runtime_memory_trace_write_9_0_ready: bool
    runtime_memory_same_trace_recall_9_1_ready: bool
    runtime_memory_derived_bias_handoff_9_2_ready: bool
    runtime_memory_loop_influence_9_3_ready: bool
    runtime_memory_9_close_ready: bool
    percept_frame_10_0_ready: bool
    percept_frame_language_input_slice_10_1_ready: bool
    percept_frame_memory_activation_slice_10_2_ready: bool
    percept_frame_semantic_state_slice_10_3_ready: bool
    percept_frame_runtime_state_slice_10_4_ready: bool
    percept_frame_output_residue_slice_10_5_ready: bool
    percept_frame_10_close_ready: bool
    output_readout_shadow_11_close_ready: bool
    feedback_shadow_12_close_ready: bool
    runtime_decision_output_intent_gate_ready: bool
    real_output_gate_ready: bool
    closed_loop_effect_ready: bool
    wir_incremental_operator_runtime_base_ready: bool
    wir_coverage_expansion_17_close_ready: bool
    sensation_frame_reposition_18_0_ready: bool
    language_observation_bundle_18_1_ready: bool
    wir_language_ingress_18_2_ready: bool
    language_carrier_builder_18_3_ready: bool
    language_carrier_kernel_run_18_4_ready: bool
    semantic_deposition_proposal_18_5_ready: bool
    runtime_scheduler_seed_18_6_ready: bool
    frame_safe_language_observation_to_kernel_18_close_ready: bool
    semantic_deposition_memory_admission_19_0_ready: bool
    semantic_memory_candidate_record_19_1_ready: bool
    semantic_candidate_store_index_19_2_ready: bool
    memory_5_close_machine_chain_ready: bool
    memory_5_close_elapsed_seconds: float
    gate_passed: bool


def _valid_wir_state() -> WirState:
    return WirState(
        objects={
            "carrier:a": WirObject(
                object_id="carrier:a",
                object_type="carrier",
                carrier_key="a",
                q=1.0,
                source="agent_gate",
                signature=("a",),
            ),
            "carrier:b": WirObject(
                object_id="carrier:b",
                object_type="carrier",
                carrier_key="b",
                q=0.0,
                source="agent_gate",
                signature=("b",),
            ),
        },
        relations={
            "relation:a:b": WirRelation(
                relation_id="relation:a:b",
                relation_type="competition_neighbor",
                source_object_id="carrier:a",
                target_object_id="carrier:b",
                strength=1.0,
            )
        },
        events={
            "event:competition": WirEvent(
                event_id="event:competition",
                event_type="competition_readout",
                source_operator="operator:competition",
                input_refs=("carrier:a", "carrier:b"),
                output_refs=("relation:a:b",),
                step_index=1,
            )
        },
        operators={
            "operator:competition": WirOperator(
                operator_id="operator:competition",
                operator_type="competition_operator",
                input_object_types=("carrier",),
                output_object_types=("relation",),
                guard_refs=("guard:void",),
                effect_type="readout",
            )
        },
        guards={
            "guard:void": WirGuard(
                guard_id="guard:void",
                guard_type="VoidGuard",
                expected="carrier+difference+transfer",
                passed=True,
            )
        },
    )


def _dangling_wir_state() -> WirState:
    state = _valid_wir_state()
    state.relations["relation:a:missing"] = WirRelation(
        relation_id="relation:a:missing",
        relation_type="dangling_probe",
        source_object_id="carrier:a",
        target_object_id="carrier:missing",
        strength=1.0,
    )
    return state


def _void_guard_prevents_invalid_holder() -> bool:
    field = build_kernel_competition_field(
        KernelCycleInput(
            cycle_id="agent_gate:void_guard",
            carriers={
                "invalid": Carrier(
                    carrier_key="invalid",
                    carrier_type="probe",
                    q=0.9,
                    signature=(),
                    source_ref="",
                    relations=(),
                    active=True,
                ),
                "valid": Carrier(
                    carrier_key="valid",
                    carrier_type="probe",
                    q=0.1,
                    signature=("valid",),
                    source_ref="agent_gate",
                    relations=("transfer",),
                    active=True,
                ),
            },
            existence_budget=ExistenceBudget(total_q=1.0),
        )
    )
    return field.dominant_carrier_key == "valid" and "invalid" not in field.q_distribution


def _regroup_invalid_distribution_blocked() -> bool:
    carriers = {
        "holder": Carrier(
            carrier_key="holder",
            carrier_type="probe",
            q=0.8,
            signature=("holder",),
            source_ref="agent_gate",
            relations=("dominates",),
            active=True,
        ),
        "other": Carrier(
            carrier_key="other",
            carrier_type="probe",
            q=0.2,
            signature=("other",),
            source_ref="agent_gate",
            relations=("neighbor",),
            active=True,
        ),
    }
    try:
        apply_kernel_collapse_regroup_path(
            step_index=1,
            carriers=carriers,
            holder_state=HolderState(
                holder_key="holder",
                q=0.8,
                dominance_score=0.8,
                persistence_steps=5,
            ),
            collapse_gate_decision=CollapseGateDecision(
                decision_id="agent_gate:collapse",
                holder_key="holder",
                collapse_score=1.0,
                collapse_ready=True,
                competition_should_yield=True,
            ),
            regroup_contract=RegroupContract(
                contract_id="agent_gate:regroup_contract",
                source_holder_key="holder",
            ),
            config=KernelCollapseRegroupPathConfig(
                collapse_release_ratio=0.0,
                regroup_candidate_count=3,
            ),
        )
    except ValueError as exc:
        return "regroup distribution contract" in str(exc)
    return False


def _anti_monopoly_repeated_promotion_detected() -> bool:
    sample = build_runtime_bias_anti_monopoly_guard_7_3_sample()
    adoption_trace = sample["runtime_bias_adoption_trace"]
    trace_view = sample["runtime_bias_adoption_trace_view"]
    signal = build_runtime_bias_anti_monopoly_signal(
        adoption_trace=adoption_trace,
        trace_view=trace_view,
        previous_adoption_traces=(adoption_trace,),
    )
    return signal.repeated_promotion_detected and signal.old_attractor_monopoly_detected


def _runtime_bias_8_0_next_decision_influence_ready() -> bool:
    receipt = generate_runtime_bias_next_decision_influence_8_0_receipt()
    return bool(
        receipt["runtime_bias_next_decision_influence_8_0_ready"]
        and receipt["source_runtime_bias_7_close_ready"]
        and receipt["pressure_readable"]
        and receipt["anti_monopoly_guard_checked"]
        and receipt["influence_within_cap"]
        and receipt["next_decision_candidate_changed"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["output_created"]
    )


def _runtime_memory_trace_write_9_0_ready() -> bool:
    receipt = generate_runtime_memory_trace_write_9_0_receipt()
    return bool(
        receipt["runtime_memory_trace_write_9_0_ready"]
        and receipt["source_runtime_bias_8_0_ready"]
        and receipt["runtime_trace_readable"]
        and receipt["memory_write_candidate_created"]
        and receipt["memory_commit_guard_checked"]
        and receipt["memory_write_performed"]
        and receipt["written_memory_item_source_is_runtime_trace"]
        and not receipt["persistent_external_store_written"]
        and not receipt["recall_performed"]
        and not receipt["derived_bias_returned_to_runtime"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
    )


def _runtime_memory_same_trace_recall_9_1_ready() -> bool:
    receipt = generate_runtime_memory_same_trace_recall_9_1_receipt()
    return bool(
        receipt["runtime_memory_same_trace_recall_9_1_ready"]
        and receipt["source_runtime_memory_trace_write_9_0_ready"]
        and receipt["written_memory_store_readable"]
        and receipt["recall_query_created"]
        and receipt["recall_guard_checked"]
        and receipt["same_trace_lookup_used"]
        and receipt["recalled_trace_candidate_created"]
        and receipt["recalled_trace_source_matches_written_trace"]
        and receipt["recall_performed"]
        and not receipt["candidate_returned_to_runtime"]
        and not receipt["derived_bias_created"]
        and not receipt["derived_bias_returned_to_runtime"]
        and not receipt["next_decision_candidate_influenced_by_recall"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["persistent_external_store_read"]
    )


def _runtime_memory_derived_bias_handoff_9_2_ready() -> bool:
    receipt = generate_runtime_memory_derived_bias_handoff_9_2_receipt()
    return bool(
        receipt["runtime_memory_derived_bias_handoff_9_2_ready"]
        and receipt["source_runtime_memory_same_trace_recall_9_1_ready"]
        and receipt["same_trace_recall_candidate_readable"]
        and receipt["recalled_trace_source_matches_written_trace"]
        and receipt["derived_bias_created"]
        and receipt["derived_bias_source_is_recalled_trace"]
        and receipt["derived_bias_strength_within_cap"]
        and receipt["runtime_bias_handoff_created"]
        and receipt["derived_bias_returned_to_runtime"]
        and receipt["next_runtime_read_allowed"]
        and not receipt["next_decision_candidate_influenced_by_recall"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed_again"]
        and not receipt["output_created"]
        and not receipt["persistent_external_store_read"]
    )


def _runtime_memory_loop_influence_9_3_ready() -> bool:
    receipt = generate_runtime_memory_loop_influence_9_3_receipt()
    return bool(
        receipt["runtime_memory_loop_influence_9_3_ready"]
        and receipt["source_runtime_memory_derived_bias_handoff_9_2_ready"]
        and receipt["derived_bias_handoff_readable"]
        and receipt["derived_bias_read_by_runtime"]
        and receipt["derived_bias_source_is_recalled_trace"]
        and receipt["derived_bias_strength_within_cap"]
        and receipt["anti_monopoly_guard_checked"]
        and receipt["influence_within_cap"]
        and receipt["baseline_next_decision_candidate_ready"]
        and receipt["loop_influenced_next_decision_candidate_ready"]
        and receipt["next_decision_candidate_influenced_by_recall"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed_again"]
        and not receipt["output_created"]
    )


def _runtime_memory_9_close_ready() -> bool:
    receipt = generate_runtime_memory_9_close_receipt()
    return bool(
        receipt["runtime_memory_9_close_ready"]
        and receipt["runtime_memory_minimal_loop_ready"]
        and receipt["source_runtime_memory_loop_influence_9_3_ready"]
        and receipt["runtime_memory_trace_write_9_0_ready"]
        and receipt["runtime_memory_same_trace_recall_9_1_ready"]
        and receipt["runtime_memory_derived_bias_handoff_9_2_ready"]
        and receipt["runtime_memory_loop_influence_9_3_ready"]
        and receipt["runtime_trace_written_to_memory"]
        and receipt["written_memory_item_source_is_runtime_trace"]
        and receipt["recall_reads_same_trace"]
        and receipt["derived_bias_returns_to_runtime"]
        and receipt["derived_bias_read_by_runtime"]
        and receipt["loop_candidate_influenced_by_recall"]
        and receipt["candidate_score_changed"]
        and receipt["same_source_trace_preserved_across_loop"]
        and not receipt["receipt_sample_chain_used_as_loop"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed_again"]
        and not receipt["persistent_external_store_written"]
        and not receipt["persistent_external_store_read"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
    )


def _percept_frame_10_0_ready() -> bool:
    receipt = generate_percept_frame_10_0_receipt()
    return bool(
        receipt["percept_frame_10_0_ready"]
        and receipt["source_runtime_memory_9_close_ready"]
        and receipt["source_runtime_memory_minimal_loop_ready"]
        and receipt["percept_frame_created"]
        and receipt["required_slices_present"]
        and receipt["language_first"]
        and receipt["language_input_slice_ready"]
        and receipt["memory_activation_slice_ready"]
        and receipt["semantic_state_slice_ready"]
        and receipt["runtime_state_slice_ready"]
        and receipt["output_residue_slice_ready"]
        and receipt["all_slices_payload_ref_only"]
        and receipt["frame_guard_checked"]
        and receipt["current_frame_participation_preserved"]
        and receipt["memory_activation_within_budget"]
        and receipt["competition_loop_preserved"]
        and not receipt["memory_bias_blocks_current_frame"]
        and not receipt["memory_bias_forces_next_frame"]
        and not receipt["next_frame_candidate_created"]
        and not receipt["output_readout_started"]
        and not receipt["feedback_controller_started"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["output_intent_created"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
    )


def _percept_frame_language_input_slice_10_1_ready() -> bool:
    receipt = generate_percept_frame_language_input_10_1_receipt()
    return bool(
        receipt["percept_frame_language_input_slice_10_1_ready"]
        and receipt["source_percept_frame_10_0_ready"]
        and receipt["source_percept_frame_created"]
        and receipt["language_input_slice_readable"]
        and receipt["language_input_grounding_created"]
        and receipt["language_input_grounded_slice_ready"]
        and receipt["language_input_grounded_as_current_frame_difference"]
        and receipt["language_input_payload_ref_only"]
        and receipt["current_frame_participation_preserved"]
        and not receipt["language_input_treated_as_external_command"]
        and not receipt["language_input_treated_as_output_request"]
        and not receipt["language_input_treated_as_runtime_instruction"]
        and not receipt["language_input_forces_next_frame"]
        and not receipt["next_frame_candidate_created"]
        and not receipt["output_readout_started"]
        and not receipt["feedback_controller_started"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["output_intent_created"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
    )


def _percept_frame_memory_activation_slice_10_2_ready() -> bool:
    receipt = generate_percept_frame_memory_activation_10_2_receipt()
    return bool(
        receipt["percept_frame_memory_activation_slice_10_2_ready"]
        and receipt["source_percept_frame_language_input_slice_10_1_ready"]
        and receipt["memory_activation_slice_readable"]
        and receipt["memory_activation_grounding_created"]
        and receipt["memory_activation_grounded_slice_ready"]
        and receipt["memory_activation_grounded_as_frame_history_trace"]
        and receipt["memory_activation_payload_ref_only"]
        and receipt["memory_activation_source_runtime_trace_preserved"]
        and receipt["memory_activation_within_budget"]
        and receipt["current_frame_participation_preserved"]
        and receipt["competition_loop_preserved"]
        and not receipt["memory_activation_treated_as_external_database_value"]
        and not receipt["memory_activation_treated_as_external_controller"]
        and not receipt["memory_activation_overrides_language_input"]
        and not receipt["memory_activation_blocks_current_frame"]
        and not receipt["memory_activation_forces_next_frame"]
        and not receipt["next_frame_candidate_created"]
        and not receipt["output_readout_started"]
        and not receipt["feedback_controller_started"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["output_intent_created"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
    )


def _percept_frame_semantic_state_slice_10_3_ready() -> bool:
    receipt = generate_percept_frame_semantic_state_10_3_receipt()
    return bool(
        receipt["percept_frame_semantic_state_slice_10_3_ready"]
        and receipt["source_percept_frame_memory_activation_slice_10_2_ready"]
        and receipt["semantic_state_slice_readable"]
        and receipt["semantic_state_grounding_created"]
        and receipt["semantic_state_grounded_slice_ready"]
        and receipt["semantic_state_grounded_as_frame_semantic_context"]
        and receipt["semantic_state_payload_ref_only"]
        and receipt["semantic_state_source_ref_preserved"]
        and receipt["current_frame_participation_preserved"]
        and receipt["competition_loop_preserved"]
        and not receipt["semantic_state_treated_as_external_truth"]
        and not receipt["semantic_state_treated_as_corpus_read"]
        and not receipt["semantic_state_treated_as_vector_result"]
        and not receipt["semantic_state_treated_as_runtime_decision"]
        and not receipt["semantic_state_overrides_language_input"]
        and not receipt["semantic_state_overrides_memory_activation"]
        and not receipt["semantic_state_forces_next_frame"]
        and not receipt["next_frame_candidate_created"]
        and not receipt["output_readout_started"]
        and not receipt["feedback_controller_started"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["output_intent_created"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
    )


def _percept_frame_runtime_state_slice_10_4_ready() -> bool:
    receipt = generate_percept_frame_runtime_state_10_4_receipt()
    return bool(
        receipt["percept_frame_runtime_state_slice_10_4_ready"]
        and receipt["source_percept_frame_semantic_state_slice_10_3_ready"]
        and receipt["runtime_state_slice_readable"]
        and receipt["runtime_state_grounding_created"]
        and receipt["runtime_state_grounded_slice_ready"]
        and receipt["runtime_state_grounded_as_frame_runtime_candidate_trace"]
        and receipt["runtime_state_payload_ref_only"]
        and receipt["runtime_state_source_runtime_trace_preserved"]
        and receipt["current_frame_participation_preserved"]
        and receipt["competition_loop_preserved"]
        and not receipt["runtime_state_treated_as_runtime_decision"]
        and not receipt["runtime_state_treated_as_execution_instruction"]
        and not receipt["runtime_state_treated_as_output_intent"]
        and not receipt["runtime_state_changes_next_decision_candidate"]
        and not receipt["runtime_state_creates_next_frame_candidate"]
        and not receipt["runtime_state_overrides_language_input"]
        and not receipt["runtime_state_overrides_memory_activation"]
        and not receipt["runtime_state_overrides_semantic_state"]
        and not receipt["next_frame_candidate_created"]
        and not receipt["output_readout_started"]
        and not receipt["feedback_controller_started"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["output_intent_created"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
    )


def _percept_frame_output_residue_slice_10_5_ready() -> bool:
    receipt = generate_percept_frame_output_residue_10_5_receipt()
    return bool(
        receipt["percept_frame_output_residue_slice_10_5_ready"]
        and receipt["source_percept_frame_runtime_state_slice_10_4_ready"]
        and receipt["output_residue_slice_readable"]
        and receipt["output_residue_grounding_created"]
        and receipt["output_residue_grounded_slice_ready"]
        and receipt["output_residue_grounded_as_empty_frame_residue"]
        and receipt["output_residue_payload_ref_only"]
        and receipt["output_residue_source_ref_preserved"]
        and receipt["output_residue_marks_no_prior_output"]
        and receipt["current_frame_participation_preserved"]
        and receipt["competition_loop_preserved"]
        and not receipt["output_residue_treated_as_output_readout"]
        and not receipt["output_residue_treated_as_shadow_readout"]
        and not receipt["output_residue_treated_as_output_intent"]
        and not receipt["output_residue_treated_as_real_output"]
        and not receipt["output_residue_requests_output"]
        and not receipt["output_residue_consumes_runtime_candidate"]
        and not receipt["output_residue_opens_feedback"]
        and not receipt["next_frame_candidate_created"]
        and not receipt["output_readout_started"]
        and not receipt["shadow_readout_started"]
        and not receipt["feedback_controller_started"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["output_intent_created"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
    )


def _percept_frame_10_close_ready() -> bool:
    receipt = generate_percept_frame_10_close_receipt()
    return bool(
        receipt["percept_frame_10_close_ready"]
        and receipt["source_percept_frame_output_residue_slice_10_5_ready"]
        and receipt["percept_frame_10_0_ready"]
        and receipt["percept_frame_language_input_slice_10_1_ready"]
        and receipt["percept_frame_memory_activation_slice_10_2_ready"]
        and receipt["percept_frame_semantic_state_slice_10_3_ready"]
        and receipt["percept_frame_runtime_state_slice_10_4_ready"]
        and receipt["percept_frame_output_residue_slice_10_5_ready"]
        and receipt["percept_frame_created"]
        and receipt["language_input_slice_ready"]
        and receipt["memory_activation_slice_ready"]
        and receipt["semantic_state_slice_ready"]
        and receipt["runtime_state_slice_ready"]
        and receipt["output_residue_slice_ready"]
        and receipt["all_slices_payload_ref_only"]
        and receipt["all_required_slices_grounded"]
        and receipt["language_input_grounded_as_current_frame_difference"]
        and receipt["memory_activation_grounded_as_frame_history_trace"]
        and receipt["semantic_state_grounded_as_frame_semantic_context"]
        and receipt["runtime_state_grounded_as_frame_runtime_candidate_trace"]
        and receipt["output_residue_grounded_as_empty_frame_residue"]
        and receipt["output_residue_marks_no_prior_output"]
        and receipt["frame_read_boundary_complete"]
        and receipt["future_output_must_read_from_frame"]
        and receipt["scattered_runtime_memory_semantic_output_reads_blocked"]
        and receipt["current_frame_participation_preserved"]
        and receipt["competition_loop_preserved"]
        and not receipt["next_frame_candidate_created"]
        and not receipt["output_readout_started"]
        and not receipt["shadow_readout_started"]
        and not receipt["feedback_controller_started"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["output_intent_created"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
    )


def _output_readout_shadow_11_close_ready() -> bool:
    receipt = generate_output_readout_shadow_11_close_receipt()
    return bool(
        receipt["output_readout_shadow_11_close_ready"]
        and receipt["output_readout_shadow_ready"]
        and receipt["source_percept_frame_10_close_ready"]
        and receipt["frame_read_boundary_complete"]
        and receipt["all_required_slices_grounded"]
        and receipt["future_output_must_read_from_frame"]
        and receipt["scattered_runtime_memory_semantic_output_reads_blocked"]
        and receipt["readout_source_is_frame"]
        and receipt["output_shadow_readout_created"]
        and receipt["shadow_trace_evidence_recorded"]
        and receipt["all_shadow_reads_payload_ref_only"]
        and receipt["language_input_shadow_read"]
        and receipt["memory_activation_shadow_read"]
        and receipt["semantic_state_shadow_read"]
        and receipt["runtime_state_shadow_read"]
        and receipt["output_residue_shadow_read"]
        and not receipt["scattered_runtime_read_used"]
        and not receipt["scattered_memory_read_used"]
        and not receipt["scattered_semantic_read_used"]
        and not receipt["scattered_output_read_used"]
        and not receipt["output_readout_started"]
        and receipt["shadow_readout_started"]
        and not receipt["feedback_controller_started"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["output_intent_created"]
        and not receipt["real_output_created"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
    )


def _feedback_shadow_12_close_ready() -> bool:
    receipt = generate_feedback_shadow_12_close_receipt()
    return bool(
        receipt["feedback_shadow_12_close_ready"]
        and receipt["feedback_shadow_ready"]
        and receipt["source_output_readout_shadow_11_close_ready"]
        and receipt["source_output_readout_shadow_ready"]
        and receipt["feedback_source_is_shadow_readout"]
        and receipt["feedback_source_is_frame"]
        and receipt["feedback_as_frame_slice"]
        and receipt["feedback_payload_ref_only"]
        and receipt["shadow_trace_evidence_recorded"]
        and receipt["feedback_readiness_perturbation_candidate_created"]
        and receipt["feedback_targets_next_frame_candidate_layer"]
        and receipt["perturbation_within_cap"]
        and not receipt["feedback_changes_current_runtime_candidate"]
        and not receipt["feedback_overrides_competition"]
        and not receipt["next_frame_candidate_created"]
        and not receipt["output_readout_started"]
        and receipt["shadow_readout_started"]
        and not receipt["feedback_controller_started"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["output_intent_created"]
        and not receipt["real_output_created"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
    )


def _runtime_decision_output_intent_gate_ready() -> bool:
    receipt = generate_runtime_decision_output_intent_gate_13_close_receipt()
    return bool(
        receipt["runtime_decision_output_intent_gate_ready"]
        and receipt["source_percept_frame_10_close_ready"]
        and receipt["source_output_readout_shadow_11_close_ready"]
        and receipt["source_output_readout_shadow_ready"]
        and receipt["source_feedback_shadow_12_close_ready"]
        and receipt["source_feedback_shadow_ready"]
        and receipt["source_bundle_ready"]
        and receipt["output_intent_created_under_gate"]
        and receipt["output_intent_created"]
        and receipt["intent_source_is_frame"]
        and receipt["intent_source_is_shadow_readout"]
        and receipt["intent_source_is_feedback_shadow"]
        and receipt["intent_source_is_wir_operator"]
        and receipt["intent_source_wir_guard_refs_present"]
        and receipt["intent_source_wir_event_refs_present"]
        and receipt["operator_authority_verified"]
        and receipt["wir_state_structurally_valid"]
        and receipt["wir_reference_closure_valid"]
        and receipt["wir_guard_contracts_passed"]
        and receipt["intent_guard_trace_ready"]
        and not receipt["runtime_direct_intent_without_wir"]
        and not receipt["scattered_runtime_read_used"]
        and not receipt["scattered_memory_read_used"]
        and not receipt["scattered_semantic_read_used"]
        and not receipt["scattered_output_read_used"]
        and not receipt["feedback_changes_current_runtime_candidate"]
        and not receipt["feedback_overrides_competition"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["feedback_controller_started"]
        and not receipt["real_output_created"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
    )


def _real_output_gate_ready() -> bool:
    receipt = generate_real_output_gate_14_close_receipt()
    return bool(
        receipt["real_output_gate_ready"]
        and receipt["source_percept_frame_10_close_ready"]
        and receipt["source_output_readout_shadow_11_close_ready"]
        and receipt["source_output_readout_shadow_ready"]
        and receipt["source_feedback_shadow_12_close_ready"]
        and receipt["source_feedback_shadow_ready"]
        and receipt["source_runtime_decision_output_intent_gate_ready"]
        and receipt["output_intent_ready"]
        and receipt["frame_guard_trace_ready"]
        and receipt["real_output_source_is_wir_authorized_intent"]
        and receipt["real_output_created_under_gate"]
        and receipt["real_output_created"]
        and receipt["output_created"]
        and not receipt["runtime_direct_output_without_intent"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["feedback_controller_started"]
        and not receipt["feedback_captured"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
        and not receipt["scale_reentry_started"]
    )


def _closed_loop_effect_ready() -> bool:
    receipt = generate_closed_loop_effect_15_close_receipt()
    return bool(
        receipt["closed_loop_effect_ready"]
        and receipt["source_real_output_gate_ready"]
        and receipt["source_percept_frame_10_close_ready"]
        and receipt["source_runtime_decision_output_intent_gate_ready"]
        and receipt["real_output_created_under_gate"]
        and receipt["real_output_created"]
        and receipt["output_created"]
        and receipt["feedback_captured_from_real_output"]
        and receipt["feedback_captured"]
        and receipt["feedback_enters_next_frame"]
        and receipt["feedback_return_source_is_wir_authorized_output"]
        and receipt["feedback_return_enters_verified_frame"]
        and receipt["next_round_candidate_layer_changed"]
        and receipt["next_round_differs_from_baseline"]
        and receipt["feedback_candidate_score"] > receipt["baseline_candidate_score"]
        and receipt["next_round_wir_diff_created"]
        and receipt["wir_state_structurally_valid"]
        and receipt["wir_reference_closure_valid"]
        and receipt["wir_guard_contracts_passed"]
        and not receipt["feedback_overrides_competition"]
        and not receipt["feedback_controller_started"]
        and not receipt["runtime_decision_finalized"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_write_performed"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
        and not receipt["scale_reentry_started"]
    )


def _wir_incremental_operator_runtime_base_ready() -> bool:
    receipt = generate_wir_incremental_operator_runtime_16_close_receipt()
    return bool(
        receipt["wir_incremental_operator_runtime_base_ready"]
        and receipt["source_closed_loop_effect_ready"]
        and receipt["memory_incremental_update_ready"]
        and receipt["short_family_slow_attractor_update_created"]
        and receipt["wir_operator_reads_verified_state"]
        and receipt["wir_operator_id"]
        and receipt["wir_event_id"]
        and receipt["wir_guard_id"]
        and receipt["wir_state_diff_created"]
        and receipt["local_incremental_update_used"]
        and receipt["full_replay_avoided"]
        and receipt["dump_verifier_passed"]
        and receipt["object_count_not_drifted"]
        and receipt["state_object_count"] == receipt["expected_object_count"]
        and receipt["state_relation_count"] == receipt["expected_relation_count"]
        and not receipt["raw_text_leak"]
        and not receipt["runtime_execution_unbounded"]
        and not receipt["feedback_controller_started"]
        and not receipt["memory_non_wir_update_used"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["frontend_started"]
        and not receipt["scale_reentry_started"]
        and not receipt["self_modification_performed"]
    )


def _wir_coverage_expansion_17_close_ready() -> bool:
    receipt = generate_wir_coverage_expansion_17_close_receipt()
    return bool(
        receipt["wir_coverage_expansion_17_close_ready"]
        and receipt["source_closed_loop_effect_ready"]
        and receipt["source_wir_incremental_operator_runtime_base_ready"]
        and receipt["wir_coverage_expansion_17_0_ready"]
        and receipt["wir_coverage_expansion_17_1_ready"]
        and receipt["wir_coverage_expansion_17_2_ready"]
        and receipt["wir_coverage_expansion_17_3_ready"]
        and receipt["wir_coverage_expansion_17_4_ready"]
        and receipt["feedback_to_next_frame_wir_boundary_defined"]
        and receipt["semantic_attractor_export_wir_boundary_defined"]
        and receipt["corpus_ingress_wir_boundary_defined"]
        and receipt["corpus_payload_ref_only"]
        and receipt["corpus_enters_verified_frame_slice"]
        and receipt["vector_evidence_wir_boundary_defined"]
        and receipt["vector_score_bounded_as_evidence"]
        and receipt["vector_score_ref_only"]
        and receipt["vector_score_enters_verified_frame_slice"]
        and receipt["vector_score_projects_to_bounded_pressure"]
        and receipt["all_wir_states_verified"]
        and receipt["all_dump_verifiers_passed"]
        and receipt["all_operator_refs_present"]
        and receipt["total_wir_state_object_count"] == receipt["expected_total_wir_state_object_count"]
        and receipt["total_wir_state_relation_count"] == receipt["expected_total_wir_state_relation_count"]
        and not receipt["external_content_bypasses_frame_guard"]
        and not receipt["external_content_treated_as_truth"]
        and not receipt["semantic_export_treated_as_external_truth"]
        and not receipt["semantic_export_reads_corpus"]
        and not receipt["semantic_export_reads_vector"]
        and not receipt["corpus_text_materialized"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["retrieval_started"]
        and not receipt["vector_score_treated_as_truth"]
        and not receipt["vector_score_value_materialized"]
        and not receipt["vector_score_creates_runtime_decision"]
        and not receipt["vector_score_creates_output_intent"]
        and not receipt["vector_score_creates_real_output"]
        and not receipt["runtime_execution_started"]
        and not receipt["feedback_controller_started"]
        and not receipt["output_intent_created_by_17x"]
        and not receipt["real_output_created_by_17x"]
        and not receipt["memory_write_performed"]
        and not receipt["semantic_memory_mutated"]
        and not receipt["frontend_started"]
        and not receipt["scale_reentry_started"]
        and not receipt["self_modification_performed"]
    )


def _sensation_frame_reposition_18_0_ready() -> bool:
    receipt = generate_sensation_frame_reposition_18_0_receipt()
    return bool(
        receipt["sensation_frame_reposition_18_0_ready"]
        and receipt["source_wir_coverage_expansion_17_close_ready"]
        and receipt["sensation_frame_contract_defined"]
        and receipt["sensation_quantum_contract_defined"]
        and receipt["text_enters_as_language_sensation"]
        and receipt["language_sensation_payload_ref_only"]
        and receipt["sensation_frame_language_only_before_multisensor"]
        and not receipt["library_output_enters_sensation_frame"]
        and receipt["library_output_is_observation_evidence"]
        and receipt["existing_percept_frame_10x_repositioned_as_working_frame"]
        and receipt["existing_10x_read_boundary_compat_preserved"]
        and receipt["sensation_frame_projects_to_working_frame_language_slice"]
        and receipt["projected_working_frame_language_slice_ready"]
        and not receipt["language_sensation_treated_as_external_command"]
        and not receipt["language_sensation_treated_as_semantic_truth"]
        and not receipt["language_sensation_treated_as_memory"]
        and not receipt["language_sensation_treated_as_runtime_instruction"]
        and not receipt["language_sensation_treated_as_output_request"]
        and not receipt["wir_language_ingress_created"]
        and not receipt["language_derived_carriers_created"]
        and not receipt["kernel_run_started"]
        and not receipt["semantic_deposition_proposal_created"]
        and not receipt["memory_write_performed"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
    )


def _language_observation_bundle_18_1_ready() -> bool:
    receipt = generate_language_ingress_18_1_receipt()
    return bool(
        receipt["language_observation_bundle_ready"]
        and receipt["source_sensation_frame_reposition_18_0_ready"]
        and receipt["source_is_sensation_frame"]
        and receipt["source_working_frame_language_slice_ready"]
        and receipt["tokenizer_span_offset_evidence_ref_created"]
        and receipt["offset_lineage_ref_created"]
        and receipt["token_count"] > 0
        and receipt["span_count"] > 0
        and receipt["optional_embedding_vector_evidence_slot_defined"]
        and not receipt["optional_embedding_vector_evidence_ref_created"]
        and receipt["optional_retrieval_candidate_slot_defined"]
        and not receipt["optional_retrieval_candidate_ref_created"]
        and receipt["optional_parser_evidence_slot_defined"]
        and not receipt["optional_parser_evidence_ref_created"]
        and receipt["optional_logprob_uncertainty_slot_defined"]
        and not receipt["optional_logprob_uncertainty_ref_created"]
        and receipt["payload_ref_only_design_preserved"]
        and not receipt["library_output_enters_sensation_frame"]
        and not receipt["raw_text_materialized"]
        and not receipt["token_text_materialized"]
        and not receipt["embedding_vector_materialized"]
        and not receipt["parser_label_materialized"]
        and not receipt["retrieval_result_materialized"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["memory_write_performed"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["wir_language_ingress_created"]
        and not receipt["language_derived_carriers_created"]
        and not receipt["kernel_run_started"]
    )


def _wir_language_ingress_18_2_ready() -> bool:
    receipt = generate_wir_language_ingress_18_2_receipt()
    return bool(
        receipt["wir_language_ingress_ready"]
        and receipt["source_language_observation_bundle_18_1_ready"]
        and receipt["language_observation_wir_object_created"]
        and receipt["token_span_evidence_wir_object_created"]
        and receipt["offset_lineage_wir_relation_created"]
        and receipt["language_ingress_wir_event_created"]
        and receipt["language_ingress_guard_refs_present"]
        and receipt["wir_language_ingress_state_structurally_valid"]
        and receipt["wir_language_ingress_dump_verifier_passed"]
        and receipt["language_ingress_wir_operator_id"]
        and receipt["language_ingress_wir_event_id"]
        and receipt["language_ingress_wir_guard_id"]
        and receipt["state_object_count"] == receipt["expected_object_count"]
        and receipt["state_relation_count"] == receipt["expected_relation_count"]
        and receipt["optional_embedding_vector_slot_wir_object_created"]
        and receipt["optional_retrieval_candidate_slot_wir_object_created"]
        and receipt["optional_parser_slot_wir_object_created"]
        and receipt["optional_logprob_uncertainty_slot_wir_object_created"]
        and not receipt["optional_embedding_vector_evidence_ref_wir_object_created"]
        and not receipt["optional_retrieval_candidate_ref_wir_object_created"]
        and not receipt["optional_parser_evidence_ref_wir_object_created"]
        and not receipt["optional_logprob_uncertainty_ref_wir_object_created"]
        and not receipt["raw_text_materialized"]
        and not receipt["token_text_materialized"]
        and not receipt["embedding_vector_materialized"]
        and not receipt["parser_label_materialized"]
        and not receipt["retrieval_result_materialized"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["carrier_object_created"]
        and not receipt["semantic_object_created"]
        and not receipt["language_derived_carriers_created"]
        and not receipt["kernel_run_started"]
        and not receipt["memory_write_performed"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
    )


def _language_carrier_builder_18_3_ready() -> bool:
    receipt = generate_language_carrier_builder_18_3_receipt()
    return bool(
        receipt["language_derived_carrier_builder_ready"]
        and receipt["source_wir_language_ingress_18_2_ready"]
        and receipt["language_derived_carrier_set_created"]
        and receipt["carrier_count"] > 0
        and receipt["carrier_count_gt_zero"]
        and receipt["carrier_source_refs_present"]
        and receipt["carrier_q_normalized"]
        and receipt["carrier_q_conserved"]
        and receipt["carrier_payload_ref_only"]
        and receipt["carrier_void_guard_passed"]
        and receipt["q_initialization_mode"] == "uniform_conserved_existence_budget"
        and receipt["optional_embedding_slot_preserved"]
        and not receipt["embedding_evidence_ref_consumed"]
        and not receipt["carrier_raw_text_materialized"]
        and not receipt["carrier_token_text_materialized"]
        and not receipt["llm_label_used_as_semantic_identity"]
        and not receipt["embedding_similarity_used_as_semantic_identity"]
        and not receipt["language_carriers_treated_as_semantic_identity"]
        and not receipt["stable_semantic_identity_created"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["semantic_deposition_proposal_created"]
        and not receipt["memory_write_performed"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["kernel_run_started"]
        and not receipt["kernel_trace_from_language_carriers_created"]
    )


def _language_carrier_kernel_run_18_4_ready() -> bool:
    receipt = generate_language_carrier_kernel_run_18_4_receipt()
    return bool(
        receipt["language_carrier_kernel_run_ready"]
        and receipt["source_language_carrier_builder_18_3_ready"]
        and receipt["language_carriers_enter_kernel"]
        and receipt["kernel_competition_created"]
        and receipt["kernel_transition_from_language_carriers_created"]
        and receipt["kernel_next_competition_evidence_created"]
        and not receipt["kernel_collapse_regroup_applied"]
        and receipt["kernel_q_conserved"]
        and receipt["kernel_void_boundary_valid"]
        and receipt["kernel_observation_projected_to_wir"]
        and receipt["kernel_wir_projection_dump_verifier_passed"]
        and receipt["kernel_wir_projection_operator_id"]
        and receipt["kernel_wir_projection_event_id"]
        and receipt["kernel_wir_projection_guard_id"]
        and receipt["kernel_wir_projection_state_object_count"] == receipt["kernel_wir_projection_expected_object_count"]
        and receipt["kernel_wir_projection_state_relation_count"] == receipt["kernel_wir_projection_expected_relation_count"]
        and not receipt["semantic_binding_created_before_kernel_trace"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["semantic_deposition_proposal_created"]
        and not receipt["memory_write_performed"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["feedback_controller_started"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
    )


def _semantic_deposition_proposal_18_5_ready() -> bool:
    receipt = generate_semantic_deposition_proposal_18_5_receipt()
    return bool(
        receipt["semantic_deposition_proposal_ready"]
        and receipt["source_language_carrier_kernel_run_18_4_ready"]
        and receipt["proposal_source_observation_ref_present"]
        and receipt["proposal_source_wir_ingress_ref_present"]
        and receipt["proposal_source_carrier_set_ref_present"]
        and receipt["proposal_kernel_trace_ref_present"]
        and receipt["proposal_kernel_trace_ref_kind"] == "kernel_transition_evidence"
        and not receipt["proposal_kernel_regroup_ref_present"]
        and receipt["proposal_kernel_next_competition_ref_present"]
        and receipt["proposal_q_conservation_ref_present"]
        and receipt["proposal_wir_state_verified"]
        and receipt["proposal_wir_dump_verifier_passed"]
        and receipt["proposal_wir_projection_operator_id"]
        and receipt["proposal_wir_projection_event_id"]
        and receipt["proposal_wir_projection_guard_id"]
        and receipt["proposal_wir_projection_state_object_count"] == receipt["proposal_wir_projection_expected_object_count"]
        and receipt["proposal_wir_projection_state_relation_count"] == receipt["proposal_wir_projection_expected_relation_count"]
        and receipt["semantic_deposition_requires_kernel_trace"]
        and receipt["semantic_binding_without_kernel_trace_blocked"]
        and not receipt["single_trace_creates_stable_attractor"]
        and receipt["memory_receives_only_wir_verified_deposition_candidate"]
        and receipt["memory_candidate_boundary_defined"]
        and not receipt["memory_candidate_written"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["stable_semantic_memory_write_performed"]
        and not receipt["memory_write_performed"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
    )


def _runtime_scheduler_seed_18_6_ready() -> bool:
    receipt = generate_runtime_scheduler_seed_18_6_receipt()
    return bool(
        receipt["runtime_scheduler_seed_ready"]
        and receipt["source_semantic_deposition_proposal_ready"]
        and receipt["runtime_schedule_proposal_created"]
        and receipt["schedule_references_verified_wir_operators"]
        and receipt["schedule_references_guards"]
        and receipt["schedule_references_input_refs"]
        and receipt["schedule_step_count_gt_zero"]
        and receipt["referenced_operator_count"] >= 3
        and receipt["referenced_event_count"] >= 3
        and receipt["referenced_guard_count"] >= 3
        and receipt["referenced_input_ref_count"] >= 6
        and receipt["runtime_direct_execution_not_opened"]
        and not receipt["runtime_dispatch_started"]
        and not receipt["runtime_direct_execution_started"]
        and not receipt["runtime_execution_started"]
        and not receipt["memory_candidate_written"]
        and not receipt["memory_write_performed"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["stable_semantic_memory_write_performed"]
        and not receipt["output_created"]
        and not receipt["feedback_controller_started"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["self_modification_performed"]
    )


def _frame_safe_language_observation_to_kernel_18_close_ready() -> bool:
    receipt = generate_frame_safe_language_observation_to_kernel_18_close_receipt()
    return bool(
        receipt["frame_safe_language_observation_to_kernel_18_close_ready"]
        and receipt["all_18x_substages_completed"]
        and receipt["mock_chain_end_to_end_verified"]
        and receipt["sensation_frame_contract_defined"]
        and receipt["text_enters_as_language_sensation"]
        and receipt["language_observation_bundle_ready"]
        and receipt["wir_language_ingress_ready"]
        and receipt["language_derived_carrier_builder_ready"]
        and receipt["language_carriers_enter_kernel"]
        and receipt["kernel_trace_from_language_carriers_created"]
        and receipt["kernel_next_competition_evidence_created"]
        and receipt["semantic_deposition_proposal_ready"]
        and receipt["runtime_scheduler_seed_ready"]
        and receipt["source_lineage_continuous"]
        and receipt["wir_operator_guard_input_refs_continuous"]
        and receipt["semantic_deposition_references_kernel_trace"]
        and receipt["memory_receives_only_wir_verified_deposition_candidate"]
        and receipt["memory_candidate_boundary_defined"]
        and not receipt["llm_label_creates_semantic_binding"]
        and not receipt["embedding_score_creates_semantic_identity"]
        and not receipt["retrieval_result_creates_runtime_decision"]
        and not receipt["language_sensation_treated_as_semantic_truth"]
        and not receipt["library_output_enters_sensation_frame"]
        and not receipt["raw_text_materialized"]
        and not receipt["token_text_materialized"]
        and not receipt["embedding_vector_materialized"]
        and not receipt["parser_label_materialized"]
        and not receipt["retrieval_result_materialized"]
        and not receipt["language_carriers_treated_as_semantic_identity"]
        and not receipt["stable_semantic_identity_created"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["stable_semantic_memory_write_performed"]
        and not receipt["kernel_collapse_regroup_applied"]
        and not receipt["memory_candidate_written"]
        and not receipt["memory_write_performed"]
        and not receipt["runtime_dispatch_started"]
        and not receipt["runtime_direct_execution_started"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["feedback_controller_started"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["self_modification_performed"]
    )


def _semantic_deposition_memory_admission_19_0_ready() -> bool:
    receipt = generate_semantic_deposition_memory_admission_19_0_receipt()
    return bool(
        receipt["semantic_deposition_memory_admission_19_0_ready"]
        and receipt["source_semantic_deposition_proposal_18_5_ready"]
        and receipt["source_proposal_ref_present"]
        and receipt["source_memory_candidate_boundary_defined"]
        and receipt["source_kernel_trace_ref_present"]
        and receipt["source_wir_ingress_ref_present"]
        and receipt["source_carrier_set_ref_present"]
        and receipt["source_q_conservation_ref_present"]
        and receipt["source_language_lineage_ref_present"]
        and receipt["semantic_memory_candidate_admission_created"]
        and receipt["admission_payload_ref_only"]
        and receipt["admission_append_only_required"]
        and receipt["admission_wir_projected"]
        and receipt["admission_wir_projection_verified"]
        and receipt["admission_wir_projection_state_object_count"]
        == receipt["admission_wir_projection_expected_object_count"]
        and receipt["admission_wir_projection_state_relation_count"]
        == receipt["admission_wir_projection_expected_relation_count"]
        and not receipt["memory_record_created"]
        and not receipt["memory_store_written"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["stable_semantic_memory_write_performed"]
        and not receipt["memory_write_performed"]
        and not receipt["recall_started"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["feedback_controller_started"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["self_modification_performed"]
    )


def _semantic_memory_candidate_record_19_1_ready() -> bool:
    receipt = generate_semantic_memory_candidate_record_19_1_receipt()
    return bool(
        receipt["semantic_memory_candidate_record_19_1_ready"]
        and receipt["source_semantic_deposition_memory_admission_19_0_ready"]
        and receipt["source_admission_ref_present"]
        and receipt["source_proposal_ref_present"]
        and receipt["source_kernel_trace_ref_present"]
        and receipt["source_wir_ingress_ref_present"]
        and receipt["source_carrier_set_ref_present"]
        and receipt["source_q_conservation_ref_present"]
        and receipt["source_language_lineage_ref_present"]
        and receipt["semantic_memory_candidate_record_created"]
        and receipt["candidate_record_payload_ref_only"]
        and receipt["candidate_record_append_only"]
        and receipt["candidate_record_single_record_only"]
        and receipt["candidate_record_evidence_count"] == 1
        and receipt["candidate_record_initial_strength"] == 1.0
        and receipt["candidate_record_wir_projected"]
        and receipt["candidate_record_wir_projection_verified"]
        and receipt["candidate_record_wir_projection_state_object_count"]
        == receipt["candidate_record_wir_projection_expected_object_count"]
        and receipt["candidate_record_wir_projection_state_relation_count"]
        == receipt["candidate_record_wir_projection_expected_relation_count"]
        and receipt["memory_record_created"]
        and not receipt["memory_store_written"]
        and not receipt["memory_index_created"]
        and not receipt["candidate_strengthening_started"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["stable_semantic_memory_write_performed"]
        and not receipt["recall_started"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["self_modification_performed"]
    )


def _semantic_candidate_store_index_19_2_ready() -> bool:
    receipt = generate_semantic_candidate_store_index_19_2_receipt()
    return bool(
        receipt["semantic_candidate_store_index_19_2_ready"]
        and receipt["source_semantic_memory_candidate_record_19_1_ready"]
        and receipt["source_candidate_records_created"]
        and receipt["candidate_record_count"] >= 3
        and receipt["candidate_record_min_count_met"]
        and receipt["candidate_record_ids_unique"]
        and receipt["candidate_records_payload_ref_only"]
        and receipt["candidate_records_append_only"]
        and receipt["semantic_candidate_store_created"]
        and receipt["store_entry_count"] == receipt["candidate_record_count"]
        and receipt["store_append_only"]
        and receipt["store_payload_ref_only"]
        and not receipt["store_external_persistent_write_performed"]
        and receipt["semantic_candidate_index_created"]
        and receipt["index_entry_count"] == receipt["store_entry_count"]
        and receipt["index_covers_all_store_entries"]
        and receipt["index_by_record_id_ready"]
        and receipt["index_by_proposal_id_ready"]
        and receipt["index_by_kernel_trace_ref_ready"]
        and receipt["index_by_language_lineage_ref_ready"]
        and receipt["index_by_evidence_signature_ready"]
        and receipt["same_evidence_signature_group_detected"]
        and receipt["store_index_wir_projected"]
        and receipt["store_index_wir_projection_verified"]
        and receipt["store_index_wir_projection_state_object_count"]
        == receipt["store_index_wir_projection_expected_object_count"]
        and receipt["store_index_wir_projection_state_relation_count"]
        == receipt["store_index_wir_projection_expected_relation_count"]
        and not receipt["candidate_strengthening_started"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["stable_semantic_memory_write_performed"]
        and not receipt["recall_started"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["self_modification_performed"]
    )


def run_agent_gate() -> Dict[str, object]:
    verifier = WirVerifier()
    valid_wir = verifier.verify_minimal_state(_valid_wir_state())
    dangling_wir = verifier.verify_minimal_state(_dangling_wir_state())
    memory_start = time.perf_counter()
    memory_close = generate_memory_5_close_receipt()
    memory_elapsed = time.perf_counter() - memory_start
    checks = {
        "wir_valid_state_passed": bool(valid_wir["wir_state_structurally_valid"]),
        "wir_dangling_relation_blocked": bool(
            not dangling_wir["wir_state_structurally_valid"]
            and dangling_wir["dangling_relation_ref_count"] > 0
        ),
        "void_guard_prevents_invalid_holder": _void_guard_prevents_invalid_holder(),
        "regroup_invalid_distribution_blocked": _regroup_invalid_distribution_blocked(),
        "anti_monopoly_repeated_promotion_detected": _anti_monopoly_repeated_promotion_detected(),
        "runtime_bias_8_0_next_decision_influence_ready": _runtime_bias_8_0_next_decision_influence_ready(),
        "runtime_memory_trace_write_9_0_ready": _runtime_memory_trace_write_9_0_ready(),
        "runtime_memory_same_trace_recall_9_1_ready": _runtime_memory_same_trace_recall_9_1_ready(),
        "runtime_memory_derived_bias_handoff_9_2_ready": _runtime_memory_derived_bias_handoff_9_2_ready(),
        "runtime_memory_loop_influence_9_3_ready": _runtime_memory_loop_influence_9_3_ready(),
        "runtime_memory_9_close_ready": _runtime_memory_9_close_ready(),
        "percept_frame_10_0_ready": _percept_frame_10_0_ready(),
        "percept_frame_language_input_slice_10_1_ready": _percept_frame_language_input_slice_10_1_ready(),
        "percept_frame_memory_activation_slice_10_2_ready": _percept_frame_memory_activation_slice_10_2_ready(),
        "percept_frame_semantic_state_slice_10_3_ready": _percept_frame_semantic_state_slice_10_3_ready(),
        "percept_frame_runtime_state_slice_10_4_ready": _percept_frame_runtime_state_slice_10_4_ready(),
        "percept_frame_output_residue_slice_10_5_ready": _percept_frame_output_residue_slice_10_5_ready(),
        "percept_frame_10_close_ready": _percept_frame_10_close_ready(),
        "output_readout_shadow_11_close_ready": _output_readout_shadow_11_close_ready(),
        "feedback_shadow_12_close_ready": _feedback_shadow_12_close_ready(),
        "runtime_decision_output_intent_gate_ready": _runtime_decision_output_intent_gate_ready(),
        "real_output_gate_ready": _real_output_gate_ready(),
        "closed_loop_effect_ready": _closed_loop_effect_ready(),
        "wir_incremental_operator_runtime_base_ready": _wir_incremental_operator_runtime_base_ready(),
        "wir_coverage_expansion_17_close_ready": _wir_coverage_expansion_17_close_ready(),
        "sensation_frame_reposition_18_0_ready": _sensation_frame_reposition_18_0_ready(),
        "language_observation_bundle_18_1_ready": _language_observation_bundle_18_1_ready(),
        "wir_language_ingress_18_2_ready": _wir_language_ingress_18_2_ready(),
        "language_carrier_builder_18_3_ready": _language_carrier_builder_18_3_ready(),
        "language_carrier_kernel_run_18_4_ready": _language_carrier_kernel_run_18_4_ready(),
        "semantic_deposition_proposal_18_5_ready": _semantic_deposition_proposal_18_5_ready(),
        "runtime_scheduler_seed_18_6_ready": _runtime_scheduler_seed_18_6_ready(),
        "frame_safe_language_observation_to_kernel_18_close_ready": _frame_safe_language_observation_to_kernel_18_close_ready(),
        "semantic_deposition_memory_admission_19_0_ready": _semantic_deposition_memory_admission_19_0_ready(),
        "semantic_memory_candidate_record_19_1_ready": _semantic_memory_candidate_record_19_1_ready(),
        "semantic_candidate_store_index_19_2_ready": _semantic_candidate_store_index_19_2_ready(),
        "memory_5_close_machine_chain_ready": bool(
            memory_close["memory_5_close_ready"]
            and memory_elapsed <= 5.0
        ),
    }
    result = AgentGateResult(
        gate_id="weilan_agent_gate:2026-06-04",
        gate_passed=all(checks.values()),
        memory_5_close_elapsed_seconds=memory_elapsed,
        **checks,
    )
    return asdict(result)


def main() -> None:
    result = run_agent_gate()
    for key, value in result.items():
        print(f"{key}: {value}")
    if not result["gate_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
