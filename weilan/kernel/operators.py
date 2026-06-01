"""WeiLan kernel: primary dynamics operator contracts.

KERNEL-DYNAMICS-CORE-3.1 promotes the core dynamics from a minimal cycle
readout into four first-class kernel operators:

- CompetitionOperator
- OligarchDetector
- CollapseGate
- RegroupContractReader

The formulas here are intentionally small, but the abstraction boundary is not
small. Competition is not just max q wins; oligarchy is not just q threshold;
collapse is an attractor switch; regroup is an identity-breaking contract with
weak trace preservation.
"""

from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseGateDecision
from weilan.kernel.dynamics import CompetitionField, HolderState, OligarchState, PressureState


@dataclass(frozen=True)
class AdvantageReadout:
    """Carrier advantage components used by CompetitionOperator.

    The first implementation may leave some supports at zero, but the slots are
    part of the kernel contract. Later memory, semantic, frame or feedback
    layers should enter through these support terms instead of replacing the
    competition operator.
    """

    carrier_key: str
    q_advantage: float = 0.0
    structural_support: float = 0.0
    recurrence_support: float = 0.0
    field_match: float = 0.0
    pressure_penalty: float = 0.0
    void_penalty: float = 0.0
    total_advantage: float = 0.0


@dataclass(frozen=True)
class CompetitionOperatorReadout:
    """Readout for conserved competition over carriers."""

    operator_id: str = "competition_operator"
    advantage_readouts: Dict[str, AdvantageReadout] = field(default_factory=dict)
    ranked_carrier_keys: Tuple[str, ...] = ()
    positive_advantage_keys: Tuple[str, ...] = ()
    negative_advantage_keys: Tuple[str, ...] = ()
    advantage_spread: float = 0.0
    q_conserved_required: bool = True
    difference_amplification_required: bool = True
    conserved_q_transfer_ready: bool = True
    semantic_specific_logic_required: bool = False


@dataclass(frozen=True)
class OligarchReadout:
    """Oligarch detector output.

    Oligarchy is read as dominance + persistence + suppression + diversity loss
    + pressure + stagnation, not as a single q threshold.
    """

    detector_id: str
    holder_key: str = ""
    dominance_score: float = 0.0
    persistence_score: float = 0.0
    suppression_score: float = 0.0
    diversity_loss_score: float = 0.0
    pressure_score: float = 0.0
    stagnation_score: float = 0.0
    oligarch_score: float = 0.0
    oligarch_detected: bool = False
    detector_mode: str = "multi_factor_oligarch_readout"


@dataclass(frozen=True)
class AttractorStrengthReadout:
    """Competition and collapse attractor strengths.

    Collapse should be read as an attractor switch instead of a direct q
    threshold. The collapse gate may stay blocked while competition still
    generates structure.
    """

    readout_id: str
    competition_attractor_strength: float = 0.0
    collapse_attractor_strength: float = 0.0
    collapse_attractor_wins: bool = False
    attractor_mode: str = "competition_vs_collapse"


@dataclass(frozen=True)
class RegroupContract:
    """Post-collapse regroup contract.

    This is a contract, not regroup execution. It records the boundaries that
    must hold once a collapse event is actually applied.
    """

    contract_id: str
    source_holder_key: str = ""
    old_identity_not_continued: bool = True
    trace_weakly_preserved: bool = True
    trace_not_direct_holder: bool = True
    regroup_required_after_collapse: bool = True
    next_competition_required: bool = True
    entropy_increase_required: bool = True
    old_holder_reuse_blocked: bool = True
    max_q_reduction_required: bool = True
    effective_count_non_decrease_required: bool = True
    contract_mode: str = "identity_break_trace_weak_regroup"


