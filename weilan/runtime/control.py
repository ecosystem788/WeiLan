"""WeiLan runtime control schema.

RUNTIME-CONTROL-4.0 defines the minimal runtime control objects. This version
is schema-only: it does not read the verified WIR handoff, start runtime work,
write memory, create output, load corpus, connect vector, or start frontend.
"""

from dataclasses import dataclass, field
from typing import Dict, Tuple

CURRENT_VERSION = "RUNTIME-CONTROL-4.0"
SOURCE_VERSION = "KERNEL-SPINE-READINESS-1.8.close"

RUNTIME_DECISION_TYPES: Tuple[str, ...] = (
    "hold",
    "continue_competition",
    "prepare_collapse_regroup",
    "yield_control",
    "request_perturbation",
    "blocked_by_guard",
)


@dataclass(frozen=True)
class RuntimeBoundary:
    """Runtime authority boundary.

    Runtime control may read verified structure and create control decisions. It
    does not own kernel authority and does not mutate kernel, semantic, memory,
    output, corpus, vector, or frontend layers in 4.0.
    """

    boundary_id: str
    kernel_authority_required: bool = True
    verified_wir_required: bool = True
    memory_write_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    direct_kernel_mutation_allowed: bool = False
    direct_semantic_mutation_allowed: bool = False
    runtime_execution_allowed: bool = False


@dataclass(frozen=True)
class RuntimeReadView:
    """Read-only runtime view schema.

    4.0 builds the shape of the view without reading a handoff envelope. 4.1 is
    the first version that should populate this view from KernelVerifiedWirHandoffEnvelope.
    """

    read_view_id: str
    source_handoff_ref: str = ""
    source_wir_dump_ref: str = ""
    source_kernel_state_ref: str = ""
    verified_wir_ready: bool = False
    kernel_authority_ready: bool = False
    q_conserved: bool = False
    guard_summary: Tuple[str, ...] = field(default_factory=tuple)
    event_summary: Tuple[str, ...] = field(default_factory=tuple)
    operator_summary: Tuple[str, ...] = field(default_factory=tuple)
    collapse_ready: bool = False
    regroup_ready: bool = False
    next_competition_ready: bool = False
    trace_present: bool = False
    lineage_ref_present: bool = False
    handoff_read: bool = False
    read_view_mode: str = "schema_only"
    read_view_ready: bool = True


@dataclass(frozen=True)
class RuntimeControlContext:
    """Runtime control context built from boundary and read view."""

    context_id: str
    boundary: RuntimeBoundary
    read_view: RuntimeReadView
    available_decision_types: Tuple[str, ...] = RUNTIME_DECISION_TYPES
    blocked_reasons: Tuple[str, ...] = field(default_factory=lambda: (
        "handoff_not_read_in_4_0",
        "runtime_execution_not_allowed_in_4_0",
        "memory_write_not_allowed_in_4_0",
        "output_create_not_allowed_in_4_0",
    ))
    context_mode: str = "schema_only"
    context_ready: bool = True


@dataclass(frozen=True)
class RuntimeDecision:
    """Runtime decision shell.

    A 4.0 decision is a side-effect-free control object. It records the decision
    vocabulary and reason shape without executing the decision.
    """

    decision_id: str
    decision_type: str
    source_context_id: str
    source_guard_refs: Tuple[str, ...] = field(default_factory=tuple)
    source_event_refs: Tuple[str, ...] = field(default_factory=tuple)
    source_operator_refs: Tuple[str, ...] = field(default_factory=tuple)
    reason_code: str = "schema_only_no_handoff_read"
    decision_ready: bool = True
    side_effect_allowed: bool = False


@dataclass(frozen=True)
class RuntimeControlReceipt:
    """Receipt-friendly 4.0 runtime control schema result."""

    current_version: str
    source_version: str
    source_kernel_spine_readiness_1_8_close_ready: bool
    boundary: RuntimeBoundary
    read_view: RuntimeReadView
    context: RuntimeControlContext
    decision: RuntimeDecision
    runtime_boundary_schema_ready: bool
    runtime_read_view_schema_ready: bool
    runtime_control_context_schema_ready: bool
    runtime_decision_schema_ready: bool
    runtime_receipt_schema_ready: bool
    kernel_authority_required: bool
    verified_wir_required: bool
    memory_write_blocked: bool
    output_create_blocked: bool
    corpus_load_blocked: bool
    vector_connect_blocked: bool
    frontend_start_blocked: bool
    direct_kernel_mutation_blocked: bool
    direct_semantic_mutation_blocked: bool
    runtime_execution_blocked: bool
    runtime_not_started: bool
    handoff_not_read: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    runtime_control_4_0_ready: bool



def build_runtime_boundary(boundary_id: str = "runtime_control_4_0:boundary") -> RuntimeBoundary:
    """Build the 4.0 runtime boundary."""

    return RuntimeBoundary(boundary_id=boundary_id)



def build_schema_only_read_view(read_view_id: str = "runtime_control_4_0:read_view") -> RuntimeReadView:
    """Build the 4.0 schema-only runtime read view."""

    return RuntimeReadView(read_view_id=read_view_id)



