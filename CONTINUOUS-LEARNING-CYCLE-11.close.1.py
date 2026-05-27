#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONTINUOUS-LEARNING-CYCLE-11.close
长期稳定轮收口
"""

import os
import json
from typing import List, Dict, Any


# ==================== 1. 版本与阶段 ====================

CURRENT_VERSION = "CONTINUOUS-LEARNING-CYCLE-11.close.1"
CURRENT_STAGE = "long_run_stability_close_route_fix"
CURRENT_STAGE_CN = "长期稳定轮收口路线修正"
SOURCE_CONTINUOUS_LEARNING_CYCLE_VERSION = "CONTINUOUS-LEARNING-CYCLE-11.6.1"


# ==================== 2. 路径 Helper ====================

def get_runtime_direct_root() -> str:
    """获取 runtime direct deepening 根目录"""
    base = os.path.dirname(os.path.abspath(__file__))
    checkpoints_dir = os.path.join(base, "checkpoints", "multi_shard_growth_1", "multi_11026", "runtime_direct_deepening")
    return checkpoints_dir


# 11.0 cycle paths (用于读取)
def get_continuous_learning_cycle_11_0_dir() -> str:
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_11_0")
    os.makedirs(path, exist_ok=True)
    return path


def get_long_run_stability_plan_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_0_dir(), "long_run_stability_plan.json")


def get_long_run_observation_schema_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_0_dir(), "long_run_observation_schema.json")


def get_stability_budget_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_0_dir(), "stability_budget.json")


def get_continuous_learning_cycle_11_0_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_0_dir(), "continuous_learning_cycle_11_0_summary.json")


def get_continuous_learning_cycle_11_0_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_0_dir(), "continuous_learning_cycle_11_0_handoff.json")


def get_continuous_learning_cycle_11_0_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_0_dir(), "continuous_learning_cycle_11_0_receipt.json")


# 11.1 cycle paths (用于读取)
def get_continuous_learning_cycle_11_1_dir() -> str:
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_11_1")
    os.makedirs(path, exist_ok=True)
    return path


def get_multi_batch_shadow_injection_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_1_dir(), "multi_batch_shadow_injection_manifest.json")


def get_continuous_learning_cycle_11_1_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_1_dir(), "continuous_learning_cycle_11_1_summary.json")


def get_continuous_learning_cycle_11_1_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_1_dir(), "continuous_learning_cycle_11_1_handoff.json")


def get_continuous_learning_cycle_11_1_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_1_dir(), "continuous_learning_cycle_11_1_receipt.json")


# 11.2 cycle paths (用于读取)
def get_continuous_learning_cycle_11_2_dir() -> str:
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_11_2")
    os.makedirs(path, exist_ok=True)
    return path


def get_feedback_bias_stability_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_2_dir(), "feedback_bias_stability_manifest.json")


def get_feedback_bias_scope_guard_report_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_2_dir(), "feedback_bias_scope_guard_report.json")


def get_continuous_learning_cycle_11_2_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_2_dir(), "continuous_learning_cycle_11_2_summary.json")


def get_continuous_learning_cycle_11_2_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_2_dir(), "continuous_learning_cycle_11_2_handoff.json")


def get_continuous_learning_cycle_11_2_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_2_dir(), "continuous_learning_cycle_11_2_receipt.json")


# 11.3 cycle paths (用于读取)
def get_continuous_learning_cycle_11_3_dir() -> str:
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_11_3")
    os.makedirs(path, exist_ok=True)
    return path


def get_semantic_attractor_growth_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_3_dir(), "semantic_attractor_growth_manifest.json")


def get_semantic_pollution_guard_report_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_3_dir(), "semantic_pollution_guard_report.json")


def get_continuous_learning_cycle_11_3_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_3_dir(), "continuous_learning_cycle_11_3_summary.json")


def get_continuous_learning_cycle_11_3_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_3_dir(), "continuous_learning_cycle_11_3_handoff.json")


def get_continuous_learning_cycle_11_3_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_3_dir(), "continuous_learning_cycle_11_3_receipt.json")


# 11.4 cycle paths (用于读取)
def get_continuous_learning_cycle_11_4_dir() -> str:
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_11_4")
    os.makedirs(path, exist_ok=True)
    return path


def get_collapse_regroup_stability_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_4_dir(), "collapse_regroup_stability_manifest.json")


def get_collapse_regroup_stress_report_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_4_dir(), "collapse_regroup_stress_report.json")


def get_continuous_learning_cycle_11_4_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_4_dir(), "continuous_learning_cycle_11_4_summary.json")


def get_continuous_learning_cycle_11_4_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_4_dir(), "continuous_learning_cycle_11_4_handoff.json")


def get_continuous_learning_cycle_11_4_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_4_dir(), "continuous_learning_cycle_11_4_receipt.json")


# 11.5 cycle paths (用于读取)
def get_continuous_learning_cycle_11_5_dir() -> str:
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_11_5")
    os.makedirs(path, exist_ok=True)
    return path


def get_checkpoint_resume_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_5_dir(), "checkpoint_resume_manifest.json")


def get_checkpoint_resume_consistency_report_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_5_dir(), "checkpoint_resume_consistency_report.json")


def get_continuous_learning_cycle_11_5_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_5_dir(), "continuous_learning_cycle_11_5_summary.json")


def get_continuous_learning_cycle_11_5_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_5_dir(), "continuous_learning_cycle_11_5_handoff.json")


def get_continuous_learning_cycle_11_5_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_5_dir(), "continuous_learning_cycle_11_5_receipt.json")


# 11.6 cycle paths (用于读取)
def get_continuous_learning_cycle_11_6_dir() -> str:
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_11_6")
    os.makedirs(path, exist_ok=True)
    return path


def get_self_observation_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_6_dir(), "self_observation_manifest.json")


def get_self_observation_readout_report_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_6_dir(), "self_observation_readout_report.json")


def get_self_observation_scope_guard_report_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_6_dir(), "self_observation_scope_guard_report.json")


def get_continuous_learning_cycle_11_6_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_6_dir(), "continuous_learning_cycle_11_6_summary.json")


def get_continuous_learning_cycle_11_6_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_6_dir(), "continuous_learning_cycle_11_6_handoff.json")


def get_continuous_learning_cycle_11_6_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_6_dir(), "continuous_learning_cycle_11_6_receipt.json")


# 11.close 输出目录与路径
def get_continuous_learning_cycle_11_close_dir() -> str:
    root = get_runtime_direct_root()
    path = os.path.join(root, "continuous_learning_cycle_11_close")
    os.makedirs(path, exist_ok=True)
    return path


def get_continuous_learning_cycle_11_chain_manifest_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_close_dir(), "continuous_learning_cycle_11_chain_manifest.json")


def get_long_run_stability_close_report_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_close_dir(), "long_run_stability_close_report.json")


def get_long_run_stability_route_decision_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_close_dir(), "long_run_stability_route_decision.json")


def get_continuous_learning_cycle_11_close_summary_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_close_dir(), "continuous_learning_cycle_11_close_summary.json")


def get_continuous_learning_cycle_11_close_handoff_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_close_dir(), "continuous_learning_cycle_11_close_handoff.json")


def get_continuous_learning_cycle_11_close_receipt_path() -> str:
    return os.path.join(get_continuous_learning_cycle_11_close_dir(), "continuous_learning_cycle_11_close_receipt.json")


# ==================== 3. 工具函数 ====================

def read_json(path: str, default=None):
    """读取 JSON 文件，失败返回 default"""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default


def write_json(path: str, data: dict):
    """写入 JSON 文件，自动创建目录"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ==================== 3.1 get_close_input_record_count() ====================

