"""WeiLan kernel: trace and regroup schemas."""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class TraceState:
    """Weak lineage left by collapse.

    Trace preserves structural lineage without allowing the old holder to continue
    as the new active identity.
    """

    trace_key: str
    source_event_id: str = ""
    source_carrier_key: str = ""
    trace_q: float = 0.0
    lineage_refs: Tuple[str, ...] = ()
    weak_seed_allowed: bool = True
    direct_holder_allowed: bool = False


@dataclass
class RegroupTransition:
    """Schema for post-collapse regrouping."""

    transition_id: str
    source_collapse_event_id: str
    source_trace_keys: Tuple[str, ...] = ()
    regroup_candidate_keys: Tuple[str, ...] = ()
    pre_total_q: float = 1.0
    post_total_q: float = 1.0
    q_conserved: bool = True
    old_holder_identity_continues: bool = False
    source_lineage_only: bool = True
    trace_not_direct_holder: bool = True
    next_competition_required: bool = True
    regroup_committed: bool = False
    pre_max_q: float = 0.0
    post_max_q: float = 0.0
    pre_effective_count: int = 0
    post_effective_count: int = 0
    pre_entropy_score: float = 0.0
    post_entropy_score: float = 0.0
    max_q_reduced: bool = True
    effective_count_not_decreased: bool = True
    entropy_not_decreased: bool = True
    regroup_distribution_valid: bool = True


@dataclass
class RegroupEvent:
    """Regrouping event created from collapse release traces."""

    event_id: str
    source_collapse_event_id: str
    regroup_candidate_keys: Tuple[str, ...] = ()
    regroup_total_q: float = 0.0
    next_cycle_ready: bool = False
    source_trace_keys: Tuple[str, ...] = ()
    old_holder_identity_continues: bool = False
    source_lineage_only: bool = True
    trace_not_direct_holder: bool = True
    next_competition_required: bool = True
    pre_max_q: float = 0.0
    post_max_q: float = 0.0
    pre_effective_count: int = 0
    post_effective_count: int = 0
    pre_entropy_score: float = 0.0
    post_entropy_score: float = 0.0
    max_q_reduced: bool = True
    effective_count_not_decreased: bool = True
    entropy_not_decreased: bool = True
    regroup_distribution_valid: bool = True


__all__ = [
    "RegroupEvent",
    "RegroupTransition",
    "TraceState",
]
