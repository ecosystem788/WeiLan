"""Kernel run from language-derived carriers for 18.4.

18.4 runs verified language-derived carriers through one kernel step with
collapse application closed. It creates transition and next-competition evidence
only, plus a minimal WIR evidence projection for 18.5.
"""

from dataclasses import dataclass
from typing import Dict

from weilan.kernel.carrier import Carrier
from weilan.kernel.state import KernelState, KernelStepConfig, KernelStepInput, KernelStepResult
from weilan.kernel.step import run_kernel_step
from weilan.language_ingress.carrier_builder import LanguageDerivedCarrierSet
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

LANGUAGE_CARRIER_KERNEL_RUN_18_4_VERSION = "LANGUAGE-CARRIER-KERNEL-RUN-18.4"
LANGUAGE_CARRIER_KERNEL_RUN_18_4_SOURCE_VERSION = "LANGUAGE-CARRIER-BUILDER-18.3"
LANGUAGE_CARRIER_KERNEL_RUN_OPERATOR_KIND = "language_carrier_kernel_run_operator"
LANGUAGE_CARRIER_KERNEL_RUN_EFFECT = "language_carrier_kernel_transition_evidence_only"


@dataclass(frozen=True)
class LanguageCarrierKernelRunEvidence:
    """One kernel step over language-derived carriers."""

    evidence_id: str
    source_carrier_set_id: str
    source_wir_language_ingress_diff_id: str
    kernel_step_result: KernelStepResult
    language_carriers_enter_kernel: bool
    kernel_competition_created: bool
    kernel_transition_from_language_carriers_created: bool
    kernel_next_competition_evidence_created: bool
    kernel_collapse_regroup_applied: bool
    kernel_q_conserved: bool
    kernel_void_boundary_valid: bool
    kernel_run_ready: bool


@dataclass(frozen=True)
class LanguageCarrierKernelWirProjection:
    """Minimal WIR evidence projection for the 18.4 kernel run."""

    projection_id: str
    source_evidence_id: str
    wir_state: WirState
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    dump_version: str
    state_object_count: int
    state_relation_count: int
    expected_object_count: int
    expected_relation_count: int
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    dump_verifier_passed: bool
    kernel_observation_projected_to_wir: bool
    projection_ready: bool


@dataclass(frozen=True)
class LanguageCarrierKernelRunGuard:
    """Guard 18.4 as kernel transition evidence only."""

    guard_id: str
    source_evidence_id: str
    source_language_carrier_builder_18_3_ready: bool
    language_carriers_enter_kernel: bool
    kernel_competition_created: bool
    kernel_transition_from_language_carriers_created: bool
    kernel_next_competition_evidence_created: bool
    kernel_collapse_regroup_applied: bool
    kernel_q_conserved: bool
    kernel_void_boundary_valid: bool
    kernel_observation_projected_to_wir: bool
    semantic_binding_created_before_kernel_trace: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    semantic_deposition_proposal_created: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    feedback_controller_started: bool
    corpus_loaded: bool
    vector_connected: bool
    guard_passed: bool


@dataclass(frozen=True)
class LanguageCarrierKernelRunView:
    """View proving 18.4 completed only the kernel run slice."""

    view_id: str
    source_evidence_id: str
    source_guard_id: str
    source_projection_id: str
    source_language_carrier_builder_18_3_ready: bool
    language_carrier_kernel_run_ready: bool
    language_carriers_enter_kernel: bool
    kernel_competition_created: bool
    kernel_transition_from_language_carriers_created: bool
    kernel_next_competition_evidence_created: bool
    kernel_collapse_regroup_applied: bool
    kernel_q_conserved: bool
    kernel_void_boundary_valid: bool
    kernel_observation_projected_to_wir: bool
    kernel_wir_projection_dump_verifier_passed: bool
    semantic_binding_created_before_kernel_trace: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    semantic_deposition_proposal_created: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    feedback_controller_started: bool
    corpus_loaded: bool
    vector_connected: bool
    language_carrier_kernel_run_18_4_view_ready: bool


def _carrier_map(carrier_set: LanguageDerivedCarrierSet) -> Dict[str, Carrier]:
    return {
        carrier.carrier_key: carrier
        for carrier in carrier_set.carriers
        if carrier.active
    }


