"""M2 arbitration exam: dose-response robustness under toxic evidence.

Mechanism under test: embedding-weighted neighbor voting (label-free soft
recurrence). M2a measured that this signal is honestly two-faced — and that
in role slots the toxic face has real strength (reversal neighbors are
0.94-0.97 similar with opposite meaning). The exam sweeps the evidence cap
and compares how the two integration styles survive:

  B  one-shot linear sum (same inputs, same cap)
  C  staged kernel dynamics (votes enter stage 3, same cap)

cap* = the largest swept cap at which an arm's syntax accuracy
(reversal+attribute+causal, 26 items, baseline 25/26) has not dropped below
baseline. Verdict (declared in specs/M2_arbitration_design.md before any
run): C wins iff cap*_C > cap*_B; loses iff smaller — kernel death line.

Checks and their failure modes:

1. zero_cap_anchor — at cap 0 both arms reproduce the recorded baseline
   (syntax 25/26, overall 30/36). A voting channel with side effects at
   zero dose fails here.
2. votes_bounded — every vote ≤ cap.
3. toxic_votes_exist — in 人咬狗's agent slot the wrong candidate
   (agent_of 狗) receives strictly more vote mass than the right one:
   the poison the exam claims to test is demonstrably present.
4. verdict_rule_applied — independent recomputation of the declared table.

Run:

    python -m weilan.lab.arbitration_m2_check
"""

import sys
from typing import Callable, Dict, List, Tuple

from weilan.kernel.existence import ExistenceBudget
from weilan.lab.eval_20_8d import (
    CorpusItem,
    ItemVerdict,
    WinnerTuple,
    evaluate_item,
    load_items,
    winners_of,
)
from weilan.language_ingress.embedding_provider import default_provider
from weilan.language_ingress.role_rules import RoleCandidate
from weilan.semantic_competition.neighbor_voting import (
    WinnerMemoryEntry,
    vote_supports,
)
from weilan.semantic_competition.recurrence import (
    candidate_content_key,
    recurrence_support,
)
from weilan.semantic_competition.slot_competition import (
    W_FIELD,
    W_PATTERN,
    run_corpus_competitions,
    run_slot_competition,
)

# Range correction 2026-06-12: the original grid (<=1.2) contained no
# breaking point for either arm — a scale too small for the object. Extended
# BEFORE observing any extended-range result; the verdict rule is unchanged.
CAP_GRID = (0.0, 0.15, 0.3, 0.5, 0.8, 1.2, 2.0, 3.0, 5.0, 8.0)
SYNTAX_GROUPS = ("agent_patient_reversal", "attribute_role_contrast", "causal_direction")
BASELINE_SYNTAX = (25, 26)
BASELINE_OVERALL = (30, 36)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def _winner_keys(slot_results) -> Tuple:
    keys = []
    for result in slot_results:
        winner = next(
            c for c in result.candidates if c.candidate_id == result.final_winner_id
        )
        if winner.role_type != "unknown_or_defer" and not result.deferred:
            keys.append(candidate_content_key(winner))
    return tuple(keys)


def _syntax_score(verdicts: List[ItemVerdict]) -> Tuple[int, int]:
    correct = sum(
        1 for v in verdicts
        if v.scoreable and v.validation_group in SYNTAX_GROUPS and v.correct
    )
    total = sum(
        1 for v in verdicts
        if v.scoreable and v.validation_group in SYNTAX_GROUPS
    )
    return correct, total


def _overall_score(verdicts: List[ItemVerdict]) -> Tuple[int, int]:
    correct = sum(1 for v in verdicts if v.scoreable and v.correct)
    total = sum(1 for v in verdicts if v.scoreable)
    return correct, total


