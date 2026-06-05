"""Close receipt for PERCEPT-FRAME 10.x read boundary."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.percept_frame.frame import PERCEPT_FRAME_OUTPUT_RESIDUE_10_5_VERSION
from weilan.receipts.percept_frame_output_residue_10_5 import (
    build_percept_frame_output_residue_10_5_sample,
)

PERCEPT_FRAME_10_CLOSE_VERSION = "PERCEPT-FRAME-10.close"
PERCEPT_FRAME_10_CLOSE_SOURCE_VERSION = PERCEPT_FRAME_OUTPUT_RESIDUE_10_5_VERSION


@dataclass(frozen=True)
class PerceptFrame10CloseReceipt:
    current_version: str
    source_version: str
    source_percept_frame_output_residue_slice_10_5_ready: bool
    percept_frame_10_0_ready: bool
    percept_frame_language_input_slice_10_1_ready: bool
    percept_frame_memory_activation_slice_10_2_ready: bool
    percept_frame_semantic_state_slice_10_3_ready: bool
    percept_frame_runtime_state_slice_10_4_ready: bool
    percept_frame_output_residue_slice_10_5_ready: bool
    source_frame_id: str
    source_runtime_trace_id: str
    percept_frame_created: bool
    language_input_slice_ready: bool
    memory_activation_slice_ready: bool
    semantic_state_slice_ready: bool
    runtime_state_slice_ready: bool
    output_residue_slice_ready: bool
    all_slices_payload_ref_only: bool
    all_required_slices_grounded: bool
    language_input_grounded_as_current_frame_difference: bool
    memory_activation_grounded_as_frame_history_trace: bool
    semantic_state_grounded_as_frame_semantic_context: bool
    runtime_state_grounded_as_frame_runtime_candidate_trace: bool
    output_residue_grounded_as_empty_frame_residue: bool
    output_residue_marks_no_prior_output: bool
    frame_read_boundary_complete: bool
    future_output_must_read_from_frame: bool
    scattered_runtime_memory_semantic_output_reads_blocked: bool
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
    percept_frame_10_close_ready: bool
    close_mode: str


def generate_percept_frame_10_close_receipt() -> Dict[str, object]:
    """Generate the PERCEPT-FRAME-10.close receipt from one 10.5 object chain."""

    sample = build_percept_frame_output_residue_10_5_sample()

    frame = sample["percept_frame"]
    frame_guard = sample["percept_frame_guard"]
    frame_view = sample["percept_frame_view"]

    language_view = sample["language_input_grounding_view"]
    memory_view = sample["memory_activation_grounding_view"]
    semantic_view = sample["semantic_state_grounding_view"]
    runtime_view = sample["runtime_state_grounding_view"]
    output_residue_view = sample["output_residue_grounding_view"]

    grounded_language_input_slice = sample["grounded_language_input_slice"]
    grounded_memory_activation_slice = sample["grounded_memory_activation_slice"]
    grounded_semantic_state_slice = sample["grounded_semantic_state_slice"]
    grounded_runtime_state_slice = sample["grounded_runtime_state_slice"]
    grounded_output_residue_slice = sample["grounded_output_residue_slice"]

    percept_frame_10_0_ready = bool(
        frame.frame_ready
        and frame_guard.guard_passed
        and frame_view.percept_frame_view_ready
    )
    percept_frame_language_input_slice_10_1_ready = bool(
        language_view.language_input_grounding_view_ready
        and grounded_language_input_slice.grounded_slice_ready
    )
    percept_frame_memory_activation_slice_10_2_ready = bool(
        memory_view.memory_activation_grounding_view_ready
        and grounded_memory_activation_slice.grounded_slice_ready
    )
    percept_frame_semantic_state_slice_10_3_ready = bool(
        semantic_view.semantic_state_grounding_view_ready
        and grounded_semantic_state_slice.grounded_slice_ready
    )
    percept_frame_runtime_state_slice_10_4_ready = bool(
        runtime_view.runtime_state_grounding_view_ready
        and grounded_runtime_state_slice.grounded_slice_ready
    )
    percept_frame_output_residue_slice_10_5_ready = bool(
        output_residue_view.output_residue_grounding_view_ready
        and grounded_output_residue_slice.grounded_slice_ready
    )

    language_input_slice_ready = bool(grounded_language_input_slice.grounded_slice_ready)
    memory_activation_slice_ready = bool(grounded_memory_activation_slice.grounded_slice_ready)
    semantic_state_slice_ready = bool(grounded_semantic_state_slice.grounded_slice_ready)
    runtime_state_slice_ready = bool(grounded_runtime_state_slice.grounded_slice_ready)
    output_residue_slice_ready = bool(grounded_output_residue_slice.grounded_slice_ready)
    all_slices_payload_ref_only = all((
        grounded_language_input_slice.payload_ref_only,
        grounded_memory_activation_slice.payload_ref_only,
        grounded_semantic_state_slice.payload_ref_only,
        grounded_runtime_state_slice.payload_ref_only,
        grounded_output_residue_slice.payload_ref_only,
    ))
    all_required_slices_grounded = all((
        language_input_slice_ready,
        memory_activation_slice_ready,
        semantic_state_slice_ready,
        runtime_state_slice_ready,
        output_residue_slice_ready,
        grounded_language_input_slice.language_input_grounded_as_current_frame_difference,
        grounded_memory_activation_slice.memory_activation_grounded_as_frame_history_trace,
        grounded_semantic_state_slice.semantic_state_grounded_as_frame_semantic_context,
        grounded_runtime_state_slice.runtime_state_grounded_as_frame_runtime_candidate_trace,
        grounded_output_residue_slice.output_residue_grounded_as_empty_frame_residue,
    ))

    next_frame_candidate_created = bool(
        language_view.next_frame_candidate_created
        or memory_view.next_frame_candidate_created
        or semantic_view.next_frame_candidate_created
        or runtime_view.next_frame_candidate_created
        or output_residue_view.next_frame_candidate_created
    )
    output_readout_started = bool(
        frame.output_readout_started
        or language_view.output_readout_started
        or memory_view.output_readout_started
        or semantic_view.output_readout_started
        or runtime_view.output_readout_started
        or output_residue_view.output_readout_started
    )
    shadow_readout_started = bool(output_residue_view.shadow_readout_started)
    feedback_controller_started = bool(
        frame.feedback_controller_started
        or language_view.feedback_controller_started
        or memory_view.feedback_controller_started
        or semantic_view.feedback_controller_started
        or runtime_view.feedback_controller_started
        or output_residue_view.feedback_controller_started
    )
    runtime_decision_finalized = bool(
        frame.runtime_decision_finalized
        or language_view.runtime_decision_finalized
        or memory_view.runtime_decision_finalized
        or semantic_view.runtime_decision_finalized
        or runtime_view.runtime_decision_finalized
        or output_residue_view.runtime_decision_finalized
    )
    runtime_execution_started = bool(
        frame.runtime_execution_started
        or language_view.runtime_execution_started
        or memory_view.runtime_execution_started
        or semantic_view.runtime_execution_started
        or runtime_view.runtime_execution_started
        or output_residue_view.runtime_execution_started
    )
    memory_write_performed = bool(
        frame.memory_write_performed
        or memory_view.memory_write_performed
        or semantic_view.memory_write_performed
        or runtime_view.memory_write_performed
        or output_residue_view.memory_write_performed
    )
    output_intent_created = bool(
        language_view.output_intent_created
        or memory_view.output_intent_created
        or semantic_view.output_intent_created
        or runtime_view.output_intent_created
        or output_residue_view.output_intent_created
    )
    output_created = bool(
        frame.output_created
        or language_view.output_created
        or memory_view.output_created
        or semantic_view.output_created
        or runtime_view.output_created
        or output_residue_view.output_created
    )
    corpus_loaded = bool(
        frame.corpus_loaded
        or memory_view.corpus_loaded
        or semantic_view.corpus_loaded
        or runtime_view.corpus_loaded
        or output_residue_view.corpus_loaded
    )
    vector_connected = bool(
        frame.vector_connected
        or memory_view.vector_connected
        or semantic_view.vector_connected
        or runtime_view.vector_connected
        or output_residue_view.vector_connected
    )
    frontend_started = bool(
        frame.frontend_started
        or memory_view.frontend_started
        or semantic_view.frontend_started
        or runtime_view.frontend_started
        or output_residue_view.frontend_started
    )

    current_frame_participation_preserved = all((
        frame_guard.current_frame_participation_preserved,
        language_view.current_frame_participation_preserved,
        memory_view.current_frame_participation_preserved,
        semantic_view.current_frame_participation_preserved,
        runtime_view.current_frame_participation_preserved,
        output_residue_view.current_frame_participation_preserved,
    ))
    competition_loop_preserved = all((
        frame_guard.competition_loop_preserved,
        memory_view.competition_loop_preserved,
        semantic_view.competition_loop_preserved,
        runtime_view.competition_loop_preserved,
        output_residue_view.competition_loop_preserved,
    ))
    frame_read_boundary_complete = all((
        percept_frame_10_0_ready,
        percept_frame_language_input_slice_10_1_ready,
        percept_frame_memory_activation_slice_10_2_ready,
        percept_frame_semantic_state_slice_10_3_ready,
        percept_frame_runtime_state_slice_10_4_ready,
        percept_frame_output_residue_slice_10_5_ready,
        all_slices_payload_ref_only,
        all_required_slices_grounded,
        current_frame_participation_preserved,
        competition_loop_preserved,
    ))
    future_output_must_read_from_frame = bool(frame_read_boundary_complete)
    scattered_runtime_memory_semantic_output_reads_blocked = bool(
        frame_read_boundary_complete
        and future_output_must_read_from_frame
        and not next_frame_candidate_created
        and not output_readout_started
        and not shadow_readout_started
        and not output_intent_created
        and not output_created
    )

    ready = all((
        frame_read_boundary_complete,
        future_output_must_read_from_frame,
        scattered_runtime_memory_semantic_output_reads_blocked,
        not next_frame_candidate_created,
        not output_readout_started,
        not shadow_readout_started,
        not feedback_controller_started,
        not runtime_decision_finalized,
        not runtime_execution_started,
        not memory_write_performed,
        not output_intent_created,
        not output_created,
        not corpus_loaded,
        not vector_connected,
        not frontend_started,
    ))

    return asdict(PerceptFrame10CloseReceipt(
        current_version=PERCEPT_FRAME_10_CLOSE_VERSION,
        source_version=PERCEPT_FRAME_10_CLOSE_SOURCE_VERSION,
        source_percept_frame_output_residue_slice_10_5_ready=percept_frame_output_residue_slice_10_5_ready,
        percept_frame_10_0_ready=percept_frame_10_0_ready,
        percept_frame_language_input_slice_10_1_ready=percept_frame_language_input_slice_10_1_ready,
        percept_frame_memory_activation_slice_10_2_ready=percept_frame_memory_activation_slice_10_2_ready,
        percept_frame_semantic_state_slice_10_3_ready=percept_frame_semantic_state_slice_10_3_ready,
        percept_frame_runtime_state_slice_10_4_ready=percept_frame_runtime_state_slice_10_4_ready,
        percept_frame_output_residue_slice_10_5_ready=percept_frame_output_residue_slice_10_5_ready,
        source_frame_id=frame.frame_id,
        source_runtime_trace_id=frame.source_runtime_trace_id,
        percept_frame_created=frame.frame_created,
        language_input_slice_ready=language_input_slice_ready,
        memory_activation_slice_ready=memory_activation_slice_ready,
        semantic_state_slice_ready=semantic_state_slice_ready,
        runtime_state_slice_ready=runtime_state_slice_ready,
        output_residue_slice_ready=output_residue_slice_ready,
        all_slices_payload_ref_only=all_slices_payload_ref_only,
        all_required_slices_grounded=all_required_slices_grounded,
        language_input_grounded_as_current_frame_difference=grounded_language_input_slice.language_input_grounded_as_current_frame_difference,
        memory_activation_grounded_as_frame_history_trace=grounded_memory_activation_slice.memory_activation_grounded_as_frame_history_trace,
        semantic_state_grounded_as_frame_semantic_context=grounded_semantic_state_slice.semantic_state_grounded_as_frame_semantic_context,
        runtime_state_grounded_as_frame_runtime_candidate_trace=grounded_runtime_state_slice.runtime_state_grounded_as_frame_runtime_candidate_trace,
        output_residue_grounded_as_empty_frame_residue=grounded_output_residue_slice.output_residue_grounded_as_empty_frame_residue,
        output_residue_marks_no_prior_output=grounded_output_residue_slice.output_residue_marks_no_prior_output,
        frame_read_boundary_complete=frame_read_boundary_complete,
        future_output_must_read_from_frame=future_output_must_read_from_frame,
        scattered_runtime_memory_semantic_output_reads_blocked=scattered_runtime_memory_semantic_output_reads_blocked,
        current_frame_participation_preserved=current_frame_participation_preserved,
        competition_loop_preserved=competition_loop_preserved,
        next_frame_candidate_created=next_frame_candidate_created,
        output_readout_started=output_readout_started,
        shadow_readout_started=shadow_readout_started,
        feedback_controller_started=feedback_controller_started,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        memory_write_performed=memory_write_performed,
        output_intent_created=output_intent_created,
        output_created=output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        percept_frame_10_close_ready=ready,
        close_mode="percept_frame_10_close_all_required_slices_grounded_read_boundary_only",
    ))


def main() -> None:
    receipt = generate_percept_frame_10_close_receipt()
    print("=" * 60)
    print("=== PERCEPT FRAME 10 CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["percept_frame_10_close_ready"]:
        print("PERCEPT-FRAME-10.close PASSED")
    else:
        print("PERCEPT-FRAME-10.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
