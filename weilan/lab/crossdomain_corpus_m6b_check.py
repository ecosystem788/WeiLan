"""Validate M6B-CROSSDOMAIN-CORPUS-1 generated artifacts."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

from weilan.lab.crossdomain_corpus_m6b import (
    DEFAULT_CONFIG,
    DEFAULT_OUTPUT,
    LEDGER_KEYS,
    ROOT,
    SAFE_TEXT_KEYS,
    _normalise_text,
    _read_config,
    _sha256_file,
    _stable_hash,
)
from weilan.language_ingress.tokenizer import tokenize


def _load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _load_ledger(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _assert_safe_rows(rows: Iterable[dict], name: str) -> None:
    for index, row in enumerate(rows):
        assert tuple(row.keys()) == SAFE_TEXT_KEYS, f"{name}[{index}] schema leaked: {tuple(row)}"


def check(output_dir: Path = DEFAULT_OUTPUT, config_path: Path = DEFAULT_CONFIG) -> dict:
    config = _read_config(config_path)
    thresholds = config["thresholds"]
    manifest = _load_json(output_dir / "manifest.json")
    precheck = _load_json(output_dir / "artifact_precheck.json")
    audit = _load_json(output_dir / "audit_summary.json")
    source_inventory = _load_json(output_dir / "source_inventory.json")
    learning = _load_json(output_dir / "learning_corpus.json")
    heldout = _load_json(output_dir / "heldout_probes.json")
    ledger = _load_ledger(output_dir / "lab_ledger.jsonl")
    orders = {
        name: _load_json(output_dir / relative)
        for name, relative in manifest["orders"].items()
    }

    assert precheck["status"] == "pass"
    assert audit["status"] == "pass"
    _assert_safe_rows(learning, "learning")
    _assert_safe_rows(heldout, "heldout")
    for name, rows in orders.items():
        _assert_safe_rows(rows, f"orders/{name}")
    for index, row in enumerate(ledger):
        assert tuple(row.keys()) == LEDGER_KEYS, f"ledger[{index}] schema mismatch"

    learning_ids = {row["sentence_id"] for row in learning}
    heldout_ids = {row["sentence_id"] for row in heldout}
    assert learning_ids.isdisjoint(heldout_ids), "heldout leaked into learning"
    assert len(learning_ids) == len(learning), "duplicate learning sentence ids"
    assert len(heldout_ids) == len(heldout), "duplicate heldout sentence ids"
    assert len(learning) + len(heldout) == manifest["row_counts"]["total"]

    expected_order_ids = learning_ids
    for name, rows in orders.items():
        ids = [row["sentence_id"] for row in rows]
        assert len(ids) == len(set(ids)), f"order {name} contains duplicate ids"
        assert set(ids) == expected_order_ids, f"order {name} changed corpus membership"
    assert learning == orders["original_source_order"]

    text_by_id = {
        row["sentence_id"]: row
        for row in learning + heldout
    }
    bucket_counts: Counter[str] = Counter()
    heldout_by_bucket: Counter[str] = Counter()
    learning_by_bucket: Counter[str] = Counter()
    domains_by_bucket: defaultdict[str, Counter[str]] = defaultdict(Counter)
    sources_by_bucket: defaultdict[str, set[str]] = defaultdict(set)
    normalised_seen: set[str] = set()
    ledger_by_id = {row["sentence_id"]: row for row in ledger}
    assert set(ledger_by_id) == set(text_by_id), "ledger/text membership mismatch"

    for sentence_id, ledger_row in ledger_by_id.items():
        text_row = text_by_id[sentence_id]
        surface = ledger_row["target_surface"]
        assert ledger_row["tokenization_verified"] is True
        observed_tokens = {token.text for token in tokenize(text_row["text"])}
        if surface == "__background__":
            assert not set(config["surfaces"]).intersection(observed_tokens), (
                f"background contains configured target token: {sentence_id}"
            )
            assert ledger_row["verification_bucket"] == "background:non_target:diverse_source"
            assert ledger_row["split"] == "learning"
            assert sentence_id in learning_ids
            main_bucket = "__background__:non_target"
        else:
            assert surface in observed_tokens, (
                f"tokenizer no longer observes {surface} in {sentence_id}"
            )
            bucket_parts = ledger_row["verification_bucket"].split(":")
            assert len(bucket_parts) == 3
            assert bucket_parts[0] == surface
            main_bucket = ":".join(bucket_parts[:2])
            bucket_counts[main_bucket] += 1
            domains_by_bucket[main_bucket][bucket_parts[2]] += 1
            source = ledger_row["source"]
            if source:
                sources_by_bucket[main_bucket].add(source)
            if ledger_row["split"] == "heldout_probe":
                heldout_by_bucket[main_bucket] += 1
                assert sentence_id in heldout_ids
            else:
                assert ledger_row["split"] == "learning"
                learning_by_bucket[main_bucket] += 1
                assert sentence_id in learning_ids
        expected_checksum = _stable_hash(
            sentence_id,
            text_row["text"],
            text_row["source_ref"],
            surface,
            ledger_row["verification_bucket"],
            ledger_row["split"],
        )
        assert ledger_row["checksum"] == expected_checksum
        norm = _normalise_text(text_row["text"])
        digest = hashlib.sha256(norm.encode("utf-8")).hexdigest()
        assert digest not in normalised_seen, f"exact duplicate survived: {sentence_id}"
        normalised_seen.add(digest)

    required_total = thresholds["learning_per_sense"] + thresholds["heldout_per_sense"]
    background_rows = [
        row for row in ledger if row["target_surface"] == "__background__"
    ]
    assert len(background_rows) == thresholds["background_learning_rows"]
    for surface, surface_config in config["surfaces"].items():
        side_values = []
        for side in ("a", "b"):
            bucket = f"{surface}:{surface_config[side]['sense']}"
            assert bucket_counts[bucket] == required_total
            assert learning_by_bucket[bucket] == thresholds["learning_per_sense"]
            assert heldout_by_bucket[bucket] == thresholds["heldout_per_sense"]
            assert len(domains_by_bucket[bucket]) >= thresholds["minimum_domains_per_sense"]
            second_domain = sorted(domains_by_bucket[bucket].values(), reverse=True)[1]
            assert second_domain >= thresholds["minimum_second_domain_count"]
            assert len(sources_by_bucket[bucket]) >= thresholds["minimum_source_documents_per_sense"]
            side_values.append(bucket_counts[bucket])
        assert max(side_values) / min(side_values) <= thresholds["maximum_balance_ratio"]

    for key, expected in manifest["content_checksums"].items():
        if key == "learning_corpus":
            path = output_dir / "learning_corpus.json"
        elif key == "heldout_probes":
            path = output_dir / "heldout_probes.json"
        elif key == "lab_ledger":
            path = output_dir / "lab_ledger.jsonl"
        else:
            path = output_dir / "orders" / f"{key.removeprefix('order_')}.json"
        assert _sha256_file(path) == expected, f"manifest checksum mismatch: {key}"

    for collection in source_inventory["collections"]:
        for artifact in collection["artifacts"].values():
            path = ROOT / artifact["path"]
            assert path.stat().st_size == artifact["bytes"]
            assert _sha256_file(path) == artifact["sha256"]

    a_then_b_sides = [
        config["surfaces"][ledger_by_id[row["sentence_id"]]["target_surface"]]["a"]["sense"]
        == ledger_by_id[row["sentence_id"]]["verification_bucket"].split(":")[1]
        for row in orders["a_then_b"]
        if ledger_by_id[row["sentence_id"]]["target_surface"] != "__background__"
    ]
    assert a_then_b_sides == sorted(a_then_b_sides, reverse=True), "a_then_b order contract failed"
    b_then_a_sides = [
        config["surfaces"][ledger_by_id[row["sentence_id"]]["target_surface"]]["b"]["sense"]
        == ledger_by_id[row["sentence_id"]]["verification_bucket"].split(":")[1]
        for row in orders["b_then_a"]
        if ledger_by_id[row["sentence_id"]]["target_surface"] != "__background__"
    ]
    assert b_then_a_sides == sorted(b_then_a_sides, reverse=True), "b_then_a order contract failed"

    return {
        "status": "pass",
        "total": len(text_by_id),
        "learning": len(learning),
        "heldout": len(heldout),
        "bucket_counts": dict(sorted(bucket_counts.items())),
    }


def main() -> int:
    result = check()
    print(
        "PASS crossdomain_corpus_m6b_check "
        f"total={result['total']} learning={result['learning']} heldout={result['heldout']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
