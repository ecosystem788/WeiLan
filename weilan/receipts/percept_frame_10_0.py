"""Receipt for PERCEPT-FRAME-10.0."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.percept_frame.frame import (
    PERCEPT_FRAME_10_0_SOURCE_VERSION,
    PERCEPT_FRAME_10_0_VERSION,
    build_language_input_slice,
    build_memory_activation_slice,
    build_output_residue_slice,
    build_percept_frame,
    build_percept_frame_guard,
    build_percept_frame_view,
    build_runtime_state_slice,
    build_semantic_state_slice,
)
from weilan.receipts.runtime_memory_9_close import generate_runtime_memory_9_close_receipt


@dataclass(frozen=True)
class PerceptFrame100Receipt:
    current_version: str
    source_version: str
    source_runtime_memory_9_close_ready: bool
    source_runtime_memory_minimal_loop_ready: bool
    source_runtime_trace_id: str
    percept_frame_created: bool
    percept_frame_slice_count: int
    required_slices_present: bool
    language_first: bool
    language_input_slice_ready: bool
    memory_activation_slice_ready: bool
    semantic_state_slice_ready: bool
    runtime_state_slice_ready: bool
    output_residue_slice_ready: bool
    all_slices_payload_ref_only: bool
    frame_guard_checked: bool
    current_frame_participation_preserved: bool
    memory_activation_within_budget: bool
    competition_loop_preserved: bool
    memory_bias_blocks_current_frame: bool
    memory_bias_forces_next_frame: bool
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
    percept_frame_10_0_ready: bool
    close_mode: str


def build_percept_frame_10_0_sample() -> Dict[str, object]:
    """Build the real 10.0 percept frame object bundle."""

    source_9_close = generate_runtime_memory_9_close_receipt()
    source_runtime_trace_id = str(source_9_close["source_runtime_trace_id"])

    language_input_slice = build_language_input_slice()
    memory_activation_slice = build_memory_activation_slice(
        source_runtime_trace_id=source_runtime_trace_id,
    )
    semantic_state_slice = build_semantic_state_slice()
    runtime_state_slice = build_runtime_state_slice(
        source_runtime_trace_id=source_runtime_trace_id,
    )
    output_residue_slice = build_output_residue_slice()
    frame = build_percept_frame(
        language_input_slice=language_input_slice,
        memory_activation_slice=memory_activation_slice,
        semantic_state_slice=semantic_state_slice,
        runtime_state_slice=runtime_state_slice,
        output_residue_slice=output_residue_slice,
        source_runtime_trace_id=source_runtime_trace_id,
    )
    guard = build_percept_frame_guard(
        frame=frame,
        source_runtime_memory_9_close_ready=bool(source_9_close["runtime_memory_9_close_ready"]),
    )
    view = build_percept_frame_view(
        frame=frame,
        guard=guard,
    )

    return {
        "source_runtime_memory_9_close_receipt": source_9_close,
        "language_input_slice": language_input_slice,
        "memory_activation_slice": memory_activation_slice,
        "semantic_state_slice": semantic_state_slice,
        "runtime_state_slice": runtime_state_slice,
        "output_residue_slice": output_residue_slice,
        "percept_frame": frame,
        "percept_frame_guard": guard,
        "percept_frame_view": view,
    }


def generate_percept_frame_10_0_receipt() -> Dict[str, object]:
    """Generate the PERCEPT-FRAME-10.0 receipt."""

    sample = build_percept_frame_10_0_sample()

    source_9_close = sample["source_runtime_memory_9_close_receipt"]
    frame = sample["percept_frame"]
    guard = sample["percept_frame_guard"]
    view = sample["percept_frame_view"]

    source_runtime_memory_9_close_ready = bool(source_9_close["runtime_memory_9_close_ready"])
    source_runtime_memory_minimal_loop_ready = bool(source_9_close["runtime_memory_minimal_loop_ready"])
    required_slices_present = bool(guard.required_slices_present)
    next_frame_candidate_created = False
    output_intent_created = False

    ready = all((
        source_runtime_memory_9_close_ready,
        source_runtime_memory_minimal_loop_ready,
        view.percept_frame_view_ready,
        view.percept_frame_created,
        required_slices_present,
        frame.language_first,
        view.language_input_slice_ready,
        view.memory_activation_slice_ready,
        view.semantic_state_slice_ready,
        view.runtime_state_slice_ready,
        view.output_residue_slice_ready,
        view.all_slices_payload_ref_only,
        view.frame_guard_checked,
        view.current_frame_participation_preserved,
        view.memory_activation_within_budget,
        view.competition_loop_preserved,
        not view.memory_bias_blocks_current_frame,
        not view.memory_bias_forces_next_frame,
        not next_frame_candidate_created,
        not view.output_readout_started,
        not view.feedback_controller_started,
        not view.runtime_decision_finalized,
        not view.runtime_execution_started,
        not view.memory_write_performed,
        not output_intent_created,
        not view.output_created,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.frontend_started,
    ))

    return asdict(PerceptFrame100Receipt(
        current_version=PERCEPT_FRAME_10_0_VERSION,
        source_version=PERCEPT_FRAME_10_0_SOURCE_VERSION,
        source_runtime_memory_9_close_ready=source_runtime_memory_9_close_ready,
        source_runtime_memory_minimal_loop_ready=source_runtime_memory_minimal_loop_ready,
        source_runtime_trace_id=view.source_runtime_trace_id,
        percept_frame_created=view.percept_frame_created,
        percept_frame_slice_count=frame.slice_count,
        required_slices_present=required_slices_present,
        language_first=frame.language_first,
        language_input_slice_ready=view.language_input_slice_ready,
        memory_activation_slice_ready=view.memory_activation_slice_ready,
        semantic_state_slice_ready=view.semantic_state_slice_ready,
        runtime_state_slice_ready=view.runtime_state_slice_ready,
        output_residue_slice_ready=view.output_residue_slice_ready,
        all_slices_payload_ref_only=view.all_slices_payload_ref_only,
        frame_guard_checked=view.frame_guard_checked,
        current_frame_participation_preserved=view.current_frame_participation_preserved,
        memory_activation_within_budget=view.memory_activation_within_budget,
        competition_loop_preserved=view.competition_loop_preserved,
        memory_bias_blocks_current_frame=view.memory_bias_blocks_current_frame,
        memory_bias_forces_next_frame=view.memory_bias_forces_next_frame,
        next_frame_candidate_created=next_frame_candidate_created,
        output_readout_started=view.output_readout_started,
        feedback_controller_started=view.feedback_controller_started,
        runtime_decision_finalized=view.runtime_decision_finalized,
        runtime_execution_started=view.runtime_execution_started,
        memory_write_performed=view.memory_write_performed,
        output_intent_created=output_intent_created,
        output_created=view.output_created,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        frontend_started=view.frontend_started,
        percept_frame_10_0_ready=ready,
        close_mode="language_first_percept_frame_minimum_carrying_layer",
    ))


def main() -> None:
    receipt = generate_percept_frame_10_0_receipt()
    print("=" * 60)
    print("=== PERCEPT FRAME 10.0 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["percept_frame_10_0_ready"]:
        print("PERCEPT-FRAME-10.0 PASSED")
    else:
        print("PERCEPT-FRAME-10.0 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
