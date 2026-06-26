"""M6B-OVERSPLIT-ATTRIBUTION-0 — read-only minimal-knob attribution probe.

Replays OBSERVATION-2's frozen scene / occurrence stream through the SAME online
type former, varying ONLY ``(W_EMBEDDING, W_SYMBOLIC, threshold)``, to test whether
OBSERVATION-2's oversplit is a calibration artifact or genuine append-only
fragmentation. Strictly read-only lab-side: it does NOT touch the OBSERVATION-2
runner, its frozen scene, or any system organ. The three knobs are injected via a
lab-side ``ReplayFormer`` subclass whose blend weights are INSTANCE attributes —
the organ's module-level ``W_EMBEDDING`` / ``W_SYMBOLIC`` globals are never mutated.

Performance / robustness: the expensive part is the full scheduler pipeline, so
each order's occurrence stream is CAPTURED ONCE (one scheduler pass over a throwaway
temp namespace, deleted after) and then replayed through bare formers under every
arm — occurrence extraction is blend-independent, so this is faithful (the baseline
arm must still reproduce OBSERVATION-2's registered summary, or the fidelity gate
blocks). Each order's full result is checkpointed to ``partial/``; a re-run resumes,
so a killed process loses at most one order, never the whole probe.

Output is an attribution report only — no verdict, no repair action, no
merge/collapse, no candidate action. The fork decision (A/B/C/D) is deferred to the
next station; this station marks at most a ``strongest_attribution_hint`` from the
relative-change ordering, with no fixed percentage threshold.

Three arms (per design §3, §4):

    baseline_replay          = sweep_symbolic_0.3   (W_EMBEDDING 0.7 / W_SYMBOLIC 0.3)
    semantic_only_renorm     = sweep_symbolic_0.0   (W_EMBEDDING 1.0 / W_SYMBOLIC 0.0)
    semantic_only_same_scale = control, OFF the renormalized manifold (0.7 / 0.0):
        proves dropping symbolic WITHOUT renormalizing silently raises the bar to
        ``0.7*cosine >= 0.46`` -> ``cosine >= 0.657``.

Renormalized sweep: symbolic in {0.0, 0.1, 0.2, 0.3}, embedding = 1 - symbolic.

See specs/M6B_oversplit_attribution_0_design.md (design-frozen 2026-06-24).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import statistics
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence, Tuple

from weilan.lab.m6b_overmerge_preflight_0 import load_json
from weilan.lab.m6b_overmerge_preflight_1 import (
    MILESTONES,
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
    cluster_tracking_key,
    require,
    sense_counts,
    snapshot_digest,
    verify_preflight_artifacts,
    write_json,
)
from weilan.language_ingress.embedding_provider import cosine
from weilan.memory.online_type import OnlineTypeFormer
from weilan.memory.type_clusters import AVG_LINK_THRESHOLD, MIN_SIDE, _jaccard
from weilan.runtime.scheduler import FrameStreamScheduler

PROGRAM = "M6B-OVERSPLIT-ATTRIBUTION-0"
OUTPUT_DIR = ROOT / "memory_store" / "m6b_oversplit_attribution_0"
OBS2_DIR = ROOT / "memory_store" / "m6b_overmerge_observation_2"
ENDPOINT = max(MILESTONES)
THRESHOLD = AVG_LINK_THRESHOLD  # 0.46, frozen — never tuned here
SWEEP_SYMBOLIC: Tuple[float, ...] = (0.0, 0.1, 0.2, 0.3)
BASELINE_ARM = "sweep_symbolic_0.3"
RENORM_ARM = "sweep_symbolic_0.0"
CONTROL_ARM = "semantic_only_same_scale"

# OBSERVATION-2's REGISTERED summary form (committed STATE / DECISIONS, NOT the
# gitignored raw artifacts). baseline_replay must reproduce these.
OBS2_REGISTERED = {
    "suspect_overmerge": 0,
    "oversplit_like_count": 16,
    "order_sensitivity_count": 7,
    "order_sensitivity_direction": {"力": "weak", "流": "strong"},
}


class ReplayFormer(OnlineTypeFormer):
    """Online former with INSTANCE-level blend weights (organ globals untouched).

    Only ``_blended`` is overridden — every other clustering decision (centroid
    math, symbolic Jaccard, assign-or-open, append-only) is inherited unchanged,
    so the baseline arm (0.7/0.3) is bit-identical to the stock former."""

    _w_embedding: float = 0.7
    _w_symbolic: float = 0.3

    def _blended(self, occ: Any, cluster: Any, emb_sim: float) -> float:
        sym = (
            sum(_jaccard(occ.context_tokens, ctx) for ctx in cluster.member_contexts)
            / len(cluster.member_contexts)
        )
        return self._w_embedding * max(0.0, emb_sim) + self._w_symbolic * sym


class CaptureFormer(ReplayFormer):
    """Records every occurrence passed to ``ingest`` in arrival order, so the
    blend-independent occurrence stream can be replayed through bare formers under
    other knobs without re-running the (expensive) scheduler per arm."""

    def ingest(self, occ: Any):  # type: ignore[override]
        self._captured.append(occ)
        return super().ingest(occ)


def _new_former(cls, provider: Any, w_embedding: float, w_symbolic: float):
    former = cls(provider, threshold=THRESHOLD)
    former._w_embedding = w_embedding
    former._w_symbolic = w_symbolic
    return former


# ---------------------------------------------------------------------------
# Arm configuration (renormalized sweep + one off-manifold control)
# ---------------------------------------------------------------------------

def arm_configs() -> List[Dict[str, Any]]:
    arms: List[Dict[str, Any]] = []
    for symbolic in SWEEP_SYMBOLIC:
        arms.append(
            {
                "name": f"sweep_symbolic_{symbolic:.1f}",
                "w_embedding": round(1.0 - symbolic, 10),
                "w_symbolic": symbolic,
                "threshold": THRESHOLD,
                "renormalized": True,
            }
        )
    arms.append(
        {
            "name": CONTROL_ARM,
            "w_embedding": 0.7,
            "w_symbolic": 0.0,
            "threshold": THRESHOLD,
            "renormalized": False,
        }
    )
    return arms


def validate_arms(arms: Sequence[Mapping[str, Any]]) -> None:
    names = {arm["name"] for arm in arms}
    require(BASELINE_ARM in names, "baseline_replay arm (symbolic=0.3) missing")
    require(RENORM_ARM in names, "semantic_only_renorm arm (symbolic=0.0) missing")
    require(CONTROL_ARM in names, "control arm semantic_only_same_scale missing")
    for arm in arms:
        if arm["renormalized"]:
            total = arm["w_embedding"] + arm["w_symbolic"]
            require(
                abs(total - 1.0) < 1e-9,
                f"sweep arm not renormalized: {arm['name']} w_e+w_s={total}",
            )
    renorm = next(arm for arm in arms if arm["name"] == RENORM_ARM)
    require(
        renorm["w_embedding"] == 1.0 and renorm["w_symbolic"] == 0.0,
        "semantic_only_renorm must be 1.0/0.0 (renormalized), not the 0.7/0.0 control",
    )
    control = next(arm for arm in arms if arm["name"] == CONTROL_ARM)
    require(
        control["w_embedding"] == 0.7 and control["w_symbolic"] == 0.0,
        "control arm must stay off-manifold at 0.7/0.0",
    )


# ---------------------------------------------------------------------------
# Capture once (real scheduler) + bare replay (former only) — both read-only
# ---------------------------------------------------------------------------

def _arms_digest(arms: Sequence[Mapping[str, Any]]) -> str:
    """Stable hash of arm configuration for checkpoint identity."""
    canonical = json.dumps(
        [{"name": a["name"], "w_embedding": a["w_embedding"],
          "w_symbolic": a["w_symbolic"], "threshold": a["threshold"],
          "renormalized": a["renormalized"]} for a in arms],
        sort_keys=True,
    )
    return hashlib.sha256(canonical.encode()).hexdigest()[:16]


def _order_digest(order_rows: Sequence[Mapping[str, Any]]) -> str:
    """Hash of an order's occurrence stream for checkpoint identity."""
    texts = [row["text"] for row in order_rows]
    return hashlib.sha256("\n".join(texts).encode()).hexdigest()[:16]


