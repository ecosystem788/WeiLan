"""Semantic candidate store and index for 19.2.

19.2 stores multiple semantic memory candidate records in an append-only,
payload-ref-only candidate store and builds a bounded index over those records.
It deliberately stops before repeated trace strengthening, stable semantic
binding, attractor formation, recall, runtime execution, or output.
"""

from dataclasses import dataclass, field
from typing import Dict, Tuple

from weilan.memory.semantic_candidate import (
    SEMANTIC_MEMORY_CANDIDATE_RECORD_19_1_VERSION,
    SemanticMemoryCandidateRecord,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

SEMANTIC_CANDIDATE_STORE_INDEX_19_2_VERSION = "SEMANTIC-CANDIDATE-STORE-INDEX-19.2"
SEMANTIC_CANDIDATE_STORE_INDEX_19_2_SOURCE_VERSION = SEMANTIC_MEMORY_CANDIDATE_RECORD_19_1_VERSION
SEMANTIC_CANDIDATE_STORE_INDEX_OPERATOR_KIND = "semantic_candidate_store_index_operator"
SEMANTIC_CANDIDATE_STORE_INDEX_EFFECT = "semantic_candidate_store_index_only"


def _evidence_signature_key(signature: Tuple[str, ...]) -> str:
    """Build a stable ref-only index key for an evidence signature."""

    return "|".join(signature)


def _append_to_index(mapping: Dict[str, Tuple[str, ...]], key: str, value: str) -> None:
    """Append value to a tuple-valued index mapping."""

    mapping[key] = tuple((*mapping.get(key, tuple()), value))


@dataclass(frozen=True)
class SemanticCandidateStoreGuard:
    """Guard before storing semantic candidate records."""

    guard_id: str
    candidate_record_count: int
    min_record_count_required: int
    candidate_record_min_count_met: bool
    candidate_record_ids_unique: bool
    candidate_records_ready: bool
    candidate_records_payload_ref_only: bool
    candidate_records_append_only: bool
    candidate_records_memory_record_created: bool
    candidate_records_not_previously_stored: bool
    multiple_records_supported: bool
    store_write_allowed: bool
    external_persistent_store_write_allowed: bool
    index_create_allowed: bool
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
    guard_passed: bool


@dataclass(frozen=True)
class SemanticCandidateStoreEntry:
    """Store entry derived from a semantic memory candidate record."""

    entry_id: str
    source_record_id: str
    source_admission_id: str
    source_proposal_id: str
    source_kernel_trace_ref: str
    source_wir_ingress_ref: str
    source_carrier_set_ref: str
    source_q_conservation_ref: str
    source_language_lineage_ref: str
    evidence_signature_key: str
    payload_ref_only: bool
    append_only: bool
    entry_ready: bool


@dataclass(frozen=True)
class SemanticCandidateStore:
    """Append-only semantic candidate store."""

    store_id: str
    entries: Tuple[SemanticCandidateStoreEntry, ...] = field(default_factory=tuple)
    store_entry_count: int = 0
    source_record_count: int = 0
    min_record_count_required: int = 3
    multiple_records_supported: bool = True
    append_only: bool = True
    payload_ref_only: bool = True
    store_written: bool = True
    external_persistent_store_written: bool = False
    candidate_strengthening_started: bool = False
    semantic_binding_created: bool = False
    semantic_attractor_created: bool = False
    stable_semantic_memory_write_performed: bool = False
    recall_started: bool = False
    runtime_execution_started: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    self_modification_performed: bool = False
    store_ready: bool = True


@dataclass(frozen=True)
class SemanticCandidateIndexGuard:
    """Guard before building an index over the candidate store."""

    guard_id: str
    source_store_id: str
    store_ready: bool
    store_entry_count: int
    store_entry_count_matches_source_record_count: bool
    store_append_only: bool
    store_payload_ref_only: bool
    entries_payload_ref_only: bool
    entries_ready: bool
    index_create_allowed: bool
    index_is_payload_ref_only: bool
    recall_started: bool
    candidate_strengthening_started: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    guard_passed: bool


@dataclass(frozen=True)
class SemanticCandidateIndexEntry:
    """Payload-ref-only index entry over a store entry."""

    index_entry_id: str
    source_store_entry_id: str
    source_record_id: str
    source_admission_id: str
    source_proposal_id: str
    source_kernel_trace_ref: str
    source_wir_ingress_ref: str
    source_carrier_set_ref: str
    source_q_conservation_ref: str
    source_language_lineage_ref: str
    evidence_signature_key: str
    payload_ref_only: bool
    entry_ready: bool


@dataclass(frozen=True)
class SemanticCandidateIndex:
    """Payload-ref-only index over semantic candidate store entries."""

    index_id: str
    entries: Tuple[SemanticCandidateIndexEntry, ...] = field(default_factory=tuple)
    index_entry_count: int = 0
    by_record_id: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_proposal_id: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_admission_id: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_kernel_trace_ref: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_wir_ingress_ref: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_carrier_set_ref: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_q_conservation_ref: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_language_lineage_ref: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_evidence_signature: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    index_covers_all_store_entries: bool = True
    same_evidence_signature_group_detected: bool = False
    payload_ref_only: bool = True
    recall_started: bool = False
    candidate_strengthening_started: bool = False
    semantic_binding_created: bool = False
    semantic_attractor_created: bool = False
    stable_semantic_memory_write_performed: bool = False
    runtime_execution_started: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    self_modification_performed: bool = False
    index_ready: bool = True


@dataclass(frozen=True)
class SemanticCandidateStoreIndexWirProjection:
    """Minimal WIR projection for 19.2 store/index."""

    projection_id: str
    source_store_id: str
    source_index_id: str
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
    store_index_wir_state_verified: bool
    projection_ready: bool


@dataclass(frozen=True)
class SemanticCandidateStoreIndexView:
    """Receipt-facing view for 19.2."""

    view_id: str
    source_store_id: str
    source_index_id: str
    source_projection_id: str
    semantic_candidate_store_index_ready: bool
    source_semantic_memory_candidate_record_19_1_ready: bool
    source_candidate_records_created: bool
    candidate_record_count: int
    candidate_record_min_count_met: bool
    candidate_record_ids_unique: bool
    candidate_records_payload_ref_only: bool
    candidate_records_append_only: bool
    semantic_candidate_store_created: bool
    store_entry_count: int
    store_append_only: bool
    store_payload_ref_only: bool
    store_external_persistent_write_performed: bool
    semantic_candidate_index_created: bool
    index_entry_count: int
    index_covers_all_store_entries: bool
    index_by_record_id_ready: bool
    index_by_proposal_id_ready: bool
    index_by_kernel_trace_ref_ready: bool
    index_by_language_lineage_ref_ready: bool
    index_by_evidence_signature_ready: bool
    same_evidence_signature_group_detected: bool
    store_index_wir_projected: bool
    store_index_wir_projection_verified: bool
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


def build_semantic_candidate_store_guard(
    records: Tuple[SemanticMemoryCandidateRecord, ...],
    guard_id: str = "semantic_candidate_store_index_19_2:guard:store",
    min_record_count_required: int = 3,
) -> SemanticCandidateStoreGuard:
    """Guard multiple candidate records before storing them."""

    candidate_record_count = len(records)
    record_ids = tuple(record.record_id for record in records)
    candidate_record_min_count_met = candidate_record_count >= min_record_count_required
    candidate_record_ids_unique = len(set(record_ids)) == candidate_record_count
    candidate_records_ready = all(record.record_ready for record in records)
    candidate_records_payload_ref_only = all(record.payload_ref_only for record in records)
    candidate_records_append_only = all(record.append_only for record in records)
    candidate_records_memory_record_created = all(record.memory_record_created for record in records)
    candidate_records_not_previously_stored = all(
        not record.store_written and not record.index_created for record in records
    )
    multiple_records_supported = True
    store_write_allowed = True
    external_persistent_store_write_allowed = False
    index_create_allowed = True
    candidate_strengthening_started = False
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
        candidate_record_min_count_met,
        candidate_record_ids_unique,
        candidate_records_ready,
        candidate_records_payload_ref_only,
        candidate_records_append_only,
        candidate_records_memory_record_created,
        candidate_records_not_previously_stored,
        multiple_records_supported,
        store_write_allowed,
        index_create_allowed,
        not external_persistent_store_write_allowed,
        not candidate_strengthening_started,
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
    return SemanticCandidateStoreGuard(
        guard_id=guard_id,
        candidate_record_count=candidate_record_count,
        min_record_count_required=min_record_count_required,
        candidate_record_min_count_met=candidate_record_min_count_met,
        candidate_record_ids_unique=candidate_record_ids_unique,
        candidate_records_ready=candidate_records_ready,
        candidate_records_payload_ref_only=candidate_records_payload_ref_only,
        candidate_records_append_only=candidate_records_append_only,
        candidate_records_memory_record_created=candidate_records_memory_record_created,
        candidate_records_not_previously_stored=candidate_records_not_previously_stored,
        multiple_records_supported=multiple_records_supported,
        store_write_allowed=store_write_allowed,
        external_persistent_store_write_allowed=external_persistent_store_write_allowed,
        index_create_allowed=index_create_allowed,
        candidate_strengthening_started=candidate_strengthening_started,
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


def build_semantic_candidate_store_entries(
    records: Tuple[SemanticMemoryCandidateRecord, ...],
    guard: SemanticCandidateStoreGuard,
) -> Tuple[SemanticCandidateStoreEntry, ...]:
    """Build store entries from guarded candidate records."""

    entries = []
    for index, record in enumerate(records):
        entry_ready = bool(guard.guard_passed and record.record_ready)
        entries.append(SemanticCandidateStoreEntry(
            entry_id=f"semantic_candidate_store_index_19_2:store_entry:{index}",
            source_record_id=record.record_id,
            source_admission_id=record.source_admission_id,
            source_proposal_id=record.source_proposal_id,
            source_kernel_trace_ref=record.source_kernel_trace_ref,
            source_wir_ingress_ref=record.source_wir_ingress_ref,
            source_carrier_set_ref=record.source_carrier_set_ref,
            source_q_conservation_ref=record.source_q_conservation_ref,
            source_language_lineage_ref=record.source_language_lineage_ref,
            evidence_signature_key=_evidence_signature_key(record.evidence_signature),
            payload_ref_only=record.payload_ref_only,
            append_only=record.append_only,
            entry_ready=entry_ready,
        ))
    return tuple(entries)


def build_semantic_candidate_store(
    entries: Tuple[SemanticCandidateStoreEntry, ...],
    guard: SemanticCandidateStoreGuard,
    store_id: str = "semantic_candidate_store_index_19_2:store",
) -> SemanticCandidateStore:
    """Build an append-only semantic candidate store."""

    ready_entries = tuple(entry for entry in entries if entry.entry_ready)
    store_entry_count = len(ready_entries)
    source_record_count = guard.candidate_record_count
    append_only = all(entry.append_only for entry in ready_entries)
    payload_ref_only = all(entry.payload_ref_only for entry in ready_entries)
    store_ready = bool(
        guard.guard_passed
        and store_entry_count == source_record_count
        and store_entry_count >= guard.min_record_count_required
        and append_only
        and payload_ref_only
        and guard.store_write_allowed
        and not guard.external_persistent_store_write_allowed
    )
    return SemanticCandidateStore(
        store_id=store_id,
        entries=ready_entries,
        store_entry_count=store_entry_count,
        source_record_count=source_record_count,
        min_record_count_required=guard.min_record_count_required,
        multiple_records_supported=guard.multiple_records_supported,
        append_only=append_only,
        payload_ref_only=payload_ref_only,
        store_written=store_ready,
        external_persistent_store_written=guard.external_persistent_store_write_allowed,
        candidate_strengthening_started=guard.candidate_strengthening_started,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        stable_semantic_memory_write_performed=guard.stable_semantic_memory_write_performed,
        recall_started=guard.recall_started,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        corpus_loaded=guard.corpus_loaded,
        vector_connected=guard.vector_connected,
        self_modification_performed=guard.self_modification_performed,
        store_ready=store_ready,
    )


def build_semantic_candidate_index_guard(
    store: SemanticCandidateStore,
    guard_id: str = "semantic_candidate_store_index_19_2:guard:index",
) -> SemanticCandidateIndexGuard:
    """Guard a store before building an index."""

    entries_payload_ref_only = all(entry.payload_ref_only for entry in store.entries)
    entries_ready = all(entry.entry_ready for entry in store.entries)
    store_entry_count_matches_source_record_count = store.store_entry_count == store.source_record_count
    index_create_allowed = True
    index_is_payload_ref_only = True
    recall_started = False
    candidate_strengthening_started = False
    semantic_binding_created = False
    semantic_attractor_created = False
    stable_semantic_memory_write_performed = False
    runtime_execution_started = False
    output_created = False
    corpus_loaded = False
    vector_connected = False
    self_modification_performed = False
    guard_passed = all((
        store.store_ready,
        store.store_entry_count >= store.min_record_count_required,
        store_entry_count_matches_source_record_count,
        store.append_only,
        store.payload_ref_only,
        entries_payload_ref_only,
        entries_ready,
        index_create_allowed,
        index_is_payload_ref_only,
        not recall_started,
        not candidate_strengthening_started,
        not semantic_binding_created,
        not semantic_attractor_created,
        not stable_semantic_memory_write_performed,
        not runtime_execution_started,
        not output_created,
        not corpus_loaded,
        not vector_connected,
        not self_modification_performed,
    ))
    return SemanticCandidateIndexGuard(
        guard_id=guard_id,
        source_store_id=store.store_id,
        store_ready=store.store_ready,
        store_entry_count=store.store_entry_count,
        store_entry_count_matches_source_record_count=store_entry_count_matches_source_record_count,
        store_append_only=store.append_only,
        store_payload_ref_only=store.payload_ref_only,
        entries_payload_ref_only=entries_payload_ref_only,
        entries_ready=entries_ready,
        index_create_allowed=index_create_allowed,
        index_is_payload_ref_only=index_is_payload_ref_only,
        recall_started=recall_started,
        candidate_strengthening_started=candidate_strengthening_started,
        semantic_binding_created=semantic_binding_created,
        semantic_attractor_created=semantic_attractor_created,
        stable_semantic_memory_write_performed=stable_semantic_memory_write_performed,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        self_modification_performed=self_modification_performed,
        guard_passed=guard_passed,
    )


def build_semantic_candidate_index_entries(
    store: SemanticCandidateStore,
    guard: SemanticCandidateIndexGuard,
) -> Tuple[SemanticCandidateIndexEntry, ...]:
    """Build index entries for all store entries."""

    entries = []
    for index, store_entry in enumerate(store.entries):
        entry_ready = bool(guard.guard_passed and store_entry.entry_ready)
        entries.append(SemanticCandidateIndexEntry(
            index_entry_id=f"semantic_candidate_store_index_19_2:index_entry:{index}",
            source_store_entry_id=store_entry.entry_id,
            source_record_id=store_entry.source_record_id,
            source_admission_id=store_entry.source_admission_id,
            source_proposal_id=store_entry.source_proposal_id,
            source_kernel_trace_ref=store_entry.source_kernel_trace_ref,
            source_wir_ingress_ref=store_entry.source_wir_ingress_ref,
            source_carrier_set_ref=store_entry.source_carrier_set_ref,
            source_q_conservation_ref=store_entry.source_q_conservation_ref,
            source_language_lineage_ref=store_entry.source_language_lineage_ref,
            evidence_signature_key=store_entry.evidence_signature_key,
            payload_ref_only=store_entry.payload_ref_only,
            entry_ready=entry_ready,
        ))
    return tuple(entries)


def build_semantic_candidate_index(
    index_entries: Tuple[SemanticCandidateIndexEntry, ...],
    store: SemanticCandidateStore,
    guard: SemanticCandidateIndexGuard,
    index_id: str = "semantic_candidate_store_index_19_2:index",
) -> SemanticCandidateIndex:
    """Build a payload-ref-only index over semantic candidate store entries."""

    entries = tuple(entry for entry in index_entries if entry.entry_ready)
    by_record_id: Dict[str, Tuple[str, ...]] = {}
    by_proposal_id: Dict[str, Tuple[str, ...]] = {}
    by_admission_id: Dict[str, Tuple[str, ...]] = {}
    by_kernel_trace_ref: Dict[str, Tuple[str, ...]] = {}
    by_wir_ingress_ref: Dict[str, Tuple[str, ...]] = {}
    by_carrier_set_ref: Dict[str, Tuple[str, ...]] = {}
    by_q_conservation_ref: Dict[str, Tuple[str, ...]] = {}
    by_language_lineage_ref: Dict[str, Tuple[str, ...]] = {}
    by_evidence_signature: Dict[str, Tuple[str, ...]] = {}
    for entry in entries:
        _append_to_index(by_record_id, entry.source_record_id, entry.index_entry_id)
        _append_to_index(by_proposal_id, entry.source_proposal_id, entry.index_entry_id)
        _append_to_index(by_admission_id, entry.source_admission_id, entry.index_entry_id)
        _append_to_index(by_kernel_trace_ref, entry.source_kernel_trace_ref, entry.index_entry_id)
        _append_to_index(by_wir_ingress_ref, entry.source_wir_ingress_ref, entry.index_entry_id)
        _append_to_index(by_carrier_set_ref, entry.source_carrier_set_ref, entry.index_entry_id)
        _append_to_index(by_q_conservation_ref, entry.source_q_conservation_ref, entry.index_entry_id)
        _append_to_index(by_language_lineage_ref, entry.source_language_lineage_ref, entry.index_entry_id)
        _append_to_index(by_evidence_signature, entry.evidence_signature_key, entry.index_entry_id)
    index_entry_count = len(entries)
    index_covers_all_store_entries = index_entry_count == store.store_entry_count
    same_evidence_signature_group_detected = any(
        len(values) >= 2 for values in by_evidence_signature.values()
    )
    index_ready = all((
        guard.guard_passed,
        index_covers_all_store_entries,
        index_entry_count >= store.min_record_count_required,
        bool(by_record_id),
        bool(by_proposal_id),
        bool(by_kernel_trace_ref),
        bool(by_language_lineage_ref),
        bool(by_evidence_signature),
        same_evidence_signature_group_detected,
    ))
    return SemanticCandidateIndex(
        index_id=index_id,
        entries=entries,
        index_entry_count=index_entry_count,
        by_record_id=by_record_id,
        by_proposal_id=by_proposal_id,
        by_admission_id=by_admission_id,
        by_kernel_trace_ref=by_kernel_trace_ref,
        by_wir_ingress_ref=by_wir_ingress_ref,
        by_carrier_set_ref=by_carrier_set_ref,
        by_q_conservation_ref=by_q_conservation_ref,
        by_language_lineage_ref=by_language_lineage_ref,
        by_evidence_signature=by_evidence_signature,
        index_covers_all_store_entries=index_covers_all_store_entries,
        same_evidence_signature_group_detected=same_evidence_signature_group_detected,
        payload_ref_only=guard.index_is_payload_ref_only,
        recall_started=guard.recall_started,
        candidate_strengthening_started=guard.candidate_strengthening_started,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        stable_semantic_memory_write_performed=guard.stable_semantic_memory_write_performed,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        corpus_loaded=guard.corpus_loaded,
        vector_connected=guard.vector_connected,
        self_modification_performed=guard.self_modification_performed,
        index_ready=index_ready,
    )


def project_semantic_candidate_store_index_to_wir(
    *,
    store: SemanticCandidateStore,
    index: SemanticCandidateIndex,
    projection_id: str = "semantic_candidate_store_index_19_2:wir_projection",
    operator_id: str = "semantic_candidate_store_index_19_2:operator:build_store_index",
    event_id: str = "semantic_candidate_store_index_19_2:event:store_index_created",
    wir_guard_id: str = "semantic_candidate_store_index_19_2:guard:records_required_no_recall",
) -> SemanticCandidateStoreIndexWirProjection:
    """Project candidate store/index to WIR and verify the local WIR state."""

    store_object_id = "semantic_candidate_store_index_19_2:object:store"
    index_object_id = "semantic_candidate_store_index_19_2:object:index"
    record_set_ref_object_id = "semantic_candidate_store_index_19_2:object:record_set_ref"
    store_entry_set_ref_object_id = "semantic_candidate_store_index_19_2:object:store_entry_set_ref"
    evidence_signature_index_ref_object_id = "semantic_candidate_store_index_19_2:object:evidence_signature_index_ref"
    future_strengthening_boundary_object_id = "semantic_candidate_store_index_19_2:object:future_strengthening_boundary"
    state = WirState(
        objects={
            store_object_id: WirObject(
                object_id=store_object_id,
                object_type="SemanticCandidateStore",
                identity=(store.store_id,),
                source="semantic_candidate_records",
                signature=("append_only", "payload_ref_only", str(store.store_entry_count)),
            ),
            index_object_id: WirObject(
                object_id=index_object_id,
                object_type="SemanticCandidateIndex",
                identity=(index.index_id,),
                source=store.store_id,
                signature=("payload_ref_only_index", str(index.index_entry_count)),
            ),
            record_set_ref_object_id: WirObject(
                object_id=record_set_ref_object_id,
                object_type="SemanticCandidateRecordSetRef",
                identity=("record_count", store.source_record_count),
                source=store.store_id,
                signature=("candidate_record_refs_only",),
            ),
            store_entry_set_ref_object_id: WirObject(
                object_id=store_entry_set_ref_object_id,
                object_type="CandidateStoreEntrySetRef",
                identity=("entry_count", store.store_entry_count),
                source=store.store_id,
                signature=("store_entry_refs_only",),
            ),
            evidence_signature_index_ref_object_id: WirObject(
                object_id=evidence_signature_index_ref_object_id,
                object_type="EvidenceSignatureIndexRef",
                identity=("same_signature_group", index.same_evidence_signature_group_detected),
                source=index.index_id,
                signature=("evidence_signature_refs_only",),
            ),
            future_strengthening_boundary_object_id: WirObject(
                object_id=future_strengthening_boundary_object_id,
                object_type="FutureStrengtheningBoundary",
                identity=(store.store_id, "strengthening_not_started"),
                source=index.index_id,
                signature=("future_strengthening_boundary_only",),
            ),
        },
        relations={
            "semantic_candidate_store_index_19_2:relation:store_requires_records": WirRelation(
                relation_id="semantic_candidate_store_index_19_2:relation:store_requires_records",
                relation_type="store_requires_candidate_records",
                source_object_id=store_object_id,
                target_object_id=record_set_ref_object_id,
                strength=1.0,
                evidence=("candidate_record_count", str(store.source_record_count)),
            ),
            "semantic_candidate_store_index_19_2:relation:index_requires_store": WirRelation(
                relation_id="semantic_candidate_store_index_19_2:relation:index_requires_store",
                relation_type="index_requires_store",
                source_object_id=index_object_id,
                target_object_id=store_object_id,
                strength=1.0,
                evidence=(store.store_id,),
            ),
            "semantic_candidate_store_index_19_2:relation:index_preserves_record_refs": WirRelation(
                relation_id="semantic_candidate_store_index_19_2:relation:index_preserves_record_refs",
                relation_type="index_preserves_record_refs",
                source_object_id=index_object_id,
                target_object_id=store_entry_set_ref_object_id,
                strength=1.0,
                evidence=("index_covers_all_store_entries", str(index.index_covers_all_store_entries)),
            ),
            "semantic_candidate_store_index_19_2:relation:index_preserves_evidence_signature_refs": WirRelation(
                relation_id="semantic_candidate_store_index_19_2:relation:index_preserves_evidence_signature_refs",
                relation_type="index_preserves_evidence_signature_refs",
                source_object_id=index_object_id,
                target_object_id=evidence_signature_index_ref_object_id,
                strength=1.0,
                evidence=("same_evidence_signature_group_detected", str(index.same_evidence_signature_group_detected)),
            ),
            "semantic_candidate_store_index_19_2:relation:store_targets_future_strengthening": WirRelation(
                relation_id="semantic_candidate_store_index_19_2:relation:store_targets_future_strengthening",
                relation_type="store_targets_future_strengthening_boundary",
                source_object_id=store_object_id,
                target_object_id=future_strengthening_boundary_object_id,
                strength=1.0,
                evidence=("candidate_strengthening_not_started_in_19_2",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="semantic_candidate_store_index_created",
                source_operator=operator_id,
                input_refs=(record_set_ref_object_id, store_entry_set_ref_object_id),
                output_refs=(store_object_id, index_object_id, evidence_signature_index_ref_object_id),
                step_index=19,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=SEMANTIC_CANDIDATE_STORE_INDEX_OPERATOR_KIND,
                input_object_types=("SemanticCandidateRecordSetRef", "CandidateStoreEntrySetRef"),
                output_object_types=("SemanticCandidateStore", "SemanticCandidateIndex", "EvidenceSignatureIndexRef"),
                guard_refs=(wir_guard_id,),
                effect_type=SEMANTIC_CANDIDATE_STORE_INDEX_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="semantic_candidate_store_index_requires_records_no_recall",
                expected="build append-only store and payload-ref-only index over multiple candidate records without strengthening, recall, stable semantics, execution, or output",
                passed=bool(store.store_ready and index.index_ready),
            ),
        },
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=SEMANTIC_CANDIDATE_STORE_INDEX_19_2_VERSION)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 6
    expected_relation_count = 5
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    store_index_wir_state_verified = bool(
        store.store_ready
        and index.index_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )
    return SemanticCandidateStoreIndexWirProjection(
        projection_id=projection_id,
        source_store_id=store.store_id,
        source_index_id=index.index_id,
        wir_state=state,
        wir_operator_id=operator_id if store_index_wir_state_verified else "",
        wir_event_id=event_id if store_index_wir_state_verified else "",
        wir_guard_id=wir_guard_id if store_index_wir_state_verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        store_index_wir_state_verified=store_index_wir_state_verified,
        projection_ready=store_index_wir_state_verified,
    )


def build_semantic_candidate_store_index_view(
    *,
    records: Tuple[SemanticMemoryCandidateRecord, ...],
    store: SemanticCandidateStore,
    index: SemanticCandidateIndex,
    projection: SemanticCandidateStoreIndexWirProjection,
    view_id: str = "semantic_candidate_store_index_19_2:view",
    source_semantic_memory_candidate_record_19_1_ready: bool = True,
) -> SemanticCandidateStoreIndexView:
    """Build receipt-facing view."""

    source_candidate_records_created = all(record.memory_record_created for record in records)
    candidate_record_ids_unique = len({record.record_id for record in records}) == len(records)
    ready = bool(
        source_semantic_memory_candidate_record_19_1_ready
        and source_candidate_records_created
        and store.store_ready
        and index.index_ready
        and projection.projection_ready
        and projection.store_index_wir_state_verified
        and len(records) >= store.min_record_count_required
        and candidate_record_ids_unique
        and all(record.payload_ref_only for record in records)
        and all(record.append_only for record in records)
        and store.store_entry_count == len(records)
        and index.index_entry_count == store.store_entry_count
        and index.index_covers_all_store_entries
        and index.same_evidence_signature_group_detected
        and not store.candidate_strengthening_started
        and not store.semantic_binding_created
        and not store.semantic_attractor_created
        and not store.stable_semantic_memory_write_performed
        and not store.recall_started
        and not store.runtime_execution_started
        and not store.output_created
        and not store.corpus_loaded
        and not store.vector_connected
        and not store.self_modification_performed
    )
    return SemanticCandidateStoreIndexView(
        view_id=view_id,
        source_store_id=store.store_id,
        source_index_id=index.index_id,
        source_projection_id=projection.projection_id,
        semantic_candidate_store_index_ready=ready,
        source_semantic_memory_candidate_record_19_1_ready=source_semantic_memory_candidate_record_19_1_ready,
        source_candidate_records_created=source_candidate_records_created,
        candidate_record_count=len(records),
        candidate_record_min_count_met=len(records) >= store.min_record_count_required,
        candidate_record_ids_unique=candidate_record_ids_unique,
        candidate_records_payload_ref_only=all(record.payload_ref_only for record in records),
        candidate_records_append_only=all(record.append_only for record in records),
        semantic_candidate_store_created=store.store_ready,
        store_entry_count=store.store_entry_count,
        store_append_only=store.append_only,
        store_payload_ref_only=store.payload_ref_only,
        store_external_persistent_write_performed=store.external_persistent_store_written,
        semantic_candidate_index_created=index.index_ready,
        index_entry_count=index.index_entry_count,
        index_covers_all_store_entries=index.index_covers_all_store_entries,
        index_by_record_id_ready=bool(index.by_record_id),
        index_by_proposal_id_ready=bool(index.by_proposal_id),
        index_by_kernel_trace_ref_ready=bool(index.by_kernel_trace_ref),
        index_by_language_lineage_ref_ready=bool(index.by_language_lineage_ref),
        index_by_evidence_signature_ready=bool(index.by_evidence_signature),
        same_evidence_signature_group_detected=index.same_evidence_signature_group_detected,
        store_index_wir_projected=bool(projection.projection_id),
        store_index_wir_projection_verified=projection.store_index_wir_state_verified,
        candidate_strengthening_started=store.candidate_strengthening_started,
        semantic_binding_created=store.semantic_binding_created,
        semantic_attractor_created=store.semantic_attractor_created,
        stable_semantic_memory_write_performed=store.stable_semantic_memory_write_performed,
        recall_started=store.recall_started,
        runtime_execution_started=store.runtime_execution_started,
        output_created=store.output_created,
        corpus_loaded=store.corpus_loaded,
        vector_connected=store.vector_connected,
        self_modification_performed=store.self_modification_performed,
        view_ready=ready,
    )


__all__ = [
    "SEMANTIC_CANDIDATE_STORE_INDEX_19_2_SOURCE_VERSION",
    "SEMANTIC_CANDIDATE_STORE_INDEX_19_2_VERSION",
    "SEMANTIC_CANDIDATE_STORE_INDEX_EFFECT",
    "SEMANTIC_CANDIDATE_STORE_INDEX_OPERATOR_KIND",
    "SemanticCandidateIndex",
    "SemanticCandidateIndexEntry",
    "SemanticCandidateIndexGuard",
    "SemanticCandidateStore",
    "SemanticCandidateStoreEntry",
    "SemanticCandidateStoreGuard",
    "SemanticCandidateStoreIndexView",
    "SemanticCandidateStoreIndexWirProjection",
    "build_semantic_candidate_index",
    "build_semantic_candidate_index_entries",
    "build_semantic_candidate_index_guard",
    "build_semantic_candidate_store",
    "build_semantic_candidate_store_entries",
    "build_semantic_candidate_store_guard",
    "build_semantic_candidate_store_index_view",
    "project_semantic_candidate_store_index_to_wir",
]
