"""WIR-KERNEL-1.0: kernel to WIR projection framework.

This module declares the minimal boundary for translating kernel schemas into
WIR structures. WIR-KERNEL-1.0 does not run corpus, does not connect ports,
and does not implement full projection logic. It fixes the names, targets and
operator/guard registry that WIR-KERNEL-1.1 will make executable.
"""

from dataclasses import dataclass, field
from typing import Dict, Tuple, Type, Any

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseEvent
from weilan.kernel.regroup import RegroupEvent
from weilan.kernel.guards import ConservationGuard, VoidGuard
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation


CURRENT_VERSION = "WIR-KERNEL-1.0"

KERNEL_TO_WIR_OBJECT_TARGETS: Dict[str, str] = {
    "Carrier": "WirObject",
}

KERNEL_TO_WIR_EVENT_TARGETS: Dict[str, str] = {
    "CollapseEvent": "WirEvent",
    "RegroupEvent": "WirEvent",
}

KERNEL_TO_WIR_GUARD_TARGETS: Dict[str, str] = {
    "VoidGuard": "WirGuard",
    "ConservationGuard": "WirGuard",
}

KERNEL_OPERATOR_TYPES: Tuple[str, ...] = (
    "normalize",
    "compete",
    "collapse",
    "regroup",
)

KERNEL_RELATION_TYPES: Tuple[str, ...] = (
    "carried_by",
    "competes_with",
    "collapses_from",
    "regroups_into",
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
    implemented: bool = False


@dataclass
class KernelWirProjectionPlan:
    """WIR-KERNEL-1.0 projection plan.

    This object is a structural contract for the next step. It is deliberately
    declarative: conversion functions are implemented in WIR-KERNEL-1.1.
    """

    current_version: str = CURRENT_VERSION
    source_layer: str = "kernel"
    target_layer: str = "wir"
    projection_targets: Tuple[KernelProjectionTarget, ...] = ()
    operator_registry: Dict[str, WirOperator] = field(default_factory=dict)
    relation_types: Tuple[str, ...] = KERNEL_RELATION_TYPES
    corpus_loaded: bool = False
    port_connected: bool = False
    real_projection_implemented: bool = False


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
            output_object_types=("CompetitionField",),
            guard_refs=("kernel.void_blocked",),
            effect_type="pressure_readout",
        ),
        "kernel.collapse": WirOperator(
            operator_id="kernel.collapse",
            operator_type="collapse",
            input_object_types=("Carrier", "CompetitionField"),
            output_object_types=("CollapseEvent",),
            guard_refs=("kernel.total_q_conserved",),
            effect_type="discrete_release",
        ),
        "kernel.regroup": WirOperator(
            operator_id="kernel.regroup",
            operator_type="regroup",
            input_object_types=("CollapseEvent",),
            output_object_types=("RegroupEvent",),
            guard_refs=("kernel.void_blocked", "kernel.total_q_conserved"),
            effect_type="released_trace_recombination",
        ),
    }


def build_kernel_guard_registry_spec() -> Dict[str, WirGuard]:
    """Declare the minimal kernel guard registry for WIR."""

    return {
        "kernel.void_blocked": WirGuard(
            guard_id="kernel.void_blocked",
            guard_type="void_blocked",
            expected="candidate exposes carrier_key or signature",
            passed=False,
        ),
        "kernel.total_q_conserved": WirGuard(
            guard_id="kernel.total_q_conserved",
            guard_type="total_q_conserved",
            expected="sum(q) remains within ExistenceBudget epsilon",
            passed=False,
        ),
    }


def build_kernel_projection_targets() -> Tuple[KernelProjectionTarget, ...]:
    """Declare kernel schema objects that must become WIR structures."""

    return (
        KernelProjectionTarget(
            source_name="Carrier",
            target_name="WirObject",
            source_type=Carrier,
            target_type=WirObject,
            projection_kind="object",
        ),
        KernelProjectionTarget(
            source_name="CollapseEvent",
            target_name="WirEvent",
            source_type=CollapseEvent,
            target_type=WirEvent,
            projection_kind="event",
        ),
        KernelProjectionTarget(
            source_name="RegroupEvent",
            target_name="WirEvent",
            source_type=RegroupEvent,
            target_type=WirEvent,
            projection_kind="event",
        ),
        KernelProjectionTarget(
            source_name="VoidGuard",
            target_name="WirGuard",
            source_type=VoidGuard,
            target_type=WirGuard,
            projection_kind="guard",
        ),
        KernelProjectionTarget(
            source_name="ConservationGuard",
            target_name="WirGuard",
            source_type=ConservationGuard,
            target_type=WirGuard,
            projection_kind="guard",
        ),
    )


def build_wir_kernel_projection_plan() -> KernelWirProjectionPlan:
    """Build the WIR-KERNEL-1.0 declarative projection plan."""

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
    "build_wir_kernel_projection_plan",
    "get_projection_target_names",
]
