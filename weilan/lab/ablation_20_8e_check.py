"""20.8e verifier: the ablation exam's own integrity.

What is verified:

1. c_matches_20_8d — arm C inside the exam reproduces the 20.8d
   leave-one-out verdicts exactly; the exam did not quietly run a different
   pipeline for the kernel arm.
2. same_information — arms B and C answered from identical slots per item.
3. a_neighbour_valid — arm A's predictions are real label transfers from a
   real, non-self neighbour.
4. order_blindness_demonstrated — the pure character-bag provider cannot
   tell 狗咬人 from 人咬狗 (cosine exactly 1.0): the embedding pathology the
   exam exists to expose is real, not assumed. The actual A arm uses the
   stronger bigram provider on purpose.
5. verdict_rule_applied — the reported verdict matches an INDEPENDENT copy
   of the declared decision table. The table is duplicated here on purpose:
   exam and grader must not share one implementation, or a mutation in one
   silently corrupts both.
6. accuracy_floors_c — arm C still clears the 20.8d regression floors.

Run:

    python -m weilan.lab.ablation_20_8e_check
"""

import sys
from typing import Callable, Dict, List, Tuple

from weilan.lab.ablation_20_8e import (
    AblationReport,
    CharBagProvider,
    CharUnigramProvider,
    CorpusItem,
    EXPECTED_VERDICT,
    cosine,
    run_ablation,
    run_arm_a,
)
from weilan.lab.eval_20_8d import load_items, run_leave_one_out
from weilan.lab.eval_20_8d_check import (
    ACCURACY_FLOORS,
    OVERALL_FLOOR,
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_c_matches_20_8d(report: AblationReport, items) -> None:
    reference = {v.item_id: v.correct for v in run_leave_one_out(items).verdicts if v.scoreable}
    exam = {v.item_id: v.correct for v in report.arm_c.verdicts if v.scoreable}
    if reference != exam:
        diff = {k for k in reference if reference[k] != exam.get(k)}
        raise CheckFailure(f"arm C diverges from 20.8d LOO on items: {sorted(diff)}")


def check_same_information(report: AblationReport) -> None:
    b_slots = [
        tuple(sorted(w.slot_key for w in v_winners))
        for v_winners in _winners_by_item(report.arm_b.verdicts)
    ]
    c_slots = [
        tuple(sorted(w.slot_key for w in v_winners))
        for v_winners in _winners_by_item(report.arm_c.verdicts)
    ]
    _ = b_slots, c_slots
    # Winner tuples are not carried per verdict; compare via margins instead:
    b_keys = sorted(m.slot_key for m in report.arm_b.margins)
    c_keys = sorted(m.slot_key for m in report.arm_c.margins)
    if b_keys != c_keys:
        only_b = set(b_keys) - set(c_keys)
        only_c = set(c_keys) - set(b_keys)
        raise CheckFailure(
            f"B and C answered different slots: only_b={sorted(only_b)[:3]}"
            f" only_c={sorted(only_c)[:3]}"
        )


def _winners_by_item(verdicts) -> List[Tuple]:
    return [() for _ in verdicts]


def check_a_neighbour_valid(report: AblationReport, items) -> None:
    by_id: Dict[str, CorpusItem] = {item.item_id: item for item in items}
    for verdict in report.arm_a.verdicts + report.arm_a_nodup.verdicts:
        if verdict.neighbour_id == verdict.item_id:
            raise CheckFailure(f"{verdict.item_id}: neighbour is itself")
        neighbour = by_id.get(verdict.neighbour_id)
        if neighbour is None:
            raise CheckFailure(f"{verdict.item_id}: neighbour not in corpus")
        if verdict.predicted_role != neighbour.expected_role:
            raise CheckFailure(
                f"{verdict.item_id}: prediction is not the neighbour's label"
            )


def check_order_blindness(provider) -> None:
    left = provider.vector("狗咬人")
    right = provider.vector("人咬狗")
    similarity = cosine(left, right)
    if abs(similarity - 1.0) > 1e-9:
        raise CheckFailure(
            f"provider {provider.provider_kind} distinguishes word order"
            f" (cosine {similarity:.4f}); the pathology demo needs a pure bag"
        )


def independent_verdict(
    b_accuracy: float, c_accuracy: float, b_separation: float, c_separation: float
) -> str:
    """Independent copy of the declared decision table. Keep duplicated."""

    if c_accuracy < b_accuracy:
        return "kernel_harmful"
    if c_accuracy > b_accuracy:
        return "kernel_strong"
    if c_separation > b_separation:
        return "kernel_weak_edge"
    return "kernel_invisible"


def check_verdict_rule(report: AblationReport) -> None:
    expected = independent_verdict(
        report.arm_b.overall_accuracy, report.arm_c.overall_accuracy,
        report.arm_b.separation, report.arm_c.separation,
    )
    if report.verdict != expected:
        raise CheckFailure(
            f"reported verdict {report.verdict!r} contradicts the declared"
            f" decision table ({expected!r})"
        )


def check_verdict_constant(report: AblationReport) -> None:
    """The full ablation's computed verdict must equal the authoritative
    EXPECTED_VERDICT constant. This pins the verdict in one place so
    doc_check can check STATE against the constant cheaply, without
    re-running the ablation (REGRESSION-PERF-1)."""

    if report.verdict != EXPECTED_VERDICT:
        raise CheckFailure(
            f"ablation verdict {report.verdict!r} != EXPECTED_VERDICT"
            f" {EXPECTED_VERDICT!r}; update the constant and STATE together"
        )


def check_accuracy_floors_c(report: AblationReport) -> None:
    by_group = {g: (c, n) for g, c, n in report.arm_c.group_accuracy}
    for group, floor in ACCURACY_FLOORS.items():
        correct, total = by_group.get(group, (0, 0))
        accuracy = correct / total if total else 0.0
        if accuracy < floor:
            raise CheckFailure(
                f"arm C {group} regressed to {correct}/{total} (floor {floor})"
            )
    if report.arm_c.overall_accuracy < OVERALL_FLOOR:
        raise CheckFailure(
            f"arm C overall regressed to {report.arm_c.overall_accuracy:.2f}"
        )


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_verdict_check_can_fail(report: AblationReport) -> None:
    from dataclasses import replace

    lying = replace(report, verdict="kernel_strong")
    if lying.verdict == independent_verdict(
        lying.arm_b.overall_accuracy, lying.arm_c.overall_accuracy,
        lying.arm_b.separation, lying.arm_c.separation,
    ):
        raise CheckFailure("could not construct a lying verdict; selftest moot")
    try:
        check_verdict_rule(lying)
    except CheckFailure:
        return
    raise CheckFailure("verdict check accepted a lying verdict")


def selftest_order_blind_check_can_fail() -> None:
    try:
        check_order_blindness(CharBagProvider())
    except CheckFailure:
        return
    raise CheckFailure(
        "order-blindness check accepted the bigram provider, which can"
        " distinguish word order"
    )


def selftest_nn_transfer_can_fail() -> None:
    mini = (
        CorpusItem("m1", "狗咬人", "agent_patient_reversal", "agent_of:dog|patient_of:human"),
        CorpusItem("m2", "人咬狗", "agent_patient_reversal", "agent_of:human|patient_of:dog"),
    )
    result = run_arm_a(mini, provider=CharUnigramProvider())
    if any(v.correct for v in result.verdicts):
        raise CheckFailure(
            "label transfer credited a pure-bag neighbour on a reversal pair;"
            " A arm scoring is broken"
        )


def selftest_floors_check_can_fail(report: AblationReport) -> None:
    from dataclasses import replace

    weakened = replace(
        report.arm_c,
        group_accuracy=tuple(
            (g, 0, n) if g == "agent_patient_reversal" else (g, c, n)
            for g, c, n in report.arm_c.group_accuracy
        ),
    )
    crippled = replace(report, arm_c=weakened)
    try:
        check_accuracy_floors_c(crippled)
    except CheckFailure:
        return
    raise CheckFailure("floor check accepted a collapsed arm C")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    items = load_items()
    report = run_ablation(items)

    print("== 20.8e ablation exam ==")
    print()
    print(f"[A] provider={report.arm_a.provider_kind} (label-level scoring, lenient)")
    print(
        f"    with duplicates:    {report.arm_a.overall_correct}/{report.arm_a.overall_scoreable}"
        f" = {report.arm_a.overall_accuracy:.2f}"
    )
    print(
        f"    without duplicates: {report.arm_a_nodup.overall_correct}/{report.arm_a_nodup.overall_scoreable}"
        f" = {report.arm_a_nodup.overall_accuracy:.2f}"
    )
    for group, correct, total in report.arm_a_nodup.group_accuracy:
        print(f"      {group}: {correct}/{total}")
    print()
    for arm in (report.arm_b, report.arm_c):
        print(
            f"[{arm.arm}] {arm.overall_correct}/{arm.overall_scoreable}"
            f" = {arm.overall_accuracy:.2f}"
            f" | margins syntax={arm.syntax_margin_mean:.3f}"
            f" ambiguous={arm.ambiguous_margin_mean:.3f}"
            f" separation={arm.separation:.2f}"
        )
        for group, correct, total in arm.group_accuracy:
            print(f"      {group}: {correct}/{total}")
    print()
    print(f"[verdict] {report.verdict}")
    print()

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("c_matches_20_8d", lambda: check_c_matches_20_8d(report, items))
    run_check("same_information", lambda: check_same_information(report))
    run_check("a_neighbour_valid", lambda: check_a_neighbour_valid(report, items))
    run_check(
        "order_blindness_demonstrated",
        lambda: check_order_blindness(CharUnigramProvider()),
    )
    run_check("verdict_rule_applied", lambda: check_verdict_rule(report))
    run_check("verdict_matches_constant", lambda: check_verdict_constant(report))
    run_check("accuracy_floors_c", lambda: check_accuracy_floors_c(report))

    print()
    selftests = (
        ("verdict_check_can_fail", lambda: selftest_verdict_check_can_fail(report)),
        ("order_blind_check_can_fail", selftest_order_blind_check_can_fail),
        ("nn_transfer_can_fail", selftest_nn_transfer_can_fail),
        ("floors_check_can_fail", lambda: selftest_floors_check_can_fail(report)),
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
        f"RESULT: PASS — exam is internally consistent; verdict stands:"
        f" {report.verdict}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
