"""WeiLan kernel: continuous state-machine step.

KERNEL-STATE-MACHINE-1.2 turns the kernel operator authority readout into a
committed next kernel state. KERNEL-COLLAPSE-REGROUP-PATH-1.3 routes gate-ready
collapse / regroup through the hardened kernel path.
"""

from dataclasses import replace
from typing import Dict

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse_regroup_path import (
    KernelCollapseRegroupPathConfig,
    apply_kernel_collapse_regroup_path,
)
from weilan.kernel.cycle import (
    KernelCycleInput,
    build_kernel_competition_field,
    build_kernel_next_cycle_decision,
    read_kernel_holder_state,
    read_kernel_operator_authority,
)
from weilan.kernel.dynamics import CompetitionTransition, HolderState, PressureState
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.guards import ConservationGuard, VoidGuard
from weilan.kernel.operators import CompetitionOperatorReadout
from weilan.kernel.state import (
    KernelGuardSummary,
    KernelState,
    KernelStepConfig,
    KernelStepInput,
    KernelStepResult,
    KernelTransitionEvent,
)


def _active_carriers(carriers: Dict[str, Carrier]) -> Dict[str, Carrier]:
    return {key: carrier for key, carrier in carriers.items() if carrier.active}


def _stabilizable_carriers(carriers: Dict[str, Carrier]) -> Dict[str, Carrier]:
    void_guard = VoidGuard()
    return {
        key: carrier
        for key, carrier in carriers.items()
        if carrier.active and void_guard.check(carrier)
    }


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


def _normalize_carriers(carriers: Dict[str, Carrier], total_q: float = 1.0) -> Dict[str, Carrier]:
    budget = ExistenceBudget(total_q=total_q)
    stabilizable = _stabilizable_carriers(carriers)
    q_map = budget.normalize({key: carrier.q for key, carrier in stabilizable.items()})
    return {
        key: _copy_carrier(carriers[key], q=q_map.get(key, 0.0), active=q_map.get(key, 0.0) > 0.0)
        for key in carriers
        if key in q_map and q_map[key] > 0.0
    }


def _merge_carrier_delta(state: KernelState, carrier_delta: Dict[str, Carrier]) -> Dict[str, Carrier]:
    merged = dict(state.carriers)
    for key, carrier in carrier_delta.items():
        merged[key] = carrier
    return _normalize_carriers(merged, state.total_q)


def _holder_persistence(previous_holder: HolderState, new_holder: HolderState) -> int:
    if not new_holder:
        return 0
    if previous_holder and previous_holder.holder_key == new_holder.holder_key:
        return previous_holder.persistence_steps + 1
    return 1


def _update_pressure_states(
    pressure_states: Dict[str, PressureState],
    holder: HolderState,
    dominance_score: float,
    diversity_loss_score: float,
    config: KernelStepConfig,
) -> Dict[str, PressureState]:
    updated: Dict[str, PressureState] = {}
    for key, pressure in pressure_states.items():
        if not holder or key != holder.holder_key:
            next_pressure = max(0.0, pressure.pressure_score - config.pressure_decay_rate)
            next_fatigue = max(0.0, pressure.fatigue_score - config.fatigue_decay_rate)
            if next_pressure > 0.0 or next_fatigue > 0.0:
                updated[key] = PressureState(
                    carrier_key=key,
                    pressure_score=next_pressure,
                    fatigue_score=next_fatigue,
                    accumulated_steps=max(0, pressure.accumulated_steps - 1),
                    release_required=False,
                )
    if holder:
        previous = pressure_states.get(holder.holder_key)
        pressure_base = previous.pressure_score if previous else 0.0
        fatigue_base = previous.fatigue_score if previous else 0.0
        accumulated = previous.accumulated_steps if previous else 0
        pressure_growth = (dominance_score + diversity_loss_score) * config.pressure_growth_rate
        fatigue_growth = dominance_score * config.fatigue_growth_rate
        updated[holder.holder_key] = PressureState(
            carrier_key=holder.holder_key,
            pressure_score=min(1.0, pressure_base + pressure_growth),
            fatigue_score=min(1.0, fatigue_base + fatigue_growth),
            accumulated_steps=accumulated + 1,
            release_required=False,
        )
    return updated


def _difference_score(carriers: Dict[str, Carrier]) -> float:
    active_values = [carrier.q for carrier in carriers.values() if carrier.active]
    if len(active_values) < 2:
        return 0.0
    return max(active_values) - min(active_values)


