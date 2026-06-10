"""Receipt for SEMANTIC-PRESSURE-DECISION-BASELINE-20.1."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_pressure_decision_merge_boundary_20_0 import (
    build_semantic_pressure_decision_merge_boundary_20_0_sample,
)
from weilan.runtime.semantic_pressure_decision_baseline import (
    VERSION,
    SOURCE_VERSION,
    build_semantic_pressure_decision_baseline_candidate,
    build_semantic_pressure_decision_baseline_guard,
    build_semantic_pressure_decision_baseline_view,
    project_semantic_pressure_decision_baseline_to_wir,
)


@dataclass(frozen=True)
class SemanticPressureDecisionBaseline20_1Receipt:
    version: str
    source_version: str

    source_20_0_ready: bool
    source_boundary_contract_ready: bool
    source_boundary_wir_projection_verified: bool
    source_decision_merge_started: bool
    source_contract_matches_view: bool
    source_wir_projection_matches_contract: bool

    baseline_guard_passed: bool
    baseline_candidate_created: bool
    baseline_candidate_ready: bool
    baseline_score: float
    baseline_rank: int
    baseline_mode: str
    baseline_score_created: bool
    baseline_rank_created: bool

    baseline_wir_projection_created: bool
    baseline_wir_projection_verified: bool
    baseline_view_ready: bool
    decision_baseline_20_1_ready: bool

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


def build_semantic_pressure_decision_baseline_20_1_sample() -> Dict[str, object]:
    """Build 20.1 baseline decision candidate sample from 20.0 boundary artifacts."""

    source_sample = build_semantic_pressure_decision_merge_boundary_20_0_sample()

    boundary_guard = source_sample["decision_merge_boundary_guard"]
    boundary_contract = source_sample["decision_merge_boundary_contract"]
    boundary_wir_projection = source_sample["decision_merge_boundary_wir_projection"]
    boundary_view = source_sample["decision_merge_boundary_view"]

    baseline_guard = build_semantic_pressure_decision_baseline_guard(
        contract=boundary_contract,
        guard_20_0=boundary_guard,
        wir_projection_20_0=boundary_wir_projection,
        view_20_0=boundary_view,
    )

    baseline_candidate = build_semantic_pressure_decision_baseline_candidate(
        contract=boundary_contract,
        guard=baseline_guard,
    )

    baseline_wir_projection = project_semantic_pressure_decision_baseline_to_wir(
        baseline_candidate=baseline_candidate,
        contract=boundary_contract,
    )

    baseline_view = build_semantic_pressure_decision_baseline_view(
        guard=baseline_guard,
        candidate=baseline_candidate,
        wir_projection=baseline_wir_projection,
    )

    return {
        "source_20_0_sample": source_sample,
        "decision_baseline_guard": baseline_guard,
        "decision_baseline_candidate": baseline_candidate,
        "decision_baseline_wir_projection": baseline_wir_projection,
        "decision_baseline_view": baseline_view,
    }


def generate_semantic_pressure_decision_baseline_20_1_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-PRESSURE-DECISION-BASELINE-20.1 receipt."""

    sample = build_semantic_pressure_decision_baseline_20_1_sample()
    source_sample = sample["source_20_0_sample"]
    boundary_view = source_sample["decision_merge_boundary_view"]
    boundary_contract = source_sample["decision_merge_boundary_contract"]
    boundary_wir_projection = source_sample["decision_merge_boundary_wir_projection"]

    baseline_guard = sample["decision_baseline_guard"]
    baseline_candidate = sample["decision_baseline_candidate"]
    baseline_wir_projection = sample["decision_baseline_wir_projection"]
    baseline_view = sample["decision_baseline_view"]

    # source_20_0_ready checks
    source_20_0_ready = all((
        boundary_view.decision_merge_boundary_20_0_ready,
        boundary_contract.contract_ready,
        boundary_wir_projection.wir_projection_verified,
    ))

    # Core readiness checks
    core_ready = all((
        source_20_0_ready,
        baseline_guard.guard_passed,
        baseline_candidate.candidate_ready,
        baseline_wir_projection.wir_projection_created,
        baseline_wir_projection.wir_projection_verified,
        baseline_view.decision_baseline_20_1_ready,
    ))

    # Forbidden fields: read from real guard/candidate fields
    pressure_value_consumed = baseline_candidate.pressure_value_consumed or baseline_guard.pressure_value_consumed
    semantic_pressure_applied = baseline_candidate.semantic_pressure_applied or baseline_guard.semantic_pressure_applied
    pressure_adjusted_candidate_created = baseline_candidate.pressure_adjusted_candidate_created or baseline_guard.pressure_adjusted_candidate_created
    decision_merge_candidate_created = baseline_candidate.decision_merge_candidate_created or baseline_guard.decision_merge_candidate_created
    decision_merge_started = baseline_candidate.decision_merge_started or baseline_guard.decision_merge_started
    runtime_decision_finalized = baseline_candidate.runtime_decision_finalized or baseline_guard.runtime_decision_finalized
    runtime_execution_started = baseline_candidate.runtime_execution_started or baseline_guard.runtime_execution_started
    output_created = baseline_candidate.output_created or baseline_guard.output_created
    semantic_binding_created = baseline_candidate.semantic_binding_created or baseline_guard.semantic_binding_created
    semantic_attractor_created = baseline_candidate.semantic_attractor_created or baseline_guard.semantic_attractor_created
    stable_semantic_memory_write_performed = baseline_candidate.stable_semantic_memory_write_performed or baseline_guard.stable_semantic_memory_write_performed
    corpus_loaded = baseline_candidate.corpus_loaded or baseline_guard.corpus_loaded
    vector_connected = baseline_candidate.vector_connected or baseline_guard.vector_connected
    self_modification_performed = baseline_candidate.self_modification_performed or baseline_guard.self_modification_performed

    forbidden_fields = dict(
        pressure_value_consumed=pressure_value_consumed,
        semantic_pressure_applied=semantic_pressure_applied,
        pressure_adjusted_candidate_created=pressure_adjusted_candidate_created,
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

    # Additional baseline-specific requirements
    baseline_requirements = all((
        baseline_candidate.baseline_score == 1.0,
        baseline_candidate.baseline_rank == 0,
        baseline_candidate.baseline_mode == "boundary_preserving_baseline",
    ))

    receipt_ready = core_ready and all_forbidden_false and baseline_requirements

    return asdict(SemanticPressureDecisionBaseline20_1Receipt(
        version=VERSION,
        source_version=SOURCE_VERSION,
        source_20_0_ready=source_20_0_ready,
        source_boundary_contract_ready=boundary_contract.contract_ready,
        source_boundary_wir_projection_verified=boundary_wir_projection.wir_projection_verified,
        source_decision_merge_started=boundary_contract.decision_merge_started,
        source_contract_matches_view=baseline_guard.source_contract_matches_view,
        source_wir_projection_matches_contract=baseline_guard.source_wir_projection_matches_contract,
        baseline_guard_passed=baseline_guard.guard_passed,
        baseline_candidate_created=baseline_guard.baseline_candidate_created,
        baseline_candidate_ready=baseline_candidate.candidate_ready,
        baseline_score=baseline_candidate.baseline_score,
        baseline_rank=baseline_candidate.baseline_rank,
        baseline_mode=baseline_candidate.baseline_mode,
        baseline_score_created=baseline_guard.baseline_score_created,
        baseline_rank_created=baseline_guard.baseline_rank_created,
        baseline_wir_projection_created=baseline_wir_projection.wir_projection_created,
        baseline_wir_projection_verified=baseline_wir_projection.wir_projection_verified,
        baseline_view_ready=baseline_view.decision_baseline_20_1_ready,
        decision_baseline_20_1_ready=baseline_view.decision_baseline_20_1_ready,
        pressure_value_consumed=forbidden_fields["pressure_value_consumed"],
        semantic_pressure_applied=forbidden_fields["semantic_pressure_applied"],
        pressure_adjusted_candidate_created=forbidden_fields["pressure_adjusted_candidate_created"],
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
    receipt = generate_semantic_pressure_decision_baseline_20_1_receipt()

    print("=" * 80)
    print("SEMANTIC PRESSURE DECISION BASELINE 20.1 RECEIPT")
    print("=" * 80)
    print(f"version: {receipt['version']}")
    print(f"source_version: {receipt['source_version']}")
    print(f"source_20_0_ready: {receipt['source_20_0_ready']}")
    print(f"baseline_guard_passed: {receipt['baseline_guard_passed']}")
    print(f"baseline_candidate_ready: {receipt['baseline_candidate_ready']}")
    print(f"baseline_score: {receipt['baseline_score']}")
    print(f"baseline_rank: {receipt['baseline_rank']}")
    print(f"baseline_wir_projection_verified: {receipt['baseline_wir_projection_verified']}")
    print(f"decision_baseline_20_1_ready: {receipt['decision_baseline_20_1_ready']}")
    print(f"receipt_ready: {receipt['receipt_ready']}")
    print("=" * 80)

    # Print forbidden summary
    print("\nFORBIDDEN FIELDS SUMMARY:")
    print("-" * 80)
    forbidden_keys = [
        "pressure_value_consumed",
        "semantic_pressure_applied",
        "pressure_adjusted_candidate_created",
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
