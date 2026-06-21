"""M6B-FLOOR-REPAIR-SCOPE-AUDIT-1: two thin audits, no stream replay, no fix.

This module decides the *scope* of a future FLOOR-REPAIR — which floor misses
should be repaired and which should NOT be touched at the candidate-rule layer.
It changes nothing on the signal side. It never replays the 30k stream: it
consumes the M6B-FAILURE-ATTRIBUTION-0 trace (which already captured the 30k
candidate lists, 30k/10k profiles and per-item intervention facts) plus, for
the deathline judgment only, the controlled M1 exam pipeline.

Two audits (spec: specs/M6B_floor_repair_scope_audit_design.md):

  A. layer6 scorer-coverage audit — confirm the three layer6 misses are
     "system already closed the correct winner, scorer map just lacks the head"
     from the existing trace facts. This module only AUDITS; it does not补 map.

  B. attribute static-gate recurrence audit — the core split: was the
     `attr:红:苹果` modifies candidate NOT generated (front gate) or generated
     but out-competed? The trace already shows "not generated"
     (scorer_compatible_candidate_present=false). The NEW work is the deathline
     judgment: is there a fix that restores the miss WITHOUT moving M1?

The deathline judgment is two-layered (no "theoretically fixable" free pass):
  1. candidate_fix_hypothesis: the minimal non-M1 candidate fix is to lower the
     prenominal word-pair gate PROPERTY_PAIR_THRESHOLD just enough to let 红's
     diluted 30k property_score back through.
  2. m1_zero_displacement_check: actually run that lowered gate (lab monkeypatch,
     restored in finally) through (a) the 红苹果 candidate generation under the
     real 30k profiles, and (b) the real M1 exam, and read whether M1 moved.

A non-M1 fix that survives the M1 check downgrades the verdict away from
`triggered`. But the only such fix is a gate魔数 lowering — exactly the治标 path
PROFILE-DRIFT-1 rejected (红 keeps diluting, so it re-breaks at larger scale),
which this module records so the user, not this probe, owns that trade-off.

Run:

    python -m weilan.lab.m6b_floor_repair_scope_audit
    python -m weilan.lab.m6b_floor_repair_scope_audit --validate
"""

import json
from pathlib import Path
import sys
from typing import Dict, List, Optional, Sequence, Tuple

import weilan.language_ingress.role_rules as role_rules
from weilan.language_ingress.distribution_profile import WordDistributionProfile
from weilan.language_ingress.role_rules import generate_role_candidates
from weilan.lab.eval_20_8d import evaluate_item, load_items, winners_of
from weilan.lab.generalization_m1_check import (
    load_corpus_texts,
    load_probe,
    run_condition,
)
from weilan.semantic_competition.slot_competition import run_slot_competition

TRACE_PATH = Path("memory_store") / "m6b_failure_attribution_0_trace.json"
OUTPUT_PATH = Path("memory_store") / "m6b_floor_repair_scope_audit.json"

LAYER6_ITEMS = ("poly_fruit_002", "poly_fruit_003", "perturb_type_apple_sweet")
ATTR_ITEMS = (
    "attr_mod_001",
    "attr_mod_002",
    "attr_mod_003",
    "perturb_attr_red_apple",
)
LAYER4_ITEM = "poly_company_002"
PRENOMINAL_SUBJECT = "红"

# Historical declared scene: the gate/cap SCOPE-AUDIT ran under (gate=0.2,
# cap=0.4). After M6B-FLOOR-REPAIR-1 legitimately lowered the LIVE gate, this is a
# HISTORICAL fact, decoupled from live role_rules — see declared_scene_redline().
# threshold_redline() below stays LIVE-coupled for the organ's own manual-run
# monkeypatch-restore self-check; the fast-tier check uses declared_scene_redline.
FROZEN = {
    "PROPERTY_PAIR_THRESHOLD": 0.2,
    "SVO_LEFT_PROPERTY_CAP": 0.4,
}


class ScopeAuditError(Exception):
    """The frozen scene or a declared judgment is invalid."""


