"""M3d verifier: Working Frame v0 — recall co-presence from stores alone.

What is verified, and how each check can fail:

1. recall_loo_pass_line — each polysemy exam sentence is removed from the
   clustering world entirely (41-sentence stores), then assigned by recall
   alone; label transfer = majority anchor of the assigned cluster's members
   (anchors live only here in the lab; ties and abstentions earn nothing).
   Combined score (structural OR recall transfer) must reach the declared
   M3 line >= 8/10 — the same line, not a new one.
2. frame_from_store_only — a fresh process, given only the two store files
   and one raw sentence, must reproduce the in-process frame (assignment,
   recalled types, recalled winners). A tampered store must be refused
   end-to-end through the same loader (self-test).
3. frame_wir_closure — frame occurrences, recalled type records and recall
   instance_of relations form a closed WIR graph; a dangling relation fails
   (self-test injects one).
4. abstain_honesty — a surface memory never clustered yields zero
   assignment without crashing, and the threshold gate is load-bearing:
   at gate 1.01 everything abstains; the self-test shows a disabled gate
   (-1.0) would assign, so the gate is what stands between recall and guessing.
5. winners_recall_relevance — every recalled winner tuple shares a content
   term with the sentence, and recall is non-vacuous on a corpus sentence;
   an injected alien record must be caught (self-test).

Run:

    python -m weilan.lab.recall_m3d_check
"""

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from weilan.lab.eval_20_8d import CORPUS_PATH, load_items, run_leave_one_out
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.deposition import DepositionRecord, deposit_winners
from weilan.memory.store import (
    DEFAULT_TYPE_STORE_PATH,
    StoreIntegrityError,
    load_type_store,
    save_store,
    save_type_store,
)
from weilan.memory.type_clusters import build_type_clusters
from weilan.memory.working_frame import WorkingFrame, build_working_frame
from weilan.semantic_competition.slot_competition import run_corpus_competitions
from weilan.wir.object import WirObject
from weilan.wir.relation import WirRelation
from weilan.wir.verifier import WirVerifier

