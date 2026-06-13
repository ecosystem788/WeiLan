"""20.8e ablation exam: does the kernel earn its place?

Three arms answer the same 36 scoreable items under leave-one-out, sharing
identical information wherever the arm can consume it:

  A  embedding-cosine nearest neighbour: predict the held-out item's label
     as its nearest neighbour's label. Scored at LABEL level — strictly more
     lenient than B/C's structural scoring, declared as such. Provider is
     sentence-transformers when installed; otherwise a character
     unigram+bigram bag cosine (the strongest cheap stand-in; bigrams give
     the embedding arm partial order sensitivity on purpose).
  B  direct argmax: per slot, one-shot linear score = normalized prior q
     + pattern support + field support + bounded recurrence — everything the
     kernel consumes, with no dynamics. No defer.
  C  full kernel dynamics (20.8c competition with its declared readout).

Decision table, fixed before running:

  C accuracy < B accuracy                      -> kernel_harmful   (回炉)
  C accuracy > B accuracy                      -> kernel_strong
  equal accuracy, C separation >  B separation -> kernel_weak_edge
  equal accuracy, C separation <= B separation -> kernel_invisible (承认)

Separation = mean margin on syntax-backed slots (attr/agent/patient/clause)
divided by mean margin on type slots (the genuinely ambiguous group), per
arm on its own score scale. It operationalizes the kernel's one claimed
function — difference amplification — as contrast between confident and
ambiguous decisions. Cross-scale ratio comparison is weak evidence and is
graded as at most a weak edge, never a strong pass.

This module is exam harness: it may read labels for A's transfer and for
scoring, but B/C winners are produced by the label-free pipeline.
"""

from dataclasses import dataclass
from math import sqrt
from typing import Dict, List, Optional, Tuple

from weilan.kernel.existence import ExistenceBudget
from weilan.language_ingress.distribution_profile import build_profiles
from weilan.language_ingress.role_rules import RoleCandidate, generate_role_candidates
from weilan.language_ingress.tokenizer import tokenize
from weilan.lab.eval_20_8d import (
    CorpusItem,
    ItemVerdict,
    WinnerTuple,
    evaluate_item,
    load_items,
)
from weilan.semantic_competition.recurrence import (
    build_recurrence_table,
    recurrence_support,
)
from weilan.semantic_competition.slot_competition import (
    W_FIELD,
    W_PATTERN,
    run_slot_competition,
)

ABLATION_VERSION = "ablation_20_8e.v1"

SYNTAX_SLOT_PREFIXES = ("attr:", "agent:", "patient:", "clause")
AMBIGUOUS_SLOT_PREFIX = "type:"


# ---------------------------------------------------------------------------
# Arm A: nearest-neighbour label transfer
# ---------------------------------------------------------------------------

class CharBagProvider:
    """Character unigram+bigram bag vectors. Stand-in for a real sentence
    embedding; bigrams deliberately give it partial order sensitivity."""

    provider_kind = "char_unigram_bigram_bag"

    def vector(self, text: str) -> Dict[str, float]:
        features: Dict[str, float] = {}
        for ch in text:
            features[f"u:{ch}"] = features.get(f"u:{ch}", 0.0) + 1.0
        for left, right in zip(text, text[1:]):
            key = f"b:{left}{right}"
            features[key] = features.get(key, 0.0) + 1.0
        return features


class CharUnigramProvider:
    """Pure bag of characters — the order-blind pathology, used only by the
    order-blindness demonstration check."""

    provider_kind = "char_unigram_bag"

    def vector(self, text: str) -> Dict[str, float]:
        features: Dict[str, float] = {}
        for ch in text:
            features[f"u:{ch}"] = features.get(f"u:{ch}", 0.0) + 1.0
        return features


def select_provider():
    try:
        from sentence_transformers import SentenceTransformer  # noqa: F401
    except ImportError:
        return CharBagProvider()

    class STProvider:
        provider_kind = "sentence_transformers/paraphrase-multilingual-MiniLM-L12-v2"

        def __init__(self):
            self.model = SentenceTransformer(
                "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
            )

        def vector(self, text: str) -> Dict[str, float]:
            embedding = self.model.encode(text)
            return {str(i): float(v) for i, v in enumerate(embedding)}

    try:
        return STProvider()
    except Exception:
        return CharBagProvider()


