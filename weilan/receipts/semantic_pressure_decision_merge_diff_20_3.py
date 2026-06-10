"""Receipt for SEMANTIC-PRESSURE-DECISION-MERGE-DIFF-GUARD-20.3."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_pressure_decision_adjustment_20_2 import (
    build_semantic_pressure_decision_adjustment_20_2_sample,
)
from weilan.runtime.semantic_pressure_decision_merge_diff import (
    VERSION,
    SOURCE_VERSION,
    build_semantic_pressure_decision_merge_diff_guard,
    build_semantic_pressure_decision_merge_diff_record,
    build_semantic_pressure_decision_merge_diff_view,
    project_semantic_pressure_decision_merge_diff_to_wir,
)


@dataclass(frozen=True)
class SemanticPressureDecisionMergeDiff20_3Receipt:
    version: str
    source_version: str

    source_baseline_ready: bool
    source_adjustment_ready: bool
    source_adjusted_candidate_ready: bool
    source_adjustment_wir_projection_verified: bool
    source_boundary_contract_ready: bool

    baseline_adjusted_lineage_matched: bool
    baseline_boundary_lineage_matched: bool
    influence_lineage_matched: bool

    baseline_score: float
    adjusted_score: float
    score_delta: float
    absolute_score_delta: float
    pressure_delta: float
    pressure_delta_cap: float
    pressure_delta_within_cap: bool
    score_delta_matches_pressure_delta: bool

    baseline_rank: int
    adjusted_rank: int
    rank_delta: int
    rank_shift_allowed: bool

    pressure_influence_ratio: float
    anti_monopoly_threshold: float
    anti_monopoly_guard_passed: bool

    merge_diff_guard_passed: bool
    merge_diff_record_created: bool
    merge_diff_record_ready: bool
    merge_diff_wir_projection_created: bool
    merge_diff_wir_projection_verified: bool
    decision_merge_diff_20_3_ready: bool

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

    receipt_ready: bool


def build_semantic_pressure_decision_merge_diff_20_3_sample() -> Dict[str, object]:
    """Build 20.3 merge diff guard sample from 20.2 adjustment artifacts."""

    # Step a: Call 20.2 sample builder
    source_20_2_sample = build_semantic_pressure_decision_adjustment_20_2_sample()

    # Step b: Extract required artifacts from 20.2 sample
    adjustment_guard = source_20_2_sample["decision_adjustment_guard"]
    adjusted_candidate = source_20_2_sample["pressure_adjusted_decision_candidate"]
    adjustment_wir_projection = source_20_2_sample["decision_adjustment_wir_projection"]
    adjustment_view = source_20_2_sample["decision_adjustment_view"]

    # Extract 20.1 baseline artifacts from 20.2 source
    source_20_1_sample = source_20_2_sample["source_20_1_sample"]
    baseline_candidate = source_20_1_sample["decision_baseline_candidate"]
    baseline_view = source_20_1_sample["decision_baseline_view"]
    baseline_wir_projection = source_20_1_sample["decision_baseline_wir_projection"]

    # Extract 20.0 boundary contract from 20.1 source
    source_20_0_sample = source_20_1_sample["source_20_0_sample"]
    boundary_contract = source_20_0_sample["decision_merge_boundary_contract"]

    # Step c: Call 20.3 runtime functions
    merge_diff_guard = build_semantic_pressure_decision_merge_diff_guard(
        baseline_candidate=baseline_candidate,
        baseline_view=baseline_view,
        baseline_wir_projection=baseline_wir_projection,
        adjustment_guard=adjustment_guard,
        adjusted_candidate=adjusted_candidate,
        adjustment_view=adjustment_view,
        adjustment_wir_projection=adjustment_wir_projection,
        boundary_contract=boundary_contract,
    )

    merge_diff_record = build_semantic_pressure_decision_merge_diff_record(
        baseline_candidate=baseline_candidate,
        adjusted_candidate=adjusted_candidate,
        boundary_contract=boundary_contract,
        guard=merge_diff_guard,
    )

    merge_diff_wir_projection = project_semantic_pressure_decision_merge_diff_to_wir(
        merge_diff_record=merge_diff_record,
        baseline_candidate=baseline_candidate,
        adjusted_candidate=adjusted_candidate,
    )

    merge_diff_view = build_semantic_pressure_decision_merge_diff_view(
        guard=merge_diff_guard,
        record=merge_diff_record,
        wir_projection=merge_diff_wir_projection,
    )

    return {
        "source_20_2_sample": source_20_2_sample,
        "decision_merge_diff_guard": merge_diff_guard,
        "decision_merge_diff_record": merge_diff_record,
        "decision_merge_diff_wir_projection": merge_diff_wir_projection,
        "decision_merge_diff_view": merge_diff_view,
    }


def generate_semantic_pressure_decision_merge_diff_20_3_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-PRESSURE-DECISION-MERGE-DIFF-GUARD-20.3 receipt."""

    sample = build_semantic_pressure_decision_merge_diff_20_3_sample()

    # Extract 20.3 artifacts
    merge_diff_guard = sample["decision_merge_diff_guard"]
    merge_diff_record = sample["decision_merge_diff_record"]
    merge_diff_wir_projection = sample["decision_merge_diff_wir_projection"]
    merge_diff_view = sample["decision_merge_diff_view"]

    # Core readiness checks
    core_ready = all((
        merge_diff_guard.guard_passed,
        merge_diff_record.record_ready,
        merge_diff_wir_projection.wir_projection_created,
        merge_diff_wir_projection.wir_projection_verified,
        merge_diff_view.decision_merge_diff_20_3_ready,
    ))

    # Source readiness checks
    source_ready = all((
        merge_diff_guard.source_baseline_ready,
        merge_diff_guard.source_adjustment_ready,
        merge_diff_guard.source_adjusted_candidate_ready,
        merge_diff_guard.source_adjustment_wir_projection_verified,
        merge_diff_guard.source_boundary_contract_ready,
    ))

    # Lineage readiness checks
    lineage_ready = all((
        merge_diff_guard.baseline_adjusted_lineage_matched,
        merge_diff_guard.baseline_boundary_lineage_matched,
        merge_diff_guard.influence_lineage_matched,
        merge_diff_record.lineage_matched,
    ))

    # Diff requirements checks
    diff_requirements = all((
        merge_diff_guard.score_delta_matches_pressure_delta,
        merge_diff_guard.pressure_delta_within_cap,
        merge_diff_guard.rank_shift_allowed,
        merge_diff_guard.anti_monopoly_guard_passed,
        merge_diff_record.score_delta_matches_pressure_delta,
        merge_diff_record.pressure_delta_within_cap,
        merge_diff_record.anti_monopoly_guard_passed,
    ))

    # Audit requirements checks
    audit_requirements = all((
        merge_diff_guard.merge_diff_created,
        merge_diff_guard.pressure_delta_audited,
        merge_diff_guard.pressure_cap_guard_passed,
        merge_diff_guard.merge_admissibility_checked,
        merge_diff_record.merge_diff_created,
        merge_diff_record.pressure_delta_audited,
        merge_diff_record.pressure_cap_guard_passed,
        merge_diff_record.merge_admissibility_checked,
    ))

    # Forbidden fields: read from real merge_diff_record / merge_diff_guard
    decision_merge_candidate_created = (
        merge_diff_record.decision_merge_candidate_created or merge_diff_guard.decision_merge_candidate_created
    )
    decision_merge_started = (
        merge_diff_record.decision_merge_started or merge_diff_guard.decision_merge_started
    )
    runtime_decision_finalized = (
        merge_diff_record.runtime_decision_finalized or merge_diff_guard.runtime_decision_finalized
    )
    runtime_execution_started = (
        merge_diff_record.runtime_execution_started or merge_diff_guard.runtime_execution_started
    )
    output_created = (
        merge_diff_record.output_created or merge_diff_guard.output_created
    )
    semantic_binding_created = (
        merge_diff_record.semantic_binding_created or merge_diff_guard.semantic_binding_created
    )
    semantic_attractor_created = (
        merge_diff_record.semantic_attractor_created or merge_diff_guard.semantic_attractor_created
    )
    stable_semantic_memory_write_performed = (
        merge_diff_record.stable_semantic_memory_write_performed
        or merge_diff_guard.stable_semantic_memory_write_performed
    )
    corpus_loaded = (
        merge_diff_record.corpus_loaded or merge_diff_guard.corpus_loaded
    )
    vector_connected = (
        merge_diff_record.vector_connected or merge_diff_guard.vector_connected
    )
    self_modification_performed = (
        merge_diff_record.self_modification_performed or merge_diff_guard.self_modification_performed
    )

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

    receipt_ready = all((
        source_ready,
        core_ready,
        lineage_ready,
        diff_requirements,
        audit_requirements,
        all_forbidden_false,
    ))

    return asdict(SemanticPressureDecisionMergeDiff20_3Receipt(
        version=VERSION,
        source_version=SOURCE_VERSION,
        source_baseline_ready=merge_diff_guard.source_baseline_ready,
        source_adjustment_ready=merge_diff_guard.source_adjustment_ready,
        source_adjusted_candidate_ready=merge_diff_guard.source_adjusted_candidate_ready,
        source_adjustment_wir_projection_verified=merge_diff_guard.source_adjustment_wir_projection_verified,
        source_boundary_contract_ready=merge_diff_guard.source_boundary_contract_ready,
        baseline_adjusted_lineage_matched=merge_diff_guard.baseline_adjusted_lineage_matched,
        baseline_boundary_lineage_matched=merge_diff_guard.baseline_boundary_lineage_matched,
        influence_lineage_matched=merge_diff_guard.influence_lineage_matched,
        baseline_score=merge_diff_record.baseline_score,
        adjusted_score=merge_diff_record.adjusted_score,
        score_delta=merge_diff_record.score_delta,
        absolute_score_delta=merge_diff_record.absolute_score_delta,
        pressure_delta=merge_diff_record.pressure_delta,
        pressure_delta_cap=merge_diff_record.pressure_delta_cap,
        pressure_delta_within_cap=merge_diff_record.pressure_delta_within_cap,
        score_delta_matches_pressure_delta=merge_diff_record.score_delta_matches_pressure_delta,
        baseline_rank=merge_diff_guard.baseline_rank,
        adjusted_rank=merge_diff_guard.adjusted_rank,
        rank_delta=merge_diff_guard.rank_delta,
        rank_shift_allowed=merge_diff_guard.rank_shift_allowed,
        pressure_influence_ratio=merge_diff_record.pressure_influence_ratio,
        anti_monopoly_threshold=merge_diff_record.anti_monopoly_threshold,
        anti_monopoly_guard_passed=merge_diff_record.anti_monopoly_guard_passed,
        merge_diff_guard_passed=merge_diff_guard.guard_passed,
        merge_diff_record_created=merge_diff_guard.merge_diff_created,
        merge_diff_record_ready=merge_diff_record.record_ready,
        merge_diff_wir_projection_created=merge_diff_wir_projection.wir_projection_created,
        merge_diff_wir_projection_verified=merge_diff_wir_projection.wir_projection_verified,
        decision_merge_diff_20_3_ready=merge_diff_view.decision_merge_diff_20_3_ready,
        merge_diff_created=merge_diff_guard.merge_diff_created,
        pressure_delta_audited=merge_diff_guard.pressure_delta_audited,
        pressure_cap_guard_passed=merge_diff_guard.pressure_cap_guard_passed,
        merge_admissibility_checked=merge_diff_guard.merge_admissibility_checked,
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
        receipt_ready=receipt_ready,
    ))


