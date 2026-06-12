"""Receipt for KERNEL-STATE-MACHINE-1.2.close."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_authority_1_1_close import generate_kernel_authority_1_1_close_receipt
from weilan.receipts.kernel_state_machine_1_2 import generate_kernel_state_machine_1_2_receipt

CURRENT_VERSION = "KERNEL-STATE-MACHINE-1.2.close"
SOURCE_VERSION = "KERNEL-STATE-MACHINE-1.2"


@dataclass(frozen=True)
class KernelStateMachine12CloseReceipt:
    current_version: str
    source_version: str
    source_kernel_state_machine_1_2_ready: bool
    source_kernel_authority_1_1_close_ready: bool
    kernel_state_schema_ready: bool
    run_kernel_step_ready: bool
    continuous_state_advanced: bool
    q_conserved_all_steps: bool
    operator_authority_used_all_steps: bool
    legacy_threshold_gate_not_primary_all_steps: bool
    forced_probe_collapse_not_used_in_main_step: bool
    competition_step_committed: bool
    collapse_applied: bool
    regroup_applied: bool
    old_holder_identity_not_continued_after_collapse: bool
    trace_not_direct_holder: bool
    next_competition_opened: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    kernel_state_machine_1_2_close_ready: bool
    close_mode: str


def generate_kernel_state_machine_1_2_close_receipt() -> Dict[str, object]:
    """Generate close receipt by combining 1.2 and 1.1.close receipts."""
    
    # Call source receipts
    state_machine_1_2 = generate_kernel_state_machine_1_2_receipt()
    authority_1_1_close = generate_kernel_authority_1_1_close_receipt()
    
    # Extract ready flags
    source_kernel_state_machine_1_2_ready = state_machine_1_2.get('kernel_state_machine_1_2_ready', False)
    source_kernel_authority_1_1_close_ready = authority_1_1_close.get('kernel_authority_1_1_close_ready', False)
    
    # Extract fields from 1.2 receipt
    kernel_state_schema_ready = state_machine_1_2.get('kernel_state_schema_ready', False)
    run_kernel_step_ready = state_machine_1_2.get('run_kernel_step_ready', False)
    continuous_state_advanced = state_machine_1_2.get('continuous_state_advanced', False)
    q_conserved_all_steps = state_machine_1_2.get('q_conserved_all_steps', False)
    operator_authority_used_all_steps = state_machine_1_2.get('operator_authority_used_all_steps', False)
    legacy_threshold_gate_not_primary_all_steps = state_machine_1_2.get('legacy_threshold_gate_not_primary_all_steps', False)
    forced_probe_collapse_not_used_in_main_step = state_machine_1_2.get('forced_probe_collapse_not_used_in_main_step', False)
    competition_step_committed = state_machine_1_2.get('competition_step_committed', False)
    collapse_applied = state_machine_1_2.get('collapse_applied', False)
    regroup_applied = state_machine_1_2.get('regroup_applied', False)
    old_holder_identity_not_continued_after_collapse = state_machine_1_2.get('old_holder_identity_not_continued_after_collapse', False)
    trace_not_direct_holder = state_machine_1_2.get('trace_not_direct_holder', False)
    next_competition_opened = state_machine_1_2.get('next_competition_opened', False)
    
    # Extract boundary conditions from 1.2 receipt
    runtime_not_started = state_machine_1_2.get('runtime_not_started', False)
    memory_not_written = state_machine_1_2.get('memory_not_written', False)
    output_not_created = state_machine_1_2.get('output_not_created', False)
    corpus_not_loaded = state_machine_1_2.get('corpus_not_loaded', False)
    vector_not_connected = state_machine_1_2.get('vector_not_connected', False)
    frontend_not_started = state_machine_1_2.get('frontend_not_started', False)
    
    # Check close readiness
    kernel_state_machine_1_2_close_ready = all([
        source_kernel_state_machine_1_2_ready,
        source_kernel_authority_1_1_close_ready,
        kernel_state_schema_ready,
        run_kernel_step_ready,
        continuous_state_advanced,
        q_conserved_all_steps,
        operator_authority_used_all_steps,
        legacy_threshold_gate_not_primary_all_steps,
        forced_probe_collapse_not_used_in_main_step,
        competition_step_committed,
        collapse_applied,
        regroup_applied,
        old_holder_identity_not_continued_after_collapse,
        trace_not_direct_holder,
        next_competition_opened,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ])
    
    return asdict(KernelStateMachine12CloseReceipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_state_machine_1_2_ready=source_kernel_state_machine_1_2_ready,
        source_kernel_authority_1_1_close_ready=source_kernel_authority_1_1_close_ready,
        kernel_state_schema_ready=kernel_state_schema_ready,
        run_kernel_step_ready=run_kernel_step_ready,
        continuous_state_advanced=continuous_state_advanced,
        q_conserved_all_steps=q_conserved_all_steps,
        operator_authority_used_all_steps=operator_authority_used_all_steps,
        legacy_threshold_gate_not_primary_all_steps=legacy_threshold_gate_not_primary_all_steps,
        forced_probe_collapse_not_used_in_main_step=forced_probe_collapse_not_used_in_main_step,
        competition_step_committed=competition_step_committed,
        collapse_applied=collapse_applied,
        regroup_applied=regroup_applied,
        old_holder_identity_not_continued_after_collapse=old_holder_identity_not_continued_after_collapse,
        trace_not_direct_holder=trace_not_direct_holder,
        next_competition_opened=next_competition_opened,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        kernel_state_machine_1_2_close_ready=kernel_state_machine_1_2_close_ready,
        close_mode="kernel_state_machine_1_2_close_only",
    ))


def main() -> None:
    receipt = generate_kernel_state_machine_1_2_close_receipt()
    print("=== KERNEL STATE MACHINE 1.2 CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
