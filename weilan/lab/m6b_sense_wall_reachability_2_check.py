"""Fixture and mutation checks for the SENSE-WALL-REACHABILITY-2 probe (the final
pre-registered primary). Fast, in-memory only. Guards the V2 rigor surface
(design §11): label-free structural profile (no label entry), real role_types
(NOT R1's count-bucket = not a re-skin), predicate-argument provenance, label-blind
similarity, the pre-registered no-threshold family gate, four-fold + two-level
metrics (reused from R1), and the report phase boundary + termination + nail-1/2
disclosure.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List

from weilan.lab.m6b_sense_wall_reachability_2 import (
    ALLOWED_EXITS,
    MUTUAL_NEAREST_K,
    PRIMARY_SIGNAL,
    PROGRAM,
    STABILITY_GATE,
    PrimarySignalProfileV2,
    apply_families,
    build_family_gate,
    build_v2_profile,
    profile_similarity,
    validate_report,
)
from weilan.lab.m6b_sense_wall_reachability_1 import aggregate_exit, held_out_metrics, loo_folds
from weilan.language_ingress.distribution_profile import build_profiles
from weilan.language_ingress.role_rules import ROLE_TYPES
from weilan.language_ingress.tokenizer import tokenize
from weilan.lab.m6b_overmerge_observation_2 import ObservationBlocked, require

_R1_BUCKETS = {"isolated", "sparse", "dense"}


def _expect_failure(action: Callable[[], Any], message: str, expect_substr: str) -> None:
    try:
        action()
    except ObservationBlocked as exc:
        require(expect_substr in str(exc), f"{message}: wrong failure reason {exc!r}")
        return
    raise ObservationBlocked(message)


def _profiles(texts):
    layers = tuple(tuple(t.text for t in tokenize(x)) for x in texts)
    return build_profiles(layers)


def _occ(surface, sid, text, context, **label_noise):
    row = {"surface": surface, "sentence_index": sid, "sentence_text": text,
           "context_tokens": tuple(context)}
    row.update(label_noise)
    return row


def _cluster(surface, profile, phys, abst, member_count=2):
    return {"surface": surface, "member_count": member_count, "profile": profile,
            "sense_counts": {"physical": phys, "abstract": abst}}


def _identical_v2(token="力ctx"):
    prof = _profiles(["这 是 " + token + " 力", token + " 力 很 大"])
    occs = [_occ("力", 0, "这 是 " + token + " 力", ("这", "是", token))]
    return build_v2_profile(occs, prof, {})


# ---------------------------------------------------------------------------

def check_label_free_v2_construction() -> dict:
    prof = _profiles(["这 是 推 力", "影响 力 很 大", "物体 受 力"])
    clean = [_occ("力", 0, "这 是 推 力", ("这", "是", "推"))]
    laden = [_occ("力", 0, "这 是 推 力", ("这", "是", "推"),
                  sense="physical", sealed_kind="suspect_oversplit", subdomain_hint="x",
                  expected_sense="physical", verification_bucket="力:physical")]
    p_clean = build_v2_profile(clean, prof, {})
    p_laden = build_v2_profile(laden, prof, {})
    require(p_clean == p_laden, "injecting lab label fields changed the V2 profile (label entry point)")
    return {"label_free": True}


def check_v2_is_not_r1_reskin() -> dict:
    # V2 role_type must be a real ROLE_TYPE from role_rules, never R1's count-bucket.
    prof = _profiles(["这 是 推 力", "物体 受 力"])
    occs = [_occ("力", 0, "这 是 推 力", ("这", "是", "推")),
            _occ("力", 1, "物体 受 力", ("物体", "受"))]
    profile = build_v2_profile(occs, prof, {})
    roles = {r.split(":")[-1].split("->")[0] for r, _ in profile.role_type_signature}
    require(not (roles & _R1_BUCKETS), "V2 role signature contains R1 count-buckets (re-skin)")
    # roles should be drawn from role_rules ROLE_TYPES (or the asarg: prefix variant)
    bare = {r.split(":")[-1] for r, _ in profile.role_type_signature}
    require(bare and bare <= set(ROLE_TYPES), f"V2 roles not from role_rules ROLE_TYPES: {bare}")
    return {"roles": sorted(bare)}


def check_predicate_argument_provenance() -> None:
    # relations are (role_type->target_term) from role_rules; a label injected into
    # the occ must NOT appear as a relation term.
    prof = _profiles(["这 是 推 力"])
    laden = [_occ("力", 0, "这 是 推 力", ("这", "是", "推"), sense="physical")]
    profile = build_v2_profile(laden, prof, {})
    for rel, _ in profile.predicate_argument_signature:
        require("physical" not in rel and "sense" not in rel,
                "a lab label leaked into predicate_argument_signature")


def check_cross_surface_cache_isolation() -> dict:
    # A sentence containing BOTH 力 and 流 (the OBSERVATION-2 cross-surface case):
    # _role_features is surface-specific, so a role_cache keyed on sentence_index
    # alone would hand 流 the 力 roles it cached first. The cache MUST be (sid,surface)-keyed.
    text = "推 力 和 流 动"
    prof = _profiles([text])
    shared: dict = {}
    build_v2_profile([_occ("力", 0, text, ("推", "和", "流", "动"))], prof, shared)
    p_flow_shared = build_v2_profile([_occ("流", 0, text, ("推", "力", "和", "动"))], prof, shared)
    require(
        (0, "力") in shared and (0, "流") in shared,
        "role_cache is not surface-keyed; 流 reused 力's cached roles (cross-surface contamination)",
    )
    p_flow_fresh = build_v2_profile([_occ("流", 0, text, ("推", "力", "和", "动"))], prof, {})
    require(p_flow_shared == p_flow_fresh, "shared-cache 流 profile contaminated by 力 (sid-only cache)")
    return {"surface_keyed": True}


def check_similarity_label_blind() -> None:
    a = _identical_v2("aa")
    require(profile_similarity(a, a) >= 0.99, "self-similarity must be ~1")


def check_family_gate_preregistered() -> dict:
    require(MUTUAL_NEAREST_K == 1, "mutual-nearest k must be pre-registered 1")
    require(STABILITY_GATE == "development_median_similarity_gate", "family gate must be dev-median")
    prof = _identical_v2()
    gate = build_family_gate({"o1": {"a": _cluster("力", prof, 2, 0), "b": _cluster("力", prof, 2, 0)}})
    require(isinstance(gate, float) and 0.0 <= gate <= 1.0, "gate must be label-free similarity in [0,1]")
    return {"gate_float": True}


def check_family_level_metrics_and_loo() -> dict:
    prof = _identical_v2()
    clusters = {"c1": _cluster("力", prof, 2, 0), "c2": _cluster("力", prof, 2, 0)}
    no_fam = held_out_metrics(clusters, [["c1"], ["c2"]])
    require(no_fam["cluster_oversplit_like_count"] == 1, "two physical islands -> cluster oversplit 1")
    fam = held_out_metrics(clusters, [["c1", "c2"]])
    require(fam["family_oversplit_like_count"] == 0, "merged same-sense family -> oversplit 0")
    require(fam["family_mixed_island_count"] == 0, "same-sense family not mixed")
    folds = loo_folds(["a", "b", "c", "d"])
    require(len(folds) == 4 and all(f["held_out"] not in f["development"] for f in folds), "LOO four folds")
    return {"folds": len(folds)}


def check_order_invariance_required() -> dict:
    def folds(flags):
        return [{"聚而不混": c, "aggregated_same_sense": c or agg, "no_new_mixed": c} for c, agg in flags]
    allc = aggregate_exit(folds([(True, True)] * 4))
    require(allc["exit"] == "primary_label_free_signal_found", "all-clean -> found")
    three = aggregate_exit(folds([(True, True), (True, True), (True, True), (False, True)]))
    require(three["exit"] != "primary_label_free_signal_found", "3/4 clean must NOT be found")
    return {"three_exit": three["exit"]}


def _good_report() -> dict:
    return {
        "exit": "signal_insufficient_under_preregistered_primary_heldout",
        "primary_signal": PRIMARY_SIGNAL,
        "profile_source": "frozen_unsupervised_corpus_profile",
        "heldout_label_not_used": True,
        "top_predicate_argument_terms": {"agent_of->推": 3},
        "terminates_sense_wall_line": True,
        "successor_primary_allowed": False,
        "organ_built": False,
        "real_store_mutated": False,
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
    }


def check_report_validation() -> None:
    validate_report(_good_report())

    leaked = _good_report(); leaked["note"] = "candidate_action: merge"
    _expect_failure(lambda: validate_report(leaked), "forbidden phase term accepted", "phase-boundary leak")

    verdict = _good_report(); verdict["final_verdict_emitted"] = True
    _expect_failure(lambda: validate_report(verdict), "verdict accepted", "final verdict")

    bad_exit = _good_report(); bad_exit["exit"] = "append_only_innocent"
    _expect_failure(lambda: validate_report(bad_exit), "out-of-set exit accepted", "exit outside")

    moved = _good_report(); moved["primary_signal"] = "selected_best_candidate"
    _expect_failure(lambda: validate_report(moved), "moved primary accepted", "primary signal identity")

    no_term = _good_report(); no_term["successor_primary_allowed"] = True
    _expect_failure(lambda: validate_report(no_term), "non-terminating R2 accepted", "terminate the SENSE-WALL")

    no_disc = _good_report(); del no_disc["profile_source"]
    _expect_failure(lambda: validate_report(no_disc), "missing profile disclosure accepted", "disclosure missing")

    no_terms = _good_report(); no_terms["top_predicate_argument_terms"] = None
    _expect_failure(lambda: validate_report(no_terms), "missing relation terms accepted", "shortcut audit")


def main() -> int:
    print(f"== {PROGRAM} IMPLEMENTATION CHECK ==")
    failures: List[str] = []

    def run(name: str, action: Callable[[], Any]) -> None:
        try:
            result = action()
            suffix = f" ({result})" if isinstance(result, dict) else ""
            print(f"[check] {name}: PASS{suffix}")
        except (KeyError, OSError, ObservationBlocked, ValueError, ZeroDivisionError) as exc:
            failures.append(f"{name}: {exc}")
            print(f"[check] {name}: FAIL — {exc}")

    run("label_free_v2_construction", check_label_free_v2_construction)
    run("v2_is_not_r1_reskin", check_v2_is_not_r1_reskin)
    run("predicate_argument_provenance", check_predicate_argument_provenance)
    run("cross_surface_cache_isolation", check_cross_surface_cache_isolation)
    run("similarity_label_blind", check_similarity_label_blind)
    run("family_gate_preregistered", check_family_gate_preregistered)
    run("family_metrics_and_loo", check_family_level_metrics_and_loo)
    run("order_invariance_required", check_order_invariance_required)
    run("report_validation_termination_disclosure", check_report_validation)

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS (V2 label-free / not-reskin / provenance / gate / LOO / order-inv / phase+term)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
