"""M3c verifier: cross-sentence type clustering and the polysemy pass line.

What is verified, and how each check can fail:

1. monosemy_control — 咬/狗/红 must each form exactly one cluster. A
   clustering that invents splits where none exist fails before it is
   allowed to claim splits where they do.
2. wir_reference_closure — occurrences, type records and instance_of
   relations form a closed WIR graph under the M3b-adopted WirVerifier;
   a dangling relation fails (and the self-test proves the verifier can
   actually report failure — its first mutation drill in the new chain).
3. type_store_roundtrip — persisted clusters reload identically; checksum
   rejects tampering (self-test).
4. persistence_across_process — a fresh process counts 苹果's type records
   from disk and matches.
5. polysemy_pass_line — combined score (structural OR cluster label
   transfer, leave-one-out, majority of cluster mates' anchors, ties earn
   nothing) must reach >= 8/10. This is the declared M3 pass line; the
   anchor labels live only here in the lab.

A SPLIT_DELTA sensitivity sweep ({0.05, 0.125, 0.25}) is reported for
transparency (criterion v2: ceiling + cohesion gap, declared in the M3f
spec); the verdict is taken at the declared delta only.

Run:

    python -m weilan.lab.type_clusters_m3c_check
"""

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from weilan.lab.eval_20_8d import CORPUS_PATH, load_items, run_leave_one_out
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.store import (
    DEFAULT_TYPE_STORE_PATH,
    StoreIntegrityError,
    load_type_store,
    save_type_store,
)
from weilan.memory.type_clusters import (
    AVG_LINK_THRESHOLD,
    SPLIT_DELTA,
    TypeClusterRecord,
    build_type_clusters,
)
from weilan.wir.object import WirObject
from weilan.wir.verifier import WirVerifier

SWEEP_DELTAS = (0.05, SPLIT_DELTA, 0.25)
MONOSEMY_CONTROLS = ("咬", "狗", "红")
POLYSEMY_SURFACE = "苹果"
PASS_LINE = 8
TEST_TYPE_STORE = DEFAULT_TYPE_STORE_PATH.parent / "selftest_type_store.json"


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def build_world(split_delta: float):
    payload = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    texts = tuple(row["text"] for row in payload["items"])
    anchors = {
        f"occ:s{index:02d}:{POLYSEMY_SURFACE}": row["type_anchor"]
        for index, row in enumerate(payload["items"])
    }
    records, relations, by_surface = build_type_clusters(
        texts, default_provider(), split_delta=split_delta
    )
    return payload, records, relations, by_surface, anchors


def cluster_transfer_verdicts(
    payload, records, relations, anchors
) -> Dict[str, bool]:
    """Leave-one-out anchor transfer for polysemy items; ties earn nothing."""

    assignment = {
        rel.source_object_id: rel.target_object_id for rel in relations
    }
    members = {record.type_id: record.member_refs for record in records}
    verdicts: Dict[str, bool] = {}
    for index, row in enumerate(payload["items"]):
        if row["validation_group"] != "polysemy_split":
            continue
        occurrence_ref = f"occ:s{index:02d}:{POLYSEMY_SURFACE}"
        type_id = assignment.get(occurrence_ref)
        mates = [
            ref for ref in members.get(type_id, ())
            if ref != occurrence_ref and ref in anchors
        ]
        if not mates:
            verdicts[row["item_id"]] = False
            continue
        counts = Counter(anchors[ref] for ref in mates)
        ranked = counts.most_common()
        tied = len(ranked) > 1 and ranked[0][1] == ranked[1][1]
        verdicts[row["item_id"]] = (not tied) and ranked[0][0] == row["type_anchor"]
    return verdicts


def combined_polysemy_score(items, payload, records, relations, anchors) -> Tuple[int, Dict[str, str]]:
    structural = {
        v.item_id: v.correct
        for v in run_leave_one_out(items).verdicts
        if v.scoreable and v.validation_group == "polysemy_split"
    }
    transfer = cluster_transfer_verdicts(payload, records, relations, anchors)
    detail: Dict[str, str] = {}
    score = 0
    for item_id in structural:
        s_ok = structural[item_id]
        t_ok = transfer.get(item_id, False)
        if s_ok or t_ok:
            score += 1
        detail[item_id] = (
            f"{'S' if s_ok else '-'}{'T' if t_ok else '-'}"
        )
    return score, detail


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_monosemy_control(records: Tuple[TypeClusterRecord, ...]) -> None:
    for surface in MONOSEMY_CONTROLS:
        clusters = [r for r in records if r.surface == surface]
        if len(clusters) != 1:
            raise CheckFailure(
                f"monosemous control {surface} split into {len(clusters)} clusters"
            )


