"""WeiLan kernel: regroup event schema."""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class RegroupEvent:
    """Regrouping event created from collapse release traces."""

    event_id: str
    source_collapse_event_id: str
    regroup_candidate_keys: Tuple[str, ...] = ()
    regroup_total_q: float = 0.0
    next_cycle_ready: bool = False
