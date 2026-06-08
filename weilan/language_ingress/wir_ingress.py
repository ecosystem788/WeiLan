"""WIR admission for 18.2 language observation ingress.

18.2 admits the 18.1 LanguageObservationBundle as WIR structure only. It does
not create carriers, semantic objects, kernel traces, memory writes, runtime
execution, or output.
"""

from dataclasses import dataclass

from weilan.language_ingress.bundle import LanguageObservationBundle
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

WIR_LANGUAGE_INGRESS_18_2_VERSION = "WIR-LANGUAGE-INGRESS-18.2"
WIR_LANGUAGE_INGRESS_18_2_SOURCE_VERSION = "LANGUAGE-OBSERVATION-BUNDLE-18.1"
WIR_LANGUAGE_INGRESS_OPERATOR_KIND = "wir_language_ingress_operator"
WIR_LANGUAGE_INGRESS_EFFECT = "language_observation_admission_only"


@dataclass(frozen=True)
class WirLanguageIngressDefinition:
    """18.2 language observation admission definition."""

    definition_id: str
    source_bundle_id: str
    source_sensation_frame_id: str
    source_sensation_quantum_id: str
    source_payload_ref: str
    source_working_frame_language_slice_id: str
    tokenizer_span_offset_evidence_ref_id: str
    offset_lineage_ref: str
    provider_kind: str
    source_language_observation_bundle_18_1_ready: bool
    language_observation_wir_object_created: bool
    token_span_evidence_wir_object_created: bool
    optional_embedding_vector_slot_wir_object_created: bool
    optional_retrieval_candidate_slot_wir_object_created: bool
    optional_parser_slot_wir_object_created: bool
    optional_logprob_uncertainty_slot_wir_object_created: bool
    optional_embedding_vector_evidence_ref_wir_object_created: bool
    optional_retrieval_candidate_ref_wir_object_created: bool
    optional_parser_evidence_ref_wir_object_created: bool
    optional_logprob_uncertainty_ref_wir_object_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    carrier_object_created: bool
    semantic_object_created: bool
    language_derived_carriers_created: bool
    kernel_run_started: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    definition_ready: bool


@dataclass(frozen=True)
class WirLanguageIngressGuard:
    """Guard 18.2 to WIR observation admission only."""

    guard_id: str
    source_definition_id: str
    source_language_observation_bundle_18_1_ready: bool
    language_observation_admission_allowed: bool
    optional_slots_allowed: bool
    optional_evidence_refs_allowed: bool = False
    semantic_binding_allowed: bool = False
    semantic_attractor_allowed: bool = False
    carrier_creation_allowed: bool = False
    kernel_run_allowed: bool = False
    memory_write_allowed: bool = False
    runtime_execution_allowed: bool = False
    output_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class WirLanguageIngressDiff:
    """Verified WIR state/dump for 18.2 language ingress."""

    diff_id: str
    source_definition_id: str
    source_guard_id: str
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    language_observation_wir_object_id: str
    token_span_evidence_wir_object_id: str
    offset_lineage_wir_object_id: str
    language_ingress_boundary_wir_object_id: str
    dump_version: str
    state_object_count: int
    state_relation_count: int
    state_event_count: int
    state_operator_count: int
    state_guard_count: int
    expected_object_count: int
    expected_relation_count: int
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    dump_verifier_passed: bool
    raw_text_materialized: bool
    token_text_materialized: bool
    embedding_vector_materialized: bool
    parser_label_materialized: bool
    retrieval_result_materialized: bool
    carrier_object_created: bool
    semantic_object_created: bool
    wir_language_ingress_state_structurally_valid: bool
    diff_ready: bool


