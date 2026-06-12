"""WeiLan frame-sourced output readout shadow.

OUTPUT-READOUT-SHADOW-11.close opens only a shadow read from the verified
percept frame boundary. It records payload refs that output would read later,
but it does not create output intent, real output, runtime execution, feedback
control, memory writes, or external scale machinery.
"""

from dataclasses import dataclass
from typing import Mapping, Tuple

from weilan.percept_frame.frame import (
    GroundedLanguageInputSlice,
    GroundedMemoryActivationSlice,
    GroundedOutputResidueSlice,
    GroundedRuntimeStateSlice,
    GroundedSemanticStateSlice,
)

OUTPUT_READOUT_SHADOW_11_CLOSE_VERSION = "OUTPUT-READOUT-SHADOW-11.close"
OUTPUT_READOUT_SHADOW_11_CLOSE_SOURCE_VERSION = "PERCEPT-FRAME-10.close"
OUTPUT_READOUT_SHADOW_MODE = "frame_payload_ref_shadow_readout"


@dataclass(frozen=True)
class VerifiedPerceptFrameReadBoundary:
    """Verified 10.close frame boundary narrowed for output shadow reads."""

    boundary_id: str
    source_version: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_percept_frame_10_close_ready: bool
    frame_read_boundary_complete: bool
    all_required_slices_grounded: bool
    future_output_must_read_from_frame: bool
    scattered_runtime_memory_semantic_output_reads_blocked: bool
    language_input_payload_ref: str
    memory_activation_payload_ref: str
    semantic_state_payload_ref: str
    runtime_state_payload_ref: str
    output_residue_payload_ref: str
    all_shadow_refs_payload_ref_only: bool
    boundary_source_is_verified_frame: bool
    boundary_ready: bool


@dataclass(frozen=True)
class OutputShadowReadoutTrace:
    """Trace evidence for the frame refs a future output would read."""

    trace_id: str
    source_boundary_id: str
    source_frame_id: str
    readout_mode: str
    readout_source_is_frame: bool
    output_shadow_readout_created: bool
    shadow_trace_evidence_recorded: bool
    readout_payload_refs: Tuple[str, ...]
    language_input_shadow_read: bool
    memory_activation_shadow_read: bool
    semantic_state_shadow_read: bool
    runtime_state_shadow_read: bool
    output_residue_shadow_read: bool
    all_shadow_reads_payload_ref_only: bool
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
    trace_ready: bool


@dataclass(frozen=True)
class OutputReadoutShadowGuard:
    """Guard 11.x shadow readout against non-frame reads and side effects."""

    guard_id: str
    source_boundary_id: str
    source_trace_id: str
    source_percept_frame_10_close_ready: bool
    boundary_source_is_verified_frame: bool
    readout_source_is_frame: bool
    all_shadow_reads_payload_ref_only: bool
    scattered_runtime_read_used: bool
    scattered_memory_read_used: bool
    scattered_semantic_read_used: bool
    scattered_output_read_used: bool
    output_intent_allowed: bool = False
    real_output_allowed: bool = False
    runtime_execution_allowed: bool = False
    feedback_controller_allowed: bool = False
    memory_write_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class OutputReadoutShadowView:
    """View proving 11.x opened only a frame-sourced shadow readout."""

    view_id: str
    source_boundary_id: str
    source_trace_id: str
    source_guard_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_percept_frame_10_close_ready: bool
    frame_read_boundary_complete: bool
    all_required_slices_grounded: bool
    future_output_must_read_from_frame: bool
    readout_source_is_frame: bool
    output_shadow_readout_created: bool
    shadow_trace_evidence_recorded: bool
    all_shadow_reads_payload_ref_only: bool
    language_input_shadow_read: bool
    memory_activation_shadow_read: bool
    semantic_state_shadow_read: bool
    runtime_state_shadow_read: bool
    output_residue_shadow_read: bool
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
    output_readout_shadow_view_ready: bool = True


