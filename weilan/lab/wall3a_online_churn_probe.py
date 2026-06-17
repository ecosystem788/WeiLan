"""WALL-3a online vector churn probe: three-layer ledger, read-only.

Splits online ingest cost into the layers that decide everything downstream:

  1. occ-independent cluster state : OnlineCluster.centroid() rebuilds —
     engineering REPEAT (centroid only changes on assign, yet is rebuilt every
     ingest). Big head -> WALL-3b-centroid-cache.
  2. occ-dependent per-cluster     : cosine(occ_vec, centroid) per cluster =
     the CLUSTER COUNT = M6b's structure-count cardiogram. Only labelled, never cut.
  3. occ-dependent per-member      : jaccard(occ.ctx, each member_ctx) =
     intra-cluster member-explosion. Symbolic dormant candidate (currently small).
  + provider layer                 : provider.vector(occ) per occurrence, linear.

Hard rule: WALL-3 may cache occ-independent state and may later bound per-member
work, but must NOT reduce/approximate per-cluster cosine comparisons (= the
number of clusters M6b observes).

Read-only, no optimization, not in run_all. The cache itself is WALL-3b.

Run:
    python -u -m weilan.lab.wall3a_online_churn_probe
    python -u -m weilan.lab.wall3a_online_churn_probe --frames 500
"""

import json
import shutil
import sys
import tempfile
import time
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, List, Sequence

import weilan.memory.online_type as online_mod
import weilan.memory.storage_backend as sb
from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.online_type import OnlineTypeFormer
from weilan.runtime.scheduler import FrameStreamScheduler, PERSIST_INTERVAL

DEFAULT_FRAMES = 2000
SMOKE_FRAMES = 300
OUTPUT_PATH = Path("memory_store") / "wall3a_online_churn.json"


class ChurnFailure(Exception):
    """Raised when a churn-ledger invariant or tooth fails."""


class ChurnMeter:
    def __init__(self) -> None:
        self.seconds: Dict[str, float] = {
            "centroid_rebuild": 0.0,  # layer 1 (occ-independent)
            "cosine": 0.0,            # layer 2 (occ-dep per-cluster)
            "jaccard": 0.0,           # layer 3 (occ-dep per-member)
        }
        self.counts: Dict[str, int] = {
            "centroid_requests": 0,            # OnlineCluster.centroid() calls
            "cosine_comparisons": 0,           # per (occ, cluster)
            "jaccard_member_comparisons": 0,   # per (occ, cluster, member)
            "new_cluster_creations": 0,        # OnlineCluster.__init__
            "assign_one_calls": 0,             # = vector_sum/count changes = invalidations
        }
        self.cluster_count_seen: List[int] = []  # bucket size at each _assign_one

    def fingerprint(self) -> dict:
        return {
            "counts": dict(sorted(self.counts.items())),
            "cluster_count_seen": list(self.cluster_count_seen),
        }


