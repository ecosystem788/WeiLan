"""M6B-SENSE-WALL-REACHABILITY-2 — second & FINAL pre-registered label-free probe.

REACHABILITY-1 reached exit C with a weak primary (a role COUNT-bucket + raw
char-context bag + source). This station re-runs the SAME four-fold "aggregate
same-sense without mixing" reachability test with a genuinely stronger, THEORY-
pre-registered label-free STRUCTURAL signal — real syntactic roles
(``role_rules.generate_role_candidates``), distributional niche
(``distribution_profile.WordDistributionProfile``), and predicate-argument
relations — to decide whether R1's C was "one weak primary" or "the distinction
isn't in the available signal." Read-only, builds no organ, zero label leakage
(feature / selection / threshold). Per the spec §9 termination rule, R2 is the
LAST pre-registered primary: any exit (A/B/C/D) ENDS M6B-SENSE-WALL — no R3/R4.

Field-level diff vs R1 (design §3):
  R1 role  = _role_token  (isolated/sparse/dense by context-token COUNT)
  R2 role  = ROLE_TYPES distribution from generate_role_candidates (SVO/voice/把/predicative)
  R1 ctx   = raw char-context Counter (bag)
  R2 niche = property_score / entity_score distributional niche of context tokens
  R2 NEW   = predicate_argument_signature: (role_type, target_term) relations

Nail 1 (design §5): WordDistributionProfile is built ONCE from the frozen 700
sentences. The four orders are permutations of the SAME 700-sentence set
(OBSERVATION-2 verified), and the profile is an order-independent sentence-bag
statistic, so "all-700 build" EQUALS "per-fold development-only build" (the
held-out order contributes no new text). Disclosed in the report.
Nail 2 (design §5): predicate_argument comes ONLY from role_rules role_type /
source_term / target_term — never from any label; the report logs top relation
terms for human shortcut-audit.

See specs/M6B_sense_wall_reachability_2_design.md (frozen 2026-06-25).
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence, Tuple

from weilan.lab.m6b_overmerge_preflight_0 import load_json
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
from weilan.lab.m6b_sense_wall_reachability_1 import (
    BASELINE_ARM,
    aggregate_exit,
    held_out_metrics,
    loo_folds,
)
from weilan.language_ingress.distribution_profile import build_profiles
from weilan.language_ingress.role_rules import generate_role_candidates
from weilan.language_ingress.tokenizer import tokenize

PROGRAM = "M6B-SENSE-WALL-REACHABILITY-2"
OUTPUT_DIR = ROOT / "memory_store" / "m6b_sense_wall_reachability_2"
PRIMARY_SIGNAL = "label_free_structural_role_distribution"
MUTUAL_NEAREST_K = 1
STABILITY_GATE = "development_median_similarity_gate"

# Forbidden label fields — never an entry point in construction (design §3/§5).
FORBIDDEN_LABEL_FIELDS = frozenset(
    {"sense", "domain", "subdomain_hint", "sealed_kind", "expected_sense", "verification_bucket"}
)


# ===========================================================================
# §5 primary signal V2 — structural role + distributional niche + relations
# ===========================================================================

@dataclass(frozen=True)
class PrimarySignalProfileV2:
    """Per-cluster label-free STRUCTURAL profile (design §3/§5). Every field's
    only input source is pinned and label-free; no constructor reads a lab field
    (the check proves injecting one leaves the profile unchanged)."""

    role_type_signature: Tuple[Tuple[str, int], ...]          # generate_role_candidates ROLE_TYPES
    distribution_niche_signature: Tuple[float, float]          # mean(property_score), mean(entity_score)
    predicate_argument_signature: Tuple[Tuple[str, int], ...]  # (role_type|target_term) relations


def _role_features(
    surface: str, sentence_index: int, text: str, profiles: Mapping[str, Any]
) -> Tuple[List[str], List[str]]:
    """The surface's syntactic ROLE_TYPES and (role_type→target_term) relations in
    one sentence, from role_rules. Label-free: inputs are (text, unsupervised
    profiles); only role_type / source_term / target_term are read (design §5)."""

    roles: List[str] = []
    relations: List[str] = []
    for cand in generate_role_candidates(
        sentence_index=sentence_index, text=text, profiles=profiles
    ):
        if cand.source_term == surface:
            roles.append(cand.role_type)
            relations.append(f"{cand.role_type}->{cand.target_term}")
        elif cand.target_term == surface:
            roles.append(f"asarg:{cand.role_type}")
    return roles, relations


def build_v2_profile(
    member_occs: Sequence[Mapping[str, Any]],
    profiles: Mapping[str, Any],
    role_cache: Dict[Tuple[int, str], Tuple[List[str], List[str]]],
) -> PrimarySignalProfileV2:
    role = Counter()
    relations = Counter()
    prop_scores: List[float] = []
    ent_scores: List[float] = []
    for occ in member_occs:
        sid = occ["sentence_index"]
        # The cache key MUST include the surface: _role_features is surface-specific,
        # and a sentence may contain BOTH 力 and 流 (the OBSERVATION-2 cross-surface
        # case). Keying on sentence_index alone would reuse one surface's roles for
        # the other and contaminate the structural signal.
        ckey = (sid, occ["surface"])
        if ckey not in role_cache:
            role_cache[ckey] = _role_features(
                occ["surface"], sid, occ["sentence_text"], profiles
            )
        roles, rels = role_cache[ckey]
        role.update(roles)
        relations.update(rels)
        for token in occ["context_tokens"]:
            profile = profiles.get(token)
            if profile is not None:
                prop_scores.append(profile.property_score)
                ent_scores.append(profile.entity_score)
    niche = (
        round(statistics.mean(prop_scores), 6) if prop_scores else 0.0,
        round(statistics.mean(ent_scores), 6) if ent_scores else 0.0,
    )
    return PrimarySignalProfileV2(
        role_type_signature=tuple(sorted(role.items())),
        distribution_niche_signature=niche,
        predicate_argument_signature=tuple(sorted(relations.items())),
    )


def _cosine_counter(a: Mapping[str, int], b: Mapping[str, int]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(a[k] * b[k] for k in a.keys() & b.keys())
    na = (sum(v * v for v in a.values())) ** 0.5 or 1.0
    nb = (sum(v * v for v in b.values())) ** 0.5 or 1.0
    return dot / (na * nb)


def _niche_similarity(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    # 1 - normalized L1 over the 2-dim niche (both scores in [0,1])
    return 1.0 - (abs(a[0] - b[0]) + abs(a[1] - b[1])) / 2.0


def profile_similarity(p: PrimarySignalProfileV2, q: PrimarySignalProfileV2) -> float:
    """Equal pre-registered weighting of the three structural channels (no
    label-score weight tuning): role-type + distributional niche + relations."""

    role = _cosine_counter(dict(p.role_type_signature), dict(q.role_type_signature))
    niche = _niche_similarity(p.distribution_niche_signature, q.distribution_niche_signature)
    relations = _cosine_counter(
        dict(p.predicate_argument_signature), dict(q.predicate_argument_signature)
    )
    return (role + niche + relations) / 3.0


# ===========================================================================
# Family rule (mutual_nearest k=1 + development_median_gate) — same as R1, on V2
# ===========================================================================

def _nearest_within_surface(clusters: Mapping[str, dict], surface: str) -> Dict[str, str]:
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


def build_family_gate(development: Mapping[str, Mapping[str, dict]]) -> float:
    sims: List[float] = []
    for clusters in development.values():
        for surface in TARGET_SURFACES:
            nearest = _nearest_within_surface(clusters, surface)
            for a, b in nearest.items():
                if nearest.get(b) == a and a < b:
                    sims.append(
                        profile_similarity(clusters[a]["profile"], clusters[b]["profile"])
                    )
    return statistics.median(sims) if sims else 1.0


def apply_families(clusters: Mapping[str, dict], gate: float) -> List[List[str]]:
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


def run_fold(fold: Mapping[str, Any], profiles_by_order: Mapping[str, Mapping[str, dict]]) -> dict:
    development = {o: profiles_by_order[o] for o in fold["development"]}
    gate = build_family_gate(development)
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


# ===========================================================================
# Per-order baseline clusters + V2 profiles
# ===========================================================================

def order_cluster_profiles(
    order: str,
    provider: Any,
    order_rows: Sequence[Mapping[str, Any]],
    ledger_by_id: Mapping[str, Mapping[str, Any]],
    scene_fp: str,
    profiles: Mapping[str, Any],
) -> Tuple[Dict[str, dict], Counter]:
    captured = capture_occurrences(order, provider, order_rows)
    occ_by_ref = {
        occ.occurrence_ref: {
            "surface": occ.surface,
            "sentence_index": occ.sentence_index,
            "sentence_text": occ.sentence_text,
            "context_tokens": tuple(occ.context_tokens),
        }
        for occ in captured
    }
    snaps = replay_arm_snapshot(order, BASELINE_ARM, provider, captured, scene_fp)
    sidecars, _counts = _lab_sidecars(snaps, order_rows, ledger_by_id)
    sidecar_by_tracking = {row["cluster_tracking_key"]: row for row in sidecars}

    role_cache: Dict[Tuple[int, str], Tuple[List[str], List[str]]] = {}
    relation_terms = Counter()
    clusters: Dict[str, dict] = {}
    for snap in snaps:
        key = snap["cluster_tracking_key"]
        member_occs = [occ_by_ref[ref] for ref in snap["member_refs"] if ref in occ_by_ref]
        profile = build_v2_profile(member_occs, profiles, role_cache)
        for rel, n in profile.predicate_argument_signature:
            relation_terms[rel] += n
        clusters[key] = {
            "surface": snap["surface"],
            "member_count": snap["member_count"],
            "profile": profile,
            "sense_counts": sense_counts(sidecar_by_tracking[key]["members"]),
        }
    return clusters, relation_terms


# ===========================================================================
# Report validation (phase boundary / termination / provenance / disclosure)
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
    require(not leaked, f"phase-boundary leak in reachability-2 report: {leaked}")
    require(
        report.get("counterfactual_executed") is False
        and report.get("final_verdict_emitted") is False,
        "reachability-2 report must not execute counterfactual or emit a final verdict",
    )
    require(report.get("exit") in ALLOWED_EXITS, "reachability-2 exit outside the allowed set")
    require(report.get("primary_signal") == PRIMARY_SIGNAL, "primary signal identity moved")
    require(
        report.get("organ_built") is False and report.get("real_store_mutated") is False,
        "reachability-2 must build no organ and mutate no real store",
    )
    # §9 termination: R2 is the last primary
    require(
        report.get("terminates_sense_wall_line") is True
        and report.get("successor_primary_allowed") is False,
        "R2 must terminate the SENSE-WALL line (no R3/R4)",
    )
    # nail 1 disclosure
    require(
        report.get("profile_source") == "frozen_unsupervised_corpus_profile"
        and report.get("heldout_label_not_used") is True,
        "profile_source / heldout_label_not_used disclosure missing (nail 1)",
    )
    # nail 2 disclosure: top relation terms recorded for human shortcut-audit
    require(
        isinstance(report.get("top_predicate_argument_terms"), dict),
        "top_predicate_argument_terms must be recorded for shortcut audit (nail 2)",
    )


# ===========================================================================
# Runner (per-order capture + V2 profile, checkpointed and resumable)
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

        # Nail 1: build distribution profiles ONCE from the frozen 700 sentences
        # (order-independent sentence-bag stat; == per-fold dev-only here).
        sentence_texts = {row["sentence_id"]: row["text"] for row in orders[ORDER_NAMES[0]]}
        token_layers = tuple(
            tuple(tok.text for tok in tokenize(text)) for text in sentence_texts.values()
        )
        profiles = build_profiles(token_layers)

        profiles_by_order: Dict[str, Dict[str, dict]] = {}
        relation_terms = Counter()
        for order in ORDER_NAMES:
            checkpoint = partial_dir / f"order_{order}.json"
            if resume and checkpoint.exists():
                saved = _load_profiles(checkpoint)
                profiles_by_order[order] = saved["clusters"]
                relation_terms.update(saved["relation_terms"])
                print(f"[resume] {order} (checkpoint)", flush=True)
                continue
            print(f"[run] {order}: capture + V2 structural profiles ...", flush=True)
            clusters, rels = order_cluster_profiles(
                order, provider, orders[order], ledger_by_id, scene_fp, profiles
            )
            _dump_profiles(checkpoint, clusters, rels)
            profiles_by_order[order] = clusters
            relation_terms.update(rels)
            print(f"[done] {order}: {len(clusters)} clusters", flush=True)

    folds = loo_folds(list(ORDER_NAMES))
    fold_results = [run_fold(fold, profiles_by_order) for fold in folds]
    decision = aggregate_exit(fold_results)

    report = {
        "schema_version": "m6b_sense_wall_reachability_2_report_v1",
        "program": PROGRAM,
        "scene_fingerprint": scene_fp,
        "primary_signal": PRIMARY_SIGNAL,
        "family_rule": {"mutual_nearest_k": MUTUAL_NEAREST_K, "stability_gate": STABILITY_GATE},
        "profile_source": "frozen_unsupervised_corpus_profile",
        "heldout_label_not_used": True,
        "profile_equals_per_fold_dev_because_shared_sentence_set": True,
        "top_predicate_argument_terms": dict(relation_terms.most_common(20)),
        "leave_one_order_out_folds": fold_results,
        **decision,
        "terminates_sense_wall_line": True,
        "successor_primary_allowed": False,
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
            "profile_source": "frozen_unsupervised_corpus_profile",
        },
    )
    return {
        "status": "reachability_complete",
        "exit": decision["exit"],
        "folds_clean": decision["folds_clean_聚而不混"],
        "terminates_sense_wall_line": True,
    }


def _dump_profiles(path: Path, clusters: Mapping[str, dict], relation_terms: Counter) -> None:
    serial = {
        "relation_terms": dict(relation_terms),
        "clusters": {
            key: {
                "surface": c["surface"],
                "member_count": c["member_count"],
                "role": list(c["profile"].role_type_signature),
                "niche": list(c["profile"].distribution_niche_signature),
                "relations": list(c["profile"].predicate_argument_signature),
                "sense_counts": c["sense_counts"],
            }
            for key, c in clusters.items()
        },
    }
    write_json(path, serial)


def _load_profiles(path: Path) -> Dict[str, Any]:
    raw = load_json(path)
    clusters: Dict[str, dict] = {}
    for key, c in raw["clusters"].items():
        clusters[key] = {
            "surface": c["surface"],
            "member_count": c["member_count"],
            "profile": PrimarySignalProfileV2(
                role_type_signature=tuple((t, n) for t, n in c["role"]),
                distribution_niche_signature=(c["niche"][0], c["niche"][1]),
                predicate_argument_signature=tuple((t, n) for t, n in c["relations"]),
            ),
            "sense_counts": c["sense_counts"],
        }
    return {"clusters": clusters, "relation_terms": raw.get("relation_terms", {})}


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
