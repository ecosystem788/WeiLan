#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONTROLLED-CORPUS-AUDIT-12.1

受控语料审计器。
用于第 12 轮 CONTROLLED-SCALE-GATE / CORPUS-REENTRY 的语料质量审计。

定位：
- 独立外部审计工具，不属于微澜本体主链。
- 对 CONTROLLED-CORPUS-GENERATOR-12.0.2 生成的语料进行全量或抽样审计。
- 验证 schema、语言字段、重复率、分布及一致性。
- 输出审计报告并决定下一步路由。
"""

import argparse
import json
import os
import random
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional

CURRENT_VERSION = "CONTROLLED-CORPUS-AUDIT-12.1.1"
CURRENT_STAGE = "controlled_corpus_audit_summary_fix"
CURRENT_STAGE_CN = "受控语料审计摘要口径修正"
SOURCE_CONTROLLED_CORPUS_GENERATOR_VERSION = "CONTROLLED-CORPUS-GENERATOR-12.0.2"

REQUIRED_RECORD_FIELDS = [
    "schema_version",
    "source_id",
    "record_id",
    "source_type",
    "domain",
    "topic_cluster",
    "generation_profile",
    "language",
    "script_type",
    "tokenization_mode",
    "key_phrases",
    "zh_terms",
    "en_terms",
    "translation_bridge_terms",
    "pressure_tags",
    "text",
    "record_text_preview",
    "paragraphs",
    "sentences",
    "tokens",
    "source_text_ref",
    "lineage",
    "signature"
]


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


def reservoir_sample(records: List[Dict], sample_size: int) -> List[Dict]:
    """Simple reservoir sampling for a list of records."""
    if len(records) <= sample_size:
        return records
    reservoir = records[:sample_size]
    for i in range(sample_size, len(records)):
        j = random.randint(0, i)
        if j < sample_size:
            reservoir[j] = records[i]
    return reservoir


def audit_corpus(corpus_dir: Path, audit_output_dir: Path, sample_records: int):
    start_time = time.time()
    audit_output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load Source Reports
    report_files = {
        "generation_config": "generation_config.json",
        "manifest": "controlled_corpus_manifest.json",
        "schema_report": "schema_report.json",
        "domain_distribution": "domain_distribution.json",
        "topic_cluster_distribution": "topic_cluster_distribution.json",
        "pressure_tag_distribution": "pressure_tag_distribution.json",
        "generation_profile_distribution": "generation_profile_distribution.json",
        "language_distribution": "language_distribution.json",
        "duplicate_probe": "duplicate_probe.json",
        "source_text_ref_report": "source_text_ref_report.json",
        "signature_report": "signature_report.json",
    }

    loaded_reports = {}
    for key, filename in report_files.items():
        path = corpus_dir / filename
        data = load_json_report(path)
        loaded_reports[key] = data

    source_flags = {f"source_{k}_loaded": v is not None for k, v in loaded_reports.items()}
    all_source_reports_loaded = all(source_flags.values())

    manifest = loaded_reports.get("manifest")
    if not manifest:
        raise FileNotFoundError(f"Manifest not found in {corpus_dir}")

    # 2. Shard Streaming Audit
    shards = manifest.get("shards", [])
    actual_record_count = 0
    actual_shard_count = 0
    malformed_json_line_count = 0
    empty_line_count = 0
    required_field_missing_count = 0
    empty_text_count = 0
    source_text_ref_missing_count = 0
    signature_missing_count = 0
    
    # Consistency Audit Counters
    schema_version_mismatch_count = 0
    source_text_ref_format_error_count = 0
    preview_mismatch_count = 0
    paragraphs_invalid_count = 0
    sentences_invalid_count = 0
    tokens_invalid_count = 0
    pressure_tags_invalid_count = 0
    lineage_invalid_count = 0

    # Language Audit Counters
    language_counts = Counter()
    script_type_counts = Counter()
    tokenization_mode_counts = Counter()
    zh_record_count = 0
    en_record_count = 0
    mixed_record_count = 0
    zh_term_record_count = 0
    en_term_record_count = 0
    translation_bridge_record_count = 0
    zh_field_error_count = 0
    en_field_error_count = 0
    mixed_field_error_count = 0

    # Sample Audit (Reservoir Sampling)
    sample_pool = []
    sample_missing_text_count = 0
    sample_missing_source_text_ref_count = 0
    sample_missing_signature_count = 0
    sample_preview_mismatch_count = 0

    total_lines_processed = 0

    for shard_info in shards:
        shard_path = corpus_dir / shard_info["file_name"]
        if not shard_path.exists() or shard_info.get("byte_size", 0) <= 0:
            continue
        
        actual_shard_count += 1
        with shard_path.open("r", encoding="utf-8") as f:
            for line in f:
                total_lines_processed += 1
                line = line.strip()
                if not line:
                    empty_line_count += 1
                    continue
                
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    malformed_json_line_count += 1
                    continue

                actual_record_count += 1

                # Required Fields Check
                missing_fields = [field for field in REQUIRED_RECORD_FIELDS if field not in record]
                if missing_fields:
                    required_field_missing_count += 1

                # Basic Content Checks
                if not record.get("text"):
                    empty_text_count += 1
                if not record.get("source_text_ref"):
                    source_text_ref_missing_count += 1
                if not record.get("signature"):
                    signature_missing_count += 1

                # Consistency Checks
                if record.get("schema_version") != "weilan_controlled_corpus_v1":
                    schema_version_mismatch_count += 1
                
                expected_ref = f"{record.get('source_id', '')}::{record.get('record_id', '')}"
                if record.get("source_text_ref") != expected_ref:
                    source_text_ref_format_error_count += 1
                
                if record.get("record_text_preview") != record.get("text", "")[:240]:
                    preview_mismatch_count += 1
                
                if not isinstance(record.get("paragraphs"), list):
                    paragraphs_invalid_count += 1
                if not isinstance(record.get("sentences"), list):
                    sentences_invalid_count += 1
                if not isinstance(record.get("tokens"), list):
                    tokens_invalid_count += 1
                if not isinstance(record.get("pressure_tags"), list):
                    pressure_tags_invalid_count += 1
                if not isinstance(record.get("lineage"), dict):
                    lineage_invalid_count += 1

                # Language Field Checks
                lang = record.get("language", "unknown")
                language_counts[lang] += 1
                script_type_counts[record.get("script_type", "unknown")] += 1
                tokenization_mode_counts[record.get("tokenization_mode", "unknown")] += 1

                if lang == "zh":
                    zh_record_count += 1
                    if record.get("zh_terms"):
                        zh_term_record_count += 1
                    if record.get("script_type") != "simplified_chinese" or \
                       record.get("tokenization_mode") != "controlled_phrase_list" or \
                       not record.get("zh_terms"):
                        zh_field_error_count += 1
                
                elif lang == "en":
                    en_record_count += 1
                    if record.get("en_terms"):
                        en_term_record_count += 1
                    if record.get("script_type") != "english" or \
                       record.get("tokenization_mode") != "whitespace_tokens" or \
                       not record.get("en_terms"):
                        en_field_error_count += 1
                
                elif lang == "mixed":
                    mixed_record_count += 1
                    if record.get("zh_terms"):
                        zh_term_record_count += 1
                    if record.get("en_terms"):
                        en_term_record_count += 1
                    if record.get("translation_bridge_terms"):
                        translation_bridge_record_count += 1
                    if record.get("script_type") != "bilingual" or \
                       record.get("tokenization_mode") != "mixed_terms" or \
                       not record.get("zh_terms") or \
                       not record.get("en_terms") or \
                       not record.get("translation_bridge_terms"):
                        mixed_field_error_count += 1

                # Reservoir Sampling
                if len(sample_pool) < sample_records:
                    sample_pool.append(record)
                else:
                    r = random.randint(0, total_lines_processed - 1)
                    if r < sample_records:
                        sample_pool[r] = record

    # Sample Audit Processing
    sample_language_counts = Counter(r.get("language") for r in sample_pool)
    sample_domain_counts = Counter(r.get("domain") for r in sample_pool)
    
    for r in sample_pool:
        if not r.get("text"):
            sample_missing_text_count += 1
        if not r.get("source_text_ref"):
            sample_missing_source_text_ref_count += 1
        if not r.get("signature"):
            sample_missing_signature_count += 1
        if r.get("record_text_preview") != r.get("text", "")[:240]:
            sample_preview_mismatch_count += 1

    sample_audit_passed = (
        sample_missing_text_count == 0 and
        sample_missing_source_text_ref_count == 0 and
        sample_missing_signature_count == 0 and
        sample_preview_mismatch_count == 0
    )

    # Distribution Audit
    manifest_record_count = manifest.get("record_count", 0)
    record_count_consistent = (actual_record_count == manifest_record_count)
    
    manifest_shard_count = len(shards)
    shard_count_consistent = (actual_shard_count == manifest_shard_count)

    domain_count = len(loaded_reports.get("domain_distribution", {}).get("domain_counts", {}))
    topic_cluster_count = len(loaded_reports.get("topic_cluster_distribution", {}).get("topic_cluster_counts", {}))
    pressure_tag_count = len(loaded_reports.get("pressure_tag_distribution", {}).get("pressure_tag_counts", {}))
    language_count = len(language_counts)
    
    domain_distribution_ready = domain_count >= 6
    topic_distribution_ready = topic_cluster_count >= 30
    pressure_distribution_ready = pressure_tag_count >= 20
    language_distribution_ready = language_count == 3
    mixed_bridge_ready = mixed_record_count > 0 and translation_bridge_record_count > 0

    dup_probe = loaded_reports.get("duplicate_probe", {})
    duplicate_record_ratio = dup_probe.get("duplicate_record_ratio", 0)
    exact_duplicate_ratio = dup_probe.get("exact_duplicate_ratio", 0)
    duplicate_budget_respected = dup_probe.get("duplicate_budget_respected", False)
    duplicate_ratio_acceptable = duplicate_record_ratio <= 0.08

    language_field_error_count = zh_field_error_count + en_field_error_count + mixed_field_error_count

    # Route Decision
    controlled_corpus_audit_passed = (
        all_source_reports_loaded and
        record_count_consistent and
        shard_count_consistent and
        required_field_missing_count == 0 and
        malformed_json_line_count == 0 and
        source_text_ref_missing_count == 0 and
        source_text_ref_format_error_count == 0 and
        signature_missing_count == 0 and
        empty_text_count == 0 and
        schema_version_mismatch_count == 0 and
        preview_mismatch_count == 0 and
        language_field_error_count == 0 and
        domain_distribution_ready and
        topic_distribution_ready and
        pressure_distribution_ready and
        language_distribution_ready and
        mixed_bridge_ready and
        duplicate_ratio_acceptable and
        sample_audit_passed
    )

    if controlled_corpus_audit_passed:
        next_primary_route = "controlled_scale_ingestion_12.2"
        next_primary_file_expected = "CONTROLLED-SCALE-INGESTION-12.2.py"
        controlled_corpus_audit_receipt = "controlled_corpus_audit_ready"
    else:
        next_primary_route = "controlled_corpus_generator_repair"
        next_primary_file_expected = "CONTROLLED-CORPUS-GENERATOR-12.0.2.py"
        controlled_corpus_audit_receipt = "controlled_corpus_audit_blocked"

    elapsed = time.time() - start_time

    # Output Files
    audit_manifest = {
        "audit_manifest_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_generator_version": SOURCE_CONTROLLED_CORPUS_GENERATOR_VERSION,
        "corpus_dir": str(corpus_dir),
        "audit_output_dir": str(audit_output_dir),
        "source_manifest_loaded": source_flags.get("source_manifest_loaded", False),
        "all_source_reports_loaded": all_source_reports_loaded,
        "manifest_record_count": manifest_record_count,
        "actual_record_count": actual_record_count,
        "record_count_consistent": record_count_consistent,
        "manifest_shard_count": manifest_shard_count,
        "actual_shard_count": actual_shard_count,
        "shard_count_consistent": shard_count_consistent,
        "required_field_missing_count": required_field_missing_count,
        "malformed_json_line_count": malformed_json_line_count,
        "source_text_ref_missing_count": source_text_ref_missing_count,
        "source_text_ref_format_error_count": source_text_ref_format_error_count,
        "signature_missing_count": signature_missing_count,
        "empty_text_count": empty_text_count,
        "schema_version_mismatch_count": schema_version_mismatch_count,
        "preview_mismatch_count": preview_mismatch_count,
        "language_count": language_count,
        "zh_record_count": zh_record_count,
        "en_record_count": en_record_count,
        "mixed_record_count": mixed_record_count,
        "language_field_error_count": language_field_error_count,
        "domain_distribution_ready": domain_distribution_ready,
        "topic_distribution_ready": topic_distribution_ready,
        "pressure_distribution_ready": pressure_distribution_ready,
        "language_distribution_ready": language_distribution_ready,
        "mixed_bridge_ready": mixed_bridge_ready,
        "duplicate_record_ratio": duplicate_record_ratio,
        "exact_duplicate_ratio": exact_duplicate_ratio,
        "duplicate_budget_respected": duplicate_budget_respected,
        "duplicate_ratio_acceptable": duplicate_ratio_acceptable,
        "sample_audit_passed": sample_audit_passed,
        "controlled_corpus_audit_passed": controlled_corpus_audit_passed,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "controlled_corpus_audit_receipt": controlled_corpus_audit_receipt,
        "elapsed_seconds": round(elapsed, 4)
    }

    write_json(audit_output_dir / "controlled_corpus_audit_manifest.json", audit_manifest)

    write_json(audit_output_dir / "controlled_corpus_schema_audit.json", {
        "schema_audit_ready": True,
        "schema_version_mismatch_count": schema_version_mismatch_count,
        "required_field_missing_count": required_field_missing_count,
        "malformed_json_line_count": malformed_json_line_count,
        "empty_text_count": empty_text_count,
        "source_text_ref_missing_count": source_text_ref_missing_count,
        "source_text_ref_format_error_count": source_text_ref_format_error_count,
        "signature_missing_count": signature_missing_count,
        "preview_mismatch_count": preview_mismatch_count,
        "consistency_checks": {
            "paragraphs_invalid_count": paragraphs_invalid_count,
            "sentences_invalid_count": sentences_invalid_count,
            "tokens_invalid_count": tokens_invalid_count,
            "pressure_tags_invalid_count": pressure_tags_invalid_count,
            "lineage_invalid_count": lineage_invalid_count,
        }
    })

    write_json(audit_output_dir / "controlled_corpus_shard_audit.json", {
        "shard_audit_ready": True,
        "manifest_shard_count": manifest_shard_count,
        "actual_shard_count": actual_shard_count,
        "shard_count_consistent": shard_count_consistent,
        "total_lines_processed": total_lines_processed,
        "empty_line_count": empty_line_count
    })

    write_json(audit_output_dir / "controlled_corpus_language_audit.json", {
        "language_audit_ready": True,
        "language_counts": dict(language_counts),
        "script_type_counts": dict(script_type_counts),
        "tokenization_mode_counts": dict(tokenization_mode_counts),
        "zh_record_count": zh_record_count,
        "en_record_count": en_record_count,
        "mixed_record_count": mixed_record_count,
        "zh_term_record_count": zh_term_record_count,
        "en_term_record_count": en_term_record_count,
        "translation_bridge_record_count": translation_bridge_record_count,
        "language_field_error_count": language_field_error_count,
        "zh_field_error_count": zh_field_error_count,
        "en_field_error_count": en_field_error_count,
        "mixed_field_error_count": mixed_field_error_count
    })

    write_json(audit_output_dir / "controlled_corpus_duplicate_audit.json", {
        "duplicate_audit_ready": True,
        "duplicate_record_ratio": duplicate_record_ratio,
        "exact_duplicate_ratio": exact_duplicate_ratio,
        "duplicate_budget_respected": duplicate_budget_respected,
        "duplicate_ratio_acceptable": duplicate_ratio_acceptable
    })

    write_json(audit_output_dir / "controlled_corpus_sample_audit.json", {
        "sample_audit_ready": True,
        "sample_size": len(sample_pool),
        "sample_record_refs": [r.get("record_id") for r in sample_pool],
        "sample_language_counts": dict(sample_language_counts),
        "sample_domain_counts": dict(sample_domain_counts),
        "sample_missing_text_count": sample_missing_text_count,
        "sample_missing_source_text_ref_count": sample_missing_source_text_ref_count,
        "sample_missing_signature_count": sample_missing_signature_count,
        "sample_preview_mismatch_count": sample_preview_mismatch_count,
        "sample_audit_passed": sample_audit_passed
    })

    write_json(audit_output_dir / "controlled_corpus_audit_summary.json", audit_manifest)

    write_json(audit_output_dir / "controlled_corpus_audit_handoff.json", {
        "handoff_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_generator_version": SOURCE_CONTROLLED_CORPUS_GENERATOR_VERSION,
        "corpus_dir": str(corpus_dir),
        "audit_output_dir": str(audit_output_dir),
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "controlled_corpus_audit_receipt": controlled_corpus_audit_receipt,
        "audit_passed": controlled_corpus_audit_passed
    })

    write_json(audit_output_dir / "controlled_corpus_audit_receipt.json", {
        "receipt_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "controlled_corpus_audit_passed": controlled_corpus_audit_passed,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "status": controlled_corpus_audit_receipt,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "version": CURRENT_VERSION
    })

    return audit_manifest


def print_audit_summary(manifest: Dict[str, Any]):
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_generator_version",
        "corpus_dir",
        "source_manifest_loaded",
        "all_source_reports_loaded",
        "manifest_record_count",
        "actual_record_count",
        "record_count_consistent",
        "manifest_shard_count",
        "actual_shard_count",
        "shard_count_consistent",
        "required_field_missing_count",
        "malformed_json_line_count",
        "source_text_ref_missing_count",
        "source_text_ref_format_error_count",
        "signature_missing_count",
        "empty_text_count",
        "schema_version_mismatch_count",
        "preview_mismatch_count",
        "language_count",
        "zh_record_count",
        "en_record_count",
        "mixed_record_count",
        "language_field_error_count",
        "domain_distribution_ready",
        "topic_distribution_ready",
        "pressure_distribution_ready",
        "language_distribution_ready",
        "mixed_bridge_ready",
        "duplicate_record_ratio",
        "exact_duplicate_ratio",
        "duplicate_budget_respected",
        "duplicate_ratio_acceptable",
        "sample_audit_passed",
        "controlled_corpus_audit_passed",
        "next_primary_route",
        "next_primary_file_expected",
        "controlled_corpus_audit_receipt",
    ]

    print("=" * 80)
    print("CONTROLLED CORPUS AUDIT 12.1 SUMMARY")
    print("=" * 80)
    for field in field_order:
        print(f"{field}: {manifest.get(field, 'N/A')}")
    print("=" * 80)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit controlled corpus generated by 12.0.2.")
    parser.add_argument("--corpus-dir", type=str, default="controlled_corpus_12_0", help="Path to the corpus directory.")
    parser.add_argument("--audit-output-dir", type=str, default="controlled_corpus_audit_12_1", help="Output directory for audit reports.")
    parser.add_argument("--sample-records", type=int, default=200, help="Number of records to sample for detailed audit.")
    return parser.parse_args()


def main():
    args = parse_args()
    corpus_dir = Path(args.corpus_dir)
    audit_output_dir = Path(args.audit_output_dir)
    
    if not corpus_dir.exists():
        print(f"Error: Corpus directory {corpus_dir} does not exist.")
        return

    manifest = audit_corpus(corpus_dir, audit_output_dir, args.sample_records)
    print_audit_summary(manifest)


if __name__ == "__main__":
    main()
