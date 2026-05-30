"""WIR-SEMANTIC-SPINE-2.2 dump builder.

This module exports the in-memory WIR semantic state into a serializable dump.
It does not build a verifier, runtime, memory write, output, corpus bridge,
vector bridge, or frontend bridge.
"""

from dataclasses import asdict, dataclass
from typing import Dict, Optional, Tuple

from weilan.wir.semantic_spine_state import (
    CURRENT_VERSION as SOURCE_STATE_VERSION,
    SOURCE_VERSION as SOURCE_MAPPING_VERSION,
    WirSemanticState,
    build_semantic_spine_state,
    state_count_by_kind,
    state_counts_match_mapping_counts,
)
from weilan.wir.semantic_spine_plan import SOURCE_VERSION as SOURCE_SEMANTIC_DYNAMICS_VERSION


CURRENT_VERSION = "WIR-SEMANTIC-SPINE-2.2"
SOURCE_VERSION = SOURCE_STATE_VERSION
DUMP_SCHEMA_VERSION = "semantic_spine_dump_v1"


@dataclass(frozen=True)
class WirSemanticDumpBoundary:
    """Boundary flags preserved in the semantic WIR dump."""

    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    wir_operator_not_executing_runtime: bool
    void_not_modeled_as_object: bool
    void_modeled_as_guard: bool
    void_guard_does_not_block_expression: bool


@dataclass(frozen=True)
class WirSemanticDump:
    """Serializable WIR dump for the semantic-dynamics first segment."""

    current_version: str
    source_version: str
    source_mapping_version: str
    source_semantic_dynamics_version: str
    dump_schema_version: str
    items: Tuple[Dict[str, str], ...]
    counts: Dict[str, int]
    total_item_count: int
    boundary: WirSemanticDumpBoundary
    dump_ready: bool

    def as_dict(self) -> Dict[str, object]:
        """Return a serializable dump dictionary."""

        data = asdict(self)
        data["items"] = tuple(self.items)
        return data


def build_semantic_spine_dump() -> WirSemanticDump:
    """Build the semantic WIR dump from the 2.1 state."""

    state = build_semantic_spine_state()
    counts = state_count_by_kind(state)
    items = state.as_records()
    total_item_count = len(items)
    boundary = WirSemanticDumpBoundary(
        runtime_not_started=True,
        memory_not_written=True,
        output_not_created=True,
        corpus_not_loaded=True,
        vector_not_connected=True,
        frontend_not_started=True,
        wir_operator_not_executing_runtime=True,
        void_not_modeled_as_object=True,
        void_modeled_as_guard=True,
        void_guard_does_not_block_expression=True,
    )
    dump_ready = all(
        (
            state.state_ready,
            total_item_count == state.total_item_count,
            counts["object"] == state.object_count,
            counts["relation"] == state.relation_count,
            counts["operator"] == state.operator_count,
            counts["event"] == state.event_count,
            counts["guard"] == state.guard_count,
            state_counts_match_mapping_counts(state),
        )
    )
    return WirSemanticDump(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_mapping_version=SOURCE_MAPPING_VERSION,
        source_semantic_dynamics_version=SOURCE_SEMANTIC_DYNAMICS_VERSION,
        dump_schema_version=DUMP_SCHEMA_VERSION,
        items=items,
        counts=counts,
        total_item_count=total_item_count,
        boundary=boundary,
        dump_ready=dump_ready,
    )


def dump_count_by_kind(dump: WirSemanticDump) -> Dict[str, int]:
    """Return item counts by WIR kind for a dump."""

    counts = {kind: 0 for kind in dump.counts}
    for item in dump.items:
        counts[item["wir_kind"]] += 1
    return counts


def dump_counts_match_state_counts(
    dump: WirSemanticDump,
    state: Optional[WirSemanticState] = None,
) -> bool:
    """Return whether dump counts match state counts."""

    state = state or build_semantic_spine_state()
    return dump_count_by_kind(dump) == state_count_by_kind(state)


def dump_items_match_state_items(
    dump: WirSemanticDump,
    state: Optional[WirSemanticState] = None,
) -> bool:
    """Return whether dump records match state records."""

    state = state or build_semantic_spine_state()
    return tuple(dump.items) == tuple(state.as_records())


def dump_is_serializable(dump: WirSemanticDump) -> bool:
    """Return whether the dump can be converted to a plain dictionary."""

    data = dump.as_dict()
    return all(
        key in data
        for key in (
            "current_version",
            "source_version",
            "source_mapping_version",
            "source_semantic_dynamics_version",
            "dump_schema_version",
            "items",
            "counts",
            "total_item_count",
            "boundary",
            "dump_ready",
        )
    )


__all__ = [
    "CURRENT_VERSION",
    "DUMP_SCHEMA_VERSION",
    "SOURCE_VERSION",
    "WirSemanticDump",
    "WirSemanticDumpBoundary",
    "build_semantic_spine_dump",
    "dump_count_by_kind",
    "dump_counts_match_state_counts",
    "dump_is_serializable",
    "dump_items_match_state_items",
]
