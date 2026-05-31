"""Receipt for KERNEL-TRANSITION-OBSERVATION-1.4.close."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_collapse_regroup_path_1_3_close import generate_kernel_collapse_regroup_path_1_3_close_receipt
from weilan.receipts.kernel_transition_observation_1_4 import generate_kernel_transition_observation_1_4_receipt

CURRENT_VERSION = "KERNEL-TRANSITION-OBSERVATION-1.4.close"
SOURCE_VERSION = "KERNEL-TRANSITION-OBSERVATION-1.4"


@dataclass(frozen=True)
class KernelTransitionObservation14CloseReceipt:
    current_version: str
    source_version: str
    source_kernel_transition_observation_1_4_ready: bool
    source_kernel_collapse_regroup_path_1_3_close_ready: bool
    transition_observation_ready: bool
    step_observation_created: bool
    transition_observation_created: bool
    carrier_delta_observation_created: bool
    event_observation_created: bool
    guard_observation_created: bool
    observation_is_read_only: bool
    observation_payload_ref_only: bool
    q_conserved_observed: bool
    competition_observed: bool
    collapse_regroup_observed: bool
    operator_authority_observed: bool
    holder_transition_observed: bool
    no_full_state_payload_copied: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    kernel_transition_observation_1_4_close_ready: bool
    close_mode: str


def generate_kernel_transition_observation_1_4_close_receipt() -> Dict[str, object]:
    """Generate close receipt by combining 1.4 and 1.3.close receipts."""
    
    # Call source receipts
    transition_observation_1_4 = generate_kernel_transition_observation_1_4_receipt()
    collapse_regroup_1_3_close = generate_kernel_collapse_regroup_path_1_3_close_receipt()
    
    # Extract ready flags from source receipts
    source_kernel_transition_observation_1_4_ready = transition_observation_1_4.get('kernel_transition_observation_1_4_ready', False)
    source_kernel_collapse_regroup_path_1_3_close_ready = collapse_regroup_1_3_close.get('kernel_collapse_regroup_path_1_3_close_ready', False)
    
    # Extract fields from 1.4 receipt
    transition_observation_ready = transition_observation_1_4.get('transition_observation_ready', False)
    step_observation_created = transition_observation_1_4.get('step_observation_created', False)
    transition_observation_created = transition_observation_1_4.get('transition_observation_created', False)
    carrier_delta_observation_created = transition_observation_1_4.get('carrier_delta_observation_created', False)
    event_observation_created = transition_observation_1_4.get('event_observation_created', False)
    guard_observation_created = transition_observation_1_4.get('guard_observation_created', False)
    observation_is_read_only = transition_observation_1_4.get('observation_is_read_only', False)
    observation_payload_ref_only = transition_observation_1_4.get('observation_payload_ref_only', False)
    q_conserved_observed = transition_observation_1_4.get('q_conserved_observed', False)
    competition_observed = transition_observation_1_4.get('competition_observed', False)
    collapse_regroup_observed = transition_observation_1_4.get('collapse_regroup_observed', False)
    operator_authority_observed = transition_observation_1_4.get('operator_authority_observed', False)
    holder_transition_observed = transition_observation_1_4.get('holder_transition_observed', False)
    no_full_state_payload_copied = transition_observation_1_4.get('no_full_state_payload_copied', False)
    
    # Extract boundary conditions from 1.4 receipt
    runtime_not_started = transition_observation_1_4.get('runtime_not_started', False)
    memory_not_written = transition_observation_1_4.get('memory_not_written', False)
    output_not_created = transition_observation_1_4.get('output_not_created', False)
    corpus_not_loaded = transition_observation_1_4.get('corpus_not_loaded', False)
    vector_not_connected = transition_observation_1_4.get('vector_not_connected', False)
    frontend_not_started = transition_observation_1_4.get('frontend_not_started', False)
    
    # Check close readiness
    kernel_transition_observation_1_4_close_ready = all([
        source_kernel_transition_observation_1_4_ready,
        source_kernel_collapse_regroup_path_1_3_close_ready,
        transition_observation_ready,
        step_observation_created,
        transition_observation_created,
        carrier_delta_observation_created,
        event_observation_created,
        guard_observation_created,
        observation_is_read_only,
        observation_payload_ref_only,
        q_conserved_observed,
        competition_observed,
        collapse_regroup_observed,
        operator_authority_observed,
        holder_transition_observed,
        no_full_state_payload_copied,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ])
    
    return asdict(KernelTransitionObservation14CloseReceipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_transition_observation_1_4_ready=source_kernel_transition_observation_1_4_ready,
        source_kernel_collapse_regroup_path_1_3_close_ready=source_kernel_collapse_regroup_path_1_3_close_ready,
        transition_observation_ready=transition_observation_ready,
        step_observation_created=step_observation_created,
        transition_observation_created=transition_observation_created,
        carrier_delta_observation_created=carrier_delta_observation_created,
        event_observation_created=event_observation_created,
        guard_observation_created=guard_observation_created,
        observation_is_read_only=observation_is_read_only,
        observation_payload_ref_only=observation_payload_ref_only,
        q_conserved_observed=q_conserved_observed,
        competition_observed=competition_observed,
        collapse_regroup_observed=collapse_regroup_observed,
        operator_authority_observed=operator_authority_observed,
        holder_transition_observed=holder_transition_observed,
        no_full_state_payload_copied=no_full_state_payload_copied,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        kernel_transition_observation_1_4_close_ready=kernel_transition_observation_1_4_close_ready,
        close_mode="kernel_transition_observation_1_4_close_only",
    ))


def main() -> None:
    receipt = generate_kernel_transition_observation_1_4_close_receipt()
    print("=== KERNEL TRANSITION OBSERVATION 1.4 CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