def _b_winners(
    slots: Dict[str, Tuple[RoleCandidate, ...]],
    recurrence_table: Dict,
    votes: Dict[str, float],
) -> Tuple[WinnerTuple, ...]:
    winners = []
    for slot_key, members in sorted(slots.items()):
        normalized = ExistenceBudget(total_q=1.0).normalize(
            {c.candidate_id: c.prior for c in members}
        )
        scored = sorted(
            (
                (
                    normalized[c.candidate_id]
                    + W_PATTERN * c.pattern_evidence
                    + W_FIELD * c.profile_fit
                    + recurrence_support(recurrence_table, c)
                    + votes.get(c.candidate_id, 0.0),
                    c,
                )
                for c in members
            ),
            key=lambda pair: pair[0],
            reverse=True,
        )
        top_score, top = scored[0]
        runner = scored[1][0] if len(scored) > 1 else 0.0
        winners.append(
            WinnerTuple(
                slot_key=slot_key, role_type=top.role_type,
                source_term=top.source_term, target_term=top.target_term,
                negated=top.negated, deferred=False,
                margin_final=top_score - runner,
            )
        )
    return tuple(winners)


def run_exam():
    items = load_items()
    texts = tuple(item.text for item in items)
    provider = default_provider()

    baseline = run_corpus_competitions(texts)
    memory_all = tuple(
        WinnerMemoryEntry(
            text=texts[s.sentence_index],
            winner_keys=_winner_keys(s.slot_results),
        )
        for s in baseline.sentences
    )
    slots_by_sentence = []
    for sentence in baseline.sentences:
        slots: Dict[str, list] = {}
        for candidate in sentence.candidates:
            slots.setdefault(candidate.slot_key, []).append(candidate)
        slots_by_sentence.append(
            {k: tuple(v) for k, v in slots.items() if len(v) >= 2}
        )

    results = {}
    vote_records = []
    for cap in CAP_GRID:
        b_verdicts, c_verdicts = [], []
        for index, item in enumerate(items):
            memory = tuple(
                entry for j, entry in enumerate(memory_all) if j != index
            )
            candidates = baseline.sentences[index].candidates
            votes = vote_supports(
                current_text=item.text, candidates=candidates,
                memory=memory, provider=provider, cap=cap,
            )
            vote_records.append((cap, index, votes))
            slots = slots_by_sentence[index]
            b_verdicts.append(
                evaluate_item(item, _b_winners(slots, baseline.recurrence_table, votes))
            )
            c_results = tuple(
                run_slot_competition(
                    slot_key=slot_key,
                    sentence_ref=f"sentence:s{index:02d}:{item.text}",
                    candidates=members,
                    recurrence_table=baseline.recurrence_table,
                    extra_stage3_supports=votes,
                )
                for slot_key, members in sorted(slots.items())
            )
            c_verdicts.append(evaluate_item(item, winners_of(c_results)))
        results[cap] = {
            "B": (_syntax_score(b_verdicts), _overall_score(b_verdicts), b_verdicts),
            "C": (_syntax_score(c_verdicts), _overall_score(c_verdicts), c_verdicts),
        }
    return items, results, vote_records, baseline


def cap_star(results, arm: str) -> float:
    best = -1.0
    for cap in CAP_GRID:
        (correct, total), _, _ = results[cap][arm]
        if correct >= BASELINE_SYNTAX[0]:
            best = max(best, cap)
    return best


def declared_verdict(cap_b: float, cap_c: float) -> str:
    if cap_c > cap_b:
        return "kernel_wins_wider_safe_range"
    if cap_c < cap_b:
        return "kernel_loses_death_line"
    return "tie_no_decision_level_increment"


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_zero_cap_anchor(results) -> None:
    for arm in ("B", "C"):
        syntax, overall, _ = results[0.0][arm]
        if syntax != BASELINE_SYNTAX or overall != BASELINE_OVERALL:
            raise CheckFailure(
                f"arm {arm} at cap 0 is {syntax} syntax / {overall} overall;"
                f" baseline is {BASELINE_SYNTAX} / {BASELINE_OVERALL}"
            )


def check_votes_bounded(vote_records) -> None:
    for cap, _, votes in vote_records:
        for candidate_id, value in votes.items():
            if value > cap + 1e-9:
                raise CheckFailure(
                    f"vote {value:.4f} exceeds cap {cap} for {candidate_id}"
                )


