"""Receipt for SEMANTIC-PRESSURE-DECISION-MERGE-CLOSE-20."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_pressure_decision_merge_boundary_20_0 import (
    generate_semantic_pressure_decision_merge_boundary_20_0_receipt,
)
from weilan.receipts.semantic_pressure_decision_baseline_20_1 import (
    generate_semantic_pressure_decision_baseline_20_1_receipt,
)
from weilan.receipts.semantic_pressure_decision_adjustment_20_2 import (
    generate_semantic_pressure_decision_adjustment_20_2_receipt,
)
from weilan.receipts.semantic_pressure_decision_merge_diff_20_3 import (
    build_semantic_pressure_decision_merge_diff_20_3_sample,
    generate_semantic_pressure_decision_merge_diff_20_3_receipt,
)


VERSION = "SEMANTIC-PRESSURE-DECISION-MERGE-CLOSE-20"
SOURCE_VERSION = "SEMANTIC-PRESSURE-DECISION-MERGE-DIFF-GUARD-20.3"


@dataclass(frozen=True)
class SemanticPressureDecisionMergeClose20Receipt:
    version: str
    source_version: str

    boundary_20_0_ready: bool
    baseline_20_1_ready: bool
    adjustment_20_2_ready: bool
    merge_diff_20_3_ready: bool

    source_chain_ready: bool
    lineage_chain_matched: bool
    wir_chain_verified: bool

    baseline_pressure_unconsumed_before_adjustment: bool
    pressure_consumed_in_adjustment: bool
    semantic_pressure_applied_in_adjustment: bool
    pressure_adjusted_candidate_created: bool

    baseline_score: float
    adjusted_score: float
    score_delta: float
    pressure_delta: float
    pressure_delta_cap: float
    pressure_delta_within_cap: bool
    score_delta_matches_pressure_delta: bool

    pressure_influence_ratio: float
    anti_monopoly_threshold: float
    anti_monopoly_guard_passed: bool

    merge_diff_created: bool
    pressure_delta_audited: bool
    pressure_cap_guard_passed: bool
    merge_admissibility_checked: bool

    decision_merge_candidate_created: bool
    decision_merge_started: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    output_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool

    close_ready: bool


def build_semantic_pressure_decision_merge_close_20_sample() -> Dict[str, object]:
    """Build 20.close sample from 20.3 merge diff artifacts and upstream chain."""

    # Step 1: Call 20.3 sample builder
    sample_20_3 = build_semantic_pressure_decision_merge_diff_20_3_sample()

    # Step 2: Extract required artifacts from 20.3 sample
    source_20_2_sample = sample_20_3["source_20_2_sample"]
    decision_merge_diff_guard = sample_20_3["decision_merge_diff_guard"]
    decision_merge_diff_record = sample_20_3["decision_merge_diff_record"]
    decision_merge_diff_wir_projection = sample_20_3["decision_merge_diff_wir_projection"]
    decision_merge_diff_view = sample_20_3["decision_merge_diff_view"]

    # Step 3: Extract required artifacts from 20.2 sample
    source_20_1_sample = source_20_2_sample["source_20_1_sample"]
    decision_adjustment_guard = source_20_2_sample["decision_adjustment_guard"]
    pressure_adjusted_decision_candidate = source_20_2_sample["pressure_adjusted_decision_candidate"]
    decision_adjustment_wir_projection = source_20_2_sample["decision_adjustment_wir_projection"]
    decision_adjustment_view = source_20_2_sample["decision_adjustment_view"]

    # Step 4: Extract required artifacts from 20.1 sample
    source_20_0_sample = source_20_1_sample["source_20_0_sample"]
    decision_baseline_guard = source_20_1_sample["decision_baseline_guard"]
    decision_baseline_candidate = source_20_1_sample["decision_baseline_candidate"]
    decision_baseline_wir_projection = source_20_1_sample["decision_baseline_wir_projection"]
    decision_baseline_view = source_20_1_sample["decision_baseline_view"]

    # Step 5: Extract required artifacts from 20.0 sample
    decision_merge_boundary_guard = source_20_0_sample["decision_merge_boundary_guard"]
    decision_merge_boundary_contract = source_20_0_sample["decision_merge_boundary_contract"]
    decision_merge_boundary_wir_projection = source_20_0_sample["decision_merge_boundary_wir_projection"]
    decision_merge_boundary_view = source_20_0_sample["decision_merge_boundary_view"]

    return {
        "source_20_3_sample": sample_20_3,
        "source_20_2_sample": source_20_2_sample,
        "source_20_1_sample": source_20_1_sample,
        "source_20_0_sample": source_20_0_sample,
        "decision_merge_diff_guard": decision_merge_diff_guard,
        "decision_merge_diff_record": decision_merge_diff_record,
        "decision_merge_diff_wir_projection": decision_merge_diff_wir_projection,
        "decision_merge_diff_view": decision_merge_diff_view,
        "decision_adjustment_guard": decision_adjustment_guard,
        "pressure_adjusted_decision_candidate": pressure_adjusted_decision_candidate,
        "decision_adjustment_wir_projection": decision_adjustment_wir_projection,
        "decision_adjustment_view": decision_adjustment_view,
        "decision_baseline_guard": decision_baseline_guard,
        "decision_baseline_candidate": decision_baseline_candidate,
        "decision_baseline_wir_projection": decision_baseline_wir_projection,
        "decision_baseline_view": decision_baseline_view,
        "decision_merge_boundary_guard": decision_merge_boundary_guard,
        "decision_merge_boundary_contract": decision_merge_boundary_contract,
        "decision_merge_boundary_wir_projection": decision_merge_boundary_wir_projection,
        "decision_merge_boundary_view": decision_merge_boundary_view,
    }


def generate_semantic_pressure_decision_merge_close_20_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-PRESSURE-DECISION-MERGE-CLOSE-20 receipt."""

    # Step 1: Generate all stage receipts
    receipt_20_0 = generate_semantic_pressure_decision_merge_boundary_20_0_receipt()
    receipt_20_1 = generate_semantic_pressure_decision_baseline_20_1_receipt()
    receipt_20_2 = generate_semantic_pressure_decision_adjustment_20_2_receipt()
    receipt_20_3 = generate_semantic_pressure_decision_merge_diff_20_3_receipt()

    # Step 2: Build close sample to get real objects
    sample = build_semantic_pressure_decision_merge_close_20_sample()

    # Extract all artifacts from sample
    decision_merge_boundary_guard = sample["decision_merge_boundary_guard"]
    decision_merge_boundary_contract = sample["decision_merge_boundary_contract"]
    decision_merge_boundary_wir_projection = sample["decision_merge_boundary_wir_projection"]
    decision_merge_boundary_view = sample["decision_merge_boundary_view"]

    decision_baseline_guard = sample["decision_baseline_guard"]
    decision_baseline_candidate = sample["decision_baseline_candidate"]
    decision_baseline_wir_projection = sample["decision_baseline_wir_projection"]
    decision_baseline_view = sample["decision_baseline_view"]

    decision_adjustment_guard = sample["decision_adjustment_guard"]
    pressure_adjusted_decision_candidate = sample["pressure_adjusted_decision_candidate"]
    decision_adjustment_wir_projection = sample["decision_adjustment_wir_projection"]
    decision_adjustment_view = sample["decision_adjustment_view"]

    decision_merge_diff_guard = sample["decision_merge_diff_guard"]
    decision_merge_diff_record = sample["decision_merge_diff_record"]
    decision_merge_diff_wir_projection = sample["decision_merge_diff_wir_projection"]
    decision_merge_diff_view = sample["decision_merge_diff_view"]

    # Step 3: Ready conditions
    boundary_20_0_ready = all((
        receipt_20_0["receipt_ready"],
        decision_merge_boundary_view.decision_merge_boundary_20_0_ready,
        decision_merge_boundary_contract.contract_ready,
        decision_merge_boundary_wir_projection.wir_projection_verified,
    ))

    baseline_20_1_ready = all((
        receipt_20_1["receipt_ready"],
        decision_baseline_view.decision_baseline_20_1_ready,
        decision_baseline_candidate.candidate_ready,
        decision_baseline_wir_projection.wir_projection_verified,
    ))

    adjustment_20_2_ready = all((
        receipt_20_2["receipt_ready"],
        decision_adjustment_view.decision_adjustment_20_2_ready,
        pressure_adjusted_decision_candidate.candidate_ready,
        decision_adjustment_wir_projection.wir_projection_verified,
    ))

    merge_diff_20_3_ready = all((
        receipt_20_3["receipt_ready"],
        decision_merge_diff_view.decision_merge_diff_20_3_ready,
        decision_merge_diff_record.record_ready,
        decision_merge_diff_wir_projection.wir_projection_verified,
    ))

    source_chain_ready = all((
        boundary_20_0_ready,
        baseline_20_1_ready,
        adjustment_20_2_ready,
        merge_diff_20_3_ready,
    ))

    # Step 4: Lineage chain matching
    lineage_chain_matched = all((
        decision_baseline_candidate.source_boundary_contract_id == decision_merge_boundary_contract.boundary_id,
        pressure_adjusted_decision_candidate.source_baseline_candidate_id == decision_baseline_candidate.baseline_candidate_id,
        decision_merge_diff_record.source_baseline_candidate_id == decision_baseline_candidate.baseline_candidate_id,
        decision_merge_diff_record.source_adjusted_candidate_id == pressure_adjusted_decision_candidate.pressure_adjusted_candidate_id,
        decision_baseline_candidate.source_influence_candidate_ref == pressure_adjusted_decision_candidate.source_influence_candidate_id,
        pressure_adjusted_decision_candidate.source_influence_candidate_id == decision_merge_boundary_contract.source_influence_candidate_id,
        decision_merge_diff_record.source_influence_candidate_id == decision_merge_boundary_contract.source_influence_candidate_id,
    ))

    # Step 5: WIR chain verification
    wir_chain_verified = all((
        decision_merge_boundary_wir_projection.wir_projection_verified,
        decision_baseline_wir_projection.wir_projection_verified,
        decision_adjustment_wir_projection.wir_projection_verified,
        decision_merge_diff_wir_projection.wir_projection_verified,
    ))

    # Step 6: Baseline pressure state (unconsumed before adjustment)
    baseline_pressure_unconsumed_before_adjustment = all((
        not decision_baseline_candidate.pressure_value_consumed,
        not decision_baseline_candidate.semantic_pressure_applied,
        not decision_baseline_candidate.pressure_adjusted_candidate_created,
        not decision_baseline_guard.pressure_value_consumed,
        not decision_baseline_guard.semantic_pressure_applied,
        not decision_baseline_guard.pressure_adjusted_candidate_created,
    ))

    # Step 7: Adjustment pressure state
    pressure_consumed_in_adjustment = all((
        pressure_adjusted_decision_candidate.pressure_value_consumed,
        decision_adjustment_guard.pressure_value_consumed,
    ))

    semantic_pressure_applied_in_adjustment = all((
        pressure_adjusted_decision_candidate.semantic_pressure_applied,
        decision_adjustment_guard.semantic_pressure_applied,
    ))

    pressure_adjusted_candidate_created = all((
        pressure_adjusted_decision_candidate.pressure_adjusted_candidate_created,
        decision_adjustment_guard.pressure_adjusted_candidate_created,
    ))

    # Step 8: Diff / cap / anti-monopoly state
    baseline_score = decision_merge_diff_record.baseline_score
    adjusted_score = decision_merge_diff_record.adjusted_score
    score_delta = decision_merge_diff_record.score_delta
    pressure_delta = decision_merge_diff_record.pressure_delta
    pressure_delta_cap = decision_merge_diff_record.pressure_delta_cap

    pressure_delta_within_cap = all((
        decision_merge_diff_guard.pressure_delta_within_cap,
        decision_merge_diff_record.pressure_delta_within_cap,
    ))

    score_delta_matches_pressure_delta = all((
        decision_merge_diff_guard.score_delta_matches_pressure_delta,
        decision_merge_diff_record.score_delta_matches_pressure_delta,
    ))

    anti_monopoly_guard_passed = all((
        decision_merge_diff_guard.anti_monopoly_guard_passed,
        decision_merge_diff_record.anti_monopoly_guard_passed,
    ))

    merge_diff_created = all((
        decision_merge_diff_guard.merge_diff_created,
        decision_merge_diff_record.merge_diff_created,
    ))

    pressure_delta_audited = all((
        decision_merge_diff_guard.pressure_delta_audited,
        decision_merge_diff_record.pressure_delta_audited,
    ))

    pressure_cap_guard_passed = all((
        decision_merge_diff_guard.pressure_cap_guard_passed,
        decision_merge_diff_record.pressure_cap_guard_passed,
    ))

    merge_admissibility_checked = all((
        decision_merge_diff_guard.merge_admissibility_checked,
        decision_merge_diff_record.merge_admissibility_checked,
    ))

    pressure_influence_ratio = decision_merge_diff_record.pressure_influence_ratio
    anti_monopoly_threshold = decision_merge_diff_record.anti_monopoly_threshold

    # Step 9: Forbidden fields - read from real objects
    decision_merge_candidate_created = any((
        decision_merge_diff_guard.decision_merge_candidate_created,
        decision_merge_diff_record.decision_merge_candidate_created,
        pressure_adjusted_decision_candidate.decision_merge_candidate_created,
        decision_adjustment_guard.decision_merge_candidate_created,
    ))

    decision_merge_started = any((
        decision_merge_diff_guard.decision_merge_started,
        decision_merge_diff_record.decision_merge_started,
        pressure_adjusted_decision_candidate.decision_merge_started,
        decision_adjustment_guard.decision_merge_started,
        decision_merge_boundary_contract.decision_merge_started,
    ))

    runtime_decision_finalized = any((
        decision_merge_diff_guard.runtime_decision_finalized,
        decision_merge_diff_record.runtime_decision_finalized,
        pressure_adjusted_decision_candidate.runtime_decision_finalized,
        decision_adjustment_guard.runtime_decision_finalized,
    ))

    runtime_execution_started = any((
        decision_merge_diff_guard.runtime_execution_started,
        decision_merge_diff_record.runtime_execution_started,
        pressure_adjusted_decision_candidate.runtime_execution_started,
        decision_adjustment_guard.runtime_execution_started,
    ))

    output_created = any((
        decision_merge_diff_guard.output_created,
        decision_merge_diff_record.output_created,
        pressure_adjusted_decision_candidate.output_created,
        decision_adjustment_guard.output_created,
    ))

    semantic_binding_created = any((
        decision_merge_diff_guard.semantic_binding_created,
        decision_merge_diff_record.semantic_binding_created,
        pressure_adjusted_decision_candidate.semantic_binding_created,
        decision_adjustment_guard.semantic_binding_created,
    ))

    semantic_attractor_created = any((
        decision_merge_diff_guard.semantic_attractor_created,
        decision_merge_diff_record.semantic_attractor_created,
        pressure_adjusted_decision_candidate.semantic_attractor_created,
        decision_adjustment_guard.semantic_attractor_created,
    ))

    stable_semantic_memory_write_performed = any((
        decision_merge_diff_guard.stable_semantic_memory_write_performed,
        decision_merge_diff_record.stable_semantic_memory_write_performed,
        pressure_adjusted_decision_candidate.stable_semantic_memory_write_performed,
        decision_adjustment_guard.stable_semantic_memory_write_performed,
    ))

    corpus_loaded = any((
        decision_merge_diff_guard.corpus_loaded,
        decision_merge_diff_record.corpus_loaded,
        pressure_adjusted_decision_candidate.corpus_loaded,
        decision_adjustment_guard.corpus_loaded,
    ))

    vector_connected = any((
        decision_merge_diff_guard.vector_connected,
        decision_merge_diff_record.vector_connected,
        pressure_adjusted_decision_candidate.vector_connected,
        decision_adjustment_guard.vector_connected,
    ))

    self_modification_performed = any((
        decision_merge_diff_guard.self_modification_performed,
        decision_merge_diff_record.self_modification_performed,
        pressure_adjusted_decision_candidate.self_modification_performed,
        decision_adjustment_guard.self_modification_performed,
    ))

    forbidden_fields = dict(
        decision_merge_candidate_created=decision_merge_candidate_created,
        decision_merge_started=decision_merge_started,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        semantic_binding_created=semantic_binding_created,
        semantic_attractor_created=semantic_attractor_created,
        stable_semantic_memory_write_performed=stable_semantic_memory_write_performed,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        self_modification_performed=self_modification_performed,
    )

    all_forbidden_false = all(not value for value in forbidden_fields.values())

    # Final readiness check
    close_ready = all((
        source_chain_ready,
        lineage_chain_matched,
        wir_chain_verified,
        baseline_pressure_unconsumed_before_adjustment,
        pressure_consumed_in_adjustment,
        semantic_pressure_applied_in_adjustment,
        pressure_adjusted_candidate_created,
        pressure_delta_within_cap,
        score_delta_matches_pressure_delta,
        anti_monopoly_guard_passed,
        merge_diff_created,
        pressure_delta_audited,
        pressure_cap_guard_passed,
        merge_admissibility_checked,
        all_forbidden_false,
    ))

    return asdict(SemanticPressureDecisionMergeClose20Receipt(
        version=VERSION,
        source_version=SOURCE_VERSION,
        boundary_20_0_ready=boundary_20_0_ready,
        baseline_20_1_ready=baseline_20_1_ready,
        adjustment_20_2_ready=adjustment_20_2_ready,
        merge_diff_20_3_ready=merge_diff_20_3_ready,
        source_chain_ready=source_chain_ready,
        lineage_chain_matched=lineage_chain_matched,
        wir_chain_verified=wir_chain_verified,
        baseline_pressure_unconsumed_before_adjustment=baseline_pressure_unconsumed_before_adjustment,
        pressure_consumed_in_adjustment=pressure_consumed_in_adjustment,
        semantic_pressure_applied_in_adjustment=semantic_pressure_applied_in_adjustment,
        pressure_adjusted_candidate_created=pressure_adjusted_candidate_created,
        baseline_score=baseline_score,
        adjusted_score=adjusted_score,
        score_delta=score_delta,
        pressure_delta=pressure_delta,
        pressure_delta_cap=pressure_delta_cap,
        pressure_delta_within_cap=pressure_delta_within_cap,
        score_delta_matches_pressure_delta=score_delta_matches_pressure_delta,
        pressure_influence_ratio=pressure_influence_ratio,
        anti_monopoly_threshold=anti_monopoly_threshold,
        anti_monopoly_guard_passed=anti_monopoly_guard_passed,
        merge_diff_created=merge_diff_created,
        pressure_delta_audited=pressure_delta_audited,
        pressure_cap_guard_passed=pressure_cap_guard_passed,
        merge_admissibility_checked=merge_admissibility_checked,
        decision_merge_candidate_created=forbidden_fields["decision_merge_candidate_created"],
        decision_merge_started=forbidden_fields["decision_merge_started"],
        runtime_decision_finalized=forbidden_fields["runtime_decision_finalized"],
        runtime_execution_started=forbidden_fields["runtime_execution_started"],
        output_created=forbidden_fields["output_created"],
        semantic_binding_created=forbidden_fields["semantic_binding_created"],
        semantic_attractor_created=forbidden_fields["semantic_attractor_created"],
        stable_semantic_memory_write_performed=forbidden_fields["stable_semantic_memory_write_performed"],
        corpus_loaded=forbidden_fields["corpus_loaded"],
        vector_connected=forbidden_fields["vector_connected"],
        self_modification_performed=forbidden_fields["self_modification_performed"],
        close_ready=close_ready,
    ))


