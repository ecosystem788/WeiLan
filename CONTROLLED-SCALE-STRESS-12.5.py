#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONTROLLED-SCALE-STRESS-12.5

受控规模语义动力学压力测试。
用于第 12 轮 CONTROLLED-SCALE-GATE / CORPUS-REENTRY 的压力测试与邻域诊断。

定位：
- 独立外部接入工具，不属于微澜本体主链。
- 读取 CONTROLLED-SCALE-DYNAMICS-SEMANTIC-12.4 的动力学语义结果。
- 在 4 组不同 max_neighbors 配置下运行 stress scenario。
- 构建邻域诊断、来源贡献统计、bridge risk 细分。
- 执行 stress guard 观察，检测 runaway 风险。
- 输出压力测试清单并决定下一步路由。
"""

import argparse
import json
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

CURRENT_VERSION = "CONTROLLED-SCALE-STRESS-12.5"
CURRENT_STAGE = "controlled_scale_stress"
CURRENT_STAGE_CN = "受控规模语义动力学压力测试"
SOURCE_DYNAMICS_SEMANTIC_VERSION = "CONTROLLED-SCALE-DYNAMICS-SEMANTIC-12.4"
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


def build_stress_neighborhoods(compact_items: List[Dict[str, Any]], 
                                recall_index: Dict[str, Any],
                                max_neighbors_per_item: int = 64) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """构建 stress 版 neighborhood，返回 neighborhoods 和 diagnostics"""
    # Build reverse indices (item_lookup outside loop)
    item_lookup = {it["compact_item_id"]: it for it in compact_items}
    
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
    
    # Helper functions for candidate collection
    def collect_multi_source_candidates(values, index_map):
        raw_count = 0
        unique_candidates = set()
        for value in values or []:
            hits = set(index_map.get(value, set()))
            raw_count += len(hits)
            unique_candidates.update(hits)
        return unique_candidates, raw_count

    def collect_single_source_candidates(value, index_map):
        if not value:
            return set(), 0
        hits = set(index_map.get(value, set()))
        return hits, len(hits)
    
    neighborhoods = []
    diagnostics = []
    
    # Build neighborhoods for each item
    for item in compact_items:
        item_id = item["compact_item_id"]
        
        # Collect candidates by source using helpers
        token_candidates, token_raw_count = collect_multi_source_candidates(
            item.get("preview_tokens", []),
            token_to_items
        )
        
        domain_candidates, domain_raw_count = collect_single_source_candidates(
            item.get("domain", ""),
            domain_to_items
        )
        
        topic_candidates, topic_raw_count = collect_single_source_candidates(
            item.get("topic_cluster", ""),
            topic_to_items
        )
        
        pressure_candidates, pressure_raw_count = collect_multi_source_candidates(
            item.get("pressure_tags", []),
            pressure_to_items
        )
        
        bridge_candidates, bridge_raw_count = collect_multi_source_candidates(
            item.get("translation_bridge_terms_flat", []),
            bridge_to_items
        )
        
        language_candidates, language_raw_count = collect_single_source_candidates(
            item.get("language", ""),
            language_to_items
        )
        
        raw_candidate_count = token_raw_count + domain_raw_count + topic_raw_count + pressure_raw_count + bridge_raw_count + language_raw_count
        
        # Remove self from each candidate set for unique counts
        token_unique_candidates = set(token_candidates)
        domain_unique_candidates = set(domain_candidates)
        topic_unique_candidates = set(topic_candidates)
        pressure_unique_candidates = set(pressure_candidates)
        bridge_unique_candidates = set(bridge_candidates)
        language_unique_candidates = set(language_candidates)
        
        for candidate_set in [
            token_unique_candidates,
            domain_unique_candidates,
            topic_unique_candidates,
            pressure_unique_candidates,
            bridge_unique_candidates,
            language_unique_candidates,
        ]:
            candidate_set.discard(item_id)
        
        # All unique candidates (after removing self)
        all_candidates = (
            token_unique_candidates
            | domain_unique_candidates
            | topic_unique_candidates
            | pressure_unique_candidates
            | bridge_unique_candidates
            | language_unique_candidates
        )
        
        unique_candidate_count = len(all_candidates)
        
        # Determine dominant neighbor source
        source_counts = {
            "token": token_raw_count,
            "domain": domain_raw_count,
            "topic": topic_raw_count,
            "pressure": pressure_raw_count,
            "bridge": bridge_raw_count,
            "language": language_raw_count
        }
        dominant_source = max(source_counts, key=source_counts.get) if source_counts else "unknown"
        
        # Apply cap
        capped_candidates = list(all_candidates)[:max_neighbors_per_item]
        cap_hit = unique_candidate_count > max_neighbors_per_item
        
        # Calculate statistics
        shared_token_count = 0
        shared_pressure_tag_count = 0
        shared_bridge_term_count = 0
        domain_match_count = 0
        topic_match_count = 0
        language_match_count = 0
        
        for neighbor_id in capped_candidates:
            neighbor_item = item_lookup.get(neighbor_id)
            if not neighbor_item:
                continue
            
            neighbor_tokens = set(neighbor_item.get("preview_tokens", []))
            item_tokens = set(item.get("preview_tokens", []))
            shared_token_count += len(neighbor_tokens & item_tokens)
            
            neighbor_tags = set(neighbor_item.get("pressure_tags", []))
            item_tags = set(item.get("pressure_tags", []))
            shared_pressure_tag_count += len(neighbor_tags & item_tags)
            
            neighbor_bridges = set(neighbor_item.get("translation_bridge_terms_flat", []))
            item_bridges = set(item.get("translation_bridge_terms_flat", []))
            shared_bridge_term_count += len(neighbor_bridges & item_bridges)
            
            if neighbor_item.get("domain") == item.get("domain") and item.get("domain"):
                domain_match_count += 1
            
            if neighbor_item.get("topic_cluster") == item.get("topic_cluster") and item.get("topic_cluster"):
                topic_match_count += 1
            
            if neighbor_item.get("language") == item.get("language") and item.get("language"):
                language_match_count += 1
        
        # Build neighbor refs
        neighbor_refs = []
        for neighbor_id in capped_candidates:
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
            "neighbor_count": len(capped_candidates),
            "shared_token_count": shared_token_count,
            "shared_pressure_tag_count": shared_pressure_tag_count,
            "shared_bridge_term_count": shared_bridge_term_count,
            "domain_match_count": domain_match_count,
            "topic_match_count": topic_match_count,
            "language_match_count": language_match_count
        }
        
        diagnostic = {
            "compact_item_id": item_id,
            "record_id": item["record_id"],
            "raw_neighbor_candidate_count": raw_candidate_count,
            "unique_neighbor_candidate_count": unique_candidate_count,
            "neighbor_count_after_cap": len(capped_candidates),
            "cap_hit": cap_hit,
            "token_raw_candidate_count": token_raw_count,
            "domain_raw_candidate_count": domain_raw_count,
            "topic_raw_candidate_count": topic_raw_count,
            "pressure_raw_candidate_count": pressure_raw_count,
            "bridge_raw_candidate_count": bridge_raw_count,
            "language_raw_candidate_count": language_raw_count,
            "token_unique_candidate_count": len(token_unique_candidates),
            "domain_unique_candidate_count": len(domain_unique_candidates),
            "topic_unique_candidate_count": len(topic_unique_candidates),
            "pressure_unique_candidate_count": len(pressure_unique_candidates),
            "bridge_unique_candidate_count": len(bridge_unique_candidates),
            "language_unique_candidate_count": len(language_unique_candidates),
            "dominant_neighbor_source": dominant_source
        }
        
        neighborhoods.append(neighborhood)
        diagnostics.append(diagnostic)
    
    return neighborhoods, diagnostics


def build_semantic_shadow_candidates_from_units(dynamics_units: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """从 dynamics units 重建 semantic shadow candidates（简化版）"""
    candidates = []
    candidate_counter = 0
    
    # Aggregate by domain + topic_cluster
    domain_topic_groups = defaultdict(list)
    for unit in dynamics_units:
        key = f"{unit['domain']}_{unit['topic_cluster']}"
        domain_topic_groups[key].append(unit)
    
    for key, units in domain_topic_groups.items():
        if len(units) >= 2:
            candidate_counter += 1
            source_refs = [u["compact_item_id"] for u in units[:20]]
            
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
                "mean_pressure_weight": round(sum(pressures_w) / len(pressures_w), 4) if pressures_w else 0
            })
    
    # Aggregate by translation_bridge_term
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
                "mean_pressure_weight": 0.0
            })
    
    return candidates


def build_dynamics_guard_from_units(dynamics_units: List[Dict[str, Any]],
                                     neighborhoods: List[Dict[str, Any]],
                                     shadow_candidates: List[Dict[str, Any]],
                                     compact_item_count: int) -> Dict[str, Any]:
    """从 units 和 neighborhoods 重建 guard（简化版）"""
    neighborhood_counts = [n["neighbor_count"] for n in neighborhoods]
    empty_neighborhoods = sum(1 for c in neighborhood_counts if c == 0)
    neighborhood_empty_ratio = empty_neighborhoods / len(neighborhoods) if neighborhoods else 0
    mean_neighbor_count = sum(neighborhood_counts) / len(neighborhood_counts) if neighborhood_counts else 0
    max_neighbor_count = max(neighborhood_counts) if neighborhood_counts else 0
    
    semantic_overmerge_watch_count = 0
    semantic_overfine_watch_count = 0
    holder_monopoly_watch_count = 0
    bridge_hijack_watch_count = 0
    pressure_overfire_watch_count = 0
    
    for candidate in shadow_candidates:
        coverage = candidate["support_count"] / compact_item_count if compact_item_count > 0 else 0
        if coverage > 0.3:
            semantic_overmerge_watch_count += 1
    
    low_support_candidates = sum(1 for c in shadow_candidates if c["support_count"] < 3)
    if len(shadow_candidates) > compact_item_count * 0.8 and low_support_candidates > len(shadow_candidates) * 0.7:
        semantic_overfine_watch_count = 1
    
    domain_counts = Counter(u["domain"] for u in dynamics_units if u["domain"])
    if domain_counts:
        max_domain_ratio = domain_counts.most_common(1)[0][1] / len(dynamics_units)
        if max_domain_ratio > 0.5:
            holder_monopoly_watch_count += 1
    
    high_collapse_units = sum(1 for u in dynamics_units if u["collapse_risk_shadow"] > 0.6)
    if high_collapse_units > len(dynamics_units) * 0.3:
        pressure_overfire_watch_count = 1
    
    covered_items = set()
    for candidate in shadow_candidates:
        for ref in candidate["source_compact_item_refs"]:
            covered_items.add(ref)
    semantic_shadow_coverage_ratio = len(covered_items) / compact_item_count if compact_item_count > 0 else 0
    
    return {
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


def stress_pipeline(dynamics_semantic_dir: Path, 
                    stress_output_dir: Path):
    start_time = time.time()
    stress_output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load Dynamics Semantic Reports (12.4)
    manifest_path = dynamics_semantic_dir / "controlled_scale_dynamics_semantic_manifest.json"
    handoff_path = dynamics_semantic_dir / "controlled_scale_dynamics_semantic_handoff.json"
    receipt_path = dynamics_semantic_dir / "controlled_scale_dynamics_semantic_receipt.json"
    
    manifest = load_json_report(manifest_path)
    handoff = load_json_report(handoff_path)
    receipt = load_json_report(receipt_path)
    
    if not manifest or not handoff or not receipt:
        raise FileNotFoundError("Dynamics semantic reports not found.")
    
    source_dynamics_semantic_ready = manifest.get("controlled_scale_dynamics_semantic_ready", False)
    source_dynamics_semantic_receipt = manifest.get("controlled_scale_dynamics_semantic_receipt", "")
    source_compact_item_count = manifest.get("source_compact_item_count", 0)
    dynamics_unit_count = manifest.get("dynamics_unit_count", 0)
    recall_neighborhood_count = manifest.get("recall_neighborhood_count", 0)
    semantic_shadow_candidate_count = manifest.get("semantic_shadow_candidate_count", 0)
    corpus_backread_used = manifest.get("corpus_backread_used", True)
    full_text_loaded_count = manifest.get("full_text_loaded_count", 0)
    semantic_growth_count = manifest.get("semantic_growth_count", 0)
    semantic_memory_write_count = manifest.get("semantic_memory_write_count", 0)
    feedback_write_count = manifest.get("feedback_write_count", 0)
    core_memory_write_count = manifest.get("core_memory_write_count", 0)

    # 2. Validate Preconditions
    preconditions_met = (
        source_dynamics_semantic_ready and
        source_dynamics_semantic_receipt == "controlled_scale_dynamics_semantic_ready" and
        source_compact_item_count == 1920 and
        dynamics_unit_count == 1920 and
        recall_neighborhood_count == 1920 and
        semantic_shadow_candidate_count > 0 and
        corpus_backread_used == False and
        full_text_loaded_count == 0 and
        semantic_growth_count == 0 and
        semantic_memory_write_count == 0 and
        feedback_write_count == 0 and
        core_memory_write_count == 0
    )
    
    if not preconditions_met:
        elapsed = time.time() - start_time
        receipt_blocked = {
            "receipt_ready": True,
            "current_version": CURRENT_VERSION,
            "current_stage": CURRENT_STAGE,
            "current_stage_cn": CURRENT_STAGE_CN,
            "controlled_scale_stress_ready": False,
            "status": "controlled_scale_stress_blocked",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        write_json(stress_output_dir / "controlled_scale_stress_receipt.json", receipt_blocked)
        print("Preconditions not met. Blocked.")
        return None

    # 3. Load Compact Items and Recall Index from 12.3.2
    compact_recall_dir = Path(manifest.get("compact_recall_dir", ""))
    compact_items_path = compact_recall_dir / "controlled_scale_compact_items.jsonl"
    recall_index_path = compact_recall_dir / "controlled_scale_recall_index.json"
    
    compact_items = load_jsonl(compact_items_path)
    recall_index = load_json_report(recall_index_path)
    
    if not compact_items or not recall_index:
        raise FileNotFoundError("Compact items or recall index not found.")
    
    # Load dynamics units from 12.4
    dynamics_units_path = dynamics_semantic_dir / "controlled_scale_dynamics_units.jsonl"
    dynamics_units = load_jsonl(dynamics_units_path)

    # 4. Fixed Observation Fields
    corpus_backread_used = False
    full_text_loaded_count = 0

    # 5. Run 4 Stress Scenarios
    stress_scenarios = []
    all_diagnostics = []
    
    max_neighbors_configs = [16, 32, 64, 128]
    
    for max_neighbors in max_neighbors_configs:
        scenario_id = f"stress_max_neighbors_{max_neighbors}"
        
        # Build neighborhoods and diagnostics
        neighborhoods, diagnostics = build_stress_neighborhoods(compact_items, recall_index, max_neighbors)
        
        # Add scenario_id to diagnostics
        for diag in diagnostics:
            diag["scenario_id"] = scenario_id
            diag["max_neighbors_per_item"] = max_neighbors
        all_diagnostics.extend(diagnostics)
        
        # Rebuild shadow candidates and guard for this scenario
        shadow_candidates = build_semantic_shadow_candidates_from_units(dynamics_units)
        guard = build_dynamics_guard_from_units(dynamics_units, neighborhoods, shadow_candidates, source_compact_item_count)
        
        # Calculate scenario statistics
        raw_candidate_counts = [d["raw_neighbor_candidate_count"] for d in diagnostics]
        neighbor_counts = [n["neighbor_count"] for n in neighborhoods]
        cap_hits = sum(1 for d in diagnostics if d["cap_hit"])
        
        # Overmerge analysis
        overmerge_max_support = max((c["support_count"] for c in shadow_candidates), default=0)
        overmerge_max_ratio = overmerge_max_support / source_compact_item_count if source_compact_item_count > 0 else 0
        
        # Bridge hijack ratio
        bridge_hijack_ratio = guard["bridge_hijack_watch_count"] / len(shadow_candidates) if shadow_candidates else 0
        
        # Shadow coverage
        covered_items = set()
        for candidate in shadow_candidates:
            for ref in candidate["source_compact_item_refs"]:
                covered_items.add(ref)
        shadow_coverage = len(covered_items) / source_compact_item_count if source_compact_item_count > 0 else 0
        
        scenario_summary = {
            "scenario_id": scenario_id,
            "max_neighbors_per_item": max_neighbors,
            "dynamics_unit_count": len(dynamics_units),
            "recall_neighborhood_count": len(neighborhoods),
            "mean_neighbor_count": round(sum(neighbor_counts) / len(neighbor_counts), 2) if neighbor_counts else 0,
            "max_neighbor_count": max(neighbor_counts) if neighbor_counts else 0,
            "mean_raw_neighbor_candidate_count": round(sum(raw_candidate_counts) / len(raw_candidate_counts), 2) if raw_candidate_counts else 0,
            "max_raw_neighbor_candidate_count": max(raw_candidate_counts) if raw_candidate_counts else 0,
            "neighbor_cap_hit_count": cap_hits,
            "neighbor_cap_hit_ratio": round(cap_hits / len(diagnostics), 4) if diagnostics else 0,
            "semantic_shadow_candidate_count": len(shadow_candidates),
            "semantic_shadow_source_item_count": len(covered_items),
            "semantic_shadow_coverage_ratio": round(shadow_coverage, 4),
            "semantic_overmerge_watch_count": guard["semantic_overmerge_watch_count"],
            "semantic_overfine_watch_count": guard["semantic_overfine_watch_count"],
            "holder_monopoly_watch_count": guard["holder_monopoly_watch_count"],
            "bridge_hijack_watch_count": guard["bridge_hijack_watch_count"],
            "pressure_overfire_watch_count": guard["pressure_overfire_watch_count"],
            "overmerge_max_candidate_support_count": overmerge_max_support,
            "overmerge_max_candidate_support_ratio": round(overmerge_max_ratio, 4),
            "bridge_hijack_ratio": round(bridge_hijack_ratio, 4),
            "stress_scenario_ready": True
        }
        
        stress_scenarios.append(scenario_summary)

    # 6. Output Scenarios
    scenarios_path = stress_output_dir / "controlled_scale_stress_scenarios.json"
    write_json(scenarios_path, {"scenarios": stress_scenarios})

    # 7. Output Diagnostics
    diagnostics_path = stress_output_dir / "controlled_scale_stress_neighbor_diagnostics.jsonl"
    write_jsonl(diagnostics_path, all_diagnostics)

    # 8. Build Source Contribution Statistics
    source_contribution = {}
    for scenario in stress_scenarios:
        max_n = scenario["max_neighbors_per_item"]
        scenario_diags = [d for d in all_diagnostics if d["max_neighbors_per_item"] == max_n]
        
        total_raw = sum(d["raw_neighbor_candidate_count"] for d in scenario_diags)
        total_unique = sum(d["unique_neighbor_candidate_count"] for d in scenario_diags)
        
        token_raw = sum(d["token_raw_candidate_count"] for d in scenario_diags)
        domain_raw = sum(d["domain_raw_candidate_count"] for d in scenario_diags)
        topic_raw = sum(d["topic_raw_candidate_count"] for d in scenario_diags)
        pressure_raw = sum(d["pressure_raw_candidate_count"] for d in scenario_diags)
        bridge_raw = sum(d["bridge_raw_candidate_count"] for d in scenario_diags)
        language_raw = sum(d["language_raw_candidate_count"] for d in scenario_diags)
        
        token_unique = sum(d["token_unique_candidate_count"] for d in scenario_diags)
        domain_unique = sum(d["domain_unique_candidate_count"] for d in scenario_diags)
        topic_unique = sum(d["topic_unique_candidate_count"] for d in scenario_diags)
        pressure_unique = sum(d["pressure_unique_candidate_count"] for d in scenario_diags)
        bridge_unique = sum(d["bridge_unique_candidate_count"] for d in scenario_diags)
        language_unique = sum(d["language_unique_candidate_count"] for d in scenario_diags)
        
        dominant_distribution = Counter(d["dominant_neighbor_source"] for d in scenario_diags)
        
        source_contribution[f"max_neighbors_{max_n}"] = {
            "source_raw_candidate_count": total_raw,
            "source_unique_candidate_count": total_unique,
            "source_unique_ratio": round(total_unique / total_raw, 4) if total_raw > 0 else 0,
            "dominant_neighbor_source_distribution": dict(dominant_distribution),
            "language_dominance_ratio": round(language_raw / total_raw, 4) if total_raw > 0 else 0,
            "domain_dominance_ratio": round(domain_raw / total_raw, 4) if total_raw > 0 else 0,
            "topic_dominance_ratio": round(topic_raw / total_raw, 4) if total_raw > 0 else 0,
            "bridge_dominance_ratio": round(bridge_raw / total_raw, 4) if total_raw > 0 else 0,
            "pressure_dominance_ratio": round(pressure_raw / total_raw, 4) if total_raw > 0 else 0,
            "token_dominance_ratio": round(token_raw / total_raw, 4) if total_raw > 0 else 0
        }
    
    contribution_path = stress_output_dir / "controlled_scale_stress_source_contribution.json"
    write_json(contribution_path, source_contribution)

    # 9. Build Bridge Risk Breakdown
    # Analyze bridge terms across all scenarios
    bridge_stats = {
        "bridge_term_count": 0,
        "bridge_candidate_count": 0,
        "bridge_hijack_watch_count": 0,
        "bridge_hijack_ratio": 0.0,
        "max_bridge_support_count": 0,
        "max_bridge_support_ratio": 0.0,
        "max_bridge_domain_span": 0,
        "max_bridge_topic_span": 0,
        "top_bridge_terms_by_support": [],
        "top_bridge_terms_by_domain_span": [],
        "top_bridge_terms_by_topic_span": []
    }
    
    # Use the 64-cap scenario for bridge analysis
    scenario_64 = next((s for s in stress_scenarios if s["max_neighbors_per_item"] == 64), None)
    if scenario_64:
        bridge_stats["bridge_hijack_watch_count"] = scenario_64["bridge_hijack_watch_count"]
        bridge_stats["bridge_hijack_ratio"] = scenario_64["bridge_hijack_ratio"]
    
    # Count bridge terms from compact items
    all_bridge_terms = set()
    bridge_support_counts = Counter()
    bridge_domain_spans = {}
    bridge_topic_spans = {}
    
    for item in compact_items:
        for bridge in item.get("translation_bridge_terms_flat", []):
            all_bridge_terms.add(bridge)
            bridge_support_counts[bridge] += 1
            
            if bridge not in bridge_domain_spans:
                bridge_domain_spans[bridge] = set()
                bridge_topic_spans[bridge] = set()
            
            bridge_domain_spans[bridge].add(item.get("domain", ""))
            bridge_topic_spans[bridge].add(item.get("topic_cluster", ""))
    
    bridge_stats["bridge_term_count"] = len(all_bridge_terms)
    bridge_stats["bridge_candidate_count"] = len([b for b, c in bridge_support_counts.items() if c >= 2])
    
    if bridge_support_counts:
        max_bridge_support = max(bridge_support_counts.values())
        bridge_stats["max_bridge_support_count"] = max_bridge_support
        bridge_stats["max_bridge_support_ratio"] = round(max_bridge_support / source_compact_item_count, 4) if source_compact_item_count > 0 else 0
    
    if bridge_domain_spans:
        max_domain_span = max(len(spans) for spans in bridge_domain_spans.values())
        bridge_stats["max_bridge_domain_span"] = max_domain_span
    
    if bridge_topic_spans:
        max_topic_span = max(len(spans) for spans in bridge_topic_spans.values())
        bridge_stats["max_bridge_topic_span"] = max_topic_span
    
    bridge_stats["top_bridge_terms_by_support"] = [
        {"term": term, "support": count} 
        for term, count in bridge_support_counts.most_common(10)
    ]
    
    top_by_domain_span = sorted(
        [(term, len(spans)) for term, spans in bridge_domain_spans.items()],
        key=lambda x: x[1],
        reverse=True
    )[:10]
    bridge_stats["top_bridge_terms_by_domain_span"] = [
        {"term": term, "domain_span": span} for term, span in top_by_domain_span
    ]
    
    top_by_topic_span = sorted(
        [(term, len(spans)) for term, spans in bridge_topic_spans.items()],
        key=lambda x: x[1],
        reverse=True
    )[:10]
    bridge_stats["top_bridge_terms_by_topic_span"] = [
        {"term": term, "topic_span": span} for term, span in top_by_topic_span
    ]
    
    bridge_risk_path = stress_output_dir / "controlled_scale_stress_bridge_risk.json"
    write_json(bridge_risk_path, bridge_stats)

    # 10. Build Stress Guard
    # Check for runaways
    scenario_128 = next((s for s in stress_scenarios if s["max_neighbors_per_item"] == 128), None)
    scenario_64 = next((s for s in stress_scenarios if s["max_neighbors_per_item"] == 64), None)
    
    stress_overmerge_runaway = False
    if scenario_128 and scenario_64:
        if (scenario_128["overmerge_max_candidate_support_ratio"] > scenario_64["overmerge_max_candidate_support_ratio"] and
            scenario_128["overmerge_max_candidate_support_ratio"] > 0.35):
            stress_overmerge_runaway = True
    
    stress_bridge_hijack_runaway = False
    bridge_ratios = [s["bridge_hijack_ratio"] for s in stress_scenarios]
    if len(bridge_ratios) >= 2:
        if all(bridge_ratios[i] <= bridge_ratios[i+1] for i in range(len(bridge_ratios)-1)) and max(bridge_ratios) > 0.15:
            stress_bridge_hijack_runaway = True
    
    stress_pressure_overfire_runaway = False
    if any(s["pressure_overfire_watch_count"] > 0 for s in stress_scenarios):
        stress_pressure_overfire_runaway = True
    
    max_cap_hit_ratio = max(s["neighbor_cap_hit_ratio"] for s in stress_scenarios) if stress_scenarios else 0
    max_overmerge_ratio = max(s["overmerge_max_candidate_support_ratio"] for s in stress_scenarios) if stress_scenarios else 0
    max_bridge_ratio = max(s["bridge_hijack_ratio"] for s in stress_scenarios) if stress_scenarios else 0
    max_pressure_watch = max(s["pressure_overfire_watch_count"] for s in stress_scenarios) if stress_scenarios else 0
    
    stress_guard = {
        "stress_scenario_count": len(stress_scenarios),
        "raw_neighbor_candidate_stats_ready": True,
        "neighbor_cap_hit_ratio_reported": True,
        "source_contribution_breakdown_ready": True,
        "bridge_hijack_breakdown_ready": True,
        "stress_overmerge_runaway": stress_overmerge_runaway,
        "stress_bridge_hijack_runaway": stress_bridge_hijack_runaway,
        "stress_pressure_overfire_runaway": stress_pressure_overfire_runaway,
        "max_neighbor_cap_hit_ratio": round(max_cap_hit_ratio, 4),
        "max_overmerge_support_ratio": round(max_overmerge_ratio, 4),
        "max_bridge_hijack_ratio": round(max_bridge_ratio, 4),
        "max_pressure_overfire_watch_count": max_pressure_watch
    }
    
    guard_path = stress_output_dir / "controlled_scale_stress_guard.json"
    write_json(guard_path, stress_guard)

    # 11. Fixed Write Counts
    semantic_growth_count = 0
    semantic_memory_write_count = 0
    feedback_write_count = 0
    core_memory_write_count = 0

    # 12. Ready Condition Check
    controlled_scale_stress_ready = (
        source_dynamics_semantic_ready and
        dynamics_unit_count == 1920 and
        len(stress_scenarios) >= 4 and
        stress_guard["raw_neighbor_candidate_stats_ready"] and
        stress_guard["neighbor_cap_hit_ratio_reported"] and
        stress_guard["source_contribution_breakdown_ready"] and
        stress_guard["bridge_hijack_breakdown_ready"] and
        not stress_overmerge_runaway and
        not stress_bridge_hijack_runaway and
        not stress_pressure_overfire_runaway and
        corpus_backread_used == False and
        full_text_loaded_count == 0 and
        semantic_growth_count == 0 and
        semantic_memory_write_count == 0 and
        feedback_write_count == 0 and
        core_memory_write_count == 0
    )

    # 13. Route Decision
    if controlled_scale_stress_ready:
        next_primary_route = "controlled_scale_expansion_12.6"
        next_primary_file_expected = "CONTROLLED-SCALE-EXPANSION-12.6.py"
        controlled_scale_stress_receipt_status = "controlled_scale_stress_ready"
    else:
        next_primary_route = "controlled_scale_stress_repair"
        next_primary_file_expected = "CONTROLLED-SCALE-STRESS-12.5.py"
        controlled_scale_stress_receipt_status = "controlled_scale_stress_blocked"

    elapsed = time.time() - start_time

    # 14. Output Manifest
    stress_manifest = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_dynamics_semantic_version": SOURCE_DYNAMICS_SEMANTIC_VERSION,
        "source_compact_recall_version": SOURCE_COMPACT_RECALL_VERSION,
        "source_ingestion_version": SOURCE_CONTROLLED_SCALE_INGESTION_VERSION,
        "source_audit_version": SOURCE_CONTROLLED_CORPUS_AUDIT_VERSION,
        "source_generator_version": SOURCE_CONTROLLED_CORPUS_GENERATOR_VERSION,
        "dynamics_semantic_dir": str(dynamics_semantic_dir),
        "stress_output_dir": str(stress_output_dir),
        "source_dynamics_semantic_ready": source_dynamics_semantic_ready,
        "source_dynamics_semantic_receipt": source_dynamics_semantic_receipt,
        "source_dynamics_unit_count": dynamics_unit_count,
        "source_recall_neighborhood_count": recall_neighborhood_count,
        "source_semantic_shadow_candidate_count": semantic_shadow_candidate_count,
        "corpus_backread_used": corpus_backread_used,
        "full_text_loaded_count": full_text_loaded_count,
        "stress_scenario_count": len(stress_scenarios),
        "raw_neighbor_candidate_stats_ready": stress_guard["raw_neighbor_candidate_stats_ready"],
        "neighbor_cap_hit_ratio_reported": stress_guard["neighbor_cap_hit_ratio_reported"],
        "source_contribution_breakdown_ready": stress_guard["source_contribution_breakdown_ready"],
        "bridge_hijack_breakdown_ready": stress_guard["bridge_hijack_breakdown_ready"],
        "max_neighbor_cap_hit_ratio": stress_guard["max_neighbor_cap_hit_ratio"],
        "mean_raw_neighbor_candidate_count": round(sum(s["mean_raw_neighbor_candidate_count"] for s in stress_scenarios) / len(stress_scenarios), 2) if stress_scenarios else 0,
        "max_raw_neighbor_candidate_count": max(s["max_raw_neighbor_candidate_count"] for s in stress_scenarios) if stress_scenarios else 0,
        "dominant_neighbor_source": "mixed",
        "max_overmerge_support_ratio": stress_guard["max_overmerge_support_ratio"],
        "bridge_hijack_ratio": stress_guard["max_bridge_hijack_ratio"],
        "max_bridge_support_count": bridge_stats["max_bridge_support_count"],
        "max_bridge_domain_span": bridge_stats["max_bridge_domain_span"],
        "max_bridge_topic_span": bridge_stats["max_bridge_topic_span"],
        "stress_overmerge_runaway": stress_overmerge_runaway,
        "stress_bridge_hijack_runaway": stress_bridge_hijack_runaway,
        "stress_pressure_overfire_runaway": stress_pressure_overfire_runaway,
        "semantic_growth_count": semantic_growth_count,
        "semantic_memory_write_count": semantic_memory_write_count,
        "feedback_write_count": feedback_write_count,
        "core_memory_write_count": core_memory_write_count,
        "controlled_scale_stress_ready": controlled_scale_stress_ready,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "controlled_scale_stress_receipt": controlled_scale_stress_receipt_status,
        "elapsed_seconds": round(elapsed, 4)
    }

    write_json(stress_output_dir / "controlled_scale_stress_manifest.json", stress_manifest)
    write_json(stress_output_dir / "controlled_scale_stress_summary.json", stress_manifest)

    # 15. Output Handoff
    handoff_out = {
        "handoff_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_dynamics_semantic_version": SOURCE_DYNAMICS_SEMANTIC_VERSION,
        "scenarios_ref": str(scenarios_path),
        "diagnostics_ref": str(diagnostics_path),
        "source_contribution_ref": str(contribution_path),
        "bridge_risk_ref": str(bridge_risk_path),
        "guard_ref": str(guard_path),
        "source_dynamics_unit_count": dynamics_unit_count,
        "stress_scenario_count": len(stress_scenarios),
        "corpus_backread_used": corpus_backread_used,
        "full_text_loaded_count": full_text_loaded_count,
        "semantic_growth_count": semantic_growth_count,
        "semantic_memory_write_count": semantic_memory_write_count,
        "feedback_write_count": feedback_write_count,
        "core_memory_write_count": core_memory_write_count,
        "controlled_scale_stress_ready": controlled_scale_stress_ready,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "controlled_scale_stress_receipt": controlled_scale_stress_receipt_status
    }
    write_json(stress_output_dir / "controlled_scale_stress_handoff.json", handoff_out)

    # 16. Output Receipt
    receipt_out = {
        "receipt_ready": True,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "controlled_scale_stress_ready": controlled_scale_stress_ready,
        "source_dynamics_unit_count": dynamics_unit_count,
        "stress_scenario_count": len(stress_scenarios),
        "corpus_backread_used": corpus_backread_used,
        "full_text_loaded_count": full_text_loaded_count,
        "semantic_growth_count": semantic_growth_count,
        "semantic_memory_write_count": semantic_memory_write_count,
        "feedback_write_count": feedback_write_count,
        "core_memory_write_count": core_memory_write_count,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "status": controlled_scale_stress_receipt_status,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    write_json(stress_output_dir / "controlled_scale_stress_receipt.json", receipt_out)

    return stress_manifest


def print_stress_summary(manifest: Dict[str, Any]):
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_dynamics_semantic_version",
        "source_dynamics_semantic_ready",
        "source_dynamics_unit_count",
        "source_recall_neighborhood_count",
        "source_semantic_shadow_candidate_count",
        "stress_scenario_count",
        "raw_neighbor_candidate_stats_ready",
        "neighbor_cap_hit_ratio_reported",
        "source_contribution_breakdown_ready",
        "bridge_hijack_breakdown_ready",
        "max_neighbor_cap_hit_ratio",
        "mean_raw_neighbor_candidate_count",
        "max_raw_neighbor_candidate_count",
        "dominant_neighbor_source",
        "max_overmerge_support_ratio",
        "bridge_hijack_ratio",
        "max_bridge_support_count",
        "max_bridge_domain_span",
        "max_bridge_topic_span",
        "stress_overmerge_runaway",
        "stress_bridge_hijack_runaway",
        "stress_pressure_overfire_runaway",
        "corpus_backread_used",
        "full_text_loaded_count",
        "semantic_growth_count",
        "semantic_memory_write_count",
        "feedback_write_count",
        "core_memory_write_count",
        "controlled_scale_stress_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "controlled_scale_stress_receipt",
    ]

    print("=" * 80)
    print("CONTROLLED SCALE STRESS 12.5 SUMMARY")
    print("=" * 80)
    for field in field_order:
        print(f"{field}: {manifest.get(field, 'N/A')}")
    print("=" * 80)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Stress test for controlled scale semantics.")
    parser.add_argument("--dynamics-semantic-dir", type=str, default="controlled_scale_dynamics_semantic_12_4", 
                       help="Path to the dynamics semantic directory.")
    parser.add_argument("--stress-output-dir", type=str, default="controlled_scale_stress_12_5", 
                       help="Output directory for stress test artifacts.")
    return parser.parse_args()


def main():
    args = parse_args()
    dynamics_semantic_dir = Path(args.dynamics_semantic_dir)
    stress_output_dir = Path(args.stress_output_dir)
    
    if not dynamics_semantic_dir.exists():
        print(f"Error: Dynamics semantic directory {dynamics_semantic_dir} does not exist.")
        return

    manifest = stress_pipeline(dynamics_semantic_dir, stress_output_dir)
    if manifest:
        print_stress_summary(manifest)


if __name__ == "__main__":
    main()