def _load(path: Path) -> Dict:
    if not path.exists():
        raise ScopeAuditError(f"missing artifact: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1), encoding="utf-8")


def threshold_redline() -> bool:
    """LIVE-coupled: gate/cap still at the declared scene. Used by this organ's
    own manual-run self-check (monkeypatch then restore). NOT for the fast tier
    after FLOOR-REPAIR-1 lowered the live gate — use declared_scene_redline there.
    """
    return (
        role_rules.PROPERTY_PAIR_THRESHOLD == FROZEN["PROPERTY_PAIR_THRESHOLD"]
        and role_rules.SVO_LEFT_PROPERTY_CAP == FROZEN["SVO_LEFT_PROPERTY_CAP"]
    )


def declared_scene_redline() -> bool:
    """Historical anchor, DECOUPLED from live role_rules (M6B-FLOOR-REPAIR-1).

    SCOPE-AUDIT ran under the declared frozen scene gate=0.2 / cap=0.4 — a
    historical fact the fast-tier check keeps proving. This is NOT "the live gate
    must still be 0.2": FLOOR-REPAIR-1 lowered it legitimately, and its own check
    (m6b_floor_repair_1_check) guards the live value. Old bridge's sealed plaque
    stays in the archive; the new bridge's load sign hangs at the new bridge
    (评测世界分层). Tampering the declared scene itself → caught.
    """
    return (
        FROZEN["PROPERTY_PAIR_THRESHOLD"] == 0.2
        and FROZEN["SVO_LEFT_PROPERTY_CAP"] == 0.4
    )


def _trace_rows(trace: Dict) -> Dict[str, Dict]:
    return {row["item_id"]: row for row in trace.get("failed_items", ())}


def _property_score(payload: Dict, word: str) -> Optional[float]:
    entry = payload.get(word)
    if not entry or not entry.get("occurrence_count"):
        return None
    return entry["after_predicative_count"] / entry["occurrence_count"]


def _profiles_from_payload(payload: Dict) -> Dict[str, WordDistributionProfile]:
    """Rebuild profile objects from the trace payload — same fields, same公式.

    No substring搜索, no recomputation: these are exactly the runtime 30k
    profile counts the failure-attribution stream measured for this sentence.
    """

    return {
        word: WordDistributionProfile(
            word=word,
            occurrence_count=entry["occurrence_count"],
            after_predicative_count=entry["after_predicative_count"],
            after_nominal_intro_count=entry["after_nominal_intro_count"],
        )
        for word, entry in payload.items()
    }


# ---------------------------------------------------------------------------
# Audit A — layer6 scorer coverage
# ---------------------------------------------------------------------------

def audit_layer6(rows: Dict[str, Dict]) -> Dict:
    """Confirm each layer6 item is closed-winner + coverage-only from trace facts.

    This module only audits;補 scorer map is a later FLOOR-REPAIR step and must
    then prove the four conditions per item (winner closed / direction correct /
    head from system evidence / scorer merely lacks a synonym head).
    """

    items: Dict[str, Dict] = {}
    for item_id in LAYER6_ITEMS:
        row = rows.get(item_id)
        if row is None:
            items[item_id] = {"confirmed": False, "reason": "absent from trace"}
            continue
        facts = row.get("intervention_facts", {})
        conditions = {
            "closed_winner_present": facts.get("closed_winner_present") is True,
            "winner_uses_unmapped_head": facts.get("winner_uses_unmapped_head") is True,
            "coverage_only_restored": facts.get("coverage_only_restored") is True,
            "type_evidence_correct": facts.get("type_evidence_correct") is True,
            "coverage_changed_candidates_false": facts.get("coverage_changed_candidates") is False,
            "coverage_changed_winner_false": facts.get("coverage_changed_winner") is False,
            "coverage_changed_topology_false": facts.get("coverage_changed_topology") is False,
        }
        confirmed = all(conditions.values())
        items[item_id] = {
            "confirmed": confirmed,
            "conditions": conditions,
            "reason": (
                "closed winner present, restored by coverage alone, topology/"
                "candidates/winner unchanged"
                if confirmed
                else "layer6 not established from trace facts"
            ),
            # The four obligations a future map補 must discharge (not done here).
            "future_patch_obligations": [
                "winner already closed",
                "direction correct",
                "head from system winner / type evidence",
                "scorer only lacks a synonym head (no判据放宽, no洗分)",
            ],
        }
    return {
        "confirmed_ids": [i for i, v in items.items() if v["confirmed"]],
        "items": items,
        "patch_applied": False,
    }


# ---------------------------------------------------------------------------
# Audit B — attribute static-gate recurrence + deathline
# ---------------------------------------------------------------------------

def _attr_split_from_trace(rows: Dict[str, Dict]) -> Dict:
    """For each attribute miss: candidate未生成 (front gate) vs 生成后输 (weight)."""

    items: Dict[str, Dict] = {}
    for item_id in ATTR_ITEMS:
        row = rows.get(item_id)
        if row is None:
            items[item_id] = {"split": "absent", "reason": "absent from trace"}
            continue
        facts = row.get("intervention_facts", {})
        candidate_present = facts.get("scorer_compatible_candidate_present")
        bypass_restored = facts.get("candidate_bypass_only_restored")
        override_restored = facts.get("competition_override_only_restored")
        if candidate_present is False:
            split = "not_generated_front_gate"
        elif candidate_present is True and override_restored:
            split = "generated_but_out_competed"
        else:
            split = "inconclusive"
        # Read the gate the miss tripped on, from the 30k profile.
        profile_30k = (row.get("profile", {}) or {}).get("scale_30k", {})
        red = _property_score(profile_30k, PRENOMINAL_SUBJECT)
        items[item_id] = {
            "split": split,
            "scorer_compatible_candidate_present": candidate_present,
            "candidate_bypass_only_restored": bypass_restored,
            "subject_30k_property_score": red,
            "below_word_pair_gate": (
                red is not None and red < FROZEN["PROPERTY_PAIR_THRESHOLD"]
            ),
            "reason": {
                "not_generated_front_gate": (
                    "scorer-compatible candidate absent; bypass restores → "
                    "static gate killed the candidate before competition"
                ),
                "generated_but_out_competed": (
                    "candidate existed; winner override restores → advantage weight"
                ),
                "inconclusive": "neither front-gate nor weight cleanly established",
            }[split],
        }
    return items


def m1_zero_displacement_check(
    rows: Dict[str, Dict],
) -> Dict:
    """Run the minimal non-M1 candidate fix and measure whether M1 moves.

    Hypothesis: lower PROPERTY_PAIR_THRESHOLD to 红's diluted 30k property_score
    so the prenominal modifies candidate regenerates. The check has two arms,
    both under the SAME lowered gate (lab monkeypatch, restored in finally):

      arm_restore: does 红苹果 recover under the real 30k profiles?
      arm_m1     : does the real M1 exam move (esp. zero-shot prenominal 0/4)?

    A fix counts as "不动 M1" only if arm_m1 shows no displacement (ChatGPT
    point 2: candidate_fix_hypothesis must pass m1_zero_displacement_check).
    """

    anchor = rows.get("attr_mod_001")
    if anchor is None:
        raise ScopeAuditError("attr_mod_001 absent; cannot anchor deathline check")
    profile_30k = (anchor.get("profile", {}) or {}).get("scale_30k", {})
    red = _property_score(profile_30k, PRENOMINAL_SUBJECT)
    if red is None:
        raise ScopeAuditError("30k property_score for subject missing from trace")
    # Minimal lowering that lets 红 (diluted) back through the prenominal gate:
    # the gate equals 红's exact 30k property_score (same 6/43 float the rule
    # reads), so `x_property >= gate` holds while a zero-shot word (score 0) is
    # still blocked. NO round() — rounding would nudge the gate above 红's score.
    gate_hypothesis = red
    anchor_text = anchor["text"]
    anchor_item = next(i for i in load_items() if i.item_id == "attr_mod_001")
    profiles_30k = _profiles_from_payload(profile_30k)

    # Baseline (frozen gate) M1 + 红苹果, then lowered gate, comparing both.
    probe_items = load_probe()
    corpus_texts = load_corpus_texts()

    def _red_apple_restored() -> Tuple[bool, List]:
        candidates = generate_role_candidates(
            sentence_index=0, text=anchor_text, profiles=profiles_30k
        )
        slots: Dict[str, list] = {}
        for candidate in candidates:
            slots.setdefault(candidate.slot_key, []).append(candidate)
        results = tuple(
            run_slot_competition(
                slot_key=slot_key,
                sentence_ref=f"scope_audit:attr_mod_001:{anchor_text}",
                candidates=tuple(members),
                recurrence_table={},
            )
            for slot_key, members in sorted(slots.items())
            if len(members) >= 2
        )
        winners = winners_of(results)
        return evaluate_item(anchor_item, winners).correct, [
            c.role_type for c in candidates if c.source_term == PRENOMINAL_SUBJECT
        ]

    def _m1_measure() -> Dict[str, str]:
        strict = run_condition("strict", probe_items, corpus_texts)
        few_shot = run_condition("few_shot", probe_items, corpus_texts)
        return {
            "marker_strict": f"{strict['marker_correct']}/{strict['marker_total']}",
            "profile_strict": f"{strict['profile_correct']}/{strict['profile_total']}",
            "profile_few_shot": (
                f"{few_shot['profile_correct']}/{few_shot['profile_total']}"
            ),
        }

    saved = role_rules.PROPERTY_PAIR_THRESHOLD
    try:
        # Frozen-gate baseline.
        base_restore, base_red_roles = _red_apple_restored()
        base_m1 = _m1_measure()
        # Lowered-gate counterfactual.
        role_rules.PROPERTY_PAIR_THRESHOLD = gate_hypothesis
        low_restore, low_red_roles = _red_apple_restored()
        low_m1 = _m1_measure()
    finally:
        role_rules.PROPERTY_PAIR_THRESHOLD = saved

    if not threshold_redline():
        raise ScopeAuditError("gate not restored after counterfactual")

    m1_moved = base_m1 != low_m1
    restored_by_gate = bool(low_restore and not base_restore)
    non_m1_fix_exists = bool(restored_by_gate and not m1_moved)
    return {
        "candidate_fix_hypothesis": (
            "lower PROPERTY_PAIR_THRESHOLD to 红's 30k property_score so the "
            "prenominal modifies candidate regenerates"
        ),
        "gate_hypothesis": gate_hypothesis,
        "frozen_gate": saved,
        "subject_30k_property_score": red,
        "arm_restore": {
            "frozen_gate_restored": base_restore,
            "lowered_gate_restored": low_restore,
            "restored_only_by_lowering": restored_by_gate,
            "subject_roles_frozen": base_red_roles,
            "subject_roles_lowered": low_red_roles,
        },
        "arm_m1": {
            "frozen": base_m1,
            "lowered": low_m1,
            "m1_zero_shot_moved": m1_moved,
        },
        "non_m1_fix_exists": non_m1_fix_exists,
        "fix_is_treatment_only": non_m1_fix_exists,  # gate魔数 → 红 keeps diluting
        "treatment_caveat": (
            "the only non-M1 fix is a gate魔数 lowering PROFILE-DRIFT-1 rejected; "
            "红's property_score keeps diluting in real corpus, so it re-breaks at "
            "larger scale. Root fix (local context generates the candidate) does "
            "move M1."
        ),
    }


def decide_attribute_verdict(split_items: Dict, m1_check: Dict) -> Tuple[str, str]:
    """triggered / candidate / weight_fixable / inconclusive (spec §6)."""

    front_gate = [
        i for i, v in split_items.items() if v.get("split") == "not_generated_front_gate"
    ]
    out_competed = [
        i for i, v in split_items.items() if v.get("split") == "generated_but_out_competed"
    ]
    if not front_gate and out_competed:
        return (
            "competition_weight_fixable",
            "attribute misses are candidate-present/out-competed (weight layer)",
        )
    if not front_gate:
        return "inconclusive", "attribute split not cleanly established"
    # Front-gate misses confirmed → deathline turns on the M1 check.
    if m1_check["non_m1_fix_exists"]:
        return (
            "competition_weight_fixable",
            "front-gate miss, but a gate-lowering fix restores 红苹果 without "
            "moving M1 (治标: re-breaks as 红 dilutes; root fix touches M1)",
        )
    if m1_check["arm_restore"]["restored_only_by_lowering"] and m1_check["arm_m1"][
        "m1_zero_shot_moved"
    ]:
        return (
            "static_gate_deathline_triggered",
            "front-gate miss; the only candidate fix (lower gate) moves M1 → "
            "upload to architecture/self-regulation layer",
        )
    return (
        "static_gate_deathline_candidate",
        "front-gate miss confirmed; no过-check non-M1 fix found, but无穷尽证明 — "
        "high suspicion, not宣判",
    )


def build_result() -> Dict:
    trace = _load(TRACE_PATH)
    rows = _trace_rows(trace)
    layer6 = audit_layer6(rows)
    split_items = _attr_split_from_trace(rows)
    m1_check = m1_zero_displacement_check(rows)
    attr_verdict, attr_reason = decide_attribute_verdict(split_items, m1_check)

    attribute_in_floor_repair = attr_verdict == "competition_weight_fixable"
    floor_repair_scope = {
        "layer6_confirmed": layer6["confirmed_ids"],
        "layer4_in_scope": [LAYER4_ITEM],
        "attribute_layer1": {
            "verdict": attr_verdict,
            "reason": attr_reason,
            "in_floor_repair": attribute_in_floor_repair,
            "split": {i: v["split"] for i, v in split_items.items()},
        },
    }
    result = {
        "version": "m6b_floor_repair_scope_audit.v1",
        "source_trace": str(TRACE_PATH),
        "frozen_constants": {
            "PROPERTY_PAIR_THRESHOLD": role_rules.PROPERTY_PAIR_THRESHOLD,
            "SVO_LEFT_PROPERTY_CAP": role_rules.SVO_LEFT_PROPERTY_CAP,
        },
        "audit_a_layer6": layer6,
        "audit_b_attribute": {
            "split": split_items,
            "m1_zero_displacement_check": m1_check,
        },
        "floor_repair_scope": floor_repair_scope,
        "redline_checks": {
            "thresholds_untampered_after_run": threshold_redline(),
            "no_stream_replay": True,
            "no_signal_side_write": True,
            "no_scorer_map_patch": not layer6["patch_applied"],
        },
    }
    _write_json(OUTPUT_PATH, result)
    return result


def validate_result() -> Dict:
    result = _load(OUTPUT_PATH)
    if not all(result["redline_checks"].values()):
        raise ScopeAuditError("one or more redline checks failed")
    allowed = {
        "static_gate_deathline_triggered",
        "static_gate_deathline_candidate",
        "competition_weight_fixable",
        "inconclusive",
    }
    verdict = result["floor_repair_scope"]["attribute_layer1"]["verdict"]
    if verdict not in allowed:
        raise ScopeAuditError(f"invalid attribute verdict: {verdict}")
    return {
        "passed": True,
        "attribute_verdict": verdict,
        "layer6_confirmed": result["floor_repair_scope"]["layer6_confirmed"],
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
    except ScopeAuditError as failure:
        print(f"RESULT: FAIL ({failure})")
        return 1

    scope = result["floor_repair_scope"]
    attr = scope["attribute_layer1"]
    print("== M6B FLOOR-REPAIR scope audit ==")
    print(f"layer6 confirmed (coverage): {scope['layer6_confirmed']}")
    print(f"layer4 in scope: {scope['layer4_in_scope']}")
    print(f"attribute split: {attr['split']}")
    m1 = result["audit_b_attribute"]["m1_zero_displacement_check"]
    print(
        f"deathline check: 红 30k property_score={m1['subject_30k_property_score']:.4f}; "
        f"gate {m1['frozen_gate']}→{m1['gate_hypothesis']:.6f}; "
        f"红苹果 restored_only_by_lowering={m1['arm_restore']['restored_only_by_lowering']}; "
        f"M1 frozen={m1['arm_m1']['frozen']} lowered={m1['arm_m1']['lowered']} "
        f"moved={m1['arm_m1']['m1_zero_shot_moved']}"
    )
    print(f"attribute verdict: {attr['verdict']}")
    print(f"  reason: {attr['reason']}")
    print(f"  in_floor_repair: {attr['in_floor_repair']}")
    print(f"RESULT: PASS — {validation}")
    print(f"[artifact] {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
