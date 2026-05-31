"""WeiLan WIR: kernel dynamics projection.

KERNEL-DYNAMICS-CORE-3.5 projects the current kernel dynamics core into WIR:

KernelCompetitionDryRunResult
→ KernelCollapseRegroupResult
→ SemanticKernelAdapterResult
→ WirState
→ WirDump
→ WirVerifier

This module does not run runtime, write memory, create output, load corpus, or
connect vector/frontend. It expresses the already-validated kernel dynamics as
WIR structure.
"""

from dataclasses import dataclass
from typing import Dict

from weilan.semantic_dynamics.kernel_adapter import SemanticKernelAdapterResult
from weilan.wir.dump import WirDump, wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.kernel_projection import build_minimal_kernel_wir_state
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

CURRENT_VERSION = "KERNEL-DYNAMICS-CORE-3.5"
SOURCE_VERSION = "KERNEL-DYNAMICS-CORE-3.4"
DUMP_VERSION = "KERNEL-DYNAMICS-CORE-3.5-WIR-DUMP"


@dataclass(frozen=True)
class KernelDynamicsWirProjectionResult:
    """Receipt-friendly WIR projection result for kernel dynamics core."""

    current_version: str
    source_version: str
    wir_state: WirState
    wir_dump: WirDump
    state_verification: Dict[str, object]
    dump_verification: Dict[str, object]
    kernel_dynamics_wir_projection_ready: bool
    kernel_competition_dry_run_projected: bool
    kernel_collapse_regroup_projected: bool
    semantic_kernel_adapter_projected: bool
    wir_state_created: bool
    wir_dump_created: bool
    wir_dump_verified: bool
    operator_registry_includes_kernel_dynamics: bool
    event_chain_complete: bool
    guard_chain_complete: bool
    semantic_adapter_boundary_expressed: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool


def _add_kernel_dynamics_operators(state: WirState) -> None:
    state.operators["kernel.next_competition"] = WirOperator(
        operator_id="kernel.next_competition",
        operator_type="next_competition",
        input_object_types=("RegroupEvent", "Carrier"),
        output_object_types=("CompetitionField", "HolderState"),
        guard_refs=("kernel.total_q_conserved", "kernel.trace_not_direct_holder"),
        effect_type="post_regroup_competition_reopen",
    )
    state.operators["semantic.project_to_kernel"] = WirOperator(
        operator_id="semantic.project_to_kernel",
        operator_type="semantic_project_to_kernel",
        input_object_types=("SemanticCarrier",),
        output_object_types=("Carrier",),
        guard_refs=("semantic.memory_not_written",),
        effect_type="semantic_carrier_to_kernel_carrier_projection",
    )


