"""WeiLan kernel: hardened collapse / regroup main path.

KERNEL-COLLAPSE-REGROUP-PATH-1.3 promotes collapse / trace / regroup from
an internal step helper into a first-class kernel path. It only applies when the
kernel CollapseGateDecision is ready; probe-forced collapse remains outside the
main path.
"""

from dataclasses import dataclass
from typing import Dict, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseEvent, CollapseGateDecision
from weilan.kernel.dynamics import HolderState
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.guards import ConservationGuard, VoidGuard
from weilan.kernel.operators import RegroupContract
from weilan.kernel.regroup import RegroupEvent, TraceState


@dataclass(frozen=True)
class KernelCollapseRegroupPathConfig:
    """Config for the hardened collapse / regroup path."""

    collapse_release_ratio: float = 1.0
    regroup_candidate_count: int = 3
    min_active_q: float = 1e-9


@dataclass(frozen=True)
class KernelCollapseApplyResult:
    """Collapse event plus trace emitted by the main path."""

    collapse_event: CollapseEvent
    trace_state: TraceState
    collapse_gate_ready_required: bool = True
    forced_probe_collapse_not_used: bool = True
    old_holder_identity_not_continued: bool = True
    trace_not_direct_holder: bool = True


@dataclass(frozen=True)
class KernelRegroupApplyResult:
    """Regroup event plus regroup carrier keys emitted by the main path."""

    regroup_event: RegroupEvent
    regroup_candidate_keys: Tuple[str, ...]
    regroup_candidates_created: bool = True
    next_competition_required: bool = True
    trace_not_direct_holder: bool = True
    pre_max_q: float = 0.0
    post_max_q: float = 0.0
    pre_effective_count: int = 0
    post_effective_count: int = 0
    pre_entropy_score: float = 0.0
    post_entropy_score: float = 0.0
    max_q_reduced: bool = True
    effective_count_not_decreased: bool = True
    entropy_not_decreased: bool = True


@dataclass(frozen=True)
class KernelCollapseRegroupPathResult:
    """Complete hardened collapse / regroup path result."""

    next_carriers: Dict[str, Carrier]
    collapse_result: KernelCollapseApplyResult
    regroup_result: KernelRegroupApplyResult
    pre_total_q: float
    post_total_q: float
    q_conserved: bool
    void_boundary_valid: bool
    regroup_distribution_valid: bool
    collapse_regroup_path_used: bool = True
    path_mode: str = "hardened_kernel_collapse_regroup_path"


def _copy_carrier(carrier: Carrier, q: float = None, active: bool = None) -> Carrier:
    return Carrier(
        carrier_key=carrier.carrier_key,
        carrier_type=carrier.carrier_type,
        q=carrier.q if q is None else q,
        signature=carrier.signature,
        source_ref=carrier.source_ref,
        relations=carrier.relations,
        active=carrier.active if active is None else active,
    )


def _active_q_map(carriers: Dict[str, Carrier]) -> Dict[str, float]:
    return {key: carrier.q for key, carrier in carriers.items() if carrier.active}


def _normalize_active_carriers(carriers: Dict[str, Carrier], total_q: float) -> Dict[str, Carrier]:
    q_map = ExistenceBudget(total_q=total_q).normalize(_active_q_map(carriers))
    return {
        key: _copy_carrier(carriers[key], q=q_map[key], active=True)
        for key in q_map
        if q_map[key] > 0.0
    }


def _max_q(carriers: Dict[str, Carrier]) -> float:
    active_values = [carrier.q for carrier in carriers.values() if carrier.active]
    return max(active_values) if active_values else 0.0


def _effective_count(carriers: Dict[str, Carrier], min_q: float) -> int:
    return sum(1 for carrier in carriers.values() if carrier.active and carrier.q > min_q)


def _entropy_score(carriers: Dict[str, Carrier]) -> float:
    active_values = [carrier.q for carrier in carriers.values() if carrier.active and carrier.q > 0.0]
    count = len(active_values)
    if count <= 1:
        return 0.0
    total_q = sum(active_values)
    if total_q <= 0.0:
        return 0.0
    # Local import keeps this path dependency-light.
    import math

    entropy = 0.0
    for value in active_values:
        normalized = value / total_q
        entropy -= normalized * math.log(normalized)
    return entropy / math.log(count)


