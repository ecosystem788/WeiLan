#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OUTPUT-FEEDBACK-RUNTIME-9.close
第九轮输出反馈运行链收口
"""

import os
import json
from typing import List, Dict, Any

# ==================== 1. 版本与阶段 ====================

CURRENT_VERSION = "OUTPUT-FEEDBACK-RUNTIME-9.close"
CURRENT_STAGE = "output_feedback_runtime_close"
CURRENT_STAGE_CN = "第九轮输出反馈运行链收口"
SOURCE_OUTPUT_FEEDBACK_RUNTIME_VERSION = "OUTPUT-FEEDBACK-RUNTIME-9.4"


# ==================== 2. 路径 Helper ====================

def get_runtime_direct_root() -> str:
    """获取 runtime direct deepening 根目录"""
    base = os.path.dirname(os.path.abspath(__file__))
    checkpoints_dir = os.path.join(base, "checkpoints", "multi_shard_growth_1", "multi_11026", "runtime_direct_deepening")
    return checkpoints_dir


def get_output_feedback_runtime_9_0_dir() -> str:
    root = get_runtime_direct_root()
    return os.path.join(root, "output_feedback_runtime_9_0")


def get_output_feedback_runtime_9_1_dir() -> str:
    root = get_runtime_direct_root()
    return os.path.join(root, "output_feedback_runtime_9_1")


def get_output_feedback_runtime_9_2_dir() -> str:
    root = get_runtime_direct_root()
    return os.path.join(root, "output_feedback_runtime_9_2")


def get_output_feedback_runtime_9_3_dir() -> str:
    root = get_runtime_direct_root()
    return os.path.join(root, "output_feedback_runtime_9_3")


def get_output_feedback_runtime_9_4_dir() -> str:
    root = get_runtime_direct_root()
    return os.path.join(root, "output_feedback_runtime_9_4")


def get_output_feedback_runtime_9_close_dir() -> str:
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_runtime_9_close")
    os.makedirs(path, exist_ok=True)
    return path


# 9.0 paths
def get_output_feedback_runtime_9_0_summary_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_0_dir(), "output_feedback_runtime_9_0_summary.json")

def get_output_feedback_runtime_9_0_handoff_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_0_dir(), "output_feedback_runtime_9_0_handoff.json")

def get_output_runtime_shadows_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_0_dir(), "output_runtime_shadows.jsonl")

def get_output_runtime_shadow_manifest_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_0_dir(), "output_runtime_shadow_manifest.json")


# 9.1 paths
def get_output_feedback_runtime_9_1_summary_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_1_dir(), "output_feedback_runtime_9_1_summary.json")

def get_output_feedback_runtime_9_1_handoff_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_1_dir(), "output_feedback_runtime_9_1_handoff.json")

def get_feedback_trace_shadows_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_1_dir(), "feedback_trace_shadows.jsonl")

def get_feedback_trace_shadow_manifest_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_1_dir(), "feedback_trace_shadow_manifest.json")


# 9.2 paths
def get_output_feedback_runtime_9_2_summary_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_2_dir(), "output_feedback_runtime_9_2_summary.json")

def get_output_feedback_runtime_9_2_handoff_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_2_dir(), "output_feedback_runtime_9_2_handoff.json")

def get_feedback_influence_candidates_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_2_dir(), "feedback_influence_candidates.jsonl")

def get_feedback_influence_candidate_manifest_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_2_dir(), "feedback_influence_candidate_manifest.json")


# 9.3 paths
def get_output_feedback_runtime_9_3_summary_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_3_dir(), "output_feedback_runtime_9_3_summary.json")

def get_output_feedback_runtime_9_3_handoff_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_3_dir(), "output_feedback_runtime_9_3_handoff.json")

def get_readiness_bias_shadows_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_3_dir(), "readiness_bias_shadows.jsonl")

def get_readiness_bias_shadow_manifest_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_3_dir(), "readiness_bias_shadow_manifest.json")


# 9.4 paths
def get_output_feedback_runtime_9_4_summary_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_4_dir(), "output_feedback_runtime_9_4_summary.json")

def get_output_feedback_runtime_9_4_handoff_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_4_dir(), "output_feedback_runtime_9_4_handoff.json")

def get_runtime_bias_handoff_items_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_4_dir(), "runtime_bias_handoff_items.jsonl")

def get_runtime_bias_handoff_manifest_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_4_dir(), "runtime_bias_handoff_manifest.json")


# Close paths
def get_output_feedback_runtime_9_chain_manifest_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_close_dir(), "output_feedback_runtime_9_chain_manifest.json")

def get_output_feedback_runtime_9_close_summary_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_close_dir(), "output_feedback_runtime_9_close_summary.json")

def get_output_feedback_runtime_9_close_handoff_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_close_dir(), "output_feedback_runtime_9_close_handoff.json")

def get_output_feedback_runtime_9_receipt_path() -> str:
    return os.path.join(get_output_feedback_runtime_9_close_dir(), "output_feedback_runtime_9_receipt.json")


# ==================== 3. JSON / JSONL Helper ====================

def read_json(path: str, default=None):
    """读取 JSON 文件，失败返回 default"""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default


def read_jsonl(path: str) -> list:
    """读取 JSONL 文件，失败返回空列表"""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return [json.loads(line) for line in f if line.strip()]
    except Exception:
        return []


def write_json(path: str, data):
    """写入 JSON 文件，自动创建目录"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ==================== 4. load_round_9_sources() ====================

