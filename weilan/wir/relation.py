"""WIR: relation schema."""

from dataclasses import dataclass
from typing import Tuple, Any


@dataclass
class WirRelation:
    """WIR structural relation between two objects."""

    relation_id: str
    relation_type: str
    source_object_id: str
    target_object_id: str
    strength: float = 0.0
    evidence: Tuple[Any, ...] = ()
