#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONTINUOUS-LEARNING-CYCLE-10.close
持续学习预闭环收口
"""

import os
import json
from typing import List, Dict, Any

# ==================== 1. 版本与阶段 ====================

CURRENT_VERSION = "CONTINUOUS-LEARNING-CYCLE-10.close"
CURRENT_STAGE = "continuous_learning_cycle_close"
CURRENT_STAGE_CN = "持续学习预闭环收口"
SOURCE_CONTINUOUS_LEARNING_CYCLE_VERSION = "CONTINUOUS-LEARNING-CYCLE-10.4.1"


# ==================== 2. 路径 Helper ====================

def get_runtime_direct_root() -> str:
    """获取 runtime direct deepening 根目录"""
    base = os.path.dirname(os.path.abspath(__file__))
    checkpoints_dir = os.path.join(base, "checkpoints", "multi_shard_growth_1", "multi_11026", "runtime_direct_deepening")
    return checkpoints_dir


# 10.0 cycle paths (保留用于读取)
def get_continuous_learning_cycle_10_0_dir() -> str:
    """获取第十轮持续学习循环目录"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_10_0")
    os.makedirs(path, exist_ok=True)
    return path


def get_cycle_state_envelope_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_0_dir(), "cycle_state_envelope.json")

def get_cycle_bias_context_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_0_dir(), "cycle_bias_context.json")

def get_cycle_stage_registry_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_0_dir(), "cycle_stage_registry.json")

def get_next_batch_input_slot_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_0_dir(), "next_batch_input_slot.json")

def get_continuous_learning_cycle_10_0_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_0_dir(), "continuous_learning_cycle_10_0_summary.json")

def get_continuous_learning_cycle_10_0_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_0_dir(), "continuous_learning_cycle_10_0_handoff.json")

def get_continuous_learning_cycle_10_0_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_0_dir(), "continuous_learning_cycle_10_0_receipt.json")


# 10.1 cycle paths (保留用于读取)
def get_continuous_learning_cycle_10_1_dir() -> str:
    """获取第十轮持续学习循环 10.1 目录"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_10_1")
    os.makedirs(path, exist_ok=True)
    return path


def get_batch_input_records_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_1_dir(), "batch_input_records.jsonl")

def get_batch_input_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_1_dir(), "batch_input_manifest.json")

def get_batch_input_envelope_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_1_dir(), "batch_input_envelope.json")

def get_continuous_learning_cycle_10_1_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_1_dir(), "continuous_learning_cycle_10_1_summary.json")

def get_continuous_learning_cycle_10_1_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_1_dir(), "continuous_learning_cycle_10_1_handoff.json")

def get_continuous_learning_cycle_10_1_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_1_dir(), "continuous_learning_cycle_10_1_receipt.json")


# 10.2 cycle output paths
def get_continuous_learning_cycle_10_2_dir() -> str:
    """获取第十轮持续学习循环 10.2 目录"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_10_2")
    os.makedirs(path, exist_ok=True)
    return path


def get_batch_input_guard_schema_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_2_dir(), "batch_input_guard_schema.json")

def get_guarded_batch_records_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_2_dir(), "guarded_batch_records.jsonl")

def get_rejected_batch_records_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_2_dir(), "rejected_batch_records.jsonl")

def get_batch_input_guard_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_2_dir(), "batch_input_guard_manifest.json")

def get_continuous_learning_cycle_10_2_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_2_dir(), "continuous_learning_cycle_10_2_summary.json")

def get_continuous_learning_cycle_10_2_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_2_dir(), "continuous_learning_cycle_10_2_handoff.json")

def get_continuous_learning_cycle_10_2_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_2_dir(), "continuous_learning_cycle_10_2_receipt.json")