def cosine(left: Dict[str, float], right: Dict[str, float]) -> float:
    shared = set(left) & set(right)
    dot = sum(left[k] * right[k] for k in shared)
    norm_left = sqrt(sum(v * v for v in left.values()))
    norm_right = sqrt(sum(v * v for v in right.values()))
    if norm_left == 0.0 or norm_right == 0.0:
        return 0.0
    return dot / (norm_left * norm_right)


@dataclass(frozen=True)
class NeighbourVerdict:
    item_id: str
    text: str
    validation_group: str
    expected_role: str
    scoreable: bool
    neighbour_id: str
    neighbour_text: str
    predicted_role: str
    correct: bool


@dataclass(frozen=True)
class ArmAResult:
    provider_kind: str
    exclude_duplicate_texts: bool
    verdicts: Tuple[NeighbourVerdict, ...]
    group_accuracy: Tuple[Tuple[str, int, int], ...]
    overall_correct: int
    overall_scoreable: int

    @property
    def overall_accuracy(self) -> float:
        return (
            self.overall_correct / self.overall_scoreable
            if self.overall_scoreable
            else 0.0
        )


def run_arm_a(
    items: Tuple[CorpusItem, ...],
    provider=None,
    exclude_duplicate_texts: bool = False,
) -> ArmAResult:
    provider = provider or select_provider()
    vectors = [provider.vector(item.text) for item in items]
    verdicts = []
    for index, item in enumerate(items):
        scoreable = item.validation_group != "unrelated_distractor"
        best: Optional[Tuple[float, int]] = None
        for other_index, other in enumerate(items):
            if other_index == index:
                continue
            if exclude_duplicate_texts and other.text == item.text:
                continue
            score = cosine(vectors[index], vectors[other_index])
            if best is None or score > best[0]:
                best = (score, other_index)
        neighbour = items[best[1]]
        verdicts.append(
            NeighbourVerdict(
                item_id=item.item_id, text=item.text,
                validation_group=item.validation_group,
                expected_role=item.expected_role,
                scoreable=scoreable,
                neighbour_id=neighbour.item_id,
                neighbour_text=neighbour.text,
                predicted_role=neighbour.expected_role,
                correct=scoreable and neighbour.expected_role == item.expected_role,
            )
        )
    groups: Dict[str, List[NeighbourVerdict]] = {}
    for verdict in verdicts:
        if verdict.scoreable:
            groups.setdefault(verdict.validation_group, []).append(verdict)
    group_accuracy = tuple(
        (group, sum(1 for v in members if v.correct), len(members))
        for group, members in sorted(groups.items())
    )
    return ArmAResult(
        provider_kind=provider.provider_kind,
        exclude_duplicate_texts=exclude_duplicate_texts,
        verdicts=tuple(verdicts),
        group_accuracy=group_accuracy,
        overall_correct=sum(c for _, c, _ in group_accuracy),
        overall_scoreable=sum(n for _, _, n in group_accuracy),
    )


# ---------------------------------------------------------------------------
# Shared leave-one-out contexts for B and C
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LooContext:
    held_out: int
    candidates: Tuple[RoleCandidate, ...]
    recurrence_table: Dict


def loo_contexts(items: Tuple[CorpusItem, ...]) -> Tuple[LooContext, ...]:
    texts = tuple(item.text for item in items)
    contexts = []
    for held_out in range(len(items)):
        other_indexes = tuple(i for i in range(len(items)) if i != held_out)
        other_layers = tuple(
            tuple(token.text for token in tokenize(texts[i])) for i in other_indexes
        )
        profiles = build_profiles(other_layers)
        other_candidates = tuple(
            generate_role_candidates(sentence_index=i, text=texts[i], profiles=profiles)
            for i in other_indexes
        )
        table = build_recurrence_table(other_candidates)
        held_candidates = generate_role_candidates(
            sentence_index=held_out, text=texts[held_out], profiles=profiles
        )
        contexts.append(
            LooContext(
                held_out=held_out,
                candidates=held_candidates,
                recurrence_table=table,
            )
        )
    return tuple(contexts)


