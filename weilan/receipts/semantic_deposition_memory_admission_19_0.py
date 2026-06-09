"""Receipt for SEMANTIC-DEPOSITION-MEMORY-ADMISSION-19.0."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_deposition_proposal_18_5 import (
    build_semantic_deposition_proposal_18_5_sample,
    generate_semantic_deposition_proposal_18_5_receipt,
)
from weilan.semantic_deposition.memory_admission import (
    SEMANTIC_DEPOSITION_MEMORY_ADMISSION_19_0_SOURCE_VERSION,
    SEMANTIC_DEPOSITION_MEMORY_ADMISSION_19_0_VERSION,
    build_semantic_deposition_memory_admission_guard,
    build_semantic_deposition_memory_admission_source,
    build_semantic_deposition_memory_admission_view,
    build_semantic_memory_candidate_admission,
    project_semantic_deposition_memory_admission_to_wir,
)


@dataclass(frozen=True)
class SemanticDepositionMemoryAdmission190Receipt:
    current_version: str
    source_version: str
    source_semantic_deposition_proposal_18_5_ready: bool
    source_proposal_ref: str
    source_memory_candidate_boundary_ref: str
    source_observation_ref: str
    source_wir_ingress_ref: str
    source_carrier_set_ref: str
    source_kernel_trace_ref: str
    source_kernel_next_competition_ref: str
    source_q_conservation_ref: str
    source_language_lineage_ref: str
    source_proposal_wir_operator_ref: str
    source_proposal_wir_event_ref: str
    source_proposal_wir_guard_ref: str
    semantic_deposition_memory_admission_19_0_ready: bool
    source_proposal_ref_present: bool
    source_memory_candidate_boundary_defined: bool
    source_kernel_trace_ref_present: bool
    source_wir_ingress_ref_present: bool
    source_carrier_set_ref_present: bool
    source_q_conservation_ref_present: bool
    source_language_lineage_ref_present: bool
    semantic_memory_candidate_admission_created: bool
    admission_payload_ref_only: bool
    admission_append_only_required: bool
    admission_wir_projected: bool
    admission_wir_projection_verified: bool
    admission_wir_projection_operator_id: str
    admission_wir_projection_event_id: str
    admission_wir_projection_guard_id: str
    admission_wir_projection_state_object_count: int
    admission_wir_projection_expected_object_count: int
    admission_wir_projection_state_relation_count: int
    admission_wir_projection_expected_relation_count: int
    memory_record_created: bool
    memory_store_written: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    memory_write_performed: bool
    recall_started: bool
    runtime_execution_started: bool
    output_created: bool
    feedback_controller_started: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    close_mode: str


def build_semantic_deposition_memory_admission_19_0_sample() -> Dict[str, object]:
    """Build 19.0 semantic deposition memory admission sample from 18.5."""

    source_receipt = generate_semantic_deposition_proposal_18_5_receipt()
    source_sample = build_semantic_deposition_proposal_18_5_sample()
    proposal = source_sample["semantic_deposition_proposal"]
    proposal_projection = source_sample["semantic_deposition_proposal_wir_projection"]
    proposal_guard = source_sample["semantic_deposition_proposal_guard"]
    source = build_semantic_deposition_memory_admission_source(
        proposal=proposal,
        projection=proposal_projection,
        guard=proposal_guard,
        source_semantic_deposition_proposal_ready=bool(
            source_receipt["semantic_deposition_proposal_ready"]
        ),
    )
    guard = build_semantic_deposition_memory_admission_guard(source)
    admission = build_semantic_memory_candidate_admission(source, guard)
    projection = project_semantic_deposition_memory_admission_to_wir(admission=admission)
    view = build_semantic_deposition_memory_admission_view(
        admission=admission,
        guard=guard,
        projection=projection,
    )
    return {
        "source_semantic_deposition_proposal_18_5_receipt": source_receipt,
        "source_semantic_deposition_proposal_18_5_sample": source_sample,
        "semantic_deposition_memory_admission_source": source,
        "semantic_deposition_memory_admission_guard": guard,
        "semantic_memory_candidate_admission": admission,
        "semantic_deposition_memory_admission_wir_projection": projection,
        "semantic_deposition_memory_admission_view": view,
    }


def generate_semantic_deposition_memory_admission_19_0_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-DEPOSITION-MEMORY-ADMISSION-19.0 receipt."""

    sample = build_semantic_deposition_memory_admission_19_0_sample()
    source_receipt = sample["source_semantic_deposition_proposal_18_5_receipt"]
    source = sample["semantic_deposition_memory_admission_source"]
    projection = sample["semantic_deposition_memory_admission_wir_projection"]
    view = sample["semantic_deposition_memory_admission_view"]

    source_semantic_deposition_proposal_18_5_ready = bool(
        source_receipt["semantic_deposition_proposal_ready"]
    )
    ready = all((
        source_semantic_deposition_proposal_18_5_ready,
        view.view_ready,
        view.semantic_deposition_memory_admission_ready,
        view.source_semantic_deposition_proposal_ready,
        view.source_proposal_ref_present,
        view.source_memory_candidate_boundary_defined,
        view.source_kernel_trace_ref_present,
        view.source_wir_ingress_ref_present,
        view.source_carrier_set_ref_present,
        view.source_q_conservation_ref_present,
        view.source_language_lineage_ref_present,
        view.semantic_memory_candidate_admission_created,
        view.admission_payload_ref_only,
        view.admission_append_only_required,
        view.admission_wir_projected,
        view.admission_wir_projection_verified,
        projection.wir_operator_id,
        projection.wir_event_id,
        projection.wir_guard_id,
        projection.state_object_count == projection.expected_object_count,
        projection.state_relation_count == projection.expected_relation_count,
        not view.memory_record_created,
        not view.memory_store_written,
        not view.semantic_binding_created,
        not view.semantic_attractor_created,
        not view.stable_semantic_memory_write_performed,
        not view.memory_write_performed,
        not view.recall_started,
        not view.runtime_execution_started,
        not view.output_created,
        not view.feedback_controller_started,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.self_modification_performed,
    ))

    return asdict(SemanticDepositionMemoryAdmission190Receipt(
        current_version=SEMANTIC_DEPOSITION_MEMORY_ADMISSION_19_0_VERSION,
        source_version=SEMANTIC_DEPOSITION_MEMORY_ADMISSION_19_0_SOURCE_VERSION,
        source_semantic_deposition_proposal_18_5_ready=source_semantic_deposition_proposal_18_5_ready,
        source_proposal_ref=source.source_proposal_ref,
        source_memory_candidate_boundary_ref=source.source_memory_candidate_boundary_ref,
        source_observation_ref=source.source_observation_ref,
        source_wir_ingress_ref=source.source_wir_ingress_ref,
        source_carrier_set_ref=source.source_carrier_set_ref,
        source_kernel_trace_ref=source.source_kernel_trace_ref,
        source_kernel_next_competition_ref=source.source_kernel_next_competition_ref,
        source_q_conservation_ref=source.source_q_conservation_ref,
        source_language_lineage_ref=source.source_language_lineage_ref,
        source_proposal_wir_operator_ref=source.source_proposal_wir_operator_ref,
        source_proposal_wir_event_ref=source.source_proposal_wir_event_ref,
        source_proposal_wir_guard_ref=source.source_proposal_wir_guard_ref,
        semantic_deposition_memory_admission_19_0_ready=ready,
        source_proposal_ref_present=view.source_proposal_ref_present,
        source_memory_candidate_boundary_defined=view.source_memory_candidate_boundary_defined,
        source_kernel_trace_ref_present=view.source_kernel_trace_ref_present,
        source_wir_ingress_ref_present=view.source_wir_ingress_ref_present,
        source_carrier_set_ref_present=view.source_carrier_set_ref_present,
        source_q_conservation_ref_present=view.source_q_conservation_ref_present,
        source_language_lineage_ref_present=view.source_language_lineage_ref_present,
        semantic_memory_candidate_admission_created=view.semantic_memory_candidate_admission_created,
        admission_payload_ref_only=view.admission_payload_ref_only,
        admission_append_only_required=view.admission_append_only_required,
        admission_wir_projected=view.admission_wir_projected,
        admission_wir_projection_verified=view.admission_wir_projection_verified,
        admission_wir_projection_operator_id=projection.wir_operator_id,
        admission_wir_projection_event_id=projection.wir_event_id,
        admission_wir_projection_guard_id=projection.wir_guard_id,
        admission_wir_projection_state_object_count=projection.state_object_count,
        admission_wir_projection_expected_object_count=projection.expected_object_count,
        admission_wir_projection_state_relation_count=projection.state_relation_count,
        admission_wir_projection_expected_relation_count=projection.expected_relation_count,
        memory_record_created=view.memory_record_created,
        memory_store_written=view.memory_store_written,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        stable_semantic_memory_write_performed=view.stable_semantic_memory_write_performed,
        memory_write_performed=view.memory_write_performed,
        recall_started=view.recall_started,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        feedback_controller_started=view.feedback_controller_started,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        self_modification_performed=view.self_modification_performed,
        close_mode="semantic_deposition_memory_admission_19_0_admission_only_no_record_or_stable_semantics",
    ))


def main() -> None:
    receipt = generate_semantic_deposition_memory_admission_19_0_receipt()
    print("=" * 60)
    print("=== SEMANTIC DEPOSITION MEMORY ADMISSION 19.0 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["semantic_deposition_memory_admission_19_0_ready"]:
        print("SEMANTIC-DEPOSITION-MEMORY-ADMISSION-19.0 PASSED")
    else:
        print("SEMANTIC-DEPOSITION-MEMORY-ADMISSION-19.0 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