# 10.close cycle output paths
def get_continuous_learning_cycle_10_close_dir() -> str:
    """获取第十轮持续学习循环 close 目录"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_10_close")
    os.makedirs(path, exist_ok=True)
    return path


def get_continuous_learning_cycle_10_chain_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_close_dir(), "continuous_learning_cycle_10_chain_manifest.json")

def get_continuous_learning_cycle_10_close_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_close_dir(), "continuous_learning_cycle_10_close_summary.json")

def get_continuous_learning_cycle_10_close_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_close_dir(), "continuous_learning_cycle_10_close_handoff.json")

def get_continuous_learning_cycle_10_close_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_close_dir(), "continuous_learning_cycle_10_close_receipt.json")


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


def write_jsonl(path: str, rows: list):
    """写入 JSONL 文件，自动创建目录
    
    rows 为空列表时也创建空 jsonl 文件。
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')


# 10.3 cycle output paths
def get_continuous_learning_cycle_10_3_dir() -> str:
    """获取第十轮持续学习循环 10.3 目录"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_10_3")
    os.makedirs(path, exist_ok=True)
    return path


def get_incremental_stage_operator_registry_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_3_dir(), "incremental_stage_operator_registry.json")

def get_stage_operator_contracts_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_3_dir(), "stage_operator_contracts.json")

def get_stage_execution_plan_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_3_dir(), "stage_execution_plan.json")

def get_stage_operator_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_3_dir(), "stage_operator_manifest.json")

def get_continuous_learning_cycle_10_3_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_3_dir(), "continuous_learning_cycle_10_3_summary.json")

def get_continuous_learning_cycle_10_3_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_3_dir(), "continuous_learning_cycle_10_3_handoff.json")

def get_continuous_learning_cycle_10_3_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_3_dir(), "continuous_learning_cycle_10_3_receipt.json")

# 10.4 cycle output paths
def get_continuous_learning_cycle_10_4_dir() -> str:
    """获取第十轮持续学习循环 10.4 目录"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_10_4")
    os.makedirs(path, exist_ok=True)
    return path


def get_guarded_batch_intake_delta_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_4_dir(), "guarded_batch_intake_delta.json")

def get_compact_recall_readiness_delta_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_4_dir(), "compact_recall_readiness_delta.json")

def get_dynamics_consumption_delta_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_4_dir(), "dynamics_consumption_delta.json")

def get_semantic_consumption_delta_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_4_dir(), "semantic_consumption_delta.json")

def get_expression_output_shadow_delta_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_4_dir(), "expression_output_shadow_delta.json")

def get_feedback_light_bias_delta_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_4_dir(), "feedback_light_bias_delta.json")

def get_cycle_checkpoint_handoff_shadow_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_4_dir(), "cycle_checkpoint_handoff_shadow.json")

def get_cycle_shadow_run_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_4_dir(), "cycle_shadow_run_manifest.json")

def get_continuous_learning_cycle_10_4_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_4_dir(), "continuous_learning_cycle_10_4_summary.json")

def get_continuous_learning_cycle_10_4_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_4_dir(), "continuous_learning_cycle_10_4_handoff.json")

def get_continuous_learning_cycle_10_4_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_10_4_dir(), "continuous_learning_cycle_10_4_receipt.json")

# ==================== 4. load_continuous_learning_cycle_10_close_sources() ====================

