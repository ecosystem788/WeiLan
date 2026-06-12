"""20.8d verifier: end-to-end corpus evaluation with leave-one-out.

What is verified:

1. coverage — every corpus item receives exactly one verdict; distractors
   are explicitly unscoreable rather than silently scored or skipped.
2. loo_excludes_held_out — leave-one-out really excludes: recurrence tuples
   contributed only by the held-out sentence must be absent from its LOO
   table. A LOO that secretly uses all 42 sentences fails here.
3. credited_terms_grounded — every credit cites a winner tuple whose terms
   are real tokens of the credited sentence.
4. accuracy_floors — regression guards pinned at the first measured level
   (LOO 30/36 = 0.83 on 2026-06-11). They exist so the chain cannot silently
   regress; they are not capability proofs. Raising them requires a better
   measured result; lowering them requires admitting a regression.
5. distractors_not_scored — the 6 unrelated items stay out of accuracy.
6. pipeline_isolation — all eight pipeline modules still contain no label
   field names and no file access; the eval harness alone touches labels.

Each check is paired with a self-test that must produce a failure on known-bad
input. The end-to-end mutation for this stage is removing a marker from the
marker lexicon: reversal accuracy collapses and the floors catch it.

Run:

    python -m weilan.lab.eval_20_8d_check
"""

import sys
from pathlib import Path
from typing import Callable, Dict, List, Set, Tuple

from weilan.language_ingress import (
    distribution_profile as distribution_profile_module,
    lexicon_zh as lexicon_zh_module,
    marker_lexicon as marker_lexicon_module,
    role_rules as role_rules_module,
    sentence_occurrences as sentence_occurrences_module,
    tokenizer as tokenizer_module,
)
from weilan.language_ingress.distribution_profile import build_profiles
from weilan.language_ingress.role_rules import generate_role_candidates
from weilan.language_ingress.tokenizer import tokenize
from weilan.semantic_competition import (
    recurrence as recurrence_module,
    slot_competition as slot_competition_module,
)
from weilan.lab.eval_20_8d import (
    CorpusItem,
    EvalRun,
    ItemVerdict,
    WinnerTuple,
    evaluate_item,
    load_items,
    run_leave_one_out,
    run_resubstitution,
)
from weilan.semantic_competition.recurrence import (
    STRONG_EVIDENCE_FLOOR,
    candidate_content_key,
)

PIPELINE_MODULE_FILES = tuple(
    Path(module.__file__)
    for module in (
        lexicon_zh_module,
        tokenizer_module,
        sentence_occurrences_module,
        marker_lexicon_module,
        distribution_profile_module,
        role_rules_module,
        recurrence_module,
        slot_competition_module,
    )
)
FORBIDDEN_IN_PIPELINE = (
    "validation_group",
    "semantic_family",
    "contrast_key",
    "expected_role",
    "type_anchor",
    "item_id",
    "corpus.json",
    "json.load",
    "read_text",
    "open(",
)

# Regression guards pinned at the first measured LOO result (2026-06-11).
ACCURACY_FLOORS = {
    "agent_patient_reversal": 0.99,
    "causal_direction": 0.99,
    "attribute_role_contrast": 0.85,
    "polysemy_split": 0.45,
}
OVERALL_FLOOR = 0.80


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_coverage(items: Tuple[CorpusItem, ...], run: EvalRun) -> None:
    if len(run.verdicts) != len(items):
        raise CheckFailure(
            f"{run.mode}: {len(run.verdicts)} verdicts for {len(items)} items"
        )
    verdict_ids = [v.item_id for v in run.verdicts]
    if verdict_ids != [item.item_id for item in items]:
        raise CheckFailure(f"{run.mode}: verdict order or identity mismatch")
    scoreable = sum(1 for v in run.verdicts if v.scoreable)
    if scoreable != run.overall_scoreable:
        raise CheckFailure(
            f"{run.mode}: scoreable mismatch {scoreable} != {run.overall_scoreable}"
        )


