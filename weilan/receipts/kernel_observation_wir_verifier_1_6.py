"""Receipt for KERNEL-OBSERVATION-WIR-VERIFIER-1.6."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.observation_wir_projection import project_kernel_observation_to_wir
from weilan.kernel.observation_wir_verifier import verify_kernel_observation_wir_projection
from weilan.kernel.transition_observation import observe_kernel_step_transition
from weilan.receipts.kernel_observation_wir_projection_1_5_close import generate_kernel_observation_wir_projection_1_5_close_receipt
from weilan.receipts.kernel_transition_observation_1_4 import generate_observed_step_results

CURRENT_VERSION = "KERNEL-OBSERVATION-WIR-VERIFIER-1.6"
SOURCE_VERSION = "KERNEL-OBSERVATION-WIR-PROJECTION-1.5.close"


@dataclass(frozen=True)
class KernelObservationWirVerifier16Receipt:
    current_version: str
    source_version: str
    source_kernel_observation_wir_projection_1_5_close_ready: bool
    kernel_observation_wir_verifier_ready: bool
    projection_input_loaded: bool
    wir_projection_verified: bool
    object_refs_closed: bool
    relation_refs_closed: bool
    event_refs_closed: bool
    guard_refs_closed: bool
    no_dangling_refs: bool
    required_object_types_present: bool
    required_relation_types_present: bool
    required_event_types_present: bool
    required_guard_types_present: bool
    collapse_trace_regroup_chain_verified: bool
    q_conservation_verified: bool
    operator_authority_verified: bool
    payload_ref_only_verified: bool
    kernel_state_not_copied_verified: bool
    observation_not_mutated_verified: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    kernel_observation_wir_verifier_1_6_ready: bool
    close_mode: str


def build_verified_projection():
    results = generate_observed_step_results()
    observations = tuple(observe_kernel_step_transition(result) for result in results)
    collapse_observation = next((item for item in observations if item.events.collapse_applied), None)
    projection = project_kernel_observation_to_wir(collapse_observation)
    verification = verify_kernel_observation_wir_projection(projection)
    return projection, verification


def generate_kernel_observation_wir_verifier_1_6_receipt() -> Dict[str, object]:
    source = generate_kernel_observation_wir_projection_1_5_close_receipt()
    projection, verification = build_verified_projection()

    source_ready = bool(source.get("kernel_observation_wir_projection_1_5_close_ready"))
    kernel_observation_wir_verifier_ready = bool(verification.wir_projection_verified)
    runtime_not_started = bool(verification.runtime_not_started)
    memory_not_written = bool(verification.memory_not_written)
    output_not_created = bool(verification.output_not_created)
    corpus_not_loaded = bool(verification.corpus_not_loaded)
    vector_not_connected = bool(verification.vector_not_connected)
    frontend_not_started = bool(verification.frontend_not_started)

    ready = all((
        source_ready,
        kernel_observation_wir_verifier_ready,
        verification.projection_input_loaded,
        verification.wir_projection_verified,
        verification.object_refs_closed,
        verification.relation_refs_closed,
        verification.event_refs_closed,
        verification.guard_refs_closed,
        verification.no_dangling_refs,
        verification.required_object_types_present,
        verification.required_relation_types_present,
        verification.required_event_types_present,
        verification.required_guard_types_present,
        verification.collapse_trace_regroup_chain_verified,
        verification.q_conservation_verified,
        verification.operator_authority_verified,
        verification.payload_ref_only_verified,
        verification.kernel_state_not_copied_verified,
        verification.observation_not_mutated_verified,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(KernelObservationWirVerifier16Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_observation_wir_projection_1_5_close_ready=source_ready,
        kernel_observation_wir_verifier_ready=kernel_observation_wir_verifier_ready,
        projection_input_loaded=verification.projection_input_loaded,
        wir_projection_verified=verification.wir_projection_verified,
        object_refs_closed=verification.object_refs_closed,
        relation_refs_closed=verification.relation_refs_closed,
        event_refs_closed=verification.event_refs_closed,
        guard_refs_closed=verification.guard_refs_closed,
        no_dangling_refs=verification.no_dangling_refs,
        required_object_types_present=verification.required_object_types_present,
        required_relation_types_present=verification.required_relation_types_present,
        required_event_types_present=verification.required_event_types_present,
        required_guard_types_present=verification.required_guard_types_present,
        collapse_trace_regroup_chain_verified=verification.collapse_trace_regroup_chain_verified,
        q_conservation_verified=verification.q_conservation_verified,
        operator_authority_verified=verification.operator_authority_verified,
        payload_ref_only_verified=verification.payload_ref_only_verified,
        kernel_state_not_copied_verified=verification.kernel_state_not_copied_verified,
        observation_not_mutated_verified=verification.observation_not_mutated_verified,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        kernel_observation_wir_verifier_1_6_ready=ready,
        close_mode="kernel_observation_wir_verifier_only",
    ))


def main() -> None:
    receipt = generate_kernel_observation_wir_verifier_1_6_receipt()
    print("=== KERNEL OBSERVATION WIR VERIFIER 1.6 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
