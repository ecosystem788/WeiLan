"""WIR-KERNEL-1.0 receipt.

This receipt confirms that the kernel-to-WIR projection boundary exists as a
schema-level contract. Executable conversion functions are added in
WIR-KERNEL-1.1.
"""

from dataclasses import asdict, dataclass
from typing import Any, Dict, Tuple

from weilan.wir.kernel_projection import (
    CURRENT_VERSION,
    KERNEL_OPERATOR_TYPES,
    KERNEL_RELATION_TYPES,
    build_kernel_guard_registry_spec,
    build_kernel_operator_registry_spec,
    build_wir_kernel_projection_plan,
    get_projection_target_names,
)


@dataclass
class WirKernelReceipt:
    """Receipt for WIR-KERNEL-1.0."""

    current_version: str
    projection_plan_ready: bool
    carrier_to_wir_object_declared: bool
    collapse_event_to_wir_event_declared: bool
    regroup_event_to_wir_event_declared: bool
    kernel_guard_to_wir_guard_declared: bool
    kernel_operator_registry_declared: bool
    kernel_relation_types_declared: bool
    real_projection_implemented: bool
    minimal_wir_state_built: bool
    corpus_not_loaded: bool
    port_not_connected: bool
    runtime_not_started: bool
    projection_targets: Tuple[str, ...]
    operator_types: Tuple[str, ...]
    relation_types: Tuple[str, ...]
    operator_count: int
    guard_count: int


def generate_wir_kernel_receipt() -> Dict[str, Any]:
    """Generate WIR-KERNEL-1.0 receipt data."""

    plan = build_wir_kernel_projection_plan()
    operator_registry = build_kernel_operator_registry_spec()
    guard_registry = build_kernel_guard_registry_spec()
    projection_targets = get_projection_target_names(plan)

    receipt = WirKernelReceipt(
        current_version=CURRENT_VERSION,
        projection_plan_ready=True,
        carrier_to_wir_object_declared="Carrier->WirObject" in projection_targets,
        collapse_event_to_wir_event_declared="CollapseEvent->WirEvent" in projection_targets,
        regroup_event_to_wir_event_declared="RegroupEvent->WirEvent" in projection_targets,
        kernel_guard_to_wir_guard_declared=(
            "VoidGuard->WirGuard" in projection_targets
            and "ConservationGuard->WirGuard" in projection_targets
        ),
        kernel_operator_registry_declared=True,
        kernel_relation_types_declared=True,
        real_projection_implemented=False,
        minimal_wir_state_built=False,
        corpus_not_loaded=True,
        port_not_connected=True,
        runtime_not_started=True,
        projection_targets=projection_targets,
        operator_types=KERNEL_OPERATOR_TYPES,
        relation_types=KERNEL_RELATION_TYPES,
        operator_count=len(operator_registry),
        guard_count=len(guard_registry),
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_wir_kernel_receipt()
    print("=== WIR KERNEL RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
