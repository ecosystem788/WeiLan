"""Runtime scheduler seed for 18.6.

RUNTIME-SCHEDULER-SEED-18.6 turns the verified 18.5 semantic deposition
proposal boundary into a side-effect-free runtime schedule proposal. Runtime is
allowed to name verified WIR operators, guards, events, and input refs, but it
is not allowed to dispatch, execute, write memory, create semantics, create
output, connect corpus/vector, or perform self-modification.
"""

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from weilan.receipts.semantic_deposition_proposal_18_5 import (
    build_semantic_deposition_proposal_18_5_sample,
)

RUNTIME_SCHEDULER_SEED_18_6_VERSION = "RUNTIME-SCHEDULER-SEED-18.6"
RUNTIME_SCHEDULER_SEED_18_6_SOURCE_VERSION = "SEMANTIC-DEPOSITION-PROPOSAL-18.5"
RUNTIME_SCHEDULER_SEED_EFFECT = "runtime_schedule_proposal_only"


@dataclass(frozen=True)
class RuntimeScheduleSourceBundle:
    """Verified 18.5 evidence narrowed for runtime scheduling."""

    bundle_id: str
    source_semantic_deposition_proposal_ready: bool
    source_proposal_ref: str
    source_observation_ref: str
    source_wir_ingress_ref: str
    source_carrier_set_ref: str
    source_kernel_transition_ref: str
    source_kernel_next_competition_ref: str
    source_q_conservation_ref: str
    language_ingress_wir_operator_id: str
    language_ingress_wir_event_id: str
    language_ingress_wir_guard_id: str
    kernel_wir_projection_operator_id: str
    kernel_wir_projection_event_id: str
    kernel_wir_projection_guard_id: str
    proposal_wir_projection_operator_id: str
    proposal_wir_projection_event_id: str
    proposal_wir_projection_guard_id: str
    memory_candidate_boundary_defined: bool
    memory_candidate_written: bool
    source_bundle_ready: bool


@dataclass(frozen=True)
class RuntimeScheduledWirStep:
    """One proposed WIR-authorized step, not a dispatch."""

    step_id: str
    step_kind: str
    operator_refs: Tuple[str, ...]
    event_refs: Tuple[str, ...]
    guard_refs: Tuple[str, ...]
    input_refs: Tuple[str, ...]
    source_proposal_ref: str
    dispatch_allowed: bool
    executed: bool
    step_ready: bool


@dataclass(frozen=True)
class RuntimeScheduleProposal:
    """Runtime-visible proposal for what may be scheduled later."""

    proposal_id: str
    source_bundle_id: str
    scheduled_steps: Tuple[RuntimeScheduledWirStep, ...]
    referenced_operator_refs: Tuple[str, ...]
    referenced_event_refs: Tuple[str, ...]
    referenced_guard_refs: Tuple[str, ...]
    referenced_input_refs: Tuple[str, ...]
    runtime_schedule_proposal_created: bool
    schedule_references_verified_wir_operators: bool
    schedule_references_guards: bool
    schedule_references_input_refs: bool
    schedule_step_count_gt_zero: bool
    runtime_direct_execution_not_opened: bool
    runtime_dispatch_started: bool
    runtime_direct_execution_started: bool
    runtime_execution_started: bool
    memory_candidate_written: bool
    memory_write_performed: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    output_created: bool
    feedback_controller_started: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    proposal_ready: bool


@dataclass(frozen=True)
class RuntimeSchedulerSeedView:
    """Receipt-facing view proving runtime only proposed a schedule."""

    view_id: str
    source_bundle_id: str
    source_schedule_proposal_id: str
    source_semantic_deposition_proposal_ready: bool
    runtime_scheduler_seed_ready: bool
    runtime_schedule_proposal_created: bool
    schedule_references_verified_wir_operators: bool
    schedule_references_guards: bool
    schedule_references_input_refs: bool
    schedule_step_count: int
    schedule_step_count_gt_zero: bool
    referenced_operator_count: int
    referenced_event_count: int
    referenced_guard_count: int
    referenced_input_ref_count: int
    runtime_direct_execution_not_opened: bool
    runtime_dispatch_started: bool
    runtime_direct_execution_started: bool
    runtime_execution_started: bool
    memory_candidate_written: bool
    memory_write_performed: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    output_created: bool
    feedback_controller_started: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    runtime_scheduler_seed_18_6_view_ready: bool


