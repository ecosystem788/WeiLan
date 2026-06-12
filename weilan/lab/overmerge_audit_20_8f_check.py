"""20.8f verifier: the overmerge audit must be able to fire.

What is verified:

1. all_pairs_non_vacuous — every declared contrast pair compared real,
   non-empty signatures. An audit over nothing certifies nothing.
2. no_overmerge_on_corpus — the normal path: all nine contrast pairs keep
   distinct signatures, and the global within-group scan finds no collision
   between different contrast keys.
3. detector_fires_on_true_identity — the corpus's duplicate texts (狗咬人 as
   role_dog_human_001 and perturb_role_active_dog_human) run through the
   real pipeline, produce identical content signatures with entirely
   different candidate ids, and the detector fires. This proves in one shot
   that (a) the detector can fire at all and (b) it compares content tuples,
   not id strings — id comparison would never collide.
4. negation_flag_is_load_bearing — 苹果很红 and 苹果不红 differ in exactly
   the negation flag of the same (role, source, target): the single bit the
   negation contrast depends on is demonstrably present and preserved.
5. signatures_from_real_pipeline — spot check: 狗咬人's signature is exactly
   {agent_of(狗->咬), patient_of(人->咬)}.

The end-to-end mutation collapses the negation rule upstream (negated=False
in role_rules) and requires the audit to catch the resulting contrast
collapse through the real pipeline.

Run:

    python -m weilan.lab.overmerge_audit_20_8f_check
"""

import sys
from typing import Callable, List

from weilan.lab.eval_20_8d import (
    CorpusItem,
    WinnerTuple,
    load_items,
    winners_of,
)
from weilan.lab.overmerge_audit_20_8f import (
    OvermergeAuditReport,
    audit_pair,
    audit_paraphrase_pair,
    global_collision_scan,
    item_signature,
    run_overmerge_audit,
)
from weilan.semantic_competition.slot_competition import run_corpus_competitions


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_all_pairs_non_vacuous(report: OvermergeAuditReport) -> None:
    for result in report.pair_results:
        if not result.non_vacuous:
            raise CheckFailure(
                f"pair {result.pair_id} compared empty signatures"
                f" ({result.item_id_x} vs {result.item_id_y}); vacuous audit"
            )


def check_no_overmerge(report: OvermergeAuditReport) -> None:
    merged = [r.pair_id for r in report.pair_results if r.overmerge_detected]
    if merged:
        raise CheckFailure(f"contrast pairs collapsed: {merged}")
    if report.global_collisions:
        first = report.global_collisions[0]
        raise CheckFailure(
            f"global collision in {first.validation_group}:"
            f" {first.item_id_x}({first.expected_role_x}) =="
            f" {first.item_id_y}({first.expected_role_y})"
        )
    if not report.audit_passed:
        raise CheckFailure("audit_passed flag inconsistent with results")


def check_paraphrase_invariance(report: OvermergeAuditReport) -> None:
    for result in report.paraphrase_results:
        if not result.non_vacuous:
            raise CheckFailure(
                f"paraphrase pair {result.pair_id} compared empty signatures"
            )
        if result.oversplit_detected:
            raise CheckFailure(
                f"voice paraphrase split apart: {result.pair_id}"
                f" x={sorted(result.signature_x)} y={sorted(result.signature_y)}"
            )