def load_continuous_learning_cycle_10_close_sources() -> Dict[str, Any]:
    """加载第十轮持续学习循环 close 所需的所有来源"""
    sources = {}
    
    # 10.0 / 10.0.1 sources
    sources["source_10_0_summary_loaded"] = False
    summary_10_0 = read_json(get_continuous_learning_cycle_10_0_summary_path())
    if summary_10_0:
        sources["source_10_0_summary_loaded"] = True
        sources["summary_10_0"] = summary_10_0
    
    sources["source_10_0_handoff_loaded"] = False
    handoff_10_0 = read_json(get_continuous_learning_cycle_10_0_handoff_path())
    if handoff_10_0:
        sources["source_10_0_handoff_loaded"] = True
        sources["handoff_10_0"] = handoff_10_0
    
    sources["source_10_0_receipt_loaded"] = False
    receipt_10_0 = read_json(get_continuous_learning_cycle_10_0_receipt_path())
    if receipt_10_0:
        sources["source_10_0_receipt_loaded"] = True
        sources["receipt_10_0"] = receipt_10_0
    
    # 10.1 sources
    sources["source_10_1_summary_loaded"] = False
    summary_10_1 = read_json(get_continuous_learning_cycle_10_1_summary_path())
    if summary_10_1:
        sources["source_10_1_summary_loaded"] = True
        sources["summary_10_1"] = summary_10_1
    
    sources["source_10_1_handoff_loaded"] = False
    handoff_10_1 = read_json(get_continuous_learning_cycle_10_1_handoff_path())
    if handoff_10_1:
        sources["source_10_1_handoff_loaded"] = True
        sources["handoff_10_1"] = handoff_10_1
    
    sources["source_10_1_receipt_loaded"] = False
    receipt_10_1 = read_json(get_continuous_learning_cycle_10_1_receipt_path())
    if receipt_10_1:
        sources["source_10_1_receipt_loaded"] = True
        sources["receipt_10_1"] = receipt_10_1
    
    # 10.2 sources
    sources["source_10_2_summary_loaded"] = False
    summary_10_2 = read_json(get_continuous_learning_cycle_10_2_summary_path())
    if summary_10_2:
        sources["source_10_2_summary_loaded"] = True
        sources["summary_10_2"] = summary_10_2
    
    sources["source_10_2_handoff_loaded"] = False
    handoff_10_2 = read_json(get_continuous_learning_cycle_10_2_handoff_path())
    if handoff_10_2:
        sources["source_10_2_handoff_loaded"] = True
        sources["handoff_10_2"] = handoff_10_2
    
    sources["source_10_2_receipt_loaded"] = False
    receipt_10_2 = read_json(get_continuous_learning_cycle_10_2_receipt_path())
    if receipt_10_2:
        sources["source_10_2_receipt_loaded"] = True
        sources["receipt_10_2"] = receipt_10_2
    
    # 10.3 sources
    sources["source_10_3_summary_loaded"] = False
    summary_10_3 = read_json(get_continuous_learning_cycle_10_3_summary_path())
    if summary_10_3:
        sources["source_10_3_summary_loaded"] = True
        sources["summary_10_3"] = summary_10_3
    
    sources["source_10_3_handoff_loaded"] = False
    handoff_10_3 = read_json(get_continuous_learning_cycle_10_3_handoff_path())
    if handoff_10_3:
        sources["source_10_3_handoff_loaded"] = True
        sources["handoff_10_3"] = handoff_10_3
    
    sources["source_10_3_receipt_loaded"] = False
    receipt_10_3 = read_json(get_continuous_learning_cycle_10_3_receipt_path())
    if receipt_10_3:
        sources["source_10_3_receipt_loaded"] = True
        sources["receipt_10_3"] = receipt_10_3
    
    # 10.4 sources
    sources["source_10_4_summary_loaded"] = False
    summary_10_4 = read_json(get_continuous_learning_cycle_10_4_summary_path())
    if summary_10_4:
        sources["source_10_4_summary_loaded"] = True
        sources["summary_10_4"] = summary_10_4
    
    sources["source_10_4_handoff_loaded"] = False
    handoff_10_4 = read_json(get_continuous_learning_cycle_10_4_handoff_path())
    if handoff_10_4:
        sources["source_10_4_handoff_loaded"] = True
        sources["handoff_10_4"] = handoff_10_4
    
    sources["source_10_4_receipt_loaded"] = False
    receipt_10_4 = read_json(get_continuous_learning_cycle_10_4_receipt_path())
    if receipt_10_4:
        sources["source_10_4_receipt_loaded"] = True
        sources["receipt_10_4"] = receipt_10_4
    
    return sources


# ==================== 5. build_continuous_learning_cycle_10_chain_manifest() ====================