def capture_occurrences(
    order: str, provider: Any, order_rows: Sequence[Mapping[str, Any]]
) -> List[Any]:
    """One scheduler pass over a throwaway temp namespace, recording the
    occurrence stream. Knobs here are irrelevant (capture is blend-independent)."""

    namespace = Path(tempfile.mkdtemp(prefix="weilan_attr0cap_"))
    try:
        scheduler = FrameStreamScheduler(namespace, provider=provider)
        require(
            scheduler.cursor == 0
            and not scheduler.records
            and not scheduler.type_records,
            f"{order} did not start empty",
        )
        former = _new_former(CaptureFormer, scheduler.provider(), 0.7, 0.3)
        former._captured = []
        scheduler._online = former
        for input_row in order_rows:
            scheduler.step(input_row["text"])
        require(scheduler.cursor == ENDPOINT, f"{order} endpoint cursor moved")
        return list(former._captured)
    finally:
        shutil.rmtree(namespace, ignore_errors=True)


def _bare_snapshot(former: Any, order: str, scene_fp: str) -> List[dict]:
    """System-side cluster snapshot from a bare former — mirrors OBSERVATION-2's
    _system_snapshot (same tracking key / digest / fields), no scheduler needed."""

    records = {rec.member_refs[0]: rec for rec in former.records()}
    rows: List[dict] = []
    for surface in TARGET_SURFACES:
        clusters = list(former.clusters.get(surface, ()))
        centroids = [tuple(cluster.centroid()) for cluster in clusters]
        for index, cluster in enumerate(clusters):
            origin = cluster.member_refs[0]
            record = records.get(origin)
            rivals = [
                cosine(centroids[index], other)
                for rival_index, other in enumerate(centroids)
                if rival_index != index
            ]
            rows.append(
                {
                    "scene_id": scene_fp,
                    "order": order,
                    "milestone": ENDPOINT,
                    "surface": surface,
                    "cluster_tracking_key": cluster_tracking_key(order, surface, origin),
                    "snapshot_digest": snapshot_digest(
                        order,
                        surface,
                        ENDPOINT,
                        origin,
                        cluster.member_refs,
                        cluster.source_sentences,
                    ),
                    "persisted_type_id": record.type_id if record else None,
                    "origin_member_ref": origin,
                    "member_refs": list(cluster.member_refs),
                    "source_sentences": list(cluster.source_sentences),
                    "member_count": cluster.count,
                    "centroid": list(centroids[index]),
                    "cohesion": record.mean_internal_similarity if record else None,
                    "nearest_rival": max(rivals) if rivals else None,
                    "present_at_prior_milestone": False,
                }
            )
    return rows


