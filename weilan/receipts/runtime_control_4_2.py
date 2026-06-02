"""Receipt for RUNTIME-CONTROL-4.2."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_verified_wir_handoff_1_7 import build_kernel_verified_wir_handoff_sample
from weilan.runtime.control import (
    RUNTIME_CONTROL_4_2_SOURCE_VERSION,
    RUNTIME_CONTROL_4_2_VERSION,
    build_runtime_boundary,
    build_runtime_control_context,
    build_runtime_decision_from_read_view,
    build_runtime_read_view_from_handoff,
)


@dataclass(frozen=True)
class RuntimeControl42Receipt:
    current_version: str
    source_version: str
    source_runtime_control_4_1_ready: bool
    runtime_read_view_loaded: bool
    runtime_context_loaded: bool
    runtime_decision_created: bool
    decision_type_selected: bool
    decision_type_allowed: bool
    selected_decision_type: str
    selected_reason_code: str
    decision_source_refs_present: bool
    decision_based_on_verified_wir: bool
    decision_based_on_kernel_authority: bool
    decision_based_on_q_conservation: bool
    decision_side_effect_blocked: bool
    runtime_execution_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    runtime_control_4_2_ready: bool
    close_mode: str


def generate_runtime_control_4_2_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-CONTROL-4.2 decision-selection receipt."""

    from weilan.receipts.runtime_control_4_1 import generate_runtime_control_4_1_receipt

    source_runtime = generate_runtime_control_4_1_receipt()
    _, _, envelope = build_kernel_verified_wir_handoff_sample()

    boundary = build_runtime_boundary(boundary_id="runtime_control_4_2:boundary")
    read_view = build_runtime_read_view_from_handoff(
        envelope,
        read_view_id="runtime_control_4_2:read_view",
    )
    context = build_runtime_control_context(
        boundary=boundary,
        read_view=read_view,
        context_id="runtime_control_4_2:context",
        context_mode="verified_handoff_read",
        blocked_reasons=(
            "runtime_execution_not_allowed_in_4_2",
            "memory_write_not_allowed_in_4_2",
            "output_create_not_allowed_in_4_2",
        ),
    )
    decision = build_runtime_decision_from_read_view(context=context)

    source_runtime_ready = bool(source_runtime.get("runtime_control_4_1_ready"))
    runtime_read_view_loaded = bool(read_view.read_view_ready and read_view.handoff_read)
    runtime_context_loaded = bool(context.context_ready and context.context_mode == "verified_handoff_read")
    runtime_decision_created = bool(decision.decision_ready)
    decision_type_selected = bool(decision.decision_type)
    decision_type_allowed = bool(decision.decision_type in context.available_decision_types)
    decision_source_refs_present = bool(
        decision.source_guard_refs
        and decision.source_event_refs
        and decision.source_operator_refs
    )
    decision_based_on_verified_wir = bool(read_view.verified_wir_ready and decision.decision_type != "blocked_by_guard")
    decision_based_on_kernel_authority = bool(read_view.kernel_authority_ready and decision.decision_type != "blocked_by_guard")
    decision_based_on_q_conservation = bool(read_view.q_conserved and decision.decision_type != "blocked_by_guard")
    decision_side_effect_blocked = not decision.side_effect_allowed
    runtime_execution_not_started = not boundary.runtime_execution_allowed
    memory_not_written = not boundary.memory_write_allowed
    output_not_created = not boundary.output_create_allowed
    corpus_not_loaded = not boundary.corpus_load_allowed
    vector_not_connected = not boundary.vector_connect_allowed
    frontend_not_started = not boundary.frontend_start_allowed

    ready = all((
        source_runtime_ready,
        runtime_read_view_loaded,
        runtime_context_loaded,
        runtime_decision_created,
        decision_type_selected,
        decision_type_allowed,
        decision_source_refs_present,
        decision_based_on_verified_wir,
        decision_based_on_kernel_authority,
        decision_based_on_q_conservation,
        decision_side_effect_blocked,
        runtime_execution_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(RuntimeControl42Receipt(
        current_version=RUNTIME_CONTROL_4_2_VERSION,
        source_version=RUNTIME_CONTROL_4_2_SOURCE_VERSION,
        source_runtime_control_4_1_ready=source_runtime_ready,
        runtime_read_view_loaded=runtime_read_view_loaded,
        runtime_context_loaded=runtime_context_loaded,
        runtime_decision_created=runtime_decision_created,
        decision_type_selected=decision_type_selected,
        decision_type_allowed=decision_type_allowed,
        selected_decision_type=decision.decision_type,
        selected_reason_code=decision.reason_code,
        decision_source_refs_present=decision_source_refs_present,
        decision_based_on_verified_wir=decision_based_on_verified_wir,
        decision_based_on_kernel_authority=decision_based_on_kernel_authority,
        decision_based_on_q_conservation=decision_based_on_q_conservation,
        decision_side_effect_blocked=decision_side_effect_blocked,
        runtime_execution_not_started=runtime_execution_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        runtime_control_4_2_ready=ready,
        close_mode="runtime_control_4_2_decision_selection_only",
    ))


def main() -> None:
    receipt = generate_runtime_control_4_2_receipt()
    print("=== RUNTIME CONTROL 4.2 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
