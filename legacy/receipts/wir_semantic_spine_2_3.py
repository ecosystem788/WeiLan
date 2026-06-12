"""WIR-SEMANTIC-SPINE-2.3 receipt.

This receipt verifies the 2.2 semantic WIR dump through a read-only verifier.
It does not start runtime, write memory, create output, load corpus, connect
vector, or build frontend.
"""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.wir_semantic_spine_2_2 import generate_wir_semantic_spine_2_2_receipt
from weilan.wir.semantic_spine_verifier import (
    CURRENT_VERSION,
    SOURCE_VERSION,
    verify_semantic_spine_dump,
)


@dataclass
class WirSemanticSpine23Receipt:
    """Receipt for read-only WIR semantic dump verification."""

    current_version: str
    source_version: str
    source_dump_ready: bool
    wir_semantic_dump_verifier_built: bool
    wir_semantic_dump_verified: bool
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
    wir_semantic_spine_2_3_ready: bool
    close_mode: str


def generate_wir_semantic_spine_2_3_receipt() -> Dict[str, object]:
    """Generate WIR-SEMANTIC-SPINE-2.3 receipt data."""

    source_receipt = generate_wir_semantic_spine_2_2_receipt()
    verification = verify_semantic_spine_dump()

    source_dump_ready = bool(source_receipt["wir_semantic_spine_2_2_ready"])
    verifier_built = True
    verified = bool(verification.dump_verified)
    ready = all(
        (
            source_dump_ready,
            verifier_built,
            verified,
            verification.schema_version_valid,
            verification.source_versions_valid,
            verification.dump_item_count_valid,
            verification.dump_kind_counts_valid,
            verification.dump_total_count_valid,
            verification.item_required_fields_valid,
            verification.item_kind_values_valid,
            verification.item_ids_nonempty,
            verification.item_ids_unique,
            verification.void_boundary_verified,
            verification.boundary_verified,
            verification.wir_state_not_rebuilt_by_verifier,
            verification.runtime_not_started_by_verifier,
            verification.memory_not_written_by_verifier,
            verification.output_not_created_by_verifier,
        )
    )

    receipt = WirSemanticSpine23Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_dump_ready=source_dump_ready,
        wir_semantic_dump_verifier_built=verifier_built,
        wir_semantic_dump_verified=verified,
        schema_version_valid=verification.schema_version_valid,
        source_versions_valid=verification.source_versions_valid,
        dump_item_count_valid=verification.dump_item_count_valid,
        dump_kind_counts_valid=verification.dump_kind_counts_valid,
        dump_total_count_valid=verification.dump_total_count_valid,
        item_required_fields_valid=verification.item_required_fields_valid,
        item_kind_values_valid=verification.item_kind_values_valid,
        item_ids_nonempty=verification.item_ids_nonempty,
        item_ids_unique=verification.item_ids_unique,
        void_not_modeled_as_object=verification.void_not_modeled_as_object,
        void_modeled_as_guard=verification.void_modeled_as_guard,
        void_guard_does_not_block_expression=verification.void_guard_does_not_block_expression,
        void_boundary_verified=verification.void_boundary_verified,
        runtime_not_started=verification.runtime_not_started,
        memory_not_written=verification.memory_not_written,
        output_not_created=verification.output_not_created,
        corpus_not_loaded=verification.corpus_not_loaded,
        vector_not_connected=verification.vector_not_connected,
        frontend_not_started=verification.frontend_not_started,
        wir_operator_not_executing_runtime=verification.wir_operator_not_executing_runtime,
        boundary_verified=verification.boundary_verified,
        wir_state_not_rebuilt_by_verifier=verification.wir_state_not_rebuilt_by_verifier,
        runtime_not_started_by_verifier=verification.runtime_not_started_by_verifier,
        memory_not_written_by_verifier=verification.memory_not_written_by_verifier,
        output_not_created_by_verifier=verification.output_not_created_by_verifier,
        wir_semantic_spine_2_3_ready=ready,
        close_mode="semantic_wir_dump_verified_only",
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_wir_semantic_spine_2_3_receipt()
    print("=== WIR SEMANTIC SPINE 2.3 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
