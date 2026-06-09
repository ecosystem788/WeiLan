"""Semantic memory candidate record for 19.1.

19.1 turns a 19.0 SemanticMemoryCandidateAdmission into a single semantic
memory candidate record. It deliberately stops before candidate store/index,
repeated trace strengthening, stable semantic binding, attractor, recall,
runtime execution, or output.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.semantic_deposition.memory_admission import (
    SEMANTIC_DEPOSITION_MEMORY_ADMISSION_19_0_VERSION,
    SemanticMemoryCandidateAdmission,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

SEMANTIC_MEMORY_CANDIDATE_RECORD_19_1_VERSION = "SEMANTIC-MEMORY-CANDIDATE-RECORD-19.1"
SEMANTIC_MEMORY_CANDIDATE_RECORD_19_1_SOURCE_VERSION = SEMANTIC_DEPOSITION_MEMORY_ADMISSION_19_0_VERSION
SEMANTIC_MEMORY_CANDIDATE_RECORD_OPERATOR_KIND = "semantic_memory_candidate_record_operator"
SEMANTIC_MEMORY_CANDIDATE_RECORD_EFFECT = "semantic_memory_candidate_record_only"


@dataclass(frozen=True)
class SemanticMemoryCandidateRecordGuard:
    """Guard before creating a semantic memory candidate record."""

    guard_id: str
    source_admission_id: str
    source_admission_ready: bool
    source_admission_ref_present: bool
    source_proposal_ref_present: bool
    source_kernel_trace_ref_present: bool
    source_wir_ingress_ref_present: bool
    source_carrier_set_ref_present: bool
    source_q_conservation_ref_present: bool
    source_language_lineage_ref_present: bool
    source_payload_ref_only: bool
    source_append_only_required: bool
    record_creation_allowed: bool
    record_payload_ref_only_required: bool
    record_append_only_required: bool
    store_write_allowed: bool
    index_create_allowed: bool
    strengthening_started: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    recall_started: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    guard_passed: bool


@dataclass(frozen=True)
class SemanticMemoryCandidateRecord:
    """Single semantic memory candidate record, not stable semantics."""

    record_id: str
    source_admission_id: str
    source_proposal_id: str
    source_memory_candidate_boundary_ref: str
    source_kernel_trace_ref: str
    source_kernel_next_competition_ref: str
    source_wir_ingress_ref: str
    source_carrier_set_ref: str
    source_q_conservation_ref: str
    source_language_lineage_ref: str
    candidate_kind: str
    record_kind: str
    payload_ref_only: bool
    append_only: bool
    single_record_only: bool
    evidence_signature: Tuple[str, ...]
    candidate_initial_strength: float
    evidence_count: int
    memory_record_created: bool
    store_written: bool
    index_created: bool
    strengthening_started: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    recall_started: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    record_ready: bool


@dataclass(frozen=True)
class SemanticMemoryCandidateRecordWirProjection:
    """Minimal WIR projection for 19.1 candidate record."""

    projection_id: str
    source_record_id: str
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
    record_wir_state_verified: bool
    projection_ready: bool


@dataclass(frozen=True)
class SemanticMemoryCandidateRecordView:
    """Receipt-facing view for 19.1."""

    view_id: str
    source_record_id: str
    source_guard_id: str
    source_projection_id: str
    semantic_memory_candidate_record_ready: bool
    source_admission_ready: bool
    source_admission_ref_present: bool
    source_proposal_ref_present: bool
    source_kernel_trace_ref_present: bool
    source_wir_ingress_ref_present: bool
    source_carrier_set_ref_present: bool
    source_q_conservation_ref_present: bool
    source_language_lineage_ref_present: bool
    semantic_memory_candidate_record_created: bool
    candidate_record_payload_ref_only: bool
    candidate_record_append_only: bool
    candidate_record_single_record_only: bool
    candidate_record_evidence_count: int
    candidate_record_initial_strength: float
    candidate_record_wir_projected: bool
    candidate_record_wir_projection_verified: bool
    memory_record_created: bool
    memory_store_written: bool
    memory_index_created: bool
    candidate_strengthening_started: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    recall_started: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    view_ready: bool


def build_semantic_memory_candidate_record_guard(
    admission: SemanticMemoryCandidateAdmission,
    guard_id: str = "semantic_memory_candidate_record_19_1:guard",
) -> SemanticMemoryCandidateRecordGuard:
    """Guard a 19.0 admission before creating one candidate record."""

    source_admission_ref_present = bool(admission.admission_id)
    source_proposal_ref_present = bool(admission.source_proposal_id)
    source_kernel_trace_ref_present = bool(admission.source_kernel_trace_ref)
    source_wir_ingress_ref_present = bool(admission.source_wir_ingress_ref)
    source_carrier_set_ref_present = bool(admission.source_carrier_set_ref)
    source_q_conservation_ref_present = bool(admission.source_q_conservation_ref)
    source_language_lineage_ref_present = bool(admission.source_language_lineage_ref)
    record_creation_allowed = True
    record_payload_ref_only_required = True
    record_append_only_required = True
    store_write_allowed = False
    index_create_allowed = False
    strengthening_started = False
    semantic_binding_created = False
    semantic_attractor_created = False
    stable_semantic_memory_write_performed = False
    recall_started = False
    runtime_execution_started = False
    output_created = False
    corpus_loaded = False
    vector_connected = False
    self_modification_performed = False
    guard_passed = all((
        admission.admission_ready,
        source_admission_ref_present,
        source_proposal_ref_present,
        source_kernel_trace_ref_present,
        source_wir_ingress_ref_present,
        source_carrier_set_ref_present,
        source_q_conservation_ref_present,
        source_language_lineage_ref_present,
        admission.payload_ref_only,
        admission.append_only_required,
        admission.admission_only,
        record_creation_allowed,
        record_payload_ref_only_required,
        record_append_only_required,
        not admission.memory_record_created,
        not admission.memory_store_written,
        not admission.stable_semantic_binding_created,
        not admission.semantic_attractor_created,
        not admission.stable_semantic_memory_write_performed,
        not admission.memory_write_performed,
        not admission.recall_started,
        not admission.runtime_execution_started,
        not admission.output_created,
        not admission.corpus_loaded,
        not admission.vector_connected,
        not admission.self_modification_performed,
        not store_write_allowed,
        not index_create_allowed,
        not strengthening_started,
        not semantic_binding_created,
        not semantic_attractor_created,
        not stable_semantic_memory_write_performed,
        not recall_started,
        not runtime_execution_started,
        not output_created,
        not corpus_loaded,
        not vector_connected,
        not self_modification_performed,
    ))
    return SemanticMemoryCandidateRecordGuard(
        guard_id=guard_id,
        source_admission_id=admission.admission_id,
        source_admission_ready=admission.admission_ready,
        source_admission_ref_present=source_admission_ref_present,
        source_proposal_ref_present=source_proposal_ref_present,
        source_kernel_trace_ref_present=source_kernel_trace_ref_present,
        source_wir_ingress_ref_present=source_wir_ingress_ref_present,
        source_carrier_set_ref_present=source_carrier_set_ref_present,
        source_q_conservation_ref_present=source_q_conservation_ref_present,
        source_language_lineage_ref_present=source_language_lineage_ref_present,
        source_payload_ref_only=admission.payload_ref_only,
        source_append_only_required=admission.append_only_required,
        record_creation_allowed=record_creation_allowed,
        record_payload_ref_only_required=record_payload_ref_only_required,
        record_append_only_required=record_append_only_required,
        store_write_allowed=store_write_allowed,
        index_create_allowed=index_create_allowed,
        strengthening_started=strengthening_started,
        semantic_binding_created=semantic_binding_created,
        semantic_attractor_created=semantic_attractor_created,
        stable_semantic_memory_write_performed=stable_semantic_memory_write_performed,
        recall_started=recall_started,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        self_modification_performed=self_modification_performed,
        guard_passed=guard_passed,
    )


def build_semantic_memory_candidate_record(
    admission: SemanticMemoryCandidateAdmission,
    guard: SemanticMemoryCandidateRecordGuard,
    record_id: str = "semantic_memory_candidate_record_19_1:record",
) -> SemanticMemoryCandidateRecord:
    """Create the first semantic memory candidate record."""

    evidence_signature = (
        admission.source_kernel_trace_ref,
        admission.source_wir_ingress_ref,
        admission.source_carrier_set_ref,
        admission.source_q_conservation_ref,
    )
    evidence_count = 1
    candidate_initial_strength = 1.0
    record_ready = bool(
        guard.guard_passed
        and len(evidence_signature) == 4
        and all(evidence_signature)
        and evidence_count == 1
        and candidate_initial_strength == 1.0
    )
    return SemanticMemoryCandidateRecord(
        record_id=record_id,
        source_admission_id=admission.admission_id,
        source_proposal_id=admission.source_proposal_id,
        source_memory_candidate_boundary_ref=admission.source_memory_candidate_boundary_ref,
        source_kernel_trace_ref=admission.source_kernel_trace_ref,
        source_kernel_next_competition_ref=admission.source_kernel_next_competition_ref,
        source_wir_ingress_ref=admission.source_wir_ingress_ref,
        source_carrier_set_ref=admission.source_carrier_set_ref,
        source_q_conservation_ref=admission.source_q_conservation_ref,
        source_language_lineage_ref=admission.source_language_lineage_ref,
        candidate_kind="semantic_deposition_candidate_record",
        record_kind="semantic_memory_candidate",
        payload_ref_only=guard.record_payload_ref_only_required,
        append_only=guard.record_append_only_required,
        single_record_only=True,
        evidence_signature=evidence_signature,
        candidate_initial_strength=candidate_initial_strength,
        evidence_count=evidence_count,
        memory_record_created=guard.record_creation_allowed,
        store_written=guard.store_write_allowed,
        index_created=guard.index_create_allowed,
        strengthening_started=guard.strengthening_started,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        stable_semantic_memory_write_performed=guard.stable_semantic_memory_write_performed,
        recall_started=guard.recall_started,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        corpus_loaded=guard.corpus_loaded,
        vector_connected=guard.vector_connected,
        self_modification_performed=guard.self_modification_performed,
        record_ready=record_ready,
    )


def project_semantic_memory_candidate_record_to_wir(
    *,
    record: SemanticMemoryCandidateRecord,
    projection_id: str = "semantic_memory_candidate_record_19_1:wir_projection",
    operator_id: str = "semantic_memory_candidate_record_19_1:operator:create_record",
    event_id: str = "semantic_memory_candidate_record_19_1:event:record_created",
    wir_guard_id: str = "semantic_memory_candidate_record_19_1:guard:admission_required",
) -> SemanticMemoryCandidateRecordWirProjection:
    """Project a candidate record to WIR and verify the local WIR state."""

    record_object_id = "semantic_memory_candidate_record_19_1:object:record"
    admission_ref_object_id = "semantic_memory_candidate_record_19_1:object:admission_ref"
    proposal_ref_object_id = "semantic_memory_candidate_record_19_1:object:proposal_ref"
    kernel_trace_ref_object_id = "semantic_memory_candidate_record_19_1:object:kernel_trace_ref"
    language_lineage_ref_object_id = "semantic_memory_candidate_record_19_1:object:language_lineage_ref"
    future_store_boundary_object_id = "semantic_memory_candidate_record_19_1:object:future_candidate_store_boundary"
    state = WirState(
        objects={
            record_object_id: WirObject(
                object_id=record_object_id,
                object_type="SemanticMemoryCandidateRecord",
                identity=(record.record_id,),
                source=record.source_admission_id,
                signature=(record.candidate_kind, record.record_kind, "single_record_only"),
            ),
            admission_ref_object_id: WirObject(
                object_id=admission_ref_object_id,
                object_type="SemanticMemoryCandidateAdmissionRef",
                identity=(record.source_admission_id,),
                source=record.source_admission_id,
                signature=("semantic_memory_candidate_admission_ref",),
            ),
            proposal_ref_object_id: WirObject(
                object_id=proposal_ref_object_id,
                object_type="SemanticDepositionProposalRef",
                identity=(record.source_proposal_id,),
                source=record.source_admission_id,
                signature=("semantic_deposition_proposal_ref",),
            ),
            kernel_trace_ref_object_id: WirObject(
                object_id=kernel_trace_ref_object_id,
                object_type="KernelTraceRef",
                identity=(record.source_kernel_trace_ref,),
                source=record.source_proposal_id,
                signature=(
                    "kernel_transition_evidence",
                    record.source_kernel_next_competition_ref,
                    record.source_q_conservation_ref,
                ),
            ),
            language_lineage_ref_object_id: WirObject(
                object_id=language_lineage_ref_object_id,
                object_type="LanguageObservationLineageRef",
                identity=(record.source_language_lineage_ref, record.source_wir_ingress_ref),
                source=record.source_carrier_set_ref,
                signature=("language_lineage_preserved",),
            ),
            future_store_boundary_object_id: WirObject(
                object_id=future_store_boundary_object_id,
                object_type="FutureSemanticCandidateStoreBoundary",
                identity=(record.record_id, "store_not_written"),
                source=record.record_id,
                signature=("future_store_boundary_only",),
            ),
        },
        relations={
            "semantic_memory_candidate_record_19_1:relation:record_requires_admission": WirRelation(
                relation_id="semantic_memory_candidate_record_19_1:relation:record_requires_admission",
                relation_type="record_requires_admission",
                source_object_id=record_object_id,
                target_object_id=admission_ref_object_id,
                strength=1.0,
                evidence=(record.source_admission_id,),
            ),
            "semantic_memory_candidate_record_19_1:relation:record_preserves_proposal_lineage": WirRelation(
                relation_id="semantic_memory_candidate_record_19_1:relation:record_preserves_proposal_lineage",
                relation_type="record_preserves_proposal_lineage",
                source_object_id=record_object_id,
                target_object_id=proposal_ref_object_id,
                strength=1.0,
                evidence=(record.source_proposal_id,),
            ),
            "semantic_memory_candidate_record_19_1:relation:record_preserves_kernel_trace": WirRelation(
                relation_id="semantic_memory_candidate_record_19_1:relation:record_preserves_kernel_trace",
                relation_type="record_preserves_kernel_trace",
                source_object_id=record_object_id,
                target_object_id=kernel_trace_ref_object_id,
                strength=1.0,
                evidence=(record.source_kernel_trace_ref,),
            ),
            "semantic_memory_candidate_record_19_1:relation:record_preserves_language_lineage": WirRelation(
                relation_id="semantic_memory_candidate_record_19_1:relation:record_preserves_language_lineage",
                relation_type="record_preserves_language_lineage",
                source_object_id=record_object_id,
                target_object_id=language_lineage_ref_object_id,
                strength=1.0,
                evidence=(record.source_language_lineage_ref, record.source_wir_ingress_ref),
            ),
            "semantic_memory_candidate_record_19_1:relation:record_targets_future_store": WirRelation(
                relation_id="semantic_memory_candidate_record_19_1:relation:record_targets_future_store",
                relation_type="record_targets_future_candidate_store",
                source_object_id=record_object_id,
                target_object_id=future_store_boundary_object_id,
                strength=1.0,
                evidence=("semantic_candidate_store_not_written_in_19_1",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="semantic_memory_candidate_record_created",
                source_operator=operator_id,
                input_refs=(admission_ref_object_id, proposal_ref_object_id, kernel_trace_ref_object_id, language_lineage_ref_object_id),
                output_refs=(record_object_id, future_store_boundary_object_id),
                step_index=19,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=SEMANTIC_MEMORY_CANDIDATE_RECORD_OPERATOR_KIND,
                input_object_types=(
                    "SemanticMemoryCandidateAdmissionRef",
                    "SemanticDepositionProposalRef",
                    "KernelTraceRef",
                    "LanguageObservationLineageRef",
                ),
                output_object_types=("SemanticMemoryCandidateRecord", "FutureSemanticCandidateStoreBoundary"),
                guard_refs=(wir_guard_id,),
                effect_type=SEMANTIC_MEMORY_CANDIDATE_RECORD_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="semantic_memory_candidate_record_requires_admission",
                expected="create one payload-ref-only semantic candidate record without store, index, strengthening, stable semantics, recall, execution, or output",
                passed=record.record_ready,
            ),
        },
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=SEMANTIC_MEMORY_CANDIDATE_RECORD_19_1_VERSION)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 6
    expected_relation_count = 5
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    record_wir_state_verified = bool(
        record.record_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )
    return SemanticMemoryCandidateRecordWirProjection(
        projection_id=projection_id,
        source_record_id=record.record_id,
        wir_state=state,
        wir_operator_id=operator_id if record_wir_state_verified else "",
        wir_event_id=event_id if record_wir_state_verified else "",
        wir_guard_id=wir_guard_id if record_wir_state_verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        record_wir_state_verified=record_wir_state_verified,
        projection_ready=record_wir_state_verified,
    )


def build_semantic_memory_candidate_record_view(
    *,
    record: SemanticMemoryCandidateRecord,
    guard: SemanticMemoryCandidateRecordGuard,
    projection: SemanticMemoryCandidateRecordWirProjection,
    view_id: str = "semantic_memory_candidate_record_19_1:view",
) -> SemanticMemoryCandidateRecordView:
    """Build receipt-facing view."""

    semantic_memory_candidate_record_created = bool(record.record_ready and guard.guard_passed)
    ready = bool(
        semantic_memory_candidate_record_created
        and projection.projection_ready
        and projection.record_wir_state_verified
        and record.payload_ref_only
        and record.append_only
        and record.single_record_only
        and record.evidence_count == 1
        and record.candidate_initial_strength == 1.0
        and record.memory_record_created
        and not record.store_written
        and not record.index_created
        and not record.strengthening_started
        and not record.semantic_binding_created
        and not record.semantic_attractor_created
        and not record.stable_semantic_memory_write_performed
        and not record.recall_started
        and not record.runtime_execution_started
        and not record.output_created
        and not record.corpus_loaded
        and not record.vector_connected
        and not record.self_modification_performed
    )
    return SemanticMemoryCandidateRecordView(
        view_id=view_id,
        source_record_id=record.record_id,
        source_guard_id=guard.guard_id,
        source_projection_id=projection.projection_id,
        semantic_memory_candidate_record_ready=ready,
        source_admission_ready=guard.source_admission_ready,
        source_admission_ref_present=guard.source_admission_ref_present,
        source_proposal_ref_present=guard.source_proposal_ref_present,
        source_kernel_trace_ref_present=guard.source_kernel_trace_ref_present,
        source_wir_ingress_ref_present=guard.source_wir_ingress_ref_present,
        source_carrier_set_ref_present=guard.source_carrier_set_ref_present,
        source_q_conservation_ref_present=guard.source_q_conservation_ref_present,
        source_language_lineage_ref_present=guard.source_language_lineage_ref_present,
        semantic_memory_candidate_record_created=semantic_memory_candidate_record_created,
        candidate_record_payload_ref_only=record.payload_ref_only,
        candidate_record_append_only=record.append_only,
        candidate_record_single_record_only=record.single_record_only,
        candidate_record_evidence_count=record.evidence_count,
        candidate_record_initial_strength=record.candidate_initial_strength,
        candidate_record_wir_projected=bool(projection.projection_id),
        candidate_record_wir_projection_verified=projection.record_wir_state_verified,
        memory_record_created=record.memory_record_created,
        memory_store_written=record.store_written,
        memory_index_created=record.index_created,
        candidate_strengthening_started=record.strengthening_started,
        semantic_binding_created=record.semantic_binding_created,
        semantic_attractor_created=record.semantic_attractor_created,
        stable_semantic_memory_write_performed=record.stable_semantic_memory_write_performed,
        recall_started=record.recall_started,
        runtime_execution_started=record.runtime_execution_started,
        output_created=record.output_created,
        corpus_loaded=record.corpus_loaded,
        vector_connected=record.vector_connected,
        self_modification_performed=record.self_modification_performed,
        view_ready=ready,
    )


__all__ = [
    "SEMANTIC_MEMORY_CANDIDATE_RECORD_19_1_SOURCE_VERSION",
    "SEMANTIC_MEMORY_CANDIDATE_RECORD_19_1_VERSION",
    "SEMANTIC_MEMORY_CANDIDATE_RECORD_EFFECT",
    "SEMANTIC_MEMORY_CANDIDATE_RECORD_OPERATOR_KIND",
    "SemanticMemoryCandidateRecord",
    "SemanticMemoryCandidateRecordGuard",
    "SemanticMemoryCandidateRecordView",
    "SemanticMemoryCandidateRecordWirProjection",
    "build_semantic_memory_candidate_record",
    "build_semantic_memory_candidate_record_guard",
    "build_semantic_memory_candidate_record_view",
    "project_semantic_memory_candidate_record_to_wir",
]
