"""Provisional type carriers and split boundary for 20.4a."""

from dataclasses import dataclass
from itertools import combinations
from typing import Dict, Tuple

from weilan.language_ingress.occurrence_carrier import (
    LANGUAGE_OCCURRENCE_CARRIER_TYPE,
    LanguageOccurrenceCarrier,
    TrajectorySignature,
    build_language_occurrence_carrier,
)
from weilan.language_ingress.symbolic_field_match import (
    CALIBRATION_PARAM_CROSS_MATCH_THRESHOLD,
    CALIBRATION_PARAM_INNER_MATCH_THRESHOLD,
    CALIBRATION_PARAM_SPLIT_DELTA_THRESHOLD,
    average_pair_score,
    symbolic_field_match,
)
from weilan.wir.relation import WirRelation

PROVISIONAL_TYPE_CARRIER_TYPE = "provisional_type_carrier"
INSTANCE_OF_WIR_RELATION_TYPE = "instance_of"


@dataclass(frozen=True)
class ProvisionalTypeCarrier:
    """A provisional type built from occurrence trajectory signatures."""

    type_id: str
    carrier_type: str
    surface_form: str
    accumulated_trajectory_signatures: Tuple[TrajectorySignature, ...]
    occurrence_refs: Tuple[str, ...]
    split_candidate: bool
    split_closed: bool
    child_type_refs: Tuple[str, ...]
    split_group_a_signature_refs: Tuple[str, ...] = ()
    split_group_b_signature_refs: Tuple[str, ...] = ()
    embedding_used: bool = False
    retrospective_relabeling_performed: bool = False
    semantic_role_competition_created: bool = False
    stable_semantic_memory_created: bool = False


@dataclass(frozen=True)
class TypeSplitDecision:
    """Symbolic split decision for a provisional type."""

    source_type_id: str
    signature_count: int
    split_candidate: bool
    inner_match: float
    cross_match: float
    split_delta: float
    group_a_signature_refs: Tuple[str, ...]
    group_b_signature_refs: Tuple[str, ...]
    child_type_refs: Tuple[str, ...]
    thresholds_marked_calibration_param: bool
    embedding_used: bool
    retrospective_relabeling_performed: bool


@dataclass(frozen=True)
class OccurrenceTypeIdentityChain:
    """20.4a sample chain and boundary evidence."""

    chain_id: str
    source_semantic_pressure_decision_merge_close_20_ready: bool
    occurrence_carriers: Tuple[LanguageOccurrenceCarrier, ...]
    parent_type: ProvisionalTypeCarrier
    child_types: Tuple[ProvisionalTypeCarrier, ...]
    instance_of_relations: Tuple[WirRelation, ...]
    split_decision: TypeSplitDecision
    forward_cutoff_assignment_blocked: bool
    new_occurrence_assigned_to_child_type: bool
    language_occurrence_carrier_created: bool
    provisional_type_carrier_created: bool
    instance_of_wir_relation_created: bool
    raw_trajectory_signature_recorded: bool
    symbolic_field_match_implemented: bool
    split_candidate_detection_implemented: bool
    split_closed_forward_cutoff_implemented: bool
    child_type_seed_created_after_split: bool
    occurrence_type_identity_chain_ready: bool


def build_instance_of_relation(
    *,
    occurrence: LanguageOccurrenceCarrier,
    type_ref: str,
    relation_id: str,
) -> WirRelation:
    """Create an occurrence -> provisional type WIR relation."""

    return WirRelation(
        relation_id=relation_id,
        relation_type=INSTANCE_OF_WIR_RELATION_TYPE,
        source_object_id=occurrence.occurrence_id,
        target_object_id=type_ref,
        strength=1.0,
        evidence=(occurrence.raw_trajectory_signature.signature_id,),
    )


def _cross_pairs(
    group_a: Tuple[TrajectorySignature, ...],
    group_b: Tuple[TrajectorySignature, ...],
) -> Tuple[Tuple[TrajectorySignature, TrajectorySignature], ...]:
    return tuple((left, right) for left in group_a for right in group_b)


