"""Receipt for SEMANTIC-PRESSURE-RUNTIME-INFLUENCE-19.7."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_pressure_runtime_read_19_6 import (
    build_semantic_pressure_runtime_read_19_6_sample,
)
from weilan.runtime.semantic_pressure_influence import (
    SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_SOURCE_VERSION,
    SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_VERSION,
    build_semantic_pressure_runtime_influence_boundary,
    build_semantic_pressure_runtime_influence_candidate,
    build_semantic_pressure_runtime_influence_guard,
    build_semantic_pressure_runtime_influence_view,
    project_semantic_pressure_runtime_influence_to_wir,
)


@dataclass(frozen=True)
class SemanticPressureRuntimeInfluence197Receipt:
    current_version: str
    source_version: str
    source_semantic_pressure_runtime_read_19_6_ready: bool
    source_runtime_read_record_id: str
    source_pressure_candidate_id: str
    source_recall_candidate_id: str
    source_strengthening_record_id: str
    source_evidence_signature_key: str

    semantic_pressure_runtime_influence_19_7_ready: bool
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
    influence_candidate_wir_projection_operator_id: str
    influence_candidate_wir_projection_event_id: str
    influence_candidate_wir_projection_guard_id: str
    influence_candidate_wir_projection_state_object_count: int
    influence_candidate_wir_projection_expected_object_count: int
    influence_candidate_wir_projection_state_relation_count: int
    influence_candidate_wir_projection_expected_relation_count: int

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
    close_mode: str


def build_semantic_pressure_runtime_influence_19_7_sample() -> Dict[str, object]:
    """Build 19.7 runtime influence candidate sample from 19.6 runtime read."""

    source_sample = build_semantic_pressure_runtime_read_19_6_sample()

    source_view = source_sample["semantic_pressure_runtime_read_view"]
    read_record = source_sample["semantic_pressure_runtime_read_record"]
    read_boundary = source_sample["semantic_pressure_runtime_read_boundary"]

    guard = build_semantic_pressure_runtime_influence_guard(
        read_record=read_record,
        read_boundary=read_boundary,
    )

    candidate = build_semantic_pressure_runtime_influence_candidate(
        read_record=read_record,
        guard=guard,
    )

    boundary = build_semantic_pressure_runtime_influence_boundary(
        influence_candidate=candidate,
    )

    projection = project_semantic_pressure_runtime_influence_to_wir(
        influence_candidate=candidate,
        boundary=boundary,
    )

    view = build_semantic_pressure_runtime_influence_view(
        guard=guard,
        influence_candidate=candidate,
        boundary=boundary,
        projection=projection,
        source_semantic_pressure_runtime_read_19_6_ready=bool(
            source_view.semantic_pressure_runtime_read_ready
        ),
    )

    return {
        "source_semantic_pressure_runtime_read_19_6_sample": source_sample,
        "semantic_pressure_runtime_influence_guard": guard,
        "semantic_pressure_runtime_influence_candidate": candidate,
        "semantic_pressure_runtime_influence_boundary": boundary,
        "semantic_pressure_runtime_influence_wir_projection": projection,
        "semantic_pressure_runtime_influence_view": view,
    }


def generate_semantic_pressure_runtime_influence_19_7_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-PRESSURE-RUNTIME-INFLUENCE-19.7 receipt."""

    sample = build_semantic_pressure_runtime_influence_19_7_sample()
    source_sample = sample["source_semantic_pressure_runtime_read_19_6_sample"]
    source_view = source_sample["semantic_pressure_runtime_read_view"]
    read_record = source_sample["semantic_pressure_runtime_read_record"]
    candidate = sample["semantic_pressure_runtime_influence_candidate"]
    projection = sample["semantic_pressure_runtime_influence_wir_projection"]
    view = sample["semantic_pressure_runtime_influence_view"]

    source_ready = bool(source_view.semantic_pressure_runtime_read_ready)
    ready = all((
        source_ready,
        view.view_ready,
        view.semantic_pressure_runtime_influence_ready,
        view.source_runtime_read_record_ready,
        view.source_pressure_read_within_cap,
        view.source_runtime_read_only,
        view.source_semantic_pressure_candidate_read_by_runtime,
        view.runtime_influence_candidate_created,
        view.semantic_pressure_read_converted_to_influence_candidate,
        view.influence_kind == "semantic_pressure_runtime_influence_candidate",
        view.influence_candidate_source_is_runtime_read,
        view.influence_candidate_value == view.source_read_pressure_value,
        view.influence_candidate_cap == 1.5,
        view.influence_candidate_within_cap,
        view.future_runtime_decision_merge_boundary_defined,
        view.payload_ref_only,
        view.append_only,
        view.runtime_read_record_not_mutated,
        view.pressure_candidate_not_mutated,
        view.store_not_mutated,
        view.index_not_mutated,
        view.recall_candidate_not_mutated,
        view.influence_candidate_wir_projected,
        view.influence_candidate_wir_projection_verified,
        projection.wir_operator_id,
        projection.wir_event_id,
        projection.wir_guard_id,
        projection.state_object_count == projection.expected_object_count,
        projection.state_relation_count == projection.expected_relation_count,
        not view.runtime_decision_influenced,
        not view.runtime_decision_finalized,
        not view.runtime_execution_started,
        not view.output_created,
        not view.semantic_binding_created,
        not view.semantic_attractor_created,
        not view.stable_semantic_memory_write_performed,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.self_modification_performed,
    ))

    return asdict(SemanticPressureRuntimeInfluence197Receipt(
        current_version=SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_VERSION,
        source_version=SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_SOURCE_VERSION,
        source_semantic_pressure_runtime_read_19_6_ready=source_ready,
        source_runtime_read_record_id=read_record.runtime_read_record_id,
        source_pressure_candidate_id=candidate.source_pressure_candidate_id,
        source_recall_candidate_id=candidate.source_recall_candidate_id,
        source_strengthening_record_id=candidate.source_strengthening_record_id,
        source_evidence_signature_key=candidate.source_evidence_signature_key,
        semantic_pressure_runtime_influence_19_7_ready=ready,
        source_runtime_read_record_ready=view.source_runtime_read_record_ready,
        source_pressure_candidate_value=view.source_pressure_candidate_value,
        source_read_pressure_value=view.source_read_pressure_value,
        source_pressure_read_within_cap=view.source_pressure_read_within_cap,
        source_runtime_read_only=view.source_runtime_read_only,
        source_semantic_pressure_candidate_read_by_runtime=view.source_semantic_pressure_candidate_read_by_runtime,
        runtime_influence_candidate_created=view.runtime_influence_candidate_created,
        semantic_pressure_read_converted_to_influence_candidate=view.semantic_pressure_read_converted_to_influence_candidate,
        influence_kind=view.influence_kind,
        influence_candidate_source_is_runtime_read=view.influence_candidate_source_is_runtime_read,
        influence_candidate_value=view.influence_candidate_value,
        influence_candidate_cap=view.influence_candidate_cap,
        influence_candidate_within_cap=view.influence_candidate_within_cap,
        future_runtime_decision_merge_boundary_defined=view.future_runtime_decision_merge_boundary_defined,
        payload_ref_only=view.payload_ref_only,
        append_only=view.append_only,
        runtime_read_record_not_mutated=view.runtime_read_record_not_mutated,
        pressure_candidate_not_mutated=view.pressure_candidate_not_mutated,
        store_not_mutated=view.store_not_mutated,
        index_not_mutated=view.index_not_mutated,
        recall_candidate_not_mutated=view.recall_candidate_not_mutated,
        influence_candidate_wir_projected=view.influence_candidate_wir_projected,
        influence_candidate_wir_projection_verified=view.influence_candidate_wir_projection_verified,
        influence_candidate_wir_projection_operator_id=projection.wir_operator_id,
        influence_candidate_wir_projection_event_id=projection.wir_event_id,
        influence_candidate_wir_projection_guard_id=projection.wir_guard_id,
        influence_candidate_wir_projection_state_object_count=projection.state_object_count,
        influence_candidate_wir_projection_expected_object_count=projection.expected_object_count,
        influence_candidate_wir_projection_state_relation_count=projection.state_relation_count,
        influence_candidate_wir_projection_expected_relation_count=projection.expected_relation_count,
        runtime_decision_influenced=view.runtime_decision_influenced,
        runtime_decision_finalized=view.runtime_decision_finalized,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        stable_semantic_memory_write_performed=view.stable_semantic_memory_write_performed,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        self_modification_performed=view.self_modification_performed,
        close_mode="semantic_pressure_runtime_influence_19_7_candidate_only_no_decision_finalize_or_stable_semantics",
    ))


def main() -> None:
    receipt = generate_semantic_pressure_runtime_influence_19_7_receipt()
    print("=" * 60)
    print("=== SEMANTIC PRESSURE RUNTIME INFLUENCE 19.7 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["semantic_pressure_runtime_influence_19_7_ready"]:
        print("SEMANTIC-PRESSURE-RUNTIME-INFLUENCE-19.7 PASSED")
    else:
        print("SEMANTIC-PRESSURE-RUNTIME-INFLUENCE-19.7 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
