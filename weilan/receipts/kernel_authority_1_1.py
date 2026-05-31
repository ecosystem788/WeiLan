"""Receipt for KERNEL-AUTHORITY-1.1."""

from dataclasses import asdict, dataclass
from typing import Dict

import weilan.semantic_dynamics as semantic_dynamics
from weilan.kernel.carrier import Carrier
from weilan.kernel.cycle import KernelCycleInput, run_kernel_cycle_contract
from weilan.kernel.existence import ExistenceBudget

CURRENT_VERSION = "KERNEL-AUTHORITY-1.1"
SOURCE_VERSION = "KERNEL-DYNAMICS-CORE-3.close"

LEGACY_PRIMARY_EXPORTS = {
    "apply_semantic_overlay_collapse",
    "build_semantic_collapse_candidate",
    "build_semantic_collapse_readiness",
    "build_semantic_collapse_shadow_transition",
    "build_semantic_next_competition_readout",
    "build_semantic_regroup_candidates",
}


@dataclass(frozen=True)
class KernelAuthority11Receipt:
    current_version: str
    source_version: str
    operator_authority_ready: bool
    competition_operator_is_authority: bool
    oligarch_detector_is_authority: bool
    collapse_gate_is_authority: bool
    regroup_contract_is_authority: bool
    cycle_uses_operator_authority: bool
    legacy_threshold_gate_not_primary: bool
    regroup_contract_readable: bool
    semantic_public_exports_trimmed: bool
    legacy_semantic_not_exported_as_primary: bool
    legacy_semantic_reference_only: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    kernel_authority_1_1_ready: bool
    close_mode: str


def build_sample_carriers() -> Dict[str, Carrier]:
    return {
        "carrier:a": Carrier("carrier:a", "kernel_authority_sample", 0.52, ("difference", "a"), "kernel_authority_1_1", ("competes_with:carrier:b",), True),
        "carrier:b": Carrier("carrier:b", "kernel_authority_sample", 0.30, ("difference", "b"), "kernel_authority_1_1", ("competes_with:carrier:a",), True),
        "carrier:c": Carrier("carrier:c", "kernel_authority_sample", 0.18, ("difference", "c"), "kernel_authority_1_1", ("competes_with:carrier:a",), True),
    }


def generate_kernel_authority_1_1_receipt() -> Dict[str, object]:
    result = run_kernel_cycle_contract(
        KernelCycleInput(
            cycle_id="kernel_authority_1_1:sample_cycle",
            carriers=build_sample_carriers(),
            existence_budget=ExistenceBudget(total_q=1.0),
            effective_delta_threshold=0.05,
        )
    )
    authority = result.cycle_state.operator_authority_readout
    semantic_exports = set(getattr(semantic_dynamics, "__all__", ()))

    competition_operator_is_authority = bool(authority and authority.competition_readout.operator_id == "competition_operator")
    oligarch_detector_is_authority = bool(authority and authority.oligarch_readout.detector_id == "oligarch_detector")
    collapse_gate_is_authority = bool(authority and authority.collapse_gate_decision.decision_mode == "collapse_attractor_switch")
    regroup_contract_is_authority = bool(authority and authority.regroup_contract.contract_mode == "identity_break_trace_weak_regroup")
    cycle_uses_operator_authority = bool(result.operator_authority_used and authority)
    legacy_threshold_gate_not_primary = bool(result.legacy_threshold_gate_not_primary)
    regroup_contract_readable = bool(result.regroup_contract_readable)
    semantic_public_exports_trimmed = not bool(LEGACY_PRIMARY_EXPORTS.intersection(semantic_exports))
    legacy_semantic_not_exported = bool(getattr(semantic_dynamics, "LEGACY_SEMANTIC_DYNAMICS_NOT_EXPORTED_AS_PRIMARY", False))
    legacy_semantic_reference_only = bool(getattr(semantic_dynamics, "LEGACY_SEMANTIC_OVERLAY_REFERENCE_ONLY", False))

    operator_authority_ready = all((
        competition_operator_is_authority,
        oligarch_detector_is_authority,
        collapse_gate_is_authority,
        regroup_contract_is_authority,
        cycle_uses_operator_authority,
        legacy_threshold_gate_not_primary,
        regroup_contract_readable,
    ))
    kernel_authority_1_1_ready = all((
        operator_authority_ready,
        semantic_public_exports_trimmed,
        legacy_semantic_not_exported,
        legacy_semantic_reference_only,
        result.runtime_not_started,
        result.memory_not_written,
        result.output_not_created,
        result.corpus_not_loaded,
        result.vector_not_connected,
        result.frontend_not_started,
    ))

    return asdict(KernelAuthority11Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        operator_authority_ready=operator_authority_ready,
        competition_operator_is_authority=competition_operator_is_authority,
        oligarch_detector_is_authority=oligarch_detector_is_authority,
        collapse_gate_is_authority=collapse_gate_is_authority,
        regroup_contract_is_authority=regroup_contract_is_authority,
        cycle_uses_operator_authority=cycle_uses_operator_authority,
        legacy_threshold_gate_not_primary=legacy_threshold_gate_not_primary,
        regroup_contract_readable=regroup_contract_readable,
        semantic_public_exports_trimmed=semantic_public_exports_trimmed,
        legacy_semantic_not_exported_as_primary=legacy_semantic_not_exported,
        legacy_semantic_reference_only=legacy_semantic_reference_only,
        runtime_not_started=result.runtime_not_started,
        memory_not_written=result.memory_not_written,
        output_not_created=result.output_not_created,
        corpus_not_loaded=result.corpus_not_loaded,
        vector_not_connected=result.vector_not_connected,
        frontend_not_started=result.frontend_not_started,
        kernel_authority_1_1_ready=kernel_authority_1_1_ready,
        close_mode="operator_authority_unified_and_legacy_semantic_exports_trimmed",
    ))


def main() -> None:
    receipt = generate_kernel_authority_1_1_receipt()
    print("=== KERNEL AUTHORITY 1.1 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
