"""Receipt for SEMANTIC-CANDIDATE-RECALL-PROBE-19.4."""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from weilan.receipts.semantic_candidate_strengthening_19_3 import (
    build_semantic_candidate_strengthening_19_3_sample,
    generate_semantic_candidate_strengthening_19_3_receipt,
)
from weilan.memory.semantic_candidate_recall import (
    SEMANTIC_CANDIDATE_RECALL_PROBE_19_4_SOURCE_VERSION,
    SEMANTIC_CANDIDATE_RECALL_PROBE_19_4_VERSION,
    build_semantic_candidate_recall_candidate,
    build_semantic_candidate_recall_guard,
    build_semantic_candidate_recall_probe_record,
    build_semantic_candidate_recall_query,
    build_semantic_candidate_recall_view,
    project_semantic_candidate_recall_to_wir,
)


@dataclass(frozen=True)
class SemanticCandidateRecallProbe194Receipt:
    current_version: str
    source_version: str
    source_semantic_candidate_strengthening_19_3_ready: bool
    source_store_id: str
    source_index_id: str
    source_strengthening_record_id: str
    semantic_candidate_recall_probe_19_4_ready: bool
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
    matched_evidence_signature_key: str
    matched_evidence_signature_key_present: bool
    matched_record_ids: Tuple[str, ...]
    matched_store_entry_ids: Tuple[str, ...]
    matched_index_entry_ids: Tuple[str, ...]
    matched_record_count: int
    matched_store_entry_count: int
    matched_index_entry_count: int
    matched_strengthening_record_id: str
    matched_strengthening_record_present: bool
    recalled_candidate_pressure: float
    strengthened_candidate_readable_by_recall: bool
    payload_ref_only: bool
    index_not_mutated: bool
    store_not_mutated: bool
    strengthening_record_not_mutated: bool
    recall_wir_projected: bool
    recall_wir_projection_verified: bool
    recall_wir_projection_operator_id: str
    recall_wir_projection_event_id: str
    recall_wir_projection_guard_id: str
    recall_wir_projection_state_object_count: int
    recall_wir_projection_expected_object_count: int
    recall_wir_projection_state_relation_count: int
    recall_wir_projection_expected_relation_count: int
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
    close_mode: str


def build_semantic_candidate_recall_probe_19_4_sample() -> Dict[str, object]:
    """Build 19.4 recall probe sample from 19.3 strengthening."""

    source_receipt = generate_semantic_candidate_strengthening_19_3_receipt()
    source_sample = build_semantic_candidate_strengthening_19_3_sample()
    source_store_index_sample = source_sample["source_semantic_candidate_store_index_19_2_sample"]
    store = source_store_index_sample["semantic_candidate_store"]
    candidate_index = source_store_index_sample["semantic_candidate_index"]
    strengthening_record = source_sample["semantic_candidate_strengthening_record"]
    query = build_semantic_candidate_recall_query(
        store=store,
        index=candidate_index,
        strengthening_record=strengthening_record,
    )
    guard = build_semantic_candidate_recall_guard(
        store=store,
        index=candidate_index,
        strengthening_record=strengthening_record,
        query=query,
    )
    candidate = build_semantic_candidate_recall_candidate(
        store=store,
        index=candidate_index,
        strengthening_record=strengthening_record,
        query=query,
        guard=guard,
    )
    probe_record = build_semantic_candidate_recall_probe_record(
        query=query,
        candidate=candidate,
    )
    projection = project_semantic_candidate_recall_to_wir(
        probe_record=probe_record,
        query=query,
        candidate=candidate,
    )
    view = build_semantic_candidate_recall_view(
        query=query,
        guard=guard,
        candidate=candidate,
        probe_record=probe_record,
        projection=projection,
        source_semantic_candidate_strengthening_19_3_ready=bool(
            source_receipt["semantic_candidate_strengthening_19_3_ready"]
        ),
    )
    return {
        "source_semantic_candidate_strengthening_19_3_receipt": source_receipt,
        "source_semantic_candidate_strengthening_19_3_sample": source_sample,
        "semantic_candidate_recall_query": query,
        "semantic_candidate_recall_guard": guard,
        "semantic_candidate_recall_candidate": candidate,
        "semantic_candidate_recall_probe_record": probe_record,
        "semantic_candidate_recall_wir_projection": projection,
        "semantic_candidate_recall_view": view,
    }