def detect_split_candidate(
    *,
    type_carrier: ProvisionalTypeCarrier,
) -> TypeSplitDecision:
    """Detect a 2+2 symbolic split candidate without embedding."""

    signatures = type_carrier.accumulated_trajectory_signatures
    best_decision = TypeSplitDecision(
        source_type_id=type_carrier.type_id,
        signature_count=len(signatures),
        split_candidate=False,
        inner_match=0.0,
        cross_match=1.0,
        split_delta=0.0,
        group_a_signature_refs=(),
        group_b_signature_refs=(),
        child_type_refs=(),
        thresholds_marked_calibration_param=True,
        embedding_used=False,
        retrospective_relabeling_performed=False,
    )
    if len(signatures) < 4:
        return best_decision

    signature_by_id: Dict[str, TrajectorySignature] = {
        signature.signature_id: signature for signature in signatures
    }
    seen_partitions = set()
    for group_a_ids in combinations(tuple(signature_by_id.keys()), 2):
        group_a_id_set = frozenset(group_a_ids)
        group_b_ids = tuple(key for key in signature_by_id.keys() if key not in group_a_id_set)
        group_b_id_set = frozenset(group_b_ids)
        partition_key = frozenset((group_a_id_set, group_b_id_set))
        if partition_key in seen_partitions or len(group_b_ids) != 2:
            continue
        seen_partitions.add(partition_key)
        group_a = tuple(signature_by_id[key] for key in group_a_ids)
        group_b = tuple(signature_by_id[key] for key in group_b_ids)
        inner_a = symbolic_field_match(group_a[0], group_a[1]).weighted_score
        inner_b = symbolic_field_match(group_b[0], group_b[1]).weighted_score
        inner_match = min(inner_a, inner_b)
        cross_match = average_pair_score(_cross_pairs(group_a, group_b))
        split_delta = inner_match - cross_match
        split_candidate = bool(
            inner_match >= CALIBRATION_PARAM_INNER_MATCH_THRESHOLD
            and cross_match <= CALIBRATION_PARAM_CROSS_MATCH_THRESHOLD
            and split_delta >= CALIBRATION_PARAM_SPLIT_DELTA_THRESHOLD
        )
        if split_delta > best_decision.split_delta:
            child_type_refs = (
                f"{type_carrier.type_id}:child:0",
                f"{type_carrier.type_id}:child:1",
            ) if split_candidate else ()
            best_decision = TypeSplitDecision(
                source_type_id=type_carrier.type_id,
                signature_count=len(signatures),
                split_candidate=split_candidate,
                inner_match=inner_match,
                cross_match=cross_match,
                split_delta=split_delta,
                group_a_signature_refs=tuple(signature.signature_id for signature in group_a),
                group_b_signature_refs=tuple(signature.signature_id for signature in group_b),
                child_type_refs=child_type_refs,
                thresholds_marked_calibration_param=True,
                embedding_used=False,
                retrospective_relabeling_performed=False,
            )
    return best_decision


def apply_split_decision(
    *,
    parent: ProvisionalTypeCarrier,
    decision: TypeSplitDecision,
) -> Tuple[ProvisionalTypeCarrier, Tuple[ProvisionalTypeCarrier, ...]]:
    """Close parent for forward assignment and seed child type carriers."""

    if not decision.split_candidate:
        return parent, ()
    group_a_ids = frozenset(decision.group_a_signature_refs)
    group_b_ids = frozenset(decision.group_b_signature_refs)
    child_a_signatures = tuple(
        signature for signature in parent.accumulated_trajectory_signatures
        if signature.signature_id in group_a_ids
    )
    child_b_signatures = tuple(
        signature for signature in parent.accumulated_trajectory_signatures
        if signature.signature_id in group_b_ids
    )
    closed_parent = ProvisionalTypeCarrier(
        type_id=parent.type_id,
        carrier_type=parent.carrier_type,
        surface_form=parent.surface_form,
        accumulated_trajectory_signatures=parent.accumulated_trajectory_signatures,
        occurrence_refs=parent.occurrence_refs,
        split_candidate=True,
        split_closed=True,
        child_type_refs=decision.child_type_refs,
        split_group_a_signature_refs=decision.group_a_signature_refs,
        split_group_b_signature_refs=decision.group_b_signature_refs,
    )
    child_a = ProvisionalTypeCarrier(
        type_id=decision.child_type_refs[0],
        carrier_type=PROVISIONAL_TYPE_CARRIER_TYPE,
        surface_form=parent.surface_form,
        accumulated_trajectory_signatures=child_a_signatures,
        occurrence_refs=(),
        split_candidate=False,
        split_closed=False,
        child_type_refs=(),
    )
    child_b = ProvisionalTypeCarrier(
        type_id=decision.child_type_refs[1],
        carrier_type=PROVISIONAL_TYPE_CARRIER_TYPE,
        surface_form=parent.surface_form,
        accumulated_trajectory_signatures=child_b_signatures,
        occurrence_refs=(),
        split_candidate=False,
        split_closed=False,
        child_type_refs=(),
    )
    return closed_parent, (child_a, child_b)


def assign_after_forward_cutoff(
    *,
    occurrence: LanguageOccurrenceCarrier,
    parent: ProvisionalTypeCarrier,
    child_types: Tuple[ProvisionalTypeCarrier, ...],
) -> Tuple[bool, str]:
    """Block parent reassignment after split close and choose best child."""

    if not parent.split_closed or not child_types:
        return False, parent.type_id
    occurrence_signature = occurrence.raw_trajectory_signature
    child_scores = []
    for child in child_types:
        pairs = tuple(
            (occurrence_signature, signature)
            for signature in child.accumulated_trajectory_signatures
        )
        child_scores.append((average_pair_score(pairs), child.type_id))
    child_scores.sort(reverse=True)
    return True, child_scores[0][1]


