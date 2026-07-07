"""Mutation checks for M6B-STRUCTURE-ENCODING-PROBE-0.

Network-free.  The real MiniLM/corpus run belongs to the runner; this suite
proves the production boundaries and bad-road rejection with tiny fixtures.
"""

from __future__ import annotations

import ast
import hashlib
import inspect
import math
import tempfile
from dataclasses import replace
from pathlib import Path
from typing import Dict, Sequence, Tuple

import weilan.lab.m6b_structure_encoding_probe_0 as probe
from weilan.language_ingress.corpus_adapter import build_staging_manifest
from weilan.language_ingress.embedding_provider import HashFallbackProvider
from weilan.language_ingress.role_rules import RoleCandidate


class CheckFailure(Exception):
    pass


class TinyProvider:
    provider_kind = probe.EXPECTED_PROVIDER_KIND

    def vector(self, text: str) -> Tuple[float, ...]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        return tuple((byte - 127.5) / 127.5 for byte in digest[:16])


def _role(
    candidate_id: str,
    role_type: str,
    source: str,
    target: str,
    prior: float = 0.5,
) -> RoleCandidate:
    return RoleCandidate(
        candidate_id=candidate_id,
        sentence_ref="sentence:s00:test",
        slot_key="slot",
        role_type=role_type,
        source_term=source,
        target_term=target,
        negated=False,
        rule_id="test_rule",
        pattern_evidence=1.0,
        profile_fit=1.0,
        prior=prior,
        marker_trace=(),
    )


def _view(ref: str, left: str, surface: str, right: str) -> probe.ProbeView:
    return probe.ProbeView(
        ref=ref,
        text=f"{left} {surface} {right}",
        tokens=(left, surface, right),
        surface=surface,
        target_token_index=1,
    )


def _profiles(*words: str) -> probe.LabelFreeProfiles:
    accumulator = probe.ProfileAccumulator(frozenset(words))
    for word in words:
        accumulator.ingest((word,))
    return accumulator.materialize()


def _relation_index() -> probe.BackgroundIndex:
    index = probe.BackgroundIndex(frozenset({"ctx_a", "ctx_b"}), radius=1)
    tracked = frozenset({"target"})
    for _ in range(8):
        index.ingest(("ctx_a", "alpha"), tracked)
        index.ingest(("ctx_b", "beta"), tracked)
    return index


def check_probe_fixture_target_tokens() -> Dict:
    views, oracles = probe.load_probe_set()
    surfaces = sorted(set(view.surface for view in views))
    expected = sorted(["苹果", "小米", "资本", "市场", "流", "bank"])
    if len(views) != 72 or surfaces != expected:
        raise CheckFailure(f"unexpected probe inventory: {len(views)} {surfaces}")
    if any(view.tokens[view.target_token_index] != view.surface for view in views):
        raise CheckFailure("a target is not one token")
    if any(view.tokens.count(view.surface) != 1 for view in views):
        raise CheckFailure("target alignment is ambiguous")
    if len(oracles) != len(views):
        raise CheckFailure("oracle/view count mismatch")
    return {"occurrences": len(views), "surfaces": surfaces}


def check_probe_view_has_no_sense() -> Dict:
    views, _ = probe.load_probe_set()
    manifest = probe.view_manifest(views)
    if manifest["sense_present"] or "sense" in manifest["view_fields"]:
        raise CheckFailure(f"sense leaked into ProbeView: {manifest}")
    signature = inspect.signature(probe.encode_probe)
    if "sense" in signature.parameters:
        raise CheckFailure("encoder accepts sense")
    return {"fields": manifest["view_fields"]}


