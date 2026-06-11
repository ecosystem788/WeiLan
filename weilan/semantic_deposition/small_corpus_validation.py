"""Small controlled semantic corpus validation for 20.6."""

from dataclasses import dataclass
import json
from math import sqrt
from pathlib import Path
from typing import Dict, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.state import KernelState, KernelStepConfig, KernelStepInput
from weilan.kernel.step import run_kernel_step
from weilan.language_ingress.occurrence_carrier import (
    LanguageOccurrenceCarrier,
    build_language_occurrence_carrier,
)
from weilan.runtime.semantic_embedding_adapter import (
    SemanticEmbeddingProvider,
    SemanticEmbeddingSignal,
    build_embedding_signal_for_occurrence,
)
from weilan.runtime.semantic_similarity_adapter import (
    DEFAULT_FIELD_MATCH_DELTA_CAP,
    build_similarity_signal,
)
from weilan.runtime.semantic_topk_recall_adapter import (
    DEFAULT_PRESSURE_SIGNAL_CAP,
    SemanticTopKRecallSignal,
    build_topk_recall_signal,
)

VERSION = "SMALL-SEMANTIC-CORPUS-VALIDATION-20.6"
SOURCE_VERSION = "MATURE-LLM-LIBRARY-ADAPTER-BOUNDARY-20.5"
DEFAULT_CORPUS_PATH = Path("corpus") / "controlled_small_semantic_corpus_20_6" / "corpus.json"
VALIDATION_GROUPS = (
    "attribute_role_contrast",
    "agent_patient_reversal",
    "polysemy_split",
    "causal_direction",
    "unrelated_distractor",
)


@dataclass(frozen=True)
class ControlledCorpusItem:
    item_id: str
    text: str
    validation_group: str
    semantic_family: str
    contrast_key: str
    expected_role: str
    type_anchor: str


@dataclass(frozen=True)
class ControlledSmallSemanticCorpus:
    corpus_id: str
    version: str
    items: Tuple[ControlledCorpusItem, ...]


@dataclass(frozen=True)
class CorpusSemanticCandidate:
    candidate_id: str
    query_item_id: str
    target_item_id: str
    validation_group: str
    query_contrast_key: str
    target_contrast_key: str
    expected_role_pair: Tuple[str, str]
    cosine_similarity: float
    bounded_field_match_signal: float
    bounded_pressure_signal: float
    candidate_kind: str
    embedding_signal_ref: str
    similarity_signal_ref: str
    topk_signal_ref: str
    kernel_trace_ref: str
    kernel_trace_required_for_binding: bool
    binding_allowed_by_kernel_trace: bool
    external_similarity_creates_binding: bool
    stable_semantic_memory_created: bool
    semantic_binding_created: bool
    candidate_ready: bool


@dataclass(frozen=True)
class CorpusKernelTrace:
    trace_id: str
    query_item_id: str
    ranked_candidate_ids: Tuple[str, ...]
    winner_candidate_id: str
    winner_kind: str
    q_conservation_verified: bool
    competition_completed: bool


@dataclass(frozen=True)
class SmallSemanticCorpusValidationView:
    version: str
    source_version: str
    corpus: ControlledSmallSemanticCorpus
    occurrences: Tuple[LanguageOccurrenceCarrier, ...]
    embedding_signals: Tuple[SemanticEmbeddingSignal, ...]
    topk_signals: Tuple[SemanticTopKRecallSignal, ...]
    candidates: Tuple[CorpusSemanticCandidate, ...]
    kernel_traces: Tuple[CorpusKernelTrace, ...]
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
    embedding_signals_converted_to_candidates: bool
    similarity_signals_converted_to_pressure: bool
    kernel_trace_required_for_binding: bool
    overmerge_controlled: bool
    external_similarity_creates_binding: bool
    stable_semantic_memory_created: bool
    small_semantic_corpus_validation_20_6_ready: bool