def build_continuous_learning_cycle_10_chain_manifest(sources: Dict[str, Any]) -> Dict[str, Any]:
    """生成 continuous_learning_cycle_10_chain_manifest"""
    summary_10_0 = sources.get("summary_10_0", {})
    summary_10_1 = sources.get("summary_10_1", {})
    summary_10_2 = sources.get("summary_10_2", {})
    summary_10_3 = sources.get("summary_10_3", {})
    summary_10_4 = sources.get("summary_10_4", {})
    
    segments = [
        {
            "segment_name": "cycle_entry",
            "source_version": "CONTINUOUS-LEARNING-CYCLE-10.0.1",
            "source_dir": "continuous_learning_cycle_10_0",
            "ready_field": "continuous_learning_cycle_10_0_ready",
            "ready_value": summary_10_0.get("continuous_learning_cycle_10_0_ready", False),
            "handoff_loaded": sources.get("source_10_0_handoff_loaded", False),
            "receipt_loaded": sources.get("source_10_0_receipt_loaded", False)
        },
        {
            "segment_name": "batch_input_envelope",
            "source_version": "CONTINUOUS-LEARNING-CYCLE-10.1",
            "source_dir": "continuous_learning_cycle_10_1",
            "ready_field": "continuous_learning_cycle_10_1_ready",
            "ready_value": summary_10_1.get("continuous_learning_cycle_10_1_ready", False),
            "handoff_loaded": sources.get("source_10_1_handoff_loaded", False),
            "receipt_loaded": sources.get("source_10_1_receipt_loaded", False)
        },
        {
            "segment_name": "batch_input_guard",
            "source_version": "CONTINUOUS-LEARNING-CYCLE-10.2",
            "source_dir": "continuous_learning_cycle_10_2",
            "ready_field": "continuous_learning_cycle_10_2_ready",
            "ready_value": summary_10_2.get("continuous_learning_cycle_10_2_ready", False),
            "handoff_loaded": sources.get("source_10_2_handoff_loaded", False),
            "receipt_loaded": sources.get("source_10_2_receipt_loaded", False)
        },
        {
            "segment_name": "incremental_stage_operator_registry",
            "source_version": "CONTINUOUS-LEARNING-CYCLE-10.3",
            "source_dir": "continuous_learning_cycle_10_3",
            "ready_field": "continuous_learning_cycle_10_3_ready",
            "ready_value": summary_10_3.get("continuous_learning_cycle_10_3_ready", False),
            "handoff_loaded": sources.get("source_10_3_handoff_loaded", False),
            "receipt_loaded": sources.get("source_10_3_receipt_loaded", False)
        },
        {
            "segment_name": "cycle_shadow_run",
            "source_version": "CONTINUOUS-LEARNING-CYCLE-10.4.1",
            "source_dir": "continuous_learning_cycle_10_4",
            "ready_field": "continuous_learning_cycle_10_4_ready",
            "ready_value": summary_10_4.get("continuous_learning_cycle_10_4_ready", False),
            "handoff_loaded": sources.get("source_10_4_handoff_loaded", False),
            "receipt_loaded": sources.get("source_10_4_receipt_loaded", False)
        }
    ]
    
    ready_segments = sum(1 for s in segments if s["ready_value"] and s["handoff_loaded"] and s["receipt_loaded"])
    chain_complete = (ready_segments == len(segments))
    
    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_continuous_learning_cycle_version": SOURCE_CONTINUOUS_LEARNING_CYCLE_VERSION,
        
        "continuous_learning_cycle_10_chain_manifest_ready": True,
        "chain_segment_count": len(segments),
        "chain_ready_segment_count": ready_segments,
        "round_10_chain_complete": chain_complete,
        
        "segments": segments
    }


# ==================== 6. build_continuous_learning_cycle_10_close_summary() ====================