@dataclass(frozen=True)
class WirLanguageIngressView:
    """View proving 18.2 remains before carrier/kernel/semantic work."""

    view_id: str
    source_definition_id: str
    source_guard_id: str
    source_diff_id: str
    source_language_observation_bundle_18_1_ready: bool
    wir_language_ingress_ready: bool
    language_observation_wir_object_created: bool
    token_span_evidence_wir_object_created: bool
    offset_lineage_wir_relation_created: bool
    language_ingress_wir_event_created: bool
    language_ingress_guard_refs_present: bool
    wir_language_ingress_state_structurally_valid: bool
    wir_language_ingress_dump_verifier_passed: bool
    optional_embedding_vector_slot_wir_object_created: bool
    optional_retrieval_candidate_slot_wir_object_created: bool
    optional_parser_slot_wir_object_created: bool
    optional_logprob_uncertainty_slot_wir_object_created: bool
    optional_embedding_vector_evidence_ref_wir_object_created: bool
    optional_retrieval_candidate_ref_wir_object_created: bool
    optional_parser_evidence_ref_wir_object_created: bool
    optional_logprob_uncertainty_ref_wir_object_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    carrier_object_created: bool
    semantic_object_created: bool
    language_derived_carriers_created: bool
    kernel_run_started: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    wir_language_ingress_18_2_view_ready: bool


def build_wir_language_ingress_definition(
    *,
    bundle: LanguageObservationBundle,
    source_language_observation_bundle_18_1_ready: bool,
    definition_id: str = "wir_language_ingress_18_2:definition",
) -> WirLanguageIngressDefinition:
    """Define WIR language ingress from a verified observation bundle."""

    source_ready = bool(
        source_language_observation_bundle_18_1_ready
        and bundle.bundle_ready
        and bundle.language_observation_bundle_created
        and bundle.tokenizer_span_offset_evidence_ref_created
        and bundle.source.source_is_sensation_frame
        and bundle.source.source_working_frame_language_slice_ready
        and bundle.payload_ref_only
        and not bundle.optional_embedding_vector_evidence_ref_created
        and not bundle.optional_retrieval_candidate_ref_created
        and not bundle.optional_parser_evidence_ref_created
        and not bundle.optional_logprob_uncertainty_ref_created
        and not bundle.semantic_binding_created
        and not bundle.semantic_attractor_created
        and not bundle.memory_write_performed
        and not bundle.runtime_execution_started
        and not bundle.output_created
        and not bundle.wir_language_ingress_created
        and not bundle.language_derived_carriers_created
        and not bundle.kernel_run_started
    )
    optional_slots_ready = bool(
        bundle.optional_embedding_vector_evidence_slot_defined
        and bundle.optional_retrieval_candidate_slot_defined
        and bundle.optional_parser_evidence_slot_defined
        and bundle.optional_logprob_uncertainty_slot_defined
    )
    definition_ready = bool(source_ready and optional_slots_ready)
    return WirLanguageIngressDefinition(
        definition_id=definition_id,
        source_bundle_id=bundle.bundle_id,
        source_sensation_frame_id=bundle.source.source_sensation_frame_id,
        source_sensation_quantum_id=bundle.source.source_sensation_quantum_id,
        source_payload_ref=bundle.source.source_payload_ref,
        source_working_frame_language_slice_id=bundle.source.source_working_frame_language_slice_id,
        tokenizer_span_offset_evidence_ref_id=bundle.tokenizer_span_offset_evidence_ref.evidence_id,
        offset_lineage_ref=bundle.tokenizer_span_offset_evidence_ref.offset_lineage_ref,
        provider_kind=bundle.tokenizer_span_offset_evidence_ref.provider_kind,
        source_language_observation_bundle_18_1_ready=source_language_observation_bundle_18_1_ready,
        language_observation_wir_object_created=definition_ready,
        token_span_evidence_wir_object_created=definition_ready,
        optional_embedding_vector_slot_wir_object_created=definition_ready,
        optional_retrieval_candidate_slot_wir_object_created=definition_ready,
        optional_parser_slot_wir_object_created=definition_ready,
        optional_logprob_uncertainty_slot_wir_object_created=definition_ready,
        optional_embedding_vector_evidence_ref_wir_object_created=False,
        optional_retrieval_candidate_ref_wir_object_created=False,
        optional_parser_evidence_ref_wir_object_created=False,
        optional_logprob_uncertainty_ref_wir_object_created=False,
        semantic_binding_created=False,
        semantic_attractor_created=False,
        carrier_object_created=False,
        semantic_object_created=False,
        language_derived_carriers_created=False,
        kernel_run_started=False,
        memory_write_performed=False,
        runtime_execution_started=False,
        output_created=False,
        definition_ready=definition_ready,
    )


