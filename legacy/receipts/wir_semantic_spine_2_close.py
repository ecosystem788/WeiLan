"""WIR-SEMANTIC-SPINE-2.close receipt.

This receipt closes the semantic-dynamics to WIR spine segment by composing
2.0 mapping plan, 2.1 state, 2.2 dump, and 2.3 verifier receipts.
It does not add a new mechanism, start runtime, write memory, create output,
load corpus, connect vector, or build frontend.
"""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.wir_semantic_spine_2_0 import generate_wir_semantic_spine_2_0_receipt
from weilan.receipts.wir_semantic_spine_2_1 import generate_wir_semantic_spine_2_1_receipt
from weilan.receipts.wir_semantic_spine_2_2 import generate_wir_semantic_spine_2_2_receipt
from weilan.receipts.wir_semantic_spine_2_3 import generate_wir_semantic_spine_2_3_receipt


CURRENT_VERSION = "WIR-SEMANTIC-SPINE-2.close"
SOURCE_VERSION = "WIR-SEMANTIC-SPINE-2.3"
SOURCE_SEMANTIC_DYNAMICS_VERSION = "SEMANTIC-DYNAMICS-1.close"


@dataclass
class WirSemanticSpine2CloseReceipt:
    """Receipt for WIR semantic spine segment close."""

    current_version: str
    source_version: str
    source_semantic_dynamics_version: str
    source_2_0_ready: bool
    source_2_1_ready: bool
    source_2_2_ready: bool
    source_2_3_ready: bool
    mapping_plan_ready: bool
    wir_state_ready: bool
    wir_dump_ready: bool
    wir_dump_verified: bool
    semantic_dynamics_to_wir_spine_closed: bool
    semantic_wir_item_count: int
    semantic_wir_object_count: int
    semantic_wir_relation_count: int
    semantic_wir_operator_count: int
    semantic_wir_event_count: int
    semantic_wir_guard_count: int
    schema_version_valid: bool
    source_versions_valid: bool
    dump_item_count_valid: bool
    dump_kind_counts_valid: bool
    item_required_fields_valid: bool
    item_ids_unique: bool
    void_boundary_verified: bool
    boundary_verified: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    wir_operator_not_executing_runtime: bool
    next_stage_ready: bool
    next_stage: str
    wir_semantic_spine_2_close_ready: bool
    close_mode: str


def generate_wir_semantic_spine_2_close_receipt() -> Dict[str, object]:
    """Generate WIR-SEMANTIC-SPINE-2.close receipt data."""

    receipt_2_0 = generate_wir_semantic_spine_2_0_receipt()
    receipt_2_1 = generate_wir_semantic_spine_2_1_receipt()
    receipt_2_2 = generate_wir_semantic_spine_2_2_receipt()
    receipt_2_3 = generate_wir_semantic_spine_2_3_receipt()

    source_2_0_ready = bool(receipt_2_0["wir_semantic_spine_2_0_ready"])
    source_2_1_ready = bool(receipt_2_1["wir_semantic_spine_2_1_ready"])
    source_2_2_ready = bool(receipt_2_2["wir_semantic_spine_2_2_ready"])
    source_2_3_ready = bool(receipt_2_3["wir_semantic_spine_2_3_ready"])

    mapping_plan_ready = bool(receipt_2_0["semantic_wir_all_mapping_kinds_ready"])
    wir_state_ready = bool(receipt_2_1["wir_semantic_state_ready"])
    wir_dump_ready = bool(receipt_2_2["wir_semantic_dump_ready"])
    wir_dump_verified = bool(receipt_2_3["wir_semantic_dump_verified"])

    semantic_dynamics_to_wir_spine_closed = all(
        (
            source_2_0_ready,
            source_2_1_ready,
            source_2_2_ready,
            source_2_3_ready,
            mapping_plan_ready,
            wir_state_ready,
            wir_dump_ready,
            wir_dump_verified,
        )
    )

    runtime_not_started = bool(receipt_2_3["runtime_not_started"])
    memory_not_written = bool(receipt_2_3["memory_not_written"])
    output_not_created = bool(receipt_2_3["output_not_created"])
    corpus_not_loaded = bool(receipt_2_3["corpus_not_loaded"])
    vector_not_connected = bool(receipt_2_3["vector_not_connected"])
    frontend_not_started = bool(receipt_2_3["frontend_not_started"])
    wir_operator_not_executing_runtime = bool(
        receipt_2_3["wir_operator_not_executing_runtime"]
    )
    boundary_verified = bool(receipt_2_3["boundary_verified"])

    next_stage_ready = all(
        (
            semantic_dynamics_to_wir_spine_closed,
            boundary_verified,
            runtime_not_started,
            memory_not_written,
            output_not_created,
            corpus_not_loaded,
            vector_not_connected,
            frontend_not_started,
            wir_operator_not_executing_runtime,
        )
    )

    ready = all(
        (
            semantic_dynamics_to_wir_spine_closed,
            receipt_2_3["schema_version_valid"],
            receipt_2_3["source_versions_valid"],
            receipt_2_3["dump_item_count_valid"],
            receipt_2_3["dump_kind_counts_valid"],
            receipt_2_3["item_required_fields_valid"],
            receipt_2_3["item_ids_unique"],
            receipt_2_3["void_boundary_verified"],
            boundary_verified,
            next_stage_ready,
        )
    )

    receipt = WirSemanticSpine2CloseReceipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_semantic_dynamics_version=SOURCE_SEMANTIC_DYNAMICS_VERSION,
        source_2_0_ready=source_2_0_ready,
        source_2_1_ready=source_2_1_ready,
        source_2_2_ready=source_2_2_ready,
        source_2_3_ready=source_2_3_ready,
        mapping_plan_ready=mapping_plan_ready,
        wir_state_ready=wir_state_ready,
        wir_dump_ready=wir_dump_ready,
        wir_dump_verified=wir_dump_verified,
        semantic_dynamics_to_wir_spine_closed=semantic_dynamics_to_wir_spine_closed,
        semantic_wir_item_count=receipt_2_2["dump_item_count"],
        semantic_wir_object_count=receipt_2_2["dump_object_item_count"],
        semantic_wir_relation_count=receipt_2_2["dump_relation_item_count"],
        semantic_wir_operator_count=receipt_2_2["dump_operator_item_count"],
        semantic_wir_event_count=receipt_2_2["dump_event_item_count"],
        semantic_wir_guard_count=receipt_2_2["dump_guard_item_count"],
        schema_version_valid=bool(receipt_2_3["schema_version_valid"]),
        source_versions_valid=bool(receipt_2_3["source_versions_valid"]),
        dump_item_count_valid=bool(receipt_2_3["dump_item_count_valid"]),
        dump_kind_counts_valid=bool(receipt_2_3["dump_kind_counts_valid"]),
        item_required_fields_valid=bool(receipt_2_3["item_required_fields_valid"]),
        item_ids_unique=bool(receipt_2_3["item_ids_unique"]),
        void_boundary_verified=bool(receipt_2_3["void_boundary_verified"]),
        boundary_verified=boundary_verified,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        wir_operator_not_executing_runtime=wir_operator_not_executing_runtime,
        next_stage_ready=next_stage_ready,
        next_stage="RUNTIME-CONTROL-3",
        wir_semantic_spine_2_close_ready=ready,
        close_mode="semantic_dynamics_first_segment_wir_spine_closed",
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_wir_semantic_spine_2_close_receipt()
    print("=== WIR SEMANTIC SPINE 2.CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
