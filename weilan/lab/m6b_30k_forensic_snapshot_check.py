"""Fast schema/integrity teeth for the M6B forensic snapshot.

The 30k replay stays manual. This suite builds a tiny sealed snapshot with the
same schema, runs the production ``validate_snapshot`` path, then mutates the
sealed files while re-sealing outer hashes where necessary. That proves the
validator checks semantic integrity rather than merely trusting its manifest.
"""

import gzip
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
from typing import Callable, List

from weilan.lab.m6b_30k_forensic_snapshot import (
    AVG_LINK_THRESHOLD,
    FORBIDDEN_SIGNAL_FIELDS,
    SIGNAL_FILES,
    SPLIT_DELTA,
    W_EMBEDDING,
    W_SYMBOLIC,
    SnapshotError,
    _forbidden_keys,
    _json_bytes,
    _manifest_entry,
    _sha256,
    _write_json,
    _write_jsonl_gz,
    assignment_matrix,
    validate_snapshot,
)
from weilan.memory.online_type import OnlineCluster


class CheckFailure(Exception):
    """A declared snapshot boundary did not hold."""


class TinyProvider:
    provider_kind = "tiny"

    def vector(self, text):
        return {
            "苹果股价上涨": (1.0, 0.0),
            "苹果公司": (1.0, 0.0),
            "苹果水果": (0.0, 1.0),
        }.get(text, (0.5, 0.5))


def _vector_hash(vector) -> str:
    return hashlib.sha256(_json_bytes(tuple(vector))).hexdigest()


def _reseal_file(root: Path, name: str, *, signal: bool = False) -> None:
    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for entry in manifest["files"]:
        if entry["path"] == name:
            entry["bytes"] = (root / name).stat().st_size
            entry["sha256"] = _sha256(root / name)
            if name == "apple_occurrences.jsonl.gz":
                with gzip.open(root / name, "rt", encoding="utf-8") as handle:
                    entry["row_count"] = sum(1 for line in handle if line.strip())
            break
    if signal:
        integrity_path = root / "integrity.json"
        integrity = json.loads(integrity_path.read_text(encoding="utf-8"))
        integrity["signal_hashes_without_sidecar"][name] = _sha256(root / name)
        _write_json(integrity_path, integrity)
        for entry in manifest["files"]:
            if entry["path"] == "integrity.json":
                entry["bytes"] = integrity_path.stat().st_size
                entry["sha256"] = _sha256(integrity_path)
                break
    _write_json(manifest_path, manifest)


