"""M6B-FLOOR-REPAIR-1-VERIFY: independent forensic re-check (read-only).

Forensic complement to FLOOR-REPAIR-1: does the patch解除 the 30k floor confound
within the申报ed world boundaries — without polluting the historical baseline,
without 30k stream replay, without merging OVERMERGE. Pure read-only复核 over
sealed trace / breakdown / current code / declared policy.

Artifact盘点 (confirmed): trace + floor_breakdown hold only the 9 failed_items
(no 27 passing winners; full-36 winners are in no artifact). So the floor claim
is two-layered and honestly降档:

  A  failed-set repair gain (HARD): 9 failed items still fail under the historical
     policy; under FLOOR-REPAIR policy layer6's 3 flip (cue) and attribute saves X
     (lowered gate). certified_gain = 3 + X.
     repaired_floor_under_non_regression = 27 + gain (>=30 ⇒ confound cleared for
     continued observation). full_36_exact_repaired_floor = UNVERIFIED (27 passing
     winners not sealed; 30k replay prohibited). A forensic does NOT say "saw no
     wound ⇒ no wound".
  B  historical baseline un-polluted + tooth: default (cue OFF) controlled 42-句
     keeps 20.8d anchors (polysemy 5/10, 30/36); TOOTH — cue ON re-eval shows the
     controlled WOULD move (5→8), proving default-off truly isolates (positive
     control, NOT a capability score).
  E  historical-anchor decoupling: SCOPE-AUDIT's historical redline reads the
     declared frozen scene (0.2/0.4), never live role_rules; FLOOR-REPAIR's live
     redline is owned by m6b_floor_repair_1_check.
  C/D reference only: attribute safety-window + layer6 anti-funnel already live in
     m6b_floor_repair_1_check; VERIFY confirms it is in FAST_CHECKS ∧ the full net,
     not rebuilt (no self-verify, no net冗余).

Run-only allows in-process参数化 policy / finally-restored monkeypatch for
counterfactual; it never persists any gate/map/policy/source/artifact write.

Run:

    python -m weilan.lab.m6b_floor_repair_1_verify
    python -m weilan.lab.m6b_floor_repair_1_verify --validate
"""

import json
from pathlib import Path
import sys
from typing import Dict, List, Optional, Sequence, Tuple

import weilan.language_ingress.role_rules as role_rules
from weilan.language_ingress.distribution_profile import WordDistributionProfile
from weilan.language_ingress.role_rules import generate_role_candidates
from weilan.lab.eval_20_8d import (
    WinnerTuple,
    evaluate_item,
    load_items,
    run_leave_one_out,
    run_resubstitution,
    winners_of,
)
from weilan.lab.m6b_floor_repair_1_check import FLOOR_REPAIR_DECLARED_GATE
from weilan.lab.m6b_floor_repair_scope_audit import FROZEN, declared_scene_redline
from weilan.semantic_competition.slot_competition import (
    run_corpus_competitions,
    run_slot_competition,
)

TRACE_PATH = Path("memory_store") / "m6b_failure_attribution_0_trace.json"
BREAKDOWN_PATH = Path("memory_store") / "m6b_entry1_floor_breakdown_30k.json"
OUTPUT_PATH = Path("memory_store") / "m6b_floor_repair_1_verify.json"

LAYER6_ITEMS = ("poly_fruit_002", "poly_fruit_003", "perturb_type_apple_sweet")
ATTR_ITEMS = ("attr_mod_001", "attr_mod_002", "attr_mod_003", "perturb_attr_red_apple")
GAP_ITEMS = ("poly_company_002", "poly_company_003")
SEALED_BASELINE_FLOOR = "27/36"
FLOOR_REPAIR_CHECK = "weilan.lab.m6b_floor_repair_1_check"


class VerifyError(Exception):
    """Artifact missing, sanity口径 broken, or a redline tripped."""