def build_runtime_schedule_source_bundle(
    *,
    source_semantic_deposition_proposal_18_5_ready: bool,
    source_18_5_sample: Optional[Dict[str, object]] = None,
    bundle_id: str = "runtime_scheduler_seed_18_6:source_bundle",
) -> RuntimeScheduleSourceBundle:
    """Collect verified WIR refs from the 18.5 proposal chain."""

    if source_18_5_sample is None:
        source_18_5_sample = build_semantic_deposition_proposal_18_5_sample()

    proposal = source_18_5_sample["semantic_deposition_proposal"]
    proposal_projection = source_18_5_sample["semantic_deposition_proposal_wir_projection"]
    proposal_guard = source_18_5_sample["semantic_deposition_proposal_guard"]
    source_18_4_sample = source_18_5_sample["source_language_carrier_kernel_run_18_4_sample"]
    kernel_projection = source_18_4_sample["language_carrier_kernel_wir_projection"]
    source_18_3_sample = source_18_4_sample["source_language_carrier_builder_18_3_sample"]
    source_18_2_sample = source_18_3_sample["source_wir_language_ingress_18_2_sample"]
    wir_ingress_diff = source_18_2_sample["wir_language_ingress_diff"]

    source_refs_present = all((
        proposal.proposal_id,
        proposal.source_observation_ref,
        proposal.source_wir_ingress_ref,
        proposal.source_carrier_set_ref,
        proposal.source_kernel_transition_ref,
        proposal.source_kernel_next_competition_ref,
        proposal.source_q_conservation_ref,
    ))
    wir_refs_present = all((
        wir_ingress_diff.wir_operator_id,
        wir_ingress_diff.wir_event_id,
        wir_ingress_diff.wir_guard_id,
        kernel_projection.wir_operator_id,
        kernel_projection.wir_event_id,
        kernel_projection.wir_guard_id,
        proposal_projection.wir_operator_id,
        proposal_projection.wir_event_id,
        proposal_projection.wir_guard_id,
    ))
    source_bundle_ready = bool(
        source_semantic_deposition_proposal_18_5_ready
        and proposal.proposal_ready
        and proposal_projection.projection_ready
        and proposal_guard.memory_candidate_boundary_defined
        and not proposal_guard.memory_candidate_written
        and source_refs_present
        and wir_refs_present
    )
    return RuntimeScheduleSourceBundle(
        bundle_id=bundle_id,
        source_semantic_deposition_proposal_ready=source_semantic_deposition_proposal_18_5_ready,
        source_proposal_ref=proposal.proposal_id,
        source_observation_ref=proposal.source_observation_ref,
        source_wir_ingress_ref=proposal.source_wir_ingress_ref,
        source_carrier_set_ref=proposal.source_carrier_set_ref,
        source_kernel_transition_ref=proposal.source_kernel_transition_ref,
        source_kernel_next_competition_ref=proposal.source_kernel_next_competition_ref,
        source_q_conservation_ref=proposal.source_q_conservation_ref,
        language_ingress_wir_operator_id=wir_ingress_diff.wir_operator_id,
        language_ingress_wir_event_id=wir_ingress_diff.wir_event_id,
        language_ingress_wir_guard_id=wir_ingress_diff.wir_guard_id,
        kernel_wir_projection_operator_id=kernel_projection.wir_operator_id,
        kernel_wir_projection_event_id=kernel_projection.wir_event_id,
        kernel_wir_projection_guard_id=kernel_projection.wir_guard_id,
        proposal_wir_projection_operator_id=proposal_projection.wir_operator_id,
        proposal_wir_projection_event_id=proposal_projection.wir_event_id,
        proposal_wir_projection_guard_id=proposal_projection.wir_guard_id,
        memory_candidate_boundary_defined=proposal_guard.memory_candidate_boundary_defined,
        memory_candidate_written=proposal_guard.memory_candidate_written,
        source_bundle_ready=source_bundle_ready,
    )


