"""Receipt for KERNEL-SPINE-READINESS-1.8.close."""

from dataclasses import asdict, dataclass
from typing import Dict

CURRENT_VERSION = "KERNEL-SPINE-READINESS-1.8.close"
SOURCE_VERSION = "KERNEL-VERIFIED-WIR-HANDOFF-1.7.close"


@dataclass(frozen=True)
class KernelSpineReadiness18CloseReceipt:
    current_version: str
    source_version: str
    source_kernel_authority_1_1_close_ready: bool
    source_kernel_state_machine_1_2_close_ready: bool
    source_kernel_collapse_regroup_path_1_3_close_ready: bool
    source_kernel_transition_observation_1_4_close_ready: bool
    source_kernel_observation_wir_projection_1_5_close_ready: bool
    source_kernel_observation_wir_verifier_1_6_close_ready: bool
    source_kernel_verified_wir_handoff_1_7_close_ready: bool
    kernel_authority_ready: bool
    kernel_state_machine_ready: bool
    kernel_collapse_regroup_ready: bool
    kernel_transition_observation_ready: bool
    kernel_wir_projection_ready: bool
    kernel_wir_verifier_ready: bool
    kernel_verified_handoff_ready: bool
    collapse_regroup_path_closed: bool
    observation_path_closed: bool
    wir_projection_path_closed: bool
    verified_handoff_path_closed: bool
    q_conservation_preserved: bool
    operator_authority_preserved: bool
    payload_ref_only_preserved: bool
    kernel_state_not_copied_preserved: bool
    observation_not_mutated_preserved: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    kernel_spine_readiness_1_8_close_ready: bool
    close_mode: str


