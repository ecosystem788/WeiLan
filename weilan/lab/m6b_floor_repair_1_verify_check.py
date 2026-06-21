"""M6B-FLOOR-REPAIR-1-VERIFY check: pure-logic teeth for the read-only复核.

The real floor复核 (audit A) needs gitignored trace/snapshot and stays manual
(`m6b_floor_repair_1_verify.py`). This fast-tier suite guards what does NOT need
the sealed artifacts: B's controlled-isolation tooth, E's historical-anchor
decoupling, and the C/D reference (that `m6b_floor_repair_1_check` is actually in
the net, not an orphan). Verdict logic is split from the real audit so the
mutation self-tests use synthetic dicts (no重跑 controlled).

Run:

    python -m weilan.lab.m6b_floor_repair_1_verify_check
"""

import sys
from typing import Callable, Dict, List

import weilan.language_ingress.role_rules as role_rules
from weilan.lab.m6b_floor_repair_scope_audit import FROZEN, declared_scene_redline
from weilan.lab.m6b_floor_repair_1_verify import (
    audit_b_controlled,
    audit_cd_reference,
    audit_e_anchor,
)


class CheckFailure(Exception):
    """A verified VERIFY property did not hold."""


# --- verdict logic (split from the real audits so teeth use synthetic dicts) ---

def _assert_b(b: Dict) -> None:
    if not b["baseline_anchor_held"]:
        raise CheckFailure("B: default cue-off controlled baseline drifted")
    if not b["tooth_cue_changes_controlled"]:
        raise CheckFailure("B: cue-on tooth vacuous (controlled did not move)")


def _assert_e(e: Dict) -> None:
    if not e["three_worlds_unmixed"]:
        raise CheckFailure("E: historical anchor / live guard not cleanly separated")


def _assert_cd(cd: Dict) -> None:
    if not (cd["in_fast_checks"] and cd["in_full_net"]):
        raise CheckFailure("C/D: floor_repair_1_check not in FAST_CHECKS ∧ full net")


# --- checks (run the real audits) ---

def check_b_isolation_and_tooth() -> None:
    _assert_b(audit_b_controlled())


def check_e_anchor_decoupled() -> None:
    _assert_e(audit_e_anchor())


def check_cd_reference_in_net() -> None:
    _assert_cd(audit_cd_reference())


def check_anchor_truly_decoupled_from_live() -> None:
    # Substantive E behaviour: move the LIVE gate, the historical anchor must hold.
    saved = role_rules.PROPERTY_PAIR_THRESHOLD
    role_rules.PROPERTY_PAIR_THRESHOLD = 0.5
    try:
        if not declared_scene_redline():
            raise CheckFailure("historical anchor tracked the live gate (not decoupled)")
    finally:
        role_rules.PROPERTY_PAIR_THRESHOLD = saved


# --- mutation self-tests (synthetic bad inputs, no controlled rerun) ---

def selftest_b_logic_catches_vacuous_tooth() -> None:
    try:
        _assert_b({"baseline_anchor_held": True, "tooth_cue_changes_controlled": False})
    except CheckFailure:
        return
    raise CheckFailure("B logic passed a vacuous tooth")


def selftest_b_logic_catches_drifted_baseline() -> None:
    try:
        _assert_b({"baseline_anchor_held": False, "tooth_cue_changes_controlled": True})
    except CheckFailure:
        return
    raise CheckFailure("B logic passed a drifted baseline")


def selftest_e_logic_catches_mixed_worlds() -> None:
    try:
        _assert_e({"three_worlds_unmixed": False})
    except CheckFailure:
        return
    raise CheckFailure("E logic passed mixed worlds")


def selftest_cd_logic_catches_orphan() -> None:
    try:
        _assert_cd({"in_fast_checks": True, "in_full_net": False})
    except CheckFailure:
        return
    raise CheckFailure("C/D logic passed an orphan (not in full net)")


def selftest_anchor_tamper_caught() -> None:
    # Tampering the historical declared scene itself must be caught.
    saved = dict(FROZEN)
    FROZEN["PROPERTY_PAIR_THRESHOLD"] = 0.1
    try:
        tampered = declared_scene_redline()
    finally:
        FROZEN.clear()
        FROZEN.update(saved)
    if tampered:
        raise CheckFailure("anchor redline did not catch a tampered historical scene")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6B-FLOOR-REPAIR-1-VERIFY check (pure-logic teeth) ==")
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
        ("b_isolation_and_tooth", check_b_isolation_and_tooth),
        ("e_anchor_decoupled", check_e_anchor_decoupled),
        ("cd_reference_in_net", check_cd_reference_in_net),
        ("anchor_truly_decoupled_from_live", check_anchor_truly_decoupled_from_live),
    ):
        run(name, action, "check")

    print()
    for name, action in (
        ("b_logic_catches_vacuous_tooth", selftest_b_logic_catches_vacuous_tooth),
        ("b_logic_catches_drifted_baseline", selftest_b_logic_catches_drifted_baseline),
        ("e_logic_catches_mixed_worlds", selftest_e_logic_catches_mixed_worlds),
        ("cd_logic_catches_orphan", selftest_cd_logic_catches_orphan),
        ("anchor_tamper_caught", selftest_anchor_tamper_caught),
    ):
        run(name, action, "self-test")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS — VERIFY teeth bite (B isolation+tooth, E decoupling, C/D in net)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