def main() -> None:
    receipt = generate_semantic_pressure_decision_merge_close_20_receipt()

    print("=" * 80)
    print("SEMANTIC PRESSURE DECISION MERGE CLOSE 20 RECEIPT")
    print("=" * 80)
    print(f"version: {receipt['version']}")
    print(f"source_version: {receipt['source_version']}")
    print(f"boundary_20_0_ready: {receipt['boundary_20_0_ready']}")
    print(f"baseline_20_1_ready: {receipt['baseline_20_1_ready']}")
    print(f"adjustment_20_2_ready: {receipt['adjustment_20_2_ready']}")
    print(f"merge_diff_20_3_ready: {receipt['merge_diff_20_3_ready']}")
    print(f"source_chain_ready: {receipt['source_chain_ready']}")
    print(f"lineage_chain_matched: {receipt['lineage_chain_matched']}")
    print(f"wir_chain_verified: {receipt['wir_chain_verified']}")
    print(f"baseline_pressure_unconsumed_before_adjustment: {receipt['baseline_pressure_unconsumed_before_adjustment']}")
    print(f"pressure_consumed_in_adjustment: {receipt['pressure_consumed_in_adjustment']}")
    print(f"semantic_pressure_applied_in_adjustment: {receipt['semantic_pressure_applied_in_adjustment']}")
    print(f"pressure_adjusted_candidate_created: {receipt['pressure_adjusted_candidate_created']}")
    print(f"baseline_score: {receipt['baseline_score']}")
    print(f"adjusted_score: {receipt['adjusted_score']}")
    print(f"score_delta: {receipt['score_delta']}")
    print(f"pressure_delta: {receipt['pressure_delta']}")
    print(f"pressure_delta_cap: {receipt['pressure_delta_cap']}")
    print(f"pressure_delta_within_cap: {receipt['pressure_delta_within_cap']}")
    print(f"score_delta_matches_pressure_delta: {receipt['score_delta_matches_pressure_delta']}")
    print(f"pressure_influence_ratio: {receipt['pressure_influence_ratio']}")
    print(f"anti_monopoly_threshold: {receipt['anti_monopoly_threshold']}")
    print(f"anti_monopoly_guard_passed: {receipt['anti_monopoly_guard_passed']}")
    print(f"merge_diff_created: {receipt['merge_diff_created']}")
    print(f"pressure_delta_audited: {receipt['pressure_delta_audited']}")
    print(f"pressure_cap_guard_passed: {receipt['pressure_cap_guard_passed']}")
    print(f"merge_admissibility_checked: {receipt['merge_admissibility_checked']}")
    print(f"close_ready: {receipt['close_ready']}")
    print("=" * 80)

    # Print forbidden fields summary
    print("\nFORBIDDEN FIELDS SUMMARY:")
    print("-" * 80)
    forbidden_keys = [
        "decision_merge_candidate_created",
        "decision_merge_started",
        "runtime_decision_finalized",
        "runtime_execution_started",
        "output_created",
        "semantic_binding_created",
        "semantic_attractor_created",
        "stable_semantic_memory_write_performed",
        "corpus_loaded",
        "vector_connected",
        "self_modification_performed",
    ]
    for key in forbidden_keys:
        value = receipt[key]
        status = "✓ PASS" if not value else "✗ FAIL"
        print(f"{status} - {key}: {value}")
    print("=" * 80)

    if not receipt["close_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
