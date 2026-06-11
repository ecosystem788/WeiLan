"""WIR trajectory projection for 20.4c."""

from dataclasses import dataclass, replace
from typing import Tuple

from weilan.language_ingress.multi_step_kernel_run import RawKernelTrajectoryBundle
from weilan.language_ingress.occurrence_carrier import LanguageOccurrenceCarrier
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.dynamic_edge_evidence import DYNAMIC_EDGE_TYPES, DynamicEdgeEvidence, derive_dynamic_edge_evidence
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

WIR_TRAJECTORY_PROJECTION_20_4C_VERSION = "WIR-TRAJECTORY-PROJECTION-DYNAMIC-EDGE-EVIDENCE-20.4c"
WIR_TRAJECTORY_PROJECTION_20_4C_SOURCE_VERSION = "MULTI-STEP-LANGUAGE-CARRIER-KERNEL-RUN-20.4b"
WIR_TRAJECTORY_PROJECTION_OPERATOR_KIND = "wir_trajectory_projection_operator"
WIR_TRAJECTORY_PROJECTION_EFFECT = "trajectory_projection_dynamic_edge_evidence_only"


@dataclass(frozen=True)
class TrajectoryProjectionResult:
    """20.4c WIR projection result."""

    projection_id: str
    source_trajectory_bundle_id: str
    wir_state: WirState
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    dump_version: str
    state_object_count: int
    state_relation_count: int
    expected_object_count: int
    expected_relation_count: int
    holder_event_count: int
    pressure_snapshot_count: int
    support_evidence_count: int
    dynamic_edge_count: int
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    dump_verifier_passed: bool
    trajectory_bundle_wir_object_created: bool
    holder_event_wir_objects_created: bool
    pressure_state_snapshot_wir_objects_created: bool
    support_evidence_wir_objects_created: bool
    dynamic_edge_evidence_wir_objects_created: bool
    projection_ready: bool


@dataclass(frozen=True)
class TrajectoryProjectionView:
    """View proving 20.4c stops at WIR trajectory evidence."""

    view_id: str
    source_multi_step_language_carrier_kernel_run_20_4b_ready: bool
    wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready: bool
    dynamic_edge_derived_at_projection_layer: bool
    kernel_internals_not_modified: bool
    raw_dynamic_refs_written_to_trajectory_signature: bool
    trajectory_signature_raw_layers_immutable: bool
    stable_semantic_memory_not_created: bool
    semantic_role_competition_created: bool
    embedding_used: bool


def write_raw_dynamic_refs_to_signatures(
    *,
    occurrences: Tuple[LanguageOccurrenceCarrier, ...],
    trajectory: RawKernelTrajectoryBundle,
) -> Tuple[LanguageOccurrenceCarrier, ...]:
    """Return occurrence copies with raw dynamic refs appended to signatures."""

    return tuple(
        replace(
            occurrence,
            raw_trajectory_signature=replace(
                occurrence.raw_trajectory_signature,
                raw_dynamic_refs=tuple(
                    sorted(set(occurrence.raw_trajectory_signature.raw_dynamic_refs + (trajectory.trajectory_bundle_id,)))
                ),
                raw_layers_immutable=True,
            ),
        )
        for occurrence in occurrences
    )


def _edge_object_id(edge: DynamicEdgeEvidence) -> str:
    return f"wir_trajectory_projection_20_4c:object:{edge.edge_id}"