def _slots(candidates: Tuple[RoleCandidate, ...]) -> Dict[str, Tuple[RoleCandidate, ...]]:
    grouped: Dict[str, List[RoleCandidate]] = {}
    for candidate in candidates:
        grouped.setdefault(candidate.slot_key, []).append(candidate)
    return {key: tuple(members) for key, members in grouped.items() if len(members) >= 2}


# ---------------------------------------------------------------------------
# Arm B: one-shot linear argmax over the same information
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SlotMargin:
    slot_key: str
    margin: float


def _linear_score(
    candidate: RoleCandidate, normalized_q: float, table: Dict
) -> float:
    return (
        normalized_q
        + W_PATTERN * candidate.pattern_evidence
        + W_FIELD * candidate.profile_fit
        + recurrence_support(table, candidate)
    )


def run_arm_b_for_item(
    context: LooContext,
) -> Tuple[Tuple[WinnerTuple, ...], Tuple[SlotMargin, ...]]:
    winners = []
    margins = []
    for slot_key, members in sorted(_slots(context.candidates).items()):
        normalized = ExistenceBudget(total_q=1.0).normalize(
            {c.candidate_id: c.prior for c in members}
        )
        scored = sorted(
            (
                (_linear_score(c, normalized[c.candidate_id], context.recurrence_table), c)
                for c in members
            ),
            key=lambda pair: pair[0],
            reverse=True,
        )
        top_score, top = scored[0]
        runner_score = scored[1][0] if len(scored) > 1 else 0.0
        winners.append(
            WinnerTuple(
                slot_key=slot_key, role_type=top.role_type,
                source_term=top.source_term, target_term=top.target_term,
                negated=top.negated, deferred=False,
                margin_final=top_score - runner_score,
            )
        )
        margins.append(SlotMargin(slot_key=slot_key, margin=top_score - runner_score))
    return tuple(winners), tuple(margins)


# ---------------------------------------------------------------------------
# Arm C: full kernel dynamics on the same contexts
# ---------------------------------------------------------------------------

def run_arm_c_for_item(
    context: LooContext, sentence_ref: str
) -> Tuple[Tuple[WinnerTuple, ...], Tuple[SlotMargin, ...]]:
    winners = []
    margins = []
    for slot_key, members in sorted(_slots(context.candidates).items()):
        result = run_slot_competition(
            slot_key=slot_key, sentence_ref=sentence_ref,
            candidates=members, recurrence_table=context.recurrence_table,
        )
        winner = next(
            c for c in result.candidates if c.candidate_id == result.final_winner_id
        )
        winners.append(
            WinnerTuple(
                slot_key=slot_key, role_type=winner.role_type,
                source_term=winner.source_term, target_term=winner.target_term,
                negated=winner.negated, deferred=result.deferred,
                margin_final=result.margin_final,
            )
        )
        margins.append(SlotMargin(slot_key=slot_key, margin=result.margin_final))
    return tuple(winners), tuple(margins)


# ---------------------------------------------------------------------------
# Aggregation and the declared decision table
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class StructuredArmResult:
    arm: str
    verdicts: Tuple[ItemVerdict, ...]
    margins: Tuple[SlotMargin, ...]
    group_accuracy: Tuple[Tuple[str, int, int], ...]
    overall_correct: int
    overall_scoreable: int
    syntax_margin_mean: float
    ambiguous_margin_mean: float

    @property
    def overall_accuracy(self) -> float:
        return (
            self.overall_correct / self.overall_scoreable
            if self.overall_scoreable
            else 0.0
        )

    @property
    def separation(self) -> float:
        if self.ambiguous_margin_mean <= 0.0:
            return 0.0
        return self.syntax_margin_mean / self.ambiguous_margin_mean