POLYSEMY_SURFACE = "苹果"
PASS_LINE = 8
TEST_TYPE_STORE = DEFAULT_TYPE_STORE_PATH.parent / "selftest_recall_type_store.json"
TEST_SEMANTIC_STORE = (
    DEFAULT_TYPE_STORE_PATH.parent / "selftest_recall_semantic_store.json"
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def load_payload() -> dict:
    return json.loads(CORPUS_PATH.read_text(encoding="utf-8"))


def flatten_members(by_surface) -> Dict[str, object]:
    return {
        occurrence.occurrence_ref: occurrence
        for members in by_surface.values()
        for occurrence in members
    }


def build_full_world(provider):
    payload = load_payload()
    texts = tuple(row["text"] for row in payload["items"])
    records, relations, by_surface = build_type_clusters(texts, provider)
    run = run_corpus_competitions(texts)
    all_results = tuple(r for s in run.sentences for r in s.slot_results)
    deposition = deposit_winners({}, all_results)
    return payload, records, relations, by_surface, deposition


def transfer_verdict(
    assigned_type_id: Optional[str],
    members_by_type: Dict[str, Tuple[str, ...]],
    anchors: Dict[str, str],
    expected_anchor: str,
) -> bool:
    """Majority-anchor label transfer; abstention and ties earn nothing."""

    if assigned_type_id is None:
        return False
    mates = [
        ref for ref in members_by_type.get(assigned_type_id, ()) if ref in anchors
    ]
    if not mates:
        return False
    ranked = Counter(anchors[ref] for ref in mates).most_common()
    tied = len(ranked) > 1 and ranked[0][1] == ranked[1][1]
    return (not tied) and ranked[0][0] == expected_anchor


def recall_loo_scoring(payload, provider) -> Tuple[int, Dict[str, str]]:
    """Leave-one-out: held-out sentence is absent from the stores it queries."""

    items = load_items()
    structural = {
        v.item_id: v.correct
        for v in run_leave_one_out(items).verdicts
        if v.scoreable and v.validation_group == "polysemy_split"
    }
    rows = payload["items"]
    score = 0
    detail: Dict[str, str] = {}
    for index, row in enumerate(rows):
        if row["validation_group"] != "polysemy_split":
            continue
        positions = [j for j in range(len(rows)) if j != index]
        texts = tuple(rows[j]["text"] for j in positions)
        records, _, by_surface = build_type_clusters(texts, provider)
        members = flatten_members(by_surface)
        anchors = {
            f"occ:s{k:02d}:{POLYSEMY_SURFACE}": rows[positions[k]]["type_anchor"]
            for k in range(len(positions))
        }
        frame = build_working_frame(
            row["text"], f"loo{index:02d}", records, members, {}, provider
        )
        assignment = next(
            a for a in frame.assignments if a.surface == POLYSEMY_SURFACE
        )
        members_by_type = {r.type_id: r.member_refs for r in records}
        t_ok = transfer_verdict(
            assignment.type_id, members_by_type, anchors, row["type_anchor"]
        )
        s_ok = structural[row["item_id"]]
        if s_ok or t_ok:
            score += 1
        detail[row["item_id"]] = f"{'S' if s_ok else '-'}{'T' if t_ok else '-'}"
    return score, detail


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_pass_line(score: int) -> None:
    if score < PASS_LINE:
        raise CheckFailure(
            f"recall combined polysemy score {score}/10 below declared line"
            f" {PASS_LINE}/10"
        )


def frame_summary(frame: WorkingFrame) -> str:
    assignment = next(
        a for a in frame.assignments if a.surface == POLYSEMY_SURFACE
    )
    return (
        f"{assignment.type_id}|{assignment.similarity}"
        f"|{len(frame.recalled_types)}|{len(frame.recalled_winners)}"
    )


def check_frame_from_store_only(probe_text: str, expected_summary: str) -> None:
    script = (
        "import sys; sys.stdout.reconfigure(encoding='utf-8');"
        "from pathlib import Path;"
        "from weilan.language_ingress.embedding_provider import default_provider;"
        "from weilan.memory.store import load_store, load_type_store;"
        "from weilan.memory.working_frame import build_working_frame;"
        f"records, relations, members = load_type_store(Path({str(TEST_TYPE_STORE)!r}));"
        f"deposition = load_store(Path({str(TEST_SEMANTIC_STORE)!r}));"
        f"frame = build_working_frame({probe_text!r}, 'probe', records, members,"
        " deposition, default_provider());"
        f"a = next(x for x in frame.assignments if x.surface == '\\u82f9\\u679c');"
        "print(f'{a.type_id}|{a.similarity}|{len(frame.recalled_types)}'"
        "f'|{len(frame.recalled_winners)}')"
    )
    completed = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True, text=True, encoding="utf-8",
    )
    if completed.returncode != 0:
        raise CheckFailure(f"fresh process failed: {completed.stderr.strip()[:300]}")
    got = completed.stdout.strip().splitlines()[-1]
    if got != expected_summary:
        raise CheckFailure(
            f"fresh process frame {got!r} != in-process {expected_summary!r}"
        )


def frame_wir_state(frame: WorkingFrame, extra_relations=()):
    objects = {}
    for occurrence in frame.occurrences:
        objects[occurrence.occurrence_ref] = WirObject(
            object_id=occurrence.occurrence_ref,
            object_type="surface_occurrence",
            identity=(occurrence.surface, frame.frame_ref),
            source="working_frame_m3d",
        )
    for record in frame.recalled_types:
        objects[record.type_id] = WirObject(
            object_id=record.type_id,
            object_type="type_cluster",
            identity=(record.surface, record.member_count),
            source="working_frame_m3d",
        )
    relations = {
        a.relation.relation_id: a.relation
        for a in frame.assignments
        if a.relation is not None
    }
    for relation in extra_relations:
        relations[relation.relation_id] = relation
    return type(
        "FrameWirState", (),
        {
            "objects": objects,
            "relations": relations,
            "events": {},
            "operators": {},
            "guards": {},
        },
    )()


