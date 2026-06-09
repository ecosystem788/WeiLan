"""Receipt for RUNTIME-SCHEDULER-SEED-18.6."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_deposition_proposal_18_5 import (
    build_semantic_deposition_proposal_18_5_sample,
    generate_semantic_deposition_proposal_18_5_receipt,
)
from weilan.runtime.scheduler_seed import (
    RUNTIME_SCHEDULER_SEED_18_6_SOURCE_VERSION,
    RUNTIME_SCHEDULER_SEED_18_6_VERSION,
    build_runtime_schedule_proposal,
    build_runtime_schedule_source_bundle,
    build_runtime_scheduler_seed_view,
)


@dataclass(frozen=True)
class RuntimeSchedulerSeed186Receipt:
    current_version: str
    source_version: str
    source_semantic_deposition_proposal_ready: bool
    source_proposal_ref: str
    source_observation_ref: str
    source_wir_ingress_ref: str
    source_carrier_set_ref: str
    source_kernel_transition_ref: str
    source_kernel_next_competition_ref: str
    source_q_conservation_ref: str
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
    language_ingress_wir_operator_id: str
    language_ingress_wir_event_id: str
    language_ingress_wir_guard_id: str
    kernel_wir_projection_operator_id: str
    kernel_wir_projection_event_id: str
    kernel_wir_projection_guard_id: str
    proposal_wir_projection_operator_id: str
    proposal_wir_projection_event_id: str
    proposal_wir_projection_guard_id: str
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
    close_mode: str


def build_runtime_scheduler_seed_18_6_sample() -> Dict[str, object]:
    """Build the 18.6 runtime scheduler seed sample from 18.5."""

    source_18_5_receipt = generate_semantic_deposition_proposal_18_5_receipt()
    source_18_5_sample = build_semantic_deposition_proposal_18_5_sample()
    bundle = build_runtime_schedule_source_bundle(
        source_semantic_deposition_proposal_18_5_ready=bool(
            source_18_5_receipt["semantic_deposition_proposal_ready"]
        ),
        source_18_5_sample=source_18_5_sample,
    )
    proposal = build_runtime_schedule_proposal(bundle=bundle)
    view = build_runtime_scheduler_seed_view(bundle=bundle, proposal=proposal)
    return {
        "source_semantic_deposition_proposal_18_5_receipt": source_18_5_receipt,
        "source_semantic_deposition_proposal_18_5_sample": source_18_5_sample,
        "runtime_schedule_source_bundle": bundle,
        "runtime_schedule_proposal": proposal,
        "runtime_scheduler_seed_view": view,
    }


def generate_runtime_scheduler_seed_18_6_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-SCHEDULER-SEED-18.6 receipt."""

    sample = build_runtime_scheduler_seed_18_6_sample()
    source_receipt = sample["source_semantic_deposition_proposal_18_5_receipt"]
    bundle = sample["runtime_schedule_source_bundle"]
    view = sample["runtime_scheduler_seed_view"]

    source_semantic_deposition_proposal_ready = bool(
        source_receipt["semantic_deposition_proposal_ready"]
    )
    ready = all((
        source_semantic_deposition_proposal_ready,
        bundle.source_bundle_ready,
        view.runtime_scheduler_seed_18_6_view_ready,
        view.runtime_scheduler_seed_ready,
        view.runtime_schedule_proposal_created,
        view.schedule_references_verified_wir_operators,
        view.schedule_references_guards,
        view.schedule_references_input_refs,
        view.schedule_step_count_gt_zero,
        view.referenced_operator_count >= 3,
        view.referenced_event_count >= 3,
        view.referenced_guard_count >= 3,
        view.referenced_input_ref_count >= 6,
        bundle.language_ingress_wir_operator_id,
        bundle.language_ingress_wir_event_id,
        bundle.language_ingress_wir_guard_id,
        bundle.kernel_wir_projection_operator_id,
        bundle.kernel_wir_projection_event_id,
        bundle.kernel_wir_projection_guard_id,
        bundle.proposal_wir_projection_operator_id,
        bundle.proposal_wir_projection_event_id,
        bundle.proposal_wir_projection_guard_id,
        view.runtime_direct_execution_not_opened,
        not view.runtime_dispatch_started,
        not view.runtime_direct_execution_started,
        not view.runtime_execution_started,
        not view.memory_candidate_written,
        not view.memory_write_performed,
        not view.semantic_binding_created,
        not view.semantic_attractor_created,
        not view.stable_semantic_memory_write_performed,
        not view.output_created,
        not view.feedback_controller_started,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.self_modification_performed,
    ))

    return asdict(RuntimeSchedulerSeed186Receipt(
        current_version=RUNTIME_SCHEDULER_SEED_18_6_VERSION,
        source_version=RUNTIME_SCHEDULER_SEED_18_6_SOURCE_VERSION,
        source_semantic_deposition_proposal_ready=source_semantic_deposition_proposal_ready,
        source_proposal_ref=bundle.source_proposal_ref,
        source_observation_ref=bundle.source_observation_ref,
        source_wir_ingress_ref=bundle.source_wir_ingress_ref,
        source_carrier_set_ref=bundle.source_carrier_set_ref,
        source_kernel_transition_ref=bundle.source_kernel_transition_ref,
        source_kernel_next_competition_ref=bundle.source_kernel_next_competition_ref,
        source_q_conservation_ref=bundle.source_q_conservation_ref,
        runtime_scheduler_seed_ready=ready,
        runtime_schedule_proposal_created=view.runtime_schedule_proposal_created,
        schedule_references_verified_wir_operators=view.schedule_references_verified_wir_operators,
        schedule_references_guards=view.schedule_references_guards,
        schedule_references_input_refs=view.schedule_references_input_refs,
        schedule_step_count=view.schedule_step_count,
        schedule_step_count_gt_zero=view.schedule_step_count_gt_zero,
        referenced_operator_count=view.referenced_operator_count,
        referenced_event_count=view.referenced_event_count,
        referenced_guard_count=view.referenced_guard_count,
        referenced_input_ref_count=view.referenced_input_ref_count,
        language_ingress_wir_operator_id=bundle.language_ingress_wir_operator_id,
        language_ingress_wir_event_id=bundle.language_ingress_wir_event_id,
        language_ingress_wir_guard_id=bundle.language_ingress_wir_guard_id,
        kernel_wir_projection_operator_id=bundle.kernel_wir_projection_operator_id,
        kernel_wir_projection_event_id=bundle.kernel_wir_projection_event_id,
        kernel_wir_projection_guard_id=bundle.kernel_wir_projection_guard_id,
        proposal_wir_projection_operator_id=bundle.proposal_wir_projection_operator_id,
        proposal_wir_projection_event_id=bundle.proposal_wir_projection_event_id,
        proposal_wir_projection_guard_id=bundle.proposal_wir_projection_guard_id,
        runtime_direct_execution_not_opened=view.runtime_direct_execution_not_opened,
        runtime_dispatch_started=view.runtime_dispatch_started,
        runtime_direct_execution_started=view.runtime_direct_execution_started,
        runtime_execution_started=view.runtime_execution_started,
        memory_candidate_written=view.memory_candidate_written,
        memory_write_performed=view.memory_write_performed,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        stable_semantic_memory_write_performed=view.stable_semantic_memory_write_performed,
        output_created=view.output_created,
        feedback_controller_started=view.feedback_controller_started,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        self_modification_performed=view.self_modification_performed,
        close_mode="runtime_scheduler_seed_18_6_schedule_proposal_only_no_dispatch_or_execution",
    ))


def main() -> None:
    receipt = generate_runtime_scheduler_seed_18_6_receipt()
    print("=" * 60)
    print("=== RUNTIME SCHEDULER SEED 18.6 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_scheduler_seed_ready"]:
        print("RUNTIME-SCHEDULER-SEED-18.6 PASSED")
    else:
        print("RUNTIME-SCHEDULER-SEED-18.6 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
