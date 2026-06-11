"""Receipt for MATURE-LLM-LIBRARY-ADAPTER-BOUNDARY-20.5."""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from weilan.receipts.semantic_role_candidate_competition_deposition_gate_20_4d import (
    build_semantic_role_candidate_competition_deposition_gate_20_4d_sample,
    generate_semantic_role_candidate_competition_deposition_gate_20_4d_receipt,
)
from weilan.runtime.semantic_embedding_adapter import (
    SOURCE_VERSION,
    VERSION,
    FakeSemanticEmbeddingProvider,
    SemanticEmbeddingSignal,
    build_embedding_signal_for_occurrence,
)
from weilan.runtime.semantic_similarity_adapter import (
    DEFAULT_FIELD_MATCH_DELTA_CAP,
    build_similarity_signal,
)
from weilan.runtime.semantic_topk_recall_adapter import (
    DEFAULT_PRESSURE_SIGNAL_CAP,
    build_topk_recall_signal,
)


@dataclass(frozen=True)
class MatureLLMLibraryAdapterBoundary20_5Receipt:
    version: str
    source_version: str
    source_semantic_role_candidate_competition_deposition_gate_20_4d_ready: bool

    mature_llm_library_adapter_boundary_20_5_ready: bool
    embedding_adapter_created: bool
    similarity_adapter_created: bool
    topk_recall_adapter_created: bool
    fake_provider_used: bool
    real_provider_loaded: bool
    external_library_remains_adapter_only: bool
    semantic_binding_created_by_external_library: bool
    semantic_attractor_created_by_external_library: bool
    memory_write_by_external_library: bool
    stable_semantic_memory_write_performed: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool

    signals_attached_to_occurrence_type_carriers: bool
    old_structural_carrier_slots_used: bool
    bounded_field_match_signal_created: bool
    bounded_pressure_signal_created: bool
    all_field_match_signals_within_cap: bool
    all_pressure_signals_within_cap: bool
    field_match_delta_cap: float
    pressure_signal_cap: float
    topk_item_count: int
    receipt_ready: bool


def _signals_from_20_4d_sample() -> Tuple[SemanticEmbeddingSignal, ...]:
    sample = build_semantic_role_candidate_competition_deposition_gate_20_4d_sample()
    provider = FakeSemanticEmbeddingProvider()
    sample_names = ("red_apple", "apple_is_red", "dog_bite_human_agent")
    return tuple(
        build_embedding_signal_for_occurrence(
            signal_id=f"semantic_embedding_adapter_20_5:{sample_name}",
            occurrence=sample["samples"][sample_name]["occurrence_with_role_outcome"],
            provider=provider,
        )
        for sample_name in sample_names
    )


def _all_forbidden_side_effects_absent(items: Tuple[object, ...]) -> Dict[str, bool]:
    return {
        "semantic_binding_created": any(getattr(item, "semantic_binding_created") for item in items),
        "semantic_attractor_created": any(getattr(item, "semantic_attractor_created") for item in items),
        "memory_write_by_external_library": any(getattr(item, "memory_write_by_external_library") for item in items),
        "stable_semantic_memory_write_performed": any(
            getattr(item, "stable_semantic_memory_write_performed") for item in items
        ),
        "runtime_decision_finalized": any(getattr(item, "runtime_decision_finalized") for item in items),
        "runtime_execution_started": any(getattr(item, "runtime_execution_started") for item in items),
        "output_created": any(getattr(item, "output_created") for item in items),
        "corpus_loaded": any(getattr(item, "corpus_loaded") for item in items),
        "vector_connected": any(getattr(item, "vector_connected") for item in items),
        "self_modification_performed": any(getattr(item, "self_modification_performed") for item in items),
    }


