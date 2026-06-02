"""Receipt for RUNTIME-CONTROL-4.close."""

from dataclasses import asdict, dataclass
from typing import Dict

CURRENT_VERSION = "RUNTIME-CONTROL-4.close"
SOURCE_VERSION = "RUNTIME-CONTROL-4.2"


@dataclass(frozen=True)
class RuntimeControl4CloseReceipt:
    current_version: str
    source_version: str
    source_runtime_control_4_0_ready: bool
    source_runtime_control_4_1_ready: bool
    source_runtime_control_4_2_ready: bool
    runtime_schema_ready: bool
    runtime_handoff_read_ready: bool
    runtime_context_ready: bool
    runtime_decision_ready: bool
    handoff_to_read_view_chain_closed: bool
    read_view_to_context_chain_closed: bool
    context_to_decision_chain_closed: bool
    selected_decision_type: str
    selected_reason_code: str
    selected_decision_is_control_only: bool
    kernel_authority_preserved: bool
    verified_wir_preserved: bool
    q_conservation_preserved: bool
    payload_ref_only_preserved: bool
    kernel_state_not_copied_preserved: bool
    observation_not_mutated_preserved: bool
    decision_side_effect_blocked: bool
    runtime_execution_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    runtime_control_4_close_ready: bool
    close_mode: str