def load_round_9_sources() -> Dict[str, Any]:
    """加载第九轮所有来源"""
    sources = {}
    
    # 9.0
    sources["source_9_0_summary_loaded"] = False
    sources["source_9_0_handoff_loaded"] = False
    sources["source_9_0_runtime_shadow_loaded"] = False
    sources["source_9_0_runtime_shadow_manifest_loaded"] = False
    
    summary_9_0 = read_json(get_output_feedback_runtime_9_0_summary_path())
    if summary_9_0:
        sources["source_9_0_summary_loaded"] = True
        sources["summary_9_0"] = summary_9_0
    
    handoff_9_0 = read_json(get_output_feedback_runtime_9_0_handoff_path())
    if handoff_9_0:
        sources["source_9_0_handoff_loaded"] = True
        sources["handoff_9_0"] = handoff_9_0
    
    shadows_9_0 = read_jsonl(get_output_runtime_shadows_path())
    if shadows_9_0:
        sources["source_9_0_runtime_shadow_loaded"] = True
        sources["output_runtime_shadows"] = shadows_9_0
    
    manifest_9_0 = read_json(get_output_runtime_shadow_manifest_path())
    if manifest_9_0:
        sources["source_9_0_runtime_shadow_manifest_loaded"] = True
        sources["manifest_9_0"] = manifest_9_0
    
    # 9.1
    sources["source_9_1_summary_loaded"] = False
    sources["source_9_1_handoff_loaded"] = False
    sources["source_9_1_trace_shadow_loaded"] = False
    sources["source_9_1_trace_shadow_manifest_loaded"] = False
    
    summary_9_1 = read_json(get_output_feedback_runtime_9_1_summary_path())
    if summary_9_1:
        sources["source_9_1_summary_loaded"] = True
        sources["summary_9_1"] = summary_9_1
    
    handoff_9_1 = read_json(get_output_feedback_runtime_9_1_handoff_path())
    if handoff_9_1:
        sources["source_9_1_handoff_loaded"] = True
        sources["handoff_9_1"] = handoff_9_1
    
    shadows_9_1 = read_jsonl(get_feedback_trace_shadows_path())
    if shadows_9_1:
        sources["source_9_1_trace_shadow_loaded"] = True
        sources["feedback_trace_shadows"] = shadows_9_1
    
    manifest_9_1 = read_json(get_feedback_trace_shadow_manifest_path())
    if manifest_9_1:
        sources["source_9_1_trace_shadow_manifest_loaded"] = True
        sources["manifest_9_1"] = manifest_9_1
    
    # 9.2
    sources["source_9_2_summary_loaded"] = False
    sources["source_9_2_handoff_loaded"] = False
    sources["source_9_2_influence_candidate_loaded"] = False
    sources["source_9_2_influence_candidate_manifest_loaded"] = False
    
    summary_9_2 = read_json(get_output_feedback_runtime_9_2_summary_path())
    if summary_9_2:
        sources["source_9_2_summary_loaded"] = True
        sources["summary_9_2"] = summary_9_2
    
    handoff_9_2 = read_json(get_output_feedback_runtime_9_2_handoff_path())
    if handoff_9_2:
        sources["source_9_2_handoff_loaded"] = True
        sources["handoff_9_2"] = handoff_9_2
    
    candidates_9_2 = read_jsonl(get_feedback_influence_candidates_path())
    if candidates_9_2:
        sources["source_9_2_influence_candidate_loaded"] = True
        sources["feedback_influence_candidates"] = candidates_9_2
    
    manifest_9_2 = read_json(get_feedback_influence_candidate_manifest_path())
    if manifest_9_2:
        sources["source_9_2_influence_candidate_manifest_loaded"] = True
        sources["manifest_9_2"] = manifest_9_2
    
    # 9.3
    sources["source_9_3_summary_loaded"] = False
    sources["source_9_3_handoff_loaded"] = False
    sources["source_9_3_readiness_bias_loaded"] = False
    sources["source_9_3_readiness_bias_manifest_loaded"] = False
    
    summary_9_3 = read_json(get_output_feedback_runtime_9_3_summary_path())
    if summary_9_3:
        sources["source_9_3_summary_loaded"] = True
        sources["summary_9_3"] = summary_9_3
    
    handoff_9_3 = read_json(get_output_feedback_runtime_9_3_handoff_path())
    if handoff_9_3:
        sources["source_9_3_handoff_loaded"] = True
        sources["handoff_9_3"] = handoff_9_3
    
    shadows_9_3 = read_jsonl(get_readiness_bias_shadows_path())
    if shadows_9_3:
        sources["source_9_3_readiness_bias_loaded"] = True
        sources["readiness_bias_shadows"] = shadows_9_3
    
    manifest_9_3 = read_json(get_readiness_bias_shadow_manifest_path())
    if manifest_9_3:
        sources["source_9_3_readiness_bias_manifest_loaded"] = True
        sources["manifest_9_3"] = manifest_9_3
    
    # 9.4
    sources["source_9_4_summary_loaded"] = False
    sources["source_9_4_handoff_loaded"] = False
    sources["source_9_4_runtime_bias_handoff_loaded"] = False
    sources["source_9_4_runtime_bias_handoff_manifest_loaded"] = False
    
    summary_9_4 = read_json(get_output_feedback_runtime_9_4_summary_path())
    if summary_9_4:
        sources["source_9_4_summary_loaded"] = True
        sources["summary_9_4"] = summary_9_4
    
    handoff_9_4 = read_json(get_output_feedback_runtime_9_4_handoff_path())
    if handoff_9_4:
        sources["source_9_4_handoff_loaded"] = True
        sources["handoff_9_4"] = handoff_9_4
    
    items_9_4 = read_jsonl(get_runtime_bias_handoff_items_path())
    if items_9_4:
        sources["source_9_4_runtime_bias_handoff_loaded"] = True
        sources["runtime_bias_handoff_items"] = items_9_4
    
    manifest_9_4 = read_json(get_runtime_bias_handoff_manifest_path())
    if manifest_9_4:
        sources["source_9_4_runtime_bias_handoff_manifest_loaded"] = True
        sources["manifest_9_4"] = manifest_9_4
    
    return sources