@contextmanager
def instrument_churn(meter: ChurnMeter):
    """Read-only: every wrapper calls the original and returns it unchanged."""

    orig_centroid = online_mod.OnlineCluster.centroid
    orig_cos = online_mod.centroid_similarities
    orig_blended = OnlineTypeFormer._blended
    orig_init = online_mod.OnlineCluster.__init__
    orig_assign = OnlineTypeFormer._assign_one

    def timed_centroid(self):
        meter.counts["centroid_requests"] += 1
        started = time.perf_counter()
        try:
            return orig_centroid(self)
        finally:
            meter.seconds["centroid_rebuild"] += time.perf_counter() - started

    def timed_cos(vec, centroids, use_numpy):
        meter.counts["cosine_comparisons"] += len(centroids)
        started = time.perf_counter()
        try:
            return orig_cos(vec, centroids, use_numpy)
        finally:
            meter.seconds["cosine"] += time.perf_counter() - started

    def timed_blended(self, occ, cluster, emb_sim):
        meter.counts["jaccard_member_comparisons"] += len(cluster.member_contexts)
        started = time.perf_counter()
        try:
            return orig_blended(self, occ, cluster, emb_sim)
        finally:
            meter.seconds["jaccard"] += time.perf_counter() - started

    def counted_init(self, *args, **kwargs):
        meter.counts["new_cluster_creations"] += 1
        return orig_init(self, *args, **kwargs)

    def counted_assign(self, occ):
        meter.counts["assign_one_calls"] += 1
        meter.cluster_count_seen.append(len(self.clusters.get(occ.surface, [])))
        return orig_assign(self, occ)

    online_mod.OnlineCluster.centroid = timed_centroid
    online_mod.centroid_similarities = timed_cos
    OnlineTypeFormer._blended = timed_blended
    online_mod.OnlineCluster.__init__ = counted_init
    OnlineTypeFormer._assign_one = counted_assign
    try:
        yield
    finally:
        online_mod.OnlineCluster.centroid = orig_centroid
        online_mod.centroid_similarities = orig_cos
        OnlineTypeFormer._blended = orig_blended
        online_mod.OnlineCluster.__init__ = orig_init
        OnlineTypeFormer._assign_one = orig_assign


def run_stream(directory: Path, provider, texts: Sequence[str], meter=None, label=""):
    backend = sb.SqliteBackend(delta_enabled=True)
    sb.set_backend(backend)
    try:
        context = instrument_churn(meter) if meter is not None else _null()
        with context:
            scheduler = FrameStreamScheduler(
                directory,
                provider=provider,
                active_window_frames=PERSIST_INTERVAL,
                recurrence_externalized=True,
            )
            total = len(texts)
            for i, text in enumerate(texts, 1):
                scheduler.step(text)
                if label and i % 500 == 0:
                    print(f"  [{label}] {i}/{total} frames", flush=True)
            scheduler.finalize()
            records = tuple(
                (r.type_id, r.surface, r.member_count, r.member_refs) for r in scheduler.type_records
            )
        return records
    finally:
        sb.set_backend("json")


@contextmanager
def _null():
    yield


def derive(meter: ChurnMeter) -> dict:
    c = meter.counts
    invalidations = c["assign_one_calls"]
    existing_updates = c["assign_one_calls"] - c["new_cluster_creations"]
    requests = c["centroid_requests"]
    hit_ratio = round(1.0 - invalidations / requests, 6) if requests else 0.0
    seen = meter.cluster_count_seen
    return {
        "existing_cluster_updates": existing_updates,
        "new_cluster_creations": c["new_cluster_creations"],
        "centroid_invalidations": invalidations,
        "provider_vector_calls": c["assign_one_calls"],  # one per _assign_one (online side)
        "ideal_cache_hit_ratio": hit_ratio,
        "requests_over_invalidations": (
            round(requests / invalidations, 6) if invalidations else 0.0
        ),
        "cluster_count_mean": round(sum(seen) / len(seen), 4) if seen else 0.0,
        "cluster_count_max": max(seen) if seen else 0,
    }


def verdict(meter: ChurnMeter, derived: dict) -> dict:
    s = meter.seconds
    layers = {
        "occ_independent_centroid_rebuild": s["centroid_rebuild"],
        "occ_dep_per_cluster_cosine": s["cosine"],
        "occ_dep_per_member_jaccard": s["jaccard"],
    }
    head = max(layers, key=layers.get)
    routing = {
        "occ_independent_centroid_rebuild": "open WALL-3b-centroid-cache",
        "occ_dep_per_cluster_cosine": "register M6b cluster-count signal (do not cut)",
        "occ_dep_per_member_jaccard": "register symbolic bounded-signature candidate (probe shows currently small)",
    }
    return {
        "layer_seconds": {k: round(v, 4) for k, v in layers.items()},
        "biggest_layer": head,
        "routing": routing[head],
        "cache_value_hint": (
            f"centroid rebuilds repeat {derived['requests_over_invalidations']}x per "
            f"invalidation; ideal cache hit ratio {derived['ideal_cache_hit_ratio']}"
        ),
    }


