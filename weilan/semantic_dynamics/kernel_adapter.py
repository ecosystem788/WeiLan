"""WeiLan semantic dynamics: adapter into kernel dynamics.

KERNEL-DYNAMICS-CORE-3.4 aligns semantic dynamics with the kernel. Semantic
objects are projected into kernel Carrier objects, then the kernel competition /
collapse / regroup dry run is used as the primary dynamics path.

Legacy semantic collapse / regroup modules are kept as references, but this
adapter does not call them as the primary path.
"""

from dataclasses import dataclass, field
from typing import Dict, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.dry_run import KernelCompetitionDryRunConfig
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.regroup_run import (
    KernelCollapseRegroupConfig,
    KernelCollapseRegroupResult,
    run_kernel_collapse_regroup_dry_run,
)
from weilan.semantic_dynamics.carrier import SemanticCarrier


@dataclass(frozen=True)
class SemanticKernelAdapterConfig:
    """Configuration for semantic-to-kernel adapter alignment."""

    adapter_id: str
    existence_budget: ExistenceBudget = field(default_factory=ExistenceBudget)
    structural_support_scale: float = 0.12
    recurrence_support_scale: float = 0.01
    field_match_scale: float = 0.04
    regroup_candidate_count: int = 4


@dataclass(frozen=True)
class SemanticKernelCarrierProjection:
    """Projection from SemanticCarrier identities into kernel Carrier identities."""

    projection_id: str
    semantic_carrier_count: int
    kernel_carrier_count: int
    total_q: float
    semantic_to_kernel_keys: Dict[str, str]
    kernel_to_semantic_keys: Dict[str, str]
    projected_kernel_carrier_keys: Tuple[str, ...]
    source_semantic_lineage_refs: Tuple[str, ...]
    q_conserved: bool = True


@dataclass(frozen=True)
class SemanticKernelAdapterResult:
    """Receipt-friendly result for semantic adapter alignment."""

    adapter_id: str
    projection: SemanticKernelCarrierProjection
    kernel_result: KernelCollapseRegroupResult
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
    runtime_not_started: bool = True
    output_not_created: bool = True
    corpus_not_loaded: bool = True
    vector_not_connected: bool = True
    frontend_not_started: bool = True


def semantic_carrier_to_kernel_carrier(semantic_carrier: SemanticCarrier) -> Carrier:
    """Project one semantic carrier into a kernel carrier."""

    kernel_key = f"kernel_carrier:{semantic_carrier.carrier_key}"
    return Carrier(
        carrier_key=kernel_key,
        carrier_type="semantic_projected_kernel_carrier",
        q=semantic_carrier.q,
        signature=(
            semantic_carrier.source_attractor_key,
            semantic_carrier.binding_count,
            *semantic_carrier.source_semantic_keys,
            *semantic_carrier.source_prestate_keys,
        ),
        source_ref=semantic_carrier.source_attractor_key,
        relations=(
            f"semantic_source:{semantic_carrier.carrier_key}",
            f"source_attractor:{semantic_carrier.source_attractor_key}",
            *tuple(f"source_semantic:{key}" for key in semantic_carrier.source_semantic_keys),
            *tuple(f"source_prestate:{key}" for key in semantic_carrier.source_prestate_keys),
        ),
        active=True,
    )


