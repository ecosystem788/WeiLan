"""Close receipt for CLOSED-LOOP-EFFECT 15.x."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.feedback.closed_loop_effect import (
    CLOSED_LOOP_EFFECT_15_CLOSE_SOURCE_VERSION,
    CLOSED_LOOP_EFFECT_15_CLOSE_VERSION,
    build_closed_loop_baseline_candidate,
    build_closed_loop_effect_view,
    build_closed_loop_feedback_capture,
    build_closed_loop_feedback_influenced_candidate,
    build_closed_loop_feedback_return_guard,
    build_closed_loop_next_frame_feedback_entry,
    build_closed_loop_source_bundle,
    build_closed_loop_wir_diff,
)
from weilan.receipts.real_output_gate_14_close import (
    build_real_output_gate_14_close_sample,
)


@dataclass(frozen=True)
class ClosedLoopEffect15CloseReceipt:
    current_version: str
    source_version: str
    source_real_output_gate_ready: bool
    source_percept_frame_10_close_ready: bool
    source_runtime_decision_output_intent_gate_ready: bool
    source_output_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_intent_id: str
    source_wir_authority_id: str
    source_wir_operator_id: str
    source_wir_event_id: str
    source_wir_guard_id: str
    real_output_created_under_gate: bool
    real_output_created: bool
    output_created: bool
    feedback_captured_from_real_output: bool
    feedback_captured: bool
    feedback_enters_next_frame: bool
    feedback_return_source_is_wir_authorized_output: bool
    feedback_return_enters_verified_frame: bool
    baseline_candidate_id: str
    feedback_candidate_id: str
    baseline_candidate_score: float
    feedback_candidate_score: float
    next_round_candidate_layer_changed: bool
    next_round_differs_from_baseline: bool
    next_round_wir_diff_created: bool
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    feedback_overrides_competition: bool
    feedback_controller_started: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    scale_reentry_started: bool
    closed_loop_effect_ready: bool
    close_mode: str


def build_closed_loop_effect_15_close_sample() -> Dict[str, object]:
    """Build the 15.x closed-loop effect object bundle from 14.close."""

    real_output_sample = build_real_output_gate_14_close_sample()
    artifact = real_output_sample["real_output_artifact"]
    real_output_view = real_output_sample["real_output_gate_view"]
    source_real_output_gate_ready = bool(
        real_output_view.real_output_gate_view_ready
        and artifact.artifact_ready
        and real_output_view.source_percept_frame_10_close_ready
        and real_output_view.source_runtime_decision_output_intent_gate_ready
        and real_output_view.real_output_source_is_wir_authorized_intent
        and real_output_view.real_output_created_under_gate
        and real_output_view.real_output_created
        and real_output_view.output_created
        and not real_output_view.runtime_direct_output_without_intent
        and not real_output_view.runtime_decision_finalized
        and not real_output_view.runtime_execution_started
        and not real_output_view.memory_write_performed
        and not real_output_view.feedback_controller_started
        and not real_output_view.feedback_captured
        and not real_output_view.corpus_loaded
        and not real_output_view.vector_connected
        and not real_output_view.frontend_started
        and not real_output_view.scale_reentry_started
    )

    bundle = build_closed_loop_source_bundle(
        source_real_output_gate_ready=source_real_output_gate_ready,
        artifact=artifact,
        real_output_view=real_output_view,
    )
    capture = build_closed_loop_feedback_capture(bundle=bundle)
    guard = build_closed_loop_feedback_return_guard(capture=capture)
    entry = build_closed_loop_next_frame_feedback_entry(
        capture=capture,
        guard=guard,
    )
    baseline_candidate = build_closed_loop_baseline_candidate(bundle=bundle)
    feedback_candidate = build_closed_loop_feedback_influenced_candidate(
        baseline_candidate=baseline_candidate,
        entry=entry,
    )
    wir_diff = build_closed_loop_wir_diff(
        bundle=bundle,
        capture=capture,
        entry=entry,
        baseline_candidate=baseline_candidate,
        feedback_candidate=feedback_candidate,
    )
    view = build_closed_loop_effect_view(
        bundle=bundle,
        capture=capture,
        guard=guard,
        entry=entry,
        baseline_candidate=baseline_candidate,
        feedback_candidate=feedback_candidate,
        wir_diff=wir_diff,
    )

    return {
        "source_real_output_gate_ready": source_real_output_gate_ready,
        "real_output_artifact": artifact,
        "real_output_gate_view": real_output_view,
        "closed_loop_source_bundle": bundle,
        "closed_loop_feedback_capture": capture,
        "closed_loop_feedback_return_guard": guard,
        "closed_loop_next_frame_feedback_entry": entry,
        "closed_loop_baseline_candidate": baseline_candidate,
        "closed_loop_feedback_candidate": feedback_candidate,
        "closed_loop_wir_diff": wir_diff,
        "closed_loop_effect_view": view,
    }


def generate_closed_loop_effect_15_close_receipt() -> Dict[str, object]:
    """Generate the CLOSED-LOOP-EFFECT-15.close receipt."""

    sample = build_closed_loop_effect_15_close_sample()

    bundle = sample["closed_loop_source_bundle"]
    capture = sample["closed_loop_feedback_capture"]
    guard = sample["closed_loop_feedback_return_guard"]
    entry = sample["closed_loop_next_frame_feedback_entry"]
    baseline_candidate = sample["closed_loop_baseline_candidate"]
    feedback_candidate = sample["closed_loop_feedback_candidate"]
    wir_diff = sample["closed_loop_wir_diff"]
    view = sample["closed_loop_effect_view"]

    ready = all((
        view.closed_loop_effect_view_ready,
        bundle.source_bundle_ready,
        capture.capture_ready,
        guard.guard_passed,
        entry.entry_ready,
        baseline_candidate.candidate_ready,
        feedback_candidate.candidate_ready,
        wir_diff.diff_ready,
        view.source_real_output_gate_ready,
        view.real_output_created_under_gate,
        view.real_output_created,
        view.output_created,
        view.feedback_captured_from_real_output,
        view.feedback_captured,
        view.feedback_enters_next_frame,
        view.feedback_return_source_is_wir_authorized_output,
        view.feedback_return_enters_verified_frame,
        view.next_round_candidate_layer_changed,
        view.next_round_differs_from_baseline,
        view.next_round_wir_diff_created,
        view.wir_state_structurally_valid,
        view.wir_reference_closure_valid,
        view.wir_guard_contracts_passed,
        not view.feedback_overrides_competition,
        not view.feedback_controller_started,
        not view.runtime_decision_finalized,
        not view.runtime_execution_started,
        not view.memory_write_performed,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.frontend_started,
        not view.scale_reentry_started,
    ))

    return asdict(ClosedLoopEffect15CloseReceipt(
        current_version=CLOSED_LOOP_EFFECT_15_CLOSE_VERSION,
        source_version=CLOSED_LOOP_EFFECT_15_CLOSE_SOURCE_VERSION,
        source_real_output_gate_ready=view.source_real_output_gate_ready,
        source_percept_frame_10_close_ready=bundle.source_percept_frame_10_close_ready,
        source_runtime_decision_output_intent_gate_ready=bundle.source_runtime_decision_output_intent_gate_ready,
        source_output_id=view.source_output_id,
        source_frame_id=view.source_frame_id,
        source_runtime_trace_id=bundle.source_runtime_trace_id,
        source_intent_id=view.source_intent_id,
        source_wir_authority_id=view.source_wir_authority_id,
        source_wir_operator_id=view.source_wir_operator_id,
        source_wir_event_id=view.source_wir_event_id,
        source_wir_guard_id=view.source_wir_guard_id,
        real_output_created_under_gate=view.real_output_created_under_gate,
        real_output_created=view.real_output_created,
        output_created=view.output_created,
        feedback_captured_from_real_output=view.feedback_captured_from_real_output,
        feedback_captured=view.feedback_captured,
        feedback_enters_next_frame=view.feedback_enters_next_frame,
        feedback_return_source_is_wir_authorized_output=view.feedback_return_source_is_wir_authorized_output,
        feedback_return_enters_verified_frame=view.feedback_return_enters_verified_frame,
        baseline_candidate_id=view.baseline_candidate_id,
        feedback_candidate_id=view.feedback_candidate_id,
        baseline_candidate_score=baseline_candidate.final_score,
        feedback_candidate_score=feedback_candidate.final_score,
        next_round_candidate_layer_changed=view.next_round_candidate_layer_changed,
        next_round_differs_from_baseline=view.next_round_differs_from_baseline,
        next_round_wir_diff_created=view.next_round_wir_diff_created,
        wir_state_structurally_valid=view.wir_state_structurally_valid,
        wir_reference_closure_valid=view.wir_reference_closure_valid,
        wir_guard_contracts_passed=view.wir_guard_contracts_passed,
        feedback_overrides_competition=view.feedback_overrides_competition,
        feedback_controller_started=view.feedback_controller_started,
        runtime_decision_finalized=view.runtime_decision_finalized,
        runtime_execution_started=view.runtime_execution_started,
        memory_write_performed=view.memory_write_performed,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        frontend_started=view.frontend_started,
        scale_reentry_started=view.scale_reentry_started,
        closed_loop_effect_ready=ready,
        close_mode="real_output_feedback_changes_next_round_candidate_only",
    ))


def main() -> None:
    receipt = generate_closed_loop_effect_15_close_receipt()
    print("=" * 60)
    print("=== CLOSED LOOP EFFECT 15 CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["closed_loop_effect_ready"]:
        print("CLOSED-LOOP-EFFECT-15.close PASSED")
    else:
        print("CLOSED-LOOP-EFFECT-15.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