def build_verified_percept_frame_read_boundary(
    *,
    source_10_close_receipt: Mapping[str, object],
    grounded_language_input_slice: GroundedLanguageInputSlice,
    grounded_memory_activation_slice: GroundedMemoryActivationSlice,
    grounded_semantic_state_slice: GroundedSemanticStateSlice,
    grounded_runtime_state_slice: GroundedRuntimeStateSlice,
    grounded_output_residue_slice: GroundedOutputResidueSlice,
    boundary_id: str = "output_readout_shadow_11:boundary:percept_frame_10_close",
) -> VerifiedPerceptFrameReadBoundary:
    """Build the only 11.x read boundary accepted by output shadow."""

    source_frame_id = str(source_10_close_receipt.get("source_frame_id", ""))
    source_runtime_trace_id = str(source_10_close_receipt.get("source_runtime_trace_id", ""))
    slices_match_frame = all((
        grounded_language_input_slice.source_frame_id == source_frame_id,
        grounded_memory_activation_slice.source_frame_id == source_frame_id,
        grounded_semantic_state_slice.source_frame_id == source_frame_id,
        grounded_runtime_state_slice.source_frame_id == source_frame_id,
        grounded_output_residue_slice.source_frame_id == source_frame_id,
    ))
    all_shadow_refs_payload_ref_only = all((
        grounded_language_input_slice.grounded_slice_ready,
        grounded_memory_activation_slice.grounded_slice_ready,
        grounded_semantic_state_slice.grounded_slice_ready,
        grounded_runtime_state_slice.grounded_slice_ready,
        grounded_output_residue_slice.grounded_slice_ready,
        grounded_language_input_slice.payload_ref_only,
        grounded_memory_activation_slice.payload_ref_only,
        grounded_semantic_state_slice.payload_ref_only,
        grounded_runtime_state_slice.payload_ref_only,
        grounded_output_residue_slice.payload_ref_only,
        bool(grounded_language_input_slice.payload_ref),
        bool(grounded_memory_activation_slice.payload_ref),
        bool(grounded_semantic_state_slice.payload_ref),
        bool(grounded_runtime_state_slice.payload_ref),
        bool(grounded_output_residue_slice.payload_ref),
    ))
    source_percept_frame_10_close_ready = bool(
        source_10_close_receipt.get("percept_frame_10_close_ready")
    )
    frame_read_boundary_complete = bool(
        source_10_close_receipt.get("frame_read_boundary_complete")
    )
    all_required_slices_grounded = bool(
        source_10_close_receipt.get("all_required_slices_grounded")
    )
    future_output_must_read_from_frame = bool(
        source_10_close_receipt.get("future_output_must_read_from_frame")
    )
    scattered_reads_blocked = bool(
        source_10_close_receipt.get(
            "scattered_runtime_memory_semantic_output_reads_blocked"
        )
    )
    boundary_source_is_verified_frame = bool(
        source_percept_frame_10_close_ready
        and frame_read_boundary_complete
        and future_output_must_read_from_frame
        and scattered_reads_blocked
        and slices_match_frame
        and bool(source_frame_id)
    )
    boundary_ready = bool(
        boundary_source_is_verified_frame
        and all_required_slices_grounded
        and all_shadow_refs_payload_ref_only
    )
    return VerifiedPerceptFrameReadBoundary(
        boundary_id=boundary_id,
        source_version=OUTPUT_READOUT_SHADOW_11_CLOSE_SOURCE_VERSION,
        source_frame_id=source_frame_id,
        source_runtime_trace_id=source_runtime_trace_id,
        source_percept_frame_10_close_ready=source_percept_frame_10_close_ready,
        frame_read_boundary_complete=frame_read_boundary_complete,
        all_required_slices_grounded=all_required_slices_grounded,
        future_output_must_read_from_frame=future_output_must_read_from_frame,
        scattered_runtime_memory_semantic_output_reads_blocked=scattered_reads_blocked,
        language_input_payload_ref=grounded_language_input_slice.payload_ref if boundary_ready else "",
        memory_activation_payload_ref=grounded_memory_activation_slice.payload_ref if boundary_ready else "",
        semantic_state_payload_ref=grounded_semantic_state_slice.payload_ref if boundary_ready else "",
        runtime_state_payload_ref=grounded_runtime_state_slice.payload_ref if boundary_ready else "",
        output_residue_payload_ref=grounded_output_residue_slice.payload_ref if boundary_ready else "",
        all_shadow_refs_payload_ref_only=all_shadow_refs_payload_ref_only,
        boundary_source_is_verified_frame=boundary_source_is_verified_frame,
        boundary_ready=boundary_ready,
    )


