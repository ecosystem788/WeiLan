"""Fixture and mutation checks for the OVERSPLIT-ATTRIBUTION-0 probe.

Fast, in-memory only — never runs the scheduler replay. Guards the arm config
(renormalization / arm completeness / arm identity), the label-filtered metric
counting (does NOT inherit the detect_oversplit bug), the baseline fidelity gate,
the report phase boundary, and the attribution-hint decision logic.
"""

from __future__ import annotations

import copy
from typing import Any, Callable, Dict, List

from weilan.lab.m6b_oversplit_attribution_0 import (
    BASELINE_ARM,
    CONTROL_ARM,
    OBS2_REGISTERED,
    PROGRAM,
    RENORM_ARM,
    _arms_digest,
    _order_digest,
    arm_configs,
    attribution_hint,
    crossref_sealed,
    fidelity_gate,
    surface_metrics,
    validate_arms,
    validate_report,
)
from weilan.lab.m6b_overmerge_observation_2 import ObservationBlocked, require


def _expect_failure(
    action: Callable[[], Any], message: str, expect_substr: str
) -> None:
    try:
        action()
    except ObservationBlocked as exc:
        require(expect_substr in str(exc), f"{message}: wrong failure reason {exc!r}")
        return
    raise ObservationBlocked(message)


def _member(sense: str, applicable: bool) -> dict:
    return {"sense": sense, "label_applicable_to_surface": applicable}


def _snap(tracking: str, surface: str, member_count: int) -> dict:
    return {
        "cluster_tracking_key": tracking,
        "surface": surface,
        "member_count": member_count,
        "nearest_rival": 0.5,
        "cohesion": 1.0,
    }


def _sidecar(tracking: str, surface: str, members: List[dict]) -> dict:
    return {"cluster_tracking_key": tracking, "surface": surface, "members": members}


def _agg_result(name: str, **aggregate: Any) -> dict:
    return {"arm": {"name": name}, "aggregate": aggregate}


# ---------------------------------------------------------------------------

def check_arm_config() -> dict:
    arms = arm_configs()
    validate_arms(arms)  # the real config must be valid

    bad_renorm_sweep = copy.deepcopy(arms)
    for arm in bad_renorm_sweep:
        if arm["name"] == "sweep_symbolic_0.1":
            arm["w_embedding"] = 0.7  # 0.7 + 0.1 != 1.0
    _expect_failure(
        lambda: validate_arms(bad_renorm_sweep),
        "non-renormalized sweep accepted",
        "not renormalized",
    )

    no_control = [arm for arm in arms if arm["name"] != CONTROL_ARM]
    _expect_failure(
        lambda: validate_arms(no_control),
        "missing control arm accepted",
        "control arm",
    )

    fake_renorm = copy.deepcopy(arms)
    for arm in fake_renorm:
        if arm["name"] == RENORM_ARM:
            arm["w_embedding"] = 0.7  # 0.7/0.0 masquerading as the renorm arm
            arm["renormalized"] = False
    _expect_failure(
        lambda: validate_arms(fake_renorm),
        "0.7/0.0 accepted as semantic_only_renorm",
        "1.0/0.0",
    )
    return {"arms": len(arms)}


def check_surface_metrics_fixture() -> dict:
    force, flow = "力", "流"
    snaps = [
        _snap("f-a", force, 2),
        _snap("f-b", force, 2),
        _snap("f-c", force, 1),
        _snap("w-a", flow, 3),
    ]
    sidecars = [
        _sidecar("f-a", force, [_member("physical", True), _member("physical", True)]),
        _sidecar("f-b", force, [_member("physical", True), _member("physical", True)]),
        _sidecar("f-c", force, [_member("physical", True)]),
        _sidecar(
            "w-a",
            flow,
            [_member("abstract", True), _member("abstract", True), _member("abstract", True)],
        ),
    ]
    metrics = surface_metrics(snaps, sidecars)
    require(metrics[force]["cluster_count"] == 3, "force cluster_count")
    require(abs(metrics[force]["singleton_rate"] - 1 / 3) < 1e-6, "force singleton_rate")
    require(metrics[force]["physical_island_count"] == 2, "force physical islands")
    require(metrics[force]["oversplit_like_count"] == 1, "force oversplit_like")
    require(metrics[force]["mixed_island_count"] == 0, "force mixed")
    require(
        metrics[flow]["abstract_island_count"] == 1
        and metrics[flow]["oversplit_like_count"] == 0,
        "flow single abstract island",
    )
    return {"surfaces": sorted(metrics)}