def _add_kernel_dynamics_guards(
    state: WirState,
    adapter_result: SemanticKernelAdapterResult,
) -> None:
    kernel_result = adapter_result.kernel_result
    state.guards["kernel.collapse_is_discrete_jump"] = WirGuard(
        guard_id="kernel.collapse_is_discrete_jump",
        guard_type="collapse_is_discrete_jump",
        expected="collapse emits a discrete release and does not continue the old active holder identity",
        passed=kernel_result.collapse_is_discrete_jump,
    )
    state.guards["kernel.old_active_holder_identity_not_continued"] = WirGuard(
        guard_id="kernel.old_active_holder_identity_not_continued",
        guard_type="old_active_holder_identity_not_continued",
        expected="old active holder identity is broken after collapse",
        passed=kernel_result.old_active_holder_identity_not_continued,
    )
    state.guards["kernel.semantic_lineage_ref_preserved"] = WirGuard(
        guard_id="kernel.semantic_lineage_ref_preserved",
        guard_type="semantic_lineage_ref_preserved",
        expected="semantic or structural lineage is preserved only through weak trace",
        passed=adapter_result.semantic_lineage_ref_preserved,
    )
    state.guards["semantic.legacy_collapse_not_primary"] = WirGuard(
        guard_id="semantic.legacy_collapse_not_primary",
        guard_type="legacy_semantic_collapse_not_used_as_primary",
        expected="semantic legacy collapse modules are reference only",
        passed=adapter_result.legacy_semantic_collapse_not_used_as_primary,
    )
    state.guards["semantic.legacy_regroup_not_primary"] = WirGuard(
        guard_id="semantic.legacy_regroup_not_primary",
        guard_type="legacy_semantic_regroup_not_used_as_primary",
        expected="semantic legacy regroup modules are reference only",
        passed=adapter_result.legacy_semantic_regroup_not_used_as_primary,
    )
    state.guards["semantic.memory_not_written"] = WirGuard(
        guard_id="semantic.memory_not_written",
        guard_type="semantic_memory_not_written",
        expected="semantic memory is not mutated by adapter alignment",
        passed=adapter_result.semantic_memory_not_written,
    )
    state.guards["runtime.not_started"] = WirGuard(
        guard_id="runtime.not_started",
        guard_type="runtime_not_started",
        expected="runtime is not started during WIR projection",
        passed=adapter_result.runtime_not_started,
    )
    state.guards["output.not_created"] = WirGuard(
        guard_id="output.not_created",
        guard_type="output_not_created",
        expected="output is not created during WIR projection",
        passed=adapter_result.output_not_created,
    )


def _semantic_projection_object(adapter_result: SemanticKernelAdapterResult) -> WirObject:
    projection = adapter_result.projection
    return WirObject(
        object_id=f"semantic.kernel_adapter:{projection.projection_id}",
        object_type="SemanticKernelAdapterProjection",
        identity=("semantic_dynamics", "kernel_adapter", projection.projection_id),
        carrier_key="",
        q=projection.total_q,
        source="semantic_dynamics.kernel_adapter",
        signature=(
            projection.semantic_carrier_count,
            projection.kernel_carrier_count,
            projection.q_conserved,
            tuple(projection.source_semantic_lineage_refs),
        ),
    )


def _add_semantic_projection_items(state: WirState, adapter_result: SemanticKernelAdapterResult) -> None:
    projection = adapter_result.projection
    projection_object = _semantic_projection_object(adapter_result)
    state.objects[projection_object.object_id] = projection_object

    source_step = adapter_result.kernel_result.source_collapse_step
    for semantic_key, kernel_key in sorted(projection.semantic_to_kernel_keys.items()):
        q_value = source_step.q_distribution.get(kernel_key, 0.0)
        object_id = f"semantic.projected_kernel_carrier:{kernel_key}"
        state.objects[object_id] = WirObject(
            object_id=object_id,
            object_type="SemanticProjectedKernelCarrier",
            identity=("semantic", semantic_key, "projects_to_kernel", kernel_key),
            carrier_key=kernel_key,
            q=q_value,
            source=semantic_key,
            signature=("semantic_kernel_adapter", semantic_key, kernel_key),
        )
        relation_id = f"semantic.kernel_adapter:{projection.projection_id}:projects_to:{kernel_key}"
        state.relations[relation_id] = WirRelation(
            relation_id=relation_id,
            relation_type="projects_to",
            source_object_id=projection_object.object_id,
            target_object_id=object_id,
            strength=q_value,
            evidence=(semantic_key, kernel_key),
        )

    state.events[f"semantic.projected_to_kernel:{projection.projection_id}"] = WirEvent(
        event_id=f"semantic.projected_to_kernel:{projection.projection_id}",
        event_type="semantic_projected_to_kernel",
        source_operator="semantic.project_to_kernel",
        input_refs=tuple(sorted(projection.semantic_to_kernel_keys.keys())),
        output_refs=tuple(sorted(projection.semantic_to_kernel_keys.values())),
        step_index=0,
    )


