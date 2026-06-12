"""M3f verifier: corpus expansion 42 -> 318 (learning corpus joins the world).

What is verified, and how each check can fail (declared in
specs/M3f_corpus_expansion_design.md before the corpus was generated):

1. no_annotation_fields — the learning corpus carries raw text only; any
   scoring field in any row fails (self-test injects type_anchor).
2. ingestion_zero_oov — all 276 sentences tokenize fully in-lexicon
   (self-test: an OOV sentence is caught).
3. scale_integrity — the combined 318-sentence competition conserves q in
   every slot at every step; the combined deposition store has a closed
   lineage (strength recomputable) and survives roundtrip; tampering is
   refused (self-test).
4. exam_floor — the 42 exam items, re-scored by resubstitution inside the
   combined world, stay >= 30/36. Below the floor is the declared
   degradation line: accumulation harmed judgment (self-test: 29 rejected).
5. new_polysemy_splits — at unchanged global parameters, 米 and 光 split
   into >= 2 clusters each; the five new monosemous controls stay within
   [1, 3] clusters with every cluster >= 2 members (line revised after the
   criterion-v2 second exam, user-approved, recorded in the M3f spec:
   certificate-bearing frame splits are legitimate type structure; the
   uncertified v1-style shatter cannot pass this bound); 苹果 keeps <= 5
   clusters (self-tests: forged single-cluster 米, forged over-split
   control, and a forged singleton cluster are all caught).
6. abstention_observed — unknown_or_defer share over learning-sentence
   slots is measured and reported (observation metric, no pass line by
   declaration; self-test: an empty measurement path is rejected).

Run:

    python -m weilan.lab.corpus_expansion_m3f_check
"""

import json
import sys
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from weilan.lab.eval_20_8d import CORPUS_PATH, evaluate_item, load_items, winners_of
from weilan.language_ingress.embedding_provider import default_provider
from weilan.language_ingress.tokenizer import tokenize
from weilan.memory.deposition import deposit_winners
from weilan.memory.store import (
    DEFAULT_STORE_PATH,
    StoreIntegrityError,
    load_store,
    save_store,
)
from weilan.memory.type_clusters import build_type_clusters
from weilan.semantic_competition.slot_competition import run_corpus_competitions

LEARNING_CORPUS = Path("corpus") / "learning_276_m3f" / "corpus.json"
EXAM_FLOOR = 30
EXPECTED_LEARNING_COUNT = 276
NEW_POLYSEMY = ("米", "光")
NEW_CONTROLS = ("鱼", "鸟", "树", "桥", "船")
CONTROL_MAX_CLUSTERS = 3
APPLE_MAX_CLUSTERS = 5
FORBIDDEN_FIELDS = (
    "type_anchor", "expected_role", "validation_group", "contrast_key",
    "semantic_family", "label", "annotation",
)
TEST_STORE = DEFAULT_STORE_PATH.parent / "selftest_m3f_store.json"


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def load_learning_rows() -> Tuple[dict, ...]:
    payload = json.loads(LEARNING_CORPUS.read_text(encoding="utf-8"))
    return tuple(payload["items"])


def build_combined_world():
    exam_items = load_items()
    learning_rows = load_learning_rows()
    exam_texts = tuple(item.text for item in exam_items)
    learning_texts = tuple(row["text"] for row in learning_rows)
    combined = exam_texts + learning_texts
    run = run_corpus_competitions(combined)
    return exam_items, learning_rows, combined, run


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_no_annotation_fields(rows) -> None:
    for row in rows:
        for field in row:
            if field in FORBIDDEN_FIELDS:
                raise CheckFailure(
                    f"learning corpus row {row.get('sentence_id')} carries"
                    f" annotation field {field!r}"
                )
    if len(rows) != EXPECTED_LEARNING_COUNT:
        raise CheckFailure(
            f"learning corpus has {len(rows)} rows;"
            f" declared {EXPECTED_LEARNING_COUNT}"
        )


def check_ingestion_zero_oov(rows) -> None:
    for row in rows:
        bad = [t.text for t in tokenize(row["text"]) if not t.in_lexicon]
        if bad:
            raise CheckFailure(
                f"OOV tokens {bad} in {row['sentence_id']}: {row['text']}"
            )