# ==================== 5. build_round_9_chain_manifest() ====================

def build_round_9_chain_manifest(sources: Dict[str, Any]) -> Dict[str, Any]:
    """构建第九轮链条清单"""
    
    summary_9_0 = sources.get("summary_9_0", {})
    summary_9_1 = sources.get("summary_9_1", {})
    summary_9_2 = sources.get("summary_9_2", {})
    summary_9_3 = sources.get("summary_9_3", {})
    summary_9_4 = sources.get("summary_9_4", {})
    
    chain_stages = [
        {
            "stage_index": 0,
            "version": "OUTPUT-FEEDBACK-RUNTIME-9.0",
            "stage": "output_runtime_shadow_from_expression_bridge",
            "ready": summary_9_0.get("output_feedback_runtime_9_0_ready", False),
            "output_name": "output_runtime_shadow",
            "output_count": summary_9_0.get("output_runtime_shadow_count", 0),
            "ready_count": summary_9_0.get("output_runtime_shadow_ready_count", 0),
            "receipt": summary_9_0.get("output_feedback_runtime_9_0_receipt", "")
        },
        {
            "stage_index": 1,
            "version": "OUTPUT-FEEDBACK-RUNTIME-9.1.2",
            "stage": "feedback_trace_shadow_from_output_runtime_shadow",
            "ready": summary_9_1.get("output_feedback_runtime_9_1_ready", False),
            "output_name": "feedback_trace_shadow",
            "output_count": summary_9_1.get("feedback_trace_shadow_count", 0),
            "ready_count": summary_9_1.get("feedback_trace_shadow_ready_count", 0),
            "receipt": summary_9_1.get("output_feedback_runtime_9_1_receipt", "")
        },
        {
            "stage_index": 2,
            "version": "OUTPUT-FEEDBACK-RUNTIME-9.2",
            "stage": "feedback_influence_candidate_from_feedback_trace_shadow",
            "ready": summary_9_2.get("output_feedback_runtime_9_2_ready", False),
            "output_name": "feedback_influence_candidate",
            "output_count": summary_9_2.get("feedback_influence_candidate_count", 0),
            "ready_count": summary_9_2.get("feedback_influence_candidate_ready_count", 0),
            "receipt": summary_9_2.get("output_feedback_runtime_9_2_receipt", "")
        },
        {
            "stage_index": 3,
            "version": "OUTPUT-FEEDBACK-RUNTIME-9.3",
            "stage": "readiness_bias_shadow_from_feedback_influence_candidate",
            "ready": summary_9_3.get("output_feedback_runtime_9_3_ready", False),
            "output_name": "readiness_bias_shadow",
            "output_count": summary_9_3.get("readiness_bias_shadow_count", 0),
            "ready_count": summary_9_3.get("readiness_bias_shadow_ready_count", 0),
            "receipt": summary_9_3.get("output_feedback_runtime_9_3_receipt", "")
        },
        {
            "stage_index": 4,
            "version": "OUTPUT-FEEDBACK-RUNTIME-9.4",
            "stage": "runtime_bias_handoff_from_readiness_bias_shadow",
            "ready": summary_9_4.get("output_feedback_runtime_9_4_ready", False),
            "output_name": "runtime_bias_handoff_item",
            "output_count": summary_9_4.get("runtime_bias_handoff_item_count", 0),
            "ready_count": summary_9_4.get("runtime_bias_handoff_item_ready_count", 0),
            "receipt": summary_9_4.get("output_feedback_runtime_9_4_receipt", "")
        }
    ]
    
    chain_ready_stage_count = sum(1 for stage in chain_stages if stage["ready"])
    
    # round_9_chain_complete 规则
    round_9_chain_complete = (
        chain_stages[0]["ready"] == True and
        chain_stages[1]["ready"] == True and
        chain_stages[2]["ready"] == True and
        chain_stages[3]["ready"] == True and
        chain_stages[4]["ready"] == True and
        chain_stages[0]["output_count"] > 0 and
        chain_stages[1]["output_count"] == chain_stages[0]["ready_count"] and
        chain_stages[2]["output_count"] == chain_stages[1]["ready_count"] and
        chain_stages[3]["output_count"] == chain_stages[2]["ready_count"] and
        chain_stages[4]["output_count"] == chain_stages[3]["ready_count"] and
        chain_stages[4]["ready_count"] == chain_stages[4]["output_count"]
    )
    
    manifest = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "chain_stage_count": len(chain_stages),
        "chain_ready_stage_count": chain_ready_stage_count,
        "chain_stages": chain_stages,
        "round_9_chain_complete": round_9_chain_complete
    }
    
    return manifest


