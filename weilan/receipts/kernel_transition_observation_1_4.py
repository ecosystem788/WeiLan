"""Receipt for KERNEL-TRANSITION-OBSERVATION-1.4."""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from weilan.kernel.state import KernelState, KernelStepConfig, KernelStepInput
from weilan.kernel.step import run_kernel_step
from weilan.kernel.transition_observation import observe_kernel_step_transition
from weilan.receipts.kernel_collapse_regroup_path_1_3 import build_path_sample_carriers
from weilan.receipts.kernel_collapse_regroup_path_1_3_close import generate_kernel_collapse_regroup_path_1_3_close_receipt

CURRENT_VERSION = "KERNEL-TRANSITION-OBSERVATION-1.4"
SOURCE_VERSION = "KERNEL-COLLAPSE-REGROUP-PATH-1.3.close"


@dataclass(frozen=True)
class KernelTransitionObservation14Receipt:
    current_version: str
    source_version: str
    source_kernel_collapse_regroup_path_1_3_close_ready: bool
    transition_observation_ready: bool
    step_observation_created: bool
    transition_observation_created: bool
    carrier_delta_observation_created: bool
    event_observation_created: bool
    guard_observation_created: bool
    observation_is_read_only: bool
    observation_payload_ref_only: bool
    q_conserved_observed: bool
    competition_observed: bool
    collapse_regroup_observed: bool
    operator_authority_observed: bool
    holder_transition_observed: bool
    no_full_state_payload_copied: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    kernel_transition_observation_1_4_ready: bool
    close_mode: str


def generate_observed_step_results():
    state = KernelState(
        state_id="kernel_transition_observation_1_4:state",
        carriers=build_path_sample_carriers(),
        total_q=1.0,
    )
    config = KernelStepConfig(
        max_transfer_rate=0.08,
        pressure_growth_rate=0.35,
        fatigue_growth_rate=0.25,
        pressure_decay_rate=0.02,
        fatigue_decay_rate=0.01,
        regroup_candidate_count=3,
        allow_collapse_apply=True,
    )
    results = []
    for _ in range(8):
        result = run_kernel_step(
            KernelStepInput(
                state=state,
                config=config,
                field_matches={"carrier:a": 0.8},
            )
        )
        results.append(result)
        state = result.post_state
        if result.collapse_event is not None:
            break
    return tuple(results)


def generate_kernel_transition_observation_1_4_receipt() -> Dict[str, object]:
    source = generate_kernel_collapse_regroup_path_1_3_close_receipt()
    results = generate_observed_step_results()
    observations = tuple(observe_kernel_step_transition(result) for result in results)
    first_observation = observations[0] if observations else None
    collapse_observation = next((item for item in observations if item.events.collapse_applied), None)

    source_ready = bool(source.get("kernel_collapse_regroup_path_1_3_close_ready"))
    transition_observation_ready = bool(observations)
    step_observation_created = bool(first_observation and first_observation.step_id)
    transition_observation_created = bool(first_observation and first_observation.transition.transition_id)
    carrier_delta_observation_created = bool(first_observation and first_observation.carrier_delta.active_carrier_count_before > 0)
    event_observation_created = bool(first_observation and first_observation.events is not None)
    guard_observation_created = bool(first_observation and first_observation.guards is not None)
    observation_is_read_only = all(item.observation_is_read_only for item in observations)
    observation_payload_ref_only = all(item.observation_payload_ref_only for item in observations)
    q_conserved_observed = all(item.carrier_delta.q_conserved and item.guards.q_conserved for item in observations)
    competition_observed = any(item.events.competition_committed for item in observations)
    collapse_regroup_observed = bool(
        collapse_observation
        and collapse_observation.events.collapse_applied
        and collapse_observation.events.regroup_applied
        and collapse_observation.events.collapse_event_id
        and collapse_observation.events.regroup_event_id
        and collapse_observation.events.regroup_candidate_keys
    )
    operator_authority_observed = all(item.guards.operator_authority_used for item in observations)
    holder_transition_observed = any(
        item.transition.pre_holder_key != item.transition.post_holder_key
        for item in observations
    )
    no_full_state_payload_copied = all(
        not hasattr(item, "pre_state")
        and not hasattr(item, "post_state")
        and not hasattr(item, "authority_readout")
        for item in observations
    )

    runtime_not_started = all(item.guards.runtime_not_started for item in observations)
    memory_not_written = all(item.guards.memory_not_written for item in observations)
    output_not_created = all(item.guards.output_not_created for item in observations)
    corpus_not_loaded = all(item.guards.corpus_not_loaded for item in observations)
    vector_not_connected = all(item.guards.vector_not_connected for item in observations)
    frontend_not_started = all(item.guards.frontend_not_started for item in observations)

    ready = all((
        source_ready,
        transition_observation_ready,
        step_observation_created,
        transition_observation_created,
        carrier_delta_observation_created,
        event_observation_created,
        guard_observation_created,
        observation_is_read_only,
        observation_payload_ref_only,
        q_conserved_observed,
        competition_observed,
        collapse_regroup_observed,
        operator_authority_observed,
        holder_transition_observed,
        no_full_state_payload_copied,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(KernelTransitionObservation14Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_collapse_regroup_path_1_3_close_ready=source_ready,
        transition_observation_ready=transition_observation_ready,
        step_observation_created=step_observation_created,
        transition_observation_created=transition_observation_created,
        carrier_delta_observation_created=carrier_delta_observation_created,
        event_observation_created=event_observation_created,
        guard_observation_created=guard_observation_created,
        observation_is_read_only=observation_is_read_only,
        observation_payload_ref_only=observation_payload_ref_only,
        q_conserved_observed=q_conserved_observed,
        competition_observed=competition_observed,
        collapse_regroup_observed=collapse_regroup_observed,
        operator_authority_observed=operator_authority_observed,
        holder_transition_observed=holder_transition_observed,
        no_full_state_payload_copied=no_full_state_payload_copied,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        kernel_transition_observation_1_4_ready=ready,
        close_mode="kernel_transition_observation_read_only",
    ))


def main() -> None:
    receipt = generate_kernel_transition_observation_1_4_receipt()
    print("=== KERNEL TRANSITION OBSERVATION 1.4 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