def check_label_applicability() -> None:
    force = "力"
    # 2 physical-applicable + 2 abstract members whose ledger label belongs to the
    # OTHER surface (label_applicable_to_surface=False). With the filter this is a
    # pure physical island; WITHOUT it (the detect_oversplit bug) it would be mixed.
    snaps = [_snap("f-x", force, 4)]
    sidecars = [
        _sidecar(
            "f-x",
            force,
            [
                _member("physical", True),
                _member("physical", True),
                _member("abstract", False),
                _member("abstract", False),
            ],
        )
    ]
    metrics = surface_metrics(snaps, sidecars)
    require(
        metrics[force]["mixed_island_count"] == 0,
        "cross-surface abstract members leaked into a mixed island (label filter inactive)",
    )
    require(metrics[force]["physical_island_count"] == 1, "physical island count")
    require(metrics[force]["abstract_island_count"] == 0, "abstract must be filtered out")


def _fidelity_aggregate(oversplit: int, mixed: int) -> dict:
    return {
        "oversplit_like_total": oversplit,
        "mixed_island_total": mixed,
        "singleton_rate_mean": 0.9,
        "cluster_count_total": 100,
        "order_sensitivity_proxy": {
            "力": {"singleton_rate_range": 0.01, "island_vector_distinct_across_orders": False},
            "流": {"singleton_rate_range": 0.05, "island_vector_distinct_across_orders": True},
        },
    }


def check_fidelity_gate() -> dict:
    good = [{"arm": {"name": BASELINE_ARM}, "aggregate": _fidelity_aggregate(16, 0)}]
    result = fidelity_gate(good)
    require(result["matches_registered"], "good baseline rejected")

    bad_oversplit = [
        {"arm": {"name": BASELINE_ARM}, "aggregate": _fidelity_aggregate(15, 0)}
    ]
    _expect_failure(
        lambda: fidelity_gate(bad_oversplit),
        "wrong baseline oversplit accepted",
        "oversplit_like_total",
    )

    bad_mixed = [
        {"arm": {"name": BASELINE_ARM}, "aggregate": _fidelity_aggregate(16, 3)}
    ]
    _expect_failure(
        lambda: fidelity_gate(bad_mixed),
        "nonzero baseline overmerge accepted",
        "mixed_island_total",
    )

    # order-sensitivity direction: 力 sensitive but 流 NOT -> must block
    bad_direction_agg = {
        "oversplit_like_total": 16,
        "mixed_island_total": 0,
        "singleton_rate_mean": 0.9,
        "cluster_count_total": 100,
        "order_sensitivity_proxy": {
            "力": {"singleton_rate_range": 0.05, "island_vector_distinct_across_orders": True},
            "流": {"singleton_rate_range": 0.01, "island_vector_distinct_across_orders": False},
        },
    }
    _expect_failure(
        lambda: fidelity_gate([{"arm": {"name": BASELINE_ARM}, "aggregate": bad_direction_agg}]),
        "wrong order-sensitivity direction accepted",
        "order-sensitivity direction",
    )
    return {"baseline_oversplit": 16}


def check_report_phase_boundary() -> None:
    good = {
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
        "strongest_attribution_hint": "calibration_artifact",
        "ordering": {"baseline_singleton_rate_mean": 0.9},
    }
    validate_report(good)

    leaked = dict(good)
    leaked["note"] = "candidate_action recorded"
    _expect_failure(
        lambda: validate_report(leaked),
        "forbidden phase term accepted",
        "phase-boundary leak",
    )

    verdict = dict(good)
    verdict["final_verdict_emitted"] = True
    _expect_failure(
        lambda: validate_report(verdict),
        "verdict emission accepted",
        "final verdict",
    )

    bad_hint = dict(good)
    bad_hint["strongest_attribution_hint"] = "definitely_broken_hint"
    _expect_failure(
        lambda: validate_report(bad_hint),
        "out-of-set hint accepted",
        "hint",
    )


def check_attribution_hint() -> dict:
    def hint_for(renorm_singleton: float, renorm_mixed: int) -> str:
        results = [
            _agg_result(BASELINE_ARM, singleton_rate_mean=0.9, mixed_island_total=0, cluster_count_total=100),
            _agg_result(RENORM_ARM, singleton_rate_mean=renorm_singleton, mixed_island_total=renorm_mixed, cluster_count_total=40),
            _agg_result(CONTROL_ARM, singleton_rate_mean=0.9, mixed_island_total=0, cluster_count_total=100),
        ]
        return attribution_hint(results)["strongest_attribution_hint"]

    require(hint_for(0.3, 0) == "calibration_artifact", "situation 1 (collapse, no mix)")
    require(hint_for(0.3, 5) == "symbolic_is_sense_wall", "situation 2 (collapse + mix)")
    require(hint_for(0.9, 0) == "append_only_real_fragmentation", "situation 3 (no collapse)")
    return {"situations": 3}