# --------------------------------------------------------------------------- #
def check_centroid_requests_cover_cosine(meter: ChurnMeter) -> None:
    # Every ingest cosine is preceded by a centroid() rebuild of the same bucket,
    # so requests >= cosine comparisons (records()/recluster add a few more).
    if meter.counts["centroid_requests"] < meter.counts["cosine_comparisons"]:
        raise ChurnFailure(
            "centroid_requests below cosine_comparisons: "
            f"{meter.counts['centroid_requests']} < {meter.counts['cosine_comparisons']}"
        )


def check_nonvacuous(meter: ChurnMeter) -> None:
    if meter.counts["assign_one_calls"] <= 0 or meter.counts["cosine_comparisons"] <= 0:
        raise ChurnFailure("no online assignment measured — probe vacuous")


def check_invalidation_partition(derived: dict) -> None:
    # mutual exclusion: existing_updates + new_creations == invalidations.
    # This sum branch is tautological on real data (existing is derived as
    # assign_one_calls - new_creations) — it documents the mutual-exclusion
    # ledger and is exercised by selftest_partition_tamper.
    if derived["existing_cluster_updates"] + derived["new_cluster_creations"] != derived["centroid_invalidations"]:
        raise ChurnFailure("invalidation partition does not sum (double counting)")
    # cross-counter tooth (not tautological): new_cluster_creations is counted
    # independently via the OnlineCluster.__init__ patch, assign_one_calls via the
    # _assign_one patch. new must not exceed assign — i.e. existing >= 0. A cold
    # resume that rebuilds clusters through __init__ outside _assign_one would
    # inflate new_creations and drive existing negative; this branch catches it.
    if derived["existing_cluster_updates"] < 0:
        raise ChurnFailure(
            "existing_cluster_updates negative: new_cluster_creations "
            f"({derived['new_cluster_creations']}) exceeds assign_one_calls "
            f"({derived['centroid_invalidations']}) — __init__ fired outside _assign_one"
        )


def selftest_centroid_tamper(meter: ChurnMeter) -> None:
    bad = ChurnMeter()
    bad.counts.update(meter.counts)
    bad.counts["centroid_requests"] = meter.counts["cosine_comparisons"] - 1
    try:
        check_centroid_requests_cover_cosine(bad)
    except ChurnFailure:
        return
    raise ChurnFailure("centroid request under-count was accepted")


def selftest_partition_tamper(derived: dict) -> None:
    bad = dict(derived)
    bad["new_cluster_creations"] = bad["new_cluster_creations"] + 1  # break the sum
    try:
        check_invalidation_partition(bad)
    except ChurnFailure:
        return
    raise ChurnFailure("broken invalidation partition was accepted")


def selftest_negative_existing_tamper(derived: dict) -> None:
    # keep the partition sum consistent but drive existing negative (new >
    # assign_one_calls) — only the cross-counter guard catches this, not the sum.
    bad = dict(derived)
    bad["existing_cluster_updates"] = -1
    bad["new_cluster_creations"] = derived["centroid_invalidations"] + 1
    try:
        check_invalidation_partition(bad)
    except ChurnFailure:
        return
    raise ChurnFailure("negative existing_cluster_updates (new > assign) was accepted")


