"""Semantic pressure decision baseline candidate for 20.1."""

from dataclasses import dataclass

from weilan.runtime.semantic_pressure_decision_merge import (
    VERSION as DECISION_MERGE_BOUNDARY_20_0_VERSION,
    SemanticPressureDecisionMergeBoundaryContract,
    SemanticPressureDecisionMergeBoundaryGuard,
    SemanticPressureDecisionMergeBoundaryView,
    SemanticPressureDecisionMergeBoundaryWirProjection,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

VERSION = "SEMANTIC-PRESSURE-DECISION-BASELINE-20.1"
SOURCE_VERSION = DECISION_MERGE_BOUNDARY_20_0_VERSION
SEMANTIC_PRESSURE_DECISION_BASELINE_OPERATOR_KIND = "semantic_pressure_decision_baseline_operator"
SEMANTIC_PRESSURE_DECISION_BASELINE_EFFECT = "semantic_pressure_decision_baseline_candidate_only_no_pressure_consumption"


@dataclass(frozen=True)
class SemanticPressureDecisionBaselineGuard:
    source_version: str
    source_20_0_ready: bool
    source_boundary_contract_ready: bool
    source_boundary_wir_projection_verified: bool
    source_decision_merge_started: bool
    source_contract_matches_view: bool
    source_wir_projection_matches_contract: bool
    baseline_candidate_created: bool
    baseline_score_created: bool
    baseline_rank_created: bool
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
    guard_passed: bool


@dataclass(frozen=True)
class SemanticPressureDecisionBaselineCandidate:
    version: str
    source_version: str
    baseline_candidate_id: str
    source_boundary_contract_id: str
    source_influence_candidate_ref: str
    baseline_mode: str
    baseline_score: float
    baseline_rank: int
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
    candidate_ready: bool


@dataclass(frozen=True)
class SemanticPressureDecisionBaselineWirProjection:
    version: str
    source_candidate_id: str
    wir_object_ids: dict
    wir_relation_ids: dict
    wir_event_id: str
    wir_operator_id: str
    wir_guard_id: str
    wir_projection_created: bool
    wir_projection_verified: bool


@dataclass(frozen=True)
class SemanticPressureDecisionBaselineView:
    version: str
    source_version: str
    guard: SemanticPressureDecisionBaselineGuard
    candidate: SemanticPressureDecisionBaselineCandidate
    wir_projection: SemanticPressureDecisionBaselineWirProjection
    decision_baseline_20_1_ready: bool


def build_semantic_pressure_decision_baseline_guard(
    *,
    contract: SemanticPressureDecisionMergeBoundaryContract,
    guard_20_0: SemanticPressureDecisionMergeBoundaryGuard,
    wir_projection_20_0: SemanticPressureDecisionMergeBoundaryWirProjection,
    view_20_0: SemanticPressureDecisionMergeBoundaryView,
    guard_id: str = "semantic_pressure_decision_baseline_20_1:guard",
) -> SemanticPressureDecisionBaselineGuard:
    """Build the decision baseline guard from 20.0 boundary artifacts."""

    source_20_0_ready = view_20_0.decision_merge_boundary_20_0_ready
    source_boundary_contract_ready = contract.contract_ready
    source_boundary_wir_projection_verified = wir_projection_20_0.wir_projection_verified
    source_decision_merge_started = contract.decision_merge_started

    # Source continuity checks
    source_contract_matches_view = view_20_0.contract.boundary_id == contract.boundary_id
    source_wir_projection_matches_contract = wir_projection_20_0.source_contract_id == contract.boundary_id

    # Guard requires: 20.0 ready, contract ready, WIR verified, matches, decision merge not started
    flags = dict(
        baseline_candidate_created=True,
        baseline_score_created=True,
        baseline_rank_created=True,
        pressure_value_consumed=False,
        semantic_pressure_applied=False,
        pressure_adjusted_candidate_created=False,
        decision_merge_candidate_created=False,
        decision_merge_started=False,
        runtime_decision_finalized=False,
        runtime_execution_started=False,
        output_created=False,
        semantic_binding_created=False,
        semantic_attractor_created=False,
        stable_semantic_memory_write_performed=False,
        corpus_loaded=False,
        vector_connected=False,
        self_modification_performed=False,
    )

    guard_passed = all((
        source_20_0_ready,
        source_boundary_contract_ready,
        source_boundary_wir_projection_verified,
        source_contract_matches_view,
        source_wir_projection_matches_contract,
        not source_decision_merge_started,
        flags["baseline_candidate_created"],
        flags["baseline_score_created"],
        flags["baseline_rank_created"],
        not flags["pressure_value_consumed"],
        not flags["semantic_pressure_applied"],
        not flags["pressure_adjusted_candidate_created"],
        not flags["decision_merge_candidate_created"],
        not flags["decision_merge_started"],
        not flags["runtime_decision_finalized"],
        not flags["runtime_execution_started"],
        not flags["output_created"],
        not flags["semantic_binding_created"],
        not flags["semantic_attractor_created"],
        not flags["stable_semantic_memory_write_performed"],
        not flags["corpus_loaded"],
        not flags["vector_connected"],
        not flags["self_modification_performed"],
    ))

    return SemanticPressureDecisionBaselineGuard(
        source_version=SOURCE_VERSION,
        source_20_0_ready=source_20_0_ready,
        source_boundary_contract_ready=source_boundary_contract_ready,
        source_boundary_wir_projection_verified=source_boundary_wir_projection_verified,
        source_decision_merge_started=source_decision_merge_started,
        source_contract_matches_view=source_contract_matches_view,
        source_wir_projection_matches_contract=source_wir_projection_matches_contract,
        guard_passed=guard_passed,
        **flags,
    )


def build_semantic_pressure_decision_baseline_candidate(
    *,
    contract: SemanticPressureDecisionMergeBoundaryContract,
    guard: SemanticPressureDecisionBaselineGuard,
    baseline_candidate_id: str = "semantic_pressure_decision_baseline_20_1:candidate",
) -> SemanticPressureDecisionBaselineCandidate:
    """Create the baseline decision candidate without consuming pressure value."""

    baseline_mode = "boundary_preserving_baseline"
    baseline_score = 1.0
    baseline_rank = 0

    candidate_ready = all((
        guard.guard_passed,
        guard.baseline_candidate_created,
        guard.baseline_score_created,
        guard.baseline_rank_created,
        baseline_score == 1.0,
        baseline_rank == 0,
        not guard.pressure_value_consumed,
        not guard.semantic_pressure_applied,
        not guard.decision_merge_started,
    ))

    return SemanticPressureDecisionBaselineCandidate(
        version=VERSION,
        source_version=SOURCE_VERSION,
        baseline_candidate_id=baseline_candidate_id,
        source_boundary_contract_id=contract.boundary_id,
        source_influence_candidate_ref=contract.source_influence_candidate_id,
        baseline_mode=baseline_mode,
        baseline_score=baseline_score,
        baseline_rank=baseline_rank,
        pressure_value_consumed=guard.pressure_value_consumed,
        semantic_pressure_applied=guard.semantic_pressure_applied,
        pressure_adjusted_candidate_created=guard.pressure_adjusted_candidate_created,
        decision_merge_candidate_created=guard.decision_merge_candidate_created,
        decision_merge_started=guard.decision_merge_started,
        runtime_decision_finalized=guard.runtime_decision_finalized,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        stable_semantic_memory_write_performed=guard.stable_semantic_memory_write_performed,
        corpus_loaded=guard.corpus_loaded,
        vector_connected=guard.vector_connected,
        self_modification_performed=guard.self_modification_performed,
        candidate_ready=candidate_ready,
    )


def project_semantic_pressure_decision_baseline_to_wir(
    *,
    baseline_candidate: SemanticPressureDecisionBaselineCandidate,
    contract: SemanticPressureDecisionMergeBoundaryContract,
    projection_id: str = "semantic_pressure_decision_baseline_20_1:wir_projection",
    operator_id: str = "semantic_pressure_decision_baseline_20_1:operator:create_baseline_candidate",
    event_id: str = "semantic_pressure_decision_baseline_20_1:event:baseline_candidate_created",
    wir_guard_id: str = "semantic_pressure_decision_baseline_20_1:guard:no_pressure_consumption",
) -> SemanticPressureDecisionBaselineWirProjection:
    """Project the baseline decision candidate to minimal WIR structure."""

    ids = {
        "baseline_candidate": "semantic_pressure_decision_baseline_20_1:object:baseline_candidate",
        "boundary_contract_ref": "semantic_pressure_decision_baseline_20_1:object:boundary_contract_ref",
        "baseline_score_ref": "semantic_pressure_decision_baseline_20_1:object:baseline_score_ref",
    }

    state = WirState(
        objects={
            ids["baseline_candidate"]: WirObject(
                ids["baseline_candidate"],
                "SemanticPressureDecisionBaselineCandidate",
                (baseline_candidate.baseline_candidate_id,),
                baseline_candidate.source_boundary_contract_id,
                (baseline_candidate.baseline_mode, str(baseline_candidate.baseline_score)),
            ),
            ids["boundary_contract_ref"]: WirObject(
                ids["boundary_contract_ref"],
                "DecisionMergeBoundaryContractRef",
                (contract.boundary_id,),
                baseline_candidate.baseline_candidate_id,
                ("boundary_contract_ref",),
            ),
            ids["baseline_score_ref"]: WirObject(
                ids["baseline_score_ref"],
                "BaselineScoreRef",
                (str(baseline_candidate.baseline_score),),
                baseline_candidate.baseline_candidate_id,
                ("baseline_score", str(baseline_candidate.baseline_rank)),
            ),
        },
        relations={
            "semantic_pressure_decision_baseline_20_1:relation:baseline_candidate_derived_from_boundary_contract": WirRelation(
                "semantic_pressure_decision_baseline_20_1:relation:baseline_candidate_derived_from_boundary_contract",
                "baseline_candidate_derived_from_boundary_contract",
                ids["boundary_contract_ref"],
                ids["baseline_candidate"],
                1.0,
                (contract.boundary_id,),
            ),
            "semantic_pressure_decision_baseline_20_1:relation:baseline_candidate_does_not_consume_pressure_value": WirRelation(
                "semantic_pressure_decision_baseline_20_1:relation:baseline_candidate_does_not_consume_pressure_value",
                "baseline_candidate_does_not_consume_pressure_value",
                ids["baseline_candidate"],
                ids["baseline_score_ref"],
                1.0,
                ("no_pressure_consumption",),
            ),
            "semantic_pressure_decision_baseline_20_1:relation:baseline_candidate_preserves_no_decision_merge": WirRelation(
                "semantic_pressure_decision_baseline_20_1:relation:baseline_candidate_preserves_no_decision_merge",
                "baseline_candidate_preserves_no_decision_merge",
                ids["baseline_candidate"],
                ids["boundary_contract_ref"],
                1.0,
                ("decision_merge_not_started",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id,
                "baseline_candidate_created",
                operator_id,
                (ids["boundary_contract_ref"],),
                (ids["baseline_candidate"], ids["baseline_score_ref"]),
                20,
            )
        },
        operators={
            operator_id: WirOperator(
                operator_id,
                SEMANTIC_PRESSURE_DECISION_BASELINE_OPERATOR_KIND,
                ("DecisionMergeBoundaryContractRef",),
                ("SemanticPressureDecisionBaselineCandidate", "BaselineScoreRef"),
                (wir_guard_id,),
                SEMANTIC_PRESSURE_DECISION_BASELINE_EFFECT,
            )
        },
        guards={
            wir_guard_id: WirGuard(
                wir_guard_id,
                "semantic_pressure_decision_baseline_no_pressure_consumption_guard",
                "create baseline candidate without consuming pressure value or starting decision merge",
                baseline_candidate.candidate_ready and not baseline_candidate.pressure_value_consumed,
            )
        },
    )

    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=VERSION)
    dump_result = verifier.verify_minimal_dump(dump)

    expected_object_count = 3
    expected_relation_count = 3

    dump_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )

    verified = bool(
        baseline_candidate.candidate_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )

    return SemanticPressureDecisionBaselineWirProjection(
        version=VERSION,
        source_candidate_id=baseline_candidate.baseline_candidate_id,
        wir_object_ids=ids,
        wir_relation_ids={
            "baseline_candidate_derived_from_boundary_contract": "semantic_pressure_decision_baseline_20_1:relation:baseline_candidate_derived_from_boundary_contract",
            "baseline_candidate_does_not_consume_pressure_value": "semantic_pressure_decision_baseline_20_1:relation:baseline_candidate_does_not_consume_pressure_value",
            "baseline_candidate_preserves_no_decision_merge": "semantic_pressure_decision_baseline_20_1:relation:baseline_candidate_preserves_no_decision_merge",
        },
        wir_event_id=event_id if verified else "",
        wir_operator_id=operator_id if verified else "",
        wir_guard_id=wir_guard_id if verified else "",
        wir_projection_created=True,
        wir_projection_verified=verified,
    )


