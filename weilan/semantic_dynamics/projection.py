"""SEMANTIC-DYNAMICS-1.0: semantic attractor to carrier projection.

This module projects stable semantic attractors into SemanticCarrier objects.
It does not normalize q, does not compute competition, does not collapse, and
does not write back into semantic memory.
"""

from typing import Any, Dict, Tuple

from weilan.memory.semantic import SemanticAttractorItem
from weilan.semantic_dynamics.carrier import (
    SemanticCarrier,
    SemanticCarrierProjection,
    SemanticDynamicsOverlay,
)


CURRENT_VERSION = "SEMANTIC-DYNAMICS-1.0"


def stable_semantic_key(key: Any) -> str:
    """Return a stable readable key for semantic dynamics projection."""

    if isinstance(key, tuple):
        return "semantic:" + repr(key)
    if isinstance(key, list):
        return "semantic:" + repr(tuple(key))
    if key is None:
        return "semantic:None"
    return "semantic:" + repr(key)


def _resolve_attractor_key(
    attractor: SemanticAttractorItem,
    registry_key: Any = None,
) -> Any:
    if attractor.semantic_attractor_key:
        return attractor.semantic_attractor_key
    return registry_key


def semantic_attractor_to_carrier(
    attractor: SemanticAttractorItem,
    registry_key: Any = None,
) -> SemanticCarrier:
    """Project one SemanticAttractorItem into one SemanticCarrier.

    SEMANTIC-DYNAMICS-1.0 only preserves structural support and source lineage.
    q remains zero here and is normalized in SEMANTIC-DYNAMICS-1.1.
    """

    source_key = _resolve_attractor_key(attractor, registry_key)
    stable_key = stable_semantic_key(source_key)
    return SemanticCarrier(
        carrier_key=f"semantic_carrier:{stable_key}",
        source_attractor_key=stable_key,
        q=0.0,
        support_strength=float(attractor.attractor_strength),
        binding_count=int(attractor.binding_count),
        pressure=0.0,
        fatigue=0.0,
        dominance=0.0,
        source_semantic_keys=tuple(
            stable_semantic_key(key)
            for key in attractor.source_semantic_keys
        ),
        source_prestate_keys=tuple(
            stable_semantic_key(key)
            for key in attractor.source_prestate_keys
        ),
    )


def project_semantic_attractors_to_carriers(
    semantic_attractors: Dict[Any, SemanticAttractorItem],
    source_memory_ref: str = "",
) -> Tuple[Dict[str, SemanticCarrier], SemanticCarrierProjection]:
    """Project semantic attractor registry into semantic carriers."""

    carriers: Dict[str, SemanticCarrier] = {}
    for registry_key in sorted(semantic_attractors.keys(), key=repr):
        attractor = semantic_attractors[registry_key]
        carrier = semantic_attractor_to_carrier(attractor, registry_key=registry_key)
        carriers[carrier.carrier_key] = carrier

    projected_keys = tuple(sorted(carriers.keys()))
    projection = SemanticCarrierProjection(
        projection_id=f"{CURRENT_VERSION}:projection:{len(projected_keys)}",
        source_memory_ref=source_memory_ref,
        carrier_count=len(projected_keys),
        total_q=sum(carrier.q for carrier in carriers.values()),
        projected_carrier_keys=projected_keys,
    )
    return carriers, projection


def build_semantic_dynamics_overlay(
    semantic_attractors: Dict[Any, SemanticAttractorItem],
    source_memory_ref: str = "",
) -> Tuple[SemanticDynamicsOverlay, SemanticCarrierProjection]:
    """Build a non-destructive semantic dynamics overlay from attractors."""

    carriers, projection = project_semantic_attractors_to_carriers(
        semantic_attractors,
        source_memory_ref=source_memory_ref,
    )
    overlay = SemanticDynamicsOverlay(
        carriers=carriers,
        collapse_event_refs=(),
        regroup_event_refs=(),
        real_semantic_memory_write_allowed=False,
    )
    return overlay, projection


__all__ = [
    "CURRENT_VERSION",
    "build_semantic_dynamics_overlay",
    "project_semantic_attractors_to_carriers",
    "semantic_attractor_to_carrier",
    "stable_semantic_key",
]