def check_wir_closure(by_surface, records, relations) -> None:
    objects = {}
    for occurrences in by_surface.values():
        for occurrence in occurrences:
            objects[occurrence.occurrence_ref] = WirObject(
                object_id=occurrence.occurrence_ref,
                object_type="surface_occurrence",
                identity=(occurrence.surface, occurrence.sentence_index),
                source="type_clusters_m3c",
            )
    for record in records:
        objects[record.type_id] = WirObject(
            object_id=record.type_id,
            object_type="type_cluster",
            identity=(record.surface, record.member_count),
            source="type_clusters_m3c",
        )
    relation_registry = {rel.relation_id: rel for rel in relations}
    state = type(
        "TypeWirState", (),
        {
            "objects": objects,
            "relations": relation_registry,
            "events": {},
            "operators": {},
            "guards": {},
        },
    )()
    result = WirVerifier().verify_minimal_state(state)
    if not result["wir_state_structurally_valid"]:
        raise CheckFailure(
            f"WIR closure invalid: dangling="
            f"{result['dangling_relation_ref_count']}"
        )


def check_type_store_roundtrip(records, relations, by_surface) -> None:
    save_type_store(records, relations, by_surface, TEST_TYPE_STORE)
    loaded_records, loaded_relations, loaded_occurrences = load_type_store(
        TEST_TYPE_STORE
    )
    if set(r.type_id for r in loaded_records) != set(r.type_id for r in records):
        raise CheckFailure("roundtrip lost or invented type records")
    if len(loaded_relations) != len(relations):
        raise CheckFailure("roundtrip changed relation count")
    expected_occurrences = sum(len(m) for m in by_surface.values())
    if len(loaded_occurrences) != expected_occurrences:
        raise CheckFailure("roundtrip changed occurrence context count")


def check_persistence_across_process(records) -> None:
    expected = sum(1 for r in records if r.surface == POLYSEMY_SURFACE)
    script = (
        "import sys; sys.stdout.reconfigure(encoding='utf-8');"
        "from pathlib import Path;"
        "from weilan.memory.store import load_type_store;"
        f"records, relations, occurrences = load_type_store(Path({str(TEST_TYPE_STORE)!r}));"
        f"print(sum(1 for r in records if r.surface == '\\u82f9\\u679c'))"
    )
    completed = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True, text=True, encoding="utf-8",
    )
    if completed.returncode != 0:
        raise CheckFailure(f"fresh process failed: {completed.stderr.strip()[:200]}")
    if int(completed.stdout.strip()) != expected:
        raise CheckFailure(
            f"fresh process counted {completed.stdout.strip()} 苹果 types;"
            f" expected {expected}"
        )


def check_pass_line(score: int) -> None:
    if score < PASS_LINE:
        raise CheckFailure(
            f"combined polysemy score {score}/10 below declared pass line"
            f" {PASS_LINE}/10"
        )


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_wir_closure_can_fail(by_surface, records, relations) -> None:
    from weilan.wir.relation import WirRelation

    dangling = relations + (
        WirRelation(
            relation_id="rel:selftest:dangling",
            relation_type="instance_of",
            source_object_id="occ:s99:苹果",
            target_object_id="type:苹果:999",
        ),
    )
    try:
        check_wir_closure(by_surface, records, dangling)
    except CheckFailure:
        return
    raise CheckFailure("WIR closure check accepted a dangling relation")