def build_output_shadow_readout_trace(
    *,
    boundary: VerifiedPerceptFrameReadBoundary,
    trace_id: str = "output_readout_shadow_11:trace",
) -> OutputShadowReadoutTrace:
    """Record frame payload refs that future real output would read."""

    readout_payload_refs = (
        boundary.language_input_payload_ref,
        boundary.memory_activation_payload_ref,
        boundary.semantic_state_payload_ref,
        boundary.runtime_state_payload_ref,
        boundary.output_residue_payload_ref,
    )
    readout_source_is_frame = bool(
        boundary.boundary_ready
        and boundary.boundary_source_is_verified_frame
        and boundary.source_frame_id
        and all(readout_payload_refs)
    )
    output_shadow_readout_created = bool(readout_source_is_frame)
    shadow_trace_evidence_recorded = bool(
        output_shadow_readout_created
        and len(readout_payload_refs) == 5
        and len(set(readout_payload_refs)) == 5
    )
    language_input_shadow_read = bool(boundary.language_input_payload_ref)
    memory_activation_shadow_read = bool(boundary.memory_activation_payload_ref)
    semantic_state_shadow_read = bool(boundary.semantic_state_payload_ref)
    runtime_state_shadow_read = bool(boundary.runtime_state_payload_ref)
    output_residue_shadow_read = bool(boundary.output_residue_payload_ref)
    scattered_runtime_read_used = False
    scattered_memory_read_used = False
    scattered_semantic_read_used = False
    scattered_output_read_used = False
    output_readout_started = False
    shadow_readout_started = bool(output_shadow_readout_created)
    feedback_controller_started = False
    runtime_execution_started = False
    memory_write_performed = False
    output_intent_created = False
    real_output_created = False
    output_created = False
    corpus_loaded = False
    vector_connected = False
    frontend_started = False
    trace_ready = bool(
        shadow_trace_evidence_recorded
        and boundary.all_shadow_refs_payload_ref_only
        and language_input_shadow_read
        and memory_activation_shadow_read
        and semantic_state_shadow_read
        and runtime_state_shadow_read
        and output_residue_shadow_read
        and not scattered_runtime_read_used
        and not scattered_memory_read_used
        and not scattered_semantic_read_used
        and not scattered_output_read_used
        and not output_readout_started
        and shadow_readout_started
        and not feedback_controller_started
        and not runtime_execution_started
        and not memory_write_performed
        and not output_intent_created
        and not real_output_created
        and not output_created
        and not corpus_loaded
        and not vector_connected
        and not frontend_started
    )
    return OutputShadowReadoutTrace(
        trace_id=trace_id,
        source_boundary_id=boundary.boundary_id,
        source_frame_id=boundary.source_frame_id,
        readout_mode=OUTPUT_READOUT_SHADOW_MODE,
        readout_source_is_frame=readout_source_is_frame,
        output_shadow_readout_created=output_shadow_readout_created,
        shadow_trace_evidence_recorded=shadow_trace_evidence_recorded,
        readout_payload_refs=readout_payload_refs if trace_ready else (),
        language_input_shadow_read=language_input_shadow_read,
        memory_activation_shadow_read=memory_activation_shadow_read,
        semantic_state_shadow_read=semantic_state_shadow_read,
        runtime_state_shadow_read=runtime_state_shadow_read,
        output_residue_shadow_read=output_residue_shadow_read,
        all_shadow_reads_payload_ref_only=boundary.all_shadow_refs_payload_ref_only,
        scattered_runtime_read_used=scattered_runtime_read_used,
        scattered_memory_read_used=scattered_memory_read_used,
        scattered_semantic_read_used=scattered_semantic_read_used,
        scattered_output_read_used=scattered_output_read_used,
        output_readout_started=output_readout_started,
        shadow_readout_started=shadow_readout_started,
        feedback_controller_started=feedback_controller_started,
        runtime_execution_started=runtime_execution_started,
        memory_write_performed=memory_write_performed,
        output_intent_created=output_intent_created,
        real_output_created=real_output_created,
        output_created=output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        trace_ready=trace_ready,
    )