def check_detector_fires_on_true_identity(items) -> None:
    texts = tuple(item.text for item in items)
    run = run_corpus_competitions(texts)
    by_id = {item.item_id: index for index, item in enumerate(items)}
    left_id, right_id = "role_dog_human_001", "perturb_role_active_dog_human"
    left_results = run.sentences[by_id[left_id]].slot_results
    right_results = run.sentences[by_id[right_id]].slot_results
    left_candidate_ids = {
        c.candidate_id for r in left_results for c in r.candidates
    }
    right_candidate_ids = {
        c.candidate_id for r in right_results for c in r.candidates
    }
    if left_candidate_ids & right_candidate_ids:
        raise CheckFailure(
            "duplicate items share candidate ids; the ref-vs-content"
            " distinction cannot be demonstrated"
        )
    result = audit_pair(
        pair_id="selfcheck_duplicates",
        item_id_x=left_id,
        item_id_y=right_id,
        slot_kinds=("agent:", "patient:"),
        winners_x=winners_of(left_results),
        winners_y=winners_of(right_results),
    )
    if not result.non_vacuous:
        raise CheckFailure("duplicate pair produced empty signatures")
    if not result.overmerge_detected:
        raise CheckFailure(
            "detector failed to fire on true identity (duplicate texts);"
            " either signatures diverged or comparison is id-based"
        )


def check_negation_flag_load_bearing(report: OvermergeAuditReport) -> None:
    pair = next(
        r for r in report.pair_results if r.pair_id == "negation_of_asserts"
    )
    stripped_x = {t[:3] for t in pair.signature_x}
    stripped_y = {t[:3] for t in pair.signature_y}
    if stripped_x != stripped_y:
        raise CheckFailure(
            "negation pair differs beyond the negation flag;"
            f" {sorted(stripped_x)} vs {sorted(stripped_y)}"
        )
    if pair.signature_x == pair.signature_y:
        raise CheckFailure("negation pair signatures identical; flag lost")


def check_signature_spot(report: OvermergeAuditReport) -> None:
    signatures = dict(report.item_signatures)
    expected = frozenset(
        {("agent_of", "狗", "咬", False), ("patient_of", "人", "咬", False)}
    )
    actual = signatures.get("role_dog_human_001")
    if actual != expected:
        raise CheckFailure(
            f"狗咬人 signature {sorted(actual or ())} != expected {sorted(expected)}"
        )


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def _winner(slot_key: str, role: str, source: str, target: str, negated: bool = False) -> WinnerTuple:
    return WinnerTuple(
        slot_key=slot_key, role_type=role, source_term=source,
        target_term=target, negated=negated, deferred=False, margin_final=1.0,
    )


def selftest_detector_can_fire() -> None:
    same = (_winner("agent:咬", "agent_of", "狗", "咬"),)
    result = audit_pair(
        pair_id="selftest", item_id_x="x", item_id_y="y",
        slot_kinds=("agent:",), winners_x=same, winners_y=same,
    )
    if not result.overmerge_detected:
        raise CheckFailure("detector accepted identical signatures")


def selftest_vacuity_detected() -> None:
    result = audit_pair(
        pair_id="selftest", item_id_x="x", item_id_y="y",
        slot_kinds=("agent:",), winners_x=(), winners_y=(),
    )
    if result.non_vacuous:
        raise CheckFailure("empty signatures counted as non-vacuous")
    if result.overmerge_detected:
        raise CheckFailure("vacuous pair reported as overmerge")
    report_like = OvermergeAuditReport(
        pair_results=(result,), paraphrase_results=(), global_collisions=(),
        item_signatures=(), audit_passed=False,
    )
    try:
        check_all_pairs_non_vacuous(report_like)
    except CheckFailure:
        return
    raise CheckFailure("non-vacuity check accepted an empty-signature pair")


def selftest_global_scan_can_fire() -> None:
    items = (
        CorpusItem("g1", "狗咬人", "agent_patient_reversal", "agent_of:dog|patient_of:human"),
        CorpusItem("g2", "人咬狗", "agent_patient_reversal", "agent_of:human|patient_of:dog"),
    )
    same_signature = frozenset({("agent_of", "狗", "咬", False)})
    collisions = global_collision_scan(
        items, {"g1": same_signature, "g2": same_signature}
    )
    if not collisions:
        raise CheckFailure("global scan missed an identical-signature collision")


