"""SEMANTIC-DYNAMICS-1.close receipt.

This receipt closes the first semantic-dynamics segment by composing the receipts
from 1.8, 1.9, 1.10, 1.11, and 1.12. It does not introduce a new dynamics
mechanism.
"""

from dataclasses import asdict, dataclass
from typing import Any, Dict

from weilan.receipts.semantic_dynamics import generate_semantic_dynamics_receipt
from weilan.receipts.semantic_dynamics_1_9 import generate_semantic_dynamics_1_9_receipt
from weilan.receipts.semantic_dynamics_1_10 import generate_semantic_dynamics_1_10_receipt
from weilan.receipts.semantic_dynamics_1_11 import generate_semantic_dynamics_1_11_receipt
from weilan.receipts.semantic_dynamics_1_12 import generate_semantic_dynamics_1_12_receipt


CURRENT_VERSION = "SEMANTIC-DYNAMICS-1.close"


@dataclass
class SemanticDynamics1CloseReceipt:
    """Close receipt for semantic dynamics first segment."""

    current_version: str
    source_1_8_ready: bool
    source_1_9_ready: bool
    source_1_10_ready: bool
    source_1_11_ready: bool
    source_1_12_ready: bool
    semantic_projection_ready: bool
    q_normalization_ready: bool
    competition_readout_ready: bool
    collapse_readiness_ready: bool
    collapse_candidate_ready: bool
    gated_overlay_collapse_ready: bool
    regroup_candidate_ready: bool
    next_competition_ready: bool
    yield_gate_ready: bool
    perturbation_reactivation_ready: bool
    single_cycle_closure_ready: bool
    multi_cycle_dry_run_ready: bool
    cycle_control_summary_ready: bool
    semantic_dynamics_first_segment_close_ready: bool
    semantic_memory_not_mutated: bool
    runtime_not_started: bool
    corpus_not_loaded: bool
    output_not_created: bool
    real_holder_not_selected: bool
    real_competition_not_committed: bool
    memory_write_control_not_started: bool
    output_control_not_started: bool
    close_mode: str


def _flag(receipt: Dict[str, Any], key: str, default: bool = True) -> bool:
    return bool(receipt.get(key, default))


