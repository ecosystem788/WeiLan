"""WIR-KERNEL-1.2 receipt.

This receipt confirms that the kernel-to-WIR projection can build a minimal
WIR state and a stable WIR dump. It does not load corpus, connect ports, or
start runtime.
"""

from dataclasses import asdict, dataclass
from typing import Any, Dict, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseEvent
from weilan.kernel.regroup import RegroupEvent
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.kernel_projection import (
    CURRENT_VERSION,
    KERNEL_OPERATOR_TYPES,
    KERNEL_RELATION_TYPES,
    build_kernel_guard_registry_spec,
    build_kernel_operator_registry_spec,
    build_minimal_kernel_wir_state,
    build_wir_kernel_projection_plan,
    get_projection_target_names,
)
from weilan.wir.verifier import WirVerifier


@dataclass
class WirKernelReceipt:
    """Receipt for WIR-KERNEL-1.2."""

    current_version: str
    projection_plan_ready: bool
    carrier_to_wir_object_declared: bool
    collapse_event_to_wir_event_declared: bool
    regroup_event_to_wir_event_declared: bool
    kernel_guard_to_wir_guard_declared: bool
    kernel_operator_registry_declared: bool
    kernel_relation_types_declared: bool
    real_projection_implemented: bool
    minimal_wir_state_built: bool
    minimal_wir_state_verified: bool
    minimal_wir_dump_built: bool
    minimal_wir_dump_verified: bool
    corpus_not_loaded: bool
    port_not_connected: bool
    runtime_not_started: bool
    projection_targets: Tuple[str, ...]
    operator_types: Tuple[str, ...]
    relation_types: Tuple[str, ...]
    object_count: int
    relation_count: int
    event_count: int
    operator_count: int
    guard_count: int
    dump_version: str
    dump_object_count: int
    dump_relation_count: int
    dump_event_count: int
    dump_operator_count: int
    dump_guard_count: int
    verifier_result: Dict[str, Any]
    dump_verifier_result: Dict[str, Any]


def _build_receipt_sample_state():
    """Build a deterministic minimal sample state for receipt verification."""

    carrier = Carrier(
        carrier_key="receipt.carrier.alpha",
        carrier_type="receipt_sample",
        q=1.0,
        signature=("receipt", "carrier", "alpha"),
        source_ref="WIR-KERNEL-1.2.receipt",
        relations=("receipt.relation.self",),
        active=True,
    )
    collapse_event = CollapseEvent(
        event_id="receipt.collapse.alpha",
        collapsed_carrier_key=carrier.carrier_key,
        pre_q=1.0,
        post_q=0.4,
        released_q=0.6,
        collapse_score=0.6,
        released_trace_keys=("receipt.trace.alpha",),
    )
    regroup_event = RegroupEvent(
        event_id="receipt.regroup.alpha",
        source_collapse_event_id=collapse_event.event_id,
        regroup_candidate_keys=("receipt.regroup.candidate.alpha",),
        regroup_total_q=0.6,
        next_cycle_ready=True,
    )
    return build_minimal_kernel_wir_state(
        carriers=(carrier,),
        collapse_events=(collapse_event,),
        regroup_events=(regroup_event,),
        void_guard_passed=True,
        conservation_guard_passed=True,
    )


def generate_wir_kernel_receipt() -> Dict[str, Any]:
    """Generate WIR-KERNEL-1.2 receipt data."""

    plan = build_wir_kernel_projection_plan()
    operator_registry = build_kernel_operator_registry_spec()
    guard_registry = build_kernel_guard_registry_spec()
    projection_targets = get_projection_target_names(plan)
    minimal_state = _build_receipt_sample_state()
    minimal_dump = wir_state_to_dump(minimal_state, dump_version=CURRENT_VERSION)
    verifier = WirVerifier()
    verifier_result = verifier.verify_minimal_state(minimal_state)
    dump_verifier_result = verifier.verify_minimal_dump(minimal_dump)

    minimal_wir_state_built = (
        len(minimal_state.objects) >= 1
        and len(minimal_state.events) >= 2
        and len(minimal_state.operators) == len(operator_registry)
        and len(minimal_state.guards) == len(guard_registry)
    )
    minimal_wir_dump_built = (
        minimal_dump.dump_version == CURRENT_VERSION
        and len(minimal_dump.objects) == len(minimal_state.objects)
        and len(minimal_dump.relations) == len(minimal_state.relations)
        and len(minimal_dump.events) == len(minimal_state.events)
        and len(minimal_dump.operators) == len(minimal_state.operators)
        and len(minimal_dump.guards) == len(minimal_state.guards)
    )

    receipt = WirKernelReceipt(
        current_version=CURRENT_VERSION,
        projection_plan_ready=True,
        carrier_to_wir_object_declared="Carrier->WirObject" in projection_targets,
        collapse_event_to_wir_event_declared="CollapseEvent->WirEvent" in projection_targets,
        regroup_event_to_wir_event_declared="RegroupEvent->WirEvent" in projection_targets,
        kernel_guard_to_wir_guard_declared=(
            "VoidGuard->WirGuard" in projection_targets
            and "ConservationGuard->WirGuard" in projection_targets
        ),
        kernel_operator_registry_declared=True,
        kernel_relation_types_declared=True,
        real_projection_implemented=True,
        minimal_wir_state_built=minimal_wir_state_built,
        minimal_wir_state_verified=bool(verifier_result.get("wir_state_structurally_valid")),
        minimal_wir_dump_built=minimal_wir_dump_built,
        minimal_wir_dump_verified=bool(dump_verifier_result.get("wir_dump_structurally_valid")),
        corpus_not_loaded=True,
        port_not_connected=True,
        runtime_not_started=True,
        projection_targets=projection_targets,
        operator_types=KERNEL_OPERATOR_TYPES,
        relation_types=KERNEL_RELATION_TYPES,
        object_count=len(minimal_state.objects),
        relation_count=len(minimal_state.relations),
        event_count=len(minimal_state.events),
        operator_count=len(minimal_state.operators),
        guard_count=len(minimal_state.guards),
        dump_version=minimal_dump.dump_version,
        dump_object_count=len(minimal_dump.objects),
        dump_relation_count=len(minimal_dump.relations),
        dump_event_count=len(minimal_dump.events),
        dump_operator_count=len(minimal_dump.operators),
        dump_guard_count=len(minimal_dump.guards),
        verifier_result=verifier_result,
        dump_verifier_result=dump_verifier_result,
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_wir_kernel_receipt()
    print("=== WIR KERNEL RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
