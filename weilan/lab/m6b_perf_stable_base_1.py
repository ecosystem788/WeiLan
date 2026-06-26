"""M6B-PERF-STABLE-BASE-1: semantics-neutral stable base.

This station builds no semantic organ. It provides three lab-side utilities:

* a single-N residual-cost profile harness whose current classifier is explicitly
  uninformative for residual N-scaling attribution;
* a read-only corpus staging driver that delegates to language_ingress
  corpus_adapter and never feeds the scheduler;
* checkpoint / resume / manifest helpers for long-running probes.
"""

from __future__ import annotations

import argparse
import cProfile
import json
import pstats
import shutil
import sys
import tempfile
import time
from hashlib import sha256
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from weilan.language_ingress.corpus_adapter import stage_corpus
from weilan.language_ingress.embedding_provider import (
    HashFallbackProvider,
    SentenceEmbeddingProvider,
    default_provider,
)
from weilan.runtime.scheduler import FrameStreamScheduler, TYPE_STORE_NAME

PROGRAM = "M6B-PERF-STABLE-BASE-1"
PROFILE_VERSION = "m6b_perf_stable_base_1.profile.v1"
MANIFEST_VERSION = "m6b_perf_stable_base_1.longrun_manifest.v1"
REPORT_PATH = Path("memory_store") / "m6b_perf_stable_base_1_report.json"

COST_CATEGORIES = ("storage_cost", "compute_cost", "structure_growth", "mixed")


class StableBaseError(Exception):
    """Raised when a stable-base invariant does not hold."""


