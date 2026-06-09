"""Receipt for SEMANTIC-CANDIDATE-STORE-INDEX-19.2."""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from weilan.receipts.semantic_memory_candidate_record_19_1 import (
    build_semantic_memory_candidate_record_19_1_sample,
    generate_semantic_memory_candidate_record_19_1_receipt,
)
from weilan.memory.semantic_candidate import (
    SemanticMemoryCandidateRecord,
    build_semantic_memory_candidate_record,
    build_semantic_memory_candidate_record_guard,
)
from weilan.memory.semantic_candidate_store import (
    SEMANTIC_CANDIDATE_STORE_INDEX_19_2_SOURCE_VERSION,
    SEMANTIC_CANDIDATE_STORE_INDEX_19_2_VERSION,
    build_semantic_candidate_index,
    build_semantic_candidate_index_entries,
    build_semantic_candidate_index_guard,
    build_semantic_candidate_store,
    build_semantic_candidate_store_entries,
    build_semantic_candidate_store_guard,
    build_semantic_candidate_store_index_view,
    project_semantic_candidate_store_index_to_wir,
)


@dataclass(frozen=True)
class SemanticCandidateStoreIndex192Receipt:
    current_version: str
    source_version: str
    source_semantic_memory_candidate_record_19_1_ready: bool
    source_record_ids: Tuple[str, ...]
    semantic_candidate_store_index_19_2_ready: bool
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
    store_index_wir_projection_operator_id: str
    store_index_wir_projection_event_id: str
    store_index_wir_projection_guard_id: str
    store_index_wir_projection_state_object_count: int
    store_index_wir_projection_expected_object_count: int
    store_index_wir_projection_state_relation_count: int
    store_index_wir_projection_expected_relation_count: int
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
    close_mode: str


def _clone_record_from_base(base_record: SemanticMemoryCandidateRecord, index: int) -> SemanticMemoryCandidateRecord:
    """Clone a 19.1 record with a new id while preserving evidence refs."""

    return SemanticMemoryCandidateRecord(
        record_id=f"semantic_memory_candidate_record_19_1:record:{index}",
        source_admission_id=base_record.source_admission_id,
        source_proposal_id=base_record.source_proposal_id,
        source_memory_candidate_boundary_ref=base_record.source_memory_candidate_boundary_ref,
        source_kernel_trace_ref=base_record.source_kernel_trace_ref,
        source_kernel_next_competition_ref=base_record.source_kernel_next_competition_ref,
        source_wir_ingress_ref=base_record.source_wir_ingress_ref,
        source_carrier_set_ref=base_record.source_carrier_set_ref,
        source_q_conservation_ref=base_record.source_q_conservation_ref,
        source_language_lineage_ref=base_record.source_language_lineage_ref,
        candidate_kind=base_record.candidate_kind,
        record_kind=base_record.record_kind,
        payload_ref_only=base_record.payload_ref_only,
        append_only=base_record.append_only,
        single_record_only=False,
        evidence_signature=base_record.evidence_signature,
        candidate_initial_strength=base_record.candidate_initial_strength,
        evidence_count=base_record.evidence_count,
        memory_record_created=base_record.memory_record_created,
        store_written=base_record.store_written,
        index_created=base_record.index_created,
        strengthening_started=base_record.strengthening_started,
        semantic_binding_created=base_record.semantic_binding_created,
        semantic_attractor_created=base_record.semantic_attractor_created,
        stable_semantic_memory_write_performed=base_record.stable_semantic_memory_write_performed,
        recall_started=base_record.recall_started,
        runtime_execution_started=base_record.runtime_execution_started,
        output_created=base_record.output_created,
        corpus_loaded=base_record.corpus_loaded,
        vector_connected=base_record.vector_connected,
        self_modification_performed=base_record.self_modification_performed,
        record_ready=base_record.record_ready,
    )


def build_semantic_candidate_store_index_19_2_sample() -> Dict[str, object]:
    """Build 19.2 candidate store/index sample from 19.1."""

    source_receipt = generate_semantic_memory_candidate_record_19_1_receipt()
    source_sample = build_semantic_memory_candidate_record_19_1_sample()
    base_admission = source_sample["source_semantic_deposition_memory_admission_19_0_sample"][
        "semantic_memory_candidate_admission"
    ]
    base_guard = build_semantic_memory_candidate_record_guard(base_admission)
    base_record = build_semantic_memory_candidate_record(base_admission, base_guard)
    records = tuple(_clone_record_from_base(base_record, index) for index in range(3))
    store_guard = build_semantic_candidate_store_guard(records)
    store_entries = build_semantic_candidate_store_entries(records, store_guard)
    store = build_semantic_candidate_store(store_entries, store_guard)
    index_guard = build_semantic_candidate_index_guard(store)
    index_entries = build_semantic_candidate_index_entries(store, index_guard)
    candidate_index = build_semantic_candidate_index(index_entries, store, index_guard)
    projection = project_semantic_candidate_store_index_to_wir(store=store, index=candidate_index)
    view = build_semantic_candidate_store_index_view(
        records=records,
        store=store,
        index=candidate_index,
        projection=projection,
        source_semantic_memory_candidate_record_19_1_ready=bool(
            source_receipt["semantic_memory_candidate_record_19_1_ready"]
        ),
    )
    return {
        "source_semantic_memory_candidate_record_19_1_receipt": source_receipt,
        "source_semantic_memory_candidate_record_19_1_sample": source_sample,
        "semantic_memory_candidate_records": records,
        "semantic_candidate_store_guard": store_guard,
        "semantic_candidate_store_entries": store_entries,
        "semantic_candidate_store": store,
        "semantic_candidate_index_guard": index_guard,
        "semantic_candidate_index_entries": index_entries,
        "semantic_candidate_index": candidate_index,
        "semantic_candidate_store_index_wir_projection": projection,
        "semantic_candidate_store_index_view": view,
    }