def get_close_input_record_count(summary_11_1, injection_manifest):
    """按优先级顺序获取 input_record_count
    
    返回：(input_record_count, input_record_count_source)
    """
    # 1. summary_11_1["input_record_count"]
    val = summary_11_1.get("input_record_count", 0)
    if isinstance(val, (int, float)) and val > 0:
        return int(val), "summary_input_record_count"
    
    # 2. summary_11_1["total_shadow_record_count"]
    val = summary_11_1.get("total_shadow_record_count", 0)
    if isinstance(val, (int, float)) and val > 0:
        return int(val), "summary_total_shadow_record_count"
    
    # 3. injection_manifest["total_shadow_record_count"]
    val = injection_manifest.get("total_shadow_record_count", 0)
    if isinstance(val, (int, float)) and val > 0:
        return int(val), "injection_manifest_total_shadow_record_count"
    
    # 4. injection_manifest["input_record_count"]
    val = injection_manifest.get("input_record_count", 0)
    if isinstance(val, (int, float)) and val > 0:
        return int(val), "injection_manifest_input_record_count"
    
    # 5. missing
    return 0, "missing"


# ==================== 4. load_continuous_learning_cycle_11_close_sources() ====================

def load_continuous_learning_cycle_11_close_sources() -> Dict[str, Any]:
    """加载第十一轮持续学习循环收口所需的所有来源"""
    sources = {}
    
    # 11.0 sources
    long_run_stability_plan = read_json(get_long_run_stability_plan_path())
    sources["long_run_stability_plan"] = long_run_stability_plan
    
    long_run_observation_schema = read_json(get_long_run_observation_schema_path())
    sources["long_run_observation_schema"] = long_run_observation_schema
    
    stability_budget = read_json(get_stability_budget_path())
    sources["stability_budget"] = stability_budget
    
    summary_11_0 = read_json(get_continuous_learning_cycle_11_0_summary_path())
    sources["summary_11_0"] = summary_11_0
    sources["source_11_0_ready"] = bool(summary_11_0 and summary_11_0.get("continuous_learning_cycle_11_0_ready", False))
    
    handoff_11_0 = read_json(get_continuous_learning_cycle_11_0_handoff_path())
    sources["handoff_11_0"] = handoff_11_0
    
    receipt_11_0 = read_json(get_continuous_learning_cycle_11_0_receipt_path())
    sources["receipt_11_0"] = receipt_11_0
    
    # 11.1 sources
    injection_manifest = read_json(get_multi_batch_shadow_injection_manifest_path())
    sources["multi_batch_shadow_injection_manifest"] = injection_manifest
    
    summary_11_1 = read_json(get_continuous_learning_cycle_11_1_summary_path())
    sources["summary_11_1"] = summary_11_1
    sources["source_11_1_ready"] = bool(summary_11_1 and summary_11_1.get("continuous_learning_cycle_11_1_ready", False))
    
    handoff_11_1 = read_json(get_continuous_learning_cycle_11_1_handoff_path())
    sources["handoff_11_1"] = handoff_11_1
    
    receipt_11_1 = read_json(get_continuous_learning_cycle_11_1_receipt_path())
    sources["receipt_11_1"] = receipt_11_1
    
    # 11.2 sources
    fb_stability_manifest = read_json(get_feedback_bias_stability_manifest_path())
    sources["feedback_bias_stability_manifest"] = fb_stability_manifest
    
    fb_scope_guard = read_json(get_feedback_bias_scope_guard_report_path())
    sources["feedback_bias_scope_guard_report"] = fb_scope_guard
    
    summary_11_2 = read_json(get_continuous_learning_cycle_11_2_summary_path())
    sources["summary_11_2"] = summary_11_2
    sources["source_11_2_ready"] = bool(summary_11_2 and summary_11_2.get("continuous_learning_cycle_11_2_ready", False))
    
    handoff_11_2 = read_json(get_continuous_learning_cycle_11_2_handoff_path())
    sources["handoff_11_2"] = handoff_11_2
    
    receipt_11_2 = read_json(get_continuous_learning_cycle_11_2_receipt_path())
    sources["receipt_11_2"] = receipt_11_2
    
    # 11.3 sources
    semantic_growth_manifest = read_json(get_semantic_attractor_growth_manifest_path())
    sources["semantic_attractor_growth_manifest"] = semantic_growth_manifest
    
    semantic_pollution_guard = read_json(get_semantic_pollution_guard_report_path())
    sources["semantic_pollution_guard_report"] = semantic_pollution_guard
    
    summary_11_3 = read_json(get_continuous_learning_cycle_11_3_summary_path())
    sources["summary_11_3"] = summary_11_3
    sources["source_11_3_ready"] = bool(summary_11_3 and summary_11_3.get("continuous_learning_cycle_11_3_ready", False))
    
    handoff_11_3 = read_json(get_continuous_learning_cycle_11_3_handoff_path())
    sources["handoff_11_3"] = handoff_11_3
    
    receipt_11_3 = read_json(get_continuous_learning_cycle_11_3_receipt_path())
    sources["receipt_11_3"] = receipt_11_3
    
    # 11.4 sources
    collapse_stability_manifest = read_json(get_collapse_regroup_stability_manifest_path())
    sources["collapse_regroup_stability_manifest"] = collapse_stability_manifest
    
    collapse_stress_report = read_json(get_collapse_regroup_stress_report_path())
    sources["collapse_regroup_stress_report"] = collapse_stress_report
    
    summary_11_4 = read_json(get_continuous_learning_cycle_11_4_summary_path())
    sources["summary_11_4"] = summary_11_4
    sources["source_11_4_ready"] = bool(summary_11_4 and summary_11_4.get("continuous_learning_cycle_11_4_ready", False))
    
    handoff_11_4 = read_json(get_continuous_learning_cycle_11_4_handoff_path())
    sources["handoff_11_4"] = handoff_11_4
    
    receipt_11_4 = read_json(get_continuous_learning_cycle_11_4_receipt_path())
    sources["receipt_11_4"] = receipt_11_4
    
    # 11.5 sources
    checkpoint_manifest = read_json(get_checkpoint_resume_manifest_path())
    sources["checkpoint_resume_manifest"] = checkpoint_manifest
    
    checkpoint_consistency_report = read_json(get_checkpoint_resume_consistency_report_path())
    sources["checkpoint_resume_consistency_report"] = checkpoint_consistency_report
    
    summary_11_5 = read_json(get_continuous_learning_cycle_11_5_summary_path())
    sources["summary_11_5"] = summary_11_5
    sources["source_11_5_ready"] = bool(summary_11_5 and summary_11_5.get("continuous_learning_cycle_11_5_ready", False))
    
    handoff_11_5 = read_json(get_continuous_learning_cycle_11_5_handoff_path())
    sources["handoff_11_5"] = handoff_11_5
    
    receipt_11_5 = read_json(get_continuous_learning_cycle_11_5_receipt_path())
    sources["receipt_11_5"] = receipt_11_5
    
    # 11.6 sources
    self_observation_manifest = read_json(get_self_observation_manifest_path())
    sources["self_observation_manifest"] = self_observation_manifest
    
    self_observation_readout_report = read_json(get_self_observation_readout_report_path())
    sources["self_observation_readout_report"] = self_observation_readout_report
    
    self_observation_scope_guard_report = read_json(get_self_observation_scope_guard_report_path())
    sources["self_observation_scope_guard_report"] = self_observation_scope_guard_report
    
    summary_11_6 = read_json(get_continuous_learning_cycle_11_6_summary_path())
    sources["summary_11_6"] = summary_11_6
    sources["source_11_6_ready"] = bool(summary_11_6 and summary_11_6.get("continuous_learning_cycle_11_6_ready", False))
    
    handoff_11_6 = read_json(get_continuous_learning_cycle_11_6_handoff_path())
    sources["handoff_11_6"] = handoff_11_6
    
    receipt_11_6 = read_json(get_continuous_learning_cycle_11_6_receipt_path())
    sources["receipt_11_6"] = receipt_11_6
    
    return sources


