"""Receipt for KERNEL-DYNAMICS-CORE-3.close: first segment close."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_dynamics_core_3_0 import generate_kernel_dynamics_core_3_0_receipt
from weilan.receipts.kernel_dynamics_core_3_1 import generate_kernel_dynamics_core_3_1_receipt
from weilan.receipts.kernel_dynamics_core_3_2 import generate_kernel_dynamics_core_3_2_receipt
from weilan.receipts.kernel_dynamics_core_3_3 import generate_kernel_dynamics_core_3_3_receipt
from weilan.receipts.kernel_dynamics_core_3_4 import generate_kernel_dynamics_core_3_4_receipt
from weilan.receipts.kernel_dynamics_core_3_5 import generate_kernel_dynamics_core_3_5_receipt
from weilan.receipts.kernel_dynamics_core_3_6 import generate_kernel_dynamics_core_3_6_receipt

CURRENT_VERSION = "KERNEL-DYNAMICS-CORE-3.close"
SOURCE_VERSION = "KERNEL-DYNAMICS-CORE-3.6"


@dataclass(frozen=True)
class KernelDynamicsCore3CloseReceipt:
    current_version: str
    source_version: str
    
    # Chain completeness
    kernel_dynamics_core_3_chain_complete: bool
    kernel_cycle_contract_ready: bool
    primary_operator_contract_ready: bool
    competition_pressure_dry_run_ready: bool
    collapse_trace_regroup_next_competition_ready: bool
    semantic_kernel_adapter_ready: bool
    kernel_dynamics_wir_projection_ready: bool
    structure_alignment_cleanup_ready: bool
    
    # Layer declarations
    kernel_layer_is_dynamics_authority: bool
    semantic_dynamics_is_adapter_layer: bool
    wir_is_structure_expression_layer: bool
    legacy_semantic_overlay_marked: bool
    
    # Boundary conditions
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    
    # Final status
    kernel_dynamics_core_3_close_ready: bool
    close_mode: str


def generate_kernel_dynamics_core_3_close_receipt() -> Dict[str, object]:
    """Generate close receipt by calling all 3.0-3.6 receipts."""
    
    # Call all sub-version receipts
    receipt_3_0 = generate_kernel_dynamics_core_3_0_receipt()
    receipt_3_1 = generate_kernel_dynamics_core_3_1_receipt()
    receipt_3_2 = generate_kernel_dynamics_core_3_2_receipt()
    receipt_3_3 = generate_kernel_dynamics_core_3_3_receipt()
    receipt_3_4 = generate_kernel_dynamics_core_3_4_receipt()
    receipt_3_5 = generate_kernel_dynamics_core_3_5_receipt()
    receipt_3_6 = generate_kernel_dynamics_core_3_6_receipt()
    
    # Extract ready flags from each receipt
    kernel_cycle_contract_ready = receipt_3_0.get('kernel_dynamics_core_3_0_ready', False)
    primary_operator_contract_ready = receipt_3_1.get('kernel_dynamics_core_3_1_ready', False)
    competition_pressure_dry_run_ready = receipt_3_2.get('kernel_dynamics_core_3_2_ready', False)
    collapse_trace_regroup_next_competition_ready = receipt_3_3.get('kernel_dynamics_core_3_3_ready', False)
    semantic_kernel_adapter_ready = receipt_3_4.get('kernel_dynamics_core_3_4_ready', False)
    kernel_dynamics_wir_projection_ready = receipt_3_5.get('kernel_dynamics_core_3_5_ready', False)
    structure_alignment_cleanup_ready = receipt_3_6.get('kernel_dynamics_core_3_6_ready', False)
    
    # Check chain completeness
    kernel_dynamics_core_3_chain_complete = all([
        kernel_cycle_contract_ready,
        primary_operator_contract_ready,
        competition_pressure_dry_run_ready,
        collapse_trace_regroup_next_competition_ready,
        semantic_kernel_adapter_ready,
        kernel_dynamics_wir_projection_ready,
        structure_alignment_cleanup_ready,
    ])
    
    # Extract layer declarations from 3.6
    kernel_layer_is_dynamics_authority = receipt_3_6.get('kernel_layer_declared_as_dynamics_authority', False)
    semantic_dynamics_is_adapter_layer = receipt_3_6.get('semantic_dynamics_declared_as_adapter_layer', False)
    wir_is_structure_expression_layer = receipt_3_6.get('wir_declared_as_structure_expression_layer', False)
    legacy_semantic_overlay_marked = receipt_3_6.get('legacy_semantic_overlay_marked', False)
    
    # Extract boundary conditions (use most restrictive - all should be True)
    runtime_not_started = all([
        receipt_3_0.get('runtime_not_started', False),
        receipt_3_1.get('runtime_not_started', False),
        receipt_3_2.get('runtime_not_started', False),
        receipt_3_3.get('runtime_not_started', False),
        receipt_3_4.get('runtime_not_started', False),
        receipt_3_5.get('runtime_not_started', False),
        receipt_3_6.get('runtime_not_started', False),
    ])
    
    memory_not_written = all([
        receipt_3_0.get('memory_not_written', False),
        receipt_3_1.get('memory_not_written', False),
        receipt_3_2.get('memory_not_written', False),
        receipt_3_3.get('memory_not_written', False),
        receipt_3_4.get('semantic_memory_not_written', False),  # 3.4 uses semantic_memory_not_written
        receipt_3_5.get('memory_not_written', False),
        receipt_3_6.get('memory_not_written', False),
    ])
    
    output_not_created = all([
        receipt_3_0.get('output_not_created', False),
        receipt_3_1.get('output_not_created', False),
        receipt_3_2.get('output_not_created', False),
        receipt_3_3.get('output_not_created', False),
        receipt_3_4.get('output_not_created', False),
        receipt_3_5.get('output_not_created', False),
        receipt_3_6.get('output_not_created', False),
    ])
    
    corpus_not_loaded = all([
        receipt_3_0.get('corpus_not_loaded', False),
        receipt_3_1.get('corpus_not_loaded', False),
        receipt_3_2.get('corpus_not_loaded', False),
        receipt_3_3.get('corpus_not_loaded', False),
        receipt_3_4.get('corpus_not_loaded', False),
        receipt_3_5.get('corpus_not_loaded', False),
        receipt_3_6.get('corpus_not_loaded', False),
    ])
    
    vector_not_connected = all([
        receipt_3_0.get('vector_not_connected', False),
        receipt_3_1.get('vector_not_connected', False),
        receipt_3_2.get('vector_not_connected', False),
        receipt_3_3.get('vector_not_connected', False),
        receipt_3_4.get('vector_not_connected', False),
        receipt_3_5.get('vector_not_connected', False),
        receipt_3_6.get('vector_not_connected', False),
    ])
    
    frontend_not_started = all([
        receipt_3_0.get('frontend_not_started', False),
        receipt_3_1.get('frontend_not_started', False),
        receipt_3_2.get('frontend_not_started', False),
        receipt_3_3.get('frontend_not_started', False),
        receipt_3_4.get('frontend_not_started', False),
        receipt_3_5.get('frontend_not_started', False),
        receipt_3_6.get('frontend_not_started', False),
    ])
    
    # Final readiness check
    kernel_dynamics_core_3_close_ready = all([
        kernel_dynamics_core_3_chain_complete,
        kernel_layer_is_dynamics_authority,
        semantic_dynamics_is_adapter_layer,
        wir_is_structure_expression_layer,
        legacy_semantic_overlay_marked,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ])
    
    receipt = KernelDynamicsCore3CloseReceipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        kernel_dynamics_core_3_chain_complete=kernel_dynamics_core_3_chain_complete,
        kernel_cycle_contract_ready=kernel_cycle_contract_ready,
        primary_operator_contract_ready=primary_operator_contract_ready,
        competition_pressure_dry_run_ready=competition_pressure_dry_run_ready,
        collapse_trace_regroup_next_competition_ready=collapse_trace_regroup_next_competition_ready,
        semantic_kernel_adapter_ready=semantic_kernel_adapter_ready,
        kernel_dynamics_wir_projection_ready=kernel_dynamics_wir_projection_ready,
        structure_alignment_cleanup_ready=structure_alignment_cleanup_ready,
        kernel_layer_is_dynamics_authority=kernel_layer_is_dynamics_authority,
        semantic_dynamics_is_adapter_layer=semantic_dynamics_is_adapter_layer,
        wir_is_structure_expression_layer=wir_is_structure_expression_layer,
        legacy_semantic_overlay_marked=legacy_semantic_overlay_marked,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        kernel_dynamics_core_3_close_ready=kernel_dynamics_core_3_close_ready,
        close_mode="kernel_dynamics_core_first_segment_close_only",
    )
    return asdict(receipt)


def main() -> None:
    receipt = generate_kernel_dynamics_core_3_close_receipt()
    print("=== KERNEL DYNAMICS CORE 3.CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