class CompetitionOperator:
    """Kernel competition operator contract."""

    operator_id = "competition_operator"

    def read_advantage(
        self,
        carriers: Dict[str, Carrier],
        competition_field: CompetitionField,
        pressure_states: Optional[Dict[str, PressureState]] = None,
        structural_supports: Optional[Dict[str, float]] = None,
        recurrence_supports: Optional[Dict[str, float]] = None,
        field_matches: Optional[Dict[str, float]] = None,
        void_penalties: Optional[Dict[str, float]] = None,
    ) -> CompetitionOperatorReadout:
        pressure_states = pressure_states or {}
        structural_supports = structural_supports or {}
        recurrence_supports = recurrence_supports or {}
        field_matches = field_matches or {}
        void_penalties = void_penalties or {}

        q_distribution = competition_field.q_distribution
        carrier_count = len(q_distribution)
        equal_share = 1.0 / carrier_count if carrier_count else 0.0
        readouts: Dict[str, AdvantageReadout] = {}

        for carrier_key, q in q_distribution.items():
            pressure_state = pressure_states.get(carrier_key)
            pressure_penalty = pressure_state.pressure_score if pressure_state else 0.0
            structural_support = structural_supports.get(carrier_key, 0.0)
            recurrence_support = recurrence_supports.get(carrier_key, 0.0)
            field_match = field_matches.get(carrier_key, 0.0)
            void_penalty = void_penalties.get(carrier_key, 0.0)
            q_advantage = q - equal_share
            total_advantage = (
                q_advantage
                + structural_support
                + recurrence_support
                + field_match
                - pressure_penalty
                - void_penalty
            )
            readouts[carrier_key] = AdvantageReadout(
                carrier_key=carrier_key,
                q_advantage=q_advantage,
                structural_support=structural_support,
                recurrence_support=recurrence_support,
                field_match=field_match,
                pressure_penalty=pressure_penalty,
                void_penalty=void_penalty,
                total_advantage=total_advantage,
            )

        ranked = tuple(
            key for key, _ in sorted(
                readouts.items(),
                key=lambda item: item[1].total_advantage,
                reverse=True,
            )
        )
        positive_keys = tuple(
            key for key in ranked if readouts[key].total_advantage > 0.0
        )
        negative_keys = tuple(
            key for key in reversed(ranked) if readouts[key].total_advantage < 0.0
        )
        advantage_values = [readout.total_advantage for readout in readouts.values()]
        advantage_spread = (
            max(advantage_values) - min(advantage_values)
            if len(advantage_values) > 1
            else 0.0
        )
        return CompetitionOperatorReadout(
            operator_id=self.operator_id,
            advantage_readouts=readouts,
            ranked_carrier_keys=ranked,
            positive_advantage_keys=positive_keys,
            negative_advantage_keys=negative_keys,
            advantage_spread=advantage_spread,
            q_conserved_required=True,
            difference_amplification_required=True,
            conserved_q_transfer_ready=bool(positive_keys and negative_keys),
            semantic_specific_logic_required=False,
        )


class OligarchDetector:
    """Kernel oligarch detector contract."""

    detector_id = "oligarch_detector"

    def read(
        self,
        competition_field: CompetitionField,
        holder_state: Optional[HolderState],
        pressure_state: Optional[PressureState] = None,
        persistence_steps: int = 0,
        stagnation_score: float = 0.0,
    ) -> OligarchReadout:
        holder_key = holder_state.holder_key if holder_state else ""
        dominance_score = competition_field.dominance_score if holder_state else 0.0
        persistence_score = min(max(float(persistence_steps) / 5.0, 0.0), 1.0)
        pressure_score = pressure_state.pressure_score if pressure_state else 0.0
        diversity_loss_score = max(0.0, 1.0 - competition_field.entropy_score)

        q_values = list(competition_field.q_distribution.values())
        if holder_state and len(q_values) > 1:
            other_values = [
                value
                for key, value in competition_field.q_distribution.items()
                if key != holder_state.holder_key
            ]
            suppression_score = sum(
                max(0.0, dominance_score - value) for value in other_values
            ) / len(other_values)
        else:
            suppression_score = 0.0

        oligarch_pressure = (
            max(0.0, dominance_score)
            * max(0.0, persistence_score)
            * max(0.0, pressure_score)
            * max(0.0, stagnation_score)
            * max(0.0, diversity_loss_score)
        )
        narrowing_pressure = (
            max(0.0, dominance_score)
            * max(0.0, persistence_score)
            * max(0.0, suppression_score)
            * max(0.0, diversity_loss_score)
        )
        additive_pressure = (
            dominance_score
            + persistence_score
            + suppression_score
            + diversity_loss_score
            + pressure_score
            + stagnation_score
        ) / 6.0
        oligarch_score = max(additive_pressure, oligarch_pressure, narrowing_pressure)

        return OligarchReadout(
            detector_id=self.detector_id,
            holder_key=holder_key,
            dominance_score=dominance_score,
            persistence_score=persistence_score,
            suppression_score=suppression_score,
            diversity_loss_score=diversity_loss_score,
            pressure_score=pressure_score,
            stagnation_score=stagnation_score,
            oligarch_score=oligarch_score,
            oligarch_detected=oligarch_score > 0.55,
            detector_mode="multi_factor_oligarch_readout",
        )

    def to_oligarch_state(self, readout: OligarchReadout) -> OligarchState:
        return OligarchState(
            holder_key=readout.holder_key,
            dominance_score=readout.dominance_score,
            persistence_steps=int(readout.persistence_score * 5),
            suppression_score=readout.suppression_score,
            diversity_loss_score=readout.diversity_loss_score,
            pressure_score=readout.pressure_score,
            oligarch_detected=readout.oligarch_detected,
        )