def _add_competition_dry_run_items(state: WirState, adapter_result: SemanticKernelAdapterResult) -> None:
    source_dry_run = adapter_result.kernel_result.source_dry_run
    for step in source_dry_run.steps:
        holder_q = step.holder_state.q
        event_id = f"kernel.competition_step:{source_dry_run.run_id}:{step.step_index}"
        state.events[event_id] = WirEvent(
            event_id=event_id,
            event_type="competition_step",
            source_operator="kernel.compete",
            input_refs=tuple(sorted(step.q_distribution.keys())),
            output_refs=(step.holder_state.holder_key,),
            step_index=step.step_index,
        )
        field_object_id = f"kernel.competition_field:{source_dry_run.run_id}:{step.step_index}"
        state.objects[field_object_id] = WirObject(
            object_id=field_object_id,
            object_type="CompetitionFieldSnapshot",
            identity=("kernel", "competition_field", source_dry_run.run_id, step.step_index),
            carrier_key=step.holder_state.holder_key,
            q=step.competition_field.dominance_score,
            source=source_dry_run.run_id,
            signature=(
                step.competition_field.carrier_count,
                step.competition_field.entropy_score,
                step.pressure_state.pressure_score,
                step.collapse_gate_decision.collapse_ready,
            ),
        )
        state.objects[f"kernel.holder_state:{source_dry_run.run_id}:{step.step_index}"] = WirObject(
            object_id=f"kernel.holder_state:{source_dry_run.run_id}:{step.step_index}",
            object_type="HolderStateSnapshot",
            identity=("kernel", "holder", source_dry_run.run_id, step.step_index),
            carrier_key=step.holder_state.holder_key,
            q=holder_q,
            source=source_dry_run.run_id,
            signature=(step.holder_state.persistence_steps, step.holder_state.holder_key),
        )
        state.objects[f"kernel.pressure_state:{source_dry_run.run_id}:{step.step_index}"] = WirObject(
            object_id=f"kernel.pressure_state:{source_dry_run.run_id}:{step.step_index}",
            object_type="PressureStateSnapshot",
            identity=("kernel", "pressure", source_dry_run.run_id, step.step_index),
            carrier_key=step.holder_state.holder_key,
            q=step.pressure_state.pressure_score,
            source=source_dry_run.run_id,
            signature=(
                step.pressure_state.fatigue_score,
                step.pressure_state.accumulated_steps,
                step.pressure_state.release_required,
            ),
        )
        relation_id = f"kernel.competition_step:{source_dry_run.run_id}:{step.step_index}:holds:{step.holder_state.holder_key}"
        state.relations[relation_id] = WirRelation(
            relation_id=relation_id,
            relation_type="holds",
            source_object_id=event_id,
            target_object_id=f"kernel.carrier:{step.holder_state.holder_key}",
            strength=holder_q,
            evidence=(step.holder_state.holder_key, step.step_index),
        )
        pressure_relation_id = f"kernel.competition_step:{source_dry_run.run_id}:{step.step_index}:accumulates_pressure"
        state.relations[pressure_relation_id] = WirRelation(
            relation_id=pressure_relation_id,
            relation_type="accumulates_pressure",
            source_object_id=event_id,
            target_object_id=f"kernel.pressure_state:{source_dry_run.run_id}:{step.step_index}",
            strength=step.pressure_state.pressure_score,
            evidence=(step.holder_state.holder_key, step.pressure_state.pressure_score),
        )
        if step.collapse_gate_decision.collapse_ready:
            state.events[f"kernel.collapse_ready_observed:{source_dry_run.run_id}:{step.step_index}"] = WirEvent(
                event_id=f"kernel.collapse_ready_observed:{source_dry_run.run_id}:{step.step_index}",
                event_type="collapse_ready_observed",
                source_operator="kernel.collapse_gate",
                input_refs=(step.holder_state.holder_key,),
                output_refs=(adapter_result.kernel_result.collapse_event.event_id,),
                step_index=step.step_index,
            )


