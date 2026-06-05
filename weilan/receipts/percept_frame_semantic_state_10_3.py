"""Receipt for PERCEPT-FRAME-SEMANTIC-STATE-GROUNDING-10.3."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.percept_frame.frame import (
    PERCEPT_FRAME_SEMANTIC_STATE_10_3_SOURCE_VERSION,
    PERCEPT_FRAME_SEMANTIC_STATE_10_3_VERSION,
    build_grounded_semantic_state_slice,
    build_semantic_state_grounding,
    build_semantic_state_grounding_guard,
    build_semantic_state_grounding_view,
)
from weilan.receipts.percept_frame_memory_activation_10_2 import (
    build_percept_frame_memory_activation_10_2_sample,
    generate_percept_frame_memory_activation_10_2_receipt,
)


@dataclass(frozen=True)
class PerceptFrameSemanticState103Receipt:
    current_version: str
    source_version: str
    source_percept_frame_memory_activation_slice_10_2_ready: bool
    source_frame_id: str
    semantic_state_slice_readable: bool
    semantic_state_grounding_created: bool
    semantic_state_grounded_slice_ready: bool
    semantic_state_grounded_as_frame_semantic_context: bool
    semantic_state_payload_ref_only: bool
    semantic_state_source_ref_preserved: bool
    semantic_state_treated_as_external_truth: bool
    semantic_state_treated_as_corpus_read: bool
    semantic_state_treated_as_vector_result: bool
    semantic_state_treated_as_runtime_decision: bool
    semantic_state_overrides_language_input: bool
    semantic_state_overrides_memory_activation: bool
    semantic_state_forces_next_frame: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    next_frame_candidate_created: bool
    output_readout_started: bool
    feedback_controller_started: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_intent_created: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    percept_frame_semantic_state_slice_10_3_ready: bool
    close_mode: str


def build_percept_frame_semantic_state_10_3_sample() -> Dict[str, object]:
    """Build the real 10.3 semantic state grounding object bundle."""

    source_10_2 = generate_percept_frame_memory_activation_10_2_receipt()
    sample = build_percept_frame_memory_activation_10_2_sample()
    frame = sample["percept_frame"]

    grounding = build_semantic_state_grounding(
        frame=frame,
    )
    grounding_guard = build_semantic_state_grounding_guard(
        frame=frame,
        grounding=grounding,
        source_percept_frame_memory_activation_slice_10_2_ready=bool(
            source_10_2["percept_frame_memory_activation_slice_10_2_ready"]
        ),
    )
    grounded_slice = build_grounded_semantic_state_slice(
        grounding=grounding,
        guard=grounding_guard,
    )
    grounding_view = build_semantic_state_grounding_view(
        frame=frame,
        guard=grounding_guard,
        grounded_slice=grounded_slice,
    )

    sample.update({
        "source_percept_frame_memory_activation_10_2_receipt": source_10_2,
        "semantic_state_grounding": grounding,
        "semantic_state_grounding_guard": grounding_guard,
        "grounded_semantic_state_slice": grounded_slice,
        "semantic_state_grounding_view": grounding_view,
    })
    return sample


def generate_percept_frame_semantic_state_10_3_receipt() -> Dict[str, object]:
    """Generate the PERCEPT-FRAME-SEMANTIC-STATE-GROUNDING-10.3 receipt."""

    sample = build_percept_frame_semantic_state_10_3_sample()

    source_10_2 = sample["source_percept_frame_memory_activation_10_2_receipt"]
    frame = sample["percept_frame"]
    grounding = sample["semantic_state_grounding"]
    grounding_guard = sample["semantic_state_grounding_guard"]
    grounding_view = sample["semantic_state_grounding_view"]

    source_percept_frame_memory_activation_slice_10_2_ready = bool(
        source_10_2["percept_frame_memory_activation_slice_10_2_ready"]
    )
    semantic_state_grounding_created = bool(grounding.grounding_ready)

    ready = all((
        source_percept_frame_memory_activation_slice_10_2_ready,
        grounding_guard.guard_passed,
        grounding_view.semantic_state_grounding_view_ready,
        grounding_view.semantic_state_slice_readable,
        semantic_state_grounding_created,
        grounding_view.semantic_state_grounded_slice_ready,
        grounding_view.semantic_state_grounded_as_frame_semantic_context,
        grounding_view.semantic_state_payload_ref_only,
        grounding_view.semantic_state_source_ref_preserved,
        grounding_view.current_frame_participation_preserved,
        grounding_view.competition_loop_preserved,
        not grounding_view.semantic_state_treated_as_external_truth,
        not grounding_view.semantic_state_treated_as_corpus_read,
        not grounding_view.semantic_state_treated_as_vector_result,
        not grounding_view.semantic_state_treated_as_runtime_decision,
        not grounding_view.semantic_state_overrides_language_input,
        not grounding_view.semantic_state_overrides_memory_activation,
        not grounding_view.semantic_state_forces_next_frame,
        not grounding_view.next_frame_candidate_created,
        not grounding_view.output_readout_started,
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

    return asdict(PerceptFrameSemanticState103Receipt(
        current_version=PERCEPT_FRAME_SEMANTIC_STATE_10_3_VERSION,
        source_version=PERCEPT_FRAME_SEMANTIC_STATE_10_3_SOURCE_VERSION,
        source_percept_frame_memory_activation_slice_10_2_ready=source_percept_frame_memory_activation_slice_10_2_ready,
        source_frame_id=frame.frame_id,
        semantic_state_slice_readable=grounding_view.semantic_state_slice_readable,
        semantic_state_grounding_created=semantic_state_grounding_created,
        semantic_state_grounded_slice_ready=grounding_view.semantic_state_grounded_slice_ready,
        semantic_state_grounded_as_frame_semantic_context=grounding_view.semantic_state_grounded_as_frame_semantic_context,
        semantic_state_payload_ref_only=grounding_view.semantic_state_payload_ref_only,
        semantic_state_source_ref_preserved=grounding_view.semantic_state_source_ref_preserved,
        semantic_state_treated_as_external_truth=grounding_view.semantic_state_treated_as_external_truth,
        semantic_state_treated_as_corpus_read=grounding_view.semantic_state_treated_as_corpus_read,
        semantic_state_treated_as_vector_result=grounding_view.semantic_state_treated_as_vector_result,
        semantic_state_treated_as_runtime_decision=grounding_view.semantic_state_treated_as_runtime_decision,
        semantic_state_overrides_language_input=grounding_view.semantic_state_overrides_language_input,
        semantic_state_overrides_memory_activation=grounding_view.semantic_state_overrides_memory_activation,
        semantic_state_forces_next_frame=grounding_view.semantic_state_forces_next_frame,
        current_frame_participation_preserved=grounding_view.current_frame_participation_preserved,
        competition_loop_preserved=grounding_view.competition_loop_preserved,
        next_frame_candidate_created=grounding_view.next_frame_candidate_created,
        output_readout_started=grounding_view.output_readout_started,
        feedback_controller_started=grounding_view.feedback_controller_started,
        runtime_decision_finalized=grounding_view.runtime_decision_finalized,
        runtime_execution_started=grounding_view.runtime_execution_started,
        memory_write_performed=grounding_view.memory_write_performed,
        output_intent_created=grounding_view.output_intent_created,
        output_created=grounding_view.output_created,
        corpus_loaded=grounding_view.corpus_loaded,
        vector_connected=grounding_view.vector_connected,
        frontend_started=grounding_view.frontend_started,
        percept_frame_semantic_state_slice_10_3_ready=ready,
        close_mode="semantic_state_grounded_as_frame_semantic_context_only",
    ))


def main() -> None:
    receipt = generate_percept_frame_semantic_state_10_3_receipt()
    print("=" * 60)
    print("=== PERCEPT FRAME SEMANTIC STATE 10.3 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["percept_frame_semantic_state_slice_10_3_ready"]:
        print("PERCEPT-FRAME-SEMANTIC-STATE-GROUNDING-10.3 PASSED")
    else:
        print("PERCEPT-FRAME-SEMANTIC-STATE-GROUNDING-10.3 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
