"""Close receipt for OUTPUT-READOUT-SHADOW 11.x."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.output.readout_shadow import (
    OUTPUT_READOUT_SHADOW_11_CLOSE_SOURCE_VERSION,
    OUTPUT_READOUT_SHADOW_11_CLOSE_VERSION,
    build_output_readout_shadow_guard,
    build_output_readout_shadow_view,
    build_output_shadow_readout_trace,
    build_verified_percept_frame_read_boundary,
)
from weilan.receipts.percept_frame_10_close import (
    generate_percept_frame_10_close_receipt,
)
from weilan.receipts.percept_frame_output_residue_10_5 import (
    build_percept_frame_output_residue_10_5_sample,
)


@dataclass(frozen=True)
class OutputReadoutShadow11CloseReceipt:
    current_version: str
    source_version: str
    source_percept_frame_10_close_ready: bool
    source_frame_id: str
    source_runtime_trace_id: str
    frame_read_boundary_complete: bool
    all_required_slices_grounded: bool
    future_output_must_read_from_frame: bool
    scattered_runtime_memory_semantic_output_reads_blocked: bool
    readout_source_is_frame: bool
    output_shadow_readout_created: bool
    shadow_trace_evidence_recorded: bool
    all_shadow_reads_payload_ref_only: bool
    language_input_shadow_read: bool
    memory_activation_shadow_read: bool
    semantic_state_shadow_read: bool
    runtime_state_shadow_read: bool
    output_residue_shadow_read: bool
    output_readout_shadow_ready: bool
    scattered_runtime_read_used: bool
    scattered_memory_read_used: bool
    scattered_semantic_read_used: bool
    scattered_output_read_used: bool
    output_readout_started: bool
    shadow_readout_started: bool
    feedback_controller_started: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_intent_created: bool
    real_output_created: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    output_readout_shadow_11_close_ready: bool
    close_mode: str


def build_output_readout_shadow_11_close_sample() -> Dict[str, object]:
    """Build the 11.x shadow readout object bundle from 10.close only."""

    source_10_close = generate_percept_frame_10_close_receipt()
    sample = build_percept_frame_output_residue_10_5_sample()

    boundary = build_verified_percept_frame_read_boundary(
        source_10_close_receipt=source_10_close,
        grounded_language_input_slice=sample["grounded_language_input_slice"],
        grounded_memory_activation_slice=sample["grounded_memory_activation_slice"],
        grounded_semantic_state_slice=sample["grounded_semantic_state_slice"],
        grounded_runtime_state_slice=sample["grounded_runtime_state_slice"],
        grounded_output_residue_slice=sample["grounded_output_residue_slice"],
    )
    trace = build_output_shadow_readout_trace(boundary=boundary)
    guard = build_output_readout_shadow_guard(boundary=boundary, trace=trace)
    view = build_output_readout_shadow_view(
        boundary=boundary,
        trace=trace,
        guard=guard,
    )

    return {
        "source_percept_frame_10_close_receipt": source_10_close,
        "verified_percept_frame_read_boundary": boundary,
        "output_shadow_readout_trace": trace,
        "output_readout_shadow_guard": guard,
        "output_readout_shadow_view": view,
    }


def generate_output_readout_shadow_11_close_receipt() -> Dict[str, object]:
    """Generate the OUTPUT-READOUT-SHADOW-11.close receipt."""

    sample = build_output_readout_shadow_11_close_sample()

    source_10_close = sample["source_percept_frame_10_close_receipt"]
    boundary = sample["verified_percept_frame_read_boundary"]
    trace = sample["output_shadow_readout_trace"]
    guard = sample["output_readout_shadow_guard"]
    view = sample["output_readout_shadow_view"]

    ready = all((
        view.output_readout_shadow_view_ready,
        guard.guard_passed,
        boundary.boundary_ready,
        trace.trace_ready,
        boundary.source_percept_frame_10_close_ready,
        boundary.frame_read_boundary_complete,
        boundary.all_required_slices_grounded,
        boundary.future_output_must_read_from_frame,
        boundary.scattered_runtime_memory_semantic_output_reads_blocked,
        view.readout_source_is_frame,
        view.output_shadow_readout_created,
        view.shadow_trace_evidence_recorded,
        view.all_shadow_reads_payload_ref_only,
        view.language_input_shadow_read,
        view.memory_activation_shadow_read,
        view.semantic_state_shadow_read,
        view.runtime_state_shadow_read,
        view.output_residue_shadow_read,
        not view.scattered_runtime_read_used,
        not view.scattered_memory_read_used,
        not view.scattered_semantic_read_used,
        not view.scattered_output_read_used,
        not view.output_readout_started,
        view.shadow_readout_started,
        not view.feedback_controller_started,
        not view.runtime_execution_started,
        not view.memory_write_performed,
        not view.output_intent_created,
        not view.real_output_created,
        not view.output_created,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.frontend_started,
        bool(source_10_close["percept_frame_10_close_ready"]),
    ))

    return asdict(OutputReadoutShadow11CloseReceipt(
        current_version=OUTPUT_READOUT_SHADOW_11_CLOSE_VERSION,
        source_version=OUTPUT_READOUT_SHADOW_11_CLOSE_SOURCE_VERSION,
        source_percept_frame_10_close_ready=boundary.source_percept_frame_10_close_ready,
        source_frame_id=boundary.source_frame_id,
        source_runtime_trace_id=boundary.source_runtime_trace_id,
        frame_read_boundary_complete=boundary.frame_read_boundary_complete,
        all_required_slices_grounded=boundary.all_required_slices_grounded,
        future_output_must_read_from_frame=boundary.future_output_must_read_from_frame,
        scattered_runtime_memory_semantic_output_reads_blocked=boundary.scattered_runtime_memory_semantic_output_reads_blocked,
        readout_source_is_frame=view.readout_source_is_frame,
        output_shadow_readout_created=view.output_shadow_readout_created,
        shadow_trace_evidence_recorded=view.shadow_trace_evidence_recorded,
        all_shadow_reads_payload_ref_only=view.all_shadow_reads_payload_ref_only,
        language_input_shadow_read=view.language_input_shadow_read,
        memory_activation_shadow_read=view.memory_activation_shadow_read,
        semantic_state_shadow_read=view.semantic_state_shadow_read,
        runtime_state_shadow_read=view.runtime_state_shadow_read,
        output_residue_shadow_read=view.output_residue_shadow_read,
        output_readout_shadow_ready=ready,
        scattered_runtime_read_used=view.scattered_runtime_read_used,
        scattered_memory_read_used=view.scattered_memory_read_used,
        scattered_semantic_read_used=view.scattered_semantic_read_used,
        scattered_output_read_used=view.scattered_output_read_used,
        output_readout_started=view.output_readout_started,
        shadow_readout_started=view.shadow_readout_started,
        feedback_controller_started=view.feedback_controller_started,
        runtime_execution_started=view.runtime_execution_started,
        memory_write_performed=view.memory_write_performed,
        output_intent_created=view.output_intent_created,
        real_output_created=view.real_output_created,
        output_created=view.output_created,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        frontend_started=view.frontend_started,
        output_readout_shadow_11_close_ready=ready,
        close_mode="frame_sourced_shadow_readout_only",
    ))


def main() -> None:
    receipt = generate_output_readout_shadow_11_close_receipt()
    print("=" * 60)
    print("=== OUTPUT READOUT SHADOW 11 CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["output_readout_shadow_11_close_ready"]:
        print("OUTPUT-READOUT-SHADOW-11.close PASSED")
    else:
        print("OUTPUT-READOUT-SHADOW-11.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
