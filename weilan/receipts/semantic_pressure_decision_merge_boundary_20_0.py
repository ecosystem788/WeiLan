"""Receipt for SEMANTIC-PRESSURE-DECISION-MERGE-BOUNDARY-20.0."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_pressure_runtime_influence_19_7 import (
    build_semantic_pressure_runtime_influence_19_7_sample,
)
from weilan.runtime.semantic_pressure_decision_merge import (
    VERSION,
    SOURCE_VERSION,
    build_semantic_pressure_decision_merge_boundary_contract,
    build_semantic_pressure_decision_merge_boundary_guard,
    build_semantic_pressure_decision_merge_boundary_view,
    project_semantic_pressure_decision_merge_boundary_to_wir,
)


@dataclass(frozen=True)
class SemanticPressureDecisionMergeBoundary20_0Receipt:
    version: str
    source_version: str
    source_19_7_ready: bool
    source_influence_candidate_ready: bool
    source_future_runtime_decision_merge_boundary_defined: bool
    source_decision_merge_started: bool
    source_boundary_matches_candidate: bool
    source_view_matches_candidate: bool

    boundary_guard_passed: bool
    boundary_contract_created: bool
    boundary_contract_ready: bool
    boundary_wir_projection_created: bool
    boundary_wir_projection_verified: bool
    boundary_view_ready: bool
    decision_merge_boundary_20_0_ready: bool

    decision_merge_started: bool
    baseline_candidate_created: bool
    pressure_adjusted_candidate_created: bool
    decision_merge_candidate_created: bool
    runtime_decision_influenced: bool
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


def build_semantic_pressure_decision_merge_boundary_20_0_sample() -> Dict[str, object]:
    """Build 20.0 decision merge boundary sample from 19.7 influence artifacts."""

    source_sample = build_semantic_pressure_runtime_influence_19_7_sample()

    influence_candidate = source_sample["semantic_pressure_runtime_influence_candidate"]
    influence_boundary = source_sample["semantic_pressure_runtime_influence_boundary"]
    influence_view = source_sample["semantic_pressure_runtime_influence_view"]

    guard = build_semantic_pressure_decision_merge_boundary_guard(
        influence_candidate=influence_candidate,
        influence_boundary=influence_boundary,
        influence_view=influence_view,
    )

    contract = build_semantic_pressure_decision_merge_boundary_contract(
        influence_candidate=influence_candidate,
        guard=guard,
    )

    wir_projection = project_semantic_pressure_decision_merge_boundary_to_wir(
        contract=contract,
        influence_candidate=influence_candidate,
    )

    view = build_semantic_pressure_decision_merge_boundary_view(
        guard=guard,
        contract=contract,
        wir_projection=wir_projection,
    )

    return {
        "source_19_7_sample": source_sample,
        "decision_merge_boundary_guard": guard,
        "decision_merge_boundary_contract": contract,
        "decision_merge_boundary_wir_projection": wir_projection,
        "decision_merge_boundary_view": view,
    }


def generate_semantic_pressure_decision_merge_boundary_20_0_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-PRESSURE-DECISION-MERGE-BOUNDARY-20.0 receipt."""

    sample = build_semantic_pressure_decision_merge_boundary_20_0_sample()
    source_sample = sample["source_19_7_sample"]
    source_view = source_sample["semantic_pressure_runtime_influence_view"]
    influence_candidate = source_sample["semantic_pressure_runtime_influence_candidate"]
    influence_boundary = source_sample["semantic_pressure_runtime_influence_boundary"]
    influence_view = source_sample["semantic_pressure_runtime_influence_view"]

    guard = sample["decision_merge_boundary_guard"]
    contract = sample["decision_merge_boundary_contract"]
    wir_projection = sample["decision_merge_boundary_wir_projection"]
    view = sample["decision_merge_boundary_view"]

    # source_19_7_ready: check multiple readiness flags from 19.7 artifacts
    source_19_7_ready = all((
        source_view.view_ready,
        source_view.semantic_pressure_runtime_influence_ready,
        influence_candidate.candidate_ready,
        influence_boundary.boundary_ready,
    ))

    # Core readiness checks
    core_ready = all((
        source_19_7_ready,
        guard.guard_passed,
        contract.contract_ready,
        wir_projection.wir_projection_created,
        wir_projection.wir_projection_verified,
        view.decision_merge_boundary_20_0_ready,
    ))

    # Forbidden fields: read from real guard/contract fields
    decision_merge_started = contract.decision_merge_started or guard.source_decision_merge_started
    baseline_candidate_created = contract.baseline_candidate_created or guard.baseline_candidate_created
    pressure_adjusted_candidate_created = contract.pressure_adjusted_candidate_created or guard.pressure_adjusted_candidate_created
    decision_merge_candidate_created = contract.decision_merge_candidate_created or guard.decision_merge_candidate_created
    runtime_decision_influenced = contract.runtime_decision_influenced or guard.runtime_decision_influenced
    runtime_decision_finalized = contract.runtime_decision_finalized or guard.runtime_decision_finalized
    runtime_execution_started = contract.runtime_execution_started or guard.runtime_execution_started
    output_created = contract.output_created or guard.output_created
    semantic_binding_created = contract.semantic_binding_created or guard.semantic_binding_created
    semantic_attractor_created = contract.semantic_attractor_created or guard.semantic_attractor_created
    stable_semantic_memory_write_performed = contract.stable_semantic_memory_write_performed or guard.stable_semantic_memory_write_performed
    corpus_loaded = contract.corpus_loaded or guard.corpus_loaded
    vector_connected = contract.vector_connected or guard.vector_connected
    self_modification_performed = contract.self_modification_performed or guard.self_modification_performed

    forbidden_fields = dict(
        decision_merge_started=decision_merge_started,
        baseline_candidate_created=baseline_candidate_created,
        pressure_adjusted_candidate_created=pressure_adjusted_candidate_created,
        decision_merge_candidate_created=decision_merge_candidate_created,
        runtime_decision_influenced=runtime_decision_influenced,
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

    receipt_ready = core_ready and all_forbidden_false

    return asdict(SemanticPressureDecisionMergeBoundary20_0Receipt(
        version=VERSION,
        source_version=SOURCE_VERSION,
        source_19_7_ready=source_19_7_ready,
        source_influence_candidate_ready=influence_candidate.candidate_ready,
        source_future_runtime_decision_merge_boundary_defined=influence_candidate.future_runtime_decision_merge_boundary_defined,
        source_decision_merge_started=influence_boundary.decision_merge_started,
        source_boundary_matches_candidate=guard.source_boundary_matches_candidate,
        source_view_matches_candidate=guard.source_view_matches_candidate,
        boundary_guard_passed=guard.guard_passed,
        boundary_contract_created=guard.decision_merge_boundary_contract_created,
        boundary_contract_ready=contract.contract_ready,
        boundary_wir_projection_created=wir_projection.wir_projection_created,
        boundary_wir_projection_verified=wir_projection.wir_projection_verified,
        boundary_view_ready=view.decision_merge_boundary_20_0_ready,
        decision_merge_boundary_20_0_ready=view.decision_merge_boundary_20_0_ready,
        decision_merge_started=forbidden_fields["decision_merge_started"],
        baseline_candidate_created=forbidden_fields["baseline_candidate_created"],
        pressure_adjusted_candidate_created=forbidden_fields["pressure_adjusted_candidate_created"],
        decision_merge_candidate_created=forbidden_fields["decision_merge_candidate_created"],
        runtime_decision_influenced=forbidden_fields["runtime_decision_influenced"],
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
    receipt = generate_semantic_pressure_decision_merge_boundary_20_0_receipt()
    
    print("=" * 80)
    print("SEMANTIC PRESSURE DECISION MERGE BOUNDARY 20.0 RECEIPT")
    print("=" * 80)
    print(f"version: {receipt['version']}")
    print(f"source_version: {receipt['source_version']}")
    print(f"source_19_7_ready: {receipt['source_19_7_ready']}")
    print(f"boundary_guard_passed: {receipt['boundary_guard_passed']}")
    print(f"boundary_contract_ready: {receipt['boundary_contract_ready']}")
    print(f"boundary_wir_projection_verified: {receipt['boundary_wir_projection_verified']}")
    print(f"decision_merge_boundary_20_0_ready: {receipt['decision_merge_boundary_20_0_ready']}")
    print(f"receipt_ready: {receipt['receipt_ready']}")
    print("=" * 80)
    
    # Print forbidden summary
    print("\nFORBIDDEN FIELDS SUMMARY:")
    print("-" * 80)
    forbidden_keys = [
        "decision_merge_started",
        "baseline_candidate_created",
        "pressure_adjusted_candidate_created",
        "decision_merge_candidate_created",
        "runtime_decision_influenced",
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