def build_20_4a_sample_chain(
    *,
    source_semantic_pressure_decision_merge_close_20_ready: bool = True,
    chain_id: str = "occurrence_type_identity_chain_20_4a:sample",
) -> OccurrenceTypeIdentityChain:
    """Build the 20.4a apple split sample chain."""

    parent_type_id = "provisional_type:apple"
    rows = (
        ("sentence:apple_fruit_1:苹果水果很好吃", ("水果",), "span:apple_fruit_1"),
        ("sentence:apple_fruit_2:红苹果水果很甜", ("水果",), "span:apple_fruit_2"),
        ("sentence:apple_company_1:苹果公司发布新手机", ("公司",), "span:apple_company_1"),
        ("sentence:apple_company_2:苹果公司股价上涨", ("公司",), "span:apple_company_2"),
    )
    occurrences = tuple(
        build_language_occurrence_carrier(
            occurrence_id=f"occurrence:apple:{index}",
            surface_form="苹果",
            sentence_ref=sentence_ref,
            left_context=(),
            right_context=right_context,
            span_ref=span_ref,
            provisional_type_ref=parent_type_id,
        )
        for index, (sentence_ref, right_context, span_ref) in enumerate(rows)
    )
    parent = ProvisionalTypeCarrier(
        type_id=parent_type_id,
        carrier_type=PROVISIONAL_TYPE_CARRIER_TYPE,
        surface_form="苹果",
        accumulated_trajectory_signatures=tuple(
            occurrence.raw_trajectory_signature for occurrence in occurrences
        ),
        occurrence_refs=tuple(occurrence.occurrence_id for occurrence in occurrences),
        split_candidate=False,
        split_closed=False,
        child_type_refs=(),
    )
    relations = tuple(
        build_instance_of_relation(
            occurrence=occurrence,
            type_ref=parent.type_id,
            relation_id=f"relation:instance_of:{occurrence.occurrence_id}:{parent.type_id}",
        )
        for occurrence in occurrences
    )
    decision = detect_split_candidate(type_carrier=parent)
    closed_parent, child_types = apply_split_decision(parent=parent, decision=decision)
    new_occurrence = build_language_occurrence_carrier(
        occurrence_id="occurrence:apple:forward_cutoff_probe",
        surface_form="苹果",
        sentence_ref="sentence:apple_company_forward_probe",
        left_context=(),
        right_context=("公司", "新品"),
        span_ref="span:apple_company_forward_probe",
        provisional_type_ref=parent_type_id,
    )
    forward_cutoff_assignment_blocked, assigned_type_ref = assign_after_forward_cutoff(
        occurrence=new_occurrence,
        parent=closed_parent,
        child_types=child_types,
    )
    new_occurrence_assigned_to_child_type = bool(
        assigned_type_ref in closed_parent.child_type_refs
        and assigned_type_ref != closed_parent.type_id
    )
    ready = all((
        source_semantic_pressure_decision_merge_close_20_ready,
        bool(occurrences),
        all(occurrence.carrier_type == LANGUAGE_OCCURRENCE_CARRIER_TYPE for occurrence in occurrences),
        parent.carrier_type == PROVISIONAL_TYPE_CARRIER_TYPE,
        all(relation.relation_type == INSTANCE_OF_WIR_RELATION_TYPE for relation in relations),
        all(occurrence.raw_trajectory_signature.raw_context_features for occurrence in occurrences),
        decision.split_candidate,
        closed_parent.split_closed,
        bool(child_types),
        forward_cutoff_assignment_blocked,
        new_occurrence_assigned_to_child_type,
        decision.thresholds_marked_calibration_param,
        not decision.embedding_used,
        not decision.retrospective_relabeling_performed,
        not closed_parent.semantic_role_competition_created,
        not closed_parent.stable_semantic_memory_created,
    ))
    return OccurrenceTypeIdentityChain(
        chain_id=chain_id,
        source_semantic_pressure_decision_merge_close_20_ready=source_semantic_pressure_decision_merge_close_20_ready,
        occurrence_carriers=occurrences,
        parent_type=closed_parent,
        child_types=child_types,
        instance_of_relations=relations,
        split_decision=decision,
        forward_cutoff_assignment_blocked=forward_cutoff_assignment_blocked,
        new_occurrence_assigned_to_child_type=new_occurrence_assigned_to_child_type,
        language_occurrence_carrier_created=bool(occurrences),
        provisional_type_carrier_created=parent.carrier_type == PROVISIONAL_TYPE_CARRIER_TYPE,
        instance_of_wir_relation_created=bool(relations),
        raw_trajectory_signature_recorded=all(
            bool(occurrence.raw_trajectory_signature.raw_context_features)
            for occurrence in occurrences
        ),
        symbolic_field_match_implemented=True,
        split_candidate_detection_implemented=True,
        split_closed_forward_cutoff_implemented=forward_cutoff_assignment_blocked,
        child_type_seed_created_after_split=bool(child_types),
        occurrence_type_identity_chain_ready=ready,
    )


__all__ = [
    "INSTANCE_OF_WIR_RELATION_TYPE",
    "PROVISIONAL_TYPE_CARRIER_TYPE",
    "OccurrenceTypeIdentityChain",
    "ProvisionalTypeCarrier",
    "TypeSplitDecision",
    "apply_split_decision",
    "assign_after_forward_cutoff",
    "build_20_4a_sample_chain",
    "build_instance_of_relation",
    "detect_split_candidate",
]