def project_semantic_carriers_to_kernel_carriers(
    semantic_carriers: Dict[str, SemanticCarrier],
    budget: ExistenceBudget,
    projection_id: str,
) -> Tuple[Dict[str, Carrier], SemanticKernelCarrierProjection]:
    """Project semantic carriers into conserved kernel carriers."""

    kernel_carriers = {
        semantic_key: semantic_carrier_to_kernel_carrier(semantic_carrier)
        for semantic_key, semantic_carrier in semantic_carriers.items()
    }
    normalized_q = budget.normalize(
        {semantic_key: carrier.q for semantic_key, carrier in kernel_carriers.items()}
    )
    semantic_to_kernel_keys = {
        semantic_key: carrier.carrier_key
        for semantic_key, carrier in kernel_carriers.items()
    }
    projected = {
        semantic_to_kernel_keys[semantic_key]: Carrier(
            carrier_key=carrier.carrier_key,
            carrier_type=carrier.carrier_type,
            q=normalized_q.get(semantic_key, carrier.q),
            signature=carrier.signature,
            source_ref=carrier.source_ref,
            relations=carrier.relations,
            active=carrier.active,
        )
        for semantic_key, carrier in kernel_carriers.items()
    }
    kernel_to_semantic_keys = {
        kernel_key: semantic_key
        for semantic_key, kernel_key in semantic_to_kernel_keys.items()
    }
    source_lineage_refs = tuple(
        sorted(
            {
                lineage_ref
                for semantic_carrier in semantic_carriers.values()
                for lineage_ref in (
                    semantic_carrier.source_semantic_keys
                    + semantic_carrier.source_prestate_keys
                    + (semantic_carrier.source_attractor_key,)
                )
                if lineage_ref
            }
        )
    )
    q_conserved = budget.check_conserved({key: carrier.q for key, carrier in projected.items()})
    projection = SemanticKernelCarrierProjection(
        projection_id=projection_id,
        semantic_carrier_count=len(semantic_carriers),
        kernel_carrier_count=len(projected),
        total_q=sum(carrier.q for carrier in projected.values()),
        semantic_to_kernel_keys=semantic_to_kernel_keys,
        kernel_to_semantic_keys=kernel_to_semantic_keys,
        projected_kernel_carrier_keys=tuple(sorted(projected.keys())),
        source_semantic_lineage_refs=source_lineage_refs,
        q_conserved=q_conserved,
    )
    return projected, projection


def _semantic_support_maps(
    semantic_carriers: Dict[str, SemanticCarrier],
    projection: SemanticKernelCarrierProjection,
    config: SemanticKernelAdapterConfig,
) -> Tuple[Dict[str, float], Dict[str, float], Dict[str, float], Dict[str, float]]:
    structural_supports: Dict[str, float] = {}
    recurrence_supports: Dict[str, float] = {}
    field_matches: Dict[str, float] = {}
    void_penalties: Dict[str, float] = {}

    for semantic_key, semantic_carrier in semantic_carriers.items():
        kernel_key = projection.semantic_to_kernel_keys[semantic_key]
        structural_supports[kernel_key] = semantic_carrier.support_strength * config.structural_support_scale
        recurrence_supports[kernel_key] = semantic_carrier.binding_count * config.recurrence_support_scale
        field_matches[kernel_key] = semantic_carrier.dominance * config.field_match_scale
        void_penalties[kernel_key] = 0.0

    return structural_supports, recurrence_supports, field_matches, void_penalties