def build_continuous_learning_cycle_10_close_summary() -> Dict[str, Any]:
    """构建第十轮持续学习循环 close summary"""
    sources = load_continuous_learning_cycle_10_close_sources()
    
    chain_manifest = build_continuous_learning_cycle_10_chain_manifest(sources)
    write_json(get_continuous_learning_cycle_10_chain_manifest_path(), chain_manifest)
    
    summary_10_0 = sources.get("summary_10_0", {})
    summary_10_1 = sources.get("summary_10_1", {})
    summary_10_2 = sources.get("summary_10_2", {})
    summary_10_3 = sources.get("summary_10_3", {})
    summary_10_4 = sources.get("summary_10_4", {})
    
    round_10_cycle_entry_ready = summary_10_0.get("continuous_learning_cycle_10_0_ready", False)
    round_10_batch_input_envelope_ready = summary_10_1.get("continuous_learning_cycle_10_1_ready", False)
    round_10_batch_input_guard_ready = summary_10_2.get("continuous_learning_cycle_10_2_ready", False)
    round_10_operator_registry_ready = summary_10_3.get("continuous_learning_cycle_10_3_ready", False)
    round_10_cycle_shadow_run_ready = summary_10_4.get("continuous_learning_cycle_10_4_ready", False)
    round_10_chain_manifest_ready = chain_manifest.get("continuous_learning_cycle_10_chain_manifest_ready", False)
    round_10_chain_complete = chain_manifest.get("round_10_chain_complete", False)
    
    runtime_bias_available_for_next_stage = summary_10_0.get("runtime_bias_available_for_next_stage", False)
    runtime_bias_consumed_by_cycle_context = summary_10_0.get("runtime_bias_consumed_by_cycle_context", False)
    runtime_bias_applied_to_core_count = summary_10_0.get("runtime_bias_applied_to_core_count", 0)
    
    batch_id = summary_10_1.get("batch_id", "") or summary_10_2.get("batch_id", "")
    batch_mode = summary_10_1.get("batch_mode", "") or summary_10_2.get("batch_mode", "")
    batch_loaded = summary_10_1.get("batch_loaded", False) or summary_10_2.get("batch_loaded", False)
    batch_record_count = summary_10_1.get("batch_record_count", 0) or summary_10_2.get("batch_record_count", 0)
    batch_payload_ref_only = summary_10_1.get("batch_payload_ref_only", False) or summary_10_2.get("batch_payload_ref_only", False)
    
    empty_batch_detected = summary_10_2.get("empty_batch_detected", False) or summary_10_4.get("empty_batch_detected", False)
    delta_record_total_count = summary_10_4.get("delta_record_total_count", 0)
    empty_batch_cycle_closed = (empty_batch_detected and round_10_chain_complete and delta_record_total_count == 0)
    real_batch_consumed_count = 0
    
    batch_input_guard_ready = summary_10_2.get("batch_input_guard_ready", False)
    guard_rule_count = summary_10_2.get("guard_rule_count", 0)
    guard_checked_record_count = summary_10_2.get("guard_checked_record_count", 0)
    guard_passed_record_count = summary_10_2.get("guard_passed_record_count", 0)
    guard_rejected_record_count = summary_10_2.get("guard_rejected_record_count", 0)
    
    operator_count = summary_10_4.get("operator_count", 0)
    contract_count = summary_10_3.get("contract_count", 0)
    planned_operator_count = summary_10_3.get("planned_operator_count", 0)
    shadow_operator_run_count = summary_10_4.get("shadow_operator_run_count", 0)
    real_operator_run_count = summary_10_4.get("real_operator_run_count", 0)
    delta_artifact_written_count = summary_10_4.get("delta_artifact_written_count", 0)
    
    cycle_bias_item_count = summary_10_4.get("cycle_bias_item_count", 0)
    feedback_bias_shadow_consumed = summary_10_4.get("feedback_bias_shadow_consumed", False)
    feedback_bias_applied_to_core_count = summary_10_4.get("feedback_bias_applied_to_core_count", 0)
    
    guarded_batch_intake_delta_ready = summary_10_4.get("guarded_batch_intake_delta_ready", False)
    compact_recall_readiness_delta_ready = summary_10_4.get("compact_recall_readiness_delta_ready", False)
    dynamics_consumption_delta_ready = summary_10_4.get("dynamics_consumption_delta_ready", False)
    semantic_consumption_delta_ready = summary_10_4.get("semantic_consumption_delta_ready", False)
    expression_output_shadow_delta_ready = summary_10_4.get("expression_output_shadow_delta_ready", False)
    feedback_light_bias_delta_ready = summary_10_4.get("feedback_light_bias_delta_ready", False)
    cycle_checkpoint_handoff_shadow_ready = summary_10_4.get("cycle_checkpoint_handoff_shadow_ready", False)
    
    core_runtime_modified_count = summary_10_4.get("core_runtime_modified_count", 0)
    core_memory_modified_count = summary_10_4.get("core_memory_modified_count", 0)
    semantic_memory_modified_count = summary_10_4.get("semantic_memory_modified_count", 0)
    recall_index_modified_count = summary_10_4.get("recall_index_modified_count", 0)
    expansion_state_modified_count = summary_10_4.get("expansion_state_modified_count", 0)
    
    continuous_learning_cycle_10_close_ready = (
        round_10_cycle_entry_ready == True and
        round_10_batch_input_envelope_ready == True and
        round_10_batch_input_guard_ready == True and
        round_10_operator_registry_ready == True and
        round_10_cycle_shadow_run_ready == True and
        round_10_chain_manifest_ready == True and
        round_10_chain_complete == True and
        runtime_bias_consumed_by_cycle_context == True and
        runtime_bias_applied_to_core_count == 0 and
        empty_batch_cycle_closed == True
    )
    
    receipt_text = "continuous_learning_cycle_10_close_ready__pre_close_complete" if continuous_learning_cycle_10_close_ready else "continuous_learning_cycle_10_close_blocked__pre_close_incomplete"
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_continuous_learning_cycle_version": SOURCE_CONTINUOUS_LEARNING_CYCLE_VERSION,
        
        "source_10_0_summary_loaded": sources.get("source_10_0_summary_loaded", False),
        "source_10_0_handoff_loaded": sources.get("source_10_0_handoff_loaded", False),
        "source_10_0_receipt_loaded": sources.get("source_10_0_receipt_loaded", False),
        "source_10_1_summary_loaded": sources.get("source_10_1_summary_loaded", False),
        "source_10_1_handoff_loaded": sources.get("source_10_1_handoff_loaded", False),
        "source_10_1_receipt_loaded": sources.get("source_10_1_receipt_loaded", False),
        "source_10_2_summary_loaded": sources.get("source_10_2_summary_loaded", False),
        "source_10_2_handoff_loaded": sources.get("source_10_2_handoff_loaded", False),
        "source_10_2_receipt_loaded": sources.get("source_10_2_receipt_loaded", False),
        "source_10_3_summary_loaded": sources.get("source_10_3_summary_loaded", False),
        "source_10_3_handoff_loaded": sources.get("source_10_3_handoff_loaded", False),
        "source_10_3_receipt_loaded": sources.get("source_10_3_receipt_loaded", False),
        "source_10_4_summary_loaded": sources.get("source_10_4_summary_loaded", False),
        "source_10_4_handoff_loaded": sources.get("source_10_4_handoff_loaded", False),
        "source_10_4_receipt_loaded": sources.get("source_10_4_receipt_loaded", False),
        
        "round_10_cycle_entry_ready": round_10_cycle_entry_ready,
        "round_10_batch_input_envelope_ready": round_10_batch_input_envelope_ready,
        "round_10_batch_input_guard_ready": round_10_batch_input_guard_ready,
        "round_10_operator_registry_ready": round_10_operator_registry_ready,
        "round_10_cycle_shadow_run_ready": round_10_cycle_shadow_run_ready,
        "round_10_chain_manifest_ready": round_10_chain_manifest_ready,
        "round_10_chain_complete": round_10_chain_complete,
        
        "runtime_bias_available_for_next_stage": runtime_bias_available_for_next_stage,
        "runtime_bias_consumed_by_cycle_context": runtime_bias_consumed_by_cycle_context,
        "runtime_bias_applied_to_core_count": runtime_bias_applied_to_core_count,
        
        "batch_id": batch_id,
        "batch_mode": batch_mode,
        "batch_loaded": batch_loaded,
        "batch_record_count": batch_record_count,
        "batch_payload_ref_only": batch_payload_ref_only,
        
        "empty_batch_detected": empty_batch_detected,
        "empty_batch_cycle_closed": empty_batch_cycle_closed,
        "real_batch_consumed_count": real_batch_consumed_count,
        
        "batch_input_guard_ready": batch_input_guard_ready,
        "guard_rule_count": guard_rule_count,
        "guard_checked_record_count": guard_checked_record_count,
        "guard_passed_record_count": guard_passed_record_count,
        "guard_rejected_record_count": guard_rejected_record_count,
        
        "operator_count": operator_count,
        "contract_count": contract_count,
        "planned_operator_count": planned_operator_count,
        "shadow_operator_run_count": shadow_operator_run_count,
        "real_operator_run_count": real_operator_run_count,
        "delta_artifact_written_count": delta_artifact_written_count,
        "delta_record_total_count": delta_record_total_count,
        
        "cycle_bias_item_count": cycle_bias_item_count,
        "feedback_bias_shadow_consumed": feedback_bias_shadow_consumed,
        "feedback_bias_applied_to_core_count": feedback_bias_applied_to_core_count,
        
        "guarded_batch_intake_delta_ready": guarded_batch_intake_delta_ready,
        "compact_recall_readiness_delta_ready": compact_recall_readiness_delta_ready,
        "dynamics_consumption_delta_ready": dynamics_consumption_delta_ready,
        "semantic_consumption_delta_ready": semantic_consumption_delta_ready,
        "expression_output_shadow_delta_ready": expression_output_shadow_delta_ready,
        "feedback_light_bias_delta_ready": feedback_light_bias_delta_ready,
        "cycle_checkpoint_handoff_shadow_ready": cycle_checkpoint_handoff_shadow_ready,
        
        "core_runtime_modified_count": core_runtime_modified_count,
        "core_memory_modified_count": core_memory_modified_count,
        "semantic_memory_modified_count": semantic_memory_modified_count,
        "recall_index_modified_count": recall_index_modified_count,
        "expansion_state_modified_count": expansion_state_modified_count,
        
        "continuous_learning_cycle_10_chain_manifest_written": True,
        "continuous_learning_cycle_10_close_summary_written": True,
        "continuous_learning_cycle_10_close_handoff_written": True,
        "continuous_learning_cycle_10_close_receipt_written": True,
        
        "continuous_learning_cycle_10_close_ready": continuous_learning_cycle_10_close_ready,
        
        "next_primary_route": "continuous_learning_cycle_11.0",
        "next_primary_file_expected": "CONTINUOUS-LEARNING-CYCLE-11.0.py",
        "continuous_learning_cycle_10_close_receipt": receipt_text
    }
    
    write_json(get_continuous_learning_cycle_10_close_summary_path(), summary)
    write_json(get_continuous_learning_cycle_10_close_handoff_path(), build_continuous_learning_cycle_10_close_handoff(summary))
    write_json(get_continuous_learning_cycle_10_close_receipt_path(), build_continuous_learning_cycle_10_close_receipt(summary))
    
    return summary