def _canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def json_sha256(value: object) -> str:
    return sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def _atomic_write_json(path: Path, document: Dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(document, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)
    return path


def classify_profile_row(filename: str, funcname: str) -> str:
    f = filename.replace("\\", "/")
    name = funcname
    if (
        "/memory/store.py" in f
        or "/memory/storage_backend.py" in f
        or f.endswith("/json/encoder.py")
        or f.endswith("/json/decoder.py")
        or name in {"save_store", "save_type_store", "save_stream_state", "write_text", "replace"}
    ):
        return "storage_cost"
    if (
        "numpy" in f
        or "/embedding_provider.py" in f
        or "/sentence_transformers/" in f
        or name in {"vector", "encode", "cosine", "dot", "matmul", "norm"}
    ):
        return "compute_cost"
    if (
        "/memory/online_type.py" in f
        or "/memory/type_clusters.py" in f
        or name in {"centroid", "centroid_similarities", "_blended", "_cosine_to"}
    ):
        return "structure_growth"
    return "mixed"


def qualitative_bucket(share: float) -> str:
    if share >= 0.50:
        return "dominant"
    if share >= 0.20:
        return "material"
    if share > 0:
        return "present"
    return "absent"


def _default_profile_texts(frames: int) -> List[str]:
    seeds = (
        "推 力 改变 运动",
        "执行 力 影响 团队",
        "河 流 穿过 城市",
        "主 流 观点 变化",
        "结构 支撑 系统",
        "压力 影响 材料",
    )
    return [seeds[i % len(seeds)] for i in range(frames)]


def profile_residual_cost(
    texts: Sequence[str],
    provider: Optional[SentenceEmbeddingProvider] = None,
) -> Dict:
    """Run a small scheduler life under cProfile and return an auditable table.

    The category shares are measured self-time descriptors for this run only.
    The report deliberately carries qualitative verdicts and never claims to
    have precisely split every future N^1.5 head.
    """

    work = Path(tempfile.mkdtemp(prefix="m6b_stable_profile_"))
    provider = provider or HashFallbackProvider()
    scheduler = FrameStreamScheduler(work, provider=provider)
    profiler = cProfile.Profile()
    started = time.perf_counter()
    profiler.enable()
    for text in texts:
        scheduler.step(text)
    scheduler.finalize()
    profiler.disable()
    elapsed = time.perf_counter() - started

    buckets = {category: 0.0 for category in COST_CATEGORIES}
    rows = []
    stats = pstats.Stats(profiler)
    for (filename, lineno, funcname), row in stats.stats.items():
        self_time = float(row[2])
        category = classify_profile_row(filename, funcname)
        buckets[category] += self_time
        if self_time > 0:
            rows.append({
                "category": category,
                "self_seconds": round(self_time, 6),
                "source": f"{Path(filename).name}:{lineno}",
                "function": funcname,
            })
    total = sum(buckets.values()) or 1.0
    mixed_share = buckets["mixed"] / total
    attribution = []
    for category in COST_CATEGORIES:
        share = buckets[category] / total
        attribution.append({
            "category": category,
            "observed_self_time_share": round(share, 4),
            "qualitative_verdict": qualitative_bucket(share),
        })
    rows.sort(key=lambda item: item["self_seconds"], reverse=True)
    type_store = work / TYPE_STORE_NAME
    result = {
        "version": PROFILE_VERSION,
        "frames": len(texts),
        "provider_kind": getattr(provider, "provider_kind", "unknown"),
        "elapsed_seconds": round(elapsed, 6),
        "profile_contract": {
            "semantics_neutral": True,
            "single_n_harness": True,
            "n_scaling_attribution_done": False,
            "attribution_informative": False,
            "uninformative_reason": (
                "current classify_profile_row coverage leaves most residual work "
                "in mixed on real runs; widen classifier before scale-station "
                "N-scaling attribution"
            ),
            "not_exact_percentage_claim": True,
            "structure_growth_not_optimized_here": True,
            "no_claim_storage_structure_separated_at_scale": True,
        },
        "profile_limitations": {
            "observed_mixed_share": round(mixed_share, 4),
            "single_n_snapshot_only": True,
            "not_n_scaling_diagnosis": True,
            "deferred_to_scale_station": (
                "storage_cost vs structure_growth growth-slope attribution"
            ),
            "scale_station_prerequisite": "widen classify_profile_row coverage",
        },
        "attribution": attribution,
        "hotspots": rows[:16],
        "scale_observation": {
            "type_cluster_count": len(scheduler.type_records),
            "member_occurrence_count": len(scheduler.member_occurrences),
            "type_store_bytes": type_store.stat().st_size if type_store.exists() else 0,
        },
    }
    shutil.rmtree(work, ignore_errors=True)
    return result


def run_identity(program: str, params: Dict, inputs: Dict) -> Dict:
    body = {"program": program, "params": params, "inputs": inputs}
    return {"body": body, "sha256": json_sha256(body)}


def write_checkpoint(run_dir: Path, identity: Dict, cursor: int, payload: Dict) -> Path:
    root = Path(run_dir)
    checkpoint_dir = root / "checkpoints"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    payload_hash = json_sha256(payload)
    checkpoint = {
        "version": "m6b_perf_stable_base_1.checkpoint.v1",
        "identity": identity,
        "cursor": int(cursor),
        "payload_hash": payload_hash,
        "payload": payload,
    }
    checkpoint["checksum"] = json_sha256({
        k: v for k, v in checkpoint.items() if k != "checksum"
    })
    checkpoint_path = checkpoint_dir / f"checkpoint_{int(cursor):08d}.json"
    _atomic_write_json(checkpoint_path, checkpoint)
    _rewrite_manifest(root, identity)
    return checkpoint_path


def _rewrite_manifest(run_dir: Path, identity: Dict) -> Path:
    checkpoint_dir = Path(run_dir) / "checkpoints"
    entries = []
    for path in sorted(checkpoint_dir.glob("checkpoint_*.json")):
        document = json.loads(path.read_text(encoding="utf-8"))
        entries.append({
            "cursor": int(document["cursor"]),
            "path": str(path.relative_to(run_dir)),
            "checksum": document["checksum"],
        })
    if not entries:
        raise StableBaseError("cannot write manifest without checkpoints")
    cursors = [entry["cursor"] for entry in entries]
    if cursors != sorted(set(cursors)):
        raise StableBaseError("checkpoint cursors are not strictly increasing")
    manifest = {
        "version": MANIFEST_VERSION,
        "identity": identity,
        "latest_cursor": cursors[-1],
        "checkpoints": entries,
    }
    manifest["manifest_hash"] = json_sha256({
        k: v for k, v in manifest.items() if k != "manifest_hash"
    })
    return _atomic_write_json(Path(run_dir) / "manifest.json", manifest)


def validate_resume_manifest(run_dir: Path, expected_identity: Dict) -> Dict:
    root = Path(run_dir)
    manifest_path = root / "manifest.json"
    if not manifest_path.exists():
        raise StableBaseError("manifest missing")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("version") != MANIFEST_VERSION:
        raise StableBaseError("manifest version mismatch")
    expected_hash = json_sha256({
        k: v for k, v in manifest.items() if k != "manifest_hash"
    })
    if manifest.get("manifest_hash") != expected_hash:
        raise StableBaseError("manifest hash mismatch")
    if manifest.get("identity") != expected_identity:
        raise StableBaseError("resume identity mismatch")
    checkpoints = manifest.get("checkpoints", [])
    cursors = [int(row["cursor"]) for row in checkpoints]
    if not checkpoints or cursors != sorted(set(cursors)):
        raise StableBaseError("checkpoint sequence invalid")

    latest = None
    for row in checkpoints:
        path = root / row["path"]
        document = json.loads(path.read_text(encoding="utf-8"))
        checksum = json_sha256({k: v for k, v in document.items() if k != "checksum"})
        if checksum != document.get("checksum") or checksum != row.get("checksum"):
            raise StableBaseError(f"checkpoint checksum mismatch: {path}")
        if json_sha256(document.get("payload")) != document.get("payload_hash"):
            raise StableBaseError(f"checkpoint payload hash mismatch: {path}")
        if document.get("identity") != expected_identity:
            raise StableBaseError(f"checkpoint identity mismatch: {path}")
        if int(document["cursor"]) == int(manifest["latest_cursor"]):
            latest = document
    if latest is None:
        raise StableBaseError("latest checkpoint not found")
    return latest


def build_report(
    frames: int,
    staging_sources: Sequence[Path],
    provider: Optional[SentenceEmbeddingProvider] = None,
) -> Dict:
    texts = _default_profile_texts(frames)
    profile = profile_residual_cost(texts, provider=provider)
    staging = None
    if staging_sources:
        staging_path = Path(tempfile.mkdtemp(prefix="m6b_staging_")) / "manifest.json"
        staging = stage_corpus(staging_sources, staging_path, max_samples=3)
    identity = run_identity(
        PROGRAM,
        {"frames": frames},
        {"profile_texts_sha256": json_sha256(texts)},
    )
    run_dir = Path(tempfile.mkdtemp(prefix="m6b_longrun_"))
    write_checkpoint(run_dir, identity, frames // 2, {"phase": "half"})
    write_checkpoint(run_dir, identity, frames, {"phase": "done"})
    latest = validate_resume_manifest(run_dir, identity)
    shutil.rmtree(run_dir, ignore_errors=True)
    return {
        "program": PROGRAM,
        "profile": profile,
        "staging": staging,
        "robustness": {
            "manifest_validated": True,
            "latest_cursor": latest["cursor"],
            "resume_identity_sha256": identity["sha256"],
        },
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=PROGRAM)
    parser.add_argument("--frames", type=int, default=60)
    parser.add_argument("--stage", action="append", default=[])
    parser.add_argument("--hash-provider", action="store_true")
    parser.add_argument("--output", default=str(REPORT_PATH))
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))

    provider = HashFallbackProvider() if args.hash_provider else default_provider()
    report = build_report(
        frames=args.frames,
        staging_sources=[Path(p) for p in args.stage],
        provider=provider,
    )
    _atomic_write_json(Path(args.output), report)
    print(f"RESULT: PASS ({PROGRAM} report written to {args.output})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
