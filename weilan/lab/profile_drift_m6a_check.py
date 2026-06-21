"""M6a-PROFILE-DRIFT-1 regression check: a bare prenominal modifier survives
distribution-profile drift (the SVO "don't hard-exclude, compete" fix, form C).

Background (DECISIONS 2026-06-14): living open-vocabulary real news diluted
property_score(红)=after_predicative/occurrence past SVO_LEFT_PROPERTY_CAP, so
the SVO rule promoted the noun to a relation (verb) and EXCLUDED it from the
pair rule — the bare-attributive `modifies` slot never formed, and the
controlled floor dropped 30->29 at 5k. The fix (form C): the pair rule honors
the SVO/voice exclusion ONLY for its type_of branch; the modifies branches are
exempt. So a property-like head still forms `modifies` even when its noun was
chosen as the relation, while the relation word does not spawn spurious type_of
pairs (form A did, breaking m5a/m5c/overmerge).

This check needs no real stream: it synthesizes the drift (lowers the head
word's property_score by raising its occurrence count) and asserts the
structure still wins. Content words are never hard-coded — the head/right pair
is read from the controlled item and tokenized.

What is verified, and how it can fail:

  modifies_survives_profile_drift — with the head's property drifted into
  (PAIR_THRESHOLD, SVO_CAP) (the regime the old code lost: below the SVO cap so
  SVO grabs the noun, but still attributive enough to be a modifier), the
  competed winners still contain modifies(head, right). Before the fix this is
  RED; after form C it is GREEN.

Mutation self-test (teeth + boundary): drift the head BELOW PAIR_THRESHOLD —
now it is not property-like enough to be a bare modifier at all (it falls to
the type_of branch, which honors the exclusion), so modifies must DISAPPEAR.
This proves the check is non-vacuous and that the fix rescues only genuine
property-like heads (it does not invent modifiers), consistent with M1.

Run:

    python -m weilan.lab.profile_drift_m6a_check
"""

import sys
from dataclasses import replace
from math import ceil
from typing import Callable, Dict, List, Tuple

from weilan.lab.eval_20_8d import load_items
from weilan.language_ingress.distribution_profile import build_profiles, property_score
from weilan.language_ingress.marker_lexicon import is_marker
from weilan.language_ingress.role_rules import (
    PROPERTY_PAIR_THRESHOLD,
    SVO_LEFT_PROPERTY_CAP,
    generate_role_candidates,
)
from weilan.language_ingress.tokenizer import tokenize
from weilan.semantic_competition.slot_competition import run_slot_competition

ITEM_ID = "attr_mod_001"  # the bare-attributive item the drift corrupted
# Relative to the live gate, so self-consistent across FLOOR-REPAIR-1's降门.
DRIFT_INSIDE = (PROPERTY_PAIR_THRESHOLD + SVO_LEFT_PROPERTY_CAP) / 2.0  # ~0.27 now (gate 0.1395+cap 0.4); was ~0.30 at gate 0.2
DRIFT_BELOW = PROPERTY_PAIR_THRESHOLD * 0.75  # ~0.10 now, below the pair gate; was ~0.15 at gate 0.2


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def controlled_profiles():
    texts = [item.text for item in load_items()]
    layers = tuple(tuple(t.text for t in tokenize(s)) for s in texts)
    return build_profiles(layers)


def bare_pair(text: str) -> Tuple[int, int, str, str]:
    tokens = [t.text for t in tokenize(text)]
    contents = [i for i, t in enumerate(tokens) if not is_marker(t)]
    head = contents[0]
    right = head + 1
    if right >= len(tokens) or is_marker(tokens[right]):
        raise CheckFailure(f"{ITEM_ID} is not a bare adjacent pair: {tokens}")
    return head, right, tokens[head], tokens[right]


