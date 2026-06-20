"""Fast pure-logic teeth for M6B-POLY-COMPANY-002-ATTRIBUTION."""

import sys
from typing import Dict, List

from weilan.lab.m6b_poly_company_002_attribution import (
    company_bearing_from_system_evidence,
    decide_local_verdict_002,
    decide_support_verdict_003,
    threshold_redline,
    updated_global_verdict,
)


class CheckFailure(Exception):
    """A declared attribution boundary did not hold."""


def controls(**changes) -> Dict[str, bool]:
    base = {
        "fruit_not_absorbed": True,
        "topology_without_assignment_does_not_restore": True,
        "projection_theft_rejected": True,
        "scorer_theft_rejected": True,
        "label_free_topology": True,
        "frozen_thresholds": True,
    }
    base.update(changes)
    return base


def arms(*, b=False, c=False, d=False, source="T2", a_correct=False) -> Dict:
    return {
        "A": {"restored": False, "type_evidence_correct": a_correct},
        "B": {"restored": b, "topology_source": source},
        "C": {"restored": c},
        "D": {"restored": d, "strict_gate_passed": d},
    }


def check_layer3() -> None:
    if decide_local_verdict_002(arms(b=True), controls()) != "layer3":
        raise CheckFailure("clean T2 restoration did not convict layer3")
    if decide_local_verdict_002(arms(b=True, source="T3"), controls()) != "inconclusive":
        raise CheckFailure("oracle-only topology convicted layer3")


def check_layer4() -> None:
    if decide_local_verdict_002(arms(c=True, a_correct=True), controls()) != "layer4":
        raise CheckFailure("correct baseline evidence + projection did not convict layer4")
    if decide_local_verdict_002(arms(c=True, a_correct=False), controls()) != "inconclusive":
        raise CheckFailure("projection theft convicted layer4")


def check_layer6() -> None:
    if decide_local_verdict_002(arms(d=True), controls()) != "layer6":
        raise CheckFailure("strict coverage-only case did not convict layer6")


def check_negative_control_blocks() -> None:
    result = decide_local_verdict_002(
        arms(b=True), controls(fruit_not_absorbed=False)
    )
    if result != "inconclusive":
        raise CheckFailure("failed fruit control did not block attribution")


def check_support_and_global_routing() -> None:
    if decide_support_verdict_003(arms(b=True), controls()) != "confirmed":
        raise CheckFailure("strict 003 layer3 did not confirm support")
    if decide_support_verdict_003(arms(), controls()) != "downgraded":
        raise CheckFailure("non-restoring 003 was not downgraded")
    if updated_global_verdict("layer3", "confirmed") != "merged":
        raise CheckFailure("layer3 + confirmed did not route merged")
    if updated_global_verdict("layer6", "downgraded") != "blocked":
        raise CheckFailure("layer6 without confirmed support escaped blocked")
    if updated_global_verdict("inconclusive", "confirmed") != "blocked":
        raise CheckFailure("inconclusive local verdict escaped blocked")


def check_company_bearing_is_evidence_only() -> None:
    if not company_bearing_from_system_evidence(
        [{
            "head": "公司",
            "record_id": "rec:type_of:苹果:公司:pos",
            "evidence_refs": ["sentence:s1:苹果公司"],
            "evidence_reason": "system lineage",
        }]
    ):
        raise CheckFailure("system company evidence was not recognized")
    if company_bearing_from_system_evidence(
        [{
            "head": "公司",
            "expected_role": "type_of:apple_company",
            "evidence_refs": [],
            "evidence_reason": "",
        }]
    ):
        raise CheckFailure("validation-like field contaminated company-bearing")


def check_thresholds() -> None:
    if not threshold_redline():
        raise CheckFailure("frozen thresholds moved")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6B-POLY-COMPANY-002-ATTRIBUTION check ==")
    checks = (
        ("layer3", check_layer3),
        ("layer4", check_layer4),
        ("layer6", check_layer6),
        ("negative_control_blocks", check_negative_control_blocks),
        ("support_and_global_routing", check_support_and_global_routing),
        ("company_bearing_evidence_only", check_company_bearing_is_evidence_only),
        ("thresholds", check_thresholds),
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
    print("RESULT: PASS — narrow attribution gates reject mixed-layer claims")
    return 0


if __name__ == "__main__":
    sys.exit(main())
