"""Receipt for PERCEPT-FRAME-RUNTIME-STATE-GROUNDING-10.4."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.percept_frame.frame import (
    PERCEPT_FRAME_RUNTIME_STATE_10_4_SOURCE_VERSION,
    PERCEPT_FRAME_RUNTIME_STATE_10_4_VERSION,
    build_grounded_runtime_state_slice,
    build_runtime_state_grounding,
    build_runtime_state_grounding_guard,
    build_runtime_state_grounding_view,
)
from weilan.receipts.percept_frame_semantic_state_10_3 import (
    build_percept_frame_semantic_state_10_3_sample,
    generate_percept_frame_semantic_state_10_3_receipt,
)


@dataclass(frozen=True)
class PerceptFrameRuntimeState104Receipt:
    current_version: str
    source_version: str
    source_percept_frame_semantic_state_slice_10_3_ready: bool
    source_frame_id: str
    source_runtime_trace_id: str
    runtime_state_slice_readable: bool
    runtime_state_grounding_created: bool
    runtime_state_grounded_slice_ready: bool
    runtime_state_grounded_as_frame_runtime_candidate_trace: bool
    runtime_state_payload_ref_only: bool
    runtime_state_source_runtime_trace_preserved: bool
    runtime_state_treated_as_runtime_decision: bool
    runtime_state_treated_as_execution_instruction: bool
    runtime_state_treated_as_output_intent: bool
    runtime_state_changes_next_decision_candidate: bool
    runtime_state_creates_next_frame_candidate: bool
    runtime_state_overrides_language_input: bool
    runtime_state_overrides_memory_activation: bool
    runtime_state_overrides_semantic_state: bool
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
    percept_frame_runtime_state_slice_10_4_ready: bool
    close_mode: str


def build_percept_frame_runtime_state_10_4_sample() -> Dict[str, object]:
    """Build the real 10.4 runtime state grounding object bundle."""

    source_10_3 = generate_percept_frame_semantic_state_10_3_receipt()
    sample = build_percept_frame_semantic_state_10_3_sample()
    frame = sample["percept_frame"]

    grounding = build_runtime_state_grounding(
        frame=frame,
    )
    grounding_guard = build_runtime_state_grounding_guard(
        frame=frame,
        grounding=grounding,
        source_percept_frame_semantic_state_slice_10_3_ready=bool(
            source_10_3["percept_frame_semantic_state_slice_10_3_ready"]
        ),
    )
    grounded_slice = build_grounded_runtime_state_slice(
        grounding=grounding,
        guard=grounding_guard,
    )
    grounding_view = build_runtime_state_grounding_view(
        frame=frame,
        guard=grounding_guard,
        grounded_slice=grounded_slice,
    )

    sample.update({
        "source_percept_frame_semantic_state_10_3_receipt": source_10_3,
        "runtime_state_grounding": grounding,
        "runtime_state_grounding_guard": grounding_guard,
        "grounded_runtime_state_slice": grounded_slice,
        "runtime_state_grounding_view": grounding_view,
    })
    return sample


def generate_percept_frame_runtime_state_10_4_receipt() -> Dict[str, object]:
    """Generate the PERCEPT-FRAME-RUNTIME-STATE-GROUNDING-10.4 receipt."""

    sample = build_percept_frame_runtime_state_10_4_sample()

    source_10_3 = sample["source_percept_frame_semantic_state_10_3_receipt"]
    frame = sample["percept_frame"]
    grounding = sample["runtime_state_grounding"]
    grounding_guard = sample["runtime_state_grounding_guard"]
    grounding_view = sample["runtime_state_grounding_view"]

    source_percept_frame_semantic_state_slice_10_3_ready = bool(
        source_10_3["percept_frame_semantic_state_slice_10_3_ready"]
    )
    runtime_state_grounding_created = bool(grounding.grounding_ready)

    ready = all((
        source_percept_frame_semantic_state_slice_10_3_ready,
        grounding_guard.guard_passed,
        grounding_view.runtime_state_grounding_view_ready,
        grounding_view.runtime_state_slice_readable,
        runtime_state_grounding_created,
        grounding_view.runtime_state_grounded_slice_ready,
        grounding_view.runtime_state_grounded_as_frame_runtime_candidate_trace,
        grounding_view.runtime_state_payload_ref_only,
        grounding_view.runtime_state_source_runtime_trace_preserved,
        grounding_view.current_frame_participation_preserved,
        grounding_view.competition_loop_preserved,
        not grounding_view.runtime_state_treated_as_runtime_decision,
        not grounding_view.runtime_state_treated_as_execution_instruction,
        not grounding_view.runtime_state_treated_as_output_intent,
        not grounding_view.runtime_state_changes_next_decision_candidate,
        not grounding_view.runtime_state_creates_next_frame_candidate,
        not grounding_view.runtime_state_overrides_language_input,
        not grounding_view.runtime_state_overrides_memory_activation,
        not grounding_view.runtime_state_overrides_semantic_state,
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

    return asdict(PerceptFrameRuntimeState104Receipt(
        current_version=PERCEPT_FRAME_RUNTIME_STATE_10_4_VERSION,
        source_version=PERCEPT_FRAME_RUNTIME_STATE_10_4_SOURCE_VERSION,
        source_percept_frame_semantic_state_slice_10_3_ready=source_percept_frame_semantic_state_slice_10_3_ready,
        source_frame_id=frame.frame_id,
        source_runtime_trace_id=frame.source_runtime_trace_id,
        runtime_state_slice_readable=grounding_view.runtime_state_slice_readable,
        runtime_state_grounding_created=runtime_state_grounding_created,
        runtime_state_grounded_slice_ready=grounding_view.runtime_state_grounded_slice_ready,
        runtime_state_grounded_as_frame_runtime_candidate_trace=grounding_view.runtime_state_grounded_as_frame_runtime_candidate_trace,
        runtime_state_payload_ref_only=grounding_view.runtime_state_payload_ref_only,
        runtime_state_source_runtime_trace_preserved=grounding_view.runtime_state_source_runtime_trace_preserved,
        runtime_state_treated_as_runtime_decision=grounding_view.runtime_state_treated_as_runtime_decision,
        runtime_state_treated_as_execution_instruction=grounding_view.runtime_state_treated_as_execution_instruction,
        runtime_state_treated_as_output_intent=grounding_view.runtime_state_treated_as_output_intent,
        runtime_state_changes_next_decision_candidate=grounding_view.runtime_state_changes_next_decision_candidate,
        runtime_state_creates_next_frame_candidate=grounding_view.runtime_state_creates_next_frame_candidate,
        runtime_state_overrides_language_input=grounding_view.runtime_state_overrides_language_input,
        runtime_state_overrides_memory_activation=grounding_view.runtime_state_overrides_memory_activation,
        runtime_state_overrides_semantic_state=grounding_view.runtime_state_overrides_semantic_state,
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
        percept_frame_runtime_state_slice_10_4_ready=ready,
        close_mode="runtime_state_grounded_as_frame_runtime_candidate_trace_only",
    ))


def main() -> None:
    receipt = generate_percept_frame_runtime_state_10_4_receipt()
    print("=" * 60)
    print("=== PERCEPT FRAME RUNTIME STATE 10.4 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["percept_frame_runtime_state_slice_10_4_ready"]:
        print("PERCEPT-FRAME-RUNTIME-STATE-GROUNDING-10.4 PASSED")
    else:
        print("PERCEPT-FRAME-RUNTIME-STATE-GROUNDING-10.4 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