def check_profile_label_provenance_fail_closed() -> Dict:
    probe.validate_profile_provenance(("tokens",))
    try:
        probe.validate_profile_provenance(("tokens", "sense"))
    except probe.StructureProbeError:
        pass
    else:
        raise CheckFailure("sense-tainted profile provenance passed")
    bad = probe.LabelFreeProfiles(values={}, provenance_fields=("tokens", "label"))
    view = _view("v", "left", "target", "right")
    try:
        probe.target_role_candidates(view, bad, 0)
    except probe.StructureProbeError:
        pass
    else:
        raise CheckFailure("role_rules accepted label-tainted profiles")
    try:
        probe.target_role_candidates(view, {}, 0)  # type: ignore[arg-type]
    except probe.StructureProbeError:
        pass
    else:
        raise CheckFailure("role_rules accepted a naked profile mapping")
    return {"allowed": list(probe.PROFILE_PROVENANCE_FIELDS), "rejected": ["sense", "label"]}


def check_target_candidate_rule_and_multiset() -> Dict:
    view = _view("v", "left", "target", "right")
    candidates = (
        _role("a", "agent_of", "target", "action", 0.6),
        _role("b", "patient_of", "action", "target", 0.4),
        _role("c", "modifies", "left", "right", 0.9),
        _role("d", "unknown_or_defer", "unknown", "unknown", 0.25),
    )
    original = probe.generate_role_candidates
    probe.generate_role_candidates = lambda **_kwargs: candidates
    try:
        selected = probe.target_role_candidates(view, _profiles("target", "action"), 0)
    finally:
        probe.generate_role_candidates = original
    if [candidate.candidate_id for candidate in selected] != ["a", "b"]:
        raise CheckFailure(f"target multiset projection selected wrong candidates: {selected}")
    duplicate = replace(view, tokens=("target", "target", "right"), target_token_index=0)
    try:
        probe.candidate_involves_target(candidates[0], duplicate)
    except probe.StructureProbeError:
        pass
    else:
        raise CheckFailure("ambiguous repeated target did not fail closed")
    return {"rule": probe.TARGET_CANDIDATE_RULE, "selected": ["a", "b"]}


def check_n_axis_is_live_and_per_occurrence() -> Dict:
    left = _view("left", "head", "target", "ctx_a")
    right = _view("right", "head", "target", "ctx_b")
    profiles = _profiles("head", "target", "ctx_a", "ctx_b")
    empty = probe.BackgroundIndex(frozenset({"ctx_a", "ctx_b"}), radius=1)
    before = probe.encode_probe(left, empty, "g1", profiles)
    index = _relation_index()
    after_left = probe.encode_probe(left, index, "g1", profiles)
    after_right = probe.encode_probe(right, index, "g1", profiles)
    if probe.json_sha256(before) == probe.json_sha256(after_left):
        raise CheckFailure("background N did not change the fixed probe encoding")
    if after_left == after_right:
        raise CheckFailure("different occurrences received one global surface signature")
    return {"before": len(before), "after": len(after_left), "distinct": True}


def check_irrelevant_background_does_not_create_signal() -> Dict:
    view = _view("v", "head", "target", "ctx_a")
    profiles = _profiles("head", "target", "ctx_a")
    index = _relation_index()
    before = probe.encode_probe(view, index, "g1", profiles)
    tracked = frozenset({"target"})
    for _ in range(20):
        index.ingest(("junk", "noise"), tracked)
    after = probe.encode_probe(view, index, "g1", profiles)
    if set(before) != set(after):
        raise CheckFailure("irrelevant background invented relation keys")
    return {"keys_unchanged": len(before)}


def check_rank_auc_scale_isolation() -> Dict:
    within = [0.4, 0.6, 0.8]
    cross = [0.1, 0.5, 0.7]
    base = probe.auc_from_lists(within, cross)
    transformed = probe.auc_from_lists(
        [math.exp(value) for value in within],
        [math.exp(value) for value in cross],
    )
    if base != transformed:
        raise CheckFailure("monotonic score transform changed rank AUC")
    return {"auc": base}


def _trend(curve: Sequence[float], baseline: float = 0.8) -> str:
    decision = probe.classify_trend(
        (1, 2, 4, 8), baseline, {"original": curve}, exposure_sufficient=True
    )
    return decision.verdict


