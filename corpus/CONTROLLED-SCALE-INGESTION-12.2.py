#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONTROLLED-SCALE-INGESTION-12.2

受控规模语料输入接线。
用于第 12 轮 CONTROLLED-SCALE-GATE / CORPUS-REENTRY 的语料接入与分片调度。

定位：
- 独立外部接入工具，不属于微澜本体主链。
- 读取 CONTROLLED-CORPUS-AUDIT-12.1.1 审计通过的语料。
- 建立 Record Index 和 Batch Schedule，采用 payload_ref 机制避免全文复制。
- 输出接入清单并决定下一步路由。
"""

import argparse
import json
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional

CURRENT_VERSION = "CONTROLLED-SCALE-INGESTION-12.2"
CURRENT_STAGE = "controlled_scale_ingestion"
CURRENT_STAGE_CN = "受控规模语料输入接线"
SOURCE_CONTROLLED_CORPUS_AUDIT_VERSION = "CONTROLLED-CORPUS-AUDIT-12.1.1"
SOURCE_CONTROLLED_CORPUS_GENERATOR_VERSION = "CONTROLLED-CORPUS-GENERATOR-12.0.2"


def load_json_report(path: Path) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def write_json(path: Path, data: Dict[str, Any]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def write_jsonl(path: Path, items: List[Dict[str, Any]]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n")


def ingest_corpus(corpus_dir: Path, audit_dir: Path, ingestion_output_dir: Path, batch_size: int, active_batch_count: int):
    start_time = time.time()
    ingestion_output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load Audit Reports (12.1.1)
    audit_files = {
        "manifest": "controlled_corpus_audit_manifest.json",
        "summary": "controlled_corpus_audit_summary.json",
        "handoff": "controlled_corpus_audit_handoff.json",
        "receipt": "controlled_corpus_audit_receipt.json",
    }
    
    audit_reports = {}
    for key, filename in audit_files.items():
        path = audit_dir / filename
        data = load_json_report(path)
        audit_reports[key] = data

    source_audit_flags = {f"source_audit_{k}_loaded": v is not None for k, v in audit_reports.items()}
    
    audit_manifest = audit_reports.get("manifest")
    controlled_corpus_audit_passed = audit_manifest.get("controlled_corpus_audit_passed", False) if audit_manifest else False
    next_primary_route_from_audit = audit_manifest.get("next_primary_route", "") if audit_manifest else ""
    next_primary_file_from_audit = audit_manifest.get("next_primary_file_expected", "") if audit_manifest else ""
    controlled_corpus_audit_receipt = audit_manifest.get("controlled_corpus_audit_receipt", "") if audit_manifest else ""

    # 2. Load Corpus Reports (12.0.2)
    corpus_files = {
        "manifest": "controlled_corpus_manifest.json",
        "generation_config": "generation_config.json",
        "language_distribution": "language_distribution.json",
        "duplicate_probe": "duplicate_probe.json",
        "source_text_ref_report": "source_text_ref_report.json",
        "signature_report": "signature_report.json",
    }

    corpus_reports = {}
    for key, filename in corpus_files.items():
        path = corpus_dir / filename
        data = load_json_report(path)
        corpus_reports[key] = data

    source_corpus_flags = {f"source_corpus_{k}_loaded": v is not None for k, v in corpus_reports.items()}

    # Validation
    if not controlled_corpus_audit_passed or controlled_corpus_audit_receipt != "controlled_corpus_audit_ready":
        raise ValueError("Audit not passed or receipt not ready. Cannot proceed with ingestion.")

    corpus_manifest = corpus_reports.get("manifest")
    if not corpus_manifest:
        raise FileNotFoundError("Corpus manifest not found.")

    # 3. Shard Streaming & Ingestion Item Construction
    shards = corpus_manifest.get("shards", [])
    source_shard_count = len(shards)
    actual_shard_count = 0
    source_record_count = corpus_manifest.get("record_count", 0)
    actual_scanned_record_count = 0
    malformed_json_line_count = 0
    empty_line_count = 0
    source_text_ref_missing_count = 0
    signature_missing_count = 0
    empty_text_count = 0

    ingestion_items = []
    record_index_language_counts = Counter()
    record_index_domain_counts = Counter()
    record_index_topic_cluster_counts = Counter()

    for shard_info in shards:
        shard_path = corpus_dir / shard_info["file_name"]
        if not shard_path.exists():
            continue
        
        actual_shard_count += 1
        line_index = 0
        with shard_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    empty_line_count += 1
                    line_index += 1
                    continue
                
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    malformed_json_line_count += 1
                    line_index += 1
                    continue

                actual_scanned_record_count += 1

                # Basic Checks
                if not record.get("source_text_ref"):
                    source_text_ref_missing_count += 1
                if not record.get("signature"):
                    signature_missing_count += 1
                if not record.get("text"):
                    empty_text_count += 1

                # Build Ingestion Item
                ingestion_item_id = f"ingest_{record.get('record_id', '')}"
                payload_ref = {
                    "shard_file": shard_info["file_name"],
                    "line_index": line_index,
                    "source_text_ref": record.get("source_text_ref"),
                    "signature": record.get("signature")
                }

                item = {
                    "ingestion_item_id": ingestion_item_id,
                    "record_id": record.get("record_id"),
                    "source_id": record.get("source_id"),
                    "source_text_ref": record.get("source_text_ref"),
                    "signature": record.get("signature"),
                    "shard_file": shard_info["file_name"],
                    "shard_index": shard_info["shard_index"],
                    "line_index": line_index,
                    "record_index": actual_scanned_record_count - 1,
                    "language": record.get("language"),
                    "domain": record.get("domain"),
                    "topic_cluster": record.get("topic_cluster"),
                    "generation_profile": record.get("generation_profile"),
                    "pressure_tags": record.get("pressure_tags"),
                    "quality_score": record.get("quality_score"),
                    "difficulty_score": record.get("difficulty_score"),
                    "ambiguity_score": record.get("ambiguity_score"),
                    "noise_score": record.get("noise_score"),
                    "record_text_preview": record.get("record_text_preview"),
                    "payload_ref": payload_ref
                }
                
                ingestion_items.append(item)
                record_index_language_counts[item["language"]] += 1
                record_index_domain_counts[item["domain"]] += 1
                record_index_topic_cluster_counts[item["topic_cluster"]] += 1

                line_index += 1

    # 4. Output Record Index
    record_index_path = ingestion_output_dir / "controlled_scale_record_index.jsonl"
    write_jsonl(record_index_path, ingestion_items)
    
    record_index_item_count = len(ingestion_items)
    record_index_source_ref_count = sum(1 for i in ingestion_items if i.get("source_text_ref"))
    record_index_signature_count = sum(1 for i in ingestion_items if i.get("signature"))

    # 5. Build Batch Schedule
    batches = []
    total_items = len(ingestion_items)
    batch_count = (total_items + batch_size - 1) // batch_size if total_items > 0 else 0
    
    for i in range(batch_count):
        start_idx = i * batch_size
        end_idx = min((i + 1) * batch_size, total_items)
        batch_items = ingestion_items[start_idx:end_idx]
        
        batch_id = f"batch_{i:06d}"
        is_active = i < active_batch_count
        
        # Language/Domain counts for this batch
        lang_counts = Counter(item["language"] for item in batch_items)
        domain_counts = Counter(item["domain"] for item in batch_items)
        topic_counts = Counter(item["topic_cluster"] for item in batch_items)
        pressure_counts = Counter()
        for item in batch_items:
            for tag in item.get("pressure_tags", []):
                pressure_counts[tag] += 1

        envelope = {
            "batch_id": batch_id,
            "batch_index": i,
            "active": is_active,
            "record_count": len(batch_items),
            "ingestion_item_refs": [
                {
                    "ingestion_item_id": item["ingestion_item_id"],
                    "record_id": item["record_id"],
                    "source_text_ref": item["source_text_ref"],
                    "signature": item["signature"],
                    "shard_file": item["shard_file"],
                    "line_index": item["line_index"]
                } for item in batch_items
            ],
            "language_counts": dict(lang_counts),
            "domain_counts": dict(domain_counts),
            "topic_cluster_counts": dict(topic_counts),
            "pressure_tag_counts": dict(pressure_counts),
            "payload_ref_only": True
        }
        batches.append(envelope)

    batch_schedule = {
        "batch_schedule_ready": True,
        "batch_size": batch_size,
        "batch_count": batch_count,
        "active_batch_count": sum(1 for b in batches if b["active"]),
        "inactive_batch_count": sum(1 for b in batches if not b["active"]),
        "scheduled_record_count": sum(b["record_count"] for b in batches),
        "active_scheduled_record_count": sum(b["record_count"] for b in batches if b["active"]),
        "batches": [
            {
                "batch_id": b["batch_id"],
                "batch_index": b["batch_index"],
                "start_record_index": i * batch_size,
                "end_record_index": min((i + 1) * batch_size, total_items),
                "record_count": b["record_count"],
                "active": b["active"],
                "batch_envelope_ref": b["batch_id"]
            } for i, b in enumerate(batches)
        ]
    }

    # 6. Output Files
    write_json(ingestion_output_dir / "controlled_scale_batch_schedule.json", batch_schedule)
    
    batch_envelopes_path = ingestion_output_dir / "controlled_scale_batch_envelopes.jsonl"
    write_jsonl(batch_envelopes_path, batches)

    # Consistency Checks
    record_count_consistent = (actual_scanned_record_count == source_record_count)
    
    # Fixed Write Counts
    payload_ref_only = True
    full_text_copied_to_artifacts = False
    real_memory_write_count = 0
    semantic_memory_write_count = 0
    feedback_write_count = 0
    core_runtime_modified_count = 0

    controlled_scale_ingestion_ready = (
        controlled_corpus_audit_passed and
        controlled_corpus_audit_receipt == "controlled_corpus_audit_ready" and
        source_corpus_flags.get("source_corpus_manifest_loaded", False) and
        record_count_consistent and
        actual_shard_count == source_shard_count and
        malformed_json_line_count == 0 and
        source_text_ref_missing_count == 0 and
        signature_missing_count == 0 and
        empty_text_count == 0 and
        record_index_item_count == source_record_count and
        batch_schedule.get("batch_schedule_ready", False) and
        batch_schedule.get("scheduled_record_count", 0) == source_record_count and
        batch_schedule.get("active_batch_count", 0) > 0 and
        payload_ref_only and
        not full_text_copied_to_artifacts and
        real_memory_write_count == 0 and
        semantic_memory_write_count == 0 and
        feedback_write_count == 0 and
        core_runtime_modified_count == 0
    )

    if controlled_scale_ingestion_ready:
        next_primary_route = "controlled_scale_compact_recall_12.3"
        next_primary_file_expected = "CONTROLLED-SCALE-COMPACT-RECALL-12.3.py"
        controlled_scale_ingestion_receipt_status = "controlled_scale_ingestion_ready"
    else:
        next_primary_route = "controlled_scale_ingestion_repair"
        next_primary_file_expected = "CONTROLLED-SCALE-INGESTION-12.2.py"
        controlled_scale_ingestion_receipt_status = "controlled_scale_ingestion_blocked"

    elapsed = time.time() - start_time

    # Manifest
    ingestion_manifest = {
        "ingestion_manifest_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_audit_version": SOURCE_CONTROLLED_CORPUS_AUDIT_VERSION,
        "source_generator_version": SOURCE_CONTROLLED_CORPUS_GENERATOR_VERSION,
        "corpus_dir": str(corpus_dir),
        "audit_dir": str(audit_dir),
        "ingestion_output_dir": str(ingestion_output_dir),
        **source_audit_flags,
        **source_corpus_flags,
        "source_audit_passed": controlled_corpus_audit_passed,
        "source_audit_receipt": controlled_corpus_audit_receipt,
        "source_audit_receipt_ref": str(audit_dir / "controlled_corpus_audit_receipt.json"),
        "source_audit_manifest_ref": str(audit_dir / "controlled_corpus_audit_manifest.json"),
        "source_corpus_manifest_ref": str(corpus_dir / "controlled_corpus_manifest.json"),
        "source_generation_config_ref": str(corpus_dir / "generation_config.json"),
        "source_shard_count": source_shard_count,
        "actual_shard_count": actual_shard_count,
        "source_record_count": source_record_count,
        "actual_scanned_record_count": actual_scanned_record_count,
        "record_count_consistent": record_count_consistent,
        "malformed_json_line_count": malformed_json_line_count,
        "empty_line_count": empty_line_count,
        "source_text_ref_missing_count": source_text_ref_missing_count,
        "signature_missing_count": signature_missing_count,
        "empty_text_count": empty_text_count,
        "record_index_item_count": record_index_item_count,
        "batch_schedule_ready": batch_schedule.get("batch_schedule_ready", False),
        "batch_size": batch_size,
        "batch_count": batch_count,
        "active_batch_count": batch_schedule.get("active_batch_count", 0),
        "inactive_batch_count": batch_schedule.get("inactive_batch_count", 0),
        "scheduled_record_count": batch_schedule.get("scheduled_record_count", 0),
        "active_scheduled_record_count": batch_schedule.get("active_scheduled_record_count", 0),
        "payload_ref_only": payload_ref_only,
        "full_text_copied_to_artifacts": full_text_copied_to_artifacts,
        "real_memory_write_count": real_memory_write_count,
        "semantic_memory_write_count": semantic_memory_write_count,
        "feedback_write_count": feedback_write_count,
        "core_runtime_modified_count": core_runtime_modified_count,
        "controlled_scale_ingestion_ready": controlled_scale_ingestion_ready,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "controlled_scale_ingestion_receipt": controlled_scale_ingestion_receipt_status,
        "elapsed_seconds": round(elapsed, 4)
    }

    write_json(ingestion_output_dir / "controlled_scale_ingestion_manifest.json", ingestion_manifest)
    write_json(ingestion_output_dir / "controlled_scale_ingestion_summary.json", ingestion_manifest)

    # Handoff
    handoff = {
        "handoff_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_audit_version": SOURCE_CONTROLLED_CORPUS_AUDIT_VERSION,
        "source_generator_version": SOURCE_CONTROLLED_CORPUS_GENERATOR_VERSION,
        "source_audit_receipt_ref": str(audit_dir / "controlled_corpus_audit_receipt.json"),
        "source_corpus_manifest_ref": str(corpus_dir / "controlled_corpus_manifest.json"),
        "record_index_ref": str(record_index_path),
        "batch_schedule_ref": str(ingestion_output_dir / "controlled_scale_batch_schedule.json"),
        "batch_envelopes_ref": str(batch_envelopes_path),
        "source_record_count": source_record_count,
        "record_index_item_count": record_index_item_count,
        "batch_count": batch_count,
        "active_batch_count": batch_schedule.get("active_batch_count", 0),
        "payload_ref_only": payload_ref_only,
        "controlled_scale_ingestion_ready": controlled_scale_ingestion_ready,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "controlled_scale_ingestion_receipt": controlled_scale_ingestion_receipt_status
    }
    write_json(ingestion_output_dir / "controlled_scale_ingestion_handoff.json", handoff)

    # Receipt
    receipt = {
        "receipt_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "controlled_scale_ingestion_ready": controlled_scale_ingestion_ready,
        "source_record_count": source_record_count,
        "record_index_item_count": record_index_item_count,
        "batch_count": batch_count,
        "active_batch_count": batch_schedule.get("active_batch_count", 0),
        "payload_ref_only": payload_ref_only,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "status": controlled_scale_ingestion_receipt_status,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    write_json(ingestion_output_dir / "controlled_scale_ingestion_receipt.json", receipt)

    return ingestion_manifest


def print_ingestion_summary(manifest: Dict[str, Any]):
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_audit_version",
        "source_generator_version",
        "corpus_dir",
        "audit_dir",
        "source_audit_passed",
        "source_audit_receipt",
        "source_corpus_manifest_loaded",
        "source_shard_count",
        "actual_shard_count",
        "source_record_count",
        "actual_scanned_record_count",
        "record_count_consistent",
        "malformed_json_line_count",
        "empty_line_count",
        "source_text_ref_missing_count",
        "signature_missing_count",
        "empty_text_count",
        "record_index_item_count",
        "batch_schedule_ready",
        "batch_size",
        "batch_count",
        "active_batch_count",
        "inactive_batch_count",
        "scheduled_record_count",
        "active_scheduled_record_count",
        "payload_ref_only",
        "full_text_copied_to_artifacts",
        "real_memory_write_count",
        "semantic_memory_write_count",
        "feedback_write_count",
        "core_runtime_modified_count",
        "controlled_scale_ingestion_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "controlled_scale_ingestion_receipt",
    ]

    print("=" * 80)
    print("CONTROLLED SCALE INGESTION 12.2 SUMMARY")
    print("=" * 80)
    for field in field_order:
        print(f"{field}: {manifest.get(field, 'N/A')}")
    print("=" * 80)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest controlled corpus for scale gate.")
    parser.add_argument("--corpus-dir", type=str, default="controlled_corpus_12_0", help="Path to the corpus directory.")
    parser.add_argument("--audit-dir", type=str, default="controlled_corpus_audit_12_1", help="Path to the audit directory.")
    parser.add_argument("--ingestion-output-dir", type=str, default="controlled_scale_ingestion_12_2", help="Output directory for ingestion artifacts.")
    parser.add_argument("--batch-size", type=int, default=240, help="Number of records per batch.")
    parser.add_argument("--active-batch-count", type=int, default=8, help="Number of initially active batches.")
    return parser.parse_args()


def main():
    args = parse_args()
    corpus_dir = Path(args.corpus_dir)
    audit_dir = Path(args.audit_dir)
    ingestion_output_dir = Path(args.ingestion_output_dir)
    
    if not corpus_dir.exists():
        print(f"Error: Corpus directory {corpus_dir} does not exist.")
        return
    if not audit_dir.exists():
        print(f"Error: Audit directory {audit_dir} does not exist.")
        return

    manifest = ingest_corpus(corpus_dir, audit_dir, ingestion_output_dir, args.batch_size, args.active_batch_count)
    print_ingestion_summary(manifest)


if __name__ == "__main__":
    main()
