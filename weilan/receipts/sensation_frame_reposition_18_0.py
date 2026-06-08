"""Receipt for SENSATION-FRAME-18.0 frame repositioning."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.percept_frame.sensation import (
    SENSATION_FRAME_18_0_SOURCE_VERSION,
    SENSATION_FRAME_18_0_VERSION,
    build_language_sensation_quantum,
    build_projected_working_frame_language_slice,
    build_sensation_frame,
    build_sensation_frame_guard,
    build_sensation_frame_view,
    project_sensation_to_working_frame_language_slice,
)
from weilan.receipts.wir_coverage_expansion_17_close import (
    generate_wir_coverage_expansion_17_close_receipt,
)


@dataclass(frozen=True)
class SensationFrameReposition180Receipt:
    current_version: str
    source_version: str
    source_wir_coverage_expansion_17_close_ready: bool
    source_payload_ref: str
    sensation_frame_reposition_18_0_ready: bool
    sensation_frame_contract_defined: bool
    sensation_quantum_contract_defined: bool
    text_enters_as_language_sensation: bool
    language_sensation_payload_ref_only: bool
    sensation_frame_language_only_before_multisensor: bool
    library_output_enters_sensation_frame: bool
    library_output_is_observation_evidence: bool
    existing_percept_frame_10x_repositioned_as_working_frame: bool
    existing_10x_read_boundary_compat_preserved: bool
    sensation_frame_projects_to_working_frame_language_slice: bool
    projected_working_frame_language_slice_ready: bool
    language_sensation_treated_as_external_command: bool
    language_sensation_treated_as_semantic_truth: bool
    language_sensation_treated_as_memory: bool
    language_sensation_treated_as_runtime_instruction: bool
    language_sensation_treated_as_output_request: bool
    wir_language_ingress_created: bool
    language_derived_carriers_created: bool
    kernel_run_started: bool
    semantic_deposition_proposal_created: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    close_mode: str


def build_sensation_frame_reposition_18_0_sample() -> Dict[str, object]:
    """Build the 18.0 object chain from current text sensation to working-frame slice."""

    source_17_close = generate_wir_coverage_expansion_17_close_receipt()
    quantum = build_language_sensation_quantum()
    frame = build_sensation_frame(quantum=quantum)
    guard = build_sensation_frame_guard(frame=frame)
    projection = project_sensation_to_working_frame_language_slice(
        frame=frame,
        guard=guard,
    )
    projected_language_slice = build_projected_working_frame_language_slice(
        projection=projection,
    )
    view = build_sensation_frame_view(
        frame=frame,
        guard=guard,
        projection=projection,
    )
    return {
        "source_wir_coverage_expansion_17_close_receipt": source_17_close,
        "sensation_quantum": quantum,
        "sensation_frame": frame,
        "sensation_frame_guard": guard,
        "sensation_to_working_frame_projection": projection,
        "projected_working_frame_language_slice": projected_language_slice,
        "sensation_frame_view": view,
    }


def generate_sensation_frame_reposition_18_0_receipt() -> Dict[str, object]:
    """Generate the SENSATION-FRAME-18.0 receipt."""

    sample = build_sensation_frame_reposition_18_0_sample()

    source_17_close = sample["source_wir_coverage_expansion_17_close_receipt"]
    frame = sample["sensation_frame"]
    guard = sample["sensation_frame_guard"]
    projection = sample["sensation_to_working_frame_projection"]
    projected_language_slice = sample["projected_working_frame_language_slice"]
    view = sample["sensation_frame_view"]

    source_wir_coverage_expansion_17_close_ready = bool(
        source_17_close["wir_coverage_expansion_17_close_ready"]
    )
    projected_working_frame_language_slice_ready = bool(
        projected_language_slice.slice_ready
        and projected_language_slice.slice_kind == "language_input_slice"
        and projected_language_slice.payload_ref_only
        and projected_language_slice.source_ref == frame.frame_id
    )
    ready = all((
        source_wir_coverage_expansion_17_close_ready,
        view.sensation_frame_reposition_18_0_view_ready,
        view.sensation_frame_contract_defined,
        view.sensation_quantum_contract_defined,
        view.text_enters_as_language_sensation,
        view.language_sensation_payload_ref_only,
        view.sensation_frame_language_only_before_multisensor,
        not view.library_output_enters_sensation_frame,
        view.library_output_is_observation_evidence,
        view.existing_percept_frame_10x_repositioned_as_working_frame,
        view.existing_10x_read_boundary_compat_preserved,
        view.sensation_frame_projects_to_working_frame_language_slice,
        projected_working_frame_language_slice_ready,
        not view.language_sensation_treated_as_external_command,
        not view.language_sensation_treated_as_semantic_truth,
        not view.language_sensation_treated_as_memory,
        not view.language_sensation_treated_as_runtime_instruction,
        not view.language_sensation_treated_as_output_request,
        not view.wir_language_ingress_created,
        not view.language_derived_carriers_created,
        not view.kernel_run_started,
        not view.semantic_deposition_proposal_created,
        not view.memory_write_performed,
        not view.runtime_execution_started,
        not view.output_created,
        guard.guard_passed,
        projection.projection_ready,
    ))

    return asdict(SensationFrameReposition180Receipt(
        current_version=SENSATION_FRAME_18_0_VERSION,
        source_version=SENSATION_FRAME_18_0_SOURCE_VERSION,
        source_wir_coverage_expansion_17_close_ready=source_wir_coverage_expansion_17_close_ready,
        source_payload_ref=frame.source_payload_ref,
        sensation_frame_reposition_18_0_ready=ready,
        sensation_frame_contract_defined=view.sensation_frame_contract_defined,
        sensation_quantum_contract_defined=view.sensation_quantum_contract_defined,
        text_enters_as_language_sensation=view.text_enters_as_language_sensation,
        language_sensation_payload_ref_only=view.language_sensation_payload_ref_only,
        sensation_frame_language_only_before_multisensor=view.sensation_frame_language_only_before_multisensor,
        library_output_enters_sensation_frame=view.library_output_enters_sensation_frame,
        library_output_is_observation_evidence=view.library_output_is_observation_evidence,
        existing_percept_frame_10x_repositioned_as_working_frame=view.existing_percept_frame_10x_repositioned_as_working_frame,
        existing_10x_read_boundary_compat_preserved=view.existing_10x_read_boundary_compat_preserved,
        sensation_frame_projects_to_working_frame_language_slice=view.sensation_frame_projects_to_working_frame_language_slice,
        projected_working_frame_language_slice_ready=projected_working_frame_language_slice_ready,
        language_sensation_treated_as_external_command=view.language_sensation_treated_as_external_command,
        language_sensation_treated_as_semantic_truth=view.language_sensation_treated_as_semantic_truth,
        language_sensation_treated_as_memory=view.language_sensation_treated_as_memory,
        language_sensation_treated_as_runtime_instruction=view.language_sensation_treated_as_runtime_instruction,
        language_sensation_treated_as_output_request=view.language_sensation_treated_as_output_request,
        wir_language_ingress_created=view.wir_language_ingress_created,
        language_derived_carriers_created=view.language_derived_carriers_created,
        kernel_run_started=view.kernel_run_started,
        semantic_deposition_proposal_created=view.semantic_deposition_proposal_created,
        memory_write_performed=view.memory_write_performed,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        close_mode="sensation_frame_18_0_reposition_only_no_observation_ingress",
    ))


def main() -> None:
    receipt = generate_sensation_frame_reposition_18_0_receipt()
    print("=" * 60)
    print("=== SENSATION FRAME 18.0 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["sensation_frame_reposition_18_0_ready"]:
        print("SENSATION-FRAME-18.0 PASSED")
    else:
        print("SENSATION-FRAME-18.0 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
