"""Language-derived carrier builder for 18.3.

18.3 converts verified WIR language ingress objects into kernel-compatible
Carrier objects. It does not run kernel dynamics and does not create semantic
identity, memory writes, runtime execution, or output.
"""

from dataclasses import dataclass
from typing import Dict, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.guards import ConservationGuard, VoidGuard
from weilan.language_ingress.wir_ingress import WirLanguageIngressDiff, WirLanguageIngressView

LANGUAGE_CARRIER_BUILDER_18_3_VERSION = "LANGUAGE-CARRIER-BUILDER-18.3"
LANGUAGE_CARRIER_BUILDER_18_3_SOURCE_VERSION = "WIR-LANGUAGE-INGRESS-18.2"

LANGUAGE_DERIVED_CARRIER_TYPE = "language_derived_carrier"


@dataclass(frozen=True)
class LanguageDerivedCarrierSet:
    """Kernel-compatible carrier set derived from verified WIR language ingress."""

    carrier_set_id: str
    source_wir_language_ingress_diff_id: str
    source_wir_language_ingress_event_id: str
    carriers: Tuple[Carrier, ...]
    total_q: float
    payload_ref_only: bool
    source_refs_present: bool
    carrier_count_gt_zero: bool
    q_initialization_mode: str
    optional_embedding_slot_preserved: bool
    embedding_evidence_ref_consumed: bool
    carrier_set_ready: bool


@dataclass(frozen=True)
class LanguageCarrierBuilderGuard:
    """Guard 18.3 carrier construction before kernel run."""

    guard_id: str
    source_carrier_set_id: str
    source_wir_language_ingress_18_2_ready: bool
    carrier_count_gt_zero: bool
    carrier_source_refs_present: bool
    carrier_q_normalized: bool
    carrier_q_conserved: bool
    carrier_payload_ref_only: bool
    carrier_raw_text_materialized: bool
    carrier_token_text_materialized: bool
    llm_label_used_as_semantic_identity: bool
    embedding_similarity_used_as_semantic_identity: bool
    language_carriers_treated_as_semantic_identity: bool
    stable_semantic_identity_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    semantic_deposition_proposal_created: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    kernel_run_started: bool
    guard_passed: bool


@dataclass(frozen=True)
class LanguageCarrierBuilderView:
    """View proving 18.3 created carriers only."""

    view_id: str
    source_carrier_set_id: str
    source_guard_id: str
    source_wir_language_ingress_18_2_ready: bool
    language_derived_carrier_builder_ready: bool
    language_derived_carrier_set_created: bool
    carrier_count: int
    carrier_count_gt_zero: bool
    carrier_source_refs_present: bool
    carrier_q_normalized: bool
    carrier_q_conserved: bool
    carrier_payload_ref_only: bool
    carrier_void_guard_passed: bool
    optional_embedding_slot_preserved: bool
    embedding_evidence_ref_consumed: bool
    carrier_raw_text_materialized: bool
    carrier_token_text_materialized: bool
    llm_label_used_as_semantic_identity: bool
    embedding_similarity_used_as_semantic_identity: bool
    language_carriers_treated_as_semantic_identity: bool
    stable_semantic_identity_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    semantic_deposition_proposal_created: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    kernel_run_started: bool
    kernel_trace_from_language_carriers_created: bool
    language_carrier_builder_18_3_view_ready: bool


def _carrier(
    *,
    carrier_key: str,
    q: float,
    source_ref: str,
    signature: Tuple[str, ...],
    relations: Tuple[str, ...],
) -> Carrier:
    return Carrier(
        carrier_key=carrier_key,
        carrier_type=LANGUAGE_DERIVED_CARRIER_TYPE,
        q=q,
        signature=signature,
        source_ref=source_ref,
        relations=relations,
        active=True,
    )


