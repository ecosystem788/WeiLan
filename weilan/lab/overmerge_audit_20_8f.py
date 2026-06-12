"""20.8f falsifiable overmerge audit.

The audit certifies that the pipeline keeps semantic contrasts apart: items
the corpus declares as contrasting must not receive identical semantic
content. Three design rules make it an audit rather than a blessing:

1. Identity is judged on content tuples (role_type, source_term,
   target_term, negated) — never on candidate id strings, which embed item
   ids and can never collide.
2. Vacuity is failure: a contrast pair whose compared signatures are empty
   certifies nothing and fails the audit.
3. The bad path is real: the corpus's duplicate texts (狗咬人 appears twice)
   give the detector a true-identity case through the actual pipeline, and
   the 20.8f check mutates the negation rule upstream to prove a collapsed
   contrast is caught end to end.

The audit is two-sided. Its first run fired on 狗咬人 vs 人被狗咬 — and the
investigation showed the firing was the audit's own bug: contrast_key encodes
SURFACE contrast (active vs passive), while those items share one
expected_role. The pipeline had correctly normalized voice. The corrected
criterion is semantic: items with different expected_role must keep distinct
signatures (overmerge side), and declared voice paraphrases with identical
expected_role must produce identical signatures (oversplit side).

This module is audit harness: it may read corpus annotations to know which
items are declared contrasts; signatures themselves come from the label-free
pipeline.
"""

from dataclasses import dataclass
from typing import Dict, FrozenSet, List, Optional, Tuple

from weilan.lab.eval_20_8d import (
    CorpusItem,
    WinnerTuple,
    load_items,
    winners_of,
)
from weilan.semantic_competition.slot_competition import run_corpus_competitions

OVERMERGE_AUDIT_VERSION = "overmerge_audit_20_8f.v1"

ContentTuple = Tuple[str, str, str, bool]
Signature = FrozenSet[ContentTuple]

# Declared contrast pairs: (pair_id, item_id_x, item_id_y, slot_kind_prefixes).
CONTRAST_PAIRS = (
    ("active_reversal", "role_dog_human_001", "role_human_dog_001", ("agent:", "patient:")),
    ("passive_reversal", "perturb_passive_dog_bitten", "perturb_passive_human_bitten", ("agent:", "patient:")),
    ("ba_reversal", "role_dog_human_003", "role_human_dog_003", ("agent:", "patient:")),
    ("modifies_vs_asserts", "perturb_attr_red_apple", "perturb_attr_apple_red", ("attr:",)),
    ("negation_of_asserts", "perturb_attr_apple_red", "perturb_attr_apple_not_red", ("attr:",)),
    ("negation_of_modifies", "perturb_attr_not_red_apple", "perturb_attr_red_apple", ("attr:",)),
    ("polysemy_company_vs_fruit", "perturb_type_apple_company", "perturb_type_apple_fruit", ("type:",)),
    ("polysemy_company_vs_product", "perturb_type_apple_company", "perturb_type_apple_phone", ("type:",)),
    ("causal_direction", "cause_rain_wet_001", "cause_wet_rain_001", ("clause",)),
)

# Voice paraphrases: different surface, identical expected_role. Their
# signatures must be EQUAL — the oversplit side of the audit.
PARAPHRASE_PAIRS = (
    ("active_vs_passive_dog_agent", "role_dog_human_001", "perturb_passive_human_bitten", ("agent:", "patient:")),
    ("active_vs_passive_human_agent", "role_human_dog_001", "perturb_passive_dog_bitten", ("agent:", "patient:")),
)


@dataclass(frozen=True)
class PairAuditResult:
    pair_id: str
    item_id_x: str
    item_id_y: str
    slot_kinds: Tuple[str, ...]
    signature_x: Signature
    signature_y: Signature
    non_vacuous: bool
    overmerge_detected: bool


@dataclass(frozen=True)
class ParaphraseAuditResult:
    pair_id: str
    item_id_x: str
    item_id_y: str
    slot_kinds: Tuple[str, ...]
    signature_x: Signature
    signature_y: Signature
    non_vacuous: bool
    oversplit_detected: bool


@dataclass(frozen=True)
class GlobalCollision:
    validation_group: str
    item_id_x: str
    item_id_y: str
    expected_role_x: str
    expected_role_y: str
    signature: Signature


@dataclass(frozen=True)
class OvermergeAuditReport:
    pair_results: Tuple[PairAuditResult, ...]
    paraphrase_results: Tuple[ParaphraseAuditResult, ...]
    global_collisions: Tuple[GlobalCollision, ...]
    item_signatures: Tuple[Tuple[str, Signature], ...]
    audit_passed: bool


def content_tuple(winner: WinnerTuple) -> ContentTuple:
    return (winner.role_type, winner.source_term, winner.target_term, winner.negated)


def item_signature(
    winners: Tuple[WinnerTuple, ...],
    slot_kinds: Optional[Tuple[str, ...]] = None,
) -> Signature:
    """Content-tuple signature of an item's live, non-unknown slot winners."""

    selected = []
    for winner in winners:
        if winner.deferred or winner.role_type == "unknown_or_defer":
            continue
        if slot_kinds is not None and not any(
            winner.slot_key.startswith(kind) for kind in slot_kinds
        ):
            continue
        selected.append(content_tuple(winner))
    return frozenset(selected)