def check_scale_integrity(run) -> Dict:
    for sentence in run.sentences:
        for result in sentence.slot_results:
            if not result.q_conserved_all_steps:
                raise CheckFailure(
                    f"q conservation broken at {result.sentence_ref}"
                    f" slot {result.slot_key}"
                )
    all_results = tuple(r for s in run.sentences for r in s.slot_results)
    records = deposit_winners({}, all_results)
    for record in records.values():
        recomputed = round(sum(e.margin for e in record.lineage), 6)
        if abs(recomputed - record.strength) > 1e-6:
            raise CheckFailure(
                f"lineage does not recompute strength for {record.record_id}"
            )
    save_store(records, TEST_STORE)
    reloaded = load_store(TEST_STORE)
    if set(reloaded) != set(records):
        raise CheckFailure("combined store roundtrip changed the record set")
    return records


def check_exam_floor(exam_items, run) -> Tuple[int, int]:
    verdicts = [
        evaluate_item(item, winners_of(run.sentences[index].slot_results))
        for index, item in enumerate(exam_items)
    ]
    correct = sum(1 for v in verdicts if v.scoreable and v.correct)
    scoreable = sum(1 for v in verdicts if v.scoreable)
    enforce_exam_floor(correct)
    return correct, scoreable


def enforce_exam_floor(correct: int) -> None:
    if correct < EXAM_FLOOR:
        raise CheckFailure(
            f"combined-world exam score {correct}/36 fell below floor"
            f" {EXAM_FLOOR}/36 — accumulation harmed judgment"
            f" (declared degradation line)"
        )


def cluster_counts(records) -> Tuple[Dict[str, int], Dict[str, int]]:
    counts: Dict[str, int] = {}
    min_sizes: Dict[str, int] = {}
    for record in records:
        counts[record.surface] = counts.get(record.surface, 0) + 1
        min_sizes[record.surface] = min(
            min_sizes.get(record.surface, record.member_count),
            record.member_count,
        )
    return counts, min_sizes


def check_new_polysemy_splits(
    counts: Dict[str, int], min_sizes: Dict[str, int]
) -> None:
    for surface in NEW_POLYSEMY:
        if counts.get(surface, 0) < 2:
            raise CheckFailure(
                f"polysemy surface {surface} formed"
                f" {counts.get(surface, 0)} cluster(s); expected >= 2"
            )
    for surface in NEW_CONTROLS:
        count = counts.get(surface, 0)
        if not 1 <= count <= CONTROL_MAX_CLUSTERS:
            raise CheckFailure(
                f"monosemous control {surface}: {count} clusters outside"
                f" [1, {CONTROL_MAX_CLUSTERS}] (revised line, M3f spec)"
            )
        if min_sizes.get(surface, 0) < 2:
            raise CheckFailure(
                f"control {surface} has a singleton cluster"
                f" (size {min_sizes.get(surface, 0)}) — 2+2 rule violated"
            )
    apple = counts.get("苹果", 0)
    if apple == 0 or apple > APPLE_MAX_CLUSTERS:
        raise CheckFailure(
            f"苹果 cluster count {apple} outside (0, {APPLE_MAX_CLUSTERS}]"
        )


def measure_abstention(learning_rows, run) -> Tuple[int, int, float]:
    offset = len(run.sentences) - len(learning_rows)
    deferred = 0
    total = 0
    for sentence in run.sentences[offset:]:
        for result in sentence.slot_results:
            total += 1
            if result.deferred or result.final_winner_role == "unknown_or_defer":
                deferred += 1
    if total == 0:
        raise CheckFailure("abstention measurement saw zero learning slots")
    return deferred, total, deferred / total


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_annotation_detected() -> None:
    poisoned = (
        {"sentence_id": "x", "text": "好句子", "type_anchor": "smuggled"},
    ) + tuple({"sentence_id": f"p{i}", "text": "好"} for i in range(275))
    try:
        check_no_annotation_fields(poisoned)
    except CheckFailure:
        return
    raise CheckFailure("annotation scan accepted a smuggled type_anchor")


def selftest_oov_detected() -> None:
    rows = ({"sentence_id": "x", "text": "薛定谔的猫"},)
    try:
        check_ingestion_zero_oov(rows)
    except CheckFailure:
        return
    raise CheckFailure("OOV scan accepted out-of-lexicon text")


