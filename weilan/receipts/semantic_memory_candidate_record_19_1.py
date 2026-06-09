"""Receipt for SEMANTIC-MEMORY-CANDIDATE-RECORD-19.1."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_deposition_memory_admission_19_0 import (
    build_semantic_deposition_memory_admission_19_0_sample,
    generate_semantic_deposition_memory_admission_19_0_receipt,
)
from weilan.memory.semantic_candidate import (
    SEMANTIC_MEMORY_CANDIDATE_RECORD_19_1_SOURCE_VERSION,
    SEMANTIC_MEMORY_CANDIDATE_RECORD_19_1_VERSION,
    build_semantic_memory_candidate_record,
    build_semantic_memory_candidate_record_guard,
    build_semantic_memory_candidate_record_view,
    project_semantic_memory_candidate_record_to_wir,
)


@dataclass(frozen=True)
class SemanticMemoryCandidateRecord191Receipt:
    current_version: str
    source_version: str
    source_semantic_deposition_memory_admission_19_0_ready: bool
    source_admission_ref: str
    source_proposal_ref: str
    source_memory_candidate_boundary_ref: str
    source_kernel_trace_ref: str
    source_kernel_next_competition_ref: str
    source_wir_ingress_ref: str
    source_carrier_set_ref: str
    source_q_conservation_ref: str
    source_language_lineage_ref: str
    semantic_memory_candidate_record_19_1_ready: bool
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
    candidate_record_wir_projection_operator_id: str
    candidate_record_wir_projection_event_id: str
    candidate_record_wir_projection_guard_id: str
    candidate_record_wir_projection_state_object_count: int
    candidate_record_wir_projection_expected_object_count: int
    candidate_record_wir_projection_state_relation_count: int
    candidate_record_wir_projection_expected_relation_count: int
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
    close_mode: str


def build_semantic_memory_candidate_record_19_1_sample() -> Dict[str, object]:
    """Build 19.1 semantic memory candidate record sample from 19.0."""

    source_receipt = generate_semantic_deposition_memory_admission_19_0_receipt()
    source_sample = build_semantic_deposition_memory_admission_19_0_sample()
    admission = source_sample["semantic_memory_candidate_admission"]
    guard = build_semantic_memory_candidate_record_guard(admission)
    record = build_semantic_memory_candidate_record(admission, guard)
    projection = project_semantic_memory_candidate_record_to_wir(record=record)
    view = build_semantic_memory_candidate_record_view(
        record=record,
        guard=guard,
        projection=projection,
    )
    return {
        "source_semantic_deposition_memory_admission_19_0_receipt": source_receipt,
        "source_semantic_deposition_memory_admission_19_0_sample": source_sample,
        "semantic_memory_candidate_record_guard": guard,
        "semantic_memory_candidate_record": record,
        "semantic_memory_candidate_record_wir_projection": projection,
        "semantic_memory_candidate_record_view": view,
    }


def generate_semantic_memory_candidate_record_19_1_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-MEMORY-CANDIDATE-RECORD-19.1 receipt."""

    sample = build_semantic_memory_candidate_record_19_1_sample()
    source_receipt = sample["source_semantic_deposition_memory_admission_19_0_receipt"]
    record = sample["semantic_memory_candidate_record"]
    projection = sample["semantic_memory_candidate_record_wir_projection"]
    view = sample["semantic_memory_candidate_record_view"]

    source_semantic_deposition_memory_admission_19_0_ready = bool(
        source_receipt["semantic_deposition_memory_admission_19_0_ready"]
    )
    ready = all((
        source_semantic_deposition_memory_admission_19_0_ready,
        view.view_ready,
        view.semantic_memory_candidate_record_ready,
        view.source_admission_ready,
        view.source_admission_ref_present,
        view.source_proposal_ref_present,
        view.source_kernel_trace_ref_present,
        view.source_wir_ingress_ref_present,
        view.source_carrier_set_ref_present,
        view.source_q_conservation_ref_present,
        view.source_language_lineage_ref_present,
        view.semantic_memory_candidate_record_created,
        view.candidate_record_payload_ref_only,
        view.candidate_record_append_only,
        view.candidate_record_single_record_only,
        view.candidate_record_evidence_count == 1,
        view.candidate_record_initial_strength == 1.0,
        view.candidate_record_wir_projected,
        view.candidate_record_wir_projection_verified,
        projection.wir_operator_id,
        projection.wir_event_id,
        projection.wir_guard_id,
        projection.state_object_count == projection.expected_object_count,
        projection.state_relation_count == projection.expected_relation_count,
        view.memory_record_created,
        not view.memory_store_written,
        not view.memory_index_created,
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

    return asdict(SemanticMemoryCandidateRecord191Receipt(
        current_version=SEMANTIC_MEMORY_CANDIDATE_RECORD_19_1_VERSION,
        source_version=SEMANTIC_MEMORY_CANDIDATE_RECORD_19_1_SOURCE_VERSION,
        source_semantic_deposition_memory_admission_19_0_ready=source_semantic_deposition_memory_admission_19_0_ready,
        source_admission_ref=record.source_admission_id,
        source_proposal_ref=record.source_proposal_id,
        source_memory_candidate_boundary_ref=record.source_memory_candidate_boundary_ref,
        source_kernel_trace_ref=record.source_kernel_trace_ref,
        source_kernel_next_competition_ref=record.source_kernel_next_competition_ref,
        source_wir_ingress_ref=record.source_wir_ingress_ref,
        source_carrier_set_ref=record.source_carrier_set_ref,
        source_q_conservation_ref=record.source_q_conservation_ref,
        source_language_lineage_ref=record.source_language_lineage_ref,
        semantic_memory_candidate_record_19_1_ready=ready,
        source_admission_ref_present=view.source_admission_ref_present,
        source_proposal_ref_present=view.source_proposal_ref_present,
        source_kernel_trace_ref_present=view.source_kernel_trace_ref_present,
        source_wir_ingress_ref_present=view.source_wir_ingress_ref_present,
        source_carrier_set_ref_present=view.source_carrier_set_ref_present,
        source_q_conservation_ref_present=view.source_q_conservation_ref_present,
        source_language_lineage_ref_present=view.source_language_lineage_ref_present,
        semantic_memory_candidate_record_created=view.semantic_memory_candidate_record_created,
        candidate_record_payload_ref_only=view.candidate_record_payload_ref_only,
        candidate_record_append_only=view.candidate_record_append_only,
        candidate_record_single_record_only=view.candidate_record_single_record_only,
        candidate_record_evidence_count=view.candidate_record_evidence_count,
        candidate_record_initial_strength=view.candidate_record_initial_strength,
        candidate_record_wir_projected=view.candidate_record_wir_projected,
        candidate_record_wir_projection_verified=view.candidate_record_wir_projection_verified,
        candidate_record_wir_projection_operator_id=projection.wir_operator_id,
        candidate_record_wir_projection_event_id=projection.wir_event_id,
        candidate_record_wir_projection_guard_id=projection.wir_guard_id,
        candidate_record_wir_projection_state_object_count=projection.state_object_count,
        candidate_record_wir_projection_expected_object_count=projection.expected_object_count,
        candidate_record_wir_projection_state_relation_count=projection.state_relation_count,
        candidate_record_wir_projection_expected_relation_count=projection.expected_relation_count,
        memory_record_created=view.memory_record_created,
        memory_store_written=view.memory_store_written,
        memory_index_created=view.memory_index_created,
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
        close_mode="semantic_memory_candidate_record_19_1_record_only_no_store_index_or_stable_semantics",
    ))


def main() -> None:
    receipt = generate_semantic_memory_candidate_record_19_1_receipt()
    print("=" * 60)
    print("=== SEMANTIC MEMORY CANDIDATE RECORD 19.1 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["semantic_memory_candidate_record_19_1_ready"]:
        print("SEMANTIC-MEMORY-CANDIDATE-RECORD-19.1 PASSED")
    else:
        print("SEMANTIC-MEMORY-CANDIDATE-RECORD-19.1 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