def audit_pair(
    *,
    pair_id: str,
    item_id_x: str,
    item_id_y: str,
    slot_kinds: Tuple[str, ...],
    winners_x: Tuple[WinnerTuple, ...],
    winners_y: Tuple[WinnerTuple, ...],
) -> PairAuditResult:
    signature_x = item_signature(winners_x, slot_kinds)
    signature_y = item_signature(winners_y, slot_kinds)
    non_vacuous = bool(signature_x) and bool(signature_y)
    return PairAuditResult(
        pair_id=pair_id,
        item_id_x=item_id_x,
        item_id_y=item_id_y,
        slot_kinds=slot_kinds,
        signature_x=signature_x,
        signature_y=signature_y,
        non_vacuous=non_vacuous,
        overmerge_detected=non_vacuous and signature_x == signature_y,
    )


def audit_paraphrase_pair(
    *,
    pair_id: str,
    item_id_x: str,
    item_id_y: str,
    slot_kinds: Tuple[str, ...],
    winners_x: Tuple[WinnerTuple, ...],
    winners_y: Tuple[WinnerTuple, ...],
) -> ParaphraseAuditResult:
    signature_x = item_signature(winners_x, slot_kinds)
    signature_y = item_signature(winners_y, slot_kinds)
    non_vacuous = bool(signature_x) and bool(signature_y)
    return ParaphraseAuditResult(
        pair_id=pair_id,
        item_id_x=item_id_x,
        item_id_y=item_id_y,
        slot_kinds=slot_kinds,
        signature_x=signature_x,
        signature_y=signature_y,
        non_vacuous=non_vacuous,
        oversplit_detected=non_vacuous and signature_x != signature_y,
    )


def global_collision_scan(
    items: Tuple[CorpusItem, ...],
    signatures: Dict[str, Signature],
) -> Tuple[GlobalCollision, ...]:
    """Within each validation group, any two items with different
    expected_role but identical non-empty full signatures collide.

    The criterion is expected_role, not contrast_key: contrast_key encodes
    surface contrast (active vs passive share one meaning), and the audit
    must not punish correct voice normalization."""

    collisions: List[GlobalCollision] = []
    by_group: Dict[str, List[CorpusItem]] = {}
    for item in items:
        if item.validation_group != "unrelated_distractor":
            by_group.setdefault(item.validation_group, []).append(item)
    for group, members in sorted(by_group.items()):
        for index, left in enumerate(members):
            for right in members[index + 1:]:
                if left.expected_role == right.expected_role:
                    continue
                signature = signatures[left.item_id]
                if signature and signature == signatures[right.item_id]:
                    collisions.append(
                        GlobalCollision(
                            validation_group=group,
                            item_id_x=left.item_id,
                            item_id_y=right.item_id,
                            expected_role_x=left.expected_role,
                            expected_role_y=right.expected_role,
                            signature=signature,
                        )
                    )
    return tuple(collisions)


def run_overmerge_audit(
    items: Optional[Tuple[CorpusItem, ...]] = None,
) -> OvermergeAuditReport:
    items = items or load_items()
    texts = tuple(item.text for item in items)
    run = run_corpus_competitions(texts)
    winners_by_item: Dict[str, Tuple[WinnerTuple, ...]] = {
        item.item_id: winners_of(run.sentences[index].slot_results)
        for index, item in enumerate(items)
    }
    signatures = {
        item_id: item_signature(winners) for item_id, winners in winners_by_item.items()
    }

    pair_results = tuple(
        audit_pair(
            pair_id=pair_id,
            item_id_x=item_id_x,
            item_id_y=item_id_y,
            slot_kinds=slot_kinds,
            winners_x=winners_by_item[item_id_x],
            winners_y=winners_by_item[item_id_y],
        )
        for pair_id, item_id_x, item_id_y, slot_kinds in CONTRAST_PAIRS
    )
    paraphrase_results = tuple(
        audit_paraphrase_pair(
            pair_id=pair_id,
            item_id_x=item_id_x,
            item_id_y=item_id_y,
            slot_kinds=slot_kinds,
            winners_x=winners_by_item[item_id_x],
            winners_y=winners_by_item[item_id_y],
        )
        for pair_id, item_id_x, item_id_y, slot_kinds in PARAPHRASE_PAIRS
    )
    global_collisions = global_collision_scan(items, signatures)
    audit_passed = (
        all(result.non_vacuous for result in pair_results)
        and not any(result.overmerge_detected for result in pair_results)
        and all(result.non_vacuous for result in paraphrase_results)
        and not any(result.oversplit_detected for result in paraphrase_results)
        and not global_collisions
    )
    return OvermergeAuditReport(
        pair_results=pair_results,
        paraphrase_results=paraphrase_results,
        global_collisions=global_collisions,
        item_signatures=tuple(sorted(signatures.items())),
        audit_passed=audit_passed,
    )


__all__ = [
    "CONTRAST_PAIRS",
    "ContentTuple",
    "GlobalCollision",
    "OVERMERGE_AUDIT_VERSION",
    "OvermergeAuditReport",
    "PARAPHRASE_PAIRS",
    "PairAuditResult",
    "ParaphraseAuditResult",
    "Signature",
    "audit_pair",
    "audit_paraphrase_pair",
    "content_tuple",
    "global_collision_scan",
    "item_signature",
    "run_overmerge_audit",
]