def build_output_readout_shadow_guard(
    *,
    boundary: VerifiedPerceptFrameReadBoundary,
    trace: OutputShadowReadoutTrace,
    guard_id: str = "output_readout_shadow_11:guard",
) -> OutputReadoutShadowGuard:
    """Guard the shadow readout as frame-only evidence."""

    guard_passed = bool(
        boundary.boundary_ready
        and trace.trace_ready
        and trace.source_boundary_id == boundary.boundary_id
        and boundary.source_percept_frame_10_close_ready
        and boundary.boundary_source_is_verified_frame
        and trace.readout_source_is_frame
        and trace.output_shadow_readout_created
        and trace.shadow_trace_evidence_recorded
        and trace.all_shadow_reads_payload_ref_only
        and trace.shadow_readout_started
        and not trace.scattered_runtime_read_used
        and not trace.scattered_memory_read_used
        and not trace.scattered_semantic_read_used
        and not trace.scattered_output_read_used
        and not trace.output_readout_started
        and not trace.feedback_controller_started
        and not trace.runtime_execution_started
        and not trace.memory_write_performed
        and not trace.output_intent_created
        and not trace.real_output_created
        and not trace.output_created
        and not trace.corpus_loaded
        and not trace.vector_connected
        and not trace.frontend_started
    )
    return OutputReadoutShadowGuard(
        guard_id=guard_id,
        source_boundary_id=boundary.boundary_id,
        source_trace_id=trace.trace_id,
        source_percept_frame_10_close_ready=boundary.source_percept_frame_10_close_ready,
        boundary_source_is_verified_frame=boundary.boundary_source_is_verified_frame,
        readout_source_is_frame=trace.readout_source_is_frame,
        all_shadow_reads_payload_ref_only=trace.all_shadow_reads_payload_ref_only,
        scattered_runtime_read_used=trace.scattered_runtime_read_used,
        scattered_memory_read_used=trace.scattered_memory_read_used,
        scattered_semantic_read_used=trace.scattered_semantic_read_used,
        scattered_output_read_used=trace.scattered_output_read_used,
        output_intent_allowed=False,
        real_output_allowed=False,
        runtime_execution_allowed=False,
        feedback_controller_allowed=False,
        memory_write_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        guard_passed=guard_passed,
    )


