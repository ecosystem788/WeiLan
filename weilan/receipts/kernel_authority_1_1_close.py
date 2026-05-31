"""Close receipt for KERNEL-AUTHORITY-1.1."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_authority_1_1 import generate_kernel_authority_1_1_receipt
from weilan.receipts.kernel_dynamics_core_3_close import generate_kernel_dynamics_core_3_close_receipt

CURRENT_VERSION = "KERNEL-AUTHORITY-1.1.close"
SOURCE_VERSION = "KERNEL-AUTHORITY-1.1"


@dataclass(frozen=True)
class KernelAuthority11CloseReceipt:
    current_version: str
    source_version: str
    source_kernel_authority_1_1_ready: bool
    source_kernel_dynamics_core_3_close_ready: bool
    operator_authority_closed: bool
    competition_operator_authority_preserved: bool
    oligarch_detector_authority_preserved: bool
    collapse_gate_authority_preserved: bool
    regroup_contract_authority_preserved: bool
    cycle_operator_authority_preserved: bool
    legacy_threshold_gate_not_primary: bool
    semantic_public_exports_trimmed: bool
    legacy_semantic_not_exported_as_primary: bool
    legacy_semantic_reference_only: bool
    kernel_layer_is_dynamics_authority: bool
    semantic_dynamics_is_adapter_layer: bool
    wir_is_structure_expression_layer: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    kernel_authority_1_1_close_ready: bool
    close_mode: str


def generate_kernel_authority_1_1_close_receipt() -> Dict[str, object]:
    authority = generate_kernel_authority_1_1_receipt()
    core_close = generate_kernel_dynamics_core_3_close_receipt()

    source_kernel_authority_1_1_ready = bool(authority.get("kernel_authority_1_1_ready"))
    source_kernel_dynamics_core_3_close_ready = bool(core_close.get("kernel_dynamics_core_3_close_ready"))

    competition_operator_authority_preserved = bool(authority.get("competition_operator_is_authority"))
    oligarch_detector_authority_preserved = bool(authority.get("oligarch_detector_is_authority"))
    collapse_gate_authority_preserved = bool(authority.get("collapse_gate_is_authority"))
    regroup_contract_authority_preserved = bool(authority.get("regroup_contract_is_authority"))
    cycle_operator_authority_preserved = bool(authority.get("cycle_uses_operator_authority"))

    legacy_threshold_gate_not_primary = bool(authority.get("legacy_threshold_gate_not_primary"))
    semantic_public_exports_trimmed = bool(authority.get("semantic_public_exports_trimmed"))
    legacy_semantic_not_exported_as_primary = bool(authority.get("legacy_semantic_not_exported_as_primary"))
    legacy_semantic_reference_only = bool(authority.get("legacy_semantic_reference_only"))

    kernel_layer_is_dynamics_authority = bool(core_close.get("kernel_layer_is_dynamics_authority"))
    semantic_dynamics_is_adapter_layer = bool(core_close.get("semantic_dynamics_is_adapter_layer"))
    wir_is_structure_expression_layer = bool(core_close.get("wir_is_structure_expression_layer"))

    runtime_not_started = bool(authority.get("runtime_not_started") and core_close.get("runtime_not_started"))
    memory_not_written = bool(authority.get("memory_not_written") and core_close.get("memory_not_written"))
    output_not_created = bool(authority.get("output_not_created") and core_close.get("output_not_created"))
    corpus_not_loaded = bool(authority.get("corpus_not_loaded") and core_close.get("corpus_not_loaded"))
    vector_not_connected = bool(authority.get("vector_not_connected") and core_close.get("vector_not_connected"))
    frontend_not_started = bool(authority.get("frontend_not_started") and core_close.get("frontend_not_started"))

    operator_authority_closed = all((
        competition_operator_authority_preserved,
        oligarch_detector_authority_preserved,
        collapse_gate_authority_preserved,
        regroup_contract_authority_preserved,
        cycle_operator_authority_preserved,
        legacy_threshold_gate_not_primary,
    ))

    kernel_authority_1_1_close_ready = all((
        source_kernel_authority_1_1_ready,
        source_kernel_dynamics_core_3_close_ready,
        operator_authority_closed,
        semantic_public_exports_trimmed,
        legacy_semantic_not_exported_as_primary,
        legacy_semantic_reference_only,
        kernel_layer_is_dynamics_authority,
        semantic_dynamics_is_adapter_layer,
        wir_is_structure_expression_layer,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(KernelAuthority11CloseReceipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_authority_1_1_ready=source_kernel_authority_1_1_ready,
        source_kernel_dynamics_core_3_close_ready=source_kernel_dynamics_core_3_close_ready,
        operator_authority_closed=operator_authority_closed,
        competition_operator_authority_preserved=competition_operator_authority_preserved,
        oligarch_detector_authority_preserved=oligarch_detector_authority_preserved,
        collapse_gate_authority_preserved=collapse_gate_authority_preserved,
        regroup_contract_authority_preserved=regroup_contract_authority_preserved,
        cycle_operator_authority_preserved=cycle_operator_authority_preserved,
        legacy_threshold_gate_not_primary=legacy_threshold_gate_not_primary,
        semantic_public_exports_trimmed=semantic_public_exports_trimmed,
        legacy_semantic_not_exported_as_primary=legacy_semantic_not_exported_as_primary,
        legacy_semantic_reference_only=legacy_semantic_reference_only,
        kernel_layer_is_dynamics_authority=kernel_layer_is_dynamics_authority,
        semantic_dynamics_is_adapter_layer=semantic_dynamics_is_adapter_layer,
        wir_is_structure_expression_layer=wir_is_structure_expression_layer,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        kernel_authority_1_1_close_ready=kernel_authority_1_1_close_ready,
        close_mode="kernel_operator_authority_close_only",
    ))


def main() -> None:
    receipt = generate_kernel_authority_1_1_close_receipt()
    print("=== KERNEL AUTHORITY 1.1 CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
