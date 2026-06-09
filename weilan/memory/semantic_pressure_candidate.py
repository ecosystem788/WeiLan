"""Semantic pressure candidate for 19.5.

19.5 converts a recalled strengthened semantic candidate into an append-only
semantic pressure candidate. It deliberately stops before runtime pressure
return, runtime decision influence, execution, output, stable semantic memory,
semantic binding, or attractor formation.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.memory.semantic_candidate_recall import (
    SEMANTIC_CANDIDATE_RECALL_PROBE_19_4_VERSION,
    SemanticCandidateRecallCandidate,
    SemanticCandidateRecallProbeRecord,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

SEMANTIC_PRESSURE_CANDIDATE_19_5_VERSION = "SEMANTIC-PRESSURE-CANDIDATE-19.5"
SEMANTIC_PRESSURE_CANDIDATE_19_5_SOURCE_VERSION = SEMANTIC_CANDIDATE_RECALL_PROBE_19_4_VERSION
SEMANTIC_PRESSURE_CANDIDATE_OPERATOR_KIND = "semantic_pressure_candidate_operator"
SEMANTIC_PRESSURE_CANDIDATE_EFFECT = "semantic_pressure_candidate_only"


@dataclass(frozen=True)
class SemanticPressureCandidateGuard:
    guard_id: str
    source_recall_candidate_created: bool
    source_probe_record_ready: bool
    strengthened_candidate_readable_by_recall: bool
    source_recalled_candidate_pressure: float
    pressure_candidate_source_is_recall: bool
    pressure_candidate_cap: float
    pressure_candidate_within_cap: bool
    future_runtime_read_boundary_defined: bool
    payload_ref_only: bool
    append_only: bool
    store_not_mutated: bool
    index_not_mutated: bool
    recall_candidate_not_mutated: bool
    runtime_pressure_returned: bool
    runtime_decision_influenced: bool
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
class SemanticPressureCandidate:
    pressure_candidate_id: str
    source_recall_candidate_id: str
    source_probe_record_id: str
    source_strengthening_record_id: str
    source_evidence_signature_key: str
    source_record_ids: Tuple[str, ...]
    pressure_kind: str
    base_recalled_candidate_pressure: float
    pressure_candidate_value: float
    pressure_candidate_cap: float
    pressure_candidate_within_cap: bool
    pressure_candidate_source_is_recall: bool
    future_runtime_read_boundary_defined: bool
    payload_ref_only: bool
    append_only: bool
    store_not_mutated: bool
    index_not_mutated: bool
    recall_candidate_not_mutated: bool
    runtime_pressure_returned: bool
    runtime_decision_influenced: bool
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
class SemanticPressureCandidateBoundary:
    boundary_id: str
    source_pressure_candidate_id: str
    future_runtime_read_boundary_defined: bool
    runtime_read_started: bool
    boundary_ready: bool


@dataclass(frozen=True)
class SemanticPressureCandidateWirProjection:
    projection_id: str
    source_pressure_candidate_id: str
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
    pressure_candidate_wir_state_verified: bool
    projection_ready: bool


@dataclass(frozen=True)
class SemanticPressureCandidateView:
    view_id: str
    source_pressure_candidate_id: str
    source_guard_id: str
    source_projection_id: str
    semantic_pressure_candidate_ready: bool
    source_semantic_candidate_recall_probe_19_4_ready: bool
    source_recall_candidate_created: bool
    source_probe_record_ready: bool
    strengthened_candidate_readable_by_recall: bool
    source_recalled_candidate_pressure: float
    semantic_pressure_candidate_created: bool
    pressure_kind: str
    pressure_candidate_source_is_recall: bool
    pressure_candidate_value: float
    pressure_candidate_cap: float
    pressure_candidate_within_cap: bool
    future_runtime_read_boundary_defined: bool
    payload_ref_only: bool
    append_only: bool
    store_not_mutated: bool
    index_not_mutated: bool
    recall_candidate_not_mutated: bool
    pressure_candidate_wir_projected: bool
    pressure_candidate_wir_projection_verified: bool
    runtime_pressure_returned: bool
    runtime_decision_influenced: bool
    runtime_execution_started: bool
    output_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    view_ready: bool


def build_semantic_pressure_candidate_guard(
    *,
    recall_candidate: SemanticCandidateRecallCandidate,
    probe_record: SemanticCandidateRecallProbeRecord,
    guard_id: str = "semantic_pressure_candidate_19_5:guard",
    pressure_candidate_cap: float = 1.5,
) -> SemanticPressureCandidateGuard:
    pressure_candidate_source_is_recall = True
    pressure_candidate_within_cap = recall_candidate.recalled_candidate_pressure <= pressure_candidate_cap
    future_runtime_read_boundary_defined = True
    payload_ref_only = recall_candidate.payload_ref_only and probe_record.payload_ref_only
    append_only = True
    store_not_mutated = recall_candidate.store_not_mutated
    index_not_mutated = recall_candidate.index_not_mutated
    recall_candidate_not_mutated = True
    runtime_pressure_returned = False
    runtime_decision_influenced = False
    runtime_execution_started = False
    output_created = False
    semantic_binding_created = False
    semantic_attractor_created = False
    stable_semantic_memory_write_performed = False
    corpus_loaded = False
    vector_connected = False
    self_modification_performed = False
    guard_passed = all((
        recall_candidate.candidate_ready,
        probe_record.probe_record_ready,
        recall_candidate.strengthened_candidate_readable_by_recall,
        recall_candidate.recalled_candidate_pressure > 1.0,
        pressure_candidate_source_is_recall,
        pressure_candidate_within_cap,
        future_runtime_read_boundary_defined,
        payload_ref_only,
        append_only,
        store_not_mutated,
        index_not_mutated,
        recall_candidate_not_mutated,
        not runtime_pressure_returned,
        not runtime_decision_influenced,
        not runtime_execution_started,
        not output_created,
        not semantic_binding_created,
        not semantic_attractor_created,
        not stable_semantic_memory_write_performed,
        not corpus_loaded,
        not vector_connected,
        not self_modification_performed,
    ))
    return SemanticPressureCandidateGuard(
        guard_id=guard_id,
        source_recall_candidate_created=recall_candidate.candidate_ready,
        source_probe_record_ready=probe_record.probe_record_ready,
        strengthened_candidate_readable_by_recall=recall_candidate.strengthened_candidate_readable_by_recall,
        source_recalled_candidate_pressure=recall_candidate.recalled_candidate_pressure,
        pressure_candidate_source_is_recall=pressure_candidate_source_is_recall,
        pressure_candidate_cap=pressure_candidate_cap,
        pressure_candidate_within_cap=pressure_candidate_within_cap,
        future_runtime_read_boundary_defined=future_runtime_read_boundary_defined,
        payload_ref_only=payload_ref_only,
        append_only=append_only,
        store_not_mutated=store_not_mutated,
        index_not_mutated=index_not_mutated,
        recall_candidate_not_mutated=recall_candidate_not_mutated,
        runtime_pressure_returned=runtime_pressure_returned,
        runtime_decision_influenced=runtime_decision_influenced,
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


def build_semantic_pressure_candidate(
    *,
    recall_candidate: SemanticCandidateRecallCandidate,
    probe_record: SemanticCandidateRecallProbeRecord,
    guard: SemanticPressureCandidateGuard,
    pressure_candidate_id: str = "semantic_pressure_candidate_19_5:candidate",
) -> SemanticPressureCandidate:
    pressure_kind = "recalled_semantic_candidate_pressure"
    pressure_candidate_value = recall_candidate.recalled_candidate_pressure
    candidate_ready = all((
        guard.guard_passed,
        pressure_candidate_value == guard.source_recalled_candidate_pressure,
        guard.pressure_candidate_within_cap,
        guard.pressure_candidate_source_is_recall,
    ))
    return SemanticPressureCandidate(
        pressure_candidate_id=pressure_candidate_id,
        source_recall_candidate_id=recall_candidate.recall_candidate_id,
        source_probe_record_id=probe_record.probe_record_id,
        source_strengthening_record_id=recall_candidate.source_strengthening_record_id,
        source_evidence_signature_key=recall_candidate.matched_evidence_signature_key,
        source_record_ids=recall_candidate.matched_record_ids,
        pressure_kind=pressure_kind,
        base_recalled_candidate_pressure=recall_candidate.recalled_candidate_pressure,
        pressure_candidate_value=pressure_candidate_value,
        pressure_candidate_cap=guard.pressure_candidate_cap,
        pressure_candidate_within_cap=guard.pressure_candidate_within_cap,
        pressure_candidate_source_is_recall=guard.pressure_candidate_source_is_recall,
        future_runtime_read_boundary_defined=guard.future_runtime_read_boundary_defined,
        payload_ref_only=guard.payload_ref_only,
        append_only=guard.append_only,
        store_not_mutated=guard.store_not_mutated,
        index_not_mutated=guard.index_not_mutated,
        recall_candidate_not_mutated=guard.recall_candidate_not_mutated,
        runtime_pressure_returned=guard.runtime_pressure_returned,
        runtime_decision_influenced=guard.runtime_decision_influenced,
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


def build_semantic_pressure_candidate_boundary(
    *,
    candidate: SemanticPressureCandidate,
    boundary_id: str = "semantic_pressure_candidate_19_5:boundary:future_runtime_read",
) -> SemanticPressureCandidateBoundary:
    runtime_read_started = False
    boundary_ready = bool(
        candidate.candidate_ready
        and candidate.future_runtime_read_boundary_defined
        and not runtime_read_started
    )
    return SemanticPressureCandidateBoundary(
        boundary_id=boundary_id,
        source_pressure_candidate_id=candidate.pressure_candidate_id,
        future_runtime_read_boundary_defined=candidate.future_runtime_read_boundary_defined,
        runtime_read_started=runtime_read_started,
        boundary_ready=boundary_ready,
    )


def project_semantic_pressure_candidate_to_wir(
    *,
    candidate: SemanticPressureCandidate,
    boundary: SemanticPressureCandidateBoundary,
    projection_id: str = "semantic_pressure_candidate_19_5:wir_projection",
    operator_id: str = "semantic_pressure_candidate_19_5:operator:create_pressure_candidate",
    event_id: str = "semantic_pressure_candidate_19_5:event:pressure_candidate_created",
    wir_guard_id: str = "semantic_pressure_candidate_19_5:guard:pressure_candidate_only_no_runtime_return",
) -> SemanticPressureCandidateWirProjection:
    candidate_object_id = "semantic_pressure_candidate_19_5:object:pressure_candidate"
    recall_ref_object_id = "semantic_pressure_candidate_19_5:object:recall_ref"
    strengthening_ref_object_id = "semantic_pressure_candidate_19_5:object:strengthening_ref"
    evidence_signature_ref_object_id = "semantic_pressure_candidate_19_5:object:evidence_signature_ref"
    pressure_cap_ref_object_id = "semantic_pressure_candidate_19_5:object:pressure_cap_ref"
    future_runtime_read_boundary_object_id = "semantic_pressure_candidate_19_5:object:future_runtime_read_boundary"
    state = WirState(
        objects={
            candidate_object_id: WirObject(
                object_id=candidate_object_id,
                object_type="SemanticPressureCandidate",
                identity=(candidate.pressure_candidate_id,),
                source=candidate.source_recall_candidate_id,
                signature=(candidate.pressure_kind, str(candidate.pressure_candidate_value)),
            ),
            recall_ref_object_id: WirObject(
                object_id=recall_ref_object_id,
                object_type="SemanticCandidateRecallRef",
                identity=(candidate.source_recall_candidate_id,),
                source=candidate.pressure_candidate_id,
                signature=("recall_candidate_ref",),
            ),
            strengthening_ref_object_id: WirObject(
                object_id=strengthening_ref_object_id,
                object_type="SemanticCandidateStrengtheningRef",
                identity=(candidate.source_strengthening_record_id,),
                source=candidate.pressure_candidate_id,
                signature=("strengthening_ref",),
            ),
            evidence_signature_ref_object_id: WirObject(
                object_id=evidence_signature_ref_object_id,
                object_type="EvidenceSignatureRef",
                identity=(candidate.source_evidence_signature_key,),
                source=candidate.pressure_candidate_id,
                signature=("evidence_signature_ref",),
            ),
            pressure_cap_ref_object_id: WirObject(
                object_id=pressure_cap_ref_object_id,
                object_type="PressureCapRef",
                identity=(str(candidate.pressure_candidate_cap),),
                source=candidate.pressure_candidate_id,
                signature=("pressure_within_cap", str(candidate.pressure_candidate_within_cap)),
            ),
            future_runtime_read_boundary_object_id: WirObject(
                object_id=future_runtime_read_boundary_object_id,
                object_type="FutureRuntimeReadBoundary",
                identity=(boundary.boundary_id,),
                source=candidate.pressure_candidate_id,
                signature=("runtime_read_not_started",),
            ),
        },
        relations={
            "semantic_pressure_candidate_19_5:relation:requires_recall": WirRelation(
                relation_id="semantic_pressure_candidate_19_5:relation:requires_recall",
                relation_type="pressure_candidate_requires_recall",
                source_object_id=candidate_object_id,
                target_object_id=recall_ref_object_id,
                strength=1.0,
                evidence=(candidate.source_recall_candidate_id,),
            ),
            "semantic_pressure_candidate_19_5:relation:preserves_strengthening_ref": WirRelation(
                relation_id="semantic_pressure_candidate_19_5:relation:preserves_strengthening_ref",
                relation_type="pressure_candidate_preserves_strengthening_ref",
                source_object_id=candidate_object_id,
                target_object_id=strengthening_ref_object_id,
                strength=1.0,
                evidence=(candidate.source_strengthening_record_id,),
            ),
            "semantic_pressure_candidate_19_5:relation:targets_evidence_signature": WirRelation(
                relation_id="semantic_pressure_candidate_19_5:relation:targets_evidence_signature",
                relation_type="pressure_candidate_targets_evidence_signature",
                source_object_id=candidate_object_id,
                target_object_id=evidence_signature_ref_object_id,
                strength=1.0,
                evidence=(candidate.source_evidence_signature_key,),
            ),
            "semantic_pressure_candidate_19_5:relation:respects_pressure_cap": WirRelation(
                relation_id="semantic_pressure_candidate_19_5:relation:respects_pressure_cap",
                relation_type="pressure_candidate_respects_pressure_cap",
                source_object_id=candidate_object_id,
                target_object_id=pressure_cap_ref_object_id,
                strength=1.0,
                evidence=(str(candidate.pressure_candidate_value), str(candidate.pressure_candidate_cap)),
            ),
            "semantic_pressure_candidate_19_5:relation:targets_future_runtime_read_boundary": WirRelation(
                relation_id="semantic_pressure_candidate_19_5:relation:targets_future_runtime_read_boundary",
                relation_type="pressure_candidate_targets_future_runtime_read_boundary",
                source_object_id=candidate_object_id,
                target_object_id=future_runtime_read_boundary_object_id,
                strength=1.0,
                evidence=("runtime_read_not_started_in_19_5",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="semantic_pressure_candidate_created",
                source_operator=operator_id,
                input_refs=(recall_ref_object_id, strengthening_ref_object_id, evidence_signature_ref_object_id),
                output_refs=(candidate_object_id, future_runtime_read_boundary_object_id),
                step_index=19,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=SEMANTIC_PRESSURE_CANDIDATE_OPERATOR_KIND,
                input_object_types=(
                    "SemanticCandidateRecallRef",
                    "SemanticCandidateStrengtheningRef",
                    "EvidenceSignatureRef",
                ),
                output_object_types=("SemanticPressureCandidate", "FutureRuntimeReadBoundary"),
                guard_refs=(wir_guard_id,),
                effect_type=SEMANTIC_PRESSURE_CANDIDATE_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="semantic_pressure_candidate_only_no_runtime_return",
                expected="create append-only recalled semantic pressure candidate without runtime pressure return, decision influence, execution, output, or stable semantics",
                passed=candidate.candidate_ready and boundary.boundary_ready,
            ),
        },
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=SEMANTIC_PRESSURE_CANDIDATE_19_5_VERSION)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 6
    expected_relation_count = 5
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    verified = bool(
        candidate.candidate_ready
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
    return SemanticPressureCandidateWirProjection(
        projection_id=projection_id,
        source_pressure_candidate_id=candidate.pressure_candidate_id,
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
        pressure_candidate_wir_state_verified=verified,
        projection_ready=verified,
    )


def build_semantic_pressure_candidate_view(
    *,
    guard: SemanticPressureCandidateGuard,
    candidate: SemanticPressureCandidate,
    boundary: SemanticPressureCandidateBoundary,
    projection: SemanticPressureCandidateWirProjection,
    view_id: str = "semantic_pressure_candidate_19_5:view",
    source_semantic_candidate_recall_probe_19_4_ready: bool = True,
) -> SemanticPressureCandidateView:
    created = bool(candidate.candidate_ready and boundary.boundary_ready)
    ready = all((
        source_semantic_candidate_recall_probe_19_4_ready,
        guard.guard_passed,
        created,
        projection.projection_ready,
        projection.pressure_candidate_wir_state_verified,
        guard.source_recall_candidate_created,
        guard.source_probe_record_ready,
        guard.strengthened_candidate_readable_by_recall,
        guard.source_recalled_candidate_pressure > 1.0,
        candidate.pressure_kind == "recalled_semantic_candidate_pressure",
        candidate.pressure_candidate_source_is_recall,
        candidate.pressure_candidate_value == guard.source_recalled_candidate_pressure,
        candidate.pressure_candidate_within_cap,
        candidate.future_runtime_read_boundary_defined,
        candidate.payload_ref_only,
        candidate.append_only,
        candidate.store_not_mutated,
        candidate.index_not_mutated,
        candidate.recall_candidate_not_mutated,
        not candidate.runtime_pressure_returned,
        not candidate.runtime_decision_influenced,
        not candidate.runtime_execution_started,
        not candidate.output_created,
        not candidate.semantic_binding_created,
        not candidate.semantic_attractor_created,
        not candidate.stable_semantic_memory_write_performed,
        not candidate.corpus_loaded,
        not candidate.vector_connected,
        not candidate.self_modification_performed,
    ))
    return SemanticPressureCandidateView(
        view_id=view_id,
        source_pressure_candidate_id=candidate.pressure_candidate_id,
        source_guard_id=guard.guard_id,
        source_projection_id=projection.projection_id,
        semantic_pressure_candidate_ready=ready,
        source_semantic_candidate_recall_probe_19_4_ready=source_semantic_candidate_recall_probe_19_4_ready,
        source_recall_candidate_created=guard.source_recall_candidate_created,
        source_probe_record_ready=guard.source_probe_record_ready,
        strengthened_candidate_readable_by_recall=guard.strengthened_candidate_readable_by_recall,
        source_recalled_candidate_pressure=guard.source_recalled_candidate_pressure,
        semantic_pressure_candidate_created=created,
        pressure_kind=candidate.pressure_kind,
        pressure_candidate_source_is_recall=candidate.pressure_candidate_source_is_recall,
        pressure_candidate_value=candidate.pressure_candidate_value,
        pressure_candidate_cap=candidate.pressure_candidate_cap,
        pressure_candidate_within_cap=candidate.pressure_candidate_within_cap,
        future_runtime_read_boundary_defined=candidate.future_runtime_read_boundary_defined,
        payload_ref_only=candidate.payload_ref_only,
        append_only=candidate.append_only,
        store_not_mutated=candidate.store_not_mutated,
        index_not_mutated=candidate.index_not_mutated,
        recall_candidate_not_mutated=candidate.recall_candidate_not_mutated,
        pressure_candidate_wir_projected=bool(projection.projection_id),
        pressure_candidate_wir_projection_verified=projection.pressure_candidate_wir_state_verified,
        runtime_pressure_returned=candidate.runtime_pressure_returned,
        runtime_decision_influenced=candidate.runtime_decision_influenced,
        runtime_execution_started=candidate.runtime_execution_started,
        output_created=candidate.output_created,
        semantic_binding_created=candidate.semantic_binding_created,
        semantic_attractor_created=candidate.semantic_attractor_created,
        stable_semantic_memory_write_performed=candidate.stable_semantic_memory_write_performed,
        corpus_loaded=candidate.corpus_loaded,
        vector_connected=candidate.vector_connected,
        self_modification_performed=candidate.self_modification_performed,
        view_ready=ready,
    )


__all__ = [
    "SEMANTIC_PRESSURE_CANDIDATE_19_5_SOURCE_VERSION",
    "SEMANTIC_PRESSURE_CANDIDATE_19_5_VERSION",
    "SEMANTIC_PRESSURE_CANDIDATE_EFFECT",
    "SEMANTIC_PRESSURE_CANDIDATE_OPERATOR_KIND",
    "SemanticPressureCandidate",
    "SemanticPressureCandidateBoundary",
    "SemanticPressureCandidateGuard",
    "SemanticPressureCandidateView",
    "SemanticPressureCandidateWirProjection",
    "build_semantic_pressure_candidate",
    "build_semantic_pressure_candidate_boundary",
    "build_semantic_pressure_candidate_guard",
    "build_semantic_pressure_candidate_view",
    "project_semantic_pressure_candidate_to_wir",
]