def parse_frames(argv: Sequence[str]) -> int:
    args = list(argv)
    if "--frames" in args:
        return int(args[args.index("--frames") + 1])
    if "--smoke" in args:
        return SMOKE_FRAMES
    return DEFAULT_FRAMES


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    frames = parse_frames(argv)

    print("== WALL-3a: online vector churn ledger (read-only) ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    print(f"provider={provider.provider_kind} frames={frames}")

    root = Path(tempfile.mkdtemp(prefix="wall3a_"))
    failures: List[str] = []
    try:
        texts = tuple(leipzig_stream(frames))
        seconds_only = "--seconds-only" in argv
        meter = ChurnMeter()
        records = run_stream(root / "churn", provider, texts, meter, label="ingest")

        if seconds_only:
            # Scale-numbers mode: the equivalence passes (zero_displacement,
            # determinism) are scale-invariant — the instrument is read-only
            # wrappers — and are validated at smoke. At full scale run a single
            # instrumented pass for the seconds ledger, avoiding the 3x-pass
            # wall-clock the laptop cannot sustain (cross-pass RAM spike / AV
            # contention killed the full run mid-pass-3 twice).
            print("[check] zero_displacement: SKIP (validated at smoke; read-only wrappers scale-invariant)")
            print("[check] determinism: SKIP (validated at smoke)")
        else:
            # zero displacement: an un-instrumented run must produce identical clusters
            baseline = run_stream(root / "base", provider, texts, meter=None, label="baseline")
            if records != baseline:
                failures.append("zero_displacement: instrumented run changed clustering")
            print(f"[check] zero_displacement: {'PASS' if records == baseline else 'FAIL'}")

            # determinism: same stream, same counts
            meter2 = ChurnMeter()
            run_stream(root / "det", provider, texts, meter2, label="det")
            deterministic = meter.fingerprint() == meter2.fingerprint()
            if not deterministic:
                failures.append("determinism: same stream produced different churn counts")
            print(f"[check] determinism: {'PASS' if deterministic else 'FAIL'}")

        derived = derive(meter)
        for name, check in (
            ("nonvacuous", lambda: check_nonvacuous(meter)),
            ("centroid_requests_cover_cosine", lambda: check_centroid_requests_cover_cosine(meter)),
            ("invalidation_partition", lambda: check_invalidation_partition(derived)),
        ):
            try:
                check()
                print(f"[check] {name}: PASS")
            except ChurnFailure as exc:
                failures.append(f"{name}: {exc}")
                print(f"[check] {name}: FAIL - {exc}")

        print()
        for name, st in (
            ("centroid_tamper", lambda: selftest_centroid_tamper(meter)),
            ("partition_tamper", lambda: selftest_partition_tamper(derived)),
            ("negative_existing_tamper", lambda: selftest_negative_existing_tamper(derived)),
        ):
            try:
                st()
                print(f"[self-test] {name}: PASS (bad input rejected)")
            except ChurnFailure as exc:
                failures.append(f"self-test {name}: {exc}")
                print(f"[self-test] {name}: FAIL - {exc}")

        verd = verdict(meter, derived)
        report = {
            "version": 1,
            "frames": frames,
            "mode": "seconds_only" if seconds_only else "full",
            "provider": provider.provider_kind,
            "counts": dict(sorted(meter.counts.items())),
            "derived": derived,
            "seconds": {k: round(v, 4) for k, v in meter.seconds.items()},
            "verdict": verd,
        }
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8"
        )

        print()
        print("-- three-layer seconds --")
        for name, sec in verd["layer_seconds"].items():
            print(f"  {name:<36} {sec:9.4f}s")
        print(
            f"-- occ-independent cache --\n"
            f"  centroid_requests={meter.counts['centroid_requests']} "
            f"invalidations={derived['centroid_invalidations']} "
            f"ideal_hit_ratio={derived['ideal_cache_hit_ratio']} "
            f"(repeat {derived['requests_over_invalidations']}x)"
        )
        print(
            f"-- occ-dep --\n"
            f"  cosine_comparisons={meter.counts['cosine_comparisons']} (per-cluster, M6b) "
            f"jaccard_member_comparisons={meter.counts['jaccard_member_comparisons']} (per-member) "
            f"cluster_count_mean={derived['cluster_count_mean']}"
        )
        print(f"-- routing --\n  biggest={verd['biggest_layer']} -> {verd['routing']}")
        print(f"wrote {OUTPUT_PATH}")
    except Exception as exc:  # noqa: BLE001
        failures.append(str(exc))
        print(f"[check] wall3a_online_churn: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - online churn split into three layers + provider")
    return 0


if __name__ == "__main__":
    sys.exit(main())