def check_crossref_sealed(tmp_path: str) -> dict:
    """Verify crossref_sealed enforces mandatory 16/7 counts when sealed exists."""
    import json
    from pathlib import Path

    obs2_dir = Path(tmp_path)
    sealed = obs2_dir / "sealed_suspects.jsonl"

    # Good: 16 oversplit + 7 order_sensitivity
    good_lines = []
    for i in range(16):
        good_lines.append(json.dumps({"suspect_kind": "suspect_oversplit", "surface": "力"}))
    for i in range(7):
        good_lines.append(json.dumps({"suspect_kind": "suspect_order_sensitivity", "surface": "流"}))
    sealed.write_text("\n".join(good_lines), encoding="utf-8")
    result = crossref_sealed(obs2_dir)
    require(not result["evidence_unavailable"], "good sealed marked unavailable")

    # Bad: 15 oversplit (not 16)
    bad_lines = good_lines[:-1]  # remove one order_sensitivity to make 15 oversplit + 7
    bad_lines = []
    for i in range(15):
        bad_lines.append(json.dumps({"suspect_kind": "suspect_oversplit", "surface": "力"}))
    for i in range(7):
        bad_lines.append(json.dumps({"suspect_kind": "suspect_order_sensitivity", "surface": "流"}))
    sealed.write_text("\n".join(bad_lines), encoding="utf-8")
    _expect_failure(
        lambda: crossref_sealed(obs2_dir),
        "wrong oversplit count accepted",
        "oversplit count",
    )

    # Bad: 16 oversplit + 6 order_sensitivity
    bad_lines2 = []
    for i in range(16):
        bad_lines2.append(json.dumps({"suspect_kind": "suspect_oversplit", "surface": "力"}))
    for i in range(6):
        bad_lines2.append(json.dumps({"suspect_kind": "suspect_order_sensitivity", "surface": "流"}))
    sealed.write_text("\n".join(bad_lines2), encoding="utf-8")
    _expect_failure(
        lambda: crossref_sealed(obs2_dir),
        "wrong order-sensitivity count accepted",
        "order-sensitivity count",
    )

    # Absent: no file -> evidence_unavailable
    sealed.unlink()
    absent = crossref_sealed(obs2_dir)
    require(absent["evidence_unavailable"], "missing sealed should be evidence_unavailable")
    return {"sealed_ok": True}


def check_checkpoint_identity() -> dict:
    """Verify checkpoint identity digest functions."""
    arms = arm_configs()
    h1 = _arms_digest(arms)
    require(isinstance(h1, str) and len(h1) == 16, "arms_digest format")

    # Same arms -> same hash
    h2 = _arms_digest(arms)
    require(h1 == h2, "arms_digest not deterministic")

    # Changed arm -> different hash
    import copy
    bad_arms = copy.deepcopy(arms)
    bad_arms[0]["w_embedding"] = 0.8
    h3 = _arms_digest(bad_arms)
    require(h1 != h3, "arms_digest did not detect change")

    # Order digest
    rows = [{"text": "hello"}, {"text": "world"}]
    o1 = _order_digest(rows)
    require(isinstance(o1, str) and len(o1) == 16, "order_digest format")

    rows2 = [{"text": "hello"}, {"text": "changed"}]
    o2 = _order_digest(rows2)
    require(o1 != o2, "order_digest did not detect change")
    return {"digest_ok": True}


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

    import tempfile
    tmp = tempfile.mkdtemp(prefix="weilan_attr0check_")

    run("arm_config_renorm_completeness_identity", check_arm_config)
    run("surface_metrics_tiny_fixture", check_surface_metrics_fixture)
    run("label_applicability_filtered_counting", check_label_applicability)
    run("baseline_fidelity_gate", check_fidelity_gate)
    run("report_phase_boundary", check_report_phase_boundary)
    run("attribution_hint_three_situations", check_attribution_hint)
    run("crossref_sealed_count_verification", lambda: check_crossref_sealed(tmp))
    run("checkpoint_identity_digest", check_checkpoint_identity)

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS (arm config / metrics / label filter / fidelity / phase / hint)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