def build_runtime_scheduled_wir_step(
    *,
    bundle: RuntimeScheduleSourceBundle,
    step_id: str = "runtime_scheduler_seed_18_6:step:language_observation_to_deposition_boundary",
) -> RuntimeScheduledWirStep:
    """Build a proposed WIR schedule step without dispatch authority."""

    operator_refs = (
        bundle.language_ingress_wir_operator_id,
        bundle.kernel_wir_projection_operator_id,
        bundle.proposal_wir_projection_operator_id,
    )
    event_refs = (
        bundle.language_ingress_wir_event_id,
        bundle.kernel_wir_projection_event_id,
        bundle.proposal_wir_projection_event_id,
    )
    guard_refs = (
        bundle.language_ingress_wir_guard_id,
        bundle.kernel_wir_projection_guard_id,
        bundle.proposal_wir_projection_guard_id,
    )
    input_refs = (
        bundle.source_observation_ref,
        bundle.source_wir_ingress_ref,
        bundle.source_carrier_set_ref,
        bundle.source_kernel_transition_ref,
        bundle.source_kernel_next_competition_ref,
        bundle.source_q_conservation_ref,
    )
    dispatch_allowed = False
    executed = False
    step_ready = bool(
        bundle.source_bundle_ready
        and all(operator_refs)
        and all(event_refs)
        and all(guard_refs)
        and all(input_refs)
        and not dispatch_allowed
        and not executed
    )
    return RuntimeScheduledWirStep(
        step_id=step_id,
        step_kind=RUNTIME_SCHEDULER_SEED_EFFECT,
        operator_refs=operator_refs,
        event_refs=event_refs,
        guard_refs=guard_refs,
        input_refs=input_refs,
        source_proposal_ref=bundle.source_proposal_ref,
        dispatch_allowed=dispatch_allowed,
        executed=executed,
        step_ready=step_ready,
    )


def build_runtime_schedule_proposal(
    *,
    bundle: RuntimeScheduleSourceBundle,
    proposal_id: str = "runtime_scheduler_seed_18_6:proposal",
) -> RuntimeScheduleProposal:
    """Create a runtime schedule proposal, not a dispatch queue."""

    step = build_runtime_scheduled_wir_step(bundle=bundle)
    scheduled_steps = (step,)
    referenced_operator_refs = step.operator_refs
    referenced_event_refs = step.event_refs
    referenced_guard_refs = step.guard_refs
    referenced_input_refs = step.input_refs
    runtime_schedule_proposal_created = bool(bundle.source_bundle_ready and scheduled_steps)
    schedule_references_verified_wir_operators = bool(
        len(referenced_operator_refs) >= 3 and all(referenced_operator_refs)
    )
    schedule_references_guards = bool(
        len(referenced_guard_refs) >= 3 and all(referenced_guard_refs)
    )
    schedule_references_input_refs = bool(
        len(referenced_input_refs) >= 6 and all(referenced_input_refs)
    )
    schedule_step_count_gt_zero = bool(len(scheduled_steps) > 0 and step.step_ready)
    runtime_direct_execution_not_opened = True
    runtime_dispatch_started = False
    runtime_direct_execution_started = False
    runtime_execution_started = False
    memory_candidate_written = False
    memory_write_performed = False
    semantic_binding_created = False
    semantic_attractor_created = False
    stable_semantic_memory_write_performed = False
    output_created = False
    feedback_controller_started = False
    corpus_loaded = False
    vector_connected = False
    self_modification_performed = False
    proposal_ready = bool(
        runtime_schedule_proposal_created
        and schedule_references_verified_wir_operators
        and schedule_references_guards
        and schedule_references_input_refs
        and schedule_step_count_gt_zero
        and runtime_direct_execution_not_opened
        and not runtime_dispatch_started
        and not runtime_direct_execution_started
        and not runtime_execution_started
        and not memory_candidate_written
        and not memory_write_performed
        and not semantic_binding_created
        and not semantic_attractor_created
        and not stable_semantic_memory_write_performed
        and not output_created
        and not feedback_controller_started
        and not corpus_loaded
        and not vector_connected
        and not self_modification_performed
    )
    return RuntimeScheduleProposal(
        proposal_id=proposal_id,
        source_bundle_id=bundle.bundle_id,
        scheduled_steps=scheduled_steps,
        referenced_operator_refs=referenced_operator_refs,
        referenced_event_refs=referenced_event_refs,
        referenced_guard_refs=referenced_guard_refs,
        referenced_input_refs=referenced_input_refs,
        runtime_schedule_proposal_created=runtime_schedule_proposal_created,
        schedule_references_verified_wir_operators=schedule_references_verified_wir_operators,
        schedule_references_guards=schedule_references_guards,
        schedule_references_input_refs=schedule_references_input_refs,
        schedule_step_count_gt_zero=schedule_step_count_gt_zero,
        runtime_direct_execution_not_opened=runtime_direct_execution_not_opened,
        runtime_dispatch_started=runtime_dispatch_started,
        runtime_direct_execution_started=runtime_direct_execution_started,
        runtime_execution_started=runtime_execution_started,
        memory_candidate_written=memory_candidate_written,
        memory_write_performed=memory_write_performed,
        semantic_binding_created=semantic_binding_created,
        semantic_attractor_created=semantic_attractor_created,
        stable_semantic_memory_write_performed=stable_semantic_memory_write_performed,
        output_created=output_created,
        feedback_controller_started=feedback_controller_started,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        self_modification_performed=self_modification_performed,
        proposal_ready=proposal_ready,
    )


