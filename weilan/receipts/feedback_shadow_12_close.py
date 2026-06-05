"""Close receipt for FEEDBACK-SHADOW 12.x."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.feedback.shadow import (
    FEEDBACK_SHADOW_12_CLOSE_SOURCE_VERSION,
    FEEDBACK_SHADOW_12_CLOSE_VERSION,
    build_feedback_readiness_perturbation_candidate,
    build_feedback_shadow_guard,
    build_feedback_shadow_signal,
    build_feedback_shadow_view,
)
from weilan.receipts.output_readout_shadow_11_close import (
    build_output_readout_shadow_11_close_sample,
    generate_output_readout_shadow_11_close_receipt,
)


@dataclass(frozen=True)
class FeedbackShadow12CloseReceipt:
    current_version: str
    source_version: str
    source_output_readout_shadow_11_close_ready: bool
    source_output_readout_shadow_ready: bool
    source_frame_id: str
    source_runtime_trace_id: str
    feedback_source_is_shadow_readout: bool
    feedback_source_is_frame: bool
    feedback_as_frame_slice: bool
    feedback_payload_ref_only: bool
    shadow_trace_evidence_recorded: bool
    feedback_readiness_perturbation_candidate_created: bool
    feedback_targets_next_frame_candidate_layer: bool
    perturbation_within_cap: bool
    feedback_changes_current_runtime_candidate: bool
    feedback_overrides_competition: bool
    next_frame_candidate_created: bool
    output_readout_started: bool
    shadow_readout_started: bool
    feedback_controller_started: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_intent_created: bool
    real_output_created: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    feedback_shadow_ready: bool
    feedback_shadow_12_close_ready: bool
    close_mode: str


def build_feedback_shadow_12_close_sample() -> Dict[str, object]:
    """Build the 12.x feedback shadow object bundle from 11.close."""

    source_11_close = generate_output_readout_shadow_11_close_receipt()
    sample = build_output_readout_shadow_11_close_sample()
    shadow_view = sample["output_readout_shadow_view"]

    signal = build_feedback_shadow_signal(
        source_output_readout_shadow_11_close_ready=bool(
            source_11_close["output_readout_shadow_11_close_ready"]
        ),
        source_output_readout_shadow_ready=bool(
            source_11_close["output_readout_shadow_ready"]
        ),
        shadow_view=shadow_view,
    )
    guard = build_feedback_shadow_guard(
        signal=signal,
        shadow_view=shadow_view,
    )
    candidate = build_feedback_readiness_perturbation_candidate(
        signal=signal,
        guard=guard,
    )
    view = build_feedback_shadow_view(
        signal=signal,
        guard=guard,
        candidate=candidate,
        shadow_view=shadow_view,
    )

    return {
        "source_output_readout_shadow_11_close_receipt": source_11_close,
        "output_readout_shadow_view": shadow_view,
        "feedback_shadow_signal": signal,
        "feedback_shadow_guard": guard,
        "feedback_readiness_perturbation_candidate": candidate,
        "feedback_shadow_view": view,
    }


def generate_feedback_shadow_12_close_receipt() -> Dict[str, object]:
    """Generate the FEEDBACK-SHADOW-12.close receipt."""

    sample = build_feedback_shadow_12_close_sample()

    signal = sample["feedback_shadow_signal"]
    guard = sample["feedback_shadow_guard"]
    candidate = sample["feedback_readiness_perturbation_candidate"]
    view = sample["feedback_shadow_view"]

    ready = all((
        view.feedback_shadow_view_ready,
        signal.feedback_signal_ready,
        guard.guard_passed,
        candidate.candidate_ready,
        view.source_output_readout_shadow_11_close_ready,
        view.source_output_readout_shadow_ready,
        view.feedback_source_is_shadow_readout,
        view.feedback_source_is_frame,
        view.feedback_as_frame_slice,
        view.feedback_payload_ref_only,
        view.shadow_trace_evidence_recorded,
        view.feedback_readiness_perturbation_candidate_created,
        view.feedback_targets_next_frame_candidate_layer,
        candidate.perturbation_within_cap,
        not view.feedback_changes_current_runtime_candidate,
        not view.feedback_overrides_competition,
        not view.next_frame_candidate_created,
        not view.output_readout_started,
        view.shadow_readout_started,
        not view.feedback_controller_started,
        not view.runtime_decision_finalized,
        not view.runtime_execution_started,
        not view.memory_write_performed,
        not view.output_intent_created,
        not view.real_output_created,
        not view.output_created,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.frontend_started,
    ))

    return asdict(FeedbackShadow12CloseReceipt(
        current_version=FEEDBACK_SHADOW_12_CLOSE_VERSION,
        source_version=FEEDBACK_SHADOW_12_CLOSE_SOURCE_VERSION,
        source_output_readout_shadow_11_close_ready=view.source_output_readout_shadow_11_close_ready,
        source_output_readout_shadow_ready=view.source_output_readout_shadow_ready,
        source_frame_id=view.source_frame_id,
        source_runtime_trace_id=view.source_runtime_trace_id,
        feedback_source_is_shadow_readout=view.feedback_source_is_shadow_readout,
        feedback_source_is_frame=view.feedback_source_is_frame,
        feedback_as_frame_slice=view.feedback_as_frame_slice,
        feedback_payload_ref_only=view.feedback_payload_ref_only,
        shadow_trace_evidence_recorded=view.shadow_trace_evidence_recorded,
        feedback_readiness_perturbation_candidate_created=view.feedback_readiness_perturbation_candidate_created,
        feedback_targets_next_frame_candidate_layer=view.feedback_targets_next_frame_candidate_layer,
        perturbation_within_cap=candidate.perturbation_within_cap,
        feedback_changes_current_runtime_candidate=view.feedback_changes_current_runtime_candidate,
        feedback_overrides_competition=view.feedback_overrides_competition,
        next_frame_candidate_created=view.next_frame_candidate_created,
        output_readout_started=view.output_readout_started,
        shadow_readout_started=view.shadow_readout_started,
        feedback_controller_started=view.feedback_controller_started,
        runtime_decision_finalized=view.runtime_decision_finalized,
        runtime_execution_started=view.runtime_execution_started,
        memory_write_performed=view.memory_write_performed,
        output_intent_created=view.output_intent_created,
        real_output_created=view.real_output_created,
        output_created=view.output_created,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        frontend_started=view.frontend_started,
        feedback_shadow_ready=ready,
        feedback_shadow_12_close_ready=ready,
        close_mode="feedback_shadow_next_round_perturbation_candidate_only",
    ))


def main() -> None:
    receipt = generate_feedback_shadow_12_close_receipt()
    print("=" * 60)
    print("=== FEEDBACK SHADOW 12 CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["feedback_shadow_12_close_ready"]:
        print("FEEDBACK-SHADOW-12.close PASSED")
    else:
        print("FEEDBACK-SHADOW-12.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()