def selftest_transfer_can_fail(payload, anchors) -> None:
    fruit_refs = tuple(
        f"occ:s{i:02d}:苹果"
        for i, row in enumerate(payload["items"])
        if row.get("type_anchor") == "apple_fruit"
    )[:3]
    company_ref = next(
        f"occ:s{i:02d}:苹果"
        for i, row in enumerate(payload["items"])
        if row.get("type_anchor") == "apple_company"
        and row["validation_group"] == "polysemy_split"
    )
    from weilan.wir.relation import WirRelation

    bad_record = TypeClusterRecord(
        type_id="type:苹果:bad", surface="苹果",
        member_refs=fruit_refs + (company_ref,),
        member_count=len(fruit_refs) + 1,
        mean_internal_similarity=1.0,
    )
    bad_relations = tuple(
        WirRelation(
            relation_id=f"rel:selftest:{ref}", relation_type="instance_of",
            source_object_id=ref, target_object_id="type:苹果:bad",
        )
        for ref in bad_record.member_refs
    )
    verdicts = cluster_transfer_verdicts(payload, (bad_record,), bad_relations, anchors)
    company_item = next(
        row["item_id"]
        for i, row in enumerate(payload["items"])
        if f"occ:s{i:02d}:苹果" == company_ref
    )
    if verdicts.get(company_item, True):
        raise CheckFailure(
            "transfer scoring credited a company item buried among fruits"
        )


def selftest_control_can_fail() -> None:
    split = (
        TypeClusterRecord("type:咬:0", "咬", ("occ:s06:咬",), 1, 1.0),
        TypeClusterRecord("type:咬:1", "咬", ("occ:s09:咬",), 1, 1.0),
    )
    try:
        check_monosemy_control(split)
    except CheckFailure:
        return
    raise CheckFailure("control check accepted a split monosemous surface")


def selftest_tamper_detected(records, relations, by_surface) -> None:
    tamper_path = TEST_TYPE_STORE.parent / "selftest_type_tampered.json"
    save_type_store(records, relations, by_surface, tamper_path)
    document = json.loads(tamper_path.read_text(encoding="utf-8"))
    document["types"][0]["member_count"] = 999
    tamper_path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    try:
        load_type_store(tamper_path)
    except StoreIntegrityError:
        tamper_path.unlink()
        return
    raise CheckFailure("tampered type store was loaded without complaint")


def selftest_pass_line_can_fail() -> None:
    try:
        check_pass_line(6)
    except CheckFailure:
        return
    raise CheckFailure("pass line accepted 6/10")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M3c type clustering check ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable)")
        return 1

    items = load_items()
    payload, records, relations, by_surface, anchors = build_world(SPLIT_DELTA)
    apple = [r for r in records if r.surface == POLYSEMY_SURFACE]
    print(f"[clusters] surfaces={len(by_surface)} 苹果 clusters={len(apple)}")
    for record in apple:
        members = " ".join(ref.split(":")[1] for ref in record.member_refs)
        print(
            f"  {record.type_id} n={record.member_count}"
            f" sim={record.mean_internal_similarity:.3f}: {members}"
        )
    score, detail = combined_polysemy_score(items, payload, records, relations, anchors)
    print(f"[polysemy] combined score {score}/10 (S=structural, T=transfer)")
    for item_id, flags in sorted(detail.items()):
        print(f"  {item_id}: {flags}")
    print()
    print("[sweep] SPLIT_DELTA sensitivity (report only)")
    for split_delta in SWEEP_DELTAS:
        if split_delta == SPLIT_DELTA:
            sweep_score = score
        else:
            p2, r2, rel2, _, a2 = build_world(split_delta)
            sweep_score, _ = combined_polysemy_score(items, p2, r2, rel2, a2)
        marker = " <- declared" if split_delta == SPLIT_DELTA else ""
        print(f"  delta {split_delta}: {sweep_score}/10{marker}")
    print()

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("monosemy_control", lambda: check_monosemy_control(records))
    run_check("wir_reference_closure", lambda: check_wir_closure(by_surface, records, relations))
    run_check("type_store_roundtrip", lambda: check_type_store_roundtrip(records, relations, by_surface))
    run_check("persistence_across_process", lambda: check_persistence_across_process(records))
    run_check("polysemy_pass_line", lambda: check_pass_line(score))

    print()
    selftests = (
        ("wir_closure_can_fail", lambda: selftest_wir_closure_can_fail(by_surface, records, relations)),
        ("transfer_can_fail", lambda: selftest_transfer_can_fail(payload, anchors)),
        ("control_can_fail", selftest_control_can_fail),
        ("tamper_detected", lambda: selftest_tamper_detected(records, relations, by_surface)),
        ("pass_line_can_fail", selftest_pass_line_can_fail),
    )
    for name, selftest in selftests:
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    if not failures:
        path = save_type_store(records, relations, by_surface)
        print(f"\n[store] real type store written: {path}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print(
        f"RESULT: PASS — types are clustered, closed, persistent;"
        f" polysemy {score}/10 clears the declared line"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
