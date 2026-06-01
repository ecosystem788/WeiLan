"""WeiLan kernel: collapse gate and event schemas."""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class CollapseGateDecision:
    """Decision boundary where collapse can replace continued holding.

    The gate should fire when a dominant holder stops generating useful structure
    and begins narrowing future possibilities. This schema records the decision;
    it does not prescribe a fixed threshold formula.
    """

    decision_id: str
    holder_key: str
    dominance_score: float = 0.0
    persistence_score: float = 0.0
    pressure_score: float = 0.0
    stagnation_score: float = 0.0
    diversity_loss_score: float = 0.0
    suppression_score: float = 0.0
    collapse_score: float = 0.0
    collapse_ready: bool = False
    competition_should_yield: bool = False
    decision_mode: str = "collapse_gate_schema"


@dataclass
class CollapseEvent:
    """Discrete state jump that weakens a dominant carrier.

    Collapse is not ordinary q adjustment. It breaks the active holder identity,
    releases pressure, emits trace, and requires regroup / next competition.
    """

    event_id: str
    collapsed_carrier_key: str
    pre_q: float = 0.0
    post_q: float = 0.0
    released_q: float = 0.0
    collapse_score: float = 0.0
    released_trace_keys: Tuple[str, ...] = ()
    identity_reset_scope: str = "active_holder_slot"
    old_identity_continues: bool = False
    difference_reduced: bool = False
    dominance_reduced: bool = False
    pressure_released: bool = False
    entropy_increased: bool = False
    trace_emitted: bool = False
    regroup_required: bool = True
    next_competition_required: bool = True


__all__ = [
    "CollapseEvent",
    "CollapseGateDecision",
]