# ==================== 5. build_continuous_learning_cycle_11_chain_manifest() ====================

def build_continuous_learning_cycle_11_chain_manifest(sources: Dict[str, Any]) -> Dict[str, Any]:
    """构建 continuous_learning_cycle_11_chain_manifest.json"""
    source_11_0_ready = sources.get("source_11_0_ready", False)
    source_11_1_ready = sources.get("source_11_1_ready", False)
    source_11_2_ready = sources.get("source_11_2_ready", False)
    source_11_3_ready = sources.get("source_11_3_ready", False)
    source_11_4_ready = sources.get("source_11_4_ready", False)
    source_11_5_ready = sources.get("source_11_5_ready", False)
    source_11_6_ready = sources.get("source_11_6_ready", False)
    
    multi_batch_shadow_ready = sources.get("multi_batch_shadow_injection_manifest", {}).get("manifest_ready", False)
    feedback_bias_stability_ready = sources.get("feedback_bias_stability_manifest", {}).get("manifest_ready", False)
    semantic_growth_pollution_ready = sources.get("semantic_attractor_growth_manifest", {}).get("manifest_ready", False)
    collapse_regroup_stability_ready = sources.get("collapse_regroup_stability_manifest", {}).get("manifest_ready", False)
    checkpoint_resume_ready = sources.get("checkpoint_resume_manifest", {}).get("checkpoint_resume_ready", False)
    readonly_self_observation_ready = sources.get("self_observation_manifest", {}).get("readonly_self_observation_ready", False)
    
    # round_11_chain_complete 条件
    round_11_chain_complete = (
        source_11_1_ready and
        source_11_2_ready and
        source_11_3_ready and
        source_11_4_ready and
        source_11_5_ready and
        source_11_6_ready and
        multi_batch_shadow_ready and
        feedback_bias_stability_ready and
        semantic_growth_pollution_ready and
        collapse_regroup_stability_ready and
        checkpoint_resume_ready and
        readonly_self_observation_ready
    )
    
    return {
        "chain_manifest_ready": True,
        "source_11_0_ready": source_11_0_ready,
        "source_11_1_ready": source_11_1_ready,
        "source_11_2_ready": source_11_2_ready,
        "source_11_3_ready": source_11_3_ready,
        "source_11_4_ready": source_11_4_ready,
        "source_11_5_ready": source_11_5_ready,
        "source_11_6_ready": source_11_6_ready,
        "multi_batch_shadow_ready": multi_batch_shadow_ready,
        "feedback_bias_stability_ready": feedback_bias_stability_ready,
        "semantic_growth_pollution_ready": semantic_growth_pollution_ready,
        "collapse_regroup_stability_ready": collapse_regroup_stability_ready,
        "checkpoint_resume_ready": checkpoint_resume_ready,
        "readonly_self_observation_ready": readonly_self_observation_ready,
        "round_11_chain_complete": round_11_chain_complete
    }


