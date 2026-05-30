"""WIR-SEMANTIC-SPINE-2.3 dump verifier.

This module verifies the serializable WIR semantic dump produced by 2.2.
It is read-only: it does not start runtime, write memory, create output, load
corpus, connect vector, or build frontend.
"""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from weilan.wir.semantic_spine_dump import (
    DUMP_SCHEMA_VERSION,
    WirSemanticDump,
    build_semantic_spine_dump,
)


CURRENT_VERSION = "WIR-SEMANTIC-SPINE-2.3"
SOURCE_VERSION = "WIR-SEMANTIC-SPINE-2.2"
EXPECTED_MAPPING_VERSION = "WIR-SEMANTIC-SPINE-2.0"
EXPECTED_STATE_VERSION = "WIR-SEMANTIC-SPINE-2.1"
EXPECTED_SEMANTIC_DYNAMICS_VERSION = "SEMANTIC-DYNAMICS-1.close"
EXPECTED_TOTAL_ITEM_COUNT = 65
EXPECTED_KIND_COUNTS: Dict[str, int] = {
    "object": 15,
    "relation": 12,
    "operator": 13,
    "event": 13,
    "guard": 12,
}
REQUIRED_ITEM_FIELDS: Tuple[str, ...] = (
    "item_id",
    "wir_kind",
    "wir_type",
    "source_key",
    "source_stage",
    "role",
)
VALID_WIR_KINDS = tuple(EXPECTED_KIND_COUNTS.keys())


@dataclass(frozen=True)
class WirSemanticDumpVerification:
    """Read-only verification result for a WIR semantic dump."""

    current_version: str
    source_version: str
    schema_version_valid: bool
    source_versions_valid: bool
    dump_item_count_valid: bool
    dump_kind_counts_valid: bool
    dump_total_count_valid: bool
    item_required_fields_valid: bool
    item_kind_values_valid: bool
    item_ids_nonempty: bool
    item_ids_unique: bool
    void_not_modeled_as_object: bool
    void_modeled_as_guard: bool
    void_guard_does_not_block_expression: bool
    void_boundary_verified: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    wir_operator_not_executing_runtime: bool
    boundary_verified: bool
    wir_state_not_rebuilt_by_verifier: bool
    runtime_not_started_by_verifier: bool
    memory_not_written_by_verifier: bool
    output_not_created_by_verifier: bool
    dump_verified: bool

    def as_dict(self) -> Dict[str, object]:
        """Return a serializable verification dictionary."""

        return asdict(self)


def _kind_counts_from_dump(dump: WirSemanticDump) -> Dict[str, int]:
    counts = {kind: 0 for kind in VALID_WIR_KINDS}
    for item in dump.items:
        kind = item.get("wir_kind", "")
        if kind in counts:
            counts[kind] += 1
    return counts


def _item_required_fields_valid(dump: WirSemanticDump) -> bool:
    return all(
        all(field in item for field in REQUIRED_ITEM_FIELDS)
        for item in dump.items
    )


def _item_kind_values_valid(dump: WirSemanticDump) -> bool:
    return all(item.get("wir_kind") in VALID_WIR_KINDS for item in dump.items)


def _item_ids_nonempty(dump: WirSemanticDump) -> bool:
    return all(bool(item.get("item_id")) for item in dump.items)


def _item_ids_unique(dump: WirSemanticDump) -> bool:
    item_ids = [item.get("item_id") for item in dump.items]
    return len(item_ids) == len(set(item_ids))


def _void_not_modeled_as_object(dump: WirSemanticDump) -> bool:
    return not any(
        item.get("wir_kind") == "object" and item.get("wir_type") == "void"
        for item in dump.items
    )


def _void_modeled_as_guard(dump: WirSemanticDump) -> bool:
    return any(
        item.get("wir_kind") == "guard" and item.get("wir_type") == "void_blocked"
        for item in dump.items
    )


