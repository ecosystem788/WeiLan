"""Read-only corpus staging adapter for external mature corpora.

The adapter is a dock manifest, not a semantic inlet. It inventories source
files in their native shape and writes only staging metadata plus small sample
previews. It does not import or call the scheduler, working-frame builder, or
online type former, and it never emits FrameStreamScheduler-consumable records.
"""

from __future__ import annotations

import csv
import json
from hashlib import sha256
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence

STAGING_VERSION = "corpus_adapter_staging.v1"
ALLOWED_OUTPUTS = ("staging_manifest", "inventory", "sample_preview")


class CorpusAdapterError(Exception):
    """Raised when a corpus cannot be staged without violating the contract."""


def file_sha256(path: Path) -> str:
    digest = sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _preview_text(value: object, limit: int = 160) -> str:
    text = str(value).replace("\r", " ").replace("\n", " ")
    return text[:limit]


def _sample_json(path: Path, max_samples: int) -> tuple:
    document = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(document, list):
        rows = document
        native_unit = "record"
    elif isinstance(document, dict):
        rows = document.get("items") or document.get("records") or document.get("data")
        if isinstance(rows, list):
            native_unit = "record"
        else:
            rows = [document]
            native_unit = "document"
    else:
        rows = [document]
        native_unit = "document"
    samples = []
    for index, row in enumerate(rows[:max_samples]):
        if isinstance(row, dict):
            text = row.get("text", row)
        else:
            text = row
        samples.append({"index": index, "preview": _preview_text(text)})
    return "json", native_unit, len(rows), samples


def _sample_jsonl(path: Path, max_samples: int) -> tuple:
    count = 0
    samples = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if not line:
                continue
            if count < max_samples:
                try:
                    row = json.loads(line)
                    text = row.get("text", row) if isinstance(row, dict) else row
                except json.JSONDecodeError:
                    text = line
                samples.append({"index": count, "preview": _preview_text(text)})
            count += 1
    return "jsonl", "record", count, samples


def _sample_csv(path: Path, max_samples: int) -> tuple:
    count = 0
    samples = []
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            if count < max_samples:
                text = row.get("text") or row.get("sentence") or row
                samples.append({"index": count, "preview": _preview_text(text)})
            count += 1
    return "csv", "row", count, samples


def _sample_text(path: Path, max_samples: int) -> tuple:
    count = 0
    samples = []
    detected_tsv = False
    with path.open(encoding="utf-8") as handle:
        for raw in handle:
            line = raw.rstrip("\n")
            if not line:
                continue
            text = line
            if "\t" in line:
                detected_tsv = True
                _ident, text = line.split("\t", 1)
            if count < max_samples:
                samples.append({"index": count, "preview": _preview_text(text)})
            count += 1
    source_format = "leipzig_tsv" if detected_tsv else "plain_text"
    return source_format, "line", count, samples


def inspect_source(path: Path, max_samples: int = 5) -> Dict:
    source = Path(path)
    if not source.exists():
        raise CorpusAdapterError(f"source missing: {source}")
    if not source.is_file():
        raise CorpusAdapterError(f"source is not a file: {source}")

    suffix = source.suffix.lower()
    if suffix == ".json":
        source_format, native_unit, unit_count, samples = _sample_json(source, max_samples)
    elif suffix in {".jsonl", ".ndjson"}:
        source_format, native_unit, unit_count, samples = _sample_jsonl(source, max_samples)
    elif suffix == ".csv":
        source_format, native_unit, unit_count, samples = _sample_csv(source, max_samples)
    else:
        source_format, native_unit, unit_count, samples = _sample_text(source, max_samples)

    return {
        "path": str(source),
        "format": source_format,
        "native_unit": native_unit,
        "unit_count": unit_count,
        "byte_size": source.stat().st_size,
        "sha256": file_sha256(source),
        "sample_preview": samples,
        "read_only": True,
        "scheduler_records_generated": False,
        "semantic_main_chain_writes": False,
        "allowed_outputs": list(ALLOWED_OUTPUTS),
    }


def build_staging_manifest(
    sources: Sequence[Path],
    max_samples: int = 5,
    source_labels: Optional[Dict[str, str]] = None,
) -> Dict:
    if not sources:
        raise CorpusAdapterError("no sources provided")
    inventory = []
    labels = source_labels or {}
    for source in sources:
        row = inspect_source(Path(source), max_samples=max_samples)
        row["label"] = labels.get(str(source))
        inventory.append(row)
    return {
        "version": STAGING_VERSION,
        "adapter_contract": {
            "read_only": True,
            "semantic_main_chain_writes": False,
            "scheduler_records_generated": False,
            "allowed_outputs": list(ALLOWED_OUTPUTS),
        },
        "sources": inventory,
        "summary": {
            "source_count": len(inventory),
            "total_units": sum(int(row["unit_count"]) for row in inventory),
            "total_bytes": sum(int(row["byte_size"]) for row in inventory),
        },
    }


def write_staging_manifest(manifest: Dict, output_path: Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = output.with_suffix(output.suffix + ".tmp")
    tmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(output)
    return output


def stage_corpus(
    sources: Sequence[Path],
    output_path: Path,
    max_samples: int = 5,
    source_labels: Optional[Dict[str, str]] = None,
) -> Dict:
    manifest = build_staging_manifest(
        sources,
        max_samples=max_samples,
        source_labels=source_labels,
    )
    write_staging_manifest(manifest, output_path)
    return manifest


__all__ = [
    "ALLOWED_OUTPUTS",
    "CorpusAdapterError",
    "STAGING_VERSION",
    "build_staging_manifest",
    "file_sha256",
    "inspect_source",
    "stage_corpus",
    "write_staging_manifest",
]
