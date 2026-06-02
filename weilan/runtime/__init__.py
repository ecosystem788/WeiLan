"""WeiLan runtime package.

RUNTIME-CONTROL-4.0 exposes schema-only runtime control objects.
RUNTIME-CONTROL-4.1 adds the verified handoff read path into RuntimeReadView.
RUNTIME-CONTROL-4.2 adds side-effect-free decision selection from RuntimeReadView.
RUNTIME-BIAS-READ-6.0 adds a read-only memory bias side channel.
RUNTIME-BIAS-CONSUME-6.1 consumes that side channel as a weak prior.
Runtime execution is not started in these versions.
"""

from weilan.runtime.control import (
    CURRENT_VERSION,
    RUNTIME_CONTROL_4_1_SOURCE_VERSION,
    RUNTIME_CONTROL_4_1_VERSION,
    RUNTIME_CONTROL_4_2_SOURCE_VERSION,
    RUNTIME_CONTROL_4_2_VERSION,
    RUNTIME_DECISION_TYPES,
    SOURCE_VERSION,
    RuntimeBoundary,
    RuntimeControlContext,
    RuntimeControlReceipt,
    RuntimeDecision,
    RuntimeReadView,
    build_read_only_handoff_runtime_decision,
    build_runtime_boundary,
    build_runtime_control_4_0_schema_receipt,
    build_runtime_control_context,
    build_runtime_decision_from_read_view,
    build_runtime_read_view_from_handoff,
    build_schema_only_read_view,
    build_schema_only_runtime_decision,
)
from weilan.runtime.bias_read import (
    RUNTIME_BIAS_READ_6_0_SOURCE_VERSION,
    RUNTIME_BIAS_READ_6_0_VERSION,
    RuntimeBiasReadGuard,
    RuntimeBiasReadView,
    RuntimeMemoryBiasView,
    build_runtime_bias_read_guard,
    build_runtime_bias_read_view,
    build_runtime_memory_bias_view,
)
from weilan.runtime.bias_consume import (
    RUNTIME_BIAS_CONSUME_6_1_SOURCE_VERSION,
    RUNTIME_BIAS_CONSUME_6_1_VERSION,
    RuntimeBiasConsumptionContext,
    RuntimeBiasConsumptionGuard,
    RuntimeBiasPrior,
    build_runtime_bias_consumption_context,
    build_runtime_bias_consumption_guard,
    build_runtime_bias_prior,
)

__all__ = [
    "CURRENT_VERSION",
    "RUNTIME_BIAS_CONSUME_6_1_SOURCE_VERSION",
    "RUNTIME_BIAS_CONSUME_6_1_VERSION",
    "RUNTIME_BIAS_READ_6_0_SOURCE_VERSION",
    "RUNTIME_BIAS_READ_6_0_VERSION",
    "RUNTIME_CONTROL_4_1_SOURCE_VERSION",
    "RUNTIME_CONTROL_4_1_VERSION",
    "RUNTIME_CONTROL_4_2_SOURCE_VERSION",
    "RUNTIME_CONTROL_4_2_VERSION",
    "RUNTIME_DECISION_TYPES",
    "SOURCE_VERSION",
    "RuntimeBiasConsumptionContext",
    "RuntimeBiasConsumptionGuard",
    "RuntimeBiasPrior",
    "RuntimeBiasReadGuard",
    "RuntimeBiasReadView",
    "RuntimeBoundary",
    "RuntimeControlContext",
    "RuntimeControlReceipt",
    "RuntimeDecision",
    "RuntimeMemoryBiasView",
    "RuntimeReadView",
    "build_read_only_handoff_runtime_decision",
    "build_runtime_bias_consumption_context",
    "build_runtime_bias_consumption_guard",
    "build_runtime_bias_prior",
    "build_runtime_bias_read_guard",
    "build_runtime_bias_read_view",
    "build_runtime_boundary",
    "build_runtime_control_4_0_schema_receipt",
    "build_runtime_control_context",
    "build_runtime_decision_from_read_view",
    "build_runtime_memory_bias_view",
    "build_runtime_read_view_from_handoff",
    "build_schema_only_read_view",
    "build_schema_only_runtime_decision",
]
