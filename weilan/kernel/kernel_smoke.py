"""WeiLan kernel: post-hardening smoke run.

This file is a thin kernel-only check. It does not start runtime, read corpus,
write memory, create output, connect vector, or touch semantic/frame modules.
It only verifies that the current kernel state-machine can execute:

1. conserved advantage-field competition;
2. collapse -> trace -> regroup with distribution readouts.
"""

from dataclasses import asdict, dataclass
import math
from typing import Dict, Iterable

from weilan.kernel.carrier import Carrier
from weilan.kernel.dynamics import HolderState, PressureState
from weilan.kernel.state import KernelState, KernelStepConfig, KernelStepInput, KernelStepResult
from weilan.kernel.step import run_kernel_step


@dataclass(frozen=True)
class KernelSmokeReceipt:
    """Compact receipt for the kernel-only smoke run."""

    kernel_import_ok: bool
    competition_smoke_ok: bool
    collapse_regroup_smoke_ok: bool
    q_conserved: bool
    transition_fields_present: bool
    regroup_distribution_fields_present: bool
    regroup_distribution_valid: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    nan_or_inf_found: bool


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _finite_values(values: Iterable[float]) -> bool:
    return all(math.isfinite(value) for value in values)


def _total_q(result: KernelStepResult) -> float:
    return sum(carrier.q for carrier in result.post_state.carriers.values() if carrier.active)


def _make_carriers(q_by_key: Dict[str, float]) -> Dict[str, Carrier]:
    return {
        key: Carrier(
            carrier_key=key,
            carrier_type="kernel_smoke_carrier",
            q=q,
            signature=("kernel_smoke", key),
            source_ref="kernel_smoke",
            relations=("kernel_smoke",),
            active=True,
        )
        for key, q in q_by_key.items()
    }


def _run_competition_smoke() -> KernelStepResult:
    state = KernelState(
        state_id="kernel_smoke:competition",
        carriers=_make_carriers(
            {
                "carrier:stable": 0.40,
                "carrier:mid": 0.30,
                "carrier:low": 0.30,
            }
        ),
    )
    result = run_kernel_step(
        KernelStepInput(
            state=state,
            config=KernelStepConfig(max_transfer_rate=0.05, allow_collapse_apply=True),
        )
    )

    transition = result.competition_transition
    readout = result.authority_readout.competition_readout
    _require(result.transition_event.action == "competition_step", "competition branch did not run")
    _require(transition is not None, "competition transition missing")
    _require(transition.q_conserved, "competition transition did not conserve q")
    _require(abs(_total_q(result) - 1.0) <= 1e-9, "competition post total q drifted")
    _require(
        transition.transfer_mode == "conserved_advantage_field_transfer",
        "competition transfer mode missing",
    )
    _require(
        transition.post_difference_score >= transition.pre_difference_score,
        "competition did not preserve or amplify difference",
    )
    _require(bool(readout.positive_advantage_keys), "positive advantage keys missing")
    _require(bool(readout.negative_advantage_keys), "negative advantage keys missing")
    _require(readout.advantage_spread > 0.0, "advantage spread missing")
    _require(result.guard_summary.q_conserved, "competition guard q conservation failed")
    _require(result.guard_summary.void_boundary_valid, "competition void guard failed")
    return result