def generate_semantic_candidate_recall_probe_19_4_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-CANDIDATE-RECALL-PROBE-19.4 receipt."""

    sample = build_semantic_candidate_recall_probe_19_4_sample()
    source_receipt = sample["source_semantic_candidate_strengthening_19_3_receipt"]
    query = sample["semantic_candidate_recall_query"]
    candidate = sample["semantic_candidate_recall_candidate"]
    projection = sample["semantic_candidate_recall_wir_projection"]
    view = sample["semantic_candidate_recall_view"]

    source_ready = bool(source_receipt["semantic_candidate_strengthening_19_3_ready"])
    ready = all((
        source_ready,
        view.view_ready,
        view.semantic_candidate_recall_probe_ready,
        view.source_store_ready,
        view.source_index_ready,
        view.source_strengthening_record_ready,
        view.recall_query_created,
        view.recall_query_key_kind == "evidence_signature",
        view.recall_query_key_present,
        view.recall_guard_checked,
        view.recall_probe_only,
        view.recall_reads_index,
        view.recall_reads_store_refs,
        view.recall_reads_strengthening_overlay,
        view.recall_candidate_created,
        view.matched_evidence_signature_key_present,
        view.matched_record_count >= 2,
        view.matched_store_entry_count == view.matched_record_count,
        view.matched_index_entry_count == view.matched_record_count,
        view.matched_strengthening_record_present,
        view.recalled_candidate_pressure > 1.0,
        view.strengthened_candidate_readable_by_recall,
        view.payload_ref_only,
        view.index_not_mutated,
        view.store_not_mutated,
        view.strengthening_record_not_mutated,
        view.recall_wir_projected,
        view.recall_wir_projection_verified,
        projection.wir_operator_id,
        projection.wir_event_id,
        projection.wir_guard_id,
        projection.state_object_count == projection.expected_object_count,
        projection.state_relation_count == projection.expected_relation_count,
        not view.semantic_binding_created,
        not view.semantic_attractor_created,
        not view.stable_semantic_memory_write_performed,
        not view.runtime_pressure_created,
        not view.runtime_decision_influenced,
        not view.runtime_execution_started,
        not view.output_created,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.self_modification_performed,
    ))

    return asdict(SemanticCandidateRecallProbe194Receipt(
        current_version=SEMANTIC_CANDIDATE_RECALL_PROBE_19_4_VERSION,
        source_version=SEMANTIC_CANDIDATE_RECALL_PROBE_19_4_SOURCE_VERSION,
        source_semantic_candidate_strengthening_19_3_ready=source_ready,
        source_store_id=query.source_store_id,
        source_index_id=query.source_index_id,
        source_strengthening_record_id=query.source_strengthening_record_id,
        semantic_candidate_recall_probe_19_4_ready=ready,
        source_store_ready=view.source_store_ready,
        source_index_ready=view.source_index_ready,
        source_strengthening_record_ready=view.source_strengthening_record_ready,
        recall_query_created=view.recall_query_created,
        recall_query_key_kind=view.recall_query_key_kind,
        recall_query_key_present=view.recall_query_key_present,
        recall_guard_checked=view.recall_guard_checked,
        recall_probe_only=view.recall_probe_only,
        recall_reads_index=view.recall_reads_index,
        recall_reads_store_refs=view.recall_reads_store_refs,
        recall_reads_strengthening_overlay=view.recall_reads_strengthening_overlay,
        recall_candidate_created=view.recall_candidate_created,
        matched_evidence_signature_key=candidate.matched_evidence_signature_key,
        matched_evidence_signature_key_present=view.matched_evidence_signature_key_present,
        matched_record_ids=candidate.matched_record_ids,
        matched_store_entry_ids=candidate.matched_store_entry_ids,
        matched_index_entry_ids=candidate.matched_index_entry_ids,
        matched_record_count=view.matched_record_count,
        matched_store_entry_count=view.matched_store_entry_count,
        matched_index_entry_count=view.matched_index_entry_count,
        matched_strengthening_record_id=candidate.matched_strengthening_record_id,
        matched_strengthening_record_present=view.matched_strengthening_record_present,
        recalled_candidate_pressure=view.recalled_candidate_pressure,
        strengthened_candidate_readable_by_recall=view.strengthened_candidate_readable_by_recall,
        payload_ref_only=view.payload_ref_only,
        index_not_mutated=view.index_not_mutated,
        store_not_mutated=view.store_not_mutated,
        strengthening_record_not_mutated=view.strengthening_record_not_mutated,
        recall_wir_projected=view.recall_wir_projected,
        recall_wir_projection_verified=view.recall_wir_projection_verified,
        recall_wir_projection_operator_id=projection.wir_operator_id,
        recall_wir_projection_event_id=projection.wir_event_id,
        recall_wir_projection_guard_id=projection.wir_guard_id,
        recall_wir_projection_state_object_count=projection.state_object_count,
        recall_wir_projection_expected_object_count=projection.expected_object_count,
        recall_wir_projection_state_relation_count=projection.state_relation_count,
        recall_wir_projection_expected_relation_count=projection.expected_relation_count,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        stable_semantic_memory_write_performed=view.stable_semantic_memory_write_performed,
        runtime_pressure_created=view.runtime_pressure_created,
        runtime_decision_influenced=view.runtime_decision_influenced,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        self_modification_performed=view.self_modification_performed,
        close_mode="semantic_candidate_recall_probe_19_4_probe_only_no_runtime_pressure_or_stable_semantics",
    ))


def main() -> None:
    receipt = generate_semantic_candidate_recall_probe_19_4_receipt()
    print("=" * 60)
    print("=== SEMANTIC CANDIDATE RECALL PROBE 19.4 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["semantic_candidate_recall_probe_19_4_ready"]:
        print("SEMANTIC-CANDIDATE-RECALL-PROBE-19.4 PASSED")
    else:
        print("SEMANTIC-CANDIDATE-RECALL-PROBE-19.4 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
