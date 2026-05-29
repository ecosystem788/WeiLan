"""WeiLan semantic dynamics: carrier projection schemas."""

from dataclasses import dataclass, field
from typing import Dict, Tuple


@dataclass
class SemanticCarrier:
    """Dynamics carrier projected from a semantic attractor."""

    carrier_key: str
    source_attractor_key: str
    q: float = 0.0
    support_strength: float = 0.0
    binding_count: int = 0
    pressure: float = 0.0
    fatigue: float = 0.0
    dominance: float = 0.0
    source_semantic_keys: Tuple[str, ...] = ()
    source_prestate_keys: Tuple[str, ...] = ()


@dataclass
class SemanticCarrierProjection:
    """Projection receipt from semantic memory to semantic carriers."""

    projection_id: str
    source_memory_ref: str = ""
    carrier_count: int = 0
    total_q: float = 1.0
    projected_carrier_keys: Tuple[str, ...] = ()


@dataclass
class SemanticDynamicsOverlay:
    """Non-destructive semantic dynamics overlay.

    The overlay may carry q, pressure, fatigue and event traces before any
    future version is allowed to write back into semantic memory.
    """

    carriers: Dict[str, SemanticCarrier] = field(default_factory=dict)
    collapse_event_refs: Tuple[str, ...] = ()
    regroup_event_refs: Tuple[str, ...] = ()
    real_semantic_memory_write_allowed: bool = False
