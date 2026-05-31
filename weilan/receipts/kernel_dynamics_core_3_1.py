"""Receipt for KERNEL-DYNAMICS-CORE-3.1."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.carrier import Carrier
from weilan.kernel.cycle import KernelCycleInput, run_kernel_cycle_contract
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.operators import (
    CollapseGate,
    CompetitionOperator,
    OligarchDetector,
    RegroupContractReader,
)

CURRENT_VERSION = "KERNEL-DYNAMICS-CORE-3.1"
SOURCE_VERSION = "KERNEL-DYNAMICS-CORE-3.0"


@dataclass(frozen=True)
class KernelDynamicsCore31Receipt:
    current_version: str
    source_version: str
    primary_operator_contract_ready: bool
    competition_operator_ready: bool
    advantage_readout_ready: bool
    q_advantage_slot_ready: bool
    structural_support_slot_ready: bool
    recurrence_support_slot_ready: bool
    field_match_slot_ready: bool
    pressure_penalty_slot_ready: bool
    void_penalty_slot_ready: bool
    conserved_q_transfer_ready: bool
    oligarch_detector_ready: bool
    dominance_readout_ready: bool
    persistence_readout_ready: bool
    suppression_readout_ready: bool
    diversity_loss_readout_ready: bool
    pressure_readout_ready: bool
    stagnation_readout_ready: bool
    collapse_gate_ready: bool
    competition_attractor_readout_ready: bool
    collapse_attractor_readout_ready: bool
    attractor_switch_ready: bool
    collapse_gate_decision_ready: bool
    regroup_contract_ready: bool
    old_identity_not_continued: bool
    trace_weakly_preserved: bool
    trace_not_direct_holder: bool
    regroup_required_after_collapse: bool
    next_competition_required: bool
    q_conserved: bool
    semantic_specific_logic_not_required: bool
    collapse_apply_not_executed: bool
    regroup_not_executed: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    semantic_dynamics_not_modified: bool
    wir_semantic_spine_not_rebuilt: bool
    dominant_carrier_key: str
    ranked_carrier_keys: tuple
    oligarch_score: float
    competition_attractor_strength: float
    collapse_attractor_strength: float
    collapse_ready: bool
    kernel_dynamics_core_3_1_ready: bool
    close_mode: str


def build_sample_carriers() -> Dict[str, Carrier]:
    return {
        "carrier:a": Carrier(
            carrier_key="carrier:a",
            carrier_type="kernel_operator_sample",
            q=0.46,
            signature=("difference", "a"),
            source_ref="kernel_dynamics_core_3_1:sample",
            relations=("competes_with:carrier:b", "supports:structure:a"),
            active=True,
        ),
        "carrier:b": Carrier(
            carrier_key="carrier:b",
            carrier_type="kernel_operator_sample",
            q=0.32,
            signature=("difference", "b"),
            source_ref="kernel_dynamics_core_3_1:sample",
            relations=("competes_with:carrier:a",),
            active=True,
        ),
        "carrier:c": Carrier(
            carrier_key="carrier:c",
            carrier_type="kernel_operator_sample",
            q=0.22,
            signature=("difference", "c"),
            source_ref="kernel_dynamics_core_3_1:sample",
            relations=("competes_with:carrier:a",),
            active=True,
        ),
    }


def generate_kernel_dynamics_core_3_1_receipt() -> Dict[str, object]:
    cycle_input = KernelCycleInput(
        cycle_id="kernel_dynamics_core_3_1:operator_contract",
        carriers=build_sample_carriers(),
        existence_budget=ExistenceBudget(total_q=1.0),
        collapse_threshold=0.85,
        effective_delta_threshold=0.05,
    )
    cycle_result = run_kernel_cycle_contract(cycle_input)
    field = cycle_result.cycle_state.competition_field
    holder = cycle_result.cycle_state.holder_state
    pressure = cycle_result.cycle_state.pressure_state

    competition_operator = CompetitionOperator()
    competition_readout = competition_operator.read_advantage(
        carriers=cycle_input.carriers,
        competition_field=field,
        pressure_states={pressure.carrier_key: pressure} if pressure else {},
        structural_supports={"carrier:a": 0.08},
        recurrence_supports={"carrier:a": 0.04, "carrier:b": 0.02},
        field_matches={"carrier:a": 0.03, "carrier:c": 0.01},
        void_penalties={},
    )

    oligarch_detector = OligarchDetector()
    oligarch_readout = oligarch_detector.read(
        competition_field=field,
        holder_state=holder,
        pressure_state=pressure,
        persistence_steps=2,
        stagnation_score=0.15,
    )
    oligarch_state = oligarch_detector.to_oligarch_state(oligarch_readout)

    collapse_gate = CollapseGate()
    attractor_readout = collapse_gate.read_attractor_strengths(oligarch_readout)
    collapse_decision = collapse_gate.read_decision(oligarch_readout, attractor_readout)

    regroup_reader = RegroupContractReader()
    regroup_contract = regroup_reader.read_contract(collapse_decision)

    advantage_readout_ready = bool(competition_readout.advantage_readouts)
    first_advantage = next(iter(competition_readout.advantage_readouts.values()))

    competition_operator_ready = all(
        (
            competition_readout.operator_id == "competition_operator",
            advantage_readout_ready,
            competition_readout.conserved_q_transfer_ready,
            competition_readout.q_conserved_required,
            competition_readout.difference_amplification_required,
            not competition_readout.semantic_specific_logic_required,
        )
    )
    oligarch_detector_ready = all(
        (
            oligarch_readout.detector_id == "oligarch_detector",
            bool(oligarch_readout.holder_key),
            oligarch_state.holder_key == oligarch_readout.holder_key,
            oligarch_readout.detector_mode == "multi_factor_oligarch_readout",
        )
    )
    collapse_gate_ready = all(
        (
            attractor_readout.attractor_mode == "competition_vs_collapse",
            collapse_decision.decision_mode == "collapse_attractor_switch",
            collapse_decision.holder_key == oligarch_readout.holder_key,
        )
    )
    regroup_contract_ready = all(
        (
            regroup_contract.old_identity_not_continued,
            regroup_contract.trace_weakly_preserved,
            regroup_contract.trace_not_direct_holder,
            regroup_contract.regroup_required_after_collapse,
            regroup_contract.next_competition_required,
            regroup_contract.old_holder_reuse_blocked,
        )
    )

    primary_operator_contract_ready = all(
        (
            competition_operator_ready,
            oligarch_detector_ready,
            collapse_gate_ready,
            regroup_contract_ready,
            cycle_result.q_conserved,
            cycle_result.semantic_specific_logic_not_required,
        )
    )

    receipt = KernelDynamicsCore31Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        primary_operator_contract_ready=primary_operator_contract_ready,
        competition_operator_ready=competition_operator_ready,
        advantage_readout_ready=advantage_readout_ready,
        q_advantage_slot_ready=hasattr(first_advantage, "q_advantage"),
        structural_support_slot_ready=hasattr(first_advantage, "structural_support"),
        recurrence_support_slot_ready=hasattr(first_advantage, "recurrence_support"),
        field_match_slot_ready=hasattr(first_advantage, "field_match"),
        pressure_penalty_slot_ready=hasattr(first_advantage, "pressure_penalty"),
        void_penalty_slot_ready=hasattr(first_advantage, "void_penalty"),
        conserved_q_transfer_ready=competition_readout.conserved_q_transfer_ready,
        oligarch_detector_ready=oligarch_detector_ready,
        dominance_readout_ready=oligarch_readout.dominance_score >= 0.0,
        persistence_readout_ready=oligarch_readout.persistence_score >= 0.0,
        suppression_readout_ready=oligarch_readout.suppression_score >= 0.0,
        diversity_loss_readout_ready=oligarch_readout.diversity_loss_score >= 0.0,
        pressure_readout_ready=oligarch_readout.pressure_score >= 0.0,
        stagnation_readout_ready=oligarch_readout.stagnation_score >= 0.0,
        collapse_gate_ready=collapse_gate_ready,
        competition_attractor_readout_ready=attractor_readout.competition_attractor_strength >= 0.0,
        collapse_attractor_readout_ready=attractor_readout.collapse_attractor_strength >= 0.0,
        attractor_switch_ready=attractor_readout.attractor_mode == "competition_vs_collapse",
        collapse_gate_decision_ready=collapse_decision.decision_mode == "collapse_attractor_switch",
        regroup_contract_ready=regroup_contract_ready,
        old_identity_not_continued=regroup_contract.old_identity_not_continued,
        trace_weakly_preserved=regroup_contract.trace_weakly_preserved,
        trace_not_direct_holder=regroup_contract.trace_not_direct_holder,
        regroup_required_after_collapse=regroup_contract.regroup_required_after_collapse,
        next_competition_required=regroup_contract.next_competition_required,
        q_conserved=cycle_result.q_conserved,
        semantic_specific_logic_not_required=cycle_result.semantic_specific_logic_not_required,
        collapse_apply_not_executed=True,
        regroup_not_executed=True,
        runtime_not_started=cycle_result.runtime_not_started,
        memory_not_written=cycle_result.memory_not_written,
        output_not_created=cycle_result.output_not_created,
        corpus_not_loaded=cycle_result.corpus_not_loaded,
        vector_not_connected=cycle_result.vector_not_connected,
        frontend_not_started=cycle_result.frontend_not_started,
        semantic_dynamics_not_modified=True,
        wir_semantic_spine_not_rebuilt=True,
        dominant_carrier_key=field.dominant_carrier_key,
        ranked_carrier_keys=competition_readout.ranked_carrier_keys,
        oligarch_score=oligarch_readout.oligarch_score,
        competition_attractor_strength=attractor_readout.competition_attractor_strength,
        collapse_attractor_strength=attractor_readout.collapse_attractor_strength,
        collapse_ready=collapse_decision.collapse_ready,
        kernel_dynamics_core_3_1_ready=primary_operator_contract_ready
        and cycle_result.runtime_not_started
        and cycle_result.memory_not_written
        and cycle_result.output_not_created
        and cycle_result.corpus_not_loaded
        and cycle_result.vector_not_connected
        and cycle_result.frontend_not_started,
        close_mode="primary_operator_contract_only",
    )
    return asdict(receipt)


def main() -> None:
    receipt = generate_kernel_dynamics_core_3_1_receipt()
    print("=== KERNEL DYNAMICS CORE 3.1 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
