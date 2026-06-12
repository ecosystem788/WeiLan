"""Semantic candidate recall probe for 19.4.

19.4 verifies that a strengthened semantic candidate can be found again through
a payload-ref-only recall probe. It does not return pressure to runtime, mutate
store/index/strengthening records, create stable semantic memory, execute, or
output.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.memory.semantic_candidate_store import (
    SemanticCandidateIndex,
    SemanticCandidateIndexEntry,
    SemanticCandidateStore,
)
from weilan.memory.semantic_candidate_strengthening import (
    SEMANTIC_CANDIDATE_STRENGTHENING_19_3_VERSION,
    SemanticCandidateStrengtheningRecord,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

SEMANTIC_CANDIDATE_RECALL_PROBE_19_4_VERSION = "SEMANTIC-CANDIDATE-RECALL-PROBE-19.4"
SEMANTIC_CANDIDATE_RECALL_PROBE_19_4_SOURCE_VERSION = SEMANTIC_CANDIDATE_STRENGTHENING_19_3_VERSION
SEMANTIC_CANDIDATE_RECALL_PROBE_OPERATOR_KIND = "semantic_candidate_recall_probe_operator"
SEMANTIC_CANDIDATE_RECALL_PROBE_EFFECT = "semantic_candidate_recall_probe_only"


@dataclass(frozen=True)
class SemanticCandidateRecallQuery:
    """Payload-ref-only recall query for strengthened semantic candidates."""

    query_id: str
    source_store_id: str
    source_index_id: str
    source_strengthening_record_id: str
    query_key_kind: str
    query_key: str
    query_key_present: bool
    recall_probe_only: bool
    payload_ref_only: bool
    query_ready: bool


@dataclass(frozen=True)
class SemanticCandidateRecallGuard:
    """Guard for recall probe without runtime pressure."""

    guard_id: str
    source_store_ready: bool
    source_index_ready: bool
    source_strengthening_record_ready: bool
    recall_query_created: bool
    recall_query_key_kind: str
    recall_query_key_present: bool
    recall_probe_only: bool
    recall_reads_index: bool
    recall_reads_store_refs: bool
    recall_reads_strengthening_overlay: bool
    payload_ref_only: bool
    index_not_mutated: bool
    store_not_mutated: bool
    strengthening_record_not_mutated: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    runtime_pressure_created: bool
    runtime_decision_influenced: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    guard_passed: bool


@dataclass(frozen=True)
class SemanticCandidateRecallCandidate:
    """Recalled strengthened semantic candidate, not runtime pressure."""

    recall_candidate_id: str
    source_query_id: str
    source_index_id: str
    source_store_id: str
    source_strengthening_record_id: str
    matched_evidence_signature_key: str
    matched_record_ids: Tuple[str, ...]
    matched_store_entry_ids: Tuple[str, ...]
    matched_index_entry_ids: Tuple[str, ...]
    matched_strengthening_record_id: str
    recall_match_count: int
    recalled_candidate_pressure: float
    strengthened_candidate_readable_by_recall: bool
    recall_probe_only: bool
    payload_ref_only: bool
    index_not_mutated: bool
    store_not_mutated: bool
    strengthening_record_not_mutated: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    runtime_pressure_created: bool
    runtime_decision_influenced: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    candidate_ready: bool


@dataclass(frozen=True)
class SemanticCandidateRecallProbeRecord:
    """Append-only probe record for a recall candidate."""

    probe_record_id: str
    source_query_id: str
    source_recall_candidate_id: str
    source_strengthening_record_id: str
    recall_probe_only: bool
    payload_ref_only: bool
    append_only: bool
    probe_record_ready: bool


@dataclass(frozen=True)
class SemanticCandidateRecallWirProjection:
    """Minimal WIR projection for 19.4 recall probe."""

    projection_id: str
    source_probe_record_id: str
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
    recall_wir_state_verified: bool
    projection_ready: bool


@dataclass(frozen=True)
class SemanticCandidateRecallView:
    """Receipt-facing view for 19.4."""

    view_id: str
    source_probe_record_id: str
    source_guard_id: str
    source_projection_id: str
    semantic_candidate_recall_probe_ready: bool
    source_semantic_candidate_strengthening_19_3_ready: bool
    source_store_ready: bool
    source_index_ready: bool
    source_strengthening_record_ready: bool
    recall_query_created: bool
    recall_query_key_kind: str
    recall_query_key_present: bool
    recall_guard_checked: bool
    recall_probe_only: bool
    recall_reads_index: bool
    recall_reads_store_refs: bool
    recall_reads_strengthening_overlay: bool
    recall_candidate_created: bool
    matched_evidence_signature_key_present: bool
    matched_record_count: int
    matched_store_entry_count: int
    matched_index_entry_count: int
    matched_strengthening_record_present: bool
    recalled_candidate_pressure: float
    strengthened_candidate_readable_by_recall: bool
    payload_ref_only: bool
    index_not_mutated: bool
    store_not_mutated: bool
    strengthening_record_not_mutated: bool
    recall_wir_projected: bool
    recall_wir_projection_verified: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    runtime_pressure_created: bool
    runtime_decision_influenced: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    view_ready: bool


def build_semantic_candidate_recall_query(
    *,
    store: SemanticCandidateStore,
    index: SemanticCandidateIndex,
    strengthening_record: SemanticCandidateStrengtheningRecord,
    query_id: str = "semantic_candidate_recall_probe_19_4:query",
) -> SemanticCandidateRecallQuery:
    """Build a recall query from the 19.3 target evidence signature."""

    query_key_kind = "evidence_signature"
    query_key = strengthening_record.target_evidence_signature_key
    query_key_present = bool(query_key)
    recall_probe_only = True
    payload_ref_only = True
    query_ready = bool(
        store.store_ready
        and index.index_ready
        and strengthening_record.record_ready
        and query_key_present
        and query_key in index.by_evidence_signature
        and recall_probe_only
        and payload_ref_only
    )
    return SemanticCandidateRecallQuery(
        query_id=query_id,
        source_store_id=store.store_id,
        source_index_id=index.index_id,
        source_strengthening_record_id=strengthening_record.strengthening_record_id,
        query_key_kind=query_key_kind,
        query_key=query_key,
        query_key_present=query_key_present,
        recall_probe_only=recall_probe_only,
        payload_ref_only=payload_ref_only,
        query_ready=query_ready,
    )


def build_semantic_candidate_recall_guard(
    *,
    store: SemanticCandidateStore,
    index: SemanticCandidateIndex,
    strengthening_record: SemanticCandidateStrengtheningRecord,
    query: SemanticCandidateRecallQuery,
    guard_id: str = "semantic_candidate_recall_probe_19_4:guard",
) -> SemanticCandidateRecallGuard:
    """Guard recall probe and keep runtime pressure closed."""

    recall_reads_index = True
    recall_reads_store_refs = True
    recall_reads_strengthening_overlay = True
    index_not_mutated = True
    store_not_mutated = True
    strengthening_record_not_mutated = True
    semantic_binding_created = False
    semantic_attractor_created = False
    stable_semantic_memory_write_performed = False
    runtime_pressure_created = False
    runtime_decision_influenced = False
    runtime_execution_started = False
    output_created = False
    corpus_loaded = False
    vector_connected = False
    self_modification_performed = False
    guard_passed = all((
        store.store_ready,
        index.index_ready,
        strengthening_record.record_ready,
        query.query_ready,
        query.query_key_kind == "evidence_signature",
        query.query_key_present,
        query.recall_probe_only,
        query.payload_ref_only,
        recall_reads_index,
        recall_reads_store_refs,
        recall_reads_strengthening_overlay,
        index_not_mutated,
        store_not_mutated,
        strengthening_record_not_mutated,
        not semantic_binding_created,
        not semantic_attractor_created,
        not stable_semantic_memory_write_performed,
        not runtime_pressure_created,
        not runtime_decision_influenced,
        not runtime_execution_started,
        not output_created,
        not corpus_loaded,
        not vector_connected,
        not self_modification_performed,
    ))
    return SemanticCandidateRecallGuard(
        guard_id=guard_id,
        source_store_ready=store.store_ready,
        source_index_ready=index.index_ready,
        source_strengthening_record_ready=strengthening_record.record_ready,
        recall_query_created=query.query_ready,
        recall_query_key_kind=query.query_key_kind,
        recall_query_key_present=query.query_key_present,
        recall_probe_only=query.recall_probe_only,
        recall_reads_index=recall_reads_index,
        recall_reads_store_refs=recall_reads_store_refs,
        recall_reads_strengthening_overlay=recall_reads_strengthening_overlay,
        payload_ref_only=query.payload_ref_only,
        index_not_mutated=index_not_mutated,
        store_not_mutated=store_not_mutated,
        strengthening_record_not_mutated=strengthening_record_not_mutated,
        semantic_binding_created=semantic_binding_created,
        semantic_attractor_created=semantic_attractor_created,
        stable_semantic_memory_write_performed=stable_semantic_memory_write_performed,
        runtime_pressure_created=runtime_pressure_created,
        runtime_decision_influenced=runtime_decision_influenced,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        self_modification_performed=self_modification_performed,
        guard_passed=guard_passed,
    )


def build_semantic_candidate_recall_candidate(
    *,
    store: SemanticCandidateStore,
    index: SemanticCandidateIndex,
    strengthening_record: SemanticCandidateStrengtheningRecord,
    query: SemanticCandidateRecallQuery,
    guard: SemanticCandidateRecallGuard,
    recall_candidate_id: str = "semantic_candidate_recall_probe_19_4:candidate",
) -> SemanticCandidateRecallCandidate:
    """Create a recall candidate by evidence signature key."""

    index_entries_by_id = {entry.index_entry_id: entry for entry in index.entries}
    matched_index_entry_ids = tuple(index.by_evidence_signature.get(query.query_key, tuple()))
    matched_entries: Tuple[SemanticCandidateIndexEntry, ...] = tuple(
        index_entries_by_id[index_entry_id]
        for index_entry_id in matched_index_entry_ids
        if index_entry_id in index_entries_by_id
    )
    matched_record_ids = tuple(entry.source_record_id for entry in matched_entries)
    matched_store_entry_ids = tuple(entry.source_store_entry_id for entry in matched_entries)
    matched_strengthening_record_id = strengthening_record.strengthening_record_id
    recall_match_count = len(matched_index_entry_ids)
    recalled_candidate_pressure = strengthening_record.candidate_pressure_after_strengthening
    strengthened_candidate_readable_by_recall = bool(
        guard.guard_passed
        and matched_strengthening_record_id
        and recall_match_count == strengthening_record.repeated_trace_count
        and recall_match_count == len(matched_record_ids)
        and recall_match_count == len(matched_store_entry_ids)
        and recall_match_count >= strengthening_record.min_repeated_trace_required
        and recalled_candidate_pressure == strengthening_record.candidate_pressure_after_strengthening
    )
    candidate_ready = bool(
        strengthened_candidate_readable_by_recall
        and query.query_key == strengthening_record.target_evidence_signature_key
        and guard.recall_probe_only
        and guard.payload_ref_only
    )
    return SemanticCandidateRecallCandidate(
        recall_candidate_id=recall_candidate_id,
        source_query_id=query.query_id,
        source_index_id=index.index_id,
        source_store_id=store.store_id,
        source_strengthening_record_id=strengthening_record.strengthening_record_id,
        matched_evidence_signature_key=query.query_key,
        matched_record_ids=matched_record_ids,
        matched_store_entry_ids=matched_store_entry_ids,
        matched_index_entry_ids=matched_index_entry_ids,
        matched_strengthening_record_id=matched_strengthening_record_id,
        recall_match_count=recall_match_count,
        recalled_candidate_pressure=recalled_candidate_pressure,
        strengthened_candidate_readable_by_recall=strengthened_candidate_readable_by_recall,
        recall_probe_only=guard.recall_probe_only,
        payload_ref_only=guard.payload_ref_only,
        index_not_mutated=guard.index_not_mutated,
        store_not_mutated=guard.store_not_mutated,
        strengthening_record_not_mutated=guard.strengthening_record_not_mutated,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        stable_semantic_memory_write_performed=guard.stable_semantic_memory_write_performed,
        runtime_pressure_created=guard.runtime_pressure_created,
        runtime_decision_influenced=guard.runtime_decision_influenced,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        corpus_loaded=guard.corpus_loaded,
        vector_connected=guard.vector_connected,
        self_modification_performed=guard.self_modification_performed,
        candidate_ready=candidate_ready,
    )


def build_semantic_candidate_recall_probe_record(
    *,
    query: SemanticCandidateRecallQuery,
    candidate: SemanticCandidateRecallCandidate,
    probe_record_id: str = "semantic_candidate_recall_probe_19_4:probe_record",
) -> SemanticCandidateRecallProbeRecord:
    """Create an append-only recall probe record."""

    append_only = True
    probe_record_ready = bool(
        query.query_ready
        and candidate.candidate_ready
        and candidate.recall_probe_only
        and candidate.payload_ref_only
        and append_only
    )
    return SemanticCandidateRecallProbeRecord(
        probe_record_id=probe_record_id,
        source_query_id=query.query_id,
        source_recall_candidate_id=candidate.recall_candidate_id,
        source_strengthening_record_id=candidate.source_strengthening_record_id,
        recall_probe_only=candidate.recall_probe_only,
        payload_ref_only=candidate.payload_ref_only,
        append_only=append_only,
        probe_record_ready=probe_record_ready,
    )


def project_semantic_candidate_recall_to_wir(
    *,
    probe_record: SemanticCandidateRecallProbeRecord,
    query: SemanticCandidateRecallQuery,
    candidate: SemanticCandidateRecallCandidate,
    projection_id: str = "semantic_candidate_recall_probe_19_4:wir_projection",
    operator_id: str = "semantic_candidate_recall_probe_19_4:operator:probe_recall",
    event_id: str = "semantic_candidate_recall_probe_19_4:event:recall_candidate_created",
    wir_guard_id: str = "semantic_candidate_recall_probe_19_4:guard:probe_only_no_runtime_pressure",
) -> SemanticCandidateRecallWirProjection:
    """Project recall probe to WIR and verify the local WIR state."""

    probe_record_object_id = "semantic_candidate_recall_probe_19_4:object:probe_record"
    query_ref_object_id = "semantic_candidate_recall_probe_19_4:object:query_ref"
    index_ref_object_id = "semantic_candidate_recall_probe_19_4:object:index_ref"
    store_ref_object_id = "semantic_candidate_recall_probe_19_4:object:store_ref"
    strengthening_ref_object_id = "semantic_candidate_recall_probe_19_4:object:strengthening_ref"
    future_runtime_pressure_boundary_object_id = "semantic_candidate_recall_probe_19_4:object:future_runtime_pressure_boundary"
    state = WirState(
        objects={
            probe_record_object_id: WirObject(
                object_id=probe_record_object_id,
                object_type="SemanticCandidateRecallProbeRecord",
                identity=(probe_record.probe_record_id,),
                source=probe_record.source_query_id,
                signature=("recall_probe_only", "append_only", str(candidate.recalled_candidate_pressure)),
            ),
            query_ref_object_id: WirObject(
                object_id=query_ref_object_id,
                object_type="SemanticCandidateRecallQueryRef",
                identity=(query.query_id, query.query_key_kind),
                source=query.source_strengthening_record_id,
                signature=(query.query_key,),
            ),
            index_ref_object_id: WirObject(
                object_id=index_ref_object_id,
                object_type="SemanticCandidateIndexRef",
                identity=(candidate.source_index_id,),
                source=query.query_id,
                signature=("index_ref_read_only",),
            ),
            store_ref_object_id: WirObject(
                object_id=store_ref_object_id,
                object_type="SemanticCandidateStoreRef",
                identity=(candidate.source_store_id,),
                source=query.query_id,
                signature=("store_ref_read_only",),
            ),
            strengthening_ref_object_id: WirObject(
                object_id=strengthening_ref_object_id,
                object_type="SemanticCandidateStrengtheningRef",
                identity=(candidate.matched_strengthening_record_id,),
                source=query.query_id,
                signature=("strengthening_overlay_read_only", str(candidate.recalled_candidate_pressure)),
            ),
            future_runtime_pressure_boundary_object_id: WirObject(
                object_id=future_runtime_pressure_boundary_object_id,
                object_type="FutureRuntimePressureBoundary",
                identity=(probe_record.probe_record_id, "runtime_pressure_not_created"),
                source=probe_record.probe_record_id,
                signature=("future_runtime_pressure_boundary_only",),
            ),
        },
        relations={
            "semantic_candidate_recall_probe_19_4:relation:requires_query": WirRelation(
                relation_id="semantic_candidate_recall_probe_19_4:relation:requires_query",
                relation_type="recall_probe_requires_query",
                source_object_id=probe_record_object_id,
                target_object_id=query_ref_object_id,
                strength=1.0,
                evidence=(query.query_id, query.query_key_kind),
            ),
            "semantic_candidate_recall_probe_19_4:relation:reads_index_ref": WirRelation(
                relation_id="semantic_candidate_recall_probe_19_4:relation:reads_index_ref",
                relation_type="recall_probe_reads_index_ref",
                source_object_id=probe_record_object_id,
                target_object_id=index_ref_object_id,
                strength=1.0,
                evidence=("index_not_mutated", str(candidate.index_not_mutated)),
            ),
            "semantic_candidate_recall_probe_19_4:relation:reads_store_ref": WirRelation(
                relation_id="semantic_candidate_recall_probe_19_4:relation:reads_store_ref",
                relation_type="recall_probe_reads_store_ref",
                source_object_id=probe_record_object_id,
                target_object_id=store_ref_object_id,
                strength=1.0,
                evidence=("store_not_mutated", str(candidate.store_not_mutated)),
            ),
            "semantic_candidate_recall_probe_19_4:relation:reads_strengthening_ref": WirRelation(
                relation_id="semantic_candidate_recall_probe_19_4:relation:reads_strengthening_ref",
                relation_type="recall_probe_reads_strengthening_ref",
                source_object_id=probe_record_object_id,
                target_object_id=strengthening_ref_object_id,
                strength=1.0,
                evidence=(candidate.matched_strengthening_record_id,),
            ),
            "semantic_candidate_recall_probe_19_4:relation:targets_future_runtime_pressure_boundary": WirRelation(
                relation_id="semantic_candidate_recall_probe_19_4:relation:targets_future_runtime_pressure_boundary",
                relation_type="recall_probe_targets_future_runtime_pressure_boundary",
                source_object_id=probe_record_object_id,
                target_object_id=future_runtime_pressure_boundary_object_id,
                strength=1.0,
                evidence=("runtime_pressure_not_created_in_19_4",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="semantic_candidate_recall_candidate_created",
                source_operator=operator_id,
                input_refs=(query_ref_object_id, index_ref_object_id, store_ref_object_id, strengthening_ref_object_id),
                output_refs=(probe_record_object_id, future_runtime_pressure_boundary_object_id),
                step_index=19,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=SEMANTIC_CANDIDATE_RECALL_PROBE_OPERATOR_KIND,
                input_object_types=(
                    "SemanticCandidateRecallQueryRef",
                    "SemanticCandidateIndexRef",
                    "SemanticCandidateStoreRef",
                    "SemanticCandidateStrengtheningRef",
                ),
                output_object_types=("SemanticCandidateRecallProbeRecord", "FutureRuntimePressureBoundary"),
                guard_refs=(wir_guard_id,),
                effect_type=SEMANTIC_CANDIDATE_RECALL_PROBE_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="semantic_candidate_recall_probe_only_no_runtime_pressure",
                expected="probe strengthened semantic candidate through index/store refs without creating runtime pressure, stable semantics, execution, or output",
                passed=probe_record.probe_record_ready,
            ),
        },
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=SEMANTIC_CANDIDATE_RECALL_PROBE_19_4_VERSION)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 6
    expected_relation_count = 5
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    recall_wir_state_verified = bool(
        probe_record.probe_record_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )
    return SemanticCandidateRecallWirProjection(
        projection_id=projection_id,
        source_probe_record_id=probe_record.probe_record_id,
        wir_state=state,
        wir_operator_id=operator_id if recall_wir_state_verified else "",
        wir_event_id=event_id if recall_wir_state_verified else "",
        wir_guard_id=wir_guard_id if recall_wir_state_verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        recall_wir_state_verified=recall_wir_state_verified,
        projection_ready=recall_wir_state_verified,
    )


def build_semantic_candidate_recall_view(
    *,
    query: SemanticCandidateRecallQuery,
    guard: SemanticCandidateRecallGuard,
    candidate: SemanticCandidateRecallCandidate,
    probe_record: SemanticCandidateRecallProbeRecord,
    projection: SemanticCandidateRecallWirProjection,
    view_id: str = "semantic_candidate_recall_probe_19_4:view",
    source_semantic_candidate_strengthening_19_3_ready: bool = True,
) -> SemanticCandidateRecallView:
    """Build receipt-facing view."""

    recall_candidate_created = bool(candidate.candidate_ready and probe_record.probe_record_ready)
    matched_evidence_signature_key_present = bool(candidate.matched_evidence_signature_key)
    matched_strengthening_record_present = bool(candidate.matched_strengthening_record_id)
    ready = bool(
        source_semantic_candidate_strengthening_19_3_ready
        and guard.guard_passed
        and recall_candidate_created
        and projection.projection_ready
        and projection.recall_wir_state_verified
        and guard.source_store_ready
        and guard.source_index_ready
        and guard.source_strengthening_record_ready
        and query.query_ready
        and query.query_key_kind == "evidence_signature"
        and query.query_key_present
        and guard.recall_probe_only
        and guard.recall_reads_index
        and guard.recall_reads_store_refs
        and guard.recall_reads_strengthening_overlay
        and matched_evidence_signature_key_present
        and candidate.recall_match_count >= 2
        and len(candidate.matched_record_ids) == candidate.recall_match_count
        and len(candidate.matched_store_entry_ids) == candidate.recall_match_count
        and len(candidate.matched_index_entry_ids) == candidate.recall_match_count
        and matched_strengthening_record_present
        and candidate.strengthened_candidate_readable_by_recall
        and candidate.payload_ref_only
        and candidate.index_not_mutated
        and candidate.store_not_mutated
        and candidate.strengthening_record_not_mutated
        and not candidate.semantic_binding_created
        and not candidate.semantic_attractor_created
        and not candidate.stable_semantic_memory_write_performed
        and not candidate.runtime_pressure_created
        and not candidate.runtime_decision_influenced
        and not candidate.runtime_execution_started
        and not candidate.output_created
        and not candidate.corpus_loaded
        and not candidate.vector_connected
        and not candidate.self_modification_performed
    )
    return SemanticCandidateRecallView(
        view_id=view_id,
        source_probe_record_id=probe_record.probe_record_id,
        source_guard_id=guard.guard_id,
        source_projection_id=projection.projection_id,
        semantic_candidate_recall_probe_ready=ready,
        source_semantic_candidate_strengthening_19_3_ready=source_semantic_candidate_strengthening_19_3_ready,
        source_store_ready=guard.source_store_ready,
        source_index_ready=guard.source_index_ready,
        source_strengthening_record_ready=guard.source_strengthening_record_ready,
        recall_query_created=query.query_ready,
        recall_query_key_kind=query.query_key_kind,
        recall_query_key_present=query.query_key_present,
        recall_guard_checked=guard.guard_passed,
        recall_probe_only=guard.recall_probe_only,
        recall_reads_index=guard.recall_reads_index,
        recall_reads_store_refs=guard.recall_reads_store_refs,
        recall_reads_strengthening_overlay=guard.recall_reads_strengthening_overlay,
        recall_candidate_created=recall_candidate_created,
        matched_evidence_signature_key_present=matched_evidence_signature_key_present,
        matched_record_count=len(candidate.matched_record_ids),
        matched_store_entry_count=len(candidate.matched_store_entry_ids),
        matched_index_entry_count=len(candidate.matched_index_entry_ids),
        matched_strengthening_record_present=matched_strengthening_record_present,
        recalled_candidate_pressure=candidate.recalled_candidate_pressure,
        strengthened_candidate_readable_by_recall=candidate.strengthened_candidate_readable_by_recall,
        payload_ref_only=candidate.payload_ref_only,
        index_not_mutated=candidate.index_not_mutated,
        store_not_mutated=candidate.store_not_mutated,
        strengthening_record_not_mutated=candidate.strengthening_record_not_mutated,
        recall_wir_projected=bool(projection.projection_id),
        recall_wir_projection_verified=projection.recall_wir_state_verified,
        semantic_binding_created=candidate.semantic_binding_created,
        semantic_attractor_created=candidate.semantic_attractor_created,
        stable_semantic_memory_write_performed=candidate.stable_semantic_memory_write_performed,
        runtime_pressure_created=candidate.runtime_pressure_created,
        runtime_decision_influenced=candidate.runtime_decision_influenced,
        runtime_execution_started=candidate.runtime_execution_started,
        output_created=candidate.output_created,
        corpus_loaded=candidate.corpus_loaded,
        vector_connected=candidate.vector_connected,
        self_modification_performed=candidate.self_modification_performed,
        view_ready=ready,
    )


__all__ = [
    "SEMANTIC_CANDIDATE_RECALL_PROBE_19_4_SOURCE_VERSION",
    "SEMANTIC_CANDIDATE_RECALL_PROBE_19_4_VERSION",
    "SEMANTIC_CANDIDATE_RECALL_PROBE_EFFECT",
    "SEMANTIC_CANDIDATE_RECALL_PROBE_OPERATOR_KIND",
    "SemanticCandidateRecallCandidate",
    "SemanticCandidateRecallGuard",
    "SemanticCandidateRecallProbeRecord",
    "SemanticCandidateRecallQuery",
    "SemanticCandidateRecallView",
    "SemanticCandidateRecallWirProjection",
    "build_semantic_candidate_recall_candidate",
    "build_semantic_candidate_recall_guard",
    "build_semantic_candidate_recall_probe_record",
    "build_semantic_candidate_recall_query",
    "build_semantic_candidate_recall_view",
    "project_semantic_candidate_recall_to_wir",
]