def build_wir_language_ingress_guard(
    *,
    definition: WirLanguageIngressDefinition,
    guard_id: str = "wir_language_ingress_18_2:guard:observation_only",
) -> WirLanguageIngressGuard:
    """Guard 18.2 to WIR observation admission only."""

    optional_slots_allowed = bool(
        definition.optional_embedding_vector_slot_wir_object_created
        and definition.optional_retrieval_candidate_slot_wir_object_created
        and definition.optional_parser_slot_wir_object_created
        and definition.optional_logprob_uncertainty_slot_wir_object_created
    )
    language_observation_admission_allowed = bool(
        definition.definition_ready
        and definition.source_language_observation_bundle_18_1_ready
        and definition.language_observation_wir_object_created
        and definition.token_span_evidence_wir_object_created
        and optional_slots_allowed
    )
    guard_passed = bool(
        language_observation_admission_allowed
        and not definition.optional_embedding_vector_evidence_ref_wir_object_created
        and not definition.optional_retrieval_candidate_ref_wir_object_created
        and not definition.optional_parser_evidence_ref_wir_object_created
        and not definition.optional_logprob_uncertainty_ref_wir_object_created
        and not definition.semantic_binding_created
        and not definition.semantic_attractor_created
        and not definition.carrier_object_created
        and not definition.semantic_object_created
        and not definition.language_derived_carriers_created
        and not definition.kernel_run_started
        and not definition.memory_write_performed
        and not definition.runtime_execution_started
        and not definition.output_created
    )
    return WirLanguageIngressGuard(
        guard_id=guard_id,
        source_definition_id=definition.definition_id,
        source_language_observation_bundle_18_1_ready=definition.source_language_observation_bundle_18_1_ready,
        language_observation_admission_allowed=language_observation_admission_allowed,
        optional_slots_allowed=optional_slots_allowed,
        optional_evidence_refs_allowed=False,
        semantic_binding_allowed=False,
        semantic_attractor_allowed=False,
        carrier_creation_allowed=False,
        kernel_run_allowed=False,
        memory_write_allowed=False,
        runtime_execution_allowed=False,
        output_allowed=False,
        guard_passed=guard_passed,
    )


