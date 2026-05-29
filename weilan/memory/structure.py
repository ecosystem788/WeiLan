"""WeiLan memory: structure memory schemas."""

from dataclasses import dataclass, field
from typing import Dict, Tuple, Any


@dataclass
class ShortMemoryItem:
    """Short-lived structural trace item."""

    memory_key: Tuple[Any, ...] = ()
    source_layer: str = ""
    signature: Tuple[Any, ...] = ()
    evidence_count: int = 0


@dataclass
class FamilyMemoryItem:
    """Family-level structural memory item."""

    family_key: Tuple[Any, ...] = ()
    source_layer: str = ""
    signature: Tuple[Any, ...] = ()
    evidence_count: int = 0
    source_short_keys: Tuple[Tuple[Any, ...], ...] = ()


@dataclass
class SlowMemoryItem:
    """Slow memory item formed by repeated family support."""

    slow_key: Tuple[Any, ...] = ()
    source_layer: str = ""
    signature: Tuple[Any, ...] = ()
    evidence_count: int = 0
    cycle_hits: int = 0
    source_family_keys: Tuple[Tuple[Any, ...], ...] = ()


@dataclass
class AttractorPrestateItem:
    """Pre-semantic attractor carrier from slow structural memory."""

    prestate_key: Tuple[Any, ...] = ()
    source_layer: str = ""
    signature: Tuple[Any, ...] = ()
    evidence_count: int = 0
    cycle_hits: int = 0
    source_slow_keys: Tuple[Tuple[Any, ...], ...] = ()


@dataclass
class StructureMemoryState:
    """Structure memory registries."""

    short_memory: Dict[Tuple[Any, ...], ShortMemoryItem] = field(default_factory=dict)
    family_memory: Dict[Tuple[Any, ...], FamilyMemoryItem] = field(default_factory=dict)
    slow_memory: Dict[Tuple[Any, ...], SlowMemoryItem] = field(default_factory=dict)
    attractor_prestate: Dict[Tuple[Any, ...], AttractorPrestateItem] = field(default_factory=dict)
