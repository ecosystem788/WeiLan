"""Receipt for KERNEL-DYNAMICS-CORE-3.5."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.existence import ExistenceBudget
from weilan.semantic_dynamics.carrier import SemanticCarrier
from weilan.semantic_dynamics.kernel_adapter import (
    SemanticKernelAdapterConfig,
    run_semantic_kernel_adapter_alignment,
)
from weilan.wir.kernel_dynamics_projection import project_kernel_dynamics_to_wir

CURRENT_VERSION = "KERNEL-DYNAMICS-CORE-3.5"
SOURCE_VERSION = "KERNEL-DYNAMICS-CORE-3.4"


@dataclass(frozen=True)
class KernelDynamicsCore35Receipt:
    current_version: str
    source_version: str
    kernel_dynamics_wir_projection_ready: bool
    kernel_competition_dry_run_projected: bool
    kernel_collapse_regroup_projected: bool
    semantic_kernel_adapter_projected: bool
    wir_state_created: bool
    wir_dump_created: bool
    wir_dump_verified: bool
    operator_registry_includes_kernel_dynamics: bool
    event_chain_complete: bool
    guard_chain_complete: bool
    semantic_adapter_boundary_expressed: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    wir_object_count: int
    wir_relation_count: int
    wir_event_count: int
    wir_operator_count: int
    wir_guard_count: int
    dump_object_count: int
    dump_relation_count: int
    dump_event_count: int
    dump_operator_count: int
    dump_guard_count: int
    kernel_dynamics_core_3_5_ready: bool
    close_mode: str


def build_sample_semantic_carriers() -> Dict[str, SemanticCarrier]:
    return {
        "semantic:a": SemanticCarrier(
            carrier_key="semantic:a",
            source_attractor_key="semantic_attractor:a",
            q=0.46,
            support_strength=0.90,
            binding_count=8,
            pressure=0.0,
            fatigue=0.0,
            dominance=0.46,
            source_semantic_keys=("sem:alpha", "sem:structure"),
            source_prestate_keys=("pre:a",),
        ),
        "semantic:b": SemanticCarrier(
            carrier_key="semantic:b",
            source_attractor_key="semantic_attractor:b",
            q=0.32,
            support_strength=0.55,
            binding_count=5,
            pressure=0.0,
            fatigue=0.0,
            dominance=0.32,
            source_semantic_keys=("sem:beta",),
            source_prestate_keys=("pre:b",),
        ),
        "semantic:c": SemanticCarrier(
            carrier_key="semantic:c",
            source_attractor_key="semantic_attractor:c",
            q=0.22,
            support_strength=0.30,
            binding_count=2,
            pressure=0.0,
            fatigue=0.0,
            dominance=0.22,
            source_semantic_keys=("sem:gamma",),
            source_prestate_keys=("pre:c",),
        ),
    }


def generate_kernel_dynamics_core_3_5_receipt() -> Dict[str, object]:
    adapter_config = SemanticKernelAdapterConfig(
        adapter_id="kernel_dynamics_core_3_5:semantic_kernel_adapter",
        existence_budget=ExistenceBudget(total_q=1.0),
        structural_support_scale=0.12,
        recurrence_support_scale=0.01,
        field_match_scale=0.04,
        regroup_candidate_count=4,
    )
    adapter_result = run_semantic_kernel_adapter_alignment(
        semantic_carriers=build_sample_semantic_carriers(),
        config=adapter_config,
    )
    projection_result = project_kernel_dynamics_to_wir(adapter_result)
    state_verification = projection_result.state_verification
    dump_verification = projection_result.dump_verification

    kernel_dynamics_core_3_5_ready = all(
        (
            projection_result.kernel_dynamics_wir_projection_ready,
            projection_result.kernel_competition_dry_run_projected,
            projection_result.kernel_collapse_regroup_projected,
            projection_result.semantic_kernel_adapter_projected,
            projection_result.wir_state_created,
            projection_result.wir_dump_created,
            projection_result.wir_dump_verified,
            projection_result.operator_registry_includes_kernel_dynamics,
            projection_result.event_chain_complete,
            projection_result.guard_chain_complete,
            projection_result.semantic_adapter_boundary_expressed,
            projection_result.runtime_not_started,
            projection_result.memory_not_written,
            projection_result.output_not_created,
            projection_result.corpus_not_loaded,
            projection_result.vector_not_connected,
            projection_result.frontend_not_started,
        )
    )

    receipt = KernelDynamicsCore35Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        kernel_dynamics_wir_projection_ready=projection_result.kernel_dynamics_wir_projection_ready,
        kernel_competition_dry_run_projected=projection_result.kernel_competition_dry_run_projected,
        kernel_collapse_regroup_projected=projection_result.kernel_collapse_regroup_projected,
        semantic_kernel_adapter_projected=projection_result.semantic_kernel_adapter_projected,
        wir_state_created=projection_result.wir_state_created,
        wir_dump_created=projection_result.wir_dump_created,
        wir_dump_verified=projection_result.wir_dump_verified,
        operator_registry_includes_kernel_dynamics=projection_result.operator_registry_includes_kernel_dynamics,
        event_chain_complete=projection_result.event_chain_complete,
        guard_chain_complete=projection_result.guard_chain_complete,
        semantic_adapter_boundary_expressed=projection_result.semantic_adapter_boundary_expressed,
        runtime_not_started=projection_result.runtime_not_started,
        memory_not_written=projection_result.memory_not_written,
        output_not_created=projection_result.output_not_created,
        corpus_not_loaded=projection_result.corpus_not_loaded,
        vector_not_connected=projection_result.vector_not_connected,
        frontend_not_started=projection_result.frontend_not_started,
        wir_object_count=int(state_verification.get("object_count", 0)),
        wir_relation_count=int(state_verification.get("relation_count", 0)),
        wir_event_count=int(state_verification.get("event_count", 0)),
        wir_operator_count=int(state_verification.get("operator_count", 0)),
        wir_guard_count=int(state_verification.get("guard_count", 0)),
        dump_object_count=int(dump_verification.get("dump_object_count", 0)),
        dump_relation_count=int(dump_verification.get("dump_relation_count", 0)),
        dump_event_count=int(dump_verification.get("dump_event_count", 0)),
        dump_operator_count=int(dump_verification.get("dump_operator_count", 0)),
        dump_guard_count=int(dump_verification.get("dump_guard_count", 0)),
        kernel_dynamics_core_3_5_ready=kernel_dynamics_core_3_5_ready,
        close_mode="kernel_dynamics_wir_projection_dump_verifier_only",
    )
    return asdict(receipt)


def main() -> None:
    receipt = generate_kernel_dynamics_core_3_5_receipt()
    print("=== KERNEL DYNAMICS CORE 3.5 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
