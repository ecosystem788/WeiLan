"""Multi-step language carrier kernel run for 20.4b.

20.4b runs occurrence carriers through the kernel for raw trajectory evidence.
It does not project trajectory into WIR, create DynamicEdgeEvidence, create
semantic role competition, use embedding, or write stable semantic memory.
"""

from dataclasses import dataclass, replace
from typing import Dict, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.state import KernelState, KernelStepConfig, KernelStepInput, KernelTransitionEvent
from weilan.kernel.step import run_kernel_step
from weilan.language_ingress.occurrence_carrier import (
    LanguageOccurrenceCarrier,
    build_language_occurrence_carrier,
)
from weilan.language_ingress.type_carrier import OccurrenceTypeIdentityChain, build_20_4a_sample_chain

MULTI_STEP_LANGUAGE_CARRIER_KERNEL_RUN_20_4B_VERSION = "MULTI-STEP-LANGUAGE-CARRIER-KERNEL-RUN-20.4b"
MULTI_STEP_LANGUAGE_CARRIER_KERNEL_RUN_20_4B_SOURCE_VERSION = "OCCURRENCE-TYPE-IDENTITY-CHAIN-20.4a"
LANGUAGE_OCCURRENCE_KERNEL_CARRIER_TYPE = "language_occurrence_kernel_carrier"


@dataclass(frozen=True)
class HolderHistoryEntry:
    """Holder readout for one trajectory step."""

    step_index: int
    holder_key: str
    holder_q: float
    persistence_steps: int


@dataclass(frozen=True)
class PressureSnapshot:
    """Pressure state snapshot for one carrier at one trajectory step."""

    step_index: int
    carrier_key: str
    pressure_score: float
    fatigue_score: float
    accumulated_steps: int


@dataclass(frozen=True)
class SupportSnapshot:
    """Support inputs supplied to one kernel trajectory step."""

    step_index: int
    source_key: str
    target_key: str
    support_type: str
    support_score: float


@dataclass(frozen=True)
class RawKernelTrajectoryBundle:
    """Raw 20.4b trajectory data, before WIR projection."""

    trajectory_bundle_id: str
    source_sentence_ref: str
    source_occurrence_refs: Tuple[str, ...]
    trajectory_step_count: int
    holder_history: Tuple[HolderHistoryEntry, ...]
    pressure_snapshots: Tuple[PressureSnapshot, ...]
    support_snapshots: Tuple[SupportSnapshot, ...]
    transition_events: Tuple[KernelTransitionEvent, ...]
    collapse_event_refs: Tuple[str, ...]
    regroup_event_refs: Tuple[str, ...]
    support_profile: str
    support_pressure_changed_across_steps: bool
    holder_history_has_transition: bool
    q_conservation_verified_across_steps: bool
    collapse_required_for_trajectory: bool
    stable_semantic_memory_created: bool
    wir_trajectory_projection_created: bool
    semantic_role_competition_created: bool
    embedding_used: bool
    trajectory_bundle_ready: bool


@dataclass(frozen=True)
class MultiStepLanguageCarrierKernelRunView:
    """20.4b close view."""

    view_id: str
    source_occurrence_type_identity_chain_20_4a_ready: bool
    multi_step_language_carrier_kernel_run_20_4b_ready: bool
    trajectory_step_count_gte_3: bool
    holder_history_has_transition: bool
    stable_support_trajectory_ready: bool
    holder_switch_trajectory_ready: bool
    support_pressure_changed_across_steps: bool
    holder_history_recorded: bool
    support_snapshots_recorded: bool
    pressure_snapshots_recorded: bool
    transition_events_recorded: bool
    q_conservation_verified_across_steps: bool
    discrimination_receipt_created: bool
    discrimination_sentence_pair_holder_history_differs: bool
    stable_semantic_memory_not_created: bool
    wir_trajectory_projection_created: bool
    semantic_role_competition_created: bool
    embedding_used: bool


def _occurrence_to_kernel_carrier(
    occurrence: LanguageOccurrenceCarrier,
    q: float,
) -> Carrier:
    return Carrier(
        carrier_key=occurrence.occurrence_id,
        carrier_type=LANGUAGE_OCCURRENCE_KERNEL_CARRIER_TYPE,
        q=q,
        signature=(
            occurrence.surface_form,
            occurrence.raw_trajectory_signature.signature_id,
            occurrence.sentence_ref,
        ),
        source_ref=occurrence.occurrence_id,
        relations=(f"provisional_type:{occurrence.provisional_type_ref}",),
        active=True,
    )


