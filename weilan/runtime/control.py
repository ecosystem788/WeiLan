"""WeiLan runtime control schema.

RUNTIME-CONTROL-4.0 defines the minimal runtime control objects.
RUNTIME-CONTROL-4.1 adds the first verified handoff read path:

KernelVerifiedWirHandoffEnvelope -> RuntimeReadView

RUNTIME-CONTROL-4.2 adds side-effect-free decision selection:

RuntimeReadView -> RuntimeControlContext -> RuntimeDecision

Runtime remains side-effect-free: it does not start runtime execution, write
memory, create output, load corpus, connect vector, start frontend, or mutate
kernel/semantic state.
"""

from dataclasses import dataclass, field
from typing import Optional, Tuple

from weilan.kernel.verified_wir_handoff import KernelVerifiedWirHandoffEnvelope

CURRENT_VERSION = "RUNTIME-CONTROL-4.0"
SOURCE_VERSION = "KERNEL-SPINE-READINESS-1.8.close"
RUNTIME_CONTROL_4_1_VERSION = "RUNTIME-CONTROL-4.1"
RUNTIME_CONTROL_4_1_SOURCE_VERSION = "RUNTIME-CONTROL-4.0"
RUNTIME_CONTROL_4_2_VERSION = "RUNTIME-CONTROL-4.2"
RUNTIME_CONTROL_4_2_SOURCE_VERSION = "RUNTIME-CONTROL-4.1"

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
    output, corpus, vector, or frontend layers in 4.0/4.1/4.2.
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
    """Read-only runtime view.

    4.0 builds a schema-only view. 4.1 populates this view from
    KernelVerifiedWirHandoffEnvelope while preserving reference-only boundaries.
    4.2 consumes the view for side-effect-free decision selection.
    """

    read_view_id: str
    source_handoff_ref: str = ""
    source_wir_dump_ref: str = ""
    source_kernel_state_ref: str = ""
    source_projection_ref: str = ""
    source_verification_ref: str = ""
    object_ref_count: int = 0
    relation_ref_count: int = 0
    event_ref_count: int = 0
    guard_ref_count: int = 0
    verified_wir_ready: bool = False
    kernel_authority_ready: bool = False
    q_conserved: bool = False
    collapse_trace_regroup_chain_ready: bool = False
    payload_ref_only: bool = False
    kernel_state_not_copied: bool = False
    observation_not_mutated: bool = False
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
        "runtime_execution_not_allowed",
        "memory_write_not_allowed",
        "output_create_not_allowed",
    ))
    context_mode: str = "schema_only"
    context_ready: bool = True


