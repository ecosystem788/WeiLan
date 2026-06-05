"""Receipt for PERCEPT-FRAME-MEMORY-ACTIVATION-GROUNDING-10.2."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.percept_frame.frame import (
    PERCEPT_FRAME_MEMORY_ACTIVATION_10_2_SOURCE_VERSION,
    PERCEPT_FRAME_MEMORY_ACTIVATION_10_2_VERSION,
    build_grounded_memory_activation_slice,
    build_memory_activation_grounding,
    build_memory_activation_grounding_guard,
    build_memory_activation_grounding_view,
)
from weilan.receipts.percept_frame_language_input_10_1 import (
    build_percept_frame_language_input_10_1_sample,
    generate_percept_frame_language_input_10_1_receipt,
)


@dataclass(frozen=True)
class PerceptFrameMemoryActivation102Receipt:
    current_version: str
    source_version: str
    source_percept_frame_language_input_slice_10_1_ready: bool
    source_frame_id: str
    source_runtime_trace_id: str
    memory_activation_slice_readable: bool
    memory_activation_grounding_created: bool
    memory_activation_grounded_slice_ready: bool
    memory_activation_grounded_as_frame_history_trace: bool
    memory_activation_payload_ref_only: bool
    memory_activation_source_runtime_trace_preserved: bool
    memory_activation_within_budget: bool
    memory_activation_treated_as_external_database_value: bool
    memory_activation_treated_as_external_controller: bool
    memory_activation_overrides_language_input: bool
    memory_activation_blocks_current_frame: bool
    memory_activation_forces_next_frame: bool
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
    percept_frame_memory_activation_slice_10_2_ready: bool
    close_mode: str


def build_percept_frame_memory_activation_10_2_sample() -> Dict[str, object]:
    """Build the real 10.2 memory activation grounding object bundle."""

    source_10_1 = generate_percept_frame_language_input_10_1_receipt()
    sample = build_percept_frame_language_input_10_1_sample()
    frame = sample["percept_frame"]

    grounding = build_memory_activation_grounding(
        frame=frame,
    )
    grounding_guard = build_memory_activation_grounding_guard(
        frame=frame,
        grounding=grounding,
        source_percept_frame_language_input_slice_10_1_ready=bool(
            source_10_1["percept_frame_language_input_slice_10_1_ready"]
        ),
    )
    grounded_slice = build_grounded_memory_activation_slice(
        grounding=grounding,
        guard=grounding_guard,
    )
    grounding_view = build_memory_activation_grounding_view(
        frame=frame,
        guard=grounding_guard,
        grounded_slice=grounded_slice,
    )

    sample.update({
        "source_percept_frame_language_input_10_1_receipt": source_10_1,
        "memory_activation_grounding": grounding,
        "memory_activation_grounding_guard": grounding_guard,
        "grounded_memory_activation_slice": grounded_slice,
        "memory_activation_grounding_view": grounding_view,
    })
    return sample


def generate_percept_frame_memory_activation_10_2_receipt() -> Dict[str, object]:
    """Generate the PERCEPT-FRAME-MEMORY-ACTIVATION-GROUNDING-10.2 receipt."""

    sample = build_percept_frame_memory_activation_10_2_sample()

    source_10_1 = sample["source_percept_frame_language_input_10_1_receipt"]
    frame = sample["percept_frame"]
    grounding = sample["memory_activation_grounding"]
    grounding_guard = sample["memory_activation_grounding_guard"]
    grounding_view = sample["memory_activation_grounding_view"]

    source_percept_frame_language_input_slice_10_1_ready = bool(
        source_10_1["percept_frame_language_input_slice_10_1_ready"]
    )
    memory_activation_grounding_created = bool(grounding.grounding_ready)

    ready = all((
        source_percept_frame_language_input_slice_10_1_ready,
        grounding_guard.guard_passed,
        grounding_view.memory_activation_grounding_view_ready,
        grounding_view.memory_activation_slice_readable,
        memory_activation_grounding_created,
        grounding_view.memory_activation_grounded_slice_ready,
        grounding_view.memory_activation_grounded_as_frame_history_trace,
        grounding_view.memory_activation_payload_ref_only,
        grounding_view.memory_activation_source_runtime_trace_preserved,
        grounding_view.memory_activation_within_budget,
        grounding_view.current_frame_participation_preserved,
        grounding_view.competition_loop_preserved,
        not grounding_view.memory_activation_treated_as_external_database_value,
        not grounding_view.memory_activation_treated_as_external_controller,
        not grounding_view.memory_activation_overrides_language_input,
        not grounding_view.memory_activation_blocks_current_frame,
        not grounding_view.memory_activation_forces_next_frame,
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

    return asdict(PerceptFrameMemoryActivation102Receipt(
        current_version=PERCEPT_FRAME_MEMORY_ACTIVATION_10_2_VERSION,
        source_version=PERCEPT_FRAME_MEMORY_ACTIVATION_10_2_SOURCE_VERSION,
        source_percept_frame_language_input_slice_10_1_ready=source_percept_frame_language_input_slice_10_1_ready,
        source_frame_id=frame.frame_id,
        source_runtime_trace_id=frame.source_runtime_trace_id,
        memory_activation_slice_readable=grounding_view.memory_activation_slice_readable,
        memory_activation_grounding_created=memory_activation_grounding_created,
        memory_activation_grounded_slice_ready=grounding_view.memory_activation_grounded_slice_ready,
        memory_activation_grounded_as_frame_history_trace=grounding_view.memory_activation_grounded_as_frame_history_trace,
        memory_activation_payload_ref_only=grounding_view.memory_activation_payload_ref_only,
        memory_activation_source_runtime_trace_preserved=grounding_view.memory_activation_source_runtime_trace_preserved,
        memory_activation_within_budget=grounding_view.memory_activation_within_budget,
        memory_activation_treated_as_external_database_value=grounding_view.memory_activation_treated_as_external_database_value,
        memory_activation_treated_as_external_controller=grounding_view.memory_activation_treated_as_external_controller,
        memory_activation_overrides_language_input=grounding_view.memory_activation_overrides_language_input,
        memory_activation_blocks_current_frame=grounding_view.memory_activation_blocks_current_frame,
        memory_activation_forces_next_frame=grounding_view.memory_activation_forces_next_frame,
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
        percept_frame_memory_activation_slice_10_2_ready=ready,
        close_mode="memory_activation_grounded_as_frame_history_trace_only",
    ))


def main() -> None:
    receipt = generate_percept_frame_memory_activation_10_2_receipt()
    print("=" * 60)
    print("=== PERCEPT FRAME MEMORY ACTIVATION 10.2 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["percept_frame_memory_activation_slice_10_2_ready"]:
        print("PERCEPT-FRAME-MEMORY-ACTIVATION-GROUNDING-10.2 PASSED")
    else:
        print("PERCEPT-FRAME-MEMORY-ACTIVATION-GROUNDING-10.2 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