def run_semantic_kernel_adapter_alignment(
    semantic_carriers: Dict[str, SemanticCarrier],
    config: SemanticKernelAdapterConfig,
) -> SemanticKernelAdapterResult:
    """Project semantic carriers into kernel and run kernel dynamics dry run."""

    kernel_carriers, projection = project_semantic_carriers_to_kernel_carriers(
        semantic_carriers=semantic_carriers,
        budget=config.existence_budget,
        projection_id=f"{config.adapter_id}:projection",
    )
    structural_supports, recurrence_supports, field_matches, void_penalties = _semantic_support_maps(
        semantic_carriers=semantic_carriers,
        projection=projection,
        config=config,
    )
    competition_config = KernelCompetitionDryRunConfig(
        run_id=f"{config.adapter_id}:kernel_competition_pressure",
        step_count=10,
        max_transfer_rate=0.035,
        pressure_growth_rate=0.18,
        fatigue_growth_rate=0.05,
        pressure_decay=0.01,
        stagnation_growth_rate=0.04,
        existence_budget=config.existence_budget,
        structural_supports=structural_supports,
        recurrence_supports=recurrence_supports,
        field_matches=field_matches,
        void_penalties=void_penalties,
    )
    regroup_config = KernelCollapseRegroupConfig(
        run_id=f"{config.adapter_id}:kernel_collapse_regroup",
        regroup_candidate_count=config.regroup_candidate_count,
        existence_budget=config.existence_budget,
    )
    kernel_result = run_kernel_collapse_regroup_dry_run(
        carriers=kernel_carriers,
        competition_config=competition_config,
        regroup_config=regroup_config,
    )

    collapsed_kernel_key = kernel_result.collapse_event.collapsed_carrier_key
    collapsed_semantic_key = projection.kernel_to_semantic_keys.get(collapsed_kernel_key, "")
    next_kernel_key = kernel_result.next_holder_state.holder_key if kernel_result.next_holder_state else ""
    next_semantic_key = projection.kernel_to_semantic_keys.get(next_kernel_key, "")
    active_semantic_holder_identity_not_continued = bool(
        collapsed_semantic_key and (not next_semantic_key or next_semantic_key != collapsed_semantic_key)
    )
    semantic_lineage_ref_preserved = bool(
        projection.source_semantic_lineage_refs
        and kernel_result.semantic_lineage_ref_preserved
        and kernel_result.trace_state.lineage_refs
    )
    trace_not_direct_semantic_holder = bool(
        kernel_result.trace_not_direct_holder
        and kernel_result.trace_state.direct_holder_allowed is False
        and active_semantic_holder_identity_not_continued
    )
    next_semantic_competition_ready = bool(
        kernel_result.next_competition_ready
        and kernel_result.regroup_competition_field.carrier_count > 0
    )
    semantic_carrier_projection_loaded = bool(semantic_carriers)
    semantic_carrier_to_kernel_carrier_ready = bool(
        projection.semantic_carrier_count == projection.kernel_carrier_count
        and projection.q_conserved
    )
    kernel_competition_readout_ready = kernel_result.source_competition_pressure_dry_run_ready
    kernel_collapse_regroup_ready = kernel_result.collapse_event_created and kernel_result.regroup_event_created
    semantic_kernel_adapter_ready = all(
        (
            semantic_carrier_projection_loaded,
            semantic_carrier_to_kernel_carrier_ready,
            kernel_competition_readout_ready,
            kernel_collapse_regroup_ready,
            semantic_lineage_ref_preserved,
            active_semantic_holder_identity_not_continued,
            trace_not_direct_semantic_holder,
            next_semantic_competition_ready,
        )
    )

    return SemanticKernelAdapterResult(
        adapter_id=config.adapter_id,
        projection=projection,
        kernel_result=kernel_result,
        semantic_kernel_adapter_ready=semantic_kernel_adapter_ready,
        semantic_carrier_projection_loaded=semantic_carrier_projection_loaded,
        semantic_carrier_to_kernel_carrier_ready=semantic_carrier_to_kernel_carrier_ready,
        kernel_competition_readout_from_semantic_carrier_ready=kernel_competition_readout_ready,
        kernel_collapse_regroup_dry_run_from_semantic_carrier_ready=kernel_collapse_regroup_ready,
        semantic_lineage_ref_preserved=semantic_lineage_ref_preserved,
        active_semantic_holder_identity_not_continued=active_semantic_holder_identity_not_continued,
        trace_not_direct_semantic_holder=trace_not_direct_semantic_holder,
        next_semantic_competition_ready=next_semantic_competition_ready,
        legacy_semantic_collapse_not_used_as_primary=True,
        legacy_semantic_regroup_not_used_as_primary=True,
        semantic_memory_not_written=True,
        runtime_not_started=True,
        output_not_created=True,
        corpus_not_loaded=True,
        vector_not_connected=True,
        frontend_not_started=True,
    )


__all__ = [
    "SemanticKernelAdapterConfig",
    "SemanticKernelAdapterProjection",
    "SemanticKernelAdapterResult",
    "project_semantic_carriers_to_kernel_carriers",
    "run_semantic_kernel_adapter_alignment",
    "semantic_carrier_to_kernel_carrier",
]
