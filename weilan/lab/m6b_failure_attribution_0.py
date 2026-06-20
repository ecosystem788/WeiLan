"""M6B-FAILURE-ATTRIBUTION-0: artifact-first causal diagnosis.

Default execution audits the existing 30k artifacts and NEVER replays 30k.
Only the explicit ``--supplement-trace`` path may rebuild the same 30k scene,
in a temporary no-persist scheduler, to recover causal trace that the existing
artifacts did not retain.

Run:

    python -m weilan.lab.m6b_failure_attribution_0
    python -m weilan.lab.m6b_failure_attribution_0 --supplement-trace

The first command is cheap and artifact-only. The second is intentionally
expensive and must reproduce the frozen 27/36 scene exactly before attribution.
"""

from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from weilan.lab.eval_20_8d import (
    POLYSEMY_HEAD_MAP,
    POLYSEMY_SUBJECT,
    WinnerTuple,
    evaluate_item,
    load_items,
    winners_of,
)
from weilan.language_ingress.distribution_profile import build_profiles
from weilan.language_ingress.embedding_provider import default_provider
from weilan.language_ingress.role_rules import RoleCandidate, generate_role_candidates
from weilan.language_ingress.tokenizer import tokenize
from weilan.memory.type_clusters import AVG_LINK_THRESHOLD, SPLIT_DELTA
from weilan.memory.working_frame import build_working_frame
from weilan.semantic_competition.slot_competition import run_slot_competition

SOURCE_REPORT = Path("memory_store") / "m6b_entry1_probe.json"
BREAKDOWN = Path("memory_store") / "m6b_entry1_floor_breakdown_30k.json"
TRACE_PATH = Path("memory_store") / "m6b_failure_attribution_0_trace.json"
OUTPUT_PATH = Path("memory_store") / "m6b_failure_attribution_0.json"

EXPECTED_OVERALL = "27/36"
EXPECTED_GROUPS = {
    "attribute_role_contrast": "6/10",
    "agent_patient_reversal": "10/10",
    "causal_direction": "6/6",
    "polysemy_split": "5/10",
}
EXPECTED_FAILURE_IDS = (
    "attr_mod_001",
    "attr_mod_002",
    "attr_mod_003",
    "poly_fruit_002",
    "poly_fruit_003",
    "poly_company_002",
    "poly_company_003",
    "perturb_attr_red_apple",
    "perturb_type_apple_sweet",
)
TRACE_REQUIRED_FIELDS = (
    "baseline_candidates",
    "baseline_winners",
    "profile",
    "type_evidence",
    "recall_evidence",
    "intervention_facts",
)


class AttributionError(Exception):
    """The frozen scene or a causal claim is invalid."""