def _kernel_carriers_from_occurrences(
    occurrences: Tuple[LanguageOccurrenceCarrier, ...],
) -> Dict[str, Carrier]:
    raw_q = {occurrence.occurrence_id: 1.0 for occurrence in occurrences}
    q_map = ExistenceBudget(total_q=1.0).normalize(raw_q)
    return {
        occurrence.occurrence_id: _occurrence_to_kernel_carrier(
            occurrence=occurrence,
            q=q_map[occurrence.occurrence_id],
        )
        for occurrence in occurrences
    }


def _support_score_signature(support_snapshots: Tuple[SupportSnapshot, ...]) -> Tuple[Tuple[str, float], ...]:
    return tuple(
        (snapshot.target_key, round(snapshot.support_score, 6))
        for snapshot in support_snapshots
    )


def _pressure_score_signature(pressure_snapshots: Tuple[PressureSnapshot, ...]) -> Tuple[Tuple[str, float], ...]:
    return tuple(
        (snapshot.carrier_key, round(snapshot.pressure_score, 6))
        for snapshot in pressure_snapshots
    )


def _has_nontrivial_support_pressure_change(
    *,
    support_snapshots: Tuple[SupportSnapshot, ...],
    pressure_snapshots: Tuple[PressureSnapshot, ...],
) -> bool:
    support_by_step = {}
    pressure_by_step = {}
    for snapshot in support_snapshots:
        support_by_step.setdefault(snapshot.step_index, []).append(snapshot)
    for snapshot in pressure_snapshots:
        pressure_by_step.setdefault(snapshot.step_index, []).append(snapshot)
    support_signatures = tuple(
        _support_score_signature(tuple(items))
        for _, items in sorted(support_by_step.items())
    )
    pressure_signatures = tuple(
        _pressure_score_signature(tuple(items))
        for _, items in sorted(pressure_by_step.items())
    )
    return bool(
        len(set(support_signatures)) >= 2
        or len(set(pressure_signatures)) >= 2
    )


def _holder_history_has_transition(holder_history: Tuple[HolderHistoryEntry, ...]) -> bool:
    holder_keys = tuple(item.holder_key for item in holder_history if item.holder_key)
    return len(set(holder_keys)) >= 2


def _step_supports(
    occurrences: Tuple[LanguageOccurrenceCarrier, ...],
    step_offset: int,
    support_profile: str,
) -> Tuple[Dict[str, float], Dict[str, float]]:
    if not occurrences:
        return {}, {}
    if support_profile == "stable_support":
        target = occurrences[0].occurrence_id
        support_scores = (0.10, 0.35, 0.20, 0.45)
        field_scores = (0.25, 0.55, 0.40, 0.65)
        score_index = step_offset % len(support_scores)
        return {target: support_scores[score_index]}, {target: field_scores[score_index]}
    if step_offset == 0:
        return {}, {}
    target = occurrences[step_offset % len(occurrences)].occurrence_id
    if support_profile == "holder_switch":
        return {target: 0.35}, {target: 0.95}
    field_matches = {target: 0.70}
    structural_supports = {target: 0.20}
    return structural_supports, field_matches


