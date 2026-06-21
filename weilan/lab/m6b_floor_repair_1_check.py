"""M6B-FLOOR-REPAIR-1 check: takes over the LIVE signal-side guard.

SCOPE-AUDIT's redline was decoupled to a historical anchor (the gate=0.2 scene).
This check owns the CURRENT live world after FLOOR-REPAIR-1 lowered the gate
(评测世界分层 — old bridge's plaque in the archive, new bridge's load sign here):

  - live PROPERTY_PAIR_THRESHOLD == FLOOR_REPAIR_DECLARED_GATE (0.1395), cap 0.4;
  - attribute safety window: 红 at its 30k property_score (6/43 ≈ 0.1395) wins the
    modifies role, while a zero-shot bare modifier (score 0) does NOT (it falls to
    type_of) — 治标降门收复 floor 而没放行零样本;
  - M1 zero-displacement under the live gate (marker 14/14·strict 0/4·few_shot 4/4);
  - layer6 contextual-cue scorer is direction-strict and SCOPED (default off →
    controlled baseline bit-unchanged; on → the three items saved; funnels rejected).

Each check is demonstrated to fail on a bad input. This is a pure-logic / small
end-to-end suite (no 30k stream, no frame replay); it enters the fast tier.

Run:

    python -m weilan.lab.m6b_floor_repair_1_check
"""

import sys
from typing import Callable, List, Optional

import weilan.language_ingress.role_rules as role_rules
from weilan.language_ingress.distribution_profile import WordDistributionProfile
from weilan.language_ingress.role_rules import generate_role_candidates
from weilan.lab.eval_20_8d import WinnerTuple, _polysemy_verdict, winners_of
from weilan.lab.generalization_m1_check import (
    load_corpus_texts,
    load_probe,
    run_condition,
)
from weilan.semantic_competition.slot_competition import run_slot_competition

# Live value FLOOR-REPAIR-1 declared (红's 30k property_score 6/43 ≈ 0.13953).
FLOOR_REPAIR_DECLARED_GATE = 0.1395
DECLARED_CAP = 0.4


class CheckFailure(Exception):
    """A declared live-world property did not hold."""


def _profile(word: str, occ: int, after_pred: int) -> WordDistributionProfile:
    return WordDistributionProfile(
        word=word, occurrence_count=occ,
        after_predicative_count=after_pred, after_nominal_intro_count=0,
    )


def _red_winner_role(
    red_after_pred: int, red_occ: int = 43, *, gate: Optional[float] = None
) -> Optional[str]:
    """Full bare-prenominal pipeline for 红苹果; return 红's (live) winner role.

    红 property_score = red_after_pred / red_occ. Optional gate monkeypatch
    (restored in finally). Runs real candidate generation + slot competition —
    winner, not mere candidate presence (the type_of branch also emits a modifies
    *rival*, so candidate presence alone would be misleading).
    """

    saved = role_rules.PROPERTY_PAIR_THRESHOLD
    if gate is not None:
        role_rules.PROPERTY_PAIR_THRESHOLD = gate
    try:
        profiles = {
            "红": _profile("红", red_occ, red_after_pred),
            "苹果": _profile("苹果", 41, 1),
        }
        candidates = generate_role_candidates(
            sentence_index=0, text="红苹果", profiles=profiles
        )
        slots: dict = {}
        for candidate in candidates:
            slots.setdefault(candidate.slot_key, []).append(candidate)
        results = tuple(
            run_slot_competition(
                slot_key=slot_key, sentence_ref="floor_repair_1:红苹果",
                candidates=tuple(members), recurrence_table={},
            )
            for slot_key, members in sorted(slots.items())
            if len(members) >= 2
        )
        winners = winners_of(results)
    finally:
        role_rules.PROPERTY_PAIR_THRESHOLD = saved
    for winner in winners:
        if winner.source_term == "红" and not winner.deferred:
            return winner.role_type
    return None


def _w(role: str, src: str, tgt: str, *, deferred: bool = False) -> WinnerTuple:
    return WinnerTuple(
        slot_key=f"{role}:{src}:{tgt}", role_type=role, source_term=src,
        target_term=tgt, negated=False, deferred=deferred, margin_final=1.0,
    )


_CUE_SAVE = (
    ("type_of", "苹果", "汁水"),
    ("modifies", "果园", "苹果"),
    ("asserts_property_of", "甜", "苹果"),
)
_CUE_FUNNEL = (
    ("apple_fruit", ("type_of", "汁水", "苹果")),             # direction wrong
    ("apple_fruit", ("modifies", "汁水", "苹果")),             # relation+direction wrong
    ("apple_fruit", ("type_of", "苹果", "公司")),              # company head as fruit
    ("apple_company", ("asserts_property_of", "甜", "苹果")),  # fruit cue cross-sense
)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_live_gate_declared() -> None:
    if role_rules.PROPERTY_PAIR_THRESHOLD != FLOOR_REPAIR_DECLARED_GATE:
        raise CheckFailure(
            f"live gate {role_rules.PROPERTY_PAIR_THRESHOLD} != declared "
            f"{FLOOR_REPAIR_DECLARED_GATE}"
        )
    if role_rules.SVO_LEFT_PROPERTY_CAP != DECLARED_CAP:
        raise CheckFailure(
            f"SVO cap moved to {role_rules.SVO_LEFT_PROPERTY_CAP}, must stay {DECLARED_CAP}"
        )


