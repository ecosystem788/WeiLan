"""Semantic pressure decision adjustment for 20.2."""

from dataclasses import dataclass

from weilan.runtime.semantic_pressure_decision_baseline import (
    VERSION as DECISION_BASELINE_20_1_VERSION,
    SemanticPressureDecisionBaselineCandidate,
    SemanticPressureDecisionBaselineGuard,
    SemanticPressureDecisionBaselineView,
    SemanticPressureDecisionBaselineWirProjection,
)
from weilan.runtime.semantic_pressure_decision_merge import (
    SemanticPressureDecisionMergeBoundaryContract,
)
from weilan.runtime.semantic_pressure_influence import (
    SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_VERSION,
    SemanticPressureRuntimeInfluenceCandidate,
    SemanticPressureRuntimeInfluenceView,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

VERSION = "SEMANTIC-PRESSURE-DECISION-ADJUSTMENT-20.2"
SOURCE_VERSION = DECISION_BASELINE_20_1_VERSION
SEMANTIC_PRESSURE_DECISION_ADJUSTMENT_OPERATOR_KIND = "semantic_pressure_decision_adjustment_operator"
SEMANTIC_PRESSURE_DECISION_ADJUSTMENT_EFFECT = "semantic_pressure_decision_adjusted_candidate_only_bounded"


@dataclass(frozen=True)
class SemanticPressureDecisionAdjustmentGuard:
    source_version: str
    source_20_1_ready: bool
    source_baseline_candidate_ready: bool
    source_baseline_wir_projection_verified: bool
    source_baseline_pressure_unconsumed: bool
    source_influence_candidate_ready: bool
    source_influence_view_ready: bool
    source_influence_candidate_within_cap: bool
    source_influence_candidate_matches_baseline_lineage: bool
    baseline_score_available: bool
    pressure_signal_available: bool
    pressure_delta_cap: float
    pressure_delta: float
    pressure_delta_bounded: bool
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
class SemanticPressureAdjustedDecisionCandidate:
    version: str
    source_version: str
    pressure_adjusted_candidate_id: str
    source_baseline_candidate_id: str
    source_boundary_contract_id: str
    source_influence_candidate_id: str
    baseline_score: float
    baseline_rank: int
    pressure_signal_value: float
    pressure_read_value: float
    pressure_source_version: str
    pressure_delta_cap: float
    pressure_delta: float
    adjusted_score: float
    adjusted_rank: int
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
class SemanticPressureDecisionAdjustmentWirProjection:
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
class SemanticPressureDecisionAdjustmentView:
    version: str
    source_version: str
    guard: SemanticPressureDecisionAdjustmentGuard
    candidate: SemanticPressureAdjustedDecisionCandidate
    wir_projection: SemanticPressureDecisionAdjustmentWirProjection
    decision_adjustment_20_2_ready: bool


def build_semantic_pressure_decision_adjustment_guard(
    *,
    baseline_candidate: SemanticPressureDecisionBaselineCandidate,
    baseline_guard: SemanticPressureDecisionBaselineGuard,
    baseline_wir_projection: SemanticPressureDecisionBaselineWirProjection,
    baseline_view: SemanticPressureDecisionBaselineView,
    boundary_contract: SemanticPressureDecisionMergeBoundaryContract,
    influence_candidate: SemanticPressureRuntimeInfluenceCandidate,
    influence_view: SemanticPressureRuntimeInfluenceView,
    pressure_delta_cap: float = 0.1,
    guard_id: str = "semantic_pressure_decision_adjustment_20_2:guard",
) -> SemanticPressureDecisionAdjustmentGuard:
    """Build the decision adjustment guard from 20.1 baseline and 19.7 influence artifacts."""

    # Source 20.1 readiness checks
    source_20_1_ready = baseline_view.decision_baseline_20_1_ready
    source_baseline_candidate_ready = baseline_candidate.candidate_ready
    source_baseline_wir_projection_verified = baseline_wir_projection.wir_projection_verified

    # Check that pressure has not been consumed in baseline
    source_baseline_pressure_unconsumed = all((
        not baseline_candidate.pressure_value_consumed,
        not baseline_candidate.semantic_pressure_applied,
        not baseline_candidate.pressure_adjusted_candidate_created,
    ))

    # Source influence candidate readiness
    source_influence_candidate_ready = influence_candidate.candidate_ready
    source_influence_view_ready = influence_view.view_ready and influence_view.semantic_pressure_runtime_influence_ready
    source_influence_candidate_within_cap = influence_candidate.influence_candidate_within_cap

    # Lineage matching check
    source_influence_candidate_matches_baseline_lineage = all((
        baseline_candidate.source_influence_candidate_ref == influence_candidate.influence_candidate_id,
        boundary_contract.source_influence_candidate_id == influence_candidate.influence_candidate_id,
        influence_view.source_influence_candidate_id == influence_candidate.influence_candidate_id,
    ))

    # Baseline score availability
    baseline_score_available = baseline_candidate.baseline_score == 1.0

    # Pressure signal availability
    pressure_signal_available = influence_candidate.influence_candidate_value is not None

    # Calculate pressure delta with bounding
    pressure_signal = influence_candidate.influence_candidate_value
    raw_delta = pressure_signal - 1.0
    pressure_delta = max(-pressure_delta_cap, min(raw_delta, pressure_delta_cap))
    pressure_delta_bounded = abs(pressure_delta) <= pressure_delta_cap

    # 20.2 allows consumption of pressure value
    pressure_value_consumed = True
    semantic_pressure_applied = True
    pressure_adjusted_candidate_created = True

    # Keep forbidden operations disabled
    decision_merge_candidate_created = False
    decision_merge_started = False
    runtime_decision_finalized = False
    runtime_execution_started = False
    output_created = False
    semantic_binding_created = False
    semantic_attractor_created = False
    stable_semantic_memory_write_performed = False
    corpus_loaded = False
    vector_connected = False
    self_modification_performed = False

    # Guard pass conditions
    guard_passed = all((
        source_20_1_ready,
        source_baseline_candidate_ready,
        source_baseline_wir_projection_verified,
        source_baseline_pressure_unconsumed,
        source_influence_candidate_ready,
        source_influence_view_ready,
        source_influence_candidate_within_cap,
        source_influence_candidate_matches_baseline_lineage,
        baseline_score_available,
        pressure_signal_available,
        pressure_delta_bounded,
        pressure_value_consumed,
        semantic_pressure_applied,
        pressure_adjusted_candidate_created,
        not decision_merge_candidate_created,
        not decision_merge_started,
        not runtime_decision_finalized,
        not runtime_execution_started,
        not output_created,
        not semantic_binding_created,
        not semantic_attractor_created,
        not stable_semantic_memory_write_performed,
        not corpus_loaded,
        not vector_connected,
        not self_modification_performed,
    ))

    return SemanticPressureDecisionAdjustmentGuard(
        source_version=SOURCE_VERSION,
        source_20_1_ready=source_20_1_ready,
        source_baseline_candidate_ready=source_baseline_candidate_ready,
        source_baseline_wir_projection_verified=source_baseline_wir_projection_verified,
        source_baseline_pressure_unconsumed=source_baseline_pressure_unconsumed,
        source_influence_candidate_ready=source_influence_candidate_ready,
        source_influence_view_ready=source_influence_view_ready,
        source_influence_candidate_within_cap=source_influence_candidate_within_cap,
        source_influence_candidate_matches_baseline_lineage=source_influence_candidate_matches_baseline_lineage,
        baseline_score_available=baseline_score_available,
        pressure_signal_available=pressure_signal_available,
        pressure_delta_cap=pressure_delta_cap,
        pressure_delta=pressure_delta,
        pressure_delta_bounded=pressure_delta_bounded,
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
        guard_passed=guard_passed,
    )


def build_semantic_pressure_adjusted_decision_candidate(
    *,
    baseline_candidate: SemanticPressureDecisionBaselineCandidate,
    boundary_contract: SemanticPressureDecisionMergeBoundaryContract,
    influence_candidate: SemanticPressureRuntimeInfluenceCandidate,
    guard: SemanticPressureDecisionAdjustmentGuard,
    pressure_adjusted_candidate_id: str = "semantic_pressure_decision_adjustment_20_2:candidate",
) -> SemanticPressureAdjustedDecisionCandidate:
    """Create the pressure-adjusted decision candidate by consuming pressure signal."""

    baseline_score = baseline_candidate.baseline_score
    baseline_rank = baseline_candidate.baseline_rank
    pressure_signal_value = influence_candidate.influence_candidate_value
    pressure_read_value = influence_candidate.read_pressure_value
    pressure_source_version = SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_VERSION
    adjusted_score = baseline_score + guard.pressure_delta
    adjusted_rank = baseline_rank

    # Candidate ready conditions
    candidate_ready = all((
        guard.guard_passed,
        guard.pressure_value_consumed,
        guard.semantic_pressure_applied,
        guard.pressure_adjusted_candidate_created,
        baseline_candidate.candidate_ready,
        baseline_candidate.source_influence_candidate_ref == influence_candidate.influence_candidate_id,
        boundary_contract.source_influence_candidate_id == influence_candidate.influence_candidate_id,
        adjusted_score == baseline_score + guard.pressure_delta,
        abs(guard.pressure_delta) <= guard.pressure_delta_cap,
        not guard.decision_merge_candidate_created,
        not guard.decision_merge_started,
        not guard.runtime_decision_finalized,
        not guard.runtime_execution_started,
        not guard.output_created,
    ))

    return SemanticPressureAdjustedDecisionCandidate(
        version=VERSION,
        source_version=SOURCE_VERSION,
        pressure_adjusted_candidate_id=pressure_adjusted_candidate_id,
        source_baseline_candidate_id=baseline_candidate.baseline_candidate_id,
        source_boundary_contract_id=boundary_contract.boundary_id,
        source_influence_candidate_id=influence_candidate.influence_candidate_id,
        baseline_score=baseline_score,
        baseline_rank=baseline_rank,
        pressure_signal_value=pressure_signal_value,
        pressure_read_value=pressure_read_value,
        pressure_source_version=pressure_source_version,
        pressure_delta_cap=guard.pressure_delta_cap,
        pressure_delta=guard.pressure_delta,
        adjusted_score=adjusted_score,
        adjusted_rank=adjusted_rank,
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


def project_semantic_pressure_decision_adjustment_to_wir(
    *,
    adjusted_candidate: SemanticPressureAdjustedDecisionCandidate,
    baseline_candidate: SemanticPressureDecisionBaselineCandidate,
    influence_candidate: SemanticPressureRuntimeInfluenceCandidate,
    projection_id: str = "semantic_pressure_decision_adjustment_20_2:wir_projection",
    operator_id: str = "semantic_pressure_decision_adjustment_20_2:operator:create_adjusted_candidate",
    event_id: str = "semantic_pressure_decision_adjustment_20_2:event:adjusted_candidate_created",
    wir_guard_id: str = "semantic_pressure_decision_adjustment_20_2:guard:bounded_adjusted_candidate_only",
) -> SemanticPressureDecisionAdjustmentWirProjection:
    """Project the pressure-adjusted decision candidate to minimal WIR structure."""

    ids = {
        "adjusted_candidate": "semantic_pressure_decision_adjustment_20_2:object:adjusted_candidate",
        "baseline_candidate_ref": "semantic_pressure_decision_adjustment_20_2:object:baseline_candidate_ref",
        "influence_candidate_ref": "semantic_pressure_decision_adjustment_20_2:object:influence_candidate_ref",
    }

    state = WirState(
        objects={
            ids["adjusted_candidate"]: WirObject(
                ids["adjusted_candidate"],
                "SemanticPressureAdjustedDecisionCandidate",
                (adjusted_candidate.pressure_adjusted_candidate_id,),
                adjusted_candidate.source_baseline_candidate_id,
                (str(adjusted_candidate.adjusted_score), str(adjusted_candidate.adjusted_rank)),
            ),
            ids["baseline_candidate_ref"]: WirObject(
                ids["baseline_candidate_ref"],
                "SemanticPressureDecisionBaselineCandidateRef",
                (baseline_candidate.baseline_candidate_id,),
                adjusted_candidate.pressure_adjusted_candidate_id,
                ("baseline_candidate_ref",),
            ),
            ids["influence_candidate_ref"]: WirObject(
                ids["influence_candidate_ref"],
                "RuntimeInfluenceCandidateRef",
                (influence_candidate.influence_candidate_id,),
                adjusted_candidate.pressure_adjusted_candidate_id,
                ("influence_candidate_ref",),
            ),
        },
        relations={
            "semantic_pressure_decision_adjustment_20_2:relation:pressure_adjusted_candidate_derived_from_baseline_candidate": WirRelation(
                "semantic_pressure_decision_adjustment_20_2:relation:pressure_adjusted_candidate_derived_from_baseline_candidate",
                "pressure_adjusted_candidate_derived_from_baseline_candidate",
                ids["baseline_candidate_ref"],
                ids["adjusted_candidate"],
                1.0,
                (baseline_candidate.baseline_candidate_id,),
            ),
            "semantic_pressure_decision_adjustment_20_2:relation:pressure_adjusted_candidate_consumes_runtime_influence_candidate": WirRelation(
                "semantic_pressure_decision_adjustment_20_2:relation:pressure_adjusted_candidate_consumes_runtime_influence_candidate",
                "pressure_adjusted_candidate_consumes_runtime_influence_candidate",
                ids["influence_candidate_ref"],
                ids["adjusted_candidate"],
                1.0,
                (influence_candidate.influence_candidate_id,),
            ),
            "semantic_pressure_decision_adjustment_20_2:relation:pressure_adjusted_candidate_preserves_no_decision_merge": WirRelation(
                "semantic_pressure_decision_adjustment_20_2:relation:pressure_adjusted_candidate_preserves_no_decision_merge",
                "pressure_adjusted_candidate_preserves_no_decision_merge",
                ids["adjusted_candidate"],
                ids["baseline_candidate_ref"],
                1.0,
                ("no_decision_merge",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id,
                "adjusted_candidate_created",
                operator_id,
                (ids["baseline_candidate_ref"], ids["influence_candidate_ref"]),
                (ids["adjusted_candidate"],),
                20,
            )
        },
        operators={
            operator_id: WirOperator(
                operator_id,
                SEMANTIC_PRESSURE_DECISION_ADJUSTMENT_OPERATOR_KIND,
                ("SemanticPressureDecisionBaselineCandidateRef", "RuntimeInfluenceCandidateRef"),
                ("SemanticPressureAdjustedDecisionCandidate",),
                (wir_guard_id,),
                SEMANTIC_PRESSURE_DECISION_ADJUSTMENT_EFFECT,
            )
        },
        guards={
            wir_guard_id: WirGuard(
                wir_guard_id,
                "semantic_pressure_decision_adjustment_bounded_candidate_only_guard",
                "create bounded pressure-adjusted candidate without starting decision merge",
                adjusted_candidate.candidate_ready and not adjusted_candidate.decision_merge_started,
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
        adjusted_candidate.candidate_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )

    return SemanticPressureDecisionAdjustmentWirProjection(
        version=VERSION,
        source_candidate_id=adjusted_candidate.pressure_adjusted_candidate_id,
        wir_object_ids=ids,
        wir_relation_ids={
            "pressure_adjusted_candidate_derived_from_baseline_candidate": "semantic_pressure_decision_adjustment_20_2:relation:pressure_adjusted_candidate_derived_from_baseline_candidate",
            "pressure_adjusted_candidate_consumes_runtime_influence_candidate": "semantic_pressure_decision_adjustment_20_2:relation:pressure_adjusted_candidate_consumes_runtime_influence_candidate",
            "pressure_adjusted_candidate_preserves_no_decision_merge": "semantic_pressure_decision_adjustment_20_2:relation:pressure_adjusted_candidate_preserves_no_decision_merge",
        },
        wir_event_id=event_id if verified else "",
        wir_operator_id=operator_id if verified else "",
        wir_guard_id=wir_guard_id if verified else "",
        wir_projection_created=True,
        wir_projection_verified=verified,
    )


def build_semantic_pressure_decision_adjustment_view(
    *,
    guard: SemanticPressureDecisionAdjustmentGuard,
    candidate: SemanticPressureAdjustedDecisionCandidate,
    wir_projection: SemanticPressureDecisionAdjustmentWirProjection,
    view_id: str = "semantic_pressure_decision_adjustment_20_2:view",
) -> SemanticPressureDecisionAdjustmentView:
    """Assemble the complete decision adjustment view."""

    ready = all((
        guard.guard_passed,
        candidate.candidate_ready,
        wir_projection.wir_projection_created,
        wir_projection.wir_projection_verified,
        guard.pressure_value_consumed,
        guard.semantic_pressure_applied,
        guard.pressure_adjusted_candidate_created,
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

    return SemanticPressureDecisionAdjustmentView(
        version=VERSION,
        source_version=SOURCE_VERSION,
        guard=guard,
        candidate=candidate,
        wir_projection=wir_projection,
        decision_adjustment_20_2_ready=ready,
    )
