"""Fast checks for M6B-CROSS-SURFACE-BUDGET-PRECHECK-0 (boundary ruler + gate).

Design: ``specs/M6B_cross_surface_budget_precheck_0_design.md`` §5. Network-free:
the ruler logic is tested with hand-made cosine lists and injected vectors (the
real-provider run is the runner's one-shot job, not this suite). Each tooth is
demonstrated to fail on bad input.
"""

from __future__ import annotations

from typing import Dict, List

from weilan.language_ingress.embedding_provider import HashFallbackProvider
from weilan.lab.m6b_cross_surface_budget_precheck_0 import (
    DEFAULT_SEP_TOL,
    EXPECTED_PROVIDER_KIND,
    PROGRAM,
    compute_precheck,
    global_verdict,
    surface_boundary,
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def _const(value: float, n: int = 15) -> List[float]:
    return [value] * n


def _surfaces(spec: Dict[str, tuple]) -> Dict[str, Dict[str, object]]:
    return {
        name: surface_boundary(within, cross, sep_tol=DEFAULT_SEP_TOL)
        for name, (within, cross) in spec.items()
    }


def check_verdict_no_granularity_dilemma() -> Dict:
    # two surfaces, both cleanly separable, ranges non-overlapping → one global T.
    surfaces = _surfaces({
        "A": (_const(0.90), _const(0.10)),
        "B": (_const(0.85), _const(0.20)),
    })
    result = global_verdict(surfaces, sep_tol=DEFAULT_SEP_TOL)
    if result["verdict"] != "no_granularity_dilemma":
        raise CheckFailure(f"expected no_granularity_dilemma, got {result['verdict']} ({result})")
    return {"global_lower": round(result["global_lower"], 2), "global_upper": round(result["global_upper"], 2)}


def check_verdict_representation_debt() -> Dict:
    # one surface whose senses overlap at the boundary (within_low <= cross_high).
    surfaces = _surfaces({
        "A": (_const(0.90), _const(0.10)),
        "B": (_const(0.30), _const(0.40)),
    })
    result = global_verdict(surfaces, sep_tol=DEFAULT_SEP_TOL)
    if result["verdict"] != "representation_debt":
        raise CheckFailure(f"expected representation_debt, got {result['verdict']} ({result})")
    if "B" not in result["failing_surfaces"]:
        raise CheckFailure(f"failing surface B not flagged: {result}")
    return {"failing": result["failing_surfaces"]}


def check_boundary_ruler_not_fooled_by_mean() -> Dict:
    # MEAN says separable, BOUNDARY says no — the gatekeeper must follow the
    # boundary. (This is the real 小米/资本 case from the live run.)
    within = _const(0.90, 15) + _const(0.20, 5)   # mean 0.725
    cross = _const(0.10, 15) + _const(0.85, 5)    # mean 0.288
    boundary = surface_boundary(within, cross, sep_tol=DEFAULT_SEP_TOL)
    if not (boundary["mean_within"] > boundary["mean_cross"]):
        raise CheckFailure("fixture is not mean-separable; tooth is vacuous")
    if boundary["separable"]:
        raise CheckFailure(f"boundary ruler was fooled by the mean (declared separable): {boundary}")
    return {"mean_within": round(boundary["mean_within"], 3), "within_low": round(boundary["within_low"], 3)}


def check_verdict_dilemma_authorizes_pilot() -> Dict:
    # each surface separable, but no single global T (max cross_high >= min within_low).
    surfaces = _surfaces({
        "A": (_const(0.45), _const(0.10)),   # separable, within_low 0.45
        "B": (_const(0.52), _const(0.48)),   # separable (0.52 > 0.50), cross_high 0.48
    })
    result = global_verdict(surfaces, sep_tol=DEFAULT_SEP_TOL)
    if result["verdict"] != "dilemma_present_authorize_pilot":
        raise CheckFailure(f"expected dilemma_present_authorize_pilot, got {result['verdict']} ({result})")
    if result["single_global_threshold_feasible"]:
        raise CheckFailure(f"dilemma verdict but a single global T was deemed feasible: {result}")
    return {"global_lower": round(result["global_lower"], 2), "global_upper": round(result["global_upper"], 2)}


def check_provider_fail_closed_gate() -> Dict:
    # the runner's gate constant must be the real model, and the hash fallback
    # must NOT match it (so a fallback provider is blocked, not silently used).
    if EXPECTED_PROVIDER_KIND != "st:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2":
        raise CheckFailure(f"unexpected provider gate constant: {EXPECTED_PROVIDER_KIND}")
    if HashFallbackProvider().provider_kind == EXPECTED_PROVIDER_KIND:
        raise CheckFailure("hash fallback would pass the provider gate")
    return {"gate": EXPECTED_PROVIDER_KIND}


def check_label_isolation_at_embedding_boundary() -> Dict:
    # compute_precheck must pass raw TEXT to the vector function, never the
    # sense label. A spy records every argument the embedding boundary sees.
    seen: List[str] = []

    def spy(text: str):
        seen.append(text)
        return (1.0, 0.0) if "fruit" in text else (0.0, 1.0)

    occurrences = [
        {"surface": "苹果", "sense": "fruit", "ref": "f1", "text": "fruit_sentence_one"},
        {"surface": "苹果", "sense": "fruit", "ref": "f2", "text": "fruit_sentence_two"},
        {"surface": "苹果", "sense": "company", "ref": "c1", "text": "company_sentence_one"},
        {"surface": "苹果", "sense": "company", "ref": "c2", "text": "company_sentence_two"},
    ]
    compute_precheck(occurrences, spy)
    texts = {occ["text"] for occ in occurrences}
    if set(seen) != texts:
        raise CheckFailure(f"embedding boundary saw non-text args: {set(seen) - texts}")
    for label in ("fruit", "company"):
        if label in seen:
            raise CheckFailure(f"sense label {label!r} reached the embedding boundary")
    return {"texts_embedded": len(seen)}


def main() -> int:
    import sys

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"== {PROGRAM} IMPLEMENTATION CHECK ==")
    failures: List[str] = []
    checks = (
        ("verdict_no_granularity_dilemma", check_verdict_no_granularity_dilemma),
        ("verdict_representation_debt", check_verdict_representation_debt),
        ("boundary_ruler_not_fooled_by_mean", check_boundary_ruler_not_fooled_by_mean),
        ("verdict_dilemma_authorizes_pilot", check_verdict_dilemma_authorizes_pilot),
        ("provider_fail_closed_gate", check_provider_fail_closed_gate),
        ("label_isolation_at_embedding_boundary", check_label_isolation_at_embedding_boundary),
    )
    for name, action in checks:
        try:
            result = action()
            suffix = f" ({result})" if isinstance(result, dict) else ""
            print(f"[check] {name}: PASS{suffix}")
        except Exception as exc:  # noqa: BLE001
            failures.append(f"{name}: {exc}")
            print(f"[check] {name}: FAIL - {exc}")

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS (boundary ruler / three verdicts / mean-not-fooled / provider gate / label isolation)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