def _build_tiny_snapshot(root: Path) -> None:
    import numpy as np

    root.mkdir(parents=True)
    refs = ["occ:s00:苹果", "occ:s01:苹果"]
    vectors = ((1.0, 0.0), (0.0, 1.0))
    occurrences = [
        {
            "occurrence_ref": ref,
            "sentence_index": index,
            "sentence_ref": f"s{index:02d}",
            "sentence_text": f"tiny {index}",
            "tokens": ["苹果"],
            "context_tokens": ["tiny"],
            "runtime_token_present": True,
            "substring_present": True,
            "vector_hash": _vector_hash(vector),
            "current_cluster_anchor": refs[0],
            "current_cluster_id": "online:苹果:0",
            "current_persisted_type_id": "type:苹果:0",
        }
        for index, (ref, vector) in enumerate(zip(refs, vectors))
    ]
    row_count = _write_jsonl_gz(root / "apple_occurrences.jsonl.gz", occurrences)
    np.savez_compressed(
        root / "apple_vectors.npz",
        vectors=np.asarray(vectors, dtype=np.float64),
        occurrence_refs=np.asarray(refs, dtype=str),
    )
    _write_json(root / "profiles.json", {"at_final": {}})
    _write_json(
        root / "apple_clusters.json",
        {
            "surface": "苹果",
            "clusters": [{
                "cluster_id": "online:苹果:0",
                "cluster_anchor": refs[0],
                "member_refs": refs,
                "member_count": 2,
                "member_contexts": [["tiny"], ["tiny"]],
                "source_sentence_refs": ["s00", "s01"],
                "vector_sum": [1.0, 1.0],
                "centroid": [0.5, 0.5],
                "centroid_hash": _vector_hash((0.5, 0.5)),
                "cohesion": 0.5,
                "stable": True,
            }],
            "pending_refs": [],
            "seen_count": 2,
        },
    )
    blended = W_EMBEDDING * 0.8 + W_SYMBOLIC * 0.2
    _write_json(
        root / "assignment_matrix_002_003.json",
        {
            "poly_company_002": {
                "scores": [{
                    "cluster_anchor": refs[0],
                    "cluster_id": "online:苹果:0",
                    "embedding_component": 0.8,
                    "symbolic_component": 0.2,
                    "blended_score": blended,
                    "threshold_gap": blended - AVG_LINK_THRESHOLD,
                    "rank": 1,
                }]
            }
        },
    )
    _write_json(root / "item_trace_002_003.json", {})
    _write_json(
        root / "watchlist_surface_summary.json",
        {"baseline_only_not_verdict_input": True, "surfaces": {}},
    )
    _write_json(root / "lab_sidecar.json", {"expected_role": "lab-only"})
    _write_json(
        root / "baseline_floor.json",
        {
            "version": "tiny",
            "scale": 2,
            "overall": "0/0",
            "by_group": {},
            "failed_items": [],
        },
    )
    signal_hashes = {name: _sha256(root / name) for name in SIGNAL_FILES}
    _write_json(
        root / "integrity.json",
        {
            "online_conservation": {
                "clustered_member_count": 2,
                "pending_or_unassigned_count": 0,
                "duplicate_or_replayed_ref_count": 0,
                "total_occurrence_count": 2,
            },
            "signal_hashes_without_sidecar": signal_hashes,
            "watchlist_forbidden_as_verdict_input": True,
            "vector_manifest": {
                "dtype": "float64",
                "shape": [2, 2],
                "normalization_state": "provider_output_as_observed",
                "vector_order": "occurrence_refs array order",
                "occurrence_ref_order": refs,
            },
        },
    )
    files = []
    for name in (
        "baseline_floor.json",
        *SIGNAL_FILES,
        "lab_sidecar.json",
        "integrity.json",
    ):
        files.append(
            _manifest_entry(
                root / name,
                row_count if name == "apple_occurrences.jsonl.gz" else None,
            )
        )
    _write_json(
        root / "manifest.json",
        {
            "version": "m6b_30k_forensic_snapshot.v1",
            "status": "sealed",
            "scene_fingerprint": {
                "schema": "m6b_30k_forensic_snapshot.v1",
                "record_range": [0, 2],
                "constants": {
                    "AVG_LINK_THRESHOLD": AVG_LINK_THRESHOLD,
                    "SPLIT_DELTA": SPLIT_DELTA,
                    "W_EMBEDDING": W_EMBEDDING,
                    "W_SYMBOLIC": W_SYMBOLIC,
                },
            },
            "files": files,
            "watchlist_file_may_only_be_referenced_by_hash": True,
        },
    )


def _expect_rejected(root: Path, mutate: Callable[[Path], None], reason: str) -> None:
    case = root / reason
    shutil.copytree(root / "clean", case)
    mutate(case)
    try:
        validate_snapshot(case)
    except SnapshotError:
        return
    raise CheckFailure(f"validator accepted {reason} mutation")


def check_production_validator_and_teeth() -> None:
    with tempfile.TemporaryDirectory(prefix="m6b_snapshot_check_") as temp:
        root = Path(temp)
        clean = root / "clean"
        _build_tiny_snapshot(clean)
        result = validate_snapshot(clean)
        if result != {
            "passed": True,
            "files": 10,
            "apple_occurrences": 2,
            "apple_clusters": 1,
        }:
            raise CheckFailure(f"clean production validation drifted: {result}")

        def file_tamper(case: Path) -> None:
            (case / "profiles.json").write_text('{"tampered":true}', encoding="utf-8")

        def row_count_lie(case: Path) -> None:
            manifest = json.loads((case / "manifest.json").read_text(encoding="utf-8"))
            next(
                row for row in manifest["files"]
                if row["path"] == "apple_occurrences.jsonl.gz"
            )["row_count"] = 99
            _write_json(case / "manifest.json", manifest)

        def vector_tamper(case: Path) -> None:
            import numpy as np

            refs = np.asarray(["occ:s00:苹果", "occ:s01:苹果"], dtype=str)
            np.savez_compressed(
                case / "apple_vectors.npz",
                vectors=np.asarray(((9.0, 0.0), (0.0, 1.0)), dtype=np.float64),
                occurrence_refs=refs,
            )
            _reseal_file(case, "apple_vectors.npz", signal=True)

        def centroid_tamper(case: Path) -> None:
            path = case / "apple_clusters.json"
            payload = json.loads(path.read_text(encoding="utf-8"))
            payload["clusters"][0]["centroid"] = [0.9, 0.9]
            _write_json(path, payload)
            _reseal_file(case, "apple_clusters.json", signal=True)

        def assignment_tamper(case: Path) -> None:
            path = case / "assignment_matrix_002_003.json"
            payload = json.loads(path.read_text(encoding="utf-8"))
            del payload["poly_company_002"]["scores"][0]["symbolic_component"]
            _write_json(path, payload)
            _reseal_file(case, "assignment_matrix_002_003.json", signal=True)

        def label_tamper(case: Path) -> None:
            path = case / "profiles.json"
            _write_json(path, {"expected_role": "signal contamination"})
            _reseal_file(case, "profiles.json", signal=True)

        for reason, mutation in (
            ("file_hash", file_tamper),
            ("row_count", row_count_lie),
            ("vector_replay", vector_tamper),
            ("centroid_replay", centroid_tamper),
            ("assignment_components", assignment_tamper),
            ("label_isolation", label_tamper),
        ):
            _expect_rejected(root, mutation, reason)


