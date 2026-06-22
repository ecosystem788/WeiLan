"""Fixture check for M6B-OVERMERGE-LABEL-AUDIT-0's admissibility rule.

Self-contained: it exercises ``classify_suspect`` (spec §3) on synthetic
suspects + a synthetic ``judged_sense`` map, so it needs none of the gitignored
OBSERVATION artifacts and passes on a fresh clone. Each check is an adversarial
fixture that FAILS if the rule drifts; paired self-tests prove the checks bite.

Guards (spec §8 kill-tests):
- judged_sense — not matched/domain/label — is the basis of "genuine";
- a fake physical island (all physical-labeled actually abstract) ⇒ contaminated;
- an unjudged physical member ⇒ needs_more_judgment (never silently decided);
- the MIN_SIDE boundary tracks the frozen production constant;
- the runner touches no signal-path symbol (judged_sense can't leak to signal).

Run:

    python -m weilan.lab.m6b_overmerge_label_audit_0_check
"""

import ast
import sys
from pathlib import Path
from typing import Callable, Dict, List

from weilan.memory.type_clusters import MIN_SIDE
from weilan.lab.m6b_overmerge_label_audit_0 import classify_suspect

RUNNER_SRC = Path(__file__).resolve().parent / "m6b_overmerge_label_audit_0.py"

# Importing one of these would let judged_sense reach the signal path. The
# runner may import weilan.memory.type_clusters (the frozen MIN_SIDE constant)
# but nothing that schedules / forms types / recalls / deposits.
FORBIDDEN_PKGS = (
    "weilan.runtime",
    "weilan.semantic_competition",
    "weilan.memory.online_type",
    "weilan.memory.semantic_store",
    "weilan.memory.deposition",
    "weilan.kernel",
)


def _signal_imports(src: str) -> List[str]:
    """Module names imported by ``src`` that live on the signal path. Parses
    real import statements via AST — docstring/comment prose does not count."""

    names: List[str] = []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names.append(node.module or "")
    return [m for m in names if any(m.startswith(pkg) for pkg in FORBIDDEN_PKGS)]


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def _member(sid: str, labeled: str) -> dict:
    return {"member_ref": "occ:" + sid, "input_sentence_id": sid, "sense": labeled}


def _judged(mapping: Dict[str, str]) -> Dict[str, dict]:
    return {sid: {"sentence_id": sid, "judged_sense": js} for sid, js in mapping.items()}


def _classify(members: List[dict], mapping: Dict[str, str]) -> str:
    return classify_suspect(members, _judged(mapping))["classification"]


# --- fixtures -------------------------------------------------------------
# Two genuine physical + two genuine abstract members (a real overmerge).
_TRIABLE_MEMBERS = [
    _member("p1", "physical"), _member("p2", "physical"),
    _member("a1", "abstract"), _member("a2", "abstract"),
]
_TRIABLE_JUDGED = {"p1": "physical", "p2": "physical", "a1": "abstract", "a2": "abstract"}


# --- checks ---------------------------------------------------------------

def check_triable_when_both_islands_genuine() -> None:
    got = _classify(_TRIABLE_MEMBERS, _TRIABLE_JUDGED)
    if got != "triable":
        raise CheckFailure(f"genuine 2+2 should be triable, got {got!r}")


def check_fake_physical_island_is_contaminated() -> None:
    # Three physical-LABELED members, all genuinely abstract (the 波动 pattern):
    # the labeled physical island is an artifact ⇒ overmerge refuted.
    members = [
        _member("p1", "physical"), _member("p2", "physical"), _member("p3", "physical"),
        _member("a1", "abstract"), _member("a2", "abstract"),
    ]
    mapping = {"p1": "abstract", "p2": "abstract", "p3": "abstract",
               "a1": "abstract", "a2": "abstract"}
    got = _classify(members, mapping)
    if got != "label_contaminated_suspect":
        raise CheckFailure(f"fake physical island should be contaminated, got {got!r}")


def check_judged_overrides_label() -> None:
    # Same shape as the triable fixture, but the two physical-LABELED members
    # are judged abstract. A label/matched-based rule would call this triable;
    # the judged-based rule must call it contaminated.
    mapping = {"p1": "abstract", "p2": "abstract", "a1": "abstract", "a2": "abstract"}
    got = _classify(_TRIABLE_MEMBERS, mapping)
    if got != "label_contaminated_suspect":
        raise CheckFailure(
            f"judged_sense must override label; expected contaminated, got {got!r}"
        )