def check_attribute_safety_window() -> None:
    # 红 at its 30k property_score (6/43 ≈ 0.1395) recovers the modifies winner.
    if _red_winner_role(6) != "modifies":
        raise CheckFailure("红 (0.1395) did not recover the modifies winner")
    # A bare modifier just below the gate (score 0.10 > neighbour, < 0.1395) is
    # held to type_of by the gate — a real boundary, not放行一切-below-0.2.
    if _red_winner_role(10, 100) == "modifies":
        raise CheckFailure("a 0.10 modifier (below the 0.1395 gate) wrongly won modifies")
    # A zero-shot bare modifier (score 0) never wins modifies.
    if _red_winner_role(0) == "modifies":
        raise CheckFailure("zero-shot bare modifier (score 0) wrongly won modifies")


def check_m1_zero_displacement() -> None:
    probe, texts = load_probe(), load_corpus_texts()
    strict = run_condition("strict", probe, texts)
    few = run_condition("few_shot", probe, texts)
    got = (
        f"{strict['marker_correct']}/{strict['marker_total']}",
        f"{strict['profile_correct']}/{strict['profile_total']}",
        f"{few['profile_correct']}/{few['profile_total']}",
    )
    if got != ("14/14", "0/4", "4/4"):
        raise CheckFailure(f"M1 displaced under live gate: marker/strict/few={got}")


def check_layer6_cue_scoped_and_no_funnel() -> None:
    for role, src, tgt in _CUE_SAVE:
        winner = (_w(role, src, tgt),)
        off = _polysemy_verdict("type_of:apple_fruit", winner, accept_context_cues=False)[0]
        on = _polysemy_verdict("type_of:apple_fruit", winner, accept_context_cues=True)[0]
        if off or not on:
            raise CheckFailure(f"cue {(role, src, tgt)} not scoped (off={off} on={on})")
    if _polysemy_verdict(
        "type_of:apple_fruit",
        (_w("asserts_property_of", "甜", "苹果", deferred=True),),
        accept_context_cues=True,
    )[0]:
        raise CheckFailure("deferred (non-closed) winner wrongly accepted as a cue")
    for label, signature in _CUE_FUNNEL:
        if _polysemy_verdict(
            f"type_of:{label}", (_w(*signature),), accept_context_cues=True
        )[0]:
            raise CheckFailure(f"funnel: {signature} wrongly scored for {label}")


# ---------------------------------------------------------------------------
# Mutation self-tests (each demonstrates a real bad path is rejected)
# ---------------------------------------------------------------------------

def selftest_gate_tamper_caught() -> None:
    saved = role_rules.PROPERTY_PAIR_THRESHOLD
    role_rules.PROPERTY_PAIR_THRESHOLD = 0.1
    try:
        try:
            check_live_gate_declared()
        except CheckFailure:
            return
        raise CheckFailure("live-gate check passed a tampered gate")
    finally:
        role_rules.PROPERTY_PAIR_THRESHOLD = saved


def selftest_below_gate_leaks_when_gate_dropped() -> None:
    # The 0.1395 boundary is non-vacuous: the 0.10 modifier held to type_of above
    # passes as modifies once the gate drops below 0.10 (放行). This is exactly the
    # PROFILE-DRIFT re-trigger shape — gate低到放行就撞 M1.
    if _red_winner_role(10, 100, gate=0.09) != "modifies":
        raise CheckFailure("gate=0.09 did not let the below-gate 0.10 modifier through")


def selftest_cue_teeth_non_vacuous() -> None:
    # The funnel rejections are not blanket-False: a valid direction-strict cue
    # DOES score when accepted.
    if not _polysemy_verdict(
        "type_of:apple_fruit", (_w("type_of", "苹果", "汁水"),), accept_context_cues=True
    )[0]:
        raise CheckFailure("cue scorer vacuously rejects even a valid cue")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6B-FLOOR-REPAIR-1 check (live world) ==")
    failures: List[str] = []

    def run(name: str, action: Callable[[], None], kind: str) -> None:
        try:
            action()
            suffix = " (bad input rejected)" if kind == "self-test" else ""
            print(f"[{kind}] {name}: PASS{suffix}")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[{kind}] {name}: FAIL — {failure}")

    for name, action in (
        ("live_gate_declared", check_live_gate_declared),
        ("attribute_safety_window", check_attribute_safety_window),
        ("m1_zero_displacement", check_m1_zero_displacement),
        ("layer6_cue_scoped_and_no_funnel", check_layer6_cue_scoped_and_no_funnel),
    ):
        run(name, action, "check")

    print()
    for name, action in (
        ("gate_tamper_caught", selftest_gate_tamper_caught),
        ("below_gate_leaks_when_gate_dropped", selftest_below_gate_leaks_when_gate_dropped),
        ("cue_teeth_non_vacuous", selftest_cue_teeth_non_vacuous),
    ):
        run(name, action, "self-test")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS — live gate owned, safety window holds, cue scoped & no funnel")
    return 0


if __name__ == "__main__":
    sys.exit(main())
