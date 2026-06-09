"""Receipt for SEMANTIC-CANDIDATE-STRENGTHENING-19.3."""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from weilan.receipts.semantic_candidate_store_index_19_2 import (
    build_semantic_candidate_store_index_19_2_sample,
    generate_semantic_candidate_store_index_19_2_receipt,
)
from weilan.memory.semantic_candidate_strengthening import (
    SEMANTIC_CANDIDATE_STRENGTHENING_19_3_SOURCE_VERSION,
    SEMANTIC_CANDIDATE_STRENGTHENING_19_3_VERSION,
    build_semantic_candidate_strengthening_guard,
    build_semantic_candidate_strengthening_record,
    build_semantic_candidate_strengthening_view,
    project_semantic_candidate_strengthening_to_wir,
    select_semantic_candidate_repeated_trace_group,
)


@dataclass(frozen=True)
class SemanticCandidateStrengthening193Receipt:
    current_version: str
    source_version: str
    source_semantic_candidate_store_index_19_2_ready: bool
    source_store_id: str
    source_index_id: str
    source_repeated_trace_group_id: str
    semantic_candidate_strengthening_19_3_ready: bool
    source_store_ready: bool
    source_index_ready: bool
    same_evidence_signature_group_detected: bool
    repeated_trace_group_detected: bool
    repeated_trace_count: int
    min_repeated_trace_required: int
    repeated_trace_min_count_met: bool
    member_record_ids: Tuple[str, ...]
    member_store_entry_ids: Tuple[str, ...]
    member_index_entry_ids: Tuple[str, ...]
    member_record_ids_present: bool
    member_store_entry_ids_present: bool
    member_index_entry_ids_present: bool
    target_evidence_signature_key: str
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
    strengthening_wir_projection_operator_id: str
    strengthening_wir_projection_event_id: str
    strengthening_wir_projection_guard_id: str
    strengthening_wir_projection_state_object_count: int
    strengthening_wir_projection_expected_object_count: int
    strengthening_wir_projection_state_relation_count: int
    strengthening_wir_projection_expected_relation_count: int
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


def build_semantic_candidate_strengthening_19_3_sample() -> Dict[str, object]:
    """Build 19.3 strengthening sample from 19.2 store/index."""

    source_receipt = generate_semantic_candidate_store_index_19_2_receipt()
    source_sample = build_semantic_candidate_store_index_19_2_sample()
    store = source_sample["semantic_candidate_store"]
    candidate_index = source_sample["semantic_candidate_index"]
    group = select_semantic_candidate_repeated_trace_group(
        store=store,
        index=candidate_index,
    )
    guard = build_semantic_candidate_strengthening_guard(
        store=store,
        index=candidate_index,
        group=group,
    )
    record = build_semantic_candidate_strengthening_record(
        group=group,
        guard=guard,
    )
    projection = project_semantic_candidate_strengthening_to_wir(record=record)
    view = build_semantic_candidate_strengthening_view(
        guard=guard,
        record=record,
        projection=projection,
        source_semantic_candidate_store_index_19_2_ready=bool(
            source_receipt["semantic_candidate_store_index_19_2_ready"]
        ),
    )
    return {
        "source_semantic_candidate_store_index_19_2_receipt": source_receipt,
        "source_semantic_candidate_store_index_19_2_sample": source_sample,
        "semantic_candidate_repeated_trace_group": group,
        "semantic_candidate_strengthening_guard": guard,
        "semantic_candidate_strengthening_record": record,
        "semantic_candidate_strengthening_wir_projection": projection,
        "semantic_candidate_strengthening_view": view,
    }


