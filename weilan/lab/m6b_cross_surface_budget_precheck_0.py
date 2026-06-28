"""M6B-CROSS-SURFACE-BUDGET-PRECHECK-0 runner — embedding separability +
single-global-threshold-feasibility gate for the cross-surface budget pilot.

Design / pre-registration: ``specs/M6B_cross_surface_budget_precheck_0_design.md``.

This is a GATEKEEPER, not a mechanism: it only reads the real provider's
sentence vectors and rules whether a word-level polysemy corpus is *eligible*
to test full's global-受限生成 surplus. It builds NO arena, calls NO kernel,
runs NO competition/collapse.

Verdict uses a BOUNDARY ruler (q10 within / q90 cross), not means — one bad
pair must not be averaged away. lab-side sense labels are a precheck audit
oracle (they build within/cross pairs) and never enter the embedding provider
or any mechanism path; ``compute_precheck`` only ever passes raw text to the
vector function.

Exits (mutually exclusive, see spec §4):
  representation_debt            — some surface's senses are not boundary-separable
  no_granularity_dilemma         — one global threshold separates ALL surfaces (too easy)
  dilemma_present_authorize_pilot — each surface separable BUT no single global T (authorize B)
  blocked_engineering            — provider fallback / load / IO failure
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Callable, Dict, List, Sequence

from weilan.language_ingress.embedding_provider import (
    REAL_MODEL_REF,
    cosine,
    select_real_provider,
)

PROGRAM = "M6B-CROSS-SURFACE-BUDGET-PRECHECK-0"
ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = ROOT / "corpus" / "m6b_cross_surface_budget_precheck_0_fixture_v0.jsonl"
MANIFEST_DIR = ROOT / "memory_store" / "m6b_cross_surface_budget_precheck_0"

DEFAULT_SEP_TOL = 0.02
DEFAULT_SMALL_SAMPLE = 10  # below this, use min/max instead of q10/q90
Q_LOW = 10.0
Q_HIGH = 90.0

EXPECTED_PROVIDER_KIND = f"st:{REAL_MODEL_REF}"


class PrecheckError(Exception):
    """Raised on provider fail-closed / IO failure (→ blocked_engineering)."""


def _percentile(values: Sequence[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    pos = (len(ordered) - 1) * (q / 100.0)
    low = math.floor(pos)
    high = math.ceil(pos)
    if low == high:
        return ordered[int(pos)]
    frac = pos - low
    return ordered[low] * (1.0 - frac) + ordered[high] * frac


def load_fixture(path: Path = FIXTURE_PATH) -> List[Dict[str, str]]:
    occurrences: List[Dict[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        occurrences.append(json.loads(line))
    return occurrences


def surface_boundary(
    within_cosines: Sequence[float],
    cross_cosines: Sequence[float],
    *,
    sep_tol: float = DEFAULT_SEP_TOL,
    small_sample: int = DEFAULT_SMALL_SAMPLE,
) -> Dict[str, object]:
    """Boundary ruler for one surface. within_low = q10 (min if tiny sample);
    cross_high = q90 (max if tiny sample). Means are diagnostics only."""

    if within_cosines:
        within_low = (
            min(within_cosines)
            if len(within_cosines) < small_sample
            else _percentile(within_cosines, Q_LOW)
        )
    else:
        within_low = 0.0
    if cross_cosines:
        cross_high = (
            max(cross_cosines)
            if len(cross_cosines) < small_sample
            else _percentile(cross_cosines, Q_HIGH)
        )
    else:
        cross_high = 1.0  # no cross evidence → cannot certify separability

    return {
        "within_low": within_low,
        "cross_high": cross_high,
        "local_gap": within_low - cross_high,
        "separable": bool(within_low > cross_high + sep_tol),
        "mean_within": (sum(within_cosines) / len(within_cosines)) if within_cosines else 0.0,
        "mean_cross": (sum(cross_cosines) / len(cross_cosines)) if cross_cosines else 0.0,
    }


def global_verdict(
    per_surface: Dict[str, Dict[str, object]], *, sep_tol: float = DEFAULT_SEP_TOL
) -> Dict[str, object]:
    """Map per-surface boundaries to the mutually-exclusive precheck verdict."""

    failing = sorted(s for s, b in per_surface.items() if not b["separable"])
    global_lower = max((b["cross_high"] for b in per_surface.values()), default=0.0)
    global_upper = min((b["within_low"] for b in per_surface.values()), default=0.0)
    single_t_feasible = (global_lower + sep_tol) < global_upper

    if failing:
        verdict = "representation_debt"
    elif single_t_feasible:
        verdict = "no_granularity_dilemma"
    else:
        verdict = "dilemma_present_authorize_pilot"

    return {
        "failing_surfaces": failing,
        "global_lower": global_lower,
        "global_upper": global_upper,
        "single_global_threshold_feasible": single_t_feasible,
        "verdict": verdict,
    }


def compute_precheck(
    occurrences: Sequence[Dict[str, str]],
    vector_fn: Callable[[str], Sequence[float]],
    *,
    sep_tol: float = DEFAULT_SEP_TOL,
    small_sample: int = DEFAULT_SMALL_SAMPLE,
) -> Dict[str, object]:
    """Pure ruler over (occurrences, vector_fn). vector_fn receives raw TEXT
    only — sense labels never reach the embedding boundary (label isolation)."""

    by_surface: Dict[str, Dict[str, List[str]]] = defaultdict(lambda: defaultdict(list))
    text_by_ref: Dict[str, str] = {}
    for occ in occurrences:
        by_surface[occ["surface"]][occ["sense"]].append(occ["ref"])
        text_by_ref[occ["ref"]] = occ["text"]

    vec_by_ref = {ref: tuple(vector_fn(text)) for ref, text in text_by_ref.items()}

    per_surface: Dict[str, Dict[str, object]] = {}
    for surface, by_sense in by_surface.items():
        senses = sorted(by_sense)
        within: List[float] = []
        for sense in senses:
            refs = by_sense[sense]
            for i in range(len(refs)):
                for j in range(i + 1, len(refs)):
                    within.append(cosine(vec_by_ref[refs[i]], vec_by_ref[refs[j]]))
        cross: List[float] = []
        for a in range(len(senses)):
            for b in range(a + 1, len(senses)):
                for ra in by_sense[senses[a]]:
                    for rb in by_sense[senses[b]]:
                        cross.append(cosine(vec_by_ref[ra], vec_by_ref[rb]))
        boundary = surface_boundary(within, cross, sep_tol=sep_tol, small_sample=small_sample)
        boundary["senses"] = senses
        boundary["n_within"] = len(within)
        boundary["n_cross"] = len(cross)
        per_surface[surface] = boundary

    result = global_verdict(per_surface, sep_tol=sep_tol)
    result["per_surface"] = per_surface
    result["sep_tol"] = sep_tol
    return result


def _fixture_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_manifest(result: Dict[str, object], provider_kind: str) -> Path:
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {
        "program": PROGRAM,
        "fixture_path": str(FIXTURE_PATH.relative_to(ROOT)),
        "fixture_sha256": _fixture_sha256(FIXTURE_PATH),
        "provider_kind": provider_kind,
        "model_ref": REAL_MODEL_REF,
        "sep_tol": result["sep_tol"],
        "verdict": result["verdict"],
        "global_lower": round(float(result["global_lower"]), 6),
        "global_upper": round(float(result["global_upper"]), 6),
        "single_global_threshold_feasible": result["single_global_threshold_feasible"],
        "failing_surfaces": result["failing_surfaces"],
        "per_surface": {
            surface: {
                "senses": boundary["senses"],
                "within_low": round(float(boundary["within_low"]), 6),
                "cross_high": round(float(boundary["cross_high"]), 6),
                "local_gap": round(float(boundary["local_gap"]), 6),
                "separable": boundary["separable"],
                "mean_within": round(float(boundary["mean_within"]), 6),
                "mean_cross": round(float(boundary["mean_cross"]), 6),
                "n_within": boundary["n_within"],
                "n_cross": boundary["n_cross"],
            }
            for surface, boundary in result["per_surface"].items()
        },
    }
    path = MANIFEST_DIR / "precheck_manifest.json"
    payload = json.dumps(manifest, ensure_ascii=False, indent=2)
    path.write_text(payload, encoding="utf-8")
    (MANIFEST_DIR / "precheck_manifest.sha256").write_text(
        hashlib.sha256(payload.encode("utf-8")).hexdigest(), encoding="utf-8"
    )
    return path


def main() -> int:
    import sys

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"== {PROGRAM} RUN ==")
    provider = select_real_provider()
    provider_kind = getattr(provider, "provider_kind", "unknown")
    if provider_kind != EXPECTED_PROVIDER_KIND:
        print(f"VERDICT: blocked_engineering (provider fallback: {provider_kind!r} != {EXPECTED_PROVIDER_KIND!r})")
        return 0

    occurrences = load_fixture()
    try:
        result = compute_precheck(occurrences, provider.vector)
    except Exception as exc:  # noqa: BLE001 - provider load / IO fail closed
        print(f"VERDICT: blocked_engineering (provider/IO failure: {exc!r})")
        return 0

    print(f"provider={provider_kind}  surfaces={len(result['per_surface'])}  sep_tol={result['sep_tol']}")
    print(f"{'surface':<10} {'within_low(q10)':>15} {'cross_high(q90)':>15} {'gap':>8} {'sep':>5}   (mean_w/mean_c)")
    for surface, b in result["per_surface"].items():
        print(
            f"{surface:<10} {float(b['within_low']):>15.4f} {float(b['cross_high']):>15.4f} "
            f"{float(b['local_gap']):>8.4f} {str(b['separable']):>5}   "
            f"({float(b['mean_within']):.3f}/{float(b['mean_cross']):.3f})"
        )
    print(
        f"global_lower=max(cross_high)={float(result['global_lower']):.4f}  "
        f"global_upper=min(within_low)={float(result['global_upper']):.4f}  "
        f"single_global_T_feasible={result['single_global_threshold_feasible']}"
    )
    if result["failing_surfaces"]:
        print(f"failing_surfaces (boundary糊): {result['failing_surfaces']}")
    manifest_path = _write_manifest(result, provider_kind)
    print(f"VERDICT: {result['verdict']}")
    print(f"manifest: {manifest_path.relative_to(ROOT)}")
    return 0


__all__ = [
    "DEFAULT_SEP_TOL",
    "DEFAULT_SMALL_SAMPLE",
    "EXPECTED_PROVIDER_KIND",
    "FIXTURE_PATH",
    "PROGRAM",
    "PrecheckError",
    "compute_precheck",
    "global_verdict",
    "load_fixture",
    "surface_boundary",
]


if __name__ == "__main__":
    raise SystemExit(main())
