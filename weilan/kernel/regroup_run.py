"""WeiLan kernel: collapse / trace / regroup / next competition dry run.

KERNEL-DYNAMICS-CORE-3.3 executes a kernel-only dry run for the second half of
the core loop:

collapse_ready -> CollapseEvent -> TraceState -> RegroupEvent -> NextCompetition

The active holder identity is broken. Semantic or structural lineage is kept
only as weak trace. Trace may shape regroup material, but it cannot directly
restore the old holder as the next active holder.
"""

from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseEvent
from weilan.kernel.cycle import KernelCycleInput, build_kernel_competition_field, read_kernel_holder_state
from weilan.kernel.dry_run import (
    KernelCompetitionDryRunConfig,
    KernelCompetitionDryRunResult,
    KernelCompetitionDryRunStep,
    run_kernel_competition_pressure_dry_run,
)
from weilan.kernel.dynamics import CompetitionField, HolderState
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.regroup import RegroupEvent, RegroupTransition, TraceState


@dataclass(frozen=True)
class KernelCollapseRegroupConfig:
    """Configuration for kernel collapse / regroup dry run."""

    run_id: str
    regroup_candidate_count: int = 4
    existence_budget: ExistenceBudget = field(default_factory=ExistenceBudget)


@dataclass(frozen=True)
class KernelCollapseRegroupResult:
    """Receipt-friendly result for KERNEL-DYNAMICS-CORE-3.3."""

    run_id: str
    source_dry_run: KernelCompetitionDryRunResult
    source_collapse_step: KernelCompetitionDryRunStep
    collapse_event: CollapseEvent
    trace_state: TraceState
    regroup_transition: RegroupTransition
    regroup_event: RegroupEvent
    regroup_carriers: Dict[str, Carrier]
    regroup_competition_field: CompetitionField
    next_holder_state: Optional[HolderState]
    source_competition_pressure_dry_run_ready: bool
    collapse_ready_observed: bool
    collapse_event_created: bool
    collapse_is_discrete_jump: bool
    old_active_holder_identity_not_continued: bool
    semantic_lineage_ref_preserved: bool
    trace_emitted: bool
    trace_weakly_preserved: bool
    trace_not_direct_holder: bool
    regroup_event_created: bool
    released_q_preserved: bool
    total_q_preserved_through_collapse: bool
    total_q_preserved_through_regroup: bool
    q_conserved_after_regroup: bool
    dominance_reduced_after_collapse: bool
    entropy_increased_after_regroup: bool
    new_carrier_field_created: bool
    old_holder_not_direct_new_holder: bool
    next_competition_ready: bool
    collapse_apply_executed_in_dry_run: bool
    regroup_executed_in_dry_run: bool
    semantic_specific_logic_not_required: bool
    runtime_not_started: bool = True
    memory_not_written: bool = True
    output_not_created: bool = True
    corpus_not_loaded: bool = True
    vector_not_connected: bool = True
    frontend_not_started: bool = True


def _select_collapse_step(dry_run_result: KernelCompetitionDryRunResult) -> KernelCompetitionDryRunStep:
    ready_steps = [
        step for step in dry_run_result.steps if step.collapse_gate_decision.collapse_ready
    ]
    if ready_steps:
        return ready_steps[0]
    return max(
        dry_run_result.steps,
        key=lambda step: step.attractor_readout.collapse_attractor_strength,
    )