def check_trend_classifier_exits() -> Dict:
    fixtures = {
        "flat_dead": [0.50, 0.50, 0.50, 0.50],
        "converging_to_blended": [0.60, 0.70, 0.80, 0.80],
        "exceeds_blended": [0.65, 0.75, 0.86, 0.86],
        "structure_signal_growing": [0.50, 0.56, 0.62, 0.68],
        "plateaued_below_blended": [0.55, 0.65, 0.65, 0.65],
    }
    observed = {expected: _trend(curve) for expected, curve in fixtures.items()}
    wrong = {expected: actual for expected, actual in observed.items() if expected != actual}
    if wrong:
        raise CheckFailure(f"trend exits misclassified: {wrong}")
    too_short = probe.classify_trend((1, 2), 0.8, {"original": [0.6, 0.7]})
    if too_short.verdict != "exposure_insufficient":
        raise CheckFailure("two points were treated as a trend")
    return observed


def check_order_confound_fail_closed() -> Dict:
    decision = probe.classify_trend(
        (1, 2, 4, 8),
        0.8,
        {
            "forward": [0.50, 0.56, 0.62, 0.68],
            "reverse": [0.68, 0.62, 0.56, 0.50],
        },
    )
    if decision.verdict != "exposure_insufficient" or decision.order_consistent:
        raise CheckFailure(f"order confound was read as signal: {decision}")
    return {"verdict": decision.verdict}


def check_cross_surface_authorization_gate() -> Dict:
    if probe.pilot_authorized("converging_to_blended", 0.5):
        raise CheckFailure("median-like 3/6 result bypassed cross-surface hard gate")
    if not probe.pilot_authorized("converging_to_blended", 2.0 / 3.0):
        raise CheckFailure("declared 4/6 gate did not authorize")
    if probe.pilot_authorized("plateaued_below_blended", 1.0):
        raise CheckFailure("negative trend authorized the pilot")
    return {"gate": probe.PILOT_FRACTION_GATE}


def check_staged_iterator_hash_and_decoder() -> Dict:
    with tempfile.TemporaryDirectory(prefix="m6b_structure_source_") as temp:
        path = Path(temp) / "tiny-sentences.txt"
        path.write_text("1\tctx_a alpha\n2\tctx_b beta\n", encoding="utf-8")
        staging = build_staging_manifest([path], max_samples=1)
        units = probe.staged_source_units(staging, path)
        if [unit.tokens for unit in units] != [("ctx_a", "alpha"), ("ctx_b", "beta")]:
            raise CheckFailure(f"decoder changed tokens: {units}")
        path.write_text("1\tctx_a tampered\n", encoding="utf-8")
        try:
            probe.staged_source_units(staging, path)
        except probe.StructureProbeError:
            pass
        else:
            raise CheckFailure("tampered staged source passed hash gate")
        try:
            probe.staged_source_units(staging, path, decoder="unknown")
        except probe.StructureProbeError:
            pass
        else:
            raise CheckFailure("unknown source decoder did not fail closed")
    return {"decoded_units": 2, "tamper_rejected": True}


def check_provider_fail_closed_identity() -> Dict:
    if HashFallbackProvider().provider_kind == probe.EXPECTED_PROVIDER_KIND:
        raise CheckFailure("hash fallback can pass the real-provider identity gate")
    if TinyProvider.provider_kind != probe.EXPECTED_PROVIDER_KIND:
        raise CheckFailure("tiny expected-provider fixture is misconfigured")
    return {"expected": probe.EXPECTED_PROVIDER_KIND}


def check_pairwise_t2_parity() -> Dict:
    views, _ = probe.load_probe_set()
    selected = tuple(view for view in views if view.surface == "苹果")[:2]
    provider = TinyProvider()
    scores = probe.baseline_pair_scores(selected, provider)["blended_pairwise"]
    left = probe.build_type_occurrence(selected[0], 0)
    right = probe.build_type_occurrence(selected[1], 1)
    expected = probe.occurrence_similarity(left, right, provider)
    actual = next(iter(scores.values()))
    if actual != expected:
        raise CheckFailure(f"T2 drifted from pairwise formula: {actual} != {expected}")
    return {"score": round(actual, 6)}


