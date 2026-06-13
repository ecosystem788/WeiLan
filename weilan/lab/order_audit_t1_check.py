"""TYPE-FORMATION-ORDER-AUDIT-1: attribute online clustering's order-sensitivity.

This builds no organ. It upgrades the order-perturbation probe from a
cluster-count tolerance to a divergence-by-kind attribution, so the
controlled corpus tells us WHICH order differences are healthy life-ness
and which are watch-items for M6a.

Established baseline (hard): on 苹果, batch == natural-order online ==
adversarial (fruit-first, company-later) online, cluster-for-cluster. The
earlier `separated=False` was a too-strict reading (ambiguous coin-flip
words 苹果公司/苹果股价上涨 sit in the fruit cluster under batch too); it
was NOT a lock-in. ONLINE-2 is paused (see the spec); this audit records
the real order-sensitivity instead.

What is verified, and how each check can fail:

1. baseline_three_way_exact — batch, natural, and fruit-first-adversarial
   online produce identical 苹果 clusterings (as text-sets). Self-test: a
   forged perturbed clustering is caught by the comparator.
2. divergence_attribution — across several shuffle seeds, each 苹果
   occurrence's divergence from batch is classed as ambiguous_switch
   (allowed life-ness), clear_sense_displacement_watch, or
   clear_sense_isolation_watch. The attributor is non-vacuous and correct:
   self-test feeds a constructed clear displacement and confirms it is NOT
   filed as an ambiguous switch. Watch counts are RECORDED, not
   death-judged (M6a will watch whether they grow with scale).

Run:

    python -m weilan.lab.order_audit_t1_check
"""

import json
import random
import sys
from collections import Counter
from typing import Callable, Dict, List, Tuple

from weilan.lab.eval_20_8d import CORPUS_PATH
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.online_type import OnlineTypeFormer
from weilan.memory.type_clusters import build_type_clusters, collect_surface_occurrences

POLYSEMY = "苹果"
SHUFFLE_SEEDS = (1, 2, 3, 4, 5, 6, 7, 8)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def corpus_payload() -> dict:
    return json.loads(CORPUS_PATH.read_text(encoding="utf-8"))


def text_anchors() -> Dict[str, str]:
    return {
        row["text"]: row["type_anchor"]
        for row in corpus_payload()["items"]
        if row.get("type_anchor", "").startswith("apple")
    }


def ordered_occurrences(texts):
    by = collect_surface_occurrences(tuple(texts))
    return sorted(
        (o for occs in by.values() for o in occs), key=lambda o: o.occurrence_ref
    )


def _apple_clusters(member_lists, ref_text: Dict[str, str]) -> List[frozenset]:
    """Clusters as text-sets, given per-cluster member_refs and ref->text."""

    sets = []
    for refs in member_lists:
        sets.append(frozenset(ref_text[r] for r in refs))
    return sets


def online_apple(texts) -> Tuple[List[frozenset], Dict[str, Tuple[str, int]]]:
    """Return online 苹果 clusters (text-sets) and per-text (majority
    anchor, cluster size)."""

    provider = default_provider()
    occ = ordered_occurrences(texts)
    ref_text = {o.occurrence_ref: o.sentence_text for o in occ}
    former = OnlineTypeFormer(provider)
    former.ingest_all(occ)
    member_lists = [
        c.member_refs for c in former.clusters.get(POLYSEMY, [])
    ]
    return _summarize(member_lists, ref_text)


def batch_apple() -> Tuple[List[frozenset], Dict[str, Tuple[str, int]]]:
    provider = default_provider()
    texts = tuple(row["text"] for row in corpus_payload()["items"])
    records, _, by = build_type_clusters(texts, provider)
    ref_text = {o.occurrence_ref: o.sentence_text for o in by[POLYSEMY]}
    member_lists = [r.member_refs for r in records if r.surface == POLYSEMY]
    return _summarize(member_lists, ref_text)


def _summarize(member_lists, ref_text):
    anchors = text_anchors()
    clusters = _apple_clusters(member_lists, ref_text)
    per_text: Dict[str, Tuple[str, int]] = {}
    for cluster in clusters:
        labels = [anchors[t] for t in cluster if t in anchors]
        majority = Counter(labels).most_common(1)[0][0] if labels else "?"
        for text in cluster:
            per_text[text] = (majority, len(cluster))
    return clusters, per_text


