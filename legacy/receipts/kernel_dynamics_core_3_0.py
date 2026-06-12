"""Receipt for KERNEL-DYNAMICS-CORE-3.0."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.carrier import Carrier
from weilan.kernel.cycle import KernelCycleInput, run_kernel_cycle_contract
from weilan.kernel.existence import ExistenceBudget

CURRENT_VERSION = "KERNEL-DYNAMICS-CORE-3.0"
SOURCE_VERSION = "WIR-SEMANTIC-SPINE-2.close"


@dataclass(frozen=True)
class KernelDynamicsCore30Receipt:
    current_version: str
    source_version: str
    kernel_cycle_contract_ready: bool
    carrier_input_supported: bool
    existence_budget_normalized: bool
    q_conserved: bool
    void_boundary_valid: bool
    competition_field_built: bool
    holder_state_readable: bool
    collapse_gate_readable: bool
    next_cycle_decision_ready: bool
    semantic_specific_logic_not_required: bool
    competition_field_carrier_count: int
    competition_field_dominant_carrier_key: str
    competition_field_dominance_score: float
    competition_field_entropy_score: float
    competition_field_effective_delta_score: float
    holder_key: str
    collapse_ready: bool
    kernel_cycle_action: str
    continue_required: bool
    yield_allowed: bool
    wait_for_difference: bool
    regroup_required: bool
    next_competition_required: bool
    ready_for_memory_gate: bool
    ready_for_output_gate: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    semantic_dynamics_not_modified: bool
    wir_semantic_spine_not_rebuilt: bool
    kernel_dynamics_core_3_0_ready: bool
    close_mode: str


def build_sample_carriers() -> Dict[str, Carrier]:
    """Build a small domain-neutral carrier field for receipt verification."""

    return {
        "carrier:a": Carrier(
            carrier_key="carrier:a",
            carrier_type="kernel_sample",
            q=0.50,
            signature=("difference", "a"),
            source_ref="kernel_dynamics_core_3_0:sample",
            relations=("competes_with:carrier:b",),
            active=True,
        ),
        "carrier:b": Carrier(
            carrier_key="carrier:b",
            carrier_type="kernel_sample",
            q=0.30,
            signature=("difference", "b"),
            source_ref="kernel_dynamics_core_3_0:sample",
            relations=("competes_with:carrier:a",),
            active=True,
        ),
        "carrier:c": Carrier(
            carrier_key="carrier:c",
            carrier_type="kernel_sample",
            q=0.20,
            signature=("difference", "c"),
            source_ref="kernel_dynamics_core_3_0:sample",
            relations=("competes_with:carrier:a",),
            active=True,
        ),
    }


def generate_kernel_dynamics_core_3_0_receipt() -> Dict[str, object]:
    cycle_input = KernelCycleInput(
        cycle_id="kernel_dynamics_core_3_0:sample_cycle",
        carriers=build_sample_carriers(),
        existence_budget=ExistenceBudget(total_q=1.0),
        collapse_threshold=0.85,
        effective_delta_threshold=0.05,
    )
    result = run_kernel_cycle_contract(cycle_input)
    field = result.cycle_state.competition_field
    holder = result.cycle_state.holder_state
    gate = result.cycle_state.collapse_gate_decision
    decision = result.cycle_decision

    kernel_cycle_contract_ready = all(
        (
            result.carrier_input_supported,
            result.existence_budget_normalized,
            result.q_conserved,
            result.cycle_state.void_boundary_valid,
            result.competition_field_built,
            result.holder_state_readable,
            result.collapse_gate_readable,
            result.next_cycle_decision_ready,
            result.semantic_specific_logic_not_required,
        )
    )

    receipt = KernelDynamicsCore30Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        kernel_cycle_contract_ready=kernel_cycle_contract_ready,
        carrier_input_supported=result.carrier_input_supported,
        existence_budget_normalized=result.existence_budget_normalized,
        q_conserved=result.q_conserved,
        void_boundary_valid=result.cycle_state.void_boundary_valid,
        competition_field_built=result.competition_field_built,
        holder_state_readable=result.holder_state_readable,
        collapse_gate_readable=result.collapse_gate_readable,
        next_cycle_decision_ready=result.next_cycle_decision_ready,
        semantic_specific_logic_not_required=result.semantic_specific_logic_not_required,
        competition_field_carrier_count=field.carrier_count,
        competition_field_dominant_carrier_key=field.dominant_carrier_key,
        competition_field_dominance_score=field.dominance_score,
        competition_field_entropy_score=field.entropy_score,
        competition_field_effective_delta_score=field.effective_delta_score,
        holder_key=holder.holder_key if holder else "",
        collapse_ready=gate.collapse_ready if gate else False,
        kernel_cycle_action=decision.action,
        continue_required=decision.continue_required,
        yield_allowed=decision.yield_allowed,
        wait_for_difference=decision.wait_for_difference,
        regroup_required=decision.regroup_required,
        next_competition_required=decision.next_competition_required,
        ready_for_memory_gate=decision.ready_for_memory_gate,
        ready_for_output_gate=decision.ready_for_output_gate,
        runtime_not_started=result.runtime_not_started,
        memory_not_written=result.memory_not_written,
        output_not_created=result.output_not_created,
        corpus_not_loaded=result.corpus_not_loaded,
        vector_not_connected=result.vector_not_connected,
        frontend_not_started=result.frontend_not_started,
        semantic_dynamics_not_modified=True,
        wir_semantic_spine_not_rebuilt=True,
        kernel_dynamics_core_3_0_ready=kernel_cycle_contract_ready
        and result.runtime_not_started
        and result.memory_not_written
        and result.output_not_created
        and result.corpus_not_loaded
        and result.vector_not_connected
        and result.frontend_not_started,
        close_mode="kernel_cycle_contract_extracted_only",
    )
    return asdict(receipt)


def main() -> None:
    receipt = generate_kernel_dynamics_core_3_0_receipt()
    print("=== KERNEL DYNAMICS CORE 3.0 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
