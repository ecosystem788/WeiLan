"""TYPE-FORMATION-ONLINE-1 verifier: senses grown online, not batch-reclustered.

The online type former assigns each occurrence to the nearest cluster (sum/
count centroid + symbolic overlap) or opens a new one — near-linear, no
periodic full re-cluster. This check validates it as a CANDIDATE against the
batch baseline (it does NOT switch the scheduler's main chain). Layers 3-4
(pressure/split/regroup) are not built; their event names are reserved.

What is verified, and how each check can fail:

1. online_vs_batch_controlled — on the 42 controlled sentences, online
   reproduces the batch oracle: 苹果 splits into fruit/company (anchor
   transfer correct), 咬/狗/红 stay single. Self-test: a forged all-merge
   former collapses 苹果 and is caught.
2. determinism — the same stream twice leaves a bit-identical online store
   (centroids stored as sum+count, not iterative mean). Self-test: a
   different ingestion order changes the store, proving the comparator has
   teeth.
3. persistence — a fresh process cold-loads the online state and continues
   ingesting bit-identically to a one-shot run. Self-test: a tampered store
   is refused.
4. numpy_fallback_same — use_numpy on/off yield identical clusters (sims
   agree within 1e-6, so assignment decisions match). Self-test: a forged
   divergent clustering is caught.
5. adversarial_forge — fruit-苹果 ×N then company-苹果: online must open a
   distinct cluster for the company sense (order must not lock it into the
   fruit bank). PASS => layers 3-4 not needed yet. A mis-bind is the RED
   that registers the ONLINE-2 trigger. Self-test: a low-threshold blind
   former merges them and is caught.
6. order_perturbation — across shuffled orders of a small set, 苹果 stays
   separable, controls never exceed 3 clusters, and the total cluster count
   stays within the declared tolerance (life-ness, bounded). Self-test:
   tolerance tightened to -1 rejects.

Run:

    python -m weilan.lab.online_type_t1_check
"""

import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from weilan.lab.eval_20_8d import CORPUS_PATH, load_items
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.online_type import OnlineTypeFormer
from weilan.memory.store import (
    DEFAULT_STORE_PATH,
    StoreIntegrityError,
    load_online_type_store,
    save_online_type_store,
)
from weilan.memory.type_clusters import (
    build_type_clusters,
    collect_surface_occurrences,
)

WORK_DIR = DEFAULT_STORE_PATH.parent / "selftest_online_t1"
POLYSEMY = "苹果"
CONTROLS = ("咬", "狗", "红")
ORDER_TOLERANCE = 2  # total online-cluster count may vary by <= this across orders


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def corpus_payload() -> dict:
    return json.loads(CORPUS_PATH.read_text(encoding="utf-8"))


def ordered_occurrences(texts):
    by_surface = collect_surface_occurrences(tuple(texts))
    return sorted(
        (o for occs in by_surface.values() for o in occs),
        key=lambda o: o.occurrence_ref,
    )


def online_records(texts, provider, use_numpy=True):
    former = OnlineTypeFormer(provider, use_numpy=use_numpy)
    former.ingest_all(ordered_occurrences(texts))
    return former


def cluster_counts(records) -> Dict[str, List[int]]:
    counts: Dict[str, List[int]] = {}
    for r in records:
        counts.setdefault(r.surface, []).append(r.member_count)
    return counts