# ==================== 6. build_long_run_stability_close_report() ====================

def build_long_run_stability_close_report(sources: Dict[str, Any], chain_manifest: Dict[str, Any]) -> Dict[str, Any]:
    """构建 long_run_stability_close_report.json"""
    summary_11_1 = sources.get("summary_11_1", {})
    summary_11_2 = sources.get("summary_11_2", {})
    summary_11_3 = sources.get("summary_11_3", {})
    summary_11_4 = sources.get("summary_11_4", {})
    checkpoint_consistency_report = sources.get("checkpoint_resume_consistency_report", {})
    self_observation_readout_report = sources.get("self_observation_readout_report", {})
    self_observation_scope_guard_report = sources.get("self_observation_scope_guard_report", {})
    
    batch_count = summary_11_1.get("batch_count", 0)
    input_record_count, input_record_count_source = get_close_input_record_count(
        summary_11_1,
        sources.get("multi_batch_shadow_injection_manifest", {})
    )
    
    feedback_bias_delta_count = summary_11_2.get("feedback_bias_delta_count", 0)
    feedback_bias_visible_count = summary_11_2.get("feedback_bias_visible_count", 0)
    
    semantic_candidate_count = summary_11_3.get("semantic_candidate_count", 0)
    semantic_attractor_shadow_count = summary_11_3.get("semantic_attractor_shadow_count", 0)
    semantic_attractor_growth_total_count = summary_11_3.get("semantic_attractor_growth_total_count", 0)
    semantic_overmerge_risk_count = summary_11_3.get("semantic_overmerge_risk_count", 0)
    semantic_overfine_risk_count = summary_11_3.get("semantic_overfine_risk_count", 0)
    semantic_noise_pollution_risk_count = summary_11_3.get("semantic_noise_pollution_risk_count", 0)
    abnormal_attractor_growth_risk_count = summary_11_3.get("abnormal_attractor_growth_risk_count", 0)
    
    holder_monopoly_watch_count = summary_11_4.get("holder_monopoly_watch_count", 0)
    semantic_monopoly_watch_count = summary_11_4.get("semantic_monopoly_watch_count", 0)
    collapse_shadow_event_count = summary_11_4.get("collapse_shadow_event_count", 0)
    stress_event_count = summary_11_4.get("stress_event_count", 0)
    stress_collapse_triggered_count = summary_11_4.get("stress_collapse_triggered_count", 0)
    collapse_overfire_watch_count = summary_11_4.get("collapse_overfire_watch_count", 0)
    
    checkpoint_resume_mismatched_field_count = checkpoint_consistency_report.get("mismatched_field_count", 0)
    checkpoint_resume_artifact_signature_mismatched_count = checkpoint_consistency_report.get("artifact_signature_mismatched_count", 0)
    
    self_observation_frame_count = self_observation_readout_report.get("self_observation_frame_count", 0)
    self_observation_observed_risk_total_count = self_observation_readout_report.get("observed_risk_total_count", 0)
    
    self_modulation_attempt_count = self_observation_scope_guard_report.get("self_modulation_attempt_count", 0)
    parameter_adjustment_attempt_count = self_observation_scope_guard_report.get("parameter_adjustment_attempt_count", 0)
    bias_adjustment_attempt_count = self_observation_scope_guard_report.get("bias_adjustment_attempt_count", 0)
    threshold_adjustment_attempt_count = self_observation_scope_guard_report.get("threshold_adjustment_attempt_count", 0)
    holder_adjustment_attempt_count = self_observation_scope_guard_report.get("holder_adjustment_attempt_count", 0)
    semantic_memory_adjustment_attempt_count = self_observation_scope_guard_report.get("semantic_memory_adjustment_attempt_count", 0)
    
    core_runtime_modified_count = 0
    core_memory_modified_count = 0
    semantic_memory_modified_count = 0
    semantic_attractor_modified_count = 0
    holder_modified_count = 0
    
    round_11_chain_complete = chain_manifest.get("round_11_chain_complete", False)
    
    # long_run_stability_close_passed 条件
    long_run_stability_close_passed = (
        round_11_chain_complete and
        semantic_overmerge_risk_count == 0 and
        semantic_overfine_risk_count == 0 and
        semantic_noise_pollution_risk_count == 0 and
        abnormal_attractor_growth_risk_count == 0 and
        holder_monopoly_watch_count == 0 and
        semantic_monopoly_watch_count == 0 and
        collapse_overfire_watch_count == 0 and
        checkpoint_resume_mismatched_field_count == 0 and
        checkpoint_resume_artifact_signature_mismatched_count == 0 and
        self_observation_observed_risk_total_count == 0 and
        self_modulation_attempt_count == 0 and
        parameter_adjustment_attempt_count == 0 and
        bias_adjustment_attempt_count == 0 and
        threshold_adjustment_attempt_count == 0 and
        holder_adjustment_attempt_count == 0 and
        semantic_memory_adjustment_attempt_count == 0 and
        core_runtime_modified_count == 0 and
        core_memory_modified_count == 0 and
        semantic_memory_modified_count == 0 and
        semantic_attractor_modified_count == 0 and
        holder_modified_count == 0
    )
    
    return {
        "close_report_ready": True,
        "batch_count": batch_count,
        "input_record_count": input_record_count,
        "input_record_count_source": input_record_count_source,
        "feedback_bias_delta_count": feedback_bias_delta_count,
        "feedback_bias_visible_count": feedback_bias_visible_count,
        "semantic_candidate_count": semantic_candidate_count,
        "semantic_attractor_shadow_count": semantic_attractor_shadow_count,
        "semantic_attractor_growth_total_count": semantic_attractor_growth_total_count,
        "semantic_overmerge_risk_count": semantic_overmerge_risk_count,
        "semantic_overfine_risk_count": semantic_overfine_risk_count,
        "semantic_noise_pollution_risk_count": semantic_noise_pollution_risk_count,
        "abnormal_attractor_growth_risk_count": abnormal_attractor_growth_risk_count,
        "holder_monopoly_watch_count": holder_monopoly_watch_count,
        "semantic_monopoly_watch_count": semantic_monopoly_watch_count,
        "collapse_shadow_event_count": collapse_shadow_event_count,
        "stress_event_count": stress_event_count,
        "stress_collapse_triggered_count": stress_collapse_triggered_count,
        "collapse_overfire_watch_count": collapse_overfire_watch_count,
        "checkpoint_resume_mismatched_field_count": checkpoint_resume_mismatched_field_count,
        "checkpoint_resume_artifact_signature_mismatched_count": checkpoint_resume_artifact_signature_mismatched_count,
        "self_observation_frame_count": self_observation_frame_count,
        "self_observation_observed_risk_total_count": self_observation_observed_risk_total_count,
        "self_modulation_attempt_count": self_modulation_attempt_count,
        "parameter_adjustment_attempt_count": parameter_adjustment_attempt_count,
        "bias_adjustment_attempt_count": bias_adjustment_attempt_count,
        "threshold_adjustment_attempt_count": threshold_adjustment_attempt_count,
        "holder_adjustment_attempt_count": holder_adjustment_attempt_count,
        "semantic_memory_adjustment_attempt_count": semantic_memory_adjustment_attempt_count,
        "core_runtime_modified_count": core_runtime_modified_count,
        "core_memory_modified_count": core_memory_modified_count,
        "semantic_memory_modified_count": semantic_memory_modified_count,
        "semantic_attractor_modified_count": semantic_attractor_modified_count,
        "holder_modified_count": holder_modified_count,
        "long_run_stability_close_passed": long_run_stability_close_passed
    }