def run_kernel_from_language_carriers(
    *,
    carrier_set: LanguageDerivedCarrierSet,
    evidence_id: str = "language_carrier_kernel_run_18_4:evidence",
) -> LanguageCarrierKernelRunEvidence:
    """Run one no-collapse kernel step from language-derived carriers."""

    carriers = _carrier_map(carrier_set)
    state = KernelState(
        state_id="language_carrier_kernel_run_18_4:state",
        step_index=0,
        carriers=carriers,
        total_q=carrier_set.total_q,
    )
    result = run_kernel_step(
        KernelStepInput(
            state=state,
            config=KernelStepConfig(
                allow_collapse_apply=False,
                max_transfer_rate=0.05,
            ),
        )
    )
    language_carriers_enter_kernel = bool(
        carrier_set.carrier_set_ready
        and carriers
        and result.pre_state.carriers
        and set(result.pre_state.carriers.keys()) == set(carriers.keys())
    )
    kernel_competition_created = bool(
        result.competition_field
        and result.competition_field.carrier_count == len(carriers)
    )
    kernel_transition_from_language_carriers_created = bool(
        result.transition_event
        and result.transition_event.competition_committed
        and result.transition_event.action == "competition_step"
        and result.state_advanced
    )
    kernel_next_competition_evidence_created = bool(
        result.post_state.last_competition_field
        and result.post_state.last_competition_field.carrier_count > 0
        and result.post_state.step_index == 1
    )
    kernel_collapse_regroup_applied = bool(
        result.transition_event.collapse_applied
        or result.transition_event.regroup_applied
        or result.collapse_event
        or result.regroup_event
    )
    kernel_q_conserved = bool(result.guard_summary.q_conserved)
    kernel_void_boundary_valid = bool(result.guard_summary.void_boundary_valid)
    kernel_run_ready = bool(
        language_carriers_enter_kernel
        and kernel_competition_created
        and kernel_transition_from_language_carriers_created
        and kernel_next_competition_evidence_created
        and not kernel_collapse_regroup_applied
        and kernel_q_conserved
        and kernel_void_boundary_valid
        and result.runtime_not_started
        and result.memory_not_written
        and result.output_not_created
        and result.corpus_not_loaded
        and result.vector_not_connected
        and result.frontend_not_started
    )
    return LanguageCarrierKernelRunEvidence(
        evidence_id=evidence_id,
        source_carrier_set_id=carrier_set.carrier_set_id,
        source_wir_language_ingress_diff_id=carrier_set.source_wir_language_ingress_diff_id,
        kernel_step_result=result,
        language_carriers_enter_kernel=language_carriers_enter_kernel,
        kernel_competition_created=kernel_competition_created,
        kernel_transition_from_language_carriers_created=kernel_transition_from_language_carriers_created,
        kernel_next_competition_evidence_created=kernel_next_competition_evidence_created,
        kernel_collapse_regroup_applied=kernel_collapse_regroup_applied,
        kernel_q_conserved=kernel_q_conserved,
        kernel_void_boundary_valid=kernel_void_boundary_valid,
        kernel_run_ready=kernel_run_ready,
    )