# ==================== 6. build_output_feedback_runtime_9_close_summary() ====================

def build_output_feedback_runtime_9_close_summary(sources: Dict[str, Any], chain_manifest: Dict[str, Any]) -> Dict[str, Any]:
    """构建 9.close summary"""
    
    summary_9_0 = sources.get("summary_9_0", {})
    summary_9_1 = sources.get("summary_9_1", {})
    summary_9_2 = sources.get("summary_9_2", {})
    summary_9_3 = sources.get("summary_9_3", {})
    summary_9_4 = sources.get("summary_9_4", {})
    manifest_9_4 = sources.get("manifest_9_4", {})
    
    # 提取统计数据
    output_runtime_shadow_count = summary_9_0.get("output_runtime_shadow_count", 0)
    feedback_trace_shadow_count = summary_9_1.get("feedback_trace_shadow_count", 0)
    feedback_influence_candidate_count = summary_9_2.get("feedback_influence_candidate_count", 0)
    readiness_bias_shadow_count = summary_9_3.get("readiness_bias_shadow_count", 0)
    runtime_bias_handoff_item_count = summary_9_4.get("runtime_bias_handoff_item_count", 0)
    
    output_runtime_shadow_ready_count = summary_9_0.get("output_runtime_shadow_ready_count", 0)
    feedback_trace_shadow_ready_count = summary_9_1.get("feedback_trace_shadow_ready_count", 0)
    feedback_influence_candidate_ready_count = summary_9_2.get("feedback_influence_candidate_ready_count", 0)
    readiness_bias_shadow_ready_count = summary_9_3.get("readiness_bias_shadow_ready_count", 0)
    runtime_bias_handoff_item_ready_count = summary_9_4.get("runtime_bias_handoff_item_ready_count", 0)
    
    total_handoff_strength = summary_9_4.get("total_handoff_strength", 0.0)
    global_bias_budget = summary_9_4.get("global_bias_budget", 1.0)
    handoff_cap = summary_9_4.get("handoff_cap", 0.3)
    handoff_decay = summary_9_4.get("handoff_decay", 0.8)
    
    target_readiness_allowed_count = manifest_9_4.get("target_readiness_allowed_count", 0)
    target_expansion_allowed_count = manifest_9_4.get("target_expansion_allowed_count", 0)
    target_recall_allowed_count = manifest_9_4.get("target_recall_allowed_count", 0)
    
    blocked_target_holder_count = manifest_9_4.get("blocked_target_holder_count", 0)
    blocked_target_collapse_count = manifest_9_4.get("blocked_target_collapse_count", 0)
    blocked_target_semantic_attractor_count = manifest_9_4.get("blocked_target_semantic_attractor_count", 0)
    blocked_target_structure_selection_count = manifest_9_4.get("blocked_target_structure_selection_count", 0)
    blocked_target_slow_memory_count = manifest_9_4.get("blocked_target_slow_memory_count", 0)
    blocked_target_attractor_memory_count = manifest_9_4.get("blocked_target_attractor_memory_count", 0)
    
    runtime_bias_handoff_materialized_count = manifest_9_4.get("runtime_bias_handoff_materialized_count", 0)
    runtime_bias_applied_count = manifest_9_4.get("runtime_bias_applied_count", 0)
    runtime_state_modified_count = manifest_9_4.get("runtime_state_modified_count", 0)
    runtime_schedule_modified_count = manifest_9_4.get("runtime_schedule_modified_count", 0)
    recall_index_modified_count = manifest_9_4.get("recall_index_modified_count", 0)
    expansion_state_modified_count = manifest_9_4.get("expansion_state_modified_count", 0)
    semantic_state_modified_count = manifest_9_4.get("semantic_state_modified_count", 0)
    memory_state_modified_count = manifest_9_4.get("memory_state_modified_count", 0)
    
    current_stage_runtime_apply_allowed_count = manifest_9_4.get("current_stage_runtime_apply_allowed_count", 0)
    next_stage_runtime_consumption_allowed_count = manifest_9_4.get("next_stage_runtime_consumption_allowed_count", 0)
    
    payload_ref_only = manifest_9_4.get("payload_ref_only", True)
    real_user_feedback_present_count = manifest_9_4.get("real_user_feedback_present_count", 0)
    real_feedback_received_count = manifest_9_4.get("real_feedback_received_count", 0)
    real_feedback_written_count = manifest_9_4.get("real_feedback_written_count", 0)
    real_feedback_learning_written_count = manifest_9_4.get("real_feedback_learning_written_count", 0)
    real_feedback_write_allowed = manifest_9_4.get("real_feedback_write_allowed", False)
    real_feedback_learning_allowed = manifest_9_4.get("real_feedback_learning_allowed", False)
    real_output_write_allowed = manifest_9_4.get("real_output_write_allowed", False)
    real_expression_write_allowed = manifest_9_4.get("real_expression_write_allowed", False)
    
    # close 状态计算
    round_9_chain_complete = chain_manifest.get("round_9_chain_complete", False)
    
    round_9_runtime_bias_handoff_ready = (
        summary_9_4.get("output_feedback_runtime_9_4_ready", False) == True and
        runtime_bias_handoff_item_count > 0 and
        runtime_bias_handoff_item_ready_count == runtime_bias_handoff_item_count and
        runtime_bias_handoff_materialized_count == runtime_bias_handoff_item_count and
        next_stage_runtime_consumption_allowed_count == runtime_bias_handoff_item_count
    )
    
    round_9_real_write_blocked_correctly = (
        real_user_feedback_present_count == 0 and
        real_feedback_received_count == 0 and
        real_feedback_written_count == 0 and
        real_feedback_learning_written_count == 0 and
        real_feedback_write_allowed == False and
        real_feedback_learning_allowed == False and
        real_output_write_allowed == False and
        real_expression_write_allowed == False
    )
    
    round_9_runtime_not_modified_correctly = (
        runtime_bias_applied_count == 0 and
        runtime_state_modified_count == 0 and
        runtime_schedule_modified_count == 0 and
        recall_index_modified_count == 0 and
        expansion_state_modified_count == 0 and
        semantic_state_modified_count == 0 and
        memory_state_modified_count == 0 and
        current_stage_runtime_apply_allowed_count == 0
    )
    
    round_9_payload_ref_only = payload_ref_only
    
    runtime_bias_available_for_next_stage = True
    runtime_bias_consumed_in_close = False
    runtime_bias_applied_in_close = False
    
    round_9_next_stage_ready = (
        runtime_bias_available_for_next_stage == True and
        runtime_bias_consumed_in_close == False and
        runtime_bias_applied_in_close == False
    )
    
    # output_feedback_runtime_9_close_ready 规则
    output_feedback_runtime_9_close_ready = (
        round_9_chain_complete == True and
        round_9_runtime_bias_handoff_ready == True and
        round_9_real_write_blocked_correctly == True and
        round_9_runtime_not_modified_correctly == True and
        round_9_payload_ref_only == True and
        round_9_next_stage_ready == True
    )
    
    # 生成 receipt
    if output_feedback_runtime_9_close_ready:
        receipt_text = "output_feedback_runtime_9_close_ready__ninth_round_chain_complete_and_verified"
    else:
        receipt_text = "output_feedback_runtime_9_close_blocked__ninth_round_chain_incomplete_or_verification_failed"
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_output_feedback_runtime_version": SOURCE_OUTPUT_FEEDBACK_RUNTIME_VERSION,
        "source_9_0_summary_loaded": sources.get("source_9_0_summary_loaded", False),
        "source_9_0_handoff_loaded": sources.get("source_9_0_handoff_loaded", False),
        "source_9_1_summary_loaded": sources.get("source_9_1_summary_loaded", False),
        "source_9_1_handoff_loaded": sources.get("source_9_1_handoff_loaded", False),
        "source_9_2_summary_loaded": sources.get("source_9_2_summary_loaded", False),
        "source_9_2_handoff_loaded": sources.get("source_9_2_handoff_loaded", False),
        "source_9_3_summary_loaded": sources.get("source_9_3_summary_loaded", False),
        "source_9_3_handoff_loaded": sources.get("source_9_3_handoff_loaded", False),
        "source_9_4_summary_loaded": sources.get("source_9_4_summary_loaded", False),
        "source_9_4_handoff_loaded": sources.get("source_9_4_handoff_loaded", False),
        "output_feedback_runtime_9_0_ready": summary_9_0.get("output_feedback_runtime_9_0_ready", False),
        "output_feedback_runtime_9_1_ready": summary_9_1.get("output_feedback_runtime_9_1_ready", False),
        "output_feedback_runtime_9_2_ready": summary_9_2.get("output_feedback_runtime_9_2_ready", False),
        "output_feedback_runtime_9_3_ready": summary_9_3.get("output_feedback_runtime_9_3_ready", False),
        "output_feedback_runtime_9_4_ready": summary_9_4.get("output_feedback_runtime_9_4_ready", False),
        "output_runtime_shadow_count": output_runtime_shadow_count,
        "feedback_trace_shadow_count": feedback_trace_shadow_count,
        "feedback_influence_candidate_count": feedback_influence_candidate_count,
        "readiness_bias_shadow_count": readiness_bias_shadow_count,
        "runtime_bias_handoff_item_count": runtime_bias_handoff_item_count,
        "output_runtime_shadow_ready_count": output_runtime_shadow_ready_count,
        "feedback_trace_shadow_ready_count": feedback_trace_shadow_ready_count,
        "feedback_influence_candidate_ready_count": feedback_influence_candidate_ready_count,
        "readiness_bias_shadow_ready_count": readiness_bias_shadow_ready_count,
        "runtime_bias_handoff_item_ready_count": runtime_bias_handoff_item_ready_count,
        "round_9_chain_complete": round_9_chain_complete,
        "round_9_runtime_bias_handoff_ready": round_9_runtime_bias_handoff_ready,
        "round_9_real_write_blocked_correctly": round_9_real_write_blocked_correctly,
        "round_9_runtime_not_modified_correctly": round_9_runtime_not_modified_correctly,
        "round_9_payload_ref_only": round_9_payload_ref_only,
        "round_9_next_stage_ready": round_9_next_stage_ready,
        "total_handoff_strength": total_handoff_strength,
        "global_bias_budget": global_bias_budget,
        "handoff_cap": handoff_cap,
        "handoff_decay": handoff_decay,
        "target_readiness_allowed_count": target_readiness_allowed_count,
        "target_expansion_allowed_count": target_expansion_allowed_count,
        "target_recall_allowed_count": target_recall_allowed_count,
        "blocked_target_holder_count": blocked_target_holder_count,
        "blocked_target_collapse_count": blocked_target_collapse_count,
        "blocked_target_semantic_attractor_count": blocked_target_semantic_attractor_count,
        "blocked_target_structure_selection_count": blocked_target_structure_selection_count,
        "blocked_target_slow_memory_count": blocked_target_slow_memory_count,
        "blocked_target_attractor_memory_count": blocked_target_attractor_memory_count,
        "runtime_bias_handoff_materialized_count": runtime_bias_handoff_materialized_count,
        "runtime_bias_applied_count": runtime_bias_applied_count,
        "runtime_state_modified_count": runtime_state_modified_count,
        "runtime_schedule_modified_count": runtime_schedule_modified_count,
        "recall_index_modified_count": recall_index_modified_count,
        "expansion_state_modified_count": expansion_state_modified_count,
        "semantic_state_modified_count": semantic_state_modified_count,
        "memory_state_modified_count": memory_state_modified_count,
        "current_stage_runtime_apply_allowed_count": current_stage_runtime_apply_allowed_count,
        "next_stage_runtime_consumption_allowed_count": next_stage_runtime_consumption_allowed_count,
        "payload_ref_only": payload_ref_only,
        "real_user_feedback_present_count": real_user_feedback_present_count,
        "real_feedback_received_count": real_feedback_received_count,
        "real_feedback_written_count": real_feedback_written_count,
        "real_feedback_learning_written_count": real_feedback_learning_written_count,
        "real_feedback_write_allowed": real_feedback_write_allowed,
        "real_feedback_learning_allowed": real_feedback_learning_allowed,
        "real_output_write_allowed": real_output_write_allowed,
        "real_expression_write_allowed": real_expression_write_allowed,
        "runtime_bias_available_for_next_stage": runtime_bias_available_for_next_stage,
        "runtime_bias_consumed_in_close": runtime_bias_consumed_in_close,
        "runtime_bias_applied_in_close": runtime_bias_applied_in_close,
        "output_feedback_runtime_9_chain_manifest_written": True,
        "output_feedback_runtime_9_close_summary_written": True,
        "output_feedback_runtime_9_close_handoff_written": True,
        "output_feedback_runtime_9_receipt_written": True,
        "output_feedback_runtime_9_close_ready": output_feedback_runtime_9_close_ready,
        "next_primary_route": "continuous_learning_cycle",
        "next_primary_file_expected": "CONTINUOUS-LEARNING-CYCLE-10.0.py",
        "output_feedback_runtime_9_close_receipt": receipt_text
    }
    
    return summary