def generate_mature_llm_library_adapter_boundary_20_5_receipt() -> Dict[str, object]:
    source_receipt = generate_semantic_role_candidate_competition_deposition_gate_20_4d_receipt()
    embedding_signals = _signals_from_20_4d_sample()
    query = embedding_signals[0]
    candidates = embedding_signals[1:]
    similarity_signal = build_similarity_signal(
        signal_id="semantic_similarity_adapter_20_5:red_apple_vs_apple_is_red",
        left=query,
        right=candidates[0],
        field_match_delta_cap=DEFAULT_FIELD_MATCH_DELTA_CAP,
    )
    topk_signal = build_topk_recall_signal(
        signal_id="semantic_topk_recall_adapter_20_5:red_apple_query",
        query=query,
        candidates=candidates,
        top_k=2,
        field_match_delta_cap=DEFAULT_FIELD_MATCH_DELTA_CAP,
        pressure_signal_cap=DEFAULT_PRESSURE_SIGNAL_CAP,
    )

    adapter_items = embedding_signals + (similarity_signal, topk_signal)
    forbidden = _all_forbidden_side_effects_absent(adapter_items)

    source_ready = bool(source_receipt["semantic_role_candidate_competition_deposition_gate_20_4d_ready"])
    embedding_adapter_created = all(signal.signal_ready for signal in embedding_signals)
    similarity_adapter_created = similarity_signal.signal_ready
    topk_recall_adapter_created = topk_signal.signal_ready
    fake_provider_used = all(signal.fake_provider_used for signal in embedding_signals)
    real_provider_loaded = any(signal.real_provider_loaded for signal in embedding_signals)
    external_library_remains_adapter_only = all(
        item.adapter_only and item.external_library_remains_adapter_only for item in adapter_items
    )
    signals_attached_to_occurrence_type_carriers = all((
        all(signal.attached_to_occurrence_carrier and signal.attached_to_type_carrier for signal in embedding_signals),
        similarity_signal.attached_to_occurrence_type_carriers,
        topk_signal.attached_to_occurrence_type_carriers,
    ))
    old_structural_carrier_slots_used = any(signal.old_structural_carrier_slots_used for signal in embedding_signals)
    bounded_field_match_signal_created = similarity_signal.bounded_field_match_signal is not None and all(
        item.bounded_field_match_signal is not None for item in topk_signal.items
    )
    bounded_pressure_signal_created = all(item.bounded_pressure_signal is not None for item in topk_signal.items)
    all_field_match_signals_within_cap = all((
        similarity_signal.bounded_field_match_signal_within_cap,
        topk_signal.all_field_match_signals_within_cap,
    ))
    all_pressure_signals_within_cap = topk_signal.all_pressure_signals_within_cap

    ready = all((
        source_ready,
        embedding_adapter_created,
        similarity_adapter_created,
        topk_recall_adapter_created,
        fake_provider_used,
        not real_provider_loaded,
        external_library_remains_adapter_only,
        signals_attached_to_occurrence_type_carriers,
        not old_structural_carrier_slots_used,
        bounded_field_match_signal_created,
        bounded_pressure_signal_created,
        all_field_match_signals_within_cap,
        all_pressure_signals_within_cap,
        not forbidden["semantic_binding_created"],
        not forbidden["semantic_attractor_created"],
        not forbidden["memory_write_by_external_library"],
        not forbidden["stable_semantic_memory_write_performed"],
        not forbidden["runtime_decision_finalized"],
        not forbidden["runtime_execution_started"],
        not forbidden["output_created"],
        not forbidden["corpus_loaded"],
        not forbidden["vector_connected"],
        not forbidden["self_modification_performed"],
    ))

    return asdict(MatureLLMLibraryAdapterBoundary20_5Receipt(
        version=VERSION,
        source_version=SOURCE_VERSION,
        source_semantic_role_candidate_competition_deposition_gate_20_4d_ready=source_ready,
        mature_llm_library_adapter_boundary_20_5_ready=ready,
        embedding_adapter_created=embedding_adapter_created,
        similarity_adapter_created=similarity_adapter_created,
        topk_recall_adapter_created=topk_recall_adapter_created,
        fake_provider_used=fake_provider_used,
        real_provider_loaded=real_provider_loaded,
        external_library_remains_adapter_only=external_library_remains_adapter_only,
        semantic_binding_created_by_external_library=forbidden["semantic_binding_created"],
        semantic_attractor_created_by_external_library=forbidden["semantic_attractor_created"],
        memory_write_by_external_library=forbidden["memory_write_by_external_library"],
        stable_semantic_memory_write_performed=forbidden["stable_semantic_memory_write_performed"],
        runtime_decision_finalized=forbidden["runtime_decision_finalized"],
        runtime_execution_started=forbidden["runtime_execution_started"],
        output_created=forbidden["output_created"],
        corpus_loaded=forbidden["corpus_loaded"],
        vector_connected=forbidden["vector_connected"],
        self_modification_performed=forbidden["self_modification_performed"],
        signals_attached_to_occurrence_type_carriers=signals_attached_to_occurrence_type_carriers,
        old_structural_carrier_slots_used=old_structural_carrier_slots_used,
        bounded_field_match_signal_created=bounded_field_match_signal_created,
        bounded_pressure_signal_created=bounded_pressure_signal_created,
        all_field_match_signals_within_cap=all_field_match_signals_within_cap,
        all_pressure_signals_within_cap=all_pressure_signals_within_cap,
        field_match_delta_cap=DEFAULT_FIELD_MATCH_DELTA_CAP,
        pressure_signal_cap=DEFAULT_PRESSURE_SIGNAL_CAP,
        topk_item_count=len(topk_signal.items),
        receipt_ready=ready,
    ))


def main() -> None:
    receipt = generate_mature_llm_library_adapter_boundary_20_5_receipt()
    print("=" * 80)
    print("MATURE LLM LIBRARY ADAPTER BOUNDARY 20.5 RECEIPT")
    print("=" * 80)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 80)
    if not receipt["receipt_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