def generate_semantic_candidate_store_index_19_2_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-CANDIDATE-STORE-INDEX-19.2 receipt."""

    sample = build_semantic_candidate_store_index_19_2_sample()
    source_receipt = sample["source_semantic_memory_candidate_record_19_1_receipt"]
    records = sample["semantic_memory_candidate_records"]
    projection = sample["semantic_candidate_store_index_wir_projection"]
    view = sample["semantic_candidate_store_index_view"]

    source_ready = bool(source_receipt["semantic_memory_candidate_record_19_1_ready"])
    ready = all((
        source_ready,
        view.view_ready,
        view.semantic_candidate_store_index_ready,
        view.source_candidate_records_created,
        view.candidate_record_count >= 3,
        view.candidate_record_min_count_met,
        view.candidate_record_ids_unique,
        view.candidate_records_payload_ref_only,
        view.candidate_records_append_only,
        view.semantic_candidate_store_created,
        view.store_entry_count == view.candidate_record_count,
        view.store_append_only,
        view.store_payload_ref_only,
        not view.store_external_persistent_write_performed,
        view.semantic_candidate_index_created,
        view.index_entry_count == view.store_entry_count,
        view.index_covers_all_store_entries,
        view.index_by_record_id_ready,
        view.index_by_proposal_id_ready,
        view.index_by_kernel_trace_ref_ready,
        view.index_by_language_lineage_ref_ready,
        view.index_by_evidence_signature_ready,
        view.same_evidence_signature_group_detected,
        view.store_index_wir_projected,
        view.store_index_wir_projection_verified,
        projection.wir_operator_id,
        projection.wir_event_id,
        projection.wir_guard_id,
        projection.state_object_count == projection.expected_object_count,
        projection.state_relation_count == projection.expected_relation_count,
        not view.candidate_strengthening_started,
        not view.semantic_binding_created,
        not view.semantic_attractor_created,
        not view.stable_semantic_memory_write_performed,
        not view.recall_started,
        not view.runtime_execution_started,
        not view.output_created,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.self_modification_performed,
    ))

    return asdict(SemanticCandidateStoreIndex192Receipt(
        current_version=SEMANTIC_CANDIDATE_STORE_INDEX_19_2_VERSION,
        source_version=SEMANTIC_CANDIDATE_STORE_INDEX_19_2_SOURCE_VERSION,
        source_semantic_memory_candidate_record_19_1_ready=source_ready,
        source_record_ids=tuple(record.record_id for record in records),
        semantic_candidate_store_index_19_2_ready=ready,
        source_candidate_records_created=view.source_candidate_records_created,
        candidate_record_count=view.candidate_record_count,
        candidate_record_min_count_met=view.candidate_record_min_count_met,
        candidate_record_ids_unique=view.candidate_record_ids_unique,
        candidate_records_payload_ref_only=view.candidate_records_payload_ref_only,
        candidate_records_append_only=view.candidate_records_append_only,
        semantic_candidate_store_created=view.semantic_candidate_store_created,
        store_entry_count=view.store_entry_count,
        store_append_only=view.store_append_only,
        store_payload_ref_only=view.store_payload_ref_only,
        store_external_persistent_write_performed=view.store_external_persistent_write_performed,
        semantic_candidate_index_created=view.semantic_candidate_index_created,
        index_entry_count=view.index_entry_count,
        index_covers_all_store_entries=view.index_covers_all_store_entries,
        index_by_record_id_ready=view.index_by_record_id_ready,
        index_by_proposal_id_ready=view.index_by_proposal_id_ready,
        index_by_kernel_trace_ref_ready=view.index_by_kernel_trace_ref_ready,
        index_by_language_lineage_ref_ready=view.index_by_language_lineage_ref_ready,
        index_by_evidence_signature_ready=view.index_by_evidence_signature_ready,
        same_evidence_signature_group_detected=view.same_evidence_signature_group_detected,
        store_index_wir_projected=view.store_index_wir_projected,
        store_index_wir_projection_verified=view.store_index_wir_projection_verified,
        store_index_wir_projection_operator_id=projection.wir_operator_id,
        store_index_wir_projection_event_id=projection.wir_event_id,
        store_index_wir_projection_guard_id=projection.wir_guard_id,
        store_index_wir_projection_state_object_count=projection.state_object_count,
        store_index_wir_projection_expected_object_count=projection.expected_object_count,
        store_index_wir_projection_state_relation_count=projection.state_relation_count,
        store_index_wir_projection_expected_relation_count=projection.expected_relation_count,
        candidate_strengthening_started=view.candidate_strengthening_started,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        stable_semantic_memory_write_performed=view.stable_semantic_memory_write_performed,
        recall_started=view.recall_started,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        self_modification_performed=view.self_modification_performed,
        close_mode="semantic_candidate_store_index_19_2_store_index_only_no_strengthening_recall_or_stable_semantics",
    ))


def main() -> None:
    receipt = generate_semantic_candidate_store_index_19_2_receipt()
    print("=" * 60)
    print("=== SEMANTIC CANDIDATE STORE INDEX 19.2 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["semantic_candidate_store_index_19_2_ready"]:
        print("SEMANTIC-CANDIDATE-STORE-INDEX-19.2 PASSED")
    else:
        print("SEMANTIC-CANDIDATE-STORE-INDEX-19.2 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
