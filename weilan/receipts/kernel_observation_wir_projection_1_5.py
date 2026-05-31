"""Receipt for KERNEL-OBSERVATION-WIR-PROJECTION-1.5."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.observation_wir_projection import project_kernel_observation_to_wir
from weilan.kernel.transition_observation import observe_kernel_step_transition
from weilan.receipts.kernel_transition_observation_1_4 import generate_observed_step_results
from weilan.receipts.kernel_transition_observation_1_4_close import generate_kernel_transition_observation_1_4_close_receipt

CURRENT_VERSION = "KERNEL-OBSERVATION-WIR-PROJECTION-1.5"
SOURCE_VERSION = "KERNEL-TRANSITION-OBSERVATION-1.4.close"


@dataclass(frozen=True)
class KernelObservationWirProjection15Receipt:
    current_version: str
    source_version: str
    source_kernel_transition_observation_1_4_close_ready: bool
    kernel_observation_wir_projection_ready: bool
    wir_object_projection_created: bool
    wir_relation_projection_created: bool
    wir_event_projection_created: bool
    wir_guard_projection_created: bool
    step_observation_projected: bool
    collapse_regroup_projected: bool
    q_conservation_projected: bool
    operator_authority_projected: bool
    payload_ref_only: bool
    observation_not_mutated: bool
    kernel_state_not_copied: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    kernel_observation_wir_projection_1_5_ready: bool
    close_mode: str


def generate_kernel_observation_wir_projection_1_5_receipt() -> Dict[str, object]:
    source = generate_kernel_transition_observation_1_4_close_receipt()
    results = generate_observed_step_results()
    observations = tuple(observe_kernel_step_transition(result) for result in results)
    collapse_observation = next((item for item in observations if item.events.collapse_applied), None)
    projection = project_kernel_observation_to_wir(collapse_observation)
    state = projection.wir_state

    source_ready = bool(source.get("kernel_transition_observation_1_4_close_ready"))
    object_types = {item.object_type for item in state.objects.values()}
    relation_types = {item.relation_type for item in state.relations.values()}
    event_types = {item.event_type for item in state.events.values()}
    guard_types = {item.guard_type for item in state.guards.values()}

    wir_object_projection_created = bool(state.objects and projection.object_refs)
    wir_relation_projection_created = bool(state.relations and projection.relation_refs)
    wir_event_projection_created = bool(state.events and projection.event_refs)
    wir_guard_projection_created = bool(state.guards and projection.guard_refs)
    step_observation_projected = "KernelStepObservation" in object_types
    collapse_regroup_projected = bool(
        "KernelCollapseEventRef" in object_types
        and "KernelRegroupEventRef" in object_types
        and "collapse_applied_observed" in event_types
        and "regroup_applied_observed" in event_types
        and "collapse_emits_trace" in relation_types
        and "trace_seeds_regroup" in relation_types
    )
    q_conservation_projected = any(
        guard_type == "kernel_observation_q_conserved"
        and guard.passed
        for guard_type, guard in ((guard.guard_type, guard) for guard in state.guards.values())
    )
    operator_authority_projected = any(
        guard_type == "kernel_observation_operator_authority_used"
        and guard.passed
        for guard_type, guard in ((guard.guard_type, guard) for guard in state.guards.values())
    )
    payload_ref_only = bool(projection.payload_ref_only)
    observation_not_mutated = bool(projection.observation_not_mutated)
    kernel_state_not_copied = bool(
        projection.kernel_state_not_copied
        and not hasattr(projection, "pre_state")
        and not hasattr(projection, "post_state")
        and not hasattr(projection, "authority_readout")
    )
    runtime_not_started = bool(projection.runtime_not_started)
    memory_not_written = bool(projection.memory_not_written)
    output_not_created = bool(projection.output_not_created)
    corpus_not_loaded = bool(projection.corpus_not_loaded)
    vector_not_connected = bool(projection.vector_not_connected)
    frontend_not_started = bool(projection.frontend_not_started)

    kernel_observation_wir_projection_ready = all((
        source_ready,
        wir_object_projection_created,
        wir_relation_projection_created,
        wir_event_projection_created,
        wir_guard_projection_created,
        step_observation_projected,
        collapse_regroup_projected,
        q_conservation_projected,
        operator_authority_projected,
        payload_ref_only,
        observation_not_mutated,
        kernel_state_not_copied,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(KernelObservationWirProjection15Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_transition_observation_1_4_close_ready=source_ready,
        kernel_observation_wir_projection_ready=kernel_observation_wir_projection_ready,
        wir_object_projection_created=wir_object_projection_created,
        wir_relation_projection_created=wir_relation_projection_created,
        wir_event_projection_created=wir_event_projection_created,
        wir_guard_projection_created=wir_guard_projection_created,
        step_observation_projected=step_observation_projected,
        collapse_regroup_projected=collapse_regroup_projected,
        q_conservation_projected=q_conservation_projected,
        operator_authority_projected=operator_authority_projected,
        payload_ref_only=payload_ref_only,
        observation_not_mutated=observation_not_mutated,
        kernel_state_not_copied=kernel_state_not_copied,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        kernel_observation_wir_projection_1_5_ready=kernel_observation_wir_projection_ready,
        close_mode="kernel_observation_wir_projection_only",
    ))


def main() -> None:
    receipt = generate_kernel_observation_wir_projection_1_5_receipt()
    print("=== KERNEL OBSERVATION WIR PROJECTION 1.5 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
