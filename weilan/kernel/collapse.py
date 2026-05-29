"""WeiLan kernel: collapse event schema."""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class CollapseEvent:
    """Discrete state jump that weakens a dominant carrier."""

    event_id: str
    collapsed_carrier_key: str
    pre_q: float = 0.0
    post_q: float = 0.0
    released_q: float = 0.0
    collapse_score: float = 0.0
    released_trace_keys: Tuple[str, ...] = ()
