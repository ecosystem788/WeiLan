"""Close receipt for RUNTIME-DECISION / OUTPUT-INTENT-GATE 13.x."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.output.intent_gate import (
    OUTPUT_INTENT_GATE_13_CLOSE_SOURCE_VERSION,
    OUTPUT_INTENT_GATE_13_CLOSE_VERSION,
    build_output_intent,
    build_output_intent_gate_view,
    build_output_intent_source_bundle,
    build_wir_output_intent_authority,
)
from weilan.receipts.feedback_shadow_12_close import (
    build_feedback_shadow_12_close_sample,
    generate_feedback_shadow_12_close_receipt,
)


@dataclass(frozen=True)
class RuntimeDecisionOutputIntentGate13CloseReceipt:
    current_version: str
    source_version: str
    source_percept_frame_10_close_ready: bool
    source_output_readout_shadow_11_close_ready: bool
    source_output_readout_shadow_ready: bool
    source_feedback_shadow_12_close_ready: bool
    source_feedback_shadow_ready: bool
    source_frame_id: str
    source_runtime_trace_id: str
    source_shadow_trace_id: str
    source_feedback_candidate_id: str
    source_bundle_ready: bool
    output_intent_created_under_gate: bool
    output_intent_created: bool
    intent_source_is_frame: bool
    intent_source_is_shadow_readout: bool
    intent_source_is_feedback_shadow: bool
    intent_source_is_wir_operator: bool
    intent_source_wir_guard_refs_present: bool
    intent_source_wir_event_refs_present: bool
    operator_authority_verified: bool
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    intent_guard_trace_ready: bool
    runtime_direct_intent_without_wir: bool
    scattered_runtime_read_used: bool
    scattered_memory_read_used: bool
    scattered_semantic_read_used: bool
    scattered_output_read_used: bool
    feedback_changes_current_runtime_candidate: bool
    feedback_overrides_competition: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    feedback_controller_started: bool
    real_output_created: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_decision_output_intent_gate_ready: bool
    close_mode: str


def build_runtime_decision_output_intent_gate_13_close_sample() -> Dict[str, object]:
    """Build the 13.x output intent gate object bundle from 12.close."""

    source_12_close = generate_feedback_shadow_12_close_receipt()
    feedback_sample = build_feedback_shadow_12_close_sample()
    source_11_close = feedback_sample["source_output_readout_shadow_11_close_receipt"]
    shadow_view = feedback_sample["output_readout_shadow_view"]
    feedback_view = feedback_sample["feedback_shadow_view"]
    feedback_candidate = feedback_sample["feedback_readiness_perturbation_candidate"]

    bundle = build_output_intent_source_bundle(
        source_percept_frame_10_close_ready=bool(
            source_11_close["source_percept_frame_10_close_ready"]
        ),
        source_output_readout_shadow_11_close_ready=bool(
            source_12_close["source_output_readout_shadow_11_close_ready"]
        ),
        source_output_readout_shadow_ready=bool(
            source_12_close["source_output_readout_shadow_ready"]
        ),
        source_feedback_shadow_12_close_ready=bool(
            source_12_close["feedback_shadow_12_close_ready"]
        ),
        source_feedback_shadow_ready=bool(source_12_close["feedback_shadow_ready"]),
        shadow_view=shadow_view,
        feedback_view=feedback_view,
        feedback_candidate=feedback_candidate,
    )
    authority = build_wir_output_intent_authority(bundle=bundle)
    intent = build_output_intent(bundle=bundle, authority=authority)
    view = build_output_intent_gate_view(
        bundle=bundle,
        authority=authority,
        intent=intent,
        feedback_view=feedback_view,
    )

    return {
        "source_feedback_shadow_12_close_receipt": source_12_close,
        "source_output_readout_shadow_11_close_receipt": source_11_close,
        "output_readout_shadow_view": shadow_view,
        "feedback_shadow_view": feedback_view,
        "feedback_readiness_perturbation_candidate": feedback_candidate,
        "output_intent_source_bundle": bundle,
        "wir_output_intent_authority": authority,
        "output_intent": intent,
        "output_intent_gate_view": view,
    }


def generate_runtime_decision_output_intent_gate_13_close_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-DECISION-OUTPUT-INTENT-GATE-13.close receipt."""

    sample = build_runtime_decision_output_intent_gate_13_close_sample()

    bundle = sample["output_intent_source_bundle"]
    authority = sample["wir_output_intent_authority"]
    intent = sample["output_intent"]
    view = sample["output_intent_gate_view"]

    ready = all((
        view.output_intent_gate_view_ready,
        bundle.source_bundle_ready,
        authority.authority_ready,
        intent.intent_ready,
        view.source_percept_frame_10_close_ready,
        view.source_output_readout_shadow_11_close_ready,
        view.source_output_readout_shadow_ready,
        view.source_feedback_shadow_12_close_ready,
        view.source_feedback_shadow_ready,
        view.output_intent_created_under_gate,
        view.output_intent_created,
        view.intent_source_is_frame,
        view.intent_source_is_shadow_readout,
        view.intent_source_is_feedback_shadow,
        view.intent_source_is_wir_operator,
        view.intent_source_wir_guard_refs_present,
        view.intent_source_wir_event_refs_present,
        view.operator_authority_verified,
        authority.wir_state_structurally_valid,
        authority.wir_reference_closure_valid,
        authority.wir_guard_contracts_passed,
        view.intent_guard_trace_ready,
        not view.runtime_direct_intent_without_wir,
        not view.scattered_runtime_read_used,
        not view.scattered_memory_read_used,
        not view.scattered_semantic_read_used,
        not view.scattered_output_read_used,
        not view.feedback_changes_current_runtime_candidate,
        not view.feedback_overrides_competition,
        not view.runtime_decision_finalized,
        not view.runtime_execution_started,
        not view.memory_write_performed,
        not view.feedback_controller_started,
        not view.real_output_created,
        not view.output_created,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.frontend_started,
    ))

    return asdict(RuntimeDecisionOutputIntentGate13CloseReceipt(
        current_version=OUTPUT_INTENT_GATE_13_CLOSE_VERSION,
        source_version=OUTPUT_INTENT_GATE_13_CLOSE_SOURCE_VERSION,
        source_percept_frame_10_close_ready=view.source_percept_frame_10_close_ready,
        source_output_readout_shadow_11_close_ready=view.source_output_readout_shadow_11_close_ready,
        source_output_readout_shadow_ready=view.source_output_readout_shadow_ready,
        source_feedback_shadow_12_close_ready=view.source_feedback_shadow_12_close_ready,
        source_feedback_shadow_ready=view.source_feedback_shadow_ready,
        source_frame_id=view.source_frame_id,
        source_runtime_trace_id=view.source_runtime_trace_id,
        source_shadow_trace_id=view.source_shadow_trace_id,
        source_feedback_candidate_id=view.source_feedback_candidate_id,
        source_bundle_ready=bundle.source_bundle_ready,
        output_intent_created_under_gate=view.output_intent_created_under_gate,
        output_intent_created=view.output_intent_created,
        intent_source_is_frame=view.intent_source_is_frame,
        intent_source_is_shadow_readout=view.intent_source_is_shadow_readout,
        intent_source_is_feedback_shadow=view.intent_source_is_feedback_shadow,
        intent_source_is_wir_operator=view.intent_source_is_wir_operator,
        intent_source_wir_guard_refs_present=view.intent_source_wir_guard_refs_present,
        intent_source_wir_event_refs_present=view.intent_source_wir_event_refs_present,
        operator_authority_verified=view.operator_authority_verified,
        wir_state_structurally_valid=authority.wir_state_structurally_valid,
        wir_reference_closure_valid=authority.wir_reference_closure_valid,
        wir_guard_contracts_passed=authority.wir_guard_contracts_passed,
        intent_guard_trace_ready=view.intent_guard_trace_ready,
        runtime_direct_intent_without_wir=view.runtime_direct_intent_without_wir,
        scattered_runtime_read_used=view.scattered_runtime_read_used,
        scattered_memory_read_used=view.scattered_memory_read_used,
        scattered_semantic_read_used=view.scattered_semantic_read_used,
        scattered_output_read_used=view.scattered_output_read_used,
        feedback_changes_current_runtime_candidate=view.feedback_changes_current_runtime_candidate,
        feedback_overrides_competition=view.feedback_overrides_competition,
        runtime_decision_finalized=view.runtime_decision_finalized,
        runtime_execution_started=view.runtime_execution_started,
        memory_write_performed=view.memory_write_performed,
        feedback_controller_started=view.feedback_controller_started,
        real_output_created=view.real_output_created,
        output_created=view.output_created,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        frontend_started=view.frontend_started,
        runtime_decision_output_intent_gate_ready=ready,
        close_mode="wir_authorized_output_intent_only",
    ))


def main() -> None:
    receipt = generate_runtime_decision_output_intent_gate_13_close_receipt()
    print("=" * 60)
    print("=== RUNTIME DECISION OUTPUT INTENT GATE 13 CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_decision_output_intent_gate_ready"]:
        print("RUNTIME-DECISION-OUTPUT-INTENT-GATE-13.close PASSED")
    else:
        print("RUNTIME-DECISION-OUTPUT-INTENT-GATE-13.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