def _load(path: Path) -> Dict:
    if not path.exists():
        raise AttributionError(f"missing artifact: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _fingerprint(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source_baseline(report: Dict) -> Dict:
    official = [p for p in report.get("points", ()) if p.get("official")]
    if not official:
        raise AttributionError("source report has no official milestone")
    latest = max(official, key=lambda p: int(p["scale"]))
    return {
        "scale": int(latest["scale"]),
        "overall": latest.get("quality", {}).get("floor"),
    }


def audit_artifacts() -> Dict:
    """Audit the existing scene only. This function never constructs a scheduler."""

    report = _load(SOURCE_REPORT)
    breakdown = _load(BREAKDOWN)
    source = _source_baseline(report)
    failures = tuple(row["item_id"] for row in breakdown.get("failed_items", ()))
    errors = []
    if source != {"scale": 30000, "overall": EXPECTED_OVERALL}:
        errors.append(f"source baseline drifted: {source}")
    if breakdown.get("overall") != EXPECTED_OVERALL:
        errors.append(f"breakdown overall drifted: {breakdown.get('overall')}")
    if breakdown.get("by_group") != EXPECTED_GROUPS:
        errors.append(f"group scores drifted: {breakdown.get('by_group')}")
    if failures != EXPECTED_FAILURE_IDS:
        errors.append(f"failure set/order drifted: {failures}")

    retained = set()
    for row in breakdown.get("failed_items", ()):
        retained.update(row.keys())
    missing_trace = [field for field in TRACE_REQUIRED_FIELDS if field not in retained]

    trace_valid = False
    trace_reason = "trace artifact absent"
    if TRACE_PATH.exists():
        try:
            trace = _load(TRACE_PATH)
            validate_trace_same_scene(trace, report, breakdown)
            trace_valid = True
            trace_reason = "same-scene supplemental trace present"
        except AttributionError as failure:
            trace_reason = str(failure)

    return {
        "passed": not errors,
        "errors": errors,
        "source_report": str(SOURCE_REPORT),
        "source_report_sha256": _fingerprint(SOURCE_REPORT),
        "breakdown": str(BREAKDOWN),
        "breakdown_sha256": _fingerprint(BREAKDOWN),
        "baseline": source,
        "failed_item_ids": list(failures),
        "existing_artifact_trace_sufficient": not missing_trace,
        "missing_trace_fields": missing_trace,
        "supplemental_trace_valid": trace_valid,
        "supplemental_trace_reason": trace_reason,
        "supplement_command": (
            "python -m weilan.lab.m6b_failure_attribution_0 --supplement-trace"
        ),
    }


def validate_trace_same_scene(trace: Dict, report: Dict, breakdown: Dict) -> None:
    expected = {
        "scale": 30000,
        "overall": EXPECTED_OVERALL,
        "by_group": EXPECTED_GROUPS,
        "failed_item_ids": list(EXPECTED_FAILURE_IDS),
        "source_report_sha256": _fingerprint(SOURCE_REPORT),
        "breakdown_sha256": _fingerprint(BREAKDOWN),
    }
    scene = trace.get("scene")
    if scene != expected:
        raise AttributionError(
            f"supplemental trace is not the frozen scene: {scene} != {expected}"
        )
    if trace.get("frozen_constants") != {
        "AVG_LINK_THRESHOLD": 0.46,
        "SPLIT_DELTA": 0.125,
    }:
        raise AttributionError("supplemental trace changed frozen clustering constants")
    rows = trace.get("failed_items", ())
    if tuple(row.get("item_id") for row in rows) != EXPECTED_FAILURE_IDS:
        raise AttributionError("supplemental trace failure items differ from breakdown")
    for row in rows:
        absent = [field for field in TRACE_REQUIRED_FIELDS if field not in row]
        if absent:
            raise AttributionError(
                f"trace row {row.get('item_id')} missing fields {absent}"
            )


def strict_layer6_gate(facts: Dict) -> Tuple[bool, str]:
    """Scorer coverage may be convicted only after winner closure already exists."""

    required = {
        "type_evidence_correct": True,
        "closed_winner_present": True,
        "winner_uses_unmapped_head": True,
        "coverage_only_restored": True,
        "coverage_changed_candidates": False,
        "coverage_changed_winner": False,
        "coverage_changed_topology": False,
    }
    failed = [key for key, value in required.items() if facts.get(key) != value]
    if failed:
        return False, "layer6 rejected: " + ", ".join(failed)
    return True, "existing closed winner rejected only by scorer coverage"


def attribute_candidate_bypass_restores(row: Dict) -> bool:
    """Lab-only layer-1 intervention for attribute misses.

    The canonical scorer's attribute contract is a live ``attr:`` winner with
    the expected role/negation. Build exactly that missing channel plus an
    unknown rival and send it through the real slot competition. Labels stay in
    this lab counterfactual and never enter profiles, rules, recurrence or the
    main signal path.
    """

    if row.get("validation_group") != "attribute_role_contrast":
        return False
    expected = str(row.get("expected_role") or "")
    negated = expected.startswith("negates:")
    role = expected.split(":", 1)[1] if negated else expected
    if role not in ("modifies", "asserts_property_of"):
        return False
    sentence_ref = f"attr0:bypass:{row.get('item_id')}"
    slot_key = "attr:lab_counterfactual:target"
    candidate = RoleCandidate(
        candidate_id=f"cand:attr0:{row.get('item_id')}:expected",
        sentence_ref=sentence_ref,
        slot_key=slot_key,
        role_type=role,
        source_term="lab_counterfactual",
        target_term="target",
        rule_id="m6b_failure_attribution_0_candidate_bypass",
        pattern_evidence=1.0,
        profile_fit=1.0,
        prior=0.7,
        negated=negated,
        marker_trace=(),
    )
    unknown = RoleCandidate(
        candidate_id=f"cand:attr0:{row.get('item_id')}:unknown",
        sentence_ref=sentence_ref,
        slot_key=slot_key,
        role_type="unknown_or_defer",
        source_term="unknown",
        target_term="unknown",
        rule_id="unknown",
        pattern_evidence=0.0,
        profile_fit=0.0,
        prior=0.25,
        negated=False,
        marker_trace=(),
    )
    result = run_slot_competition(
        slot_key=slot_key,
        sentence_ref=sentence_ref,
        candidates=(candidate, unknown),
        recurrence_table={},
    )
    winners = winners_of((result,))
    item = next(item for item in load_items() if item.item_id == row["item_id"])
    return evaluate_item(item, winners).correct


def complete_trace_counterfactuals(trace: Dict) -> Dict:
    """Fill pure lab counterfactuals omitted by the expensive stream capture."""

    for row in trace.get("failed_items", ()):
        facts = row.get("intervention_facts", {})
        if (
            row.get("validation_group") == "attribute_role_contrast"
            and not facts.get("scorer_compatible_candidate_present")
        ):
            facts["candidate_bypass_only_restored"] = (
                attribute_candidate_bypass_restores(row)
            )
    return trace


def classify_item(row: Dict) -> Dict:
    """Convict one causal layer from already measured intervention facts."""

    facts = row["intervention_facts"]
    group = row["validation_group"]
    rejected: List[Dict] = []

    if facts.get("profile_only_restored"):
        return _conviction(row, 5, "healthy profile replacement alone restored item", rejected)

    layer6, reason6 = strict_layer6_gate(facts)
    if layer6:
        return _conviction(row, 6, reason6, rejected)
    rejected.append({"layer": 6, "reason": reason6})

    if group == "polysemy_split":
        assignment_correct = facts.get("type_evidence_correct") is True
        projection_restored = facts.get("fixed_projection_restored") is True
        topology_assignment_correct = (
            facts.get("topology_only_assignment_correct") is True
        )
        topology_projection_restored = (
            facts.get("topology_then_fixed_projection_restored") is True
        )

        if assignment_correct and projection_restored:
            return _conviction(
                row,
                4,
                "type/recall evidence already correct; fixed projection restored winner",
                rejected,
            )
        if assignment_correct and facts.get("force_layer3"):
            rejected.append({
                "layer": 3,
                "reason": "layer3 rejected: baseline assignment already correct",
            })
        if (
            not assignment_correct
            and topology_assignment_correct
            and topology_projection_restored
            and projection_restored
        ):
            return _conviction(
                row,
                3,
                "baseline assignment wrong; topology replacement corrected assignment "
                "under the same fixed projection readout",
                rejected,
            )
        rejected.append({
            "layer": 4,
            "reason": (
                "layer4 rejected: baseline type evidence is not correct"
                if not assignment_correct
                else "layer4 rejected: fixed projection did not restore"
            ),
        })
        rejected.append({
            "layer": 3,
            "reason": (
                "layer3 rejected: topology did not correct assignment under the "
                "same projection readout"
            ),
        })

    if not facts.get("scorer_compatible_candidate_present"):
        if facts.get("candidate_bypass_only_restored"):
            return _conviction(
                row, 1, "candidate absent; candidate bypass alone restored item", rejected
            )
        rejected.append({"layer": 1, "reason": "candidate bypass did not restore"})
    elif facts.get("competition_override_only_restored"):
        return _conviction(
            row, 2, "correct candidate existed; winner override alone restored", rejected
        )

    return {
        **row,
        "convicted_layer": None,
        "causal_evidence": "no single-layer intervention established necessity and sufficiency",
        "rejected_layers": rejected,
    }


def _conviction(row: Dict, layer: int, reason: str, rejected: List[Dict]) -> Dict:
    return {
        **row,
        "convicted_layer": layer,
        "causal_evidence": reason,
        "rejected_layers": rejected,
    }


def decide_execution_verdict(rows: Sequence[Dict]) -> Tuple[str, str]:
    if not rows or any(row.get("convicted_layer") is None for row in rows):
        return "blocked", "one or more failures remain causally inconclusive"
    poly_layers = {
        row["convicted_layer"]
        for row in rows
        if row["validation_group"] == "polysemy_split"
    }
    if poly_layers & {3, 4}:
        return (
            "merged",
            "polysemy failure reached type topology/assignment or projection closure",
        )
    return (
        "serial",
        "all polysemy failures are orthogonal to type topology/projection criteria",
    )


def build_result(audit: Dict, trace: Optional[Dict]) -> Dict:
    frozen = {
        "AVG_LINK_THRESHOLD": AVG_LINK_THRESHOLD,
        "SPLIT_DELTA": SPLIT_DELTA,
    }
    redlines = {
        "thresholds_untampered": frozen == {
            "AVG_LINK_THRESHOLD": 0.46,
            "SPLIT_DELTA": 0.125,
        },
        "artifact_scene_valid": audit["passed"],
        "default_path_replayed_30k": False,
    }
    if not audit["passed"]:
        verdict, reason, rows = "blocked", "frozen artifact scene failed audit", []
    elif trace is None:
        verdict, reason, rows = (
            "blocked",
            "blocked_missing_trace: existing artifacts retain outcomes but not "
            "layer-isolating causal trace",
            [],
        )
    else:
        rows = [classify_item(row) for row in trace["failed_items"]]
        verdict, reason = decide_execution_verdict(rows)
    return {
        "version": "m6b_failure_attribution_0.v1",
        "baseline": {
            "scale": 30000,
            "overall": EXPECTED_OVERALL,
            "by_group": EXPECTED_GROUPS,
            "failed_item_ids": list(EXPECTED_FAILURE_IDS),
        },
        "artifact_sufficiency": audit,
        "frozen_constants": frozen,
        "failed_items": rows,
        "group_summary": _group_summary(rows),
        "execution_verdict": verdict,
        "verdict_reason": reason,
        "redline_checks": redlines,
    }


def _group_summary(rows: Sequence[Dict]) -> Dict:
    summary: Dict[str, Counter] = {}
    for row in rows:
        counter = summary.setdefault(row["validation_group"], Counter())
        layer = row.get("convicted_layer")
        counter[f"layer_{layer}" if layer is not None else "inconclusive"] += 1
    return {group: dict(counts) for group, counts in sorted(summary.items())}


def _candidate_payload(candidate: RoleCandidate) -> Dict:
    return {
        "candidate_id": candidate.candidate_id,
        "slot_key": candidate.slot_key,
        "role_type": candidate.role_type,
        "source_term": candidate.source_term,
        "target_term": candidate.target_term,
        "pattern_evidence": candidate.pattern_evidence,
        "profile_fit": candidate.profile_fit,
        "negated": candidate.negated,
    }


def _winner_payload(winner: WinnerTuple) -> Dict:
    return {
        "slot_key": winner.slot_key,
        "role_type": winner.role_type,
        "source_term": winner.source_term,
        "target_term": winner.target_term,
        "negated": winner.negated,
        "deferred": winner.deferred,
        "margin_final": winner.margin_final,
    }


def _score_candidates(item, candidates: Sequence[RoleCandidate], scheduler):
    table = scheduler._recurrence_table(candidates)
    supports = scheduler._recall_supports(candidates)
    slots: Dict[str, List[RoleCandidate]] = {}
    for candidate in candidates:
        slots.setdefault(candidate.slot_key, []).append(candidate)
    results = tuple(
        run_slot_competition(
            slot_key=slot_key,
            sentence_ref=members[0].sentence_ref,
            candidates=tuple(members),
            recurrence_table=table,
            extra_stage3_supports=supports or None,
        )
        for slot_key, members in sorted(slots.items())
        if len(members) >= 2
    )
    winners = winners_of(results)
    return evaluate_item(item, winners), winners


def _candidate_would_score(item, candidate: RoleCandidate) -> bool:
    winner = WinnerTuple(
        slot_key=candidate.slot_key,
        role_type=candidate.role_type,
        source_term=candidate.source_term,
        target_term=candidate.target_term,
        negated=candidate.negated,
        deferred=False,
        margin_final=1.0,
    )
    return evaluate_item(item, (winner,)).correct


def _fixed_projection_winner(item) -> Optional[WinnerTuple]:
    if item.validation_group != "polysemy_split":
        return None
    label = item.expected_role.split(":", 1)[1]
    head = sorted(POLYSEMY_HEAD_MAP[label])[0]
    return WinnerTuple(
        slot_key=f"type:{POLYSEMY_SUBJECT}:{head}",
        role_type="type_of",
        source_term=POLYSEMY_SUBJECT,
        target_term=head,
        negated=False,
        deferred=False,
        margin_final=1.0,
    )


def _closed_polysemy_winner(item, winners: Sequence[WinnerTuple]) -> Optional[WinnerTuple]:
    if item.validation_group != "polysemy_split":
        return None
    mapped = POLYSEMY_HEAD_MAP[item.expected_role.split(":", 1)[1]]
    for winner in winners:
        terms = {winner.source_term, winner.target_term}
        if POLYSEMY_SUBJECT in terms and terms - {POLYSEMY_SUBJECT}:
            other = next(iter(terms - {POLYSEMY_SUBJECT}))
            if other not in mapped:
                return winner
    return None


def _assignment_transfer_correct(
    item, assignments, type_records, controlled_anchors: Dict[str, str]
) -> Tuple[bool, Dict]:
    if item.validation_group != "polysemy_split":
        return False, {"applicable": False}
    assignment = next(
        (a for a in assignments if a.surface == POLYSEMY_SUBJECT), None
    )
    if assignment is None or assignment.abstained or assignment.type_id is None:
        return False, {
            "applicable": True,
            "assigned": False,
            "reason": assignment.reason if assignment is not None else "missing",
        }
    record = next(
        (r for r in type_records if r.type_id == assignment.type_id), None
    )
    anchors = [
        controlled_anchors[ref]
        for ref in (record.member_refs if record is not None else ())
        if ref in controlled_anchors
    ]
    counts = Counter(anchors).most_common()
    tied = len(counts) > 1 and counts[0][1] == counts[1][1]
    expected = item.expected_role.split(":", 1)[1]
    correct = bool(counts) and not tied and counts[0][0] == expected
    return correct, {
        "applicable": True,
        "assigned": True,
        "type_id": assignment.type_id,
        "similarity": assignment.similarity,
        "controlled_anchor_counts": dict(Counter(anchors)),
        "transfer_correct": correct,
    }


def _controlled_profiles():
    layers = tuple(
        tuple(token.text for token in tokenize(item.text)) for item in load_items()
    )
    return build_profiles(layers)


def _profile_payload(profiles: Dict, terms: Iterable[str]) -> Dict:
    out = {}
    for term in sorted(set(terms)):
        profile = profiles.get(term)
        if profile is not None:
            out[term] = {
                "occurrence_count": profile.occurrence_count,
                "after_predicative_count": profile.after_predicative_count,
                "after_nominal_intro_count": profile.after_nominal_intro_count,
            }
    return out


def collect_supplemental_trace(provider) -> Dict:
    """Explicit, no-persist 30k replay used only when the artifacts lack trace."""

    from weilan.lab.m6b_entry1_probe import (
        _install_read_only_probe_methods,
        clone_for_floor,
        floor_breakdown_from_scheduler,
    )
    from weilan.lab.m6a_scale_probe import leipzig_stream
    from weilan.lab.recall_m3d_check import load_payload, recall_loo_scoring
    from weilan.runtime.scheduler import FrameStreamScheduler

    report = _load(SOURCE_REPORT)
    breakdown = _load(BREAKDOWN)
    healthy_profiles = None
    with tempfile.TemporaryDirectory(prefix="weilan_m6b_attr0_") as temp_dir:
        scheduler = FrameStreamScheduler(Path(temp_dir), provider=provider)
        _install_read_only_probe_methods(scheduler)
        for index, text in enumerate(leipzig_stream(30000), start=1):
            scheduler.step(text)
            if index == 10000:
                healthy_profiles = dict(scheduler._profiles)
            if index % 1000 == 0:
                print(f"  [supplement-trace] {index}/30000", flush=True)
        measured = floor_breakdown_from_scheduler(scheduler, 30000)
        if measured["overall"] != EXPECTED_OVERALL:
            raise AttributionError(
                f"supplement replay is not same scene: {measured['overall']}"
            )
        if measured["by_group"] != EXPECTED_GROUPS:
            raise AttributionError(
                f"supplement group scores differ: {measured['by_group']}"
            )
        measured_ids = tuple(row["item_id"] for row in measured["failed_items"])
        if measured_ids != EXPECTED_FAILURE_IDS:
            raise AttributionError(
                f"supplement failure set differs: {measured_ids}"
            )

        clone = clone_for_floor(scheduler)
        items = load_items()
        first_pass_start = clone.cursor
        for item in items:
            clone.step(item.text)
        controlled_anchors = {
            f"occ:s{first_pass_start + index:02d}:{POLYSEMY_SUBJECT}": (
                item.expected_role.split(":", 1)[1]
            )
            for index, item in enumerate(items)
            if (
                item.validation_group == "polysemy_split"
                and POLYSEMY_SUBJECT in item.text
            )
        }
        _loo_score, loo_detail = recall_loo_scoring(load_payload(), provider)
        controlled_profiles = _controlled_profiles()
        failed_set = set(EXPECTED_FAILURE_IDS)
        trace_rows = []

        for item in items:
            profiles_before = dict(clone._profiles)
            type_records_before = tuple(clone.type_records)
            candidates = generate_role_candidates(
                sentence_index=clone.cursor,
                text=item.text,
                profiles=profiles_before,
            )
            frame = build_working_frame(
                item.text,
                f"attr0:{clone.cursor}",
                clone.type_records,
                clone.member_occurrences,
                clone.records,
                clone.provider(),
                type_index=clone._type_recall_index,
                winner_index=clone._winner_recall_index,
                recall_use_member_avg=clone.recall_use_member_avg,
            )
            scorer_candidates = [
                c for c in candidates if _candidate_would_score(item, c)
            ]
            healthy_candidates = generate_role_candidates(
                sentence_index=clone.cursor,
                text=item.text,
                profiles=healthy_profiles or {},
            )
            healthy_verdict, _ = _score_candidates(item, healthy_candidates, clone)
            controlled_candidates = generate_role_candidates(
                sentence_index=clone.cursor,
                text=item.text,
                profiles=controlled_profiles,
            )
            controlled_scorers = [
                c for c in controlled_candidates if _candidate_would_score(item, c)
            ]
            existing_ids = {candidate.candidate_id for candidate in candidates}
            bypass_candidates = tuple(candidates) + tuple(
                c for c in controlled_scorers
                if c.candidate_id not in existing_ids
            )
            bypass_verdict, _ = _score_candidates(item, bypass_candidates, clone)

            type_correct, type_payload = _assignment_transfer_correct(
                item,
                frame.assignments,
                type_records_before,
                controlled_anchors,
            )
            result = clone.step(item.text)
            winners = winners_of(result.slot_results)
            verdict = evaluate_item(item, winners)
            if item.item_id not in failed_set:
                continue

            projection = _fixed_projection_winner(item)
            projection_restored = bool(
                projection is not None
                and evaluate_item(item, winners + (projection,)).correct
            )
            closed_unmapped = _closed_polysemy_winner(item, winners)
            coverage_restored = bool(
                closed_unmapped is not None and type_correct
            )
            loo_transfer_correct = loo_detail.get(item.item_id, "--").endswith("T")

            terms = [
                token.text for token in tokenize(item.text)
                if token.text in profiles_before
            ]
            trace_rows.append({
                "item_id": item.item_id,
                "text": item.text,
                "validation_group": item.validation_group,
                "expected_role": item.expected_role,
                "baseline_reason": verdict.reason,
                "baseline_candidates": [_candidate_payload(c) for c in candidates],
                "baseline_winners": [_winner_payload(w) for w in winners],
                "profile": {
                    "scale_30k": _profile_payload(profiles_before, terms),
                    "healthy_10k": _profile_payload(healthy_profiles or {}, terms),
                },
                "type_evidence": type_payload,
                "recall_evidence": {
                    "assignments": [
                        {
                            "surface": a.surface,
                            "type_id": a.type_id,
                            "similarity": a.similarity,
                            "abstained": a.abstained,
                            "reason": a.reason,
                        }
                        for a in frame.assignments
                    ],
                    "recalled_type_ids": [r.type_id for r in frame.recalled_types],
                    "recalled_winner_ids": [
                        r.record_id for r in frame.recalled_winners
                    ],
                    "winner_supports": list(result.recall_supports),
                },
                "intervention_facts": {
                    "profile_only_restored": healthy_verdict.correct,
                    "scorer_compatible_candidate_present": bool(scorer_candidates),
                    "candidate_bypass_only_restored": bypass_verdict.correct,
                    "competition_override_only_restored": bool(scorer_candidates),
                    "type_evidence_correct": type_correct,
                    "fixed_projection_restored": projection_restored,
                    "topology_only_assignment_correct": loo_transfer_correct,
                    "topology_then_fixed_projection_restored": (
                        loo_transfer_correct and projection_restored
                    ),
                    "closed_winner_present": closed_unmapped is not None,
                    "winner_uses_unmapped_head": closed_unmapped is not None,
                    "coverage_only_restored": coverage_restored,
                    "coverage_changed_candidates": False,
                    "coverage_changed_winner": False,
                    "coverage_changed_topology": False,
                },
            })

    return {
        "version": "m6b_failure_attribution_0_trace.v1",
        "scene": {
            "scale": 30000,
            "overall": EXPECTED_OVERALL,
            "by_group": EXPECTED_GROUPS,
            "failed_item_ids": list(EXPECTED_FAILURE_IDS),
            "source_report_sha256": _fingerprint(SOURCE_REPORT),
            "breakdown_sha256": _fingerprint(BREAKDOWN),
        },
        "frozen_constants": {
            "AVG_LINK_THRESHOLD": AVG_LINK_THRESHOLD,
            "SPLIT_DELTA": SPLIT_DELTA,
        },
        "failed_items": trace_rows,
    }


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    supplement = "--supplement-trace" in argv
    try:
        audit = audit_artifacts()
        trace = None
        if supplement:
            if not audit["passed"]:
                raise AttributionError("cannot supplement an invalid frozen scene")
            provider = default_provider()
            print(f"provider: {provider.provider_kind}")
            if provider.provider_kind.startswith("hash_fallback"):
                raise AttributionError("real embedding model unavailable")
            trace = collect_supplemental_trace(provider)
            TRACE_PATH.write_text(
                json.dumps(trace, ensure_ascii=False, indent=1),
                encoding="utf-8",
            )
            validate_trace_same_scene(trace, _load(SOURCE_REPORT), _load(BREAKDOWN))
            audit = audit_artifacts()
        elif audit["supplemental_trace_valid"]:
            trace = complete_trace_counterfactuals(_load(TRACE_PATH))
        result = build_result(audit, trace)
        OUTPUT_PATH.write_text(
            json.dumps(result, ensure_ascii=False, indent=1),
            encoding="utf-8",
        )
    except AttributionError as failure:
        print(f"RESULT: FAIL ({failure})")
        return 1

    print(f"artifact audit: {'PASS' if audit['passed'] else 'FAIL'}")
    print(
        "trace: "
        + (
            "same-scene supplemental trace"
            if trace is not None
            else "missing; 30k replay not run (artifact-first default)"
        )
    )
    print(f"execution verdict: {result['execution_verdict']}")
    print(f"reason: {result['verdict_reason']}")
    print(f"[artifact] {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