def run_multi_step_kernel_trajectory(
    *,
    sentence_ref: str,
    occurrences: Tuple[LanguageOccurrenceCarrier, ...],
    trajectory_bundle_id: str,
    step_count: int = 3,
    support_profile: str = "holder_switch",
) -> RawKernelTrajectoryBundle:
    """Run occurrence carriers through at least three kernel steps."""

    carriers = _kernel_carriers_from_occurrences(occurrences)
    state = KernelState(
        state_id=f"{trajectory_bundle_id}:kernel_state",
        step_index=0,
        carriers=carriers,
        total_q=1.0,
    )
    holder_history = []
    pressure_snapshots = []
    support_snapshots = []
    transition_events = []
    q_conservation_flags = []
    collapse_event_refs = []
    regroup_event_refs = []
    config = KernelStepConfig(
        allow_collapse_apply=False,
        max_transfer_rate=0.45,
        pressure_growth_rate=1.00,
        fatigue_growth_rate=0.12,
        pressure_decay_rate=0.02,
        fatigue_decay_rate=0.01,
    )

    for step_offset in range(step_count):
        structural_supports, field_matches = _step_supports(occurrences, step_offset, support_profile)
        step_index = state.step_index + 1
        for target_key, support_score in structural_supports.items():
            support_snapshots.append(
                SupportSnapshot(
                    step_index=step_index,
                    source_key=f"structural_support_field:{step_index}",
                    target_key=target_key,
                    support_type="structural_support",
                    support_score=support_score,
                )
            )
        for target_key, support_score in field_matches.items():
            support_snapshots.append(
                SupportSnapshot(
                    step_index=step_index,
                    source_key=f"field_match_support:{step_index}",
                    target_key=target_key,
                    support_type="field_match",
                    support_score=support_score,
                )
            )
        result = run_kernel_step(
            KernelStepInput(
                state=state,
                config=config,
                structural_supports=structural_supports,
                field_matches=field_matches,
            )
        )
        post_holder = result.post_state.holder_state
        holder_history.append(
            HolderHistoryEntry(
                step_index=result.post_state.step_index,
                holder_key=post_holder.holder_key if post_holder else "",
                holder_q=post_holder.q if post_holder else 0.0,
                persistence_steps=post_holder.persistence_steps if post_holder else 0,
            )
        )
        for pressure in result.post_state.pressure_states.values():
            pressure_snapshots.append(
                PressureSnapshot(
                    step_index=result.post_state.step_index,
                    carrier_key=pressure.carrier_key,
                    pressure_score=pressure.pressure_score,
                    fatigue_score=pressure.fatigue_score,
                    accumulated_steps=pressure.accumulated_steps,
                )
            )
        transition_events.append(result.transition_event)
        q_conservation_flags.append(bool(result.guard_summary.q_conserved))
        if result.collapse_event:
            collapse_event_refs.append(result.collapse_event.event_id)
        if result.regroup_event:
            regroup_event_refs.append(result.regroup_event.event_id)
        state = result.post_state

    q_conservation_verified_across_steps = all(q_conservation_flags)
    trajectory_step_count = len(transition_events)
    support_pressure_changed_across_steps = _has_nontrivial_support_pressure_change(
        support_snapshots=tuple(support_snapshots),
        pressure_snapshots=tuple(pressure_snapshots),
    )
    holder_history_has_transition = _holder_history_has_transition(tuple(holder_history))
    trajectory_bundle_ready = bool(
        trajectory_step_count >= 3
        and holder_history
        and pressure_snapshots
        and support_snapshots
        and transition_events
        and q_conservation_verified_across_steps
        and support_pressure_changed_across_steps
        and not collapse_event_refs
        and not regroup_event_refs
    )
    return RawKernelTrajectoryBundle(
        trajectory_bundle_id=trajectory_bundle_id,
        source_sentence_ref=sentence_ref,
        source_occurrence_refs=tuple(occurrence.occurrence_id for occurrence in occurrences),
        trajectory_step_count=trajectory_step_count,
        holder_history=tuple(holder_history),
        pressure_snapshots=tuple(pressure_snapshots),
        support_snapshots=tuple(support_snapshots),
        transition_events=tuple(transition_events),
        collapse_event_refs=tuple(collapse_event_refs),
        regroup_event_refs=tuple(regroup_event_refs),
        support_profile=support_profile,
        support_pressure_changed_across_steps=support_pressure_changed_across_steps,
        holder_history_has_transition=holder_history_has_transition,
        q_conservation_verified_across_steps=q_conservation_verified_across_steps,
        collapse_required_for_trajectory=False,
        stable_semantic_memory_created=False,
        wir_trajectory_projection_created=False,
        semantic_role_competition_created=False,
        embedding_used=False,
        trajectory_bundle_ready=trajectory_bundle_ready,
    )


def attach_trajectory_bundle_refs(
    *,
    occurrences: Tuple[LanguageOccurrenceCarrier, ...],
    trajectory_bundle: RawKernelTrajectoryBundle,
) -> Tuple[LanguageOccurrenceCarrier, ...]:
    """Return occurrence copies with raw trajectory bundle refs attached."""

    return tuple(
        replace(
            occurrence,
            trajectory_bundle_refs=tuple(
                sorted(set(occurrence.trajectory_bundle_refs + (trajectory_bundle.trajectory_bundle_id,)))
            ),
        )
        for occurrence in occurrences
    )