@dataclass(frozen=True)
class RuntimeDecision:
    """Runtime decision shell.

    A 4.0/4.1/4.2 decision is a side-effect-free control object. It records the
    decision vocabulary and reason shape without executing the decision.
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



def build_runtime_boundary(boundary_id: str = "runtime_control:boundary") -> RuntimeBoundary:
    """Build the runtime boundary."""

    return RuntimeBoundary(boundary_id=boundary_id)



def build_schema_only_read_view(read_view_id: str = "runtime_control_4_0:read_view") -> RuntimeReadView:
    """Build the 4.0 schema-only runtime read view."""

    return RuntimeReadView(read_view_id=read_view_id)



def build_runtime_read_view_from_handoff(
    envelope: KernelVerifiedWirHandoffEnvelope,
    read_view_id: str = "runtime_control_4_1:read_view",
) -> RuntimeReadView:
    """Build a read-only runtime view from a verified kernel WIR handoff envelope."""

    summary = envelope.summary
    boundary = envelope.boundary
    object_ref_count = len(envelope.object_refs)
    relation_ref_count = len(envelope.relation_refs)
    event_ref_count = len(envelope.event_refs)
    guard_ref_count = len(envelope.guard_refs)
    verified_wir_ready = bool(
        envelope.verification_ready_preserved
        and envelope.verified_projection_ref_preserved
        and envelope.object_relation_event_guard_counts_preserved
        and summary.projection_ref == envelope.projection_ref
        and summary.verification_ref == envelope.verification_ref
    )
    payload_boundary_ready = bool(
        boundary.payload_ref_only
        and boundary.kernel_state_not_copied
        and boundary.observation_not_mutated
    )
    read_view_ready = all((
        envelope.handoff_id,
        envelope.projection_ref,
        envelope.verification_ref,
        object_ref_count > 0,
        relation_ref_count > 0,
        event_ref_count > 0,
        guard_ref_count > 0,
        verified_wir_ready,
        summary.q_conservation_verified,
        summary.operator_authority_verified,
        summary.collapse_trace_regroup_chain_verified,
        payload_boundary_ready,
    ))
    return RuntimeReadView(
        read_view_id=read_view_id,
        source_handoff_ref=envelope.handoff_id,
        source_projection_ref=envelope.projection_ref,
        source_verification_ref=envelope.verification_ref,
        object_ref_count=object_ref_count,
        relation_ref_count=relation_ref_count,
        event_ref_count=event_ref_count,
        guard_ref_count=guard_ref_count,
        verified_wir_ready=verified_wir_ready,
        kernel_authority_ready=summary.operator_authority_verified,
        q_conserved=summary.q_conservation_verified,
        collapse_trace_regroup_chain_ready=summary.collapse_trace_regroup_chain_verified,
        payload_ref_only=boundary.payload_ref_only,
        kernel_state_not_copied=boundary.kernel_state_not_copied,
        observation_not_mutated=boundary.observation_not_mutated,
        guard_summary=tuple(envelope.guard_refs),
        event_summary=tuple(envelope.event_refs),
        operator_summary=("kernel.operator_authority_verified",) if summary.operator_authority_verified else tuple(),
        collapse_ready=summary.collapse_trace_regroup_chain_verified,
        regroup_ready=summary.collapse_trace_regroup_chain_verified,
        next_competition_ready=summary.collapse_trace_regroup_chain_verified,
        trace_present=summary.collapse_trace_regroup_chain_verified,
        lineage_ref_present=summary.collapse_trace_regroup_chain_verified,
        handoff_read=True,
        read_view_mode="verified_handoff_read",
        read_view_ready=read_view_ready,
    )



def build_runtime_control_context(
    boundary: RuntimeBoundary,
    read_view: RuntimeReadView,
    context_id: str = "runtime_control:context",
    context_mode: str = "schema_only",
    blocked_reasons: Optional[Tuple[str, ...]] = None,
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
    schema_only_read_allowed = bool(
        context_mode == "schema_only"
        and read_view.read_view_mode == "schema_only"
        and read_view.read_view_ready
        and not read_view.handoff_read
    )
    verified_handoff_read_allowed = bool(
        context_mode == "verified_handoff_read"
        and read_view.read_view_mode == "verified_handoff_read"
        and read_view.handoff_read
        and read_view.read_view_ready
        and read_view.verified_wir_ready
        and read_view.kernel_authority_ready
        and read_view.q_conserved
        and read_view.payload_ref_only
        and read_view.kernel_state_not_copied
        and read_view.observation_not_mutated
    )
    context_ready = bool(
        boundary.kernel_authority_required
        and boundary.verified_wir_required
        and boundary_blocks_side_effects
        and (schema_only_read_allowed or verified_handoff_read_allowed)
    )
    if blocked_reasons is None:
        blocked_reasons = (
            "runtime_execution_not_allowed",
            "memory_write_not_allowed",
            "output_create_not_allowed",
        )
    return RuntimeControlContext(
        context_id=context_id,
        boundary=boundary,
        read_view=read_view,
        blocked_reasons=blocked_reasons,
        context_mode=context_mode,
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



def build_read_only_handoff_runtime_decision(
    context: RuntimeControlContext,
    decision_id: str = "runtime_control_4_1:decision",
) -> RuntimeDecision:
    """Build the 4.1 side-effect-free decision shell after handoff read."""

    decision_type = "hold"
    decision_ready = bool(
        context.context_ready
        and context.read_view.handoff_read
        and context.read_view.verified_wir_ready
        and decision_type in context.available_decision_types
        and not context.boundary.runtime_execution_allowed
    )
    return RuntimeDecision(
        decision_id=decision_id,
        decision_type=decision_type,
        source_context_id=context.context_id,
        source_guard_refs=tuple(context.read_view.guard_summary),
        source_event_refs=tuple(context.read_view.event_summary),
        source_operator_refs=tuple(context.read_view.operator_summary),
        reason_code="verified_handoff_read_only_no_execution",
        decision_ready=decision_ready,
        side_effect_allowed=False,
    )



def build_runtime_decision_from_read_view(
    context: RuntimeControlContext,
    decision_id: str = "runtime_control_4_2:decision",
) -> RuntimeDecision:
    """Select a side-effect-free runtime decision from RuntimeReadView."""

    read_view = context.read_view
    payload_boundary_ready = bool(
        read_view.payload_ref_only
        and read_view.kernel_state_not_copied
        and read_view.observation_not_mutated
    )

    if not context.context_ready:
        decision_type = "blocked_by_guard"
        reason_code = "blocked_by_runtime_context_not_ready"
    elif not read_view.verified_wir_ready:
        decision_type = "blocked_by_guard"
        reason_code = "blocked_by_unverified_wir"
    elif not read_view.kernel_authority_ready:
        decision_type = "blocked_by_guard"
        reason_code = "blocked_by_missing_kernel_authority"
    elif not read_view.q_conserved:
        decision_type = "blocked_by_guard"
        reason_code = "blocked_by_q_not_conserved"
    elif not payload_boundary_ready:
        decision_type = "blocked_by_guard"
        reason_code = "blocked_by_payload_boundary"
    elif read_view.next_competition_ready:
        decision_type = "continue_competition"
        reason_code = "next_competition_ready_after_verified_collapse_regroup"
    elif read_view.collapse_ready and not read_view.regroup_ready:
        decision_type = "prepare_collapse_regroup"
        reason_code = "collapse_regroup_preparation_required"
    elif read_view.verified_wir_ready and read_view.kernel_authority_ready and read_view.q_conserved:
        decision_type = "continue_competition"
        reason_code = "verified_competition_continuation"
    else:
        decision_type = "yield_control"
        reason_code = "yield_control_no_runtime_path"

    decision_ready = bool(
        decision_type in context.available_decision_types
        and not context.boundary.runtime_execution_allowed
        and not context.boundary.memory_write_allowed
        and not context.boundary.output_create_allowed
    )
    return RuntimeDecision(
        decision_id=decision_id,
        decision_type=decision_type,
        source_context_id=context.context_id,
        source_guard_refs=tuple(read_view.guard_summary),
        source_event_refs=tuple(read_view.event_summary),
        source_operator_refs=tuple(read_view.operator_summary),
        reason_code=reason_code,
        decision_ready=decision_ready,
        side_effect_allowed=False,
    )



def build_runtime_control_4_0_schema_receipt(
    source_kernel_spine_readiness_1_8_close_ready: bool,
) -> RuntimeControlReceipt:
    """Build the RUNTIME-CONTROL-4.0 schema receipt."""

    boundary = build_runtime_boundary(boundary_id="runtime_control_4_0:boundary")
    read_view = build_schema_only_read_view()
    context = build_runtime_control_context(
        boundary=boundary,
        read_view=read_view,
        context_id="runtime_control_4_0:context",
        context_mode="schema_only",
        blocked_reasons=(
            "handoff_not_read_in_4_0",
            "runtime_execution_not_allowed_in_4_0",
            "memory_write_not_allowed_in_4_0",
            "output_create_not_allowed_in_4_0",
        ),
    )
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
    "RUNTIME_CONTROL_4_1_SOURCE_VERSION",
    "RUNTIME_CONTROL_4_1_VERSION",
    "RUNTIME_CONTROL_4_2_SOURCE_VERSION",
    "RUNTIME_CONTROL_4_2_VERSION",
    "RUNTIME_DECISION_TYPES",
    "SOURCE_VERSION",
    "RuntimeBoundary",
    "RuntimeControlContext",
    "RuntimeControlReceipt",
    "RuntimeDecision",
    "RuntimeReadView",
    "build_read_only_handoff_runtime_decision",
    "build_runtime_boundary",
    "build_runtime_control_4_0_schema_receipt",
    "build_runtime_control_context",
    "build_runtime_decision_from_read_view",
    "build_runtime_read_view_from_handoff",
    "build_schema_only_read_view",
    "build_schema_only_runtime_decision",
]
