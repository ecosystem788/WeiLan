"""Receipt for RUNTIME-CONTROL-4.0."""

from dataclasses import asdict
from typing import Dict

from weilan.runtime.control import (
    CURRENT_VERSION,
    SOURCE_VERSION,
    build_runtime_control_4_0_schema_receipt,
)


def generate_runtime_control_4_0_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-CONTROL-4.0 schema-only receipt."""

    from weilan.receipts.kernel_spine_readiness_1_8_close import (
        generate_kernel_spine_readiness_1_8_close_receipt,
    )

    source_receipt = generate_kernel_spine_readiness_1_8_close_receipt()
    source_ready = bool(source_receipt.get("kernel_spine_readiness_1_8_close_ready"))
    receipt = build_runtime_control_4_0_schema_receipt(
        source_kernel_spine_readiness_1_8_close_ready=source_ready,
    )
    result = asdict(receipt)
    result["source_current_version"] = source_receipt.get("current_version", SOURCE_VERSION)
    result["source_kernel_authority_ready"] = bool(source_receipt.get("kernel_authority_ready"))
    result["source_kernel_verified_handoff_ready"] = bool(source_receipt.get("kernel_verified_handoff_ready"))
    result["source_q_conservation_preserved"] = bool(source_receipt.get("q_conservation_preserved"))
    result["source_payload_ref_only_preserved"] = bool(source_receipt.get("payload_ref_only_preserved"))
    result["source_kernel_state_not_copied_preserved"] = bool(source_receipt.get("kernel_state_not_copied_preserved"))
    result["source_observation_not_mutated_preserved"] = bool(source_receipt.get("observation_not_mutated_preserved"))
    return result


def main() -> None:
    receipt = generate_runtime_control_4_0_receipt()
    print("=== RUNTIME CONTROL 4.0 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