def build_language_derived_carrier_set(
    *,
    ingress_view: WirLanguageIngressView,
    ingress_diff: WirLanguageIngressDiff,
    carrier_set_id: str = "language_carrier_builder_18_3:carrier_set",
) -> LanguageDerivedCarrierSet:
    """Build kernel-compatible carriers from verified WIR language ingress refs."""

    source_ready = bool(
        ingress_view.wir_language_ingress_ready
        and ingress_view.wir_language_ingress_state_structurally_valid
        and ingress_diff.diff_ready
        and ingress_diff.wir_event_id
        and ingress_diff.language_observation_wir_object_id
        and ingress_diff.token_span_evidence_wir_object_id
        and ingress_diff.offset_lineage_wir_object_id
        and ingress_diff.language_ingress_boundary_wir_object_id
        and not ingress_view.optional_embedding_vector_evidence_ref_wir_object_created
        and not ingress_view.semantic_binding_created
        and not ingress_view.semantic_attractor_created
        and not ingress_view.carrier_object_created
        and not ingress_view.semantic_object_created
        and not ingress_view.kernel_run_started
    )
    source_refs = (
        ingress_diff.language_observation_wir_object_id,
        ingress_diff.token_span_evidence_wir_object_id,
        ingress_diff.offset_lineage_wir_object_id,
        ingress_diff.language_ingress_boundary_wir_object_id,
    )
    carrier_keys = (
        "language_carrier_18_3:language_sensation",
        "language_carrier_18_3:token_span_evidence",
        "language_carrier_18_3:offset_lineage",
        "language_carrier_18_3:provider_observation",
    )
    q_map = ExistenceBudget(total_q=1.0).normalize({key: 1.0 for key in carrier_keys})
    source_ref = ingress_diff.diff_id
    carriers = (
        _carrier(
            carrier_key=carrier_keys[0],
            q=q_map.get(carrier_keys[0], 0.0),
            source_ref=source_ref,
            signature=(source_refs[0], "payload_ref_only_language_sensation"),
            relations=("source:language_observation_wir_object", "evidence:token_span_offset"),
        ),
        _carrier(
            carrier_key=carrier_keys[1],
            q=q_map.get(carrier_keys[1], 0.0),
            source_ref=source_ref,
            signature=(source_refs[1], "token_span_offset_evidence_ref"),
            relations=("source:token_span_offset_evidence_wir_object", "lineage:offset_ref"),
        ),
        _carrier(
            carrier_key=carrier_keys[2],
            q=q_map.get(carrier_keys[2], 0.0),
            source_ref=source_ref,
            signature=(source_refs[2], "offset_lineage_ref"),
            relations=("source:offset_lineage_wir_object", "lineage:language_sensation"),
        ),
        _carrier(
            carrier_key=carrier_keys[3],
            q=q_map.get(carrier_keys[3], 0.0),
            source_ref=source_ref,
            signature=(source_refs[3], "language_ingress_boundary"),
            relations=("source:language_ingress_boundary_wir_object", "provider:mock_tokenizer"),
        ),
    )
    source_refs_present = all(carrier.source_ref and carrier.signature for carrier in carriers)
    payload_ref_only = True
    optional_embedding_slot_preserved = bool(ingress_view.optional_embedding_vector_slot_wir_object_created)
    embedding_evidence_ref_consumed = False
    carrier_set_ready = bool(
        source_ready
        and carriers
        and source_refs_present
        and payload_ref_only
        and optional_embedding_slot_preserved
        and not embedding_evidence_ref_consumed
    )
    return LanguageDerivedCarrierSet(
        carrier_set_id=carrier_set_id,
        source_wir_language_ingress_diff_id=ingress_diff.diff_id,
        source_wir_language_ingress_event_id=ingress_diff.wir_event_id,
        carriers=carriers if carrier_set_ready else (),
        total_q=1.0,
        payload_ref_only=payload_ref_only,
        source_refs_present=source_refs_present,
        carrier_count_gt_zero=bool(carriers),
        q_initialization_mode="uniform_conserved_existence_budget",
        optional_embedding_slot_preserved=optional_embedding_slot_preserved,
        embedding_evidence_ref_consumed=embedding_evidence_ref_consumed,
        carrier_set_ready=carrier_set_ready,
    )