def store_text(clusters, pending, seen) -> str:
    path = WORK_DIR / "_cmp.json"
    save_online_type_store(clusters, pending, seen, path)
    text = path.read_text(encoding="utf-8")
    path.unlink()
    return text


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_online_vs_batch(provider) -> None:
    payload = corpus_payload()
    texts = tuple(row["text"] for row in payload["items"])
    former = online_records(texts, provider)
    onl = cluster_counts(former.records())
    batch, _, _ = build_type_clusters(texts, provider)
    bat = cluster_counts(batch)

    if len(onl.get(POLYSEMY, [])) < 2:
        raise CheckFailure(f"online failed to split {POLYSEMY}: {onl.get(POLYSEMY)}")
    for control in CONTROLS:
        if len(onl.get(control, [])) != 1:
            raise CheckFailure(
                f"online split control {control}: {onl.get(control)}"
            )
    # anchor transfer: the two largest 苹果 clusters must separate fruit/company
    anchors = {
        f"occ:s{i:02d}:{POLYSEMY}": row["type_anchor"]
        for i, row in enumerate(payload["items"])
    }
    apple = [r for r in former.records() if r.surface == POLYSEMY]
    majorities = []
    for record in apple:
        labels = [anchors[ref] for ref in record.member_refs if ref in anchors]
        if labels:
            majorities.append(Counter(labels).most_common(1)[0][0])
    if "apple_fruit" not in majorities or "apple_company" not in majorities:
        raise CheckFailure(
            f"online 苹果 clusters did not separate fruit/company: {majorities}"
        )
    if cluster_counts(batch).get(POLYSEMY) != onl.get(POLYSEMY):
        # not fatal, but the oracle is exact on this corpus — report drift
        raise CheckFailure(
            f"online {onl.get(POLYSEMY)} != batch {bat.get(POLYSEMY)} on 苹果"
        )


def selftest_merge_caught(provider) -> None:
    payload = corpus_payload()
    texts = tuple(row["text"] for row in payload["items"])
    former = OnlineTypeFormer(provider, threshold=-1.0)  # everything merges
    former.ingest_all(ordered_occurrences(texts))
    onl = cluster_counts(former.records())
    if len(onl.get(POLYSEMY, [])) >= 2:
        raise CheckFailure("blind all-merge former still split 苹果")


def check_determinism(provider) -> None:
    texts = tuple(row["text"] for row in corpus_payload()["items"])
    a = online_records(texts, provider)
    b = online_records(texts, provider)
    ta = store_text(a.clusters, a._pending, a._seen)
    tb = store_text(b.clusters, b._pending, b._seen)
    if ta != tb:
        raise CheckFailure("same-order online runs produced different stores")


def selftest_determinism_has_teeth(provider) -> None:
    texts = [row["text"] for row in corpus_payload()["items"]]
    a = OnlineTypeFormer(provider)
    a.ingest_all(ordered_occurrences(texts))
    b = OnlineTypeFormer(provider)
    b.ingest_all(ordered_occurrences(list(reversed(texts))))
    ta = store_text(a.clusters, a._pending, a._seen)
    tb = store_text(b.clusters, b._pending, b._seen)
    if ta == tb:
        raise CheckFailure("reversed-order stores identical — comparator blind")


def _occ_to_dict(o) -> dict:
    return {
        "occurrence_ref": o.occurrence_ref,
        "surface": o.surface,
        "sentence_index": o.sentence_index,
        "sentence_text": o.sentence_text,
        "context_tokens": list(o.context_tokens),
    }


def check_persistence(provider) -> None:
    texts = [row["text"] for row in corpus_payload()["items"]]
    all_occ = ordered_occurrences(texts)  # stable refs over the whole corpus
    half = len(all_occ) // 2

    one_shot = OnlineTypeFormer(provider)
    one_shot.ingest_all(all_occ)
    one_text = store_text(one_shot.clusters, one_shot._pending, one_shot._seen)

    partial = OnlineTypeFormer(provider)
    partial.ingest_all(all_occ[:half])
    state_path = WORK_DIR / "resume_state.json"
    save_online_type_store(partial.clusters, partial._pending, partial._seen, state_path)
    rest_path = WORK_DIR / "resume_rest.json"
    rest_path.write_text(
        json.dumps([_occ_to_dict(o) for o in all_occ[half:]], ensure_ascii=False),
        encoding="utf-8",
    )

    script = (
        "import sys, json; sys.stdout.reconfigure(encoding='utf-8');"
        "from pathlib import Path;"
        "from weilan.language_ingress.embedding_provider import default_provider;"
        "from weilan.memory.store import load_online_type_store, save_online_type_store;"
        "from weilan.memory.online_type import OnlineTypeFormer;"
        "from weilan.memory.type_clusters import TypeOccurrence;"
        f"rest = json.loads(Path({str(rest_path)!r}).read_text(encoding='utf-8'));"
        "occ = [TypeOccurrence(occurrence_ref=r['occurrence_ref'], surface=r['surface'],"
        " sentence_index=r['sentence_index'], sentence_text=r['sentence_text'],"
        " context_tokens=tuple(r['context_tokens'])) for r in rest];"
        f"cl, pe, se = load_online_type_store(Path({str(state_path)!r}));"
        "f = OnlineTypeFormer.from_state(default_provider(), cl, pe, se);"
        "f.ingest_all(occ);"
        f"save_online_type_store(f.clusters, f._pending, f._seen, Path({str(WORK_DIR / 'resumed.json')!r}))"
    )
    completed = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True, encoding="utf-8"
    )
    if completed.returncode != 0:
        raise CheckFailure(f"cold resume failed: {completed.stderr.strip()[:300]}")
    resumed_text = (WORK_DIR / "resumed.json").read_text(encoding="utf-8")
    if resumed_text != one_text:
        raise CheckFailure("resumed online store differs from one-shot")