def replay_arm_snapshot(
    order: str, arm: Mapping[str, Any], provider: Any, captured: Sequence[Any], scene_fp: str
) -> List[dict]:
    former = _new_former(ReplayFormer, provider, arm["w_embedding"], arm["w_symbolic"])
    for occ in captured:
        former.ingest(occ)
    return _bare_snapshot(former, order, scene_fp)


# ---------------------------------------------------------------------------
# Metrics (label-filtered via sense_counts — NOT the detect_oversplit bug)
# ---------------------------------------------------------------------------

def _dist(values: Sequence[Any]) -> Dict[str, Any]:
    nums = [v for v in values if isinstance(v, (int, float))]
    if not nums:
        return {"n": 0, "min": None, "median": None, "max": None}
    return {
        "n": len(nums),
        "min": round(min(nums), 6),
        "median": round(statistics.median(nums), 6),
        "max": round(max(nums), 6),
    }


def surface_metrics(
    snaps: Sequence[Mapping[str, Any]], sidecars: Sequence[Mapping[str, Any]]
) -> Dict[str, dict]:
    sidecar_by_tracking = {row["cluster_tracking_key"]: row for row in sidecars}
    out: Dict[str, dict] = {}
    for surface in TARGET_SURFACES:
        srows = [row for row in snaps if row["surface"] == surface]
        n = len(srows)
        member_counts = [row["member_count"] for row in srows]
        cluster_sense = {
            row["cluster_tracking_key"]: sense_counts(
                sidecar_by_tracking[row["cluster_tracking_key"]]["members"]
            )
            for row in srows
        }
        phys_islands = sum(1 for c in cluster_sense.values() if c["physical"] >= MIN_SIDE)
        abs_islands = sum(1 for c in cluster_sense.values() if c["abstract"] >= MIN_SIDE)
        mixed = sum(
            1
            for c in cluster_sense.values()
            if c["physical"] >= MIN_SIDE and c["abstract"] >= MIN_SIDE
        )
        oversplit_like = int(phys_islands >= 2) + int(abs_islands >= 2)
        out[surface] = {
            "cluster_count": n,
            "singleton_rate": (
                round(sum(1 for m in member_counts if m == 1) / n, 6) if n else None
            ),
            "mean_member_count": (round(sum(member_counts) / n, 6) if n else None),
            "physical_island_count": phys_islands,
            "abstract_island_count": abs_islands,
            "mixed_island_count": mixed,
            "oversplit_like_count": oversplit_like,
            "nearest_rival_cosine_distribution": _dist(
                [row.get("nearest_rival") for row in srows]
            ),
            "cohesion_distribution": _dist([row.get("cohesion") for row in srows]),
        }
    return out


