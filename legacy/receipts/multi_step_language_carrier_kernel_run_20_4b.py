"""Receipt for MULTI-STEP-LANGUAGE-CARRIER-KERNEL-RUN-20.4b."""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from weilan.language_ingress.multi_step_kernel_run import (
    MULTI_STEP_LANGUAGE_CARRIER_KERNEL_RUN_20_4B_SOURCE_VERSION,
    MULTI_STEP_LANGUAGE_CARRIER_KERNEL_RUN_20_4B_VERSION,
    build_20_4b_sample_run,
)
from weilan.receipts.occurrence_type_identity_chain_20_4a import (
    generate_occurrence_type_identity_chain_20_4a_receipt,
)


@dataclass(frozen=True)
class MultiStepLanguageCarrierKernelRun20_4bReceipt:
    version: str
    source_version: str
    source_occurrence_type_identity_chain_20_4a_ready: bool

    multi_step_language_carrier_kernel_run_20_4b_ready: bool
    trajectory_step_count_gte_3: bool
    holder_history_has_transition: bool
    holder_history_recorded: bool
    pressure_snapshots_recorded: bool
    support_snapshots_recorded: bool
    transition_events_recorded: bool
    q_conservation_verified_across_steps: bool
    stable_support_trajectory_ready: bool
    holder_switch_trajectory_ready: bool
    stable_support_support_pressure_changed: bool
    holder_switch_holder_history_has_transition: bool
    at_least_one_sample_support_pressure_changed: bool
    at_least_one_sample_holder_history_switched: bool
    occurrence_trajectory_bundle_refs_attached: bool
    discrimination_receipt_created: bool
    discrimination_sentence_pair_holder_history_differs: bool
    stable_semantic_memory_not_created: bool

    trajectory_step_count: int
    holder_history_keys: Tuple[str, ...]
    pressure_snapshot_count: int
    support_snapshot_count: int
    transition_event_count: int
    collapse_event_count: int
    regroup_event_count: int
    collapse_required_for_trajectory: bool

    red_apple_holder_history_keys: Tuple[str, ...]
    apple_is_red_holder_history_keys: Tuple[str, ...]
    stable_support_holder_history_keys: Tuple[str, ...]
    holder_switch_holder_history_keys: Tuple[str, ...]

    wir_trajectory_projection_created: bool
    dynamic_edge_evidence_created: bool
    semantic_role_competition_created: bool
    embedding_used: bool
    stable_semantic_memory_created: bool
    receipt_ready: bool


def build_multi_step_language_carrier_kernel_run_20_4b_sample() -> Dict[str, object]:
    """Build the 20.4b sample run."""

    source_20_4a_receipt = generate_occurrence_type_identity_chain_20_4a_receipt()
    sample = build_20_4b_sample_run()
    sample["source_20_4a_receipt"] = source_20_4a_receipt
    return sample


