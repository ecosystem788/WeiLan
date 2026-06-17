"""WALL-3b centroid cache check: occ-independent centroid memoization,
bit-for-bit equivalence + M6b cluster-count invariance (切主链).

The online former now memoizes ``OnlineCluster.centroid()`` (WALL-3a found the
rebuild is the online-ingest head, 98.2% pure repeat). This check holds that the
cache is a pure memoization — it changes no centroid VALUE and no per-cluster
cosine comparison (= the cluster count M6b observes), only the cost of producing
the same value.

Guards (run_all fast):
  1. bitwise_equivalence  — former(use_centroid_cache=True) vs (False) over the
     same occurrences: records() (incl centroid tuple) + cluster_count trace
     bit-identical.
  2. m6b_invariant        — cosine comparison count + call count identical cached
     vs uncached (cache memoizes the value, never skips a comparison = never
     touches the cluster-count cardiogram).
  3. determinism          — cached former, same stream twice, records identical.
  4. cold_read            — cached former one-shot vs from_state resume: records
     bit-identical (cache is derived, survives save/load + seam sync).
Teeth:
  - stale_cache_caught    — an absorb that forgets to invalidate -> records
                            diverge -> equivalence guard fires.
  - wrong_centroid_caught — a corrupted cached centroid -> records diverge ->
                            equivalence guard fires.
  - dropped_comparison_caught — an undercounted comparison -> m6b invariant fires.

Read-only on the main chain (toggles the seam at former level). Perf is shown
separately by re-running ``wall3a_online_churn_probe`` (rebuild seconds drop).

Run:
    python -u -m weilan.lab.wall3b_centroid_cache_check
"""

import shutil
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Sequence, Tuple

import weilan.memory.online_type as online_mod
from weilan.lab.online_type_t1_check import corpus_payload, ordered_occurrences
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.online_type import OnlineCluster, OnlineTypeFormer
from weilan.memory.store import load_online_type_store, save_online_type_store


class CacheFailure(Exception):
    """Raised when a cache guard or tooth does not hold."""


@contextmanager
def count_comparisons():
    """Read-only: count per-cluster cosine comparisons (the M6b cardiogram)
    without changing the result."""

    orig = online_mod.centroid_similarities
    state = {"comparisons": 0, "calls": 0}

    def counted(vec, centroids, use_numpy):
        state["calls"] += 1
        state["comparisons"] += len(centroids)
        return orig(vec, centroids, use_numpy)

    online_mod.centroid_similarities = counted
    try:
        yield state
    finally:
        online_mod.centroid_similarities = orig


def run_former(occurrences, provider, use_centroid_cache: bool):
    with count_comparisons() as state:
        former = OnlineTypeFormer(provider, use_centroid_cache=use_centroid_cache)
        former.ingest_all(occurrences)
        records = former.records()
        trace = tuple((s, len(former.clusters[s])) for s in sorted(former.clusters))
    return records, trace, dict(state)


# --------------------------------------------------------------------------- #
def check_bitwise_equivalence(cached, uncached) -> None:
    cr, ct, _ = cached
    ur, ut, _ = uncached
    if cr != ur:
        raise CacheFailure(
            "cached records differ from uncached (centroid value not bit-identical)"
        )
    if ct != ut:
        raise CacheFailure("cached cluster_count trace differs from uncached")


def check_m6b_invariant(cached, uncached) -> None:
    cs, us = cached[2], uncached[2]
    if cs["comparisons"] != us["comparisons"] or cs["calls"] != us["calls"]:
        raise CacheFailure(
            f"cache changed cosine work: cached={cs} uncached={us} — the cache must "
            "memoize the centroid VALUE, never skip a per-cluster comparison (M6b 簇数)"
        )
    if cs["comparisons"] <= 0:
        raise CacheFailure("no cosine comparisons measured — check vacuous")


def check_determinism(occurrences, provider) -> None:
    a = run_former(occurrences, provider, True)
    b = run_former(occurrences, provider, True)
    if a[0] != b[0] or a[1] != b[1]:
        raise CacheFailure("cached former not deterministic across runs")