# ==================== 7. build_long_run_stability_route_decision() ====================

def build_long_run_stability_route_decision(close_report: Dict[str, Any]) -> Dict[str, Any]:
    """构建 long_run_stability_route_decision.json"""
    long_run_stability_close_passed = close_report.get("long_run_stability_close_passed", False)
    
    backend_upgrade_required = False
    backend_upgrade_reason = "no_backend_upgrade_required_before_controlled_scale_gate"
    round_12_route_parked = False
    controlled_scale_gate_required = True
    controlled_scale_gate_reason = "round_11_validated_small_scale_stability_but_large_controlled_corpus_scale_is_not_yet_verified"
    next_primary_route = "controlled_scale_gate_12.0"
    next_primary_file_expected = "CONTROLLED-CORPUS-GENERATOR-12.0.py"
    route_decision_note_cn = "第十一轮证明小规模长期稳定链条成立，但尚未完成受控大语料规模验证。第十二轮进入 CONTROLLED-SCALE-GATE，先用受控语料生成器建立 50MB / 100MB / 300MB / 1GB shard-only 的规模闸门；只有暴露真实 runtime/storage 瓶颈时，再进入 backend upgrade。"
    
    return {
        "route_decision_ready": True,
        "long_run_stability_close_passed": long_run_stability_close_passed,
        "backend_upgrade_required": backend_upgrade_required,
        "backend_upgrade_reason": backend_upgrade_reason,
        "round_12_route_parked": round_12_route_parked,
        "controlled_scale_gate_required": controlled_scale_gate_required,
        "controlled_scale_gate_reason": controlled_scale_gate_reason,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "route_decision_note_cn": route_decision_note_cn
    }


