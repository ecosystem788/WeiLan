"""Receipt for KERNEL-DYNAMICS-CORE-3.3."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.carrier import Carrier
from weilan.kernel.dry_run import KernelCompetitionDryRunConfig
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.regroup_run import (
    KernelCollapseRegroupConfig,
    run_kernel_collapse_regroup_dry_run,
)

CURRENT_VERSION = "KERNEL-DYNAMICS-CORE-3.3"
SOURCE_VERSION = "KERNEL-DYNAMICS-CORE-3.2"


@dataclass(frozen=True)
class KernelDynamicsCore33Receipt:
    current_version: str
    source_version: str
    collapse_regroup_dry_run_ready: bool
    source_competition_pressure_dry_run_ready: bool
    collapse_ready_observed: bool
    collapse_event_created: bool
    collapse_is_discrete_jump: bool
    old_active_holder_identity_not_continued: bool
    semantic_lineage_ref_preserved: bool
    trace_emitted: bool
    trace_weakly_preserved: bool
    trace_not_direct_holder: bool
    regroup_event_created: bool
    released_q_preserved: bool
    total_q_preserved_through_collapse: bool
    total_q_preserved_through_regroup: bool
    q_conserved_after_regroup: bool
    dominance_reduced_after_collapse: bool
    entropy_increased_after_regroup: bool
    new_carrier_field_created: bool
    old_holder_not_direct_new_holder: bool
    next_competition_ready: bool
    collapse_apply_executed_in_dry_run: bool
    regroup_executed_in_dry_run: bool
    semantic_specific_logic_not_required: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    semantic_dynamics_not_modified: bool
    wir_semantic_spine_not_rebuilt: bool
    collapsed_holder_key: str
    next_holder_key: str
    source_dominance_score: float
    regroup_dominance_score: float
    source_entropy_score: float
    regroup_entropy_score: float
    released_trace_key: str
    regroup_candidate_count: int
    regroup_carrier_count: int
    kernel_dynamics_core_3_3_ready: bool
    close_mode: str


def build_sample_carriers() -> Dict[str, Carrier]:
    return {
        "carrier:a": Carrier(
            carrier_key="carrier:a",
            carrier_type="kernel_collapse_regroup_sample",
            q=0.42,
            signature=("difference", "a"),
            source_ref="kernel_dynamics_core_3_3:sample",
            relations=("competes_with:carrier:b", "supports:structure:a"),
            active=True,
        ),
        "carrier:b": Carrier(
            carrier_key="carrier:b",
            carrier_type="kernel_collapse_regroup_sample",
            q=0.33,
            signature=("difference", "b"),
            source_ref="kernel_dynamics_core_3_3:sample",
            relations=("competes_with:carrier:a", "supports:recurrence:b"),
            active=True,
        ),
        "carrier:c": Carrier(
            carrier_key="carrier:c",
            carrier_type="kernel_collapse_regroup_sample",
            q=0.25,
            signature=("difference", "c"),
            source_ref="kernel_dynamics_core_3_3:sample",
            relations=("competes_with:carrier:a", "matches:field:c"),
            active=True,
        ),
    }


def generate_kernel_dynamics_core_3_3_receipt() -> Dict[str, object]:
    existence_budget = ExistenceBudget(total_q=1.0)
    competition_config = KernelCompetitionDryRunConfig(
        run_id="kernel_dynamics_core_3_3:source_competition_pressure",
        step_count=10,
        max_transfer_rate=0.035,
        pressure_growth_rate=0.18,
        fatigue_growth_rate=0.05,
        pressure_decay=0.01,
        stagnation_growth_rate=0.04,
        existence_budget=existence_budget,
        structural_supports={"carrier:a": 0.08},
        recurrence_supports={"carrier:a": 0.04, "carrier:b": 0.02},
        field_matches={"carrier:c": 0.02},
        void_penalties={},
    )
    regroup_config = KernelCollapseRegroupConfig(
        run_id="kernel_dynamics_core_3_3:collapse_regroup",
        regroup_candidate_count=4,
        existence_budget=existence_budget,
    )
    result = run_kernel_collapse_regroup_dry_run(
        carriers=build_sample_carriers(),
        competition_config=competition_config,
        regroup_config=regroup_config,
    )

    next_holder_key = result.next_holder_state.holder_key if result.next_holder_state else ""
    collapse_regroup_dry_run_ready = all(
        (
            result.source_competition_pressure_dry_run_ready,
            result.collapse_ready_observed,
            result.collapse_event_created,
            result.collapse_is_discrete_jump,
            result.old_active_holder_identity_not_continued,
            result.semantic_lineage_ref_preserved,
            result.trace_emitted,
            result.trace_weakly_preserved,
            result.trace_not_direct_holder,
            result.regroup_event_created,
            result.released_q_preserved,
            result.total_q_preserved_through_collapse,
            result.total_q_preserved_through_regroup,
            result.q_conserved_after_regroup,
            result.dominance_reduced_after_collapse,
            result.entropy_increased_after_regroup,
            result.new_carrier_field_created,
            result.old_holder_not_direct_new_holder,
            result.next_competition_ready,
            result.collapse_apply_executed_in_dry_run,
            result.regroup_executed_in_dry_run,
            result.semantic_specific_logic_not_required,
            result.runtime_not_started,
            result.memory_not_written,
            result.output_not_created,
            result.corpus_not_loaded,
            result.vector_not_connected,
            result.frontend_not_started,
        )
    )

    receipt = KernelDynamicsCore33Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        collapse_regroup_dry_run_ready=collapse_regroup_dry_run_ready,
        source_competition_pressure_dry_run_ready=result.source_competition_pressure_dry_run_ready,
        collapse_ready_observed=result.collapse_ready_observed,
        collapse_event_created=result.collapse_event_created,
        collapse_is_discrete_jump=result.collapse_is_discrete_jump,
        old_active_holder_identity_not_continued=result.old_active_holder_identity_not_continued,
        semantic_lineage_ref_preserved=result.semantic_lineage_ref_preserved,
        trace_emitted=result.trace_emitted,
        trace_weakly_preserved=result.trace_weakly_preserved,
        trace_not_direct_holder=result.trace_not_direct_holder,
        regroup_event_created=result.regroup_event_created,
        released_q_preserved=result.released_q_preserved,
        total_q_preserved_through_collapse=result.total_q_preserved_through_collapse,
        total_q_preserved_through_regroup=result.total_q_preserved_through_regroup,
        q_conserved_after_regroup=result.q_conserved_after_regroup,
        dominance_reduced_after_collapse=result.dominance_reduced_after_collapse,
        entropy_increased_after_regroup=result.entropy_increased_after_regroup,
        new_carrier_field_created=result.new_carrier_field_created,
        old_holder_not_direct_new_holder=result.old_holder_not_direct_new_holder,
        next_competition_ready=result.next_competition_ready,
        collapse_apply_executed_in_dry_run=result.collapse_apply_executed_in_dry_run,
        regroup_executed_in_dry_run=result.regroup_executed_in_dry_run,
        semantic_specific_logic_not_required=result.semantic_specific_logic_not_required,
        runtime_not_started=result.runtime_not_started,
        memory_not_written=result.memory_not_written,
        output_not_created=result.output_not_created,
        corpus_not_loaded=result.corpus_not_loaded,
        vector_not_connected=result.vector_not_connected,
        frontend_not_started=result.frontend_not_started,
        semantic_dynamics_not_modified=True,
        wir_semantic_spine_not_rebuilt=True,
        collapsed_holder_key=result.collapse_event.collapsed_carrier_key,
        next_holder_key=next_holder_key,
        source_dominance_score=result.source_collapse_step.competition_field.dominance_score,
        regroup_dominance_score=result.regroup_competition_field.dominance_score,
        source_entropy_score=result.source_collapse_step.competition_field.entropy_score,
        regroup_entropy_score=result.regroup_competition_field.entropy_score,
        released_trace_key=result.trace_state.trace_key,
        regroup_candidate_count=len(result.regroup_event.regroup_candidate_keys),
        regroup_carrier_count=result.regroup_competition_field.carrier_count,
        kernel_dynamics_core_3_3_ready=collapse_regroup_dry_run_ready,
        close_mode="collapse_trace_regroup_next_competition_dry_run_only",
    )
    return asdict(receipt)


def main() -> None:
    receipt = generate_kernel_dynamics_core_3_3_receipt()
    print("=== KERNEL DYNAMICS CORE 3.3 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
