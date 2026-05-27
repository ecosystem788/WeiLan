#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONTROLLED-SCALE-DYNAMICS-SEMANTIC-12.4

受控规模语料动力学语义影子接线。
用于第 12 轮 CONTROLLED-SCALE-GATE / CORPUS-REENTRY 的动力学语义分析。

定位：
- 独立外部接入工具，不属于微澜本体主链。
- 读取 CONTROLLED-SCALE-COMPACT-RECALL-12.3.2 的压缩与召回结果。
- 构建 recall neighborhood、dynamics unit、semantic shadow candidate。
- 执行 guard/risk 观察，不写入真实语义记忆。
- 输出动力学语义清单并决定下一步路由。
"""

import argparse
import json
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

CURRENT_VERSION = "CONTROLLED-SCALE-DYNAMICS-SEMANTIC-12.4"
CURRENT_STAGE = "controlled_scale_dynamics_semantic_shadow"
CURRENT_STAGE_CN = "受控规模语料动力学语义影子接线"
SOURCE_COMPACT_RECALL_VERSION = "CONTROLLED-SCALE-COMPACT-RECALL-12.3.2"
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


def build_recall_neighborhoods(compact_items: List[Dict[str, Any]], 
                                recall_index: Dict[str, Any],
                                max_neighbors_per_item: int = 64) -> List[Dict[str, Any]]:
    """为每个 compact item 构建邻域"""
    neighborhoods = []
    
    # Build reverse indices for efficient lookup
    token_to_items = defaultdict(set)
    domain_to_items = defaultdict(set)
    topic_to_items = defaultdict(set)
    pressure_to_items = defaultdict(set)
    bridge_to_items = defaultdict(set)
    language_to_items = defaultdict(set)
    
    for item in compact_items:
        item_id = item["compact_item_id"]
        
        for token in item.get("preview_tokens", []):
            token_to_items[token].add(item_id)
        
        domain = item.get("domain", "")
        if domain:
            domain_to_items[domain].add(item_id)
        
        topic = item.get("topic_cluster", "")
        if topic:
            topic_to_items[topic].add(item_id)
        
        for tag in item.get("pressure_tags", []):
            pressure_to_items[tag].add(item_id)
        
        for bridge_term in item.get("translation_bridge_terms_flat", []):
            bridge_to_items[bridge_term].add(item_id)
        
        lang = item.get("language", "")
        if lang:
            language_to_items[lang].add(item_id)
    
    # Build neighborhoods for each item
    for item in compact_items:
        item_id = item["compact_item_id"]
        neighbor_set = set()
        
        # Find neighbors via preview_tokens
        for token in item.get("preview_tokens", []):
            neighbor_set.update(token_to_items.get(token, set()))
        
        # Find neighbors via domain
        domain = item.get("domain", "")
        if domain:
            neighbor_set.update(domain_to_items.get(domain, set()))
        
        # Find neighbors via topic_cluster
        topic = item.get("topic_cluster", "")
        if topic:
            neighbor_set.update(topic_to_items.get(topic, set()))
        
        # Find neighbors via pressure_tags
        for tag in item.get("pressure_tags", []):
            neighbor_set.update(pressure_to_items.get(tag, set()))
        
        # Find neighbors via translation_bridge_terms_flat
        for bridge_term in item.get("translation_bridge_terms_flat", []):
            neighbor_set.update(bridge_to_items.get(bridge_term, set()))
        
        # Find neighbors via language
        lang = item.get("language", "")
        if lang:
            neighbor_set.update(language_to_items.get(lang, set()))
        
        # Remove self
        neighbor_set.discard(item_id)
        
        # Limit neighbors
        neighbor_list = list(neighbor_set)[:max_neighbors_per_item]
        
        # Calculate statistics
        shared_token_count = 0
        shared_pressure_tag_count = 0
        shared_bridge_term_count = 0
        domain_match_count = 0
        topic_match_count = 0
        language_match_count = 0
        
        # Build compact item lookup
        item_lookup = {it["compact_item_id"]: it for it in compact_items}
        
        for neighbor_id in neighbor_list:
            neighbor_item = item_lookup.get(neighbor_id)
            if not neighbor_item:
                continue
            
            # Count shared tokens
            neighbor_tokens = set(neighbor_item.get("preview_tokens", []))
            item_tokens = set(item.get("preview_tokens", []))
            shared_token_count += len(neighbor_tokens & item_tokens)
            
            # Count shared pressure tags
            neighbor_tags = set(neighbor_item.get("pressure_tags", []))
            item_tags = set(item.get("pressure_tags", []))
            shared_pressure_tag_count += len(neighbor_tags & item_tags)
            
            # Count shared bridge terms
            neighbor_bridges = set(neighbor_item.get("translation_bridge_terms_flat", []))
            item_bridges = set(item.get("translation_bridge_terms_flat", []))
            shared_bridge_term_count += len(neighbor_bridges & item_bridges)
            
            # Count domain match
            if neighbor_item.get("domain") == item.get("domain") and item.get("domain"):
                domain_match_count += 1
            
            # Count topic match
            if neighbor_item.get("topic_cluster") == item.get("topic_cluster") and item.get("topic_cluster"):
                topic_match_count += 1
            
            # Count language match
            if neighbor_item.get("language") == item.get("language") and item.get("language"):
                language_match_count += 1
        
        # Build neighbor refs (only references, no full text)
        neighbor_refs = []
        for neighbor_id in neighbor_list:
            neighbor_item = item_lookup.get(neighbor_id)
            if neighbor_item:
                neighbor_refs.append({
                    "compact_item_id": neighbor_item["compact_item_id"],
                    "record_id": neighbor_item["record_id"],
                    "source_text_ref": neighbor_item["source_text_ref"],
                    "signature": neighbor_item["signature"],
                    "batch_id": neighbor_item["batch_id"],
                    "batch_index": neighbor_item["batch_index"]
                })
        
        neighborhood = {
            "compact_item_id": item_id,
            "record_id": item["record_id"],
            "neighbor_refs": neighbor_refs,
            "neighbor_count": len(neighbor_list),
            "shared_token_count": shared_token_count,
            "shared_pressure_tag_count": shared_pressure_tag_count,
            "shared_bridge_term_count": shared_bridge_term_count,
            "domain_match_count": domain_match_count,
            "topic_match_count": topic_match_count,
            "language_match_count": language_match_count
        }
        
        neighborhoods.append(neighborhood)
    
    return neighborhoods


def calculate_weights(item: Dict[str, Any], neighborhood: Dict[str, Any]) -> Dict[str, float]:
    """计算动力学权重"""
    neighbor_count = neighborhood.get("neighbor_count", 0)
    domain_match = neighborhood.get("domain_match_count", 0)
    topic_match = neighborhood.get("topic_match_count", 0)
    pressure_match = neighborhood.get("shared_pressure_tag_count", 0)
    
    # Support weight: higher when more neighbors and overlaps
    support_weight = min(1.0, (neighbor_count * 0.3 + domain_match * 0.2 + 
                               topic_match * 0.2 + pressure_match * 0.1) / 10.0)
    
    # Novelty weight: higher when few neighbors but unique tokens
    preview_tokens = item.get("preview_tokens", [])
    novelty_base = max(0, 1.0 - neighbor_count / 64.0)
    novelty_weight = novelty_base * 0.7 + (len(preview_tokens) / 64.0) * 0.3
    
    # Bridge weight: higher when more translation bridge terms
    bridge_terms = item.get("translation_bridge_terms_flat", [])
    bridge_weight = min(1.0, len(bridge_terms) / 10.0)
    
    # Pressure weight: higher when more pressure tags
    pressure_tags = item.get("pressure_tags", [])
    pressure_weight = min(1.0, len(pressure_tags) / 5.0)
    
    # Competition weight: inverse of support (more support = less competition)
    competition_weight = max(0, 1.0 - support_weight)
    
    # Collapse risk: high when support too concentrated or pressure too high
    collapse_risk = 0.0
    if support_weight > 0.8 and neighbor_count < 5:
        collapse_risk += 0.4
    if pressure_weight > 0.7:
        collapse_risk += 0.3
    if novelty_weight < 0.2 and support_weight > 0.6:
        collapse_risk += 0.3
    
    collapse_risk = min(1.0, collapse_risk)
    
    return {
        "competition_weight": round(competition_weight, 4),
        "support_weight": round(support_weight, 4),
        "novelty_weight": round(novelty_weight, 4),
        "bridge_weight": round(bridge_weight, 4),
        "pressure_weight": round(pressure_weight, 4),
        "collapse_risk_shadow": round(collapse_risk, 4)
    }


def build_dynamics_units(compact_items: List[Dict[str, Any]], 
                         neighborhoods: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """构建动力学单元"""
    units = []
    neighborhood_map = {n["compact_item_id"]: n for n in neighborhoods}
    item_map = {it["compact_item_id"]: it for it in compact_items}
    
    for item in compact_items:
        item_id = item["compact_item_id"]
        neighborhood = neighborhood_map.get(item_id, {})
        
        weights = calculate_weights(item, neighborhood)
        
        unit = {
            "dynamics_unit_id": f"dyn_{item_id}",
            "compact_item_id": item_id,
            "record_id": item["record_id"],
            "batch_id": item["batch_id"],
            "batch_index": item["batch_index"],
            "language": item["language"],
            "domain": item["domain"],
            "topic_cluster": item["topic_cluster"],
            "pressure_tags": item["pressure_tags"],
            "preview_tokens": item["preview_tokens"],
            "translation_bridge_terms_flat": item["translation_bridge_terms_flat"],
            "neighbor_count": neighborhood.get("neighbor_count", 0),
            **weights,
            "semantic_candidate_shadow_id": None  # Will be assigned later
        }
        
        units.append(unit)
    
    return units


def build_semantic_shadow_candidates(dynamics_units: List[Dict[str, Any]],
                                      compact_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """构建语义影子候选"""
    candidates = []
    candidate_counter = 0
    
    item_map = {it["compact_item_id"]: it for it in compact_items}
    unit_map = {u["compact_item_id"]: u for u in dynamics_units}
    
    # 1. Aggregate by domain + topic_cluster
    domain_topic_groups = defaultdict(list)
    for unit in dynamics_units:
        key = f"{unit['domain']}_{unit['topic_cluster']}"
        domain_topic_groups[key].append(unit)
    
    for key, units in domain_topic_groups.items():
        if len(units) >= 2:
            candidate_counter += 1
            source_refs = [u["compact_item_id"] for u in units[:20]]  # Limit refs
            
            domains = Counter(u["domain"] for u in units)
            topics = Counter(u["topic_cluster"] for u in units)
            pressures = Counter()
            for u in units:
                for tag in u.get("pressure_tags", []):
                    pressures[tag] += 1
            
            supports = [u["support_weight"] for u in units]
            pressures_w = [u["pressure_weight"] for u in units]
            
            candidates.append({
                "semantic_shadow_id": f"shadow_dt_{candidate_counter:06d}",
                "candidate_type": "domain_topic_cluster",
                "source_compact_item_refs": source_refs,
                "support_count": len(units),
                "dominant_domain": domains.most_common(1)[0][0] if domains else "",
                "dominant_topic_cluster": topics.most_common(1)[0][0] if topics else "",
                "dominant_pressure_tags": [t for t, _ in pressures.most_common(5)],
                "bridge_terms": [],
                "mean_support_weight": round(sum(supports) / len(supports), 4) if supports else 0,
                "mean_pressure_weight": round(sum(pressures_w) / len(pressures_w), 4) if pressures_w else 0,
                "semantic_overmerge_risk": 0.0,
                "semantic_overfine_risk": 0.0,
                "holder_monopoly_risk": 0.0
            })
    
    # 2. Aggregate by topic_cluster + pressure_tag
    topic_pressure_groups = defaultdict(list)
    for unit in dynamics_units:
        for tag in unit.get("pressure_tags", []):
            key = f"{unit['topic_cluster']}_{tag}"
            topic_pressure_groups[key].append(unit)
    
    for key, units in topic_pressure_groups.items():
        if len(units) >= 2:
            candidate_counter += 1
            source_refs = [u["compact_item_id"] for u in units[:20]]
            
            topics = Counter(u["topic_cluster"] for u in units)
            pressures = Counter()
            for u in units:
                for tag in u.get("pressure_tags", []):
                    pressures[tag] += 1
            
            supports = [u["support_weight"] for u in units]
            
            candidates.append({
                "semantic_shadow_id": f"shadow_tp_{candidate_counter:06d}",
                "candidate_type": "topic_cluster_pressure_tag",
                "source_compact_item_refs": source_refs,
                "support_count": len(units),
                "dominant_domain": "",
                "dominant_topic_cluster": topics.most_common(1)[0][0] if topics else "",
                "dominant_pressure_tags": [t for t, _ in pressures.most_common(5)],
                "bridge_terms": [],
                "mean_support_weight": round(sum(supports) / len(supports), 4) if supports else 0,
                "mean_pressure_weight": 0.0,
                "semantic_overmerge_risk": 0.0,
                "semantic_overfine_risk": 0.0,
                "holder_monopoly_risk": 0.0
            })
    
    # 3. Aggregate by translation_bridge_term
    bridge_groups = defaultdict(list)
    for unit in dynamics_units:
        for bridge in unit.get("translation_bridge_terms_flat", []):
            bridge_groups[bridge].append(unit)
    
    for bridge, units in bridge_groups.items():
        if len(units) >= 2:
            candidate_counter += 1
            source_refs = [u["compact_item_id"] for u in units[:20]]
            
            domains = Counter(u["domain"] for u in units)
            topics = Counter(u["topic_cluster"] for u in units)
            supports = [u["support_weight"] for u in units]
            
            candidates.append({
                "semantic_shadow_id": f"shadow_br_{candidate_counter:06d}",
                "candidate_type": "translation_bridge_term",
                "source_compact_item_refs": source_refs,
                "support_count": len(units),
                "dominant_domain": domains.most_common(1)[0][0] if domains else "",
                "dominant_topic_cluster": topics.most_common(1)[0][0] if topics else "",
                "dominant_pressure_tags": [],
                "bridge_terms": [bridge],
                "mean_support_weight": round(sum(supports) / len(supports), 4) if supports else 0,
                "mean_pressure_weight": 0.0,
                "semantic_overmerge_risk": 0.0,
                "semantic_overfine_risk": 0.0,
                "holder_monopoly_risk": 0.0
            })
    
    # 4. High support neighborhood
    high_support_units = [u for u in dynamics_units if u["support_weight"] > 0.7]
    if high_support_units:
        candidate_counter += 1
        source_refs = [u["compact_item_id"] for u in high_support_units[:20]]
        
        domains = Counter(u["domain"] for u in high_support_units)
        topics = Counter(u["topic_cluster"] for u in high_support_units)
        supports = [u["support_weight"] for u in high_support_units]
        
        candidates.append({
            "semantic_shadow_id": f"shadow_hs_{candidate_counter:06d}",
            "candidate_type": "high_support_neighborhood",
            "source_compact_item_refs": source_refs,
            "support_count": len(high_support_units),
            "dominant_domain": domains.most_common(1)[0][0] if domains else "",
            "dominant_topic_cluster": topics.most_common(1)[0][0] if topics else "",
            "dominant_pressure_tags": [],
            "bridge_terms": [],
            "mean_support_weight": round(sum(supports) / len(supports), 4) if supports else 0,
            "mean_pressure_weight": 0.0,
            "semantic_overmerge_risk": 0.0,
            "semantic_overfine_risk": 0.0,
            "holder_monopoly_risk": 0.0
        })
    
    # 5. High novelty items
    high_novelty_units = [u for u in dynamics_units if u["novelty_weight"] > 0.7]
    if high_novelty_units:
        candidate_counter += 1
        source_refs = [u["compact_item_id"] for u in high_novelty_units[:20]]
        
        candidates.append({
            "semantic_shadow_id": f"shadow_hn_{candidate_counter:06d}",
            "candidate_type": "high_novelty_item",
            "source_compact_item_refs": source_refs,
            "support_count": len(high_novelty_units),
            "dominant_domain": "",
            "dominant_topic_cluster": "",
            "dominant_pressure_tags": [],
            "bridge_terms": [],
            "mean_support_weight": 0.0,
            "mean_pressure_weight": 0.0,
            "semantic_overmerge_risk": 0.0,
            "semantic_overfine_risk": 0.0,
            "holder_monopoly_risk": 0.0
        })
    
    # 6. High pressure items
    high_pressure_units = [u for u in dynamics_units if u["pressure_weight"] > 0.6]
    if high_pressure_units:
        candidate_counter += 1
        source_refs = [u["compact_item_id"] for u in high_pressure_units[:20]]
        
        pressures = Counter()
        for u in high_pressure_units:
            for tag in u.get("pressure_tags", []):
                pressures[tag] += 1
        
        candidates.append({
            "semantic_shadow_id": f"shadow_hp_{candidate_counter:06d}",
            "candidate_type": "high_pressure_item",
            "source_compact_item_refs": source_refs,
            "support_count": len(high_pressure_units),
            "dominant_domain": "",
            "dominant_topic_cluster": "",
            "dominant_pressure_tags": [t for t, _ in pressures.most_common(5)],
            "bridge_terms": [],
            "mean_support_weight": 0.0,
            "mean_pressure_weight": 0.0,
            "semantic_overmerge_risk": 0.0,
            "semantic_overfine_risk": 0.0,
            "holder_monopoly_risk": 0.0
        })
    
    return candidates


def build_dynamics_guard(dynamics_units: List[Dict[str, Any]],
                          neighborhoods: List[Dict[str, Any]],
                          shadow_candidates: List[Dict[str, Any]],
                          compact_item_count: int) -> Dict[str, Any]:
    """构建动力学守卫与风险观察"""
    # Calculate neighborhood statistics
    neighborhood_counts = [n["neighbor_count"] for n in neighborhoods]
    empty_neighborhoods = sum(1 for c in neighborhood_counts if c == 0)
    neighborhood_empty_ratio = empty_neighborhoods / len(neighborhoods) if neighborhoods else 0
    mean_neighbor_count = sum(neighborhood_counts) / len(neighborhood_counts) if neighborhood_counts else 0
    max_neighbor_count = max(neighborhood_counts) if neighborhood_counts else 0
    
    # Risk watches
    semantic_overmerge_watch_count = 0
    semantic_overfine_watch_count = 0
    holder_monopoly_watch_count = 0
    bridge_hijack_watch_count = 0
    pressure_overfire_watch_count = 0
    
    # Check overmerge: single candidate covers too many items
    for candidate in shadow_candidates:
        coverage = candidate["support_count"] / compact_item_count if compact_item_count > 0 else 0
        if coverage > 0.3:
            semantic_overmerge_watch_count += 1
    
    # Check overfine: too many candidates with low support
    low_support_candidates = sum(1 for c in shadow_candidates if c["support_count"] < 3)
    if len(shadow_candidates) > compact_item_count * 0.8 and low_support_candidates > len(shadow_candidates) * 0.7:
        semantic_overfine_watch_count = 1
    
    # Check holder monopoly: single domain/topic/pressure dominates
    domain_counts = Counter(u["domain"] for u in dynamics_units if u["domain"])
    topic_counts = Counter(u["topic_cluster"] for u in dynamics_units if u["topic_cluster"])
    
    if domain_counts:
        max_domain_ratio = domain_counts.most_common(1)[0][1] / len(dynamics_units)
        if max_domain_ratio > 0.5:
            holder_monopoly_watch_count += 1
    
    if topic_counts:
        max_topic_ratio = topic_counts.most_common(1)[0][1] / len(dynamics_units)
        if max_topic_ratio > 0.5:
            holder_monopoly_watch_count += 1
    
    # Check bridge hijack: translation bridge pulls too many cross-domain items
    for candidate in shadow_candidates:
        if candidate["candidate_type"] == "translation_bridge_term" and candidate["support_count"] > 50:
            domains_in_candidate = set()
            for ref in candidate["source_compact_item_refs"]:
                # Would need to lookup, simplified here
                pass
            bridge_hijack_watch_count += 1
    
    # Check pressure overfire: collapse_risk普遍偏高
    high_collapse_units = sum(1 for u in dynamics_units if u["collapse_risk_shadow"] > 0.6)
    if high_collapse_units > len(dynamics_units) * 0.3:
        pressure_overfire_watch_count = 1
    
    # Semantic shadow coverage
    covered_items = set()
    for candidate in shadow_candidates:
        for ref in candidate["source_compact_item_refs"]:
            covered_items.add(ref)
    semantic_shadow_coverage_ratio = len(covered_items) / compact_item_count if compact_item_count > 0 else 0
    
    guard = {
        "semantic_overmerge_watch_count": semantic_overmerge_watch_count,
        "semantic_overfine_watch_count": semantic_overfine_watch_count,
        "holder_monopoly_watch_count": holder_monopoly_watch_count,
        "bridge_hijack_watch_count": bridge_hijack_watch_count,
        "pressure_overfire_watch_count": pressure_overfire_watch_count,
        "neighborhood_empty_watch_count": empty_neighborhoods,
        "neighborhood_empty_ratio": round(neighborhood_empty_ratio, 4),
        "mean_neighbor_count": round(mean_neighbor_count, 2),
        "max_neighbor_count": max_neighbor_count,
        "semantic_shadow_coverage_ratio": round(semantic_shadow_coverage_ratio, 4)
    }
    
    return guard


def dynamics_semantic_pipeline(compact_recall_dir: Path, 
                                dynamics_semantic_output_dir: Path):
    start_time = time.time()
    dynamics_semantic_output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load Compact Recall Reports (12.3.2)
    manifest_path = compact_recall_dir / "controlled_scale_compact_recall_manifest.json"
    handoff_path = compact_recall_dir / "controlled_scale_compact_recall_handoff.json"
    receipt_path = compact_recall_dir / "controlled_scale_compact_recall_receipt.json"
    
    manifest = load_json_report(manifest_path)
    handoff = load_json_report(handoff_path)
    receipt = load_json_report(receipt_path)
    
    if not manifest or not handoff or not receipt:
        raise FileNotFoundError("Compact recall reports not found.")
    
    source_compact_recall_ready = manifest.get("controlled_scale_compact_recall_ready", False)
    source_compact_recall_receipt = manifest.get("controlled_scale_compact_recall_receipt", "")
    source_compact_item_count = manifest.get("compact_item_count", 0)
    selected_active_record_count = manifest.get("selected_active_record_count", 0)
    recall_index_ready = manifest.get("recall_index_ready", False)
    recall_probe_ready = manifest.get("recall_probe_ready", False)
    compact_payload_ref_only = manifest.get("compact_payload_ref_only", False)
    full_text_copied_to_compact = manifest.get("full_text_copied_to_compact", False)

    # 2. Validate Preconditions
    preconditions_met = (
        source_compact_recall_ready and
        source_compact_recall_receipt == "controlled_scale_compact_recall_ready" and
        source_compact_item_count == 1920 and
        selected_active_record_count == 1920 and
        recall_index_ready and
        recall_probe_ready and
        compact_payload_ref_only and
        not full_text_copied_to_compact
    )
    
    if not preconditions_met:
        # Output blocked receipt
        elapsed = time.time() - start_time
        receipt_blocked = {
            "receipt_ready": True,
            "current_version": CURRENT_VERSION,
            "current_stage": CURRENT_STAGE,
            "current_stage_cn": CURRENT_STAGE_CN,
            "controlled_scale_dynamics_semantic_ready": False,
            "status": "controlled_scale_dynamics_semantic_blocked",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        write_json(dynamics_semantic_output_dir / "controlled_scale_dynamics_semantic_receipt.json", receipt_blocked)
        print("Preconditions not met. Blocked.")
        return None

    # 3. Load Compact Items and Recall Index
    compact_items_path = compact_recall_dir / "controlled_scale_compact_items.jsonl"
    recall_index_path = compact_recall_dir / "controlled_scale_recall_index.json"
    
    compact_items = load_jsonl(compact_items_path)
    recall_index = load_json_report(recall_index_path)
    
    if not compact_items or not recall_index:
        raise FileNotFoundError("Compact items or recall index not found.")

    # 4. Fixed Observation Fields
    corpus_backread_used = False
    full_text_loaded_count = 0
    payload_backread_used = False

    # 5. Build Recall Neighborhoods
    neighborhoods = build_recall_neighborhoods(compact_items, recall_index, max_neighbors_per_item=64)
    neighborhoods_path = dynamics_semantic_output_dir / "controlled_scale_recall_neighborhoods.jsonl"
    write_jsonl(neighborhoods_path, neighborhoods)
    
    recall_neighborhood_count = len(neighborhoods)
    neighborhood_empty_count = sum(1 for n in neighborhoods if n["neighbor_count"] == 0)
    neighborhood_empty_ratio = neighborhood_empty_count / recall_neighborhood_count if recall_neighborhood_count > 0 else 0

    # 6. Build Dynamics Units
    dynamics_units = build_dynamics_units(compact_items, neighborhoods)
    dynamics_units_path = dynamics_semantic_output_dir / "controlled_scale_dynamics_units.jsonl"
    write_jsonl(dynamics_units_path, dynamics_units)
    
    dynamics_unit_count = len(dynamics_units)

    # 7. Build Semantic Shadow Candidates
    shadow_candidates = build_semantic_shadow_candidates(dynamics_units, compact_items)
    shadow_candidates_path = dynamics_semantic_output_dir / "controlled_scale_semantic_shadow_candidates.jsonl"
    write_jsonl(shadow_candidates_path, shadow_candidates)
    
    semantic_shadow_candidate_count = len(shadow_candidates)
    semantic_shadow_source_item_count = len(set(
        ref for c in shadow_candidates for ref in c["source_compact_item_refs"]
    ))
    semantic_shadow_coverage_ratio = semantic_shadow_source_item_count / source_compact_item_count if source_compact_item_count > 0 else 0

    # 8. Build Guard/Risk Observation
    guard = build_dynamics_guard(dynamics_units, neighborhoods, shadow_candidates, source_compact_item_count)
    guard_path = dynamics_semantic_output_dir / "controlled_scale_dynamics_semantic_guard.json"
    write_json(guard_path, guard)

    # 9. Fixed Write Counts
    semantic_growth_count = 0
    semantic_memory_write_count = 0
    feedback_write_count = 0
    core_memory_write_count = 0

    # 10. Ready Condition Check
    controlled_scale_dynamics_semantic_ready = (
        source_compact_recall_ready and
        source_compact_item_count == 1920 and
        dynamics_unit_count == source_compact_item_count and
        recall_neighborhood_count == source_compact_item_count and
        neighborhood_empty_ratio < 0.05 and
        semantic_shadow_candidate_count > 0 and
        semantic_shadow_coverage_ratio > 0 and
        corpus_backread_used == False and
        full_text_loaded_count == 0 and
        semantic_growth_count == 0 and
        semantic_memory_write_count == 0 and
        feedback_write_count == 0 and
        core_memory_write_count == 0
    )
    
    # Check for abnormal risks
    if (guard["semantic_overmerge_watch_count"] > 5 or
        guard["holder_monopoly_watch_count"] > 2 or
        guard["pressure_overfire_watch_count"] > 0):
        controlled_scale_dynamics_semantic_ready = False

    # 11. Route Decision
    if controlled_scale_dynamics_semantic_ready:
        next_primary_route = "controlled_scale_stress_12.5"
        next_primary_file_expected = "CONTROLLED-SCALE-STRESS-12.5.py"
        controlled_scale_dynamics_semantic_receipt_status = "controlled_scale_dynamics_semantic_ready"
    else:
        next_primary_route = "controlled_scale_dynamics_semantic_repair"
        next_primary_file_expected = "CONTROLLED-SCALE-DYNAMICS-SEMANTIC-12.4.py"
        controlled_scale_dynamics_semantic_receipt_status = "controlled_scale_dynamics_semantic_blocked"

    elapsed = time.time() - start_time

    # 12. Output Manifest
    dynamics_manifest = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_compact_recall_version": SOURCE_COMPACT_RECALL_VERSION,
        "source_ingestion_version": SOURCE_CONTROLLED_SCALE_INGESTION_VERSION,
        "source_audit_version": SOURCE_CONTROLLED_CORPUS_AUDIT_VERSION,
        "source_generator_version": SOURCE_CONTROLLED_CORPUS_GENERATOR_VERSION,
        "compact_recall_dir": str(compact_recall_dir),
        "dynamics_semantic_output_dir": str(dynamics_semantic_output_dir),
        "source_compact_recall_ready": source_compact_recall_ready,
        "source_compact_recall_receipt": source_compact_recall_receipt,
        "source_compact_item_count": source_compact_item_count,
        "selected_active_record_count": selected_active_record_count,
        "recall_index_ready": recall_index_ready,
        "recall_probe_ready": recall_probe_ready,
        "compact_payload_ref_only": compact_payload_ref_only,
        "full_text_copied_to_compact": full_text_copied_to_compact,
        "corpus_backread_used": corpus_backread_used,
        "full_text_loaded_count": full_text_loaded_count,
        "payload_backread_used": payload_backread_used,
        "dynamics_unit_count": dynamics_unit_count,
        "recall_neighborhood_count": recall_neighborhood_count,
        "neighborhood_empty_count": neighborhood_empty_count,
        "neighborhood_empty_ratio": neighborhood_empty_ratio,
        "mean_neighbor_count": guard["mean_neighbor_count"],
        "max_neighbor_count": guard["max_neighbor_count"],
        "semantic_shadow_candidate_count": semantic_shadow_candidate_count,
        "semantic_shadow_source_item_count": semantic_shadow_source_item_count,
        "semantic_shadow_coverage_ratio": semantic_shadow_coverage_ratio,
        "semantic_overmerge_watch_count": guard["semantic_overmerge_watch_count"],
        "semantic_overfine_watch_count": guard["semantic_overfine_watch_count"],
        "holder_monopoly_watch_count": guard["holder_monopoly_watch_count"],
        "bridge_hijack_watch_count": guard["bridge_hijack_watch_count"],
        "pressure_overfire_watch_count": guard["pressure_overfire_watch_count"],
        "semantic_growth_count": semantic_growth_count,
        "semantic_memory_write_count": semantic_memory_write_count,
        "feedback_write_count": feedback_write_count,
        "core_memory_write_count": core_memory_write_count,
        "controlled_scale_dynamics_semantic_ready": controlled_scale_dynamics_semantic_ready,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "controlled_scale_dynamics_semantic_receipt": controlled_scale_dynamics_semantic_receipt_status,
        "elapsed_seconds": round(elapsed, 4)
    }

    write_json(dynamics_semantic_output_dir / "controlled_scale_dynamics_semantic_manifest.json", dynamics_manifest)
    write_json(dynamics_semantic_output_dir / "controlled_scale_dynamics_semantic_summary.json", dynamics_manifest)

    # 13. Output Handoff
    handoff_out = {
        "handoff_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_compact_recall_version": SOURCE_COMPACT_RECALL_VERSION,
        "dynamics_units_ref": str(dynamics_units_path),
        "semantic_shadow_candidates_ref": str(shadow_candidates_path),
        "guard_ref": str(guard_path),
        "source_compact_item_count": source_compact_item_count,
        "dynamics_unit_count": dynamics_unit_count,
        "recall_neighborhood_count": recall_neighborhood_count,
        "semantic_shadow_candidate_count": semantic_shadow_candidate_count,
        "corpus_backread_used": corpus_backread_used,
        "full_text_loaded_count": full_text_loaded_count,
        "semantic_growth_count": semantic_growth_count,
        "semantic_memory_write_count": semantic_memory_write_count,
        "feedback_write_count": feedback_write_count,
        "core_memory_write_count": core_memory_write_count,
        "controlled_scale_dynamics_semantic_ready": controlled_scale_dynamics_semantic_ready,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "controlled_scale_dynamics_semantic_receipt": controlled_scale_dynamics_semantic_receipt_status
    }
    write_json(dynamics_semantic_output_dir / "controlled_scale_dynamics_semantic_handoff.json", handoff_out)

    # 14. Output Receipt
    receipt_out = {
        "receipt_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "controlled_scale_dynamics_semantic_ready": controlled_scale_dynamics_semantic_ready,
        "source_compact_item_count": source_compact_item_count,
        "dynamics_unit_count": dynamics_unit_count,
        "recall_neighborhood_count": recall_neighborhood_count,
        "semantic_shadow_candidate_count": semantic_shadow_candidate_count,
        "corpus_backread_used": corpus_backread_used,
        "full_text_loaded_count": full_text_loaded_count,
        "semantic_growth_count": semantic_growth_count,
        "semantic_memory_write_count": semantic_memory_write_count,
        "feedback_write_count": feedback_write_count,
        "core_memory_write_count": core_memory_write_count,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "status": controlled_scale_dynamics_semantic_receipt_status,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    write_json(dynamics_semantic_output_dir / "controlled_scale_dynamics_semantic_receipt.json", receipt_out)

    return dynamics_manifest


def print_dynamics_semantic_summary(manifest: Dict[str, Any]):
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_compact_recall_version",
        "source_compact_recall_ready",
        "source_compact_item_count",
        "recall_index_ready",
        "recall_probe_ready",
        "dynamics_unit_count",
        "recall_neighborhood_count",
        "neighborhood_empty_count",
        "neighborhood_empty_ratio",
        "mean_neighbor_count",
        "max_neighbor_count",
        "semantic_shadow_candidate_count",
        "semantic_shadow_source_item_count",
        "semantic_shadow_coverage_ratio",
        "semantic_overmerge_watch_count",
        "semantic_overfine_watch_count",
        "holder_monopoly_watch_count",
        "bridge_hijack_watch_count",
        "pressure_overfire_watch_count",
        "corpus_backread_used",
        "full_text_loaded_count",
        "semantic_growth_count",
        "semantic_memory_write_count",
        "feedback_write_count",
        "core_memory_write_count",
        "controlled_scale_dynamics_semantic_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "controlled_scale_dynamics_semantic_receipt",
    ]

    print("=" * 80)
    print("CONTROLLED SCALE DYNAMICS SEMANTIC 12.4 SUMMARY")
    print("=" * 80)
    for field in field_order:
        print(f"{field}: {manifest.get(field, 'N/A')}")
    print("=" * 80)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Dynamics semantic shadow for controlled scale corpus.")
    parser.add_argument("--compact-recall-dir", type=str, default="controlled_scale_compact_recall_12_3", 
                       help="Path to the compact recall directory.")
    parser.add_argument("--dynamics-semantic-output-dir", type=str, default="controlled_scale_dynamics_semantic_12_4", 
                       help="Output directory for dynamics semantic artifacts.")
    return parser.parse_args()


def main():
    args = parse_args()
    compact_recall_dir = Path(args.compact_recall_dir)
    dynamics_semantic_output_dir = Path(args.dynamics_semantic_output_dir)
    
    if not compact_recall_dir.exists():
        print(f"Error: Compact recall directory {compact_recall_dir} does not exist.")
        return

    manifest = dynamics_semantic_pipeline(compact_recall_dir, dynamics_semantic_output_dir)
    if manifest:
        print_dynamics_semantic_summary(manifest)


if __name__ == "__main__":
    main()
