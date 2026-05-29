"""WeiLan memory: semantic memory schemas.

Semantic identity is represented as stable structural binding and attractor
state. It is not an external meaning label.
"""

from dataclasses import dataclass, field
from typing import Dict, Tuple, Any


@dataclass
class SemanticBindingItem:
    """Binding from structural prestates to a semantic structural key."""

    semantic_key: Tuple[Any, ...] = ()
    prestate_key: Tuple[Any, ...] = ()
    semantic_signature: Tuple[Any, ...] = ()
    evidence_count: int = 0
    semantic_label: str = ""
    binding_strength: float = 0.0
    source_quality: str = ""


@dataclass
class SemanticAttractorItem:
    """High-level semantic attractor formed from semantic bindings."""

    semantic_attractor_key: Tuple[Any, ...] = ()
    source_semantic_keys: Tuple[Tuple[Any, ...], ...] = ()
    attractor_signature: Tuple[Any, ...] = ()
    binding_count: int = 0
    source_prestate_keys: Tuple[Tuple[Any, ...], ...] = ()
    total_binding_strength: float = 0.0
    attractor_strength: float = 0.0
    attractor_level: str = ""


@dataclass
class SemanticExportItem:
    """Readout item exported from a semantic attractor."""

    export_key: Tuple[Any, ...] = ()
    source_attractor_key: Tuple[Any, ...] = ()
    export_signature: Tuple[Any, ...] = ()
    evidence_count: int = 0
    export_strength: float = 0.0
    export_readiness_score: float = 0.0
    binding_count: int = 0


@dataclass
class SemanticMemoryState:
    """Semantic memory registries."""

    semantic_binding: Dict[Tuple[Any, ...], SemanticBindingItem] = field(default_factory=dict)
    semantic_attractor: Dict[Tuple[Any, ...], SemanticAttractorItem] = field(default_factory=dict)
    semantic_export: Dict[Tuple[Any, ...], SemanticExportItem] = field(default_factory=dict)
