"""WeiLan runtime memory-bias consumption context.

RUNTIME-BIAS-CONSUME-6.1 consumes the 6.0 memory bias side channel as a
weak prior for runtime context. It preserves RuntimeDecision identity and does
not start runtime execution.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.runtime.bias_read import RuntimeBiasReadView, RuntimeMemoryBiasView
from weilan.runtime.control import RuntimeControlContext

RUNTIME_BIAS_CONSUME_6_1_VERSION = "RUNTIME-BIAS-CONSUME-6.1"
RUNTIME_BIAS_CONSUME_6_1_SOURCE_VERSION = "RUNTIME-BIAS-READ-6.0"


@dataclass(frozen=True)
class RuntimeBiasConsumptionGuard:
    """Guard for consuming memory bias as weak prior only."""

    guard_id: str
    source_runtime_context_id: str
    source_bias_read_view_id: str
    runtime_context_ready: bool
    bias_side_channel_ready: bool
    bias_item_count: int
    bias_strength_within_cap: bool
    decision_override_allowed: bool = False
    runtime_execution_started: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasPrior:
    """Weak memory prior made visible to runtime context."""

    prior_id: str
    source_bias_view_id: str
    prior_kind: str
    prior_target: str
    prior_strength: float
    prior_cap: float
    source_item_refs: Tuple[str, ...]
    override_allowed: bool = False
    prior_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasConsumptionContext:
    """Runtime context plus consumed weak memory prior."""

    context_id: str
    source_runtime_context_id: str
    source_bias_read_view_id: str
    bias_prior: RuntimeBiasPrior
    bias_observed: bool
    bias_consumed_as_prior: bool
    decision_override_allowed: bool = False
    decision_identity_preserved: bool = True
    runtime_execution_started: bool = False
    context_ready: bool = True


def build_runtime_bias_consumption_guard(
    runtime_context: RuntimeControlContext,
    bias_read_view: RuntimeBiasReadView,
    guard_id: str = "runtime_bias_consume_6_1:guard",
) -> RuntimeBiasConsumptionGuard:
    """Validate that bias can be consumed as prior without changing decision."""

    bias_view = bias_read_view.memory_bias_view
    bias_strength_within_cap = bool(
        bias_view.bias_item_count > 0
        and all(0.0 < strength <= cap for strength, cap in zip(bias_view.bias_strengths, bias_view.bias_caps))
    )
    guard_passed = bool(
        runtime_context.context_ready
        and bias_read_view.bias_side_channel_ready
        and bias_view.view_ready
        and bias_view.bias_item_count > 0
        and bias_strength_within_cap
    )
    return RuntimeBiasConsumptionGuard(
        guard_id=guard_id,
        source_runtime_context_id=runtime_context.context_id,
        source_bias_read_view_id=bias_read_view.read_view_id,
        runtime_context_ready=runtime_context.context_ready,
        bias_side_channel_ready=bias_read_view.bias_side_channel_ready,
        bias_item_count=bias_view.bias_item_count,
        bias_strength_within_cap=bias_strength_within_cap,
        decision_override_allowed=False,
        runtime_execution_started=False,
        guard_passed=guard_passed,
    )


def build_runtime_bias_prior(
    memory_bias_view: RuntimeMemoryBiasView,
    guard: RuntimeBiasConsumptionGuard,
    prior_id: str = "runtime_bias_consume_6_1:prior",
) -> RuntimeBiasPrior:
    """Build a weak prior from the memory bias view."""

    prior_kind = memory_bias_view.bias_kinds[0] if memory_bias_view.bias_kinds else "memory_trace_weak_prior"
    prior_target = memory_bias_view.bias_targets[0] if memory_bias_view.bias_targets else "runtime_context"
    prior_strength = memory_bias_view.bias_strengths[0] if memory_bias_view.bias_strengths else 0.0
    prior_cap = memory_bias_view.bias_caps[0] if memory_bias_view.bias_caps else 0.0
    return RuntimeBiasPrior(
        prior_id=prior_id,
        source_bias_view_id=memory_bias_view.view_id,
        prior_kind=prior_kind,
        prior_target=prior_target,
        prior_strength=prior_strength,
        prior_cap=prior_cap,
        source_item_refs=tuple(memory_bias_view.bias_item_refs),
        override_allowed=False,
        prior_ready=guard.guard_passed,
    )


def build_runtime_bias_consumption_context(
    runtime_context: RuntimeControlContext,
    bias_read_view: RuntimeBiasReadView,
    bias_prior: RuntimeBiasPrior,
    context_id: str = "runtime_bias_consume_6_1:context",
) -> RuntimeBiasConsumptionContext:
    """Attach the weak prior to runtime context without changing decision."""

    bias_observed = bool(bias_read_view.bias_side_channel_ready)
    bias_consumed_as_prior = bool(bias_observed and bias_prior.prior_ready)
    context_ready = bool(runtime_context.context_ready and bias_consumed_as_prior)
    return RuntimeBiasConsumptionContext(
        context_id=context_id,
        source_runtime_context_id=runtime_context.context_id,
        source_bias_read_view_id=bias_read_view.read_view_id,
        bias_prior=bias_prior,
        bias_observed=bias_observed,
        bias_consumed_as_prior=bias_consumed_as_prior,
        decision_override_allowed=False,
        decision_identity_preserved=True,
        runtime_execution_started=False,
        context_ready=context_ready,
    )


__all__ = [
    "RUNTIME_BIAS_CONSUME_6_1_SOURCE_VERSION",
    "RUNTIME_BIAS_CONSUME_6_1_VERSION",
    "RuntimeBiasConsumptionContext",
    "RuntimeBiasConsumptionGuard",
    "RuntimeBiasPrior",
    "build_runtime_bias_consumption_context",
    "build_runtime_bias_consumption_guard",
    "build_runtime_bias_prior",
]