def selftest_floor_can_fail() -> None:
    try:
        enforce_exam_floor(29)
    except CheckFailure:
        return
    raise CheckFailure("exam floor accepted 29/36")


def selftest_forged_single_polysemy_detected(counts, min_sizes) -> None:
    forged = dict(counts)
    forged["米"] = 1
    try:
        check_new_polysemy_splits(forged, min_sizes)
    except CheckFailure:
        return
    raise CheckFailure("split check accepted a single-cluster 米")


def selftest_forged_split_control_detected(counts, min_sizes) -> None:
    forged = dict(counts)
    forged["桥"] = CONTROL_MAX_CLUSTERS + 1
    try:
        check_new_polysemy_splits(forged, min_sizes)
    except CheckFailure:
        return
    raise CheckFailure("split check accepted a fragmented control")


def selftest_singleton_cluster_detected(counts, min_sizes) -> None:
    forged = dict(min_sizes)
    forged["桥"] = 1
    try:
        check_new_polysemy_splits(counts, forged)
    except CheckFailure:
        return
    raise CheckFailure("split check accepted a singleton control cluster")


def selftest_tamper_detected(records) -> None:
    tamper_path = TEST_STORE.parent / "selftest_m3f_tampered.json"
    save_store(records, tamper_path)
    document = json.loads(tamper_path.read_text(encoding="utf-8"))
    document["records"][0]["strength"] = 999.0
    tamper_path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    try:
        load_store(tamper_path)
    except StoreIntegrityError:
        tamper_path.unlink()
        return
    raise CheckFailure("tampered combined store was loaded without complaint")


def selftest_empty_abstention_rejected() -> None:
    empty_run = type("EmptyRun", (), {"sentences": ()})()
    try:
        measure_abstention((), empty_run)
    except CheckFailure:
        return
    raise CheckFailure("abstention measurement accepted an empty slot set")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M3f corpus expansion check ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable)")
        return 1

    exam_items, learning_rows, combined, run = build_combined_world()
    print(f"[world] sentences={len(combined)} (exam 42 + learning {len(learning_rows)})")

    failures: List[str] = []
    holder: Dict = {}

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("no_annotation_fields", lambda: check_no_annotation_fields(learning_rows))
    run_check("ingestion_zero_oov", lambda: check_ingestion_zero_oov(learning_rows))

    def integrity() -> None:
        holder["records"] = check_scale_integrity(run)

    run_check("scale_integrity", integrity)

    def floor() -> None:
        correct, scoreable = check_exam_floor(exam_items, run)
        holder["exam"] = (correct, scoreable)

    run_check("exam_floor", floor)
    if "exam" in holder:
        print(f"  combined-world exam: {holder['exam'][0]}/{holder['exam'][1]}")

    type_records, _, by_surface = build_type_clusters(combined, provider)
    counts, min_sizes = cluster_counts(type_records)
    interesting = {
        s: counts.get(s, 0)
        for s in NEW_POLYSEMY + NEW_CONTROLS + ("苹果",)
    }
    print(f"  clusters: {interesting} (surfaces clustered: {len(by_surface)})")
    run_check(
        "new_polysemy_splits",
        lambda: check_new_polysemy_splits(counts, min_sizes),
    )

    deferred, total, share = measure_abstention(learning_rows, run)
    print(
        f"[observe] learning-slot abstention: {deferred}/{total}"
        f" = {share:.3f} (observation metric, no pass line)"
    )

    print()
    selftests = (
        ("annotation_detected", selftest_annotation_detected),
        ("oov_detected", selftest_oov_detected),
        ("floor_can_fail", selftest_floor_can_fail),
        ("forged_single_polysemy_detected", lambda: selftest_forged_single_polysemy_detected(counts, min_sizes)),
        ("forged_split_control_detected", lambda: selftest_forged_split_control_detected(counts, min_sizes)),
        ("singleton_cluster_detected", lambda: selftest_singleton_cluster_detected(counts, min_sizes)),
        ("tamper_detected", lambda: selftest_tamper_detected(holder["records"])),
        ("empty_abstention_rejected", selftest_empty_abstention_rejected),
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
    exam_correct, exam_scoreable = holder["exam"]
    print(
        f"RESULT: PASS — 318-sentence world holds: exam"
        f" {exam_correct}/{exam_scoreable} above floor, stores intact,"
        f" new polysemy splits, controls stay whole"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
