"""Check for M6B-CROSSDOMAIN-CORPUS-2 (力 + 结构 clean corpus).

Verifies the built corpus against spec §9 invariants — schema / zero label
leakage / surface×sense slot conservation (75L/25P) / no deferred surface
(压力/波动) / exact-text dedup / four learning orders share one id set /
interrater status is consistent across audit and manifest. Each check is paired
with a mutation self-test that must fail on bad input.

Reads committed ``corpus/crossdomain_m6b_2/`` (not gitignored) — passes on a
fresh clone. In FAST.

Run:

    python -m weilan.lab.crossdomain_corpus_m6b_2_check
"""

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Callable, List

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "corpus" / "crossdomain_m6b_2"
SURFACES = ("力", "结构")
SENSES = ("physical", "abstract")
DEFERRED = ("压力", "波动")
PUBLIC_KEYS = {"sentence_id", "text", "source_ref"}


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def _load():
    learning = json.loads((CORPUS / "learning_corpus.json").read_text(encoding="utf-8"))
    probes = json.loads((CORPUS / "heldout_probes.json").read_text(encoding="utf-8"))
    ledger = [json.loads(l) for l in (CORPUS / "lab_ledger.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    orders = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (CORPUS / "orders").glob("*.json")}
    manifest = json.loads((CORPUS / "manifest.json").read_text(encoding="utf-8"))
    interrater = [json.loads(l) for l in (CORPUS / "interrater_audit.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    return learning, probes, ledger, orders, manifest, interrater


# --- pure checks (data in, raise on violation) ----------------------------

def check_no_leakage(public_rows: list) -> None:
    for r in public_rows:
        if set(r) != PUBLIC_KEYS:
            raise CheckFailure(
                f"learning/probe row leaks labels: keys {set(r)} != {PUBLIC_KEYS} ({r.get('sentence_id')})"
            )


def check_slots(ledger: list) -> None:
    slot = Counter((r["target_surface"], r["verification_bucket"], r["split"])
                   for r in ledger if r["target_surface"] in SURFACES)
    for surface in SURFACES:
        for sense in SENSES:
            l = slot[(surface, f"{surface}:{sense}", "learning")]
            p = slot[(surface, f"{surface}:{sense}", "heldout_probe")]
            if (l, p) != (75, 25):
                raise CheckFailure(f"{surface}:{sense} slot = {l}L/{p}P, want 75L/25P")


def check_no_deferred(ledger: list, public_rows: list) -> None:
    bad = [r["sentence_id"] for r in ledger if r["target_surface"] in DEFERRED]
    if bad:
        raise CheckFailure(f"deferred surface(s) in ledger: {bad[:3]}")
    # the deferred surface tokens must not be a TARGET (background/力/结构 may mention them)
    bucket_surfaces = {r["verification_bucket"].split(":")[0] for r in ledger}
    if bucket_surfaces & set(DEFERRED):
        raise CheckFailure(f"deferred verification_bucket present: {bucket_surfaces & set(DEFERRED)}")


def check_dedup(public_rows: list) -> None:
    seen = {}
    for r in public_rows:
        if r["text"] in seen:
            raise CheckFailure(f"duplicate text: {r['sentence_id']} == {seen[r['text']]}")
        seen[r["text"]] = r["sentence_id"]


def check_orders(orders: dict, learning_count: int) -> None:
    if len(orders) != 4:
        raise CheckFailure(f"expected 4 orders, got {len(orders)}")
    idsets = {name: frozenset(x["sentence_id"] for x in rows) for name, rows in orders.items()}
    if len(set(idsets.values())) != 1:
        raise CheckFailure("the four orders do not share one sentence_id set")
    only = next(iter(idsets.values()))
    if len(only) != learning_count:
        raise CheckFailure(f"order id set {len(only)} != learning {learning_count}")


def check_provisional(manifest_status: str, interrater_statuses: list) -> None:
    pending = any(s == "second_review_pending" for s in interrater_statuses)
    if pending and "second_review_pending" not in manifest_status:
        raise CheckFailure(
            "interrater still pending but manifest does not mark second_review_pending"
            " — must not be sold as final double-reviewed"
        )
    if pending and "final_double_reviewed_passed" in manifest_status:
        raise CheckFailure("manifest claims final while second review pending")
    if not pending:
        if not interrater_statuses or any(s != "double_reviewed_passed" for s in interrater_statuses):
            raise CheckFailure("interrater has no pending rows but is not uniformly double_reviewed_passed")
        if "final_double_reviewed_passed" not in manifest_status:
            raise CheckFailure("all interrater rows passed but manifest does not mark final_double_reviewed_passed")
        if "second_review_pending" in manifest_status:
            raise CheckFailure("manifest still claims second_review_pending after all rows passed")


# --- runner + self-tests --------------------------------------------------

def _expect_failure(action: Callable[[], object], message: str) -> None:
    try:
        action()
    except CheckFailure:
        return
    raise CheckFailure(message)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== crossdomain corpus m6b-2 check ==")
    failures: List[str] = []

    if not CORPUS.exists():
        print(f"[check] corpus_exists: FAIL — {CORPUS} missing")
        print("RESULT: FAIL (1 problems)")
        return 1
    learning, probes, ledger, orders, manifest, interrater = _load()
    public = learning + probes

    def run_check(name: str, action: Callable[[], object]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("no_label_leakage", lambda: check_no_leakage(public))
    run_check("slot_conservation_75_25", lambda: check_slots(ledger))
    run_check("no_deferred_surface", lambda: check_no_deferred(ledger, public))
    run_check("exact_text_dedup", lambda: check_dedup(public))
    run_check("four_orders_one_idset", lambda: check_orders(orders, len(learning)))
    run_check("interrater_status_consistent",
              lambda: check_provisional(manifest["status"], [r.get("status") for r in interrater]))

    selftests = (
        ("leakage_detected", lambda: _expect_failure(
            lambda: check_no_leakage([{"sentence_id": "x", "text": "t", "source_ref": "s", "sense": "physical"}]),
            "leakage check missed a planted label field")),
        ("slot_drift_detected", lambda: _expect_failure(
            lambda: check_slots([{"target_surface": "力", "verification_bucket": "力:physical", "split": "learning"}]),
            "slot check missed a 1L/0P bucket")),
        ("deferred_detected", lambda: _expect_failure(
            lambda: check_no_deferred([{"sentence_id": "x", "target_surface": "压力", "verification_bucket": "压力:physical"}], []),
            "deferred check missed a 压力 row")),
        ("dup_detected", lambda: _expect_failure(
            lambda: check_dedup([{"sentence_id": "a", "text": "同"}, {"sentence_id": "b", "text": "同"}]),
            "dedup check missed a duplicate")),
        ("order_drift_detected", lambda: _expect_failure(
            lambda: check_orders({"a": [{"sentence_id": "1"}], "b": [{"sentence_id": "2"}],
                                  "c": [{"sentence_id": "1"}], "d": [{"sentence_id": "1"}]}, 1),
            "order check missed a divergent id set")),
        ("false_final_detected", lambda: _expect_failure(
            lambda: check_provisional("final_double_reviewed_passed", ["second_review_pending"]),
            "provisional check missed a false final claim")),
        ("missing_final_detected", lambda: _expect_failure(
            lambda: check_provisional("provisional_clean_corpus", ["double_reviewed_passed"]),
            "review-status check missed an all-passed audit without a final manifest")),
    )
    for name, st in selftests:
        try:
            st()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    review_label = "final double-reviewed" if "final_double_reviewed_passed" in manifest["status"] else "provisional"
    print(f"RESULT: PASS — 力+结构 {review_label} clean corpus holds "
          "(deferred excluded, slots/leakage/dedup/orders/interrater status OK)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