def competed_winners(text: str, profiles) -> List[Tuple[str, str, str]]:
    candidates = generate_role_candidates(
        sentence_index=900, text=text, profiles=profiles
    )
    slots: Dict[str, list] = {}
    for cand in candidates:
        slots.setdefault(cand.slot_key, []).append(cand)
    winners = []
    for slot_key, members in sorted(slots.items()):
        if len(members) < 2:
            continue
        result = run_slot_competition(
            slot_key=slot_key, sentence_ref=f"pd:{text}",
            candidates=tuple(members), recurrence_table={},
        )
        if result.deferred:
            continue
        winner = next(
            c for c in result.candidates if c.candidate_id == result.final_winner_id
        )
        if winner.role_type != "unknown_or_defer":
            winners.append((winner.role_type, winner.source_term, winner.target_term))
    return winners


def drift_head_to(base, head_term: str, target_property: float):
    """Return profiles with the head word's property_score driven to ~target by
    raising its occurrence count (simulating open-vocab non-attributive uses)."""

    profile = base[head_term]
    occ = max(profile.occurrence_count + 1,
              ceil(profile.after_predicative_count / target_property))
    drifted = dict(base)
    drifted[head_term] = replace(profile, occurrence_count=occ)
    return drifted


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6a-PROFILE-DRIFT-1 check ==")

    item = next(it for it in load_items() if it.item_id == ITEM_ID)
    head_idx, right_idx, head, right = bare_pair(item.text)
    base = controlled_profiles()
    base_prop = property_score(base, head)
    inside = drift_head_to(base, head, DRIFT_INSIDE)
    below = drift_head_to(base, head, DRIFT_BELOW)
    inside_prop = property_score(inside, head)
    below_prop = property_score(below, head)
    target = ("modifies", head, right)

    failures: List[str] = []

    # Construction sanity: baseline head attributive (>=cap); 'inside' drift in
    # (pair_threshold, cap) — the regime the old code lost; 'below' under the
    # pair threshold — not a bare modifier at all.
    ok_construct = (
        base_prop >= SVO_LEFT_PROPERTY_CAP
        and PROPERTY_PAIR_THRESHOLD < inside_prop < SVO_LEFT_PROPERTY_CAP
        and below_prop < PROPERTY_PAIR_THRESHOLD
    )
    if not ok_construct:
        print(f"RESULT: FAIL (cannot construct drift regimes:"
              f" base={base_prop:.3f} inside={inside_prop:.3f}"
              f" below={below_prop:.3f} cap={SVO_LEFT_PROPERTY_CAP}"
              f" pair_thr={PROPERTY_PAIR_THRESHOLD})")
        return 1
    print(
        f"  head={head!r} right={right!r} property base={base_prop:.3f}"
        f" -> inside-drift={inside_prop:.3f} (in ({PROPERTY_PAIR_THRESHOLD},"
        f"{SVO_LEFT_PROPERTY_CAP})), below-drift={below_prop:.3f}"
    )

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    def survives() -> None:
        winners = competed_winners(item.text, inside)
        if target not in winners:
            raise CheckFailure(
                f"under profile drift the bare modifier was lost: modifies"
                f"({head},{right}) not in winners {winners}"
            )

    run_check("modifies_survives_profile_drift", survives)

    # Mutation/boundary self-test: drift below the pair threshold -> not a
    # property-like head -> modifies must disappear (it falls to type_of, which
    # honors the exclusion). Proves the check has teeth and the fix only rescues
    # genuine attributive heads.
    try:
        below_winners = competed_winners(item.text, below)
        if target in below_winners:
            raise CheckFailure(
                "below the pair threshold modifies still appeared — the fix is"
                f" inventing modifiers (winners {below_winners})"
            )
        print("[self-test] below_threshold_loses: PASS (non-attributive head not rescued)")
    except CheckFailure as failure:
        failures.append(f"self-test below_threshold_loses: {failure}")
        print(f"[self-test] below_threshold_loses: FAIL — {failure}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS — bare prenominal modifier survives profile drift (form C)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