def _build_wir_language_ingress_state(
    *,
    definition: WirLanguageIngressDefinition,
    guard: WirLanguageIngressGuard,
    operator_id: str,
    event_id: str,
    wir_guard_id: str,
) -> WirState:
    language_observation_object_id = "wir_language_ingress_18_2:object:language_observation_bundle"
    sensation_source_object_id = "wir_language_ingress_18_2:object:language_sensation_source"
    token_span_evidence_object_id = "wir_language_ingress_18_2:object:token_span_offset_evidence_ref"
    offset_lineage_object_id = "wir_language_ingress_18_2:object:offset_lineage_ref"
    provider_object_id = "wir_language_ingress_18_2:object:observation_provider_ref"
    ingress_boundary_object_id = "wir_language_ingress_18_2:object:language_ingress_boundary"
    embedding_slot_object_id = "wir_language_ingress_18_2:object:embedding_evidence_slot"
    retrieval_slot_object_id = "wir_language_ingress_18_2:object:retrieval_candidate_slot"
    parser_slot_object_id = "wir_language_ingress_18_2:object:parser_evidence_slot"
    logprob_slot_object_id = "wir_language_ingress_18_2:object:logprob_uncertainty_slot"
    return WirState(
        objects={
            language_observation_object_id: WirObject(
                object_id=language_observation_object_id,
                object_type="LanguageObservationBundle",
                identity=(definition.source_bundle_id,),
                source=definition.definition_id,
                signature=(definition.source_payload_ref, definition.tokenizer_span_offset_evidence_ref_id),
            ),
            sensation_source_object_id: WirObject(
                object_id=sensation_source_object_id,
                object_type="LanguageSensationSource",
                identity=(definition.source_sensation_frame_id, definition.source_sensation_quantum_id),
                source=definition.source_working_frame_language_slice_id,
                signature=(definition.source_payload_ref,),
            ),
            token_span_evidence_object_id: WirObject(
                object_id=token_span_evidence_object_id,
                object_type="TokenSpanOffsetEvidenceRef",
                identity=(definition.tokenizer_span_offset_evidence_ref_id,),
                source=definition.source_bundle_id,
                signature=(definition.offset_lineage_ref, "payload_ref_only"),
            ),
            offset_lineage_object_id: WirObject(
                object_id=offset_lineage_object_id,
                object_type="OffsetLineageRef",
                identity=(definition.offset_lineage_ref,),
                source=definition.tokenizer_span_offset_evidence_ref_id,
                signature=("offset_lineage_ref_only",),
            ),
            provider_object_id: WirObject(
                object_id=provider_object_id,
                object_type="ObservationProviderRef",
                identity=(definition.provider_kind,),
                source=definition.tokenizer_span_offset_evidence_ref_id,
                signature=("provider_ref_only",),
            ),
            ingress_boundary_object_id: WirObject(
                object_id=ingress_boundary_object_id,
                object_type="LanguageIngressBoundary",
                identity=(definition.definition_id,),
                source=definition.source_bundle_id,
                signature=("observation_admission_only",),
            ),
            embedding_slot_object_id: WirObject(
                object_id=embedding_slot_object_id,
                object_type="EmbeddingEvidenceSlot",
                identity=("optional_embedding_vector_evidence_slot",),
                source=definition.source_bundle_id,
                signature=("slot_defined_no_evidence_ref",),
            ),
            retrieval_slot_object_id: WirObject(
                object_id=retrieval_slot_object_id,
                object_type="RetrievalCandidateSlot",
                identity=("optional_retrieval_candidate_slot",),
                source=definition.source_bundle_id,
                signature=("slot_defined_no_evidence_ref",),
            ),
            parser_slot_object_id: WirObject(
                object_id=parser_slot_object_id,
                object_type="ParserEvidenceSlot",
                identity=("optional_parser_evidence_slot",),
                source=definition.source_bundle_id,
                signature=("slot_defined_no_evidence_ref",),
            ),
            logprob_slot_object_id: WirObject(
                object_id=logprob_slot_object_id,
                object_type="LogprobUncertaintySlot",
                identity=("optional_logprob_uncertainty_slot",),
                source=definition.source_bundle_id,
                signature=("slot_defined_no_evidence_ref",),
            ),
        },
        relations={
            "wir_language_ingress_18_2:relation:observation_sources_sensation": WirRelation(
                relation_id="wir_language_ingress_18_2:relation:observation_sources_sensation",
                relation_type="language_observation_sources_sensation",
                source_object_id=language_observation_object_id,
                target_object_id=sensation_source_object_id,
                strength=1.0,
                evidence=(definition.source_sensation_frame_id, definition.source_sensation_quantum_id),
            ),
            "wir_language_ingress_18_2:relation:observation_has_token_span_evidence": WirRelation(
                relation_id="wir_language_ingress_18_2:relation:observation_has_token_span_evidence",
                relation_type="language_observation_has_token_span_offset_evidence",
                source_object_id=language_observation_object_id,
                target_object_id=token_span_evidence_object_id,
                strength=1.0,
                evidence=(definition.tokenizer_span_offset_evidence_ref_id,),
            ),
            "wir_language_ingress_18_2:relation:token_span_has_offset_lineage": WirRelation(
                relation_id="wir_language_ingress_18_2:relation:token_span_has_offset_lineage",
                relation_type="token_span_evidence_has_offset_lineage",
                source_object_id=token_span_evidence_object_id,
                target_object_id=offset_lineage_object_id,
                strength=1.0,
                evidence=(definition.offset_lineage_ref,),
            ),
            "wir_language_ingress_18_2:relation:token_span_from_provider": WirRelation(
                relation_id="wir_language_ingress_18_2:relation:token_span_from_provider",
                relation_type="token_span_evidence_from_provider",
                source_object_id=token_span_evidence_object_id,
                target_object_id=provider_object_id,
                strength=1.0,
                evidence=(definition.provider_kind,),
            ),
            "wir_language_ingress_18_2:relation:observation_admitted_by_boundary": WirRelation(
                relation_id="wir_language_ingress_18_2:relation:observation_admitted_by_boundary",
                relation_type="language_observation_admitted_by_boundary",
                source_object_id=language_observation_object_id,
                target_object_id=ingress_boundary_object_id,
                strength=1.0,
                evidence=(definition.definition_id,),
            ),
            "wir_language_ingress_18_2:relation:boundary_defines_embedding_slot": WirRelation(
                relation_id="wir_language_ingress_18_2:relation:boundary_defines_embedding_slot",
                relation_type="language_ingress_boundary_defines_optional_evidence_slot",
                source_object_id=ingress_boundary_object_id,
                target_object_id=embedding_slot_object_id,
                strength=1.0,
                evidence=("embedding_slot_defined",),
            ),
            "wir_language_ingress_18_2:relation:boundary_defines_retrieval_slot": WirRelation(
                relation_id="wir_language_ingress_18_2:relation:boundary_defines_retrieval_slot",
                relation_type="language_ingress_boundary_defines_optional_evidence_slot",
                source_object_id=ingress_boundary_object_id,
                target_object_id=retrieval_slot_object_id,
                strength=1.0,
                evidence=("retrieval_slot_defined",),
            ),
            "wir_language_ingress_18_2:relation:boundary_defines_parser_slot": WirRelation(
                relation_id="wir_language_ingress_18_2:relation:boundary_defines_parser_slot",
                relation_type="language_ingress_boundary_defines_optional_evidence_slot",
                source_object_id=ingress_boundary_object_id,
                target_object_id=parser_slot_object_id,
                strength=1.0,
                evidence=("parser_slot_defined",),
            ),
            "wir_language_ingress_18_2:relation:boundary_defines_logprob_slot": WirRelation(
                relation_id="wir_language_ingress_18_2:relation:boundary_defines_logprob_slot",
                relation_type="language_ingress_boundary_defines_optional_evidence_slot",
                source_object_id=ingress_boundary_object_id,
                target_object_id=logprob_slot_object_id,
                strength=1.0,
                evidence=("logprob_slot_defined",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="language_observation_ingressed",
                source_operator=operator_id,
                input_refs=(language_observation_object_id,),
                output_refs=(
                    sensation_source_object_id,
                    token_span_evidence_object_id,
                    offset_lineage_object_id,
                    provider_object_id,
                    ingress_boundary_object_id,
                    embedding_slot_object_id,
                    retrieval_slot_object_id,
                    parser_slot_object_id,
                    logprob_slot_object_id,
                ),
                step_index=18,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=WIR_LANGUAGE_INGRESS_OPERATOR_KIND,
                input_object_types=("LanguageObservationBundle",),
                output_object_types=(
                    "LanguageSensationSource",
                    "TokenSpanOffsetEvidenceRef",
                    "OffsetLineageRef",
                    "ObservationProviderRef",
                    "LanguageIngressBoundary",
                    "EmbeddingEvidenceSlot",
                    "RetrievalCandidateSlot",
                    "ParserEvidenceSlot",
                    "LogprobUncertaintySlot",
                ),
                guard_refs=(wir_guard_id,),
                effect_type=WIR_LANGUAGE_INGRESS_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="wir_language_ingress_observation_only",
                expected="admit language observation as WIR structure without semantic binding, carrier creation, kernel run, memory write, runtime execution, or output",
                passed=guard.guard_passed,
            ),
        },
    )


def _forbidden_object_type_created(state: WirState, prefixes: tuple[str, ...]) -> bool:
    return any(
        getattr(item, "object_type", "").startswith(prefixes)
        for item in state.objects.values()
    )


def build_wir_language_ingress_diff(
    *,
    definition: WirLanguageIngressDefinition,
    guard: WirLanguageIngressGuard,
    diff_id: str = "wir_language_ingress_18_2:diff",
    operator_id: str = "wir_language_ingress_18_2:operator:language_ingress",
    event_id: str = "wir_language_ingress_18_2:event:language_observation_ingressed",
    wir_guard_id: str = "wir_language_ingress_18_2:guard:observation_only",
    dump_version: str = WIR_LANGUAGE_INGRESS_18_2_VERSION,
) -> WirLanguageIngressDiff:
    """Build and verify the 18.2 WIR language ingress state/dump."""

    state = _build_wir_language_ingress_state(
        definition=definition,
        guard=guard,
        operator_id=operator_id,
        event_id=event_id,
        wir_guard_id=wir_guard_id,
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=dump_version)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 10
    expected_relation_count = 9
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    carrier_object_created = _forbidden_object_type_created(state, ("Carrier", "KernelCarrier"))
    semantic_object_created = _forbidden_object_type_created(state, ("Semantic",))
    raw_text_materialized = False
    token_text_materialized = False
    embedding_vector_materialized = False
    parser_label_materialized = False
    retrieval_result_materialized = False
    wir_language_ingress_state_structurally_valid = bool(
        definition.definition_ready
        and guard.guard_passed
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
        and not carrier_object_created
        and not semantic_object_created
        and not raw_text_materialized
        and not token_text_materialized
        and not embedding_vector_materialized
        and not parser_label_materialized
        and not retrieval_result_materialized
    )
    return WirLanguageIngressDiff(
        diff_id=diff_id,
        source_definition_id=definition.definition_id,
        source_guard_id=guard.guard_id,
        wir_operator_id=operator_id if wir_language_ingress_state_structurally_valid else "",
        wir_event_id=event_id if wir_language_ingress_state_structurally_valid else "",
        wir_guard_id=wir_guard_id if wir_language_ingress_state_structurally_valid else "",
        language_observation_wir_object_id="wir_language_ingress_18_2:object:language_observation_bundle"
        if wir_language_ingress_state_structurally_valid else "",
        token_span_evidence_wir_object_id="wir_language_ingress_18_2:object:token_span_offset_evidence_ref"
        if wir_language_ingress_state_structurally_valid else "",
        offset_lineage_wir_object_id="wir_language_ingress_18_2:object:offset_lineage_ref"
        if wir_language_ingress_state_structurally_valid else "",
        language_ingress_boundary_wir_object_id="wir_language_ingress_18_2:object:language_ingress_boundary"
        if wir_language_ingress_state_structurally_valid else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        state_event_count=state_result["event_count"],
        state_operator_count=state_result["operator_count"],
        state_guard_count=state_result["guard_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        raw_text_materialized=raw_text_materialized,
        token_text_materialized=token_text_materialized,
        embedding_vector_materialized=embedding_vector_materialized,
        parser_label_materialized=parser_label_materialized,
        retrieval_result_materialized=retrieval_result_materialized,
        carrier_object_created=carrier_object_created,
        semantic_object_created=semantic_object_created,
        wir_language_ingress_state_structurally_valid=wir_language_ingress_state_structurally_valid,
        diff_ready=wir_language_ingress_state_structurally_valid,
    )


def build_wir_language_ingress_view(
    *,
    definition: WirLanguageIngressDefinition,
    guard: WirLanguageIngressGuard,
    diff: WirLanguageIngressDiff,
    view_id: str = "wir_language_ingress_18_2:view",
) -> WirLanguageIngressView:
    """Build 18.2 view evidence."""

    offset_lineage_wir_relation_created = diff.diff_ready and bool(definition.offset_lineage_ref)
    language_ingress_wir_event_created = bool(diff.wir_event_id)
    language_ingress_guard_refs_present = bool(diff.wir_guard_id and diff.wir_operator_id)
    wir_language_ingress_ready = bool(
        definition.definition_ready
        and guard.guard_passed
        and diff.diff_ready
        and definition.source_language_observation_bundle_18_1_ready
        and definition.language_observation_wir_object_created
        and definition.token_span_evidence_wir_object_created
        and offset_lineage_wir_relation_created
        and language_ingress_wir_event_created
        and language_ingress_guard_refs_present
        and diff.wir_language_ingress_state_structurally_valid
        and diff.dump_verifier_passed
        and not definition.optional_embedding_vector_evidence_ref_wir_object_created
        and not definition.optional_retrieval_candidate_ref_wir_object_created
        and not definition.optional_parser_evidence_ref_wir_object_created
        and not definition.optional_logprob_uncertainty_ref_wir_object_created
        and not definition.semantic_binding_created
        and not definition.semantic_attractor_created
        and not definition.carrier_object_created
        and not definition.semantic_object_created
        and not definition.language_derived_carriers_created
        and not definition.kernel_run_started
        and not definition.memory_write_performed
        and not definition.runtime_execution_started
        and not definition.output_created
    )
    return WirLanguageIngressView(
        view_id=view_id,
        source_definition_id=definition.definition_id,
        source_guard_id=guard.guard_id,
        source_diff_id=diff.diff_id,
        source_language_observation_bundle_18_1_ready=definition.source_language_observation_bundle_18_1_ready,
        wir_language_ingress_ready=wir_language_ingress_ready,
        language_observation_wir_object_created=definition.language_observation_wir_object_created,
        token_span_evidence_wir_object_created=definition.token_span_evidence_wir_object_created,
        offset_lineage_wir_relation_created=offset_lineage_wir_relation_created,
        language_ingress_wir_event_created=language_ingress_wir_event_created,
        language_ingress_guard_refs_present=language_ingress_guard_refs_present,
        wir_language_ingress_state_structurally_valid=diff.wir_language_ingress_state_structurally_valid,
        wir_language_ingress_dump_verifier_passed=diff.dump_verifier_passed,
        optional_embedding_vector_slot_wir_object_created=definition.optional_embedding_vector_slot_wir_object_created,
        optional_retrieval_candidate_slot_wir_object_created=definition.optional_retrieval_candidate_slot_wir_object_created,
        optional_parser_slot_wir_object_created=definition.optional_parser_slot_wir_object_created,
        optional_logprob_uncertainty_slot_wir_object_created=definition.optional_logprob_uncertainty_slot_wir_object_created,
        optional_embedding_vector_evidence_ref_wir_object_created=definition.optional_embedding_vector_evidence_ref_wir_object_created,
        optional_retrieval_candidate_ref_wir_object_created=definition.optional_retrieval_candidate_ref_wir_object_created,
        optional_parser_evidence_ref_wir_object_created=definition.optional_parser_evidence_ref_wir_object_created,
        optional_logprob_uncertainty_ref_wir_object_created=definition.optional_logprob_uncertainty_ref_wir_object_created,
        semantic_binding_created=definition.semantic_binding_created,
        semantic_attractor_created=definition.semantic_attractor_created,
        carrier_object_created=definition.carrier_object_created or diff.carrier_object_created,
        semantic_object_created=definition.semantic_object_created or diff.semantic_object_created,
        language_derived_carriers_created=definition.language_derived_carriers_created,
        kernel_run_started=definition.kernel_run_started,
        memory_write_performed=definition.memory_write_performed,
        runtime_execution_started=definition.runtime_execution_started,
        output_created=definition.output_created,
        wir_language_ingress_18_2_view_ready=wir_language_ingress_ready,
    )


__all__ = [
    "WIR_LANGUAGE_INGRESS_18_2_SOURCE_VERSION",
    "WIR_LANGUAGE_INGRESS_18_2_VERSION",
    "WIR_LANGUAGE_INGRESS_EFFECT",
    "WIR_LANGUAGE_INGRESS_OPERATOR_KIND",
    "WirLanguageIngressDefinition",
    "WirLanguageIngressDiff",
    "WirLanguageIngressGuard",
    "WirLanguageIngressView",
    "build_wir_language_ingress_definition",
    "build_wir_language_ingress_diff",
    "build_wir_language_ingress_guard",
    "build_wir_language_ingress_view",
]