def generate_multi_step_language_carrier_kernel_run_20_4b_receipt() -> Dict[str, object]:
    """Generate the MULTI-STEP-LANGUAGE-CARRIER-KERNEL-RUN-20.4b receipt."""

    sample = build_multi_step_language_carrier_kernel_run_20_4b_sample()
    source_receipt = sample["source_20_4a_receipt"]
    trajectory = sample["source_trajectory"]
    attached_occurrences = sample["attached_source_occurrences"]
    red_apple_trajectory = sample["red_apple_trajectory"]
    apple_is_red_trajectory = sample["apple_is_red_trajectory"]
    stable_support_trajectory = sample["stable_support_trajectory"]
    holder_switch_trajectory = sample["holder_switch_trajectory"]
    view = sample["multi_step_view"]

    source_ready = bool(source_receipt["receipt_ready"])
    occurrence_trajectory_bundle_refs_attached = all(
        trajectory.trajectory_bundle_id in occurrence.trajectory_bundle_refs
        for occurrence in attached_occurrences
    )
    dynamic_edge_evidence_created = False
    forbidden_clear = all((
        not trajectory.stable_semantic_memory_created,
        not trajectory.wir_trajectory_projection_created,
        not dynamic_edge_evidence_created,
        not trajectory.semantic_role_competition_created,
        not trajectory.embedding_used,
        not red_apple_trajectory.stable_semantic_memory_created,
        not apple_is_red_trajectory.stable_semantic_memory_created,
        not stable_support_trajectory.stable_semantic_memory_created,
        not holder_switch_trajectory.stable_semantic_memory_created,
    ))
    at_least_one_sample_support_pressure_changed = any(
        item.support_pressure_changed_across_steps
        for item in (
            trajectory,
            red_apple_trajectory,
            apple_is_red_trajectory,
            stable_support_trajectory,
            holder_switch_trajectory,
        )
    )
    at_least_one_sample_holder_history_switched = any(
        item.holder_history_has_transition
        for item in (
            trajectory,
            red_apple_trajectory,
            apple_is_red_trajectory,
            stable_support_trajectory,
            holder_switch_trajectory,
        )
    )
    receipt_ready = all((
        source_ready,
        view.multi_step_language_carrier_kernel_run_20_4b_ready,
        view.trajectory_step_count_gte_3,
        view.holder_history_has_transition,
        view.holder_history_recorded,
        view.pressure_snapshots_recorded,
        view.support_snapshots_recorded,
        view.transition_events_recorded,
        view.q_conservation_verified_across_steps,
        view.stable_support_trajectory_ready,
        view.holder_switch_trajectory_ready,
        stable_support_trajectory.support_pressure_changed_across_steps,
        holder_switch_trajectory.holder_history_has_transition,
        at_least_one_sample_support_pressure_changed,
        at_least_one_sample_holder_history_switched,
        occurrence_trajectory_bundle_refs_attached,
        view.discrimination_receipt_created,
        view.discrimination_sentence_pair_holder_history_differs,
        forbidden_clear,
    ))

    return asdict(MultiStepLanguageCarrierKernelRun20_4bReceipt(
        version=MULTI_STEP_LANGUAGE_CARRIER_KERNEL_RUN_20_4B_VERSION,
        source_version=MULTI_STEP_LANGUAGE_CARRIER_KERNEL_RUN_20_4B_SOURCE_VERSION,
        source_occurrence_type_identity_chain_20_4a_ready=source_ready,
        multi_step_language_carrier_kernel_run_20_4b_ready=view.multi_step_language_carrier_kernel_run_20_4b_ready,
        trajectory_step_count_gte_3=view.trajectory_step_count_gte_3,
        holder_history_has_transition=view.holder_history_has_transition,
        holder_history_recorded=view.holder_history_recorded,
        pressure_snapshots_recorded=view.pressure_snapshots_recorded,
        support_snapshots_recorded=view.support_snapshots_recorded,
        transition_events_recorded=view.transition_events_recorded,
        q_conservation_verified_across_steps=view.q_conservation_verified_across_steps,
        stable_support_trajectory_ready=view.stable_support_trajectory_ready,
        holder_switch_trajectory_ready=view.holder_switch_trajectory_ready,
        stable_support_support_pressure_changed=stable_support_trajectory.support_pressure_changed_across_steps,
        holder_switch_holder_history_has_transition=holder_switch_trajectory.holder_history_has_transition,
        at_least_one_sample_support_pressure_changed=at_least_one_sample_support_pressure_changed,
        at_least_one_sample_holder_history_switched=at_least_one_sample_holder_history_switched,
        occurrence_trajectory_bundle_refs_attached=occurrence_trajectory_bundle_refs_attached,
        discrimination_receipt_created=view.discrimination_receipt_created,
        discrimination_sentence_pair_holder_history_differs=view.discrimination_sentence_pair_holder_history_differs,
        stable_semantic_memory_not_created=view.stable_semantic_memory_not_created,
        trajectory_step_count=trajectory.trajectory_step_count,
        holder_history_keys=tuple(item.holder_key for item in trajectory.holder_history),
        pressure_snapshot_count=len(trajectory.pressure_snapshots),
        support_snapshot_count=len(trajectory.support_snapshots),
        transition_event_count=len(trajectory.transition_events),
        collapse_event_count=len(trajectory.collapse_event_refs),
        regroup_event_count=len(trajectory.regroup_event_refs),
        collapse_required_for_trajectory=trajectory.collapse_required_for_trajectory,
        red_apple_holder_history_keys=sample["red_apple_holder_history"],
        apple_is_red_holder_history_keys=sample["apple_is_red_holder_history"],
        stable_support_holder_history_keys=tuple(item.holder_key for item in stable_support_trajectory.holder_history),
        holder_switch_holder_history_keys=tuple(item.holder_key for item in holder_switch_trajectory.holder_history),
        wir_trajectory_projection_created=view.wir_trajectory_projection_created,
        dynamic_edge_evidence_created=dynamic_edge_evidence_created,
        semantic_role_competition_created=view.semantic_role_competition_created,
        embedding_used=view.embedding_used,
        stable_semantic_memory_created=not view.stable_semantic_memory_not_created,
        receipt_ready=receipt_ready,
    ))


def main() -> None:
    receipt = generate_multi_step_language_carrier_kernel_run_20_4b_receipt()
    print("=" * 80)
    print("MULTI STEP LANGUAGE CARRIER KERNEL RUN 20.4b RECEIPT")
    print("=" * 80)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 80)
    if not receipt["receipt_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