def _aggregate(per_order: Mapping[str, Mapping[str, dict]]) -> Dict[str, Any]:
    cells = [
        per_order[order][surface]
        for order in ORDER_NAMES
        for surface in TARGET_SURFACES
    ]
    singleton_rates = [c["singleton_rate"] for c in cells if c["singleton_rate"] is not None]
    proxy: Dict[str, dict] = {}
    for surface in TARGET_SURFACES:
        rates = [
            per_order[order][surface]["singleton_rate"]
            for order in ORDER_NAMES
            if per_order[order][surface]["singleton_rate"] is not None
        ]
        vectors = {
            (
                per_order[order][surface]["physical_island_count"],
                per_order[order][surface]["abstract_island_count"],
                per_order[order][surface]["mixed_island_count"],
            )
            for order in ORDER_NAMES
        }
        proxy[surface] = {
            "singleton_rate_range": round(max(rates) - min(rates), 6) if rates else None,
            "island_vector_distinct_across_orders": len(vectors) > 1,
        }
    return {
        "oversplit_like_total": sum(c["oversplit_like_count"] for c in cells),
        "mixed_island_total": sum(c["mixed_island_count"] for c in cells),
        "singleton_rate_mean": (
            round(statistics.mean(singleton_rates), 6) if singleton_rates else None
        ),
        "cluster_count_total": sum(c["cluster_count"] for c in cells),
        "order_sensitivity_proxy": proxy,
    }


def _raw_rows(snaps: Sequence[Mapping[str, Any]]) -> List[dict]:
    return [
        {
            "cluster_tracking_key": row["cluster_tracking_key"],
            "surface": row["surface"],
            "member_count": row["member_count"],
            "cohesion": row.get("cohesion"),
            "nearest_rival": row.get("nearest_rival"),
        }
        for row in snaps
    ]


