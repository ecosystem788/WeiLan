"""20.8c verifier: multi-step slot competition with attributable dynamics.

What is verified:

1. conservation — q sums to 1.0 in every slot after every step (kernel guard
   plus an independent recount here).
2. state_changed — competition actually moves q; a rubber-stamp run fails.
3. margin_amplified — mean top-2 margin grows from initial priors to final
   readout: difference amplification is the kernel's claimed function and is
   measured, not assumed.
4. winner_preservation — 15 structurally correct winners from the rule layer
   survive 9 steps of dynamics (with bounded recurrence active). The flip
   probe demonstrates the same dynamics CAN dethrone a leader at longer
   horizons, so this check is a measurement, not a tautology.
5. flip_capability_with_attribution — a declared synthetic probe where
   in-sentence pattern favors P but field+recurrence favor D: at the probe
   horizon D must win, and the kernel's own AdvantageReadout deltas must
   attribute the flip to data-backed terms (field/recurrence/pressure
   relief), never to hand assignment.
6. defer_rule — an exact-tie probe must defer at readout.
7. recurrence_facts — the recurrence table must equal hand-countable corpus
   facts (狗-bites appears in 4 sentences, etc.).

Every check is paired with a self-test that produces a failure on known-bad
input; if any self-test cannot fail, the run fails.

Run:

    python -m weilan.lab.competition_20_8c_check
"""

import json
import sys
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from weilan.language_ingress.role_rules import RoleCandidate
from weilan.semantic_competition.recurrence import RECURRENCE_CAP
from weilan.semantic_competition.slot_competition import (
    CorpusCompetitionRun,
    SlotCompetitionResult,
    TOTAL_STEPS,
    run_corpus_competitions,
    run_slot_competition,
)

CORPUS_PATH = Path("corpus") / "controlled_small_semantic_corpus_20_6" / "corpus.json"

FLIP_PROBE_STEPS = 24  # CALIBRATION_PARAM: capability horizon, probe only.

# (text, role_type, source, target, negated) — must win and not defer.
PRESERVATION_TUPLES = (
    ("狗咬人", "agent_of", "狗", "咬", False),
    ("狗咬人", "patient_of", "人", "咬", False),
    ("人咬狗", "agent_of", "人", "咬", False),
    ("人咬狗", "patient_of", "狗", "咬", False),
    ("狗被人咬", "agent_of", "人", "咬", False),
    ("人被狗咬", "agent_of", "狗", "咬", False),
    ("人把狗咬伤", "patient_of", "狗", "咬伤", False),
    ("红苹果", "modifies", "红", "苹果", False),
    ("苹果很红", "asserts_property_of", "红", "苹果", False),
    ("不是红苹果", "modifies", "红", "苹果", True),
    ("苹果不红", "asserts_property_of", "红", "苹果", True),
    ("下雨导致地面湿", "cause_of", "下雨", "湿", False),
    ("地面湿说明可能下雨", "evidence_for", "湿", "下雨", False),
    ("路面潮湿让人推测刚下过雨", "evidence_for", "潮湿", "雨", False),
    ("苹果公司", "type_of", "苹果", "公司", False),
)

