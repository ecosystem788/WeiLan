"""SEMANTIC-DYNAMICS-1.2: semantic attractor to conserved carrier projection.

This module projects stable semantic attractors into SemanticCarrier objects and
normalizes carrier q under ExistenceBudget. It does not compute competition,
does not collapse, and does not write back into semantic memory.
"""

from dataclasses import replace
from typing import Any, Dict, Optional, Tuple

from weilan.kernel.existence import ExistenceBudget
from weilan.memory.semantic import SemanticAttractorItem
from weilan.semantic_dynamics.carrier import (
    SemanticCarrier,
    SemanticCarrierProjection,
    SemanticDynamicsOverlay,
)


CURRENT_VERSION = "SEMANTIC-DYNAMICS-1.2"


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


def semantic_attractor_support_value(attractor: SemanticAttractorItem) -> float:
    """Return raw support used for semantic q allocation."""

    if attractor.attractor_strength > 0.0:
        return float(attractor.attractor_strength)
    if attractor.total_binding_strength > 0.0:
        return float(attractor.total_binding_strength)
    if attractor.binding_count > 0:
        return float(attractor.binding_count)
    return 0.0


def semantic_attractor_to_carrier(
    attractor: SemanticAttractorItem,
    registry_key: Any = None,
) -> SemanticCarrier:
    """Project one SemanticAttractorItem into one SemanticCarrier.

    The carrier is created before q allocation. SEMANTIC-DYNAMICS-1.2 assigns
    conserved q after all carriers are known.
    """

    source_key = _resolve_attractor_key(attractor, registry_key)
    stable_key = stable_semantic_key(source_key)
    return SemanticCarrier(
        carrier_key=f"semantic_carrier:{stable_key}",
        source_attractor_key=stable_key,
        q=0.0,
        support_strength=semantic_attractor_support_value(attractor),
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


def normalize_semantic_carrier_q(
    carriers: Dict[str, SemanticCarrier],
    budget: Optional[ExistenceBudget] = None,
) -> Dict[str, SemanticCarrier]:
    """Return carriers with q normalized from support_strength."""

    existence_budget = budget or ExistenceBudget(total_q=1.0)
    raw_q = {
        carrier_key: carrier.support_strength
        for carrier_key, carrier in carriers.items()
    }
    normalized_q = existence_budget.normalize(raw_q)
    return {
        carrier_key: replace(carrier, q=normalized_q.get(carrier_key, 0.0))
        for carrier_key, carrier in carriers.items()
    }


def project_semantic_attractors_to_carriers(
    semantic_attractors: Dict[Any, SemanticAttractorItem],
    source_memory_ref: str = "",
    normalize_q: bool = True,
    budget: Optional[ExistenceBudget] = None,
) -> Tuple[Dict[str, SemanticCarrier], SemanticCarrierProjection]:
    """Project semantic attractor registry into semantic carriers."""

    carriers: Dict[str, SemanticCarrier] = {}
    for registry_key in sorted(semantic_attractors.keys(), key=repr):
        attractor = semantic_attractors[registry_key]
        carrier = semantic_attractor_to_carrier(attractor, registry_key=registry_key)
        carriers[carrier.carrier_key] = carrier

    if normalize_q:
        carriers = normalize_semantic_carrier_q(carriers, budget=budget)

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
    normalize_q: bool = True,
    budget: Optional[ExistenceBudget] = None,
) -> Tuple[SemanticDynamicsOverlay, SemanticCarrierProjection]:
    """Build a non-destructive semantic dynamics overlay from attractors."""

    carriers, projection = project_semantic_attractors_to_carriers(
        semantic_attractors,
        source_memory_ref=source_memory_ref,
        normalize_q=normalize_q,
        budget=budget,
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
    "normalize_semantic_carrier_q",
    "project_semantic_attractors_to_carriers",
    "semantic_attractor_support_value",
    "semantic_attractor_to_carrier",
    "stable_semantic_key",
]
