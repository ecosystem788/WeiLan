"""Receipt for WIR-TRAJECTORY-PROJECTION-DYNAMIC-EDGE-EVIDENCE-20.4c."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.multi_step_language_carrier_kernel_run_20_4b import (
    generate_multi_step_language_carrier_kernel_run_20_4b_receipt,
)
from weilan.language_ingress.multi_step_kernel_run import build_20_4b_sample_run
from weilan.wir.trajectory_projection import (
    WIR_TRAJECTORY_PROJECTION_20_4C_SOURCE_VERSION,
    WIR_TRAJECTORY_PROJECTION_20_4C_VERSION,
    build_trajectory_projection_view,
    project_trajectory_to_wir,
    write_raw_dynamic_refs_to_signatures,
)


@dataclass(frozen=True)
class WirTrajectoryProjectionDynamicEdgeEvidence20_4cReceipt:
    version: str
    source_version: str
    source_multi_step_language_carrier_kernel_run_20_4b_ready: bool

    wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready: bool
    trajectory_bundle_wir_object_created: bool
    holder_event_wir_objects_created: bool
    pressure_state_snapshot_wir_objects_created: bool
    support_evidence_wir_objects_created: bool
    dynamic_edge_evidence_wir_objects_created: bool
    dynamic_edge_derived_at_projection_layer: bool
    kernel_internals_not_modified: bool
    raw_dynamic_refs_written_to_trajectory_signature: bool
    trajectory_signature_raw_layers_immutable: bool
    stable_semantic_memory_not_created: bool

    state_object_count: int
    expected_object_count: int
    state_relation_count: int
    expected_relation_count: int
    holder_event_count: int
    pressure_snapshot_count: int
    support_evidence_count: int
    dynamic_edge_count: int
    dump_verifier_passed: bool

    semantic_role_competition_created: bool
    embedding_used: bool
    dynamic_edge_kernel_internal_state_created: bool
    decision_merge_started: bool
    runtime_execution_started: bool
    output_created: bool
    receipt_ready: bool


def build_wir_trajectory_projection_dynamic_edge_evidence_20_4c_sample() -> Dict[str, object]:
    """Build the 20.4c projection sample."""

    source_20_4b_receipt = generate_multi_step_language_carrier_kernel_run_20_4b_receipt()
    source_20_4b_sample = build_20_4b_sample_run()
    trajectory = source_20_4b_sample["source_trajectory"]
    attached_occurrences = source_20_4b_sample["attached_source_occurrences"]
    projected_occurrences = write_raw_dynamic_refs_to_signatures(
        occurrences=attached_occurrences,
        trajectory=trajectory,
    )
    projection = project_trajectory_to_wir(trajectory=trajectory)
    view = build_trajectory_projection_view(
        projection=projection,
        source_multi_step_language_carrier_kernel_run_20_4b_ready=bool(source_20_4b_receipt["receipt_ready"]),
        projected_occurrences=projected_occurrences,
    )
    return {
        "source_20_4b_receipt": source_20_4b_receipt,
        "source_20_4b_sample": source_20_4b_sample,
        "projected_occurrences": projected_occurrences,
        "trajectory_projection": projection,
        "trajectory_projection_view": view,
    }


def generate_wir_trajectory_projection_dynamic_edge_evidence_20_4c_receipt() -> Dict[str, object]:
    """Generate the WIR trajectory projection / DynamicEdgeEvidence receipt."""

    sample = build_wir_trajectory_projection_dynamic_edge_evidence_20_4c_sample()
    source_receipt = sample["source_20_4b_receipt"]
    projection = sample["trajectory_projection"]
    view = sample["trajectory_projection_view"]
    source_ready = bool(source_receipt["receipt_ready"])
    dynamic_edge_kernel_internal_state_created = False
    decision_merge_started = False
    runtime_execution_started = False
    output_created = False
    receipt_ready = all((
        source_ready,
        view.wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready,
        projection.projection_ready,
        projection.trajectory_bundle_wir_object_created,
        projection.holder_event_wir_objects_created,
        projection.pressure_state_snapshot_wir_objects_created,
        projection.support_evidence_wir_objects_created,
        projection.dynamic_edge_evidence_wir_objects_created,
        view.dynamic_edge_derived_at_projection_layer,
        view.kernel_internals_not_modified,
        view.raw_dynamic_refs_written_to_trajectory_signature,
        view.trajectory_signature_raw_layers_immutable,
        view.stable_semantic_memory_not_created,
        not view.semantic_role_competition_created,
        not view.embedding_used,
        not dynamic_edge_kernel_internal_state_created,
        not decision_merge_started,
        not runtime_execution_started,
        not output_created,
    ))
    return asdict(WirTrajectoryProjectionDynamicEdgeEvidence20_4cReceipt(
        version=WIR_TRAJECTORY_PROJECTION_20_4C_VERSION,
        source_version=WIR_TRAJECTORY_PROJECTION_20_4C_SOURCE_VERSION,
        source_multi_step_language_carrier_kernel_run_20_4b_ready=source_ready,
        wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready=view.wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready,
        trajectory_bundle_wir_object_created=projection.trajectory_bundle_wir_object_created,
        holder_event_wir_objects_created=projection.holder_event_wir_objects_created,
        pressure_state_snapshot_wir_objects_created=projection.pressure_state_snapshot_wir_objects_created,
        support_evidence_wir_objects_created=projection.support_evidence_wir_objects_created,
        dynamic_edge_evidence_wir_objects_created=projection.dynamic_edge_evidence_wir_objects_created,
        dynamic_edge_derived_at_projection_layer=view.dynamic_edge_derived_at_projection_layer,
        kernel_internals_not_modified=view.kernel_internals_not_modified,
        raw_dynamic_refs_written_to_trajectory_signature=view.raw_dynamic_refs_written_to_trajectory_signature,
        trajectory_signature_raw_layers_immutable=view.trajectory_signature_raw_layers_immutable,
        stable_semantic_memory_not_created=view.stable_semantic_memory_not_created,
        state_object_count=projection.state_object_count,
        expected_object_count=projection.expected_object_count,
        state_relation_count=projection.state_relation_count,
        expected_relation_count=projection.expected_relation_count,
        holder_event_count=projection.holder_event_count,
        pressure_snapshot_count=projection.pressure_snapshot_count,
        support_evidence_count=projection.support_evidence_count,
        dynamic_edge_count=projection.dynamic_edge_count,
        dump_verifier_passed=projection.dump_verifier_passed,
        semantic_role_competition_created=view.semantic_role_competition_created,
        embedding_used=view.embedding_used,
        dynamic_edge_kernel_internal_state_created=dynamic_edge_kernel_internal_state_created,
        decision_merge_started=decision_merge_started,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        receipt_ready=receipt_ready,
    ))


def main() -> None:
    receipt = generate_wir_trajectory_projection_dynamic_edge_evidence_20_4c_receipt()
    print("=" * 80)
    print("WIR TRAJECTORY PROJECTION DYNAMIC EDGE EVIDENCE 20.4c RECEIPT")
    print("=" * 80)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 80)
    if not receipt["receipt_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
