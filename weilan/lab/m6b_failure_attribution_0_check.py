"""Fast verifier for M6B-FAILURE-ATTRIBUTION-0 causal gates.

No real corpus replay occurs here. The check exercises the pure attribution
logic with mutations that must be rejected.
"""

import sys
from typing import Dict, List

from weilan.lab.m6b_failure_attribution_0 import (
    AVG_LINK_THRESHOLD,
    SPLIT_DELTA,
    classify_item,
    decide_execution_verdict,
    strict_layer6_gate,
)


class CheckFailure(Exception):
    """A declared causal boundary did not hold."""


def row(item_id: str, group: str, **facts) -> Dict:
    base = {
        "profile_only_restored": False,
        "scorer_compatible_candidate_present": False,
        "candidate_bypass_only_restored": False,
        "competition_override_only_restored": False,
        "type_evidence_correct": False,
        "fixed_projection_restored": False,
        "topology_only_assignment_correct": False,
        "topology_then_fixed_projection_restored": False,
        "closed_winner_present": False,
        "winner_uses_unmapped_head": False,
        "coverage_only_restored": False,
        "coverage_changed_candidates": False,
        "coverage_changed_winner": False,
        "coverage_changed_topology": False,
    }
    base.update(facts)
    return {
        "item_id": item_id,
        "validation_group": group,
        "intervention_facts": base,
    }


def assert_layer(candidate: Dict, expected) -> Dict:
    result = classify_item(candidate)
    if result["convicted_layer"] != expected:
        raise CheckFailure(
            f"{candidate['item_id']} layer={result['convicted_layer']} expected={expected}"
        )
    return result


def check_wrong_layer_rejected() -> None:
    forged = row(
        "orthogonal",
        "polysemy_split",
        force_layer3=True,
        type_evidence_correct=True,
        fixed_projection_restored=True,
    )
    result = assert_layer(forged, 4)
    if not any(
        rejection["layer"] == 6 for rejection in result["rejected_layers"]
    ):
        raise CheckFailure("forged row did not exercise rejected alternatives")


def check_layer3_layer4_split() -> None:
    layer4 = assert_layer(
        row(
            "projection_gap",
            "polysemy_split",
            type_evidence_correct=True,
            fixed_projection_restored=True,
        ),
        4,
    )
    layer3 = assert_layer(
        row(
            "topology_gap",
            "polysemy_split",
            type_evidence_correct=False,
            fixed_projection_restored=True,
            topology_only_assignment_correct=True,
            topology_then_fixed_projection_restored=True,
        ),
        3,
    )
    verdict, _ = decide_execution_verdict((layer3, layer4))
    if verdict != "merged":
        raise CheckFailure(f"layers 3/4 did not force merged: {verdict}")


def check_serial_candidate_gap() -> None:
    candidate_gap = assert_layer(
        row(
            "candidate_gap",
            "polysemy_split",
            candidate_bypass_only_restored=True,
        ),
        1,
    )
    verdict, _ = decide_execution_verdict((candidate_gap,))
    if verdict != "serial":
        raise CheckFailure(f"orthogonal candidate gap did not stay serial: {verdict}")


def check_scorer_theft_rejected() -> None:
    facts = row(
        "projection_not_scorer",
        "polysemy_split",
        type_evidence_correct=True,
        fixed_projection_restored=True,
        coverage_only_restored=True,
    )["intervention_facts"]
    accepted, _ = strict_layer6_gate(facts)
    if accepted:
        raise CheckFailure("layer6 stole a no-winner projection failure")
    assert_layer(
        {
            "item_id": "projection_not_scorer",
            "validation_group": "polysemy_split",
            "intervention_facts": facts,
        },
        4,
    )


def check_strict_layer6_positive_control() -> None:
    facts = row(
        "real_coverage_gap",
        "polysemy_split",
        type_evidence_correct=True,
        closed_winner_present=True,
        winner_uses_unmapped_head=True,
        coverage_only_restored=True,
    )["intervention_facts"]
    accepted, reason = strict_layer6_gate(facts)
    if not accepted:
        raise CheckFailure(f"valid coverage-only case rejected: {reason}")
    assert_layer(
        {
            "item_id": "real_coverage_gap",
            "validation_group": "polysemy_split",
            "intervention_facts": facts,
        },
        6,
    )


def check_threshold_tamper() -> None:
    if AVG_LINK_THRESHOLD != 0.46 or SPLIT_DELTA != 0.125:
        raise CheckFailure(
            f"frozen thresholds moved: {AVG_LINK_THRESHOLD}, {SPLIT_DELTA}"
        )
    forged = {"AVG_LINK_THRESHOLD": AVG_LINK_THRESHOLD + 0.01, "SPLIT_DELTA": SPLIT_DELTA}
    if forged == {"AVG_LINK_THRESHOLD": 0.46, "SPLIT_DELTA": 0.125}:
        raise CheckFailure("threshold tamper mutation was not distinguishable")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6B-FAILURE-ATTRIBUTION-0 check ==")
    checks = (
        ("wrong_layer_rejected", check_wrong_layer_rejected),
        ("layer3_layer4_split", check_layer3_layer4_split),
        ("serial_candidate_gap", check_serial_candidate_gap),
        ("scorer_theft_rejected", check_scorer_theft_rejected),
        ("strict_layer6_positive_control", check_strict_layer6_positive_control),
        ("threshold_tamper", check_threshold_tamper),
    )
    failures: List[str] = []
    for name, action in checks:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")
    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS — causal gates reject wrong-layer and scorer theft mutations")
    return 0


if __name__ == "__main__":
    sys.exit(main())
