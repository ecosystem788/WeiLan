"""Close receipt for Runtime Bias 7.x."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.runtime_bias_multi_cycle_dry_run_7_5 import build_runtime_bias_multi_cycle_dry_run_7_5_sample
from weilan.runtime.bias_handoff_continuity import RUNTIME_BIAS_HANDOFF_CONTINUITY_7_0_VERSION
from weilan.runtime.bias_selector_adoption import RUNTIME_BIAS_SELECTOR_WEAK_ADOPTION_7_1_VERSION
from weilan.runtime.bias_adoption_trace import RUNTIME_BIAS_ADOPTION_TRACE_7_2_VERSION
from weilan.runtime.bias_anti_monopoly import RUNTIME_BIAS_ANTI_MONOPOLY_GUARD_7_3_VERSION
from weilan.runtime.bias_pressure_candidate import RUNTIME_BIAS_PRESSURE_CANDIDATE_7_4_VERSION
from weilan.runtime.bias_multi_cycle_dry_run import RUNTIME_BIAS_MULTI_CYCLE_DRY_RUN_7_5_VERSION

RUNTIME_BIAS_7_CLOSE_VERSION = "RUNTIME-BIAS-7.close"
RUNTIME_BIAS_7_CLOSE_SOURCE_VERSION = RUNTIME_BIAS_MULTI_CYCLE_DRY_RUN_7_5_VERSION


@dataclass(frozen=True)
class RuntimeBias7CloseReceipt:
    current_version: str
    source_version: str
    source_7_0_version: str
    source_7_1_version: str
    source_7_2_version: str
    source_7_3_version: str
    source_7_4_version: str
    source_7_5_version: str
    real_handoff_continuity_ready: bool
    selector_weak_adoption_ready: bool
    adoption_influence_trace_ready: bool
    anti_monopoly_guard_ready: bool
    pressure_candidate_ready: bool
    multi_cycle_dry_run_ready: bool
    runtime_bias_7_chain_complete: bool
    pressure_candidate_readable_for_next_decision_context: bool
    runtime_bias_8_entry_ready: bool
    controlled_next_decision_influence_still_closed: bool
    next_decision_influence_allowed: bool
    next_decision_changed: bool
    real_cycle_started: bool
    runtime_decision_changed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    close_mode: str
    runtime_bias_7_close_ready: bool


def generate_runtime_bias_7_close_receipt() -> Dict[str, object]:
    """Generate Runtime Bias 7.x close receipt."""

    sample = build_runtime_bias_multi_cycle_dry_run_7_5_sample()

    continuity_guard = sample["runtime_bias_handoff_continuity_guard"]
    continuity_view = sample["runtime_bias_handoff_continuity_view"]
    weak_adoption = sample["runtime_bias_selector_weak_adoption"]
    adoption_view = sample["runtime_bias_selector_adoption_view"]
    adoption_trace = sample["runtime_bias_adoption_trace"]
    trace_view = sample["runtime_bias_adoption_trace_view"]
    anti_monopoly_guard = sample["runtime_bias_anti_monopoly_guard"]
    anti_monopoly_view = sample["runtime_bias_anti_monopoly_view"]
    pressure_candidate = sample["runtime_bias_pressure_candidate"]
    pressure_view = sample["runtime_bias_pressure_candidate_view"]
    dry_run_view = sample["runtime_bias_multi_cycle_dry_run_view"]

    real_handoff_continuity_ready = bool(
        continuity_guard.guard_passed
        and continuity_view.continuity_ready
        and continuity_guard.real_handoff_envelope_loaded
        and not continuity_guard.minimal_sample_used
    )
    selector_weak_adoption_ready = bool(
        adoption_view.adoption_view_ready
        and weak_adoption.selector_adopted_ranking
        and weak_adoption.adoption_scope == "selector_candidate_order_only"
        and not adoption_view.runtime_decision_changed
    )
    adoption_influence_trace_ready = bool(
        adoption_trace.trace_ready
        and trace_view.trace_view_ready
        and trace_view.anti_monopoly_trace_input_ready
    )
    anti_monopoly_guard_ready = bool(
        anti_monopoly_guard.guard_passed
        and anti_monopoly_view.anti_monopoly_guard_ready
        and not anti_monopoly_guard.monopoly_risk_detected
        and anti_monopoly_guard.memory_bias_allowed_to_remain
    )
    pressure_candidate_ready = bool(
        pressure_candidate.candidate_ready
        and pressure_view.pressure_candidate_view_ready
        and pressure_view.pressure_within_cap
        and not pressure_view.next_decision_influence_allowed
    )
    multi_cycle_dry_run_ready = bool(
        dry_run_view.dry_run_view_ready
        and dry_run_view.pressure_candidate_carried
        and dry_run_view.cycle_1_pressure_readable
        and dry_run_view.cycle_0_to_cycle_1_pressure_preserved
    )

    runtime_bias_7_chain_complete = all((
        real_handoff_continuity_ready,
        selector_weak_adoption_ready,
        adoption_influence_trace_ready,
        anti_monopoly_guard_ready,
        pressure_candidate_ready,
        multi_cycle_dry_run_ready,
    ))
    pressure_candidate_readable_for_next_decision_context = bool(
        runtime_bias_7_chain_complete
        and dry_run_view.cycle_1_pressure_readable
        and pressure_view.pressure_candidate_ready
    )
    controlled_next_decision_influence_still_closed = bool(
        not dry_run_view.next_decision_influence_allowed
        and not dry_run_view.next_decision_changed
    )
    runtime_bias_8_entry_ready = bool(
        runtime_bias_7_chain_complete
        and pressure_candidate_readable_for_next_decision_context
        and controlled_next_decision_influence_still_closed
    )

    close_ready = all((
        runtime_bias_7_chain_complete,
        pressure_candidate_readable_for_next_decision_context,
        runtime_bias_8_entry_ready,
        controlled_next_decision_influence_still_closed,
        not dry_run_view.real_cycle_started,
        not dry_run_view.runtime_decision_changed,
        not dry_run_view.runtime_execution_started,
        not dry_run_view.memory_write_performed,
        not dry_run_view.output_created,
        not dry_run_view.corpus_loaded,
        not dry_run_view.vector_connected,
        not dry_run_view.frontend_started,
    ))

    return asdict(RuntimeBias7CloseReceipt(
        current_version=RUNTIME_BIAS_7_CLOSE_VERSION,
        source_version=RUNTIME_BIAS_7_CLOSE_SOURCE_VERSION,
        source_7_0_version=RUNTIME_BIAS_HANDOFF_CONTINUITY_7_0_VERSION,
        source_7_1_version=RUNTIME_BIAS_SELECTOR_WEAK_ADOPTION_7_1_VERSION,
        source_7_2_version=RUNTIME_BIAS_ADOPTION_TRACE_7_2_VERSION,
        source_7_3_version=RUNTIME_BIAS_ANTI_MONOPOLY_GUARD_7_3_VERSION,
        source_7_4_version=RUNTIME_BIAS_PRESSURE_CANDIDATE_7_4_VERSION,
        source_7_5_version=RUNTIME_BIAS_MULTI_CYCLE_DRY_RUN_7_5_VERSION,
        real_handoff_continuity_ready=real_handoff_continuity_ready,
        selector_weak_adoption_ready=selector_weak_adoption_ready,
        adoption_influence_trace_ready=adoption_influence_trace_ready,
        anti_monopoly_guard_ready=anti_monopoly_guard_ready,
        pressure_candidate_ready=pressure_candidate_ready,
        multi_cycle_dry_run_ready=multi_cycle_dry_run_ready,
        runtime_bias_7_chain_complete=runtime_bias_7_chain_complete,
        pressure_candidate_readable_for_next_decision_context=pressure_candidate_readable_for_next_decision_context,
        runtime_bias_8_entry_ready=runtime_bias_8_entry_ready,
        controlled_next_decision_influence_still_closed=controlled_next_decision_influence_still_closed,
        next_decision_influence_allowed=dry_run_view.next_decision_influence_allowed,
        next_decision_changed=dry_run_view.next_decision_changed,
        real_cycle_started=dry_run_view.real_cycle_started,
        runtime_decision_changed=dry_run_view.runtime_decision_changed,
        runtime_execution_started=dry_run_view.runtime_execution_started,
        memory_write_performed=dry_run_view.memory_write_performed,
        output_created=dry_run_view.output_created,
        corpus_loaded=dry_run_view.corpus_loaded,
        vector_connected=dry_run_view.vector_connected,
        frontend_started=dry_run_view.frontend_started,
        close_mode="runtime_bias_7_close_next_decision_influence_still_closed",
        runtime_bias_7_close_ready=close_ready,
    ))


def main() -> None:
    receipt = generate_runtime_bias_7_close_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS 7 CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_7_close_ready"]:
        print("RUNTIME-BIAS-7.close PASSED")
    else:
        print("RUNTIME-BIAS-7.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
