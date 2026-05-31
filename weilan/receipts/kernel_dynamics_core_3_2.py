"""Receipt for KERNEL-DYNAMICS-CORE-3.2."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.carrier import Carrier
from weilan.kernel.dry_run import (
    KernelCompetitionDryRunConfig,
    run_kernel_competition_pressure_dry_run,
)
from weilan.kernel.existence import ExistenceBudget

CURRENT_VERSION = "KERNEL-DYNAMICS-CORE-3.2"
SOURCE_VERSION = "KERNEL-DYNAMICS-CORE-3.1"


@dataclass(frozen=True)
class KernelDynamicsCore32Receipt:
    current_version: str
    source_version: str
    competition_pressure_dry_run_ready: bool
    dry_run_step_count: int
    q_conserved_all_steps: bool
    advantage_based_transfer_used: bool
    dominance_changed_across_steps: bool
    holder_persistence_observed: bool
    pressure_accumulation_observed: bool
    pressure_feedback_into_advantage_observed: bool
    oligarch_detector_used_all_steps: bool
    collapse_gate_readable_all_steps: bool
    competition_attractor_readout_ready: bool
    collapse_attractor_readout_ready: bool
    collapse_apply_not_executed: bool
    regroup_not_executed: bool
    semantic_specific_logic_not_required: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    semantic_dynamics_not_modified: bool
    wir_semantic_spine_not_rebuilt: bool
    first_holder_key: str
    final_holder_key: str
    first_dominance_score: float
    final_dominance_score: float
    first_pressure_score: float
    final_pressure_score: float
    first_competition_attractor_strength: float
    final_competition_attractor_strength: float
    first_collapse_attractor_strength: float
    final_collapse_attractor_strength: float
    collapse_ready_observed: bool
    final_q_distribution: Dict[str, float]
    kernel_dynamics_core_3_2_ready: bool
    close_mode: str


def build_sample_carriers() -> Dict[str, Carrier]:
    return {
        "carrier:a": Carrier(
            carrier_key="carrier:a",
            carrier_type="kernel_dry_run_sample",
            q=0.42,
            signature=("difference", "a"),
            source_ref="kernel_dynamics_core_3_2:sample",
            relations=("competes_with:carrier:b", "supports:structure:a"),
            active=True,
        ),
        "carrier:b": Carrier(
            carrier_key="carrier:b",
            carrier_type="kernel_dry_run_sample",
            q=0.33,
            signature=("difference", "b"),
            source_ref="kernel_dynamics_core_3_2:sample",
            relations=("competes_with:carrier:a", "supports:recurrence:b"),
            active=True,
        ),
        "carrier:c": Carrier(
            carrier_key="carrier:c",
            carrier_type="kernel_dry_run_sample",
            q=0.25,
            signature=("difference", "c"),
            source_ref="kernel_dynamics_core_3_2:sample",
            relations=("competes_with:carrier:a", "matches:field:c"),
            active=True,
        ),
    }


def generate_kernel_dynamics_core_3_2_receipt() -> Dict[str, object]:
    config = KernelCompetitionDryRunConfig(
        run_id="kernel_dynamics_core_3_2:competition_pressure_dry_run",
        step_count=10,
        max_transfer_rate=0.035,
        pressure_growth_rate=0.18,
        fatigue_growth_rate=0.05,
        pressure_decay=0.01,
        stagnation_growth_rate=0.04,
        existence_budget=ExistenceBudget(total_q=1.0),
        structural_supports={"carrier:a": 0.08},
        recurrence_supports={"carrier:a": 0.04, "carrier:b": 0.02},
        field_matches={"carrier:c": 0.02},
        void_penalties={},
    )
    dry_run_result = run_kernel_competition_pressure_dry_run(
        carriers=build_sample_carriers(),
        config=config,
    )
    first_step = dry_run_result.steps[0]
    final_step = dry_run_result.steps[-1]

    competition_pressure_dry_run_ready = all(
        (
            dry_run_result.q_conserved_all_steps,
            dry_run_result.advantage_based_transfer_used,
            dry_run_result.dominance_changed_across_steps,
            dry_run_result.holder_persistence_observed,
            dry_run_result.pressure_accumulation_observed,
            dry_run_result.pressure_feedback_into_advantage_observed,
            dry_run_result.oligarch_detector_used_all_steps,
            dry_run_result.collapse_gate_readable_all_steps,
            dry_run_result.competition_attractor_readout_ready,
            dry_run_result.collapse_attractor_readout_ready,
            dry_run_result.collapse_apply_not_executed,
            dry_run_result.regroup_not_executed,
            dry_run_result.semantic_specific_logic_not_required,
            dry_run_result.runtime_not_started,
            dry_run_result.memory_not_written,
            dry_run_result.output_not_created,
            dry_run_result.corpus_not_loaded,
            dry_run_result.vector_not_connected,
            dry_run_result.frontend_not_started,
        )
    )

    receipt = KernelDynamicsCore32Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        competition_pressure_dry_run_ready=competition_pressure_dry_run_ready,
        dry_run_step_count=dry_run_result.dry_run_step_count,
        q_conserved_all_steps=dry_run_result.q_conserved_all_steps,
        advantage_based_transfer_used=dry_run_result.advantage_based_transfer_used,
        dominance_changed_across_steps=dry_run_result.dominance_changed_across_steps,
        holder_persistence_observed=dry_run_result.holder_persistence_observed,
        pressure_accumulation_observed=dry_run_result.pressure_accumulation_observed,
        pressure_feedback_into_advantage_observed=dry_run_result.pressure_feedback_into_advantage_observed,
        oligarch_detector_used_all_steps=dry_run_result.oligarch_detector_used_all_steps,
        collapse_gate_readable_all_steps=dry_run_result.collapse_gate_readable_all_steps,
        competition_attractor_readout_ready=dry_run_result.competition_attractor_readout_ready,
        collapse_attractor_readout_ready=dry_run_result.collapse_attractor_readout_ready,
        collapse_apply_not_executed=dry_run_result.collapse_apply_not_executed,
        regroup_not_executed=dry_run_result.regroup_not_executed,
        semantic_specific_logic_not_required=dry_run_result.semantic_specific_logic_not_required,
        runtime_not_started=dry_run_result.runtime_not_started,
        memory_not_written=dry_run_result.memory_not_written,
        output_not_created=dry_run_result.output_not_created,
        corpus_not_loaded=dry_run_result.corpus_not_loaded,
        vector_not_connected=dry_run_result.vector_not_connected,
        frontend_not_started=dry_run_result.frontend_not_started,
        semantic_dynamics_not_modified=True,
        wir_semantic_spine_not_rebuilt=True,
        first_holder_key=first_step.holder_state.holder_key,
        final_holder_key=final_step.holder_state.holder_key,
        first_dominance_score=first_step.competition_field.dominance_score,
        final_dominance_score=final_step.competition_field.dominance_score,
        first_pressure_score=first_step.pressure_state.pressure_score,
        final_pressure_score=final_step.pressure_state.pressure_score,
        first_competition_attractor_strength=first_step.attractor_readout.competition_attractor_strength,
        final_competition_attractor_strength=final_step.attractor_readout.competition_attractor_strength,
        first_collapse_attractor_strength=first_step.attractor_readout.collapse_attractor_strength,
        final_collapse_attractor_strength=final_step.attractor_readout.collapse_attractor_strength,
        collapse_ready_observed=any(
            step.collapse_gate_decision.collapse_ready for step in dry_run_result.steps
        ),
        final_q_distribution=dry_run_result.final_q_distribution,
        kernel_dynamics_core_3_2_ready=competition_pressure_dry_run_ready,
        close_mode="competition_oligarch_pressure_dry_run_only",
    )
    return asdict(receipt)


def main() -> None:
    receipt = generate_kernel_dynamics_core_3_2_receipt()
    print("=== KERNEL DYNAMICS CORE 3.2 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