# ==================== 7. build_continuous_learning_cycle_10_close_handoff() ====================

def build_continuous_learning_cycle_10_close_handoff(summary: Dict[str, Any]) -> Dict[str, Any]:
    """构建 10.close handoff"""
    return {
        "handoff_ready": summary.get("continuous_learning_cycle_10_close_ready", False),
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_continuous_learning_cycle_version": SOURCE_CONTINUOUS_LEARNING_CYCLE_VERSION,
        
        "round_10_chain_complete": summary.get("round_10_chain_complete", False),
        "empty_batch_cycle_closed": summary.get("empty_batch_cycle_closed", False),
        
        "runtime_bias_consumed_by_cycle_context": summary.get("runtime_bias_consumed_by_cycle_context", False),
        "runtime_bias_applied_to_core_count": summary.get("runtime_bias_applied_to_core_count", 0),
        
        "next_primary_route": summary.get("next_primary_route", ""),
        "next_primary_file_expected": summary.get("next_primary_file_expected", ""),
        "recommended_next_task_cn": "启动第十一轮持续学习循环，进入新一轮次的语料摄入与消化闭环"
    }


# ==================== 8. build_continuous_learning_cycle_10_close_receipt() ====================

def build_continuous_learning_cycle_10_close_receipt(summary: Dict[str, Any]) -> Dict[str, Any]:
    """构建 10.close receipt"""
    ready = summary.get("continuous_learning_cycle_10_close_ready", False)
    return {
        "receipt_version": CURRENT_VERSION,
        "receipt_stage": CURRENT_STAGE,
        "continuous_learning_cycle_10_close_ready": ready,
        "round_10_chain_complete": summary.get("round_10_chain_complete", False),
        "empty_batch_cycle_closed": summary.get("empty_batch_cycle_closed", False),
        "next_primary_route": summary.get("next_primary_route", ""),
        "next_primary_file_expected": summary.get("next_primary_file_expected", ""),
        "receipt_text": "continuous_learning_cycle_10_close_ready__pre_close_complete" if ready else "continuous_learning_cycle_10_close_blocked__pre_close_incomplete"
    }