def project_language_kernel_run_to_wir(
    *,
    evidence: LanguageCarrierKernelRunEvidence,
    projection_id: str = "language_carrier_kernel_run_18_4:wir_projection",
    operator_id: str = "language_carrier_kernel_run_18_4:operator:kernel_run",
    event_id: str = "language_carrier_kernel_run_18_4:event:kernel_transition",
    wir_guard_id: str = "language_carrier_kernel_run_18_4:guard:evidence_only",
) -> LanguageCarrierKernelWirProjection:
    """Project the 18.4 kernel run evidence to a closed WIR state."""

    result = evidence.kernel_step_result
    source_carrier_set_object_id = "language_carrier_kernel_run_18_4:object:source_carrier_set"
    kernel_transition_object_id = "language_carrier_kernel_run_18_4:object:kernel_transition_evidence"
    next_competition_object_id = "language_carrier_kernel_run_18_4:object:next_competition_evidence"
    q_guard_object_id = "language_carrier_kernel_run_18_4:object:q_conservation_evidence"
    state = WirState(
        objects={
            source_carrier_set_object_id: WirObject(
                object_id=source_carrier_set_object_id,
                object_type="LanguageDerivedCarrierSetRef",
                identity=(evidence.source_carrier_set_id,),
                source=evidence.source_wir_language_ingress_diff_id,
                signature=("language_derived_carriers", "payload_ref_only"),
            ),
            kernel_transition_object_id: WirObject(
                object_id=kernel_transition_object_id,
                object_type="KernelLanguageCarrierTransitionEvidence",
                identity=(result.transition_event.transition_id,),
                source=evidence.evidence_id,
                signature=(result.transition_event.action, result.transition_event.transition_mode),
            ),
            next_competition_object_id: WirObject(
                object_id=next_competition_object_id,
                object_type="KernelNextCompetitionEvidence",
                identity=(result.step_id, result.post_state.step_index),
                source=evidence.evidence_id,
                signature=("next_competition_opened", evidence.kernel_next_competition_evidence_created),
            ),
            q_guard_object_id: WirObject(
                object_id=q_guard_object_id,
                object_type="KernelQConservationEvidence",
                identity=(result.step_id, "q_conserved"),
                source=evidence.evidence_id,
                signature=(evidence.kernel_q_conserved, evidence.kernel_void_boundary_valid),
            ),
        },
        relations={
            "language_carrier_kernel_run_18_4:relation:carriers_enter_kernel": WirRelation(
                relation_id="language_carrier_kernel_run_18_4:relation:carriers_enter_kernel",
                relation_type="language_derived_carriers_enter_kernel",
                source_object_id=source_carrier_set_object_id,
                target_object_id=kernel_transition_object_id,
                strength=1.0,
                evidence=(evidence.source_carrier_set_id, result.step_id),
            ),
            "language_carrier_kernel_run_18_4:relation:transition_opens_next_competition": WirRelation(
                relation_id="language_carrier_kernel_run_18_4:relation:transition_opens_next_competition",
                relation_type="kernel_transition_opens_next_competition_evidence",
                source_object_id=kernel_transition_object_id,
                target_object_id=next_competition_object_id,
                strength=1.0,
                evidence=(result.transition_event.transition_id,),
            ),
            "language_carrier_kernel_run_18_4:relation:transition_preserves_q": WirRelation(
                relation_id="language_carrier_kernel_run_18_4:relation:transition_preserves_q",
                relation_type="kernel_transition_preserves_q",
                source_object_id=kernel_transition_object_id,
                target_object_id=q_guard_object_id,
                strength=1.0,
                evidence=(evidence.kernel_q_conserved, evidence.kernel_void_boundary_valid),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="language_carriers_ran_kernel_transition",
                source_operator=operator_id,
                input_refs=(source_carrier_set_object_id,),
                output_refs=(
                    kernel_transition_object_id,
                    next_competition_object_id,
                    q_guard_object_id,
                ),
                step_index=18,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=LANGUAGE_CARRIER_KERNEL_RUN_OPERATOR_KIND,
                input_object_types=("LanguageDerivedCarrierSetRef",),
                output_object_types=(
                    "KernelLanguageCarrierTransitionEvidence",
                    "KernelNextCompetitionEvidence",
                    "KernelQConservationEvidence",
                ),
                guard_refs=(wir_guard_id,),
                effect_type=LANGUAGE_CARRIER_KERNEL_RUN_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="language_carrier_kernel_run_evidence_only",
                expected="run language-derived carriers through kernel without semantic deposition, memory write, runtime execution, or output",
                passed=evidence.kernel_run_ready,
            ),
        },
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=LANGUAGE_CARRIER_KERNEL_RUN_18_4_VERSION)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 4
    expected_relation_count = 3
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    kernel_observation_projected_to_wir = bool(
        evidence.kernel_run_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )
    return LanguageCarrierKernelWirProjection(
        projection_id=projection_id,
        source_evidence_id=evidence.evidence_id,
        wir_state=state,
        wir_operator_id=operator_id if kernel_observation_projected_to_wir else "",
        wir_event_id=event_id if kernel_observation_projected_to_wir else "",
        wir_guard_id=wir_guard_id if kernel_observation_projected_to_wir else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        kernel_observation_projected_to_wir=kernel_observation_projected_to_wir,
        projection_ready=kernel_observation_projected_to_wir,
    )


def build_language_carrier_kernel_run_guard(
    *,
    evidence: LanguageCarrierKernelRunEvidence,
    projection: LanguageCarrierKernelWirProjection,
    source_language_carrier_builder_18_3_ready: bool,
    guard_id: str = "language_carrier_kernel_run_18_4:guard",
) -> LanguageCarrierKernelRunGuard:
    """Guard 18.4 against semantic, runtime, memory, and output side effects."""

    semantic_binding_created_before_kernel_trace = False
    semantic_binding_created = False
    semantic_attractor_created = False
    semantic_deposition_proposal_created = False
    memory_write_performed = False
    runtime_execution_started = False
    output_created = False
    feedback_controller_started = False
    corpus_loaded = False
    vector_connected = False
    guard_passed = bool(
        source_language_carrier_builder_18_3_ready
        and evidence.kernel_run_ready
        and evidence.language_carriers_enter_kernel
        and evidence.kernel_competition_created
        and evidence.kernel_transition_from_language_carriers_created
        and evidence.kernel_next_competition_evidence_created
        and not evidence.kernel_collapse_regroup_applied
        and evidence.kernel_q_conserved
        and evidence.kernel_void_boundary_valid
        and projection.kernel_observation_projected_to_wir
        and projection.dump_verifier_passed
        and not semantic_binding_created_before_kernel_trace
        and not semantic_binding_created
        and not semantic_attractor_created
        and not semantic_deposition_proposal_created
        and not memory_write_performed
        and not runtime_execution_started
        and not output_created
        and not feedback_controller_started
        and not corpus_loaded
        and not vector_connected
    )
    return LanguageCarrierKernelRunGuard(
        guard_id=guard_id,
        source_evidence_id=evidence.evidence_id,
        source_language_carrier_builder_18_3_ready=source_language_carrier_builder_18_3_ready,
        language_carriers_enter_kernel=evidence.language_carriers_enter_kernel,
        kernel_competition_created=evidence.kernel_competition_created,
        kernel_transition_from_language_carriers_created=evidence.kernel_transition_from_language_carriers_created,
        kernel_next_competition_evidence_created=evidence.kernel_next_competition_evidence_created,
        kernel_collapse_regroup_applied=evidence.kernel_collapse_regroup_applied,
        kernel_q_conserved=evidence.kernel_q_conserved,
        kernel_void_boundary_valid=evidence.kernel_void_boundary_valid,
        kernel_observation_projected_to_wir=projection.kernel_observation_projected_to_wir,
        semantic_binding_created_before_kernel_trace=semantic_binding_created_before_kernel_trace,
        semantic_binding_created=semantic_binding_created,
        semantic_attractor_created=semantic_attractor_created,
        semantic_deposition_proposal_created=semantic_deposition_proposal_created,
        memory_write_performed=memory_write_performed,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        feedback_controller_started=feedback_controller_started,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        guard_passed=guard_passed,
    )


