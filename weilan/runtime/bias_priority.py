"""WeiLan runtime bias priority hint layer.

RUNTIME-BIAS-PRIORITY-6.3 turns a bias trace into a weak priority hint.
It preserves RuntimeDecision type and reason code, does not override guards,
and does not start runtime execution.
"""

from dataclasses import dataclass

from weilan.runtime.bias_trace import RuntimeBiasTracedDecision

RUNTIME_BIAS_PRIORITY_6_3_VERSION = "RUNTIME-BIAS-PRIORITY-6.3"
RUNTIME_BIAS_PRIORITY_6_3_SOURCE_VERSION = "RUNTIME-BIAS-TRACE-6.2"


@dataclass(frozen=True)
class RuntimeBiasPriorityGuard:
    """Guard for producing priority hint without decision override."""

    guard_id: str
    source_traced_decision_id: str
    traced_decision_ready: bool
    bias_trace_ready: bool
    priority_strength_within_cap: bool
    decision_type_preserved: bool = True
    reason_code_preserved: bool = True
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasPriorityHint:
    """Weak candidate priority hint derived from a bias trace."""

    hint_id: str
    source_trace_id: str
    source_prior_id: str
    priority_target: str
    priority_strength: float
    priority_cap: float
    priority_mode: str = "weak_priority_hint_only"
    hint_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasPrioritizedDecision:
    """RuntimeBiasTracedDecision plus a weak priority hint."""

    prioritized_decision_id: str
    source_traced_decision: RuntimeBiasTracedDecision
    priority_hint: RuntimeBiasPriorityHint
    priority_hint_attached: bool
    decision_type_preserved: bool = True
    reason_code_preserved: bool = True
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    prioritized_decision_ready: bool = True


def build_runtime_bias_priority_guard(
    traced_decision: RuntimeBiasTracedDecision,
    guard_id: str = "runtime_bias_priority_6_3:guard",
) -> RuntimeBiasPriorityGuard:
    """Validate that bias trace can produce a weak priority hint only."""

    trace = traced_decision.bias_trace
    priority_strength_within_cap = bool(0.0 < trace.prior_strength <= trace.prior_cap)
    guard_passed = bool(
        traced_decision.traced_decision_ready
        and trace.trace_ready
        and priority_strength_within_cap
        and traced_decision.decision_type_preserved
        and traced_decision.reason_code_preserved
        and not traced_decision.decision_override_allowed
        and traced_decision.decision_identity_preserved
        and not traced_decision.runtime_execution_started
    )
    return RuntimeBiasPriorityGuard(
        guard_id=guard_id,
        source_traced_decision_id=traced_decision.traced_decision_id,
        traced_decision_ready=traced_decision.traced_decision_ready,
        bias_trace_ready=trace.trace_ready,
        priority_strength_within_cap=priority_strength_within_cap,
        decision_type_preserved=True,
        reason_code_preserved=True,
        decision_override_allowed=False,
        guard_override_allowed=False,
        runtime_execution_started=False,
        guard_passed=guard_passed,
    )


def build_runtime_bias_priority_hint(
    traced_decision: RuntimeBiasTracedDecision,
    guard: RuntimeBiasPriorityGuard,
    hint_id: str = "runtime_bias_priority_6_3:hint",
) -> RuntimeBiasPriorityHint:
    """Build a weak priority hint from the bias trace."""

    trace = traced_decision.bias_trace
    return RuntimeBiasPriorityHint(
        hint_id=hint_id,
        source_trace_id=trace.trace_id,
        source_prior_id=trace.source_bias_prior_id,
        priority_target=trace.prior_target,
        priority_strength=trace.prior_strength,
        priority_cap=trace.prior_cap,
        priority_mode="weak_priority_hint_only",
        hint_ready=guard.guard_passed,
    )


def build_runtime_bias_prioritized_decision(
    traced_decision: RuntimeBiasTracedDecision,
    priority_hint: RuntimeBiasPriorityHint,
    prioritized_decision_id: str = "runtime_bias_priority_6_3:prioritized_decision",
) -> RuntimeBiasPrioritizedDecision:
    """Attach a weak priority hint beside the traced decision."""

    priority_hint_attached = bool(priority_hint.hint_ready)
    prioritized_decision_ready = bool(
        traced_decision.traced_decision_ready
        and priority_hint_attached
        and traced_decision.decision_type_preserved
        and traced_decision.reason_code_preserved
    )
    return RuntimeBiasPrioritizedDecision(
        prioritized_decision_id=prioritized_decision_id,
        source_traced_decision=traced_decision,
        priority_hint=priority_hint,
        priority_hint_attached=priority_hint_attached,
        decision_type_preserved=True,
        reason_code_preserved=True,
        decision_override_allowed=False,
        guard_override_allowed=False,
        runtime_execution_started=False,
        prioritized_decision_ready=prioritized_decision_ready,
    )


__all__ = [
    "RUNTIME_BIAS_PRIORITY_6_3_SOURCE_VERSION",
    "RUNTIME_BIAS_PRIORITY_6_3_VERSION",
    "RuntimeBiasPrioritizedDecision",
    "RuntimeBiasPriorityGuard",
    "RuntimeBiasPriorityHint",
    "build_runtime_bias_prioritized_decision",
    "build_runtime_bias_priority_guard",
    "build_runtime_bias_priority_hint",
]