def build_runtime_control_context(
    boundary: RuntimeBoundary,
    read_view: RuntimeReadView,
    context_id: str = "runtime_control_4_0:context",
) -> RuntimeControlContext:
    """Build a side-effect-free runtime control context."""

    boundary_blocks_side_effects = all((
        not boundary.memory_write_allowed,
        not boundary.output_create_allowed,
        not boundary.corpus_load_allowed,
        not boundary.vector_connect_allowed,
        not boundary.frontend_start_allowed,
        not boundary.direct_kernel_mutation_allowed,
        not boundary.direct_semantic_mutation_allowed,
        not boundary.runtime_execution_allowed,
    ))
    context_ready = bool(
        boundary.kernel_authority_required
        and boundary.verified_wir_required
        and read_view.read_view_ready
        and not read_view.handoff_read
        and boundary_blocks_side_effects
    )
    return RuntimeControlContext(
        context_id=context_id,
        boundary=boundary,
        read_view=read_view,
        context_ready=context_ready,
    )



def build_schema_only_runtime_decision(
    context: RuntimeControlContext,
    decision_id: str = "runtime_control_4_0:decision",
) -> RuntimeDecision:
    """Build the 4.0 side-effect-free decision shell."""

    decision_type = "hold"
    decision_ready = bool(
        context.context_ready
        and decision_type in context.available_decision_types
        and not context.boundary.runtime_execution_allowed
    )
    return RuntimeDecision(
        decision_id=decision_id,
        decision_type=decision_type,
        source_context_id=context.context_id,
        source_guard_refs=("runtime.kernel_authority_required", "runtime.verified_wir_required"),
        reason_code="schema_only_no_handoff_read",
        decision_ready=decision_ready,
        side_effect_allowed=False,
    )



def build_runtime_control_4_0_schema_receipt(
    source_kernel_spine_readiness_1_8_close_ready: bool,
) -> RuntimeControlReceipt:
    """Build the RUNTIME-CONTROL-4.0 schema receipt."""

    boundary = build_runtime_boundary()
    read_view = build_schema_only_read_view()
    context = build_runtime_control_context(boundary=boundary, read_view=read_view)
    decision = build_schema_only_runtime_decision(context=context)

    runtime_boundary_schema_ready = bool(boundary.boundary_id)
    runtime_read_view_schema_ready = bool(read_view.read_view_ready and read_view.read_view_mode == "schema_only")
    runtime_control_context_schema_ready = bool(context.context_ready and context.context_mode == "schema_only")
    runtime_decision_schema_ready = bool(decision.decision_ready and decision.decision_type in RUNTIME_DECISION_TYPES)
    runtime_receipt_schema_ready = True

    kernel_authority_required = boundary.kernel_authority_required
    verified_wir_required = boundary.verified_wir_required
    memory_write_blocked = not boundary.memory_write_allowed
    output_create_blocked = not boundary.output_create_allowed
    corpus_load_blocked = not boundary.corpus_load_allowed
    vector_connect_blocked = not boundary.vector_connect_allowed
    frontend_start_blocked = not boundary.frontend_start_allowed
    direct_kernel_mutation_blocked = not boundary.direct_kernel_mutation_allowed
    direct_semantic_mutation_blocked = not boundary.direct_semantic_mutation_allowed
    runtime_execution_blocked = not boundary.runtime_execution_allowed

    runtime_not_started = runtime_execution_blocked
    handoff_not_read = not read_view.handoff_read
    memory_not_written = memory_write_blocked
    output_not_created = output_create_blocked
    corpus_not_loaded = corpus_load_blocked
    vector_not_connected = vector_connect_blocked
    frontend_not_started = frontend_start_blocked

    ready = all((
        source_kernel_spine_readiness_1_8_close_ready,
        runtime_boundary_schema_ready,
        runtime_read_view_schema_ready,
        runtime_control_context_schema_ready,
        runtime_decision_schema_ready,
        runtime_receipt_schema_ready,
        kernel_authority_required,
        verified_wir_required,
        memory_write_blocked,
        output_create_blocked,
        corpus_load_blocked,
        vector_connect_blocked,
        frontend_start_blocked,
        direct_kernel_mutation_blocked,
        direct_semantic_mutation_blocked,
        runtime_execution_blocked,
        runtime_not_started,
        handoff_not_read,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return RuntimeControlReceipt(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        source_kernel_spine_readiness_1_8_close_ready=source_kernel_spine_readiness_1_8_close_ready,
        boundary=boundary,
        read_view=read_view,
        context=context,
        decision=decision,
        runtime_boundary_schema_ready=runtime_boundary_schema_ready,
        runtime_read_view_schema_ready=runtime_read_view_schema_ready,
        runtime_control_context_schema_ready=runtime_control_context_schema_ready,
        runtime_decision_schema_ready=runtime_decision_schema_ready,
        runtime_receipt_schema_ready=runtime_receipt_schema_ready,
        kernel_authority_required=kernel_authority_required,
        verified_wir_required=verified_wir_required,
        memory_write_blocked=memory_write_blocked,
        output_create_blocked=output_create_blocked,
        corpus_load_blocked=corpus_load_blocked,
        vector_connect_blocked=vector_connect_blocked,
        frontend_start_blocked=frontend_start_blocked,
        direct_kernel_mutation_blocked=direct_kernel_mutation_blocked,
        direct_semantic_mutation_blocked=direct_semantic_mutation_blocked,
        runtime_execution_blocked=runtime_execution_blocked,
        runtime_not_started=runtime_not_started,
        handoff_not_read=handoff_not_read,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        runtime_control_4_0_ready=ready,
    )


__all__ = [
    "CURRENT_VERSION",
    "RUNTIME_DECISION_TYPES",
    "SOURCE_VERSION",
    "RuntimeBoundary",
    "RuntimeControlContext",
    "RuntimeControlReceipt",
    "RuntimeDecision",
    "RuntimeReadView",
    "build_runtime_boundary",
    "build_runtime_control_4_0_schema_receipt",
    "build_runtime_control_context",
    "build_schema_only_read_view",
    "build_schema_only_runtime_decision",
]