def check_cold_read(occurrences, provider, work: Path) -> None:
    half = len(occurrences) // 2
    one_shot = OnlineTypeFormer(provider, use_centroid_cache=True)
    one_shot.ingest_all(occurrences)
    one_records = one_shot.records()

    partial = OnlineTypeFormer(provider, use_centroid_cache=True)
    partial.ingest_all(occurrences[:half])
    state_path = work / "wall3b_resume.json"
    save_online_type_store(partial.clusters, partial._pending, partial._seen, state_path)
    clusters, pending, seen = load_online_type_store(state_path)
    resumed = OnlineTypeFormer.from_state(
        provider, clusters, pending, seen, use_centroid_cache=True
    )
    resumed.ingest_all(occurrences[half:])
    if resumed.records() != one_records:
        raise CacheFailure("cached resume (from_state) records differ from one-shot")


# --------------------------------------------------------------------------- #
def tooth_stale_cache(occurrences, provider, uncached) -> bool:
    """An absorb that forgets to invalidate leaves a stale centroid; the
    equivalence guard must catch the resulting divergence."""

    orig = OnlineCluster.absorb

    def broken(self, vec):
        self.vector_sum = tuple(s + v for s, v in zip(self.vector_sum, vec))
        self.count += 1
        # BUG: forgets self._centroid = None

    OnlineCluster.absorb = broken
    try:
        stale = run_former(occurrences, provider, True)
    finally:
        OnlineCluster.absorb = orig
    try:
        check_bitwise_equivalence(stale, uncached)
    except CacheFailure:
        return True
    return False


def tooth_wrong_centroid(occurrences, provider, uncached) -> bool:
    """A corrupted cached centroid must make records diverge."""

    orig = OnlineCluster.centroid

    def perturbed(self):
        c = orig(self)
        return tuple(x + 0.5 for x in c) if c else c

    OnlineCluster.centroid = perturbed
    try:
        bad = run_former(occurrences, provider, True)
    finally:
        OnlineCluster.centroid = orig
    try:
        check_bitwise_equivalence(bad, uncached)
    except CacheFailure:
        return True
    return False


def tooth_dropped_comparison() -> bool:
    """A dropped per-cluster comparison must trip the M6b invariant."""

    cached = ((), (), {"comparisons": 99, "calls": 10})
    uncached = ((), (), {"comparisons": 100, "calls": 10})
    try:
        check_m6b_invariant(cached, uncached)
    except CacheFailure:
        return True
    return False


# --------------------------------------------------------------------------- #
def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== WALL-3b: centroid cache equivalence + M6b invariance ==")
    provider = default_provider()
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable)")
        return 1
    print(f"provider={provider.provider_kind}")

    occurrences = ordered_occurrences([row["text"] for row in corpus_payload()["items"]])
    root = Path(tempfile.mkdtemp(prefix="wall3b_"))
    failures = []
    try:
        cached = run_former(occurrences, provider, True)
        uncached = run_former(occurrences, provider, False)

        for name, check in (
            ("bitwise_equivalence", lambda: check_bitwise_equivalence(cached, uncached)),
            ("m6b_invariant", lambda: check_m6b_invariant(cached, uncached)),
            ("determinism", lambda: check_determinism(occurrences, provider)),
            ("cold_read", lambda: check_cold_read(occurrences, provider, root)),
        ):
            try:
                check()
                print(f"[guard] {name}: PASS")
            except CacheFailure as exc:
                failures.append(f"{name}: {exc}")
                print(f"[guard] {name}: FAIL - {exc}")

        print(
            f"  records={len(cached[0])} clusters_traced={len(cached[1])} "
            f"cosine_comparisons={cached[2]['comparisons']} (cached==uncached)"
        )
        print()

        for name, tooth in (
            ("stale_cache_caught", lambda: tooth_stale_cache(occurrences, provider, uncached)),
            ("wrong_centroid_caught", lambda: tooth_wrong_centroid(occurrences, provider, uncached)),
            ("dropped_comparison_caught", tooth_dropped_comparison),
        ):
            ok = tooth()
            print(f"[self-test] {name}: {'PASS (bad input rejected)' if ok else 'FAIL (not caught)'}")
            if not ok:
                failures.append(f"{name}: guard did not catch the planted bug")
    except Exception as exc:  # noqa: BLE001
        failures.append(str(exc))
        print(f"[check] wall3b_centroid_cache: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - centroid cache is a bit-identical memoization, M6b cardiogram untouched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