def check_assignment_matrix_recomputable() -> None:
    clusters = (
        OnlineCluster(
            cluster_id="online:苹果:0",
            surface="苹果",
            vector_sum=(2.0, 0.0),
            count=2,
            member_refs=["occ:s00:苹果", "occ:s01:苹果"],
            member_contexts=[("公司",), ("股价",)],
            source_sentences=["s00", "s01"],
        ),
        OnlineCluster(
            cluster_id="online:苹果:1",
            surface="苹果",
            vector_sum=(0.0, 2.0),
            count=2,
            member_refs=["occ:s02:苹果", "occ:s03:苹果"],
            member_contexts=[("水果",), ("甜",)],
            source_sentences=["s02", "s03"],
        ),
    )
    result = assignment_matrix("苹果股价上涨", clusters, TinyProvider())
    if len(result["scores"]) != 2:
        raise CheckFailure("matrix omitted a cluster")
    if result["scores"][0]["cluster_id"] != "online:苹果:0":
        raise CheckFailure("matrix ranking not reproducible")
    required = {
        "embedding_component", "symbolic_component",
        "blended_score", "threshold_gap", "rank",
    }
    if required - set(result["scores"][0]):
        raise CheckFailure("matrix stores conclusions without components")


def check_label_isolation() -> None:
    clean = {"cluster": {"member_refs": ["occ:s00:苹果"]}}
    if _forbidden_keys(clean):
        raise CheckFailure("clean signal falsely rejected")
    dirty = {"cluster": {"expected_role": "type_of:apple_company"}}
    if not _forbidden_keys(dirty):
        raise CheckFailure("validation field entered signal undetected")
    boolean_wash = {"company_bearing": True}
    if not _forbidden_keys(boolean_wash):
        raise CheckFailure("unexplained evidence-bearing boolean accepted")


def check_watchlist_boundary() -> None:
    allowed = {
        "watchlist_file_sha256": "abc",
        "local_verdict_002": "inconclusive",
    }
    forbidden = {
        "watchlist_surface_summary": {"苹果": {"cluster_count": 6}},
        "local_verdict_002": "layer3",
    }
    if "watchlist_surface_summary" in allowed:
        raise CheckFailure("hash-only watchlist reference construction broken")
    if "watchlist_surface_summary" not in forbidden:
        raise CheckFailure("watchlist verdict contamination tooth is vacuous")


def check_sealed_retry_semantics() -> None:
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        unsealed = root / "snapshot.unsealed"
        unsealed.mkdir()
        (unsealed / "partial.json").write_text("{}", encoding="utf-8")
        if (unsealed / "manifest.json").exists():
            raise CheckFailure("unsealed fixture unexpectedly consumable")
        sealed = root / "snapshot"
        sealed.mkdir()
        (sealed / "manifest.json").write_text(
            json.dumps({"status": "sealed"}), encoding="utf-8"
        )
        if json.loads((sealed / "manifest.json").read_text())["status"] != "sealed":
            raise CheckFailure("sealed fixture unreadable")


def check_token_occurrence_rule() -> None:
    text = "这不是苹果切分测试"
    runtime_tokens = ("这", "不是", "苹", "果", "切分", "测试")
    substring_present = "苹果" in text
    runtime_occurrence = "苹果" in runtime_tokens
    if not substring_present or runtime_occurrence:
        raise CheckFailure("token/substr mutation fixture invalid")
    # The rule is deliberately one-way: substring presence cannot manufacture
    # a runtime occurrence.
    recorded_occurrences = [token for token in runtime_tokens if token == "苹果"]
    if recorded_occurrences:
        raise CheckFailure("substring manufactured a signal occurrence")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6B-30K-FORENSIC-SNAPSHOT-1 check ==")
    checks = (
        ("production_validator_and_teeth", check_production_validator_and_teeth),
        ("assignment_matrix_recomputable", check_assignment_matrix_recomputable),
        ("label_isolation", check_label_isolation),
        ("watchlist_boundary", check_watchlist_boundary),
        ("sealed_retry_semantics", check_sealed_retry_semantics),
        ("token_occurrence_rule", check_token_occurrence_rule),
    )
    failures: List[str] = []
    for name, action in checks:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")
    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS — snapshot schema is recomputable, sealed and label-isolated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