def _run_collapse_regroup_smoke() -> KernelStepResult:
    holder_key = "carrier:oligarch"
    state = KernelState(
        state_id="kernel_smoke:collapse_regroup",
        carriers=_make_carriers(
            {
                holder_key: 0.90,
                "carrier:weak_a": 0.05,
                "carrier:weak_b": 0.05,
            }
        ),
        holder_state=HolderState(
            holder_key=holder_key,
            q=0.90,
            dominance_score=0.90,
            persistence_steps=5,
            suppresses_keys=("carrier:weak_a", "carrier:weak_b"),
            active=True,
        ),
        pressure_states={
            holder_key: PressureState(
                carrier_key=holder_key,
                pressure_score=1.0,
                fatigue_score=0.8,
                accumulated_steps=5,
                release_required=True,
            )
        },
    )
    result = run_kernel_step(
        KernelStepInput(
            state=state,
            config=KernelStepConfig(
                collapse_release_ratio=1.0,
                regroup_candidate_count=3,
                allow_collapse_apply=True,
            ),
        )
    )

    regroup_event = result.regroup_event
    collapse_event = result.collapse_event
    _require(result.transition_event.action == "collapse_regroup", "collapse/regroup branch did not run")
    _require(result.authority_readout.collapse_gate_decision.collapse_ready, "collapse gate not ready")
    _require(result.transition_event.collapse_applied, "collapse not applied")
    _require(result.transition_event.regroup_applied, "regroup not applied")
    _require(collapse_event is not None, "collapse event missing")
    _require(regroup_event is not None, "regroup event missing")
    _require(not collapse_event.old_identity_continues, "old holder identity continued")
    _require(bool(result.post_state.trace_states), "trace state missing")
    _require(regroup_event.trace_not_direct_holder, "trace became direct holder")
    _require(regroup_event.max_q_reduced, "regroup did not reduce max q")
    _require(regroup_event.effective_count_not_decreased, "regroup reduced effective count")
    _require(regroup_event.entropy_not_decreased, "regroup reduced entropy")
    _require(regroup_event.regroup_distribution_valid, "regroup distribution invalid")
    _require(abs(_total_q(result) - 1.0) <= 1e-9, "collapse/regroup post total q drifted")
    _require(result.guard_summary.q_conserved, "collapse/regroup guard q conservation failed")
    _require(result.guard_summary.old_holder_identity_not_continued, "old holder guard failed")
    _require(result.guard_summary.trace_not_direct_holder, "trace guard failed")
    return result


def run_kernel_smoke() -> KernelSmokeReceipt:
    """Run the kernel-only smoke check and return a compact receipt."""

    competition_result = _run_competition_smoke()
    collapse_result = _run_collapse_regroup_smoke()
    competition_transition = competition_result.competition_transition
    regroup_event = collapse_result.regroup_event

    finite_ok = _finite_values(
        [
            _total_q(competition_result),
            _total_q(collapse_result),
            competition_transition.pre_difference_score if competition_transition else 0.0,
            competition_transition.post_difference_score if competition_transition else 0.0,
            collapse_result.authority_readout.attractor_readout.competition_attractor_strength,
            collapse_result.authority_readout.attractor_readout.collapse_attractor_strength,
            regroup_event.pre_max_q if regroup_event else 0.0,
            regroup_event.post_max_q if regroup_event else 0.0,
            regroup_event.pre_entropy_score if regroup_event else 0.0,
            regroup_event.post_entropy_score if regroup_event else 0.0,
        ]
    )

    return KernelSmokeReceipt(
        kernel_import_ok=True,
        competition_smoke_ok=True,
        collapse_regroup_smoke_ok=True,
        q_conserved=competition_result.guard_summary.q_conserved
        and collapse_result.guard_summary.q_conserved,
        transition_fields_present=bool(
            competition_transition
            and competition_transition.transfer_mode == "conserved_advantage_field_transfer"
            and competition_transition.post_difference_score >= competition_transition.pre_difference_score
        ),
        regroup_distribution_fields_present=bool(
            regroup_event
            and regroup_event.pre_max_q > 0.0
            and regroup_event.post_max_q > 0.0
            and regroup_event.pre_effective_count > 0
            and regroup_event.post_effective_count > 0
        ),
        regroup_distribution_valid=bool(regroup_event and regroup_event.regroup_distribution_valid),
        runtime_not_started=competition_result.runtime_not_started and collapse_result.runtime_not_started,
        memory_not_written=competition_result.memory_not_written and collapse_result.memory_not_written,
        output_not_created=competition_result.output_not_created and collapse_result.output_not_created,
        corpus_not_loaded=competition_result.corpus_not_loaded and collapse_result.corpus_not_loaded,
        vector_not_connected=competition_result.vector_not_connected and collapse_result.vector_not_connected,
        frontend_not_started=competition_result.frontend_not_started and collapse_result.frontend_not_started,
        nan_or_inf_found=not finite_ok,
    )


if __name__ == "__main__":
    receipt = run_kernel_smoke()
    print("KERNEL SMOKE RECEIPT")
    for key, value in asdict(receipt).items():
        print(f"{key} = {value}")


__all__ = ["KernelSmokeReceipt", "run_kernel_smoke"]
