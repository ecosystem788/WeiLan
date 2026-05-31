"""Receipt for KERNEL-OBSERVATION-WIR-VERIFIER-1.6.close."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_observation_wir_projection_1_5_close import generate_kernel_observation_wir_projection_1_5_close_receipt
from weilan.receipts.kernel_observation_wir_verifier_1_6 import generate_kernel_observation_wir_verifier_1_6_receipt

CURRENT_VERSION = "KERNEL-OBSERVATION-WIR-VERIFIER-1.6.close"
SOURCE_VERSION = "KERNEL-OBSERVATION-WIR-VERIFIER-1.6"


@dataclass(frozen=True)
class KernelObservationWirVerifier16CloseReceipt:
    current_version: str
    source_version: str
    source_kernel_observation_wir_verifier_1_6_ready: bool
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
    kernel_observation_wir_verifier_1_6_close_ready: bool
    close_mode: str



def generate_kernel_observation_wir_verifier_1_6_close_receipt() -> Dict[str, object]:
    source_verifier = generate_kernel_observation_wir_verifier_1_6_receipt()
    source_projection = generate_kernel_observation_wir_projection_1_5_close_receipt()

    source_verifier_ready = bool(source_verifier.get("kernel_observation_wir_verifier_1_6_ready"))
    source_projection_ready = bool(source_projection.get("kernel_observation_wir_projection_1_5_close_ready"))
    
    kernel_observation_wir_verifier_ready = bool(source_verifier.get("kernel_observation_wir_verifier_ready"))
    projection_input_loaded = bool(source_verifier.get("projection_input_loaded"))
    wir_projection_verified = bool(source_verifier.get("wir_projection_verified"))
    object_refs_closed = bool(source_verifier.get("object_refs_closed"))
    relation_refs_closed = bool(source_verifier.get("relation_refs_closed"))
    event_refs_closed = bool(source_verifier.get("event_refs_closed"))
    guard_refs_closed = bool(source_verifier.get("guard_refs_closed"))
    no_dangling_refs = bool(source_verifier.get("no_dangling_refs"))
    required_object_types_present = bool(source_verifier.get("required_object_types_present"))
    required_relation_types_present = bool(source_verifier.get("required_relation_types_present"))
    required_event_types_present = bool(source_verifier.get("required_event_types_present"))
    required_guard_types_present = bool(source_verifier.get("required_guard_types_present"))
    collapse_trace_regroup_chain_verified = bool(source_verifier.get("collapse_trace_regroup_chain_verified"))
    q_conservation_verified = bool(source_verifier.get("q_conservation_verified"))
    operator_authority_verified = bool(source_verifier.get("operator_authority_verified"))
    payload_ref_only_verified = bool(source_verifier.get("payload_ref_only_verified"))
    kernel_state_not_copied_verified = bool(source_verifier.get("kernel_state_not_copied_verified"))
    observation_not_mutated_verified = bool(source_verifier.get("observation_not_mutated_verified"))
    runtime_not_started = bool(source_verifier.get("runtime_not_started"))
    memory_not_written = bool(source_verifier.get("memory_not_written"))
    output_not_created = bool(source_verifier.get("output_not_created"))
    corpus_not_loaded = bool(source_verifier.get("corpus_not_loaded"))
    vector_not_connected = bool(source_verifier.get("vector_not_connected"))
    frontend_not_started = bool(source_verifier.get("frontend_not_started"))

    ready = all((
        source_verifier_ready,
        source_projection_ready,
        kernel_observation_wir_verifier_ready,
        projection_input_loaded,
        wir_projection_verified,
        object_refs_closed,
        relation_refs_closed,
        event_refs_closed,
        guard_refs_closed,
        no_dangling_refs,
        required_object_types_present,
        required_relation_types_present,
        required_event_types_present,
        required_guard_types_present,
        collapse_trace_regroup_chain_verified,
        q_conservation_verified,
        operator_authority_verified,
        payload_ref_only_verified,
        kernel_state_not_copied_verified,
        observation_not_mutated_verified,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(KernelObservationWirVerifier16CloseReceipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_observation_wir_verifier_1_6_ready=source_verifier_ready,
        source_kernel_observation_wir_projection_1_5_close_ready=source_projection_ready,
        kernel_observation_wir_verifier_ready=kernel_observation_wir_verifier_ready,
        projection_input_loaded=projection_input_loaded,
        wir_projection_verified=wir_projection_verified,
        object_refs_closed=object_refs_closed,
        relation_refs_closed=relation_refs_closed,
        event_refs_closed=event_refs_closed,
        guard_refs_closed=guard_refs_closed,
        no_dangling_refs=no_dangling_refs,
        required_object_types_present=required_object_types_present,
        required_relation_types_present=required_relation_types_present,
        required_event_types_present=required_event_types_present,
        required_guard_types_present=required_guard_types_present,
        collapse_trace_regroup_chain_verified=collapse_trace_regroup_chain_verified,
        q_conservation_verified=q_conservation_verified,
        operator_authority_verified=operator_authority_verified,
        payload_ref_only_verified=payload_ref_only_verified,
        kernel_state_not_copied_verified=kernel_state_not_copied_verified,
        observation_not_mutated_verified=observation_not_mutated_verified,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        kernel_observation_wir_verifier_1_6_close_ready=ready,
        close_mode="kernel_observation_wir_verifier_1_6_close_only",
    ))


def main() -> None:
    receipt = generate_kernel_observation_wir_verifier_1_6_close_receipt()
    print("=== KERNEL OBSERVATION WIR VERIFIER 1.6 CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