def _add_next_competition_items(state: WirState, adapter_result: SemanticKernelAdapterResult) -> None:
    kernel_result = adapter_result.kernel_result
    next_holder_key = kernel_result.next_holder_state.holder_key if kernel_result.next_holder_state else ""
    event_id = f"kernel.next_competition_opened:{kernel_result.regroup_event.event_id}"
    state.events[event_id] = WirEvent(
        event_id=event_id,
        event_type="next_competition_opened",
        source_operator="kernel.next_competition",
        input_refs=(kernel_result.regroup_event.event_id,),
        output_refs=(next_holder_key,),
        step_index=len(kernel_result.source_dry_run.steps) + 2,
    )
    state.relations[f"kernel.regroup_event:{kernel_result.regroup_event.event_id}:opens_next_competition"] = WirRelation(
        relation_id=f"kernel.regroup_event:{kernel_result.regroup_event.event_id}:opens_next_competition",
        relation_type="opens_next_competition",
        source_object_id=f"kernel.regroup_event:{kernel_result.regroup_event.event_id}",
        target_object_id=event_id,
        strength=kernel_result.regroup_competition_field.dominance_score,
        evidence=(next_holder_key, kernel_result.regroup_competition_field.entropy_score),
    )
    state.relations[f"kernel.trace:{kernel_result.trace_state.trace_key}:semantic_lineage_preserved_by"] = WirRelation(
        relation_id=f"kernel.trace:{kernel_result.trace_state.trace_key}:semantic_lineage_preserved_by",
        relation_type="semantic_lineage_preserved_by",
        source_object_id=kernel_result.trace_state.trace_key,
        target_object_id=event_id,
        strength=kernel_result.trace_state.trace_q,
        evidence=tuple(kernel_result.trace_state.lineage_refs),
    )


def build_kernel_dynamics_wir_state(adapter_result: SemanticKernelAdapterResult) -> WirState:
    """Build a WIR state from kernel dynamics core 3.4 result."""

    kernel_result = adapter_result.kernel_result
    state = build_minimal_kernel_wir_state(
        carriers=tuple(kernel_result.regroup_carriers.values()),
        collapse_events=(kernel_result.collapse_event,),
        regroup_events=(kernel_result.regroup_event,),
        void_guard_passed=True,
        conservation_guard_passed=kernel_result.q_conserved_after_regroup,
    )
    _add_kernel_dynamics_operators(state)
    _add_kernel_dynamics_guards(state, adapter_result)
    _add_semantic_projection_items(state, adapter_result)
    _add_competition_dry_run_items(state, adapter_result)
    _add_next_competition_items(state, adapter_result)
    return state