def generate_semantic_candidate_strengthening_19_3_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-CANDIDATE-STRENGTHENING-19.3 receipt."""

    sample = build_semantic_candidate_strengthening_19_3_sample()
    source_receipt = sample["source_semantic_candidate_store_index_19_2_receipt"]
    group = sample["semantic_candidate_repeated_trace_group"]
    record = sample["semantic_candidate_strengthening_record"]
    projection = sample["semantic_candidate_strengthening_wir_projection"]
    view = sample["semantic_candidate_strengthening_view"]

    source_ready = bool(source_receipt["semantic_candidate_store_index_19_2_ready"])
    ready = all((
        source_ready,
        view.view_ready,
        view.semantic_candidate_strengthening_ready,
        view.source_store_ready,
        view.source_index_ready,
        view.same_evidence_signature_group_detected,
        view.repeated_trace_group_detected,
        view.repeated_trace_count >= view.min_repeated_trace_required,
        view.repeated_trace_min_count_met,
        view.member_record_ids_present,
        view.member_store_entry_ids_present,
        view.member_index_entry_ids_present,
        view.target_evidence_signature_key_present,
        view.semantic_candidate_strengthening_record_created,
        view.strengthening_kind == "repeated_trace_pressure",
        view.base_candidate_pressure == 1.0,
        view.strengthening_delta > 0.0,
        view.candidate_pressure_after_strengthening > view.base_candidate_pressure,
        view.candidate_pressure_increased,
        view.payload_ref_only,
        view.append_only,
        not view.original_records_mutated,
        not view.original_store_mutated,
        not view.original_index_mutated,
        not view.memory_store_rewritten,
        not view.memory_index_rebuilt,
        view.strengthening_wir_projected,
        view.strengthening_wir_projection_verified,
        projection.wir_operator_id,
        projection.wir_event_id,
        projection.wir_guard_id,
        projection.state_object_count == projection.expected_object_count,
        projection.state_relation_count == projection.expected_relation_count,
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

    return asdict(SemanticCandidateStrengthening193Receipt(
        current_version=SEMANTIC_CANDIDATE_STRENGTHENING_19_3_VERSION,
        source_version=SEMANTIC_CANDIDATE_STRENGTHENING_19_3_SOURCE_VERSION,
        source_semantic_candidate_store_index_19_2_ready=source_ready,
        source_store_id=record.source_store_id,
        source_index_id=record.source_index_id,
        source_repeated_trace_group_id=record.source_group_id,
        semantic_candidate_strengthening_19_3_ready=ready,
        source_store_ready=view.source_store_ready,
        source_index_ready=view.source_index_ready,
        same_evidence_signature_group_detected=view.same_evidence_signature_group_detected,
        repeated_trace_group_detected=view.repeated_trace_group_detected,
        repeated_trace_count=view.repeated_trace_count,
        min_repeated_trace_required=view.min_repeated_trace_required,
        repeated_trace_min_count_met=view.repeated_trace_min_count_met,
        member_record_ids=group.member_record_ids,
        member_store_entry_ids=group.member_store_entry_ids,
        member_index_entry_ids=group.member_index_entry_ids,
        member_record_ids_present=view.member_record_ids_present,
        member_store_entry_ids_present=view.member_store_entry_ids_present,
        member_index_entry_ids_present=view.member_index_entry_ids_present,
        target_evidence_signature_key=record.target_evidence_signature_key,
        target_evidence_signature_key_present=view.target_evidence_signature_key_present,
        semantic_candidate_strengthening_record_created=view.semantic_candidate_strengthening_record_created,
        strengthening_kind=view.strengthening_kind,
        base_candidate_pressure=view.base_candidate_pressure,
        strengthening_delta=view.strengthening_delta,
        candidate_pressure_after_strengthening=view.candidate_pressure_after_strengthening,
        candidate_pressure_increased=view.candidate_pressure_increased,
        payload_ref_only=view.payload_ref_only,
        append_only=view.append_only,
        original_records_mutated=view.original_records_mutated,
        original_store_mutated=view.original_store_mutated,
        original_index_mutated=view.original_index_mutated,
        memory_store_rewritten=view.memory_store_rewritten,
        memory_index_rebuilt=view.memory_index_rebuilt,
        strengthening_wir_projected=view.strengthening_wir_projected,
        strengthening_wir_projection_verified=view.strengthening_wir_projection_verified,
        strengthening_wir_projection_operator_id=projection.wir_operator_id,
        strengthening_wir_projection_event_id=projection.wir_event_id,
        strengthening_wir_projection_guard_id=projection.wir_guard_id,
        strengthening_wir_projection_state_object_count=projection.state_object_count,
        strengthening_wir_projection_expected_object_count=projection.expected_object_count,
        strengthening_wir_projection_state_relation_count=projection.state_relation_count,
        strengthening_wir_projection_expected_relation_count=projection.expected_relation_count,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        stable_semantic_memory_write_performed=view.stable_semantic_memory_write_performed,
        recall_started=view.recall_started,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        self_modification_performed=view.self_modification_performed,
        close_mode="semantic_candidate_strengthening_19_3_repeated_trace_overlay_no_recall_or_stable_semantics",
    ))


def main() -> None:
    receipt = generate_semantic_candidate_strengthening_19_3_receipt()
    print("=" * 60)
    print("=== SEMANTIC CANDIDATE STRENGTHENING 19.3 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["semantic_candidate_strengthening_19_3_ready"]:
        print("SEMANTIC-CANDIDATE-STRENGTHENING-19.3 PASSED")
    else:
        print("SEMANTIC-CANDIDATE-STRENGTHENING-19.3 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
