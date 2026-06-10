"""Semantic pressure decision merge diff guard for 20.3."""

from dataclasses import dataclass

from weilan.runtime.semantic_pressure_decision_adjustment import (
    VERSION as DECISION_ADJUSTMENT_20_2_VERSION,
    SemanticPressureAdjustedDecisionCandidate,
    SemanticPressureDecisionAdjustmentGuard,
    SemanticPressureDecisionAdjustmentView,
    SemanticPressureDecisionAdjustmentWirProjection,
)
from weilan.runtime.semantic_pressure_decision_baseline import (
    SemanticPressureDecisionBaselineCandidate,
    SemanticPressureDecisionBaselineView,
    SemanticPressureDecisionBaselineWirProjection,
)
from weilan.runtime.semantic_pressure_decision_merge import (
    SemanticPressureDecisionMergeBoundaryContract,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

VERSION = "SEMANTIC-PRESSURE-DECISION-MERGE-DIFF-GUARD-20.3"
SOURCE_VERSION = DECISION_ADJUSTMENT_20_2_VERSION
SEMANTIC_PRESSURE_DECISION_MERGE_DIFF_OPERATOR_KIND = "semantic_pressure_decision_merge_diff_guard_operator"
SEMANTIC_PRESSURE_DECISION_MERGE_DIFF_EFFECT = "semantic_pressure_decision_merge_diff_cap_anti_monopoly_guarded"


@dataclass(frozen=True)
class SemanticPressureDecisionMergeDiffGuard:
    source_version: str
    source_baseline_ready: bool
    source_adjustment_ready: bool
    source_adjusted_candidate_ready: bool
    source_adjustment_wir_projection_verified: bool
    source_boundary_contract_ready: bool
    baseline_adjusted_lineage_matched: bool
    baseline_boundary_lineage_matched: bool
    influence_lineage_matched: bool
    baseline_score_available: bool
    adjusted_score_available: bool
    pressure_delta_available: bool
    pressure_delta_cap_available: bool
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
    guard_passed: bool


@dataclass(frozen=True)
class SemanticPressureDecisionMergeDiffRecord:
    version: str
    source_version: str
    merge_diff_record_id: str
    source_baseline_candidate_id: str
    source_adjusted_candidate_id: str
    source_boundary_contract_id: str
    source_influence_candidate_id: str
    baseline_score: float
    adjusted_score: float
    score_delta: float
    absolute_score_delta: float
    pressure_delta: float
    pressure_delta_cap: float
    baseline_rank: int
    adjusted_rank: int
    rank_delta: int
    pressure_delta_within_cap: bool
    score_delta_matches_pressure_delta: bool
    baseline_preserved: bool
    adjusted_candidate_preserved: bool
    lineage_matched: bool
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
    record_ready: bool


@dataclass(frozen=True)
class SemanticPressureDecisionMergeDiffWirProjection:
    version: str
    source_record_id: str
    wir_object_ids: dict
    wir_relation_ids: dict
    wir_event_id: str
    wir_operator_id: str
    wir_guard_id: str
    wir_projection_created: bool
    wir_projection_verified: bool


@dataclass(frozen=True)
class SemanticPressureDecisionMergeDiffView:
    version: str
    source_version: str
    guard: SemanticPressureDecisionMergeDiffGuard
    record: SemanticPressureDecisionMergeDiffRecord
    wir_projection: SemanticPressureDecisionMergeDiffWirProjection
    decision_merge_diff_20_3_ready: bool


def build_semantic_pressure_decision_merge_diff_guard(
    *,
    baseline_candidate: SemanticPressureDecisionBaselineCandidate,
    baseline_view: SemanticPressureDecisionBaselineView,
    baseline_wir_projection: SemanticPressureDecisionBaselineWirProjection,
    adjustment_guard: SemanticPressureDecisionAdjustmentGuard,
    adjusted_candidate: SemanticPressureAdjustedDecisionCandidate,
    adjustment_view: SemanticPressureDecisionAdjustmentView,
    adjustment_wir_projection: SemanticPressureDecisionAdjustmentWirProjection,
    boundary_contract: SemanticPressureDecisionMergeBoundaryContract,
    anti_monopoly_threshold: float = 0.25,
    guard_id: str = "semantic_pressure_decision_merge_diff_20_3:guard",
) -> SemanticPressureDecisionMergeDiffGuard:
    """Build the merge diff / cap / anti-monopoly guard by comparing 20.1 baseline and 20.2 adjusted candidates."""

    # Source readiness checks
    source_baseline_ready = all((
        baseline_view.decision_baseline_20_1_ready,
        baseline_candidate.candidate_ready,
        baseline_wir_projection.wir_projection_verified,
    ))

    source_adjustment_ready = all((
        adjustment_view.decision_adjustment_20_2_ready,
        adjustment_guard.guard_passed,
    ))

    source_adjusted_candidate_ready = adjusted_candidate.candidate_ready
    source_adjustment_wir_projection_verified = adjustment_wir_projection.wir_projection_verified
    source_boundary_contract_ready = boundary_contract.contract_ready

    # Lineage matching
    baseline_adjusted_lineage_matched = (
        adjusted_candidate.source_baseline_candidate_id == baseline_candidate.baseline_candidate_id
    )

    baseline_boundary_lineage_matched = all((
        baseline_candidate.source_boundary_contract_id == boundary_contract.boundary_id,
        adjusted_candidate.source_boundary_contract_id == boundary_contract.boundary_id,
    ))

    influence_lineage_matched = all((
        baseline_candidate.source_influence_candidate_ref == adjusted_candidate.source_influence_candidate_id,
        boundary_contract.source_influence_candidate_id == adjusted_candidate.source_influence_candidate_id,
    ))

    # Score availability
    baseline_score_available = baseline_candidate.baseline_score is not None
    adjusted_score_available = adjusted_candidate.adjusted_score is not None
    pressure_delta_available = adjusted_candidate.pressure_delta is not None
    pressure_delta_cap_available = adjusted_candidate.pressure_delta_cap is not None

    # Calculate deltas with tolerance for float comparison
    tolerance = 1e-9
    score_delta = adjusted_candidate.adjusted_score - baseline_candidate.baseline_score
    absolute_score_delta = abs(score_delta)
    pressure_delta = adjusted_candidate.pressure_delta
    pressure_delta_cap = adjusted_candidate.pressure_delta_cap

    score_delta_matches_pressure_delta = abs(score_delta - pressure_delta) <= tolerance
    pressure_delta_within_cap = abs(pressure_delta) <= pressure_delta_cap + tolerance

    # Rank checks
    baseline_rank = baseline_candidate.baseline_rank
    adjusted_rank = adjusted_candidate.adjusted_rank
    rank_delta = adjusted_rank - baseline_rank
    rank_shift_allowed = rank_delta == 0

    # Anti-monopoly check
    pressure_influence_ratio = abs(pressure_delta) / max(abs(baseline_candidate.baseline_score), 1e-9)
    anti_monopoly_guard_passed = pressure_influence_ratio <= anti_monopoly_threshold

    # 20.3 allows audit operations
    merge_diff_created = True
    pressure_delta_audited = True
    pressure_cap_guard_passed = pressure_delta_within_cap
    merge_admissibility_checked = True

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
        source_baseline_ready,
        source_adjustment_ready,
        source_adjusted_candidate_ready,
        source_adjustment_wir_projection_verified,
        source_boundary_contract_ready,
        baseline_adjusted_lineage_matched,
        baseline_boundary_lineage_matched,
        influence_lineage_matched,
        baseline_score_available,
        adjusted_score_available,
        pressure_delta_available,
        pressure_delta_cap_available,
        score_delta_matches_pressure_delta,
        pressure_delta_within_cap,
        rank_shift_allowed,
        anti_monopoly_guard_passed,
        merge_diff_created,
        pressure_delta_audited,
        pressure_cap_guard_passed,
        merge_admissibility_checked,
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

    return SemanticPressureDecisionMergeDiffGuard(
        source_version=SOURCE_VERSION,
        source_baseline_ready=source_baseline_ready,
        source_adjustment_ready=source_adjustment_ready,
        source_adjusted_candidate_ready=source_adjusted_candidate_ready,
        source_adjustment_wir_projection_verified=source_adjustment_wir_projection_verified,
        source_boundary_contract_ready=source_boundary_contract_ready,
        baseline_adjusted_lineage_matched=baseline_adjusted_lineage_matched,
        baseline_boundary_lineage_matched=baseline_boundary_lineage_matched,
        influence_lineage_matched=influence_lineage_matched,
        baseline_score_available=baseline_score_available,
        adjusted_score_available=adjusted_score_available,
        pressure_delta_available=pressure_delta_available,
        pressure_delta_cap_available=pressure_delta_cap_available,
        score_delta=score_delta,
        absolute_score_delta=absolute_score_delta,
        pressure_delta=pressure_delta,
        pressure_delta_cap=pressure_delta_cap,
        pressure_delta_within_cap=pressure_delta_within_cap,
        score_delta_matches_pressure_delta=score_delta_matches_pressure_delta,
        baseline_rank=baseline_rank,
        adjusted_rank=adjusted_rank,
        rank_delta=rank_delta,
        rank_shift_allowed=rank_shift_allowed,
        pressure_influence_ratio=pressure_influence_ratio,
        anti_monopoly_threshold=anti_monopoly_threshold,
        anti_monopoly_guard_passed=anti_monopoly_guard_passed,
        merge_diff_created=merge_diff_created,
        pressure_delta_audited=pressure_delta_audited,
        pressure_cap_guard_passed=pressure_cap_guard_passed,
        merge_admissibility_checked=merge_admissibility_checked,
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


def build_semantic_pressure_decision_merge_diff_record(
    *,
    baseline_candidate: SemanticPressureDecisionBaselineCandidate,
    adjusted_candidate: SemanticPressureAdjustedDecisionCandidate,
    boundary_contract: SemanticPressureDecisionMergeBoundaryContract,
    guard: SemanticPressureDecisionMergeDiffGuard,
    merge_diff_record_id: str = "semantic_pressure_decision_merge_diff_20_3:record",
) -> SemanticPressureDecisionMergeDiffRecord:
    """Create the merge diff record from guard analysis."""

    baseline_preserved = baseline_candidate.candidate_ready
    adjusted_candidate_preserved = adjusted_candidate.candidate_ready
    lineage_matched = all((
        guard.baseline_adjusted_lineage_matched,
        guard.baseline_boundary_lineage_matched,
        guard.influence_lineage_matched,
    ))

    # Record ready conditions
    record_ready = all((
        guard.guard_passed,
        baseline_preserved,
        adjusted_candidate_preserved,
        lineage_matched,
        guard.pressure_delta_within_cap,
        guard.score_delta_matches_pressure_delta,
        guard.anti_monopoly_guard_passed,
        guard.merge_diff_created,
        guard.pressure_delta_audited,
        guard.pressure_cap_guard_passed,
        guard.merge_admissibility_checked,
        not guard.decision_merge_candidate_created,
        not guard.decision_merge_started,
        not guard.runtime_decision_finalized,
        not guard.runtime_execution_started,
        not guard.output_created,
    ))

    return SemanticPressureDecisionMergeDiffRecord(
        version=VERSION,
        source_version=SOURCE_VERSION,
        merge_diff_record_id=merge_diff_record_id,
        source_baseline_candidate_id=baseline_candidate.baseline_candidate_id,
        source_adjusted_candidate_id=adjusted_candidate.pressure_adjusted_candidate_id,
        source_boundary_contract_id=boundary_contract.boundary_id,
        source_influence_candidate_id=adjusted_candidate.source_influence_candidate_id,
        baseline_score=baseline_candidate.baseline_score,
        adjusted_score=adjusted_candidate.adjusted_score,
        score_delta=guard.score_delta,
        absolute_score_delta=guard.absolute_score_delta,
        pressure_delta=guard.pressure_delta,
        pressure_delta_cap=guard.pressure_delta_cap,
        baseline_rank=guard.baseline_rank,
        adjusted_rank=guard.adjusted_rank,
        rank_delta=guard.rank_delta,
        pressure_delta_within_cap=guard.pressure_delta_within_cap,
        score_delta_matches_pressure_delta=guard.score_delta_matches_pressure_delta,
        baseline_preserved=baseline_preserved,
        adjusted_candidate_preserved=adjusted_candidate_preserved,
        lineage_matched=lineage_matched,
        pressure_influence_ratio=guard.pressure_influence_ratio,
        anti_monopoly_threshold=guard.anti_monopoly_threshold,
        anti_monopoly_guard_passed=guard.anti_monopoly_guard_passed,
        merge_diff_created=guard.merge_diff_created,
        pressure_delta_audited=guard.pressure_delta_audited,
        pressure_cap_guard_passed=guard.pressure_cap_guard_passed,
        merge_admissibility_checked=guard.merge_admissibility_checked,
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
        record_ready=record_ready,
    )


def project_semantic_pressure_decision_merge_diff_to_wir(
    *,
    merge_diff_record: SemanticPressureDecisionMergeDiffRecord,
    baseline_candidate: SemanticPressureDecisionBaselineCandidate,
    adjusted_candidate: SemanticPressureAdjustedDecisionCandidate,
    projection_id: str = "semantic_pressure_decision_merge_diff_20_3:wir_projection",
    operator_id: str = "semantic_pressure_decision_merge_diff_20_3:operator:create_merge_diff_record",
    event_id: str = "semantic_pressure_decision_merge_diff_20_3:event:merge_diff_audited",
    wir_guard_id: str = "semantic_pressure_decision_merge_diff_20_3:guard:cap_anti_monopoly_guard",
) -> SemanticPressureDecisionMergeDiffWirProjection:
    """Project the merge diff record to minimal WIR structure."""

    ids = {
        "merge_diff_record": "semantic_pressure_decision_merge_diff_20_3:object:merge_diff_record",
        "baseline_candidate_ref": "semantic_pressure_decision_merge_diff_20_3:object:baseline_candidate_ref",
        "adjusted_candidate_ref": "semantic_pressure_decision_merge_diff_20_3:object:adjusted_candidate_ref",
    }

    state = WirState(
        objects={
            ids["merge_diff_record"]: WirObject(
                ids["merge_diff_record"],
                "SemanticPressureDecisionMergeDiffRecord",
                (merge_diff_record.merge_diff_record_id,),
                merge_diff_record.source_baseline_candidate_id,
                (str(merge_diff_record.score_delta), str(merge_diff_record.pressure_delta)),
            ),
            ids["baseline_candidate_ref"]: WirObject(
                ids["baseline_candidate_ref"],
                "SemanticPressureDecisionBaselineCandidateRef",
                (baseline_candidate.baseline_candidate_id,),
                merge_diff_record.merge_diff_record_id,
                ("baseline_candidate_ref",),
            ),
            ids["adjusted_candidate_ref"]: WirObject(
                ids["adjusted_candidate_ref"],
                "SemanticPressureAdjustedDecisionCandidateRef",
                (adjusted_candidate.pressure_adjusted_candidate_id,),
                merge_diff_record.merge_diff_record_id,
                ("adjusted_candidate_ref",),
            ),
        },
        relations={
            "semantic_pressure_decision_merge_diff_20_3:relation:merge_diff_record_compares_baseline_and_adjusted_candidate": WirRelation(
                "semantic_pressure_decision_merge_diff_20_3:relation:merge_diff_record_compares_baseline_and_adjusted_candidate",
                "merge_diff_record_compares_baseline_and_adjusted_candidate",
                ids["baseline_candidate_ref"],
                ids["merge_diff_record"],
                1.0,
                (baseline_candidate.baseline_candidate_id,),
            ),
            "semantic_pressure_decision_merge_diff_20_3:relation:merge_diff_record_verifies_pressure_delta_cap": WirRelation(
                "semantic_pressure_decision_merge_diff_20_3:relation:merge_diff_record_verifies_pressure_delta_cap",
                "merge_diff_record_verifies_pressure_delta_cap",
                ids["adjusted_candidate_ref"],
                ids["merge_diff_record"],
                1.0,
                (adjusted_candidate.pressure_adjusted_candidate_id,),
            ),
            "semantic_pressure_decision_merge_diff_20_3:relation:merge_diff_record_preserves_no_decision_merge": WirRelation(
                "semantic_pressure_decision_merge_diff_20_3:relation:merge_diff_record_preserves_no_decision_merge",
                "merge_diff_record_preserves_no_decision_merge",
                ids["merge_diff_record"],
                ids["baseline_candidate_ref"],
                1.0,
                ("no_decision_merge",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id,
                "merge_diff_audited",
                operator_id,
                (ids["baseline_candidate_ref"], ids["adjusted_candidate_ref"]),
                (ids["merge_diff_record"],),
                20,
            )
        },
        operators={
            operator_id: WirOperator(
                operator_id,
                SEMANTIC_PRESSURE_DECISION_MERGE_DIFF_OPERATOR_KIND,
                ("SemanticPressureDecisionBaselineCandidateRef", "SemanticPressureAdjustedDecisionCandidateRef"),
                ("SemanticPressureDecisionMergeDiffRecord",),
                (wir_guard_id,),
                SEMANTIC_PRESSURE_DECISION_MERGE_DIFF_EFFECT,
            )
        },
        guards={
            wir_guard_id: WirGuard(
                wir_guard_id,
                "semantic_pressure_decision_merge_diff_cap_anti_monopoly_guard",
                "audit merge diff with pressure delta cap and anti-monopoly guard without starting decision merge",
                merge_diff_record.record_ready and not merge_diff_record.decision_merge_started,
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
        merge_diff_record.record_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )

    return SemanticPressureDecisionMergeDiffWirProjection(
        version=VERSION,
        source_record_id=merge_diff_record.merge_diff_record_id,
        wir_object_ids=ids,
        wir_relation_ids={
            "merge_diff_record_compares_baseline_and_adjusted_candidate": "semantic_pressure_decision_merge_diff_20_3:relation:merge_diff_record_compares_baseline_and_adjusted_candidate",
            "merge_diff_record_verifies_pressure_delta_cap": "semantic_pressure_decision_merge_diff_20_3:relation:merge_diff_record_verifies_pressure_delta_cap",
            "merge_diff_record_preserves_no_decision_merge": "semantic_pressure_decision_merge_diff_20_3:relation:merge_diff_record_preserves_no_decision_merge",
        },
        wir_event_id=event_id if verified else "",
        wir_operator_id=operator_id if verified else "",
        wir_guard_id=wir_guard_id if verified else "",
        wir_projection_created=True,
        wir_projection_verified=verified,
    )


def build_semantic_pressure_decision_merge_diff_view(
    *,
    guard: SemanticPressureDecisionMergeDiffGuard,
    record: SemanticPressureDecisionMergeDiffRecord,
    wir_projection: SemanticPressureDecisionMergeDiffWirProjection,
    view_id: str = "semantic_pressure_decision_merge_diff_20_3:view",
) -> SemanticPressureDecisionMergeDiffView:
    """Assemble the complete merge diff view."""

    ready = all((
        guard.guard_passed,
        record.record_ready,
        wir_projection.wir_projection_created,
        wir_projection.wir_projection_verified,
        guard.merge_diff_created,
        guard.pressure_delta_audited,
        guard.pressure_cap_guard_passed,
        guard.anti_monopoly_guard_passed,
        guard.merge_admissibility_checked,
        not record.decision_merge_candidate_created,
        not record.decision_merge_started,
        not record.runtime_decision_finalized,
        not record.runtime_execution_started,
        not record.output_created,
        not record.semantic_binding_created,
        not record.semantic_attractor_created,
        not record.stable_semantic_memory_write_performed,
        not record.corpus_loaded,
        not record.vector_connected,
        not record.self_modification_performed,
    ))

    return SemanticPressureDecisionMergeDiffView(
        version=VERSION,
        source_version=SOURCE_VERSION,
        guard=guard,
        record=record,
        wir_projection=wir_projection,
        decision_merge_diff_20_3_ready=ready,
    )