def _build_discrimination_occurrences() -> Tuple[
    Tuple[LanguageOccurrenceCarrier, ...],
    Tuple[LanguageOccurrenceCarrier, ...],
]:
    red_apple = (
        build_language_occurrence_carrier(
            occurrence_id="occurrence:red_apple:red",
            surface_form="红",
            sentence_ref="sentence:red_apple:红苹果",
            left_context=(),
            right_context=("苹果",),
            span_ref="span:red_apple:red",
            provisional_type_ref="provisional_type:red",
        ),
        build_language_occurrence_carrier(
            occurrence_id="occurrence:red_apple:apple",
            surface_form="苹果",
            sentence_ref="sentence:red_apple:红苹果",
            left_context=("红",),
            right_context=(),
            span_ref="span:red_apple:apple",
            provisional_type_ref="provisional_type:apple",
        ),
    )
    apple_is_red = (
        build_language_occurrence_carrier(
            occurrence_id="occurrence:apple_is_red:apple",
            surface_form="苹果",
            sentence_ref="sentence:apple_is_red:苹果很红",
            left_context=(),
            right_context=("很", "红"),
            span_ref="span:apple_is_red:apple",
            provisional_type_ref="provisional_type:apple",
        ),
        build_language_occurrence_carrier(
            occurrence_id="occurrence:apple_is_red:red",
            surface_form="红",
            sentence_ref="sentence:apple_is_red:苹果很红",
            left_context=("苹果", "很"),
            right_context=(),
            span_ref="span:apple_is_red:red",
            provisional_type_ref="provisional_type:red",
        ),
    )
    return red_apple, apple_is_red


