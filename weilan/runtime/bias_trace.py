"""WeiLan runtime bias trace layer.

RUNTIME-BIAS-TRACE-6.2 records memory bias prior beside RuntimeDecision.
It preserves decision type and reason code, and it does not allow bias override.
"""

from dataclasses import dataclass

from weilan.runtime.bias_consume import RuntimeBiasConsumptionContext, RuntimeBiasPrior
from weilan.runtime.control import RuntimeDecision

RUNTIME_BIAS_TRACE_6_2_VERSION = "RUNTIME-BIAS-TRACE-6.2"
RUNTIME_BIAS_TRACE_6_2_SOURCE_VERSION = "RUNTIME-BIAS-CONSUME-6.1"


@dataclass(frozen=True)
class RuntimeBiasTraceGuard:
    """Guard for recording bias trace without changing decision."""

    guard_id: str
    source_decision_id: str
    source_bias_consumption_context_id: str
    decision_ready: bool
    bias_context_ready: bool
    bias_prior_ready: bool
    decision_type_preserved: bool = True
    reason_code_preserved: bool = True
    decision_override_allowed: bool = False
    runtime_execution_started: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasDecisionTrace:
    """Trace showing which weak prior was visible beside a decision."""

    trace_id: str
    source_decision_id: str
    source_bias_prior_id: str
    prior_kind: str
    prior_target: str
    prior_strength: float
    prior_cap: float
    trace_mode: str = "bias_prior_trace_only"
    trace_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasTracedDecision:
    """RuntimeDecision with a side-channel bias trace."""

    traced_decision_id: str
    source_decision: RuntimeDecision
    bias_trace: RuntimeBiasDecisionTrace
    decision_type_preserved: bool = True
    reason_code_preserved: bool = True
    decision_override_allowed: bool = False
    decision_identity_preserved: bool = True
    runtime_execution_started: bool = False
    traced_decision_ready: bool = True


def build_runtime_bias_trace_guard(
    decision: RuntimeDecision,
    bias_context: RuntimeBiasConsumptionContext,
    guard_id: str = "runtime_bias_trace_6_2:guard",
) -> RuntimeBiasTraceGuard:
    """Validate that bias trace can be attached without decision mutation."""

    bias_prior = bias_context.bias_prior
    guard_passed = bool(
        decision.decision_ready
        and bias_context.context_ready
        and bias_context.bias_consumed_as_prior
        and bias_prior.prior_ready
        and not bias_context.decision_override_allowed
        and bias_context.decision_identity_preserved
        and not bias_context.runtime_execution_started
    )
    return RuntimeBiasTraceGuard(
        guard_id=guard_id,
        source_decision_id=decision.decision_id,
        source_bias_consumption_context_id=bias_context.context_id,
        decision_ready=decision.decision_ready,
        bias_context_ready=bias_context.context_ready,
        bias_prior_ready=bias_prior.prior_ready,
        decision_type_preserved=True,
        reason_code_preserved=True,
        decision_override_allowed=False,
        runtime_execution_started=False,
        guard_passed=guard_passed,
    )


def build_runtime_bias_decision_trace(
    decision: RuntimeDecision,
    bias_prior: RuntimeBiasPrior,
    guard: RuntimeBiasTraceGuard,
    trace_id: str = "runtime_bias_trace_6_2:trace",
) -> RuntimeBiasDecisionTrace:
    """Build a trace from the visible weak prior to the decision."""

    return RuntimeBiasDecisionTrace(
        trace_id=trace_id,
        source_decision_id=decision.decision_id,
        source_bias_prior_id=bias_prior.prior_id,
        prior_kind=bias_prior.prior_kind,
        prior_target=bias_prior.prior_target,
        prior_strength=bias_prior.prior_strength,
        prior_cap=bias_prior.prior_cap,
        trace_mode="bias_prior_trace_only",
        trace_ready=guard.guard_passed,
    )


def build_runtime_bias_traced_decision(
    decision: RuntimeDecision,
    bias_trace: RuntimeBiasDecisionTrace,
    traced_decision_id: str = "runtime_bias_trace_6_2:traced_decision",
) -> RuntimeBiasTracedDecision:
    """Attach trace beside RuntimeDecision without changing the decision."""

    traced_decision_ready = bool(
        decision.decision_ready
        and bias_trace.trace_ready
    )
    return RuntimeBiasTracedDecision(
        traced_decision_id=traced_decision_id,
        source_decision=decision,
        bias_trace=bias_trace,
        decision_type_preserved=True,
        reason_code_preserved=True,
        decision_override_allowed=False,
        decision_identity_preserved=True,
        runtime_execution_started=False,
        traced_decision_ready=traced_decision_ready,
    )


__all__ = [
    "RUNTIME_BIAS_TRACE_6_2_SOURCE_VERSION",
    "RUNTIME_BIAS_TRACE_6_2_VERSION",
    "RuntimeBiasDecisionTrace",
    "RuntimeBiasTraceGuard",
    "RuntimeBiasTracedDecision",
    "build_runtime_bias_decision_trace",
    "build_runtime_bias_trace_guard",
    "build_runtime_bias_traced_decision",
]
