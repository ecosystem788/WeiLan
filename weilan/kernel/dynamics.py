"""WeiLan kernel: dynamics state and competition field."""

from dataclasses import dataclass, field
from typing import Any, Dict, Tuple


@dataclass
class CompetitionField:
    """Readout of a carrier competition field.

    This object describes the current competitive shape of a carrier field. It is
    still schema-level: concrete update rules may be supplied later by operators.
    """

    carrier_count: int = 0
    dominance_score: float = 0.0
    entropy_score: float = 0.0
    pressure_score: float = 0.0
    dominant_carrier_key: str = ""
    q_distribution: Dict[str, float] = field(default_factory=dict)
    effective_delta_score: float = 0.0


@dataclass
class HolderState:
    """Current dominant holder readout.

    A holder is not a permanent self. It is a temporary active identity slot that
    may hold excess q while competition is generating structure.
    """

    holder_key: str
    holder_type: str = "carrier"
    q: float = 0.0
    dominance_score: float = 0.0
    persistence_steps: int = 0
    suppresses_keys: Tuple[str, ...] = ()
    active: bool = True


@dataclass
class PressureState:
    """Accumulated counter-force around a holder or carrier."""

    carrier_key: str
    pressure_score: float = 0.0
    fatigue_score: float = 0.0
    accumulated_steps: int = 0
    release_required: bool = False


@dataclass
class OligarchState:
    """Readout for a holder that has become structurally narrowing."""

    holder_key: str
    dominance_score: float = 0.0
    persistence_steps: int = 0
    suppression_score: float = 0.0
    diversity_loss_score: float = 0.0
    pressure_score: float = 0.0
    oligarch_detected: bool = False


@dataclass
class CompetitionTransition:
    """Schema for one competition step.

    It records whether the transition conserved q and whether the step amplified
    usable difference. It does not require a concrete competition formula.
    """

    transition_id: str
    pre_total_q: float = 1.0
    post_total_q: float = 1.0
    q_conserved: bool = True
    difference_amplified: bool = False
    holder_key: str = ""
    competition_committed: bool = False
    pre_difference_score: float = 0.0
    post_difference_score: float = 0.0
    transfer_mode: str = "conserved_advantage_transfer"


@dataclass
class DynamicsState:
    """Kernel dynamics state."""

    carriers: Dict[str, Any] = field(default_factory=dict)
    holders: Dict[str, HolderState] = field(default_factory=dict)
    pressures: Dict[str, PressureState] = field(default_factory=dict)
    oligarchs: Dict[str, OligarchState] = field(default_factory=dict)
    transition_refs: Tuple[str, ...] = ()
    step_index: int = 0
    total_q: float = 1.0


__all__ = [
    "CompetitionField",
    "CompetitionTransition",
    "DynamicsState",
    "HolderState",
    "OligarchState",
    "PressureState",
]
