"""Semantic pressure runtime influence candidate for 19.7."""

from dataclasses import dataclass

from weilan.runtime.semantic_pressure_read import (
    SEMANTIC_PRESSURE_RUNTIME_READ_19_6_VERSION,
    SemanticPressureRuntimeReadBoundary,
    SemanticPressureRuntimeReadRecord,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_VERSION = "SEMANTIC-PRESSURE-RUNTIME-INFLUENCE-19.7"
SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_SOURCE_VERSION = SEMANTIC_PRESSURE_RUNTIME_READ_19_6_VERSION
SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_OPERATOR_KIND = "semantic_pressure_runtime_influence_operator"
SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_EFFECT = "semantic_pressure_runtime_influence_candidate_only"


@dataclass(frozen=True)
class SemanticPressureRuntimeInfluenceGuard:
    guard_id: str
    source_runtime_read_record_ready: bool
    source_pressure_candidate_value: float
    source_read_pressure_value: float
    source_pressure_read_within_cap: bool
    source_runtime_read_only: bool
    source_semantic_pressure_candidate_read_by_runtime: bool
    runtime_influence_candidate_created: bool
    semantic_pressure_read_converted_to_influence_candidate: bool
    influence_candidate_source_is_runtime_read: bool
    influence_candidate_cap: float
    influence_candidate_within_cap: bool
    future_runtime_decision_merge_boundary_defined: bool
    payload_ref_only: bool
    append_only: bool
    runtime_read_record_not_mutated: bool
    pressure_candidate_not_mutated: bool
    store_not_mutated: bool
    index_not_mutated: bool
    recall_candidate_not_mutated: bool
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
class SemanticPressureRuntimeInfluenceCandidate:
    influence_candidate_id: str
    source_runtime_read_record_id: str
    source_pressure_candidate_id: str
    source_recall_candidate_id: str
    source_strengthening_record_id: str
    source_evidence_signature_key: str
    influence_kind: str
    read_pressure_value: float
    influence_candidate_value: float
    influence_candidate_cap: float
    influence_candidate_within_cap: bool
    influence_candidate_source_is_runtime_read: bool
    future_runtime_decision_merge_boundary_defined: bool
    payload_ref_only: bool
    append_only: bool
    runtime_read_record_not_mutated: bool
    pressure_candidate_not_mutated: bool
    store_not_mutated: bool
    index_not_mutated: bool
    recall_candidate_not_mutated: bool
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
    candidate_ready: bool


@dataclass(frozen=True)
class SemanticPressureRuntimeInfluenceBoundary:
    boundary_id: str
    source_influence_candidate_id: str
    future_runtime_decision_merge_boundary_defined: bool
    decision_merge_started: bool
    boundary_ready: bool


@dataclass(frozen=True)
class SemanticPressureRuntimeInfluenceWirProjection:
    projection_id: str
    source_influence_candidate_id: str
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
    influence_candidate_wir_state_verified: bool
    projection_ready: bool


@dataclass(frozen=True)
class SemanticPressureRuntimeInfluenceView:
    view_id: str
    source_influence_candidate_id: str
    source_guard_id: str
    source_projection_id: str
    semantic_pressure_runtime_influence_ready: bool
    source_semantic_pressure_runtime_read_19_6_ready: bool
    source_runtime_read_record_ready: bool
    source_pressure_candidate_value: float
    source_read_pressure_value: float
    source_pressure_read_within_cap: bool
    source_runtime_read_only: bool
    source_semantic_pressure_candidate_read_by_runtime: bool
    runtime_influence_candidate_created: bool
    semantic_pressure_read_converted_to_influence_candidate: bool
    influence_kind: str
    influence_candidate_source_is_runtime_read: bool
    influence_candidate_value: float
    influence_candidate_cap: float
    influence_candidate_within_cap: bool
    future_runtime_decision_merge_boundary_defined: bool
    payload_ref_only: bool
    append_only: bool
    runtime_read_record_not_mutated: bool
    pressure_candidate_not_mutated: bool
    store_not_mutated: bool
    index_not_mutated: bool
    recall_candidate_not_mutated: bool
    influence_candidate_wir_projected: bool
    influence_candidate_wir_projection_verified: bool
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


def build_semantic_pressure_runtime_influence_guard(
    *,
    read_record: SemanticPressureRuntimeReadRecord,
    read_boundary: SemanticPressureRuntimeReadBoundary,
    guard_id: str = "semantic_pressure_runtime_influence_19_7:guard",
    influence_candidate_cap: float = 1.5,
) -> SemanticPressureRuntimeInfluenceGuard:
    within_cap = read_record.read_pressure_value <= influence_candidate_cap
    flags = dict(
        runtime_influence_candidate_created=True,
        semantic_pressure_read_converted_to_influence_candidate=True,
        influence_candidate_source_is_runtime_read=True,
        influence_candidate_within_cap=within_cap,
        future_runtime_decision_merge_boundary_defined=True,
        payload_ref_only=True,
        append_only=True,
        runtime_read_record_not_mutated=True,
        pressure_candidate_not_mutated=read_record.pressure_candidate_not_mutated,
        store_not_mutated=read_record.store_not_mutated,
        index_not_mutated=read_record.index_not_mutated,
        recall_candidate_not_mutated=read_record.recall_candidate_not_mutated,
        runtime_decision_influenced=False,
        runtime_decision_finalized=False,
        runtime_execution_started=False,
        output_created=False,
        semantic_binding_created=False,
        semantic_attractor_created=False,
        stable_semantic_memory_write_performed=False,
        corpus_loaded=False,
        vector_connected=False,
        self_modification_performed=False,
    )
    guard_passed = all((
        read_record.record_ready,
        read_boundary.boundary_ready,
        read_record.runtime_read_only,
        read_record.semantic_pressure_candidate_read_by_runtime,
        read_record.pressure_read_within_cap,
        read_record.read_pressure_value > 1.0,
        within_cap,
        flags["payload_ref_only"],
        flags["append_only"],
        flags["runtime_read_record_not_mutated"],
        flags["pressure_candidate_not_mutated"],
        flags["store_not_mutated"],
        flags["index_not_mutated"],
        flags["recall_candidate_not_mutated"],
        not flags["runtime_decision_influenced"],
        not flags["runtime_decision_finalized"],
        not flags["runtime_execution_started"],
        not flags["output_created"],
        not flags["semantic_binding_created"],
        not flags["semantic_attractor_created"],
        not flags["stable_semantic_memory_write_performed"],
        not flags["corpus_loaded"],
        not flags["vector_connected"],
        not flags["self_modification_performed"],
    ))
    return SemanticPressureRuntimeInfluenceGuard(
        guard_id=guard_id,
        source_runtime_read_record_ready=read_record.record_ready,
        source_pressure_candidate_value=read_record.read_pressure_value,
        source_read_pressure_value=read_record.read_pressure_value,
        source_pressure_read_within_cap=read_record.pressure_read_within_cap,
        source_runtime_read_only=read_record.runtime_read_only,
        source_semantic_pressure_candidate_read_by_runtime=read_record.semantic_pressure_candidate_read_by_runtime,
        influence_candidate_cap=influence_candidate_cap,
        guard_passed=guard_passed,
        **flags,
    )


def build_semantic_pressure_runtime_influence_candidate(
    *,
    read_record: SemanticPressureRuntimeReadRecord,
    guard: SemanticPressureRuntimeInfluenceGuard,
    influence_candidate_id: str = "semantic_pressure_runtime_influence_19_7:candidate",
) -> SemanticPressureRuntimeInfluenceCandidate:
    influence_kind = "semantic_pressure_runtime_influence_candidate"
    value = read_record.read_pressure_value
    candidate_ready = all((guard.guard_passed, value == guard.source_read_pressure_value, guard.influence_candidate_within_cap))
    return SemanticPressureRuntimeInfluenceCandidate(
        influence_candidate_id=influence_candidate_id,
        source_runtime_read_record_id=read_record.runtime_read_record_id,
        source_pressure_candidate_id=read_record.source_pressure_candidate_id,
        source_recall_candidate_id=read_record.source_recall_candidate_id,
        source_strengthening_record_id=read_record.source_strengthening_record_id,
        source_evidence_signature_key=read_record.source_evidence_signature_key,
        influence_kind=influence_kind,
        read_pressure_value=read_record.read_pressure_value,
        influence_candidate_value=value,
        influence_candidate_cap=guard.influence_candidate_cap,
        influence_candidate_within_cap=guard.influence_candidate_within_cap,
        influence_candidate_source_is_runtime_read=guard.influence_candidate_source_is_runtime_read,
        future_runtime_decision_merge_boundary_defined=guard.future_runtime_decision_merge_boundary_defined,
        payload_ref_only=guard.payload_ref_only,
        append_only=guard.append_only,
        runtime_read_record_not_mutated=guard.runtime_read_record_not_mutated,
        pressure_candidate_not_mutated=guard.pressure_candidate_not_mutated,
        store_not_mutated=guard.store_not_mutated,
        index_not_mutated=guard.index_not_mutated,
        recall_candidate_not_mutated=guard.recall_candidate_not_mutated,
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
        candidate_ready=candidate_ready,
    )


def build_semantic_pressure_runtime_influence_boundary(
    *,
    influence_candidate: SemanticPressureRuntimeInfluenceCandidate,
    boundary_id: str = "semantic_pressure_runtime_influence_19_7:boundary:future_decision_merge",
) -> SemanticPressureRuntimeInfluenceBoundary:
    decision_merge_started = False
    boundary_ready = bool(influence_candidate.candidate_ready and not decision_merge_started)
    return SemanticPressureRuntimeInfluenceBoundary(
        boundary_id=boundary_id,
        source_influence_candidate_id=influence_candidate.influence_candidate_id,
        future_runtime_decision_merge_boundary_defined=influence_candidate.future_runtime_decision_merge_boundary_defined,
        decision_merge_started=decision_merge_started,
        boundary_ready=boundary_ready,
    )


def project_semantic_pressure_runtime_influence_to_wir(
    *,
    influence_candidate: SemanticPressureRuntimeInfluenceCandidate,
    boundary: SemanticPressureRuntimeInfluenceBoundary,
    projection_id: str = "semantic_pressure_runtime_influence_19_7:wir_projection",
    operator_id: str = "semantic_pressure_runtime_influence_19_7:operator:create_influence_candidate",
    event_id: str = "semantic_pressure_runtime_influence_19_7:event:influence_candidate_created",
    wir_guard_id: str = "semantic_pressure_runtime_influence_19_7:guard:influence_candidate_only_no_decision_finalize",
) -> SemanticPressureRuntimeInfluenceWirProjection:
    ids = {
        "candidate": "semantic_pressure_runtime_influence_19_7:object:influence_candidate",
        "read": "semantic_pressure_runtime_influence_19_7:object:runtime_read_record_ref",
        "pressure": "semantic_pressure_runtime_influence_19_7:object:pressure_candidate_ref",
        "cap": "semantic_pressure_runtime_influence_19_7:object:influence_cap_ref",
        "evidence": "semantic_pressure_runtime_influence_19_7:object:evidence_signature_ref",
        "boundary": "semantic_pressure_runtime_influence_19_7:object:future_decision_merge_boundary",
    }
    state = WirState(
        objects={
            ids["candidate"]: WirObject(ids["candidate"], "SemanticPressureRuntimeInfluenceCandidate", (influence_candidate.influence_candidate_id,), influence_candidate.source_runtime_read_record_id, (influence_candidate.influence_kind, str(influence_candidate.influence_candidate_value))),
            ids["read"]: WirObject(ids["read"], "RuntimeReadRecordRef", (influence_candidate.source_runtime_read_record_id,), influence_candidate.influence_candidate_id, ("runtime_read_record_ref",)),
            ids["pressure"]: WirObject(ids["pressure"], "SemanticPressureCandidateRef", (influence_candidate.source_pressure_candidate_id,), influence_candidate.influence_candidate_id, ("pressure_candidate_ref",)),
            ids["cap"]: WirObject(ids["cap"], "InfluenceCapRef", (str(influence_candidate.influence_candidate_cap),), influence_candidate.influence_candidate_id, ("influence_within_cap", str(influence_candidate.influence_candidate_within_cap))),
            ids["evidence"]: WirObject(ids["evidence"], "EvidenceSignatureRef", (influence_candidate.source_evidence_signature_key,), influence_candidate.influence_candidate_id, ("evidence_signature_ref",)),
            ids["boundary"]: WirObject(ids["boundary"], "FutureRuntimeDecisionMergeBoundary", (boundary.boundary_id,), influence_candidate.influence_candidate_id, ("decision_merge_not_started",)),
        },
        relations={
            "semantic_pressure_runtime_influence_19_7:relation:requires_runtime_read": WirRelation("semantic_pressure_runtime_influence_19_7:relation:requires_runtime_read", "influence_candidate_requires_runtime_read", ids["candidate"], ids["read"], 1.0, (influence_candidate.source_runtime_read_record_id,)),
            "semantic_pressure_runtime_influence_19_7:relation:preserves_pressure_candidate_ref": WirRelation("semantic_pressure_runtime_influence_19_7:relation:preserves_pressure_candidate_ref", "influence_candidate_preserves_pressure_candidate_ref", ids["candidate"], ids["pressure"], 1.0, (influence_candidate.source_pressure_candidate_id,)),
            "semantic_pressure_runtime_influence_19_7:relation:respects_influence_cap": WirRelation("semantic_pressure_runtime_influence_19_7:relation:respects_influence_cap", "influence_candidate_respects_influence_cap", ids["candidate"], ids["cap"], 1.0, (str(influence_candidate.influence_candidate_value), str(influence_candidate.influence_candidate_cap))),
            "semantic_pressure_runtime_influence_19_7:relation:targets_evidence_signature": WirRelation("semantic_pressure_runtime_influence_19_7:relation:targets_evidence_signature", "influence_candidate_targets_evidence_signature", ids["candidate"], ids["evidence"], 1.0, (influence_candidate.source_evidence_signature_key,)),
            "semantic_pressure_runtime_influence_19_7:relation:targets_future_decision_merge_boundary": WirRelation("semantic_pressure_runtime_influence_19_7:relation:targets_future_decision_merge_boundary", "influence_candidate_targets_future_decision_merge_boundary", ids["candidate"], ids["boundary"], 1.0, ("decision_merge_not_started_in_19_7",)),
        },
        events={event_id: WirEvent(event_id, "influence_candidate_created", operator_id, (ids["read"], ids["pressure"], ids["cap"]), (ids["candidate"], ids["boundary"]), 19)},
        operators={operator_id: WirOperator(operator_id, SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_OPERATOR_KIND, ("RuntimeReadRecordRef", "SemanticPressureCandidateRef", "InfluenceCapRef"), ("SemanticPressureRuntimeInfluenceCandidate", "FutureRuntimeDecisionMergeBoundary"), (wir_guard_id,), SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_EFFECT)},
        guards={wir_guard_id: WirGuard(wir_guard_id, "semantic_pressure_runtime_influence_candidate_only_no_decision_finalize", "create influence candidate without decision influence, finalization, execution, output, or stable semantics", influence_candidate.candidate_ready and boundary.boundary_ready)},
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_VERSION)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 6
    expected_relation_count = 5
    dump_passed = bool(dump_result["wir_dump_structurally_valid"] and dump_result["dump_reference_closure_valid"] and dump_result["dump_guard_contracts_passed"])
    verified = bool(
        influence_candidate.candidate_ready
        and boundary.boundary_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )
    return SemanticPressureRuntimeInfluenceWirProjection(
        projection_id=projection_id,
        source_influence_candidate_id=influence_candidate.influence_candidate_id,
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
        dump_verifier_passed=dump_passed,
        influence_candidate_wir_state_verified=verified,
        projection_ready=verified,
    )


def build_semantic_pressure_runtime_influence_view(
    *,
    guard: SemanticPressureRuntimeInfluenceGuard,
    influence_candidate: SemanticPressureRuntimeInfluenceCandidate,
    boundary: SemanticPressureRuntimeInfluenceBoundary,
    projection: SemanticPressureRuntimeInfluenceWirProjection,
    view_id: str = "semantic_pressure_runtime_influence_19_7:view",
    source_semantic_pressure_runtime_read_19_6_ready: bool = True,
) -> SemanticPressureRuntimeInfluenceView:
    ready = all((
        source_semantic_pressure_runtime_read_19_6_ready,
        guard.guard_passed,
        influence_candidate.candidate_ready,
        boundary.boundary_ready,
        projection.projection_ready,
        projection.influence_candidate_wir_state_verified,
        guard.source_runtime_read_record_ready,
        guard.source_pressure_read_within_cap,
        guard.source_runtime_read_only,
        guard.source_semantic_pressure_candidate_read_by_runtime,
        guard.semantic_pressure_read_converted_to_influence_candidate,
        influence_candidate.influence_kind == "semantic_pressure_runtime_influence_candidate",
        influence_candidate.influence_candidate_value == guard.source_read_pressure_value,
        influence_candidate.influence_candidate_within_cap,
        not influence_candidate.runtime_decision_influenced,
        not influence_candidate.runtime_decision_finalized,
        not influence_candidate.runtime_execution_started,
        not influence_candidate.output_created,
        not influence_candidate.semantic_binding_created,
        not influence_candidate.semantic_attractor_created,
        not influence_candidate.stable_semantic_memory_write_performed,
        not influence_candidate.corpus_loaded,
        not influence_candidate.vector_connected,
        not influence_candidate.self_modification_performed,
    ))
    return SemanticPressureRuntimeInfluenceView(
        view_id=view_id,
        source_influence_candidate_id=influence_candidate.influence_candidate_id,
        source_guard_id=guard.guard_id,
        source_projection_id=projection.projection_id,
        semantic_pressure_runtime_influence_ready=ready,
        source_semantic_pressure_runtime_read_19_6_ready=source_semantic_pressure_runtime_read_19_6_ready,
        source_runtime_read_record_ready=guard.source_runtime_read_record_ready,
        source_pressure_candidate_value=guard.source_pressure_candidate_value,
        source_read_pressure_value=guard.source_read_pressure_value,
        source_pressure_read_within_cap=guard.source_pressure_read_within_cap,
        source_runtime_read_only=guard.source_runtime_read_only,
        source_semantic_pressure_candidate_read_by_runtime=guard.source_semantic_pressure_candidate_read_by_runtime,
        runtime_influence_candidate_created=guard.runtime_influence_candidate_created,
        semantic_pressure_read_converted_to_influence_candidate=guard.semantic_pressure_read_converted_to_influence_candidate,
        influence_kind=influence_candidate.influence_kind,
        influence_candidate_source_is_runtime_read=influence_candidate.influence_candidate_source_is_runtime_read,
        influence_candidate_value=influence_candidate.influence_candidate_value,
        influence_candidate_cap=influence_candidate.influence_candidate_cap,
        influence_candidate_within_cap=influence_candidate.influence_candidate_within_cap,
        future_runtime_decision_merge_boundary_defined=influence_candidate.future_runtime_decision_merge_boundary_defined,
        payload_ref_only=influence_candidate.payload_ref_only,
        append_only=influence_candidate.append_only,
        runtime_read_record_not_mutated=influence_candidate.runtime_read_record_not_mutated,
        pressure_candidate_not_mutated=influence_candidate.pressure_candidate_not_mutated,
        store_not_mutated=influence_candidate.store_not_mutated,
        index_not_mutated=influence_candidate.index_not_mutated,
        recall_candidate_not_mutated=influence_candidate.recall_candidate_not_mutated,
        influence_candidate_wir_projected=bool(projection.projection_id),
        influence_candidate_wir_projection_verified=projection.influence_candidate_wir_state_verified,
        runtime_decision_influenced=influence_candidate.runtime_decision_influenced,
        runtime_decision_finalized=influence_candidate.runtime_decision_finalized,
        runtime_execution_started=influence_candidate.runtime_execution_started,
        output_created=influence_candidate.output_created,
        semantic_binding_created=influence_candidate.semantic_binding_created,
        semantic_attractor_created=influence_candidate.semantic_attractor_created,
        stable_semantic_memory_write_performed=influence_candidate.stable_semantic_memory_write_performed,
        corpus_loaded=influence_candidate.corpus_loaded,
        vector_connected=influence_candidate.vector_connected,
        self_modification_performed=influence_candidate.self_modification_performed,
        view_ready=ready,
    )
