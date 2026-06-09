"""Receipt for SEMANTIC-PRESSURE-RUNTIME-READ-19.6."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_pressure_candidate_19_5 import (
    build_semantic_pressure_candidate_19_5_sample,
)
from weilan.runtime.semantic_pressure_read import (
    SEMANTIC_PRESSURE_RUNTIME_READ_19_6_SOURCE_VERSION,
    SEMANTIC_PRESSURE_RUNTIME_READ_19_6_VERSION,
    build_semantic_pressure_runtime_read_boundary,
    build_semantic_pressure_runtime_read_guard,
    build_semantic_pressure_runtime_read_record,
    build_semantic_pressure_runtime_read_view,
    project_semantic_pressure_runtime_read_to_wir,
)


@dataclass(frozen=True)
class SemanticPressureRuntimeRead196Receipt:
    current_version: str
    source_version: str
    source_semantic_pressure_candidate_19_5_ready: bool
    source_pressure_candidate_id: str
    source_recall_candidate_id: str
    source_strengthening_record_id: str
    source_evidence_signature_key: str
    semantic_pressure_runtime_read_19_6_ready: bool
    source_pressure_candidate_created: bool
    source_pressure_candidate_value: float
    source_pressure_candidate_cap: float
    source_pressure_candidate_within_cap: bool
    source_future_runtime_read_boundary_defined: bool
    runtime_pressure_read_boundary_created: bool
    runtime_read_guard_checked: bool
    runtime_can_read_semantic_pressure_candidate: bool
    semantic_pressure_candidate_read_by_runtime: bool
    runtime_read_only: bool
    read_pressure_value: float
    pressure_value_visible_to_runtime: bool
    pressure_read_within_cap: bool
    pressure_candidate_not_mutated: bool
    store_not_mutated: bool
    index_not_mutated: bool
    recall_candidate_not_mutated: bool
    runtime_read_wir_projected: bool
    runtime_read_wir_projection_verified: bool
    runtime_read_wir_projection_operator_id: str
    runtime_read_wir_projection_event_id: str
    runtime_read_wir_projection_guard_id: str
    runtime_read_wir_projection_state_object_count: int
    runtime_read_wir_projection_expected_object_count: int
    runtime_read_wir_projection_state_relation_count: int
    runtime_read_wir_projection_expected_relation_count: int
    runtime_pressure_returned: bool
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


def build_semantic_pressure_runtime_read_19_6_sample() -> Dict[str, object]:
    """Build 19.6 runtime read sample from 19.5 semantic pressure candidate."""

    source_sample = build_semantic_pressure_candidate_19_5_sample()
    source_view = source_sample["semantic_pressure_candidate_view"]
    pressure_candidate = source_sample["semantic_pressure_candidate"]
    pressure_candidate_boundary = source_sample["semantic_pressure_candidate_boundary"]
    guard = build_semantic_pressure_runtime_read_guard(
        pressure_candidate=pressure_candidate,
        pressure_boundary=pressure_candidate_boundary,
    )
    boundary = build_semantic_pressure_runtime_read_boundary(
        pressure_candidate=pressure_candidate,
        guard=guard,
    )
    read_record = build_semantic_pressure_runtime_read_record(
        pressure_candidate=pressure_candidate,
        guard=guard,
        boundary=boundary,
    )
    projection = project_semantic_pressure_runtime_read_to_wir(
        read_record=read_record,
        boundary=boundary,
    )
    view = build_semantic_pressure_runtime_read_view(
        guard=guard,
        boundary=boundary,
        read_record=read_record,
        projection=projection,
        source_semantic_pressure_candidate_19_5_ready=bool(
            source_view.semantic_pressure_candidate_ready
        ),
    )
    return {
        "source_semantic_pressure_candidate_19_5_sample": source_sample,
        "semantic_pressure_runtime_read_guard": guard,
        "semantic_pressure_runtime_read_boundary": boundary,
        "semantic_pressure_runtime_read_record": read_record,
        "semantic_pressure_runtime_read_wir_projection": projection,
        "semantic_pressure_runtime_read_view": view,
    }


def generate_semantic_pressure_runtime_read_19_6_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-PRESSURE-RUNTIME-READ-19.6 receipt."""

    sample = build_semantic_pressure_runtime_read_19_6_sample()
    source_sample = sample["source_semantic_pressure_candidate_19_5_sample"]
    source_view = source_sample["semantic_pressure_candidate_view"]
    pressure_candidate = source_sample["semantic_pressure_candidate"]
    read_record = sample["semantic_pressure_runtime_read_record"]
    projection = sample["semantic_pressure_runtime_read_wir_projection"]
    view = sample["semantic_pressure_runtime_read_view"]

    source_ready = bool(source_view.semantic_pressure_candidate_ready)
    ready = all((
        source_ready,
        view.view_ready,
        view.semantic_pressure_runtime_read_ready,
        view.source_pressure_candidate_created,
        view.source_pressure_candidate_value > 1.0,
        view.source_pressure_candidate_cap >= view.source_pressure_candidate_value,
        view.source_pressure_candidate_within_cap,
        view.source_future_runtime_read_boundary_defined,
        view.runtime_pressure_read_boundary_created,
        view.runtime_read_guard_checked,
        view.runtime_can_read_semantic_pressure_candidate,
        view.semantic_pressure_candidate_read_by_runtime,
        view.runtime_read_only,
        view.read_pressure_value == view.source_pressure_candidate_value,
        view.pressure_value_visible_to_runtime,
        view.pressure_read_within_cap,
        view.pressure_candidate_not_mutated,
        view.store_not_mutated,
        view.index_not_mutated,
        view.recall_candidate_not_mutated,
        view.runtime_read_wir_projected,
        view.runtime_read_wir_projection_verified,
        projection.wir_operator_id,
        projection.wir_event_id,
        projection.wir_guard_id,
        projection.state_object_count == projection.expected_object_count,
        projection.state_relation_count == projection.expected_relation_count,
        not view.runtime_pressure_returned,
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

    return asdict(SemanticPressureRuntimeRead196Receipt(
        current_version=SEMANTIC_PRESSURE_RUNTIME_READ_19_6_VERSION,
        source_version=SEMANTIC_PRESSURE_RUNTIME_READ_19_6_SOURCE_VERSION,
        source_semantic_pressure_candidate_19_5_ready=source_ready,
        source_pressure_candidate_id=pressure_candidate.pressure_candidate_id,
        source_recall_candidate_id=pressure_candidate.source_recall_candidate_id,
        source_strengthening_record_id=pressure_candidate.source_strengthening_record_id,
        source_evidence_signature_key=pressure_candidate.source_evidence_signature_key,
        semantic_pressure_runtime_read_19_6_ready=ready,
        source_pressure_candidate_created=view.source_pressure_candidate_created,
        source_pressure_candidate_value=view.source_pressure_candidate_value,
        source_pressure_candidate_cap=view.source_pressure_candidate_cap,
        source_pressure_candidate_within_cap=view.source_pressure_candidate_within_cap,
        source_future_runtime_read_boundary_defined=view.source_future_runtime_read_boundary_defined,
        runtime_pressure_read_boundary_created=view.runtime_pressure_read_boundary_created,
        runtime_read_guard_checked=view.runtime_read_guard_checked,
        runtime_can_read_semantic_pressure_candidate=view.runtime_can_read_semantic_pressure_candidate,
        semantic_pressure_candidate_read_by_runtime=view.semantic_pressure_candidate_read_by_runtime,
        runtime_read_only=view.runtime_read_only,
        read_pressure_value=view.read_pressure_value,
        pressure_value_visible_to_runtime=view.pressure_value_visible_to_runtime,
        pressure_read_within_cap=view.pressure_read_within_cap,
        pressure_candidate_not_mutated=view.pressure_candidate_not_mutated,
        store_not_mutated=view.store_not_mutated,
        index_not_mutated=view.index_not_mutated,
        recall_candidate_not_mutated=view.recall_candidate_not_mutated,
        runtime_read_wir_projected=view.runtime_read_wir_projected,
        runtime_read_wir_projection_verified=view.runtime_read_wir_projection_verified,
        runtime_read_wir_projection_operator_id=projection.wir_operator_id,
        runtime_read_wir_projection_event_id=projection.wir_event_id,
        runtime_read_wir_projection_guard_id=projection.wir_guard_id,
        runtime_read_wir_projection_state_object_count=projection.state_object_count,
        runtime_read_wir_projection_expected_object_count=projection.expected_object_count,
        runtime_read_wir_projection_state_relation_count=projection.state_relation_count,
        runtime_read_wir_projection_expected_relation_count=projection.expected_relation_count,
        runtime_pressure_returned=view.runtime_pressure_returned,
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
        close_mode="semantic_pressure_runtime_read_19_6_read_only_no_runtime_influence_or_stable_semantics",
    ))


def main() -> None:
    receipt = generate_semantic_pressure_runtime_read_19_6_receipt()
    print("=" * 60)
    print("=== SEMANTIC PRESSURE RUNTIME READ 19.6 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["semantic_pressure_runtime_read_19_6_ready"]:
        print("SEMANTIC-PRESSURE-RUNTIME-READ-19.6 PASSED")
    else:
        print("SEMANTIC-PRESSURE-RUNTIME-READ-19.6 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