def build_semantic_pressure_decision_baseline_view(
    *,
    guard: SemanticPressureDecisionBaselineGuard,
    candidate: SemanticPressureDecisionBaselineCandidate,
    wir_projection: SemanticPressureDecisionBaselineWirProjection,
    view_id: str = "semantic_pressure_decision_baseline_20_1:view",
) -> SemanticPressureDecisionBaselineView:
    """Assemble the complete decision baseline view."""

    ready = all((
        guard.guard_passed,
        candidate.candidate_ready,
        wir_projection.wir_projection_created,
        wir_projection.wir_projection_verified,
        guard.source_20_0_ready,
        guard.source_boundary_contract_ready,
        guard.source_boundary_wir_projection_verified,
        guard.source_contract_matches_view,
        guard.source_wir_projection_matches_contract,
        not guard.source_decision_merge_started,
        not candidate.pressure_value_consumed,
        not candidate.semantic_pressure_applied,
        not candidate.pressure_adjusted_candidate_created,
        not candidate.decision_merge_candidate_created,
        not candidate.decision_merge_started,
        not candidate.runtime_decision_finalized,
        not candidate.runtime_execution_started,
        not candidate.output_created,
        not candidate.semantic_binding_created,
        not candidate.semantic_attractor_created,
        not candidate.stable_semantic_memory_write_performed,
        not candidate.corpus_loaded,
        not candidate.vector_connected,
        not candidate.self_modification_performed,
    ))

    return SemanticPressureDecisionBaselineView(
        version=VERSION,
        source_version=SOURCE_VERSION,
        guard=guard,
        candidate=candidate,
        wir_projection=wir_projection,
        decision_baseline_20_1_ready=ready,
    )
