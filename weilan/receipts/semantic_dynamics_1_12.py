"""SEMANTIC-DYNAMICS-1.12 receipt.

This receipt summarizes the semantic-dynamics cycle-control contract after the
first segment has proven yield, reactivation, single-cycle closure, and
multi-cycle dry-run behavior.
"""

from dataclasses import asdict, dataclass
from typing import Any, Dict

from weilan.receipts.semantic_dynamics import generate_semantic_dynamics_receipt
from weilan.receipts.semantic_dynamics_1_9 import generate_semantic_dynamics_1_9_receipt
from weilan.receipts.semantic_dynamics_1_10 import generate_semantic_dynamics_1_10_receipt
from weilan.receipts.semantic_dynamics_1_11 import generate_semantic_dynamics_1_11_receipt
from weilan.semantic_dynamics.cycle_control import (
    CURRENT_CYCLE_CONTROL_VERSION,
    build_semantic_cycle_control_summary,
)


CURRENT_VERSION = "SEMANTIC-DYNAMICS-1.12"


@dataclass
class SemanticDynamics112Receipt:
    """Receipt for semantic-dynamics cycle-control summary."""

    current_version: str
    cycle_control_version: str
    semantic_dynamics_1_8_yield_gate_ready: bool
    semantic_dynamics_1_9_reactivation_ready: bool
    semantic_dynamics_1_10_cycle_closure_ready: bool
    semantic_dynamics_1_11_multi_cycle_ready: bool
    cycle_control_summary_ready: bool
    yield_is_not_final_termination: bool
    yield_is_overlay_control_handoff: bool
    cycle_continue_is_local_signal: bool
    collapse_gate_controls_only_collapse: bool
    collapse_blocked_is_valid_cycle_state: bool
    perturbation_is_difference_reentry_only: bool
    transient_overlay_is_not_stable_memory: bool
    multi_cycle_is_dry_run_only: bool
    runtime_control_not_started: bool
    memory_write_control_not_started: bool
    output_control_not_started: bool
    semantic_dynamics_first_segment_ready_for_close: bool
    semantic_memory_not_mutated: bool
    runtime_not_started: bool
    corpus_not_loaded: bool
    output_not_created: bool


def _flag(receipt: Dict[str, Any], key: str, default: bool = True) -> bool:
    return bool(receipt.get(key, default))


def generate_semantic_dynamics_1_12_receipt() -> Dict[str, Any]:
    """Generate SEMANTIC-DYNAMICS-1.12 receipt data."""

    receipt_1_8 = generate_semantic_dynamics_receipt()
    receipt_1_9 = generate_semantic_dynamics_1_9_receipt()
    receipt_1_10 = generate_semantic_dynamics_1_10_receipt()
    receipt_1_11 = generate_semantic_dynamics_1_11_receipt()

    yield_gate_ready = (
        receipt_1_8["semantic_next_competition_readout_ready"]
        and receipt_1_8["semantic_dynamics_yield_allowed"]
        and not receipt_1_8["cycle_continue_required"]
    )
    reactivation_ready = (
        receipt_1_9["difference_injected"]
        and receipt_1_9["post_cycle_continue_required"]
        and not receipt_1_9["post_semantic_dynamics_yield_allowed"]
    )
    cycle_closure_ready = (
        receipt_1_10["transient_overlay_ready"]
        and receipt_1_10["closure_next_competition_readout_ready"]
        and (
            receipt_1_10["closure_q_conserved"]
            or receipt_1_10["closure_blocked_and_yielded"]
        )
    )
    multi_cycle_ready = (
        (
            receipt_1_11["all_cycles_completed"]
            and receipt_1_11["all_q_conserved"]
            and receipt_1_11["distribution_drift_score"] == 0.0
        )
        or receipt_1_11["blocked_yield_stop_ready"]
    ) and (
        receipt_1_11["unexpected_collapse_count"] == 0
    )

    summary = build_semantic_cycle_control_summary(
        yield_gate_ready=yield_gate_ready,
        perturbation_reactivation_ready=reactivation_ready,
        cycle_closure_ready=cycle_closure_ready,
        multi_cycle_dry_run_ready=multi_cycle_ready,
    )

    semantic_memory_not_mutated = all(
        _flag(receipt, "semantic_memory_not_mutated")
        for receipt in (receipt_1_8, receipt_1_9, receipt_1_10, receipt_1_11)
    )
    runtime_not_started = all(
        _flag(receipt, "runtime_not_started")
        for receipt in (receipt_1_8, receipt_1_9, receipt_1_10, receipt_1_11)
    )
    corpus_not_loaded = all(
        _flag(receipt, "corpus_not_loaded")
        for receipt in (receipt_1_8, receipt_1_9, receipt_1_10, receipt_1_11)
    )
    output_not_created = all(
        _flag(receipt, "output_not_created")
        for receipt in (receipt_1_8, receipt_1_9, receipt_1_10, receipt_1_11)
    )

    receipt = SemanticDynamics112Receipt(
        current_version=CURRENT_VERSION,
        cycle_control_version=CURRENT_CYCLE_CONTROL_VERSION,
        semantic_dynamics_1_8_yield_gate_ready=yield_gate_ready,
        semantic_dynamics_1_9_reactivation_ready=reactivation_ready,
        semantic_dynamics_1_10_cycle_closure_ready=cycle_closure_ready,
        semantic_dynamics_1_11_multi_cycle_ready=multi_cycle_ready,
        cycle_control_summary_ready=True,
        yield_is_not_final_termination=summary.yield_is_not_final_termination,
        yield_is_overlay_control_handoff=summary.yield_is_overlay_control_handoff,
        cycle_continue_is_local_signal=summary.cycle_continue_is_local_signal,
        collapse_gate_controls_only_collapse=summary.collapse_gate_controls_only_collapse,
        collapse_blocked_is_valid_cycle_state=summary.collapse_blocked_is_valid_cycle_state,
        perturbation_is_difference_reentry_only=summary.perturbation_is_difference_reentry_only,
        transient_overlay_is_not_stable_memory=summary.transient_overlay_is_not_stable_memory,
        multi_cycle_is_dry_run_only=summary.multi_cycle_is_dry_run_only,
        runtime_control_not_started=summary.runtime_control_not_started,
        memory_write_control_not_started=summary.memory_write_control_not_started,
        output_control_not_started=summary.output_control_not_started,
        semantic_dynamics_first_segment_ready_for_close=summary.semantic_dynamics_first_segment_ready_for_close,
        semantic_memory_not_mutated=semantic_memory_not_mutated,
        runtime_not_started=runtime_not_started,
        corpus_not_loaded=corpus_not_loaded,
        output_not_created=output_not_created,
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_semantic_dynamics_1_12_receipt()
    print("=== SEMANTIC DYNAMICS 1.12 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