def generate_kernel_spine_readiness_1_8_close_receipt() -> Dict[str, object]:
    # Lazy imports to avoid circular dependency
    from weilan.receipts.kernel_authority_1_1_close import generate_kernel_authority_1_1_close_receipt
    from weilan.receipts.kernel_state_machine_1_2_close import generate_kernel_state_machine_1_2_close_receipt
    from weilan.receipts.kernel_collapse_regroup_path_1_3_close import generate_kernel_collapse_regroup_path_1_3_close_receipt
    from weilan.receipts.kernel_transition_observation_1_4_close import generate_kernel_transition_observation_1_4_close_receipt
    from weilan.receipts.kernel_observation_wir_projection_1_5_close import generate_kernel_observation_wir_projection_1_5_close_receipt
    from weilan.receipts.kernel_observation_wir_verifier_1_6_close import generate_kernel_observation_wir_verifier_1_6_close_receipt
    from weilan.receipts.kernel_verified_wir_handoff_1_7_close import generate_kernel_verified_wir_handoff_1_7_close_receipt

    source_authority = generate_kernel_authority_1_1_close_receipt()
    source_state_machine = generate_kernel_state_machine_1_2_close_receipt()
    source_collapse_regroup = generate_kernel_collapse_regroup_path_1_3_close_receipt()
    source_transition_observation = generate_kernel_transition_observation_1_4_close_receipt()
    source_wir_projection = generate_kernel_observation_wir_projection_1_5_close_receipt()
    source_wir_verifier = generate_kernel_observation_wir_verifier_1_6_close_receipt()
    source_verified_handoff = generate_kernel_verified_wir_handoff_1_7_close_receipt()

    # Source ready flags
    source_authority_ready = bool(source_authority.get("kernel_authority_1_1_close_ready"))
    source_state_machine_ready = bool(source_state_machine.get("kernel_state_machine_1_2_close_ready"))
    source_collapse_regroup_ready = bool(source_collapse_regroup.get("kernel_collapse_regroup_path_1_3_close_ready"))
    source_transition_observation_ready = bool(source_transition_observation.get("kernel_transition_observation_1_4_close_ready"))
    source_wir_projection_ready = bool(source_wir_projection.get("kernel_observation_wir_projection_1_5_close_ready"))
    source_wir_verifier_ready = bool(source_wir_verifier.get("kernel_observation_wir_verifier_1_6_close_ready"))
    source_verified_handoff_ready = bool(source_verified_handoff.get("kernel_verified_wir_handoff_1_7_close_ready"))

    # Kernel spine component readiness
    kernel_authority_ready = bool(source_authority.get("operator_authority_closed"))
    kernel_state_machine_ready = bool(source_state_machine.get("kernel_step_state_machine_ready"))
    kernel_collapse_regroup_ready = bool(source_collapse_regroup.get("collapse_regroup_main_path_hardened"))
    kernel_transition_observation_ready = bool(source_transition_observation.get("transition_observation_ready"))
    kernel_wir_projection_ready = bool(source_wir_projection.get("observation_to_wir_projection_ready"))
    kernel_wir_verifier_ready = bool(source_wir_verifier.get("kernel_observation_wir_verifier_ready"))
    kernel_verified_handoff_ready = bool(source_verified_handoff.get("kernel_verified_wir_handoff_ready"))

    # Path closure verification
    collapse_regroup_path_closed = kernel_collapse_regroup_ready
    observation_path_closed = kernel_transition_observation_ready
    wir_projection_path_closed = kernel_wir_projection_ready and kernel_wir_verifier_ready
    verified_handoff_path_closed = kernel_verified_handoff_ready

    # Conservation and authority preservation
    q_conservation_preserved = all([
        source_state_machine.get("q_conserved_in_step", False),
        source_collapse_regroup.get("q_conserved_in_collapse_regroup", False),
        source_wir_verifier.get("q_conservation_verified", False),
        source_verified_handoff.get("q_conservation_handoff_ready", False),
    ])
    
    operator_authority_preserved = all([
        source_authority.get("operator_authority_closed", False),
        source_state_machine.get("operator_authority_preserved_in_step", False),
        source_wir_verifier.get("operator_authority_verified", False),
        source_verified_handoff.get("operator_authority_handoff_ready", False),
    ])
    
    payload_ref_only_preserved = all([
        source_transition_observation.get("observation_payload_ref_only", False),
        source_wir_verifier.get("payload_ref_only_verified", False),
        source_verified_handoff.get("payload_ref_only_handoff_ready", False),
    ])
    
    kernel_state_not_copied_preserved = all([
        source_transition_observation.get("no_full_state_payload_copied", False),
        source_wir_verifier.get("kernel_state_not_copied_verified", False),
        source_verified_handoff.get("kernel_state_not_copied_handoff_ready", False),
    ])
    
    observation_not_mutated_preserved = all([
        source_transition_observation.get("observation_is_read_only", False),
        source_wir_verifier.get("observation_not_mutated_verified", False),
        source_verified_handoff.get("observation_not_mutated_handoff_ready", False),
    ])

    # Runtime boundary checks (from latest handoff)
    runtime_not_started = bool(source_verified_handoff.get("runtime_not_started"))
    memory_not_written = bool(source_verified_handoff.get("memory_not_written"))
    output_not_created = bool(source_verified_handoff.get("output_not_created"))
    corpus_not_loaded = bool(source_verified_handoff.get("corpus_not_loaded"))
    vector_not_connected = bool(source_verified_handoff.get("vector_not_connected"))
    frontend_not_started = bool(source_verified_handoff.get("frontend_not_started"))

    # Overall readiness
    ready = all((
        source_authority_ready,
        source_state_machine_ready,
        source_collapse_regroup_ready,
        source_transition_observation_ready,
        source_wir_projection_ready,
        source_wir_verifier_ready,
        source_verified_handoff_ready,
        kernel_authority_ready,
        kernel_state_machine_ready,
        kernel_collapse_regroup_ready,
        kernel_transition_observation_ready,
        kernel_wir_projection_ready,
        kernel_wir_verifier_ready,
        kernel_verified_handoff_ready,
        collapse_regroup_path_closed,
        observation_path_closed,
        wir_projection_path_closed,
        verified_handoff_path_closed,
        q_conservation_preserved,
        operator_authority_preserved,
        payload_ref_only_preserved,
        kernel_state_not_copied_preserved,
        observation_not_mutated_preserved,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(KernelSpineReadiness18CloseReceipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_authority_1_1_close_ready=source_authority_ready,
        source_kernel_state_machine_1_2_close_ready=source_state_machine_ready,
        source_kernel_collapse_regroup_path_1_3_close_ready=source_collapse_regroup_ready,
        source_kernel_transition_observation_1_4_close_ready=source_transition_observation_ready,
        source_kernel_observation_wir_projection_1_5_close_ready=source_wir_projection_ready,
        source_kernel_observation_wir_verifier_1_6_close_ready=source_wir_verifier_ready,
        source_kernel_verified_wir_handoff_1_7_close_ready=source_verified_handoff_ready,
        kernel_authority_ready=kernel_authority_ready,
        kernel_state_machine_ready=kernel_state_machine_ready,
        kernel_collapse_regroup_ready=kernel_collapse_regroup_ready,
        kernel_transition_observation_ready=kernel_transition_observation_ready,
        kernel_wir_projection_ready=kernel_wir_projection_ready,
        kernel_wir_verifier_ready=kernel_wir_verifier_ready,
        kernel_verified_handoff_ready=kernel_verified_handoff_ready,
        collapse_regroup_path_closed=collapse_regroup_path_closed,
        observation_path_closed=observation_path_closed,
        wir_projection_path_closed=wir_projection_path_closed,
        verified_handoff_path_closed=verified_handoff_path_closed,
        q_conservation_preserved=q_conservation_preserved,
        operator_authority_preserved=operator_authority_preserved,
        payload_ref_only_preserved=payload_ref_only_preserved,
        kernel_state_not_copied_preserved=kernel_state_not_copied_preserved,
        observation_not_mutated_preserved=observation_not_mutated_preserved,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        kernel_spine_readiness_1_8_close_ready=ready,
        close_mode="kernel_spine_readiness_1_8_close_only",
    ))


def main() -> None:
    receipt = generate_kernel_spine_readiness_1_8_close_receipt()
    print("=== KERNEL SPINE READINESS 1.8 CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
