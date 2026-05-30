"""SEMANTIC-DYNAMICS-1.12: cycle control summary.

This module records the semantic-dynamics control contract after yield,
reactivation, single-cycle closure, and multi-cycle dry-run receipts are ready.
It does not run a new dynamics mechanism.
"""

from dataclasses import dataclass
from typing import Tuple


CURRENT_CYCLE_CONTROL_VERSION = "SEMANTIC-DYNAMICS-1.12"
CYCLE_CONTROL_MODE = "semantic_dynamics_cycle_control_summary"


@dataclass
class SemanticCycleControlSummary:
    """Control contract summary for semantic dynamics first segment."""

    summary_key: str
    source_versions: Tuple[str, ...]
    cycle_control_mode: str
    yield_is_not_final_termination: bool
    yield_is_overlay_control_handoff: bool
    cycle_continue_is_local_signal: bool
    collapse_gate_controls_only_collapse: bool
    collapse_blocked_is_valid_cycle_state: bool
    perturbation_is_difference_reentry_only: bool
    transient_overlay_is_not_stable_memory: bool
    multi_cycle_is_dry_run_only: bool
    runtime_control_not_started: bool
    memory_write_control_not_started: bool
    output_control_not_started: bool
    semantic_dynamics_first_segment_ready_for_close: bool


def build_semantic_cycle_control_summary(
    yield_gate_ready: bool,
    perturbation_reactivation_ready: bool,
    cycle_closure_ready: bool,
    multi_cycle_dry_run_ready: bool,
) -> SemanticCycleControlSummary:
    """Build semantic dynamics cycle-control contract summary."""

    first_segment_ready_for_close = all(
        (
            yield_gate_ready,
            perturbation_reactivation_ready,
            cycle_closure_ready,
            multi_cycle_dry_run_ready,
        )
    )
    return SemanticCycleControlSummary(
        summary_key="semantic_cycle_control_summary:first_segment",
        source_versions=(
            "SEMANTIC-DYNAMICS-1.8",
            "SEMANTIC-DYNAMICS-1.9",
            "SEMANTIC-DYNAMICS-1.10",
            "SEMANTIC-DYNAMICS-1.11",
        ),
        cycle_control_mode=CYCLE_CONTROL_MODE,
        yield_is_not_final_termination=True,
        yield_is_overlay_control_handoff=True,
        cycle_continue_is_local_signal=True,
        collapse_gate_controls_only_collapse=True,
        collapse_blocked_is_valid_cycle_state=True,
        perturbation_is_difference_reentry_only=True,
        transient_overlay_is_not_stable_memory=True,
        multi_cycle_is_dry_run_only=True,
        runtime_control_not_started=True,
        memory_write_control_not_started=True,
        output_control_not_started=True,
        semantic_dynamics_first_segment_ready_for_close=first_segment_ready_for_close,
    )


__all__ = [
    "CURRENT_CYCLE_CONTROL_VERSION",
    "CYCLE_CONTROL_MODE",
    "SemanticCycleControlSummary",
    "build_semantic_cycle_control_summary",
]
