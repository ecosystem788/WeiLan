"""Fixture and mutation checks for the SENSE-WALL-REACHABILITY-1 probe.

Fast, in-memory only — never runs the scheduler replay. The teeth guard the
station's whole rigor surface (design §10): label-free profile construction (no
label entry point), label-blind similarity, the pre-registered no-threshold family
rule, leave-one-order-out four folds, cluster+family two-level metrics, the
order-invariance requirement for the `found` exit, and the report phase boundary.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List

from weilan.lab.m6b_sense_wall_reachability_1 import (
    ALLOWED_EXITS,
    MUTUAL_NEAREST_K,
    PROGRAM,
    STABILITY_GATE,
    PrimarySignalProfile,
    aggregate_exit,
    apply_families,
    build_family_rules,
    held_out_metrics,
    loo_folds,
    profile_similarity,
    validate_report,
)
from weilan.lab.m6b_overmerge_observation_2 import ObservationBlocked, require


def _expect_failure(action: Callable[[], Any], message: str, expect_substr: str) -> None:
    try:
        action()
    except ObservationBlocked as exc:
        require(expect_substr in str(exc), f"{message}: wrong failure reason {exc!r}")
        return
    raise ObservationBlocked(message)


def _occ(context, role, source, **label_noise):
    row = {"context_tokens": tuple(context), "role_token": role, "source_id": source}
    row.update(label_noise)  # e.g. sense=..., sealed_kind=... — must be IGNORED
    return row


def _cluster(surface, profile, phys, abst, member_count=2):
    return {
        "surface": surface,
        "member_count": member_count,
        "profile": profile,
        "sense_counts": {"physical": phys, "abstract": abst},
    }


# ---------------------------------------------------------------------------

def check_label_free_profile_construction() -> dict:
    clean = [_occ(("推", "物"), "sparse", "s01")]
    laden = [
        _occ(("推", "物"), "sparse", "s01",
             sense="physical", domain="mechanics", subdomain_hint="x",
             sealed_kind="suspect_oversplit", expected_sense="physical",
             verification_bucket="力:physical")
    ]
    p_clean = PrimarySignalProfile.from_member_occurrences(clean)
    p_laden = PrimarySignalProfile.from_member_occurrences(laden)
    require(
        p_clean == p_laden,
        "injecting lab label fields changed the primary profile (label entry point exists)",
    )
    return {"label_free": True}


def check_similarity_label_blind() -> None:
    a = PrimarySignalProfile.from_member_occurrences([_occ(("推", "物"), "sparse", "s01", sense="physical")])
    b = PrimarySignalProfile.from_member_occurrences([_occ(("推", "物"), "sparse", "s02", sense="abstract")])
    sim = profile_similarity(a, b)
    require(sim > 0.5, "label-blind similarity should be high for same-context different-sense clusters")


def check_family_rule_preregistered() -> dict:
    require(MUTUAL_NEAREST_K == 1, "mutual-nearest k must be the pre-registered 1")
    require(
        STABILITY_GATE == "development_median_similarity_gate",
        "family gate must be the label-free development-median (no label-tuned threshold)",
    )
    # the gate is a label-free distribution median, not a tuned constant: building it
    # on identical-profile clusters returns a float in [0, 1]
    prof = _identical("gctx")
    gate = build_family_rules({"o1": {"a": _cluster("力", prof, 2, 0), "b": _cluster("力", prof, 2, 0)}})
    require(isinstance(gate, float) and 0.0 <= gate <= 1.0, "family gate must be a label-free similarity in [0,1]")
    return {"gate_is_label_free_float": True}


def check_loo_four_folds() -> dict:
    orders = ["a", "b", "c", "d"]
    folds = loo_folds(orders)
    require(len(folds) == 4, "must be four leave-one-order-out folds")
    held = sorted(f["held_out"] for f in folds)
    require(held == sorted(orders), "each order must be held out exactly once")
    for f in folds:
        require(f["held_out"] not in f["development"], "held-out order leaked into development")
        require(len(f["development"]) == 3, "development must be three orders")
    return {"folds": len(folds)}


def _identical(profile_token: str) -> PrimarySignalProfile:
    return PrimarySignalProfile.from_member_occurrences(
        [_occ((profile_token, "x"), "dense", "s01"), _occ((profile_token, "x"), "dense", "s02")]
    )


def check_family_level_metrics() -> dict:
    # Two 力:physical clusters with IDENTICAL label-free profile (should family),
    # each a physical island -> cluster oversplit_like(力)=1; after family -> 0.
    prof = _identical("力ctx")
    clusters = {
        "c1": _cluster("力", prof, phys=2, abst=0),
        "c2": _cluster("力", prof, phys=2, abst=0),
    }
    # cluster level (no families): two physical islands
    no_fam = held_out_metrics(clusters, [["c1"], ["c2"]])
    require(no_fam["cluster_oversplit_like_count"] == 1, "two physical islands -> cluster oversplit 1")
    require("family_oversplit_like_count" in no_fam, "family-level metric missing")
    # family level: merge the two -> one family, still pure physical -> oversplit 0, mixed 0
    fam = held_out_metrics(clusters, [["c1", "c2"]])
    require(fam["family_oversplit_like_count"] == 0, "merged same-sense family -> oversplit 0")
    require(fam["family_mixed_island_count"] == 0, "same-sense family must not be mixed")
    require(fam["effective_family_count"] == 1, "one family expected")
    return {"cluster_os": no_fam["cluster_oversplit_like_count"], "family_os": fam["family_oversplit_like_count"]}


def check_family_mixed_detected() -> None:
    # A family that merges a physical island with an abstract island -> mixed.
    prof = _identical("流ctx")
    clusters = {
        "p": _cluster("流", prof, phys=2, abst=0),
        "a": _cluster("流", prof, phys=0, abst=2),
    }
    fam = held_out_metrics(clusters, [["p", "a"]])
    require(fam["family_mixed_island_count"] == 1, "physical+abstract family must count as mixed")


def check_order_invariance_required_for_found() -> dict:
    def folds(clean_flags):
        return [{"聚而不混": c, "aggregated_same_sense": c or agg, "no_new_mixed": c}
                for c, agg in clean_flags]
    # all four clean -> found
    all_clean = aggregate_exit(folds([(True, True)] * 4))
    require(all_clean["exit"] == "primary_label_free_signal_found", "all-clean must be found")
    # three clean + one with new mixed -> NOT found (needs_guard)
    three = aggregate_exit(folds([(True, True), (True, True), (True, True), (False, True)]))
    require(
        three["exit"] != "primary_label_free_signal_found",
        "3/4 clean must NOT be judged signal_found (order-invariance is necessary)",
    )
    # none aggregate -> signal insufficient
    none = aggregate_exit(folds([(False, False)] * 4))
    require(
        none["exit"] == "signal_insufficient_under_preregistered_primary_heldout",
        "no aggregation must be signal_insufficient",
    )
    return {"three_fold_exit": three["exit"]}


def check_families_within_surface() -> None:
    prof = _identical("ctx")
    clusters = {
        "f": _cluster("力", prof, phys=2, abst=0),
        "w": _cluster("流", prof, phys=2, abst=0),
    }
    # a stray rule edge joining the two identities; apply_families must NOT union
    # clusters of different surfaces
    families = apply_families(clusters, build_family_rules({"o1": clusters}))
    for fam in families:
        surfaces = {clusters[k]["surface"] for k in fam}
        require(len(surfaces) == 1, "a family must never span two surfaces")


def check_report_phase_boundary() -> None:
    good = {
        "exit": "primary_signal_needs_guard",
        "primary_signal": "label_free_recurrence_neighborhood",
        "organ_built": False,
        "real_store_mutated": False,
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
    }
    validate_report(good)

    leaked = dict(good)
    leaked["note"] = "candidate_action: merge family"
    _expect_failure(lambda: validate_report(leaked), "forbidden phase term accepted", "phase-boundary leak")

    verdict = dict(good)
    verdict["final_verdict_emitted"] = True
    _expect_failure(lambda: validate_report(verdict), "verdict accepted", "final verdict")

    bad_exit = dict(good)
    bad_exit["exit"] = "append_only_innocent"
    _expect_failure(lambda: validate_report(bad_exit), "out-of-set exit accepted", "exit outside")

    moved_primary = dict(good)
    moved_primary["primary_signal"] = "selected_best_of_six_candidates"
    _expect_failure(lambda: validate_report(moved_primary), "moved primary accepted", "primary signal identity")

    organ = dict(good)
    organ["organ_built"] = True
    _expect_failure(lambda: validate_report(organ), "organ-built report accepted", "build no organ")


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

    run("label_free_profile_construction", check_label_free_profile_construction)
    run("similarity_label_blind", check_similarity_label_blind)
    run("family_rule_preregistered_no_threshold", check_family_rule_preregistered)
    run("leave_one_order_out_four_folds", check_loo_four_folds)
    run("family_level_metrics_present", check_family_level_metrics)
    run("family_mixed_detected", check_family_mixed_detected)
    run("order_invariance_required_for_found", check_order_invariance_required_for_found)
    run("families_within_surface", check_families_within_surface)
    run("report_phase_boundary_and_leakage", check_report_phase_boundary)

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS (label-free / family rule / LOO / two-level metrics / order-invariance / phase)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