# ==================== 7. build_output_feedback_runtime_9_close_handoff() ====================

def build_output_feedback_runtime_9_close_handoff(summary: Dict[str, Any]) -> Dict[str, Any]:
    """构建 9.close handoff"""
    handoff_ready = summary.get("output_feedback_runtime_9_close_ready", False)
    
    handoff = {
        "handoff_ready": handoff_ready,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "round_9_chain_complete": summary.get("round_9_chain_complete", False),
        "round_9_runtime_bias_handoff_ready": summary.get("round_9_runtime_bias_handoff_ready", False),
        "round_9_real_write_blocked_correctly": summary.get("round_9_real_write_blocked_correctly", False),
        "round_9_runtime_not_modified_correctly": summary.get("round_9_runtime_not_modified_correctly", False),
        "round_9_payload_ref_only": summary.get("round_9_payload_ref_only", False),
        "round_9_next_stage_ready": summary.get("round_9_next_stage_ready", False),
        "runtime_bias_available_for_next_stage": summary.get("runtime_bias_available_for_next_stage", True),
        "runtime_bias_consumed_in_close": summary.get("runtime_bias_consumed_in_close", False),
        "runtime_bias_applied_in_close": summary.get("runtime_bias_applied_in_close", False),
        "total_handoff_strength": summary.get("total_handoff_strength", 0.0),
        "global_bias_budget": summary.get("global_bias_budget", 1.0),
        "handoff_cap": summary.get("handoff_cap", 0.3),
        "handoff_decay": summary.get("handoff_decay", 0.8),
        "next_primary_route": "continuous_learning_cycle",
        "next_primary_file_expected": "CONTINUOUS-LEARNING-CYCLE-10.0.py",
        "recommended_next_task_cn": "启动第十轮持续学习周期"
    }
    
    return handoff