def _build_collapse_event(
    run_id: str,
    source_step: KernelCompetitionDryRunStep,
) -> CollapseEvent:
    holder_key = source_step.holder_state.holder_key
    pre_q = source_step.q_distribution[holder_key]
    trace_key = f"trace:{run_id}:{holder_key}"
    return CollapseEvent(
        event_id=f"collapse_event:{run_id}:{source_step.step_index}",
        collapsed_carrier_key=holder_key,
        pre_q=pre_q,
        post_q=0.0,
        released_q=pre_q,
        collapse_score=source_step.collapse_gate_decision.collapse_score,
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


def _build_trace_state(
    run_id: str,
    collapse_event: CollapseEvent,
    source_holder: HolderState,
) -> TraceState:
    trace_key = collapse_event.released_trace_keys[0]
    return TraceState(
        trace_key=trace_key,
        source_event_id=collapse_event.event_id,
        source_carrier_key=collapse_event.collapsed_carrier_key,
        trace_q=collapse_event.released_q,
        lineage_refs=(source_holder.holder_key, f"holder_epoch:{run_id}:{source_holder.persistence_steps}"),
        weak_seed_allowed=True,
        direct_holder_allowed=False,
    )


def _build_regroup_carriers(
    source_carriers: Dict[str, Carrier],
    source_step: KernelCompetitionDryRunStep,
    collapse_event: CollapseEvent,
    trace_state: TraceState,
    config: KernelCollapseRegroupConfig,
) -> Dict[str, Carrier]:
    holder_key = collapse_event.collapsed_carrier_key
    regroup_carriers: Dict[str, Carrier] = {}

    for key, carrier in source_carriers.items():
        if key == holder_key:
            continue
        regroup_carriers[key] = Carrier(
            carrier_key=carrier.carrier_key,
            carrier_type=carrier.carrier_type,
            q=source_step.q_distribution.get(key, carrier.q),
            signature=carrier.signature,
            source_ref=carrier.source_ref,
            relations=carrier.relations + (f"after_collapse:{collapse_event.event_id}",),
            active=True,
        )

    candidate_count = max(2, config.regroup_candidate_count)
    candidate_q = collapse_event.released_q / candidate_count
    for index in range(candidate_count):
        candidate_key = f"regroup:{trace_state.trace_key}:{index}"
        regroup_carriers[candidate_key] = Carrier(
            carrier_key=candidate_key,
            carrier_type="kernel_regroup_candidate",
            q=candidate_q,
            signature=("regroup", trace_state.source_carrier_key, index),
            source_ref=trace_state.trace_key,
            relations=(
                f"lineage_from:{trace_state.source_carrier_key}",
                f"weak_trace:{trace_state.trace_key}",
                "direct_holder_allowed:false",
            ),
            active=True,
        )

    normalized = config.existence_budget.normalize(
        {key: carrier.q for key, carrier in regroup_carriers.items()}
    )
    return {
        key: Carrier(
            carrier_key=carrier.carrier_key,
            carrier_type=carrier.carrier_type,
            q=normalized.get(key, carrier.q),
            signature=carrier.signature,
            source_ref=carrier.source_ref,
            relations=carrier.relations,
            active=carrier.active,
        )
        for key, carrier in regroup_carriers.items()
    }


def _build_regroup_transition(
    run_id: str,
    collapse_event: CollapseEvent,
    trace_state: TraceState,
    pre_total_q: float,
    post_total_q: float,
    regroup_candidate_keys: Tuple[str, ...],
    q_conserved: bool,
) -> RegroupTransition:
    return RegroupTransition(
        transition_id=f"regroup_transition:{run_id}",
        source_collapse_event_id=collapse_event.event_id,
        source_trace_keys=(trace_state.trace_key,),
        regroup_candidate_keys=regroup_candidate_keys,
        pre_total_q=pre_total_q,
        post_total_q=post_total_q,
        q_conserved=q_conserved,
        old_holder_identity_continues=False,
        source_lineage_only=True,
        trace_not_direct_holder=True,
        next_competition_required=True,
        regroup_committed=True,
    )


def _build_regroup_event(
    run_id: str,
    collapse_event: CollapseEvent,
    trace_state: TraceState,
    regroup_candidate_keys: Tuple[str, ...],
    post_total_q: float,
    next_cycle_ready: bool,
) -> RegroupEvent:
    return RegroupEvent(
        event_id=f"regroup_event:{run_id}",
        source_collapse_event_id=collapse_event.event_id,
        regroup_candidate_keys=regroup_candidate_keys,
        regroup_total_q=post_total_q,
        next_cycle_ready=next_cycle_ready,
        source_trace_keys=(trace_state.trace_key,),
        old_holder_identity_continues=False,
        source_lineage_only=True,
        trace_not_direct_holder=True,
        next_competition_required=True,
    )


def run_kernel_collapse_regroup_dry_run(
    carriers: Dict[str, Carrier],
    competition_config: KernelCompetitionDryRunConfig,
    regroup_config: KernelCollapseRegroupConfig,
) -> KernelCollapseRegroupResult:
    """Run kernel-only collapse / trace / regroup / next competition dry run."""

    source_dry_run = run_kernel_competition_pressure_dry_run(
        carriers=carriers,
        config=competition_config,
    )
    source_step = _select_collapse_step(source_dry_run)
    collapse_ready_observed = any(
        step.collapse_gate_decision.collapse_ready for step in source_dry_run.steps
    )
    source_carriers_at_step = {
        key: Carrier(
            carrier_key=carrier.carrier_key,
            carrier_type=carrier.carrier_type,
            q=source_step.q_distribution.get(key, carrier.q),
            signature=carrier.signature,
            source_ref=carrier.source_ref,
            relations=carrier.relations,
            active=carrier.active,
        )
        for key, carrier in carriers.items()
    }

    collapse_event = _build_collapse_event(regroup_config.run_id, source_step)
    trace_state = _build_trace_state(
        run_id=regroup_config.run_id,
        collapse_event=collapse_event,
        source_holder=source_step.holder_state,
    )
    regroup_carriers = _build_regroup_carriers(
        source_carriers=source_carriers_at_step,
        source_step=source_step,
        collapse_event=collapse_event,
        trace_state=trace_state,
        config=regroup_config,
    )

    regroup_cycle_input = KernelCycleInput(
        cycle_id=f"{regroup_config.run_id}:next_competition",
        carriers=regroup_carriers,
        existence_budget=regroup_config.existence_budget,
    )
    regroup_competition_field = build_kernel_competition_field(regroup_cycle_input)
    next_holder_state = read_kernel_holder_state(regroup_competition_field)

    pre_total_q = sum(source_step.q_distribution.values())
    post_total_q = sum(carrier.q for carrier in regroup_carriers.values())
    q_conserved_after_regroup = regroup_config.existence_budget.check_conserved(
        {key: carrier.q for key, carrier in regroup_carriers.items()}
    )
    regroup_candidate_keys = tuple(
        key for key, carrier in regroup_carriers.items()
        if carrier.carrier_type == "kernel_regroup_candidate"
    )
    next_competition_ready = bool(
        regroup_competition_field.carrier_count > 0
        and next_holder_state is not None
        and next_holder_state.holder_key != collapse_event.collapsed_carrier_key
    )

    regroup_transition = _build_regroup_transition(
        run_id=regroup_config.run_id,
        collapse_event=collapse_event,
        trace_state=trace_state,
        pre_total_q=pre_total_q,
        post_total_q=post_total_q,
        regroup_candidate_keys=regroup_candidate_keys,
        q_conserved=q_conserved_after_regroup,
    )
    regroup_event = _build_regroup_event(
        run_id=regroup_config.run_id,
        collapse_event=collapse_event,
        trace_state=trace_state,
        regroup_candidate_keys=regroup_candidate_keys,
        post_total_q=post_total_q,
        next_cycle_ready=next_competition_ready,
    )

    old_max_q = max(source_step.q_distribution.values())
    new_max_q = max(regroup_competition_field.q_distribution.values())
    entropy_increased = regroup_competition_field.entropy_score > source_step.competition_field.entropy_score
    dominance_reduced = new_max_q < old_max_q
    released_q_preserved = abs(trace_state.trace_q - collapse_event.released_q) <= regroup_config.existence_budget.epsilon
    total_q_preserved_through_collapse = abs(
        collapse_event.post_q + collapse_event.released_q - collapse_event.pre_q
    ) <= regroup_config.existence_budget.epsilon
    total_q_preserved_through_regroup = abs(post_total_q - pre_total_q) <= regroup_config.existence_budget.epsilon
    semantic_lineage_ref_preserved = bool(trace_state.lineage_refs)

    return KernelCollapseRegroupResult(
        run_id=regroup_config.run_id,
        source_dry_run=source_dry_run,
        source_collapse_step=source_step,
        collapse_event=collapse_event,
        trace_state=trace_state,
        regroup_transition=regroup_transition,
        regroup_event=regroup_event,
        regroup_carriers=regroup_carriers,
        regroup_competition_field=regroup_competition_field,
        next_holder_state=next_holder_state,
        source_competition_pressure_dry_run_ready=source_dry_run.q_conserved_all_steps
        and source_dry_run.pressure_accumulation_observed
        and source_dry_run.collapse_gate_readable_all_steps,
        collapse_ready_observed=collapse_ready_observed,
        collapse_event_created=collapse_event.trace_emitted and collapse_event.regroup_required,
        collapse_is_discrete_jump=collapse_event.old_identity_continues is False
        and collapse_event.post_q == 0.0
        and collapse_event.released_q > 0.0,
        old_active_holder_identity_not_continued=not collapse_event.old_identity_continues,
        semantic_lineage_ref_preserved=semantic_lineage_ref_preserved,
        trace_emitted=collapse_event.trace_emitted,
        trace_weakly_preserved=trace_state.weak_seed_allowed,
        trace_not_direct_holder=not trace_state.direct_holder_allowed
        and regroup_transition.trace_not_direct_holder
        and regroup_event.trace_not_direct_holder,
        regroup_event_created=regroup_event.next_cycle_ready,
        released_q_preserved=released_q_preserved,
        total_q_preserved_through_collapse=total_q_preserved_through_collapse,
        total_q_preserved_through_regroup=total_q_preserved_through_regroup,
        q_conserved_after_regroup=q_conserved_after_regroup,
        dominance_reduced_after_collapse=dominance_reduced,
        entropy_increased_after_regroup=entropy_increased,
        new_carrier_field_created=regroup_competition_field.carrier_count > source_step.competition_field.carrier_count,
        old_holder_not_direct_new_holder=next_holder_state is not None
        and next_holder_state.holder_key != collapse_event.collapsed_carrier_key,
        next_competition_ready=next_competition_ready,
        collapse_apply_executed_in_dry_run=True,
        regroup_executed_in_dry_run=True,
        semantic_specific_logic_not_required=True,
        runtime_not_started=True,
        memory_not_written=True,
        output_not_created=True,
        corpus_not_loaded=True,
        vector_not_connected=True,
        frontend_not_started=True,
    )


__all__ = [
    "KernelCollapseRegroupConfig",
    "KernelCollapseRegroupResult",
    "run_kernel_collapse_regroup_dry_run",
]
