"""Receipt for KERNEL-OBSERVATION-WIR-PROJECTION-1.5.close."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_observation_wir_projection_1_5 import generate_kernel_observation_wir_projection_1_5_receipt
from weilan.receipts.kernel_transition_observation_1_4_close import generate_kernel_transition_observation_1_4_close_receipt

CURRENT_VERSION = "KERNEL-OBSERVATION-WIR-PROJECTION-1.5.close"
SOURCE_VERSION = "KERNEL-OBSERVATION-WIR-PROJECTION-1.5"


@dataclass(frozen=True)
class KernelObservationWirProjection15CloseReceipt:
    current_version: str
    source_version: str
    source_kernel_observation_wir_projection_1_5_ready: bool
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
    kernel_observation_wir_projection_1_5_close_ready: bool
    close_mode: str


def generate_kernel_observation_wir_projection_1_5_close_receipt() -> Dict[str, object]:
    source_projection = generate_kernel_observation_wir_projection_1_5_receipt()
    source_transition = generate_kernel_transition_observation_1_4_close_receipt()

    source_projection_ready = bool(source_projection.get("kernel_observation_wir_projection_1_5_ready"))
    source_transition_ready = bool(source_transition.get("kernel_transition_observation_1_4_close_ready"))
    kernel_observation_wir_projection_ready = bool(source_projection.get("kernel_observation_wir_projection_ready"))
    wir_object_projection_created = bool(source_projection.get("wir_object_projection_created"))
    wir_relation_projection_created = bool(source_projection.get("wir_relation_projection_created"))
    wir_event_projection_created = bool(source_projection.get("wir_event_projection_created"))
    wir_guard_projection_created = bool(source_projection.get("wir_guard_projection_created"))
    step_observation_projected = bool(source_projection.get("step_observation_projected"))
    collapse_regroup_projected = bool(source_projection.get("collapse_regroup_projected"))
    q_conservation_projected = bool(source_projection.get("q_conservation_projected"))
    operator_authority_projected = bool(source_projection.get("operator_authority_projected"))
    payload_ref_only = bool(source_projection.get("payload_ref_only"))
    observation_not_mutated = bool(source_projection.get("observation_not_mutated"))
    kernel_state_not_copied = bool(source_projection.get("kernel_state_not_copied"))
    runtime_not_started = bool(source_projection.get("runtime_not_started"))
    memory_not_written = bool(source_projection.get("memory_not_written"))
    output_not_created = bool(source_projection.get("output_not_created"))
    corpus_not_loaded = bool(source_projection.get("corpus_not_loaded"))
    vector_not_connected = bool(source_projection.get("vector_not_connected"))
    frontend_not_started = bool(source_projection.get("frontend_not_started"))

    kernel_observation_wir_projection_1_5_close_ready = all((
        source_projection_ready,
        source_transition_ready,
        kernel_observation_wir_projection_ready,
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

    return asdict(KernelObservationWirProjection15CloseReceipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_observation_wir_projection_1_5_ready=source_projection_ready,
        source_kernel_transition_observation_1_4_close_ready=source_transition_ready,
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
        kernel_observation_wir_projection_1_5_close_ready=kernel_observation_wir_projection_1_5_close_ready,
        close_mode="kernel_observation_wir_projection_1_5_close_only",
    ))


def main() -> None:
    receipt = generate_kernel_observation_wir_projection_1_5_close_receipt()
    print("=== KERNEL OBSERVATION WIR PROJECTION 1.5 CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