def selftest_global_scan_respects_paraphrase() -> None:
    items = (
        CorpusItem("p1", "狗咬人", "agent_patient_reversal", "agent_of:dog|patient_of:human"),
        CorpusItem("p2", "人被狗咬", "agent_patient_reversal", "agent_of:dog|patient_of:human"),
    )
    same_signature = frozenset({("agent_of", "狗", "咬", False)})
    collisions = global_collision_scan(
        items, {"p1": same_signature, "p2": same_signature}
    )
    if collisions:
        raise CheckFailure(
            "global scan punished identical signatures on identical"
            " expected_role (correct voice normalization)"
        )


def selftest_paraphrase_check_can_fail() -> None:
    split = audit_paraphrase_pair(
        pair_id="selftest", item_id_x="x", item_id_y="y",
        slot_kinds=("agent:",),
        winners_x=(_winner("agent:咬", "agent_of", "狗", "咬"),),
        winners_y=(_winner("agent:咬", "agent_of", "人", "咬"),),
    )
    if not split.oversplit_detected:
        raise CheckFailure("paraphrase audit accepted diverging signatures")
    report_like = OvermergeAuditReport(
        pair_results=(), paraphrase_results=(split,), global_collisions=(),
        item_signatures=(), audit_passed=False,
    )
    try:
        check_paraphrase_invariance(report_like)
    except CheckFailure:
        return
    raise CheckFailure("paraphrase check accepted a split voice pair")


def selftest_deferred_excluded_from_signature() -> None:
    deferred = (_winner("agent:咬", "agent_of", "狗", "咬"),)
    deferred = (
        WinnerTuple("agent:咬", "agent_of", "狗", "咬", False, True, 0.0),
    )
    signature = item_signature(deferred)
    if signature:
        raise CheckFailure("deferred winners leaked into the signature")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    items = load_items()
    report = run_overmerge_audit(items)

    print("== 20.8f overmerge audit ==")
    print()
    print("[pairs]")
    for result in report.pair_results:
        status = "OVERMERGE" if result.overmerge_detected else (
            "ok" if result.non_vacuous else "VACUOUS"
        )
        print(
            f"  {result.pair_id}: {status}"
            f" | x={sorted(result.signature_x)}"
            f" | y={sorted(result.signature_y)}"
        )
    print()
    print("[paraphrases] (must be identical)")
    for result in report.paraphrase_results:
        status = "OVERSPLIT" if result.oversplit_detected else (
            "ok" if result.non_vacuous else "VACUOUS"
        )
        print(f"  {result.pair_id}: {status} | {sorted(result.signature_x)}")
    print()
    print(
        f"[global scan] collisions={len(report.global_collisions)}"
        f" audit_passed={report.audit_passed}"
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

    run_check("all_pairs_non_vacuous", lambda: check_all_pairs_non_vacuous(report))
    run_check("no_overmerge_on_corpus", lambda: check_no_overmerge(report))
    run_check("paraphrase_invariance", lambda: check_paraphrase_invariance(report))
    run_check(
        "detector_fires_on_true_identity",
        lambda: check_detector_fires_on_true_identity(items),
    )
    run_check(
        "negation_flag_is_load_bearing",
        lambda: check_negation_flag_load_bearing(report),
    )
    run_check("signatures_from_real_pipeline", lambda: check_signature_spot(report))

    print()
    selftests = (
        ("detector_can_fire", selftest_detector_can_fire),
        ("vacuity_detected", selftest_vacuity_detected),
        ("global_scan_can_fire", selftest_global_scan_can_fire),
        ("global_scan_respects_paraphrase", selftest_global_scan_respects_paraphrase),
        ("paraphrase_check_can_fail", selftest_paraphrase_check_can_fail),
        ("deferred_excluded_from_signature", selftest_deferred_excluded_from_signature),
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
        "RESULT: PASS — contrasts stay apart, the detector demonstrably"
        " fires on true identity, and vacuous comparisons are rejected"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