def generate_runtime_control_4_close_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-CONTROL-4.close receipt."""

    from weilan.receipts.runtime_control_4_0 import generate_runtime_control_4_0_receipt
    from weilan.receipts.runtime_control_4_1 import generate_runtime_control_4_1_receipt
    from weilan.receipts.runtime_control_4_2 import generate_runtime_control_4_2_receipt

    source_4_0 = generate_runtime_control_4_0_receipt()
    source_4_1 = generate_runtime_control_4_1_receipt()
    source_4_2 = generate_runtime_control_4_2_receipt()

    source_4_0_ready = bool(source_4_0.get("runtime_control_4_0_ready"))
    source_4_1_ready = bool(source_4_1.get("runtime_control_4_1_ready"))
    source_4_2_ready = bool(source_4_2.get("runtime_control_4_2_ready"))

    runtime_schema_ready = source_4_0_ready
    runtime_handoff_read_ready = bool(
        source_4_1_ready
        and source_4_1.get("handoff_envelope_loaded")
        and source_4_1.get("runtime_read_view_created")
    )
    runtime_context_ready = bool(
        source_4_2_ready
        and source_4_2.get("runtime_context_loaded")
    )
    runtime_decision_ready = bool(
        source_4_2_ready
        and source_4_2.get("runtime_decision_created")
        and source_4_2.get("decision_type_selected")
        and source_4_2.get("decision_type_allowed")
    )

    handoff_to_read_view_chain_closed = bool(
        source_4_1.get("handoff_ref_preserved")
        and source_4_1.get("projection_ref_preserved")
        and source_4_1.get("verification_ref_preserved")
        and source_4_1.get("object_relation_event_guard_refs_counted")
    )
    read_view_to_context_chain_closed = bool(
        source_4_2.get("runtime_read_view_loaded")
        and source_4_2.get("runtime_context_loaded")
    )
    context_to_decision_chain_closed = bool(
        source_4_2.get("runtime_context_loaded")
        and source_4_2.get("runtime_decision_created")
        and source_4_2.get("decision_source_refs_present")
    )

    selected_decision_type = str(source_4_2.get("selected_decision_type", ""))
    selected_reason_code = str(source_4_2.get("selected_reason_code", ""))
    selected_decision_is_control_only = bool(
        selected_decision_type == "continue_competition"
        and selected_reason_code == "next_competition_ready_after_verified_collapse_regroup"
    )

    kernel_authority_preserved = bool(
        source_4_1.get("kernel_authority_ready_read")
        and source_4_2.get("decision_based_on_kernel_authority")
    )
    verified_wir_preserved = bool(
        source_4_1.get("verified_wir_ready_read")
        and source_4_2.get("decision_based_on_verified_wir")
    )
    q_conservation_preserved = bool(
        source_4_1.get("q_conservation_read")
        and source_4_2.get("decision_based_on_q_conservation")
    )
    payload_ref_only_preserved = bool(source_4_1.get("payload_ref_only_preserved"))
    kernel_state_not_copied_preserved = bool(source_4_1.get("kernel_state_not_copied_preserved"))
    observation_not_mutated_preserved = bool(source_4_1.get("observation_not_mutated_preserved"))

    decision_side_effect_blocked = bool(source_4_2.get("decision_side_effect_blocked"))
    runtime_execution_not_started = bool(
        source_4_0.get("runtime_not_started")
        and source_4_1.get("runtime_execution_not_started")
        and source_4_2.get("runtime_execution_not_started")
    )
    memory_not_written = bool(
        source_4_0.get("memory_not_written")
        and source_4_1.get("memory_not_written")
        and source_4_2.get("memory_not_written")
    )
    output_not_created = bool(
        source_4_0.get("output_not_created")
        and source_4_1.get("output_not_created")
        and source_4_2.get("output_not_created")
    )
    corpus_not_loaded = bool(
        source_4_0.get("corpus_not_loaded")
        and source_4_1.get("corpus_not_loaded")
        and source_4_2.get("corpus_not_loaded")
    )
    vector_not_connected = bool(
        source_4_0.get("vector_not_connected")
        and source_4_1.get("vector_not_connected")
        and source_4_2.get("vector_not_connected")
    )
    frontend_not_started = bool(
        source_4_0.get("frontend_not_started")
        and source_4_1.get("frontend_not_started")
        and source_4_2.get("frontend_not_started")
    )

    ready = all((
        source_4_0_ready,
        source_4_1_ready,
        source_4_2_ready,
        runtime_schema_ready,
        runtime_handoff_read_ready,
        runtime_context_ready,
        runtime_decision_ready,
        handoff_to_read_view_chain_closed,
        read_view_to_context_chain_closed,
        context_to_decision_chain_closed,
        selected_decision_is_control_only,
        kernel_authority_preserved,
        verified_wir_preserved,
        q_conservation_preserved,
        payload_ref_only_preserved,
        kernel_state_not_copied_preserved,
        observation_not_mutated_preserved,
        decision_side_effect_blocked,
        runtime_execution_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(RuntimeControl4CloseReceipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_runtime_control_4_0_ready=source_4_0_ready,
        source_runtime_control_4_1_ready=source_4_1_ready,
        source_runtime_control_4_2_ready=source_4_2_ready,
        runtime_schema_ready=runtime_schema_ready,
        runtime_handoff_read_ready=runtime_handoff_read_ready,
        runtime_context_ready=runtime_context_ready,
        runtime_decision_ready=runtime_decision_ready,
        handoff_to_read_view_chain_closed=handoff_to_read_view_chain_closed,
        read_view_to_context_chain_closed=read_view_to_context_chain_closed,
        context_to_decision_chain_closed=context_to_decision_chain_closed,
        selected_decision_type=selected_decision_type,
        selected_reason_code=selected_reason_code,
        selected_decision_is_control_only=selected_decision_is_control_only,
        kernel_authority_preserved=kernel_authority_preserved,
        verified_wir_preserved=verified_wir_preserved,
        q_conservation_preserved=q_conservation_preserved,
        payload_ref_only_preserved=payload_ref_only_preserved,
        kernel_state_not_copied_preserved=kernel_state_not_copied_preserved,
        observation_not_mutated_preserved=observation_not_mutated_preserved,
        decision_side_effect_blocked=decision_side_effect_blocked,
        runtime_execution_not_started=runtime_execution_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        runtime_control_4_close_ready=ready,
        close_mode="runtime_control_4_close_only",
    ))


def main() -> None:
    receipt = generate_runtime_control_4_close_receipt()
    print("=== RUNTIME CONTROL 4 CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
