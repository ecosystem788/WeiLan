"""WeiLan kernel: state machine schemas.

KERNEL-STATE-MACHINE-1.2 introduces the minimal continuous kernel state.
The kernel state is still below runtime: it stores carrier dynamics state, but
it does not schedule jobs, read corpus, write memory, create output, connect
vector search, or touch frontend ports.
"""

from dataclasses import dataclass, field
from typing import Dict, Tuple, Optional, Any

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseEvent
from weilan.kernel.dynamics import CompetitionField, CompetitionTransition, HolderState, PressureState
from weilan.kernel.regroup import RegroupEvent, TraceState


@dataclass
class KernelStepConfig:
    """Small step configuration for the kernel state machine."""

    max_transfer_rate: float = 0.05
    pressure_growth_rate: float = 0.18
    fatigue_growth_rate: float = 0.16
    pressure_decay_rate: float = 0.04
    fatigue_decay_rate: float = 0.02
    collapse_release_ratio: float = 1.0
    regroup_candidate_count: int = 3
    min_active_q: float = 1e-9
    allow_collapse_apply: bool = True


@dataclass
class KernelGuardSummary:
    """Reusable guard summary for one kernel step."""

    q_conserved: bool = True
    void_boundary_valid: bool = True
    old_holder_identity_not_continued: bool = True
    trace_not_direct_holder: bool = True
    legacy_threshold_gate_not_primary: bool = True
    forced_probe_collapse_not_used: bool = True
    runtime_not_started: bool = True
    memory_not_written: bool = True
    output_not_created: bool = True
    corpus_not_loaded: bool = True
    vector_not_connected: bool = True
    frontend_not_started: bool = True


@dataclass
class KernelTransitionEvent:
    """Compact description of the committed kernel transition."""

    transition_id: str
    step_index: int
    action: str
    pre_holder_key: str = ""
    post_holder_key: str = ""
    collapse_applied: bool = False
    regroup_applied: bool = False
    competition_committed: bool = False
    q_conserved: bool = True
    transition_mode: str = "kernel_state_machine_step"


@dataclass
class KernelState:
    """Continuous kernel state.

    This is the state object runtime may later hold, persist or resume. The
    object itself remains domain-neutral and does not contain semantic labels as
    authority.
    """

    state_id: str
    step_index: int = 0
    carriers: Dict[str, Carrier] = field(default_factory=dict)
    holder_state: Optional[HolderState] = None
    pressure_states: Dict[str, PressureState] = field(default_factory=dict)
    trace_states: Dict[str, TraceState] = field(default_factory=dict)
    collapse_events: Tuple[CollapseEvent, ...] = ()
    regroup_events: Tuple[RegroupEvent, ...] = ()
    transition_events: Tuple[KernelTransitionEvent, ...] = ()
    last_competition_field: Optional[CompetitionField] = None
    last_authority_readout: Optional[Any] = None
    last_cycle_decision: Optional[Any] = None
    total_q: float = 1.0
    state_mode: str = "kernel_continuous_state"


@dataclass
class KernelStepInput:
    """Input envelope for one kernel state-machine step."""

    state: KernelState
    config: KernelStepConfig = field(default_factory=KernelStepConfig)
    carrier_delta: Dict[str, Carrier] = field(default_factory=dict)
    structural_supports: Dict[str, float] = field(default_factory=dict)
    recurrence_supports: Dict[str, float] = field(default_factory=dict)
    field_matches: Dict[str, float] = field(default_factory=dict)
    void_penalties: Dict[str, float] = field(default_factory=dict)


@dataclass
class KernelStepResult:
    """Result of one committed kernel step."""

    step_id: str
    pre_state: KernelState
    post_state: KernelState
    competition_field: CompetitionField
    authority_readout: Any
    transition_event: KernelTransitionEvent
    guard_summary: KernelGuardSummary
    competition_transition: Optional[CompetitionTransition] = None
    collapse_event: Optional[CollapseEvent] = None
    regroup_event: Optional[RegroupEvent] = None
    state_advanced: bool = True
    operator_authority_used: bool = True
    runtime_not_started: bool = True
    memory_not_written: bool = True
    output_not_created: bool = True
    corpus_not_loaded: bool = True
    vector_not_connected: bool = True
    frontend_not_started: bool = True


__all__ = [
    "KernelGuardSummary",
    "KernelState",
    "KernelStepConfig",
    "KernelStepInput",
    "KernelStepResult",
    "KernelTransitionEvent",
]