def main() -> None:
    receipt = generate_semantic_pressure_decision_merge_diff_20_3_receipt()

    print("=" * 80)
    print("SEMANTIC PRESSURE DECISION MERGE DIFF 20.3 RECEIPT")
    print("=" * 80)
    print(f"version: {receipt['version']}")
    print(f"source_version: {receipt['source_version']}")
    print(f"source_baseline_ready: {receipt['source_baseline_ready']}")
    print(f"source_adjustment_ready: {receipt['source_adjustment_ready']}")
    print(f"source_adjusted_candidate_ready: {receipt['source_adjusted_candidate_ready']}")
    print(f"baseline_adjusted_lineage_matched: {receipt['baseline_adjusted_lineage_matched']}")
    print(f"baseline_boundary_lineage_matched: {receipt['baseline_boundary_lineage_matched']}")
    print(f"influence_lineage_matched: {receipt['influence_lineage_matched']}")
    print(f"merge_diff_guard_passed: {receipt['merge_diff_guard_passed']}")
    print(f"merge_diff_record_ready: {receipt['merge_diff_record_ready']}")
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
    print(f"merge_diff_wir_projection_verified: {receipt['merge_diff_wir_projection_verified']}")
    print(f"decision_merge_diff_20_3_ready: {receipt['decision_merge_diff_20_3_ready']}")
    print(f"receipt_ready: {receipt['receipt_ready']}")
    print("=" * 80)

    # Print merge diff audit summary
    print("\nMERGE DIFF AUDIT SUMMARY:")
    print("-" * 80)
    print(f"merge_diff_created: {receipt['merge_diff_created']}")
    print(f"pressure_delta_audited: {receipt['pressure_delta_audited']}")
    print(f"pressure_cap_guard_passed: {receipt['pressure_cap_guard_passed']}")
    print(f"merge_admissibility_checked: {receipt['merge_admissibility_checked']}")
    print(f"rank_shift_allowed: {receipt['rank_shift_allowed']}")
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

    if not receipt["receipt_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