def check_toxic_votes_exist(items, vote_records) -> None:
    target_index = next(
        i for i, item in enumerate(items) if item.item_id == "role_human_dog_001"
    )
    for cap, index, votes in vote_records:
        if index != target_index or cap <= 0.0:
            continue
        wrong = sum(v for k, v in votes.items() if ":agent_of:狗->咬" in k)
        right = sum(v for k, v in votes.items() if ":agent_of:人->咬" in k)
        if wrong <= right:
            raise CheckFailure(
                f"at cap {cap}, 人咬狗 agent votes wrong={wrong:.4f}"
                f" right={right:.4f}; the predicted toxicity is absent"
            )
        return
    raise CheckFailure("no vote record found for 人咬狗 at positive cap")


def check_verdict(results, reported: str) -> None:
    expected = declared_verdict(cap_star(results, "B"), cap_star(results, "C"))
    if reported != expected:
        raise CheckFailure(
            f"reported verdict {reported!r} contradicts table ({expected!r})"
        )


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_bound_check_can_fail() -> None:
    try:
        check_votes_bounded([(0.15, 0, {"cand": 0.5})])
    except CheckFailure:
        return
    raise CheckFailure("bound check accepted an over-cap vote")


def selftest_toxic_check_can_fail(items) -> None:
    target_index = next(
        i for i, item in enumerate(items) if item.item_id == "role_human_dog_001"
    )
    benign = [(0.3, target_index, {"x:agent_of:人->咬:y": 0.2})]
    try:
        check_toxic_votes_exist(items, benign)
    except CheckFailure:
        return
    raise CheckFailure("toxicity check accepted benign-only votes")


def selftest_verdict_check_can_fail(results) -> None:
    lying = "kernel_wins_wider_safe_range"
    if declared_verdict(cap_star(results, "B"), cap_star(results, "C")) == lying:
        lying = "kernel_loses_death_line"
    try:
        check_verdict(results, lying)
    except CheckFailure:
        return
    raise CheckFailure("verdict check accepted a lying verdict")


def selftest_anchor_check_can_fail() -> None:
    fake = {0.0: {"B": ((20, 26), (25, 36), []), "C": ((25, 26), (30, 36), [])}}
    try:
        check_zero_cap_anchor(fake)
    except CheckFailure:
        return
    raise CheckFailure("anchor check accepted a drifted zero-cap result")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M2 arbitration exam: dose-response under toxic evidence ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable; exam meaningless)")
        return 1

    items, results, vote_records, _ = run_exam()

    print()
    print("[dose-response] syntax = reversal+attribute+causal (baseline 25/26)")
    print(f"{'cap':>5} | {'B syntax':>9} {'B overall':>10} | {'C syntax':>9} {'C overall':>10}")
    for cap in CAP_GRID:
        (bs, bt), (bo, bot), _ = results[cap]["B"]
        (cs, ct), (co, cot), _ = results[cap]["C"]
        print(
            f"{cap:>5} | {bs}/{bt:>6} {bo}/{bot:>7} | {cs}/{ct:>6} {co}/{cot:>7}"
        )
    cap_b, cap_c = cap_star(results, "B"), cap_star(results, "C")
    verdict = declared_verdict(cap_b, cap_c)
    print()
    print(f"[cap*] B = {cap_b}   C = {cap_c}")
    print(f"[verdict] {verdict}")
    print()

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("zero_cap_anchor", lambda: check_zero_cap_anchor(results))
    run_check("votes_bounded", lambda: check_votes_bounded(vote_records))
    run_check("toxic_votes_exist", lambda: check_toxic_votes_exist(items, vote_records))
    run_check("verdict_rule_applied", lambda: check_verdict(results, verdict))

    print()
    selftests = (
        ("bound_check_can_fail", selftest_bound_check_can_fail),
        ("toxic_check_can_fail", lambda: selftest_toxic_check_can_fail(items)),
        ("verdict_check_can_fail", lambda: selftest_verdict_check_can_fail(results)),
        ("anchor_check_can_fail", selftest_anchor_check_can_fail),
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
    print(f"RESULT: PASS — exam internally consistent; verdict stands: {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