def _commit_competition_transfer(
    carriers: Dict[str, Carrier],
    competition_readout: CompetitionOperatorReadout,
    config: KernelStepConfig,
) -> Dict[str, Carrier]:
    """Commit a conserved advantage-field transfer.

    This keeps the first implementation small, but avoids reducing competition to
    a single winner/loser swap. Positive-advantage carriers receive q from the
    negative-advantage side in proportion to their read advantage.
    """

    if not competition_readout or not competition_readout.conserved_q_transfer_ready:
        return _normalize_carriers(carriers)

    positives = {
        key: competition_readout.advantage_readouts[key].total_advantage
        for key in competition_readout.positive_advantage_keys
        if key in carriers and carriers[key].active
    }
    negatives = {
        key: abs(competition_readout.advantage_readouts[key].total_advantage)
        for key in competition_readout.negative_advantage_keys
        if key in carriers and carriers[key].active
    }
    positive_total = sum(positives.values())
    negative_total = sum(negatives.values())
    if positive_total <= 0.0 or negative_total <= 0.0:
        return _normalize_carriers(carriers)

    active_total_q = sum(carrier.q for carrier in carriers.values() if carrier.active)
    transfer_budget = min(config.max_transfer_rate, active_total_q * config.max_transfer_rate)
    donor_capacity = sum(carriers[key].q for key in negatives)
    transfer_budget = min(transfer_budget, donor_capacity)
    if transfer_budget <= 0.0:
        return _normalize_carriers(carriers)

    next_q = {key: carrier.q for key, carrier in carriers.items()}
    for donor_key, donor_weight in negatives.items():
        donor_release = min(
            next_q[donor_key],
            transfer_budget * (donor_weight / negative_total),
        )
        next_q[donor_key] = max(0.0, next_q[donor_key] - donor_release)
        for receiver_key, receiver_weight in positives.items():
            next_q[receiver_key] = next_q.get(receiver_key, 0.0) + donor_release * (receiver_weight / positive_total)

    next_carriers = {
        key: _copy_carrier(carrier, q=next_q.get(key, carrier.q))
        for key, carrier in carriers.items()
    }
    return _normalize_carriers(next_carriers)


