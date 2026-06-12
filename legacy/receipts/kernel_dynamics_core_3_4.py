"""Receipt for KERNEL-DYNAMICS-CORE-3.4."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.existence import ExistenceBudget
from weilan.semantic_dynamics.carrier import SemanticCarrier
from weilan.semantic_dynamics.kernel_adapter import (
    SemanticKernelAdapterConfig,
    run_semantic_kernel_adapter_alignment,
)

CURRENT_VERSION = "KERNEL-DYNAMICS-CORE-3.4"
SOURCE_VERSION = "KERNEL-DYNAMICS-CORE-3.3"


@dataclass(frozen=True)
class KernelDynamicsCore34Receipt:
    current_version: str
    source_version: str
    semantic_kernel_adapter_ready: bool
    semantic_carrier_projection_loaded: bool
    semantic_carrier_to_kernel_carrier_ready: bool
    kernel_competition_readout_from_semantic_carrier_ready: bool
    kernel_collapse_regroup_dry_run_from_semantic_carrier_ready: bool
    semantic_lineage_ref_preserved: bool
    active_semantic_holder_identity_not_continued: bool
    trace_not_direct_semantic_holder: bool
    next_semantic_competition_ready: bool
    legacy_semantic_collapse_not_used_as_primary: bool
    legacy_semantic_regroup_not_used_as_primary: bool
    semantic_memory_not_written: bool
    runtime_not_started: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    semantic_carrier_count: int
    kernel_carrier_count: int
    projected_total_q: float
    projected_q_conserved: bool
    collapsed_kernel_holder_key: str
    next_kernel_holder_key: str
    collapsed_semantic_holder_key: str
    next_semantic_holder_key: str
    source_dominance_score: float
    regroup_dominance_score: float
    source_entropy_score: float
    regroup_entropy_score: float
    released_trace_key: str
    kernel_regroup_candidate_count: int
    kernel_dynamics_core_3_4_ready: bool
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


def generate_kernel_dynamics_core_3_4_receipt() -> Dict[str, object]:
    config = SemanticKernelAdapterConfig(
        adapter_id="kernel_dynamics_core_3_4:semantic_kernel_adapter",
        existence_budget=ExistenceBudget(total_q=1.0),
        structural_support_scale=0.12,
        recurrence_support_scale=0.01,
        field_match_scale=0.04,
        regroup_candidate_count=4,
    )
    result = run_semantic_kernel_adapter_alignment(
        semantic_carriers=build_sample_semantic_carriers(),
        config=config,
    )

    kernel_result = result.kernel_result
    collapsed_kernel_key = kernel_result.collapse_event.collapsed_carrier_key
    next_kernel_key = kernel_result.next_holder_state.holder_key if kernel_result.next_holder_state else ""
    collapsed_semantic_key = result.projection.kernel_to_semantic_keys.get(collapsed_kernel_key, "")
    next_semantic_key = result.projection.kernel_to_semantic_keys.get(next_kernel_key, "")

    kernel_dynamics_core_3_4_ready = all(
        (
            result.semantic_kernel_adapter_ready,
            result.semantic_carrier_projection_loaded,
            result.semantic_carrier_to_kernel_carrier_ready,
            result.kernel_competition_readout_from_semantic_carrier_ready,
            result.kernel_collapse_regroup_dry_run_from_semantic_carrier_ready,
            result.semantic_lineage_ref_preserved,
            result.active_semantic_holder_identity_not_continued,
            result.trace_not_direct_semantic_holder,
            result.next_semantic_competition_ready,
            result.legacy_semantic_collapse_not_used_as_primary,
            result.legacy_semantic_regroup_not_used_as_primary,
            result.semantic_memory_not_written,
            result.runtime_not_started,
            result.output_not_created,
            result.corpus_not_loaded,
            result.vector_not_connected,
            result.frontend_not_started,
        )
    )

    receipt = KernelDynamicsCore34Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        semantic_kernel_adapter_ready=result.semantic_kernel_adapter_ready,
        semantic_carrier_projection_loaded=result.semantic_carrier_projection_loaded,
        semantic_carrier_to_kernel_carrier_ready=result.semantic_carrier_to_kernel_carrier_ready,
        kernel_competition_readout_from_semantic_carrier_ready=result.kernel_competition_readout_from_semantic_carrier_ready,
        kernel_collapse_regroup_dry_run_from_semantic_carrier_ready=result.kernel_collapse_regroup_dry_run_from_semantic_carrier_ready,
        semantic_lineage_ref_preserved=result.semantic_lineage_ref_preserved,
        active_semantic_holder_identity_not_continued=result.active_semantic_holder_identity_not_continued,
        trace_not_direct_semantic_holder=result.trace_not_direct_semantic_holder,
        next_semantic_competition_ready=result.next_semantic_competition_ready,
        legacy_semantic_collapse_not_used_as_primary=result.legacy_semantic_collapse_not_used_as_primary,
        legacy_semantic_regroup_not_used_as_primary=result.legacy_semantic_regroup_not_used_as_primary,
        semantic_memory_not_written=result.semantic_memory_not_written,
        runtime_not_started=result.runtime_not_started,
        output_not_created=result.output_not_created,
        corpus_not_loaded=result.corpus_not_loaded,
        vector_not_connected=result.vector_not_connected,
        frontend_not_started=result.frontend_not_started,
        semantic_carrier_count=result.projection.semantic_carrier_count,
        kernel_carrier_count=result.projection.kernel_carrier_count,
        projected_total_q=result.projection.total_q,
        projected_q_conserved=result.projection.q_conserved,
        collapsed_kernel_holder_key=collapsed_kernel_key,
        next_kernel_holder_key=next_kernel_key,
        collapsed_semantic_holder_key=collapsed_semantic_key,
        next_semantic_holder_key=next_semantic_key,
        source_dominance_score=kernel_result.source_collapse_step.competition_field.dominance_score,
        regroup_dominance_score=kernel_result.regroup_competition_field.dominance_score,
        source_entropy_score=kernel_result.source_collapse_step.competition_field.entropy_score,
        regroup_entropy_score=kernel_result.regroup_competition_field.entropy_score,
        released_trace_key=kernel_result.trace_state.trace_key,
        kernel_regroup_candidate_count=len(kernel_result.regroup_event.regroup_candidate_keys),
        kernel_dynamics_core_3_4_ready=kernel_dynamics_core_3_4_ready,
        close_mode="semantic_dynamics_kernel_adapter_alignment_only",
    )
    return asdict(receipt)


def main() -> None:
    receipt = generate_kernel_dynamics_core_3_4_receipt()
    print("=== KERNEL DYNAMICS CORE 3.4 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
