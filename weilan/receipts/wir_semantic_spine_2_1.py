"""WIR-SEMANTIC-SPINE-2.1 receipt.

This receipt verifies that the 2.0 semantic WIR mapping plan can be loaded into
an in-memory WIR semantic state. It does not build a dump, verifier, runtime,
memory write, output, corpus bridge, vector bridge, or frontend bridge.
"""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.wir_semantic_spine_2_0 import generate_wir_semantic_spine_2_0_receipt
from weilan.wir.semantic_spine_state import (
    CURRENT_VERSION,
    SOURCE_VERSION,
    all_mapping_items_loaded_into_state,
    build_semantic_spine_state,
    state_count_by_kind,
    state_counts_match_mapping_counts,
)


@dataclass
class WirSemanticSpine21Receipt:
    """Receipt for WIR semantic spine state construction."""

    current_version: str
    source_version: str
    source_mapping_plan_ready: bool
    source_semantic_dynamics_close_ready: bool
    wir_semantic_state_built: bool
    wir_semantic_state_ready: bool
    wir_semantic_state_item_count: int
    wir_object_item_count: int
    wir_relation_item_count: int
    wir_operator_item_count: int
    wir_event_item_count: int
    wir_guard_item_count: int
    all_mapping_items_loaded_into_state: bool
    state_counts_match_mapping_counts: bool
    void_not_modeled_as_object: bool
    void_modeled_as_guard: bool
    void_guard_does_not_block_expression: bool
    wir_dump_not_built: bool
    wir_verifier_not_built: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    wir_operator_not_executing_runtime: bool
    wir_semantic_spine_2_1_ready: bool
    close_mode: str


def generate_wir_semantic_spine_2_1_receipt() -> Dict[str, object]:
    """Generate WIR-SEMANTIC-SPINE-2.1 receipt data."""

    source_receipt = generate_wir_semantic_spine_2_0_receipt()
    state = build_semantic_spine_state()
    state_counts = state_count_by_kind(state)

    source_mapping_plan_ready = bool(source_receipt["wir_semantic_spine_2_0_ready"])
    source_semantic_dynamics_close_ready = bool(
        source_receipt["source_semantic_dynamics_close_ready"]
    )
    wir_semantic_state_built = state.total_item_count > 0
    wir_semantic_state_ready = bool(state.state_ready)
    all_items_loaded = all_mapping_items_loaded_into_state(state)
    counts_match = state_counts_match_mapping_counts(state)

    wir_dump_not_built = True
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
            source_mapping_plan_ready,
            source_semantic_dynamics_close_ready,
            wir_semantic_state_built,
            wir_semantic_state_ready,
            all_items_loaded,
            counts_match,
            source_receipt["void_not_modeled_as_object"],
            source_receipt["void_modeled_as_guard"],
            source_receipt["void_guard_does_not_block_expression"],
            wir_dump_not_built,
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

    receipt = WirSemanticSpine21Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_mapping_plan_ready=source_mapping_plan_ready,
        source_semantic_dynamics_close_ready=source_semantic_dynamics_close_ready,
        wir_semantic_state_built=wir_semantic_state_built,
        wir_semantic_state_ready=wir_semantic_state_ready,
        wir_semantic_state_item_count=state.total_item_count,
        wir_object_item_count=state_counts["object"],
        wir_relation_item_count=state_counts["relation"],
        wir_operator_item_count=state_counts["operator"],
        wir_event_item_count=state_counts["event"],
        wir_guard_item_count=state_counts["guard"],
        all_mapping_items_loaded_into_state=all_items_loaded,
        state_counts_match_mapping_counts=counts_match,
        void_not_modeled_as_object=bool(source_receipt["void_not_modeled_as_object"]),
        void_modeled_as_guard=bool(source_receipt["void_modeled_as_guard"]),
        void_guard_does_not_block_expression=bool(
            source_receipt["void_guard_does_not_block_expression"]
        ),
        wir_dump_not_built=wir_dump_not_built,
        wir_verifier_not_built=wir_verifier_not_built,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        wir_operator_not_executing_runtime=wir_operator_not_executing_runtime,
        wir_semantic_spine_2_1_ready=ready,
        close_mode="semantic_wir_mapping_loaded_into_state_only",
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_wir_semantic_spine_2_1_receipt()
    print("=== WIR SEMANTIC SPINE 2.1 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
