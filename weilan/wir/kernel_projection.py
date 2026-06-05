"""WIR-KERNEL-1.3: executable kernel to WIR projection.

This module translates the current kernel schemas into minimal WIR structures.
It does not run corpus, does not connect ports, and does not start runtime.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Tuple, Type

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseEvent, CollapseGateDecision
from weilan.kernel.dynamics import (
    CompetitionTransition,
    HolderState,
    OligarchState,
    PressureState,
)
from weilan.kernel.guards import ConservationGuard, VoidGuard
from weilan.kernel.regroup import RegroupEvent, RegroupTransition, TraceState
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState


CURRENT_VERSION = "WIR-KERNEL-1.3"

KERNEL_TO_WIR_OBJECT_TARGETS: Dict[str, str] = {
    "Carrier": "WirObject",
    "HolderState": "WirObject",
    "PressureState": "WirObject",
    "OligarchState": "WirObject",
    "TraceState": "WirObject",
}

KERNEL_TO_WIR_EVENT_TARGETS: Dict[str, str] = {
    "CompetitionTransition": "WirEvent",
    "CollapseGateDecision": "WirEvent",
    "CollapseEvent": "WirEvent",
    "RegroupTransition": "WirEvent",
    "RegroupEvent": "WirEvent",
}

KERNEL_TO_WIR_GUARD_TARGETS: Dict[str, str] = {
    "VoidGuard": "WirGuard",
    "ConservationGuard": "WirGuard",
}

KERNEL_OPERATOR_TYPES: Tuple[str, ...] = (
    "normalize",
    "compete",
    "detect_oligarch",
    "collapse_gate",
    "collapse",
    "emit_trace",
    "regroup",
    "readout",
)

KERNEL_RELATION_TYPES: Tuple[str, ...] = (
    "carried_by",
    "competes_with",
    "holds",
    "suppresses",
    "accumulates_pressure",
    "collapses_from",
    "leaves_trace",
    "regroups_from",
    "regroups_into",
    "projects_to",
    "guarded_by",
)


@dataclass(frozen=True)
class KernelProjectionTarget:
    """Declared source-to-target projection boundary."""

    source_name: str
    target_name: str
    source_type: Type[Any]
    target_type: Type[Any]
    projection_kind: str
    implemented: bool = True


@dataclass
class KernelWirProjectionPlan:
    """Executable WIR-KERNEL-1.3 projection plan."""

    current_version: str = CURRENT_VERSION
    source_layer: str = "kernel"
    target_layer: str = "wir"
    projection_targets: Tuple[KernelProjectionTarget, ...] = ()
    operator_registry: Dict[str, WirOperator] = field(default_factory=dict)
    relation_types: Tuple[str, ...] = KERNEL_RELATION_TYPES
    corpus_loaded: bool = False
    port_connected: bool = False
    real_projection_implemented: bool = True


def build_kernel_operator_registry_spec() -> Dict[str, WirOperator]:
    """Declare the minimal kernel operator registry for WIR."""

    return {
        "kernel.normalize": WirOperator(
            operator_id="kernel.normalize",
            operator_type="normalize",
            input_object_types=("Carrier",),
            output_object_types=("Carrier",),
            guard_refs=("kernel.total_q_conserved",),
            effect_type="q_redistribution",
        ),
        "kernel.compete": WirOperator(
            operator_id="kernel.compete",
            operator_type="compete",
            input_object_types=("Carrier",),
            output_object_types=("CompetitionField", "CompetitionTransition"),
            guard_refs=("kernel.void_blocked", "kernel.total_q_conserved"),
            effect_type="difference_amplification_readout",
        ),
        "kernel.detect_oligarch": WirOperator(
            operator_id="kernel.detect_oligarch",
            operator_type="detect_oligarch",
            input_object_types=("CompetitionField", "HolderState", "PressureState"),
            output_object_types=("OligarchState",),
            guard_refs=("kernel.void_blocked",),
            effect_type="dominance_persistence_suppression_readout",
        ),
        "kernel.collapse_gate": WirOperator(
            operator_id="kernel.collapse_gate",
            operator_type="collapse_gate",
            input_object_types=("OligarchState", "PressureState"),
            output_object_types=("CollapseGateDecision",),
            guard_refs=("kernel.void_blocked",),
            effect_type="competition_to_collapse_boundary",
        ),
        "kernel.collapse": WirOperator(
            operator_id="kernel.collapse",
            operator_type="collapse",
            input_object_types=("Carrier", "CollapseGateDecision"),
            output_object_types=("CollapseEvent",),
            guard_refs=("kernel.total_q_conserved", "kernel.old_identity_not_continued"),
            effect_type="discrete_release",
        ),
        "kernel.emit_trace": WirOperator(
            operator_id="kernel.emit_trace",
            operator_type="emit_trace",
            input_object_types=("CollapseEvent",),
            output_object_types=("TraceState",),
            guard_refs=("kernel.trace_not_direct_holder",),
            effect_type="weak_lineage_emission",
        ),
        "kernel.regroup": WirOperator(
            operator_id="kernel.regroup",
            operator_type="regroup",
            input_object_types=("CollapseEvent", "TraceState"),
            output_object_types=("RegroupTransition", "RegroupEvent"),
            guard_refs=("kernel.void_blocked", "kernel.total_q_conserved", "kernel.trace_not_direct_holder"),
            effect_type="released_trace_recombination",
        ),
        "kernel.readout": WirOperator(
            operator_id="kernel.readout",
            operator_type="readout",
            input_object_types=("DynamicsState",),
            output_object_types=("CompetitionField",),
            guard_refs=("kernel.total_q_conserved",),
            effect_type="state_observation",
        ),
    }


def build_kernel_guard_registry_spec() -> Dict[str, WirGuard]:
    """Declare the minimal kernel guard registry for WIR."""

    return {
        "kernel.void_blocked": WirGuard(
            guard_id="kernel.void_blocked",
            guard_type="void_blocked",
            expected="candidate has carrier, difference, and transfer effect",
            passed=False,
        ),
        "kernel.total_q_conserved": WirGuard(
            guard_id="kernel.total_q_conserved",
            guard_type="total_q_conserved",
            expected="sum(q) remains within ExistenceBudget epsilon",
            passed=False,
        ),
        "kernel.old_identity_not_continued": WirGuard(
            guard_id="kernel.old_identity_not_continued",
            guard_type="old_identity_not_continued",
            expected="collapsed active holder identity does not continue after collapse",
            passed=False,
        ),
        "kernel.trace_not_direct_holder": WirGuard(
            guard_id="kernel.trace_not_direct_holder",
            guard_type="trace_not_direct_holder",
            expected="trace is lineage only and cannot directly become the next holder",
            passed=False,
        ),
    }


def build_kernel_projection_targets() -> Tuple[KernelProjectionTarget, ...]:
    """Declare kernel schema objects that can become WIR structures."""

    return (
        KernelProjectionTarget("Carrier", "WirObject", Carrier, WirObject, "object"),
        KernelProjectionTarget("HolderState", "WirObject", HolderState, WirObject, "object"),
        KernelProjectionTarget("PressureState", "WirObject", PressureState, WirObject, "object"),
        KernelProjectionTarget("OligarchState", "WirObject", OligarchState, WirObject, "object"),
        KernelProjectionTarget("TraceState", "WirObject", TraceState, WirObject, "object"),
        KernelProjectionTarget("CompetitionTransition", "WirEvent", CompetitionTransition, WirEvent, "event"),
        KernelProjectionTarget("CollapseGateDecision", "WirEvent", CollapseGateDecision, WirEvent, "event"),
        KernelProjectionTarget("CollapseEvent", "WirEvent", CollapseEvent, WirEvent, "event"),
        KernelProjectionTarget("RegroupTransition", "WirEvent", RegroupTransition, WirEvent, "event"),
        KernelProjectionTarget("RegroupEvent", "WirEvent", RegroupEvent, WirEvent, "event"),
        KernelProjectionTarget("VoidGuard", "WirGuard", VoidGuard, WirGuard, "guard"),
        KernelProjectionTarget("ConservationGuard", "WirGuard", ConservationGuard, WirGuard, "guard"),
    )


def build_wir_kernel_projection_plan() -> KernelWirProjectionPlan:
    """Build the WIR-KERNEL-1.3 executable projection plan."""

    return KernelWirProjectionPlan(
        projection_targets=build_kernel_projection_targets(),
        operator_registry=build_kernel_operator_registry_spec(),
    )


def get_projection_target_names(plan: KernelWirProjectionPlan) -> Tuple[str, ...]:
    """Return stable source->target names for receipts and logs."""

    return tuple(
        f"{target.source_name}->{target.target_name}"
        for target in plan.projection_targets
    )


def carrier_to_wir_object(carrier: Carrier) -> WirObject:
    """Project a kernel Carrier into a WIR object."""

    identity = (
        "kernel",
        "carrier",
        carrier.carrier_type,
        carrier.carrier_key,
    )
    return WirObject(
        object_id=f"kernel.carrier:{carrier.carrier_key}",
        object_type="Carrier",
        identity=identity,
        carrier_key=carrier.carrier_key,
        q=carrier.q,
        source=carrier.source_ref,
        signature=tuple(carrier.signature),
    )


def collapse_event_to_wir_event(
    event: CollapseEvent,
    step_index: int = 0,
) -> WirEvent:
    """Project a kernel CollapseEvent into a WIR event."""

    return WirEvent(
        event_id=f"kernel.collapse_event:{event.event_id}",
        event_type="CollapseEvent",
        source_operator="kernel.collapse",
        input_refs=(f"kernel.carrier:{event.collapsed_carrier_key}",),
        output_refs=tuple(f"kernel.trace:{trace_key}" for trace_key in event.released_trace_keys),
        step_index=step_index,
    )


def regroup_event_to_wir_event(
    event: RegroupEvent,
    step_index: int = 0,
) -> WirEvent:
    """Project a kernel RegroupEvent into a WIR event."""

    return WirEvent(
        event_id=f"kernel.regroup_event:{event.event_id}",
        event_type="RegroupEvent",
        source_operator="kernel.regroup",
        input_refs=(f"kernel.collapse_event:{event.source_collapse_event_id}",),
        output_refs=tuple(
            f"kernel.regroup_candidate:{candidate_key}"
            for candidate_key in event.regroup_candidate_keys
        ),
        step_index=step_index,
    )


def kernel_guard_to_wir_guard(
    guard: Any,
    passed: bool = False,
    guard_id: Optional[str] = None,
) -> WirGuard:
    """Project a kernel guard object into a WIR guard."""

    if isinstance(guard, VoidGuard):
        return WirGuard(
            guard_id=guard_id or "kernel.void_blocked",
            guard_type="void_blocked",
            expected="candidate has carrier, difference, and transfer effect",
            passed=passed,
        )
    if isinstance(guard, ConservationGuard):
        return WirGuard(
            guard_id=guard_id or "kernel.total_q_conserved",
            guard_type="total_q_conserved",
            expected="sum(q) remains within ExistenceBudget epsilon",
            passed=passed,
        )
    raise TypeError(f"Unsupported kernel guard type: {type(guard).__name__}")


def _carrier_relation_to_wir_relation(
    carrier: Carrier,
    relation_ref: str,
    relation_index: int,
) -> WirRelation:
    return WirRelation(
        relation_id=f"kernel.carrier:{carrier.carrier_key}:relation:{relation_index}",
        relation_type="carried_by",
        source_object_id=f"kernel.carrier:{carrier.carrier_key}",
        target_object_id=f"kernel.relation_ref:{relation_ref}",
        strength=1.0,
        evidence=(carrier.carrier_key, relation_ref),
    )


def _relation_ref_to_wir_object(relation_ref: str) -> WirObject:
    return WirObject(
        object_id=f"kernel.relation_ref:{relation_ref}",
        object_type="RelationRef",
        identity=("kernel", "relation_ref", relation_ref),
        carrier_key="",
        q=0.0,
        source="kernel.carrier.relations",
        signature=(relation_ref,),
    )


def _trace_key_to_wir_object(trace_key: str) -> WirObject:
    return WirObject(
        object_id=f"kernel.trace:{trace_key}",
        object_type="TraceState",
        identity=("kernel", "trace", trace_key),
        carrier_key="",
        q=0.0,
        source="kernel.collapse_event.released_trace_keys",
        signature=(trace_key,),
    )


def _regroup_candidate_to_wir_object(candidate_key: str) -> WirObject:
    return WirObject(
        object_id=f"kernel.regroup_candidate:{candidate_key}",
        object_type="RegroupCandidate",
        identity=("kernel", "regroup_candidate", candidate_key),
        carrier_key=candidate_key,
        q=0.0,
        source="kernel.regroup_event.regroup_candidate_keys",
        signature=(candidate_key,),
    )


def _collapse_relation_to_wir_relation(event: CollapseEvent) -> WirRelation:
    return WirRelation(
        relation_id=f"kernel.collapse_event:{event.event_id}:collapses_from",
        relation_type="collapses_from",
        source_object_id=f"kernel.collapse_event:{event.event_id}",
        target_object_id=f"kernel.carrier:{event.collapsed_carrier_key}",
        strength=event.collapse_score,
        evidence=(event.collapsed_carrier_key,),
    )


def _collapse_trace_relation_to_wir_relation(event: CollapseEvent, trace_key: str) -> WirRelation:
    return WirRelation(
        relation_id=f"kernel.collapse_event:{event.event_id}:leaves_trace:{trace_key}",
        relation_type="leaves_trace",
        source_object_id=f"kernel.collapse_event:{event.event_id}",
        target_object_id=f"kernel.trace:{trace_key}",
        strength=event.released_q,
        evidence=(event.event_id, trace_key),
    )


def _regroup_relation_to_wir_relation(event: RegroupEvent) -> WirRelation:
    return WirRelation(
        relation_id=f"kernel.regroup_event:{event.event_id}:regroups_into",
        relation_type="regroups_into",
        source_object_id=f"kernel.collapse_event:{event.source_collapse_event_id}",
        target_object_id=f"kernel.regroup_event:{event.event_id}",
        strength=event.regroup_total_q,
        evidence=tuple(event.regroup_candidate_keys),
    )


def build_minimal_kernel_wir_state(
    carriers: Tuple[Carrier, ...] = (),
    collapse_events: Tuple[CollapseEvent, ...] = (),
    regroup_events: Tuple[RegroupEvent, ...] = (),
    void_guard_passed: bool = False,
    conservation_guard_passed: bool = False,
) -> WirState:
    """Build a minimal WIR state from kernel objects.

    Empty inputs are valid. The returned state still contains the kernel operator
    and guard registry so the WIR layer has a stable executable boundary without
    loading corpus or ports.
    """

    state = WirState()
    state.operators.update(build_kernel_operator_registry_spec())
    state.guards.update(build_kernel_guard_registry_spec())
    state.guards["kernel.void_blocked"].passed = void_guard_passed
    state.guards["kernel.total_q_conserved"].passed = conservation_guard_passed
    state.guards["kernel.old_identity_not_continued"].passed = (
        all(not event.old_identity_continues for event in collapse_events)
        if collapse_events
        else True
    )
    state.guards["kernel.trace_not_direct_holder"].passed = (
        all(event.trace_not_direct_holder for event in regroup_events)
        if regroup_events
        else True
    )

    for carrier in carriers:
        wir_object = carrier_to_wir_object(carrier)
        state.objects[wir_object.object_id] = wir_object
        for relation_index, relation_ref in enumerate(carrier.relations):
            relation_ref_object = _relation_ref_to_wir_object(relation_ref)
            state.objects[relation_ref_object.object_id] = relation_ref_object
            wir_relation = _carrier_relation_to_wir_relation(
                carrier,
                relation_ref,
                relation_index,
            )
            state.relations[wir_relation.relation_id] = wir_relation

    for index, event in enumerate(collapse_events):
        wir_event = collapse_event_to_wir_event(event, step_index=index)
        state.events[wir_event.event_id] = wir_event
        wir_relation = _collapse_relation_to_wir_relation(event)
        state.relations[wir_relation.relation_id] = wir_relation
        for trace_key in event.released_trace_keys:
            trace_object = _trace_key_to_wir_object(trace_key)
            state.objects[trace_object.object_id] = trace_object
            trace_relation = _collapse_trace_relation_to_wir_relation(event, trace_key)
            state.relations[trace_relation.relation_id] = trace_relation

    offset = len(collapse_events)
    for index, event in enumerate(regroup_events):
        for candidate_key in event.regroup_candidate_keys:
            candidate_object = _regroup_candidate_to_wir_object(candidate_key)
            state.objects[candidate_object.object_id] = candidate_object
        wir_event = regroup_event_to_wir_event(event, step_index=offset + index)
        state.events[wir_event.event_id] = wir_event
        wir_relation = _regroup_relation_to_wir_relation(event)
        state.relations[wir_relation.relation_id] = wir_relation

    return state


__all__ = [
    "CURRENT_VERSION",
    "KERNEL_OPERATOR_TYPES",
    "KERNEL_RELATION_TYPES",
    "KERNEL_TO_WIR_EVENT_TARGETS",
    "KERNEL_TO_WIR_GUARD_TARGETS",
    "KERNEL_TO_WIR_OBJECT_TARGETS",
    "KernelProjectionTarget",
    "KernelWirProjectionPlan",
    "build_kernel_guard_registry_spec",
    "build_kernel_operator_registry_spec",
    "build_kernel_projection_targets",
    "build_minimal_kernel_wir_state",
    "build_wir_kernel_projection_plan",
    "carrier_to_wir_object",
    "collapse_event_to_wir_event",
    "get_projection_target_names",
    "kernel_guard_to_wir_guard",
    "regroup_event_to_wir_event",
]
