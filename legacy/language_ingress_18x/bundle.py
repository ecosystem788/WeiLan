"""Language observation bundle for 18.1.

18.1 receives primitive language sensation from 18.0 and creates payload-ref-only
observation evidence. It does not admit anything into WIR, build carriers, run
kernel dynamics, create semantic bindings, write memory, or create output.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.percept_frame.frame import SLICE_KIND_LANGUAGE_INPUT

LANGUAGE_OBSERVATION_BUNDLE_18_1_VERSION = "LANGUAGE-OBSERVATION-BUNDLE-18.1"
LANGUAGE_OBSERVATION_BUNDLE_18_1_SOURCE_VERSION = "SENSATION-FRAME-18.0"

PROVIDER_KIND_MOCK_TOKENIZER = "mock_tokenizer"
EVIDENCE_KIND_TOKENIZER_SPAN_OFFSET = "tokenizer_span_offset_evidence_ref"
EVIDENCE_KIND_EMBEDDING_VECTOR = "embedding_vector_evidence_ref"
EVIDENCE_KIND_RETRIEVAL_CANDIDATE = "retrieval_candidate_evidence_ref"
EVIDENCE_KIND_PARSER = "parser_evidence_ref"
EVIDENCE_KIND_LOGPROB_UNCERTAINTY = "logprob_uncertainty_evidence_ref"


@dataclass(frozen=True)
class LanguageObservationSource:
    """Source boundary from 18.0 sensation to 18.1 observation."""

    source_id: str
    source_sensation_frame_id: str
    source_sensation_quantum_id: str
    source_payload_ref: str
    source_working_frame_language_slice_id: str
    source_working_frame_language_slice_kind: str
    source_working_frame_language_slice_ready: bool
    source_sensation_frame_reposition_18_0_ready: bool
    source_is_sensation_frame: bool = True
    source_payload_ref_only: bool = True
    raw_text_materialized: bool = False
    source_ready: bool = True


@dataclass(frozen=True)
class LanguageObservationEvidenceRef:
    """Payload-ref-only observation evidence reference."""

    evidence_id: str
    evidence_kind: str
    provider_kind: str
    source_payload_ref: str
    evidence_payload_ref: str
    offset_lineage_ref: str = ""
    token_count: int = 0
    span_count: int = 0
    payload_ref_only: bool = True
    raw_text_materialized: bool = False
    token_text_materialized: bool = False
    embedding_vector_materialized: bool = False
    parser_label_materialized: bool = False
    retrieval_result_materialized: bool = False
    evidence_ready: bool = True


@dataclass(frozen=True)
class LanguageObservationEvidenceSlot:
    """Defined optional evidence slot without a created provider result."""

    slot_id: str
    evidence_kind: str
    slot_defined: bool = True
    evidence_ref_created: bool = False


@dataclass(frozen=True)
class LanguageObservationBundle:
    """Observation bundle over a primitive language sensation."""

    bundle_id: str
    source: LanguageObservationSource
    tokenizer_span_offset_evidence_ref: LanguageObservationEvidenceRef
    optional_evidence_slots: Tuple[LanguageObservationEvidenceSlot, ...]
    payload_ref_only: bool
    language_observation_bundle_created: bool
    tokenizer_span_offset_evidence_ref_created: bool
    optional_embedding_vector_evidence_slot_defined: bool
    optional_embedding_vector_evidence_ref_created: bool
    optional_retrieval_candidate_slot_defined: bool
    optional_retrieval_candidate_ref_created: bool
    optional_parser_evidence_slot_defined: bool
    optional_parser_evidence_ref_created: bool
    optional_logprob_uncertainty_slot_defined: bool
    optional_logprob_uncertainty_ref_created: bool
    semantic_binding_created: bool = False
    semantic_attractor_created: bool = False
    memory_write_performed: bool = False
    runtime_execution_started: bool = False
    output_created: bool = False
    wir_language_ingress_created: bool = False
    language_derived_carriers_created: bool = False
    kernel_run_started: bool = False
    bundle_ready: bool = True


@dataclass(frozen=True)
class LanguageObservationBundleGuard:
    """Guard 18.1 as observation evidence only."""

    guard_id: str
    source_bundle_id: str
    source_is_sensation_frame: bool
    source_working_frame_language_slice_ready: bool
    tokenizer_span_offset_evidence_ref_created: bool
    payload_ref_only_design_preserved: bool
    optional_slots_defined_without_provider_results: bool
    raw_text_materialized: bool
    token_text_materialized: bool
    embedding_vector_materialized: bool
    parser_label_materialized: bool
    retrieval_result_materialized: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    wir_language_ingress_created: bool
    language_derived_carriers_created: bool
    kernel_run_started: bool
    guard_passed: bool


@dataclass(frozen=True)
class LanguageObservationBundleView:
    """View proving 18.1 stays before WIR ingress and kernel dynamics."""

    view_id: str
    source_bundle_id: str
    source_guard_id: str
    source_sensation_frame_reposition_18_0_ready: bool
    language_observation_bundle_ready: bool
    source_is_sensation_frame: bool
    source_working_frame_language_slice_ready: bool
    tokenizer_span_offset_evidence_ref_created: bool
    optional_embedding_vector_evidence_slot_defined: bool
    optional_embedding_vector_evidence_ref_created: bool
    optional_retrieval_candidate_slot_defined: bool
    optional_retrieval_candidate_ref_created: bool
    optional_parser_evidence_slot_defined: bool
    optional_parser_evidence_ref_created: bool
    optional_logprob_uncertainty_slot_defined: bool
    optional_logprob_uncertainty_ref_created: bool
    payload_ref_only_design_preserved: bool
    library_output_enters_sensation_frame: bool
    raw_text_materialized: bool
    token_text_materialized: bool
    embedding_vector_materialized: bool
    parser_label_materialized: bool
    retrieval_result_materialized: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    wir_language_ingress_created: bool
    language_derived_carriers_created: bool
    kernel_run_started: bool
    language_observation_bundle_18_1_view_ready: bool


def build_language_observation_source(
    *,
    source_sensation_frame_id: str,
    source_sensation_quantum_id: str,
    source_payload_ref: str,
    source_working_frame_language_slice_id: str,
    source_working_frame_language_slice_kind: str = SLICE_KIND_LANGUAGE_INPUT,
    source_working_frame_language_slice_ready: bool,
    source_sensation_frame_reposition_18_0_ready: bool,
    source_id: str = "language_observation_18_1:source:sensation_frame",
) -> LanguageObservationSource:
    """Build the 18.1 source boundary from the 18.0 sample."""

    source_ready = bool(
        source_sensation_frame_reposition_18_0_ready
        and source_sensation_frame_id
        and source_sensation_quantum_id
        and source_payload_ref
        and source_working_frame_language_slice_id
        and source_working_frame_language_slice_kind == SLICE_KIND_LANGUAGE_INPUT
        and source_working_frame_language_slice_ready
    )
    return LanguageObservationSource(
        source_id=source_id,
        source_sensation_frame_id=source_sensation_frame_id,
        source_sensation_quantum_id=source_sensation_quantum_id,
        source_payload_ref=source_payload_ref,
        source_working_frame_language_slice_id=source_working_frame_language_slice_id,
        source_working_frame_language_slice_kind=source_working_frame_language_slice_kind,
        source_working_frame_language_slice_ready=source_working_frame_language_slice_ready,
        source_sensation_frame_reposition_18_0_ready=source_sensation_frame_reposition_18_0_ready,
        source_is_sensation_frame=True,
        source_payload_ref_only=True,
        raw_text_materialized=False,
        source_ready=source_ready,
    )


def build_mock_tokenizer_span_offset_evidence_ref(
    *,
    source: LanguageObservationSource,
    evidence_id: str = "language_observation_18_1:evidence:mock_tokenizer_span_offset",
    evidence_payload_ref: str = "payload:evidence:mock_tokenizer_span_offset",
    offset_lineage_ref: str = "payload:evidence:mock_offset_lineage",
    token_count: int = 3,
    span_count: int = 3,
) -> LanguageObservationEvidenceRef:
    """Build a mock tokenizer/span/offset evidence ref without token text."""

    payload_ref_only = bool(
        source.source_ready
        and evidence_payload_ref
        and offset_lineage_ref
        and token_count > 0
        and span_count > 0
    )
    evidence_ready = bool(
        payload_ref_only
        and not source.raw_text_materialized
    )
    return LanguageObservationEvidenceRef(
        evidence_id=evidence_id,
        evidence_kind=EVIDENCE_KIND_TOKENIZER_SPAN_OFFSET,
        provider_kind=PROVIDER_KIND_MOCK_TOKENIZER,
        source_payload_ref=source.source_payload_ref,
        evidence_payload_ref=evidence_payload_ref if evidence_ready else "",
        offset_lineage_ref=offset_lineage_ref if evidence_ready else "",
        token_count=token_count if evidence_ready else 0,
        span_count=span_count if evidence_ready else 0,
        payload_ref_only=payload_ref_only,
        raw_text_materialized=False,
        token_text_materialized=False,
        embedding_vector_materialized=False,
        parser_label_materialized=False,
        retrieval_result_materialized=False,
        evidence_ready=evidence_ready,
    )


def build_optional_language_observation_slots() -> Tuple[LanguageObservationEvidenceSlot, ...]:
    """Define optional provider slots without creating evidence refs."""

    return (
        LanguageObservationEvidenceSlot(
            slot_id="language_observation_18_1:slot:optional_embedding_vector",
            evidence_kind=EVIDENCE_KIND_EMBEDDING_VECTOR,
            slot_defined=True,
            evidence_ref_created=False,
        ),
        LanguageObservationEvidenceSlot(
            slot_id="language_observation_18_1:slot:optional_retrieval_candidate",
            evidence_kind=EVIDENCE_KIND_RETRIEVAL_CANDIDATE,
            slot_defined=True,
            evidence_ref_created=False,
        ),
        LanguageObservationEvidenceSlot(
            slot_id="language_observation_18_1:slot:optional_parser",
            evidence_kind=EVIDENCE_KIND_PARSER,
            slot_defined=True,
            evidence_ref_created=False,
        ),
        LanguageObservationEvidenceSlot(
            slot_id="language_observation_18_1:slot:optional_logprob_uncertainty",
            evidence_kind=EVIDENCE_KIND_LOGPROB_UNCERTAINTY,
            slot_defined=True,
            evidence_ref_created=False,
        ),
    )


def _slot_defined(slots: Tuple[LanguageObservationEvidenceSlot, ...], evidence_kind: str) -> bool:
    return any(slot.evidence_kind == evidence_kind and slot.slot_defined for slot in slots)


def _slot_ref_created(slots: Tuple[LanguageObservationEvidenceSlot, ...], evidence_kind: str) -> bool:
    return any(slot.evidence_kind == evidence_kind and slot.evidence_ref_created for slot in slots)


def build_language_observation_bundle(
    *,
    source: LanguageObservationSource,
    tokenizer_span_offset_evidence_ref: LanguageObservationEvidenceRef,
    optional_evidence_slots: Tuple[LanguageObservationEvidenceSlot, ...] = (),
    bundle_id: str = "language_observation_18_1:bundle",
) -> LanguageObservationBundle:
    """Build the 18.1 language observation bundle."""

    if not optional_evidence_slots:
        optional_evidence_slots = build_optional_language_observation_slots()
    optional_embedding_vector_evidence_slot_defined = _slot_defined(
        optional_evidence_slots,
        EVIDENCE_KIND_EMBEDDING_VECTOR,
    )
    optional_retrieval_candidate_slot_defined = _slot_defined(
        optional_evidence_slots,
        EVIDENCE_KIND_RETRIEVAL_CANDIDATE,
    )
    optional_parser_evidence_slot_defined = _slot_defined(
        optional_evidence_slots,
        EVIDENCE_KIND_PARSER,
    )
    optional_logprob_uncertainty_slot_defined = _slot_defined(
        optional_evidence_slots,
        EVIDENCE_KIND_LOGPROB_UNCERTAINTY,
    )
    optional_embedding_vector_evidence_ref_created = _slot_ref_created(
        optional_evidence_slots,
        EVIDENCE_KIND_EMBEDDING_VECTOR,
    )
    optional_retrieval_candidate_ref_created = _slot_ref_created(
        optional_evidence_slots,
        EVIDENCE_KIND_RETRIEVAL_CANDIDATE,
    )
    optional_parser_evidence_ref_created = _slot_ref_created(
        optional_evidence_slots,
        EVIDENCE_KIND_PARSER,
    )
    optional_logprob_uncertainty_ref_created = _slot_ref_created(
        optional_evidence_slots,
        EVIDENCE_KIND_LOGPROB_UNCERTAINTY,
    )
    tokenizer_span_offset_evidence_ref_created = bool(
        tokenizer_span_offset_evidence_ref.evidence_ready
        and tokenizer_span_offset_evidence_ref.evidence_kind == EVIDENCE_KIND_TOKENIZER_SPAN_OFFSET
        and tokenizer_span_offset_evidence_ref.provider_kind == PROVIDER_KIND_MOCK_TOKENIZER
        and tokenizer_span_offset_evidence_ref.token_count > 0
        and tokenizer_span_offset_evidence_ref.span_count > 0
        and tokenizer_span_offset_evidence_ref.offset_lineage_ref
    )
    payload_ref_only = bool(
        source.source_payload_ref_only
        and tokenizer_span_offset_evidence_ref.payload_ref_only
        and all(slot.slot_defined for slot in optional_evidence_slots)
        and not any(slot.evidence_ref_created for slot in optional_evidence_slots)
    )
    bundle_ready = bool(
        source.source_ready
        and tokenizer_span_offset_evidence_ref_created
        and payload_ref_only
        and optional_embedding_vector_evidence_slot_defined
        and optional_retrieval_candidate_slot_defined
        and optional_parser_evidence_slot_defined
        and optional_logprob_uncertainty_slot_defined
        and not optional_embedding_vector_evidence_ref_created
        and not optional_retrieval_candidate_ref_created
        and not optional_parser_evidence_ref_created
        and not optional_logprob_uncertainty_ref_created
    )
    return LanguageObservationBundle(
        bundle_id=bundle_id,
        source=source,
        tokenizer_span_offset_evidence_ref=tokenizer_span_offset_evidence_ref,
        optional_evidence_slots=optional_evidence_slots,
        payload_ref_only=payload_ref_only,
        language_observation_bundle_created=bundle_ready,
        tokenizer_span_offset_evidence_ref_created=tokenizer_span_offset_evidence_ref_created,
        optional_embedding_vector_evidence_slot_defined=optional_embedding_vector_evidence_slot_defined,
        optional_embedding_vector_evidence_ref_created=optional_embedding_vector_evidence_ref_created,
        optional_retrieval_candidate_slot_defined=optional_retrieval_candidate_slot_defined,
        optional_retrieval_candidate_ref_created=optional_retrieval_candidate_ref_created,
        optional_parser_evidence_slot_defined=optional_parser_evidence_slot_defined,
        optional_parser_evidence_ref_created=optional_parser_evidence_ref_created,
        optional_logprob_uncertainty_slot_defined=optional_logprob_uncertainty_slot_defined,
        optional_logprob_uncertainty_ref_created=optional_logprob_uncertainty_ref_created,
        semantic_binding_created=False,
        semantic_attractor_created=False,
        memory_write_performed=False,
        runtime_execution_started=False,
        output_created=False,
        wir_language_ingress_created=False,
        language_derived_carriers_created=False,
        kernel_run_started=False,
        bundle_ready=bundle_ready,
    )


def build_language_observation_bundle_guard(
    *,
    bundle: LanguageObservationBundle,
    library_output_enters_sensation_frame: bool,
    guard_id: str = "language_observation_18_1:guard:observation_only",
) -> LanguageObservationBundleGuard:
    """Guard LanguageObservationBundle before WIR ingress exists."""

    optional_slots_defined_without_provider_results = bool(
        bundle.optional_embedding_vector_evidence_slot_defined
        and bundle.optional_retrieval_candidate_slot_defined
        and bundle.optional_parser_evidence_slot_defined
        and bundle.optional_logprob_uncertainty_slot_defined
        and not bundle.optional_embedding_vector_evidence_ref_created
        and not bundle.optional_retrieval_candidate_ref_created
        and not bundle.optional_parser_evidence_ref_created
        and not bundle.optional_logprob_uncertainty_ref_created
    )
    raw_text_materialized = bool(
        bundle.source.raw_text_materialized
        or bundle.tokenizer_span_offset_evidence_ref.raw_text_materialized
    )
    token_text_materialized = bundle.tokenizer_span_offset_evidence_ref.token_text_materialized
    embedding_vector_materialized = bundle.tokenizer_span_offset_evidence_ref.embedding_vector_materialized
    parser_label_materialized = bundle.tokenizer_span_offset_evidence_ref.parser_label_materialized
    retrieval_result_materialized = bundle.tokenizer_span_offset_evidence_ref.retrieval_result_materialized
    payload_ref_only_design_preserved = bool(
        bundle.payload_ref_only
        and bundle.source.source_payload_ref_only
        and bundle.tokenizer_span_offset_evidence_ref.payload_ref_only
    )
    guard_passed = bool(
        bundle.bundle_ready
        and bundle.source.source_is_sensation_frame
        and bundle.source.source_working_frame_language_slice_ready
        and bundle.tokenizer_span_offset_evidence_ref_created
        and payload_ref_only_design_preserved
        and optional_slots_defined_without_provider_results
        and not library_output_enters_sensation_frame
        and not raw_text_materialized
        and not token_text_materialized
        and not embedding_vector_materialized
        and not parser_label_materialized
        and not retrieval_result_materialized
        and not bundle.semantic_binding_created
        and not bundle.semantic_attractor_created
        and not bundle.memory_write_performed
        and not bundle.runtime_execution_started
        and not bundle.output_created
        and not bundle.wir_language_ingress_created
        and not bundle.language_derived_carriers_created
        and not bundle.kernel_run_started
    )
    return LanguageObservationBundleGuard(
        guard_id=guard_id,
        source_bundle_id=bundle.bundle_id,
        source_is_sensation_frame=bundle.source.source_is_sensation_frame,
        source_working_frame_language_slice_ready=bundle.source.source_working_frame_language_slice_ready,
        tokenizer_span_offset_evidence_ref_created=bundle.tokenizer_span_offset_evidence_ref_created,
        payload_ref_only_design_preserved=payload_ref_only_design_preserved,
        optional_slots_defined_without_provider_results=optional_slots_defined_without_provider_results,
        raw_text_materialized=raw_text_materialized,
        token_text_materialized=token_text_materialized,
        embedding_vector_materialized=embedding_vector_materialized,
        parser_label_materialized=parser_label_materialized,
        retrieval_result_materialized=retrieval_result_materialized,
        semantic_binding_created=bundle.semantic_binding_created,
        semantic_attractor_created=bundle.semantic_attractor_created,
        memory_write_performed=bundle.memory_write_performed,
        runtime_execution_started=bundle.runtime_execution_started,
        output_created=bundle.output_created,
        wir_language_ingress_created=bundle.wir_language_ingress_created,
        language_derived_carriers_created=bundle.language_derived_carriers_created,
        kernel_run_started=bundle.kernel_run_started,
        guard_passed=guard_passed,
    )


def build_language_observation_bundle_view(
    *,
    bundle: LanguageObservationBundle,
    guard: LanguageObservationBundleGuard,
    library_output_enters_sensation_frame: bool,
    view_id: str = "language_observation_18_1:view",
) -> LanguageObservationBundleView:
    """Build 18.1 view evidence."""

    language_observation_bundle_ready = bool(
        bundle.bundle_ready
        and guard.guard_passed
        and guard.source_bundle_id == bundle.bundle_id
        and not library_output_enters_sensation_frame
    )
    view_ready = bool(
        language_observation_bundle_ready
        and bundle.source.source_sensation_frame_reposition_18_0_ready
        and guard.source_is_sensation_frame
        and guard.source_working_frame_language_slice_ready
        and guard.tokenizer_span_offset_evidence_ref_created
        and bundle.optional_embedding_vector_evidence_slot_defined
        and not bundle.optional_embedding_vector_evidence_ref_created
        and bundle.optional_retrieval_candidate_slot_defined
        and not bundle.optional_retrieval_candidate_ref_created
        and bundle.optional_parser_evidence_slot_defined
        and not bundle.optional_parser_evidence_ref_created
        and bundle.optional_logprob_uncertainty_slot_defined
        and not bundle.optional_logprob_uncertainty_ref_created
        and guard.payload_ref_only_design_preserved
        and not guard.raw_text_materialized
        and not guard.token_text_materialized
        and not guard.embedding_vector_materialized
        and not guard.parser_label_materialized
        and not guard.retrieval_result_materialized
        and not guard.semantic_binding_created
        and not guard.semantic_attractor_created
        and not guard.memory_write_performed
        and not guard.runtime_execution_started
        and not guard.output_created
        and not guard.wir_language_ingress_created
        and not guard.language_derived_carriers_created
        and not guard.kernel_run_started
    )
    return LanguageObservationBundleView(
        view_id=view_id,
        source_bundle_id=bundle.bundle_id,
        source_guard_id=guard.guard_id,
        source_sensation_frame_reposition_18_0_ready=bundle.source.source_sensation_frame_reposition_18_0_ready,
        language_observation_bundle_ready=language_observation_bundle_ready,
        source_is_sensation_frame=guard.source_is_sensation_frame,
        source_working_frame_language_slice_ready=guard.source_working_frame_language_slice_ready,
        tokenizer_span_offset_evidence_ref_created=guard.tokenizer_span_offset_evidence_ref_created,
        optional_embedding_vector_evidence_slot_defined=bundle.optional_embedding_vector_evidence_slot_defined,
        optional_embedding_vector_evidence_ref_created=bundle.optional_embedding_vector_evidence_ref_created,
        optional_retrieval_candidate_slot_defined=bundle.optional_retrieval_candidate_slot_defined,
        optional_retrieval_candidate_ref_created=bundle.optional_retrieval_candidate_ref_created,
        optional_parser_evidence_slot_defined=bundle.optional_parser_evidence_slot_defined,
        optional_parser_evidence_ref_created=bundle.optional_parser_evidence_ref_created,
        optional_logprob_uncertainty_slot_defined=bundle.optional_logprob_uncertainty_slot_defined,
        optional_logprob_uncertainty_ref_created=bundle.optional_logprob_uncertainty_ref_created,
        payload_ref_only_design_preserved=guard.payload_ref_only_design_preserved,
        library_output_enters_sensation_frame=library_output_enters_sensation_frame,
        raw_text_materialized=guard.raw_text_materialized,
        token_text_materialized=guard.token_text_materialized,
        embedding_vector_materialized=guard.embedding_vector_materialized,
        parser_label_materialized=guard.parser_label_materialized,
        retrieval_result_materialized=guard.retrieval_result_materialized,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        memory_write_performed=guard.memory_write_performed,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        wir_language_ingress_created=guard.wir_language_ingress_created,
        language_derived_carriers_created=guard.language_derived_carriers_created,
        kernel_run_started=guard.kernel_run_started,
        language_observation_bundle_18_1_view_ready=view_ready,
    )


__all__ = [
    "EVIDENCE_KIND_EMBEDDING_VECTOR",
    "EVIDENCE_KIND_LOGPROB_UNCERTAINTY",
    "EVIDENCE_KIND_PARSER",
    "EVIDENCE_KIND_RETRIEVAL_CANDIDATE",
    "EVIDENCE_KIND_TOKENIZER_SPAN_OFFSET",
    "LANGUAGE_OBSERVATION_BUNDLE_18_1_SOURCE_VERSION",
    "LANGUAGE_OBSERVATION_BUNDLE_18_1_VERSION",
    "PROVIDER_KIND_MOCK_TOKENIZER",
    "LanguageObservationBundle",
    "LanguageObservationBundleGuard",
    "LanguageObservationBundleView",
    "LanguageObservationEvidenceRef",
    "LanguageObservationEvidenceSlot",
    "LanguageObservationSource",
    "build_language_observation_bundle",
    "build_language_observation_bundle_guard",
    "build_language_observation_bundle_view",
    "build_language_observation_source",
    "build_mock_tokenizer_span_offset_evidence_ref",
    "build_optional_language_observation_slots",
]

