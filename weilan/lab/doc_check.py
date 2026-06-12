"""Doc verifier: documentation gets the same treatment as code.

The documentation contract (CLAUDE.md) says docs must not state what the
machine can answer, and must not drift from reality. This check makes the
contract enforceable:

1. required_docs_exist — the five-piece set plus the named exceptions exist;
   the root carries no stray legacy docs (old WEILAN_* files belong to
   legacy/docs).
2. claimed_modules_resolve — every `weilan.*` module path mentioned in
   CLAUDE.md actually imports.
3. claimed_paths_exist — every repo path mentioned in CLAUDE.md exists.
4. state_matches_measurement — STATE.md carries a machine anchor
   (`<!-- doc_check:... -->`); its headline numbers are recomputed live:
   leave-one-out accuracy from the real eval, verdict from the real
   ablation decision table. A doc claiming numbers the lab cannot
   reproduce fails here.

Each check is paired with a self-test that must fail on known-bad input.

Run:

    python -m weilan.lab.doc_check
"""

import importlib
import re
import sys
from pathlib import Path
from typing import Callable, List

ROOT = Path(__file__).resolve().parents[2]

REQUIRED_DOCS = (
    "CLAUDE.md",
    "STATE.md",
    "ROADMAP.md",
    "DECISIONS.md",
    "legacy/README.md",
    "corpus/README.md",
    "weilan/kernel/KERNEL-PRINCIPLE-CONTRACT.md",
)
FORBIDDEN_AT_ROOT = (
    "WEILAN_AGENT_CONTEXT.md",
    "WEILAN_STATE.md",
    "WEILAN_ROADMAP.md",
    "WEILAN_AUDIT_LEDGER.md",
    "WEILAN_RESOURCE_MAP.md",
    "REPOSITORY_TREE.md",
)
ANCHOR_PATTERN = re.compile(
    r"<!--\s*doc_check:loo_overall=(\d+)/(\d+)\s+verdict=(\w+)\s*-->"
)
MODULE_PATTERN = re.compile(r"\bweilan(?:\.\w+)+\b")
PATH_PATTERN = re.compile(
    r"`((?:corpus|theory|legacy|logs|weilan)/[\w./\-]*)`"
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_required_docs(root: Path = ROOT) -> None:
    for relative in REQUIRED_DOCS:
        if not (root / relative).exists():
            raise CheckFailure(f"required doc missing: {relative}")
    for stray in FORBIDDEN_AT_ROOT:
        if (root / stray).exists():
            raise CheckFailure(
                f"legacy doc at root: {stray} (belongs in legacy/docs)"
            )


def check_claimed_modules(claude_text: str) -> int:
    names = sorted(set(MODULE_PATTERN.findall(claude_text)))
    if not names:
        raise CheckFailure("CLAUDE.md mentions no weilan modules; scan vacuous")
    for name in names:
        try:
            importlib.import_module(name)
            continue
        except ModuleNotFoundError:
            pass
        except Exception as error:
            raise CheckFailure(f"CLAUDE.md module {name} fails to import: {error!r}")
        # A dotted mention may name an attribute of a module; the parent must
        # then import and actually carry that attribute. No deeper fallback.
        parent, _, leaf = name.rpartition(".")
        try:
            module = importlib.import_module(parent)
        except Exception:
            raise CheckFailure(f"CLAUDE.md mentions unresolvable module: {name}")
        if not hasattr(module, leaf):
            raise CheckFailure(f"CLAUDE.md mentions unresolvable module: {name}")
    return len(names)


def check_claimed_paths(claude_text: str, root: Path = ROOT) -> int:
    paths = sorted(set(PATH_PATTERN.findall(claude_text)))
    if not paths:
        raise CheckFailure("CLAUDE.md mentions no repo paths; scan vacuous")
    for relative in paths:
        if not (root / relative).exists():
            raise CheckFailure(f"CLAUDE.md mentions missing path: {relative}")
    return len(paths)


def check_state_matches_measurement(state_text: str) -> None:
    anchor = ANCHOR_PATTERN.search(state_text)
    if not anchor:
        raise CheckFailure("STATE.md has no doc_check anchor")
    claimed_correct, claimed_total = int(anchor.group(1)), int(anchor.group(2))
    claimed_verdict = anchor.group(3)

    from weilan.lab.ablation_20_8e import run_ablation
    from weilan.lab.eval_20_8d import load_items, run_leave_one_out

    items = load_items()
    loo = run_leave_one_out(items)
    if (loo.overall_correct, loo.overall_scoreable) != (claimed_correct, claimed_total):
        raise CheckFailure(
            f"STATE.md claims LOO {claimed_correct}/{claimed_total};"
            f" measurement says {loo.overall_correct}/{loo.overall_scoreable}"
        )
    report = run_ablation(items)
    if report.verdict != claimed_verdict:
        raise CheckFailure(
            f"STATE.md claims verdict {claimed_verdict!r};"
            f" ablation says {report.verdict!r}"
        )


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_missing_doc_detected() -> None:
    fake_root = ROOT / "weilan"  # a directory that lacks the five-piece set
    try:
        check_required_docs(fake_root)
    except CheckFailure:
        return
    raise CheckFailure("required-docs check accepted a root without docs")


def selftest_bad_module_detected() -> None:
    try:
        check_claimed_modules("see weilan.does_not_exist for details")
    except CheckFailure:
        return
    raise CheckFailure("module scan accepted an unresolvable module mention")


def selftest_bad_path_detected() -> None:
    try:
        check_claimed_paths("data in `corpus/does_not_exist.json`")
    except CheckFailure:
        return
    raise CheckFailure("path scan accepted a missing path mention")


def selftest_tampered_state_detected() -> None:
    tampered = "<!-- doc_check:loo_overall=36/36 verdict=kernel_strong -->"
    try:
        check_state_matches_measurement(tampered)
    except CheckFailure:
        return
    raise CheckFailure("state check accepted inflated numbers")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    claude_text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    state_text = (ROOT / "STATE.md").read_text(encoding="utf-8")

    print("== doc check ==")
    failures: List[str] = []

    def run_check(name: str, action: Callable[[], object]) -> None:
        try:
            result = action()
            detail = f" ({result})" if isinstance(result, int) else ""
            print(f"[check] {name}: PASS{detail}")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("required_docs_exist", check_required_docs)
    run_check("claimed_modules_resolve", lambda: check_claimed_modules(claude_text))
    run_check("claimed_paths_exist", lambda: check_claimed_paths(claude_text))
    run_check(
        "state_matches_measurement",
        lambda: check_state_matches_measurement(state_text),
    )

    selftests = (
        ("missing_doc_detected", selftest_missing_doc_detected),
        ("bad_module_detected", selftest_bad_module_detected),
        ("bad_path_detected", selftest_bad_path_detected),
        ("tampered_state_detected", selftest_tampered_state_detected),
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
    print("RESULT: PASS — docs point at reality and lies would be caught")
    return 0


if __name__ == "__main__":
    sys.exit(main())
