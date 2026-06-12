"""Semantic candidate repeated trace strengthening for 19.3.

19.3 creates an append-only strengthening record from repeated evidence in the
19.2 semantic candidate store/index. It does not mutate source records, store,
or index, and it stops before stable semantic binding, attractor formation,
recall, runtime execution, or output.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.memory.semantic_candidate_store import (
    SEMANTIC_CANDIDATE_STORE_INDEX_19_2_VERSION,
    SemanticCandidateIndex,
    SemanticCandidateIndexEntry,
    SemanticCandidateStore,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

SEMANTIC_CANDIDATE_STRENGTHENING_19_3_VERSION = "SEMANTIC-CANDIDATE-STRENGTHENING-19.3"
SEMANTIC_CANDIDATE_STRENGTHENING_19_3_SOURCE_VERSION = SEMANTIC_CANDIDATE_STORE_INDEX_19_2_VERSION
SEMANTIC_CANDIDATE_STRENGTHENING_OPERATOR_KIND = "semantic_candidate_strengthening_operator"
SEMANTIC_CANDIDATE_STRENGTHENING_EFFECT = "semantic_candidate_strengthening_overlay_only"


@dataclass(frozen=True)
class SemanticCandidateRepeatedTraceGroup:
    """Repeated evidence group selected from the 19.2 index."""

    group_id: str
    source_store_id: str
    source_index_id: str
    evidence_signature_key: str
    member_record_ids: Tuple[str, ...]
    member_store_entry_ids: Tuple[str, ...]
    member_index_entry_ids: Tuple[str, ...]
    repeated_trace_count: int
    min_repeated_trace_required: int
    repeated_trace_min_count_met: bool
    member_record_ids_present: bool
    member_store_entry_ids_present: bool
    member_index_entry_ids_present: bool
    target_evidence_signature_key_present: bool
    group_ready: bool


@dataclass(frozen=True)
class SemanticCandidateStrengtheningGuard:
    """Guard before creating a strengthening overlay record."""

    guard_id: str
    source_store_id: str
    source_index_id: str
    source_store_ready: bool
    source_index_ready: bool
    same_evidence_signature_group_detected: bool
    repeated_trace_group_detected: bool
    repeated_trace_count: int
    min_repeated_trace_required: int
    repeated_trace_min_count_met: bool
    member_record_ids_present: bool
    member_store_entry_ids_present: bool
    member_index_entry_ids_present: bool
    target_evidence_signature_key_present: bool
    payload_ref_only: bool
    append_only: bool
    original_records_mutated: bool
    original_store_mutated: bool
    original_index_mutated: bool
    memory_store_rewritten: bool
    memory_index_rebuilt: bool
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
class SemanticCandidateStrengtheningRecord:
    """Append-only strengthening overlay over repeated evidence."""

    strengthening_record_id: str
    source_group_id: str
    source_store_id: str
    source_index_id: str
    target_evidence_signature_key: str
    target_record_ids: Tuple[str, ...]
    target_store_entry_ids: Tuple[str, ...]
    target_index_entry_ids: Tuple[str, ...]
    repeated_trace_count: int
    min_repeated_trace_required: int
    strengthening_kind: str
    base_candidate_pressure: float
    strengthening_delta: float
    candidate_pressure_after_strengthening: float
    candidate_pressure_increased: bool
    payload_ref_only: bool
    append_only: bool
    original_records_mutated: bool
    original_store_mutated: bool
    original_index_mutated: bool
    memory_store_rewritten: bool
    memory_index_rebuilt: bool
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
    record_ready: bool


@dataclass(frozen=True)
class SemanticCandidateStrengtheningWirProjection:
    """Minimal WIR projection for 19.3 strengthening."""

    projection_id: str
    source_strengthening_record_id: str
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
    strengthening_wir_state_verified: bool
    projection_ready: bool


@dataclass(frozen=True)
class SemanticCandidateStrengtheningView:
    """Receipt-facing view for 19.3."""

    view_id: str
    source_strengthening_record_id: str
    source_guard_id: str
    source_projection_id: str
    semantic_candidate_strengthening_ready: bool
    source_semantic_candidate_store_index_19_2_ready: bool
    source_store_ready: bool
    source_index_ready: bool
    same_evidence_signature_group_detected: bool
    repeated_trace_group_detected: bool
    repeated_trace_count: int
    min_repeated_trace_required: int
    repeated_trace_min_count_met: bool
    member_record_ids_present: bool
    member_store_entry_ids_present: bool
    member_index_entry_ids_present: bool
    target_evidence_signature_key_present: bool
    semantic_candidate_strengthening_record_created: bool
    strengthening_kind: str
    base_candidate_pressure: float
    strengthening_delta: float
    candidate_pressure_after_strengthening: float
    candidate_pressure_increased: bool
    payload_ref_only: bool
    append_only: bool
    original_records_mutated: bool
    original_store_mutated: bool
    original_index_mutated: bool
    memory_store_rewritten: bool
    memory_index_rebuilt: bool
    strengthening_wir_projected: bool
    strengthening_wir_projection_verified: bool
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


def select_semantic_candidate_repeated_trace_group(
    *,
    store: SemanticCandidateStore,
    index: SemanticCandidateIndex,
    group_id: str = "semantic_candidate_strengthening_19_3:group:repeated_trace",
    min_repeated_trace_required: int = 2,
) -> SemanticCandidateRepeatedTraceGroup:
    """Select the first repeated evidence signature group from the index."""

    index_entries_by_id = {entry.index_entry_id: entry for entry in index.entries}
    selected_key = ""
    selected_index_entry_ids: Tuple[str, ...] = tuple()
    for evidence_signature_key, index_entry_ids in index.by_evidence_signature.items():
        if len(index_entry_ids) >= min_repeated_trace_required:
            selected_key = evidence_signature_key
            selected_index_entry_ids = index_entry_ids
            break
    selected_entries: Tuple[SemanticCandidateIndexEntry, ...] = tuple(
        index_entries_by_id[index_entry_id]
        for index_entry_id in selected_index_entry_ids
        if index_entry_id in index_entries_by_id
    )
    member_record_ids = tuple(entry.source_record_id for entry in selected_entries)
    member_store_entry_ids = tuple(entry.source_store_entry_id for entry in selected_entries)
    member_index_entry_ids = tuple(entry.index_entry_id for entry in selected_entries)
    repeated_trace_count = len(member_index_entry_ids)
    repeated_trace_min_count_met = repeated_trace_count >= min_repeated_trace_required
    member_record_ids_present = bool(member_record_ids) and len(member_record_ids) == repeated_trace_count
    member_store_entry_ids_present = bool(member_store_entry_ids) and len(member_store_entry_ids) == repeated_trace_count
    member_index_entry_ids_present = bool(member_index_entry_ids) and len(member_index_entry_ids) == repeated_trace_count
    target_evidence_signature_key_present = bool(selected_key)
    group_ready = bool(
        store.store_ready
        and index.index_ready
        and index.same_evidence_signature_group_detected
        and repeated_trace_min_count_met
        and member_record_ids_present
        and member_store_entry_ids_present
        and member_index_entry_ids_present
        and target_evidence_signature_key_present
    )
    return SemanticCandidateRepeatedTraceGroup(
        group_id=group_id,
        source_store_id=store.store_id,
        source_index_id=index.index_id,
        evidence_signature_key=selected_key,
        member_record_ids=member_record_ids,
        member_store_entry_ids=member_store_entry_ids,
        member_index_entry_ids=member_index_entry_ids,
        repeated_trace_count=repeated_trace_count,
        min_repeated_trace_required=min_repeated_trace_required,
        repeated_trace_min_count_met=repeated_trace_min_count_met,
        member_record_ids_present=member_record_ids_present,
        member_store_entry_ids_present=member_store_entry_ids_present,
        member_index_entry_ids_present=member_index_entry_ids_present,
        target_evidence_signature_key_present=target_evidence_signature_key_present,
        group_ready=group_ready,
    )


def build_semantic_candidate_strengthening_guard(
    *,
    store: SemanticCandidateStore,
    index: SemanticCandidateIndex,
    group: SemanticCandidateRepeatedTraceGroup,
    guard_id: str = "semantic_candidate_strengthening_19_3:guard",
) -> SemanticCandidateStrengtheningGuard:
    """Guard repeated trace strengthening without recall or stable semantics."""

    payload_ref_only = bool(store.payload_ref_only and index.payload_ref_only)
    append_only = bool(store.append_only)
    original_records_mutated = False
    original_store_mutated = False
    original_index_mutated = False
    memory_store_rewritten = False
    memory_index_rebuilt = False
    semantic_binding_created = False
    semantic_attractor_created = False
    stable_semantic_memory_write_performed = False
    recall_started = False
    runtime_execution_started = False
    output_created = False
    corpus_loaded = False
    vector_connected = False
    self_modification_performed = False
    repeated_trace_group_detected = group.group_ready
    guard_passed = all((
        store.store_ready,
        index.index_ready,
        index.same_evidence_signature_group_detected,
        repeated_trace_group_detected,
        group.repeated_trace_min_count_met,
        group.member_record_ids_present,
        group.member_store_entry_ids_present,
        group.member_index_entry_ids_present,
        group.target_evidence_signature_key_present,
        payload_ref_only,
        append_only,
        not store.candidate_strengthening_started,
        not index.candidate_strengthening_started,
        not original_records_mutated,
        not original_store_mutated,
        not original_index_mutated,
        not memory_store_rewritten,
        not memory_index_rebuilt,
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
    return SemanticCandidateStrengtheningGuard(
        guard_id=guard_id,
        source_store_id=store.store_id,
        source_index_id=index.index_id,
        source_store_ready=store.store_ready,
        source_index_ready=index.index_ready,
        same_evidence_signature_group_detected=index.same_evidence_signature_group_detected,
        repeated_trace_group_detected=repeated_trace_group_detected,
        repeated_trace_count=group.repeated_trace_count,
        min_repeated_trace_required=group.min_repeated_trace_required,
        repeated_trace_min_count_met=group.repeated_trace_min_count_met,
        member_record_ids_present=group.member_record_ids_present,
        member_store_entry_ids_present=group.member_store_entry_ids_present,
        member_index_entry_ids_present=group.member_index_entry_ids_present,
        target_evidence_signature_key_present=group.target_evidence_signature_key_present,
        payload_ref_only=payload_ref_only,
        append_only=append_only,
        original_records_mutated=original_records_mutated,
        original_store_mutated=original_store_mutated,
        original_index_mutated=original_index_mutated,
        memory_store_rewritten=memory_store_rewritten,
        memory_index_rebuilt=memory_index_rebuilt,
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


def build_semantic_candidate_strengthening_record(
    *,
    group: SemanticCandidateRepeatedTraceGroup,
    guard: SemanticCandidateStrengtheningGuard,
    strengthening_record_id: str = "semantic_candidate_strengthening_19_3:record",
) -> SemanticCandidateStrengtheningRecord:
    """Create an append-only repeated-trace strengthening record."""

    base_candidate_pressure = 1.0
    strengthening_delta = min(0.3, 0.1 * (group.repeated_trace_count - 1))
    strengthening_delta = round(strengthening_delta, 6)
    candidate_pressure_after_strengthening = round(base_candidate_pressure + strengthening_delta, 6)
    candidate_pressure_increased = candidate_pressure_after_strengthening > base_candidate_pressure
    candidate_strengthening_started = True
    record_ready = all((
        guard.guard_passed,
        group.group_ready,
        candidate_strengthening_started,
        candidate_pressure_increased,
        strengthening_delta > 0.0,
        len(group.member_record_ids) == group.repeated_trace_count,
        len(group.member_store_entry_ids) == group.repeated_trace_count,
        len(group.member_index_entry_ids) == group.repeated_trace_count,
    ))
    return SemanticCandidateStrengtheningRecord(
        strengthening_record_id=strengthening_record_id,
        source_group_id=group.group_id,
        source_store_id=group.source_store_id,
        source_index_id=group.source_index_id,
        target_evidence_signature_key=group.evidence_signature_key,
        target_record_ids=group.member_record_ids,
        target_store_entry_ids=group.member_store_entry_ids,
        target_index_entry_ids=group.member_index_entry_ids,
        repeated_trace_count=group.repeated_trace_count,
        min_repeated_trace_required=group.min_repeated_trace_required,
        strengthening_kind="repeated_trace_pressure",
        base_candidate_pressure=base_candidate_pressure,
        strengthening_delta=strengthening_delta,
        candidate_pressure_after_strengthening=candidate_pressure_after_strengthening,
        candidate_pressure_increased=candidate_pressure_increased,
        payload_ref_only=guard.payload_ref_only,
        append_only=guard.append_only,
        original_records_mutated=guard.original_records_mutated,
        original_store_mutated=guard.original_store_mutated,
        original_index_mutated=guard.original_index_mutated,
        memory_store_rewritten=guard.memory_store_rewritten,
        memory_index_rebuilt=guard.memory_index_rebuilt,
        candidate_strengthening_started=candidate_strengthening_started,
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


def project_semantic_candidate_strengthening_to_wir(
    *,
    record: SemanticCandidateStrengtheningRecord,
    projection_id: str = "semantic_candidate_strengthening_19_3:wir_projection",
    operator_id: str = "semantic_candidate_strengthening_19_3:operator:strengthen_repeated_trace",
    event_id: str = "semantic_candidate_strengthening_19_3:event:strengthening_record_created",
    wir_guard_id: str = "semantic_candidate_strengthening_19_3:guard:repeated_trace_required_no_recall",
) -> SemanticCandidateStrengtheningWirProjection:
    """Project strengthening overlay to WIR and verify the local WIR state."""

    record_object_id = "semantic_candidate_strengthening_19_3:object:strengthening_record"
    group_ref_object_id = "semantic_candidate_strengthening_19_3:object:repeated_trace_group_ref"
    store_ref_object_id = "semantic_candidate_strengthening_19_3:object:store_ref"
    index_ref_object_id = "semantic_candidate_strengthening_19_3:object:index_ref"
    evidence_signature_ref_object_id = "semantic_candidate_strengthening_19_3:object:evidence_signature_ref"
    future_recall_boundary_object_id = "semantic_candidate_strengthening_19_3:object:future_recall_boundary"
    state = WirState(
        objects={
            record_object_id: WirObject(
                object_id=record_object_id,
                object_type="SemanticCandidateStrengtheningRecord",
                identity=(record.strengthening_record_id,),
                source=record.source_group_id,
                signature=(record.strengthening_kind, "append_only_overlay", str(record.candidate_pressure_after_strengthening)),
            ),
            group_ref_object_id: WirObject(
                object_id=group_ref_object_id,
                object_type="RepeatedTraceGroupRef",
                identity=(record.source_group_id, record.repeated_trace_count),
                source=record.source_index_id,
                signature=("repeated_trace_group_ref",),
            ),
            store_ref_object_id: WirObject(
                object_id=store_ref_object_id,
                object_type="SemanticCandidateStoreRef",
                identity=(record.source_store_id,),
                source=record.source_group_id,
                signature=("store_ref_unmutated",),
            ),
            index_ref_object_id: WirObject(
                object_id=index_ref_object_id,
                object_type="SemanticCandidateIndexRef",
                identity=(record.source_index_id,),
                source=record.source_group_id,
                signature=("index_ref_unmutated",),
            ),
            evidence_signature_ref_object_id: WirObject(
                object_id=evidence_signature_ref_object_id,
                object_type="EvidenceSignatureRef",
                identity=(record.target_evidence_signature_key,),
                source=record.source_group_id,
                signature=("target_evidence_signature_ref",),
            ),
            future_recall_boundary_object_id: WirObject(
                object_id=future_recall_boundary_object_id,
                object_type="FutureRecallBoundary",
                identity=(record.strengthening_record_id, "recall_not_started"),
                source=record.strengthening_record_id,
                signature=("future_recall_boundary_only",),
            ),
        },
        relations={
            "semantic_candidate_strengthening_19_3:relation:requires_repeated_trace_group": WirRelation(
                relation_id="semantic_candidate_strengthening_19_3:relation:requires_repeated_trace_group",
                relation_type="strengthening_requires_repeated_trace_group",
                source_object_id=record_object_id,
                target_object_id=group_ref_object_id,
                strength=1.0,
                evidence=(record.source_group_id, str(record.repeated_trace_count)),
            ),
            "semantic_candidate_strengthening_19_3:relation:preserves_store_ref": WirRelation(
                relation_id="semantic_candidate_strengthening_19_3:relation:preserves_store_ref",
                relation_type="strengthening_preserves_store_ref",
                source_object_id=record_object_id,
                target_object_id=store_ref_object_id,
                strength=1.0,
                evidence=("original_store_mutated", str(record.original_store_mutated)),
            ),
            "semantic_candidate_strengthening_19_3:relation:preserves_index_ref": WirRelation(
                relation_id="semantic_candidate_strengthening_19_3:relation:preserves_index_ref",
                relation_type="strengthening_preserves_index_ref",
                source_object_id=record_object_id,
                target_object_id=index_ref_object_id,
                strength=1.0,
                evidence=("original_index_mutated", str(record.original_index_mutated)),
            ),
            "semantic_candidate_strengthening_19_3:relation:targets_evidence_signature": WirRelation(
                relation_id="semantic_candidate_strengthening_19_3:relation:targets_evidence_signature",
                relation_type="strengthening_targets_evidence_signature",
                source_object_id=record_object_id,
                target_object_id=evidence_signature_ref_object_id,
                strength=1.0,
                evidence=(record.target_evidence_signature_key,),
            ),
            "semantic_candidate_strengthening_19_3:relation:targets_future_recall_boundary": WirRelation(
                relation_id="semantic_candidate_strengthening_19_3:relation:targets_future_recall_boundary",
                relation_type="strengthening_targets_future_recall_boundary",
                source_object_id=record_object_id,
                target_object_id=future_recall_boundary_object_id,
                strength=1.0,
                evidence=("recall_not_started_in_19_3",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="semantic_candidate_strengthening_record_created",
                source_operator=operator_id,
                input_refs=(group_ref_object_id, store_ref_object_id, index_ref_object_id, evidence_signature_ref_object_id),
                output_refs=(record_object_id, future_recall_boundary_object_id),
                step_index=19,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=SEMANTIC_CANDIDATE_STRENGTHENING_OPERATOR_KIND,
                input_object_types=(
                    "RepeatedTraceGroupRef",
                    "SemanticCandidateStoreRef",
                    "SemanticCandidateIndexRef",
                    "EvidenceSignatureRef",
                ),
                output_object_types=("SemanticCandidateStrengtheningRecord", "FutureRecallBoundary"),
                guard_refs=(wir_guard_id,),
                effect_type=SEMANTIC_CANDIDATE_STRENGTHENING_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="semantic_candidate_strengthening_requires_repeated_trace_no_recall",
                expected="create append-only strengthening overlay from repeated trace group without mutating source store/index or starting recall/stable semantics",
                passed=record.record_ready,
            ),
        },
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=SEMANTIC_CANDIDATE_STRENGTHENING_19_3_VERSION)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 6
    expected_relation_count = 5
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    strengthening_wir_state_verified = bool(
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
    return SemanticCandidateStrengtheningWirProjection(
        projection_id=projection_id,
        source_strengthening_record_id=record.strengthening_record_id,
        wir_state=state,
        wir_operator_id=operator_id if strengthening_wir_state_verified else "",
        wir_event_id=event_id if strengthening_wir_state_verified else "",
        wir_guard_id=wir_guard_id if strengthening_wir_state_verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        strengthening_wir_state_verified=strengthening_wir_state_verified,
        projection_ready=strengthening_wir_state_verified,
    )


def build_semantic_candidate_strengthening_view(
    *,
    guard: SemanticCandidateStrengtheningGuard,
    record: SemanticCandidateStrengtheningRecord,
    projection: SemanticCandidateStrengtheningWirProjection,
    view_id: str = "semantic_candidate_strengthening_19_3:view",
    source_semantic_candidate_store_index_19_2_ready: bool = True,
) -> SemanticCandidateStrengtheningView:
    """Build receipt-facing view."""

    semantic_candidate_strengthening_record_created = bool(record.record_ready and guard.guard_passed)
    ready = bool(
        source_semantic_candidate_store_index_19_2_ready
        and semantic_candidate_strengthening_record_created
        and projection.projection_ready
        and projection.strengthening_wir_state_verified
        and guard.source_store_ready
        and guard.source_index_ready
        and guard.same_evidence_signature_group_detected
        and guard.repeated_trace_group_detected
        and guard.repeated_trace_min_count_met
        and guard.member_record_ids_present
        and guard.member_store_entry_ids_present
        and guard.member_index_entry_ids_present
        and guard.target_evidence_signature_key_present
        and record.candidate_pressure_increased
        and record.payload_ref_only
        and record.append_only
        and record.candidate_strengthening_started
        and not record.original_records_mutated
        and not record.original_store_mutated
        and not record.original_index_mutated
        and not record.memory_store_rewritten
        and not record.memory_index_rebuilt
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
    return SemanticCandidateStrengtheningView(
        view_id=view_id,
        source_strengthening_record_id=record.strengthening_record_id,
        source_guard_id=guard.guard_id,
        source_projection_id=projection.projection_id,
        semantic_candidate_strengthening_ready=ready,
        source_semantic_candidate_store_index_19_2_ready=source_semantic_candidate_store_index_19_2_ready,
        source_store_ready=guard.source_store_ready,
        source_index_ready=guard.source_index_ready,
        same_evidence_signature_group_detected=guard.same_evidence_signature_group_detected,
        repeated_trace_group_detected=guard.repeated_trace_group_detected,
        repeated_trace_count=record.repeated_trace_count,
        min_repeated_trace_required=record.min_repeated_trace_required,
        repeated_trace_min_count_met=guard.repeated_trace_min_count_met,
        member_record_ids_present=guard.member_record_ids_present,
        member_store_entry_ids_present=guard.member_store_entry_ids_present,
        member_index_entry_ids_present=guard.member_index_entry_ids_present,
        target_evidence_signature_key_present=guard.target_evidence_signature_key_present,
        semantic_candidate_strengthening_record_created=semantic_candidate_strengthening_record_created,
        strengthening_kind=record.strengthening_kind,
        base_candidate_pressure=record.base_candidate_pressure,
        strengthening_delta=record.strengthening_delta,
        candidate_pressure_after_strengthening=record.candidate_pressure_after_strengthening,
        candidate_pressure_increased=record.candidate_pressure_increased,
        payload_ref_only=record.payload_ref_only,
        append_only=record.append_only,
        original_records_mutated=record.original_records_mutated,
        original_store_mutated=record.original_store_mutated,
        original_index_mutated=record.original_index_mutated,
        memory_store_rewritten=record.memory_store_rewritten,
        memory_index_rebuilt=record.memory_index_rebuilt,
        strengthening_wir_projected=bool(projection.projection_id),
        strengthening_wir_projection_verified=projection.strengthening_wir_state_verified,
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
    "SEMANTIC_CANDIDATE_STRENGTHENING_19_3_SOURCE_VERSION",
    "SEMANTIC_CANDIDATE_STRENGTHENING_19_3_VERSION",
    "SEMANTIC_CANDIDATE_STRENGTHENING_EFFECT",
    "SEMANTIC_CANDIDATE_STRENGTHENING_OPERATOR_KIND",
    "SemanticCandidateRepeatedTraceGroup",
    "SemanticCandidateStrengtheningGuard",
    "SemanticCandidateStrengtheningRecord",
    "SemanticCandidateStrengtheningView",
    "SemanticCandidateStrengtheningWirProjection",
    "build_semantic_candidate_strengthening_guard",
    "build_semantic_candidate_strengthening_record",
    "build_semantic_candidate_strengthening_view",
    "project_semantic_candidate_strengthening_to_wir",
    "select_semantic_candidate_repeated_trace_group",
]