class CollapseGate:
    """Kernel collapse gate as attractor switch."""

    gate_id = "collapse_gate"

    def read_attractor_strengths(self, oligarch_readout: OligarchReadout) -> AttractorStrengthReadout:
        product_pressure = (
            max(0.0, oligarch_readout.dominance_score)
            * max(0.0, oligarch_readout.persistence_score)
            * max(0.0, oligarch_readout.pressure_score)
            * max(0.0, oligarch_readout.stagnation_score)
            * max(0.0, oligarch_readout.diversity_loss_score)
        )
        narrowing_pressure = (
            max(0.0, oligarch_readout.dominance_score)
            * max(0.0, oligarch_readout.persistence_score)
            * max(0.0, oligarch_readout.suppression_score)
            * max(0.0, oligarch_readout.diversity_loss_score)
        )
        additive_pressure = (
            oligarch_readout.dominance_score
            + oligarch_readout.persistence_score
            + oligarch_readout.pressure_score
            + oligarch_readout.stagnation_score
            + oligarch_readout.diversity_loss_score
            + oligarch_readout.suppression_score
        ) / 6.0
        collapse_strength = max(product_pressure, narrowing_pressure, additive_pressure)
        generation_strength = max(0.0, 1.0 - (
            oligarch_readout.pressure_score
            + oligarch_readout.stagnation_score
            + oligarch_readout.diversity_loss_score
        ) / 3.0)
        competition_strength = (
            generation_strength + max(0.0, 1.0 - collapse_strength)
        ) / 2.0
        collapse_wins = collapse_strength > competition_strength

        return AttractorStrengthReadout(
            readout_id=f"attractor:{oligarch_readout.holder_key or 'none'}",
            competition_attractor_strength=competition_strength,
            collapse_attractor_strength=collapse_strength,
            collapse_attractor_wins=collapse_wins,
            attractor_mode="competition_vs_collapse",
        )

    def read_decision(
        self,
        oligarch_readout: OligarchReadout,
        attractor_readout: AttractorStrengthReadout,
    ) -> CollapseGateDecision:
        return CollapseGateDecision(
            decision_id=f"collapse_gate:{oligarch_readout.holder_key or 'none'}",
            holder_key=oligarch_readout.holder_key,
            dominance_score=oligarch_readout.dominance_score,
            persistence_score=oligarch_readout.persistence_score,
            pressure_score=oligarch_readout.pressure_score,
            stagnation_score=oligarch_readout.stagnation_score,
            diversity_loss_score=oligarch_readout.diversity_loss_score,
            suppression_score=oligarch_readout.suppression_score,
            collapse_score=attractor_readout.collapse_attractor_strength,
            collapse_ready=attractor_readout.collapse_attractor_wins,
            competition_should_yield=attractor_readout.collapse_attractor_wins,
            decision_mode="collapse_attractor_switch",
        )


class RegroupContractReader:
    """Kernel regroup boundary reader."""

    contract_id = "regroup_operator_contract"

    def read_contract(self, collapse_decision: CollapseGateDecision) -> RegroupContract:
        return RegroupContract(
            contract_id=f"regroup_contract:{collapse_decision.holder_key or 'none'}",
            source_holder_key=collapse_decision.holder_key,
            old_identity_not_continued=True,
            trace_weakly_preserved=True,
            trace_not_direct_holder=True,
            regroup_required_after_collapse=True,
            next_competition_required=True,
            entropy_increase_required=True,
            old_holder_reuse_blocked=True,
            max_q_reduction_required=True,
            effective_count_non_decrease_required=True,
            contract_mode="identity_break_trace_weak_regroup",
        )


__all__ = [
    "AdvantageReadout",
    "AttractorStrengthReadout",
    "CollapseGate",
    "CompetitionOperator",
    "CompetitionOperatorReadout",
    "OligarchDetector",
    "OligarchReadout",
    "RegroupContract",
    "RegroupContractReader",
]