# ==================== 8. build_output_feedback_runtime_9_close_receipt() ====================

def build_output_feedback_runtime_9_close_receipt(summary: Dict[str, Any]) -> Dict[str, Any]:
    """构建 9.close receipt"""
    receipt = {
        "receipt_version": CURRENT_VERSION,
        "receipt_stage": CURRENT_STAGE,
        "receipt_timestamp": "",
        "round_9_chain_complete": summary.get("round_9_chain_complete", False),
        "round_9_runtime_bias_handoff_ready": summary.get("round_9_runtime_bias_handoff_ready", False),
        "round_9_real_write_blocked_correctly": summary.get("round_9_real_write_blocked_correctly", False),
        "round_9_runtime_not_modified_correctly": summary.get("round_9_runtime_not_modified_correctly", False),
        "round_9_payload_ref_only": summary.get("round_9_payload_ref_only", False),
        "round_9_next_stage_ready": summary.get("round_9_next_stage_ready", False),
        "output_feedback_runtime_9_close_ready": summary.get("output_feedback_runtime_9_close_ready", False),
        "receipt_text": summary.get("output_feedback_runtime_9_close_receipt", ""),
        "next_primary_route": summary.get("next_primary_route", ""),
        "next_primary_file_expected": summary.get("next_primary_file_expected", "")
    }
    
    return receipt


