"""Receipt for SEMANTIC-PRESSURE-CANDIDATE-19.5."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_candidate_recall_probe_19_4 import (
    build_semantic_candidate_recall_probe_19_4_sample,
)
from weilan.memory.semantic_pressure_candidate import (
    SEMANTIC_PRESSURE_CANDIDATE_19_5_SOURCE_VERSION,
    SEMANTIC_PRESSURE_CANDIDATE_19_5_VERSION,
    build_semantic_pressure_candidate,
    build_semantic_pressure_candidate_boundary,
    build_semantic_pressure_candidate_guard,
    build_semantic_pressure_candidate_view,
    project_semantic_pressure_candidate_to_wir,
)


@dataclass(frozen=True)
class SemanticPressureCandidate195Receipt:
    current_version: str
    source_version: str
    source_semantic_candidate_recall_probe_19_4_ready: bool
    source_recall_candidate_id: str
    source_probe_record_id: str
    source_strengthening_record_id: str

    semantic_pressure_candidate_19_5_ready: bool
    source_recall_candidate_created: bool
    source_probe_record_ready: bool
    strengthened_candidate_readable_by_recall: bool
    source_recalled_candidate_pressure: float

    semantic_pressure_candidate_created: bool
    pressure_kind: str
    pressure_candidate_source_is_recall: bool
    pressure_candidate_value: float
    pressure_candidate_cap: float
    pressure_candidate_within_cap: bool
    future_runtime_read_boundary_defined: bool

    payload_ref_only: bool
    append_only: bool
    store_not_mutated: bool
    index_not_mutated: bool
    recall_candidate_not_mutated: bool

    pressure_candidate_wir_projected: bool
    pressure_candidate_wir_projection_verified: bool
    pressure_candidate_wir_projection_operator_id: str
    pressure_candidate_wir_projection_event_id: str
    pressure_candidate_wir_projection_guard_id: str
    pressure_candidate_wir_projection_state_object_count: int
    pressure_candidate_wir_projection_expected_object_count: int
    pressure_candidate_wir_projection_state_relation_count: int
    pressure_candidate_wir_projection_expected_relation_count: int

    runtime_pressure_returned: bool
    runtime_decision_influenced: bool
    runtime_execution_started: bool
    output_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    close_mode: str


def build_semantic_pressure_candidate_19_5_sample() -> Dict[str, object]:
    """Build 19.5 semantic pressure candidate sample from 19.4 recall probe."""

    source_sample = build_semantic_candidate_recall_probe_19_4_sample()

    recall_candidate = source_sample["semantic_candidate_recall_candidate"]
    probe_record = source_sample["semantic_candidate_recall_probe_record"]
    source_view = source_sample["semantic_candidate_recall_view"]

    guard = build_semantic_pressure_candidate_guard(
        recall_candidate=recall_candidate,
        probe_record=probe_record,
    )

    candidate = build_semantic_pressure_candidate(
        recall_candidate=recall_candidate,
        probe_record=probe_record,
        guard=guard,
    )

    boundary = build_semantic_pressure_candidate_boundary(
        candidate=candidate,
    )

    projection = project_semantic_pressure_candidate_to_wir(
        candidate=candidate,
        boundary=boundary,
    )

    view = build_semantic_pressure_candidate_view(
        guard=guard,
        candidate=candidate,
        boundary=boundary,
        projection=projection,
        source_semantic_candidate_recall_probe_19_4_ready=bool(
            source_view.semantic_candidate_recall_probe_ready
        ),
    )

    return {
        "source_semantic_candidate_recall_probe_19_4_sample": source_sample,
        "semantic_pressure_candidate_guard": guard,
        "semantic_pressure_candidate": candidate,
        "semantic_pressure_candidate_boundary": boundary,
        "semantic_pressure_candidate_wir_projection": projection,
        "semantic_pressure_candidate_view": view,
    }


def generate_semantic_pressure_candidate_19_5_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-PRESSURE-CANDIDATE-19.5 receipt."""

    sample = build_semantic_pressure_candidate_19_5_sample()
    source_sample = sample["source_semantic_candidate_recall_probe_19_4_sample"]
    source_view = source_sample["semantic_candidate_recall_view"]
    guard = sample["semantic_pressure_candidate_guard"]
    candidate = sample["semantic_pressure_candidate"]
    boundary = sample["semantic_pressure_candidate_boundary"]
    projection = sample["semantic_pressure_candidate_wir_projection"]
    view = sample["semantic_pressure_candidate_view"]

    source_ready = bool(source_view.semantic_candidate_recall_probe_ready)
    ready = all((
        source_ready,
        view.view_ready,
        view.semantic_pressure_candidate_ready,
        view.source_recall_candidate_created,
        view.source_probe_record_ready,
        view.strengthened_candidate_readable_by_recall,
        view.source_recalled_candidate_pressure > 1.0,
        view.semantic_pressure_candidate_created,
        view.pressure_kind == "recalled_semantic_candidate_pressure",
        view.pressure_candidate_source_is_recall,
        view.pressure_candidate_value == view.source_recalled_candidate_pressure,
        view.pressure_candidate_cap == 1.5,
        view.pressure_candidate_within_cap,
        view.future_runtime_read_boundary_defined,
        view.payload_ref_only,
        view.append_only,
        view.store_not_mutated,
        view.index_not_mutated,
        view.recall_candidate_not_mutated,
        view.pressure_candidate_wir_projected,
        view.pressure_candidate_wir_projection_verified,
        projection.wir_operator_id,
        projection.wir_event_id,
        projection.wir_guard_id,
        projection.state_object_count == projection.expected_object_count,
        projection.state_relation_count == projection.expected_relation_count,
        not view.runtime_pressure_returned,
        not view.runtime_decision_influenced,
        not view.runtime_execution_started,
        not view.output_created,
        not view.semantic_binding_created,
        not view.semantic_attractor_created,
        not view.stable_semantic_memory_write_performed,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.self_modification_performed,
    ))

    return asdict(SemanticPressureCandidate195Receipt(
        current_version=SEMANTIC_PRESSURE_CANDIDATE_19_5_VERSION,
        source_version=SEMANTIC_PRESSURE_CANDIDATE_19_5_SOURCE_VERSION,
        source_semantic_candidate_recall_probe_19_4_ready=source_ready,
        source_recall_candidate_id=candidate.source_recall_candidate_id,
        source_probe_record_id=candidate.source_probe_record_id,
        source_strengthening_record_id=candidate.source_strengthening_record_id,
        semantic_pressure_candidate_19_5_ready=ready,
        source_recall_candidate_created=view.source_recall_candidate_created,
        source_probe_record_ready=view.source_probe_record_ready,
        strengthened_candidate_readable_by_recall=view.strengthened_candidate_readable_by_recall,
        source_recalled_candidate_pressure=view.source_recalled_candidate_pressure,
        semantic_pressure_candidate_created=view.semantic_pressure_candidate_created,
        pressure_kind=view.pressure_kind,
        pressure_candidate_source_is_recall=view.pressure_candidate_source_is_recall,
        pressure_candidate_value=view.pressure_candidate_value,
        pressure_candidate_cap=view.pressure_candidate_cap,
        pressure_candidate_within_cap=view.pressure_candidate_within_cap,
        future_runtime_read_boundary_defined=view.future_runtime_read_boundary_defined,
        payload_ref_only=view.payload_ref_only,
        append_only=view.append_only,
        store_not_mutated=view.store_not_mutated,
        index_not_mutated=view.index_not_mutated,
        recall_candidate_not_mutated=view.recall_candidate_not_mutated,
        pressure_candidate_wir_projected=view.pressure_candidate_wir_projected,
        pressure_candidate_wir_projection_verified=view.pressure_candidate_wir_projection_verified,
        pressure_candidate_wir_projection_operator_id=projection.wir_operator_id,
        pressure_candidate_wir_projection_event_id=projection.wir_event_id,
        pressure_candidate_wir_projection_guard_id=projection.wir_guard_id,
        pressure_candidate_wir_projection_state_object_count=projection.state_object_count,
        pressure_candidate_wir_projection_expected_object_count=projection.expected_object_count,
        pressure_candidate_wir_projection_state_relation_count=projection.state_relation_count,
        pressure_candidate_wir_projection_expected_relation_count=projection.expected_relation_count,
        runtime_pressure_returned=view.runtime_pressure_returned,
        runtime_decision_influenced=view.runtime_decision_influenced,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        stable_semantic_memory_write_performed=view.stable_semantic_memory_write_performed,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        self_modification_performed=view.self_modification_performed,
        close_mode="semantic_pressure_candidate_19_5_candidate_only_no_runtime_return_or_stable_semantics",
    ))


def main() -> None:
    receipt = generate_semantic_pressure_candidate_19_5_receipt()
    print("=" * 60)
    print("=== SEMANTIC PRESSURE CANDIDATE 19.5 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["semantic_pressure_candidate_19_5_ready"]:
        print("SEMANTIC-PRESSURE-CANDIDATE-19.5 PASSED")
    else:
        print("SEMANTIC-PRESSURE-CANDIDATE-19.5 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
