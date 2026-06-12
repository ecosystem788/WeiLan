"""Receipt for RUNTIME-BIAS-NEXT-DECISION-INFLUENCE-8.0."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.runtime_bias_7_close import generate_runtime_bias_7_close_receipt
from weilan.receipts.runtime_bias_multi_cycle_dry_run_7_5 import build_runtime_bias_multi_cycle_dry_run_7_5_sample
from weilan.runtime.bias_next_decision_influence import (
    RUNTIME_BIAS_NEXT_DECISION_INFLUENCE_8_0_SOURCE_VERSION,
    RUNTIME_BIAS_NEXT_DECISION_INFLUENCE_8_0_VERSION,
    build_runtime_bias_baseline_next_decision_candidate,
    build_runtime_bias_influenced_next_decision_candidate,
    build_runtime_bias_next_decision_influence_guard,
    build_runtime_bias_next_decision_influence_view,
)
from weilan.runtime.bias_pressure_candidate import PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE


@dataclass(frozen=True)
class RuntimeBiasNextDecisionInfluence80Receipt:
    current_version: str
    source_version: str
    source_runtime_bias_7_close_ready: bool
    pressure_readable: bool
    pressure_kind: str
    pressure_strength: float
    pressure_cap: float
    anti_monopoly_guard_checked: bool
    monopoly_risk_detected: bool
    memory_bias_allowed_to_remain: bool
    influence_within_cap: bool
    baseline_next_decision_candidate_id: str
    influenced_next_decision_candidate_id: str
    baseline_candidate_score: float
    influenced_candidate_score: float
    next_decision_candidate_changed: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_bias_next_decision_influence_8_0_ready: bool
    close_mode: str


def build_runtime_bias_next_decision_influence_8_0_sample() -> Dict[str, object]:
    """Build the real 8.0 next-decision influence object bundle."""

    sample = build_runtime_bias_multi_cycle_dry_run_7_5_sample()
    anti_monopoly_view = sample["runtime_bias_anti_monopoly_view"]
    read_view = sample["runtime_bias_dry_cycle_read_view"]
    dry_run_view = sample["runtime_bias_multi_cycle_dry_run_view"]

    baseline_candidate = build_runtime_bias_baseline_next_decision_candidate(
        dry_run_view=dry_run_view,
    )
    influence_guard = build_runtime_bias_next_decision_influence_guard(
        dry_run_view=dry_run_view,
        read_view=read_view,
        anti_monopoly_view=anti_monopoly_view,
    )
    influenced_candidate = build_runtime_bias_influenced_next_decision_candidate(
        baseline_candidate=baseline_candidate,
        guard=influence_guard,
    )
    influence_view = build_runtime_bias_next_decision_influence_view(
        dry_run_view=dry_run_view,
        read_view=read_view,
        guard=influence_guard,
        baseline_candidate=baseline_candidate,
        influenced_candidate=influenced_candidate,
    )

    sample.update({
        "runtime_bias_baseline_next_decision_candidate": baseline_candidate,
        "runtime_bias_next_decision_influence_guard": influence_guard,
        "runtime_bias_influenced_next_decision_candidate": influenced_candidate,
        "runtime_bias_next_decision_influence_view": influence_view,
    })
    return sample


def generate_runtime_bias_next_decision_influence_8_0_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-BIAS-NEXT-DECISION-INFLUENCE-8.0 receipt."""

    source_7_close = generate_runtime_bias_7_close_receipt()
    sample = build_runtime_bias_next_decision_influence_8_0_sample()

    anti_monopoly_view = sample["runtime_bias_anti_monopoly_view"]
    read_view = sample["runtime_bias_dry_cycle_read_view"]
    dry_run_view = sample["runtime_bias_multi_cycle_dry_run_view"]
    baseline_candidate = sample["runtime_bias_baseline_next_decision_candidate"]
    influence_guard = sample["runtime_bias_next_decision_influence_guard"]
    influenced_candidate = sample["runtime_bias_influenced_next_decision_candidate"]
    influence_view = sample["runtime_bias_next_decision_influence_view"]

    source_runtime_bias_7_close_ready = bool(
        source_7_close["runtime_bias_7_close_ready"]
        and source_7_close["runtime_bias_8_entry_ready"]
        and source_7_close["pressure_candidate_readable_for_next_decision_context"]
        and source_7_close["controlled_next_decision_influence_still_closed"]
    )

    ready = all((
        source_runtime_bias_7_close_ready,
        influence_guard.pressure_readable,
        read_view.pressure_kind == PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE,
        influence_guard.anti_monopoly_guard_checked,
        anti_monopoly_view.anti_monopoly_guard_ready,
        anti_monopoly_view.memory_bias_allowed_to_remain,
        not anti_monopoly_view.monopoly_risk_detected,
        influence_guard.influence_within_cap,
        baseline_candidate.candidate_ready,
        influenced_candidate.candidate_ready,
        influence_view.influence_view_ready,
        influence_view.next_decision_candidate_changed,
        not influence_view.runtime_decision_finalized,
        not influence_view.runtime_execution_started,
        not influence_view.memory_write_performed,
        not influence_view.output_created,
        not influence_view.corpus_loaded,
        not influence_view.vector_connected,
        not influence_view.frontend_started,
    ))

    return asdict(RuntimeBiasNextDecisionInfluence80Receipt(
        current_version=RUNTIME_BIAS_NEXT_DECISION_INFLUENCE_8_0_VERSION,
        source_version=RUNTIME_BIAS_NEXT_DECISION_INFLUENCE_8_0_SOURCE_VERSION,
        source_runtime_bias_7_close_ready=source_runtime_bias_7_close_ready,
        pressure_readable=influence_guard.pressure_readable,
        pressure_kind=read_view.pressure_kind,
        pressure_strength=read_view.pressure_strength,
        pressure_cap=read_view.pressure_cap,
        anti_monopoly_guard_checked=influence_guard.anti_monopoly_guard_checked,
        monopoly_risk_detected=anti_monopoly_view.monopoly_risk_detected,
        memory_bias_allowed_to_remain=anti_monopoly_view.memory_bias_allowed_to_remain,
        influence_within_cap=influence_guard.influence_within_cap,
        baseline_next_decision_candidate_id=baseline_candidate.candidate_id,
        influenced_next_decision_candidate_id=influenced_candidate.candidate_id,
        baseline_candidate_score=baseline_candidate.final_score,
        influenced_candidate_score=influenced_candidate.final_score,
        next_decision_candidate_changed=influence_view.next_decision_candidate_changed,
        runtime_decision_finalized=influence_view.runtime_decision_finalized,
        runtime_execution_started=influence_view.runtime_execution_started,
        memory_write_performed=influence_view.memory_write_performed,
        output_created=influence_view.output_created,
        corpus_loaded=influence_view.corpus_loaded,
        vector_connected=influence_view.vector_connected,
        frontend_started=influence_view.frontend_started,
        runtime_bias_next_decision_influence_8_0_ready=ready,
        close_mode="guarded_memory_pressure_changes_next_decision_candidate_only",
    ))


def main() -> None:
    receipt = generate_runtime_bias_next_decision_influence_8_0_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS NEXT DECISION INFLUENCE 8.0 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_next_decision_influence_8_0_ready"]:
        print("RUNTIME-BIAS-NEXT-DECISION-INFLUENCE-8.0 PASSED")
    else:
        print("RUNTIME-BIAS-NEXT-DECISION-INFLUENCE-8.0 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