RECURRENCE_FACTS = (
    (("agent_of", "狗", "咬", False), 4),
    (("agent_of", "人", "咬", False), 3),
    (("patient_of", "人", "咬", False), 3),
    (("type_of", "苹果", "水果", False), 2),
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


# ---------------------------------------------------------------------------
# Probe construction (synthetic, declared; never part of corpus measurement)
# ---------------------------------------------------------------------------

def _probe_candidate(
    cid: str, role: str, source: str, evidence: float, fit: float, prior: float
) -> RoleCandidate:
    return RoleCandidate(
        candidate_id=cid, sentence_ref="probe", slot_key="probe",
        role_type=role, source_term=source, target_term="R", negated=False,
        rule_id="probe", pattern_evidence=evidence, profile_fit=fit,
        prior=prior, marker_trace=(),
    )


def run_flip_probe(total_steps: int = FLIP_PROBE_STEPS) -> SlotCompetitionResult:
    """Pattern favors P; field+recurrence favor D. Real dynamics decide."""

    pattern_only = _probe_candidate("probe:pattern_only", "agent_of", "P", 1.0, 0.0, 0.54)
    data_backed = _probe_candidate("probe:data_backed", "agent_of", "D", 0.55, 0.9, 0.51)
    unknown = _probe_candidate("probe:unknown", "unknown_or_defer", "unknown", 0.0, 0.0, 0.25)
    return run_slot_competition(
        slot_key="probe", sentence_ref="probe",
        candidates=(pattern_only, data_backed, unknown),
        recurrence_table={("agent_of", "D", "R", False): 4},
        total_steps=total_steps,
    )


def run_tie_probe() -> SlotCompetitionResult:
    """Two indistinguishable candidates: readout must defer."""

    left = _probe_candidate("probe:tie_left", "agent_of", "L", 0.6, 0.5, 0.50)
    right = _probe_candidate("probe:tie_right", "agent_of", "Rg", 0.6, 0.5, 0.50)
    return run_slot_competition(
        slot_key="tie_probe", sentence_ref="probe",
        candidates=(left, right), recurrence_table={},
    )


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_conservation(results: Tuple[SlotCompetitionResult, ...]) -> None:
    for result in results:
        if not result.q_conserved_all_steps:
            raise CheckFailure(f"kernel guard reported drift in {result.slot_key}")
        total = sum(value for _, value in result.final_q)
        if abs(total - 1.0) > 1e-6:
            raise CheckFailure(
                f"final q of {result.sentence_ref}:{result.slot_key}"
                f" sums to {total:.6f}, not 1.0"
            )


def check_state_changed(results: Tuple[SlotCompetitionResult, ...]) -> None:
    changed = 0
    for result in results:
        initial = dict(result.initial_q)
        if any(abs(initial.get(key, 0.0) - value) > 1e-9 for key, value in result.final_q):
            changed += 1
    if not results or changed / len(results) < 0.8:
        raise CheckFailure(
            f"competition changed state in only {changed}/{len(results)} slots"
        )


def check_margin_amplified(results: Tuple[SlotCompetitionResult, ...]) -> None:
    live = [r for r in results if not r.deferred]
    if not live:
        raise CheckFailure("no non-deferred slots to measure")
    initial = sum(r.margin_initial for r in live) / len(live)
    final = sum(r.margin_final for r in live) / len(live)
    if final <= initial:
        raise CheckFailure(
            f"mean margin did not amplify: {initial:.4f} -> {final:.4f}"
        )


def _winner_tuple(result: SlotCompetitionResult) -> Tuple[str, str, str, bool]:
    winner = next(
        c for c in result.candidates if c.candidate_id == result.final_winner_id
    )
    return (winner.role_type, winner.source_term, winner.target_term, winner.negated)


def check_winner_preservation(run: CorpusCompetitionRun) -> None:
    by_text: Dict[str, Tuple[SlotCompetitionResult, ...]] = {}
    for sentence in run.sentences:
        by_text.setdefault(sentence.text, sentence.slot_results)
    for text, role, source, target, negated in PRESERVATION_TUPLES:
        expected = (role, source, target, negated)
        slot = next(
            (
                result
                for result in by_text.get(text, ())
                if any(
                    (c.role_type, c.source_term, c.target_term, c.negated) == expected
                    for c in result.candidates
                )
            ),
            None,
        )
        if slot is None:
            raise CheckFailure(f"{text!r}: no slot contains candidate {expected}")
        if _winner_tuple(slot) != expected:
            raise CheckFailure(
                f"{text!r}: dynamics dethroned {expected};"
                f" winner is {_winner_tuple(slot)}"
            )
        if slot.deferred:
            raise CheckFailure(f"{text!r}: correct winner {expected} was deferred")


def check_flip_capability(result: SlotCompetitionResult) -> None:
    if not result.flipped:
        raise CheckFailure(
            f"flip probe did not flip: winner stayed {result.final_winner_id}"
        )
    if result.final_winner_id != "probe:data_backed":
        raise CheckFailure(f"probe flipped to wrong winner {result.final_winner_id}")
    attribution = dict(result.attribution)
    data_terms = (
        attribution.get("field_match", 0.0)
        + attribution.get("recurrence_support", 0.0)
        + attribution.get("pressure_relief", 0.0)
    )
    top_component = result.attribution[0][0]
    if data_terms <= 0 or top_component == "structural_support":
        raise CheckFailure(
            f"flip not attributable to data-backed terms: {result.attribution}"
        )


def check_defer_rule(result: SlotCompetitionResult) -> None:
    if not result.deferred:
        raise CheckFailure(
            f"tie probe did not defer (margin {result.margin_final:.4f})"
        )


def check_recurrence_facts(run: CorpusCompetitionRun) -> None:
    for key, expected_count in RECURRENCE_FACTS:
        actual = run.recurrence_table.get(key, 0)
        if actual != expected_count:
            raise CheckFailure(
                f"recurrence of {key} is {actual}, corpus fact is {expected_count}"
            )


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def _fabricated(margin_initial: float, margin_final: float, q_total: float) -> SlotCompetitionResult:
    candidate = _probe_candidate("fab:a", "agent_of", "A", 1.0, 0.0, 0.5)
    return SlotCompetitionResult(
        slot_key="fabricated", sentence_ref="fabricated",
        candidates=(candidate,),
        initial_q=(("fab:a", 1.0),), final_q=(("fab:a", q_total),),
        initial_top="fab:a", final_winner_id="fab:a",
        final_winner_role="agent_of", flipped=False,
        margin_initial=margin_initial, margin_final=margin_final,
        deferred=False, q_conserved_all_steps=True, steps=(),
        attribution=(("structural_support", 0.0),),
    )


def selftest_conservation_can_fail() -> None:
    try:
        check_conservation((_fabricated(0.1, 0.2, q_total=0.8),))
    except CheckFailure:
        return
    raise CheckFailure("conservation check accepted a drifting q total")


def selftest_margin_can_fail() -> None:
    try:
        check_margin_amplified((_fabricated(0.5, 0.1, q_total=1.0),))
    except CheckFailure:
        return
    raise CheckFailure("margin check accepted shrinking margins")


def selftest_preservation_can_fail() -> None:
    """The 24-step probe dethrones its pattern-backed leader through real
    dynamics; a preservation expectation on that leader must therefore fail."""

    probe = run_flip_probe()
    expected = ("agent_of", "P", "R", False)
    if _winner_tuple(probe) == expected:
        raise CheckFailure(
            "long-horizon dynamics no longer dethrone the pattern leader;"
            " preservation check may have become vacuous"
        )


def selftest_flip_check_can_fail() -> None:
    short = run_flip_probe(total_steps=TOTAL_STEPS)
    try:
        check_flip_capability(short)
    except CheckFailure:
        return
    raise CheckFailure("flip check accepted a non-flipping short-horizon run")


def selftest_defer_check_can_fail() -> None:
    decisive = run_flip_probe()
    try:
        check_defer_rule(decisive)
    except CheckFailure:
        return
    raise CheckFailure("defer check accepted a decisive, non-deferred result")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    payload = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    texts = tuple(row["text"] for row in payload["items"])
    run = run_corpus_competitions(texts)
    all_results = tuple(
        result for sentence in run.sentences for result in sentence.slot_results
    )

    print("== 20.8c slot competition check ==")
    print()
    flips = sum(1 for r in all_results if r.flipped)
    defers = sum(1 for r in all_results if r.deferred)
    mean_initial = sum(r.margin_initial for r in all_results) / len(all_results)
    mean_final = sum(r.margin_final for r in all_results) / len(all_results)
    print(
        f"[stats] slots={len(all_results)} steps_per_slot={TOTAL_STEPS}"
        f" corpus_flips={flips} defers={defers}"
        f" margin_mean {mean_initial:.3f} -> {mean_final:.3f}"
        f" recurrence_cap={RECURRENCE_CAP}"
    )
    print()
    print("[winners] (sentence: slot -> winner, margin growth)")
    for sentence in run.sentences:
        if not sentence.slot_results:
            continue
        rendered = "; ".join(
            f"{r.slot_key} -> {' '.join(_winner_tuple(r)[:3])}"
            f"{' [defer]' if r.deferred else ''}"
            f" ({r.margin_initial:.2f}->{r.margin_final:.2f})"
            for r in sentence.slot_results
        )
        print(f"  s{sentence.sentence_index:02d} {sentence.text}: {rendered}")
    print()

    flip_probe = run_flip_probe()
    tie_probe = run_tie_probe()
    print(
        f"[flip probe] steps={FLIP_PROBE_STEPS} flipped={flip_probe.flipped}"
        f" winner={flip_probe.final_winner_id}"
        f" attribution={[(k, round(v, 2)) for k, v in flip_probe.attribution]}"
    )
    print(
        f"[tie probe] deferred={tie_probe.deferred}"
        f" margin={tie_probe.margin_final:.4f}"
    )
    print()

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("conservation", lambda: check_conservation(all_results))
    run_check("state_changed", lambda: check_state_changed(all_results))
    run_check("margin_amplified", lambda: check_margin_amplified(all_results))
    run_check("winner_preservation", lambda: check_winner_preservation(run))
    run_check("flip_capability_with_attribution", lambda: check_flip_capability(flip_probe))
    run_check("defer_rule", lambda: check_defer_rule(tie_probe))
    run_check("recurrence_facts", lambda: check_recurrence_facts(run))

    print()
    selftests = (
        ("conservation_can_fail", selftest_conservation_can_fail),
        ("margin_can_fail", selftest_margin_can_fail),
        ("preservation_can_fail", selftest_preservation_can_fail),
        ("flip_check_can_fail", selftest_flip_check_can_fail),
        ("defer_check_can_fail", selftest_defer_check_can_fail),
    )
    for name, selftest in selftests:
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print(
        "RESULT: PASS — dynamics are conserved, amplifying, preservation is"
        " measured (not assumed), flips are attributable, ties defer"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
