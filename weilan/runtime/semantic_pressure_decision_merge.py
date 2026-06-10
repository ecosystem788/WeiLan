"""Semantic pressure decision merge boundary for 20.0."""

from dataclasses import dataclass

from weilan.runtime.semantic_pressure_influence import (
    SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_VERSION,
    SemanticPressureRuntimeInfluenceBoundary,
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

VERSION = "SEMANTIC-PRESSURE-DECISION-MERGE-BOUNDARY-20.0"
SOURCE_VERSION = SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_VERSION
SEMANTIC_PRESSURE_DECISION_MERGE_BOUNDARY_OPERATOR_KIND = "semantic_pressure_decision_merge_boundary_operator"
SEMANTIC_PRESSURE_DECISION_MERGE_BOUNDARY_EFFECT = "semantic_pressure_decision_merge_boundary_contract_only"


@dataclass(frozen=True)
class SemanticPressureDecisionMergeBoundaryGuard:
    source_version: str
    source_influence_candidate_ready: bool
    source_future_runtime_decision_merge_boundary_defined: bool
    source_decision_merge_started: bool
    influence_boundary_ready: bool
    influence_view_ready: bool
    influence_view_semantic_pressure_runtime_influence_ready: bool
    source_boundary_matches_candidate: bool
    source_view_matches_candidate: bool
    decision_merge_boundary_contract_created: bool
    decision_merge_boundary_wir_projection_allowed: bool
    decision_merge_candidate_created: bool
    baseline_candidate_created: bool
    pressure_adjusted_candidate_created: bool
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
    guard_passed: bool


@dataclass(frozen=True)
class SemanticPressureDecisionMergeBoundaryContract:
    version: str
    source_version: str
    source_influence_candidate_id: str
    source_runtime_read_ref: str
    source_semantic_pressure_candidate_ref: str
    boundary_id: str
    boundary_kind: str
    payload_ref_only: bool
    append_only: bool
    decision_merge_boundary_contract_created: bool
    decision_merge_started: bool
    decision_merge_candidate_created: bool
    baseline_candidate_created: bool
    pressure_adjusted_candidate_created: bool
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
    contract_ready: bool


@dataclass(frozen=True)
class SemanticPressureDecisionMergeBoundaryWirProjection:
    version: str
    source_contract_id: str
    wir_object_ids: dict
    wir_relation_ids: dict
    wir_event_id: str
    wir_operator_id: str
    wir_guard_id: str
    wir_projection_created: bool
    wir_projection_verified: bool


@dataclass(frozen=True)
class SemanticPressureDecisionMergeBoundaryView:
    version: str
    source_version: str
    contract: SemanticPressureDecisionMergeBoundaryContract
    guard: SemanticPressureDecisionMergeBoundaryGuard
    wir_projection: SemanticPressureDecisionMergeBoundaryWirProjection
    decision_merge_boundary_20_0_ready: bool


def build_semantic_pressure_decision_merge_boundary_guard(
    *,
    influence_candidate: SemanticPressureRuntimeInfluenceCandidate,
    influence_boundary: SemanticPressureRuntimeInfluenceBoundary,
    influence_view: SemanticPressureRuntimeInfluenceView,
    guard_id: str = "semantic_pressure_decision_merge_boundary_20_0:guard",
) -> SemanticPressureDecisionMergeBoundaryGuard:
    """Build the decision merge boundary guard from 19.7 influence artifacts."""
    
    source_influence_candidate_ready = influence_candidate.candidate_ready
    source_future_runtime_decision_merge_boundary_defined = (
        influence_candidate.future_runtime_decision_merge_boundary_defined
    )
    source_decision_merge_started = influence_boundary.decision_merge_started
    
    # Formal consumption of influence_view
    influence_boundary_ready = influence_boundary.boundary_ready
    influence_view_ready = influence_view.view_ready
    influence_view_semantic_pressure_runtime_influence_ready = (
        influence_view.semantic_pressure_runtime_influence_ready
    )
    
    # Source continuity checks
    source_boundary_matches_candidate = (
        influence_boundary.source_influence_candidate_id == influence_candidate.influence_candidate_id
    )
    source_view_matches_candidate = (
        influence_view.source_influence_candidate_id == influence_candidate.influence_candidate_id
    )
    
    # Guard requires: candidate ready, future boundary defined, boundary ready, view ready, decision merge not started
    flags = dict(
        decision_merge_boundary_contract_created=True,
        decision_merge_boundary_wir_projection_allowed=True,
        decision_merge_candidate_created=False,
        baseline_candidate_created=False,
        pressure_adjusted_candidate_created=False,
        runtime_decision_influenced=False,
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
        source_influence_candidate_ready,
        source_future_runtime_decision_merge_boundary_defined,
        influence_boundary_ready,
        influence_view_ready,
        influence_view_semantic_pressure_runtime_influence_ready,
        source_boundary_matches_candidate,
        source_view_matches_candidate,
        not source_decision_merge_started,
        influence_view.future_runtime_decision_merge_boundary_defined,
        not influence_view.runtime_decision_influenced,
        not influence_view.runtime_decision_finalized,
        not influence_view.runtime_execution_started,
        not influence_view.output_created,
        flags["decision_merge_boundary_contract_created"],
        flags["decision_merge_boundary_wir_projection_allowed"],
        not flags["decision_merge_candidate_created"],
        not flags["baseline_candidate_created"],
        not flags["pressure_adjusted_candidate_created"],
        not flags["runtime_decision_influenced"],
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
    
    return SemanticPressureDecisionMergeBoundaryGuard(
        source_version=SOURCE_VERSION,
        source_influence_candidate_ready=source_influence_candidate_ready,
        source_future_runtime_decision_merge_boundary_defined=source_future_runtime_decision_merge_boundary_defined,
        source_decision_merge_started=source_decision_merge_started,
        influence_boundary_ready=influence_boundary_ready,
        influence_view_ready=influence_view_ready,
        influence_view_semantic_pressure_runtime_influence_ready=influence_view_semantic_pressure_runtime_influence_ready,
        source_boundary_matches_candidate=source_boundary_matches_candidate,
        source_view_matches_candidate=source_view_matches_candidate,
        guard_passed=guard_passed,
        **flags,
    )


def build_semantic_pressure_decision_merge_boundary_contract(
    *,
    influence_candidate: SemanticPressureRuntimeInfluenceCandidate,
    guard: SemanticPressureDecisionMergeBoundaryGuard,
    boundary_id: str = "semantic_pressure_decision_merge_boundary_20_0:contract",
) -> SemanticPressureDecisionMergeBoundaryContract:
    """Create the decision merge boundary contract."""
    
    boundary_kind = "semantic_pressure_decision_merge_boundary_contract_only"
    decision_merge_started = False
    
    contract_ready = all((
        guard.guard_passed,
        guard.source_influence_candidate_ready,
        guard.source_future_runtime_decision_merge_boundary_defined,
        not guard.source_decision_merge_started,
        not decision_merge_started,
        guard.decision_merge_boundary_contract_created,
        not guard.decision_merge_candidate_created,
        not guard.baseline_candidate_created,
        not guard.pressure_adjusted_candidate_created,
        not guard.runtime_decision_influenced,
        not guard.runtime_decision_finalized,
        not guard.runtime_execution_started,
        not guard.output_created,
        not guard.semantic_binding_created,
        not guard.semantic_attractor_created,
        not guard.stable_semantic_memory_write_performed,
        not guard.corpus_loaded,
        not guard.vector_connected,
        not guard.self_modification_performed,
    ))
    
    return SemanticPressureDecisionMergeBoundaryContract(
        version=VERSION,
        source_version=SOURCE_VERSION,
        source_influence_candidate_id=influence_candidate.influence_candidate_id,
        source_runtime_read_ref=influence_candidate.source_runtime_read_record_id,
        source_semantic_pressure_candidate_ref=influence_candidate.source_pressure_candidate_id,
        boundary_id=boundary_id,
        boundary_kind=boundary_kind,
        payload_ref_only=True,
        append_only=True,
        decision_merge_boundary_contract_created=guard.decision_merge_boundary_contract_created,
        decision_merge_started=decision_merge_started,
        decision_merge_candidate_created=guard.decision_merge_candidate_created,
        baseline_candidate_created=guard.baseline_candidate_created,
        pressure_adjusted_candidate_created=guard.pressure_adjusted_candidate_created,
        runtime_decision_influenced=guard.runtime_decision_influenced,
        runtime_decision_finalized=guard.runtime_decision_finalized,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        stable_semantic_memory_write_performed=guard.stable_semantic_memory_write_performed,
        corpus_loaded=guard.corpus_loaded,
        vector_connected=guard.vector_connected,
        self_modification_performed=guard.self_modification_performed,
        contract_ready=contract_ready,
    )


def project_semantic_pressure_decision_merge_boundary_to_wir(
    *,
    contract: SemanticPressureDecisionMergeBoundaryContract,
    influence_candidate: SemanticPressureRuntimeInfluenceCandidate,
    projection_id: str = "semantic_pressure_decision_merge_boundary_20_0:wir_projection",
    operator_id: str = "semantic_pressure_decision_merge_boundary_20_0:operator:create_boundary_contract",
    event_id: str = "semantic_pressure_decision_merge_boundary_20_0:event:boundary_contract_created",
    wir_guard_id: str = "semantic_pressure_decision_merge_boundary_20_0:guard:boundary_contract_only_no_decision_merge_start",
) -> SemanticPressureDecisionMergeBoundaryWirProjection:
    """Project the decision merge boundary to minimal WIR structure."""
    
    ids = {
        "contract": "semantic_pressure_decision_merge_boundary_20_0:object:boundary_contract",
        "influence_candidate_ref": "semantic_pressure_decision_merge_boundary_20_0:object:influence_candidate_ref",
        "future_boundary_ref": "semantic_pressure_decision_merge_boundary_20_0:object:future_decision_merge_boundary_ref",
    }
    
    state = WirState(
        objects={
            ids["contract"]: WirObject(
                ids["contract"],
                "SemanticPressureDecisionMergeBoundaryContract",
                (contract.boundary_id,),
                influence_candidate.influence_candidate_id,
                (contract.boundary_kind, str(contract.decision_merge_started)),
            ),
            ids["influence_candidate_ref"]: WirObject(
                ids["influence_candidate_ref"],
                "RuntimeInfluenceCandidateRef",
                (influence_candidate.influence_candidate_id,),
                contract.boundary_id,
                ("influence_candidate_ref",),
            ),
            ids["future_boundary_ref"]: WirObject(
                ids["future_boundary_ref"],
                "FutureDecisionMergeBoundaryRef",
                (contract.boundary_id,),
                contract.boundary_id,
                ("future_decision_merge_boundary_ref",),
            ),
        },
        relations={
            "semantic_pressure_decision_merge_boundary_20_0:relation:influence_candidate_enters_boundary_contract": WirRelation(
                "semantic_pressure_decision_merge_boundary_20_0:relation:influence_candidate_enters_boundary_contract",
                "influence_candidate_enters_decision_merge_boundary_contract",
                ids["influence_candidate_ref"],
                ids["contract"],
                1.0,
                (influence_candidate.influence_candidate_id,),
            ),
            "semantic_pressure_decision_merge_boundary_20_0:relation:boundary_contract_blocks_decision_merge_start": WirRelation(
                "semantic_pressure_decision_merge_boundary_20_0:relation:boundary_contract_blocks_decision_merge_start",
                "boundary_contract_blocks_decision_merge_start",
                ids["contract"],
                ids["future_boundary_ref"],
                1.0,
                ("decision_merge_not_started",),
            ),
            "semantic_pressure_decision_merge_boundary_20_0:relation:boundary_contract_preserves_candidate_only_status": WirRelation(
                "semantic_pressure_decision_merge_boundary_20_0:relation:boundary_contract_preserves_candidate_only_status",
                "boundary_contract_preserves_candidate_only_status",
                ids["contract"],
                ids["influence_candidate_ref"],
                1.0,
                ("candidate_only_no_decision_merge",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id,
                "boundary_contract_created",
                operator_id,
                (ids["influence_candidate_ref"],),
                (ids["contract"], ids["future_boundary_ref"]),
                20,
            )
        },
        operators={
            operator_id: WirOperator(
                operator_id,
                SEMANTIC_PRESSURE_DECISION_MERGE_BOUNDARY_OPERATOR_KIND,
                ("RuntimeInfluenceCandidateRef",),
                ("SemanticPressureDecisionMergeBoundaryContract", "FutureDecisionMergeBoundaryRef"),
                (wir_guard_id,),
                SEMANTIC_PRESSURE_DECISION_MERGE_BOUNDARY_EFFECT,
            )
        },
        guards={
            wir_guard_id: WirGuard(
                wir_guard_id,
                "semantic_pressure_decision_merge_boundary_contract_only_no_decision_merge_start",
                "create boundary contract without starting decision merge or creating candidates",
                contract.contract_ready and not contract.decision_merge_started,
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
        contract.contract_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )
    
    return SemanticPressureDecisionMergeBoundaryWirProjection(
        version=VERSION,
        source_contract_id=contract.boundary_id,
        wir_object_ids=ids,
        wir_relation_ids={
            "influence_candidate_enters_boundary_contract": "semantic_pressure_decision_merge_boundary_20_0:relation:influence_candidate_enters_boundary_contract",
            "boundary_contract_blocks_decision_merge_start": "semantic_pressure_decision_merge_boundary_20_0:relation:boundary_contract_blocks_decision_merge_start",
            "boundary_contract_preserves_candidate_only_status": "semantic_pressure_decision_merge_boundary_20_0:relation:boundary_contract_preserves_candidate_only_status",
        },
        wir_event_id=event_id if verified else "",
        wir_operator_id=operator_id if verified else "",
        wir_guard_id=wir_guard_id if verified else "",
        wir_projection_created=True,
        wir_projection_verified=verified,
    )


def build_semantic_pressure_decision_merge_boundary_view(
    *,
    guard: SemanticPressureDecisionMergeBoundaryGuard,
    contract: SemanticPressureDecisionMergeBoundaryContract,
    wir_projection: SemanticPressureDecisionMergeBoundaryWirProjection,
    view_id: str = "semantic_pressure_decision_merge_boundary_20_0:view",
) -> SemanticPressureDecisionMergeBoundaryView:
    """Assemble the complete decision merge boundary view."""
    
    ready = all((
        guard.guard_passed,
        contract.contract_ready,
        wir_projection.wir_projection_created,
        wir_projection.wir_projection_verified,
        guard.source_influence_candidate_ready,
        guard.source_future_runtime_decision_merge_boundary_defined,
        not guard.source_decision_merge_started,
        not contract.decision_merge_started,
        not guard.decision_merge_candidate_created,
        not guard.baseline_candidate_created,
        not guard.pressure_adjusted_candidate_created,
        not guard.runtime_decision_influenced,
        not guard.runtime_decision_finalized,
        not guard.runtime_execution_started,
        not guard.output_created,
        not guard.semantic_binding_created,
        not guard.semantic_attractor_created,
        not guard.stable_semantic_memory_write_performed,
        not guard.corpus_loaded,
        not guard.vector_connected,
        not guard.self_modification_performed,
    ))
    
    return SemanticPressureDecisionMergeBoundaryView(
        version=VERSION,
        source_version=SOURCE_VERSION,
        contract=contract,
        guard=guard,
        wir_projection=wir_projection,
        decision_merge_boundary_20_0_ready=ready,
    )