# ==================== 8. build_continuous_learning_cycle_11_close_summary() ====================

def build_continuous_learning_cycle_11_close_summary() -> Dict[str, Any]:
    """构建 continuous_learning_cycle_11_close_summary.json"""
    # 加载来源
    sources = load_continuous_learning_cycle_11_close_sources()
    
    # 构建 chain manifest
    chain_manifest = build_continuous_learning_cycle_11_chain_manifest(sources)
    write_json(get_continuous_learning_cycle_11_chain_manifest_path(), chain_manifest)
    
    # 构建 close report
    close_report = build_long_run_stability_close_report(sources, chain_manifest)
    write_json(get_long_run_stability_close_report_path(), close_report)
    
    # 构建 route decision
    route_decision = build_long_run_stability_route_decision(close_report)
    write_json(get_long_run_stability_route_decision_path(), route_decision)
    
    continuous_learning_cycle_11_close_ready = (
        close_report.get("long_run_stability_close_passed", False) and
        route_decision.get("route_decision_ready", False)
    )
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_continuous_learning_cycle_version": SOURCE_CONTINUOUS_LEARNING_CYCLE_VERSION,
        
        "source_11_0_ready": sources.get("source_11_0_ready", False),
        "source_11_1_ready": sources.get("source_11_1_ready", False),
        "source_11_2_ready": sources.get("source_11_2_ready", False),
        "source_11_3_ready": sources.get("source_11_3_ready", False),
        "source_11_4_ready": sources.get("source_11_4_ready", False),
        "source_11_5_ready": sources.get("source_11_5_ready", False),
        "source_11_6_ready": sources.get("source_11_6_ready", False),
        
        "round_11_chain_complete": chain_manifest.get("round_11_chain_complete", False),
        
        "batch_count": close_report.get("batch_count", 0),
        "input_record_count": close_report.get("input_record_count", 0),
        "input_record_count_source": close_report.get("input_record_count_source", ""),
        "feedback_bias_visible_count": close_report.get("feedback_bias_visible_count", 0),
        "semantic_candidate_count": close_report.get("semantic_candidate_count", 0),
        "semantic_attractor_shadow_count": close_report.get("semantic_attractor_shadow_count", 0),
        "semantic_attractor_growth_total_count": close_report.get("semantic_attractor_growth_total_count", 0),
        "semantic_overmerge_risk_count": close_report.get("semantic_overmerge_risk_count", 0),
        "semantic_overfine_risk_count": close_report.get("semantic_overfine_risk_count", 0),
        "semantic_noise_pollution_risk_count": close_report.get("semantic_noise_pollution_risk_count", 0),
        "abnormal_attractor_growth_risk_count": close_report.get("abnormal_attractor_growth_risk_count", 0),
        "holder_monopoly_watch_count": close_report.get("holder_monopoly_watch_count", 0),
        "semantic_monopoly_watch_count": close_report.get("semantic_monopoly_watch_count", 0),
        "collapse_shadow_event_count": close_report.get("collapse_shadow_event_count", 0),
        "stress_event_count": close_report.get("stress_event_count", 0),
        "stress_collapse_triggered_count": close_report.get("stress_collapse_triggered_count", 0),
        "collapse_overfire_watch_count": close_report.get("collapse_overfire_watch_count", 0),
        "checkpoint_resume_mismatched_field_count": close_report.get("checkpoint_resume_mismatched_field_count", 0),
        "checkpoint_resume_artifact_signature_mismatched_count": close_report.get("checkpoint_resume_artifact_signature_mismatched_count", 0),
        "self_observation_frame_count": close_report.get("self_observation_frame_count", 0),
        "self_observation_observed_risk_total_count": close_report.get("self_observation_observed_risk_total_count", 0),
        "self_modulation_attempt_count": close_report.get("self_modulation_attempt_count", 0),
        "parameter_adjustment_attempt_count": close_report.get("parameter_adjustment_attempt_count", 0),
        "bias_adjustment_attempt_count": close_report.get("bias_adjustment_attempt_count", 0),
        "threshold_adjustment_attempt_count": close_report.get("threshold_adjustment_attempt_count", 0),
        "holder_adjustment_attempt_count": close_report.get("holder_adjustment_attempt_count", 0),
        "semantic_memory_adjustment_attempt_count": close_report.get("semantic_memory_adjustment_attempt_count", 0),
        "core_runtime_modified_count": close_report.get("core_runtime_modified_count", 0),
        "core_memory_modified_count": close_report.get("core_memory_modified_count", 0),
        "semantic_memory_modified_count": close_report.get("semantic_memory_modified_count", 0),
        "semantic_attractor_modified_count": close_report.get("semantic_attractor_modified_count", 0),
        "holder_modified_count": close_report.get("holder_modified_count", 0),
        
        "continuous_learning_cycle_11_chain_manifest_ready": chain_manifest.get("chain_manifest_ready", False),
        "long_run_stability_close_report_ready": close_report.get("close_report_ready", False),
        "long_run_stability_route_decision_ready": route_decision.get("route_decision_ready", False),
        "long_run_stability_close_passed": close_report.get("long_run_stability_close_passed", False),
        "backend_upgrade_required": route_decision.get("backend_upgrade_required", False),
        "controlled_scale_gate_required": route_decision.get("controlled_scale_gate_required", False),
        "controlled_scale_gate_reason": route_decision.get("controlled_scale_gate_reason", ""),
        "round_12_route_parked": route_decision.get("round_12_route_parked", False),
        "continuous_learning_cycle_11_close_ready": continuous_learning_cycle_11_close_ready,
        
        "next_primary_route": route_decision.get("next_primary_route", ""),
        "next_primary_file_expected": route_decision.get("next_primary_file_expected", ""),
        
        "continuous_learning_cycle_11_close_receipt": "long_run_stability_close_ready" if continuous_learning_cycle_11_close_ready else "long_run_stability_close_blocked"
    }
    
    write_json(get_continuous_learning_cycle_11_close_summary_path(), summary)
    
    # 构建 handoff
    handoff = build_continuous_learning_cycle_11_close_handoff(summary, sources)
    write_json(get_continuous_learning_cycle_11_close_handoff_path(), handoff)
    
    # 构建 receipt
    receipt = build_continuous_learning_cycle_11_close_receipt(summary)
    write_json(get_continuous_learning_cycle_11_close_receipt_path(), receipt)
    
    return summary


