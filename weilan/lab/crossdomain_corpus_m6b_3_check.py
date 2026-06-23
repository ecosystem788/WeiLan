"""Full validation for M6B-CROSSDOMAIN-CORPUS-3 (力 / 流)."""

from __future__ import annotations

import copy
import json
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any, Callable, List, Optional

from weilan.language_ingress.embedding_provider import default_provider
from weilan.language_ingress.tokenizer import tokenize
from weilan.runtime.scheduler import FrameStreamScheduler
from weilan.lab.crossdomain_corpus_m6b_3 import (
    CANDIDATE_POOL, CORPUS2, DEFERRED_SURFACES, INTERRATER, ORDERS, OUT, PROGRAM,
    REPLACEMENT_MAP, RETIRED_SURFACE, TARGET_SURFACES, _existing_identities,
)

PUBLIC_KEYS = {"sentence_id", "text", "source_ref"}
SENSES = ("physical", "abstract")


class CheckFailure(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CheckFailure(message)


def _load_jsonl(path: Path) -> List[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _load() -> tuple:
    learning = json.loads((OUT / "learning_corpus.json").read_text(encoding="utf-8"))
    probes = json.loads((OUT / "heldout_probes.json").read_text(encoding="utf-8"))
    ledger = _load_jsonl(OUT / "lab_ledger.jsonl")
    orders = {name: json.loads((OUT / "orders" / f"{name}.json").read_text(encoding="utf-8"))
              for name in ORDERS}
    manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    interrater = _load_jsonl(INTERRATER)
    summary = json.loads((OUT / "interrater_summary.json").read_text(encoding="utf-8"))
    provenance = json.loads((OUT / "provenance.json").read_text(encoding="utf-8"))
    return learning, probes, ledger, orders, manifest, interrater, summary, provenance


def validate_pool_payload(pool: dict, existing_ids: set, existing_texts: set) -> dict:
    require(pool["program"] == PROGRAM and pool["surface"] == "流", "candidate pool identity moved")
    seen = set()
    for row in pool["candidates"]:
        require(row["sentence_id"] not in existing_ids, "candidate duplicates prior corpus id")
        require(row["text"] not in existing_texts, "candidate duplicates prior corpus text")
        require(row["sentence_id"] not in seen, "duplicate candidate id")
        require(row["text"] == row["text"].replace(" ", ""), "candidate contains spaces")
        require("流" in [token.text for token in tokenize(row["text"])], "candidate 流 unobservable")
        seen.add(row["sentence_id"])
    return {"candidates": len(seen)}


def check_candidate_pool() -> dict:
    pool = json.loads(CANDIDATE_POOL.read_text(encoding="utf-8"))
    return validate_pool_payload(pool, *_existing_identities())


def check_public_and_slots(learning: list, probes: list, ledger: list) -> None:
    require(len(learning) == 700 and len(probes) == 100 and len(ledger) == 800, "corpus totals moved")
    for row in learning + probes:
        require(set(row) == PUBLIC_KEYS, f"public label leakage: {row['sentence_id']}")
    slots = Counter((row["target_surface"], row["verification_bucket"], row["split"])
                    for row in ledger if row["target_surface"] in TARGET_SURFACES)
    for surface in TARGET_SURFACES:
        for sense in SENSES:
            require(slots[(surface, f"{surface}:{sense}", "learning")] == 75,
                    f"{surface}:{sense} learning slot moved")
            require(slots[(surface, f"{surface}:{sense}", "heldout_probe")] == 25,
                    f"{surface}:{sense} probe slot moved")
    require(sum(row["target_surface"] == "__background__" for row in ledger) == 400,
            "background count moved")


def check_identity_and_dedup(learning: list, probes: list, ledger: list) -> None:
    public = learning + probes
    ids = [row["sentence_id"] for row in public]
    texts = [row["text"] for row in public]
    require(len(ids) == len(set(ids)), "duplicate public sentence_id")
    require(len(texts) == len(set(texts)), "duplicate public text")
    require({row["sentence_id"] for row in ledger} == set(ids), "ledger/public membership moved")
    for row in ledger:
        require(row["target_surface"] != RETIRED_SURFACE, "retired 结构 leaked")
        require(row["target_surface"] not in DEFERRED_SURFACES, "deferred target leaked")
        if row["target_surface"] in TARGET_SURFACES:
            text = next(item["text"] for item in public if item["sentence_id"] == row["sentence_id"])
            require(row["target_surface"] in [token.text for token in tokenize(text)],
                    f"unobservable target: {row['sentence_id']}")


def check_carry_over(learning: list, probes: list, ledger: list) -> None:
    public = {row["sentence_id"]: row for row in learning + probes}
    old_public = {}
    for name in ("learning_corpus.json", "heldout_probes.json"):
        for row in json.loads((CORPUS2 / name).read_text(encoding="utf-8")):
            old_public[row["sentence_id"]] = row
    old_ledger = _load_jsonl(CORPUS2 / "lab_ledger.jsonl")
    expected = {row["sentence_id"]: row for row in old_ledger
                if row["target_surface"] in {"力", "__background__"}}
    current = {row["sentence_id"]: row for row in ledger
               if row["target_surface"] in {"力", "__background__"}}
    require(set(current) == set(expected) and len(current) == 600, "CORPUS-2 carry membership moved")
    for sid, old in expected.items():
        require(public[sid] == old_public[sid], f"carried public row moved: {sid}")
        for key in ("target_surface", "verification_bucket", "split", "checksum"):
            require(current[sid][key] == old[key], f"carried ledger {key} moved: {sid}")


def check_new_liu_dedup(ledger: list, learning: list, probes: list) -> None:
    old_ids, old_texts = _existing_identities()
    public = {row["sentence_id"]: row for row in learning + probes}
    liu = [row for row in ledger if row["target_surface"] == "流"]
    require(len(liu) == 200, "selected 流 count moved")
    for row in liu:
        require(row["sentence_id"] not in old_ids, f"流 duplicates prior id: {row['sentence_id']}")
        require(public[row["sentence_id"]]["text"] not in old_texts,
                f"流 duplicates prior text: {row['sentence_id']}")


def check_orders(orders: dict, learning: list) -> None:
    expected = {row["sentence_id"] for row in learning}
    require(set(orders) == set(ORDERS), "order set moved")
    for name, rows in orders.items():
        require({row["sentence_id"] for row in rows} == expected, f"{name} membership moved")
        require(all(set(row) == PUBLIC_KEYS for row in rows), f"{name} leaked labels")


def check_finality(manifest: dict, interrater: list, summary: dict) -> None:
    require(manifest["status"] == "final_clean_corpus / final_double_reviewed_passed",
            "manifest is not final")
    require(len(interrater) == 280, "interrater current row count moved")
    require(all(row.get("status") == "double_reviewed_passed" and row.get("agreement") is True
                for row in interrater), "unresolved interrater row")
    replacements = [row for row in interrater if row.get("replaces")]
    require(len(replacements) == 8, "replacement receipt count moved")
    require(summary["resolved_replacements"]["total"] == 8, "summary replacement count moved")
    require(summary["replacement_required"]["total"] == 0, "replacement still required")
    mapping = json.loads(REPLACEMENT_MAP.read_text(encoding="utf-8"))
    require(mapping["state"] == "round_2_double_reviewed_passed", "round-2 map not final")


def check_system_observability(learning: list, ledger: list) -> dict:
    by_id = {row["sentence_id"]: row for row in learning}
    samples = []
    for surface in TARGET_SURFACES:
        ids = [row["sentence_id"] for row in ledger
               if row["target_surface"] == surface and row["split"] == "learning"][:4]
        samples.extend(by_id[sid]["text"] for sid in ids)
    # OnlineTypeFormer only promotes a surface after MIN_OCCURRENCES=4.
    require(len(samples) == 8, "observability sample missing")
    with tempfile.TemporaryDirectory(prefix="weilan_corpus3_observable_") as tmp:
        scheduler = FrameStreamScheduler(Path(tmp), provider=default_provider())
        scheduler.run(samples)
        surfaces = set(scheduler._online.clusters)
    require(set(TARGET_SURFACES) <= surfaces, f"system clusters missing targets: {surfaces}")
    require(RETIRED_SURFACE not in surfaces, "retired 结构 appeared in target smoke")
    return {"clustered_targets": sorted(set(TARGET_SURFACES) & surfaces)}


def _expect_failure(action: Callable[[], Any], message: str, contains: Optional[str] = None) -> None:
    try:
        action()
    except CheckFailure as exc:
        if contains:
            require(contains in str(exc), f"wrong failure reason: {exc}")
        return
    raise CheckFailure(message)


def mutation_teeth(learning: list, probes: list, ledger: list, manifest: dict) -> None:
    forged = copy.deepcopy(ledger)
    forged[0]["target_surface"] = RETIRED_SURFACE
    _expect_failure(lambda: check_identity_and_dedup(learning, probes, forged),
                    "retired target accepted", "retired")
    forged_manifest = dict(manifest)
    forged_manifest["status"] = "provisional_clean_corpus / second_review_pending"
    _expect_failure(lambda: check_finality(forged_manifest, [], {}),
                    "false provisional accepted", "not final")
    bad_public = copy.deepcopy(learning)
    bad_public[0]["sense"] = "physical"
    _expect_failure(lambda: check_public_and_slots(bad_public, probes, ledger),
                    "label leakage accepted", "leakage")


def main() -> int:
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"== {PROGRAM} CHECK ==")
    failures: List[str] = []

    def run(name: str, action: Callable[[], Any]) -> None:
        try:
            result = action()
            print(f"[check] {name}: PASS" + (f" ({result})" if isinstance(result, dict) else ""))
        except (CheckFailure, KeyError, OSError, ValueError) as exc:
            failures.append(f"{name}: {exc}")
            print(f"[check] {name}: FAIL — {exc}")

    try:
        learning, probes, ledger, orders, manifest, interrater, summary, _provenance = _load()
    except (KeyError, OSError, ValueError) as exc:
        print(f"RESULT: FAIL (artifact load: {exc})")
        return 1
    run("candidate_pool", check_candidate_pool)
    run("public_schema_and_slots", lambda: check_public_and_slots(learning, probes, ledger))
    run("identity_dedup_scope_char_observability", lambda: check_identity_and_dedup(learning, probes, ledger))
    run("corpus2_force_background_carry_exact", lambda: check_carry_over(learning, probes, ledger))
    run("new_liu_cross_corpus_dedup", lambda: check_new_liu_dedup(ledger, learning, probes))
    run("four_orders_one_idset", lambda: check_orders(orders, learning))
    run("interrater_finality", lambda: check_finality(manifest, interrater, summary))
    run("system_cluster_observability", lambda: check_system_observability(learning, ledger))
    run("mutation_teeth", lambda: mutation_teeth(learning, probes, ledger, manifest))
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS (CORPUS-3 final 力/流 corpus; double review and observability hold)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