def _q_map(carrier_set: LanguageDerivedCarrierSet) -> Dict[str, float]:
    return {
        carrier.carrier_key: carrier.q
        for carrier in carrier_set.carriers
        if carrier.active
    }


def build_language_carrier_builder_guard(
    *,
    carrier_set: LanguageDerivedCarrierSet,
    source_wir_language_ingress_18_2_ready: bool,
    guard_id: str = "language_carrier_builder_18_3:guard:carrier_only",
) -> LanguageCarrierBuilderGuard:
    """Guard 18.3 carrier construction before kernel run or semantics."""

    q_values = _q_map(carrier_set)
    carrier_q_conserved = ConservationGuard().check(q_values, total_q=carrier_set.total_q)
    carrier_q_normalized = bool(
        carrier_q_conserved
        and all(value > 0.0 for value in q_values.values())
    )
    carrier_void_guard_passed = all(VoidGuard().check(carrier) for carrier in carrier_set.carriers)
    carrier_raw_text_materialized = False
    carrier_token_text_materialized = False
    llm_label_used_as_semantic_identity = False
    embedding_similarity_used_as_semantic_identity = False
    language_carriers_treated_as_semantic_identity = False
    stable_semantic_identity_created = False
    semantic_binding_created = False
    semantic_attractor_created = False
    semantic_deposition_proposal_created = False
    memory_write_performed = False
    runtime_execution_started = False
    output_created = False
    kernel_run_started = False
    guard_passed = bool(
        source_wir_language_ingress_18_2_ready
        and carrier_set.carrier_set_ready
        and carrier_set.carrier_count_gt_zero
        and carrier_set.source_refs_present
        and carrier_q_normalized
        and carrier_q_conserved
        and carrier_set.payload_ref_only
        and carrier_void_guard_passed
        and not carrier_raw_text_materialized
        and not carrier_token_text_materialized
        and not llm_label_used_as_semantic_identity
        and not embedding_similarity_used_as_semantic_identity
        and not language_carriers_treated_as_semantic_identity
        and not stable_semantic_identity_created
        and not semantic_binding_created
        and not semantic_attractor_created
        and not semantic_deposition_proposal_created
        and not memory_write_performed
        and not runtime_execution_started
        and not output_created
        and not kernel_run_started
    )
    return LanguageCarrierBuilderGuard(
        guard_id=guard_id,
        source_carrier_set_id=carrier_set.carrier_set_id,
        source_wir_language_ingress_18_2_ready=source_wir_language_ingress_18_2_ready,
        carrier_count_gt_zero=carrier_set.carrier_count_gt_zero,
        carrier_source_refs_present=carrier_set.source_refs_present,
        carrier_q_normalized=carrier_q_normalized,
        carrier_q_conserved=carrier_q_conserved,
        carrier_payload_ref_only=carrier_set.payload_ref_only,
        carrier_raw_text_materialized=carrier_raw_text_materialized,
        carrier_token_text_materialized=carrier_token_text_materialized,
        llm_label_used_as_semantic_identity=llm_label_used_as_semantic_identity,
        embedding_similarity_used_as_semantic_identity=embedding_similarity_used_as_semantic_identity,
        language_carriers_treated_as_semantic_identity=language_carriers_treated_as_semantic_identity,
        stable_semantic_identity_created=stable_semantic_identity_created,
        semantic_binding_created=semantic_binding_created,
        semantic_attractor_created=semantic_attractor_created,
        semantic_deposition_proposal_created=semantic_deposition_proposal_created,
        memory_write_performed=memory_write_performed,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        kernel_run_started=kernel_run_started,
        guard_passed=guard_passed,
    )