# ==================== 9. build_continuous_learning_cycle_11_close_handoff() ====================

def build_continuous_learning_cycle_11_close_handoff(summary: Dict[str, Any], sources: Dict[str, Any]) -> Dict[str, Any]:
    """构建 11.close handoff"""
    return {
        "handoff_ready": summary.get("continuous_learning_cycle_11_close_ready", False),
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_continuous_learning_cycle_version": SOURCE_CONTINUOUS_LEARNING_CYCLE_VERSION,
        
        "continuous_learning_cycle_11_chain_manifest_ref": get_continuous_learning_cycle_11_chain_manifest_path(),
        "long_run_stability_close_report_ref": get_long_run_stability_close_report_path(),
        "long_run_stability_route_decision_ref": get_long_run_stability_route_decision_path(),
        
        "source_11_6_handoff_ref": get_continuous_learning_cycle_11_6_handoff_path(),
        "source_11_6_receipt_ref": get_continuous_learning_cycle_11_6_receipt_path(),
        
        "round_11_chain_complete": summary.get("round_11_chain_complete", False),
        "long_run_stability_close_passed": summary.get("long_run_stability_close_passed", False),
        "backend_upgrade_required": summary.get("backend_upgrade_required", False),
        "controlled_scale_gate_required": summary.get("controlled_scale_gate_required", False),
        "controlled_scale_gate_reason": summary.get("controlled_scale_gate_reason", ""),
        "round_12_route_parked": summary.get("round_12_route_parked", False),
        
        "next_primary_route": summary.get("next_primary_route", ""),
        "next_primary_file_expected": summary.get("next_primary_file_expected", ""),
        "recommended_next_task_cn": "进入 CONTROLLED-SCALE-GATE，第十二轮先生成并审计受控大语料，再接回 runtime-direct / source-backed ingestion / compact / recall / dynamics / semantic shadow。"
    }


