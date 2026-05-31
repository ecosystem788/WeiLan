"""Receipt for KERNEL-VERIFIED-WIR-HANDOFF-1.7."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.observation_wir_projection import project_kernel_observation_to_wir
from weilan.kernel.observation_wir_verifier import verify_kernel_observation_wir_projection
from weilan.kernel.transition_observation import observe_kernel_step_transition
from weilan.kernel.verified_wir_handoff import build_kernel_verified_wir_handoff
from weilan.receipts.kernel_observation_wir_verifier_1_6_close import generate_kernel_observation_wir_verifier_1_6_close_receipt
from weilan.receipts.kernel_transition_observation_1_4 import generate_observed_step_results

CURRENT_VERSION = "KERNEL-VERIFIED-WIR-HANDOFF-1.7"
SOURCE_VERSION = "KERNEL-OBSERVATION-WIR-VERIFIER-1.6.close"


@dataclass(frozen=True)
class KernelVerifiedWirHandoff17Receipt:
    current_version: str
    source_version: str
    source_kernel_observation_wir_verifier_1_6_close_ready: bool
    kernel_verified_wir_handoff_ready: bool
    projection_input_loaded: bool
    verification_input_loaded: bool
    handoff_envelope_created: bool
    handoff_summary_created: bool
    handoff_boundary_created: bool
    verified_projection_ref_preserved: bool
    verification_ready_preserved: bool
    object_relation_event_guard_counts_preserved: bool
    collapse_trace_regroup_chain_handoff_ready: bool
    q_conservation_handoff_ready: bool
    operator_authority_handoff_ready: bool
    payload_ref_only_handoff_ready: bool
    kernel_state_not_copied_handoff_ready: bool
    observation_not_mutated_handoff_ready: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    kernel_verified_wir_handoff_1_7_ready: bool
    close_mode: str


def build_kernel_verified_wir_handoff_sample():
    results = generate_observed_step_results()
    observations = tuple(observe_kernel_step_transition(result) for result in results)
    collapse_observation = next(item for item in observations if item.events.collapse_applied)
    projection = project_kernel_observation_to_wir(collapse_observation)
    verification = verify_kernel_observation_wir_projection(projection)
    envelope = build_kernel_verified_wir_handoff(projection, verification)
    return projection, verification, envelope


def generate_kernel_verified_wir_handoff_1_7_receipt() -> Dict[str, object]:
    source = generate_kernel_observation_wir_verifier_1_6_close_receipt()
    projection, verification, envelope = build_kernel_verified_wir_handoff_sample()
    boundary = envelope.boundary
    summary = envelope.summary

    source_ready = bool(source.get("kernel_observation_wir_verifier_1_6_close_ready"))
    fields = {
        "source_kernel_observation_wir_verifier_1_6_close_ready": source_ready,
        "kernel_verified_wir_handoff_ready": False,
        "projection_input_loaded": bool(projection.observation_ref),
        "verification_input_loaded": bool(verification.projection_ref),
        "handoff_envelope_created": bool(envelope.handoff_id),
        "handoff_summary_created": bool(summary.projection_ref),
        "handoff_boundary_created": bool(boundary),
        "verified_projection_ref_preserved": bool(envelope.verified_projection_ref_preserved),
        "verification_ready_preserved": bool(envelope.verification_ready_preserved),
        "object_relation_event_guard_counts_preserved": bool(envelope.object_relation_event_guard_counts_preserved),
        "collapse_trace_regroup_chain_handoff_ready": bool(summary.collapse_trace_regroup_chain_verified),
        "q_conservation_handoff_ready": bool(summary.q_conservation_verified),
        "operator_authority_handoff_ready": bool(summary.operator_authority_verified),
        "payload_ref_only_handoff_ready": bool(boundary.payload_ref_only),
        "kernel_state_not_copied_handoff_ready": bool(boundary.kernel_state_not_copied),
        "observation_not_mutated_handoff_ready": bool(boundary.observation_not_mutated),
        "runtime_not_started": bool(boundary.runtime_not_started),
        "memory_not_written": bool(boundary.memory_not_written),
        "output_not_created": bool(boundary.output_not_created),
        "corpus_not_loaded": bool(boundary.corpus_not_loaded),
        "vector_not_connected": bool(boundary.vector_not_connected),
        "frontend_not_started": bool(boundary.frontend_not_started),
    }
    ready = all(fields.values())
    fields["kernel_verified_wir_handoff_ready"] = ready
    fields["kernel_verified_wir_handoff_1_7_ready"] = ready

    return asdict(KernelVerifiedWirHandoff17Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        close_mode="kernel_verified_wir_handoff_only",
        **fields,
    ))


def main() -> None:
    receipt = generate_kernel_verified_wir_handoff_1_7_receipt()
    print("=== KERNEL VERIFIED WIR HANDOFF 1.7 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