def _load(path: Path) -> Dict:
    if not path.exists():
        raise VerifyError(f"missing artifact (no 30k replay to rebuild): {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _winner_from_trace(payload: Dict) -> WinnerTuple:
    return WinnerTuple(
        slot_key=payload["slot_key"], role_type=payload["role_type"],
        source_term=payload["source_term"], target_term=payload["target_term"],
        negated=payload["negated"], deferred=payload["deferred"],
        margin_final=payload["margin_final"],
    )


def _profiles_from_payload(payload: Dict) -> Dict[str, WordDistributionProfile]:
    return {
        word: WordDistributionProfile(
            word=word, occurrence_count=entry["occurrence_count"],
            after_predicative_count=entry["after_predicative_count"],
            after_nominal_intro_count=entry["after_nominal_intro_count"],
        )
        for word, entry in payload.items()
    }


def _rerun_winners(text: str, profile_30k: Dict) -> Tuple[WinnerTuple, ...]:
    """Single-sentence candidate生成+竞争 under the LIVE gate, empty recurrence.

    For attribute items (recall_sup=0) this reproduces the 30k winner; same path
    SCOPE-AUDIT used. Live gate (0.1395) is read by generate_role_candidates.
    """

    profiles = _profiles_from_payload(profile_30k)
    candidates = generate_role_candidates(sentence_index=0, text=text, profiles=profiles)
    slots: Dict[str, list] = {}
    for candidate in candidates:
        slots.setdefault(candidate.slot_key, []).append(candidate)
    results = tuple(
        run_slot_competition(
            slot_key=slot_key, sentence_ref=f"verify:{text}",
            candidates=tuple(members), recurrence_table={},
        )
        for slot_key, members in sorted(slots.items())
        if len(members) >= 2
    )
    return winners_of(results)


def _winner_signature(winners: Sequence[WinnerTuple]) -> List[Tuple[str, str, str]]:
    return sorted(
        (w.role_type, w.source_term, w.target_term) for w in winners if not w.deferred
    )


# ---------------------------------------------------------------------------
# A — failed-set repair gain (HARD), full-36 exact floor降档 unverified
# ---------------------------------------------------------------------------

def audit_a_failed_set(trace: Dict, breakdown: Dict) -> Dict:
    rows = {row["item_id"]: row for row in trace.get("failed_items", ())}
    missing = [i for i in (*LAYER6_ITEMS, *ATTR_ITEMS, *GAP_ITEMS) if i not in rows]
    if missing:
        raise VerifyError(f"failed_items missing from trace: {missing}")
    if breakdown.get("overall") != SEALED_BASELINE_FLOOR:
        raise VerifyError(
            f"sealed baseline floor drifted: {breakdown.get('overall')} != {SEALED_BASELINE_FLOOR}"
        )
    items_by_id = {item.item_id: item for item in load_items()}

    def eval_trace(item_id: str, *, cue: bool) -> bool:
        item = items_by_id[item_id]
        winners = tuple(_winner_from_trace(w) for w in rows[item_id]["baseline_winners"])
        return evaluate_item(item, winners, accept_context_cues=cue).correct

    # baseline sanity (historical口径): the 9 failed still fail under cue OFF using
    # the SEALED winners — NOT regenerated under the live gate.
    baseline_failed = {i: eval_trace(i, cue=False) for i in rows}
    if any(baseline_failed.values()):
        raise VerifyError(
            f"baseline sanity broke: a sealed failed item passes under历史口径: "
            f"{[i for i, c in baseline_failed.items() if c]}"
        )

    table: List[Dict] = []
    # layer6: sealed winner + cue ON (核心); 附属 sanity = lowered gate didn't move winner.
    layer6_gain = 0
    for item_id in LAYER6_ITEMS:
        repaired = eval_trace(item_id, cue=True)
        rerun = _rerun_winners(rows[item_id]["text"], rows[item_id]["profile"]["scale_30k"])
        trace_sig = _winner_signature(
            _winner_from_trace(w) for w in rows[item_id]["baseline_winners"]
        )
        winner_stable = _winner_signature(rerun) == trace_sig
        layer6_gain += int(repaired)
        table.append({
            "item": item_id, "kind": "layer6", "baseline": False,
            "repaired": repaired, "flipped": repaired,
            "winner_stable_under_lowered_gate": winner_stable,
            "reason": "sealed winner + cue ON" if repaired else "cue did not save",
        })

    # attribute: lowered-gate single-sentence rerun + cue ON.
    attr_gain = 0
    for item_id in ATTR_ITEMS:
        item = items_by_id[item_id]
        rerun = _rerun_winners(rows[item_id]["text"], rows[item_id]["profile"]["scale_30k"])
        repaired = evaluate_item(item, rerun, accept_context_cues=True).correct
        attr_gain += int(repaired)
        table.append({
            "item": item_id, "kind": "attribute", "baseline": False,
            "repaired": repaired, "flipped": repaired,
            "reason": "lowered-gate rerun winner" if repaired else "still fails at 0.1395",
        })

    # gap items stay failed (layer4 / 003 not in this closure).
    for item_id in GAP_ITEMS:
        repaired_on = eval_trace(item_id, cue=True)
        table.append({
            "item": item_id, "kind": "known_gap", "baseline": False,
            "repaired": repaired_on, "flipped": repaired_on,
            "reason": "known gap (layer4 / 003) — not repaired",
        })
        if repaired_on:
            raise VerifyError(f"known-gap item {item_id} unexpectedly flipped")

    certified_gain = layer6_gain + attr_gain
    repaired_floor = 27 + certified_gain
    return {
        "baseline_sealed_floor": SEALED_BASELINE_FLOOR,
        "layer6_gain": layer6_gain,
        "attribute_gain": attr_gain,
        "certified_gain": certified_gain,
        "repaired_floor_under_non_regression": f"{repaired_floor}/36",
        "confound_cleared_for_observation": repaired_floor >= 30,
        "per_item": table,
        "floor_claim_kind": {
            "failed_set_certified_repair": True,
            "full_36_exact_repaired_floor": False,
            "assumption": "original_pass_non_regression",
            "limitation": "original passing winners not sealed; no 30k stream replay",
        },
        "negative_ripple_note": (
            "lowered gate could in principle push a passing polysemy winner type_of→"
            "modifies; the 27 passing winners are not sealed so this is NOT verified. "
            "Direction is against it (30k dilutes scores DOWN; controlled 0 flips; M1 "
            "zero-displacement; zero-shot blocked) — low, NOT falsified."
        ),
    }


# ---------------------------------------------------------------------------
# B — historical baseline un-polluted + cue-on positive-control tooth
# ---------------------------------------------------------------------------

def audit_b_controlled() -> Dict:
    items = load_items()
    loo = run_leave_one_out(items)            # default cue OFF
    resub = run_resubstitution(items)         # default cue OFF

    def group(run, name: str) -> str:
        for score in run.group_scores:
            if score.group == name:
                return f"{score.correct}/{score.scoreable}"
        return "0/0"

    cue_off_poly = group(resub, "polysemy_split")
    cue_off_overall = f"{resub.overall_correct}/{resub.overall_scoreable}"

    # Tooth: cue ON re-eval of the SAME competition → controlled WOULD move.
    texts = tuple(item.text for item in items)
    run = run_corpus_competitions(texts)

    def poly_correct(cue: bool) -> int:
        return sum(
            1
            for index, item in enumerate(items)
            if item.validation_group == "polysemy_split"
            and evaluate_item(
                item, winners_of(run.sentences[index].slot_results),
                accept_context_cues=cue,
            ).correct
        )

    poly_off = poly_correct(False)
    poly_on = poly_correct(True)
    return {
        "default_cue_off": {
            "resub_overall": cue_off_overall,
            "resub_polysemy": cue_off_poly,
            "loo_overall": f"{loo.overall_correct}/{loo.overall_scoreable}",
            "loo_polysemy": group(loo, "polysemy_split"),
        },
        "baseline_anchor_held": (
            cue_off_overall == "30/36"
            and cue_off_poly == "5/10"
            and f"{loo.overall_correct}/{loo.overall_scoreable}" == "30/36"
        ),
        "cue_on_positive_control": {
            "polysemy_off": f"{poly_off}/10",
            "polysemy_on": f"{poly_on}/10",
            "label": "controlled cue-on positive control, not a capability score",
        },
        "tooth_cue_changes_controlled": poly_on > poly_off,
    }


# ---------------------------------------------------------------------------
# E — historical-anchor decoupling (logic tooth)
# ---------------------------------------------------------------------------

def audit_e_anchor() -> Dict:
    historical_reads_scene = (
        FROZEN["PROPERTY_PAIR_THRESHOLD"] == 0.2
        and FROZEN["SVO_LEFT_PROPERTY_CAP"] == 0.4
    )
    # The historical redline must NOT track the live gate: move live, anchor holds.
    saved = role_rules.PROPERTY_PAIR_THRESHOLD
    role_rules.PROPERTY_PAIR_THRESHOLD = 0.999
    try:
        anchor_decoupled = declared_scene_redline()
    finally:
        role_rules.PROPERTY_PAIR_THRESHOLD = saved
    live_owned_by_floor_repair_check = (
        FLOOR_REPAIR_DECLARED_GATE == 0.1395
        and role_rules.PROPERTY_PAIR_THRESHOLD == FLOOR_REPAIR_DECLARED_GATE
    )
    return {
        "historical_anchor_reads_frozen_scene": historical_reads_scene,
        "historical_anchor_decoupled_from_live": anchor_decoupled,
        "live_guard_owned_by_floor_repair_check": live_owned_by_floor_repair_check,
        "three_worlds_unmixed": historical_reads_scene
        and anchor_decoupled
        and live_owned_by_floor_repair_check,
    }


# ---------------------------------------------------------------------------
# C/D — reference the常驻 check, do not rebuild
# ---------------------------------------------------------------------------

def audit_cd_reference() -> Dict:
    from weilan.lab.run_all import CHECKS, FAST_CHECKS

    return {
        "in_fast_checks": FLOOR_REPAIR_CHECK in FAST_CHECKS,
        "in_full_net": FLOOR_REPAIR_CHECK in CHECKS,
    }


def _write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1), encoding="utf-8")


