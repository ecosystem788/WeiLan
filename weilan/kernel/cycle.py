"""WeiLan kernel: domain-neutral operator-authority cycle contract.

This module lifts the already-validated dynamics vocabulary back into kernel.
It does not know semantic labels, memory items, runtime ticks, corpus records,
vector indexes, or output frames. It only reads carriers and produces the
minimal cycle contract:

Carrier -> CompetitionField -> operator authority -> CollapseGateDecision ->
KernelCycleDecision.

The authority path is the kernel primary path. Collapse readiness is read
through the first-class operators in ``weilan.kernel.operators`` rather than a
separate threshold gate.
"""

import math
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseGateDecision
from weilan.kernel.dynamics import CompetitionField, HolderState, PressureState
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.guards import ConservationGuard, VoidGuard
from weilan.kernel.operators import (
    AttractorStrengthReadout,
    CollapseGate,
    CompetitionOperator,
    CompetitionOperatorReadout,
    OligarchDetector,
    OligarchReadout,
    RegroupContract,
    RegroupContractReader,
)


@dataclass
class KernelCycleInput:
    """Domain-neutral input for one kernel cycle readout."""

    cycle_id: str
    carriers: Dict[str, Carrier] = field(default_factory=dict)
    existence_budget: ExistenceBudget = field(default_factory=ExistenceBudget)
    collapse_threshold: float = 0.85
    effective_delta_threshold: float = 0.05


@dataclass
class KernelOperatorAuthorityReadout:
    """Unified kernel operator authority readout.

    This object records the one authoritative path for competition, oligarch,
    collapse and regroup-boundary reading. Domain layers may provide support
    terms, but they do not replace these operators.
    """

    competition_readout: CompetitionOperatorReadout
    oligarch_readout: OligarchReadout
    attractor_readout: AttractorStrengthReadout
    collapse_gate_decision: CollapseGateDecision
    regroup_contract: RegroupContract
    operator_authority_used: bool = True
    legacy_threshold_gate_used: bool = False
    authority_mode: str = "kernel_operator_authority"


@dataclass
class KernelCycleState:
    """Read-only kernel cycle state produced from carriers."""

    cycle_id: str
    competition_field: CompetitionField
    holder_state: Optional[HolderState] = None
    pressure_state: Optional[PressureState] = None
    collapse_gate_decision: Optional[CollapseGateDecision] = None
    operator_authority_readout: Optional[KernelOperatorAuthorityReadout] = None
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
    operator_authority_used: bool = True
    legacy_threshold_gate_not_primary: bool = True
    regroup_contract_readable: bool = True
    semantic_specific_logic_not_required: bool = True
    runtime_not_started: bool = True
    memory_not_written: bool = True
    output_not_created: bool = True
    corpus_not_loaded: bool = True
    vector_not_connected: bool = True
    frontend_not_started: bool = True


def _active_carriers(carriers: Dict[str, Carrier]) -> Dict[str, Carrier]:
    return {key: carrier for key, carrier in carriers.items() if carrier.active}


def _stabilizable_carriers(carriers: Dict[str, Carrier]) -> Dict[str, Carrier]:
    void_guard = VoidGuard()
    return {
        key: carrier
        for key, carrier in carriers.items()
        if carrier.active and void_guard.check(carrier)
    }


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

    active = _stabilizable_carriers(cycle_input.carriers)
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


def _carriers_from_distribution(q_distribution: Dict[str, float]) -> Dict[str, Carrier]:
    """Build minimal carriers for backward-compatible authority reads."""

    return {
        key: Carrier(
            carrier_key=key,
            carrier_type="kernel_authority_readout",
            q=value,
            signature=("kernel_authority", key),
            source_ref="kernel.cycle",
            relations=("operator_authority",),
            active=True,
        )
        for key, value in q_distribution.items()
    }


def read_kernel_operator_authority(
    carriers: Dict[str, Carrier],
    competition_field: CompetitionField,
    holder_state: Optional[HolderState],
    pressure_state: Optional[PressureState] = None,
    structural_supports: Optional[Dict[str, float]] = None,
    recurrence_supports: Optional[Dict[str, float]] = None,
    field_matches: Optional[Dict[str, float]] = None,
    void_penalties: Optional[Dict[str, float]] = None,
    persistence_steps: Optional[int] = None,
    stagnation_score: float = 0.0,
) -> KernelOperatorAuthorityReadout:
    """Read competition, oligarch, collapse and regroup through kernel operators."""

    pressure_states = {pressure_state.carrier_key: pressure_state} if pressure_state else {}
    competition_operator = CompetitionOperator()
    oligarch_detector = OligarchDetector()
    collapse_gate = CollapseGate()
    regroup_reader = RegroupContractReader()

    competition_readout = competition_operator.read_advantage(
        carriers=carriers,
        competition_field=competition_field,
        pressure_states=pressure_states,
        structural_supports=structural_supports,
        recurrence_supports=recurrence_supports,
        field_matches=field_matches,
        void_penalties=void_penalties,
    )
    persistence = persistence_steps
    if persistence is None:
        persistence = holder_state.persistence_steps if holder_state else 0
    oligarch_readout = oligarch_detector.read(
        competition_field=competition_field,
        holder_state=holder_state,
        pressure_state=pressure_state,
        persistence_steps=persistence,
        stagnation_score=stagnation_score,
    )
    attractor_readout = collapse_gate.read_attractor_strengths(oligarch_readout)
    collapse_decision = collapse_gate.read_decision(oligarch_readout, attractor_readout)
    regroup_contract = regroup_reader.read_contract(collapse_decision)

    return KernelOperatorAuthorityReadout(
        competition_readout=competition_readout,
        oligarch_readout=oligarch_readout,
        attractor_readout=attractor_readout,
        collapse_gate_decision=collapse_decision,
        regroup_contract=regroup_contract,
        operator_authority_used=True,
        legacy_threshold_gate_used=False,
        authority_mode="kernel_operator_authority",
    )


def read_kernel_collapse_gate(
    competition_field: CompetitionField,
    holder_state: Optional[HolderState],
    collapse_threshold: float = 0.85,
) -> CollapseGateDecision:
    """Backward-compatible collapse gate wrapper.

    ``collapse_threshold`` is retained for old callers, but threshold comparison
    is no longer the kernel authority path. Collapse readiness is read through
    ``CollapseGate`` as an attractor switch.
    """

    _ = collapse_threshold
    authority = read_kernel_operator_authority(
        carriers=_carriers_from_distribution(competition_field.q_distribution),
        competition_field=competition_field,
        holder_state=holder_state,
        pressure_state=PressureState(
            carrier_key=holder_state.holder_key,
            pressure_score=competition_field.pressure_score,
        ) if holder_state else None,
    )
    return authority.collapse_gate_decision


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
    authority = read_kernel_operator_authority(
        carriers=_stabilizable_carriers(cycle_input.carriers),
        competition_field=field,
        holder_state=holder,
        pressure_state=pressure,
    )
    gate = authority.collapse_gate_decision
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
        operator_authority_readout=authority,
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
        operator_authority_used=authority.operator_authority_used,
        legacy_threshold_gate_not_primary=not authority.legacy_threshold_gate_used,
        regroup_contract_readable=authority.regroup_contract is not None,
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
    "KernelOperatorAuthorityReadout",
    "build_kernel_competition_field",
    "build_kernel_next_cycle_decision",
    "read_kernel_collapse_gate",
    "read_kernel_holder_state",
    "read_kernel_operator_authority",
    "run_kernel_cycle_contract",
]
