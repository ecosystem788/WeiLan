"""Semantic deposition memory admission for 19.0.

19.0 admits an 18.5 SemanticDepositionProposal to the memory-side semantic
candidate boundary. It deliberately stops before semantic candidate record,
stable semantic memory, semantic binding, semantic attractor, recall, runtime
execution, or output.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.semantic_deposition.proposal import (
    SEMANTIC_DEPOSITION_PROPOSAL_18_5_VERSION,
    SemanticDepositionProposal,
    SemanticDepositionProposalGuard,
    SemanticDepositionProposalWirProjection,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

SEMANTIC_DEPOSITION_MEMORY_ADMISSION_19_0_VERSION = "SEMANTIC-DEPOSITION-MEMORY-ADMISSION-19.0"
SEMANTIC_DEPOSITION_MEMORY_ADMISSION_19_0_SOURCE_VERSION = SEMANTIC_DEPOSITION_PROPOSAL_18_5_VERSION
SEMANTIC_DEPOSITION_MEMORY_ADMISSION_OPERATOR_KIND = "semantic_deposition_memory_admission_operator"
SEMANTIC_DEPOSITION_MEMORY_ADMISSION_EFFECT = "semantic_memory_candidate_admission_only"

SOURCE_MEMORY_CANDIDATE_BOUNDARY_OBJECT_ID = "semantic_deposition_proposal_18_5:object:memory_candidate_boundary"
SOURCE_LANGUAGE_LINEAGE_OBJECT_ID = "semantic_deposition_proposal_18_5:object:language_observation_lineage_ref"


@dataclass(frozen=True)
class SemanticDepositionMemoryAdmissionSource:
    """Source bundle from the 18.5 proposal boundary."""

    source_id: str
    source_semantic_deposition_proposal_ready: bool
    source_proposal_ref: str
    source_memory_candidate_boundary_ref: str
    source_observation_ref: str
    source_wir_ingress_ref: str
    source_carrier_set_ref: str
    source_kernel_trace_ref: str
    source_kernel_next_competition_ref: str
    source_q_conservation_ref: str
    source_language_lineage_ref: str
    source_proposal_wir_operator_ref: str
    source_proposal_wir_event_ref: str
    source_proposal_wir_guard_ref: str
    source_payload_ref_only: bool
    source_memory_candidate_boundary_defined: bool
    source_memory_candidate_written: bool
    source_semantic_binding_created: bool
    source_semantic_attractor_created: bool
    source_stable_semantic_memory_write_performed: bool
    source_memory_write_performed: bool
    source_runtime_execution_started: bool
    source_output_created: bool
    source_ready: bool


@dataclass(frozen=True)
class SemanticDepositionMemoryAdmissionGuard:
    """Guard before admitting an 18.5 proposal as a semantic memory candidate."""

    guard_id: str
    source_id: str
    source_semantic_deposition_proposal_ready: bool
    source_memory_candidate_boundary_defined: bool
    source_kernel_trace_ref_present: bool
    source_wir_ingress_ref_present: bool
    source_carrier_set_ref_present: bool
    source_q_conservation_ref_present: bool
    source_language_lineage_ref_present: bool
    source_payload_ref_only: bool
    append_only_required: bool
    admission_only: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    memory_record_created: bool
    memory_store_written: bool
    memory_write_performed: bool
    recall_started: bool
    runtime_execution_started: bool
    output_created: bool
    feedback_controller_started: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    guard_passed: bool


@dataclass(frozen=True)
class SemanticMemoryCandidateAdmission:
    """Admission artifact, not a memory record and not stable semantics."""

    admission_id: str
    source_proposal_id: str
    source_memory_candidate_boundary_ref: str
    source_kernel_trace_ref: str
    source_kernel_next_competition_ref: str
    source_wir_ingress_ref: str
    source_carrier_set_ref: str
    source_q_conservation_ref: str
    source_language_lineage_ref: str
    candidate_kind: str
    payload_ref_only: bool
    append_only_required: bool
    admission_only: bool
    memory_record_created: bool
    memory_store_written: bool
    stable_semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    memory_write_performed: bool
    recall_started: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    admission_ready: bool


@dataclass(frozen=True)
class SemanticDepositionMemoryAdmissionWirProjection:
    """Minimal WIR projection for 19.0 admission."""

    projection_id: str
    source_admission_id: str
    wir_state: WirState
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    dump_version: str
    state_object_count: int
    state_relation_count: int
    expected_object_count: int
    expected_relation_count: int
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    dump_verifier_passed: bool
    admission_wir_state_verified: bool
    projection_ready: bool


@dataclass(frozen=True)
class SemanticDepositionMemoryAdmissionView:
    """Receipt-facing view for 19.0."""

    view_id: str
    source_admission_id: str
    source_guard_id: str
    source_projection_id: str
    semantic_deposition_memory_admission_ready: bool
    source_semantic_deposition_proposal_ready: bool
    source_proposal_ref_present: bool
    source_memory_candidate_boundary_defined: bool
    source_kernel_trace_ref_present: bool
    source_wir_ingress_ref_present: bool
    source_carrier_set_ref_present: bool
    source_q_conservation_ref_present: bool
    source_language_lineage_ref_present: bool
    semantic_memory_candidate_admission_created: bool
    admission_payload_ref_only: bool
    admission_append_only_required: bool
    admission_wir_projected: bool
    admission_wir_projection_verified: bool
    memory_record_created: bool
    memory_store_written: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    memory_write_performed: bool
    recall_started: bool
    runtime_execution_started: bool
    output_created: bool
    feedback_controller_started: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    view_ready: bool


def build_semantic_deposition_memory_admission_source(
    *,
    proposal: SemanticDepositionProposal,
    projection: SemanticDepositionProposalWirProjection,
    guard: SemanticDepositionProposalGuard,
    source_semantic_deposition_proposal_ready: bool,
    source_id: str = "semantic_deposition_memory_admission_19_0:source",
) -> SemanticDepositionMemoryAdmissionSource:
    """Build source bundle from the 18.5 proposal and WIR boundary."""

    source_memory_candidate_boundary_defined = bool(
        guard.memory_candidate_boundary_defined
        and SOURCE_MEMORY_CANDIDATE_BOUNDARY_OBJECT_ID in projection.wir_state.objects
    )
    source_language_lineage_ref_present = bool(
        SOURCE_LANGUAGE_LINEAGE_OBJECT_ID in projection.wir_state.objects
        and proposal.source_observation_ref
        and proposal.source_wir_ingress_ref
    )
    source_ready = bool(
        source_semantic_deposition_proposal_ready
        and proposal.proposal_ready
        and projection.projection_ready
        and guard.guard_passed
        and source_memory_candidate_boundary_defined
        and proposal.payload_ref_only
        and proposal.source_kernel_transition_ref
        and proposal.source_kernel_next_competition_ref
        and proposal.source_wir_ingress_ref
        and proposal.source_carrier_set_ref
        and proposal.source_q_conservation_ref
        and source_language_lineage_ref_present
        and projection.wir_operator_id
        and projection.wir_event_id
        and projection.wir_guard_id
        and not guard.memory_candidate_written
        and not proposal.semantic_binding_created
        and not proposal.semantic_attractor_created
        and not proposal.stable_semantic_memory_write_performed
        and not proposal.memory_write_performed
        and not proposal.runtime_execution_started
        and not proposal.output_created
    )
    return SemanticDepositionMemoryAdmissionSource(
        source_id=source_id,
        source_semantic_deposition_proposal_ready=source_semantic_deposition_proposal_ready,
        source_proposal_ref=proposal.proposal_id,
        source_memory_candidate_boundary_ref=SOURCE_MEMORY_CANDIDATE_BOUNDARY_OBJECT_ID,
        source_observation_ref=proposal.source_observation_ref,
        source_wir_ingress_ref=proposal.source_wir_ingress_ref,
        source_carrier_set_ref=proposal.source_carrier_set_ref,
        source_kernel_trace_ref=proposal.source_kernel_transition_ref,
        source_kernel_next_competition_ref=proposal.source_kernel_next_competition_ref,
        source_q_conservation_ref=proposal.source_q_conservation_ref,
        source_language_lineage_ref=SOURCE_LANGUAGE_LINEAGE_OBJECT_ID,
        source_proposal_wir_operator_ref=projection.wir_operator_id,
        source_proposal_wir_event_ref=projection.wir_event_id,
        source_proposal_wir_guard_ref=projection.wir_guard_id,
        source_payload_ref_only=proposal.payload_ref_only,
        source_memory_candidate_boundary_defined=source_memory_candidate_boundary_defined,
        source_memory_candidate_written=guard.memory_candidate_written,
        source_semantic_binding_created=proposal.semantic_binding_created,
        source_semantic_attractor_created=proposal.semantic_attractor_created,
        source_stable_semantic_memory_write_performed=proposal.stable_semantic_memory_write_performed,
        source_memory_write_performed=proposal.memory_write_performed,
        source_runtime_execution_started=proposal.runtime_execution_started,
        source_output_created=proposal.output_created,
        source_ready=source_ready,
    )


def build_semantic_deposition_memory_admission_guard(
    source: SemanticDepositionMemoryAdmissionSource,
    guard_id: str = "semantic_deposition_memory_admission_19_0:guard",
) -> SemanticDepositionMemoryAdmissionGuard:
    """Guard 19.0 as admission-only, without memory record creation."""

    source_kernel_trace_ref_present = bool(source.source_kernel_trace_ref)
    source_wir_ingress_ref_present = bool(source.source_wir_ingress_ref)
    source_carrier_set_ref_present = bool(source.source_carrier_set_ref)
    source_q_conservation_ref_present = bool(source.source_q_conservation_ref)
    source_language_lineage_ref_present = bool(source.source_language_lineage_ref)
    append_only_required = True
    admission_only = True
    semantic_binding_created = False
    semantic_attractor_created = False
    stable_semantic_memory_write_performed = False
    memory_record_created = False
    memory_store_written = False
    memory_write_performed = False
    recall_started = False
    runtime_execution_started = False
    output_created = False
    feedback_controller_started = False
    corpus_loaded = False
    vector_connected = False
    self_modification_performed = False
    guard_passed = all((
        source.source_ready,
        source.source_semantic_deposition_proposal_ready,
        source.source_memory_candidate_boundary_defined,
        source_kernel_trace_ref_present,
        source_wir_ingress_ref_present,
        source_carrier_set_ref_present,
        source_q_conservation_ref_present,
        source_language_lineage_ref_present,
        source.source_payload_ref_only,
        append_only_required,
        admission_only,
        not source.source_memory_candidate_written,
        not source.source_semantic_binding_created,
        not source.source_semantic_attractor_created,
        not source.source_stable_semantic_memory_write_performed,
        not source.source_memory_write_performed,
        not source.source_runtime_execution_started,
        not source.source_output_created,
        not semantic_binding_created,
        not semantic_attractor_created,
        not stable_semantic_memory_write_performed,
        not memory_record_created,
        not memory_store_written,
        not memory_write_performed,
        not recall_started,
        not runtime_execution_started,
        not output_created,
        not feedback_controller_started,
        not corpus_loaded,
        not vector_connected,
        not self_modification_performed,
    ))
    return SemanticDepositionMemoryAdmissionGuard(
        guard_id=guard_id,
        source_id=source.source_id,
        source_semantic_deposition_proposal_ready=source.source_semantic_deposition_proposal_ready,
        source_memory_candidate_boundary_defined=source.source_memory_candidate_boundary_defined,
        source_kernel_trace_ref_present=source_kernel_trace_ref_present,
        source_wir_ingress_ref_present=source_wir_ingress_ref_present,
        source_carrier_set_ref_present=source_carrier_set_ref_present,
        source_q_conservation_ref_present=source_q_conservation_ref_present,
        source_language_lineage_ref_present=source_language_lineage_ref_present,
        source_payload_ref_only=source.source_payload_ref_only,
        append_only_required=append_only_required,
        admission_only=admission_only,
        semantic_binding_created=semantic_binding_created,
        semantic_attractor_created=semantic_attractor_created,
        stable_semantic_memory_write_performed=stable_semantic_memory_write_performed,
        memory_record_created=memory_record_created,
        memory_store_written=memory_store_written,
        memory_write_performed=memory_write_performed,
        recall_started=recall_started,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        feedback_controller_started=feedback_controller_started,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        self_modification_performed=self_modification_performed,
        guard_passed=guard_passed,
    )


def build_semantic_memory_candidate_admission(
    source: SemanticDepositionMemoryAdmissionSource,
    guard: SemanticDepositionMemoryAdmissionGuard,
    admission_id: str = "semantic_deposition_memory_admission_19_0:admission",
) -> SemanticMemoryCandidateAdmission:
    """Create admission artifact after guard passes."""

    admission_ready = bool(source.source_ready and guard.guard_passed)
    return SemanticMemoryCandidateAdmission(
        admission_id=admission_id,
        source_proposal_id=source.source_proposal_ref,
        source_memory_candidate_boundary_ref=source.source_memory_candidate_boundary_ref,
        source_kernel_trace_ref=source.source_kernel_trace_ref,
        source_kernel_next_competition_ref=source.source_kernel_next_competition_ref,
        source_wir_ingress_ref=source.source_wir_ingress_ref,
        source_carrier_set_ref=source.source_carrier_set_ref,
        source_q_conservation_ref=source.source_q_conservation_ref,
        source_language_lineage_ref=source.source_language_lineage_ref,
        candidate_kind="semantic_deposition_candidate",
        payload_ref_only=source.source_payload_ref_only,
        append_only_required=guard.append_only_required,
        admission_only=guard.admission_only,
        memory_record_created=guard.memory_record_created,
        memory_store_written=guard.memory_store_written,
        stable_semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        stable_semantic_memory_write_performed=guard.stable_semantic_memory_write_performed,
        memory_write_performed=guard.memory_write_performed,
        recall_started=guard.recall_started,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        corpus_loaded=guard.corpus_loaded,
        vector_connected=guard.vector_connected,
        self_modification_performed=guard.self_modification_performed,
        admission_ready=admission_ready,
    )


def project_semantic_deposition_memory_admission_to_wir(
    *,
    admission: SemanticMemoryCandidateAdmission,
    projection_id: str = "semantic_deposition_memory_admission_19_0:wir_projection",
    operator_id: str = "semantic_deposition_memory_admission_19_0:operator:admit_candidate",
    event_id: str = "semantic_deposition_memory_admission_19_0:event:candidate_admitted",
    wir_guard_id: str = "semantic_deposition_memory_admission_19_0:guard:proposal_boundary_required",
) -> SemanticDepositionMemoryAdmissionWirProjection:
    """Project admission artifact to WIR and verify the local WIR state."""

    admission_object_id = "semantic_deposition_memory_admission_19_0:object:admission"
    proposal_ref_object_id = "semantic_deposition_memory_admission_19_0:object:proposal_ref"
    memory_boundary_ref_object_id = "semantic_deposition_memory_admission_19_0:object:memory_candidate_boundary_ref"
    kernel_trace_ref_object_id = "semantic_deposition_memory_admission_19_0:object:kernel_trace_ref"
    language_lineage_ref_object_id = "semantic_deposition_memory_admission_19_0:object:language_lineage_ref"
    future_record_boundary_object_id = "semantic_deposition_memory_admission_19_0:object:future_semantic_candidate_record_boundary"
    state = WirState(
        objects={
            admission_object_id: WirObject(
                object_id=admission_object_id,
                object_type="SemanticMemoryCandidateAdmission",
                identity=(admission.admission_id,),
                source=admission.source_proposal_id,
                signature=(admission.candidate_kind, "admission_only", "payload_ref_only"),
            ),
            proposal_ref_object_id: WirObject(
                object_id=proposal_ref_object_id,
                object_type="SemanticDepositionProposalRef",
                identity=(admission.source_proposal_id,),
                source=admission.source_proposal_id,
                signature=("semantic_deposition_proposal_ref",),
            ),
            memory_boundary_ref_object_id: WirObject(
                object_id=memory_boundary_ref_object_id,
                object_type="MemoryCandidateBoundaryRef",
                identity=(admission.source_memory_candidate_boundary_ref,),
                source=admission.source_proposal_id,
                signature=("memory_candidate_boundary_ref", "unwritten"),
            ),
            kernel_trace_ref_object_id: WirObject(
                object_id=kernel_trace_ref_object_id,
                object_type="KernelTraceRef",
                identity=(admission.source_kernel_trace_ref,),
                source=admission.source_proposal_id,
                signature=(
                    "kernel_transition_evidence",
                    admission.source_kernel_next_competition_ref,
                    admission.source_q_conservation_ref,
                ),
            ),
            language_lineage_ref_object_id: WirObject(
                object_id=language_lineage_ref_object_id,
                object_type="LanguageObservationLineageRef",
                identity=(admission.source_language_lineage_ref, admission.source_wir_ingress_ref),
                source=admission.source_carrier_set_ref,
                signature=("language_lineage_preserved",),
            ),
            future_record_boundary_object_id: WirObject(
                object_id=future_record_boundary_object_id,
                object_type="FutureSemanticCandidateRecordBoundary",
                identity=(admission.admission_id, "record_not_created"),
                source=admission.admission_id,
                signature=("future_record_boundary_only",),
            ),
        },
        relations={
            "semantic_deposition_memory_admission_19_0:relation:admission_requires_proposal": WirRelation(
                relation_id="semantic_deposition_memory_admission_19_0:relation:admission_requires_proposal",
                relation_type="admission_requires_semantic_deposition_proposal",
                source_object_id=admission_object_id,
                target_object_id=proposal_ref_object_id,
                strength=1.0,
                evidence=(admission.source_proposal_id,),
            ),
            "semantic_deposition_memory_admission_19_0:relation:admission_requires_memory_boundary": WirRelation(
                relation_id="semantic_deposition_memory_admission_19_0:relation:admission_requires_memory_boundary",
                relation_type="admission_requires_memory_candidate_boundary",
                source_object_id=admission_object_id,
                target_object_id=memory_boundary_ref_object_id,
                strength=1.0,
                evidence=(admission.source_memory_candidate_boundary_ref,),
            ),
            "semantic_deposition_memory_admission_19_0:relation:admission_preserves_kernel_trace": WirRelation(
                relation_id="semantic_deposition_memory_admission_19_0:relation:admission_preserves_kernel_trace",
                relation_type="admission_preserves_kernel_trace",
                source_object_id=admission_object_id,
                target_object_id=kernel_trace_ref_object_id,
                strength=1.0,
                evidence=(admission.source_kernel_trace_ref,),
            ),
            "semantic_deposition_memory_admission_19_0:relation:admission_preserves_language_lineage": WirRelation(
                relation_id="semantic_deposition_memory_admission_19_0:relation:admission_preserves_language_lineage",
                relation_type="admission_preserves_language_lineage",
                source_object_id=admission_object_id,
                target_object_id=language_lineage_ref_object_id,
                strength=1.0,
                evidence=(admission.source_language_lineage_ref, admission.source_wir_ingress_ref),
            ),
            "semantic_deposition_memory_admission_19_0:relation:admission_targets_future_record_boundary": WirRelation(
                relation_id="semantic_deposition_memory_admission_19_0:relation:admission_targets_future_record_boundary",
                relation_type="admission_targets_future_semantic_candidate_record",
                source_object_id=admission_object_id,
                target_object_id=future_record_boundary_object_id,
                strength=1.0,
                evidence=("semantic_candidate_record_not_created_in_19_0",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="semantic_memory_candidate_admitted",
                source_operator=operator_id,
                input_refs=(proposal_ref_object_id, memory_boundary_ref_object_id, kernel_trace_ref_object_id, language_lineage_ref_object_id),
                output_refs=(admission_object_id, future_record_boundary_object_id),
                step_index=19,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=SEMANTIC_DEPOSITION_MEMORY_ADMISSION_OPERATOR_KIND,
                input_object_types=(
                    "SemanticDepositionProposalRef",
                    "MemoryCandidateBoundaryRef",
                    "KernelTraceRef",
                    "LanguageObservationLineageRef",
                ),
                output_object_types=("SemanticMemoryCandidateAdmission", "FutureSemanticCandidateRecordBoundary"),
                guard_refs=(wir_guard_id,),
                effect_type=SEMANTIC_DEPOSITION_MEMORY_ADMISSION_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="semantic_deposition_memory_admission_requires_proposal_boundary",
                expected="admit semantic deposition proposal to memory candidate boundary without record, stable semantic binding, attractor, recall, execution, or output",
                passed=admission.admission_ready,
            ),
        },
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=SEMANTIC_DEPOSITION_MEMORY_ADMISSION_19_0_VERSION)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 6
    expected_relation_count = 5
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    admission_wir_state_verified = bool(
        admission.admission_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )
    return SemanticDepositionMemoryAdmissionWirProjection(
        projection_id=projection_id,
        source_admission_id=admission.admission_id,
        wir_state=state,
        wir_operator_id=operator_id if admission_wir_state_verified else "",
        wir_event_id=event_id if admission_wir_state_verified else "",
        wir_guard_id=wir_guard_id if admission_wir_state_verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        admission_wir_state_verified=admission_wir_state_verified,
        projection_ready=admission_wir_state_verified,
    )


def build_semantic_deposition_memory_admission_view(
    *,
    admission: SemanticMemoryCandidateAdmission,
    guard: SemanticDepositionMemoryAdmissionGuard,
    projection: SemanticDepositionMemoryAdmissionWirProjection,
    view_id: str = "semantic_deposition_memory_admission_19_0:view",
) -> SemanticDepositionMemoryAdmissionView:
    """Build receipt-facing view."""

    semantic_memory_candidate_admission_created = bool(admission.admission_ready and guard.guard_passed)
    ready = bool(
        semantic_memory_candidate_admission_created
        and projection.projection_ready
        and projection.admission_wir_state_verified
        and guard.guard_passed
        and not admission.memory_record_created
        and not admission.memory_store_written
        and not admission.stable_semantic_binding_created
        and not admission.semantic_attractor_created
        and not admission.stable_semantic_memory_write_performed
        and not admission.memory_write_performed
        and not admission.recall_started
        and not admission.runtime_execution_started
        and not admission.output_created
        and not admission.corpus_loaded
        and not admission.vector_connected
        and not admission.self_modification_performed
        and not guard.feedback_controller_started
    )
    return SemanticDepositionMemoryAdmissionView(
        view_id=view_id,
        source_admission_id=admission.admission_id,
        source_guard_id=guard.guard_id,
        source_projection_id=projection.projection_id,
        semantic_deposition_memory_admission_ready=ready,
        source_semantic_deposition_proposal_ready=guard.source_semantic_deposition_proposal_ready,
        source_proposal_ref_present=bool(admission.source_proposal_id),
        source_memory_candidate_boundary_defined=guard.source_memory_candidate_boundary_defined,
        source_kernel_trace_ref_present=guard.source_kernel_trace_ref_present,
        source_wir_ingress_ref_present=guard.source_wir_ingress_ref_present,
        source_carrier_set_ref_present=guard.source_carrier_set_ref_present,
        source_q_conservation_ref_present=guard.source_q_conservation_ref_present,
        source_language_lineage_ref_present=guard.source_language_lineage_ref_present,
        semantic_memory_candidate_admission_created=semantic_memory_candidate_admission_created,
        admission_payload_ref_only=admission.payload_ref_only,
        admission_append_only_required=admission.append_only_required,
        admission_wir_projected=bool(projection.projection_id),
        admission_wir_projection_verified=projection.admission_wir_state_verified,
        memory_record_created=admission.memory_record_created,
        memory_store_written=admission.memory_store_written,
        semantic_binding_created=admission.stable_semantic_binding_created,
        semantic_attractor_created=admission.semantic_attractor_created,
        stable_semantic_memory_write_performed=admission.stable_semantic_memory_write_performed,
        memory_write_performed=admission.memory_write_performed,
        recall_started=admission.recall_started,
        runtime_execution_started=admission.runtime_execution_started,
        output_created=admission.output_created,
        feedback_controller_started=guard.feedback_controller_started,
        corpus_loaded=admission.corpus_loaded,
        vector_connected=admission.vector_connected,
        self_modification_performed=admission.self_modification_performed,
        view_ready=ready,
    )


__all__ = [
    "SEMANTIC_DEPOSITION_MEMORY_ADMISSION_19_0_SOURCE_VERSION",
    "SEMANTIC_DEPOSITION_MEMORY_ADMISSION_19_0_VERSION",
    "SEMANTIC_DEPOSITION_MEMORY_ADMISSION_EFFECT",
    "SEMANTIC_DEPOSITION_MEMORY_ADMISSION_OPERATOR_KIND",
    "SemanticDepositionMemoryAdmissionGuard",
    "SemanticDepositionMemoryAdmissionSource",
    "SemanticDepositionMemoryAdmissionView",
    "SemanticDepositionMemoryAdmissionWirProjection",
    "SemanticMemoryCandidateAdmission",
    "build_semantic_deposition_memory_admission_guard",
    "build_semantic_deposition_memory_admission_source",
    "build_semantic_deposition_memory_admission_view",
    "build_semantic_memory_candidate_admission",
    "project_semantic_deposition_memory_admission_to_wir",
]
