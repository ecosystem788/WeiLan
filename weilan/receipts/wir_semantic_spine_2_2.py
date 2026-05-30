"""WIR-SEMANTIC-SPINE-2.2 receipt.

This receipt verifies that the 2.1 in-memory semantic WIR state can be exported
to a serializable WIR semantic dump. It does not build a verifier, runtime,
memory write, output, corpus bridge, vector bridge, or frontend bridge.
"""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.wir_semantic_spine_2_1 import generate_wir_semantic_spine_2_1_receipt
from weilan.wir.semantic_spine_dump import (
    CURRENT_VERSION,
    DUMP_SCHEMA_VERSION,
    SOURCE_VERSION,
    build_semantic_spine_dump,
    dump_counts_match_state_counts,
    dump_is_serializable,
    dump_items_match_state_items,
)


@dataclass
class WirSemanticSpine22Receipt:
    """Receipt for WIR semantic spine dump construction."""

    current_version: str
    source_version: str
    source_state_ready: bool
    wir_semantic_dump_built: bool
    wir_semantic_dump_ready: bool
    dump_schema_version: str
    dump_item_count: int
    dump_object_item_count: int
    dump_relation_item_count: int
    dump_operator_item_count: int
    dump_event_item_count: int
    dump_guard_item_count: int
    dump_counts_match_state_counts: bool
    dump_items_match_state_items: bool
    dump_is_serializable: bool
    void_not_modeled_as_object: bool
    void_modeled_as_guard: bool
    void_guard_does_not_block_expression: bool
    wir_verifier_not_built: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    wir_operator_not_executing_runtime: bool
    wir_semantic_spine_2_2_ready: bool
    close_mode: str


def generate_wir_semantic_spine_2_2_receipt() -> Dict[str, object]:
    """Generate WIR-SEMANTIC-SPINE-2.2 receipt data."""

    source_receipt = generate_wir_semantic_spine_2_1_receipt()
    dump = build_semantic_spine_dump()

    source_state_ready = bool(source_receipt["wir_semantic_spine_2_1_ready"])
    wir_semantic_dump_built = dump.total_item_count > 0
    wir_semantic_dump_ready = bool(dump.dump_ready)
    counts_match = dump_counts_match_state_counts(dump)
    items_match = dump_items_match_state_items(dump)
    serializable = dump_is_serializable(dump)

    wir_verifier_not_built = True
    runtime_not_started = bool(source_receipt["runtime_not_started"])
    memory_not_written = bool(source_receipt["memory_not_written"])
    output_not_created = bool(source_receipt["output_not_created"])
    corpus_not_loaded = bool(source_receipt["corpus_not_loaded"])
    vector_not_connected = bool(source_receipt["vector_not_connected"])
    frontend_not_started = bool(source_receipt["frontend_not_started"])
    wir_operator_not_executing_runtime = bool(
        source_receipt["wir_operator_not_executing_runtime"]
    )

    ready = all(
        (
            source_state_ready,
            wir_semantic_dump_built,
            wir_semantic_dump_ready,
            dump.dump_schema_version == DUMP_SCHEMA_VERSION,
            dump.total_item_count == source_receipt["wir_semantic_state_item_count"],
            counts_match,
            items_match,
            serializable,
            source_receipt["void_not_modeled_as_object"],
            source_receipt["void_modeled_as_guard"],
            source_receipt["void_guard_does_not_block_expression"],
            wir_verifier_not_built,
            runtime_not_started,
            memory_not_written,
            output_not_created,
            corpus_not_loaded,
            vector_not_connected,
            frontend_not_started,
            wir_operator_not_executing_runtime,
        )
    )

    receipt = WirSemanticSpine22Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_state_ready=source_state_ready,
        wir_semantic_dump_built=wir_semantic_dump_built,
        wir_semantic_dump_ready=wir_semantic_dump_ready,
        dump_schema_version=dump.dump_schema_version,
        dump_item_count=dump.total_item_count,
        dump_object_item_count=dump.counts["object"],
        dump_relation_item_count=dump.counts["relation"],
        dump_operator_item_count=dump.counts["operator"],
        dump_event_item_count=dump.counts["event"],
        dump_guard_item_count=dump.counts["guard"],
        dump_counts_match_state_counts=counts_match,
        dump_items_match_state_items=items_match,
        dump_is_serializable=serializable,
        void_not_modeled_as_object=bool(source_receipt["void_not_modeled_as_object"]),
        void_modeled_as_guard=bool(source_receipt["void_modeled_as_guard"]),
        void_guard_does_not_block_expression=bool(
            source_receipt["void_guard_does_not_block_expression"]
        ),
        wir_verifier_not_built=wir_verifier_not_built,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        wir_operator_not_executing_runtime=wir_operator_not_executing_runtime,
        wir_semantic_spine_2_2_ready=ready,
        close_mode="semantic_wir_state_exported_to_dump_only",
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_wir_semantic_spine_2_2_receipt()
    print("=== WIR SEMANTIC SPINE 2.2 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
