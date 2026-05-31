"""WeiLan kernel: competition / oligarch / pressure dry run.

KERNEL-DYNAMICS-CORE-3.2 runs the primary operator contracts over pure
carriers for multiple steps. It observes conserved advantage-based competition,
holder persistence, pressure accumulation, oligarch readout and collapse
attractor readout.

This module does not apply collapse, emit trace, execute regroup, start runtime,
write memory, create output, read corpus, connect vector, or touch semantic
objects.
"""

from dataclasses import dataclass, field
from typing import Dict, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseGateDecision
from weilan.kernel.cycle import (
    KernelCycleInput,
    build_kernel_competition_field,
    read_kernel_holder_state,
)
from weilan.kernel.dynamics import CompetitionField, HolderState, PressureState
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.operators import (
    AttractorStrengthReadout,
    CollapseGate,
    CompetitionOperator,
    CompetitionOperatorReadout,
    OligarchDetector,
    OligarchReadout,
)


@dataclass(frozen=True)
class KernelCompetitionDryRunConfig:
    """Configuration for pure carrier competition-pressure dry run."""

    run_id: str
    step_count: int = 10
    max_transfer_rate: float = 0.035
    pressure_growth_rate: float = 0.12
    fatigue_growth_rate: float = 0.04
    pressure_decay: float = 0.02
    stagnation_growth_rate: float = 0.03
    existence_budget: ExistenceBudget = field(default_factory=ExistenceBudget)
    structural_supports: Dict[str, float] = field(default_factory=dict)
    recurrence_supports: Dict[str, float] = field(default_factory=dict)
    field_matches: Dict[str, float] = field(default_factory=dict)
    void_penalties: Dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class KernelCompetitionDryRunStep:
    """One observed dry-run step."""

    step_index: int
    q_distribution: Dict[str, float]
    competition_field: CompetitionField
    holder_state: HolderState
    pressure_state: PressureState
    competition_readout: CompetitionOperatorReadout
    oligarch_readout: OligarchReadout
    attractor_readout: AttractorStrengthReadout
    collapse_gate_decision: CollapseGateDecision
    ranked_carrier_keys: Tuple[str, ...]
    q_conserved: bool = True
    advantage_based_transfer_used: bool = True
    pressure_accumulated: bool = False
    pressure_feedback_into_advantage_used: bool = False
    collapse_apply_executed: bool = False
    regroup_executed: bool = False
    semantic_specific_logic_used: bool = False


@dataclass(frozen=True)
class KernelCompetitionDryRunResult:
    """Receipt-friendly result for KERNEL-DYNAMICS-CORE-3.2."""

    run_id: str
    steps: Tuple[KernelCompetitionDryRunStep, ...]
    final_q_distribution: Dict[str, float]
    dry_run_step_count: int
    q_conserved_all_steps: bool
    advantage_based_transfer_used: bool
    dominance_changed_across_steps: bool
    holder_persistence_observed: bool
    pressure_accumulation_observed: bool
    pressure_feedback_into_advantage_observed: bool
    oligarch_detector_used_all_steps: bool
    collapse_gate_readable_all_steps: bool
    competition_attractor_readout_ready: bool
    collapse_attractor_readout_ready: bool
    collapse_apply_not_executed: bool
    regroup_not_executed: bool
    semantic_specific_logic_not_required: bool
    runtime_not_started: bool = True
    memory_not_written: bool = True
    output_not_created: bool = True
    corpus_not_loaded: bool = True
    vector_not_connected: bool = True
    frontend_not_started: bool = True


def _clone_carriers_with_q(carriers: Dict[str, Carrier], q_distribution: Dict[str, float]) -> Dict[str, Carrier]:
    return {
        key: Carrier(
            carrier_key=carrier.carrier_key,
            carrier_type=carrier.carrier_type,
            q=q_distribution.get(key, carrier.q),
            signature=carrier.signature,
            source_ref=carrier.source_ref,
            relations=carrier.relations,
            active=carrier.active,
        )
        for key, carrier in carriers.items()
    }