def build_language_carrier_builder_view(
    *,
    carrier_set: LanguageDerivedCarrierSet,
    guard: LanguageCarrierBuilderGuard,
    view_id: str = "language_carrier_builder_18_3:view",
) -> LanguageCarrierBuilderView:
    """Build 18.3 view evidence."""

    carrier_void_guard_passed = all(VoidGuard().check(carrier) for carrier in carrier_set.carriers)
    kernel_trace_from_language_carriers_created = False
    ready = bool(
        guard.guard_passed
        and carrier_set.carrier_set_ready
        and guard.source_carrier_set_id == carrier_set.carrier_set_id
        and guard.carrier_count_gt_zero
        and guard.carrier_source_refs_present
        and guard.carrier_q_normalized
        and guard.carrier_q_conserved
        and guard.carrier_payload_ref_only
        and carrier_void_guard_passed
        and carrier_set.optional_embedding_slot_preserved
        and not carrier_set.embedding_evidence_ref_consumed
        and not guard.carrier_raw_text_materialized
        and not guard.carrier_token_text_materialized
        and not guard.llm_label_used_as_semantic_identity
        and not guard.embedding_similarity_used_as_semantic_identity
        and not guard.language_carriers_treated_as_semantic_identity
        and not guard.stable_semantic_identity_created
        and not guard.semantic_binding_created
        and not guard.semantic_attractor_created
        and not guard.semantic_deposition_proposal_created
        and not guard.memory_write_performed
        and not guard.runtime_execution_started
        and not guard.output_created
        and not guard.kernel_run_started
        and not kernel_trace_from_language_carriers_created
    )
    return LanguageCarrierBuilderView(
        view_id=view_id,
        source_carrier_set_id=carrier_set.carrier_set_id,
        source_guard_id=guard.guard_id,
        source_wir_language_ingress_18_2_ready=guard.source_wir_language_ingress_18_2_ready,
        language_derived_carrier_builder_ready=ready,
        language_derived_carrier_set_created=carrier_set.carrier_set_ready,
        carrier_count=len(carrier_set.carriers),
        carrier_count_gt_zero=guard.carrier_count_gt_zero,
        carrier_source_refs_present=guard.carrier_source_refs_present,
        carrier_q_normalized=guard.carrier_q_normalized,
        carrier_q_conserved=guard.carrier_q_conserved,
        carrier_payload_ref_only=guard.carrier_payload_ref_only,
        carrier_void_guard_passed=carrier_void_guard_passed,
        optional_embedding_slot_preserved=carrier_set.optional_embedding_slot_preserved,
        embedding_evidence_ref_consumed=carrier_set.embedding_evidence_ref_consumed,
        carrier_raw_text_materialized=guard.carrier_raw_text_materialized,
        carrier_token_text_materialized=guard.carrier_token_text_materialized,
        llm_label_used_as_semantic_identity=guard.llm_label_used_as_semantic_identity,
        embedding_similarity_used_as_semantic_identity=guard.embedding_similarity_used_as_semantic_identity,
        language_carriers_treated_as_semantic_identity=guard.language_carriers_treated_as_semantic_identity,
        stable_semantic_identity_created=guard.stable_semantic_identity_created,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        semantic_deposition_proposal_created=guard.semantic_deposition_proposal_created,
        memory_write_performed=guard.memory_write_performed,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        kernel_run_started=guard.kernel_run_started,
        kernel_trace_from_language_carriers_created=kernel_trace_from_language_carriers_created,
        language_carrier_builder_18_3_view_ready=ready,
    )


__all__ = [
    "LANGUAGE_CARRIER_BUILDER_18_3_SOURCE_VERSION",
    "LANGUAGE_CARRIER_BUILDER_18_3_VERSION",
    "LANGUAGE_DERIVED_CARRIER_TYPE",
    "LanguageCarrierBuilderGuard",
    "LanguageCarrierBuilderView",
    "LanguageDerivedCarrierSet",
    "build_language_carrier_builder_guard",
    "build_language_carrier_builder_view",
    "build_language_derived_carrier_set",
]