# ==================== 9. print_continuous_learning_cycle_10_close_summary() ====================

def print_continuous_learning_cycle_10_close_summary(summary: Dict[str, Any]):
    """打印 10.close summary"""
    print("\n" + "="*80)
    print("CONTINUOUS LEARNING CYCLE 10.close SUMMARY")
    print("="*80)
    
    field_order = [
        "current_version", "current_stage", "current_stage_cn",
        "source_10_0_summary_loaded", "source_10_0_handoff_loaded", "source_10_0_receipt_loaded",
        "source_10_1_summary_loaded", "source_10_1_handoff_loaded", "source_10_1_receipt_loaded",
        "source_10_2_summary_loaded", "source_10_2_handoff_loaded", "source_10_2_receipt_loaded",
        "source_10_3_summary_loaded", "source_10_3_handoff_loaded", "source_10_3_receipt_loaded",
        "source_10_4_summary_loaded", "source_10_4_handoff_loaded", "source_10_4_receipt_loaded",
        "round_10_cycle_entry_ready", "round_10_batch_input_envelope_ready", "round_10_batch_input_guard_ready",
        "round_10_operator_registry_ready", "round_10_cycle_shadow_run_ready",
        "round_10_chain_manifest_ready", "round_10_chain_complete",
        "runtime_bias_available_for_next_stage", "runtime_bias_consumed_by_cycle_context", "runtime_bias_applied_to_core_count",
        "batch_id", "batch_mode", "batch_loaded", "batch_record_count", "batch_payload_ref_only",
        "empty_batch_detected", "empty_batch_cycle_closed", "real_batch_consumed_count",
        "batch_input_guard_ready", "guard_rule_count", "guard_checked_record_count", "guard_passed_record_count", "guard_rejected_record_count",
        "operator_count", "contract_count", "planned_operator_count", "shadow_operator_run_count", "real_operator_run_count",
        "delta_artifact_written_count", "delta_record_total_count",
        "cycle_bias_item_count", "feedback_bias_shadow_consumed", "feedback_bias_applied_to_core_count",
        "guarded_batch_intake_delta_ready", "compact_recall_readiness_delta_ready", "dynamics_consumption_delta_ready",
        "semantic_consumption_delta_ready", "expression_output_shadow_delta_ready", "feedback_light_bias_delta_ready",
        "cycle_checkpoint_handoff_shadow_ready",
        "core_runtime_modified_count", "core_memory_modified_count", "semantic_memory_modified_count",
        "recall_index_modified_count", "expansion_state_modified_count",
        "continuous_learning_cycle_10_close_ready", "next_primary_route", "next_primary_file_expected",
        "continuous_learning_cycle_10_close_receipt"
    ]
    
    for field in field_order:
        print(f"{field}: {summary.get(field, 'N/A')}")
    print("="*80)


# ==================== 10. main() ====================

def main():
    """主函数"""
    summary = build_continuous_learning_cycle_10_close_summary()
    print_continuous_learning_cycle_10_close_summary(summary)


if __name__ == "__main__":
    main()
