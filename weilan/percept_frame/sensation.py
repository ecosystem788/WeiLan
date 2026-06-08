"""Primitive text sensation frame for 18.0.

This module defines the frame below the verified 10.x PerceptFrame read
boundary. SensationFrame carries current language sensation only; provider
outputs such as tokenizer spans, embedding scores, retrieval candidates, parser
labels, or LLM summaries are later observation evidence, not sensation.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.percept_frame.frame import (
    PerceptFrameSlice,
    SLICE_KIND_LANGUAGE_INPUT,
)

SENSATION_FRAME_18_0_VERSION = "SENSATION-FRAME-18.0"
SENSATION_FRAME_18_0_SOURCE_VERSION = "WIR-COVERAGE-EXPANSION-17.close"
SENSATION_QUANTUM_KIND_LANGUAGE_TEXT = "language_text_sensation"
WORKING_FRAME_PROJECTION_KIND_LANGUAGE_INPUT_SLICE = "working_frame_language_input_slice_projection"


@dataclass(frozen=True)
class SensationQuantum:
    """Payload-ref-only primitive sensation quantum."""

    quantum_id: str
    quantum_kind: str
    source_payload_ref: str
    payload_ref: str
    payload_ref_only: bool = True
    language_only: bool = True
    library_output: bool = False
    treated_as_external_command: bool = False
    treated_as_semantic_truth: bool = False
    treated_as_memory: bool = False
    treated_as_runtime_instruction: bool = False
    treated_as_output_request: bool = False
    quantum_ready: bool = True


@dataclass(frozen=True)
class SensationFrame:
    """Primitive current-sensation frame for text-only 18.0."""

    frame_id: str
    source_version: str
    source_payload_ref: str
    sensation_quanta: Tuple[SensationQuantum, ...]
    payload_ref_only: bool = True
    language_only: bool = True
    library_output_enters_sensation_frame: bool = False
    memory_activation_enters_sensation_frame: bool = False
    semantic_state_enters_sensation_frame: bool = False
    runtime_state_enters_sensation_frame: bool = False
    output_residue_enters_sensation_frame: bool = False
    external_command_created: bool = False
    semantic_truth_created: bool = False
    runtime_instruction_created: bool = False
    output_request_created: bool = False
    frame_ready: bool = True


@dataclass(frozen=True)
class SensationFrameGuard:
    """Guard the primitive sensation boundary before library observations."""

    guard_id: str
    source_frame_id: str
    sensation_frame_created: bool
    sensation_quantum_contract_defined: bool
    text_enters_as_language_sensation: bool
    language_sensation_payload_ref_only: bool
    sensation_frame_language_only_before_multisensor: bool
    library_output_enters_sensation_frame: bool
    library_output_is_observation_evidence: bool
    existing_percept_frame_10x_repositioned_as_working_frame: bool
    existing_10x_read_boundary_compat_preserved: bool
    guard_passed: bool


@dataclass(frozen=True)
class SensationToWorkingFrameProjection:
    """Projection bridge from primitive sensation to the 10.x language slice."""

    projection_id: str
    source_sensation_frame_id: str
    source_quantum_id: str
    target_slice_id: str
    target_slice_kind: str
    projection_kind: str
    source_payload_ref: str
    target_payload_ref: str
    payload_ref_only: bool
    sensation_frame_projects_to_working_frame_language_slice: bool
    existing_percept_frame_10x_repositioned_as_working_frame: bool
    existing_10x_read_boundary_compat_preserved: bool
    projection_ready: bool


@dataclass(frozen=True)
class SensationFrameView:
    """View proving 18.0 is only frame repositioning."""

    view_id: str
    source_frame_id: str
    source_guard_id: str
    source_projection_id: str
    sensation_frame_contract_defined: bool
    sensation_quantum_contract_defined: bool
    text_enters_as_language_sensation: bool
    language_sensation_payload_ref_only: bool
    sensation_frame_language_only_before_multisensor: bool
    library_output_enters_sensation_frame: bool
    library_output_is_observation_evidence: bool
    language_sensation_treated_as_external_command: bool
    language_sensation_treated_as_semantic_truth: bool
    language_sensation_treated_as_memory: bool
    language_sensation_treated_as_runtime_instruction: bool
    language_sensation_treated_as_output_request: bool
    existing_percept_frame_10x_repositioned_as_working_frame: bool
    existing_10x_read_boundary_compat_preserved: bool
    sensation_frame_projects_to_working_frame_language_slice: bool
    wir_language_ingress_created: bool
    language_derived_carriers_created: bool
    kernel_run_started: bool
    semantic_deposition_proposal_created: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    sensation_frame_reposition_18_0_view_ready: bool


def build_language_sensation_quantum(
    *,
    quantum_id: str = "sensation_18_0:quantum:language_text",
    source_payload_ref: str = "payload:text:mock_current_language_sensation",
    payload_ref: str = "payload:text:mock_current_language_sensation",
) -> SensationQuantum:
    """Build the primitive language sensation quantum without raw text materialization."""

    payload_ref_only = bool(payload_ref and payload_ref == source_payload_ref)
    quantum_ready = bool(
        payload_ref_only
        and source_payload_ref
        and SENSATION_QUANTUM_KIND_LANGUAGE_TEXT
    )
    return SensationQuantum(
        quantum_id=quantum_id,
        quantum_kind=SENSATION_QUANTUM_KIND_LANGUAGE_TEXT,
        source_payload_ref=source_payload_ref,
        payload_ref=payload_ref if quantum_ready else "",
        payload_ref_only=payload_ref_only,
        language_only=True,
        library_output=False,
        treated_as_external_command=False,
        treated_as_semantic_truth=False,
        treated_as_memory=False,
        treated_as_runtime_instruction=False,
        treated_as_output_request=False,
        quantum_ready=quantum_ready,
    )


def build_sensation_frame(
    *,
    quantum: SensationQuantum,
    frame_id: str = "sensation_18_0:frame:current_text",
    source_version: str = SENSATION_FRAME_18_0_SOURCE_VERSION,
) -> SensationFrame:
    """Build a text-only primitive SensationFrame."""

    frame_ready = bool(
        quantum.quantum_ready
        and quantum.payload_ref_only
        and quantum.language_only
        and not quantum.library_output
        and not quantum.treated_as_external_command
        and not quantum.treated_as_semantic_truth
        and not quantum.treated_as_memory
        and not quantum.treated_as_runtime_instruction
        and not quantum.treated_as_output_request
    )
    return SensationFrame(
        frame_id=frame_id,
        source_version=source_version,
        source_payload_ref=quantum.source_payload_ref,
        sensation_quanta=(quantum,),
        payload_ref_only=quantum.payload_ref_only,
        language_only=quantum.language_only,
        library_output_enters_sensation_frame=False,
        memory_activation_enters_sensation_frame=False,
        semantic_state_enters_sensation_frame=False,
        runtime_state_enters_sensation_frame=False,
        output_residue_enters_sensation_frame=False,
        external_command_created=False,
        semantic_truth_created=False,
        runtime_instruction_created=False,
        output_request_created=False,
        frame_ready=frame_ready,
    )


def build_sensation_frame_guard(
    *,
    frame: SensationFrame,
    guard_id: str = "sensation_18_0:guard:language_sensation_only",
) -> SensationFrameGuard:
    """Guard 18.0 as primitive language sensation only."""

    sensation_quantum_contract_defined = bool(frame.sensation_quanta)
    text_enters_as_language_sensation = bool(
        frame.frame_ready
        and len(frame.sensation_quanta) == 1
        and frame.sensation_quanta[0].quantum_kind == SENSATION_QUANTUM_KIND_LANGUAGE_TEXT
    )
    language_sensation_payload_ref_only = bool(
        text_enters_as_language_sensation
        and frame.payload_ref_only
        and frame.sensation_quanta[0].payload_ref_only
    )
    sensation_frame_language_only_before_multisensor = bool(
        frame.language_only
        and all(quantum.language_only for quantum in frame.sensation_quanta)
    )
    library_output_is_observation_evidence = True
    existing_percept_frame_10x_repositioned_as_working_frame = True
    existing_10x_read_boundary_compat_preserved = True
    guard_passed = bool(
        frame.frame_ready
        and sensation_quantum_contract_defined
        and text_enters_as_language_sensation
        and language_sensation_payload_ref_only
        and sensation_frame_language_only_before_multisensor
        and not frame.library_output_enters_sensation_frame
        and not frame.memory_activation_enters_sensation_frame
        and not frame.semantic_state_enters_sensation_frame
        and not frame.runtime_state_enters_sensation_frame
        and not frame.output_residue_enters_sensation_frame
        and library_output_is_observation_evidence
        and existing_percept_frame_10x_repositioned_as_working_frame
        and existing_10x_read_boundary_compat_preserved
    )
    return SensationFrameGuard(
        guard_id=guard_id,
        source_frame_id=frame.frame_id,
        sensation_frame_created=frame.frame_ready,
        sensation_quantum_contract_defined=sensation_quantum_contract_defined,
        text_enters_as_language_sensation=text_enters_as_language_sensation,
        language_sensation_payload_ref_only=language_sensation_payload_ref_only,
        sensation_frame_language_only_before_multisensor=sensation_frame_language_only_before_multisensor,
        library_output_enters_sensation_frame=frame.library_output_enters_sensation_frame,
        library_output_is_observation_evidence=library_output_is_observation_evidence,
        existing_percept_frame_10x_repositioned_as_working_frame=existing_percept_frame_10x_repositioned_as_working_frame,
        existing_10x_read_boundary_compat_preserved=existing_10x_read_boundary_compat_preserved,
        guard_passed=guard_passed,
    )


def project_sensation_to_working_frame_language_slice(
    *,
    frame: SensationFrame,
    guard: SensationFrameGuard,
    projection_id: str = "sensation_18_0:projection:working_frame_language_slice",
    target_slice_id: str = "sensation_18_0:working_frame_slice:language_input",
) -> SensationToWorkingFrameProjection:
    """Project primitive language sensation to the existing 10.x language slice shape."""

    quantum = frame.sensation_quanta[0] if frame.sensation_quanta else None
    projection_ready = bool(
        quantum
        and guard.guard_passed
        and guard.source_frame_id == frame.frame_id
        and quantum.quantum_ready
        and quantum.payload_ref_only
        and not quantum.library_output
        and guard.existing_percept_frame_10x_repositioned_as_working_frame
        and guard.existing_10x_read_boundary_compat_preserved
    )
    return SensationToWorkingFrameProjection(
        projection_id=projection_id,
        source_sensation_frame_id=frame.frame_id,
        source_quantum_id=quantum.quantum_id if quantum else "",
        target_slice_id=target_slice_id if projection_ready else "",
        target_slice_kind=SLICE_KIND_LANGUAGE_INPUT,
        projection_kind=WORKING_FRAME_PROJECTION_KIND_LANGUAGE_INPUT_SLICE,
        source_payload_ref=quantum.payload_ref if quantum else "",
        target_payload_ref=quantum.payload_ref if projection_ready and quantum else "",
        payload_ref_only=bool(quantum.payload_ref_only if quantum else False),
        sensation_frame_projects_to_working_frame_language_slice=projection_ready,
        existing_percept_frame_10x_repositioned_as_working_frame=guard.existing_percept_frame_10x_repositioned_as_working_frame,
        existing_10x_read_boundary_compat_preserved=guard.existing_10x_read_boundary_compat_preserved,
        projection_ready=projection_ready,
    )


def build_projected_working_frame_language_slice(
    *,
    projection: SensationToWorkingFrameProjection,
) -> PerceptFrameSlice:
    """Build a 10.x-compatible language input slice from a SensationFrame projection."""

    return PerceptFrameSlice(
        slice_id=projection.target_slice_id,
        slice_kind=projection.target_slice_kind,
        source_ref=projection.source_sensation_frame_id,
        payload_ref=projection.target_payload_ref,
        source_runtime_trace_id="",
        participates_in_current_frame=True,
        payload_ref_only=projection.payload_ref_only,
        memory_activation_within_budget=True,
        slice_ready=projection.projection_ready,
    )


def build_sensation_frame_view(
    *,
    frame: SensationFrame,
    guard: SensationFrameGuard,
    projection: SensationToWorkingFrameProjection,
    view_id: str = "sensation_18_0:view",
) -> SensationFrameView:
    """Build 18.0 view evidence."""

    quantum = frame.sensation_quanta[0] if frame.sensation_quanta else None
    wir_language_ingress_created = False
    language_derived_carriers_created = False
    kernel_run_started = False
    semantic_deposition_proposal_created = False
    memory_write_performed = False
    runtime_execution_started = False
    output_created = False
    view_ready = bool(
        frame.frame_ready
        and guard.guard_passed
        and projection.projection_ready
        and quantum
        and quantum.quantum_ready
        and quantum.payload_ref_only
        and guard.sensation_quantum_contract_defined
        and guard.text_enters_as_language_sensation
        and guard.sensation_frame_language_only_before_multisensor
        and not guard.library_output_enters_sensation_frame
        and guard.library_output_is_observation_evidence
        and not quantum.treated_as_external_command
        and not quantum.treated_as_semantic_truth
        and not quantum.treated_as_memory
        and not quantum.treated_as_runtime_instruction
        and not quantum.treated_as_output_request
        and projection.sensation_frame_projects_to_working_frame_language_slice
        and not wir_language_ingress_created
        and not language_derived_carriers_created
        and not kernel_run_started
        and not semantic_deposition_proposal_created
        and not memory_write_performed
        and not runtime_execution_started
        and not output_created
    )
    return SensationFrameView(
        view_id=view_id,
        source_frame_id=frame.frame_id,
        source_guard_id=guard.guard_id,
        source_projection_id=projection.projection_id,
        sensation_frame_contract_defined=frame.frame_ready,
        sensation_quantum_contract_defined=guard.sensation_quantum_contract_defined,
        text_enters_as_language_sensation=guard.text_enters_as_language_sensation,
        language_sensation_payload_ref_only=guard.language_sensation_payload_ref_only,
        sensation_frame_language_only_before_multisensor=guard.sensation_frame_language_only_before_multisensor,
        library_output_enters_sensation_frame=guard.library_output_enters_sensation_frame,
        library_output_is_observation_evidence=guard.library_output_is_observation_evidence,
        language_sensation_treated_as_external_command=bool(quantum.treated_as_external_command if quantum else True),
        language_sensation_treated_as_semantic_truth=bool(quantum.treated_as_semantic_truth if quantum else True),
        language_sensation_treated_as_memory=bool(quantum.treated_as_memory if quantum else True),
        language_sensation_treated_as_runtime_instruction=bool(quantum.treated_as_runtime_instruction if quantum else True),
        language_sensation_treated_as_output_request=bool(quantum.treated_as_output_request if quantum else True),
        existing_percept_frame_10x_repositioned_as_working_frame=projection.existing_percept_frame_10x_repositioned_as_working_frame,
        existing_10x_read_boundary_compat_preserved=projection.existing_10x_read_boundary_compat_preserved,
        sensation_frame_projects_to_working_frame_language_slice=projection.sensation_frame_projects_to_working_frame_language_slice,
        wir_language_ingress_created=wir_language_ingress_created,
        language_derived_carriers_created=language_derived_carriers_created,
        kernel_run_started=kernel_run_started,
        semantic_deposition_proposal_created=semantic_deposition_proposal_created,
        memory_write_performed=memory_write_performed,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        sensation_frame_reposition_18_0_view_ready=view_ready,
    )


__all__ = [
    "SENSATION_FRAME_18_0_SOURCE_VERSION",
    "SENSATION_FRAME_18_0_VERSION",
    "SENSATION_QUANTUM_KIND_LANGUAGE_TEXT",
    "WORKING_FRAME_PROJECTION_KIND_LANGUAGE_INPUT_SLICE",
    "SensationFrame",
    "SensationFrameGuard",
    "SensationFrameView",
    "SensationQuantum",
    "SensationToWorkingFrameProjection",
    "build_language_sensation_quantum",
    "build_projected_working_frame_language_slice",
    "build_sensation_frame",
    "build_sensation_frame_guard",
    "build_sensation_frame_view",
    "project_sensation_to_working_frame_language_slice",
]