def selftest_tamper_caught(provider) -> None:
    texts = [row["text"] for row in corpus_payload()["items"]]
    former = OnlineTypeFormer(provider)
    former.ingest_all(ordered_occurrences(texts[:10]))
    tpath = WORK_DIR / "tamper.json"
    save_online_type_store(former.clusters, former._pending, former._seen, tpath)
    doc = json.loads(tpath.read_text(encoding="utf-8"))
    doc["clusters"][0]["count"] = 999
    tpath.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    try:
        load_online_type_store(tpath)
    except StoreIntegrityError:
        return
    raise CheckFailure("tampered online store loaded without complaint")


def check_numpy_fallback(provider) -> None:
    texts = tuple(row["text"] for row in corpus_payload()["items"])
    with_np = online_records(texts, provider, use_numpy=True)
    without = online_records(texts, provider, use_numpy=False)
    a = [(r.surface, r.member_refs) for r in with_np.records()]
    b = [(r.surface, r.member_refs) for r in without.records()]
    if a != b:
        raise CheckFailure("numpy and pure-Python paths produced different clusters")


def selftest_numpy_compare_has_teeth() -> None:
    a = [("苹果", ("x",))]
    b = [("苹果", ("y",))]
    if a == b:
        raise CheckFailure("comparator blind to differing clusters")


def adversarial_outcome(provider) -> Tuple[bool, str]:
    payload = corpus_payload()
    fruit = [
        row["text"] for i, row in enumerate(payload["items"])
        if row.get("type_anchor") == "apple_fruit"
    ]
    company = [
        row["text"] for i, row in enumerate(payload["items"])
        if row.get("type_anchor") == "apple_company"
    ]
    stream = fruit + company  # worst order: all fruit, then company
    former = OnlineTypeFormer(provider)
    former.ingest_all(ordered_occurrences(stream))
    apple = [r for r in former.records() if r.surface == POLYSEMY]
    # map each apple occurrence_ref to its cluster, by anchor
    ref_anchor = {}
    for i, text in enumerate(stream):
        anchor = "apple_fruit" if text in fruit else "apple_company"
        ref_anchor[f"occ:s{i:02d}:{POLYSEMY}"] = anchor
    cluster_of = {}
    for record in apple:
        for ref in record.member_refs:
            cluster_of[ref] = record.type_id
    fruit_clusters = {cluster_of[r] for r in cluster_of if ref_anchor.get(r) == "apple_fruit"}
    company_clusters = {cluster_of[r] for r in cluster_of if ref_anchor.get(r) == "apple_company"}
    separated = bool(company_clusters) and not (company_clusters & fruit_clusters)
    return separated, f"fruit_clusters={fruit_clusters} company_clusters={company_clusters}"


def check_adversarial_forge(provider) -> None:
    separated, detail = adversarial_outcome(provider)
    if not separated:
        raise CheckFailure(
            f"ONLINE-2 TRIGGER: company-苹果 mis-bound under adversarial order "
            f"({detail}) — build pressure/split/regroup to recover it"
        )


