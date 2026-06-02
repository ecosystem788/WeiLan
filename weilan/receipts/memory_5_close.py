"""Close receipt for MEMORY round 5."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.memory_commit_gate_5_0 import generate_memory_commit_gate_5_0_receipt
from weilan.receipts.memory_index_5_2 import generate_memory_index_5_2_receipt
from weilan.receipts.memory_recall_consumption_5_4 import generate_memory_recall_consumption_5_4_receipt
from weilan.receipts.memory_recall_link_5_3 import generate_memory_recall_link_5_3_receipt
from weilan.receipts.memory_runtime_bias_handoff_5_5 import generate_memory_runtime_bias_handoff_5_5_receipt
from weilan.receipts.memory_store_5_1 import generate_memory_store_5_1_receipt

MEMORY_5_CLOSE_VERSION = "MEMORY-5.close"
MEMORY_5_CLOSE_SOURCE_VERSION = "MEMORY-RUNTIME-BIAS-HANDOFF-5.5"


@dataclass(frozen=True)
class Memory5CloseReceipt:
    current_version: str
    source_version: str
    memory_commit_gate_5_0_ready: bool
    memory_store_5_1_ready: bool
    memory_index_5_2_ready: bool
    memory_recall_link_5_3_ready: bool
    memory_recall_consumption_5_4_ready: bool
    memory_runtime_bias_handoff_5_5_ready: bool
    commit_store_index_layer_ready: bool
    recall_layer_ready: bool
    handoff_layer_ready: bool
    memory_first_segment_closed: bool
    runtime_bias_handoff_ready: bool
    next_runtime_read_allowed: bool
    next_runtime_decision_not_executed: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    memory_5_close_ready: bool
    close_mode: str


def generate_memory_5_close_receipt() -> Dict[str, object]:
    """Generate the MEMORY-5.close receipt."""

    receipt_5_0 = generate_memory_commit_gate_5_0_receipt()
    receipt_5_1 = generate_memory_store_5_1_receipt()
    receipt_5_2 = generate_memory_index_5_2_receipt()
    receipt_5_3 = generate_memory_recall_link_5_3_receipt()
    receipt_5_4 = generate_memory_recall_consumption_5_4_receipt()
    receipt_5_5 = generate_memory_runtime_bias_handoff_5_5_receipt()

    memory_commit_gate_5_0_ready = bool(receipt_5_0.get("memory_commit_gate_5_0_ready"))
    memory_store_5_1_ready = bool(receipt_5_1.get("memory_store_5_1_ready"))
    memory_index_5_2_ready = bool(receipt_5_2.get("memory_index_5_2_ready"))
    memory_recall_link_5_3_ready = bool(receipt_5_3.get("memory_recall_link_5_3_ready"))
    memory_recall_consumption_5_4_ready = bool(receipt_5_4.get("memory_recall_consumption_5_4_ready"))
    memory_runtime_bias_handoff_5_5_ready = bool(receipt_5_5.get("memory_runtime_bias_handoff_5_5_ready"))

    commit_store_index_layer_ready = all((
        memory_commit_gate_5_0_ready,
        memory_store_5_1_ready,
        memory_index_5_2_ready,
    ))
    recall_layer_ready = all((
        memory_recall_link_5_3_ready,
        memory_recall_consumption_5_4_ready,
    ))
    handoff_layer_ready = memory_runtime_bias_handoff_5_5_ready

    runtime_bias_handoff_ready = bool(
        memory_runtime_bias_handoff_5_5_ready
        and receipt_5_5.get("handoff_item_count") == 1
        and receipt_5_5.get("payload_ref_only")
        and receipt_5_5.get("bias_strength_preserved")
        and receipt_5_5.get("bias_cap_preserved")
    )
    next_runtime_read_allowed = bool(receipt_5_5.get("next_runtime_read_allowed"))
    next_runtime_decision_not_executed = bool(receipt_5_5.get("next_runtime_decision_not_executed"))
    output_not_created = bool(receipt_5_5.get("output_not_created"))
    corpus_not_loaded = bool(receipt_5_5.get("corpus_not_loaded"))
    vector_not_connected = bool(receipt_5_5.get("vector_not_connected"))
    frontend_not_started = bool(receipt_5_5.get("frontend_not_started"))

    memory_first_segment_closed = all((
        commit_store_index_layer_ready,
        recall_layer_ready,
        handoff_layer_ready,
        runtime_bias_handoff_ready,
        next_runtime_read_allowed,
        next_runtime_decision_not_executed,
    ))

    ready = all((
        memory_first_segment_closed,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(Memory5CloseReceipt(
        current_version=MEMORY_5_CLOSE_VERSION,
        source_version=MEMORY_5_CLOSE_SOURCE_VERSION,
        memory_commit_gate_5_0_ready=memory_commit_gate_5_0_ready,
        memory_store_5_1_ready=memory_store_5_1_ready,
        memory_index_5_2_ready=memory_index_5_2_ready,
        memory_recall_link_5_3_ready=memory_recall_link_5_3_ready,
        memory_recall_consumption_5_4_ready=memory_recall_consumption_5_4_ready,
        memory_runtime_bias_handoff_5_5_ready=memory_runtime_bias_handoff_5_5_ready,
        commit_store_index_layer_ready=commit_store_index_layer_ready,
        recall_layer_ready=recall_layer_ready,
        handoff_layer_ready=handoff_layer_ready,
        memory_first_segment_closed=memory_first_segment_closed,
        runtime_bias_handoff_ready=runtime_bias_handoff_ready,
        next_runtime_read_allowed=next_runtime_read_allowed,
        next_runtime_decision_not_executed=next_runtime_decision_not_executed,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        memory_5_close_ready=ready,
        close_mode="memory_5_close_commit_store_index_recall_consumption_handoff",
    ))


def main() -> None:
    receipt = generate_memory_5_close_receipt()
    print("=== MEMORY 5 CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