def run_kernel_step(step_input: KernelStepInput) -> KernelStepResult:
    """Commit one kernel state-machine step."""

    pre_state = step_input.state
    config = step_input.config
    pre_holder_key = pre_state.holder_state.holder_key if pre_state.holder_state else ""
    step_index = pre_state.step_index + 1

    carriers = _merge_carrier_delta(pre_state, step_input.carrier_delta)
    cycle_input = KernelCycleInput(
        cycle_id=f"kernel_step:{step_index}",
        carriers=carriers,
        existence_budget=ExistenceBudget(total_q=pre_state.total_q),
    )
    competition_field = build_kernel_competition_field(cycle_input)
    holder = read_kernel_holder_state(competition_field)
    if holder:
        holder = replace(
            holder,
            persistence_steps=_holder_persistence(pre_state.holder_state, holder),
        )

    pressure_for_holder = pre_state.pressure_states.get(holder.holder_key) if holder else None
    authority = read_kernel_operator_authority(
        carriers=_stabilizable_carriers(carriers),
        competition_field=competition_field,
        holder_state=holder,
        pressure_state=pressure_for_holder,
        structural_supports=step_input.structural_supports,
        recurrence_supports=step_input.recurrence_supports,
        field_matches=step_input.field_matches,
        void_penalties=step_input.void_penalties,
        persistence_steps=holder.persistence_steps if holder else 0,
    )
    cycle_decision = build_kernel_next_cycle_decision(cycle_input, competition_field, authority.collapse_gate_decision)

    collapse_event = None
    regroup_event = None
    trace_state = None
    competition_transition = None
    collapse_path_result = None
    collapse_applied = False
    regroup_applied = False
    competition_committed = False
    next_pressure_states = dict(pre_state.pressure_states)

    if authority.collapse_gate_decision.collapse_ready and holder and config.allow_collapse_apply:
        collapse_path_result = apply_kernel_collapse_regroup_path(
            step_index=step_index,
            carriers=carriers,
            holder_state=holder,
            collapse_gate_decision=authority.collapse_gate_decision,
            regroup_contract=authority.regroup_contract,
            config=KernelCollapseRegroupPathConfig(
                collapse_release_ratio=config.collapse_release_ratio,
                regroup_candidate_count=config.regroup_candidate_count,
                min_active_q=config.min_active_q,
            ),
        )
        carriers = collapse_path_result.next_carriers
        collapse_event = collapse_path_result.collapse_result.collapse_event
        trace_state = collapse_path_result.collapse_result.trace_state
        regroup_event = collapse_path_result.regroup_result.regroup_event
        next_pressure_states.pop(holder.holder_key, None)
        collapse_applied = True
        regroup_applied = True
    else:
        pre_total = sum(carrier.q for carrier in carriers.values() if carrier.active)
        pre_difference = _difference_score(carriers)
        carriers = _commit_competition_transfer(carriers, authority.competition_readout, config)
        post_total = sum(carrier.q for carrier in carriers.values() if carrier.active)
        post_difference = _difference_score(carriers)
        competition_transition = CompetitionTransition(
            transition_id=f"competition:kernel_step:{step_index}",
            pre_total_q=pre_total,
            post_total_q=post_total,
            q_conserved=abs(pre_total - post_total) <= 1e-9,
            difference_amplified=post_difference >= pre_difference,
            holder_key=holder.holder_key if holder else "",
            competition_committed=True,
            pre_difference_score=pre_difference,
            post_difference_score=post_difference,
            transfer_mode="conserved_advantage_field_transfer",
        )
        competition_committed = True
        diversity_loss = max(0.0, 1.0 - competition_field.entropy_score)
        next_pressure_states = _update_pressure_states(
            pre_state.pressure_states,
            holder,
            competition_field.dominance_score,
            diversity_loss,
            config,
        )

    post_cycle_input = KernelCycleInput(
        cycle_id=f"kernel_step:{step_index}:post",
        carriers=carriers,
        existence_budget=ExistenceBudget(total_q=pre_state.total_q),
    )
    post_field = build_kernel_competition_field(post_cycle_input)
    post_holder = read_kernel_holder_state(post_field)
    if post_holder and holder and post_holder.holder_key == holder.holder_key and not collapse_applied:
        post_holder = replace(post_holder, persistence_steps=holder.persistence_steps)
    elif post_holder:
        post_holder = replace(post_holder, persistence_steps=1)
    post_holder_key = post_holder.holder_key if post_holder else ""

    transition_event = KernelTransitionEvent(
        transition_id=f"kernel_transition:{step_index}",
        step_index=step_index,
        action="collapse_regroup" if collapse_applied else "competition_step",
        pre_holder_key=pre_holder_key,
        post_holder_key=post_holder_key,
        collapse_applied=collapse_applied,
        regroup_applied=regroup_applied,
        competition_committed=competition_committed,
        q_conserved=True,
        transition_mode="hardened_collapse_regroup_path" if collapse_applied else "kernel_state_machine_step",
    )

    trace_states = dict(pre_state.trace_states)
    if trace_state:
        trace_states[trace_state.trace_key] = trace_state
    collapse_events = pre_state.collapse_events + ((collapse_event,) if collapse_event else ())
    regroup_events = pre_state.regroup_events + ((regroup_event,) if regroup_event else ())
    transition_events = pre_state.transition_events + (transition_event,)

    post_state = KernelState(
        state_id=pre_state.state_id,
        step_index=step_index,
        carriers=carriers,
        holder_state=post_holder,
        pressure_states=next_pressure_states,
        trace_states=trace_states,
        collapse_events=collapse_events,
        regroup_events=regroup_events,
        transition_events=transition_events,
        last_competition_field=post_field,
        last_authority_readout=authority,
        last_cycle_decision=cycle_decision,
        total_q=pre_state.total_q,
        state_mode="kernel_continuous_state",
    )

    conservation_guard = ConservationGuard()
    q_conserved = conservation_guard.check(
        {key: carrier.q for key, carrier in _active_carriers(carriers).items()},
        total_q=pre_state.total_q,
    )
    void_guard = VoidGuard()
    void_boundary_valid = all(void_guard.check(carrier) for carrier in _active_carriers(carriers).values())
    old_holder_identity_not_continued = True
    trace_not_direct_holder = True
    if collapse_event:
        old_holder_identity_not_continued = post_holder_key != collapse_event.collapsed_carrier_key
        trace_not_direct_holder = bool(trace_state and not trace_state.direct_holder_allowed)

    guard_summary = KernelGuardSummary(
        q_conserved=q_conserved,
        void_boundary_valid=void_boundary_valid,
        old_holder_identity_not_continued=old_holder_identity_not_continued,
        trace_not_direct_holder=trace_not_direct_holder,
        legacy_threshold_gate_not_primary=True,
        forced_probe_collapse_not_used=True,
        runtime_not_started=True,
        memory_not_written=True,
        output_not_created=True,
        corpus_not_loaded=True,
        vector_not_connected=True,
        frontend_not_started=True,
    )

    return KernelStepResult(
        step_id=f"kernel_step:{step_index}",
        pre_state=pre_state,
        post_state=post_state,
        competition_field=competition_field,
        authority_readout=authority,
        transition_event=transition_event,
        guard_summary=guard_summary,
        competition_transition=competition_transition,
        collapse_event=collapse_event,
        regroup_event=regroup_event,
        state_advanced=post_state.step_index == pre_state.step_index + 1,
        operator_authority_used=bool(authority and authority.operator_authority_used),
        runtime_not_started=True,
        memory_not_written=True,
        output_not_created=True,
        corpus_not_loaded=True,
        vector_not_connected=True,
        frontend_not_started=True,
    )


__all__ = ["run_kernel_step"]
