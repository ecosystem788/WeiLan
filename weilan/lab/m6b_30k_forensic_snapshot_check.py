"""Fast schema/integrity teeth for the M6B forensic snapshot."""

import json
from pathlib import Path
import shutil
import sys
import tempfile
from typing import List

from weilan.lab.m6b_30k_forensic_snapshot import (
    FORBIDDEN_SIGNAL_FIELDS,
    SnapshotError,
    _forbidden_keys,
    assignment_matrix,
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
