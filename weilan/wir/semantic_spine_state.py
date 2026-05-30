"""WIR-SEMANTIC-SPINE-2.1 state builder.

This module turns the WIR-SEMANTIC-SPINE-2.0 mapping plan into an in-memory
WIR semantic state. It does not build a dump, verifier, runtime, memory write,
output, corpus bridge, vector bridge, or frontend bridge.
"""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from weilan.wir.semantic_spine_plan import (
    CURRENT_VERSION as SOURCE_MAPPING_VERSION,
    SEMANTIC_WIR_MAPS,
    SOURCE_VERSION as SOURCE_SEMANTIC_DYNAMICS_VERSION,
    all_mapping_kinds_ready,
    mapping_count_by_kind,
    void_boundary_is_guard_only,
)


CURRENT_VERSION = "WIR-SEMANTIC-SPINE-2.1"
SOURCE_VERSION = SOURCE_MAPPING_VERSION


@dataclass(frozen=True)
class WirSemanticStateItem:
    """One WIR semantic state item loaded from the mapping plan."""

    item_id: str
    wir_kind: str
    wir_type: str
    source_key: str
    source_stage: str
    role: str


@dataclass(frozen=True)
class WirSemanticState:
    """In-memory WIR state for the semantic-dynamics first segment."""

    current_version: str
    source_version: str
    source_semantic_dynamics_version: str
    items: Tuple[WirSemanticStateItem, ...]
    object_count: int
    relation_count: int
    operator_count: int
    event_count: int
    guard_count: int
    total_item_count: int
    state_ready: bool

    def as_records(self) -> Tuple[Dict[str, str], ...]:
        """Return serializable state item records."""

        return tuple(asdict(item) for item in self.items)


STATE_KIND_ORDER: Tuple[str, ...] = (
    "object",
    "relation",
    "operator",
    "event",
    "guard",
)


def build_semantic_spine_state() -> WirSemanticState:
    """Build the in-memory WIR semantic state from 2.0 mapping plan."""

    items = []
    for kind in STATE_KIND_ORDER:
        for index, mapping in enumerate(SEMANTIC_WIR_MAPS[kind]):
            item = WirSemanticStateItem(
                item_id=f"semantic_spine:{kind}:{index:03d}:{mapping.wir_type}",
                wir_kind=mapping.wir_kind,
                wir_type=mapping.wir_type,
                source_key=mapping.source_key,
                source_stage=mapping.source_stage,
                role=mapping.role,
            )
            items.append(item)

    counts = mapping_count_by_kind()
    total_item_count = sum(counts.values())
    state_ready = all(
        (
            all_mapping_kinds_ready(),
            void_boundary_is_guard_only(),
            len(items) == total_item_count,
            counts["object"] > 0,
            counts["relation"] > 0,
            counts["operator"] > 0,
            counts["event"] > 0,
            counts["guard"] > 0,
        )
    )

    return WirSemanticState(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_semantic_dynamics_version=SOURCE_SEMANTIC_DYNAMICS_VERSION,
        items=tuple(items),
        object_count=counts["object"],
        relation_count=counts["relation"],
        operator_count=counts["operator"],
        event_count=counts["event"],
        guard_count=counts["guard"],
        total_item_count=total_item_count,
        state_ready=state_ready,
    )


def state_count_by_kind(state: WirSemanticState) -> Dict[str, int]:
    """Return item counts by WIR kind for a state."""

    counts = {kind: 0 for kind in STATE_KIND_ORDER}
    for item in state.items:
        counts[item.wir_kind] += 1
    return counts


def state_counts_match_mapping_counts(state: WirSemanticState) -> bool:
    """Return whether state item counts match 2.0 mapping counts."""

    return state_count_by_kind(state) == mapping_count_by_kind()


def all_mapping_items_loaded_into_state(state: WirSemanticState) -> bool:
    """Return whether every 2.0 mapping item appears in the state."""

    return len(state.items) == sum(mapping_count_by_kind().values())


__all__ = [
    "CURRENT_VERSION",
    "SOURCE_VERSION",
    "STATE_KIND_ORDER",
    "WirSemanticState",
    "WirSemanticStateItem",
    "all_mapping_items_loaded_into_state",
    "build_semantic_spine_state",
    "state_count_by_kind",
    "state_counts_match_mapping_counts",
]