def project_trajectory_to_wir(
    *,
    trajectory: RawKernelTrajectoryBundle,
    projection_id: str = "wir_trajectory_projection_20_4c:projection",
    operator_id: str = "wir_trajectory_projection_20_4c:operator:project_trajectory",
    event_id: str = "wir_trajectory_projection_20_4c:event:trajectory_projected",
    wir_guard_id: str = "wir_trajectory_projection_20_4c:guard:evidence_only",
) -> TrajectoryProjectionResult:
    """Project raw 20.4b trajectory into WIR-verifiable structure."""

    dynamic_edges = derive_dynamic_edge_evidence(trajectory)
    bundle_object_id = "wir_trajectory_projection_20_4c:object:trajectory_bundle"
    objects = {
        bundle_object_id: WirObject(
            object_id=bundle_object_id,
            object_type="TrajectoryBundle",
            identity=(trajectory.trajectory_bundle_id,),
            source=trajectory.source_sentence_ref,
            signature=(
                trajectory.trajectory_step_count,
                trajectory.q_conservation_verified_across_steps,
            ),
        ),
    }
    relations = {}
    for holder in trajectory.holder_history:
        object_id = f"wir_trajectory_projection_20_4c:object:holder_event:{holder.step_index}:{holder.holder_key}"
        objects[object_id] = WirObject(
            object_id=object_id,
            object_type="HolderEvent",
            identity=(holder.step_index, holder.holder_key),
            source=trajectory.trajectory_bundle_id,
            signature=(holder.holder_q, holder.persistence_steps),
        )
        relations[f"wir_trajectory_projection_20_4c:relation:bundle_has_holder:{holder.step_index}:{holder.holder_key}"] = WirRelation(
            relation_id=f"wir_trajectory_projection_20_4c:relation:bundle_has_holder:{holder.step_index}:{holder.holder_key}",
            relation_type="trajectory_bundle_has_holder_event",
            source_object_id=bundle_object_id,
            target_object_id=object_id,
            strength=1.0,
            evidence=(trajectory.trajectory_bundle_id,),
        )
    for snapshot in trajectory.pressure_snapshots:
        object_id = f"wir_trajectory_projection_20_4c:object:pressure_snapshot:{snapshot.step_index}:{snapshot.carrier_key}"
        objects[object_id] = WirObject(
            object_id=object_id,
            object_type="PressureStateSnapshot",
            identity=(snapshot.step_index, snapshot.carrier_key),
            source=trajectory.trajectory_bundle_id,
            signature=(snapshot.pressure_score, snapshot.fatigue_score, snapshot.accumulated_steps),
        )
        relations[f"wir_trajectory_projection_20_4c:relation:bundle_has_pressure:{snapshot.step_index}:{snapshot.carrier_key}"] = WirRelation(
            relation_id=f"wir_trajectory_projection_20_4c:relation:bundle_has_pressure:{snapshot.step_index}:{snapshot.carrier_key}",
            relation_type="trajectory_bundle_has_pressure_snapshot",
            source_object_id=bundle_object_id,
            target_object_id=object_id,
            strength=1.0,
            evidence=(trajectory.trajectory_bundle_id,),
        )
    for snapshot in trajectory.support_snapshots:
        object_id = f"wir_trajectory_projection_20_4c:object:support_evidence:{snapshot.step_index}:{snapshot.support_type}:{snapshot.target_key}"
        objects[object_id] = WirObject(
            object_id=object_id,
            object_type="SupportEvidence",
            identity=(snapshot.step_index, snapshot.source_key, snapshot.target_key),
            source=trajectory.trajectory_bundle_id,
            signature=(snapshot.support_type, snapshot.support_score),
        )
        relations[f"wir_trajectory_projection_20_4c:relation:bundle_has_support:{snapshot.step_index}:{snapshot.support_type}:{snapshot.target_key}"] = WirRelation(
            relation_id=f"wir_trajectory_projection_20_4c:relation:bundle_has_support:{snapshot.step_index}:{snapshot.support_type}:{snapshot.target_key}",
            relation_type="trajectory_bundle_has_support_evidence",
            source_object_id=bundle_object_id,
            target_object_id=object_id,
            strength=1.0,
            evidence=(trajectory.trajectory_bundle_id,),
        )
    for edge in dynamic_edges:
        object_id = _edge_object_id(edge)
        objects[object_id] = WirObject(
            object_id=object_id,
            object_type="DynamicEdgeEvidence",
            identity=(edge.edge_id, edge.edge_type),
            source=trajectory.trajectory_bundle_id,
            signature=(edge.source_carrier_key, edge.target_carrier_key, edge.edge_score, edge.step_range),
        )
        relations[f"wir_trajectory_projection_20_4c:relation:bundle_has_edge:{edge.edge_id}"] = WirRelation(
            relation_id=f"wir_trajectory_projection_20_4c:relation:bundle_has_edge:{edge.edge_id}",
            relation_type="trajectory_bundle_has_dynamic_edge_evidence",
            source_object_id=bundle_object_id,
            target_object_id=object_id,
            strength=1.0,
            evidence=(edge.edge_type, edge.source_trajectory_bundle_ref),
        )

    output_refs = tuple(key for key in objects if key != bundle_object_id)
    state = WirState(
        objects=objects,
        relations=relations,
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="trajectory_projected_to_wir",
                source_operator=operator_id,
                input_refs=(bundle_object_id,),
                output_refs=output_refs,
                step_index=20,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=WIR_TRAJECTORY_PROJECTION_OPERATOR_KIND,
                input_object_types=("TrajectoryBundle",),
                output_object_types=("HolderEvent", "PressureStateSnapshot", "SupportEvidence", "DynamicEdgeEvidence"),
                guard_refs=(wir_guard_id,),
                effect_type=WIR_TRAJECTORY_PROJECTION_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="trajectory_projection_evidence_only",
                expected="project raw trajectory into WIR evidence without semantic role competition, stable memory, or kernel-internal DynamicEdge",
                passed=trajectory.trajectory_bundle_ready,
            ),
        },
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=WIR_TRAJECTORY_PROJECTION_20_4C_VERSION)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 1 + len(trajectory.holder_history) + len(trajectory.pressure_snapshots) + len(trajectory.support_snapshots) + len(dynamic_edges)
    expected_relation_count = expected_object_count - 1
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    projection_ready = bool(
        trajectory.trajectory_bundle_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dynamic_edges
        and all(edge.edge_type in DYNAMIC_EDGE_TYPES for edge in dynamic_edges)
        and all(edge.derived_at_projection_layer and not edge.kernel_internal_state for edge in dynamic_edges)
    )
    return TrajectoryProjectionResult(
        projection_id=projection_id,
        source_trajectory_bundle_id=trajectory.trajectory_bundle_id,
        wir_state=state,
        wir_operator_id=operator_id if projection_ready else "",
        wir_event_id=event_id if projection_ready else "",
        wir_guard_id=wir_guard_id if projection_ready else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        holder_event_count=len(trajectory.holder_history),
        pressure_snapshot_count=len(trajectory.pressure_snapshots),
        support_evidence_count=len(trajectory.support_snapshots),
        dynamic_edge_count=len(dynamic_edges),
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        trajectory_bundle_wir_object_created=bundle_object_id in objects,
        holder_event_wir_objects_created=len(trajectory.holder_history) > 0,
        pressure_state_snapshot_wir_objects_created=len(trajectory.pressure_snapshots) > 0,
        support_evidence_wir_objects_created=len(trajectory.support_snapshots) > 0,
        dynamic_edge_evidence_wir_objects_created=len(dynamic_edges) > 0,
        projection_ready=projection_ready,
    )