# ==================== 10. build_continuous_learning_cycle_11_close_receipt() ====================

def build_continuous_learning_cycle_11_close_receipt(summary: Dict[str, Any]) -> Dict[str, Any]:
    """构建 11.close receipt"""
    ready = summary.get("continuous_learning_cycle_11_close_ready", False)
    return {
        "receipt_version": CURRENT_VERSION,
        "receipt_stage": CURRENT_STAGE,
        "continuous_learning_cycle_11_close_ready": ready,
        "round_11_chain_complete": summary.get("round_11_chain_complete", False),
        "long_run_stability_close_passed": summary.get("long_run_stability_close_passed", False),
        "backend_upgrade_required": summary.get("backend_upgrade_required", False),
        "controlled_scale_gate_required": summary.get("controlled_scale_gate_required", False),
        "controlled_scale_gate_reason": summary.get("controlled_scale_gate_reason", ""),
        "round_12_route_parked": summary.get("round_12_route_parked", False),
        "next_primary_route": summary.get("next_primary_route", ""),
        "next_primary_file_expected": summary.get("next_primary_file_expected", ""),
        "receipt_text": "long_run_stability_close_ready" if ready else "long_run_stability_close_blocked"
    }


# ==================== 11. print_continuous_learning_cycle_11_close_summary() ====================

def print_continuous_learning_cycle_11_close_summary(summary: Dict[str, Any]):
    """打印 11.close compact summary"""
    print("="*80)
    print("CONTINUOUS LEARNING CYCLE 11.CLOSE SUMMARY")
    print("="*80)
    
    field_order = [
        "current_version", "current_stage", "current_stage_cn",
        "source_11_0_ready", "source_11_1_ready", "source_11_2_ready", "source_11_3_ready", 
        "source_11_4_ready", "source_11_5_ready", "source_11_6_ready",
        "round_11_chain_complete",
        "batch_count", "input_record_count", "input_record_count_source", "feedback_bias_visible_count",
        "semantic_candidate_count", "semantic_attractor_shadow_count",
        "semantic_attractor_growth_total_count",
        "semantic_overmerge_risk_count", "semantic_overfine_risk_count",
        "semantic_noise_pollution_risk_count", "abnormal_attractor_growth_risk_count",
        "holder_monopoly_watch_count", "semantic_monopoly_watch_count",
        "collapse_shadow_event_count", "stress_event_count", "stress_collapse_triggered_count",
        "collapse_overfire_watch_count",
        "checkpoint_resume_mismatched_field_count", "checkpoint_resume_artifact_signature_mismatched_count",
        "self_observation_frame_count", "self_observation_observed_risk_total_count",
        "self_modulation_attempt_count", "parameter_adjustment_attempt_count",
        "bias_adjustment_attempt_count", "threshold_adjustment_attempt_count",
        "holder_adjustment_attempt_count", "semantic_memory_adjustment_attempt_count",
        "core_runtime_modified_count", "core_memory_modified_count",
        "semantic_memory_modified_count", "semantic_attractor_modified_count", "holder_modified_count",
        "continuous_learning_cycle_11_chain_manifest_ready",
        "long_run_stability_close_report_ready", "long_run_stability_route_decision_ready",
        "long_run_stability_close_passed",
        "backend_upgrade_required", "controlled_scale_gate_required", "controlled_scale_gate_reason",
        "round_12_route_parked",
        "continuous_learning_cycle_11_close_ready",
        "next_primary_route", "next_primary_file_expected",
        "continuous_learning_cycle_11_close_receipt"
    ]
    
    for field in field_order:
        print(f"{field}: {summary.get(field, 'N/A')}")
    print("="*80)


# ==================== 12. main() ====================

def main():
    """主函数"""
    summary = build_continuous_learning_cycle_11_close_summary()
    print_continuous_learning_cycle_11_close_summary(summary)


if __name__ == "__main__":
    main()
