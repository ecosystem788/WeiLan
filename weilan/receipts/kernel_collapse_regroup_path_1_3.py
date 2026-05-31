"""Receipt for KERNEL-COLLAPSE-REGROUP-PATH-1.3."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse_regroup_path import (
    KernelCollapseRegroupPathConfig,
    apply_kernel_collapse_regroup_path,
)
from weilan.kernel.cycle import (
    build_kernel_competition_field,
    read_kernel_holder_state,
    read_kernel_operator_authority,
)
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.state import KernelState, KernelStepConfig, KernelStepInput
from weilan.kernel.step import run_kernel_step
from weilan.kernel.cycle import KernelCycleInput
from weilan.receipts.kernel_state_machine_1_2_close import generate_kernel_state_machine_1_2_close_receipt

CURRENT_VERSION = "KERNEL-COLLAPSE-REGROUP-PATH-1.3"
SOURCE_VERSION = "KERNEL-STATE-MACHINE-1.2.close"


@dataclass(frozen=True)
class KernelCollapseRegroupPath13Receipt:
    current_version: str
    source_version: str
    source_kernel_state_machine_1_2_close_ready: bool
    collapse_regroup_path_ready: bool
    collapse_gate_ready_required: bool
    forced_probe_collapse_not_used: bool
    collapse_event_created: bool
    trace_state_created: bool
    regroup_event_created: bool
    old_holder_identity_not_continued: bool
    trace_not_direct_holder: bool
    regroup_candidates_created: bool
    next_competition_opened: bool
    q_conserved: bool
    void_boundary_valid: bool
    run_kernel_step_uses_collapse_regroup_path: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    kernel_collapse_regroup_path_1_3_ready: bool
    close_mode: str


def build_path_sample_carriers() -> Dict[str, Carrier]:
    return {
        "carrier:a": Carrier(
            carrier_key="carrier:a",
            carrier_type="kernel_path_sample",
            q=0.72,
            signature=("difference", "a"),
            source_ref="kernel_collapse_regroup_path_1_3",
            relations=("competes_with:carrier:b",),
            active=True,
        ),
        "carrier:b": Carrier(
            carrier_key="carrier:b",
            carrier_type="kernel_path_sample",
            q=0.18,
            signature=("difference", "b"),
            source_ref="kernel_collapse_regroup_path_1_3",
            relations=("competes_with:carrier:a",),
            active=True,
        ),
        "carrier:c": Carrier(
            carrier_key="carrier:c",
            carrier_type="kernel_path_sample",
            q=0.10,
            signature=("difference", "c"),
            source_ref="kernel_collapse_regroup_path_1_3",
            relations=("competes_with:carrier:a",),
            active=True,
        ),
    }


def generate_direct_path_result():
    carriers = build_path_sample_carriers()
    cycle_input = KernelCycleInput(
        cycle_id="kernel_collapse_regroup_path_1_3:direct",
        carriers=carriers,
        existence_budget=ExistenceBudget(total_q=1.0),
    )
    competition_field = build_kernel_competition_field(cycle_input)
    holder = read_kernel_holder_state(competition_field)
    authority = read_kernel_operator_authority(
        carriers=carriers,
        competition_field=competition_field,
        holder_state=holder,
        pressure_state=None,
        field_matches={"carrier:a": 0.8},
        persistence_steps=5,
        stagnation_score=1.0,
    )
    path_result = apply_kernel_collapse_regroup_path(
        step_index=1,
        carriers=carriers,
        holder_state=holder,
        collapse_gate_decision=authority.collapse_gate_decision,
        regroup_contract=authority.regroup_contract,
        config=KernelCollapseRegroupPathConfig(
            collapse_release_ratio=1.0,
            regroup_candidate_count=3,
            min_active_q=1e-9,
        ),
    )
    return path_result


def generate_step_path_result():
    state = KernelState(
        state_id="kernel_collapse_regroup_path_1_3:step_state",
        carriers=build_path_sample_carriers(),
        total_q=1.0,
    )
    config = KernelStepConfig(
        max_transfer_rate=0.08,
        pressure_growth_rate=0.35,
        fatigue_growth_rate=0.25,
        pressure_decay_rate=0.02,
        fatigue_decay_rate=0.01,
        regroup_candidate_count=3,
        allow_collapse_apply=True,
    )
    result = None
    for _ in range(8):
        result = run_kernel_step(
            KernelStepInput(
                state=state,
                config=config,
                field_matches={"carrier:a": 0.8},
            )
        )
        state = result.post_state
        if result.collapse_event is not None:
            break
    return result


def generate_kernel_collapse_regroup_path_1_3_receipt() -> Dict[str, object]:
    source = generate_kernel_state_machine_1_2_close_receipt()
    direct = generate_direct_path_result()
    step_result = generate_step_path_result()

    source_ready = bool(source.get("kernel_state_machine_1_2_close_ready"))
    collapse_result = direct.collapse_result
    regroup_result = direct.regroup_result
    collapse_event = collapse_result.collapse_event
    trace_state = collapse_result.trace_state
    regroup_event = regroup_result.regroup_event

    collapse_regroup_path_ready = bool(direct.collapse_regroup_path_used)
    collapse_gate_ready_required = bool(collapse_result.collapse_gate_ready_required)
    forced_probe_not_used = bool(collapse_result.forced_probe_collapse_not_used)
    collapse_event_created = bool(collapse_event and collapse_event.trace_emitted)
    trace_state_created = bool(trace_state and trace_state.weak_seed_allowed)
    regroup_event_created = bool(regroup_event and regroup_event.next_cycle_ready)
    old_identity_not_continued = bool(collapse_result.old_holder_identity_not_continued)
    trace_not_direct_holder = bool(collapse_result.trace_not_direct_holder and regroup_result.trace_not_direct_holder)
    regroup_candidates_created = bool(regroup_result.regroup_candidates_created)
    next_competition_opened = bool(regroup_event.next_competition_required)
    q_conserved = bool(direct.q_conserved)
    void_boundary_valid = bool(direct.void_boundary_valid)
    step_uses_path = bool(
        step_result
        and step_result.collapse_event is not None
        and step_result.transition_event.transition_mode == "hardened_collapse_regroup_path"
    )

    runtime_not_started = bool(step_result.runtime_not_started)
    memory_not_written = bool(step_result.memory_not_written)
    output_not_created = bool(step_result.output_not_created)
    corpus_not_loaded = bool(step_result.corpus_not_loaded)
    vector_not_connected = bool(step_result.vector_not_connected)
    frontend_not_started = bool(step_result.frontend_not_started)

    ready = all((
        source_ready,
        collapse_regroup_path_ready,
        collapse_gate_ready_required,
        forced_probe_not_used,
        collapse_event_created,
        trace_state_created,
        regroup_event_created,
        old_identity_not_continued,
        trace_not_direct_holder,
        regroup_candidates_created,
        next_competition_opened,
        q_conserved,
        void_boundary_valid,
        step_uses_path,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(KernelCollapseRegroupPath13Receipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_state_machine_1_2_close_ready=source_ready,
        collapse_regroup_path_ready=collapse_regroup_path_ready,
        collapse_gate_ready_required=collapse_gate_ready_required,
        forced_probe_collapse_not_used=forced_probe_not_used,
        collapse_event_created=collapse_event_created,
        trace_state_created=trace_state_created,
        regroup_event_created=regroup_event_created,
        old_holder_identity_not_continued=old_identity_not_continued,
        trace_not_direct_holder=trace_not_direct_holder,
        regroup_candidates_created=regroup_candidates_created,
        next_competition_opened=next_competition_opened,
        q_conserved=q_conserved,
        void_boundary_valid=void_boundary_valid,
        run_kernel_step_uses_collapse_regroup_path=step_uses_path,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        kernel_collapse_regroup_path_1_3_ready=ready,
        close_mode="kernel_collapse_regroup_path_hardened",
    ))


def main() -> None:
    receipt = generate_kernel_collapse_regroup_path_1_3_receipt()
    print("=== KERNEL COLLAPSE REGROUP PATH 1.3 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
