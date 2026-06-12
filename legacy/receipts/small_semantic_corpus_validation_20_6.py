"""Receipt for SMALL-SEMANTIC-CORPUS-VALIDATION-20.6."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.mature_llm_library_adapter_boundary_20_5 import (
    generate_mature_llm_library_adapter_boundary_20_5_receipt,
)
from weilan.semantic_deposition.small_corpus_validation import (
    SOURCE_VERSION,
    VERSION,
    build_small_semantic_corpus_validation_view,
)


@dataclass(frozen=True)
class SmallSemanticCorpusValidation20_6Receipt:
    version: str
    source_version: str
    source_mature_llm_library_adapter_boundary_20_5_ready: bool

    small_semantic_corpus_validation_20_6_ready: bool
    corpus_size: int
    corpus_size_between_30_and_100: bool
    similar_meaning_groups_present: bool
    unrelated_distractors_present: bool
    attribute_role_contrast_tested: bool
    agent_patient_reversal_tested: bool
    polysemy_split_tested: bool
    causal_direction_tested: bool
    role_reversal_perturbations_present: bool
    passive_direction_perturbations_present: bool
    negation_contrast_present: bool
    type_split_perturbations_present: bool
    embedding_signals_created: bool
    topk_signals_created: bool
    embedding_signals_converted_to_candidates: bool
    similarity_signals_converted_to_pressure: bool
    kernel_competition_traces_created: bool
    kernel_trace_required_for_binding: bool
    overmerge_controlled: bool
    external_similarity_creates_binding: bool
    stable_semantic_memory_created: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    output_created: bool
    large_scale_corpus_used: bool
    receipt_ready: bool


def generate_small_semantic_corpus_validation_20_6_receipt() -> Dict[str, object]:
    source_receipt = generate_mature_llm_library_adapter_boundary_20_5_receipt()
    view = build_small_semantic_corpus_validation_view()

    source_ready = bool(source_receipt["mature_llm_library_adapter_boundary_20_5_ready"])
    embedding_signals_created = all(signal.signal_ready for signal in view.embedding_signals)
    topk_signals_created = all(signal.signal_ready for signal in view.topk_signals)
    kernel_competition_traces_created = all(
        trace.competition_completed and trace.q_conservation_verified for trace in view.kernel_traces
    )
    runtime_decision_finalized = False
    runtime_execution_started = False
    output_created = False
    large_scale_corpus_used = False
    ready = all((
        source_ready,
        view.small_semantic_corpus_validation_20_6_ready,
        view.corpus_size_between_30_and_100,
        view.similar_meaning_groups_present,
        view.unrelated_distractors_present,
        view.attribute_role_contrast_tested,
        view.agent_patient_reversal_tested,
        view.polysemy_split_tested,
        view.causal_direction_tested,
        view.role_reversal_perturbations_present,
        view.passive_direction_perturbations_present,
        view.negation_contrast_present,
        view.type_split_perturbations_present,
        embedding_signals_created,
        topk_signals_created,
        view.embedding_signals_converted_to_candidates,
        view.similarity_signals_converted_to_pressure,
        kernel_competition_traces_created,
        view.kernel_trace_required_for_binding,
        view.overmerge_controlled,
        not view.external_similarity_creates_binding,
        not view.stable_semantic_memory_created,
        not runtime_decision_finalized,
        not runtime_execution_started,
        not output_created,
        not large_scale_corpus_used,
    ))

    return asdict(SmallSemanticCorpusValidation20_6Receipt(
        version=VERSION,
        source_version=SOURCE_VERSION,
        source_mature_llm_library_adapter_boundary_20_5_ready=source_ready,
        small_semantic_corpus_validation_20_6_ready=ready,
        corpus_size=len(view.corpus.items),
        corpus_size_between_30_and_100=view.corpus_size_between_30_and_100,
        similar_meaning_groups_present=view.similar_meaning_groups_present,
        unrelated_distractors_present=view.unrelated_distractors_present,
        attribute_role_contrast_tested=view.attribute_role_contrast_tested,
        agent_patient_reversal_tested=view.agent_patient_reversal_tested,
        polysemy_split_tested=view.polysemy_split_tested,
        causal_direction_tested=view.causal_direction_tested,
        role_reversal_perturbations_present=view.role_reversal_perturbations_present,
        passive_direction_perturbations_present=view.passive_direction_perturbations_present,
        negation_contrast_present=view.negation_contrast_present,
        type_split_perturbations_present=view.type_split_perturbations_present,
        embedding_signals_created=embedding_signals_created,
        topk_signals_created=topk_signals_created,
        embedding_signals_converted_to_candidates=view.embedding_signals_converted_to_candidates,
        similarity_signals_converted_to_pressure=view.similarity_signals_converted_to_pressure,
        kernel_competition_traces_created=kernel_competition_traces_created,
        kernel_trace_required_for_binding=view.kernel_trace_required_for_binding,
        overmerge_controlled=view.overmerge_controlled,
        external_similarity_creates_binding=view.external_similarity_creates_binding,
        stable_semantic_memory_created=view.stable_semantic_memory_created,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        large_scale_corpus_used=large_scale_corpus_used,
        receipt_ready=ready,
    ))


def main() -> None:
    receipt = generate_small_semantic_corpus_validation_20_6_receipt()
    print("=" * 80)
    print("SMALL SEMANTIC CORPUS VALIDATION 20.6 RECEIPT")
    print("=" * 80)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 80)
    if not receipt["receipt_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