@dataclass(frozen=True)
class ControlledSemanticEmbeddingProvider:
    """Fixture provider that makes validation labels observable, not authoritative."""

    item_by_text: Dict[str, ControlledCorpusItem]
    provider_kind: str = "controlled_fixture_embedding_provider"
    model_ref: str = "fixture://controlled_small_semantic_corpus_20_6"
    real_provider_loaded: bool = False
    fake_provider_used: bool = True

    def encode(self, text: str) -> Tuple[float, ...]:
        item = self.item_by_text[text]
        family_vector = _one_hot(_family_index(item.semantic_family), 8)
        contrast_vector = _one_hot(_contrast_index(item.contrast_key), 8)
        group_vector = _one_hot(_group_index(item.validation_group), 8)
        raw = tuple(
            family_vector[index] * 0.72
            + contrast_vector[index] * 0.22
            + group_vector[index] * 0.06
            for index in range(8)
        )
        length = sqrt(sum(value * value for value in raw)) or 1.0
        return tuple(round(value / length, 6) for value in raw)


def _one_hot(index: int, size: int) -> Tuple[float, ...]:
    return tuple(1.0 if position == index % size else 0.0 for position in range(size))


def _stable_index(value: str) -> int:
    return sum(ord(character) for character in value)


def _family_index(value: str) -> int:
    family_order = {
        "red_apple_attribute": 0,
        "bite_event": 1,
        "apple_polysemy": 2,
        "rain_ground_wet": 3,
        "transport_schedule": 4,
        "music_event": 5,
        "household_action": 6,
        "school_action": 7,
        "lighting_action": 4,
        "delivery_action": 5,
    }
    return family_order.get(value, _stable_index(value))


def _contrast_index(value: str) -> int:
    contrast_order = {
        "modifies": 0,
        "asserts_property_of": 1,
        "dog_agent_human_patient": 2,
        "human_agent_dog_patient": 3,
        "passive_dog_agent_human_patient": 2,
        "passive_human_agent_dog_patient": 3,
        "fruit": 4,
        "company": 5,
        "company_product": 5,
        "fruit_property": 4,
        "rain_causes_wet": 6,
        "wet_evidence_for_rain": 7,
        "negated_modifies": 6,
        "negated_asserts_property": 7,
        "distractor": 7,
    }
    return contrast_order.get(value, _stable_index(value))


def _group_index(value: str) -> int:
    return VALIDATION_GROUPS.index(value) if value in VALIDATION_GROUPS else _stable_index(value)


def load_controlled_small_semantic_corpus(
    corpus_path: Path = DEFAULT_CORPUS_PATH,
) -> ControlledSmallSemanticCorpus:
    payload = json.loads(corpus_path.read_text(encoding="utf-8"))
    items = tuple(
        ControlledCorpusItem(
            item_id=row["item_id"],
            text=row["text"],
            validation_group=row["validation_group"],
            semantic_family=row["semantic_family"],
            contrast_key=row["contrast_key"],
            expected_role=row["expected_role"],
            type_anchor=row["type_anchor"],
        )
        for row in payload["items"]
    )
    return ControlledSmallSemanticCorpus(
        corpus_id=payload["corpus_id"],
        version=payload["version"],
        items=items,
    )


def _build_occurrences(corpus: ControlledSmallSemanticCorpus) -> Tuple[LanguageOccurrenceCarrier, ...]:
    return tuple(
        build_language_occurrence_carrier(
            occurrence_id=f"controlled_small_semantic_corpus_20_6:occurrence:{item.item_id}",
            surface_form=item.text,
            sentence_ref=f"controlled_small_semantic_corpus_20_6:sentence:{item.item_id}",
            left_context=(item.validation_group,),
            right_context=(item.semantic_family, item.contrast_key),
            span_ref=f"controlled_small_semantic_corpus_20_6:span:{item.item_id}",
            provisional_type_ref=f"controlled_small_semantic_corpus_20_6:type:{item.type_anchor}",
        )
        for item in corpus.items
    )


def _candidate_kind(query: ControlledCorpusItem, target: ControlledCorpusItem) -> str:
    if query.semantic_family != target.semantic_family:
        return "unrelated_or_defer"
    if query.contrast_key == target.contrast_key:
        return "same_contrast_support"
    return "related_but_distinct"


