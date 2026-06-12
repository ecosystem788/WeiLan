"""Receipt for PERCEPT-FRAME-OUTPUT-RESIDUE-GROUNDING-10.5."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.percept_frame.frame import (
    PERCEPT_FRAME_OUTPUT_RESIDUE_10_5_SOURCE_VERSION,
    PERCEPT_FRAME_OUTPUT_RESIDUE_10_5_VERSION,
    build_grounded_output_residue_slice,
    build_output_residue_grounding,
    build_output_residue_grounding_guard,
    build_output_residue_grounding_view,
)
from weilan.receipts.percept_frame_runtime_state_10_4 import (
    build_percept_frame_runtime_state_10_4_sample,
    generate_percept_frame_runtime_state_10_4_receipt,
)


@dataclass(frozen=True)
class PerceptFrameOutputResidue105Receipt:
    current_version: str
    source_version: str
    source_percept_frame_runtime_state_slice_10_4_ready: bool
    source_frame_id: str
    output_residue_slice_readable: bool
    output_residue_grounding_created: bool
    output_residue_grounded_slice_ready: bool
    output_residue_grounded_as_empty_frame_residue: bool
    output_residue_payload_ref_only: bool
    output_residue_source_ref_preserved: bool
    output_residue_marks_no_prior_output: bool
    output_residue_treated_as_output_readout: bool
    output_residue_treated_as_shadow_readout: bool
    output_residue_treated_as_output_intent: bool
    output_residue_treated_as_real_output: bool
    output_residue_requests_output: bool
    output_residue_consumes_runtime_candidate: bool
    output_residue_opens_feedback: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    next_frame_candidate_created: bool
    output_readout_started: bool
    shadow_readout_started: bool
    feedback_controller_started: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_intent_created: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    percept_frame_output_residue_slice_10_5_ready: bool
    close_mode: str


def build_percept_frame_output_residue_10_5_sample() -> Dict[str, object]:
    """Build the real 10.5 output residue grounding object bundle."""

    source_10_4 = generate_percept_frame_runtime_state_10_4_receipt()
    sample = build_percept_frame_runtime_state_10_4_sample()
    frame = sample["percept_frame"]

    grounding = build_output_residue_grounding(
        frame=frame,
    )
    grounding_guard = build_output_residue_grounding_guard(
        frame=frame,
        grounding=grounding,
        source_percept_frame_runtime_state_slice_10_4_ready=bool(
            source_10_4["percept_frame_runtime_state_slice_10_4_ready"]
        ),
    )
    grounded_slice = build_grounded_output_residue_slice(
        grounding=grounding,
        guard=grounding_guard,
    )
    grounding_view = build_output_residue_grounding_view(
        frame=frame,
        guard=grounding_guard,
        grounded_slice=grounded_slice,
    )

    sample.update({
        "source_percept_frame_runtime_state_10_4_receipt": source_10_4,
        "output_residue_grounding": grounding,
        "output_residue_grounding_guard": grounding_guard,
        "grounded_output_residue_slice": grounded_slice,
        "output_residue_grounding_view": grounding_view,
    })
    return sample


def generate_percept_frame_output_residue_10_5_receipt() -> Dict[str, object]:
    """Generate the PERCEPT-FRAME-OUTPUT-RESIDUE-GROUNDING-10.5 receipt."""

    sample = build_percept_frame_output_residue_10_5_sample()

    source_10_4 = sample["source_percept_frame_runtime_state_10_4_receipt"]
    frame = sample["percept_frame"]
    grounding = sample["output_residue_grounding"]
    grounding_guard = sample["output_residue_grounding_guard"]
    grounding_view = sample["output_residue_grounding_view"]

    source_percept_frame_runtime_state_slice_10_4_ready = bool(
        source_10_4["percept_frame_runtime_state_slice_10_4_ready"]
    )
    output_residue_grounding_created = bool(grounding.grounding_ready)

    ready = all((
        source_percept_frame_runtime_state_slice_10_4_ready,
        grounding_guard.guard_passed,
        grounding_view.output_residue_grounding_view_ready,
        grounding_view.output_residue_slice_readable,
        output_residue_grounding_created,
        grounding_view.output_residue_grounded_slice_ready,
        grounding_view.output_residue_grounded_as_empty_frame_residue,
        grounding_view.output_residue_payload_ref_only,
        grounding_view.output_residue_source_ref_preserved,
        grounding_view.output_residue_marks_no_prior_output,
        grounding_view.current_frame_participation_preserved,
        grounding_view.competition_loop_preserved,
        not grounding_view.output_residue_treated_as_output_readout,
        not grounding_view.output_residue_treated_as_shadow_readout,
        not grounding_view.output_residue_treated_as_output_intent,
        not grounding_view.output_residue_treated_as_real_output,
        not grounding_view.output_residue_requests_output,
        not grounding_view.output_residue_consumes_runtime_candidate,
        not grounding_view.output_residue_opens_feedback,
        not grounding_view.next_frame_candidate_created,
        not grounding_view.output_readout_started,
        not grounding_view.shadow_readout_started,
        not grounding_view.feedback_controller_started,
        not grounding_view.runtime_decision_finalized,
        not grounding_view.runtime_execution_started,
        not grounding_view.memory_write_performed,
        not grounding_view.output_intent_created,
        not grounding_view.output_created,
        not grounding_view.corpus_loaded,
        not grounding_view.vector_connected,
        not grounding_view.frontend_started,
    ))

    return asdict(PerceptFrameOutputResidue105Receipt(
        current_version=PERCEPT_FRAME_OUTPUT_RESIDUE_10_5_VERSION,
        source_version=PERCEPT_FRAME_OUTPUT_RESIDUE_10_5_SOURCE_VERSION,
        source_percept_frame_runtime_state_slice_10_4_ready=source_percept_frame_runtime_state_slice_10_4_ready,
        source_frame_id=frame.frame_id,
        output_residue_slice_readable=grounding_view.output_residue_slice_readable,
        output_residue_grounding_created=output_residue_grounding_created,
        output_residue_grounded_slice_ready=grounding_view.output_residue_grounded_slice_ready,
        output_residue_grounded_as_empty_frame_residue=grounding_view.output_residue_grounded_as_empty_frame_residue,
        output_residue_payload_ref_only=grounding_view.output_residue_payload_ref_only,
        output_residue_source_ref_preserved=grounding_view.output_residue_source_ref_preserved,
        output_residue_marks_no_prior_output=grounding_view.output_residue_marks_no_prior_output,
        output_residue_treated_as_output_readout=grounding_view.output_residue_treated_as_output_readout,
        output_residue_treated_as_shadow_readout=grounding_view.output_residue_treated_as_shadow_readout,
        output_residue_treated_as_output_intent=grounding_view.output_residue_treated_as_output_intent,
        output_residue_treated_as_real_output=grounding_view.output_residue_treated_as_real_output,
        output_residue_requests_output=grounding_view.output_residue_requests_output,
        output_residue_consumes_runtime_candidate=grounding_view.output_residue_consumes_runtime_candidate,
        output_residue_opens_feedback=grounding_view.output_residue_opens_feedback,
        current_frame_participation_preserved=grounding_view.current_frame_participation_preserved,
        competition_loop_preserved=grounding_view.competition_loop_preserved,
        next_frame_candidate_created=grounding_view.next_frame_candidate_created,
        output_readout_started=grounding_view.output_readout_started,
        shadow_readout_started=grounding_view.shadow_readout_started,
        feedback_controller_started=grounding_view.feedback_controller_started,
        runtime_decision_finalized=grounding_view.runtime_decision_finalized,
        runtime_execution_started=grounding_view.runtime_execution_started,
        memory_write_performed=grounding_view.memory_write_performed,
        output_intent_created=grounding_view.output_intent_created,
        output_created=grounding_view.output_created,
        corpus_loaded=grounding_view.corpus_loaded,
        vector_connected=grounding_view.vector_connected,
        frontend_started=grounding_view.frontend_started,
        percept_frame_output_residue_slice_10_5_ready=ready,
        close_mode="output_residue_grounded_as_empty_frame_residue_only",
    ))


def main() -> None:
    receipt = generate_percept_frame_output_residue_10_5_receipt()
    print("=" * 60)
    print("=== PERCEPT FRAME OUTPUT RESIDUE 10.5 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["percept_frame_output_residue_slice_10_5_ready"]:
        print("PERCEPT-FRAME-OUTPUT-RESIDUE-GROUNDING-10.5 PASSED")
    else:
        print("PERCEPT-FRAME-OUTPUT-RESIDUE-GROUNDING-10.5 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