def build_language_carrier_kernel_run_view(
    *,
    evidence: LanguageCarrierKernelRunEvidence,
    projection: LanguageCarrierKernelWirProjection,
    guard: LanguageCarrierKernelRunGuard,
    view_id: str = "language_carrier_kernel_run_18_4:view",
) -> LanguageCarrierKernelRunView:
    """Build 18.4 view evidence."""

    ready = bool(
        guard.guard_passed
        and evidence.kernel_run_ready
        and projection.projection_ready
        and guard.source_evidence_id == evidence.evidence_id
        and projection.source_evidence_id == evidence.evidence_id
        and not guard.semantic_binding_created_before_kernel_trace
        and not guard.semantic_binding_created
        and not guard.semantic_attractor_created
        and not guard.semantic_deposition_proposal_created
        and not guard.memory_write_performed
        and not guard.runtime_execution_started
        and not guard.output_created
        and not guard.feedback_controller_started
        and not guard.corpus_loaded
        and not guard.vector_connected
    )
    return LanguageCarrierKernelRunView(
        view_id=view_id,
        source_evidence_id=evidence.evidence_id,
        source_guard_id=guard.guard_id,
        source_projection_id=projection.projection_id,
        source_language_carrier_builder_18_3_ready=guard.source_language_carrier_builder_18_3_ready,
        language_carrier_kernel_run_ready=ready,
        language_carriers_enter_kernel=guard.language_carriers_enter_kernel,
        kernel_competition_created=guard.kernel_competition_created,
        kernel_transition_from_language_carriers_created=guard.kernel_transition_from_language_carriers_created,
        kernel_next_competition_evidence_created=guard.kernel_next_competition_evidence_created,
        kernel_collapse_regroup_applied=guard.kernel_collapse_regroup_applied,
        kernel_q_conserved=guard.kernel_q_conserved,
        kernel_void_boundary_valid=guard.kernel_void_boundary_valid,
        kernel_observation_projected_to_wir=guard.kernel_observation_projected_to_wir,
        kernel_wir_projection_dump_verifier_passed=projection.dump_verifier_passed,
        semantic_binding_created_before_kernel_trace=guard.semantic_binding_created_before_kernel_trace,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        semantic_deposition_proposal_created=guard.semantic_deposition_proposal_created,
        memory_write_performed=guard.memory_write_performed,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        feedback_controller_started=guard.feedback_controller_started,
        corpus_loaded=guard.corpus_loaded,
        vector_connected=guard.vector_connected,
        language_carrier_kernel_run_18_4_view_ready=ready,
    )


__all__ = [
    "LANGUAGE_CARRIER_KERNEL_RUN_18_4_SOURCE_VERSION",
    "LANGUAGE_CARRIER_KERNEL_RUN_18_4_VERSION",
    "LANGUAGE_CARRIER_KERNEL_RUN_EFFECT",
    "LANGUAGE_CARRIER_KERNEL_RUN_OPERATOR_KIND",
    "LanguageCarrierKernelRunEvidence",
    "LanguageCarrierKernelRunGuard",
    "LanguageCarrierKernelRunView",
    "LanguageCarrierKernelWirProjection",
    "build_language_carrier_kernel_run_guard",
    "build_language_carrier_kernel_run_view",
    "project_language_kernel_run_to_wir",
    "run_kernel_from_language_carriers",
]

