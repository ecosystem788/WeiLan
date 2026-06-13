"""Layout verifier: the three-zone boundary is machine-enforced.

Zones:
- organism  weilan.kernel / weilan.language_ingress /
            weilan.semantic_competition / weilan.wir
- lab       weilan.lab (exams, verifiers, this file)
- legacy    top-level legacy/ (never importable, never imported)

What is verified:

1. organism_never_imports_lab_or_legacy — AST scan of every organism module:
   no import may resolve into weilan.lab or legacy. Exam apparatus must not
   leak into the organism.
2. organism_never_imports_moved_modules — the modules relocated to legacy
   (receipts, percept_frame, output, feedback, semantic_dynamics, memory,
   runtime, semantic_deposition, agent_gate, the 18.x ingress set, the wir
   overbuild set) must not be referenced by organism imports.
3. organism_imports_cleanly — every organism module actually imports
   (catches anything broken by the move).
4. lab_imports_cleanly — every lab module actually imports.

Each check is paired with a self-test that must fail on known-bad input.

Run:

    python -m weilan.lab.layout_check
"""

import ast
import importlib
import sys
from pathlib import Path
from typing import Callable, List, Tuple

ORGANISM_PACKAGES = (
    "weilan.kernel",
    "weilan.language_ingress",
    "weilan.semantic_competition",
    "weilan.wir",
    # reborn organs (M3 memory, M4 runtime): scanned like any organism
    # package; their old namesakes lived in legacy and were once listed in
    # MOVED_MODULE_PREFIXES — removed there when the new organs were built.
    "weilan.memory",
    "weilan.runtime",
    "weilan.speech",
)
LAB_PACKAGE = "weilan.lab"

FORBIDDEN_PREFIXES = ("weilan.lab", "legacy")
MOVED_MODULE_PREFIXES = (
    "weilan.receipts",
    "weilan.percept_frame",
    "weilan.output",
    "weilan.feedback",
    "weilan.semantic_dynamics",
    "weilan.semantic_deposition",
    "weilan.agent_gate",
    "weilan.language_ingress.bundle",
    "weilan.language_ingress.carrier_builder",
    "weilan.language_ingress.kernel_run",
    "weilan.language_ingress.multi_step_kernel_run",
    "weilan.language_ingress.wir_ingress",
    "weilan.wir.coverage_expansion",
    "weilan.wir.dynamic_edge_evidence",
    "weilan.wir.trajectory_projection",
    "weilan.wir.incremental_operator_runtime",
    "weilan.wir.kernel_dynamics_projection",
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def _package_dir(package: str) -> Path:
    module = importlib.import_module(package)
    return Path(module.__file__).parent


def _module_names(package: str) -> Tuple[str, ...]:
    directory = _package_dir(package)
    return tuple(
        f"{package}.{path.stem}"
        for path in sorted(directory.glob("*.py"))
        if path.stem != "__init__"
    ) + (package,)


def imported_names(source: str) -> Tuple[str, ...]:
    tree = ast.parse(source)
    names: List[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.append(node.module)
    return tuple(names)


def check_no_forbidden_imports(source: str, origin: str) -> None:
    for name in imported_names(source):
        for prefix in FORBIDDEN_PREFIXES:
            if name == prefix or name.startswith(prefix + "."):
                raise CheckFailure(f"{origin} imports forbidden zone: {name}")
        for prefix in MOVED_MODULE_PREFIXES:
            if name == prefix or name.startswith(prefix + "."):
                raise CheckFailure(f"{origin} imports moved legacy module: {name}")


def check_organism_boundaries() -> int:
    scanned = 0
    for package in ORGANISM_PACKAGES:
        for path in sorted(_package_dir(package).glob("*.py")):
            check_no_forbidden_imports(
                path.read_text(encoding="utf-8"), f"{package}/{path.name}"
            )
            scanned += 1
    if scanned == 0:
        raise CheckFailure("no organism modules scanned; check is vacuous")
    return scanned


def check_imports_cleanly(package: str) -> int:
    count = 0
    for name in _module_names(package):
        try:
            importlib.import_module(name)
        except Exception as error:
            raise CheckFailure(f"{name} failed to import: {error!r}")
        count += 1
    return count


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_lab_import_flagged() -> None:
    planted = "from weilan.lab.eval_20_8d import load_items"
    try:
        check_no_forbidden_imports(planted, "selftest:planted")
    except CheckFailure:
        return
    raise CheckFailure("boundary scan accepted an organism->lab import")


def selftest_legacy_import_flagged() -> None:
    planted = "from weilan.semantic_deposition.candidate_store import anything"
    try:
        check_no_forbidden_imports(planted, "selftest:planted")
    except CheckFailure:
        return
    raise CheckFailure("boundary scan accepted an import of a moved module")


def selftest_broken_import_detected() -> None:
    try:
        check_imports_cleanly("weilan.does_not_exist")
    except (CheckFailure, ModuleNotFoundError):
        return
    raise CheckFailure("import sweep accepted a nonexistent package")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== layout check ==")
    failures: List[str] = []

    def run_check(name: str, action: Callable[[], object]) -> None:
        try:
            result = action()
            detail = f" ({result} modules)" if isinstance(result, int) else ""
            print(f"[check] {name}: PASS{detail}")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("organism_boundaries", check_organism_boundaries)
    for package in ORGANISM_PACKAGES:
        run_check(
            f"imports_cleanly:{package}",
            lambda p=package: check_imports_cleanly(p),
        )
    run_check(
        f"imports_cleanly:{LAB_PACKAGE}",
        lambda: check_imports_cleanly(LAB_PACKAGE),
    )

    selftests = (
        ("lab_import_flagged", selftest_lab_import_flagged),
        ("legacy_import_flagged", selftest_legacy_import_flagged),
        ("broken_import_detected", selftest_broken_import_detected),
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
    print("RESULT: PASS — three-zone boundary holds and all live modules import")
    return 0


if __name__ == "__main__":
    sys.exit(main())