def check_frame_wir_closure(frame: WorkingFrame, extra_relations=()) -> None:
    result = WirVerifier().verify_minimal_state(
        frame_wir_state(frame, extra_relations)
    )
    if not result["wir_state_structurally_valid"]:
        raise CheckFailure(
            f"frame WIR closure invalid: dangling="
            f"{result['dangling_relation_ref_count']}"
        )


def assert_all_abstained(frame: WorkingFrame) -> None:
    assigned = [a for a in frame.assignments if not a.abstained]
    if assigned:
        raise CheckFailure(
            f"gate let {len(assigned)} assignments through: "
            + ", ".join(f"{a.surface}->{a.type_id}" for a in assigned[:3])
        )


def check_abstain_honesty(
    payload, records, members, provider, probe_text: str
) -> None:
    typed_surfaces = {record.surface for record in records}
    novel_frame = None
    for row in payload["items"]:
        frame = build_working_frame(
            row["text"], "novel_probe", records, members, {}, provider
        )
        untyped = [
            a for a in frame.assignments if a.surface not in typed_surfaces
        ]
        if untyped:
            novel_frame = (row["text"], untyped)
            break
    if novel_frame is None:
        raise CheckFailure("no never-clustered surface found to probe abstention")
    _, untyped = novel_frame
    for assignment in untyped:
        if not assignment.abstained or assignment.reason != "no_stored_types":
            raise CheckFailure(
                f"never-clustered surface {assignment.surface} got"
                f" {assignment.type_id} ({assignment.reason})"
            )
    gated = build_working_frame(
        probe_text, "gate_probe", records, members, {}, provider, threshold=1.01
    )
    assert_all_abstained(gated)


def validate_winner_relevance(
    frame: WorkingFrame, winners: Tuple[DepositionRecord, ...]
) -> None:
    surfaces = {occurrence.surface for occurrence in frame.occurrences}
    for record in winners:
        _, source_term, target_term, _ = record.content_key
        if source_term not in surfaces and target_term not in surfaces:
            raise CheckFailure(
                f"recalled winner {record.record_id} shares no term with sentence"
            )


def check_winners_relevance(
    payload, records, members, deposition, provider
) -> None:
    """Relevance holds for every recalled winner; recall is non-vacuous
    somewhere in the corpus (the M3e recurrence gate may empty any single
    sentence's recall — amendment declared in the M3e section of the spec)."""

    total_recalled = 0
    for row in payload["items"]:
        frame = build_working_frame(
            row["text"], "relevance_scan", records, members, deposition, provider
        )
        validate_winner_relevance(frame, frame.recalled_winners)
        total_recalled += len(frame.recalled_winners)
    if total_recalled == 0:
        raise CheckFailure("no winner tuples recalled anywhere in the corpus")


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_pass_line_can_fail() -> None:
    try:
        check_pass_line(6)
    except CheckFailure:
        return
    raise CheckFailure("pass line accepted 6/10")


def selftest_transfer_can_fail() -> None:
    anchors = {
        "occ:s00:苹果": "apple_fruit",
        "occ:s01:苹果": "apple_fruit",
        "occ:s02:苹果": "apple_fruit",
        "occ:s03:苹果": "apple_company",
    }
    members_by_type = {"type:苹果:bad": tuple(anchors)}
    if transfer_verdict("type:苹果:bad", members_by_type, anchors, "apple_company"):
        raise CheckFailure(
            "transfer scoring credited a company item buried among fruits"
        )
    if transfer_verdict(None, members_by_type, anchors, "apple_fruit"):
        raise CheckFailure("transfer scoring credited an abstention")