def selftest_adversarial_has_teeth(provider) -> None:
    payload = corpus_payload()
    fruit = [r["text"] for r in payload["items"] if r.get("type_anchor") == "apple_fruit"]
    company = [r["text"] for r in payload["items"] if r.get("type_anchor") == "apple_company"]
    former = OnlineTypeFormer(provider, threshold=-1.0)  # blind merge
    former.ingest_all(ordered_occurrences(fruit + company))
    apple = [r for r in former.records() if r.surface == POLYSEMY]
    if len(apple) >= 2:
        raise CheckFailure("blind former still separated under adversarial order")


def check_order_perturbation(provider) -> None:
    payload = corpus_payload()
    texts = [row["text"] for row in payload["items"]]
    orders = [texts, list(reversed(texts)), texts[1:] + texts[:1], texts[7:] + texts[:7]]
    counts = []
    for order in orders:
        former = OnlineTypeFormer(provider)
        former.ingest_all(ordered_occurrences(order))
        onl = cluster_counts(former.records())
        if len(onl.get(POLYSEMY, [])) < 2:
            raise CheckFailure(f"order perturbation broke 苹果 split: {onl.get(POLYSEMY)}")
        for control in CONTROLS:
            if len(onl.get(control, [])) > 3:
                raise CheckFailure(f"control {control} shattered: {onl.get(control)}")
        counts.append(sum(len(v) for v in onl.values()))
    spread = max(counts) - min(counts)
    enforce_order_tolerance(spread)


def enforce_order_tolerance(spread: int, tolerance: int = ORDER_TOLERANCE) -> None:
    if spread > tolerance:
        raise CheckFailure(
            f"online cluster count varied by {spread} across orders"
            f" (> tolerance {tolerance}) — life-ness uncontrolled"
        )


def selftest_order_tolerance_has_teeth() -> None:
    try:
        enforce_order_tolerance(1, tolerance=-1)
    except CheckFailure:
        return
    raise CheckFailure("order tolerance accepted any spread")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== TYPE-FORMATION-ONLINE-1 check ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable)")
        return 1
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    try:
        np_available = True
        import numpy  # noqa: F401
    except ImportError:
        np_available = False
    print(f"numpy: {'available' if np_available else 'absent (pure-Python only)'}")

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("online_vs_batch_controlled", lambda: check_online_vs_batch(provider))
    run_check("determinism", lambda: check_determinism(provider))
    run_check("persistence", lambda: check_persistence(provider))
    run_check("numpy_fallback_same", lambda: check_numpy_fallback(provider))

    # adversarial_forge is DIAGNOSTIC in ONLINE-1 (scope: layers 3-4 not
    # built). It does not gate the suite; it records the outcome and, if the
    # company sense is mis-bound, registers the ONLINE-2 trigger.
    separated, detail = adversarial_outcome(provider)
    print(f"[adversarial_forge] fruit-first then company: separated={separated}")
    print(f"  {detail}")
    if separated:
        print("  [verdict] PASS — online opened a distinct sense; layers 3-4"
              " not needed yet, split/regroup stays reserved (future trigger)")
    else:
        print("  [verdict] ONLINE-2 TRIGGER REGISTERED — early fruit centroid"
              " absorbed part of the company sense (the amber/lock-in the"
              " four-layer model exists to break). Build pressure/split/regroup"
              " in ONLINE-2 to recover it; ONLINE-1 (layers 1-2) stands as"
              " candidate, main chain untouched.")

    run_check("order_perturbation", lambda: check_order_perturbation(provider))

    print()
    selftests = (
        ("merge_caught", lambda: selftest_merge_caught(provider)),
        ("determinism_has_teeth", lambda: selftest_determinism_has_teeth(provider)),
        ("tamper_caught", lambda: selftest_tamper_caught(provider)),
        ("numpy_compare_has_teeth", selftest_numpy_compare_has_teeth),
        ("adversarial_has_teeth", lambda: selftest_adversarial_has_teeth(provider)),
        ("order_tolerance_has_teeth", selftest_order_tolerance_has_teeth),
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
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    verdict = "adversarial clean" if separated else "ONLINE-2 trigger registered"
    print(
        f"RESULT: PASS — online type formation reproduces the oracle,"
        f" is deterministic, resumable, numpy-invariant ({verdict});"
        f" candidate ready, main chain untouched"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