def build_output_readout_shadow_view(
    *,
    boundary: VerifiedPerceptFrameReadBoundary,
    trace: OutputShadowReadoutTrace,
    guard: OutputReadoutShadowGuard,
    view_id: str = "output_readout_shadow_11:view",
) -> OutputReadoutShadowView:
    """Build the 11.x view proving only shadow readout was opened."""

    output_readout_shadow_view_ready = bool(
        guard.guard_passed
        and guard.source_boundary_id == boundary.boundary_id
        and guard.source_trace_id == trace.trace_id
        and boundary.boundary_ready
        and trace.trace_ready
        and boundary.source_percept_frame_10_close_ready
        and boundary.frame_read_boundary_complete
        and boundary.all_required_slices_grounded
        and boundary.future_output_must_read_from_frame
        and trace.readout_source_is_frame
        and trace.output_shadow_readout_created
        and trace.shadow_trace_evidence_recorded
        and trace.all_shadow_reads_payload_ref_only
        and trace.language_input_shadow_read
        and trace.memory_activation_shadow_read
        and trace.semantic_state_shadow_read
        and trace.runtime_state_shadow_read
        and trace.output_residue_shadow_read
        and not trace.scattered_runtime_read_used
        and not trace.scattered_memory_read_used
        and not trace.scattered_semantic_read_used
        and not trace.scattered_output_read_used
        and not trace.output_readout_started
        and trace.shadow_readout_started
        and not trace.feedback_controller_started
        and not trace.runtime_execution_started
        and not trace.memory_write_performed
        and not trace.output_intent_created
        and not trace.real_output_created
        and not trace.output_created
        and not trace.corpus_loaded
        and not trace.vector_connected
        and not trace.frontend_started
    )
    return OutputReadoutShadowView(
        view_id=view_id,
        source_boundary_id=boundary.boundary_id,
        source_trace_id=trace.trace_id,
        source_guard_id=guard.guard_id,
        source_frame_id=boundary.source_frame_id,
        source_runtime_trace_id=boundary.source_runtime_trace_id,
        source_percept_frame_10_close_ready=boundary.source_percept_frame_10_close_ready,
        frame_read_boundary_complete=boundary.frame_read_boundary_complete,
        all_required_slices_grounded=boundary.all_required_slices_grounded,
        future_output_must_read_from_frame=boundary.future_output_must_read_from_frame,
        readout_source_is_frame=trace.readout_source_is_frame,
        output_shadow_readout_created=trace.output_shadow_readout_created,
        shadow_trace_evidence_recorded=trace.shadow_trace_evidence_recorded,
        all_shadow_reads_payload_ref_only=trace.all_shadow_reads_payload_ref_only,
        language_input_shadow_read=trace.language_input_shadow_read,
        memory_activation_shadow_read=trace.memory_activation_shadow_read,
        semantic_state_shadow_read=trace.semantic_state_shadow_read,
        runtime_state_shadow_read=trace.runtime_state_shadow_read,
        output_residue_shadow_read=trace.output_residue_shadow_read,
        scattered_runtime_read_used=trace.scattered_runtime_read_used,
        scattered_memory_read_used=trace.scattered_memory_read_used,
        scattered_semantic_read_used=trace.scattered_semantic_read_used,
        scattered_output_read_used=trace.scattered_output_read_used,
        output_readout_started=trace.output_readout_started,
        shadow_readout_started=trace.shadow_readout_started,
        feedback_controller_started=trace.feedback_controller_started,
        runtime_execution_started=trace.runtime_execution_started,
        memory_write_performed=trace.memory_write_performed,
        output_intent_created=trace.output_intent_created,
        real_output_created=trace.real_output_created,
        output_created=trace.output_created,
        corpus_loaded=trace.corpus_loaded,
        vector_connected=trace.vector_connected,
        frontend_started=trace.frontend_started,
        output_readout_shadow_view_ready=output_readout_shadow_view_ready,
    )


__all__ = [
    "OUTPUT_READOUT_SHADOW_11_CLOSE_SOURCE_VERSION",
    "OUTPUT_READOUT_SHADOW_11_CLOSE_VERSION",
    "OUTPUT_READOUT_SHADOW_MODE",
    "OutputReadoutShadowGuard",
    "OutputReadoutShadowView",
    "OutputShadowReadoutTrace",
    "VerifiedPerceptFrameReadBoundary",
    "build_output_readout_shadow_guard",
    "build_output_readout_shadow_view",
    "build_output_shadow_readout_trace",
    "build_verified_percept_frame_read_boundary",
]