def check_unjudged_physical_needs_judgment() -> None:
    mapping = {"p1": "physical", "a1": "abstract", "a2": "abstract"}  # p2 unjudged
    got = _classify(_TRIABLE_MEMBERS, mapping)
    if got != "needs_more_judgment":
        raise CheckFailure(f"unjudged physical member should defer, got {got!r}")


def check_min_side_boundary_tracks_constant() -> None:
    # Exactly MIN_SIDE genuine each ⇒ triable; one fewer genuine physical ⇒ not.
    phys = [_member(f"p{i}", "physical") for i in range(MIN_SIDE)]
    abst = [_member(f"a{i}", "abstract") for i in range(MIN_SIDE)]
    judged = {m["input_sentence_id"]: "physical" for m in phys}
    judged.update({m["input_sentence_id"]: "abstract" for m in abst})
    if _classify(phys + abst, judged) != "triable":
        raise CheckFailure(f"{MIN_SIDE}+{MIN_SIDE} genuine should be triable")
    # Demote one genuine physical to abstract ⇒ physical island falls below MIN_SIDE.
    judged[phys[0]["input_sentence_id"]] = "abstract"
    if _classify(phys + abst, judged) != "label_contaminated_suspect":
        raise CheckFailure("MIN_SIDE-1 genuine physical should be contaminated")


def check_runner_imports_no_signal_path() -> int:
    bad = _signal_imports(RUNNER_SRC.read_text(encoding="utf-8"))
    if bad:
        raise CheckFailure(
            f"runner imports signal-path module(s) {bad}; judged_sense must not be"
            " able to reach scheduler/former/recall/deposition (spec §1/§8)"
        )
    return len(FORBIDDEN_PKGS)


# --- mutation self-tests (prove the checks bite) --------------------------

def _expect_failure(action: Callable[[], object], message: str) -> None:
    try:
        action()
    except CheckFailure:
        return
    raise CheckFailure(message)


def selftest_label_based_rule_would_be_caught() -> None:
    # If the rule classified by LABEL, the judged_overrides_label fixture would
    # be triable. Assert the real rule does NOT return triable there.
    if _classify(_TRIABLE_MEMBERS,
                 {"p1": "abstract", "p2": "abstract", "a1": "abstract", "a2": "abstract"}) == "triable":
        raise CheckFailure("rule used label, not judged_sense")


def selftest_mutation_flips_verdict() -> None:
    # The triable fixture must be sensitive: demoting one genuine physical flips it.
    mutated = dict(_TRIABLE_JUDGED)
    mutated["p1"] = "abstract"
    if _classify(_TRIABLE_MEMBERS, mutated) == "triable":
        raise CheckFailure("verdict insensitive to a genuine-physical demotion")


def selftest_signal_import_scanner_bites() -> None:
    # A planted signal-path import must be detected; prose must not be.
    if not _signal_imports("from weilan.runtime.scheduler import Scheduler\n"):
        raise CheckFailure("signal-import scanner missed a planted import")
    if _signal_imports('"""mentions scheduler and deposition in prose"""\n'):
        raise CheckFailure("signal-import scanner false-flagged docstring prose")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== m6b overmerge label-audit-0 check ==")
    failures: List[str] = []

    def run_check(name: str, action: Callable[[], object]) -> None:
        try:
            result = action()
            detail = f" ({result})" if isinstance(result, int) else ""
            print(f"[check] {name}: PASS{detail}")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("triable_when_both_islands_genuine", check_triable_when_both_islands_genuine)
    run_check("fake_physical_island_is_contaminated", check_fake_physical_island_is_contaminated)
    run_check("judged_overrides_label", check_judged_overrides_label)
    run_check("unjudged_physical_needs_judgment", check_unjudged_physical_needs_judgment)
    run_check("min_side_boundary_tracks_constant", check_min_side_boundary_tracks_constant)
    run_check("runner_imports_no_signal_path", check_runner_imports_no_signal_path)

    selftests = (
        ("label_based_rule_would_be_caught", selftest_label_based_rule_would_be_caught),
        ("mutation_flips_verdict", selftest_mutation_flips_verdict),
        ("signal_import_scanner_bites", selftest_signal_import_scanner_bites),
    )
    for name, selftest in selftests:
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS — admissibility rule reads judged_sense, not labels, and stays isolated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