def _structured_result(
    arm: str,
    items: Tuple[CorpusItem, ...],
    per_item_winners: Tuple[Tuple[WinnerTuple, ...], ...],
    margins: Tuple[SlotMargin, ...],
) -> StructuredArmResult:
    verdicts = tuple(
        evaluate_item(item, winners)
        for item, winners in zip(items, per_item_winners)
    )
    groups: Dict[str, List[ItemVerdict]] = {}
    for verdict in verdicts:
        if verdict.scoreable:
            groups.setdefault(verdict.validation_group, []).append(verdict)
    group_accuracy = tuple(
        (group, sum(1 for v in members if v.correct), len(members))
        for group, members in sorted(groups.items())
    )
    syntax = [
        m.margin for m in margins
        if any(m.slot_key.startswith(prefix) for prefix in SYNTAX_SLOT_PREFIXES)
    ]
    ambiguous = [m.margin for m in margins if m.slot_key.startswith(AMBIGUOUS_SLOT_PREFIX)]
    return StructuredArmResult(
        arm=arm,
        verdicts=verdicts,
        margins=margins,
        group_accuracy=group_accuracy,
        overall_correct=sum(c for _, c, _ in group_accuracy),
        overall_scoreable=sum(n for _, _, n in group_accuracy),
        syntax_margin_mean=sum(syntax) / len(syntax) if syntax else 0.0,
        ambiguous_margin_mean=sum(ambiguous) / len(ambiguous) if ambiguous else 0.0,
    )


# The verdict run_ablation currently yields on the controlled corpus. It is
# the single authoritative copy: ablation_20_8e_check verifies it equals the
# full ablation's computed verdict (the expensive proof, run in that suite's
# own gate), so doc_check can check STATE's anchor against it with a cheap
# string compare instead of re-running the whole ablation (REGRESSION-PERF-1).
EXPECTED_VERDICT = "kernel_weak_edge"


def decide_verdict(
    b_accuracy: float, c_accuracy: float, b_separation: float, c_separation: float
) -> str:
    if c_accuracy < b_accuracy:
        return "kernel_harmful"
    if c_accuracy > b_accuracy:
        return "kernel_strong"
    if c_separation > b_separation:
        return "kernel_weak_edge"
    return "kernel_invisible"


@dataclass(frozen=True)
class AblationReport:
    arm_a: ArmAResult
    arm_a_nodup: ArmAResult
    arm_b: StructuredArmResult
    arm_c: StructuredArmResult
    verdict: str


def run_ablation(items: Optional[Tuple[CorpusItem, ...]] = None) -> AblationReport:
    items = items or load_items()
    contexts = loo_contexts(items)

    b_winners, b_margins = [], []
    c_winners, c_margins = [], []
    for context in contexts:
        item = items[context.held_out]
        sentence_ref = f"sentence:s{context.held_out:02d}:{item.text}"
        winners_b, margins_b = run_arm_b_for_item(context)
        winners_c, margins_c = run_arm_c_for_item(context, sentence_ref)
        b_winners.append(winners_b)
        b_margins.extend(margins_b)
        c_winners.append(winners_c)
        c_margins.extend(margins_c)

    arm_b = _structured_result("B_direct_argmax", items, tuple(b_winners), tuple(b_margins))
    arm_c = _structured_result("C_kernel_dynamics", items, tuple(c_winners), tuple(c_margins))
    arm_a = run_arm_a(items)
    arm_a_nodup = run_arm_a(items, exclude_duplicate_texts=True)
    verdict = decide_verdict(
        arm_b.overall_accuracy, arm_c.overall_accuracy,
        arm_b.separation, arm_c.separation,
    )
    return AblationReport(
        arm_a=arm_a, arm_a_nodup=arm_a_nodup,
        arm_b=arm_b, arm_c=arm_c, verdict=verdict,
    )


__all__ = [
    "ABLATION_VERSION",
    "AblationReport",
    "ArmAResult",
    "CharBagProvider",
    "CharUnigramProvider",
    "LooContext",
    "NeighbourVerdict",
    "SlotMargin",
    "StructuredArmResult",
    "cosine",
    "decide_verdict",
    "loo_contexts",
    "run_ablation",
    "run_arm_a",
    "run_arm_b_for_item",
    "run_arm_c_for_item",
    "select_provider",
]