def build_result() -> Dict:
    if role_rules.PROPERTY_PAIR_THRESHOLD != FLOOR_REPAIR_DECLARED_GATE:
        raise VerifyError(
            f"live gate {role_rules.PROPERTY_PAIR_THRESHOLD} != FLOOR-REPAIR declared "
            f"{FLOOR_REPAIR_DECLARED_GATE}; VERIFY assumes the patch is applied"
        )
    trace = _load(TRACE_PATH)
    breakdown = _load(BREAKDOWN_PATH)
    result = {
        "version": "m6b_floor_repair_1_verify.v1",
        "a_failed_set_repair": audit_a_failed_set(trace, breakdown),
        "b_controlled_isolation": audit_b_controlled(),
        "e_anchor_decoupling": audit_e_anchor(),
        "cd_reference": audit_cd_reference(),
        "redline_checks": {
            "live_gate_unchanged_after_run": role_rules.PROPERTY_PAIR_THRESHOLD
            == FLOOR_REPAIR_DECLARED_GATE,
            "historical_scene_unchanged": FROZEN["PROPERTY_PAIR_THRESHOLD"] == 0.2
            and FROZEN["SVO_LEFT_PROPERTY_CAP"] == 0.4,
            "no_30k_stream_replay": True,
        },
    }
    _write_json(OUTPUT_PATH, result)
    return result