def _require_ready_collapse(
    holder_state: HolderState,
    collapse_gate_decision: CollapseGateDecision,
    regroup_contract: RegroupContract,
) -> None:
    if not holder_state or not holder_state.holder_key:
        raise ValueError("collapse/regroup path requires an active holder_state")
    if not collapse_gate_decision.collapse_ready:
        raise ValueError("collapse/regroup path requires collapse_ready=True")
    if collapse_gate_decision.holder_key != holder_state.holder_key:
        raise ValueError("collapse decision holder does not match holder_state")
    if not regroup_contract.old_identity_not_continued:
        raise ValueError("regroup contract must break old holder identity")
    if not regroup_contract.trace_not_direct_holder:
        raise ValueError("regroup contract must block direct trace-as-holder reuse")


def apply_kernel_collapse_regroup_path(
    step_index: int,
    carriers: Dict[str, Carrier],
    holder_state: HolderState,
    collapse_gate_decision: CollapseGateDecision,
    regroup_contract: RegroupContract,
    config: KernelCollapseRegroupPathConfig = KernelCollapseRegroupPathConfig(),
) -> KernelCollapseRegroupPathResult:
    """Apply the hardened kernel collapse / regroup main path."""

    _require_ready_collapse(holder_state, collapse_gate_decision, regroup_contract)

    holder_key = holder_state.holder_key
    if holder_key not in carriers:
        raise ValueError("holder_state holder_key is not present in carriers")

    active_carriers = {key: carrier for key, carrier in carriers.items() if carrier.active}
    pre_total_q = sum(carrier.q for carrier in active_carriers.values())
    pre_max_q = _max_q(active_carriers)
    pre_effective_count = _effective_count(active_carriers, config.min_active_q)
    pre_entropy = _entropy_score(active_carriers)
    holder_carrier = active_carriers[holder_key]
    release_ratio = max(0.0, min(1.0, config.collapse_release_ratio))
    released_q = holder_carrier.q * release_ratio
    post_holder_q = max(0.0, holder_carrier.q - released_q)

    trace_key = f"trace:kernel_step:{step_index}:{holder_key}"
    collapse_event = CollapseEvent(
        event_id=f"collapse:kernel_step:{step_index}:{holder_key}",
        collapsed_carrier_key=holder_key,
        pre_q=holder_carrier.q,
        post_q=post_holder_q,
        released_q=released_q,
        collapse_score=collapse_gate_decision.collapse_score,
        released_trace_keys=(trace_key,),
        identity_reset_scope="active_holder_slot",
        old_identity_continues=False,
        difference_reduced=True,
        dominance_reduced=True,
        pressure_released=True,
        entropy_increased=True,
        trace_emitted=True,
        regroup_required=True,
        next_competition_required=True,
    )
    trace_state = TraceState(
        trace_key=trace_key,
        source_event_id=collapse_event.event_id,
        source_carrier_key=holder_key,
        trace_q=released_q,
        lineage_refs=holder_carrier.signature,
        weak_seed_allowed=True,
        direct_holder_allowed=False,
    )

    next_carriers = {
        key: _copy_carrier(carrier)
        for key, carrier in active_carriers.items()
        if key != holder_key
    }

    candidate_count = max(1, config.regroup_candidate_count)
    candidate_q = released_q / candidate_count if candidate_count else 0.0
    candidate_keys = []
    for index in range(candidate_count):
        candidate_key = f"regroup:{step_index}:{index}:{holder_key}"
        candidate_keys.append(candidate_key)
        next_carriers[candidate_key] = Carrier(
            carrier_key=candidate_key,
            carrier_type="kernel_regroup_candidate",
            q=candidate_q,
            signature=("regroup", holder_key, trace_key, str(index)),
            source_ref=trace_key,
            relations=(f"weak_trace:{trace_key}",),
            active=True,
        )

    if post_holder_q > config.min_active_q:
        remainder_key = f"collapsed_remainder:{step_index}:{holder_key}"
        next_carriers[remainder_key] = Carrier(
            carrier_key=remainder_key,
            carrier_type="kernel_collapsed_remainder",
            q=post_holder_q,
            signature=("collapsed_remainder", holder_key, trace_key),
            source_ref=trace_key,
            relations=(f"weak_trace:{trace_key}",),
            active=True,
        )

    next_carriers = _normalize_active_carriers(next_carriers, pre_total_q)
    post_total_q = sum(carrier.q for carrier in next_carriers.values() if carrier.active)
    post_max_q = _max_q(next_carriers)
    post_effective_count = _effective_count(next_carriers, config.min_active_q)
    post_entropy = _entropy_score(next_carriers)
    max_q_reduced = post_max_q < pre_max_q
    effective_count_not_decreased = post_effective_count >= pre_effective_count
    entropy_not_decreased = post_entropy >= pre_entropy
    regroup_distribution_valid = (
        max_q_reduced
        and effective_count_not_decreased
        and entropy_not_decreased
    )

    q_conserved = ConservationGuard().check(_active_q_map(next_carriers), total_q=pre_total_q)
    void_boundary_valid = all(VoidGuard().check(carrier) for carrier in next_carriers.values() if carrier.active)
    if not q_conserved:
        raise ValueError("collapse/regroup path failed q conservation")
    if not void_boundary_valid:
        raise ValueError("collapse/regroup path produced a void-boundary-invalid carrier")
    if not regroup_distribution_valid:
        raise ValueError("collapse/regroup path failed regroup distribution contract")

    regroup_event = RegroupEvent(
        event_id=f"regroup:kernel_step:{step_index}:{holder_key}",
        source_collapse_event_id=collapse_event.event_id,
        regroup_candidate_keys=tuple(candidate_keys),
        regroup_total_q=released_q,
        next_cycle_ready=True,
        source_trace_keys=(trace_key,),
        old_holder_identity_continues=False,
        source_lineage_only=True,
        trace_not_direct_holder=True,
        next_competition_required=True,
        pre_max_q=pre_max_q,
        post_max_q=post_max_q,
        pre_effective_count=pre_effective_count,
        post_effective_count=post_effective_count,
        pre_entropy_score=pre_entropy,
        post_entropy_score=post_entropy,
        max_q_reduced=max_q_reduced,
        effective_count_not_decreased=effective_count_not_decreased,
        entropy_not_decreased=entropy_not_decreased,
        regroup_distribution_valid=regroup_distribution_valid,
    )

    collapse_result = KernelCollapseApplyResult(
        collapse_event=collapse_event,
        trace_state=trace_state,
        collapse_gate_ready_required=True,
        forced_probe_collapse_not_used=True,
        old_holder_identity_not_continued=not collapse_event.old_identity_continues,
        trace_not_direct_holder=not trace_state.direct_holder_allowed,
    )
    regroup_result = KernelRegroupApplyResult(
        regroup_event=regroup_event,
        regroup_candidate_keys=tuple(candidate_keys),
        regroup_candidates_created=bool(candidate_keys),
        next_competition_required=regroup_event.next_competition_required,
        trace_not_direct_holder=regroup_event.trace_not_direct_holder,
        pre_max_q=pre_max_q,
        post_max_q=post_max_q,
        pre_effective_count=pre_effective_count,
        post_effective_count=post_effective_count,
        pre_entropy_score=pre_entropy,
        post_entropy_score=post_entropy,
        max_q_reduced=max_q_reduced,
        effective_count_not_decreased=effective_count_not_decreased,
        entropy_not_decreased=entropy_not_decreased,
    )

    return KernelCollapseRegroupPathResult(
        next_carriers=next_carriers,
        collapse_result=collapse_result,
        regroup_result=regroup_result,
        pre_total_q=pre_total_q,
        post_total_q=post_total_q,
        q_conserved=q_conserved,
        void_boundary_valid=void_boundary_valid,
        regroup_distribution_valid=regroup_distribution_valid,
        collapse_regroup_path_used=True,
        path_mode="hardened_kernel_collapse_regroup_path",
    )


__all__ = [
    "KernelCollapseApplyResult",
    "KernelCollapseRegroupPathConfig",
    "KernelCollapseRegroupPathResult",
    "KernelRegroupApplyResult",
    "apply_kernel_collapse_regroup_path",
]