def run_order(
    order: str,
    provider: Any,
    order_rows: Sequence[Mapping[str, Any]],
    ledger_by_id: Mapping[str, Mapping[str, Any]],
    scene_fp: str,
    arms: Sequence[Mapping[str, Any]],
) -> dict:
    captured = capture_occurrences(order, provider, order_rows)
    metrics: Dict[str, dict] = {}
    raw: Dict[str, Any] = {}
    for arm in arms:
        snaps = replay_arm_snapshot(order, arm, provider, captured, scene_fp)
        sidecars, _counts = _lab_sidecars(snaps, order_rows, ledger_by_id)
        metrics[arm["name"]] = surface_metrics(snaps, sidecars)
        raw[arm["name"]] = _raw_rows(snaps)
    return {"order": order, "metrics": metrics, "raw": raw}


# ---------------------------------------------------------------------------
# Fidelity gate / crossref / attribution hint / report validation
# ---------------------------------------------------------------------------

def fidelity_gate(arm_results: Sequence[Mapping[str, Any]]) -> dict:
    base = next(r for r in arm_results if r["arm"]["name"] == BASELINE_ARM)["aggregate"]
    require(
        base["mixed_island_total"] == OBS2_REGISTERED["suspect_overmerge"],
        f"baseline_replay mixed_island_total {base['mixed_island_total']} != registered "
        f"suspect_overmerge {OBS2_REGISTERED['suspect_overmerge']} (replay infidelity)",
    )
    require(
        base["oversplit_like_total"] == OBS2_REGISTERED["oversplit_like_count"],
        f"baseline_replay oversplit_like_total {base['oversplit_like_total']} != registered "
        f"oversplit_like_count {OBS2_REGISTERED['oversplit_like_count']} (replay infidelity)",
    )
    proxy = base["order_sensitivity_proxy"]
    force_sensitive = proxy["力"]["island_vector_distinct_across_orders"]
    flow_sensitive = proxy["流"]["island_vector_distinct_across_orders"]
    require(
        flow_sensitive or not force_sensitive,
        "baseline order-sensitivity direction mismatch: expected 流 at least as "
        "sensitive as 力 (registered: 力=weak, 流=strong)",
    )
    return {
        "matches_registered": True,
        "baseline_oversplit_like_total": base["oversplit_like_total"],
        "baseline_mixed_island_total": base["mixed_island_total"],
        "order_sensitivity_direction_ok": True,
        "order_sensitivity_proxy": proxy,
    }


def crossref_sealed(obs2_dir: Path = OBS2_DIR) -> dict:
    sealed = obs2_dir / "sealed_suspects.jsonl"
    if not sealed.exists():
        return {
            "evidence_unavailable": True,
            "reason": "gitignored sealed_suspects.jsonl absent on this machine; "
            "summary-level reproduction only (see baseline_fidelity)",
        }
    kinds: Dict[str, int] = {}
    surfaces: Dict[str, int] = {}
    with sealed.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            kinds[row["suspect_kind"]] = kinds.get(row["suspect_kind"], 0) + 1
            surfaces[row["surface"]] = surfaces.get(row["surface"], 0) + 1
    # Mandatory count verification against OBS2_REGISTERED when sealed is local
    oversplit_n = kinds.get("suspect_oversplit", 0)
    order_sens_n = kinds.get("suspect_order_sensitivity", 0)
    require(
        oversplit_n == OBS2_REGISTERED["oversplit_like_count"],
        f"sealed oversplit count {oversplit_n} != registered "
        f"{OBS2_REGISTERED['oversplit_like_count']}",
    )
    require(
        order_sens_n == OBS2_REGISTERED["order_sensitivity_count"],
        f"sealed order-sensitivity count {order_sens_n} != registered "
        f"{OBS2_REGISTERED['order_sensitivity_count']}",
    )
    return {
        "evidence_unavailable": False,
        "sealed_kind_counts": kinds,
        "sealed_surface_counts": surfaces,
    }