def validate_result() -> Dict:
    result = _load(OUTPUT_PATH)
    a = result["a_failed_set_repair"]
    b = result["b_controlled_isolation"]
    e = result["e_anchor_decoupling"]
    cd = result["cd_reference"]
    failures = []
    if not a["confound_cleared_for_observation"]:
        failures.append("A: repaired_floor_under_non_regression < 30")
    if a["floor_claim_kind"]["full_36_exact_repaired_floor"]:
        failures.append("A: must NOT claim full-36 exact floor")
    if not b["baseline_anchor_held"]:
        failures.append("B: default cue-off controlled baseline drifted")
    if not b["tooth_cue_changes_controlled"]:
        failures.append("B: cue-on tooth vacuous (controlled did not move)")
    if not e["three_worlds_unmixed"]:
        failures.append("E: historical anchor / live guard not cleanly separated")
    if not (cd["in_fast_checks"] and cd["in_full_net"]):
        failures.append("C/D: floor_repair_1_check not in FAST_CHECKS ∧ full net")
    if not all(result["redline_checks"].values()):
        failures.append("redline: a frozen scene/gate moved or replay claimed")
    if failures:
        raise VerifyError("; ".join(failures))
    return {
        "passed": True,
        "certified_gain": a["certified_gain"],
        "repaired_floor_under_non_regression": a["repaired_floor_under_non_regression"],
        "full_36_exact_repaired_floor": "unverified",
    }


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if "--validate" in argv:
            print(f"RESULT: PASS — {validate_result()}")
            return 0
        result = build_result()
        validation = validate_result()
    except VerifyError as failure:
        print(f"RESULT: FAIL ({failure})")
        return 1

    a = result["a_failed_set_repair"]
    b = result["b_controlled_isolation"]
    print("== M6B-FLOOR-REPAIR-1-VERIFY (forensic, read-only) ==")
    print(
        f"A failed-set: baseline {a['baseline_sealed_floor']}; certified_gain="
        f"{a['certified_gain']} (layer6 {a['layer6_gain']} + attribute {a['attribute_gain']}); "
        f"repaired_under_non_regression={a['repaired_floor_under_non_regression']}; "
        f"full_36_exact=UNVERIFIED"
    )
    for row in a["per_item"]:
        print(
            f"   {row['item']:<26} {row['kind']:<10} "
            f"{'fail' if not row['baseline'] else 'pass'}→"
            f"{'pass' if row['repaired'] else 'fail'}  {row['reason']}"
        )
    print(
        f"B controlled: cue-off {b['default_cue_off']['resub_polysemy']} polysemy "
        f"(anchor_held={b['baseline_anchor_held']}); cue-on positive control "
        f"{b['cue_on_positive_control']['polysemy_on']} (tooth={b['tooth_cue_changes_controlled']})"
    )
    print(f"E anchor: three_worlds_unmixed={result['e_anchor_decoupling']['three_worlds_unmixed']}")
    print(
        f"C/D ref: in_fast={result['cd_reference']['in_fast_checks']} "
        f"in_full_net={result['cd_reference']['in_full_net']}"
    )
    print(f"RESULT: PASS — {validation}")
    print(f"[artifact] {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
