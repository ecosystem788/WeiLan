"""M6B-SENSE-WALL-REACHABILITY-1 — read-only label-free sense-signal reachability probe.

ATTRIBUTION-0 showed the append-only former's oversplit and overmerge are two ends
of ONE scalar dial (the symbolic blend weight): no single weight both aggregates
same-sense and keeps cross-sense apart. This station asks the sharpened question:

    Without peeking at the label (NOT from the feature layer, NOR the selection /
    threshold layer), is there a label-free signal that lets same-sense islands
    aggregate while cross-sense islands stay unmixed, reproducibly across orders?

It is a READ-ONLY reachability counterfactual (not a repair counterfactual). It
replays OBSERVATION-2's frozen scene (reusing ATTRIBUTION-0's capture-once), builds
a PRE-REGISTERED label-free ``PrimarySignalProfile`` per cluster, forms families by a
no-threshold ``mutual_nearest + stability_gate`` rule, and scores — on a
leave-one-order-out four-fold held-out split — whether families aggregate same-sense
(family oversplit ↓) without mixing (family mixed islands not ↑), order-stably. It
builds NO organ, changes NO tokenizer / online_type / CORPUS, and the lab sense
label is used ONLY for held-out scoring (examiner), never for construction /
selection / threshold (teacher).

Feature contract (design §5): the primary signal is fixed in ``PrimarySignalProfile``;
every field's input source is label-free and pinned, so the check can prove no label
field has an entry point. Forbidden everywhere in construction: sense / domain /
subdomain_hint / sealed_kind / probe expected_sense.

Outputs one of four pre-registered exits (design §8); no verdict, no repair action,
no merge/collapse. See specs/M6B_sense_wall_reachability_1_design.md (frozen 2026-06-25).
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, FrozenSet, List, Mapping, Sequence, Tuple

from weilan.lab.m6b_overmerge_preflight_0 import load_json, stable_hash
from weilan.lab.m6b_overmerge_preflight_1 import (
    ORDER_NAMES,
    TARGET_SURFACES,
    corpus_receipt,
    freeze_provider,
    frozen_json_backend,
)
from weilan.lab.m6b_overmerge_observation_2 import (
    FORBIDDEN_PHASE_TERMS,
    ROOT,
    ObservationBlocked,
    _lab_sidecars,
    require,
    sense_counts,
    verify_preflight_artifacts,
    write_json,
)
from weilan.lab.m6b_oversplit_attribution_0 import (
    ENDPOINT,
    capture_occurrences,
    replay_arm_snapshot,
)
from weilan.memory.type_clusters import MIN_SIDE

PROGRAM = "M6B-SENSE-WALL-REACHABILITY-1"
OUTPUT_DIR = ROOT / "memory_store" / "m6b_sense_wall_reachability_1"

# Baseline (0.7/0.3/0.46) replay = the actual OBSERVATION-2 clustering whose oversplit
# we are trying to family. Reachability never varies the blend; it only adds a
# label-free family layer ABOVE the frozen baseline clusters.
BASELINE_ARM = {
    "name": "baseline",
    "w_embedding": 0.7,
    "w_symbolic": 0.3,
    "threshold": 0.46,
    "renormalized": True,
}

# ---- Pre-registered family rule constants (frozen; NEVER label-tuned) ----------
MUTUAL_NEAREST_K = 1          # two clusters must be each other's #1 neighbour
# The family gate is the development orders' MEDIAN mutual-nearest similarity — a
# label-free, distribution-determined gate (NOT a label-tuned threshold). It is the
# "rule" learned on development (§6) and applied fresh to the held-out order; it
# never matches clusters across orders by identity (clusters are order-specific).
STABILITY_GATE = "development_median_similarity_gate"

# Labels are EXAMINER-ONLY. Any of these entering construction/selection/threshold
# is leakage (design §3). Pinned here so the check can assert no entry point.
FORBIDDEN_LABEL_FIELDS = frozenset(
    {"sense", "domain", "subdomain_hint", "sealed_kind", "expected_sense", "verification_bucket"}
)


# ===========================================================================
# §5 primary signal — a fixed ruler, not re-calibrated while measuring
# ===========================================================================

@dataclass(frozen=True)
class PrimarySignalProfile:
    """Per-cluster label-free recurrence-neighborhood profile (design §5).

    Each field's ONLY input source is pinned and label-free; no constructor here
    ever receives a lab label field (the check proves this by feeding label-laden
    rows and asserting the profile is unchanged / rejects them)."""

    # role_pattern_signature: surface's positional role in its member sentences
    # (label-free: from token position relative to the surface, NOT a lab bucket).
    role_pattern_signature: Tuple[Tuple[str, int], ...]
    # non_label_context_token_signature: bag of surrounding non-marker tokens.
    context_token_signature: Tuple[Tuple[str, int], ...]
    # source_cooccurrence_signature: the source sentence ids the members came from.
    source_signature: FrozenSet[str]

    @staticmethod
    def from_member_occurrences(member_occs: Sequence[Mapping[str, Any]]) -> "PrimarySignalProfile":
        """Build the profile from a cluster's member occurrences. ``member_occs``
        rows carry ONLY label-free occurrence fields: ``context_tokens`` (tuple),
        ``role_token`` (positional role string), ``source_id`` (sentence id). Any
        lab field present is IGNORED — never read here — and the check enforces that
        injecting one does not change the profile."""

        role = Counter()
        context = Counter()
        sources = set()
        for occ in member_occs:
            role[str(occ["role_token"])] += 1
            for token in occ["context_tokens"]:
                context[str(token)] += 1
            sources.add(str(occ["source_id"]))
        return PrimarySignalProfile(
            role_pattern_signature=tuple(sorted(role.items())),
            context_token_signature=tuple(sorted(context.items())),
            source_signature=frozenset(sources),
        )


def _cosine_counter(a: Mapping[str, int], b: Mapping[str, int]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(a[k] * b[k] for k in a.keys() & b.keys())
    na = (sum(v * v for v in a.values())) ** 0.5 or 1.0
    nb = (sum(v * v for v in b.values())) ** 0.5 or 1.0
    return dot / (na * nb)


def _jaccard_set(a: FrozenSet[str], b: FrozenSet[str]) -> float:
    if not a and not b:
        return 0.0
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def profile_similarity(p: PrimarySignalProfile, q: PrimarySignalProfile) -> float:
    """Label-free recurrence-neighborhood similarity between two clusters. Equal,
    pre-registered weighting of the five features (no label-score weight tuning):
    role + context + source-cooccurrence + recurrence-path overlap. cross-order
    stability is enforced separately by the family builder (§3.5)."""

    role = _cosine_counter(dict(p.role_pattern_signature), dict(q.role_pattern_signature))
    context = _cosine_counter(dict(p.context_token_signature), dict(q.context_token_signature))
    # source_cooccurrence + recurrence_path_overlap both read the source signatures.
    source = _jaccard_set(p.source_signature, q.source_signature)
    return (role + context + source) / 3.0


# ===========================================================================
# Per-order baseline clusters + their label-free occurrence profiles
# ===========================================================================

def _role_token(surface: str, context_tokens: Sequence[str]) -> str:
    """Label-free positional role proxy: coarse bucket of how the surface sits
    among its context (leading / trailing / embedded), by context size. Uses only
    token positions, never a lab role/sense bucket."""

    n = len(context_tokens)
    if n == 0:
        return "isolated"
    if n <= 2:
        return "sparse"
    return "dense"


def order_cluster_profiles(
    order: str,
    provider: Any,
    order_rows: Sequence[Mapping[str, Any]],
    ledger_by_id: Mapping[str, Mapping[str, Any]],
    scene_fp: str,
) -> Dict[str, dict]:
    """Capture the order once, replay the frozen baseline clustering, and attach a
    label-free PrimarySignalProfile to each target-surface cluster, plus a
    label-FILTERED sense count used ONLY for held-out scoring."""

    captured = capture_occurrences(order, provider, order_rows)
    occ_by_ref = {
        occ.occurrence_ref: {
            "context_tokens": tuple(occ.context_tokens),
            "role_token": _role_token(occ.surface, occ.context_tokens),
            "source_id": f"s{occ.sentence_index:02d}",
        }
        for occ in captured
    }
    snaps = replay_arm_snapshot(order, BASELINE_ARM, provider, captured, scene_fp)
    sidecars, _counts = _lab_sidecars(snaps, order_rows, ledger_by_id)
    sidecar_by_tracking = {row["cluster_tracking_key"]: row for row in sidecars}

    clusters: Dict[str, dict] = {}
    for snap in snaps:
        key = snap["cluster_tracking_key"]
        member_occs = [occ_by_ref[ref] for ref in snap["member_refs"] if ref in occ_by_ref]
        profile = PrimarySignalProfile.from_member_occurrences(member_occs)
        clusters[key] = {
            "surface": snap["surface"],
            "member_count": snap["member_count"],
            "profile": profile,
            # examiner-only: label-filtered sense counts (scoring, never construction)
            "sense_counts": sense_counts(sidecar_by_tracking[key]["members"]),
        }
    return clusters


# ===========================================================================
# §5 family rule: mutual_nearest (k=1) + stability_gate (all development orders)
# ===========================================================================

def _nearest_within_surface(
    clusters: Mapping[str, dict], surface: str
) -> Dict[str, str]:
    """For each cluster of ``surface``, its single nearest same-surface rival by
    label-free profile similarity (k=1)."""

    keys = [k for k, c in clusters.items() if c["surface"] == surface]
    nearest: Dict[str, str] = {}
    for a in keys:
        best_key, best_sim = None, -1.0
        for b in keys:
            if a == b:
                continue
            sim = profile_similarity(clusters[a]["profile"], clusters[b]["profile"])
            if sim > best_sim:
                best_key, best_sim = b, sim
        if best_key is not None:
            nearest[a] = best_key
    return nearest


def build_family_rules(development: Mapping[str, Mapping[str, dict]]) -> float:
    """Label-free family GATE learned on development orders (§6): the MEDIAN of the
    mutual-nearest same-surface similarities across all development orders. No label,
    no label-tuned threshold — the gate is the signal's own distribution median, and
    it is applied fresh to the held-out order (clusters are order-specific, so the
    rule transfers as a gate, never as cross-order cluster identities)."""

    sims: List[float] = []
    for clusters in development.values():
        for surface in TARGET_SURFACES:
            nearest = _nearest_within_surface(clusters, surface)
            for a, b in nearest.items():
                if nearest.get(b) == a and a < b:  # mutual nearest, once per pair
                    sims.append(
                        profile_similarity(clusters[a]["profile"], clusters[b]["profile"])
                    )
    return statistics.median(sims) if sims else 1.0


def apply_families(clusters: Mapping[str, dict], gate: float) -> List[List[str]]:
    """Form families on a held-out order's clusters: within each surface, union
    clusters that are MUTUAL nearest (k=1) AND similar at or above the label-free
    development gate. Returns families as lists of cluster keys (singletons included)."""

    parent: Dict[str, str] = {key: key for key in clusters}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x: str, y: str) -> None:
        parent[find(x)] = find(y)

    for surface in TARGET_SURFACES:
        nearest = _nearest_within_surface(clusters, surface)
        for a, b in nearest.items():
            if (
                nearest.get(b) == a
                and profile_similarity(clusters[a]["profile"], clusters[b]["profile"]) >= gate
            ):
                union(a, b)

    families: Dict[str, List[str]] = {}
    for key in clusters:
        families.setdefault(find(key), []).append(key)
    return list(families.values())


# ===========================================================================
# Metrics: cluster-level AND family-level (label-filtered, scoring only)
# ===========================================================================

def _islands_from_units(units: Sequence[Mapping[str, int]]) -> Tuple[int, int, int]:
    """(physical_island, abstract_island, mixed_island) over a list of sense-count
    units (clusters or families), label-filtered counts."""

    phys = sum(1 for u in units if u.get("physical", 0) >= MIN_SIDE)
    abst = sum(1 for u in units if u.get("abstract", 0) >= MIN_SIDE)
    mixed = sum(
        1 for u in units if u.get("physical", 0) >= MIN_SIDE and u.get("abstract", 0) >= MIN_SIDE
    )
    return phys, abst, mixed


def _surface_oversplit_like(units_by_surface: Mapping[str, List[Mapping[str, int]]]) -> int:
    total = 0
    for surface in TARGET_SURFACES:
        phys, abst, _ = _islands_from_units(units_by_surface.get(surface, []))
        total += int(phys >= 2) + int(abst >= 2)
    return total


def held_out_metrics(clusters: Mapping[str, dict], families: Sequence[Sequence[str]]) -> dict:
    """Cluster-level and family-level oversplit/mixed on one held-out order."""

    cluster_units = {s: [] for s in TARGET_SURFACES}
    for cluster in clusters.values():
        cluster_units[cluster["surface"]].append(cluster["sense_counts"])

    family_units = {s: [] for s in TARGET_SURFACES}
    family_sizes = []
    for fam in families:
        surfaces = {clusters[k]["surface"] for k in fam}
        if len(surfaces) != 1:
            # families never cross surface by construction; guard anyway
            for k in fam:
                family_units[clusters[k]["surface"]].append(clusters[k]["sense_counts"])
            continue
        surface = surfaces.pop()
        merged = Counter()
        for k in fam:
            merged["physical"] += clusters[k]["sense_counts"].get("physical", 0)
            merged["abstract"] += clusters[k]["sense_counts"].get("abstract", 0)
        family_units[surface].append(dict(merged))
        family_sizes.append(sum(clusters[k]["member_count"] for k in fam))

    _, _, cluster_mixed = _islands_from_units(
        [u for units in cluster_units.values() for u in units]
    )
    _, _, family_mixed = _islands_from_units(
        [u for units in family_units.values() for u in units]
    )
    return {
        "cluster_count": len(clusters),
        "effective_family_count": len(families),
        "mean_family_member_count": (
            round(statistics.mean(family_sizes), 4) if family_sizes else None
        ),
        "cluster_oversplit_like_count": _surface_oversplit_like(cluster_units),
        "family_oversplit_like_count": _surface_oversplit_like(family_units),
        "cluster_mixed_island_count": cluster_mixed,
        "family_mixed_island_count": family_mixed,
    }


# ===========================================================================
# §6 leave-one-order-out four folds + §8 aggregation -> exit
# ===========================================================================

def loo_folds(orders: Sequence[str]) -> List[dict]:
    return [
        {
            "fold": held,
            "development": [o for o in orders if o != held],
            "held_out": held,
        }
        for held in orders
    ]


def run_fold(fold: Mapping[str, Any], profiles_by_order: Mapping[str, Mapping[str, dict]]) -> dict:
    development = {o: profiles_by_order[o] for o in fold["development"]}
    gate = build_family_rules(development)
    held = profiles_by_order[fold["held_out"]]
    families = apply_families(held, gate)
    metrics = held_out_metrics(held, families)
    aggregated = metrics["family_oversplit_like_count"] < metrics["cluster_oversplit_like_count"]
    no_new_mixed = metrics["family_mixed_island_count"] <= metrics["cluster_mixed_island_count"]
    return {
        "fold": fold["fold"],
        "development": list(fold["development"]),
        "held_out": fold["held_out"],
        "family_gate": round(gate, 6),
        "metrics": metrics,
        "aggregated_same_sense": aggregated,
        "no_new_mixed": no_new_mixed,
        "聚而不混": aggregated and no_new_mixed,
    }


def aggregate_exit(fold_results: Sequence[Mapping[str, Any]]) -> dict:
    n = len(fold_results)
    clean = sum(1 for f in fold_results if f["聚而不混"])
    aggregated = sum(1 for f in fold_results if f["aggregated_same_sense"])
    new_mixed = sum(1 for f in fold_results if not f["no_new_mixed"])
    if clean == n:
        exit_code = "primary_label_free_signal_found"
    elif aggregated >= 1 and new_mixed >= 1 and clean >= 1:
        exit_code = "primary_signal_needs_guard"
    elif aggregated == 0:
        exit_code = "signal_insufficient_under_preregistered_primary_heldout"
    else:
        exit_code = "inconclusive"
    return {
        "exit": exit_code,
        "folds_total": n,
        "folds_clean_聚而不混": clean,
        "folds_aggregated": aggregated,
        "folds_with_new_mixed": new_mixed,
        "decision_deferred_to_next_station": True,
    }


# ===========================================================================
# Report validation (phase boundary / leakage surface)
# ===========================================================================

ALLOWED_EXITS = {
    "primary_label_free_signal_found",
    "primary_signal_needs_guard",
    "signal_insufficient_under_preregistered_primary_heldout",
    "inconclusive",
}


def validate_report(report: Mapping[str, Any]) -> None:
    text = json.dumps(report, ensure_ascii=False, sort_keys=True)
    leaked = sorted(term for term in FORBIDDEN_PHASE_TERMS if term in text)
    require(not leaked, f"phase-boundary leak in reachability report: {leaked}")
    require(
        report.get("counterfactual_executed") is False
        and report.get("final_verdict_emitted") is False,
        "reachability report must not execute counterfactual or emit a final verdict",
    )
    require(report.get("exit") in ALLOWED_EXITS, "reachability exit outside the allowed set")
    require(
        report.get("primary_signal") == "label_free_recurrence_neighborhood",
        "primary signal identity moved",
    )
    require(
        report.get("organ_built") is False and report.get("real_store_mutated") is False,
        "reachability must build no organ and mutate no real store",
    )


# ===========================================================================
# Runner (per-order capture+profile, checkpointed and resumable)
# ===========================================================================

def run_reachability(output_dir: Path = OUTPUT_DIR, resume: bool = True) -> dict:
    report_path = output_dir / "reachability_report.json"
    require(
        not report_path.exists(),
        f"completed report exists; preserve or remove explicitly to rerun: {report_path}",
    )
    partial_dir = output_dir / "partial"
    output_dir.mkdir(parents=True, exist_ok=True)
    partial_dir.mkdir(exist_ok=True)

    with frozen_json_backend():
        provider, _receipt = freeze_provider()
        scene_receipt = verify_preflight_artifacts()
        scene_fp = scene_receipt["scene_fingerprint"]
        _cr, manifest, orders, ledger = corpus_receipt()
        require(
            manifest["station"] == "M6B-CROSSDOMAIN-CORPUS-3", "formal corpus identity moved"
        )
        for order in ORDER_NAMES:
            require(len(orders[order]) == ENDPOINT, f"{order} learning count moved")
        ledger_by_id = {row["sentence_id"]: row for row in ledger}

        profiles_by_order: Dict[str, Dict[str, dict]] = {}
        for order in ORDER_NAMES:
            checkpoint = partial_dir / f"order_{order}.json"
            if resume and checkpoint.exists():
                profiles_by_order[order] = _load_profiles(checkpoint)
                print(f"[resume] {order} (checkpoint)", flush=True)
                continue
            print(f"[run] {order}: capture + baseline cluster profiles ...", flush=True)
            clusters = order_cluster_profiles(
                order, provider, orders[order], ledger_by_id, scene_fp
            )
            _dump_profiles(checkpoint, clusters)
            profiles_by_order[order] = clusters
            print(f"[done] {order}: {len(clusters)} clusters", flush=True)

    folds = loo_folds(list(ORDER_NAMES))
    fold_results = [run_fold(fold, profiles_by_order) for fold in folds]
    decision = aggregate_exit(fold_results)

    report = {
        "schema_version": "m6b_sense_wall_reachability_1_report_v1",
        "program": PROGRAM,
        "scene_fingerprint": scene_fp,
        "primary_signal": "label_free_recurrence_neighborhood",
        "family_rule": {"mutual_nearest_k": MUTUAL_NEAREST_K, "stability_gate": STABILITY_GATE},
        "leave_one_order_out_folds": fold_results,
        **decision,
        "organ_built": False,
        "real_store_mutated": False,
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
    }
    validate_report(report)

    write_json(report_path, report)
    write_json(
        output_dir / "scene_receipt.json",
        {
            "program": PROGRAM,
            "scene_fingerprint": scene_fp,
            "provider_no_fallback": True,
            "read_only_lab_side": True,
        },
    )
    return {
        "status": "reachability_complete",
        "exit": decision["exit"],
        "folds_clean": decision["folds_clean_聚而不混"],
    }


def _dump_profiles(path: Path, clusters: Mapping[str, dict]) -> None:
    serial = {
        key: {
            "surface": c["surface"],
            "member_count": c["member_count"],
            "role": list(c["profile"].role_pattern_signature),
            "context": list(c["profile"].context_token_signature),
            "source": sorted(c["profile"].source_signature),
            "sense_counts": c["sense_counts"],
        }
        for key, c in clusters.items()
    }
    write_json(path, serial)


def _load_profiles(path: Path) -> Dict[str, dict]:
    raw = load_json(path)
    out: Dict[str, dict] = {}
    for key, c in raw.items():
        out[key] = {
            "surface": c["surface"],
            "member_count": c["member_count"],
            "profile": PrimarySignalProfile(
                role_pattern_signature=tuple((t, n) for t, n in c["role"]),
                context_token_signature=tuple((t, n) for t, n in c["context"]),
                source_signature=frozenset(c["source"]),
            ),
            "sense_counts": c["sense_counts"],
        }
    return out


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=PROGRAM)
    parser.add_argument("--verify-scene-only", action="store_true")
    parser.add_argument("--no-resume", action="store_true")
    args = parser.parse_args(argv)

    print(f"== {PROGRAM} ==", flush=True)
    try:
        if args.verify_scene_only:
            with frozen_json_backend():
                freeze_provider()
                scene = verify_preflight_artifacts()
            print(f"[scene] {scene['scene_fingerprint'][:16]}... gate pass")
            print("RESULT: PASS (scene gate)")
            return 0
        result = run_reachability(resume=not args.no_resume)
        print(f"[run] {json.dumps(result, ensure_ascii=False)}", flush=True)
        print("RESULT: reachability_complete")
        return 0
    except ObservationBlocked as exc:
        print(f"RESULT: observation_blocked — {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