def build_20_4b_sample_run(
    *,
    source_chain: OccurrenceTypeIdentityChain = None,
) -> Dict[str, object]:
    """Build 20.4b sample from the verified 20.4a occurrence/type chain."""

    source_chain = source_chain or build_20_4a_sample_chain()
    source_occurrences = source_chain.occurrence_carriers[:2]
    source_trajectory = run_multi_step_kernel_trajectory(
        sentence_ref="sentence:20_4a_source_pair",
        occurrences=source_occurrences,
        trajectory_bundle_id="trajectory:20_4b:source_pair",
        support_profile="holder_switch",
    )
    attached_source_occurrences = attach_trajectory_bundle_refs(
        occurrences=source_occurrences,
        trajectory_bundle=source_trajectory,
    )
    red_apple_occurrences, apple_is_red_occurrences = _build_discrimination_occurrences()
    red_apple_trajectory = run_multi_step_kernel_trajectory(
        sentence_ref="sentence:red_apple:红苹果",
        occurrences=red_apple_occurrences,
        trajectory_bundle_id="trajectory:20_4b:red_apple",
        support_profile="holder_switch",
    )
    apple_is_red_trajectory = run_multi_step_kernel_trajectory(
        sentence_ref="sentence:apple_is_red:苹果很红",
        occurrences=apple_is_red_occurrences,
        trajectory_bundle_id="trajectory:20_4b:apple_is_red",
        support_profile="holder_switch",
    )
    stable_support_trajectory = run_multi_step_kernel_trajectory(
        sentence_ref="sentence:20_4b:stable_support",
        occurrences=source_occurrences,
        trajectory_bundle_id="trajectory:20_4b:stable_support",
        support_profile="stable_support",
    )
    holder_switch_trajectory = run_multi_step_kernel_trajectory(
        sentence_ref="sentence:20_4b:holder_switch",
        occurrences=source_occurrences,
        trajectory_bundle_id="trajectory:20_4b:holder_switch",
        support_profile="holder_switch",
    )
    red_apple_holder_history = tuple(item.holder_key for item in red_apple_trajectory.holder_history)
    apple_is_red_holder_history = tuple(item.holder_key for item in apple_is_red_trajectory.holder_history)
    source_holder_history = tuple(item.holder_key for item in source_trajectory.holder_history)
    holder_history_has_transition = holder_switch_trajectory.holder_history_has_transition
    discrimination_holder_history_differs = red_apple_holder_history != apple_is_red_holder_history
    support_pressure_changed_across_steps = any(
        trajectory.support_pressure_changed_across_steps
        for trajectory in (source_trajectory, stable_support_trajectory, holder_switch_trajectory)
    )
    view_ready = all((
        source_chain.occurrence_type_identity_chain_ready,
        source_trajectory.trajectory_bundle_ready,
        red_apple_trajectory.trajectory_bundle_ready,
        apple_is_red_trajectory.trajectory_bundle_ready,
        stable_support_trajectory.trajectory_bundle_ready,
        holder_switch_trajectory.trajectory_bundle_ready,
        source_trajectory.trajectory_step_count >= 3,
        red_apple_trajectory.trajectory_step_count >= 3,
        apple_is_red_trajectory.trajectory_step_count >= 3,
        bool(source_trajectory.holder_history),
        stable_support_trajectory.support_pressure_changed_across_steps,
        holder_switch_trajectory.holder_history_has_transition,
        bool(source_trajectory.pressure_snapshots),
        bool(source_trajectory.support_snapshots),
        bool(source_trajectory.transition_events),
        source_trajectory.q_conservation_verified_across_steps,
        discrimination_holder_history_differs,
        all(occurrence.trajectory_bundle_refs for occurrence in attached_source_occurrences),
        not source_trajectory.stable_semantic_memory_created,
        not source_trajectory.wir_trajectory_projection_created,
        not source_trajectory.semantic_role_competition_created,
        not source_trajectory.embedding_used,
    ))
    view = MultiStepLanguageCarrierKernelRunView(
        view_id="multi_step_language_carrier_kernel_run_20_4b:view",
        source_occurrence_type_identity_chain_20_4a_ready=source_chain.occurrence_type_identity_chain_ready,
        multi_step_language_carrier_kernel_run_20_4b_ready=view_ready,
        trajectory_step_count_gte_3=source_trajectory.trajectory_step_count >= 3,
        holder_history_has_transition=holder_history_has_transition,
        stable_support_trajectory_ready=stable_support_trajectory.trajectory_bundle_ready,
        holder_switch_trajectory_ready=holder_switch_trajectory.trajectory_bundle_ready,
        support_pressure_changed_across_steps=support_pressure_changed_across_steps,
        holder_history_recorded=bool(source_trajectory.holder_history),
        support_snapshots_recorded=bool(source_trajectory.support_snapshots),
        pressure_snapshots_recorded=bool(source_trajectory.pressure_snapshots),
        transition_events_recorded=bool(source_trajectory.transition_events),
        q_conservation_verified_across_steps=source_trajectory.q_conservation_verified_across_steps,
        discrimination_receipt_created=True,
        discrimination_sentence_pair_holder_history_differs=discrimination_holder_history_differs,
        stable_semantic_memory_not_created=not source_trajectory.stable_semantic_memory_created,
        wir_trajectory_projection_created=source_trajectory.wir_trajectory_projection_created,
        semantic_role_competition_created=source_trajectory.semantic_role_competition_created,
        embedding_used=source_trajectory.embedding_used,
    )
    return {
        "source_occurrence_type_identity_chain": source_chain,
        "source_trajectory": source_trajectory,
        "attached_source_occurrences": attached_source_occurrences,
        "red_apple_trajectory": red_apple_trajectory,
        "apple_is_red_trajectory": apple_is_red_trajectory,
        "stable_support_trajectory": stable_support_trajectory,
        "holder_switch_trajectory": holder_switch_trajectory,
        "red_apple_holder_history": red_apple_holder_history,
        "apple_is_red_holder_history": apple_is_red_holder_history,
        "multi_step_view": view,
    }


__all__ = [
    "LANGUAGE_OCCURRENCE_KERNEL_CARRIER_TYPE",
    "MULTI_STEP_LANGUAGE_CARRIER_KERNEL_RUN_20_4B_SOURCE_VERSION",
    "MULTI_STEP_LANGUAGE_CARRIER_KERNEL_RUN_20_4B_VERSION",
    "HolderHistoryEntry",
    "MultiStepLanguageCarrierKernelRunView",
    "PressureSnapshot",
    "RawKernelTrajectoryBundle",
    "SupportSnapshot",
    "attach_trajectory_bundle_refs",
    "build_20_4b_sample_run",
    "run_multi_step_kernel_trajectory",
]