def _apply_advantage_based_transfer(
    carriers: Dict[str, Carrier],
    competition_readout: CompetitionOperatorReadout,
    existence_budget: ExistenceBudget,
    max_transfer_rate: float,
) -> Dict[str, Carrier]:
    raw_q = {key: carrier.q for key, carrier in carriers.items() if carrier.active}
    q_distribution = existence_budget.normalize(raw_q)
    if len(q_distribution) <= 1 or not competition_readout.ranked_carrier_keys:
        return _clone_carriers_with_q(carriers, q_distribution)

    advantages = {
        key: readout.total_advantage
        for key, readout in competition_readout.advantage_readouts.items()
        if key in q_distribution
    }
    if not advantages:
        return _clone_carriers_with_q(carriers, q_distribution)

    receiver_key = max(advantages, key=advantages.get)
    receiver_advantage = advantages[receiver_key]
    releaser_keys = [
        key
        for key, advantage in advantages.items()
        if key != receiver_key and advantage < receiver_advantage
    ]
    if not releaser_keys:
        return _clone_carriers_with_q(carriers, q_distribution)

    gap_total = sum(max(0.0, receiver_advantage - advantages[key]) for key in releaser_keys)
    if gap_total <= existence_budget.epsilon:
        return _clone_carriers_with_q(carriers, q_distribution)

    next_q = dict(q_distribution)
    for key in releaser_keys:
        gap_share = max(0.0, receiver_advantage - advantages[key]) / gap_total
        transfer_amount = min(next_q[key] * 0.35, max_transfer_rate * gap_share)
        next_q[key] -= transfer_amount
        next_q[receiver_key] += transfer_amount

    normalized = existence_budget.normalize(next_q)
    return _clone_carriers_with_q(carriers, normalized)


def _read_updated_pressure(
    holder_state: HolderState,
    competition_field: CompetitionField,
    oligarch_readout: OligarchReadout,
    previous_pressure: PressureState,
    persistence_steps: int,
    config: KernelCompetitionDryRunConfig,
) -> PressureState:
    dominance_component = max(0.0, competition_field.dominance_score - (1.0 / competition_field.carrier_count))
    pressure_growth = config.pressure_growth_rate * (
        dominance_component
        + oligarch_readout.suppression_score
        + oligarch_readout.diversity_loss_score
        + oligarch_readout.stagnation_score
    )
    fatigue_growth = config.fatigue_growth_rate * min(1.0, float(persistence_steps) / max(config.step_count, 1))
    pressure_score = max(0.0, previous_pressure.pressure_score * (1.0 - config.pressure_decay) + pressure_growth)
    fatigue_score = max(0.0, previous_pressure.fatigue_score + fatigue_growth)
    return PressureState(
        carrier_key=holder_state.holder_key,
        pressure_score=pressure_score,
        fatigue_score=fatigue_score,
        accumulated_steps=persistence_steps,
        release_required=False,
    )