def selftest_closure_can_fail(frame: WorkingFrame) -> None:
    dangling = WirRelation(
        relation_id="rel:selftest:dangling",
        relation_type="instance_of",
        source_object_id="occ:s99:苹果",
        target_object_id="type:苹果:999",
    )
    try:
        check_frame_wir_closure(frame, extra_relations=(dangling,))
    except CheckFailure:
        return
    raise CheckFailure("frame closure check accepted a dangling relation")


def selftest_tamper_detected() -> None:
    tamper_path = TEST_TYPE_STORE.parent / "selftest_recall_tampered.json"
    document = json.loads(TEST_TYPE_STORE.read_text(encoding="utf-8"))
    document["occurrences"][0]["sentence_text"] = "被改写的观察"
    tamper_path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    try:
        load_type_store(tamper_path)
    except StoreIntegrityError:
        tamper_path.unlink()
        return
    raise CheckFailure("tampered recall store was loaded without complaint")


def selftest_gate_can_fail(
    records, members, provider, probe_text: str
) -> None:
    disabled = build_working_frame(
        probe_text, "gate_off", records, members, {}, provider, threshold=-1.0
    )
    try:
        assert_all_abstained(disabled)
    except CheckFailure:
        return
    raise CheckFailure(
        "disabling the gate changed nothing — abstain check cannot fail"
    )


def selftest_winners_relevance_can_fail(frame: WorkingFrame) -> None:
    alien = DepositionRecord(
        record_id="rec:selftest:alien",
        content_key=("agent_action", "外星词甲", "外星词乙", False),
        strength=1.0,
        win_count=1,
        lineage=(),
    )
    try:
        validate_winner_relevance(frame, frame.recalled_winners + (alien,))
    except CheckFailure:
        return
    raise CheckFailure("relevance check accepted an alien winner record")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M3d working frame recall check ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable)")
        return 1

    payload, records, relations, by_surface, deposition = build_full_world(provider)
    members = flatten_members(by_surface)
    probe_text = next(
        row["text"]
        for row in payload["items"]
        if row["validation_group"] == "polysemy_split"
    )
    save_type_store(records, relations, by_surface, TEST_TYPE_STORE)
    save_store(deposition, TEST_SEMANTIC_STORE)
    probe_frame = build_working_frame(
        probe_text, "probe", records, members, deposition, provider
    )
    expected_summary = frame_summary(probe_frame)
    print(
        f"[frame] probe={probe_text} summary={expected_summary}"
        f" occurrences={len(probe_frame.occurrences)}"
    )

    score, detail = recall_loo_scoring(payload, provider)
    print(f"[recall-loo] combined score {score}/10 (S=structural, T=recall transfer)")
    for item_id, flags in sorted(detail.items()):
        print(f"  {item_id}: {flags}")
    print()

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("recall_loo_pass_line", lambda: check_pass_line(score))
    run_check(
        "frame_from_store_only",
        lambda: check_frame_from_store_only(probe_text, expected_summary),
    )
    run_check("frame_wir_closure", lambda: check_frame_wir_closure(probe_frame))
    run_check(
        "abstain_honesty",
        lambda: check_abstain_honesty(payload, records, members, provider, probe_text),
    )
    run_check(
        "winners_recall_relevance",
        lambda: check_winners_relevance(payload, records, members, deposition, provider),
    )

    print()
    selftests = (
        ("pass_line_can_fail", selftest_pass_line_can_fail),
        ("transfer_can_fail", selftest_transfer_can_fail),
        ("closure_can_fail", lambda: selftest_closure_can_fail(probe_frame)),
        ("tamper_detected", selftest_tamper_detected),
        (
            "gate_can_fail",
            lambda: selftest_gate_can_fail(records, members, provider, probe_text),
        ),
        ("winners_relevance_can_fail", lambda: selftest_winners_relevance_can_fail(probe_frame)),
    )
    for name, selftest in selftests:
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print(
        f"RESULT: PASS — frames recall from stores alone;"
        f" recall polysemy {score}/10 holds the declared line"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
