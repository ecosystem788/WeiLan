"""WeiLan kernel: minimal domain-neutral cycle contract.

This module lifts the already-validated dynamics vocabulary back into kernel.
It does not know semantic labels, memory items, runtime ticks, corpus records,
vector indexes, or output frames. It only reads carriers and produces the
minimal cycle contract:

Carrier -> CompetitionField -> HolderState -> CollapseGateDecision ->
KernelCycleDecision.
"""

import math
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseGateDecision
from weilan.kernel.dynamics import CompetitionField, HolderState, PressureState
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.guards import ConservationGuard, VoidGuard


@dataclass
class KernelCycleInput:
    """Domain-neutral input for one kernel cycle readout."""

    cycle_id: str
    carriers: Dict[str, Carrier] = field(default_factory=dict)
    existence_budget: ExistenceBudget = field(default_factory=ExistenceBudget)
    collapse_threshold: float = 0.85
    effective_delta_threshold: float = 0.05


@dataclass
class KernelCycleState:
    """Read-only kernel cycle state produced from carriers."""

    cycle_id: str
    competition_field: CompetitionField
    holder_state: Optional[HolderState] = None
    pressure_state: Optional[PressureState] = None
    collapse_gate_decision: Optional[CollapseGateDecision] = None
    q_conserved: bool = True
    void_boundary_valid: bool = True
    semantic_specific_logic_used: bool = False


@dataclass
class KernelCycleDecision:
    """Minimal next-cycle decision vocabulary.

    This is not runtime control. Runtime can later read this decision, but the
    decision itself belongs to the kernel contract.
    """

    cycle_id: str
    action: str = "yield"
    continue_required: bool = False
    yield_allowed: bool = True
    wait_for_difference: bool = False
    collapse_ready: bool = False
    regroup_required: bool = False
    next_competition_required: bool = False
    ready_for_memory_gate: bool = False
    ready_for_output_gate: bool = False
    decision_mode: str = "kernel_cycle_contract"


@dataclass
class KernelCycleResult:
    """Receipt-friendly result for the minimal kernel cycle."""

    cycle_id: str
    cycle_input: KernelCycleInput
    cycle_state: KernelCycleState
    cycle_decision: KernelCycleDecision
    carrier_input_supported: bool = True
    existence_budget_normalized: bool = True
    q_conserved: bool = True
    competition_field_built: bool = True
    holder_state_readable: bool = True
    collapse_gate_readable: bool = True
    next_cycle_decision_ready: bool = True
    semantic_specific_logic_not_required: bool = True
    runtime_not_started: bool = True
    memory_not_written: bool = True
    output_not_created: bool = True
    corpus_not_loaded: bool = True
    vector_not_connected: bool = True
    frontend_not_started: bool = True


def _active_carriers(carriers: Dict[str, Carrier]) -> Dict[str, Carrier]:
    return {key: carrier for key, carrier in carriers.items() if carrier.active}


def _normalized_entropy(values: Dict[str, float]) -> float:
    if not values:
        return 0.0
    count = len(values)
    if count <= 1:
        return 0.0
    entropy = 0.0
    for value in values.values():
        if value > 0.0:
            entropy -= value * math.log(value)
    return entropy / math.log(count)


def build_kernel_competition_field(cycle_input: KernelCycleInput) -> CompetitionField:
    """Build a conserved competition field from active carriers.

    This is intentionally minimal. It reads carrier q, normalizes through the
    existence budget, and returns a readout. It does not mutate carriers and
    does not commit a holder.
    """

    active = _active_carriers(cycle_input.carriers)
    raw_q = {key: carrier.q for key, carrier in active.items()}
    q_distribution = cycle_input.existence_budget.normalize(raw_q)
    carrier_count = len(q_distribution)

    if not q_distribution:
        return CompetitionField(
            carrier_count=0,
            dominance_score=0.0,
            entropy_score=0.0,
            pressure_score=0.0,
            dominant_carrier_key="",
            q_distribution={},
            effective_delta_score=0.0,
        )

    dominant_key = max(q_distribution, key=q_distribution.get)
    dominant_q = q_distribution[dominant_key]
    min_q = min(q_distribution.values())
    entropy_score = _normalized_entropy(q_distribution)
    equal_share = 1.0 / carrier_count if carrier_count else 0.0
    pressure_score = max(0.0, dominant_q - equal_share)
    effective_delta_score = max(0.0, dominant_q - min_q)

    return CompetitionField(
        carrier_count=carrier_count,
        dominance_score=dominant_q,
        entropy_score=entropy_score,
        pressure_score=pressure_score,
        dominant_carrier_key=dominant_key,
        q_distribution=q_distribution,
        effective_delta_score=effective_delta_score,
    )


def read_kernel_holder_state(competition_field: CompetitionField) -> Optional[HolderState]:
    """Read the current dominant holder slot without committing competition."""

    if not competition_field.dominant_carrier_key:
        return None
    return HolderState(
        holder_key=competition_field.dominant_carrier_key,
        holder_type="carrier",
        q=competition_field.dominance_score,
        dominance_score=competition_field.dominance_score,
        persistence_steps=0,
        suppresses_keys=tuple(
            key
            for key, value in competition_field.q_distribution.items()
            if key != competition_field.dominant_carrier_key and value < competition_field.dominance_score
        ),
        active=True,
    )