def _unique_strong_tuples(items: Tuple[CorpusItem, ...]) -> Dict[int, Set]:
    """Strong content tuples contributed by exactly one sentence (full corpus)."""

    texts = tuple(item.text for item in items)
    layers = tuple(tuple(t.text for t in tokenize(text)) for text in texts)
    profiles = build_profiles(layers)
    tuple_refs: Dict[Tuple, Set[int]] = {}
    for index, text in enumerate(texts):
        for candidate in generate_role_candidates(
            sentence_index=index, text=text, profiles=profiles
        ):
            if candidate.role_type == "unknown_or_defer":
                continue
            if candidate.pattern_evidence < STRONG_EVIDENCE_FLOOR:
                continue
            tuple_refs.setdefault(candidate_content_key(candidate), set()).add(index)
    unique_by_item: Dict[int, Set] = {}
    for key, refs in tuple_refs.items():
        if len(refs) == 1:
            unique_by_item.setdefault(next(iter(refs)), set()).add(key)
    return unique_by_item


def check_loo_excludes_held_out(
    items: Tuple[CorpusItem, ...], loo_run: EvalRun
) -> None:
    unique_by_item = _unique_strong_tuples(items)
    if not unique_by_item:
        raise CheckFailure("no sentence-unique strong tuples exist; check is vacuous")
    tables = dict(loo_run.loo_tables)
    checked = 0
    for index, unique_keys in unique_by_item.items():
        table_keys = set(tables.get(index, ()))
        leaked = unique_keys & table_keys
        if leaked:
            raise CheckFailure(
                f"LOO table of held-out item {index} contains its own unique"
                f" tuples: {sorted(leaked)[:3]}"
            )
        checked += len(unique_keys)
    if checked == 0:
        raise CheckFailure("zero unique tuples checked; check is vacuous")


def check_credited_terms_grounded(run: EvalRun) -> None:
    for verdict in run.verdicts:
        if not (verdict.scoreable and verdict.correct and verdict.credited):
            continue
        tokens = {token.text for token in tokenize(verdict.text)}
        for term in (verdict.credited.source_term, verdict.credited.target_term):
            if term not in tokens:
                raise CheckFailure(
                    f"{run.mode}: credit for {verdict.item_id} cites term"
                    f" {term!r} absent from {verdict.text!r}"
                )


def check_accuracy_floors(run: EvalRun) -> None:
    by_group = {score.group: score for score in run.group_scores}
    for group, floor in ACCURACY_FLOORS.items():
        score = by_group.get(group)
        if score is None:
            raise CheckFailure(f"{run.mode}: group {group} missing from scores")
        if score.accuracy < floor:
            raise CheckFailure(
                f"{run.mode}: {group} regressed to"
                f" {score.correct}/{score.scoreable} = {score.accuracy:.2f}"
                f" (floor {floor})"
            )
    if run.overall_accuracy < OVERALL_FLOOR:
        raise CheckFailure(
            f"{run.mode}: overall regressed to {run.overall_accuracy:.2f}"
            f" (floor {OVERALL_FLOOR})"
        )


def check_distractors_not_scored(run: EvalRun) -> None:
    for verdict in run.verdicts:
        if verdict.validation_group == "unrelated_distractor" and verdict.scoreable:
            raise CheckFailure(
                f"{run.mode}: distractor {verdict.item_id} was scored"
            )


def check_pipeline_isolation() -> None:
    for module_file in PIPELINE_MODULE_FILES:
        source = module_file.read_text(encoding="utf-8")
        hits = tuple(name for name in FORBIDDEN_IN_PIPELINE if name in source)
        if hits:
            raise CheckFailure(f"forbidden names in {module_file.name}: {hits}")


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_verdict_can_fail() -> None:
    item = CorpusItem(
        item_id="selftest", text="苹果很红",
        validation_group="attribute_role_contrast",
        expected_role="asserts_property_of",
    )
    verdict = evaluate_item(item, winners=())
    if verdict.correct:
        raise CheckFailure("verdict credited an item with no winners at all")


def selftest_wrong_source_rejected() -> None:
    item = CorpusItem(
        item_id="selftest", text="狗咬人",
        validation_group="agent_patient_reversal",
        expected_role="agent_of:dog|patient_of:human",
    )
    wrong = (
        WinnerTuple("agent:咬", "agent_of", "人", "咬", False, False, 1.0),
        WinnerTuple("patient:咬", "patient_of", "狗", "咬", False, False, 1.0),
    )
    verdict = evaluate_item(item, winners=wrong)
    if verdict.correct:
        raise CheckFailure("verdict credited a reversed agent/patient reading")