def attribution_hint(arm_results: Sequence[Mapping[str, Any]]) -> dict:
    base = next(r for r in arm_results if r["arm"]["name"] == BASELINE_ARM)["aggregate"]
    renorm = next(r for r in arm_results if r["arm"]["name"] == RENORM_ARM)["aggregate"]
    same = next(r for r in arm_results if r["arm"]["name"] == CONTROL_ARM)["aggregate"]

    # Relative-change ORDERING only — no fixed percentage threshold (design §7).
    collapsed = renorm["singleton_rate_mean"] < base["singleton_rate_mean"]
    mixed_rose = renorm["mixed_island_total"] > base["mixed_island_total"]
    if not collapsed:
        hint = "append_only_real_fragmentation"      # situation 3 -> C/D
    elif mixed_rose:
        hint = "symbolic_is_sense_wall"               # situation 2 -> C
    else:
        hint = "calibration_artifact"                 # situation 1 -> A/B
    return {
        "strongest_attribution_hint": hint,
        "no_fixed_threshold": True,
        "decision_deferred_to_next_station": True,
        "ordering": {
            "baseline_singleton_rate_mean": base["singleton_rate_mean"],
            "renorm_singleton_rate_mean": renorm["singleton_rate_mean"],
            "control_same_scale_singleton_rate_mean": same["singleton_rate_mean"],
            "baseline_mixed_island_total": base["mixed_island_total"],
            "renorm_mixed_island_total": renorm["mixed_island_total"],
            "control_same_scale_mixed_island_total": same["mixed_island_total"],
            "baseline_cluster_count_total": base["cluster_count_total"],
            "renorm_cluster_count_total": renorm["cluster_count_total"],
        },
    }


def validate_report(report: Mapping[str, Any]) -> None:
    text = json.dumps(report, ensure_ascii=False, sort_keys=True)
    leaked = sorted(term for term in FORBIDDEN_PHASE_TERMS if term in text)
    require(not leaked, f"phase-boundary leak in attribution report: {leaked}")
    require(
        report.get("counterfactual_executed") is False
        and report.get("final_verdict_emitted") is False,
        "attribution report must not execute counterfactual or emit a final verdict",
    )
    require(
        report.get("strongest_attribution_hint")
        in {
            "calibration_artifact",
            "symbolic_is_sense_wall",
            "append_only_real_fragmentation",
        },
        "attribution hint outside the allowed neutral set",
    )


# ---------------------------------------------------------------------------
# Runner (per-order capture+replay, checkpointed and resumable)
# ---------------------------------------------------------------------------