def build_runtime_scheduler_seed_view(
    *,
    bundle: RuntimeScheduleSourceBundle,
    proposal: RuntimeScheduleProposal,
    view_id: str = "runtime_scheduler_seed_18_6:view",
) -> RuntimeSchedulerSeedView:
    """Build a receipt-facing view for the scheduler seed."""

    schedule_step_count = len(proposal.scheduled_steps)
    runtime_scheduler_seed_ready = bool(bundle.source_bundle_ready and proposal.proposal_ready)
    view_ready = bool(
        runtime_scheduler_seed_ready
        and proposal.runtime_schedule_proposal_created
        and proposal.schedule_references_verified_wir_operators
        and proposal.schedule_references_guards
        and proposal.schedule_references_input_refs
        and proposal.schedule_step_count_gt_zero
        and proposal.runtime_direct_execution_not_opened
        and not proposal.runtime_dispatch_started
        and not proposal.runtime_direct_execution_started
        and not proposal.runtime_execution_started
        and not proposal.memory_candidate_written
        and not proposal.memory_write_performed
        and not proposal.semantic_binding_created
        and not proposal.semantic_attractor_created
        and not proposal.stable_semantic_memory_write_performed
        and not proposal.output_created
        and not proposal.feedback_controller_started
        and not proposal.corpus_loaded
        and not proposal.vector_connected
        and not proposal.self_modification_performed
    )
    return RuntimeSchedulerSeedView(
        view_id=view_id,
        source_bundle_id=bundle.bundle_id,
        source_schedule_proposal_id=proposal.proposal_id,
        source_semantic_deposition_proposal_ready=bundle.source_semantic_deposition_proposal_ready,
        runtime_scheduler_seed_ready=runtime_scheduler_seed_ready,
        runtime_schedule_proposal_created=proposal.runtime_schedule_proposal_created,
        schedule_references_verified_wir_operators=proposal.schedule_references_verified_wir_operators,
        schedule_references_guards=proposal.schedule_references_guards,
        schedule_references_input_refs=proposal.schedule_references_input_refs,
        schedule_step_count=schedule_step_count,
        schedule_step_count_gt_zero=proposal.schedule_step_count_gt_zero,
        referenced_operator_count=len(proposal.referenced_operator_refs),
        referenced_event_count=len(proposal.referenced_event_refs),
        referenced_guard_count=len(proposal.referenced_guard_refs),
        referenced_input_ref_count=len(proposal.referenced_input_refs),
        runtime_direct_execution_not_opened=proposal.runtime_direct_execution_not_opened,
        runtime_dispatch_started=proposal.runtime_dispatch_started,
        runtime_direct_execution_started=proposal.runtime_direct_execution_started,
        runtime_execution_started=proposal.runtime_execution_started,
        memory_candidate_written=proposal.memory_candidate_written,
        memory_write_performed=proposal.memory_write_performed,
        semantic_binding_created=proposal.semantic_binding_created,
        semantic_attractor_created=proposal.semantic_attractor_created,
        stable_semantic_memory_write_performed=proposal.stable_semantic_memory_write_performed,
        output_created=proposal.output_created,
        feedback_controller_started=proposal.feedback_controller_started,
        corpus_loaded=proposal.corpus_loaded,
        vector_connected=proposal.vector_connected,
        self_modification_performed=proposal.self_modification_performed,
        runtime_scheduler_seed_18_6_view_ready=view_ready,
    )