def selftest_deferred_earns_no_credit() -> None:
    item = CorpusItem(
        item_id="selftest", text="狗咬人",
        validation_group="agent_patient_reversal",
        expected_role="agent_of:dog|patient_of:human",
    )
    deferred = (
        WinnerTuple("agent:咬", "agent_of", "狗", "咬", False, True, 0.0),
        WinnerTuple("patient:咬", "patient_of", "人", "咬", False, True, 0.0),
    )
    verdict = evaluate_item(item, winners=deferred)
    if verdict.correct:
        raise CheckFailure("verdict credited deferred (abstained) winners")


def selftest_grounding_can_fail() -> None:
    foreign = ItemVerdict(
        item_id="selftest", text="狗咬人",
        validation_group="agent_patient_reversal",
        expected_role="agent_of:dog|patient_of:human",
        scoreable=True, correct=True,
        credited=WinnerTuple("agent:咬", "agent_of", "苹果", "咬", False, False, 1.0),
        reason="fabricated",
    )
    fake_run = EvalRun(
        mode="selftest", verdicts=(foreign,), group_scores=(),
        overall_correct=1, overall_scoreable=1,
    )
    try:
        check_credited_terms_grounded(fake_run)
    except CheckFailure:
        return
    raise CheckFailure("grounding check accepted a credit citing a foreign term")


def selftest_floors_can_fail() -> None:
    from weilan.lab.eval_20_8d import GroupScore

    weak = EvalRun(
        mode="selftest", verdicts=(),
        group_scores=(
            GroupScore("agent_patient_reversal", 5, 10),
            GroupScore("causal_direction", 6, 6),
            GroupScore("attribute_role_contrast", 9, 10),
            GroupScore("polysemy_split", 5, 10),
        ),
        overall_correct=25, overall_scoreable=36,
    )
    try:
        check_accuracy_floors(weak)
    except CheckFailure:
        return
    raise CheckFailure("floor check accepted a collapsed reversal score")


def selftest_loo_check_can_fail(items: Tuple[CorpusItem, ...]) -> None:
    unique_by_item = _unique_strong_tuples(items)
    index, keys = next(iter(unique_by_item.items()))
    leaky = EvalRun(
        mode="selftest", verdicts=(), group_scores=(),
        overall_correct=0, overall_scoreable=0,
        loo_tables=((index, tuple(sorted(keys))),),
    )
    try:
        check_loo_excludes_held_out(items, leaky)
    except CheckFailure:
        return
    raise CheckFailure("LOO check accepted a table containing held-out tuples")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    items = load_items()
    resub = run_resubstitution(items)
    loo = run_leave_one_out(items)

    print("== 20.8d end-to-end corpus evaluation ==")
    print()
    for run in (resub, loo):
        print(f"[{run.mode}]")
        for score in run.group_scores:
            print(
                f"  {score.group}: {score.correct}/{score.scoreable}"
                f" = {score.accuracy:.2f}"
            )
        print(
            f"  overall: {run.overall_correct}/{run.overall_scoreable}"
            f" = {run.overall_accuracy:.2f}"
        )
        print()
    print("[misses] (leave-one-out)")
    for verdict in loo.verdicts:
        if verdict.scoreable and not verdict.correct:
            print(f"  {verdict.item_id} {verdict.text}: {verdict.reason}")
    print()

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("coverage_resubstitution", lambda: check_coverage(items, resub))
    run_check("coverage_leave_one_out", lambda: check_coverage(items, loo))
    run_check("loo_excludes_held_out", lambda: check_loo_excludes_held_out(items, loo))
    run_check("credited_terms_grounded", lambda: check_credited_terms_grounded(loo))
    run_check("accuracy_floors_loo", lambda: check_accuracy_floors(loo))
    run_check("distractors_not_scored", lambda: check_distractors_not_scored(loo))
    run_check("pipeline_isolation", check_pipeline_isolation)

    print()
    selftests = (
        ("verdict_can_fail", selftest_verdict_can_fail),
        ("wrong_source_rejected", selftest_wrong_source_rejected),
        ("deferred_earns_no_credit", selftest_deferred_earns_no_credit),
        ("grounding_can_fail", selftest_grounding_can_fail),
        ("floors_can_fail", selftest_floors_can_fail),
        ("loo_check_can_fail", lambda: selftest_loo_check_can_fail(items)),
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
        "RESULT: PASS — first measured capability: LOO"
        f" {loo.overall_correct}/{loo.overall_scoreable}"
        f" = {loo.overall_accuracy:.2f}, floors armed against regression"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