def project_kernel_dynamics_to_wir(
    adapter_result: SemanticKernelAdapterResult,
) -> KernelDynamicsWirProjectionResult:
    """Project semantic-kernel adapter result into WIR state, dump, verifier."""

    state = build_kernel_dynamics_wir_state(adapter_result)
    dump = wir_state_to_dump(state, dump_version=DUMP_VERSION)
    verifier = WirVerifier()
    state_verification = verifier.verify_minimal_state(state)
    dump_verification = verifier.verify_minimal_dump(dump)

    required_operators = {
        "kernel.normalize",
        "kernel.compete",
        "kernel.detect_oligarch",
        "kernel.collapse_gate",
        "kernel.collapse",
        "kernel.emit_trace",
        "kernel.regroup",
        "kernel.next_competition",
        "semantic.project_to_kernel",
    }
    operator_registry_includes_kernel_dynamics = required_operators.issubset(set(state.operators.keys()))

    event_types = {event.event_type for event in state.events.values()}
    event_chain_complete = {
        "semantic_projected_to_kernel",
        "competition_step",
        "collapse_ready_observed",
        "CollapseEvent",
        "RegroupEvent",
        "next_competition_opened",
    }.issubset(event_types)

    guard_types = {guard.guard_type for guard in state.guards.values()}
    guard_chain_complete = {
        "total_q_conserved",
        "collapse_is_discrete_jump",
        "old_active_holder_identity_not_continued",
        "trace_not_direct_holder",
        "semantic_lineage_ref_preserved",
        "legacy_semantic_collapse_not_used_as_primary",
        "legacy_semantic_regroup_not_used_as_primary",
        "semantic_memory_not_written",
    }.issubset(guard_types)

    semantic_adapter_boundary_expressed = bool(
        adapter_result.semantic_kernel_adapter_ready
        and "semantic.project_to_kernel" in state.operators
        and any(
            relation.relation_type == "projects_to"
            for relation in state.relations.values()
        )
    )

    wir_state_created = bool(state_verification.get("wir_state_ready") and state_verification.get("object_count", 0) > 0)
    wir_dump_created = bool(dump_verification.get("wir_dump_ready") and dump_verification.get("dump_object_count", 0) > 0)
    wir_dump_verified = all(
        bool(dump_verification.get(key))
        for key in (
            "wir_dump_ready",
            "dump_object_list_ready",
            "dump_relation_list_ready",
            "dump_event_list_ready",
            "dump_operator_list_ready",
            "dump_guard_list_ready",
        )
    )

    kernel_competition_dry_run_projected = any(
        event.event_type == "competition_step"
        for event in state.events.values()
    )
    kernel_collapse_regroup_projected = any(
        event.event_type == "CollapseEvent"
        for event in state.events.values()
    ) and any(
        event.event_type == "RegroupEvent"
        for event in state.events.values()
    )
    semantic_kernel_adapter_projected = any(
        event.event_type == "semantic_projected_to_kernel"
        for event in state.events.values()
    )

    runtime_not_started = adapter_result.runtime_not_started
    memory_not_written = adapter_result.semantic_memory_not_written and adapter_result.kernel_result.memory_not_written
    output_not_created = adapter_result.output_not_created and adapter_result.kernel_result.output_not_created
    corpus_not_loaded = adapter_result.corpus_not_loaded and adapter_result.kernel_result.corpus_not_loaded
    vector_not_connected = adapter_result.vector_not_connected and adapter_result.kernel_result.vector_not_connected
    frontend_not_started = adapter_result.frontend_not_started and adapter_result.kernel_result.frontend_not_started

    kernel_dynamics_wir_projection_ready = all(
        (
            kernel_competition_dry_run_projected,
            kernel_collapse_regroup_projected,
            semantic_kernel_adapter_projected,
            wir_state_created,
            wir_dump_created,
            wir_dump_verified,
            operator_registry_includes_kernel_dynamics,
            event_chain_complete,
            guard_chain_complete,
            semantic_adapter_boundary_expressed,
            runtime_not_started,
            memory_not_written,
            output_not_created,
            corpus_not_loaded,
            vector_not_connected,
            frontend_not_started,
        )
    )

    return KernelDynamicsWirProjectionResult(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        wir_state=state,
        wir_dump=dump,
        state_verification=state_verification,
        dump_verification=dump_verification,
        kernel_dynamics_wir_projection_ready=kernel_dynamics_wir_projection_ready,
        kernel_competition_dry_run_projected=kernel_competition_dry_run_projected,
        kernel_collapse_regroup_projected=kernel_collapse_regroup_projected,
        semantic_kernel_adapter_projected=semantic_kernel_adapter_projected,
        wir_state_created=wir_state_created,
        wir_dump_created=wir_dump_created,
        wir_dump_verified=wir_dump_verified,
        operator_registry_includes_kernel_dynamics=operator_registry_includes_kernel_dynamics,
        event_chain_complete=event_chain_complete,
        guard_chain_complete=guard_chain_complete,
        semantic_adapter_boundary_expressed=semantic_adapter_boundary_expressed,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
    )


__all__ = [
    "CURRENT_VERSION",
    "DUMP_VERSION",
    "KernelDynamicsWirProjectionResult",
    "SOURCE_VERSION",
    "build_kernel_dynamics_wir_state",
    "project_kernel_dynamics_to_wir",
]
