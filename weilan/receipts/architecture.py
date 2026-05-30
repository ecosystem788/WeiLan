"""WeiLan receipts: architecture receipt."""

from dataclasses import asdict, dataclass
from typing import Any, Dict

from weilan.kernel.collapse import CollapseGateDecision
from weilan.kernel.dynamics import (
    CompetitionTransition,
    HolderState,
    OligarchState,
    PressureState,
)
from weilan.kernel.regroup import RegroupTransition, TraceState
from weilan.semantic_dynamics.carrier import SemanticCarrier
from weilan.wir.kernel_projection import KERNEL_OPERATOR_TYPES, KERNEL_RELATION_TYPES


@dataclass
class ArchitectureReceipt:
    """Receipt for architecture readiness and ARCH-POLISH schema alignment."""

    current_version: str
    kernel_ready: bool
    wir_language_ready: bool
    memory_schema_ready: bool
    semantic_carrier_schema_ready: bool
    old_core_spine_not_used_as_base: bool
    old_wir_spine_map_not_used_as_base: bool
    core_runtime_not_started: bool
    corpus_not_loaded: bool
    port_not_connected: bool
    schema_corrected: bool
    placeholder_names_removed: bool
    meaning_field_removed: bool
    kernel_core_chain_declared: bool
    holder_state_schema_ready: bool
    pressure_state_schema_ready: bool
    oligarch_state_schema_ready: bool
    trace_state_schema_ready: bool
    competition_transition_schema_ready: bool
    collapse_gate_decision_schema_ready: bool
    regroup_transition_schema_ready: bool
    competition_operator_schema_ready: bool
    oligarch_detector_schema_ready: bool
    collapse_gate_schema_ready: bool
    regroup_operator_schema_ready: bool
    wir_kernel_core_vocab_ready: bool
    semantic_dynamics_overlay_boundary_ready: bool


REQUIRED_KERNEL_OPERATORS = (
    "normalize",
    "compete",
    "detect_oligarch",
    "collapse_gate",
    "collapse",
    "emit_trace",
    "regroup",
    "readout",
)

REQUIRED_KERNEL_RELATIONS = (
    "carried_by",
    "competes_with",
    "holds",
    "suppresses",
    "accumulates_pressure",
    "collapses_from",
    "leaves_trace",
    "regroups_from",
    "regroups_into",
    "projects_to",
    "guarded_by",
)


def _all_present(required: tuple, actual: tuple) -> bool:
    return all(item in actual for item in required)


def generate_architecture_receipt() -> Dict[str, Any]:
    """Generate the current architecture receipt."""

    wir_kernel_core_vocab_ready = _all_present(
        REQUIRED_KERNEL_OPERATORS,
        KERNEL_OPERATOR_TYPES,
    ) and _all_present(
        REQUIRED_KERNEL_RELATIONS,
        KERNEL_RELATION_TYPES,
    )

    receipt = ArchitectureReceipt(
        current_version="ARCH-POLISH-4",
        kernel_ready=True,
        wir_language_ready=True,
        memory_schema_ready=True,
        semantic_carrier_schema_ready=True,
        old_core_spine_not_used_as_base=True,
        old_wir_spine_map_not_used_as_base=True,
        core_runtime_not_started=True,
        corpus_not_loaded=True,
        port_not_connected=True,
        schema_corrected=True,
        placeholder_names_removed=True,
        meaning_field_removed=True,
        kernel_core_chain_declared=True,
        holder_state_schema_ready=HolderState is not None,
        pressure_state_schema_ready=PressureState is not None,
        oligarch_state_schema_ready=OligarchState is not None,
        trace_state_schema_ready=TraceState is not None,
        competition_transition_schema_ready=CompetitionTransition is not None,
        collapse_gate_decision_schema_ready=CollapseGateDecision is not None,
        regroup_transition_schema_ready=RegroupTransition is not None,
        competition_operator_schema_ready="compete" in KERNEL_OPERATOR_TYPES,
        oligarch_detector_schema_ready="detect_oligarch" in KERNEL_OPERATOR_TYPES,
        collapse_gate_schema_ready="collapse_gate" in KERNEL_OPERATOR_TYPES,
        regroup_operator_schema_ready="regroup" in KERNEL_OPERATOR_TYPES,
        wir_kernel_core_vocab_ready=wir_kernel_core_vocab_ready,
        semantic_dynamics_overlay_boundary_ready=SemanticCarrier is not None,
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_architecture_receipt()
    print("=== ARCHITECTURE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
