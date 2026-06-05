"""Close receipt for REAL-OUTPUT-GATE 14.x."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.output.real_output_gate import (
    REAL_OUTPUT_GATE_14_CLOSE_SOURCE_VERSION,
    REAL_OUTPUT_GATE_14_CLOSE_VERSION,
    build_real_output_artifact,
    build_real_output_gate_view,
    build_real_output_guard,
    build_real_output_source_bundle,
)
from weilan.receipts.runtime_decision_output_intent_gate_13_close import (
    build_runtime_decision_output_intent_gate_13_close_sample,
)


@dataclass(frozen=True)
class RealOutputGate14CloseReceipt:
    current_version: str
    source_version: str
    source_percept_frame_10_close_ready: bool
    source_output_readout_shadow_11_close_ready: bool
    source_output_readout_shadow_ready: bool
    source_feedback_shadow_12_close_ready: bool
    source_feedback_shadow_ready: bool
    source_runtime_decision_output_intent_gate_ready: bool
    source_frame_id: str
    source_runtime_trace_id: str
    source_shadow_trace_id: str
    source_feedback_candidate_id: str
    source_intent_id: str
    source_wir_authority_id: str
    source_wir_operator_id: str
    source_wir_event_id: str
    source_wir_guard_id: str
    output_intent_ready: bool
    frame_guard_trace_ready: bool
    real_output_source_is_wir_authorized_intent: bool
    real_output_created_under_gate: bool
    real_output_created: bool
    output_created: bool
    runtime_direct_output_without_intent: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    feedback_controller_started: bool
    feedback_captured: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    scale_reentry_started: bool
    real_output_gate_ready: bool
    close_mode: str


def build_real_output_gate_14_close_sample() -> Dict[str, object]:
    """Build the 14.x real output gate object bundle from 13.close."""

    intent_sample = build_runtime_decision_output_intent_gate_13_close_sample()
    intent = intent_sample["output_intent"]
    intent_view = intent_sample["output_intent_gate_view"]
    source_runtime_decision_output_intent_gate_ready = bool(
        intent.intent_ready
        and intent_view.output_intent_gate_view_ready
        and intent_view.output_intent_created_under_gate
        and intent_view.output_intent_created
        and intent_view.intent_source_is_wir_operator
        and intent_view.intent_source_wir_guard_refs_present
        and intent_view.intent_source_wir_event_refs_present
        and intent_view.operator_authority_verified
        and intent_view.intent_guard_trace_ready
        and not intent_view.runtime_direct_intent_without_wir
        and not intent_view.real_output_created
        and not intent_view.output_created
    )

    bundle = build_real_output_source_bundle(
        source_runtime_decision_output_intent_gate_ready=source_runtime_decision_output_intent_gate_ready,
        intent=intent,
        intent_view=intent_view,
    )
    guard = build_real_output_guard(bundle=bundle)
    artifact = build_real_output_artifact(bundle=bundle, guard=guard)
    view = build_real_output_gate_view(
        bundle=bundle,
        guard=guard,
        artifact=artifact,
    )

    return {
        "source_runtime_decision_output_intent_gate_ready": source_runtime_decision_output_intent_gate_ready,
        "output_intent": intent,
        "output_intent_gate_view": intent_view,
        "real_output_source_bundle": bundle,
        "real_output_guard": guard,
        "real_output_artifact": artifact,
        "real_output_gate_view": view,
    }


def generate_real_output_gate_14_close_receipt() -> Dict[str, object]:
    """Generate the REAL-OUTPUT-GATE-14.close receipt."""

    sample = build_real_output_gate_14_close_sample()

    bundle = sample["real_output_source_bundle"]
    guard = sample["real_output_guard"]
    artifact = sample["real_output_artifact"]
    view = sample["real_output_gate_view"]

    ready = all((
        view.real_output_gate_view_ready,
        bundle.source_bundle_ready,
        guard.guard_passed,
        artifact.artifact_ready,
        view.source_percept_frame_10_close_ready,
        view.source_output_readout_shadow_11_close_ready,
        view.source_output_readout_shadow_ready,
        view.source_feedback_shadow_12_close_ready,
        view.source_feedback_shadow_ready,
        view.source_runtime_decision_output_intent_gate_ready,
        view.output_intent_ready,
        view.frame_guard_trace_ready,
        view.real_output_source_is_wir_authorized_intent,
        view.real_output_created_under_gate,
        view.real_output_created,
        view.output_created,
        not view.runtime_direct_output_without_intent,
        not view.runtime_decision_finalized,
        not view.runtime_execution_started,
        not view.memory_write_performed,
        not view.feedback_controller_started,
        not view.feedback_captured,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.frontend_started,
        not view.scale_reentry_started,
    ))

    return asdict(RealOutputGate14CloseReceipt(
        current_version=REAL_OUTPUT_GATE_14_CLOSE_VERSION,
        source_version=REAL_OUTPUT_GATE_14_CLOSE_SOURCE_VERSION,
        source_percept_frame_10_close_ready=view.source_percept_frame_10_close_ready,
        source_output_readout_shadow_11_close_ready=view.source_output_readout_shadow_11_close_ready,
        source_output_readout_shadow_ready=view.source_output_readout_shadow_ready,
        source_feedback_shadow_12_close_ready=view.source_feedback_shadow_12_close_ready,
        source_feedback_shadow_ready=view.source_feedback_shadow_ready,
        source_runtime_decision_output_intent_gate_ready=view.source_runtime_decision_output_intent_gate_ready,
        source_frame_id=view.source_frame_id,
        source_runtime_trace_id=view.source_runtime_trace_id,
        source_shadow_trace_id=view.source_shadow_trace_id,
        source_feedback_candidate_id=view.source_feedback_candidate_id,
        source_intent_id=view.source_intent_id,
        source_wir_authority_id=view.source_wir_authority_id,
        source_wir_operator_id=view.source_wir_operator_id,
        source_wir_event_id=view.source_wir_event_id,
        source_wir_guard_id=view.source_wir_guard_id,
        output_intent_ready=view.output_intent_ready,
        frame_guard_trace_ready=view.frame_guard_trace_ready,
        real_output_source_is_wir_authorized_intent=view.real_output_source_is_wir_authorized_intent,
        real_output_created_under_gate=view.real_output_created_under_gate,
        real_output_created=view.real_output_created,
        output_created=view.output_created,
        runtime_direct_output_without_intent=view.runtime_direct_output_without_intent,
        runtime_decision_finalized=view.runtime_decision_finalized,
        runtime_execution_started=view.runtime_execution_started,
        memory_write_performed=view.memory_write_performed,
        feedback_controller_started=view.feedback_controller_started,
        feedback_captured=view.feedback_captured,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        frontend_started=view.frontend_started,
        scale_reentry_started=view.scale_reentry_started,
        real_output_gate_ready=ready,
        close_mode="wir_authorized_real_output_artifact_only",
    ))


def main() -> None:
    receipt = generate_real_output_gate_14_close_receipt()
    print("=" * 60)
    print("=== REAL OUTPUT GATE 14 CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["real_output_gate_ready"]:
        print("REAL-OUTPUT-GATE-14.close PASSED")
    else:
        print("REAL-OUTPUT-GATE-14.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