def read_kernel_collapse_gate(
    competition_field: CompetitionField,
    holder_state: Optional[HolderState],
    collapse_threshold: float = 0.85,
) -> CollapseGateDecision:
    """Read collapse readiness without applying collapse."""

    holder_key = holder_state.holder_key if holder_state else ""
    diversity_loss_score = max(0.0, 1.0 - competition_field.entropy_score)
    stagnation_score = 0.0
    collapse_score = (
        competition_field.dominance_score
        + competition_field.pressure_score
        + diversity_loss_score
        + stagnation_score
    ) / 4.0
    collapse_ready = bool(holder_key and collapse_score >= collapse_threshold)

    return CollapseGateDecision(
        decision_id=f"collapse_gate:{holder_key or 'none'}",
        holder_key=holder_key,
        dominance_score=competition_field.dominance_score,
        persistence_score=0.0,
        pressure_score=competition_field.pressure_score,
        stagnation_score=stagnation_score,
        diversity_loss_score=diversity_loss_score,
        collapse_score=collapse_score,
        collapse_ready=collapse_ready,
        competition_should_yield=collapse_ready,
        decision_mode="kernel_collapse_gate_readout",
    )


def build_kernel_next_cycle_decision(
    cycle_input: KernelCycleInput,
    competition_field: CompetitionField,
    collapse_gate_decision: CollapseGateDecision,
) -> KernelCycleDecision:
    """Build the next-cycle decision vocabulary.

    This is kernel-level decision grammar, not runtime control.
    """

    if competition_field.carrier_count == 0:
        return KernelCycleDecision(
            cycle_id=cycle_input.cycle_id,
            action="wait_for_difference",
            continue_required=False,
            yield_allowed=True,
            wait_for_difference=True,
            collapse_ready=False,
            regroup_required=False,
            next_competition_required=False,
        )

    if collapse_gate_decision.collapse_ready:
        return KernelCycleDecision(
            cycle_id=cycle_input.cycle_id,
            action="collapse_ready",
            continue_required=False,
            yield_allowed=True,
            wait_for_difference=False,
            collapse_ready=True,
            regroup_required=True,
            next_competition_required=True,
        )

    if competition_field.effective_delta_score > cycle_input.effective_delta_threshold:
        return KernelCycleDecision(
            cycle_id=cycle_input.cycle_id,
            action="continue_competition",
            continue_required=True,
            yield_allowed=False,
            wait_for_difference=False,
            collapse_ready=False,
            regroup_required=False,
            next_competition_required=True,
        )

    return KernelCycleDecision(
        cycle_id=cycle_input.cycle_id,
        action="yield",
        continue_required=False,
        yield_allowed=True,
        wait_for_difference=False,
        collapse_ready=False,
        regroup_required=False,
        next_competition_required=False,
    )


def run_kernel_cycle_contract(cycle_input: KernelCycleInput) -> KernelCycleResult:
    """Run the minimal read-only kernel cycle contract."""

    field = build_kernel_competition_field(cycle_input)
    holder = read_kernel_holder_state(field)
    pressure = None
    if holder is not None:
        pressure = PressureState(
            carrier_key=holder.holder_key,
            pressure_score=field.pressure_score,
            fatigue_score=0.0,
            accumulated_steps=0,
            release_required=False,
        )
    gate = read_kernel_collapse_gate(
        competition_field=field,
        holder_state=holder,
        collapse_threshold=cycle_input.collapse_threshold,
    )
    decision = build_kernel_next_cycle_decision(cycle_input, field, gate)

    conservation_guard = ConservationGuard()
    q_conserved = conservation_guard.check(
        field.q_distribution,
        total_q=cycle_input.existence_budget.total_q,
        epsilon=cycle_input.existence_budget.epsilon,
    ) if field.q_distribution else True

    void_guard = VoidGuard()
    active = _active_carriers(cycle_input.carriers)
    void_boundary_valid = all(void_guard.check(carrier) for carrier in active.values()) if active else False

    state = KernelCycleState(
        cycle_id=cycle_input.cycle_id,
        competition_field=field,
        holder_state=holder,
        pressure_state=pressure,
        collapse_gate_decision=gate,
        q_conserved=q_conserved,
        void_boundary_valid=void_boundary_valid,
        semantic_specific_logic_used=False,
    )

    return KernelCycleResult(
        cycle_id=cycle_input.cycle_id,
        cycle_input=cycle_input,
        cycle_state=state,
        cycle_decision=decision,
        carrier_input_supported=True,
        existence_budget_normalized=bool(field.q_distribution),
        q_conserved=q_conserved,
        competition_field_built=True,
        holder_state_readable=holder is not None,
        collapse_gate_readable=gate is not None,
        next_cycle_decision_ready=True,
        semantic_specific_logic_not_required=not state.semantic_specific_logic_used,
        runtime_not_started=True,
        memory_not_written=True,
        output_not_created=True,
        corpus_not_loaded=True,
        vector_not_connected=True,
        frontend_not_started=True,
    )


__all__ = [
    "KernelCycleDecision",
    "KernelCycleInput",
    "KernelCycleResult",
    "KernelCycleState",
    "build_kernel_competition_field",
    "build_kernel_next_cycle_decision",
    "read_kernel_collapse_gate",
    "read_kernel_holder_state",
    "run_kernel_cycle_contract",
]