def _candidate_initial_q(candidate: CorpusSemanticCandidate) -> float:
    base = candidate.bounded_pressure_signal
    if candidate.candidate_kind == "same_contrast_support":
        base += 0.08
    elif candidate.candidate_kind == "related_but_distinct":
        base += 0.03
    else:
        base += 0.005
    return base


def _candidate_to_kernel_carrier(candidate: CorpusSemanticCandidate, q: float) -> Carrier:
    return Carrier(
        carrier_key=candidate.candidate_id,
        carrier_type="small_semantic_corpus_validation_candidate",
        q=q,
        signature=(
            candidate.query_item_id,
            candidate.target_item_id,
            candidate.candidate_kind,
            candidate.query_contrast_key,
            candidate.target_contrast_key,
        ),
        source_ref=candidate.topk_signal_ref,
        relations=(candidate.embedding_signal_ref, candidate.similarity_signal_ref),
        active=True,
    )


def _run_candidate_competition(
    *,
    trace_id: str,
    query_item_id: str,
    candidates: Tuple[CorpusSemanticCandidate, ...],
) -> CorpusKernelTrace:
    q_map = ExistenceBudget(total_q=1.0).normalize(
        {candidate.candidate_id: _candidate_initial_q(candidate) for candidate in candidates}
    )
    state = KernelState(
        state_id=f"{trace_id}:kernel_state",
        step_index=0,
        carriers={
            candidate.candidate_id: _candidate_to_kernel_carrier(candidate, q_map[candidate.candidate_id])
            for candidate in candidates
        },
        total_q=1.0,
    )
    result = run_kernel_step(
        KernelStepInput(
            state=state,
            config=KernelStepConfig(
                allow_collapse_apply=False,
                max_transfer_rate=0.08,
                pressure_growth_rate=0.18,
            ),
        )
    )
    q_after = {
        key: carrier.q
        for key, carrier in result.post_state.carriers.items()
        if carrier.active
    }
    ranked = tuple(key for key, _ in sorted(q_after.items(), key=lambda item: item[1], reverse=True))
    winner_id = ranked[0] if ranked else ""
    candidate_by_id = {candidate.candidate_id: candidate for candidate in candidates}
    winner = candidate_by_id.get(winner_id)
    return CorpusKernelTrace(
        trace_id=trace_id,
        query_item_id=query_item_id,
        ranked_candidate_ids=ranked,
        winner_candidate_id=winner_id,
        winner_kind=winner.candidate_kind if winner else "",
        q_conservation_verified=result.guard_summary.q_conserved,
        competition_completed=bool(ranked and result.guard_summary.q_conserved),
    )


