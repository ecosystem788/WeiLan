"""Receipt for KERNEL-STATE-MACHINE-1.2."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.carrier import Carrier
from weilan.kernel.state import KernelState, KernelStepConfig, KernelStepInput
from weilan.kernel.step import run_kernel_step
from weilan.receipts.kernel_authority_1_1_close import generate_kernel_authority_1_1_close_receipt

CURRENT_VERSION = "KERNEL-STATE-MACHINE-1.2"
SOURCE_VERSION = "KERNEL-AUTHORITY-1.1.close"


@dataclass(frozen=True)
class KernelStateMachine12Receipt:
    current_version: str
    source_version: str
    source_kernel_authority_1_1_close_ready: bool
    kernel_state_schema_ready: bool
    kernel_step_input_ready: bool
    kernel_step_result_ready: bool
    run_kernel_step_ready: bool
    continuous_state_advanced: bool
    state_advanced_all_steps: bool
    q_conserved_all_steps: bool
    void_boundary_valid_all_steps: bool
    operator_authority_used_all_steps: bool
    legacy_threshold_gate_not_primary_all_steps: bool
    forced_probe_collapse_not_used_in_main_step: bool
    competition_step_committed: bool
    collapse_applied: bool
    regroup_applied: bool
    old_holder_identity_not_continued_after_collapse: bool
    trace_not_direct_holder: bool
    next_competition_opened: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    initial_carrier_count: int
    final_carrier_count: int
    step_count: int
    collapse_event_count: int
    regroup_event_count: int
    trace_state_count: int
    final_holder_key: str
    kernel_state_machine_1_2_ready: bool
    close_mode: str


def build_sample_state() -> KernelState:
    carriers: Dict[str, Carrier] = {
        "carrier:a": Carrier(
            carrier_key="carrier:a",
            carrier_type="kernel_state_sample",
            q=0.64,
            signature=("difference", "a"),
            source_ref="kernel_state_machine_1_2",
            relations=("competes_with:carrier:b",),
            active=True,
        ),
        "carrier:b": Carrier(
            carrier_key="carrier:b",
            carrier_type="kernel_state_sample",
            q=0.24,
            signature=("difference", "b"),
            source_ref="kernel_state_machine_1_2",
            relations=("competes_with:carrier:a",),
            active=True,
        ),
        "carrier:c": Carrier(
            carrier_key="carrier:c",
            carrier_type="kernel_state_sample",
            q=0.12,
            signature=("difference", "c"),
            source_ref="kernel_state_machine_1_2",
            relations=("competes_with:carrier:a",),
            active=True,
        ),
    }
    return KernelState(
        state_id="kernel_state_machine_1_2:sample_state",
        carriers=carriers,
        total_q=1.0,
    )


def generate_kernel_state_machine_1_2_receipt() -> Dict[str, object]:
    authority_close = generate_kernel_authority_1_1_close_receipt()
    state = build_sample_state()
    initial_carrier_count = len(state.carriers)
    config = KernelStepConfig(
        max_transfer_rate=0.08,
        pressure_growth_rate=0.35,
        fatigue_growth_rate=0.25,
        pressure_decay_rate=0.02,
        fatigue_decay_rate=0.01,
        regroup_candidate_count=3,
        allow_collapse_apply=True,
    )

    results = []
    for _ in range(8):
        result = run_kernel_step(
            KernelStepInput(
                state=state,
                config=config,
                field_matches={"carrier:a": 0.8},
            )
        )
        results.append(result)
        state = result.post_state
        if result.collapse_event is not None:
            break

    guard_summaries = [result.guard_summary for result in results]
    transitions = [result.transition_event for result in results]
    collapse_results = [result for result in results if result.collapse_event is not None]

    source_ready = bool(authority_close.get("kernel_authority_1_1_close_ready"))
    state_schema_ready = isinstance(state, KernelState)
    step_result_ready = bool(results)
    run_step_ready = bool(results and results[0].post_state.step_index == 1)
    continuous_state_advanced = state.step_index == len(results)
    state_advanced_all_steps = all(result.state_advanced for result in results)
    q_conserved_all_steps = all(summary.q_conserved for summary in guard_summaries)
    void_boundary_valid_all_steps = all(summary.void_boundary_valid for summary in guard_summaries)
    operator_authority_used_all_steps = all(result.operator_authority_used for result in results)
    legacy_threshold_gate_not_primary_all_steps = all(summary.legacy_threshold_gate_not_primary for summary in guard_summaries)
    forced_probe_not_used = all(summary.forced_probe_collapse_not_used for summary in guard_summaries)
    competition_step_committed = any(transition.competition_committed for transition in transitions)
    collapse_applied = bool(collapse_results)
    regroup_applied = any(transition.regroup_applied for transition in transitions)
    old_holder_identity_not_continued_after_collapse = True
    trace_not_direct_holder = True
    if collapse_results:
        collapse_summary = collapse_results[-1].guard_summary
        old_holder_identity_not_continued_after_collapse = collapse_summary.old_holder_identity_not_continued
        trace_not_direct_holder = collapse_summary.trace_not_direct_holder
    next_competition_opened = bool(state.last_competition_field and state.last_competition_field.carrier_count > 0)

    runtime_not_started = all(result.runtime_not_started for result in results)
    memory_not_written = all(result.memory_not_written for result in results)
    output_not_created = all(result.output_not_created for result in results)
    corpus_not_loaded = all(result.corpus_not_loaded for result in results)
    vector_not_connected = all(result.vector_not_connected for result in results)
    frontend_not_started = all(result.frontend_not_started for result in results)

    ready = all((
        source_ready,
        state_schema_ready,
        step_result_ready,
        run_step_ready,
        continuous_state_advanced,
        state_advanced_all_steps,
        q_conserved_all_steps,
        void_boundary_valid_all_steps,
        operator_authority_used_all_steps,
        legacy_threshold_gate_not_primary_all_steps,
        forced_probe_not_used,
        competition_step_committed,
        collapse_applied,
        regroup_applied,
        old_holder_identity_not_continued_after_collapse,
        trace_not_direct_holder,
        next_competition_opened,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(KernelStateMachine12Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_authority_1_1_close_ready=source_ready,
        kernel_state_schema_ready=state_schema_ready,
        kernel_step_input_ready=True,
        kernel_step_result_ready=step_result_ready,
        run_kernel_step_ready=run_step_ready,
        continuous_state_advanced=continuous_state_advanced,
        state_advanced_all_steps=state_advanced_all_steps,
        q_conserved_all_steps=q_conserved_all_steps,
        void_boundary_valid_all_steps=void_boundary_valid_all_steps,
        operator_authority_used_all_steps=operator_authority_used_all_steps,
        legacy_threshold_gate_not_primary_all_steps=legacy_threshold_gate_not_primary_all_steps,
        forced_probe_collapse_not_used_in_main_step=forced_probe_not_used,
        competition_step_committed=competition_step_committed,
        collapse_applied=collapse_applied,
        regroup_applied=regroup_applied,
        old_holder_identity_not_continued_after_collapse=old_holder_identity_not_continued_after_collapse,
        trace_not_direct_holder=trace_not_direct_holder,
        next_competition_opened=next_competition_opened,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        initial_carrier_count=initial_carrier_count,
        final_carrier_count=len(state.carriers),
        step_count=len(results),
        collapse_event_count=len(state.collapse_events),
        regroup_event_count=len(state.regroup_events),
        trace_state_count=len(state.trace_states),
        final_holder_key=state.holder_state.holder_key if state.holder_state else "",
        kernel_state_machine_1_2_ready=ready,
        close_mode="kernel_state_machine_first_step_contract",
    ))


def main() -> None:
    receipt = generate_kernel_state_machine_1_2_receipt()
    print("=== KERNEL STATE MACHINE 1.2 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
