#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONTROLLED-SCALE-COMPACT-RECALL-12.3

受控规模语料压缩与召回。
用于第 12 轮 CONTROLLED-SCALE-GATE / CORPUS-REENTRY 的语料压缩与召回索引构建。

定位：
- 独立外部接入工具，不属于微澜本体主链。
- 读取 CONTROLLED-SCALE-INGESTION-12.2 的接入结果。
- 对 active batch 进行回读验证，构建 compact item（不含全文）。
- 建立 recall index 和 recall probe，支持语义检索。
- 输出压缩清单并决定下一步路由。
"""

import argparse
import hashlib
import json
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

CURRENT_VERSION = "CONTROLLED-SCALE-COMPACT-RECALL-12.3.2"
CURRENT_STAGE = "controlled_scale_compact_recall_token_normalization_fix"
CURRENT_STAGE_CN = "受控规模语料压缩召回 token 归一修正"
SOURCE_CONTROLLED_SCALE_INGESTION_VERSION = "CONTROLLED-SCALE-INGESTION-12.2"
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


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    items = []
    try:
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        items.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
    except Exception:
        pass
    return items


def write_json(path: Path, data: Dict[str, Any]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def write_jsonl(path: Path, items: List[Dict[str, Any]]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n")


def normalize_token_values(value) -> List[str]:
    """归一化 token 值为扁平字符串列表"""
    if value is None:
        return []
    
    if isinstance(value, str):
        return [value] if value.strip() else []
    
    if isinstance(value, (int, float, bool)):
        str_val = str(value)
        return [str_val] if str_val.strip() else []
    
    if isinstance(value, (list, tuple, set)):
        result = []
        for item in value:
            result.extend(normalize_token_values(item))
        return result
    
    if isinstance(value, dict):
        # 递归展开 dict 的 values
        result = []
        for k, v in value.items():
            result.extend(normalize_token_values(k))
            result.extend(normalize_token_values(v))
        return result
    
    # 其他类型转字符串
    str_val = str(value)
    return [str_val] if str_val.strip() else []


def unique_token_list(values, limit=64) -> List[str]:
    """去重并限制 token 数量"""
    # 归一化所有值
    normalized = normalize_token_values(values)
    
    # 转为字符串并 strip
    tokens = [str(t).strip() for t in normalized]
    
    # 过滤空值
    tokens = [t for t in tokens if t]
    
    # 按顺序去重
    seen = set()
    unique_tokens = []
    for token in tokens:
        if token not in seen:
            seen.add(token)
            unique_tokens.append(token)
    
    # 限制数量
    return unique_tokens[:limit]


def generate_stable_hash(*args) -> str:
    """生成稳定短 hash"""
    content = "|".join(str(a) for a in args if a is not None)
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]


def extract_tokens_from_fields(key_phrases, zh_terms, en_terms, 
                                translation_bridge_terms, pressure_tags, 
                                domain, topic_cluster, tokens=None) -> List[str]:
    """从多个字段提取 tokens，归一化、去重后最多保留 64 个"""
    # 收集所有字段
    all_values = []
    if key_phrases:
        all_values.append(key_phrases)
    if zh_terms:
        all_values.append(zh_terms)
    if en_terms:
        all_values.append(en_terms)
    if translation_bridge_terms:
        all_values.append(translation_bridge_terms)
    if pressure_tags:
        all_values.append(pressure_tags)
    if domain:
        all_values.append(domain)
    if topic_cluster:
        all_values.append(topic_cluster)
    if tokens:
        all_values.append(tokens)
    
    # 统一调用 unique_token_list 处理
    return unique_token_list(all_values, limit=64)


def build_compact_item(ingestion_item: Dict[str, Any]) -> Dict[str, Any]:
    """构建 compact item，不包含全文"""
    record_id = ingestion_item.get("record_id", "")
    source_text_ref = ingestion_item.get("source_text_ref", "")
    signature = ingestion_item.get("signature", "")
    
    # 提取预览 tokens
    key_phrases = ingestion_item.get("key_phrases", [])
    zh_terms = ingestion_item.get("zh_terms", [])
    en_terms = ingestion_item.get("en_terms", [])
    translation_bridge_terms = ingestion_item.get("translation_bridge_terms", [])
    pressure_tags = ingestion_item.get("pressure_tags", [])
    domain = ingestion_item.get("domain", "")
    topic_cluster = ingestion_item.get("topic_cluster", "")
    tokens = ingestion_item.get("tokens", [])
    
    preview_tokens = extract_tokens_from_fields(
        key_phrases, zh_terms, en_terms, translation_bridge_terms,
        pressure_tags, domain, topic_cluster, tokens
    )
    
    # 生成 translation_bridge_terms_flat
    translation_bridge_terms_flat = unique_token_list(translation_bridge_terms, limit=64)
    
    # 生成 compact signature（使用 preview_tokens，不使用原始嵌套 list）
    compact_signature = generate_stable_hash(source_text_ref, signature, "|".join(preview_tokens))
    
    compact_item = {
        "compact_item_id": f"compact_{record_id}",
        "ingestion_item_id": ingestion_item.get("ingestion_item_id", ""),
        "record_id": record_id,
        "source_text_ref": source_text_ref,
        "signature": signature,
        "batch_id": ingestion_item.get("batch_id", ""),
        "batch_index": ingestion_item.get("batch_index", -1),
        "language": ingestion_item.get("language", ""),
        "domain": domain,
        "topic_cluster": topic_cluster,
        "generation_profile": ingestion_item.get("generation_profile", ""),
        "pressure_tags": pressure_tags,
        "record_text_preview": ingestion_item.get("record_text_preview", ""),
        "preview_tokens": preview_tokens,
        "tokens": tokens,
        "key_phrases": key_phrases,
        "zh_terms": zh_terms,
        "en_terms": en_terms,
        "translation_bridge_terms": translation_bridge_terms,
        "translation_bridge_terms_flat": translation_bridge_terms_flat,
        "payload_ref": ingestion_item.get("payload_ref", {}),
        "compact_signature": compact_signature
    }
    
    return compact_item


def build_recall_index(compact_items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """构建召回索引"""
    token_index = defaultdict(list)
    language_index = defaultdict(list)
    domain_index = defaultdict(list)
    topic_cluster_index = defaultdict(list)
    pressure_tag_index = defaultdict(list)
    source_ref_index = defaultdict(list)
    signature_index = defaultdict(list)
    batch_index = defaultdict(list)
    mixed_bridge_index = defaultdict(list)
    translation_bridge_index = defaultdict(list)
    
    for item in compact_items:
        compact_item_ref = {
            "compact_item_id": item["compact_item_id"],
            "record_id": item["record_id"],
            "source_text_ref": item["source_text_ref"],
            "signature": item["signature"],
            "batch_id": item["batch_id"],
            "batch_index": item["batch_index"]
        }
        
        # Token index
        for token in item.get("preview_tokens", []):
            token_index[token].append(compact_item_ref)
        
        # Language index
        lang = item.get("language", "")
        if lang:
            language_index[lang].append(compact_item_ref)
        
        # Domain index
        domain = item.get("domain", "")
        if domain:
            domain_index[domain].append(compact_item_ref)
        
        # Topic cluster index
        topic = item.get("topic_cluster", "")
        if topic:
            topic_cluster_index[topic].append(compact_item_ref)
        
        # Pressure tag index - use normalized tokens
        pressure_tags_normalized = unique_token_list(item.get("pressure_tags", []))
        for tag in pressure_tags_normalized:
            pressure_tag_index[tag].append(compact_item_ref)
        
        # Source ref index
        source_ref = item.get("source_text_ref", "")
        if source_ref:
            source_ref_index[source_ref].append(compact_item_ref)
        
        # Signature index
        sig = item.get("signature", "")
        if sig:
            signature_index[sig].append(compact_item_ref)
        
        # Batch index
        batch_id = item.get("batch_id", "")
        batch_idx = item.get("batch_index", -1)
        if batch_id and batch_idx >= 0:
            batch_index[batch_id].append(compact_item_ref)
        
        # Mixed bridge index - prioritize translation_bridge_terms_flat
        translation_bridge_terms_flat = item.get("translation_bridge_terms_flat", [])
        if translation_bridge_terms_flat:
            for bridge_term in translation_bridge_terms_flat:
                mixed_bridge_index[bridge_term].append(compact_item_ref)
        else:
            # Fallback to language + domain
            if lang and domain:
                bridge_key = f"{lang}_{domain}"
                mixed_bridge_index[bridge_key].append(compact_item_ref)
        
        # Translation bridge index - use translation_bridge_terms_flat
        if translation_bridge_terms_flat:
            for bridge_term in translation_bridge_terms_flat:
                translation_bridge_index[bridge_term].append(compact_item_ref)
    
    recall_index = {
        "recall_index_ready": True,
        "token_index": dict(token_index),
        "language_index": dict(language_index),
        "domain_index": dict(domain_index),
        "topic_cluster_index": dict(topic_cluster_index),
        "pressure_tag_index": dict(pressure_tag_index),
        "source_ref_index": dict(source_ref_index),
        "signature_index": dict(signature_index),
        "batch_index": dict(batch_index),
        "mixed_bridge_index": dict(mixed_bridge_index),
        "translation_bridge_index": dict(translation_bridge_index)
    }
    
    return recall_index


def build_recall_probe(recall_index: Dict[str, Any]) -> Dict[str, Any]:
    """构建召回探针"""
    probes = {}
    
    # Token probe
    token_keys = list(recall_index.get("token_index", {}).keys())
    if token_keys:
        probe_token = token_keys[0]
        probes["token_probe"] = {
            "query": probe_token,
            "hits": len(recall_index["token_index"][probe_token])
        }
    
    # Language probe
    lang_keys = list(recall_index.get("language_index", {}).keys())
    if lang_keys:
        probe_lang = lang_keys[0]
        probes["language_probe"] = {
            "query": probe_lang,
            "hits": len(recall_index["language_index"][probe_lang])
        }
    
    # Domain probe
    domain_keys = list(recall_index.get("domain_index", {}).keys())
    if domain_keys:
        probe_domain = domain_keys[0]
        probes["domain_probe"] = {
            "query": probe_domain,
            "hits": len(recall_index["domain_index"][probe_domain])
        }
    
    # Topic cluster probe
    topic_keys = list(recall_index.get("topic_cluster_index", {}).keys())
    if topic_keys:
        probe_topic = topic_keys[0]
        probes["topic_cluster_probe"] = {
            "query": probe_topic,
            "hits": len(recall_index["topic_cluster_index"][probe_topic])
        }
    
    # Pressure tag probe
    pressure_keys = list(recall_index.get("pressure_tag_index", {}).keys())
    if pressure_keys:
        probe_pressure = pressure_keys[0]
        probes["pressure_tag_probe"] = {
            "query": probe_pressure,
            "hits": len(recall_index["pressure_tag_index"][probe_pressure])
        }
    
    # Source text ref probe
    source_ref_keys = list(recall_index.get("source_ref_index", {}).keys())
    if source_ref_keys:
        probe_source = source_ref_keys[0]
        probes["source_text_ref_probe"] = {
            "query": probe_source,
            "hits": len(recall_index["source_ref_index"][probe_source])
        }
    
    # Batch probe
    batch_keys = list(recall_index.get("batch_index", {}).keys())
    if batch_keys:
        probe_batch = batch_keys[0]
        probes["batch_probe"] = {
            "query": probe_batch,
            "hits": len(recall_index["batch_index"][probe_batch])
        }
    
    # Mixed bridge probe
    bridge_keys = list(recall_index.get("mixed_bridge_index", {}).keys())
    if bridge_keys:
        probe_bridge = bridge_keys[0]
        probes["mixed_bridge_probe"] = {
            "query": probe_bridge,
            "hits": len(recall_index["mixed_bridge_index"][probe_bridge])
        }
    
    # Calculate statistics
    query_count = len(probes)
    empty_count = sum(1 for p in probes.values() if p["hits"] == 0)
    hit_count = sum(1 for p in probes.values() if p["hits"] > 0)
    max_hit_count = max((p["hits"] for p in probes.values()), default=0)
    mean_hit_count = sum(p["hits"] for p in probes.values()) / query_count if query_count > 0 else 0
    
    recall_probe = {
        "recall_probe_ready": True,
        "probes": probes,
        "recall_probe_query_count": query_count,
        "recall_probe_empty_count": empty_count,
        "recall_probe_hit_count": hit_count,
        "recall_probe_max_hit_count": max_hit_count,
        "recall_probe_mean_hit_count": round(mean_hit_count, 2)
    }
    
    return recall_probe


def compact_recall_pipeline(corpus_dir: Path, ingestion_dir: Path, 
                             compact_recall_output_dir: Path, max_active_batches: int):
    start_time = time.time()
    compact_recall_output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load Ingestion Reports (12.2)
    ingestion_files = {
        "manifest": "controlled_scale_ingestion_manifest.json",
        "summary": "controlled_scale_ingestion_summary.json",
        "handoff": "controlled_scale_ingestion_handoff.json",
        "receipt": "controlled_scale_ingestion_receipt.json",
    }
    
    ingestion_reports = {}
    for key, filename in ingestion_files.items():
        path = ingestion_dir / filename
        data = load_json_report(path)
        ingestion_reports[key] = data

    source_ingestion_flags = {f"source_ingestion_{k}_loaded": v is not None for k, v in ingestion_reports.items()}
    
    ingestion_manifest = ingestion_reports.get("manifest")
    if not ingestion_manifest:
        raise FileNotFoundError("Ingestion manifest not found.")
    
    controlled_scale_ingestion_ready = ingestion_manifest.get("controlled_scale_ingestion_ready", False)
    controlled_scale_ingestion_receipt = ingestion_manifest.get("controlled_scale_ingestion_receipt", "")
    payload_ref_only = ingestion_manifest.get("payload_ref_only", False)

    # 2. Load additional ingestion files
    record_index_path = ingestion_dir / "controlled_scale_record_index.jsonl"
    batch_schedule_path = ingestion_dir / "controlled_scale_batch_schedule.json"
    batch_envelopes_path = ingestion_dir / "controlled_scale_batch_envelopes.jsonl"
    
    source_record_index_loaded = record_index_path.exists()
    source_batch_schedule_loaded = batch_schedule_path.exists()
    source_batch_envelopes_loaded = batch_envelopes_path.exists()
    
    # Load record index
    record_index_items = load_jsonl(record_index_path) if source_record_index_loaded else []
    
    # Load batch schedule
    batch_schedule = load_json_report(batch_schedule_path) if source_batch_schedule_loaded else {}
    
    # Load batch envelopes
    batch_envelopes = load_jsonl(batch_envelopes_path) if source_batch_envelopes_loaded else []

    # Validation
    if not controlled_scale_ingestion_ready or controlled_scale_ingestion_receipt != "controlled_scale_ingestion_ready":
        raise ValueError("Ingestion not ready or receipt not ready. Cannot proceed with compact recall.")
    
    if not payload_ref_only:
        raise ValueError("Payload ref only must be True for compact recall.")

    # 3. Select Active Batches
    batches = batch_schedule.get("batches", [])
    source_batch_count = len(batches)
    active_batches = [b for b in batches if b.get("active", False)]
    source_active_batch_count = len(active_batches)
    
    # Apply max_active_batches limit
    selected_active_batches = active_batches[:max_active_batches]
    selected_active_batch_count = len(selected_active_batches)
    
    # Collect active batch IDs
    active_batch_ids = {b["batch_id"] for b in selected_active_batches}
    active_batch_indices = {b["batch_index"] for b in selected_active_batches}

    # 4. Build Active Record Map from Envelopes (with batch info)
    active_ingestion_refs = []
    for envelope in batch_envelopes:
        if envelope.get("batch_id") in active_batch_ids:
            batch_id = envelope.get("batch_id", "")
            batch_index = envelope.get("batch_index", -1)
            for ref in envelope.get("ingestion_item_refs", []):
                # Add batch info to each ref
                ref_with_batch = ref.copy()
                ref_with_batch["batch_id"] = batch_id
                ref_with_batch["batch_index"] = batch_index
                active_ingestion_refs.append(ref_with_batch)
    
    active_ingestion_ref_count = len(active_ingestion_refs)
    
    # Calculate selected_active_record_count_from_schedule
    selected_active_record_count_from_schedule = sum(
        b.get("record_count", 0) for b in selected_active_batches
    )
    
    # Create lookup map for record index
    record_index_map = {}
    for item in record_index_items:
        key = (item.get("shard_file"), item.get("line_index"))
        record_index_map[key] = item

    # 5. Real Payload Back-read from Corpus Shards
    payload_record_loaded_count = 0
    payload_record_missing_count = 0
    payload_signature_mismatch_count = 0
    payload_source_ref_mismatch_count = 0
    
    # Statistics for loaded fields
    payload_terms_loaded_count = 0
    payload_key_phrases_loaded_count = 0
    payload_zh_terms_loaded_count = 0
    payload_en_terms_loaded_count = 0
    payload_translation_bridge_terms_loaded_count = 0
    payload_tokens_loaded_count = 0
    
    enriched_active_items = []
    
    for ref in active_ingestion_refs:
        shard_file = ref.get("shard_file", "")
        line_index = ref.get("line_index", -1)
        
        # Read from actual corpus shard file
        shard_path = corpus_dir / shard_file
        if not shard_path.exists():
            payload_record_missing_count += 1
            continue
        
        # Read specific line from shard
        try:
            with shard_path.open("r", encoding="utf-8") as f:
                for current_line_idx, line in enumerate(f):
                    if current_line_idx == line_index:
                        line = line.strip()
                        if not line:
                            payload_record_missing_count += 1
                            break
                        try:
                            original_record = json.loads(line)
                        except json.JSONDecodeError:
                            payload_record_missing_count += 1
                            break
                        
                        # Verify consistency
                        if original_record.get("signature") != ref.get("signature"):
                            payload_signature_mismatch_count += 1
                            break
                        
                        if original_record.get("source_text_ref") != ref.get("source_text_ref"):
                            payload_source_ref_mismatch_count += 1
                            break
                        
                        payload_record_loaded_count += 1
                        
                        # Extract compact needed fields from original record
                        tokens = original_record.get("tokens", [])
                        key_phrases = original_record.get("key_phrases", [])
                        zh_terms = original_record.get("zh_terms", [])
                        en_terms = original_record.get("en_terms", [])
                        translation_bridge_terms = original_record.get("translation_bridge_terms", [])
                        paragraphs = original_record.get("paragraphs", [])
                        sentences = original_record.get("sentences", [])
                        record_text_preview = original_record.get("record_text_preview", "")
                        language = original_record.get("language", "")
                        domain = original_record.get("domain", "")
                        topic_cluster = original_record.get("topic_cluster", "")
                        generation_profile = original_record.get("generation_profile", "")
                        pressure_tags = original_record.get("pressure_tags", [])
                        quality_score = original_record.get("quality_score", 0)
                        difficulty_score = original_record.get("difficulty_score", 0)
                        ambiguity_score = original_record.get("ambiguity_score", 0)
                        noise_score = original_record.get("noise_score", 0)
                        
                        # Count loaded fields
                        if tokens:
                            payload_tokens_loaded_count += 1
                        if key_phrases:
                            payload_key_phrases_loaded_count += 1
                        if zh_terms:
                            payload_zh_terms_loaded_count += 1
                        if en_terms:
                            payload_en_terms_loaded_count += 1
                        if translation_bridge_terms:
                            payload_translation_bridge_terms_loaded_count += 1
                        
                        if tokens or key_phrases or zh_terms or en_terms or translation_bridge_terms:
                            payload_terms_loaded_count += 1
                        
                        # Enrich with batch info and extracted fields
                        enriched_item = {
                            "record_id": original_record.get("record_id", ""),
                            "source_text_ref": original_record.get("source_text_ref", ""),
                            "signature": original_record.get("signature", ""),
                            "batch_id": ref.get("batch_id", ""),
                            "batch_index": ref.get("batch_index", -1),
                            "tokens": tokens,
                            "key_phrases": key_phrases,
                            "zh_terms": zh_terms,
                            "en_terms": en_terms,
                            "translation_bridge_terms": translation_bridge_terms,
                            "paragraphs": paragraphs,
                            "sentences": sentences,
                            "record_text_preview": record_text_preview,
                            "language": language,
                            "domain": domain,
                            "topic_cluster": topic_cluster,
                            "generation_profile": generation_profile,
                            "pressure_tags": pressure_tags,
                            "quality_score": quality_score,
                            "difficulty_score": difficulty_score,
                            "ambiguity_score": ambiguity_score,
                            "noise_score": noise_score,
                            "payload_ref": ref.get("payload_ref", {})
                        }
                        enriched_active_items.append(enriched_item)
                        break
        except Exception:
            payload_record_missing_count += 1
            continue
    
    # Use schedule-based count, not loaded count
    selected_active_record_count = selected_active_record_count_from_schedule

    # 6. Build Compact Items
    compact_items = []
    for item in enriched_active_items:
        compact_item = build_compact_item(item)
        compact_items.append(compact_item)
    
    compact_item_count = len(compact_items)
    
    # Statistics
    compact_signatures = set(item["compact_signature"] for item in compact_items)
    compact_signature_count = len(compact_signatures)
    
    compact_languages = set(item["language"] for item in compact_items if item["language"])
    compact_language_count = len(compact_languages)
    
    compact_domains = set(item["domain"] for item in compact_items if item["domain"])
    compact_domain_count = len(compact_domains)
    
    compact_topics = set(item["topic_cluster"] for item in compact_items if item["topic_cluster"])
    compact_topic_cluster_count = len(compact_topics)
    
    compact_pressure_tags = set()
    for item in compact_items:
        for tag in item.get("pressure_tags", []):
            compact_pressure_tags.add(tag)
    compact_pressure_tag_count = len(compact_pressure_tags)
    
    # Fixed flags
    compact_payload_ref_only = True
    full_text_copied_to_compact = False

    # 7. Output Compact Items
    compact_items_path = compact_recall_output_dir / "controlled_scale_compact_items.jsonl"
    write_jsonl(compact_items_path, compact_items)

    # 8. Build Recall Index
    recall_index = build_recall_index(compact_items)
    recall_index_path = compact_recall_output_dir / "controlled_scale_recall_index.json"
    write_json(recall_index_path, recall_index)
    
    recall_index_ready = recall_index.get("recall_index_ready", False)
    
    token_index_key_count = len(recall_index.get("token_index", {}))
    language_index_key_count = len(recall_index.get("language_index", {}))
    domain_index_key_count = len(recall_index.get("domain_index", {}))
    topic_cluster_index_key_count = len(recall_index.get("topic_cluster_index", {}))
    pressure_tag_index_key_count = len(recall_index.get("pressure_tag_index", {}))
    source_ref_index_key_count = len(recall_index.get("source_ref_index", {}))
    signature_index_key_count = len(recall_index.get("signature_index", {}))
    batch_index_key_count = len(recall_index.get("batch_index", {}))
    mixed_bridge_index_key_count = len(recall_index.get("mixed_bridge_index", {}))
    translation_bridge_index_key_count = len(recall_index.get("translation_bridge_index", {}))
    
    # Count items in translation bridge index
    translation_bridge_item_count = sum(
        len(v) for v in recall_index.get("translation_bridge_index", {}).values()
    )

    # 9. Build Recall Probe
    recall_probe = build_recall_probe(recall_index)
    recall_probe_path = compact_recall_output_dir / "controlled_scale_recall_probe.json"
    write_json(recall_probe_path, recall_probe)
    
    recall_probe_ready = recall_probe.get("recall_probe_ready", False)
    recall_probe_query_count = recall_probe.get("recall_probe_query_count", 0)
    recall_probe_empty_count = recall_probe.get("recall_probe_empty_count", 0)
    recall_probe_hit_count = recall_probe.get("recall_probe_hit_count", 0)
    recall_probe_max_hit_count = recall_probe.get("recall_probe_max_hit_count", 0)
    recall_probe_mean_hit_count = recall_probe.get("recall_probe_mean_hit_count", 0)

    # 11. Fixed Write Counts
    semantic_growth_count = 0
    semantic_memory_write_count = 0
    feedback_write_count = 0
    core_memory_write_count = 0
    
    # Fixed flag
    payload_backread_used = True

    # 12. Ready Condition Check
    controlled_scale_compact_recall_ready = (
        controlled_scale_ingestion_ready and
        controlled_scale_ingestion_receipt == "controlled_scale_ingestion_ready" and
        source_record_index_loaded and
        source_batch_schedule_loaded and
        source_batch_envelopes_loaded and
        selected_active_batch_count > 0 and
        selected_active_record_count > 0 and
        active_ingestion_ref_count == selected_active_record_count_from_schedule and
        payload_record_loaded_count == selected_active_record_count_from_schedule and
        payload_record_missing_count == 0 and
        payload_signature_mismatch_count == 0 and
        payload_source_ref_mismatch_count == 0 and
        compact_item_count == selected_active_record_count_from_schedule and
        compact_payload_ref_only and
        not full_text_copied_to_compact and
        recall_index_ready and
        token_index_key_count > 0 and
        language_index_key_count > 0 and
        domain_index_key_count > 0 and
        topic_cluster_index_key_count > 0 and
        pressure_tag_index_key_count > 0 and
        batch_index_key_count == selected_active_batch_count and
        batch_index_key_count > 0 and
        recall_probe_ready and
        recall_probe_query_count >= 8 and
        recall_probe_hit_count > 0 and
        payload_backread_used and
        payload_terms_loaded_count > 0 and
        payload_zh_terms_loaded_count > 0 and
        payload_en_terms_loaded_count > 0 and
        payload_translation_bridge_terms_loaded_count > 0 and
        semantic_growth_count == 0 and
        semantic_memory_write_count == 0 and
        feedback_write_count == 0 and
        core_memory_write_count == 0
    )

    # 12. Route Decision
    if controlled_scale_compact_recall_ready:
        next_primary_route = "controlled_scale_dynamics_semantic_12.4"
        next_primary_file_expected = "CONTROLLED-SCALE-DYNAMICS-SEMANTIC-12.4.py"
        controlled_scale_compact_recall_receipt_status = "controlled_scale_compact_recall_ready"
    else:
        next_primary_route = "controlled_scale_compact_recall_repair"
        next_primary_file_expected = "CONTROLLED-SCALE-COMPACT-RECALL-12.3.1.py"
        controlled_scale_compact_recall_receipt_status = "controlled_scale_compact_recall_blocked"

    elapsed = time.time() - start_time

    # 13. Output Manifest
    compact_recall_manifest = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_ingestion_version": SOURCE_CONTROLLED_SCALE_INGESTION_VERSION,
        "source_audit_version": SOURCE_CONTROLLED_CORPUS_AUDIT_VERSION,
        "source_generator_version": SOURCE_CONTROLLED_CORPUS_GENERATOR_VERSION,
        "corpus_dir": str(corpus_dir),
        "ingestion_dir": str(ingestion_dir),
        "compact_recall_output_dir": str(compact_recall_output_dir),
        **source_ingestion_flags,
        "source_ingestion_ready": controlled_scale_ingestion_ready,
        "source_ingestion_receipt": controlled_scale_ingestion_receipt,
        "source_record_count": ingestion_manifest.get("source_record_count", 0),
        "source_batch_count": source_batch_count,
        "source_active_batch_count": source_active_batch_count,
        "selected_active_batch_count": selected_active_batch_count,
        "selected_active_record_count": selected_active_record_count,
        "selected_active_record_count_from_schedule": selected_active_record_count_from_schedule,
        "active_ingestion_ref_count": active_ingestion_ref_count,
        "payload_record_loaded_count": payload_record_loaded_count,
        "payload_record_missing_count": payload_record_missing_count,
        "payload_signature_mismatch_count": payload_signature_mismatch_count,
        "payload_source_ref_mismatch_count": payload_source_ref_mismatch_count,
        "compact_item_count": compact_item_count,
        "compact_signature_count": compact_signature_count,
        "compact_language_count": compact_language_count,
        "compact_domain_count": compact_domain_count,
        "compact_topic_cluster_count": compact_topic_cluster_count,
        "compact_pressure_tag_count": compact_pressure_tag_count,
        "compact_payload_ref_only": compact_payload_ref_only,
        "full_text_copied_to_compact": full_text_copied_to_compact,
        "recall_index_ready": recall_index_ready,
        "token_index_key_count": token_index_key_count,
        "language_index_key_count": language_index_key_count,
        "domain_index_key_count": domain_index_key_count,
        "topic_cluster_index_key_count": topic_cluster_index_key_count,
        "pressure_tag_index_key_count": pressure_tag_index_key_count,
        "source_ref_index_key_count": source_ref_index_key_count,
        "signature_index_key_count": signature_index_key_count,
        "batch_index_key_count": batch_index_key_count,
        "mixed_bridge_index_key_count": mixed_bridge_index_key_count,
        "translation_bridge_index_key_count": translation_bridge_index_key_count,
        "translation_bridge_item_count": translation_bridge_item_count,
        "recall_probe_ready": recall_probe_ready,
        "recall_probe_query_count": recall_probe_query_count,
        "recall_probe_empty_count": recall_probe_empty_count,
        "recall_probe_hit_count": recall_probe_hit_count,
        "recall_probe_max_hit_count": recall_probe_max_hit_count,
        "recall_probe_mean_hit_count": recall_probe_mean_hit_count,
        "payload_backread_used": payload_backread_used,
        "payload_terms_loaded_count": payload_terms_loaded_count,
        "payload_key_phrases_loaded_count": payload_key_phrases_loaded_count,
        "payload_zh_terms_loaded_count": payload_zh_terms_loaded_count,
        "payload_en_terms_loaded_count": payload_en_terms_loaded_count,
        "payload_translation_bridge_terms_loaded_count": payload_translation_bridge_terms_loaded_count,
        "payload_tokens_loaded_count": payload_tokens_loaded_count,
        "semantic_growth_count": semantic_growth_count,
        "semantic_memory_write_count": semantic_memory_write_count,
        "feedback_write_count": feedback_write_count,
        "core_memory_write_count": core_memory_write_count,
        "controlled_scale_compact_recall_ready": controlled_scale_compact_recall_ready,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "controlled_scale_compact_recall_receipt": controlled_scale_compact_recall_receipt_status,
        "elapsed_seconds": round(elapsed, 4)
    }

    write_json(compact_recall_output_dir / "controlled_scale_compact_recall_manifest.json", compact_recall_manifest)
    write_json(compact_recall_output_dir / "controlled_scale_compact_recall_summary.json", compact_recall_manifest)

    # 14. Output Handoff
    handoff = {
        "handoff_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_ingestion_version": SOURCE_CONTROLLED_SCALE_INGESTION_VERSION,
        "source_audit_version": SOURCE_CONTROLLED_CORPUS_AUDIT_VERSION,
        "source_generator_version": SOURCE_CONTROLLED_CORPUS_GENERATOR_VERSION,
        "compact_items_ref": str(compact_items_path),
        "recall_index_ref": str(recall_index_path),
        "recall_probe_ref": str(recall_probe_path),
        "source_record_count": ingestion_manifest.get("source_record_count", 0),
        "selected_active_batch_count": selected_active_batch_count,
        "selected_active_record_count": selected_active_record_count,
        "selected_active_record_count_from_schedule": selected_active_record_count_from_schedule,
        "compact_item_count": compact_item_count,
        "recall_index_ready": recall_index_ready,
        "recall_probe_ready": recall_probe_ready,
        "compact_payload_ref_only": compact_payload_ref_only,
        "full_text_copied_to_compact": full_text_copied_to_compact,
        "payload_backread_used": payload_backread_used,
        "controlled_scale_compact_recall_ready": controlled_scale_compact_recall_ready,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "controlled_scale_compact_recall_receipt": controlled_scale_compact_recall_receipt_status
    }
    write_json(compact_recall_output_dir / "controlled_scale_compact_recall_handoff.json", handoff)

    # 15. Output Receipt
    receipt = {
        "receipt_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "controlled_scale_compact_recall_ready": controlled_scale_compact_recall_ready,
        "selected_active_batch_count": selected_active_batch_count,
        "selected_active_record_count": selected_active_record_count,
        "compact_item_count": compact_item_count,
        "recall_index_ready": recall_index_ready,
        "recall_probe_ready": recall_probe_ready,
        "compact_payload_ref_only": compact_payload_ref_only,
        "payload_backread_used": payload_backread_used,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "status": controlled_scale_compact_recall_receipt_status,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    write_json(compact_recall_output_dir / "controlled_scale_compact_recall_receipt.json", receipt)

    return compact_recall_manifest


def print_compact_recall_summary(manifest: Dict[str, Any]):
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_ingestion_version",
        "source_audit_version",
        "source_generator_version",
        "corpus_dir",
        "ingestion_dir",
        "source_ingestion_ready",
        "source_ingestion_receipt",
        "source_record_count",
        "source_batch_count",
        "source_active_batch_count",
        "selected_active_batch_count",
        "selected_active_record_count",
        "selected_active_record_count_from_schedule",
        "active_ingestion_ref_count",
        "payload_record_loaded_count",
        "payload_record_missing_count",
        "payload_signature_mismatch_count",
        "payload_source_ref_mismatch_count",
        "compact_item_count",
        "compact_signature_count",
        "compact_payload_ref_only",
        "full_text_copied_to_compact",
        "recall_index_ready",
        "token_index_key_count",
        "language_index_key_count",
        "domain_index_key_count",
        "topic_cluster_index_key_count",
        "pressure_tag_index_key_count",
        "source_ref_index_key_count",
        "signature_index_key_count",
        "batch_index_key_count",
        "mixed_bridge_index_key_count",
        "translation_bridge_index_key_count",
        "translation_bridge_item_count",
        "recall_probe_ready",
        "recall_probe_query_count",
        "recall_probe_empty_count",
        "recall_probe_hit_count",
        "recall_probe_max_hit_count",
        "recall_probe_mean_hit_count",
        "payload_backread_used",
        "payload_terms_loaded_count",
        "payload_key_phrases_loaded_count",
        "payload_zh_terms_loaded_count",
        "payload_en_terms_loaded_count",
        "payload_translation_bridge_terms_loaded_count",
        "payload_tokens_loaded_count",
        "semantic_growth_count",
        "semantic_memory_write_count",
        "feedback_write_count",
        "core_memory_write_count",
        "controlled_scale_compact_recall_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "controlled_scale_compact_recall_receipt",
    ]

    print("=" * 80)
    print("CONTROLLED SCALE COMPACT RECALL 12.3.2 SUMMARY")
    print("=" * 80)
    for field in field_order:
        print(f"{field}: {manifest.get(field, 'N/A')}")
    print("=" * 80)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compact and recall controlled scale corpus.")
    parser.add_argument("--corpus-dir", type=str, default="controlled_corpus_12_0", 
                       help="Path to the corpus directory.")
    parser.add_argument("--ingestion-dir", type=str, default="controlled_scale_ingestion_12_2", 
                       help="Path to the ingestion directory.")
    parser.add_argument("--compact-recall-output-dir", type=str, default="controlled_scale_compact_recall_12_3", 
                       help="Output directory for compact recall artifacts.")
    parser.add_argument("--max-active-batches", type=int, default=8, 
                       help="Maximum number of active batches to process.")
    return parser.parse_args()


def main():
    args = parse_args()
    corpus_dir = Path(args.corpus_dir)
    ingestion_dir = Path(args.ingestion_dir)
    compact_recall_output_dir = Path(args.compact_recall_output_dir)
    
    if not corpus_dir.exists():
        print(f"Error: Corpus directory {corpus_dir} does not exist.")
        return
    if not ingestion_dir.exists():
        print(f"Error: Ingestion directory {ingestion_dir} does not exist.")
        return

    manifest = compact_recall_pipeline(corpus_dir, ingestion_dir, compact_recall_output_dir, args.max_active_batches)
    print_compact_recall_summary(manifest)


if __name__ == "__main__":
    main()