def run_attribution(output_dir: Path = OUTPUT_DIR, resume: bool = True) -> dict:
    report_path = output_dir / "attribution_report.json"
    require(
        not report_path.exists(),
        f"completed report exists; preserve or remove explicitly to rerun: {report_path}",
    )
    partial_dir = output_dir / "partial"
    output_dir.mkdir(parents=True, exist_ok=True)
    partial_dir.mkdir(exist_ok=True)
    arms = arm_configs()
    validate_arms(arms)

    with frozen_json_backend():
        provider, _provider_receipt = freeze_provider()
        scene_receipt = verify_preflight_artifacts()
        scene_fp = scene_receipt["scene_fingerprint"]
        _corpus_receipt, manifest, orders, ledger = corpus_receipt()
        require(
            manifest["station"] == "M6B-CROSSDOMAIN-CORPUS-3",
            "formal corpus identity moved",
        )
        for order in ORDER_NAMES:
            require(len(orders[order]) == ENDPOINT, f"{order} learning count moved")
        ledger_by_id = {row["sentence_id"]: row for row in ledger}

        by_order: Dict[str, dict] = {}
        arms_hash = _arms_digest(arms)
        for order in ORDER_NAMES:
            checkpoint = partial_dir / f"order_{order}.json"
            order_hash = _order_digest(orders[order])
            if resume and checkpoint.exists():
                cached = load_json(checkpoint)
                meta = cached.get("checkpoint_meta", {})
                require(
                    meta.get("scene_fingerprint") == scene_fp
                    and meta.get("arms_hash") == arms_hash
                    and meta.get("order_hash") == order_hash,
                    f"{order} checkpoint identity mismatch "
                    f"(scene/arms/order); stale checkpoint, re-run with --no-resume",
                )
                by_order[order] = cached
                print(f"[resume] {order} (checkpoint, identity ok)", flush=True)
                continue
            print(f"[run] {order}: capturing + replaying {len(arms)} arms ...", flush=True)
            result = run_order(order, provider, orders[order], ledger_by_id, scene_fp, arms)
            result["checkpoint_meta"] = {
                "scene_fingerprint": scene_fp,
                "arms_hash": arms_hash,
                "order_hash": order_hash,
            }
            write_json(checkpoint, result)
            by_order[order] = result
            print(f"[done] {order}", flush=True)

    arm_results: List[dict] = []
    raw_all: Dict[str, Any] = {}
    for arm in arms:
        per_order = {order: by_order[order]["metrics"][arm["name"]] for order in ORDER_NAMES}
        arm_results.append(
            {"arm": dict(arm), "per_order": per_order, "aggregate": _aggregate(per_order)}
        )
        raw_all[arm["name"]] = {
            order: by_order[order]["raw"][arm["name"]] for order in ORDER_NAMES
        }

    fidelity = fidelity_gate(arm_results)
    crossref = crossref_sealed()
    hint = attribution_hint(arm_results)
    report = {
        "schema_version": "m6b_oversplit_attribution_0_report_v1",
        "program": PROGRAM,
        "scene_fingerprint": scene_fp,
        "threshold": THRESHOLD,
        "sweep_symbolic": list(SWEEP_SYMBOLIC),
        "arms": [
            {"arm": r["arm"], "aggregate": r["aggregate"], "per_order": r["per_order"]}
            for r in arm_results
        ],
        "baseline_fidelity": fidelity,
        "observation_2_crossref": crossref,
        **hint,
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
    }
    validate_report(report)

    (output_dir / "raw").mkdir(exist_ok=True)
    write_json(report_path, report)
    write_json(
        output_dir / "scene_receipt.json",
        {
            "program": PROGRAM,
            "scene_fingerprint": scene_fp,
            "preflight_check": scene_receipt.get("preflight_check"),
            "provider_no_fallback": True,
            "read_only_lab_side": True,
        },
    )
    write_json(output_dir / "observation_2_crossref.json", crossref)
    for arm_name, raw in raw_all.items():
        write_json(output_dir / "raw" / f"{arm_name}.json", raw)

    return {
        "status": "attribution_complete",
        "strongest_attribution_hint": hint["strongest_attribution_hint"],
        "baseline_fidelity_matches_registered": fidelity["matches_registered"],
        "evidence_unavailable": crossref.get("evidence_unavailable"),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=PROGRAM)
    parser.add_argument(
        "--verify-arms-only",
        action="store_true",
        help="validate arm config + scene gate without the long replay",
    )
    parser.add_argument(
        "--no-resume",
        action="store_true",
        help="ignore existing per-order checkpoints and recompute",
    )
    args = parser.parse_args(argv)

    print(f"== {PROGRAM} ==", flush=True)
    try:
        if args.verify_arms_only:
            arms = arm_configs()
            validate_arms(arms)
            with frozen_json_backend():
                freeze_provider()
                scene = verify_preflight_artifacts()
            print(
                f"[arms] {len(arms)} arms valid; scene "
                f"{scene['scene_fingerprint'][:16]}... gate pass"
            )
            print("RESULT: PASS (arms + scene gate)")
            return 0
        result = run_attribution(resume=not args.no_resume)
        print(f"[run] {json.dumps(result, ensure_ascii=False)}", flush=True)
        print("RESULT: attribution_complete")
        return 0
    except ObservationBlocked as exc:
        print(f"RESULT: observation_blocked — {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