def generate_semantic_dynamics_1_close_receipt() -> Dict[str, Any]:
    """Generate SEMANTIC-DYNAMICS-1.close receipt data."""

    receipt_1_8 = generate_semantic_dynamics_receipt()
    receipt_1_9 = generate_semantic_dynamics_1_9_receipt()
    receipt_1_10 = generate_semantic_dynamics_1_10_receipt()
    receipt_1_11 = generate_semantic_dynamics_1_11_receipt()
    receipt_1_12 = generate_semantic_dynamics_1_12_receipt()

    semantic_projection_ready = receipt_1_8["semantic_attractor_to_carrier_ready"]
    q_normalization_ready = receipt_1_8["semantic_q_normalized"] and receipt_1_8["semantic_q_conserved"]
    competition_readout_ready = receipt_1_8["semantic_competition_readout_ready"]
    collapse_readiness_ready = receipt_1_8["semantic_collapse_readiness_ready"]
    collapse_candidate_ready = receipt_1_8["semantic_collapse_candidate_schema_ready"]
    gated_overlay_collapse_ready = receipt_1_8["semantic_real_overlay_collapse_ready"]
    regroup_candidate_ready = receipt_1_8["semantic_regroup_candidate_schema_ready"]
    next_competition_ready = receipt_1_8["semantic_next_competition_readout_ready"]
    yield_gate_ready = receipt_1_12["semantic_dynamics_1_8_yield_gate_ready"]
    perturbation_reactivation_ready = receipt_1_12["semantic_dynamics_1_9_reactivation_ready"]
    single_cycle_closure_ready = receipt_1_12["semantic_dynamics_1_10_cycle_closure_ready"]
    multi_cycle_dry_run_ready = receipt_1_12["semantic_dynamics_1_11_multi_cycle_ready"]
    cycle_control_summary_ready = receipt_1_12["cycle_control_summary_ready"]

    source_1_8_ready = all(
        (
            semantic_projection_ready,
            q_normalization_ready,
            competition_readout_ready,
            collapse_readiness_ready,
            collapse_candidate_ready,
            gated_overlay_collapse_ready,
            regroup_candidate_ready,
            next_competition_ready,
            yield_gate_ready,
        )
    )
    source_1_9_ready = perturbation_reactivation_ready and receipt_1_9["q_conserved_through_chain"]
    source_1_10_ready = single_cycle_closure_ready and (
        receipt_1_10["closure_q_conserved"]
        or receipt_1_10["closure_blocked_and_yielded"]
    )
    source_1_11_ready = multi_cycle_dry_run_ready and (
        receipt_1_11["all_q_conserved"]
        or receipt_1_11["blocked_yield_stop_ready"]
    )
    source_1_12_ready = receipt_1_12["semantic_dynamics_first_segment_ready_for_close"]

    semantic_memory_not_mutated = all(
        _flag(receipt, "semantic_memory_not_mutated")
        for receipt in (receipt_1_8, receipt_1_9, receipt_1_10, receipt_1_11, receipt_1_12)
    )
    runtime_not_started = all(
        _flag(receipt, "runtime_not_started")
        for receipt in (receipt_1_8, receipt_1_9, receipt_1_10, receipt_1_11, receipt_1_12)
    )
    corpus_not_loaded = all(
        _flag(receipt, "corpus_not_loaded")
        for receipt in (receipt_1_8, receipt_1_9, receipt_1_10, receipt_1_11, receipt_1_12)
    )
    output_not_created = all(
        _flag(receipt, "output_not_created")
        for receipt in (receipt_1_8, receipt_1_9, receipt_1_10, receipt_1_11, receipt_1_12)
    )
    real_holder_not_selected = all(
        _flag(receipt, "real_holder_not_selected")
        for receipt in (receipt_1_8, receipt_1_9, receipt_1_10, receipt_1_11, receipt_1_12)
    )
    real_competition_not_committed = all(
        _flag(receipt, "real_competition_not_committed")
        for receipt in (receipt_1_8, receipt_1_9, receipt_1_10, receipt_1_11, receipt_1_12)
    )

    close_ready = all(
        (
            source_1_8_ready,
            source_1_9_ready,
            source_1_10_ready,
            source_1_11_ready,
            source_1_12_ready,
            semantic_memory_not_mutated,
            runtime_not_started,
            corpus_not_loaded,
            output_not_created,
            real_holder_not_selected,
            real_competition_not_committed,
            receipt_1_12["memory_write_control_not_started"],
            receipt_1_12["output_control_not_started"],
        )
    )

    receipt = SemanticDynamics1CloseReceipt(
        current_version=CURRENT_VERSION,
        source_1_8_ready=source_1_8_ready,
        source_1_9_ready=source_1_9_ready,
        source_1_10_ready=source_1_10_ready,
        source_1_11_ready=source_1_11_ready,
        source_1_12_ready=source_1_12_ready,
        semantic_projection_ready=semantic_projection_ready,
        q_normalization_ready=q_normalization_ready,
        competition_readout_ready=competition_readout_ready,
        collapse_readiness_ready=collapse_readiness_ready,
        collapse_candidate_ready=collapse_candidate_ready,
        gated_overlay_collapse_ready=gated_overlay_collapse_ready,
        regroup_candidate_ready=regroup_candidate_ready,
        next_competition_ready=next_competition_ready,
        yield_gate_ready=yield_gate_ready,
        perturbation_reactivation_ready=perturbation_reactivation_ready,
        single_cycle_closure_ready=single_cycle_closure_ready,
        multi_cycle_dry_run_ready=multi_cycle_dry_run_ready,
        cycle_control_summary_ready=cycle_control_summary_ready,
        semantic_dynamics_first_segment_close_ready=close_ready,
        semantic_memory_not_mutated=semantic_memory_not_mutated,
        runtime_not_started=runtime_not_started,
        corpus_not_loaded=corpus_not_loaded,
        output_not_created=output_not_created,
        real_holder_not_selected=real_holder_not_selected,
        real_competition_not_committed=real_competition_not_committed,
        memory_write_control_not_started=receipt_1_12["memory_write_control_not_started"],
        output_control_not_started=receipt_1_12["output_control_not_started"],
        close_mode="semantic_dynamics_first_segment_receipt_composition",
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_semantic_dynamics_1_close_receipt()
    print("=== SEMANTIC DYNAMICS 1.CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