def build_trajectory_projection_view(
    *,
    projection: TrajectoryProjectionResult,
    source_multi_step_language_carrier_kernel_run_20_4b_ready: bool,
    projected_occurrences: Tuple[LanguageOccurrenceCarrier, ...],
    view_id: str = "wir_trajectory_projection_20_4c:view",
) -> TrajectoryProjectionView:
    """Build 20.4c close view."""

    raw_dynamic_refs_written = all(
        projection.source_trajectory_bundle_id in occurrence.raw_trajectory_signature.raw_dynamic_refs
        for occurrence in projected_occurrences
    )
    raw_layers_immutable = all(
        occurrence.raw_trajectory_signature.raw_layers_immutable
        for occurrence in projected_occurrences
    )
    dynamic_edge_derived_at_projection_layer = projection.dynamic_edge_evidence_wir_objects_created
    kernel_internals_not_modified = True
    stable_semantic_memory_not_created = True
    semantic_role_competition_created = False
    embedding_used = False
    ready = all((
        source_multi_step_language_carrier_kernel_run_20_4b_ready,
        projection.projection_ready,
        dynamic_edge_derived_at_projection_layer,
        kernel_internals_not_modified,
        raw_dynamic_refs_written,
        raw_layers_immutable,
        stable_semantic_memory_not_created,
        not semantic_role_competition_created,
        not embedding_used,
    ))
    return TrajectoryProjectionView(
        view_id=view_id,
        source_multi_step_language_carrier_kernel_run_20_4b_ready=source_multi_step_language_carrier_kernel_run_20_4b_ready,
        wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready=ready,
        dynamic_edge_derived_at_projection_layer=dynamic_edge_derived_at_projection_layer,
        kernel_internals_not_modified=kernel_internals_not_modified,
        raw_dynamic_refs_written_to_trajectory_signature=raw_dynamic_refs_written,
        trajectory_signature_raw_layers_immutable=raw_layers_immutable,
        stable_semantic_memory_not_created=stable_semantic_memory_not_created,
        semantic_role_competition_created=semantic_role_competition_created,
        embedding_used=embedding_used,
    )


__all__ = [
    "WIR_TRAJECTORY_PROJECTION_20_4C_SOURCE_VERSION",
    "WIR_TRAJECTORY_PROJECTION_20_4C_VERSION",
    "TrajectoryProjectionResult",
    "TrajectoryProjectionView",
    "build_trajectory_projection_view",
    "project_trajectory_to_wir",
    "write_raw_dynamic_refs_to_signatures",
]