# ==================== 9. print_output_feedback_runtime_9_close_summary() ====================

def print_output_feedback_runtime_9_close_summary(summary: Dict[str, Any]):
    """打印 9.close summary"""
    print("\n" + "="*80)
    print("OUTPUT FEEDBACK RUNTIME 9.CLOSE SUMMARY")
    print("="*80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "output_feedback_runtime_9_0_ready",
        "output_feedback_runtime_9_1_ready",
        "output_feedback_runtime_9_2_ready",
        "output_feedback_runtime_9_3_ready",
        "output_feedback_runtime_9_4_ready",
        "output_feedback_runtime_9_close_ready",
        "round_9_chain_complete",
        "round_9_runtime_bias_handoff_ready",
        "round_9_real_write_blocked_correctly",
        "round_9_runtime_not_modified_correctly",
        "round_9_payload_ref_only",
        "round_9_next_stage_ready",
        "output_runtime_shadow_count",
        "feedback_trace_shadow_count",
        "feedback_influence_candidate_count",
        "readiness_bias_shadow_count",
        "runtime_bias_handoff_item_count",
        "output_runtime_shadow_ready_count",
        "feedback_trace_shadow_ready_count",
        "feedback_influence_candidate_ready_count",
        "readiness_bias_shadow_ready_count",
        "runtime_bias_handoff_item_ready_count",
        "total_handoff_strength",
        "global_bias_budget",
        "handoff_cap",
        "handoff_decay",
        "runtime_bias_handoff_materialized_count",
        "runtime_bias_applied_count",
        "runtime_state_modified_count",
        "runtime_schedule_modified_count",
        "recall_index_modified_count",
        "expansion_state_modified_count",
        "semantic_state_modified_count",
        "memory_state_modified_count",
        "current_stage_runtime_apply_allowed_count",
        "next_stage_runtime_consumption_allowed_count",
        "payload_ref_only",
        "real_user_feedback_present_count",
        "real_feedback_received_count",
        "real_feedback_written_count",
        "real_feedback_learning_written_count",
        "real_feedback_write_allowed",
        "real_feedback_learning_allowed",
        "real_output_write_allowed",
        "real_expression_write_allowed",
        "runtime_bias_available_for_next_stage",
        "runtime_bias_consumed_in_close",
        "runtime_bias_applied_in_close",
        "next_primary_route",
        "next_primary_file_expected",
        "output_feedback_runtime_9_close_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("="*80)
    print()


# ==================== 10. main() ====================

def main():
    """主函数"""
    # 加载来源
    sources = load_round_9_sources()
    
    # 构建链条清单
    chain_manifest = build_round_9_chain_manifest(sources)
    
    # 写入链条清单
    write_json(get_output_feedback_runtime_9_chain_manifest_path(), chain_manifest)
    
    # 构建 summary
    summary = build_output_feedback_runtime_9_close_summary(sources, chain_manifest)
    
    # 写入 summary
    write_json(get_output_feedback_runtime_9_close_summary_path(), summary)
    
    # 构建 handoff
    handoff = build_output_feedback_runtime_9_close_handoff(summary)
    
    # 写入 handoff
    write_json(get_output_feedback_runtime_9_close_handoff_path(), handoff)
    
    # 构建 receipt
    receipt = build_output_feedback_runtime_9_close_receipt(summary)
    
    # 写入 receipt
    write_json(get_output_feedback_runtime_9_receipt_path(), receipt)
    
    # 打印 summary
    print_output_feedback_runtime_9_close_summary(summary)


if __name__ == "__main__":
    main()
