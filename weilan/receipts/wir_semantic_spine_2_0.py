"""WIR-SEMANTIC-SPINE-2.0 receipt.

This receipt verifies the mapping plan from SEMANTIC-DYNAMICS-1.close into WIR
categories. It does not build a WIR state, dump, verifier, runtime, memory write,
output, or corpus bridge.
"""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_dynamics_1_close import generate_semantic_dynamics_1_close_receipt
from weilan.wir.semantic_spine_plan import (
    BOUNDARY_CLOSE_KEYS,
    CURRENT_VERSION,
    REQUIRED_SEMANTIC_CLOSE_KEYS,
    SOURCE_VERSION,
    all_mapping_kinds_ready,
    mapping_count_by_kind,
    void_boundary_is_guard_only,
)


@dataclass
class WirSemanticSpine20Receipt:
    """Receipt for WIR semantic spine mapping plan."""

    current_version: str
    source_version: str
    source_semantic_dynamics_close_ready: bool
    semantic_wir_object_map_ready: bool
    semantic_wir_relation_map_ready: bool
    semantic_wir_operator_map_ready: bool
    semantic_wir_event_map_ready: bool
    semantic_wir_guard_map_ready: bool
    semantic_wir_all_mapping_kinds_ready: bool
    mapped_object_count: int
    mapped_relation_count: int
    mapped_operator_count: int
    mapped_event_count: int
    mapped_guard_count: int
    required_semantic_close_keys_mapped: bool
    boundary_close_keys_preserved: bool
    void_not_modeled_as_object: bool
    void_modeled_as_guard: bool
    void_guard_does_not_block_expression: bool
    wir_state_not_built: bool
    wir_dump_not_built: bool
    wir_verifier_not_built: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    wir_operator_not_executing_runtime: bool
    wir_semantic_spine_2_0_ready: bool
    close_mode: str


def generate_wir_semantic_spine_2_0_receipt() -> Dict[str, object]:
    """Generate WIR-SEMANTIC-SPINE-2.0 receipt data."""

    close_receipt = generate_semantic_dynamics_1_close_receipt()
    mapping_counts = mapping_count_by_kind()

    source_semantic_dynamics_close_ready = bool(
        close_receipt["semantic_dynamics_first_segment_close_ready"]
    )
    semantic_wir_object_map_ready = mapping_counts["object"] > 0
    semantic_wir_relation_map_ready = mapping_counts["relation"] > 0
    semantic_wir_operator_map_ready = mapping_counts["operator"] > 0
    semantic_wir_event_map_ready = mapping_counts["event"] > 0
    semantic_wir_guard_map_ready = mapping_counts["guard"] > 0
    semantic_wir_all_mapping_kinds_ready = all_mapping_kinds_ready()

    required_semantic_close_keys_mapped = all(
        bool(close_receipt[key]) for key in REQUIRED_SEMANTIC_CLOSE_KEYS
    )
    boundary_close_keys_preserved = all(
        bool(close_receipt[key]) for key in BOUNDARY_CLOSE_KEYS
    )
    void_guard_only = void_boundary_is_guard_only()

    wir_state_not_built = True
    wir_dump_not_built = True
    wir_verifier_not_built = True
    runtime_not_started = bool(close_receipt["runtime_not_started"])
    memory_not_written = bool(close_receipt["semantic_memory_not_mutated"])
    output_not_created = bool(close_receipt["output_not_created"])
    corpus_not_loaded = bool(close_receipt["corpus_not_loaded"])
    vector_not_connected = True
    frontend_not_started = True
    wir_operator_not_executing_runtime = True

    ready = all(
        (
            source_semantic_dynamics_close_ready,
            semantic_wir_all_mapping_kinds_ready,
            required_semantic_close_keys_mapped,
            boundary_close_keys_preserved,
            void_guard_only,
            wir_state_not_built,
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

    receipt = WirSemanticSpine20Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_semantic_dynamics_close_ready=source_semantic_dynamics_close_ready,
        semantic_wir_object_map_ready=semantic_wir_object_map_ready,
        semantic_wir_relation_map_ready=semantic_wir_relation_map_ready,
        semantic_wir_operator_map_ready=semantic_wir_operator_map_ready,
        semantic_wir_event_map_ready=semantic_wir_event_map_ready,
        semantic_wir_guard_map_ready=semantic_wir_guard_map_ready,
        semantic_wir_all_mapping_kinds_ready=semantic_wir_all_mapping_kinds_ready,
        mapped_object_count=mapping_counts["object"],
        mapped_relation_count=mapping_counts["relation"],
        mapped_operator_count=mapping_counts["operator"],
        mapped_event_count=mapping_counts["event"],
        mapped_guard_count=mapping_counts["guard"],
        required_semantic_close_keys_mapped=required_semantic_close_keys_mapped,
        boundary_close_keys_preserved=boundary_close_keys_preserved,
        void_not_modeled_as_object=void_guard_only,
        void_modeled_as_guard=void_guard_only,
        void_guard_does_not_block_expression=True,
        wir_state_not_built=wir_state_not_built,
        wir_dump_not_built=wir_dump_not_built,
        wir_verifier_not_built=wir_verifier_not_built,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        wir_operator_not_executing_runtime=wir_operator_not_executing_runtime,
        wir_semantic_spine_2_0_ready=ready,
        close_mode="semantic_dynamics_to_wir_mapping_plan_only",
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_wir_semantic_spine_2_0_receipt()
    print("=== WIR SEMANTIC SPINE 2.0 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