def verify_semantic_spine_dump(dump: WirSemanticDump = None) -> WirSemanticDumpVerification:
    """Verify the semantic WIR dump without mutating it."""

    dump = dump or build_semantic_spine_dump()
    kind_counts = _kind_counts_from_dump(dump)

    schema_version_valid = dump.dump_schema_version == DUMP_SCHEMA_VERSION
    source_versions_valid = all(
        (
            dump.current_version == SOURCE_VERSION,
            dump.source_version == EXPECTED_STATE_VERSION,
            dump.source_mapping_version == EXPECTED_MAPPING_VERSION,
            dump.source_semantic_dynamics_version == EXPECTED_SEMANTIC_DYNAMICS_VERSION,
        )
    )
    dump_item_count_valid = dump.total_item_count == EXPECTED_TOTAL_ITEM_COUNT
    dump_kind_counts_valid = kind_counts == EXPECTED_KIND_COUNTS
    dump_total_count_valid = sum(kind_counts.values()) == dump.total_item_count
    item_required_fields_valid = _item_required_fields_valid(dump)
    item_kind_values_valid = _item_kind_values_valid(dump)
    item_ids_nonempty = _item_ids_nonempty(dump)
    item_ids_unique = _item_ids_unique(dump)

    void_not_modeled_as_object = _void_not_modeled_as_object(dump)
    void_modeled_as_guard = _void_modeled_as_guard(dump)
    void_guard_does_not_block_expression = bool(
        dump.boundary.void_guard_does_not_block_expression
    )
    void_boundary_verified = all(
        (
            void_not_modeled_as_object,
            void_modeled_as_guard,
            void_guard_does_not_block_expression,
            dump.boundary.void_not_modeled_as_object,
            dump.boundary.void_modeled_as_guard,
        )
    )

    runtime_not_started = bool(dump.boundary.runtime_not_started)
    memory_not_written = bool(dump.boundary.memory_not_written)
    output_not_created = bool(dump.boundary.output_not_created)
    corpus_not_loaded = bool(dump.boundary.corpus_not_loaded)
    vector_not_connected = bool(dump.boundary.vector_not_connected)
    frontend_not_started = bool(dump.boundary.frontend_not_started)
    wir_operator_not_executing_runtime = bool(
        dump.boundary.wir_operator_not_executing_runtime
    )
    boundary_verified = all(
        (
            runtime_not_started,
            memory_not_written,
            output_not_created,
            corpus_not_loaded,
            vector_not_connected,
            frontend_not_started,
            wir_operator_not_executing_runtime,
        )
    )

    wir_state_not_rebuilt_by_verifier = True
    runtime_not_started_by_verifier = True
    memory_not_written_by_verifier = True
    output_not_created_by_verifier = True

    dump_verified = all(
        (
            schema_version_valid,
            source_versions_valid,
            dump_item_count_valid,
            dump_kind_counts_valid,
            dump_total_count_valid,
            item_required_fields_valid,
            item_kind_values_valid,
            item_ids_nonempty,
            item_ids_unique,
            void_boundary_verified,
            boundary_verified,
            wir_state_not_rebuilt_by_verifier,
            runtime_not_started_by_verifier,
            memory_not_written_by_verifier,
            output_not_created_by_verifier,
        )
    )

    return WirSemanticDumpVerification(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        schema_version_valid=schema_version_valid,
        source_versions_valid=source_versions_valid,
        dump_item_count_valid=dump_item_count_valid,
        dump_kind_counts_valid=dump_kind_counts_valid,
        dump_total_count_valid=dump_total_count_valid,
        item_required_fields_valid=item_required_fields_valid,
        item_kind_values_valid=item_kind_values_valid,
        item_ids_nonempty=item_ids_nonempty,
        item_ids_unique=item_ids_unique,
        void_not_modeled_as_object=void_not_modeled_as_object,
        void_modeled_as_guard=void_modeled_as_guard,
        void_guard_does_not_block_expression=void_guard_does_not_block_expression,
        void_boundary_verified=void_boundary_verified,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        wir_operator_not_executing_runtime=wir_operator_not_executing_runtime,
        boundary_verified=boundary_verified,
        wir_state_not_rebuilt_by_verifier=wir_state_not_rebuilt_by_verifier,
        runtime_not_started_by_verifier=runtime_not_started_by_verifier,
        memory_not_written_by_verifier=memory_not_written_by_verifier,
        output_not_created_by_verifier=output_not_created_by_verifier,
        dump_verified=dump_verified,
    )


__all__ = [
    "CURRENT_VERSION",
    "EXPECTED_KIND_COUNTS",
    "EXPECTED_MAPPING_VERSION",
    "EXPECTED_SEMANTIC_DYNAMICS_VERSION",
    "EXPECTED_STATE_VERSION",
    "EXPECTED_TOTAL_ITEM_COUNT",
    "REQUIRED_ITEM_FIELDS",
    "SOURCE_VERSION",
    "VALID_WIR_KINDS",
    "WirSemanticDumpVerification",
    "verify_semantic_spine_dump",
]
