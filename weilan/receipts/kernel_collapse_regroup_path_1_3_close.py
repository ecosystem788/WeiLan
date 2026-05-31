"""Receipt for KERNEL-COLLAPSE-REGROUP-PATH-1.3.close."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_authority_1_1_close import generate_kernel_authority_1_1_close_receipt
from weilan.receipts.kernel_collapse_regroup_path_1_3 import generate_kernel_collapse_regroup_path_1_3_receipt
from weilan.receipts.kernel_state_machine_1_2_close import generate_kernel_state_machine_1_2_close_receipt

CURRENT_VERSION = "KERNEL-COLLAPSE-REGROUP-PATH-1.3.close"
SOURCE_VERSION = "KERNEL-COLLAPSE-REGROUP-PATH-1.3"


@dataclass(frozen=True)
class KernelCollapseRegroupPath13CloseReceipt:
    current_version: str
    source_version: str
    source_kernel_collapse_regroup_path_1_3_ready: bool
    source_kernel_state_machine_1_2_close_ready: bool
    source_kernel_authority_1_1_close_ready: bool
    collapse_regroup_path_ready: bool
    collapse_gate_ready_required: bool
    forced_probe_collapse_not_used: bool
    collapse_event_created: bool
    trace_state_created: bool
    regroup_event_created: bool
    old_holder_identity_not_continued: bool
    trace_not_direct_holder: bool
    regroup_candidates_created: bool
    next_competition_opened: bool
    q_conserved: bool
    void_boundary_valid: bool
    run_kernel_step_uses_collapse_regroup_path: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    kernel_collapse_regroup_path_1_3_close_ready: bool
    close_mode: str


def generate_kernel_collapse_regroup_path_1_3_close_receipt() -> Dict[str, object]:
    """Generate close receipt by combining 1.3, 1.2.close and 1.1.close receipts."""
    
    # Call source receipts
    collapse_regroup_1_3 = generate_kernel_collapse_regroup_path_1_3_receipt()
    state_machine_1_2_close = generate_kernel_state_machine_1_2_close_receipt()
    authority_1_1_close = generate_kernel_authority_1_1_close_receipt()
    
    # Extract ready flags from source receipts
    source_kernel_collapse_regroup_path_1_3_ready = collapse_regroup_1_3.get('kernel_collapse_regroup_path_1_3_ready', False)
    source_kernel_state_machine_1_2_close_ready = state_machine_1_2_close.get('kernel_state_machine_1_2_close_ready', False)
    source_kernel_authority_1_1_close_ready = authority_1_1_close.get('kernel_authority_1_1_close_ready', False)
    
    # Extract fields from 1.3 receipt
    collapse_regroup_path_ready = collapse_regroup_1_3.get('collapse_regroup_path_ready', False)
    collapse_gate_ready_required = collapse_regroup_1_3.get('collapse_gate_ready_required', False)
    forced_probe_collapse_not_used = collapse_regroup_1_3.get('forced_probe_collapse_not_used', False)
    collapse_event_created = collapse_regroup_1_3.get('collapse_event_created', False)
    trace_state_created = collapse_regroup_1_3.get('trace_state_created', False)
    regroup_event_created = collapse_regroup_1_3.get('regroup_event_created', False)
    old_holder_identity_not_continued = collapse_regroup_1_3.get('old_holder_identity_not_continued', False)
    trace_not_direct_holder = collapse_regroup_1_3.get('trace_not_direct_holder', False)
    regroup_candidates_created = collapse_regroup_1_3.get('regroup_candidates_created', False)
    next_competition_opened = collapse_regroup_1_3.get('next_competition_opened', False)
    q_conserved = collapse_regroup_1_3.get('q_conserved', False)
    void_boundary_valid = collapse_regroup_1_3.get('void_boundary_valid', False)
    run_kernel_step_uses_collapse_regroup_path = collapse_regroup_1_3.get('run_kernel_step_uses_collapse_regroup_path', False)
    
    # Extract boundary conditions from 1.3 receipt
    runtime_not_started = collapse_regroup_1_3.get('runtime_not_started', False)
    memory_not_written = collapse_regroup_1_3.get('memory_not_written', False)
    output_not_created = collapse_regroup_1_3.get('output_not_created', False)
    corpus_not_loaded = collapse_regroup_1_3.get('corpus_not_loaded', False)
    vector_not_connected = collapse_regroup_1_3.get('vector_not_connected', False)
    frontend_not_started = collapse_regroup_1_3.get('frontend_not_started', False)
    
    # Check close readiness
    kernel_collapse_regroup_path_1_3_close_ready = all([
        source_kernel_collapse_regroup_path_1_3_ready,
        source_kernel_state_machine_1_2_close_ready,
        source_kernel_authority_1_1_close_ready,
        collapse_regroup_path_ready,
        collapse_gate_ready_required,
        forced_probe_collapse_not_used,
        collapse_event_created,
        trace_state_created,
        regroup_event_created,
        old_holder_identity_not_continued,
        trace_not_direct_holder,
        regroup_candidates_created,
        next_competition_opened,
        q_conserved,
        void_boundary_valid,
        run_kernel_step_uses_collapse_regroup_path,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ])
    
    return asdict(KernelCollapseRegroupPath13CloseReceipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_collapse_regroup_path_1_3_ready=source_kernel_collapse_regroup_path_1_3_ready,
        source_kernel_state_machine_1_2_close_ready=source_kernel_state_machine_1_2_close_ready,
        source_kernel_authority_1_1_close_ready=source_kernel_authority_1_1_close_ready,
        collapse_regroup_path_ready=collapse_regroup_path_ready,
        collapse_gate_ready_required=collapse_gate_ready_required,
        forced_probe_collapse_not_used=forced_probe_collapse_not_used,
        collapse_event_created=collapse_event_created,
        trace_state_created=trace_state_created,
        regroup_event_created=regroup_event_created,
        old_holder_identity_not_continued=old_holder_identity_not_continued,
        trace_not_direct_holder=trace_not_direct_holder,
        regroup_candidates_created=regroup_candidates_created,
        next_competition_opened=next_competition_opened,
        q_conserved=q_conserved,
        void_boundary_valid=void_boundary_valid,
        run_kernel_step_uses_collapse_regroup_path=run_kernel_step_uses_collapse_regroup_path,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        kernel_collapse_regroup_path_1_3_close_ready=kernel_collapse_regroup_path_1_3_close_ready,
        close_mode="kernel_collapse_regroup_path_1_3_close_only",
    ))


def main() -> None:
    receipt = generate_kernel_collapse_regroup_path_1_3_close_receipt()
    print("=== KERNEL COLLAPSE REGROUP PATH 1.3 CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
