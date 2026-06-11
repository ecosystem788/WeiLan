"""DynamicEdgeEvidence for 20.4c WIR trajectory projection.

Dynamic edges are projection evidence derived from raw trajectory observations.
They are not stored in kernel internals and do not create semantic relations.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.language_ingress.multi_step_kernel_run import RawKernelTrajectoryBundle

DYNAMIC_EDGE_EVIDENCE_20_4C_VERSION = "DYNAMIC-EDGE-EVIDENCE-20.4c"
DYNAMIC_EDGE_TYPES = ("support_on", "pressure_on", "trace_on", "holder_succession")


@dataclass(frozen=True)
class DynamicEdgeEvidence:
    """Projected dynamic edge evidence."""

    edge_id: str
    source_carrier_key: str
    target_carrier_key: str
    edge_type: str
    edge_score: float
    step_range: Tuple[int, int]
    source_trajectory_bundle_ref: str
    derived_at_projection_layer: bool
    kernel_internal_state: bool = False
    semantic_relation_created: bool = False


def derive_dynamic_edge_evidence(
    trajectory: RawKernelTrajectoryBundle,
) -> Tuple[DynamicEdgeEvidence, ...]:
    """Derive holder, pressure, and support edges from raw trajectory."""

    edges = []
    holder_history = trajectory.holder_history
    for index in range(1, len(holder_history)):
        previous = holder_history[index - 1]
        current = holder_history[index]
        edges.append(
            DynamicEdgeEvidence(
                edge_id=f"{trajectory.trajectory_bundle_id}:edge:holder_succession:{index}",
                source_carrier_key=previous.holder_key,
                target_carrier_key=current.holder_key,
                edge_type="holder_succession",
                edge_score=1.0 if previous.holder_key == current.holder_key else 0.75,
                step_range=(previous.step_index, current.step_index),
                source_trajectory_bundle_ref=trajectory.trajectory_bundle_id,
                derived_at_projection_layer=True,
            )
        )
    holder_by_step = {entry.step_index: entry.holder_key for entry in holder_history}
    for snapshot in trajectory.pressure_snapshots:
        source_key = holder_by_step.get(snapshot.step_index - 1) or f"pressure_field:{snapshot.step_index}"
        edges.append(
            DynamicEdgeEvidence(
                edge_id=f"{trajectory.trajectory_bundle_id}:edge:pressure_on:{snapshot.step_index}:{snapshot.carrier_key}",
                source_carrier_key=source_key,
                target_carrier_key=snapshot.carrier_key,
                edge_type="pressure_on",
                edge_score=snapshot.pressure_score,
                step_range=(snapshot.step_index, snapshot.step_index),
                source_trajectory_bundle_ref=trajectory.trajectory_bundle_id,
                derived_at_projection_layer=True,
            )
        )
    for snapshot in trajectory.support_snapshots:
        edges.append(
            DynamicEdgeEvidence(
                edge_id=f"{trajectory.trajectory_bundle_id}:edge:support_on:{snapshot.step_index}:{snapshot.support_type}:{snapshot.target_key}",
                source_carrier_key=snapshot.source_key,
                target_carrier_key=snapshot.target_key,
                edge_type="support_on",
                edge_score=snapshot.support_score,
                step_range=(snapshot.step_index, snapshot.step_index),
                source_trajectory_bundle_ref=trajectory.trajectory_bundle_id,
                derived_at_projection_layer=True,
            )
        )
    return tuple(edges)


__all__ = [
    "DYNAMIC_EDGE_EVIDENCE_20_4C_VERSION",
    "DYNAMIC_EDGE_TYPES",
    "DynamicEdgeEvidence",
    "derive_dynamic_edge_evidence",
]
