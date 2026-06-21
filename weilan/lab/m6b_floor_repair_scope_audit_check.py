"""M6B-FLOOR-REPAIR-SCOPE-AUDIT-1 verifier: pure-logic teeth, no stream/M1 run.

The real audit (`m6b_floor_repair_scope_audit.py`) runs the M1 exam and is手动
执行, not in any tier. This verifier exercises only the pure decision logic with
synthetic inputs so the regression net guards the verdict routing, the layer6
coverage gate, the attribute split, and the threshold redline — each demonstrated
to fail on a bad input.

Run:

    python -m weilan.lab.m6b_floor_repair_scope_audit_check
"""

import sys
from typing import Callable, List

import weilan.language_ingress.role_rules as role_rules
from weilan.lab.m6b_floor_repair_scope_audit import (
    FROZEN,
    _attr_split_from_trace,
    _property_score,
    audit_layer6,
    declared_scene_redline,
    decide_attribute_verdict,
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def _layer6_facts(**overrides) -> dict:
    facts = {
        "closed_winner_present": True,
        "winner_uses_unmapped_head": True,
        "coverage_only_restored": True,
        "type_evidence_correct": True,
        "coverage_changed_candidates": False,
        "coverage_changed_winner": False,
        "coverage_changed_topology": False,
    }
    facts.update(overrides)
    return facts


def _rows_layer6(**overrides) -> dict:
    return {
        item: {"item_id": item, "intervention_facts": _layer6_facts(**overrides)}
        for item in ("poly_fruit_002", "poly_fruit_003", "perturb_type_apple_sweet")
    }


def _attr_rows(candidate_present, override=False, red_score=0.1395) -> dict:
    counts = {
        "occurrence_count": 43,
        "after_predicative_count": int(round(red_score * 43)),
        "after_nominal_intro_count": 0,
    }
    return {
        item: {
            "item_id": item,
            "profile": {"scale_30k": {"红": counts}},
            "intervention_facts": {
                "scorer_compatible_candidate_present": candidate_present,
                "candidate_bypass_only_restored": not candidate_present,
                "competition_override_only_restored": override,
            },
        }
        for item in ("attr_mod_001", "attr_mod_002", "attr_mod_003", "perturb_attr_red_apple")
    }


def _m1_check(*, restored, m1_moved) -> dict:
    return {
        "non_m1_fix_exists": bool(restored and not m1_moved),
        "arm_restore": {"restored_only_by_lowering": restored},
        "arm_m1": {"m1_zero_shot_moved": m1_moved},
    }


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_layer6_confirms_clean() -> None:
    result = audit_layer6(_rows_layer6())
    if sorted(result["confirmed_ids"]) != [
        "perturb_type_apple_sweet", "poly_fruit_002", "poly_fruit_003"
    ]:
        raise CheckFailure(f"clean layer6 not all confirmed: {result['confirmed_ids']}")
    if result["patch_applied"]:
        raise CheckFailure("audit must not apply a scorer-map patch")


def check_attr_split_front_gate() -> None:
    split = _attr_split_from_trace(_attr_rows(candidate_present=False))
    if any(v["split"] != "not_generated_front_gate" for v in split.values()):
        raise CheckFailure(f"candidate-absent not routed to front gate: {split}")
    if not all(v["below_word_pair_gate"] for v in split.values()):
        raise CheckFailure("0.1395 should read as below the 0.2 word-pair gate")


def check_verdict_weight_fixable_when_non_m1_fix() -> None:
    split = _attr_split_from_trace(_attr_rows(candidate_present=False))
    verdict, _ = decide_attribute_verdict(
        split, _m1_check(restored=True, m1_moved=False)
    )
    if verdict != "competition_weight_fixable":
        raise CheckFailure(f"non-M1 fix should be weight_fixable, got {verdict}")


def check_verdict_triggered_when_fix_moves_m1() -> None:
    split = _attr_split_from_trace(_attr_rows(candidate_present=False))
    verdict, _ = decide_attribute_verdict(
        split, _m1_check(restored=True, m1_moved=True)
    )
    if verdict != "static_gate_deathline_triggered":
        raise CheckFailure(f"M1-moving fix should trigger deathline, got {verdict}")


def check_verdict_candidate_when_no_fix() -> None:
    split = _attr_split_from_trace(_attr_rows(candidate_present=False))
    verdict, _ = decide_attribute_verdict(
        split, _m1_check(restored=False, m1_moved=False)
    )
    if verdict != "static_gate_deathline_candidate":
        raise CheckFailure(f"no restoring fix should be candidate, got {verdict}")


def check_property_score_from_payload() -> None:
    payload = {"红": {"occurrence_count": 43, "after_predicative_count": 6,
                      "after_nominal_intro_count": 0}}
    score = _property_score(payload, "红")
    if score is None or abs(score - 6 / 43) > 1e-9:
        raise CheckFailure(f"property_score recompute drifted: {score}")
    if _property_score({"红": {"occurrence_count": 0, "after_predicative_count": 0,
                              "after_nominal_intro_count": 0}}, "红") is not None:
        raise CheckFailure("zero-occurrence word must yield None, not a divide")


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_layer6_rejects_open_winner() -> None:
    result = audit_layer6(_rows_layer6(closed_winner_present=False))
    if result["confirmed_ids"]:
        raise CheckFailure("layer6 confirmed without a closed winner")


def selftest_layer6_rejects_topology_change() -> None:
    result = audit_layer6(_rows_layer6(coverage_changed_topology=True))
    if result["confirmed_ids"]:
        raise CheckFailure("layer6 confirmed despite coverage changing topology")


def selftest_split_weight_when_candidate_present() -> None:
    split = _attr_split_from_trace(_attr_rows(candidate_present=True, override=True))
    verdict, _ = decide_attribute_verdict(split, _m1_check(restored=False, m1_moved=False))
    if verdict != "competition_weight_fixable":
        raise CheckFailure(
            f"candidate-present/out-competed should be weight_fixable, got {verdict}"
        )


def selftest_declared_scene_redline_decoupled_from_live() -> None:
    # FLOOR-REPAIR-1 lowered the LIVE gate; the historical anchor must NOT follow
    # it (decoupled) and must still hold — SCOPE-AUDIT now guards the frozen scene,
    # not the live world (评测世界分层). Live守护移交 m6b_floor_repair_1_check.
    saved = role_rules.PROPERTY_PAIR_THRESHOLD
    role_rules.PROPERTY_PAIR_THRESHOLD = 0.1
    try:
        if not declared_scene_redline():
            raise CheckFailure("historical anchor wrongly tracked the live gate")
    finally:
        role_rules.PROPERTY_PAIR_THRESHOLD = saved
    # Tampering the declared scene itself → caught.
    saved_scene = dict(FROZEN)
    FROZEN["PROPERTY_PAIR_THRESHOLD"] = 0.1
    try:
        tampered = declared_scene_redline()
    finally:
        FROZEN.clear()
        FROZEN.update(saved_scene)
    if tampered:
        raise CheckFailure("declared-scene redline did not catch a tampered anchor")
    if not declared_scene_redline():
        raise CheckFailure("declared-scene redline false after restore")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6B floor-repair scope-audit check ==")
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
        ("layer6_confirms_clean", check_layer6_confirms_clean),
        ("attr_split_front_gate", check_attr_split_front_gate),
        ("verdict_weight_fixable_when_non_m1_fix", check_verdict_weight_fixable_when_non_m1_fix),
        ("verdict_triggered_when_fix_moves_m1", check_verdict_triggered_when_fix_moves_m1),
        ("verdict_candidate_when_no_fix", check_verdict_candidate_when_no_fix),
        ("property_score_from_payload", check_property_score_from_payload),
    ):
        run(name, action, "check")

    print()
    for name, action in (
        ("layer6_rejects_open_winner", selftest_layer6_rejects_open_winner),
        ("layer6_rejects_topology_change", selftest_layer6_rejects_topology_change),
        ("split_weight_when_candidate_present", selftest_split_weight_when_candidate_present),
        ("declared_scene_redline_decoupled", selftest_declared_scene_redline_decoupled_from_live),
    ):
        run(name, action, "self-test")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS — scope-audit decision logic guarded, teeth bite")
    return 0


if __name__ == "__main__":
    sys.exit(main())
