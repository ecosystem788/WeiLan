"""WeiLan kernel: dynamics state and competition field."""

from dataclasses import dataclass, field
from typing import Dict, Any


@dataclass
class CompetitionField:
    """Readout of a carrier competition field.

    This is a schema-level object in ARCH-RESET-1.1. Real competition update
    rules are added later.
    """

    carrier_count: int = 0
    dominance_score: float = 0.0
    entropy_score: float = 0.0
    pressure_score: float = 0.0


@dataclass
class DynamicsState:
    """Kernel dynamics state."""

    carriers: Dict[str, Any] = field(default_factory=dict)
    step_index: int = 0
    total_q: float = 1.0
