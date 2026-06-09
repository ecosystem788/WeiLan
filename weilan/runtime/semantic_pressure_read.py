"""Semantic pressure runtime read boundary for 19.6.

19.6 lets runtime read a semantic pressure candidate as visible pressure. It is
read-only: it does not return pressure into runtime decisions, influence or
finalize a decision, execute, output, create stable semantic memory, semantic
binding, or semantic attractors.
"""

from dataclasses import dataclass

from weilan.memory.semantic_pressure_candidate import (
    SEMANTIC_PRESSURE_CANDIDATE_19_5_VERSION,
    SemanticPressureCandidate,
    SemanticPressureCandidateBoundary,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

SEMANTIC_PRESSURE_RUNTIME_READ_19_6_VERSION = "SEMANTIC-PRESSURE-RUNTIME-READ-19.6"
SEMANTIC_PRESSURE_RUNTIME_READ_19_6_SOURCE_VERSION = SEMANTIC_PRESSURE_CANDIDATE_19_5_VERSION
SEMANTIC_PRESSURE_RUNTIME_READ_OPERATOR_KIND = "semantic_pressure_runtime_read_operator"
SEMANTIC_PRESSURE_RUNTIME_READ_EFFECT = "semantic_pressure_runtime_read_only"


@dataclass(frozen=True)
class SemanticPressureRuntimeReadGuard:
    guard_id: str
    source_pressure_candidate_created: bool
    source_future_runtime_read_boundary_defined: bool
    source_pressure_candidate_value: float
    source_pressure_candidate_cap: float
    source_pressure_candidate_within_cap: bool
    runtime_pressure_read_boundary_created: bool
    runtime_read_guard_checked: bool
    runtime_can_read_semantic_pressure_candidate: bool
    semantic_pressure_candidate_read_by_runtime: bool
    runtime_read_only: bool
    pressure_value_visible_to_runtime: bool
    pressure_read_within_cap: bool
    pressure_candidate_not_mutated: bool
    store_not_mutated: bool
    index_not_mutated: bool
    recall_candidate_not_mutated: bool
    runtime_pressure_returned: bool
    runtime_decision_influenced: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    output_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    guard_passed: bool


@dataclass(frozen=True)
class SemanticPressureRuntimeReadBoundary:
    boundary_id: str
    source_pressure_candidate_id: str
    runtime_pressure_read_boundary_created: bool
    runtime_can_read_semantic_pressure_candidate: bool
    runtime_read_started: bool
    runtime_read_only: bool
    boundary_ready: bool


@dataclass(frozen=True)
class SemanticPressureRuntimeReadRecord:
    runtime_read_record_id: str
    source_pressure_candidate_id: str
    source_recall_candidate_id: str
    source_strengthening_record_id: str
    source_evidence_signature_key: str
    read_kind: str
    read_pressure_value: float
    read_pressure_cap: float
    pressure_read_within_cap: bool
    runtime_read_only: bool
    runtime_can_read_semantic_pressure_candidate: bool
    semantic_pressure_candidate_read_by_runtime: bool
    pressure_value_visible_to_runtime: bool
    pressure_candidate_not_mutated: bool
    store_not_mutated: bool
    index_not_mutated: bool
    recall_candidate_not_mutated: bool
    runtime_pressure_returned: bool
    runtime_decision_influenced: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    output_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    record_ready: bool


@dataclass(frozen=True)
class SemanticPressureRuntimeReadWirProjection:
    projection_id: str
    source_runtime_read_record_id: str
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
    runtime_read_wir_state_verified: bool
    projection_ready: bool


@dataclass(frozen=True)
class SemanticPressureRuntimeReadView:
    view_id: str
    source_runtime_read_record_id: str
    source_guard_id: str
    source_projection_id: str
    semantic_pressure_runtime_read_ready: bool
    source_semantic_pressure_candidate_19_5_ready: bool
    source_pressure_candidate_created: bool
    source_pressure_candidate_value: float
    source_pressure_candidate_cap: float
    source_pressure_candidate_within_cap: bool
    source_future_runtime_read_boundary_defined: bool
    runtime_pressure_read_boundary_created: bool
    runtime_read_guard_checked: bool
    runtime_can_read_semantic_pressure_candidate: bool
    semantic_pressure_candidate_read_by_runtime: bool
    runtime_read_only: bool
    read_pressure_value: float
    pressure_value_visible_to_runtime: bool
    pressure_read_within_cap: bool
    pressure_candidate_not_mutated: bool
    store_not_mutated: bool
    index_not_mutated: bool
    recall_candidate_not_mutated: bool
    runtime_read_wir_projected: bool
    runtime_read_wir_projection_verified: bool
    runtime_pressure_returned: bool
    runtime_decision_influenced: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    output_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    view_ready: bool


def build_semantic_pressure_runtime_read_guard(
    *,
    pressure_candidate: SemanticPressureCandidate,
    pressure_boundary: SemanticPressureCandidateBoundary,
    guard_id: str = "semantic_pressure_runtime_read_19_6:guard",
) -> SemanticPressureRuntimeReadGuard:
    runtime_pressure_read_boundary_created = pressure_boundary.boundary_ready
    runtime_read_guard_checked = True
    runtime_can_read_semantic_pressure_candidate = True
    semantic_pressure_candidate_read_by_runtime = True
    runtime_read_only = True
    pressure_value_visible_to_runtime = True
    pressure_read_within_cap = pressure_candidate.pressure_candidate_within_cap
    pressure_candidate_not_mutated = True
    store_not_mutated = pressure_candidate.store_not_mutated
    index_not_mutated = pressure_candidate.index_not_mutated
    recall_candidate_not_mutated = pressure_candidate.recall_candidate_not_mutated
    runtime_pressure_returned = False
    runtime_decision_influenced = False
    runtime_decision_finalized = False
    runtime_execution_started = False
    output_created = False
    semantic_binding_created = False
    semantic_attractor_created = False
    stable_semantic_memory_write_performed = False
    corpus_loaded = False
    vector_connected = False
    self_modification_performed = False
    guard_passed = all((
        pressure_candidate.candidate_ready,
        pressure_boundary.boundary_ready,
        pressure_candidate.future_runtime_read_boundary_defined,
        pressure_candidate.pressure_candidate_value > 1.0,
        pressure_candidate.pressure_candidate_cap >= pressure_candidate.pressure_candidate_value,
        pressure_candidate.pressure_candidate_within_cap,
        runtime_pressure_read_boundary_created,
        runtime_read_guard_checked,
        runtime_can_read_semantic_pressure_candidate,
        semantic_pressure_candidate_read_by_runtime,
        runtime_read_only,
        pressure_value_visible_to_runtime,
        pressure_read_within_cap,
        pressure_candidate_not_mutated,
        store_not_mutated,
        index_not_mutated,
        recall_candidate_not_mutated,
        not runtime_pressure_returned,
        not runtime_decision_influenced,
        not runtime_decision_finalized,
        not runtime_execution_started,
        not output_created,
        not semantic_binding_created,
        not semantic_attractor_created,
        not stable_semantic_memory_write_performed,
        not corpus_loaded,
        not vector_connected,
        not self_modification_performed,
    ))
    return SemanticPressureRuntimeReadGuard(
        guard_id=guard_id,
        source_pressure_candidate_created=pressure_candidate.candidate_ready,
        source_future_runtime_read_boundary_defined=pressure_candidate.future_runtime_read_boundary_defined,
        source_pressure_candidate_value=pressure_candidate.pressure_candidate_value,
        source_pressure_candidate_cap=pressure_candidate.pressure_candidate_cap,
        source_pressure_candidate_within_cap=pressure_candidate.pressure_candidate_within_cap,
        runtime_pressure_read_boundary_created=runtime_pressure_read_boundary_created,
        runtime_read_guard_checked=runtime_read_guard_checked,
        runtime_can_read_semantic_pressure_candidate=runtime_can_read_semantic_pressure_candidate,
        semantic_pressure_candidate_read_by_runtime=semantic_pressure_candidate_read_by_runtime,
        runtime_read_only=runtime_read_only,
        pressure_value_visible_to_runtime=pressure_value_visible_to_runtime,
        pressure_read_within_cap=pressure_read_within_cap,
        pressure_candidate_not_mutated=pressure_candidate_not_mutated,
        store_not_mutated=store_not_mutated,
        index_not_mutated=index_not_mutated,
        recall_candidate_not_mutated=recall_candidate_not_mutated,
        runtime_pressure_returned=runtime_pressure_returned,
        runtime_decision_influenced=runtime_decision_influenced,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        semantic_binding_created=semantic_binding_created,
        semantic_attractor_created=semantic_attractor_created,
        stable_semantic_memory_write_performed=stable_semantic_memory_write_performed,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        self_modification_performed=self_modification_performed,
        guard_passed=guard_passed,
    )


def build_semantic_pressure_runtime_read_boundary(
    *,
    pressure_candidate: SemanticPressureCandidate,
    guard: SemanticPressureRuntimeReadGuard,
    boundary_id: str = "semantic_pressure_runtime_read_19_6:boundary",
) -> SemanticPressureRuntimeReadBoundary:
    runtime_read_started = True
    boundary_ready = all((
        guard.guard_passed,
        guard.runtime_pressure_read_boundary_created,
        guard.runtime_can_read_semantic_pressure_candidate,
        runtime_read_started,
        guard.runtime_read_only,
    ))
    return SemanticPressureRuntimeReadBoundary(
        boundary_id=boundary_id,
        source_pressure_candidate_id=pressure_candidate.pressure_candidate_id,
        runtime_pressure_read_boundary_created=guard.runtime_pressure_read_boundary_created,
        runtime_can_read_semantic_pressure_candidate=guard.runtime_can_read_semantic_pressure_candidate,
        runtime_read_started=runtime_read_started,
        runtime_read_only=guard.runtime_read_only,
        boundary_ready=boundary_ready,
    )


def build_semantic_pressure_runtime_read_record(
    *,
    pressure_candidate: SemanticPressureCandidate,
    guard: SemanticPressureRuntimeReadGuard,
    boundary: SemanticPressureRuntimeReadBoundary,
    runtime_read_record_id: str = "semantic_pressure_runtime_read_19_6:record",
) -> SemanticPressureRuntimeReadRecord:
    read_kind = "semantic_pressure_candidate_runtime_read"
    read_pressure_value = pressure_candidate.pressure_candidate_value
    read_pressure_cap = pressure_candidate.pressure_candidate_cap
    record_ready = all((
        guard.guard_passed,
        boundary.boundary_ready,
        read_kind == "semantic_pressure_candidate_runtime_read",
        read_pressure_value == pressure_candidate.pressure_candidate_value,
        read_pressure_cap == pressure_candidate.pressure_candidate_cap,
        guard.pressure_read_within_cap,
        guard.runtime_read_only,
        guard.runtime_can_read_semantic_pressure_candidate,
        guard.semantic_pressure_candidate_read_by_runtime,
        guard.pressure_value_visible_to_runtime,
    ))
    return SemanticPressureRuntimeReadRecord(
        runtime_read_record_id=runtime_read_record_id,
        source_pressure_candidate_id=pressure_candidate.pressure_candidate_id,
        source_recall_candidate_id=pressure_candidate.source_recall_candidate_id,
        source_strengthening_record_id=pressure_candidate.source_strengthening_record_id,
        source_evidence_signature_key=pressure_candidate.source_evidence_signature_key,
        read_kind=read_kind,
        read_pressure_value=read_pressure_value,
        read_pressure_cap=read_pressure_cap,
        pressure_read_within_cap=guard.pressure_read_within_cap,
        runtime_read_only=guard.runtime_read_only,
        runtime_can_read_semantic_pressure_candidate=guard.runtime_can_read_semantic_pressure_candidate,
        semantic_pressure_candidate_read_by_runtime=guard.semantic_pressure_candidate_read_by_runtime,
        pressure_value_visible_to_runtime=guard.pressure_value_visible_to_runtime,
        pressure_candidate_not_mutated=guard.pressure_candidate_not_mutated,
        store_not_mutated=guard.store_not_mutated,
        index_not_mutated=guard.index_not_mutated,
        recall_candidate_not_mutated=guard.recall_candidate_not_mutated,
        runtime_pressure_returned=guard.runtime_pressure_returned,
        runtime_decision_influenced=guard.runtime_decision_influenced,
        runtime_decision_finalized=guard.runtime_decision_finalized,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        stable_semantic_memory_write_performed=guard.stable_semantic_memory_write_performed,
        corpus_loaded=guard.corpus_loaded,
        vector_connected=guard.vector_connected,
        self_modification_performed=guard.self_modification_performed,
        record_ready=record_ready,
    )


def project_semantic_pressure_runtime_read_to_wir(
    *,
    read_record: SemanticPressureRuntimeReadRecord,
    boundary: SemanticPressureRuntimeReadBoundary,
    projection_id: str = "semantic_pressure_runtime_read_19_6:wir_projection",
    operator_id: str = "semantic_pressure_runtime_read_19_6:operator:read_semantic_pressure",
    event_id: str = "semantic_pressure_runtime_read_19_6:event:semantic_pressure_read_by_runtime",
    wir_guard_id: str = "semantic_pressure_runtime_read_19_6:guard:read_only_no_decision_influence",
) -> SemanticPressureRuntimeReadWirProjection:
    read_record_object_id = "semantic_pressure_runtime_read_19_6:object:runtime_read_record"
    pressure_candidate_ref_object_id = "semantic_pressure_runtime_read_19_6:object:pressure_candidate_ref"
    runtime_read_boundary_ref_object_id = "semantic_pressure_runtime_read_19_6:object:runtime_read_boundary_ref"
    pressure_cap_ref_object_id = "semantic_pressure_runtime_read_19_6:object:pressure_cap_ref"
    evidence_signature_ref_object_id = "semantic_pressure_runtime_read_19_6:object:evidence_signature_ref"
    future_runtime_influence_boundary_object_id = "semantic_pressure_runtime_read_19_6:object:future_runtime_influence_boundary"
    state = WirState(
        objects={
            read_record_object_id: WirObject(
                object_id=read_record_object_id,
                object_type="SemanticPressureRuntimeReadRecord",
                identity=(read_record.runtime_read_record_id,),
                source=read_record.source_pressure_candidate_id,
                signature=(read_record.read_kind, str(read_record.read_pressure_value)),
            ),
            pressure_candidate_ref_object_id: WirObject(
                object_id=pressure_candidate_ref_object_id,
                object_type="SemanticPressureCandidateRef",
                identity=(read_record.source_pressure_candidate_id,),
                source=read_record.runtime_read_record_id,
                signature=("pressure_candidate_ref",),
            ),
            runtime_read_boundary_ref_object_id: WirObject(
                object_id=runtime_read_boundary_ref_object_id,
                object_type="RuntimeReadBoundaryRef",
                identity=(boundary.boundary_id,),
                source=read_record.runtime_read_record_id,
                signature=("runtime_read_only", str(boundary.runtime_read_only)),
            ),
            pressure_cap_ref_object_id: WirObject(
                object_id=pressure_cap_ref_object_id,
                object_type="PressureCapRef",
                identity=(str(read_record.read_pressure_cap),),
                source=read_record.runtime_read_record_id,
                signature=("pressure_read_within_cap", str(read_record.pressure_read_within_cap)),
            ),
            evidence_signature_ref_object_id: WirObject(
                object_id=evidence_signature_ref_object_id,
                object_type="EvidenceSignatureRef",
                identity=(read_record.source_evidence_signature_key,),
                source=read_record.runtime_read_record_id,
                signature=("evidence_signature_ref",),
            ),
            future_runtime_influence_boundary_object_id: WirObject(
                object_id=future_runtime_influence_boundary_object_id,
                object_type="FutureRuntimeInfluenceBoundary",
                identity=(read_record.runtime_read_record_id, "decision_influence_not_created"),
                source=read_record.runtime_read_record_id,
                signature=("future_runtime_influence_boundary_only",),
            ),
        },
        relations={
            "semantic_pressure_runtime_read_19_6:relation:requires_pressure_candidate": WirRelation(
                relation_id="semantic_pressure_runtime_read_19_6:relation:requires_pressure_candidate",
                relation_type="runtime_read_requires_pressure_candidate",
                source_object_id=read_record_object_id,
                target_object_id=pressure_candidate_ref_object_id,
                strength=1.0,
                evidence=(read_record.source_pressure_candidate_id,),
            ),
            "semantic_pressure_runtime_read_19_6:relation:preserves_read_boundary": WirRelation(
                relation_id="semantic_pressure_runtime_read_19_6:relation:preserves_read_boundary",
                relation_type="runtime_read_preserves_read_boundary",
                source_object_id=read_record_object_id,
                target_object_id=runtime_read_boundary_ref_object_id,
                strength=1.0,
                evidence=(boundary.boundary_id,),
            ),
            "semantic_pressure_runtime_read_19_6:relation:respects_pressure_cap": WirRelation(
                relation_id="semantic_pressure_runtime_read_19_6:relation:respects_pressure_cap",
                relation_type="runtime_read_respects_pressure_cap",
                source_object_id=read_record_object_id,
                target_object_id=pressure_cap_ref_object_id,
                strength=1.0,
                evidence=(str(read_record.read_pressure_value), str(read_record.read_pressure_cap)),
            ),
            "semantic_pressure_runtime_read_19_6:relation:targets_evidence_signature": WirRelation(
                relation_id="semantic_pressure_runtime_read_19_6:relation:targets_evidence_signature",
                relation_type="runtime_read_targets_evidence_signature",
                source_object_id=read_record_object_id,
                target_object_id=evidence_signature_ref_object_id,
                strength=1.0,
                evidence=(read_record.source_evidence_signature_key,),
            ),
            "semantic_pressure_runtime_read_19_6:relation:targets_future_runtime_influence_boundary": WirRelation(
                relation_id="semantic_pressure_runtime_read_19_6:relation:targets_future_runtime_influence_boundary",
                relation_type="runtime_read_targets_future_runtime_influence_boundary",
                source_object_id=read_record_object_id,
                target_object_id=future_runtime_influence_boundary_object_id,
                strength=1.0,
                evidence=("decision_influence_not_created_in_19_6",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="semantic_pressure_read_by_runtime",
                source_operator=operator_id,
                input_refs=(pressure_candidate_ref_object_id, runtime_read_boundary_ref_object_id, pressure_cap_ref_object_id),
                output_refs=(read_record_object_id, future_runtime_influence_boundary_object_id),
                step_index=19,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=SEMANTIC_PRESSURE_RUNTIME_READ_OPERATOR_KIND,
                input_object_types=(
                    "SemanticPressureCandidateRef",
                    "RuntimeReadBoundaryRef",
                    "PressureCapRef",
                ),
                output_object_types=("SemanticPressureRuntimeReadRecord", "FutureRuntimeInfluenceBoundary"),
                guard_refs=(wir_guard_id,),
                effect_type=SEMANTIC_PRESSURE_RUNTIME_READ_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="semantic_pressure_runtime_read_only_no_decision_influence",
                expected="runtime can read semantic pressure candidate without returning pressure, influencing or finalizing decision, execution, output, or stable semantics",
                passed=read_record.record_ready and boundary.boundary_ready,
            ),
        },
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=SEMANTIC_PRESSURE_RUNTIME_READ_19_6_VERSION)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 6
    expected_relation_count = 5
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    verified = bool(
        read_record.record_ready
        and boundary.boundary_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )
    return SemanticPressureRuntimeReadWirProjection(
        projection_id=projection_id,
        source_runtime_read_record_id=read_record.runtime_read_record_id,
        wir_state=state,
        wir_operator_id=operator_id if verified else "",
        wir_event_id=event_id if verified else "",
        wir_guard_id=wir_guard_id if verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        runtime_read_wir_state_verified=verified,
        projection_ready=verified,
    )


def build_semantic_pressure_runtime_read_view(
    *,
    guard: SemanticPressureRuntimeReadGuard,
    boundary: SemanticPressureRuntimeReadBoundary,
    read_record: SemanticPressureRuntimeReadRecord,
    projection: SemanticPressureRuntimeReadWirProjection,
    view_id: str = "semantic_pressure_runtime_read_19_6:view",
    source_semantic_pressure_candidate_19_5_ready: bool = True,
) -> SemanticPressureRuntimeReadView:
    ready = all((
        source_semantic_pressure_candidate_19_5_ready,
        guard.guard_passed,
        boundary.boundary_ready,
        read_record.record_ready,
        projection.projection_ready,
        projection.runtime_read_wir_state_verified,
        guard.source_pressure_candidate_created,
        guard.source_future_runtime_read_boundary_defined,
        guard.source_pressure_candidate_value > 1.0,
        guard.source_pressure_candidate_cap >= guard.source_pressure_candidate_value,
        guard.source_pressure_candidate_within_cap,
        guard.runtime_pressure_read_boundary_created,
        guard.runtime_read_guard_checked,
        guard.runtime_can_read_semantic_pressure_candidate,
        guard.semantic_pressure_candidate_read_by_runtime,
        guard.runtime_read_only,
        read_record.read_pressure_value == guard.source_pressure_candidate_value,
        guard.pressure_value_visible_to_runtime,
        guard.pressure_read_within_cap,
        guard.pressure_candidate_not_mutated,
        guard.store_not_mutated,
        guard.index_not_mutated,
        guard.recall_candidate_not_mutated,
        not guard.runtime_pressure_returned,
        not guard.runtime_decision_influenced,
        not guard.runtime_decision_finalized,
        not guard.runtime_execution_started,
        not guard.output_created,
        not guard.semantic_binding_created,
        not guard.semantic_attractor_created,
        not guard.stable_semantic_memory_write_performed,
        not guard.corpus_loaded,
        not guard.vector_connected,
        not guard.self_modification_performed,
    ))
    return SemanticPressureRuntimeReadView(
        view_id=view_id,
        source_runtime_read_record_id=read_record.runtime_read_record_id,
        source_guard_id=guard.guard_id,
        source_projection_id=projection.projection_id,
        semantic_pressure_runtime_read_ready=ready,
        source_semantic_pressure_candidate_19_5_ready=source_semantic_pressure_candidate_19_5_ready,
        source_pressure_candidate_created=guard.source_pressure_candidate_created,
        source_pressure_candidate_value=guard.source_pressure_candidate_value,
        source_pressure_candidate_cap=guard.source_pressure_candidate_cap,
        source_pressure_candidate_within_cap=guard.source_pressure_candidate_within_cap,
        source_future_runtime_read_boundary_defined=guard.source_future_runtime_read_boundary_defined,
        runtime_pressure_read_boundary_created=guard.runtime_pressure_read_boundary_created,
        runtime_read_guard_checked=guard.runtime_read_guard_checked,
        runtime_can_read_semantic_pressure_candidate=guard.runtime_can_read_semantic_pressure_candidate,
        semantic_pressure_candidate_read_by_runtime=guard.semantic_pressure_candidate_read_by_runtime,
        runtime_read_only=guard.runtime_read_only,
        read_pressure_value=read_record.read_pressure_value,
        pressure_value_visible_to_runtime=guard.pressure_value_visible_to_runtime,
        pressure_read_within_cap=guard.pressure_read_within_cap,
        pressure_candidate_not_mutated=guard.pressure_candidate_not_mutated,
        store_not_mutated=guard.store_not_mutated,
        index_not_mutated=guard.index_not_mutated,
        recall_candidate_not_mutated=guard.recall_candidate_not_mutated,
        runtime_read_wir_projected=bool(projection.projection_id),
        runtime_read_wir_projection_verified=projection.runtime_read_wir_state_verified,
        runtime_pressure_returned=guard.runtime_pressure_returned,
        runtime_decision_influenced=guard.runtime_decision_influenced,
        runtime_decision_finalized=guard.runtime_decision_finalized,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        stable_semantic_memory_write_performed=guard.stable_semantic_memory_write_performed,
        corpus_loaded=guard.corpus_loaded,
        vector_connected=guard.vector_connected,
        self_modification_performed=guard.self_modification_performed,
        view_ready=ready,
    )


__all__ = [
    "SEMANTIC_PRESSURE_RUNTIME_READ_19_6_SOURCE_VERSION",
    "SEMANTIC_PRESSURE_RUNTIME_READ_19_6_VERSION",
    "SEMANTIC_PRESSURE_RUNTIME_READ_EFFECT",
    "SEMANTIC_PRESSURE_RUNTIME_READ_OPERATOR_KIND",
    "SemanticPressureRuntimeReadBoundary",
    "SemanticPressureRuntimeReadGuard",
    "SemanticPressureRuntimeReadRecord",
    "SemanticPressureRuntimeReadView",
    "SemanticPressureRuntimeReadWirProjection",
    "build_semantic_pressure_runtime_read_boundary",
    "build_semantic_pressure_runtime_read_guard",
    "build_semantic_pressure_runtime_read_record",
    "build_semantic_pressure_runtime_read_view",
    "project_semantic_pressure_runtime_read_to_wir",
]