def check_order_permutations_cover_once() -> Dict:
    expected = set(range(17))
    original = list(probe.ordered_unit_indexes(17, None))
    shuffled = list(probe.ordered_unit_indexes(17, 43))
    if set(original) != expected or set(shuffled) != expected:
        raise CheckFailure("deterministic order omitted or duplicated units")
    if original == shuffled:
        raise CheckFailure("seeded order did not permute")
    return {"count": len(shuffled), "first": shuffled[:4]}


def check_scope_static_isolation() -> Dict:
    source_path = Path(probe.__file__)
    tree = ast.parse(source_path.read_text(encoding="utf-8"))
    imported = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            imported.append(node.module)
        elif isinstance(node, ast.Import):
            imported.extend(alias.name for alias in node.names)
    forbidden = [
        name for name in imported
        if name.startswith("weilan.kernel")
        or name.startswith("weilan.wir")
        or name.startswith("weilan.runtime.scheduler")
        or name.startswith("weilan.memory.online_type")
    ]
    if forbidden:
        raise CheckFailure(f"scope creep imports: {forbidden}")
    return {"imports": len(imported), "forbidden": forbidden}


def check_end_to_end_tiny_report() -> Dict:
    views, oracles = probe.load_probe_set()
    units = tuple(
        probe.BackgroundUnit(str(index), index, views[index % len(views)].tokens)
        for index in range(80)
    )
    report = probe.build_report(
        views,
        oracles,
        TinyProvider(),
        units,
        {"sources": [], "fixture": "tiny"},
        (100, 200, 400, 800),
        (17,),
    )
    if set(report["trends"]) != set(probe.GRANULARITIES):
        raise CheckFailure("end-to-end report omitted a granularity")
    if report["scope"]["sense_used_by_profiles"] or report["scope"]["sense_used_by_encoder"]:
        raise CheckFailure("end-to-end receipt reports label leakage")
    if not report.get("report_hash"):
        raise CheckFailure("end-to-end report has no receipt hash")
    report_without_hash = dict(report)
    observed_hash = report_without_hash.pop("report_hash")
    if observed_hash != probe.json_sha256(report_without_hash):
        raise CheckFailure("end-to-end report hash does not cover the serialized receipt")
    return {"hash": report["report_hash"][:12], "trends": list(report["trends"])}


CHECKS = (
    ("probe_fixture_target_tokens", check_probe_fixture_target_tokens),
    ("probe_view_has_no_sense", check_probe_view_has_no_sense),
    ("profile_label_provenance_fail_closed", check_profile_label_provenance_fail_closed),
    ("target_candidate_rule_and_multiset", check_target_candidate_rule_and_multiset),
    ("n_axis_is_live_and_per_occurrence", check_n_axis_is_live_and_per_occurrence),
    ("irrelevant_background_does_not_create_signal", check_irrelevant_background_does_not_create_signal),
    ("rank_auc_scale_isolation", check_rank_auc_scale_isolation),
    ("trend_classifier_exits", check_trend_classifier_exits),
    ("order_confound_fail_closed", check_order_confound_fail_closed),
    ("cross_surface_authorization_gate", check_cross_surface_authorization_gate),
    ("staged_iterator_hash_and_decoder", check_staged_iterator_hash_and_decoder),
    ("provider_fail_closed_identity", check_provider_fail_closed_identity),
    ("pairwise_t2_parity", check_pairwise_t2_parity),
    ("order_permutations_cover_once", check_order_permutations_cover_once),
    ("scope_static_isolation", check_scope_static_isolation),
    ("end_to_end_tiny_report", check_end_to_end_tiny_report),
)


def main() -> int:
    print("== M6B-STRUCTURE-ENCODING-PROBE-0 CHECK ==")
    failures = []
    for name, check in CHECKS:
        try:
            detail = check()
        except Exception as exc:
            failures.append((name, exc))
            print(f"[check] {name}: FAIL — {exc}")
        else:
            print(f"[check] {name}: PASS ({detail})")
    if failures:
        print(f"RESULT: FAIL ({len(failures)} / {len(CHECKS)})")
        return 1
    print(f"RESULT: PASS ({len(CHECKS)} teeth)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