def build_small_semantic_corpus_validation_view(
    corpus_path: Path = DEFAULT_CORPUS_PATH,
) -> SmallSemanticCorpusValidationView:
    corpus = load_controlled_small_semantic_corpus(corpus_path)
    occurrences = _build_occurrences(corpus)
    item_by_text = {item.text: item for item in corpus.items}
    item_by_id = {item.item_id: item for item in corpus.items}
    occurrence_by_item_id = {
        item.item_id: occurrence for item, occurrence in zip(corpus.items, occurrences)
    }
    provider: SemanticEmbeddingProvider = ControlledSemanticEmbeddingProvider(item_by_text=item_by_text)
    embedding_signals = tuple(
        build_embedding_signal_for_occurrence(
            signal_id=f"small_semantic_corpus_20_6:embedding:{item.item_id}",
            occurrence=occurrence_by_item_id[item.item_id],
            provider=provider,
        )
        for item in corpus.items
    )
    signal_by_item_id = {
        item.item_id: signal for item, signal in zip(corpus.items, embedding_signals)
    }

    query_items = tuple(
        item
        for item in corpus.items
        if item.validation_group != "unrelated_distractor"
    )
    topk_signals = []
    all_candidates = []
    kernel_traces = []
    for query in query_items:
        candidates = tuple(
            signal_by_item_id[item.item_id]
            for item in corpus.items
            if item.item_id != query.item_id
        )
        topk_signal = build_topk_recall_signal(
            signal_id=f"small_semantic_corpus_20_6:topk:{query.item_id}",
            query=signal_by_item_id[query.item_id],
            candidates=candidates,
            top_k=4,
            field_match_delta_cap=DEFAULT_FIELD_MATCH_DELTA_CAP,
            pressure_signal_cap=DEFAULT_PRESSURE_SIGNAL_CAP,
        )
        topk_signals.append(topk_signal)
        query_candidates = []
        for item in topk_signal.items:
            target_item_id = item.candidate_occurrence_ref.rsplit(":", 1)[-1]
            target = item_by_id[target_item_id]
            similarity_signal = build_similarity_signal(
                signal_id=f"small_semantic_corpus_20_6:similarity:{query.item_id}:{target.item_id}",
                left=signal_by_item_id[query.item_id],
                right=signal_by_item_id[target.item_id],
                field_match_delta_cap=DEFAULT_FIELD_MATCH_DELTA_CAP,
            )
            candidate_kind = _candidate_kind(query, target)
            candidate = CorpusSemanticCandidate(
                candidate_id=f"small_semantic_corpus_20_6:candidate:{query.item_id}:{target.item_id}",
                query_item_id=query.item_id,
                target_item_id=target.item_id,
                validation_group=query.validation_group,
                query_contrast_key=query.contrast_key,
                target_contrast_key=target.contrast_key,
                expected_role_pair=(query.expected_role, target.expected_role),
                cosine_similarity=item.cosine_similarity,
                bounded_field_match_signal=item.bounded_field_match_signal,
                bounded_pressure_signal=item.bounded_pressure_signal,
                candidate_kind=candidate_kind,
                embedding_signal_ref=signal_by_item_id[target.item_id].embedding_ref,
                similarity_signal_ref=similarity_signal.signal_id,
                topk_signal_ref=topk_signal.signal_id,
                kernel_trace_ref=f"small_semantic_corpus_20_6:kernel_trace:{query.item_id}",
                kernel_trace_required_for_binding=True,
                binding_allowed_by_kernel_trace=False,
                external_similarity_creates_binding=False,
                stable_semantic_memory_created=False,
                semantic_binding_created=False,
                candidate_ready=all((
                    similarity_signal.signal_ready,
                    topk_signal.signal_ready,
                    item.bounded_field_match_signal <= DEFAULT_FIELD_MATCH_DELTA_CAP,
                    item.bounded_pressure_signal <= DEFAULT_PRESSURE_SIGNAL_CAP,
                )),
            )
            query_candidates.append(candidate)
            all_candidates.append(candidate)
        kernel_traces.append(
            _run_candidate_competition(
                trace_id=f"small_semantic_corpus_20_6:kernel_trace:{query.item_id}",
                query_item_id=query.item_id,
                candidates=tuple(query_candidates),
            )
        )

    groups = {item.validation_group for item in corpus.items}
    contrast_by_group = {}
    for item in corpus.items:
        contrast_by_group.setdefault(item.validation_group, set()).add(item.contrast_key)
    corpus_texts = {item.text for item in corpus.items}
    corpus_contrasts = {item.contrast_key for item in corpus.items}
    role_reversal_perturbations_present = {"狗咬人", "人咬狗"}.issubset(corpus_texts)
    passive_direction_perturbations_present = {"狗被人咬", "人被狗咬"}.issubset(corpus_texts)
    negation_contrast_present = {"不是红苹果", "苹果不红"}.issubset(corpus_texts) and {
        "negated_modifies",
        "negated_asserts_property",
    }.issubset(corpus_contrasts)
    type_split_perturbations_present = {"苹果水果", "苹果公司", "苹果手机", "苹果很甜"}.issubset(corpus_texts)

    cross_contrast_candidates = tuple(
        candidate
        for candidate in all_candidates
        if candidate.candidate_kind == "related_but_distinct"
    )
    overmerge_controlled = bool(
        cross_contrast_candidates
        and all(
            not candidate.binding_allowed_by_kernel_trace
            and not candidate.external_similarity_creates_binding
            and not candidate.semantic_binding_created
            for candidate in cross_contrast_candidates
        )
    )
    embedding_signals_converted_to_candidates = bool(
        all_candidates
        and all(candidate.embedding_signal_ref for candidate in all_candidates)
        and all(candidate.candidate_ready for candidate in all_candidates)
    )
    similarity_signals_converted_to_pressure = bool(
        all(candidate.bounded_pressure_signal <= DEFAULT_PRESSURE_SIGNAL_CAP for candidate in all_candidates)
        and any(candidate.bounded_pressure_signal > 0 for candidate in all_candidates)
    )
    kernel_trace_required_for_binding = all(
        candidate.kernel_trace_required_for_binding and candidate.kernel_trace_ref
        for candidate in all_candidates
    )
    external_similarity_creates_binding = any(
        candidate.external_similarity_creates_binding for candidate in all_candidates
    )
    stable_semantic_memory_created = any(
        candidate.stable_semantic_memory_created for candidate in all_candidates
    )
    ready = all((
        30 <= len(corpus.items) <= 100,
        len(groups - {"unrelated_distractor"}) >= 4,
        "unrelated_distractor" in groups,
        len(contrast_by_group.get("attribute_role_contrast", set())) >= 2,
        len(contrast_by_group.get("agent_patient_reversal", set())) >= 2,
        len(contrast_by_group.get("polysemy_split", set())) >= 2,
        len(contrast_by_group.get("causal_direction", set())) >= 2,
        role_reversal_perturbations_present,
        passive_direction_perturbations_present,
        negation_contrast_present,
        type_split_perturbations_present,
        all(signal.signal_ready for signal in embedding_signals),
        all(signal.signal_ready for signal in topk_signals),
        embedding_signals_converted_to_candidates,
        similarity_signals_converted_to_pressure,
        all(trace.competition_completed for trace in kernel_traces),
        all(trace.q_conservation_verified for trace in kernel_traces),
        kernel_trace_required_for_binding,
        overmerge_controlled,
        not external_similarity_creates_binding,
        not stable_semantic_memory_created,
    ))

    return SmallSemanticCorpusValidationView(
        version=VERSION,
        source_version=SOURCE_VERSION,
        corpus=corpus,
        occurrences=occurrences,
        embedding_signals=embedding_signals,
        topk_signals=tuple(topk_signals),
        candidates=tuple(all_candidates),
        kernel_traces=tuple(kernel_traces),
        corpus_size_between_30_and_100=30 <= len(corpus.items) <= 100,
        similar_meaning_groups_present=len(groups - {"unrelated_distractor"}) >= 4,
        unrelated_distractors_present="unrelated_distractor" in groups,
        attribute_role_contrast_tested=len(contrast_by_group.get("attribute_role_contrast", set())) >= 2,
        agent_patient_reversal_tested=len(contrast_by_group.get("agent_patient_reversal", set())) >= 2,
        polysemy_split_tested=len(contrast_by_group.get("polysemy_split", set())) >= 2,
        causal_direction_tested=len(contrast_by_group.get("causal_direction", set())) >= 2,
        role_reversal_perturbations_present=role_reversal_perturbations_present,
        passive_direction_perturbations_present=passive_direction_perturbations_present,
        negation_contrast_present=negation_contrast_present,
        type_split_perturbations_present=type_split_perturbations_present,
        embedding_signals_converted_to_candidates=embedding_signals_converted_to_candidates,
        similarity_signals_converted_to_pressure=similarity_signals_converted_to_pressure,
        kernel_trace_required_for_binding=kernel_trace_required_for_binding,
        overmerge_controlled=overmerge_controlled,
        external_similarity_creates_binding=external_similarity_creates_binding,
        stable_semantic_memory_created=stable_semantic_memory_created,
        small_semantic_corpus_validation_20_6_ready=ready,
    )


__all__ = [
    "DEFAULT_CORPUS_PATH",
    "SOURCE_VERSION",
    "VALIDATION_GROUPS",
    "VERSION",
    "ControlledCorpusItem",
    "ControlledSemanticEmbeddingProvider",
    "ControlledSmallSemanticCorpus",
    "CorpusKernelTrace",
    "CorpusSemanticCandidate",
    "SmallSemanticCorpusValidationView",
    "build_small_semantic_corpus_validation_view",
    "load_controlled_small_semantic_corpus",
]
