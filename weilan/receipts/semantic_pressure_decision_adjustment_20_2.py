"""Receipt for SEMANTIC-PRESSURE-DECISION-ADJUSTMENT-20.2."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_pressure_decision_baseline_20_1 import (
    build_semantic_pressure_decision_baseline_20_1_sample,
)
from weilan.runtime.semantic_pressure_decision_adjustment import (
    VERSION,
    SOURCE_VERSION,
    build_semantic_pressure_adjusted_decision_candidate,
    build_semantic_pressure_decision_adjustment_guard,
    build_semantic_pressure_decision_adjustment_view,
    project_semantic_pressure_decision_adjustment_to_wir,
)


@dataclass(frozen=True)
class SemanticPressureDecisionAdjustment20_2Receipt:
    version: str
    source_version: str

    source_20_1_ready: bool
    source_baseline_candidate_ready: bool
    source_baseline_wir_projection_verified: bool
    source_baseline_pressure_unconsumed: bool

    source_influence_candidate_ready: bool
    source_influence_view_ready: bool
    source_influence_candidate_within_cap: bool
    source_influence_candidate_matches_baseline_lineage: bool

    baseline_score: float
    baseline_rank: int
    pressure_signal_value: float
    pressure_read_value: float
    pressure_delta_cap: float
    pressure_delta: float
    pressure_delta_bounded: bool
    adjusted_score: float
    adjusted_rank: int

    adjustment_guard_passed: bool
    adjusted_candidate_created: bool
    adjusted_candidate_ready: bool
    adjustment_wir_projection_created: bool
    adjustment_wir_projection_verified: bool
    decision_adjustment_20_2_ready: bool

    pressure_value_consumed: bool
    semantic_pressure_applied: bool
    pressure_adjusted_candidate_created: bool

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


def build_semantic_pressure_decision_adjustment_20_2_sample() -> Dict[str, object]:
    """Build 20.2 pressure-adjusted decision candidate sample from 20.1 baseline and 19.7 influence artifacts."""

    # Step a: Call 20.1 sample builder
    source_20_1_sample = build_semantic_pressure_decision_baseline_20_1_sample()

    # Step b: Extract required artifacts from 20.1 sample
    baseline_guard = source_20_1_sample["decision_baseline_guard"]
    baseline_candidate = source_20_1_sample["decision_baseline_candidate"]
    baseline_wir_projection = source_20_1_sample["decision_baseline_wir_projection"]
    baseline_view = source_20_1_sample["decision_baseline_view"]

    # Extract 20.0 boundary contract from 20.1 source
    source_20_0_sample = source_20_1_sample["source_20_0_sample"]
    boundary_contract = source_20_0_sample["decision_merge_boundary_contract"]

    # Extract 19.7 influence artifacts from 20.0 source
    source_19_7_sample = source_20_0_sample["source_19_7_sample"]
    influence_candidate = source_19_7_sample["semantic_pressure_runtime_influence_candidate"]
    influence_view = source_19_7_sample["semantic_pressure_runtime_influence_view"]

    # Step c: Call 20.2 runtime functions
    adjustment_guard = build_semantic_pressure_decision_adjustment_guard(
        baseline_candidate=baseline_candidate,
        baseline_guard=baseline_guard,
        baseline_wir_projection=baseline_wir_projection,
        baseline_view=baseline_view,
        boundary_contract=boundary_contract,
        influence_candidate=influence_candidate,
        influence_view=influence_view,
    )

    adjusted_candidate = build_semantic_pressure_adjusted_decision_candidate(
        baseline_candidate=baseline_candidate,
        boundary_contract=boundary_contract,
        influence_candidate=influence_candidate,
        guard=adjustment_guard,
    )

    adjustment_wir_projection = project_semantic_pressure_decision_adjustment_to_wir(
        adjusted_candidate=adjusted_candidate,
        baseline_candidate=baseline_candidate,
        influence_candidate=influence_candidate,
    )

    adjustment_view = build_semantic_pressure_decision_adjustment_view(
        guard=adjustment_guard,
        candidate=adjusted_candidate,
        wir_projection=adjustment_wir_projection,
    )

    return {
        "source_20_1_sample": source_20_1_sample,
        "decision_adjustment_guard": adjustment_guard,
        "pressure_adjusted_decision_candidate": adjusted_candidate,
        "decision_adjustment_wir_projection": adjustment_wir_projection,
        "decision_adjustment_view": adjustment_view,
    }


def generate_semantic_pressure_decision_adjustment_20_2_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-PRESSURE-DECISION-ADJUSTMENT-20.2 receipt."""

    sample = build_semantic_pressure_decision_adjustment_20_2_sample()
    source_20_1_sample = sample["source_20_1_sample"]

    # Extract 20.1 artifacts
    baseline_guard = source_20_1_sample["decision_baseline_guard"]
    baseline_candidate = source_20_1_sample["decision_baseline_candidate"]
    baseline_wir_projection = source_20_1_sample["decision_baseline_wir_projection"]
    baseline_view = source_20_1_sample["decision_baseline_view"]

    # Extract 20.2 artifacts
    adjustment_guard = sample["decision_adjustment_guard"]
    adjusted_candidate = sample["pressure_adjusted_decision_candidate"]
    adjustment_wir_projection = sample["decision_adjustment_wir_projection"]
    adjustment_view = sample["decision_adjustment_view"]

    # source_20_1_ready checks
    source_20_1_ready = all((
        baseline_view.decision_baseline_20_1_ready,
        baseline_candidate.candidate_ready,
        baseline_wir_projection.wir_projection_verified,
    ))

    # baseline_unconsumed: read from real baseline fields
    source_baseline_pressure_unconsumed = all((
        not baseline_candidate.pressure_value_consumed,
        not baseline_candidate.semantic_pressure_applied,
        not baseline_candidate.pressure_adjusted_candidate_created,
        not baseline_guard.pressure_value_consumed,
        not baseline_guard.semantic_pressure_applied,
        not baseline_guard.pressure_adjusted_candidate_created,
    ))

    # Core readiness checks
    core_ready = all((
        source_20_1_ready,
        adjustment_guard.guard_passed,
        adjusted_candidate.candidate_ready,
        adjustment_wir_projection.wir_projection_created,
        adjustment_wir_projection.wir_projection_verified,
        adjustment_view.decision_adjustment_20_2_ready,
    ))

    # Pressure consumption fields: read from real adjusted_candidate / adjustment_guard
    pressure_value_consumed = (
        adjusted_candidate.pressure_value_consumed and adjustment_guard.pressure_value_consumed
    )
    semantic_pressure_applied = (
        adjusted_candidate.semantic_pressure_applied and adjustment_guard.semantic_pressure_applied
    )
    pressure_adjusted_candidate_created = (
        adjusted_candidate.pressure_adjusted_candidate_created
        and adjustment_guard.pressure_adjusted_candidate_created
    )

    # Forbidden fields: read from real adjusted_candidate / adjustment_guard
    decision_merge_candidate_created = (
        adjusted_candidate.decision_merge_candidate_created or adjustment_guard.decision_merge_candidate_created
    )
    decision_merge_started = (
        adjusted_candidate.decision_merge_started or adjustment_guard.decision_merge_started
    )
    runtime_decision_finalized = (
        adjusted_candidate.runtime_decision_finalized or adjustment_guard.runtime_decision_finalized
    )
    runtime_execution_started = (
        adjusted_candidate.runtime_execution_started or adjustment_guard.runtime_execution_started
    )
    output_created = (
        adjusted_candidate.output_created or adjustment_guard.output_created
    )
    semantic_binding_created = (
        adjusted_candidate.semantic_binding_created or adjustment_guard.semantic_binding_created
    )
    semantic_attractor_created = (
        adjusted_candidate.semantic_attractor_created or adjustment_guard.semantic_attractor_created
    )
    stable_semantic_memory_write_performed = (
        adjusted_candidate.stable_semantic_memory_write_performed
        or adjustment_guard.stable_semantic_memory_write_performed
    )
    corpus_loaded = (
        adjusted_candidate.corpus_loaded or adjustment_guard.corpus_loaded
    )
    vector_connected = (
        adjusted_candidate.vector_connected or adjustment_guard.vector_connected
    )
    self_modification_performed = (
        adjusted_candidate.self_modification_performed or adjustment_guard.self_modification_performed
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

    # Pressure requirements
    pressure_requirements = all((
        pressure_value_consumed,
        semantic_pressure_applied,
        pressure_adjusted_candidate_created,
        adjusted_candidate.adjusted_score == adjusted_candidate.baseline_score + adjusted_candidate.pressure_delta,
        abs(adjusted_candidate.pressure_delta) <= adjusted_candidate.pressure_delta_cap,
        adjustment_guard.pressure_delta_bounded,
    ))

    receipt_ready = all((
        core_ready,
        source_baseline_pressure_unconsumed,
        pressure_requirements,
        all_forbidden_false,
    ))

    return asdict(SemanticPressureDecisionAdjustment20_2Receipt(
        version=VERSION,
        source_version=SOURCE_VERSION,
        source_20_1_ready=source_20_1_ready,
        source_baseline_candidate_ready=baseline_candidate.candidate_ready,
        source_baseline_wir_projection_verified=baseline_wir_projection.wir_projection_verified,
        source_baseline_pressure_unconsumed=source_baseline_pressure_unconsumed,
        source_influence_candidate_ready=adjustment_guard.source_influence_candidate_ready,
        source_influence_view_ready=adjustment_guard.source_influence_view_ready,
        source_influence_candidate_within_cap=adjustment_guard.source_influence_candidate_within_cap,
        source_influence_candidate_matches_baseline_lineage=adjustment_guard.source_influence_candidate_matches_baseline_lineage,
        baseline_score=adjusted_candidate.baseline_score,
        baseline_rank=adjusted_candidate.baseline_rank,
        pressure_signal_value=adjusted_candidate.pressure_signal_value,
        pressure_read_value=adjusted_candidate.pressure_read_value,
        pressure_delta_cap=adjusted_candidate.pressure_delta_cap,
        pressure_delta=adjusted_candidate.pressure_delta,
        pressure_delta_bounded=adjustment_guard.pressure_delta_bounded,
        adjusted_score=adjusted_candidate.adjusted_score,
        adjusted_rank=adjusted_candidate.adjusted_rank,
        adjustment_guard_passed=adjustment_guard.guard_passed,
        adjusted_candidate_created=adjustment_guard.pressure_adjusted_candidate_created,
        adjusted_candidate_ready=adjusted_candidate.candidate_ready,
        adjustment_wir_projection_created=adjustment_wir_projection.wir_projection_created,
        adjustment_wir_projection_verified=adjustment_wir_projection.wir_projection_verified,
        decision_adjustment_20_2_ready=adjustment_view.decision_adjustment_20_2_ready,
        pressure_value_consumed=pressure_value_consumed,
        semantic_pressure_applied=semantic_pressure_applied,
        pressure_adjusted_candidate_created=pressure_adjusted_candidate_created,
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
    receipt = generate_semantic_pressure_decision_adjustment_20_2_receipt()

    print("=" * 80)
    print("SEMANTIC PRESSURE DECISION ADJUSTMENT 20.2 RECEIPT")
    print("=" * 80)
    print(f"version: {receipt['version']}")
    print(f"source_version: {receipt['source_version']}")
    print(f"source_20_1_ready: {receipt['source_20_1_ready']}")
    print(f"source_baseline_pressure_unconsumed: {receipt['source_baseline_pressure_unconsumed']}")
    print(f"source_influence_candidate_ready: {receipt['source_influence_candidate_ready']}")
    print(f"source_influence_candidate_matches_baseline_lineage: {receipt['source_influence_candidate_matches_baseline_lineage']}")
    print(f"adjustment_guard_passed: {receipt['adjustment_guard_passed']}")
    print(f"adjusted_candidate_ready: {receipt['adjusted_candidate_ready']}")
    print(f"baseline_score: {receipt['baseline_score']}")
    print(f"pressure_signal_value: {receipt['pressure_signal_value']}")
    print(f"pressure_delta_cap: {receipt['pressure_delta_cap']}")
    print(f"pressure_delta: {receipt['pressure_delta']}")
    print(f"adjusted_score: {receipt['adjusted_score']}")
    print(f"adjustment_wir_projection_verified: {receipt['adjustment_wir_projection_verified']}")
    print(f"decision_adjustment_20_2_ready: {receipt['decision_adjustment_20_2_ready']}")
    print(f"receipt_ready: {receipt['receipt_ready']}")
    print("=" * 80)

    # Print pressure consumption summary
    print("\nPRESSURE CONSUMPTION SUMMARY:")
    print("-" * 80)
    print(f"pressure_value_consumed: {receipt['pressure_value_consumed']}")
    print(f"semantic_pressure_applied: {receipt['semantic_pressure_applied']}")
    print(f"pressure_adjusted_candidate_created: {receipt['pressure_adjusted_candidate_created']}")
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