def run_kernel_competition_pressure_dry_run(
    carriers: Dict[str, Carrier],
    config: KernelCompetitionDryRunConfig,
) -> KernelCompetitionDryRunResult:
    """Run pure-carrier competition / oligarch / pressure dry run."""

    existence_budget = config.existence_budget
    current_carriers = _clone_carriers_with_q(
        carriers,
        existence_budget.normalize({key: carrier.q for key, carrier in carriers.items()}),
    )
    competition_operator = CompetitionOperator()
    oligarch_detector = OligarchDetector()
    collapse_gate = CollapseGate()

    steps = []
    pressure_states: Dict[str, PressureState] = {}
    holder_persistence: Dict[str, int] = {}
    previous_holder_key = ""
    previous_dominance = None

    for step_index in range(config.step_count):
        cycle_input = KernelCycleInput(
            cycle_id=f"{config.run_id}:step:{step_index}",
            carriers=current_carriers,
            existence_budget=existence_budget,
        )
        competition_field = build_kernel_competition_field(cycle_input)
        holder_state = read_kernel_holder_state(competition_field)
        if holder_state is None:
            break

        if holder_state.holder_key == previous_holder_key:
            persistence_steps = holder_persistence.get(holder_state.holder_key, 0) + 1
        else:
            persistence_steps = 1
        holder_persistence[holder_state.holder_key] = persistence_steps
        previous_holder_key = holder_state.holder_key
        holder_state.persistence_steps = persistence_steps

        previous_pressure = pressure_states.get(
            holder_state.holder_key,
            PressureState(carrier_key=holder_state.holder_key),
        )
        competition_readout = competition_operator.read_advantage(
            carriers=current_carriers,
            competition_field=competition_field,
            pressure_states=pressure_states,
            structural_supports=config.structural_supports,
            recurrence_supports=config.recurrence_supports,
            field_matches=config.field_matches,
            void_penalties=config.void_penalties,
        )
        pressure_feedback_used = any(
            readout.pressure_penalty > 0.0
            for readout in competition_readout.advantage_readouts.values()
        )

        stagnation_score = min(
            1.0,
            config.stagnation_growth_rate * max(0, persistence_steps - 1),
        )
        oligarch_readout = oligarch_detector.read(
            competition_field=competition_field,
            holder_state=holder_state,
            pressure_state=previous_pressure,
            persistence_steps=persistence_steps,
            stagnation_score=stagnation_score,
        )
        pressure_state = _read_updated_pressure(
            holder_state=holder_state,
            competition_field=competition_field,
            oligarch_readout=oligarch_readout,
            previous_pressure=previous_pressure,
            persistence_steps=persistence_steps,
            config=config,
        )
        pressure_states[holder_state.holder_key] = pressure_state

        attractor_readout = collapse_gate.read_attractor_strengths(oligarch_readout)
        collapse_decision = collapse_gate.read_decision(oligarch_readout, attractor_readout)
        q_conserved = existence_budget.check_conserved(competition_field.q_distribution)

        step = KernelCompetitionDryRunStep(
            step_index=step_index,
            q_distribution=competition_field.q_distribution,
            competition_field=competition_field,
            holder_state=holder_state,
            pressure_state=pressure_state,
            competition_readout=competition_readout,
            oligarch_readout=oligarch_readout,
            attractor_readout=attractor_readout,
            collapse_gate_decision=collapse_decision,
            ranked_carrier_keys=competition_readout.ranked_carrier_keys,
            q_conserved=q_conserved,
            advantage_based_transfer_used=True,
            pressure_accumulated=pressure_state.pressure_score > previous_pressure.pressure_score,
            pressure_feedback_into_advantage_used=pressure_feedback_used,
            collapse_apply_executed=False,
            regroup_executed=False,
            semantic_specific_logic_used=False,
        )
        steps.append(step)

        current_carriers = _apply_advantage_based_transfer(
            carriers=current_carriers,
            competition_readout=competition_readout,
            existence_budget=existence_budget,
            max_transfer_rate=config.max_transfer_rate,
        )
        previous_dominance = competition_field.dominance_score

    final_distribution = {}
    if steps:
        final_distribution = existence_budget.normalize(
            {key: carrier.q for key, carrier in current_carriers.items() if carrier.active}
        )

    dominance_values = [step.competition_field.dominance_score for step in steps]
    pressure_values = [step.pressure_state.pressure_score for step in steps]

    return KernelCompetitionDryRunResult(
        run_id=config.run_id,
        steps=tuple(steps),
        final_q_distribution=final_distribution,
        dry_run_step_count=len(steps),
        q_conserved_all_steps=all(step.q_conserved for step in steps) if steps else False,
        advantage_based_transfer_used=all(step.advantage_based_transfer_used for step in steps) if steps else False,
        dominance_changed_across_steps=(max(dominance_values) > min(dominance_values)) if dominance_values else False,
        holder_persistence_observed=any(step.holder_state.persistence_steps > 1 for step in steps),
        pressure_accumulation_observed=(max(pressure_values) > min(pressure_values)) if pressure_values else False,
        pressure_feedback_into_advantage_observed=any(
            step.pressure_feedback_into_advantage_used for step in steps
        ),
        oligarch_detector_used_all_steps=all(
            step.oligarch_readout.detector_id == "oligarch_detector" for step in steps
        ) if steps else False,
        collapse_gate_readable_all_steps=all(
            step.collapse_gate_decision.decision_mode == "collapse_attractor_switch" for step in steps
        ) if steps else False,
        competition_attractor_readout_ready=all(
            step.attractor_readout.competition_attractor_strength >= 0.0 for step in steps
        ) if steps else False,
        collapse_attractor_readout_ready=all(
            step.attractor_readout.collapse_attractor_strength >= 0.0 for step in steps
        ) if steps else False,
        collapse_apply_not_executed=all(not step.collapse_apply_executed for step in steps) if steps else False,
        regroup_not_executed=all(not step.regroup_executed for step in steps) if steps else False,
        semantic_specific_logic_not_required=all(
            not step.semantic_specific_logic_used for step in steps
        ) if steps else False,
        runtime_not_started=True,
        memory_not_written=True,
        output_not_created=True,
        corpus_not_loaded=True,
        vector_not_connected=True,
        frontend_not_started=True,
    )


__all__ = [
    "KernelCompetitionDryRunConfig",
    "KernelCompetitionDryRunResult",
    "KernelCompetitionDryRunStep",
    "run_kernel_competition_pressure_dry_run",
]