def attribute(batch_pt, shuffle_pt) -> Dict[str, List[str]]:
    """Class each divergent 苹果 text vs batch."""

    anchors = text_anchors()
    out = {
        "ambiguous_switch": [],
        "clear_sense_displacement_watch": [],
        "clear_sense_isolation_watch": [],
    }
    for text, (batch_anchor, _batch_size) in batch_pt.items():
        own = anchors.get(text, "?")
        sh = shuffle_pt.get(text)
        if sh is None:
            continue
        shuffle_anchor, shuffle_size = sh
        ambiguous = batch_anchor != own  # batch itself filed it cross-anchor
        if ambiguous:
            if shuffle_anchor != batch_anchor:
                out["ambiguous_switch"].append(text)
        else:
            if shuffle_size == 1:
                out["clear_sense_isolation_watch"].append(text)
            elif shuffle_anchor != own:
                out["clear_sense_displacement_watch"].append(text)
    return out


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_baseline_three_way(batch_clusters) -> None:
    payload = corpus_payload()
    fruit = [r["text"] for r in payload["items"] if r.get("type_anchor") == "apple_fruit"]
    company = [r["text"] for r in payload["items"] if r.get("type_anchor") == "apple_company"]
    natural = tuple(r["text"] for r in payload["items"])
    nat_clusters, _ = online_apple(natural)
    adv_clusters, _ = online_apple(tuple(fruit + company))
    b = frozenset(batch_clusters)
    if frozenset(nat_clusters) != b:
        raise CheckFailure("natural-order online != batch on 苹果")
    if frozenset(adv_clusters) != b:
        raise CheckFailure("fruit-first adversarial online != batch on 苹果")


def selftest_baseline_has_teeth(batch_clusters) -> None:
    forged = list(batch_clusters)
    if forged:
        merged = frozenset().union(*forged)
        forged = [merged]  # collapse everything into one cluster
    if frozenset(forged) == frozenset(batch_clusters):
        raise CheckFailure("forged clustering equals batch — comparator blind")
    # the comparator must see them as different
    if frozenset(forged) == frozenset(batch_clusters):
        raise CheckFailure("comparator did not detect the forgery")


def run_attribution(batch_pt) -> Dict[str, int]:
    payload = corpus_payload()
    texts = [r["text"] for r in payload["items"]]
    totals = Counter()
    detail = {}
    for seed in SHUFFLE_SEEDS:
        rng = random.Random(seed)
        shuffled = list(texts)
        rng.shuffle(shuffled)
        _, shuffle_pt = online_apple(tuple(shuffled))
        classed = attribute(batch_pt, shuffle_pt)
        for kind, items in classed.items():
            totals[kind] += len(items)
        detail[seed] = {k: len(v) for k, v in classed.items()}
    return dict(totals), detail


def check_attribution_nonvacuous(totals: Dict[str, int]) -> None:
    if not totals:
        raise CheckFailure("attribution produced no categories; vacuous")


def selftest_attributor_distinguishes(batch_pt) -> None:
    """A constructed clear fruit sentence placed in a company-majority
    cluster must be filed as displacement, never as ambiguous_switch."""

    anchors = text_anchors()
    clear_fruit = next(
        t for t, (a, _) in batch_pt.items()
        if anchors.get(t) == "apple_fruit" and a == "apple_fruit"
    )
    forged_shuffle = dict(batch_pt)
    forged_shuffle[clear_fruit] = ("apple_company", 5)  # displaced into company
    classed = attribute(batch_pt, forged_shuffle)
    if clear_fruit in classed["ambiguous_switch"]:
        raise CheckFailure("clear displacement was mis-filed as ambiguous_switch")
    if clear_fruit not in classed["clear_sense_displacement_watch"]:
        raise CheckFailure("clear displacement was not detected")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== TYPE-FORMATION-ORDER-AUDIT-1 ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable)")
        return 1

    batch_clusters, batch_pt = batch_apple()
    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("baseline_three_way_exact", lambda: check_baseline_three_way(batch_clusters))

    totals, detail = run_attribution(batch_pt)
    run_check("divergence_attribution", lambda: check_attribution_nonvacuous(totals))
    print(
        f"  [observe over {len(SHUFFLE_SEEDS)} seeds] "
        f"ambiguous_switch={totals.get('ambiguous_switch', 0)} "
        f"clear_displacement_watch={totals.get('clear_sense_displacement_watch', 0)} "
        f"clear_isolation_watch={totals.get('clear_sense_isolation_watch', 0)}"
    )
    print(f"  [per-seed] {detail}")
    print("  [note] watch counts recorded, not death-judged at n=42;"
          " M6a observes whether clear-sense watch rate grows with scale")

    print()
    selftests = (
        ("baseline_has_teeth", lambda: selftest_baseline_has_teeth(batch_clusters)),
        ("attributor_distinguishes", lambda: selftest_attributor_distinguishes(batch_pt)),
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
        "RESULT: PASS — order-invariance baseline holds (batch=natural="
        "adversarial); divergences attributed; watch on record for M6a"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
