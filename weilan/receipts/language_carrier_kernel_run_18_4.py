"""Receipt for LANGUAGE-CARRIER-KERNEL-RUN-18.4."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.language_ingress.kernel_run import (
    LANGUAGE_CARRIER_KERNEL_RUN_18_4_SOURCE_VERSION,
    LANGUAGE_CARRIER_KERNEL_RUN_18_4_VERSION,
    build_language_carrier_kernel_run_guard,
    build_language_carrier_kernel_run_view,
    project_language_kernel_run_to_wir,
    run_kernel_from_language_carriers,
)
from weilan.receipts.language_carrier_builder_18_3 import (
    build_language_carrier_builder_18_3_sample,
    generate_language_carrier_builder_18_3_receipt,
)


@dataclass(frozen=True)
class LanguageCarrierKernelRun184Receipt:
    current_version: str
    source_version: str
    source_language_carrier_builder_18_3_ready: bool
    source_carrier_set_id: str
    language_carrier_kernel_run_ready: bool
    language_carriers_enter_kernel: bool
    kernel_competition_created: bool
    kernel_transition_from_language_carriers_created: bool
    kernel_next_competition_evidence_created: bool
    kernel_collapse_regroup_applied: bool
    kernel_q_conserved: bool
    kernel_void_boundary_valid: bool
    kernel_observation_projected_to_wir: bool
    kernel_wir_projection_dump_verifier_passed: bool
    kernel_wir_projection_operator_id: str
    kernel_wir_projection_event_id: str
    kernel_wir_projection_guard_id: str
    kernel_wir_projection_state_object_count: int
    kernel_wir_projection_expected_object_count: int
    kernel_wir_projection_state_relation_count: int
    kernel_wir_projection_expected_relation_count: int
    semantic_binding_created_before_kernel_trace: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    semantic_deposition_proposal_created: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    feedback_controller_started: bool
    corpus_loaded: bool
    vector_connected: bool
    close_mode: str


def build_language_carrier_kernel_run_18_4_sample() -> Dict[str, object]:
    """Build 18.4 kernel run sample from 18.3 language carriers."""

    source_18_3_receipt = generate_language_carrier_builder_18_3_receipt()
    source_18_3_sample = build_language_carrier_builder_18_3_sample()
    carrier_set = source_18_3_sample["language_derived_carrier_set"]
    evidence = run_kernel_from_language_carriers(carrier_set=carrier_set)
    projection = project_language_kernel_run_to_wir(evidence=evidence)
    guard = build_language_carrier_kernel_run_guard(
        evidence=evidence,
        projection=projection,
        source_language_carrier_builder_18_3_ready=bool(
            source_18_3_receipt["language_derived_carrier_builder_ready"]
        ),
    )
    view = build_language_carrier_kernel_run_view(
        evidence=evidence,
        projection=projection,
        guard=guard,
    )
    return {
        "source_language_carrier_builder_18_3_receipt": source_18_3_receipt,
        "source_language_carrier_builder_18_3_sample": source_18_3_sample,
        "language_carrier_kernel_run_evidence": evidence,
        "language_carrier_kernel_wir_projection": projection,
        "language_carrier_kernel_run_guard": guard,
        "language_carrier_kernel_run_view": view,
    }


def generate_language_carrier_kernel_run_18_4_receipt() -> Dict[str, object]:
    """Generate the LANGUAGE-CARRIER-KERNEL-RUN-18.4 receipt."""

    sample = build_language_carrier_kernel_run_18_4_sample()
    source_receipt = sample["source_language_carrier_builder_18_3_receipt"]
    evidence = sample["language_carrier_kernel_run_evidence"]
    projection = sample["language_carrier_kernel_wir_projection"]
    view = sample["language_carrier_kernel_run_view"]

    source_language_carrier_builder_18_3_ready = bool(
        source_receipt["language_derived_carrier_builder_ready"]
    )
    ready = all((
        source_language_carrier_builder_18_3_ready,
        view.language_carrier_kernel_run_18_4_view_ready,
        view.language_carrier_kernel_run_ready,
        view.language_carriers_enter_kernel,
        view.kernel_competition_created,
        view.kernel_transition_from_language_carriers_created,
        view.kernel_next_competition_evidence_created,
        not view.kernel_collapse_regroup_applied,
        view.kernel_q_conserved,
        view.kernel_void_boundary_valid,
        view.kernel_observation_projected_to_wir,
        view.kernel_wir_projection_dump_verifier_passed,
        projection.state_object_count == projection.expected_object_count,
        projection.state_relation_count == projection.expected_relation_count,
        not view.semantic_binding_created_before_kernel_trace,
        not view.semantic_binding_created,
        not view.semantic_attractor_created,
        not view.semantic_deposition_proposal_created,
        not view.memory_write_performed,
        not view.runtime_execution_started,
        not view.output_created,
        not view.feedback_controller_started,
        not view.corpus_loaded,
        not view.vector_connected,
    ))

    return asdict(LanguageCarrierKernelRun184Receipt(
        current_version=LANGUAGE_CARRIER_KERNEL_RUN_18_4_VERSION,
        source_version=LANGUAGE_CARRIER_KERNEL_RUN_18_4_SOURCE_VERSION,
        source_language_carrier_builder_18_3_ready=source_language_carrier_builder_18_3_ready,
        source_carrier_set_id=evidence.source_carrier_set_id,
        language_carrier_kernel_run_ready=ready,
        language_carriers_enter_kernel=view.language_carriers_enter_kernel,
        kernel_competition_created=view.kernel_competition_created,
        kernel_transition_from_language_carriers_created=view.kernel_transition_from_language_carriers_created,
        kernel_next_competition_evidence_created=view.kernel_next_competition_evidence_created,
        kernel_collapse_regroup_applied=view.kernel_collapse_regroup_applied,
        kernel_q_conserved=view.kernel_q_conserved,
        kernel_void_boundary_valid=view.kernel_void_boundary_valid,
        kernel_observation_projected_to_wir=view.kernel_observation_projected_to_wir,
        kernel_wir_projection_dump_verifier_passed=view.kernel_wir_projection_dump_verifier_passed,
        kernel_wir_projection_operator_id=projection.wir_operator_id,
        kernel_wir_projection_event_id=projection.wir_event_id,
        kernel_wir_projection_guard_id=projection.wir_guard_id,
        kernel_wir_projection_state_object_count=projection.state_object_count,
        kernel_wir_projection_expected_object_count=projection.expected_object_count,
        kernel_wir_projection_state_relation_count=projection.state_relation_count,
        kernel_wir_projection_expected_relation_count=projection.expected_relation_count,
        semantic_binding_created_before_kernel_trace=view.semantic_binding_created_before_kernel_trace,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        semantic_deposition_proposal_created=view.semantic_deposition_proposal_created,
        memory_write_performed=view.memory_write_performed,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        feedback_controller_started=view.feedback_controller_started,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        close_mode="language_carrier_kernel_run_18_4_no_collapse_transition_evidence_only",
    ))


def main() -> None:
    receipt = generate_language_carrier_kernel_run_18_4_receipt()
    print("=" * 60)
    print("=== LANGUAGE CARRIER KERNEL RUN 18.4 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["language_carrier_kernel_run_ready"]:
        print("LANGUAGE-CARRIER-KERNEL-RUN-18.4 PASSED")
    else:
        print("LANGUAGE-CARRIER-KERNEL-RUN-18.4 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
