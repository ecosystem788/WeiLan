"""
OUTPUT-FEEDBACK-SHADOW-8.2
表达帧分组阶段
"""

import json
import os
from typing import Any, Dict, List, Optional


# ==================== 1. 版本与阶段 ====================

CURRENT_VERSION = "OUTPUT-FEEDBACK-RUNTIME-9.1.2"
CURRENT_STAGE = "feedback_trace_shadow_refined_observation_source_fix"
CURRENT_STAGE_CN = "反馈追踪影子细化观测来源修复"
SOURCE_OUTPUT_FEEDBACK_SHADOW_VERSION = "OUTPUT-FEEDBACK-SHADOW-8.close"
SOURCE_NEXT_PRIMARY_ROUTE = "expression_bridge_consumption"
CURRENT_PRIMARY_ROUTE = "output_feedback_runtime"
ROUTE_RENAMED_FROM_BRIDGE_CONSUMPTION = True
SOURCE_DYNAMICS_SEMANTIC_CONSUMPTION_VERSION = "DYNAMICS-SEMANTIC-CONSUMPTION-6.close"
LARGE_CORPUS_POLICY = "text_source_recovery_and_source_normalization_v1"


# ==================== 4. 路径 helper ====================

def get_artifact_root() -> str:
    """获取 artifact 根目录"""
    return os.path.join(os.getcwd(), "checkpoints", "multi_shard_growth_1")


def get_runtime_direct_root() -> str:
    """获取 runtime direct deepening 根目录"""
    return os.path.join(get_artifact_root(), "multi_11026", "runtime_direct_deepening")


def get_large_corpus_generalization_7_0_dir() -> str:
    """获取第七轮输出目录 (7.0)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "large_corpus_generalization_7_0")
    return path


def get_large_corpus_generalization_7_1_dir() -> str:
    """获取第七轮输出目录 (7.1)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "large_corpus_generalization_7_1")
    os.makedirs(path, exist_ok=True)
    return path


def get_text_source_resolution_candidates_path() -> str:
    """获取文本源解析候选路径"""
    return os.path.join(get_large_corpus_generalization_7_0_dir(), "text_source_resolution_candidates.json")


def get_text_source_normalization_registry_path() -> str:
    """获取文本源归一化注册表路径"""
    return os.path.join(get_large_corpus_generalization_7_0_dir(), "text_source_normalization_registry.json")


def get_source_normalization_handoff_path() -> str:
    """获取来源归一化交接路径"""
    return os.path.join(get_large_corpus_generalization_7_0_dir(), "source_normalization_handoff.json")


def get_large_corpus_records_path() -> str:
    """获取大语料记录路径"""
    return os.path.join(get_large_corpus_generalization_7_1_dir(), "large_corpus_records.jsonl")


def get_large_corpus_delta_shards_path() -> str:
    """获取大语料 delta 分片路径"""
    return os.path.join(get_large_corpus_generalization_7_1_dir(), "large_corpus_delta_shards.jsonl")


def get_large_corpus_shard_manifest_path() -> str:
    """获取大语料分片清单路径"""
    return os.path.join(get_large_corpus_generalization_7_1_dir(), "large_corpus_shard_manifest.json")


def get_large_corpus_ingestion_envelope_path() -> str:
    """获取大语料注入信封路径"""
    return os.path.join(get_large_corpus_generalization_7_1_dir(), "large_corpus_ingestion_envelope.json")


def get_large_corpus_generalization_7_2_dir() -> str:
    """获取第七轮输出目录 (7.2)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "large_corpus_generalization_7_2")
    os.makedirs(path, exist_ok=True)
    return path


def get_recovered_records_path() -> str:
    """获取恢复记录路径"""
    return os.path.join(get_large_corpus_generalization_7_2_dir(), "recovered_records.jsonl")


def get_large_corpus_compact_items_path() -> str:
    """获取大语料 compact items 路径"""
    return os.path.join(get_large_corpus_generalization_7_2_dir(), "large_corpus_compact_items.jsonl")


def get_large_corpus_compact_manifest_path() -> str:
    """获取大语料 compact manifest 路径"""
    return os.path.join(get_large_corpus_generalization_7_2_dir(), "large_corpus_compact_manifest.json")


def get_large_corpus_generalization_7_3_dir() -> str:
    """获取第七轮输出目录 (7.3)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "large_corpus_generalization_7_3")
    os.makedirs(path, exist_ok=True)
    return path


def get_large_corpus_runtime_schedule_path() -> str:
    """获取大语料运行时调度路径"""
    return os.path.join(get_large_corpus_generalization_7_3_dir(), "large_corpus_runtime_schedule.json")


def get_large_corpus_tier_index_path() -> str:
    """获取大语料 tier 索引路径"""
    return os.path.join(get_large_corpus_generalization_7_3_dir(), "large_corpus_tier_index.json")


def get_large_corpus_recall_index_path() -> str:
    """获取大语料召回索引路径"""
    return os.path.join(get_large_corpus_generalization_7_3_dir(), "large_corpus_recall_index.json")


def get_large_corpus_recall_probe_path() -> str:
    """获取大语料召回探针路径"""
    return os.path.join(get_large_corpus_generalization_7_3_dir(), "large_corpus_recall_probe.json")


def get_large_corpus_generalization_7_4_dir() -> str:
    """获取第七轮输出目录 (7.4)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "large_corpus_generalization_7_4")
    os.makedirs(path, exist_ok=True)
    return path


def get_large_corpus_dynamics_units_path() -> str:
    """获取大语料动力学单元路径"""
    return os.path.join(get_large_corpus_generalization_7_4_dir(), "large_corpus_dynamics_units.jsonl")


def get_large_corpus_competition_field_path() -> str:
    """获取大语料竞争场路径"""
    return os.path.join(get_large_corpus_generalization_7_4_dir(), "large_corpus_competition_field.json")


def get_large_corpus_dynamics_consumption_summary_path() -> str:
    """获取大语料动力学消费摘要路径"""
    return os.path.join(get_large_corpus_generalization_7_4_dir(), "large_corpus_dynamics_consumption_summary.json")


def get_large_corpus_generalization_7_5_dir() -> str:
    """获取第七轮输出目录 (7.5)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "large_corpus_generalization_7_5")
    os.makedirs(path, exist_ok=True)
    return path


def get_large_corpus_semantic_consumption_candidates_path() -> str:
    """获取大语料语义消费候选路径"""
    return os.path.join(get_large_corpus_generalization_7_5_dir(), "large_corpus_semantic_consumption_candidates.jsonl")


def get_large_corpus_semantic_binding_seeds_path() -> str:
    """获取大语料语义绑定种子路径"""
    return os.path.join(get_large_corpus_generalization_7_5_dir(), "large_corpus_semantic_binding_seeds.jsonl")


def get_large_corpus_semantic_attractor_input_shell_path() -> str:
    """获取大语料语义吸引子输入壳路径"""
    return os.path.join(get_large_corpus_generalization_7_5_dir(), "large_corpus_semantic_attractor_input_shell.json")


def get_large_corpus_semantic_consumption_summary_path() -> str:
    """获取大语料语义消费摘要路径"""
    return os.path.join(get_large_corpus_generalization_7_5_dir(), "large_corpus_semantic_consumption_summary.json")


def get_large_corpus_generalization_7_6_dir() -> str:
    """获取第七轮输出目录 (7.6)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "large_corpus_generalization_7_6")
    os.makedirs(path, exist_ok=True)
    return path


def get_large_corpus_generalization_7_7_dir() -> str:
    """获取第七轮输出目录 (7.7)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "large_corpus_generalization_7_7")
    os.makedirs(path, exist_ok=True)
    return path


def get_large_corpus_generalization_7_7_summary_path() -> str:
    """获取第七轮 (7.7) 摘要路径"""
    return os.path.join(
        get_large_corpus_generalization_7_7_dir(),
        "large_corpus_generalization_7_7_summary.json"
    )


def get_large_corpus_semantic_export_candidates_path() -> str:
    """获取大语料语义导出候选路径"""
    return os.path.join(get_large_corpus_generalization_7_7_dir(), "large_corpus_semantic_export_candidates.jsonl")


def get_large_corpus_semantic_export_readiness_bridge_path() -> str:
    """获取大语料语义导出准备桥路径"""
    return os.path.join(get_large_corpus_generalization_7_7_dir(), "large_corpus_semantic_export_readiness_bridge.json")


def get_large_corpus_semantic_export_manifest_path() -> str:
    """获取大语料语义导出清单路径"""
    return os.path.join(get_large_corpus_generalization_7_7_dir(), "large_corpus_semantic_export_manifest.json")


def get_large_corpus_generalization_7_close_dir() -> str:
    """获取第七轮输出目录 (7.close)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "large_corpus_generalization_7_close")
    os.makedirs(path, exist_ok=True)
    return path


def get_large_corpus_round_7_chain_manifest_path() -> str:
    """获取第七轮链条清单路径"""
    return os.path.join(
        get_large_corpus_generalization_7_close_dir(),
        "large_corpus_round_7_chain_manifest.json"
    )


def get_large_corpus_generalization_7_close_handoff_path() -> str:
    """获取第七轮交接路径"""
    return os.path.join(
        get_large_corpus_generalization_7_close_dir(),
        "large_corpus_generalization_7_close_handoff.json"
    )


def get_large_corpus_round_7_protocol_receipt_path() -> str:
    """获取第七轮协议收据路径"""
    return os.path.join(
        get_large_corpus_generalization_7_close_dir(),
        "large_corpus_round_7_protocol_receipt.json"
    )


def get_large_corpus_generalization_7_close_summary_path() -> str:
    """获取第七轮 (7.close) 摘要路径"""
    return os.path.join(
        get_large_corpus_generalization_7_close_dir(),
        "large_corpus_generalization_7_close_summary.json"
    )


def get_output_feedback_shadow_8_0_dir() -> str:
    """获取第八轮输出目录 (8.0)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_shadow_8_0")
    os.makedirs(path, exist_ok=True)
    return path


def get_output_shadow_candidates_path() -> str:
    """获取输出影子候选路径"""
    return os.path.join(
        get_output_feedback_shadow_8_0_dir(),
        "output_shadow_candidates.jsonl"
    )


def get_feedback_shadow_observations_path() -> str:
    """获取反馈影子观测路径"""
    return os.path.join(
        get_output_feedback_shadow_8_0_dir(),
        "feedback_shadow_observations.jsonl"
    )


def get_output_feedback_shadow_entry_manifest_path() -> str:
    """获取输出反馈影子入口清单路径"""
    return os.path.join(
        get_output_feedback_shadow_8_0_dir(),
        "output_feedback_shadow_entry_manifest.json"
    )


def get_output_feedback_shadow_8_0_handoff_path() -> str:
    """获取第八轮交接路径 (8.0)"""
    return os.path.join(
        get_output_feedback_shadow_8_0_dir(),
        "output_feedback_shadow_8_0_handoff.json"
    )


def get_output_feedback_shadow_8_0_summary_path() -> str:
    """获取第八轮 (8.0) 摘要路径"""
    return os.path.join(
        get_output_feedback_shadow_8_0_dir(),
        "output_feedback_shadow_8_0_summary.json"
    )


def get_output_feedback_shadow_8_1_dir() -> str:
    """获取第八轮输出目录 (8.1)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_shadow_8_1")
    os.makedirs(path, exist_ok=True)
    return path


def get_expression_frame_candidates_path() -> str:
    """获取表达帧候选路径"""
    return os.path.join(
        get_output_feedback_shadow_8_1_dir(),
        "expression_frame_candidates.jsonl"
    )


def get_expression_frame_candidate_manifest_path() -> str:
    """获取表达帧候选清单路径"""
    return os.path.join(
        get_output_feedback_shadow_8_1_dir(),
        "expression_frame_candidate_manifest.json"
    )


def get_output_feedback_shadow_8_1_handoff_path() -> str:
    """获取第八轮交接路径 (8.1)"""
    return os.path.join(
        get_output_feedback_shadow_8_1_dir(),
        "output_feedback_shadow_8_1_handoff.json"
    )


def get_output_feedback_shadow_8_1_summary_path() -> str:
    """获取第八轮 (8.1) 摘要路径"""
    return os.path.join(
        get_output_feedback_shadow_8_1_dir(),
        "output_feedback_shadow_8_1_summary.json"
    )


def get_output_feedback_shadow_8_1_1_dir() -> str:
    """获取第八轮输出目录 (8.1.1)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_shadow_8_1_1")
    os.makedirs(path, exist_ok=True)
    return path


def get_expression_frame_candidates_after_void_boundary_path() -> str:
    """获取空无边界检查后表达帧候选路径"""
    return os.path.join(
        get_output_feedback_shadow_8_1_1_dir(),
        "expression_frame_candidates_after_void_boundary.jsonl"
    )


def get_expression_void_boundary_report_path() -> str:
    """获取表达空无边界报告路径"""
    return os.path.join(
        get_output_feedback_shadow_8_1_1_dir(),
        "expression_void_boundary_report.json"
    )


def get_output_feedback_shadow_8_1_1_handoff_path() -> str:
    """获取第八轮交接路径 (8.1.1)"""
    return os.path.join(
        get_output_feedback_shadow_8_1_1_dir(),
        "output_feedback_shadow_8_1_1_handoff.json"
    )


def get_output_feedback_shadow_8_1_1_summary_path() -> str:
    """获取第八轮 (8.1.1) 摘要路径"""
    return os.path.join(
        get_output_feedback_shadow_8_1_1_dir(),
        "output_feedback_shadow_8_1_1_summary.json"
    )


def get_output_feedback_shadow_8_2_dir() -> str:
    """获取第八轮输出目录 (8.2)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_shadow_8_2")
    os.makedirs(path, exist_ok=True)
    return path


def get_expression_frame_groups_path() -> str:
    """获取表达帧分组路径"""
    return os.path.join(
        get_output_feedback_shadow_8_2_dir(),
        "expression_frame_groups.jsonl"
    )


def get_expression_frame_group_manifest_path() -> str:
    """获取表达帧分组清单路径"""
    return os.path.join(
        get_output_feedback_shadow_8_2_dir(),
        "expression_frame_group_manifest.json"
    )


def get_output_feedback_shadow_8_2_handoff_path() -> str:
    """获取第八轮交接路径 (8.2)"""
    return os.path.join(
        get_output_feedback_shadow_8_2_dir(),
        "output_feedback_shadow_8_2_handoff.json"
    )


def get_output_feedback_shadow_8_2_summary_path() -> str:
    """获取第八轮 (8.2) 摘要路径"""
    return os.path.join(
        get_output_feedback_shadow_8_2_dir(),
        "output_feedback_shadow_8_2_summary.json"
    )


def get_output_feedback_shadow_8_2_1_dir() -> str:
    """获取第八轮输出目录 (8.2.1)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_shadow_8_2_1")
    os.makedirs(path, exist_ok=True)
    return path


def get_expression_group_coarsening_probe_path() -> str:
    """获取表达组粗化探针路径"""
    return os.path.join(
        get_output_feedback_shadow_8_2_1_dir(),
        "expression_group_coarsening_probe.json"
    )


def get_expression_group_coarsening_samples_path() -> str:
    """获取表达组粗化样本路径"""
    return os.path.join(
        get_output_feedback_shadow_8_2_1_dir(),
        "expression_group_coarsening_samples.jsonl"
    )


def get_output_feedback_shadow_8_2_1_handoff_path() -> str:
    """获取第八轮交接路径 (8.2.1)"""
    return os.path.join(
        get_output_feedback_shadow_8_2_1_dir(),
        "output_feedback_shadow_8_2_1_handoff.json"
    )


def get_output_feedback_shadow_8_2_1_summary_path() -> str:
    """获取第八轮 (8.2.1) 摘要路径"""
    return os.path.join(
        get_output_feedback_shadow_8_2_1_dir(),
        "output_feedback_shadow_8_2_1_summary.json"
    )


def get_output_feedback_shadow_8_2_2_dir() -> str:
    """获取第八轮输出目录 (8.2.2)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_shadow_8_2_2")
    os.makedirs(path, exist_ok=True)
    return path


def get_expression_group_metadata_recovery_probe_path() -> str:
    """获取表达组元信息恢复探针路径"""
    return os.path.join(
        get_output_feedback_shadow_8_2_2_dir(),
        "expression_group_metadata_recovery_probe.json"
    )


def get_expression_frame_candidates_with_recovered_metadata_path() -> str:
    """获取恢复元信息后的表达帧候选路径"""
    return os.path.join(
        get_output_feedback_shadow_8_2_2_dir(),
        "expression_frame_candidates_with_recovered_metadata.jsonl"
    )


def get_expression_group_metadata_recovery_samples_path() -> str:
    """获取表达组元信息恢复样本路径"""
    return os.path.join(
        get_output_feedback_shadow_8_2_2_dir(),
        "expression_group_metadata_recovery_samples.jsonl"
    )


def get_output_feedback_shadow_8_2_2_handoff_path() -> str:
    """获取第八轮交接路径 (8.2.2)"""
    return os.path.join(
        get_output_feedback_shadow_8_2_2_dir(),
        "output_feedback_shadow_8_2_2_handoff.json"
    )


def get_output_feedback_shadow_8_2_2_summary_path() -> str:
    """获取第八轮 (8.2.2) 摘要路径"""
    return os.path.join(
        get_output_feedback_shadow_8_2_2_dir(),
        "output_feedback_shadow_8_2_2_summary.json"
    )


def get_output_feedback_shadow_8_3_dir() -> str:
    """获取第八轮输出目录 (8.3)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_shadow_8_3")
    os.makedirs(path, exist_ok=True)
    return path


def get_expression_domain_feedback_shadow_observations_path() -> str:
    """获取表达域反馈影子观测路径"""
    return os.path.join(
        get_output_feedback_shadow_8_3_dir(),
        "expression_domain_feedback_shadow_observations.jsonl"
    )


def get_expression_feedback_shadow_observation_manifest_path() -> str:
    """获取表达反馈影子观测清单路径"""
    return os.path.join(
        get_output_feedback_shadow_8_3_dir(),
        "expression_feedback_shadow_observation_manifest.json"
    )


def get_output_feedback_shadow_8_3_handoff_path() -> str:
    """获取第八轮交接路径 (8.3)"""
    return os.path.join(
        get_output_feedback_shadow_8_3_dir(),
        "output_feedback_shadow_8_3_handoff.json"
    )


def get_output_feedback_shadow_8_3_summary_path() -> str:
    """获取第八轮 (8.3) 摘要路径"""
    return os.path.join(
        get_output_feedback_shadow_8_3_dir(),
        "output_feedback_shadow_8_3_summary.json"
    )


def get_output_feedback_shadow_8_3_1_dir() -> str:
    """获取第八轮输出目录 (8.3.1)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_shadow_8_3_1")
    os.makedirs(path, exist_ok=True)
    return path


def get_expression_domain_feedback_shadow_observations_refined_path() -> str:
    """获取细化后的表达域反馈影子观测路径"""
    return os.path.join(
        get_output_feedback_shadow_8_3_1_dir(),
        "expression_domain_feedback_shadow_observations_refined.jsonl"
    )


def get_expression_feedback_shadow_risk_refinement_manifest_path() -> str:
    """获取反馈影子风险细分清单路径"""
    return os.path.join(
        get_output_feedback_shadow_8_3_1_dir(),
        "expression_feedback_shadow_risk_refinement_manifest.json"
    )


def get_output_feedback_shadow_8_3_1_handoff_path() -> str:
    """获取第八轮交接路径 (8.3.1)"""
    return os.path.join(
        get_output_feedback_shadow_8_3_1_dir(),
        "output_feedback_shadow_8_3_1_handoff.json"
    )


def get_output_feedback_shadow_8_3_1_summary_path() -> str:
    """获取第八轮 (8.3.1) 摘要路径"""
    return os.path.join(
        get_output_feedback_shadow_8_3_1_dir(),
        "output_feedback_shadow_8_3_1_summary.json"
    )


def get_output_feedback_shadow_8_4_dir() -> str:
    """获取第八轮输出目录 (8.4)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_shadow_8_4")
    os.makedirs(path, exist_ok=True)
    return path


def get_output_feedback_shadow_gate_decisions_path() -> str:
    """获取输出反馈影子门控决策路径"""
    return os.path.join(
        get_output_feedback_shadow_8_4_dir(),
        "output_feedback_shadow_gate_decisions.jsonl"
    )


def get_output_feedback_shadow_gate_manifest_path() -> str:
    """获取输出反馈影子门控清单路径"""
    return os.path.join(
        get_output_feedback_shadow_8_4_dir(),
        "output_feedback_shadow_gate_manifest.json"
    )


def get_output_feedback_shadow_8_4_handoff_path() -> str:
    """获取第八轮交接路径 (8.4)"""
    return os.path.join(
        get_output_feedback_shadow_8_4_dir(),
        "output_feedback_shadow_8_4_handoff.json"
    )


def get_output_feedback_shadow_8_4_summary_path() -> str:
    """获取第八轮 (8.4) 摘要路径"""
    return os.path.join(
        get_output_feedback_shadow_8_4_dir(),
        "output_feedback_shadow_8_4_summary.json"
    )


def get_output_feedback_shadow_8_5_dir() -> str:
    """获取第八轮输出目录 (8.5)"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_shadow_8_5")
    os.makedirs(path, exist_ok=True)
    return path


def get_expression_bridge_candidates_path() -> str:
    """获取表达桥候选路径"""
    return os.path.join(
        get_output_feedback_shadow_8_5_dir(),
        "expression_bridge_candidates.jsonl"
    )


def get_expression_bridge_manifest_path() -> str:
    """获取表达桥清单路径"""
    return os.path.join(
        get_output_feedback_shadow_8_5_dir(),
        "expression_bridge_manifest.json"
    )


def get_output_feedback_shadow_8_5_handoff_path() -> str:
    """获取第八轮交接路径 (8.5)"""
    return os.path.join(
        get_output_feedback_shadow_8_5_dir(),
        "output_feedback_shadow_8_5_handoff.json"
    )


def get_output_feedback_shadow_8_5_summary_path() -> str:
    """获取第八轮 (8.5) 摘要路径"""
    return os.path.join(
        get_output_feedback_shadow_8_5_dir(),
        "output_feedback_shadow_8_5_summary.json"
    )


def get_output_feedback_shadow_8_close_dir() -> str:
    """获取第八轮收口输出目录"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_shadow_8_close")
    os.makedirs(path, exist_ok=True)
    return path


def get_output_feedback_shadow_round_8_chain_manifest_path() -> str:
    """获取第八轮链路清单路径"""
    return os.path.join(
        get_output_feedback_shadow_8_close_dir(),
        "output_feedback_shadow_round_8_chain_manifest.json"
    )


def get_output_feedback_shadow_close_handoff_path() -> str:
    """获取收口交接路径"""
    return os.path.join(
        get_output_feedback_shadow_8_close_dir(),
        "output_feedback_shadow_close_handoff.json"
    )


def get_output_feedback_shadow_round_8_protocol_receipt_path() -> str:
    """获取第八轮协议收据路径"""
    return os.path.join(
        get_output_feedback_shadow_8_close_dir(),
        "output_feedback_shadow_round_8_protocol_receipt.json"
    )


def get_output_feedback_shadow_8_close_summary_path() -> str:
    """获取第八轮收口摘要路径"""
    return os.path.join(
        get_output_feedback_shadow_8_close_dir(),
        "output_feedback_shadow_8_close_summary.json"
    )


def get_output_feedback_runtime_9_0_dir() -> str:
    """获取第九轮输出运行影子目录"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_runtime_9_0")
    os.makedirs(path, exist_ok=True)
    return path


def get_output_runtime_shadows_path() -> str:
    """获取输出运行影子路径"""
    return os.path.join(
        get_output_feedback_runtime_9_0_dir(),
        "output_runtime_shadows.jsonl"
    )


def get_output_runtime_shadow_manifest_path() -> str:
    """获取输出运行影子清单路径"""
    return os.path.join(
        get_output_feedback_runtime_9_0_dir(),
        "output_runtime_shadow_manifest.json"
    )


def get_output_feedback_runtime_9_0_handoff_path() -> str:
    """获取第九轮交接路径"""
    return os.path.join(
        get_output_feedback_runtime_9_0_dir(),
        "output_feedback_runtime_9_0_handoff.json"
    )


def get_output_feedback_runtime_9_0_summary_path() -> str:
    """获取第九轮摘要路径"""
    return os.path.join(
        get_output_feedback_runtime_9_0_dir(),
        "output_feedback_runtime_9_0_summary.json"
    )


def get_output_feedback_runtime_9_1_dir() -> str:
    """获取第九轮反馈追踪影子目录"""
    root = get_runtime_direct_root()
    path = os.path.join(root, "output_feedback_runtime_9_1")
    os.makedirs(path, exist_ok=True)
    return path


def get_feedback_trace_shadows_path() -> str:
    """获取反馈追踪影子路径"""
    return os.path.join(
        get_output_feedback_runtime_9_1_dir(),
        "feedback_trace_shadows.jsonl"
    )


def get_feedback_trace_shadow_manifest_path() -> str:
    """获取反馈追踪影子清单路径"""
    return os.path.join(
        get_output_feedback_runtime_9_1_dir(),
        "feedback_trace_shadow_manifest.json"
    )


def get_output_feedback_runtime_9_1_handoff_path() -> str:
    """获取第九轮交接路径"""
    return os.path.join(
        get_output_feedback_runtime_9_1_dir(),
        "output_feedback_runtime_9_1_handoff.json"
    )


def get_output_feedback_runtime_9_1_summary_path() -> str:
    """获取第九轮摘要路径"""
    return os.path.join(
        get_output_feedback_runtime_9_1_dir(),
        "output_feedback_runtime_9_1_summary.json"
    )


def get_large_corpus_semantic_attractor_shadow_path() -> str:
    """获取大语料语义吸引子影子路径"""
    return os.path.join(get_large_corpus_generalization_7_6_dir(), "large_corpus_semantic_attractor_shadow.json")


def get_large_corpus_semantic_shadow_gate_decision_path() -> str:
    """获取大语料语义影子门控决策路径"""
    return os.path.join(get_large_corpus_generalization_7_6_dir(), "large_corpus_semantic_shadow_gate_decision.json")


def get_large_corpus_semantic_shadow_gate_summary_path() -> str:
    """获取大语料语义影子门控摘要路径"""
    return os.path.join(get_large_corpus_generalization_7_6_dir(), "large_corpus_semantic_shadow_gate_summary.json")


def get_large_corpus_generalization_7_6_summary_path() -> str:
    """获取第七轮 (7.6) 摘要路径"""
    return os.path.join(get_large_corpus_generalization_7_6_dir(), "large_corpus_generalization_7_6_summary.json")


def get_large_corpus_generalization_7_5_summary_path() -> str:
    """获取第七轮 (7.5) 摘要路径"""
    return os.path.join(get_large_corpus_generalization_7_5_dir(), "large_corpus_generalization_7_5_summary.json")


def get_large_corpus_generalization_7_4_summary_path() -> str:
    """获取第七轮 (7.4) 摘要路径"""
    return os.path.join(get_large_corpus_generalization_7_4_dir(), "large_corpus_generalization_7_4_summary.json")


def get_large_corpus_generalization_7_3_summary_path() -> str:
    """获取第七轮 (7.3) 摘要路径"""
    return os.path.join(get_large_corpus_generalization_7_3_dir(), "large_corpus_generalization_7_3_summary.json")


def get_large_corpus_generalization_7_2_summary_path() -> str:
    """获取第七轮 (7.2) 摘要路径"""
    return os.path.join(get_large_corpus_generalization_7_2_dir(), "large_corpus_generalization_7_2_summary.json")


def get_large_corpus_generalization_7_1_summary_path() -> str:
    """获取第七轮 (7.1) 摘要路径"""
    return os.path.join(get_large_corpus_generalization_7_1_dir(), "large_corpus_generalization_7_1_summary.json")


def get_large_corpus_input_candidates_path() -> str:
    """获取大语料输入候选路径"""
    return os.path.join(os.getcwd(), "large_corpus_input.jsonl")


def get_large_corpus_input_txt_path() -> str:
    """获取大语料输入文本路径"""
    return os.path.join(os.getcwd(), "large_corpus_input.txt")


def get_large_corpus_generalization_7_0_summary_path() -> str:
    """获取第七轮摘要路径"""
    return os.path.join(get_large_corpus_generalization_7_0_dir(), "large_corpus_generalization_7_0_summary.json")


def get_dynamics_semantic_consumption_6_close_dir() -> str:
    """获取 dynamics semantic consumption 6 close 目录"""
    return os.path.join(get_runtime_direct_root(), "dynamics_semantic_consumption_6_close")


def get_dynamics_semantic_consumption_6_close_summary_path() -> str:
    """获取 dynamics semantic consumption 6 close summary 路径"""
    return os.path.join(get_dynamics_semantic_consumption_6_close_dir(), "dynamics_semantic_consumption_6_close_summary.json")


def get_dynamics_semantic_consumption_6_handoff_path() -> str:
    """获取 dynamics semantic consumption 6 handoff 路径"""
    return os.path.join(get_dynamics_semantic_consumption_6_close_dir(), "dynamics_semantic_consumption_6_handoff.json")


def get_dynamics_semantic_consumption_6_quantum_chain_map_path() -> str:
    """获取 dynamics semantic consumption 6 quantum chain map 路径"""
    return os.path.join(get_dynamics_semantic_consumption_6_close_dir(), "dynamics_semantic_consumption_6_quantum_chain_map.json")


def get_runtime_main_entry_path() -> str:
    """获取 runtime main entry 路径"""
    return os.path.join(get_runtime_direct_root(), "compact_archive_recall_close", "runtime_main_entry.json")


def get_compact_archive_recall_handoff_path() -> str:
    """获取 compact archive recall handoff 路径"""
    return os.path.join(get_runtime_direct_root(), "compact_archive_recall_close", "compact_archive_recall_handoff.json")


def get_compact_archive_recall_close_summary_path() -> str:
    """获取 compact archive recall close summary 路径"""
    return os.path.join(get_runtime_direct_root(), "compact_archive_recall_close", "compact_archive_recall_close_summary.json")


def get_consumption_input_envelope_path() -> str:
    """获取 consumption input envelope 路径"""
    return os.path.join(get_runtime_direct_root(), "dynamics_semantic_consumption_0", "consumption_input_envelope.json")


def get_dynamics_semantic_consumption_0_summary_path() -> str:
    """获取 dynamics semantic consumption 0 summary 路径"""
    return os.path.join(get_runtime_direct_root(), "dynamics_semantic_consumption_0", "dynamics_semantic_consumption_0_summary.json")


# ==================== 5. 基础 helper ====================

def write_jsonl(path: str, rows: List[Dict[str, Any]]) -> bool:
    """写入 JSONL 文件"""
    try:
        with open(path, 'w', encoding='utf-8') as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + '\n')
        return True
    except Exception as e:
        print(f"[ERROR] Failed to write {path}: {e}")
        return False


def load_jsonl(path: str) -> List[Dict[str, Any]]:
    """加载 JSONL 文件"""
    rows = []
    try:
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
        return rows
    except Exception as e:
        print(f"[WARN] Failed to load {path}: {e}")
        return []


def load_json(path: str) -> Optional[Dict[str, Any]]:
    """加载 JSON 文件"""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"[WARN] Failed to load {path}: {e}")
        return None


def write_json(path: str, data: Dict[str, Any]) -> bool:
    """写入 JSON 文件"""
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"[ERROR] Failed to write {path}: {e}")
        return False


def safe_get(obj: Any, key: str, default: Any = None) -> Any:
    """安全获取字典值"""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return default


def as_text_preview(value: Any, max_len: int = 160) -> str:
    """转换为文本预览"""
    if value is None:
        return ""
    text = str(value)
    if len(text) > max_len:
        return text[:max_len] + "..."
    return text


def is_nonempty_text(value: Any) -> bool:
    """检查是否为非空文本"""
    if value is None:
        return False
    if isinstance(value, str):
        return len(value.strip()) > 0
    return False


# ==================== 6. extract_candidate_text_sources ====================

def extract_candidate_text_sources(candidate: Dict[str, Any]) -> Dict[str, Any]:
    """
    从 consumption candidate 中提取文本源信息
    
    返回:
        candidate_text_fields: 直接文本字段
        candidate_text_ref_fields: 文本引用字段
        preview_token_source: 预览令牌来源
        lineage_record_ref: 谱系记录引用
        lineage_record_index: 谱系记录索引
        delta_shard_ref: delta 分片引用
        structural_fallback_used: 是否使用结构回退
    """
    candidate_text_fields = []
    candidate_text_ref_fields = []
    preview_token_source = None
    lineage_record_ref = None
    lineage_record_index = None
    delta_shard_ref = None
    structural_fallback_used = False
    
    # 尝试读取直接文本字段
    text_fields = [
        "text", "raw_text", "source_text", "normalized_text", 
        "preview_text"
    ]
    for field in text_fields:
        value = safe_get(candidate, field)
        if is_nonempty_text(value):
            candidate_text_fields.append({
                "field": field,
                "value_preview": as_text_preview(value)
            })
    
    # 尝试读取文本引用字段
    text_ref_fields = [
        "text_source_ref", "source_text_ref"
    ]
    for field in text_ref_fields:
        value = safe_get(candidate, field)
        if is_nonempty_text(value):
            candidate_text_ref_fields.append({
                "field": field,
                "value": value
            })
    
    # 尝试读取预览令牌
    preview_token = safe_get(candidate, "preview_token")
    normalized_preview_source = safe_get(candidate, "normalized_preview_source")
    if is_nonempty_text(preview_token):
        preview_token_source = {
            "type": "preview_token",
            "value": as_text_preview(preview_token)
        }
    elif is_nonempty_text(normalized_preview_source):
        preview_token_source = {
            "type": "normalized_preview_source",
            "value": as_text_preview(normalized_preview_source)
        }
    
    # 尝试读取谱系信息
    lineage = safe_get(candidate, "lineage", {})
    if isinstance(lineage, dict):
        lineage_text = safe_get(lineage, "text")
        lineage_raw_text = safe_get(lineage, "raw_text")
        lineage_source_text = safe_get(lineage, "source_text")
        
        if is_nonempty_text(lineage_text):
            candidate_text_fields.append({
                "field": "lineage.text",
                "value_preview": as_text_preview(lineage_text)
            })
        if is_nonempty_text(lineage_raw_text):
            candidate_text_fields.append({
                "field": "lineage.raw_text",
                "value_preview": as_text_preview(lineage_raw_text)
            })
        if is_nonempty_text(lineage_source_text):
            candidate_text_fields.append({
                "field": "lineage.source_text",
                "value_preview": as_text_preview(lineage_source_text)
            })
        
        record_ref = safe_get(lineage, "record_ref")
        record_index = safe_get(lineage, "record_index")
        
        if is_nonempty_text(record_ref):
            lineage_record_ref = record_ref
        if record_index is not None:
            lineage_record_index = record_index
    
    # 尝试读取 delta shard 引用
    delta_shard_id = safe_get(candidate, "source_delta_shard_id")
    if is_nonempty_text(delta_shard_id):
        delta_shard_ref = delta_shard_id
    
    # 检查是否有结构化回退
    compact_item_id = safe_get(candidate, "compact_item_id")
    signature = safe_get(candidate, "signature")
    
    if not candidate_text_fields and not candidate_text_ref_fields and \
       preview_token_source is None and lineage_record_ref is None and \
       delta_shard_ref is None:
        # 如果只有 compact_item_id 或 signature，则使用结构回退
        if is_nonempty_text(compact_item_id) or is_nonempty_text(signature):
            structural_fallback_used = True
    
    return {
        "candidate_text_fields": candidate_text_fields,
        "candidate_text_ref_fields": candidate_text_ref_fields,
        "preview_token_source": preview_token_source,
        "lineage_record_ref": lineage_record_ref,
        "lineage_record_index": lineage_record_index,
        "delta_shard_ref": delta_shard_ref,
        "structural_fallback_used": structural_fallback_used
    }


# ==================== 7. resolve_text_source_mode ====================

def resolve_text_source_mode(source_info: Dict[str, Any]) -> str:
    """
    解析文本源模式
    
    规则优先级:
    1. direct_text_field
    2. text_ref_field
    3. lineage_record_ref
    4. delta_shard_ref
    5. preview_token_backed
    6. structural_fallback_only
    """
    candidate_text_fields = source_info.get("candidate_text_fields", [])
    candidate_text_ref_fields = source_info.get("candidate_text_ref_fields", [])
    preview_token_source = source_info.get("preview_token_source")
    lineage_record_ref = source_info.get("lineage_record_ref")
    lineage_record_index = source_info.get("lineage_record_index")
    delta_shard_ref = source_info.get("delta_shard_ref")
    structural_fallback_used = source_info.get("structural_fallback_used", False)
    
    # 如果存在 direct text 字段
    if len(candidate_text_fields) > 0:
        return "direct_text_field"
    
    # 如果存在 text ref 字段
    if len(candidate_text_ref_fields) > 0:
        return "text_ref_field"
    
    # 如果存在 lineage record ref / record index
    if lineage_record_ref is not None or lineage_record_index is not None:
        return "lineage_record_ref"
    
    # 如果存在 delta shard ref
    if delta_shard_ref is not None:
        return "delta_shard_ref"
    
    # 如果只有 preview token / normalized preview
    if preview_token_source is not None:
        return "preview_token_backed"
    
    # 否则
    if structural_fallback_used:
        return "structural_fallback_only"
    
    return "structural_fallback_only"


# ==================== 8. build_text_source_resolution_candidate ====================

def build_text_source_resolution_candidate(
    candidate: Dict[str, Any],
    candidate_index: int
) -> Dict[str, Any]:
    """
    从 consumption candidate 构建文本源解析候选
    
    返回包含完整文本源解析信息的候选对象
    """
    # 提取文本源信息
    source_info = extract_candidate_text_sources(candidate)
    
    # 解析文本源模式
    text_source_resolution_mode = resolve_text_source_mode(source_info)
    
    # 提取基本字段
    compact_item_id = safe_get(candidate, "compact_item_id")
    consumption_candidate_id = safe_get(candidate, "consumption_candidate_id")
    source_delta_shard_id = safe_get(candidate, "source_delta_shard_id")
    record_index = safe_get(candidate, "record_index")
    lineage = safe_get(candidate, "lineage", {})
    signature = safe_get(candidate, "signature")
    runtime_tier = safe_get(candidate, "runtime_tier")
    
    # 判断是否有文本源
    text_source_found = (
        len(source_info["candidate_text_fields"]) > 0 or
        len(source_info["candidate_text_ref_fields"]) > 0 or
        source_info["lineage_record_ref"] is not None or
        source_info["lineage_record_index"] is not None or
        source_info["delta_shard_ref"] is not None or
        source_info["preview_token_source"] is not None
    )
    
    # 确定文本源字段
    text_source_field = None
    if len(source_info["candidate_text_fields"]) > 0:
        text_source_field = source_info["candidate_text_fields"][0]["field"]
    
    # 确定文本源引用
    text_source_ref = None
    if len(source_info["candidate_text_ref_fields"]) > 0:
        text_source_ref = source_info["candidate_text_ref_fields"][0]["value"]
    
    # 生成归一化文本预览
    normalized_text_preview = ""
    if len(source_info["candidate_text_fields"]) > 0:
        # 优先 direct text 截断
        normalized_text_preview = source_info["candidate_text_fields"][0]["value_preview"]
    elif source_info["preview_token_source"] is not None:
        # 其次 preview_token / normalized_preview_source
        normalized_text_preview = source_info["preview_token_source"]["value"]
    elif is_nonempty_text(signature):
        # 其次 signature
        normalized_text_preview = as_text_preview(signature)
    
    # 判断是否准备就绪
    text_source_resolution_ready = (
        (consumption_candidate_id is not None or compact_item_id is not None) and
        text_source_resolution_mode != ""
    )
    
    return {
        "text_source_resolution_candidate_id": f"tsrc_{candidate_index:04d}",
        "compact_item_id": compact_item_id,
        "consumption_candidate_id": consumption_candidate_id,
        "source_delta_shard_id": source_delta_shard_id,
        "record_index": record_index,
        "lineage": lineage,
        "signature": signature,
        "runtime_tier": runtime_tier,
        "candidate_text_fields": source_info["candidate_text_fields"],
        "candidate_text_ref_fields": source_info["candidate_text_ref_fields"],
        "preview_token_source": source_info["preview_token_source"],
        "lineage_record_ref": source_info["lineage_record_ref"],
        "lineage_record_index": source_info["lineage_record_index"],
        "delta_shard_ref": source_info["delta_shard_ref"],
        "structural_fallback_used": source_info["structural_fallback_used"],
        "text_source_found": text_source_found,
        "text_source_field": text_source_field,
        "text_source_ref": text_source_ref,
        "normalized_text_preview": normalized_text_preview,
        "text_source_resolution_mode": text_source_resolution_mode,
        "text_source_resolution_ready": text_source_resolution_ready
    }


# ==================== 9. build_text_source_resolution_candidates ====================

def build_text_source_resolution_candidates(
    consumption_input_envelope: Dict[str, Any]
) -> Dict[str, Any]:
    """
    从 consumption input envelope 构建文本源解析候选列表
    """
    consumption_candidates = safe_get(consumption_input_envelope, "consumption_candidates", [])
    
    candidates = []
    for idx, candidate in enumerate(consumption_candidates):
        resolution_candidate = build_text_source_resolution_candidate(candidate, idx)
        candidates.append(resolution_candidate)
    
    # 统计准备就绪的数量
    ready_count = sum(1 for c in candidates if c["text_source_resolution_ready"])
    
    return {
        "schema_version": "1.0",
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "source_dynamics_semantic_consumption_version": SOURCE_DYNAMICS_SEMANTIC_CONSUMPTION_VERSION,
        "large_corpus_policy": LARGE_CORPUS_POLICY,
        "text_source_resolution_candidate_count": len(candidates),
        "text_source_resolution_ready_count": ready_count,
        "text_source_resolution_candidates": candidates
    }


# ==================== 10. build_text_source_normalization_registry ====================

def build_text_source_normalization_registry(
    resolution_candidates: Dict[str, Any]
) -> Dict[str, Any]:
    """
    构建文本源归一化注册表
    """
    candidates = resolution_candidates.get("text_source_resolution_candidates", [])
    candidate_count = len(candidates)
    
    # 统计各种模式的数量
    direct_text_field_count = 0
    text_ref_field_count = 0
    lineage_record_ref_count = 0
    delta_shard_ref_count = 0
    preview_token_backed_count = 0
    structural_fallback_only_count = 0
    
    text_source_found_count = 0
    text_source_missing_count = 0
    text_source_resolution_ready_count = 0
    
    source_resolution_mode_counts = {}
    
    for candidate in candidates:
        mode = candidate.get("text_source_resolution_mode", "")
        source_resolution_mode_counts[mode] = source_resolution_mode_counts.get(mode, 0) + 1
        
        if candidate.get("text_source_found", False):
            text_source_found_count += 1
        else:
            text_source_missing_count += 1
        
        if candidate.get("text_source_resolution_ready", False):
            text_source_resolution_ready_count += 1
        
        if mode == "direct_text_field":
            direct_text_field_count += 1
        elif mode == "text_ref_field":
            text_ref_field_count += 1
        elif mode == "lineage_record_ref":
            lineage_record_ref_count += 1
        elif mode == "delta_shard_ref":
            delta_shard_ref_count += 1
        elif mode == "preview_token_backed":
            preview_token_backed_count += 1
        elif mode == "structural_fallback_only":
            structural_fallback_only_count += 1
    
    # 计算归一化文本源数量
    normalized_text_source_count = (
        direct_text_field_count + 
        text_ref_field_count + 
        lineage_record_ref_count + 
        delta_shard_ref_count + 
        preview_token_backed_count
    )
    
    # 判断成功状态
    text_source_recovery_success = normalized_text_source_count > 0
    source_normalization_ready = (
        candidate_count > 0 and 
        text_source_resolution_ready_count == candidate_count
    )
    large_corpus_ingestion_allowed = normalized_text_source_count > 0
    
    return {
        "schema_version": "1.0",
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "candidate_count": candidate_count,
        "text_source_resolution_ready_count": text_source_resolution_ready_count,
        "text_source_found_count": text_source_found_count,
        "text_source_missing_count": text_source_missing_count,
        "normalized_text_source_count": normalized_text_source_count,
        "direct_text_field_count": direct_text_field_count,
        "text_ref_field_count": text_ref_field_count,
        "lineage_record_ref_count": lineage_record_ref_count,
        "delta_shard_ref_count": delta_shard_ref_count,
        "preview_token_backed_count": preview_token_backed_count,
        "structural_fallback_only_count": structural_fallback_only_count,
        "structural_fallback_dependency_count": structural_fallback_only_count,
        "source_resolution_mode_counts": source_resolution_mode_counts,
        "text_source_recovery_success": text_source_recovery_success,
        "source_normalization_ready": source_normalization_ready,
        "large_corpus_ingestion_allowed": large_corpus_ingestion_allowed
    }


# ==================== 11. build_source_normalization_handoff ====================

def build_source_normalization_handoff(
    registry: Dict[str, Any],
    close_handoff: Optional[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    构建来源归一化交接文档
    """
    candidate_count = registry.get("candidate_count", 0)
    text_source_found_count = registry.get("text_source_found_count", 0)
    normalized_text_source_count = registry.get("normalized_text_source_count", 0)
    structural_fallback_dependency_count = registry.get("structural_fallback_dependency_count", 0)
    source_resolution_mode_counts = registry.get("source_resolution_mode_counts", {})
    
    source_normalization_ready = registry.get("source_normalization_ready", False)
    text_source_recovery_success = registry.get("text_source_recovery_success", False)
    large_corpus_ingestion_allowed = registry.get("large_corpus_ingestion_allowed", False)
    
    # 确定下一步路由
    if large_corpus_ingestion_allowed:
        next_primary_route = "large_corpus_ingestion_and_sharding"
        next_primary_file_expected = "LARGE-CORPUS-GENERALIZATION-7.1.py"
        fallback_route = ""
        fallback_file_expected = ""
        recommended_first_task_cn = "大规模语料注入与分片"
    else:
        next_primary_route = "source_artifact_backtrace"
        next_primary_file_expected = "LARGE-CORPUS-GENERALIZATION-7.0b.py"
        fallback_route = "source_artifact_backtrace"
        fallback_file_expected = "LARGE-CORPUS-GENERALIZATION-7.0b.py"
        recommended_first_task_cn = "正文源 artifact 回溯"
    
    recommended_first_task = next_primary_route
    
    # 判断交接是否就绪
    handoff_ready = (
        source_normalization_ready and
        candidate_count > 0 and
        next_primary_route != ""
    )
    
    return {
        "schema_version": "1.0",
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "handoff_ready": handoff_ready,
        "source_normalization_ready": source_normalization_ready,
        "text_source_recovery_success": text_source_recovery_success,
        "large_corpus_ingestion_allowed": large_corpus_ingestion_allowed,
        "candidate_count": candidate_count,
        "text_source_found_count": text_source_found_count,
        "normalized_text_source_count": normalized_text_source_count,
        "structural_fallback_dependency_count": structural_fallback_dependency_count,
        "source_resolution_mode_counts": source_resolution_mode_counts,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "fallback_route": fallback_route,
        "fallback_file_expected": fallback_file_expected,
        "recommended_first_task": recommended_first_task,
        "recommended_first_task_cn": recommended_first_task_cn,
        "handoff_receipt": ""  # 将在 summary 中填充
    }


# ==================== 12. build_large_corpus_generalization_7_0_summary ====================

def build_large_corpus_generalization_7_0_summary() -> Dict[str, Any]:
    """
    构建第七轮摘要
    """
    # 加载第六轮 close 产物
    source_close_summary = load_json(get_dynamics_semantic_consumption_6_close_summary_path())
    source_close_handoff = load_json(get_dynamics_semantic_consumption_6_handoff_path())
    source_quantum_chain_map = load_json(get_dynamics_semantic_consumption_6_quantum_chain_map_path())
    
    # 加载第五轮/第六轮入口相关产物
    runtime_main_entry = load_json(get_runtime_main_entry_path())
    compact_archive_recall_handoff = load_json(get_compact_archive_recall_handoff_path())
    compact_archive_recall_close_summary = load_json(get_compact_archive_recall_close_summary_path())
    
    # 加载 consumption 相关产物
    consumption_input_envelope = load_json(get_consumption_input_envelope_path())
    consumption_0_summary = load_json(get_dynamics_semantic_consumption_0_summary_path())
    
    # 判断加载状态
    source_close_summary_loaded = source_close_summary is not None
    source_close_handoff_loaded = source_close_handoff is not None
    source_quantum_chain_map_loaded = source_quantum_chain_map is not None
    runtime_main_entry_loaded = runtime_main_entry is not None
    compact_archive_recall_handoff_loaded = compact_archive_recall_handoff is not None
    compact_archive_recall_close_summary_loaded = compact_archive_recall_close_summary is not None
    consumption_input_envelope_loaded = consumption_input_envelope is not None
    consumption_0_summary_loaded = consumption_0_summary is not None
    
    # 判断第六轮状态
    source_close_ready = False
    source_handoff_ready = False
    round_6_chain_complete = False
    round_6_real_write_blocked_correctly = False
    previous_gate_decision = ""
    previous_gate_block_reason = ""
    
    if source_close_summary is not None:
        source_close_ready = source_close_summary.get("dynamics_semantic_consumption_6_close_ready", False)
        # 直接读取第六轮链式完整性和真实写入阻塞状态
        round_6_chain_complete = source_close_summary.get("round_6_chain_complete", False)
        round_6_real_write_blocked_correctly = source_close_summary.get("round_6_real_write_blocked_correctly", False)
    
    if source_close_handoff is not None:
        source_handoff_ready = source_close_handoff.get("handoff_ready", False)
        
        # previous_gate_decision 优先从 summary 读取，其次从 handoff 读取
        if source_close_summary is not None:
            previous_gate_decision = source_close_summary.get("semantic_attractor_gate_decision", "")
        if not previous_gate_decision and source_close_handoff is not None:
            previous_gate_decision = source_close_handoff.get("final_gate_decision", "")
        
        # previous_gate_block_reason 优先从 summary 读取，其次从 handoff 读取
        if source_close_summary is not None:
            previous_gate_block_reason = source_close_summary.get("semantic_attractor_gate_block_reason", "")
        if not previous_gate_block_reason and source_close_handoff is not None:
            previous_gate_block_reason = source_close_handoff.get("semantic_attractor_gate_block_reason", "")
    
    # 获取 consumption candidate 数量
    consumption_candidate_count = 0
    if consumption_input_envelope is not None:
        consumption_candidates = consumption_input_envelope.get("consumption_candidates", [])
        consumption_candidate_count = len(consumption_candidates)
    
    # 构建文本源解析候选
    text_source_resolution_candidates_data = None
    if consumption_input_envelope is not None:
        text_source_resolution_candidates_data = build_text_source_resolution_candidates(
            consumption_input_envelope
        )
    
    # 统计解析候选
    text_source_resolution_candidate_count = 0
    text_source_resolution_ready_count = 0
    
    if text_source_resolution_candidates_data is not None:
        text_source_resolution_candidate_count = text_source_resolution_candidates_data.get(
            "text_source_resolution_candidate_count", 0
        )
        text_source_resolution_ready_count = text_source_resolution_candidates_data.get(
            "text_source_resolution_ready_count", 0
        )
    
    # 构建归一化注册表
    text_source_normalization_registry_data = None
    if text_source_resolution_candidates_data is not None:
        text_source_normalization_registry_data = build_text_source_normalization_registry(
            text_source_resolution_candidates_data
        )
    
    # 统计注册表
    text_source_found_count = 0
    text_source_missing_count = 0
    normalized_text_source_count = 0
    direct_text_field_count = 0
    text_ref_field_count = 0
    lineage_record_ref_count = 0
    delta_shard_ref_count = 0
    preview_token_backed_count = 0
    structural_fallback_only_count = 0
    structural_fallback_dependency_count = 0
    text_source_recovery_success = False
    source_normalization_ready = False
    large_corpus_ingestion_allowed = False
    
    if text_source_normalization_registry_data is not None:
        text_source_found_count = text_source_normalization_registry_data.get("text_source_found_count", 0)
        text_source_missing_count = text_source_normalization_registry_data.get("text_source_missing_count", 0)
        normalized_text_source_count = text_source_normalization_registry_data.get("normalized_text_source_count", 0)
        direct_text_field_count = text_source_normalization_registry_data.get("direct_text_field_count", 0)
        text_ref_field_count = text_source_normalization_registry_data.get("text_ref_field_count", 0)
        lineage_record_ref_count = text_source_normalization_registry_data.get("lineage_record_ref_count", 0)
        delta_shard_ref_count = text_source_normalization_registry_data.get("delta_shard_ref_count", 0)
        preview_token_backed_count = text_source_normalization_registry_data.get("preview_token_backed_count", 0)
        structural_fallback_only_count = text_source_normalization_registry_data.get("structural_fallback_only_count", 0)
        structural_fallback_dependency_count = text_source_normalization_registry_data.get("structural_fallback_dependency_count", 0)
        text_source_recovery_success = text_source_normalization_registry_data.get("text_source_recovery_success", False)
        source_normalization_ready = text_source_normalization_registry_data.get("source_normalization_ready", False)
        large_corpus_ingestion_allowed = text_source_normalization_registry_data.get("large_corpus_ingestion_allowed", False)
    
    # 构建交接文档
    source_normalization_handoff_data = None
    if text_source_normalization_registry_data is not None:
        source_normalization_handoff_data = build_source_normalization_handoff(
            text_source_normalization_registry_data,
            source_close_handoff
        )
    
    # 确定下一步路由
    next_primary_route = ""
    next_primary_file_expected = ""
    
    if source_normalization_handoff_data is not None:
        next_primary_route = source_normalization_handoff_data.get("next_primary_route", "")
        next_primary_file_expected = source_normalization_handoff_data.get("next_primary_file_expected", "")
    
    # 生成 receipt
    large_corpus_generalization_7_0_receipt = ""
    if large_corpus_ingestion_allowed:
        large_corpus_generalization_7_0_receipt = (
            "large_corpus_generalization_7_0_ready__text_source_normalized_and_handoff_to_large_corpus_ingestion"
        )
    else:
        large_corpus_generalization_7_0_receipt = (
            "large_corpus_generalization_7_0_ready__source_normalization_diagnosed_and_handoff_to_source_artifact_backtrace"
        )
    
    # 更新 handoff receipt
    if source_normalization_handoff_data is not None:
        source_normalization_handoff_data["handoff_receipt"] = large_corpus_generalization_7_0_receipt
    
    # 写入输出文件
    text_source_resolution_candidates_written = False
    text_source_normalization_registry_written = False
    source_normalization_handoff_written = False
    
    if text_source_resolution_candidates_data is not None:
        text_source_resolution_candidates_written = write_json(
            get_text_source_resolution_candidates_path(),
            text_source_resolution_candidates_data
        )
    
    if text_source_normalization_registry_data is not None:
        text_source_normalization_registry_written = write_json(
            get_text_source_normalization_registry_path(),
            text_source_normalization_registry_data
        )
    
    if source_normalization_handoff_data is not None:
        source_normalization_handoff_written = write_json(
            get_source_normalization_handoff_path(),
            source_normalization_handoff_data
        )
    
    # 判断 ready 条件
    large_corpus_generalization_7_0_ready = (
        source_close_summary_loaded and
        source_close_handoff_loaded and
        source_quantum_chain_map_loaded and
        consumption_input_envelope_loaded and
        source_close_ready and
        source_handoff_ready and
        round_6_chain_complete and
        round_6_real_write_blocked_correctly and
        consumption_candidate_count > 0 and
        text_source_resolution_candidate_count == consumption_candidate_count and
        text_source_resolution_ready_count == text_source_resolution_candidate_count and
        source_normalization_ready and
        text_source_resolution_candidates_written and
        text_source_normalization_registry_written and
        source_normalization_handoff_written
    )
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_dynamics_semantic_consumption_version": SOURCE_DYNAMICS_SEMANTIC_CONSUMPTION_VERSION,
        "large_corpus_generalization_7_0_ready": large_corpus_generalization_7_0_ready,
        "source_close_summary_loaded": source_close_summary_loaded,
        "source_close_handoff_loaded": source_close_handoff_loaded,
        "source_quantum_chain_map_loaded": source_quantum_chain_map_loaded,
        "runtime_main_entry_loaded": runtime_main_entry_loaded,
        "compact_archive_recall_handoff_loaded": compact_archive_recall_handoff_loaded,
        "compact_archive_recall_close_summary_loaded": compact_archive_recall_close_summary_loaded,
        "consumption_input_envelope_loaded": consumption_input_envelope_loaded,
        "consumption_0_summary_loaded": consumption_0_summary_loaded,
        "source_close_ready": source_close_ready,
        "source_handoff_ready": source_handoff_ready,
        "round_6_chain_complete": round_6_chain_complete,
        "round_6_real_write_blocked_correctly": round_6_real_write_blocked_correctly,
        "previous_gate_decision": previous_gate_decision,
        "previous_gate_block_reason": previous_gate_block_reason,
        "consumption_candidate_count": consumption_candidate_count,
        "text_source_resolution_candidate_count": text_source_resolution_candidate_count,
        "text_source_resolution_ready_count": text_source_resolution_ready_count,
        "text_source_found_count": text_source_found_count,
        "text_source_missing_count": text_source_missing_count,
        "normalized_text_source_count": normalized_text_source_count,
        "direct_text_field_count": direct_text_field_count,
        "text_ref_field_count": text_ref_field_count,
        "lineage_record_ref_count": lineage_record_ref_count,
        "delta_shard_ref_count": delta_shard_ref_count,
        "preview_token_backed_count": preview_token_backed_count,
        "structural_fallback_only_count": structural_fallback_only_count,
        "structural_fallback_dependency_count": structural_fallback_dependency_count,
        "text_source_recovery_success": text_source_recovery_success,
        "source_normalization_ready": source_normalization_ready,
        "large_corpus_ingestion_allowed": large_corpus_ingestion_allowed,
        "text_source_resolution_candidates_written": text_source_resolution_candidates_written,
        "text_source_normalization_registry_written": text_source_normalization_registry_written,
        "source_normalization_handoff_written": source_normalization_handoff_written,
        "large_corpus_generalization_7_0_summary_written": False,  # 将在写入后更新
        "input_records_reprocessed": False,
        "record_reprocessed": False,
        "semantic_model_used": False,
        "embedding_used": False,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "large_corpus_generalization_7_0_receipt": large_corpus_generalization_7_0_receipt
    }
    
    # 写入 summary
    summary_written = write_json(
        get_large_corpus_generalization_7_0_summary_path(),
        summary
    )
    summary["large_corpus_generalization_7_0_summary_written"] = summary_written
    
    # 再次写入更新后的 summary
    if summary_written:
        write_json(
            get_large_corpus_generalization_7_0_summary_path(),
            summary
        )
    
    return summary


# ==================== 16. 打印 ====================

def print_large_corpus_generalization_7_0_summary(summary: Dict[str, Any]) -> None:
    """打印第七轮摘要"""
    print("\n" + "=" * 80)
    print("LARGE CORPUS GENERALIZATION 7.0 SUMMARY")
    print("=" * 80)
    
    # 按顺序打印字段
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_dynamics_semantic_consumption_version",
        "large_corpus_generalization_7_0_ready",
        "source_close_summary_loaded",
        "source_close_handoff_loaded",
        "source_quantum_chain_map_loaded",
        "runtime_main_entry_loaded",
        "compact_archive_recall_handoff_loaded",
        "compact_archive_recall_close_summary_loaded",
        "consumption_input_envelope_loaded",
        "consumption_0_summary_loaded",
        "source_close_ready",
        "source_handoff_ready",
        "round_6_chain_complete",
        "round_6_real_write_blocked_correctly",
        "previous_gate_decision",
        "previous_gate_block_reason",
        "consumption_candidate_count",
        "text_source_resolution_candidate_count",
        "text_source_resolution_ready_count",
        "text_source_found_count",
        "text_source_missing_count",
        "normalized_text_source_count",
        "direct_text_field_count",
        "text_ref_field_count",
        "lineage_record_ref_count",
        "delta_shard_ref_count",
        "preview_token_backed_count",
        "structural_fallback_only_count",
        "structural_fallback_dependency_count",
        "text_source_recovery_success",
        "source_normalization_ready",
        "large_corpus_ingestion_allowed",
        "text_source_resolution_candidates_written",
        "text_source_normalization_registry_written",
        "source_normalization_handoff_written",
        "large_corpus_generalization_7_0_summary_written",
        "input_records_reprocessed",
        "record_reprocessed",
        "semantic_model_used",
        "embedding_used",
        "next_primary_route",
        "next_primary_file_expected",
        "large_corpus_generalization_7_0_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("=" * 80)
    print()


# ==================== 6. 7.0 状态加载 ====================

def load_7_0_states() -> Dict[str, Any]:
    """
    读取 7.0 产物并写入 summary 状态
    """
    source_7_0_summary = load_json(get_large_corpus_generalization_7_0_summary_path())
    source_normalization_handoff = load_json(get_source_normalization_handoff_path())
    text_source_normalization_registry = load_json(get_text_source_normalization_registry_path())
    text_source_resolution_candidates = load_json(get_text_source_resolution_candidates_path())

    states = {
        "source_7_0_summary_loaded": source_7_0_summary is not None,
        "source_normalization_handoff_loaded": source_normalization_handoff is not None,
        "text_source_normalization_registry_loaded": text_source_normalization_registry is not None,
        "text_source_resolution_candidates_loaded": text_source_resolution_candidates is not None,
        "source_normalization_ready": False,
        "large_corpus_ingestion_allowed": False,
        "normalized_text_source_count": 0,
        "structural_fallback_dependency_count_from_7_0": 0
    }

    if text_source_normalization_registry:
        states["source_normalization_ready"] = text_source_normalization_registry.get("source_normalization_ready", False)
        states["large_corpus_ingestion_allowed"] = text_source_normalization_registry.get("large_corpus_ingestion_allowed", False)
        states["normalized_text_source_count"] = text_source_normalization_registry.get("normalized_text_source_count", 0)
        states["structural_fallback_dependency_count_from_7_0"] = text_source_normalization_registry.get("structural_fallback_dependency_count", 0)

    return states


# ==================== 7. 大语料输入发现与加载 ====================

def get_large_corpus_input_candidates() -> List[Dict[str, Any]]:
    """
    获取大语料输入候选
    优先级：
    1. large_corpus_input.jsonl
    2. large_corpus_input.txt
    3. 7.0 normalized_candidate_bridge (text_source_resolution_candidates)
    """
    # 1. 尝试加载 JSONL
    jsonl_path = get_large_corpus_input_candidates_path()
    if os.path.exists(jsonl_path):
        rows = load_jsonl(jsonl_path)
        if rows:
            print(f"[INFO] Loaded {len(rows)} records from {jsonl_path}")
            return [{"source_mode": "external_jsonl", "data": r} for r in rows]

    # 2. 尝试加载 TXT
    txt_path = get_large_corpus_input_txt_path()
    if os.path.exists(txt_path):
        try:
            with open(txt_path, 'r', encoding='utf-8') as f:
                lines = [line.strip() for line in f if line.strip()]
            if lines:
                print(f"[INFO] Loaded {len(lines)} lines from {txt_path}")
                return [{"source_mode": "external_txt", "data": {"text": line}} for line in lines]
        except Exception as e:
            print(f"[WARN] Failed to load {txt_path}: {e}")

    # 3. 使用 7.0 candidates
    candidates_path = get_text_source_resolution_candidates_path()
    candidates_data = load_json(candidates_path)
    if candidates_data:
        candidates = candidates_data.get("text_source_resolution_candidates", [])
        if candidates:
            print(f"[INFO] Using {len(candidates)} candidates from 7.0 resolution")
            return [{"source_mode": "normalized_candidate_bridge", "data": c} for c in candidates]

    return []


def load_external_large_corpus_input() -> List[Dict[str, Any]]:
    """
    加载外部大语料输入
    """
    return get_large_corpus_input_candidates()


def build_bridge_records_from_normalized_candidates(candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    从归一化候选构建桥接记录
    """
    records = []
    for idx, item in enumerate(candidates):
        data = item.get("data", {})
        record_id = f"bridge_{idx:04d}"
        
        # source_text_ref 规则
        source_text_ref = data.get("text_source_ref") or \
                          data.get("lineage_record_ref") or \
                          data.get("delta_shard_ref") or \
                          f"record_ref:large_corpus_7_1:{record_id}"
        
        # source_text_ref_origin 判定
        if data.get("text_source_ref"):
            origin = "text_source_ref"
        elif data.get("lineage_record_ref"):
            origin = "lineage_record_ref"
        elif data.get("delta_shard_ref"):
            origin = "delta_shard_ref"
        else:
            origin = "generated_record_ref"

        record = {
            "record_id": record_id,
            "record_index": idx,
            "source_text": data.get("normalized_text_preview", ""),
            "normalized_text": data.get("normalized_text_preview", ""),
            "source_text_ref": source_text_ref,
            "source_text_ref_origin": origin,
            "source_mode": item.get("source_mode", "normalized_candidate_bridge"),
            "lineage": data.get("lineage", {}),
            "signature": data.get("signature"),
            "source_resolution_mode": data.get("text_source_resolution_mode", "structural_fallback_only"),
            "structural_fallback_used": data.get("structural_fallback_used", False)
        }
        records.append(record)
    return records


# ==================== 8. 构建 large_corpus_records ====================

def build_large_corpus_records(input_candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    构建大语料记录
    """
    records = []
    for idx, candidate in enumerate(input_candidates):
        data = candidate.get("data", {})
        source_mode = candidate.get("source_mode", "unknown")
        record_id = f"lc_7_1_{idx:04d}"

        # source_text_ref 规则
        source_text_ref = data.get("text_source_ref") or \
                          data.get("lineage_record_ref") or \
                          data.get("delta_shard_ref") or \
                          f"record_ref:large_corpus_7_1:{record_id}"
        
        # source_text_ref_origin 判定
        if data.get("text_source_ref"):
            origin = "text_source_ref"
        elif data.get("lineage_record_ref"):
            origin = "lineage_record_ref"
        elif data.get("delta_shard_ref"):
            origin = "delta_shard_ref"
        else:
            origin = "generated_record_ref"

        # normalized_text 规则
        normalized_text = ""
        direct_text = data.get("text") or data.get("source_text") or data.get("raw_text")
        if is_nonempty_text(direct_text):
            normalized_text = direct_text
        else:
            normalized_text = data.get("normalized_text_preview", "") or \
                              data.get("preview_token_source", {}).get("value", "") or \
                              ""

        record = {
            "record_id": record_id,
            "record_index": idx,
            "source_text": data.get("source_text", data.get("text", "")),
            "normalized_text": normalized_text,
            "source_text_ref": source_text_ref,
            "source_text_ref_origin": origin,
            "source_mode": source_mode,
            "lineage": data.get("lineage", {}),
            "signature": data.get("signature"),
            "source_resolution_mode": data.get("text_source_resolution_mode", "direct_text_field" if is_nonempty_text(direct_text) else "structural_fallback_only"),
            "structural_fallback_used": data.get("structural_fallback_used", False)
        }
        records.append(record)
    return records


# ==================== 9. 写出 large_corpus_records.jsonl ====================

def write_large_corpus_records(records: List[Dict[str, Any]]) -> bool:
    """
    写出大语料记录
    """
    path = get_large_corpus_records_path()
    return write_jsonl(path, records)


# ==================== 10. 构建 delta shards ====================

def build_large_corpus_delta_shards(records: List[Dict[str, Any]], shard_size: int = 64) -> List[Dict[str, Any]]:
    """
    构建大语料 delta 分片
    """
    shards = []
    for i in range(0, len(records), shard_size):
        chunk = records[i:i + shard_size]
        shard_index = len(shards)
        shard = {
            "delta_shard_id": f"delta_shard_7_1_{shard_index:04d}",
            "shard_index": shard_index,
            "record_count": len(chunk),
            "record_refs": [r["record_id"] for r in chunk],
            "source_text_ref_count": sum(1 for r in chunk if r.get("source_text_ref")),
            "lineage_ref_count": sum(1 for r in chunk if r.get("lineage")),
            "signature_count": sum(1 for r in chunk if r.get("signature")),
            "payload_ref_only": False,
            "records": chunk
        }
        shards.append(shard)
    return shards


def write_large_corpus_delta_shards(shards: List[Dict[str, Any]]) -> bool:
    """
    写出大语料 delta 分片
    """
    path = get_large_corpus_delta_shards_path()
    return write_jsonl(path, shards)


# ==================== 11. 构建 shard manifest ====================

def build_large_corpus_shard_manifest(shards: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    构建大语料分片清单
    """
    total_records = sum(s["record_count"] for s in shards)
    total_source_text_ref = sum(s["source_text_ref_count"] for s in shards)
    total_lineage_ref = sum(s["lineage_ref_count"] for s in shards)
    total_signature = sum(s["signature_count"] for s in shards)

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "large_corpus_record_count": total_records,
        "delta_shard_count": len(shards),
        "total_sharded_record_count": total_records,
        "source_text_ref_preserved_count": total_source_text_ref,
        "lineage_preserved_count": total_lineage_ref,
        "signature_preserved_count": total_signature,
        "payload_ref_only": False,
        "shards": [
            {
                "delta_shard_id": s["delta_shard_id"],
                "shard_index": s["shard_index"],
                "record_count": s["record_count"],
                "source_text_ref_count": s["source_text_ref_count"],
                "lineage_ref_count": s["lineage_ref_count"],
                "signature_count": s["signature_count"]
            } for s in shards
        ]
    }


def write_large_corpus_shard_manifest(manifest: Dict[str, Any]) -> bool:
    """
    写出大语料分片清单
    """
    path = get_large_corpus_shard_manifest_path()
    return write_json(path, manifest)


# ==================== 12. 构建 ingestion envelope ====================

def build_large_corpus_ingestion_envelope(
    manifest: Dict[str, Any],
    structural_fallback_count: int,
    large_corpus_input_mode: str,
    records_written: bool,
    shards_written: bool,
    manifest_written: bool
) -> Dict[str, Any]:
    """
    构建大语料注入信封
    """
    ingestion_ready = (
        manifest["large_corpus_record_count"] > 0 and
        manifest["total_sharded_record_count"] == manifest["large_corpus_record_count"] and
        manifest["source_text_ref_preserved_count"] == manifest["large_corpus_record_count"] and
        records_written and
        shards_written and
        manifest_written
    )

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "source_version": "LARGE-CORPUS-GENERALIZATION-7.0",
        "large_corpus_input_mode": large_corpus_input_mode,
        "large_corpus_record_count": manifest["large_corpus_record_count"],
        "delta_shard_count": manifest["delta_shard_count"],
        "source_text_ref_preserved_count": manifest["source_text_ref_preserved_count"],
        "lineage_preserved_count": manifest["lineage_preserved_count"],
        "signature_preserved_count": manifest["signature_preserved_count"],
        "structural_fallback_dependency_count_from_7_0": structural_fallback_count,
        "large_corpus_ingestion_ready": ingestion_ready,
        "next_primary_route": "record_recovery_and_compact_generation",
        "next_primary_file_expected": "LARGE-CORPUS-GENERALIZATION-7.2.py"
    }


def write_large_corpus_ingestion_envelope(envelope: Dict[str, Any]) -> bool:
    """
    写出大语料注入信封
    """
    path = get_large_corpus_ingestion_envelope_path()
    return write_json(path, envelope)


# ==================== 13. 构建 7.1 summary ====================

def build_large_corpus_generalization_7_1_summary() -> Dict[str, Any]:
    """
    构建第七轮 (7.1) 摘要
    """
    # 1. 加载 7.0 状态
    states_7_0 = load_7_0_states()

    # 2. 获取输入候选并确定模式
    input_candidates = get_large_corpus_input_candidates()
    external_loaded = any(c["source_mode"] in ["external_jsonl", "external_txt"] for c in input_candidates)
    bridge_used = any(c["source_mode"] == "normalized_candidate_bridge" for c in input_candidates)

    large_corpus_input_mode = "normalized_candidate_bridge"
    if any(c["source_mode"] == "external_jsonl" for c in input_candidates):
        large_corpus_input_mode = "external_jsonl"
    elif any(c["source_mode"] == "external_txt" for c in input_candidates):
        large_corpus_input_mode = "external_txt"

    # 3. 构建 records
    if bridge_used and not external_loaded:
        records = build_bridge_records_from_normalized_candidates(input_candidates)
    else:
        records = build_large_corpus_records(input_candidates)

    # 4. 写出 records
    records_written = write_large_corpus_records(records)

    # 5. 构建 shards
    shards = build_large_corpus_delta_shards(records)
    shards_written = write_large_corpus_delta_shards(shards)

    # 6. 构建 manifest
    manifest = build_large_corpus_shard_manifest(shards)
    manifest_written = write_large_corpus_shard_manifest(manifest)

    # 7. 构建 envelope
    envelope = build_large_corpus_ingestion_envelope(
        manifest, 
        states_7_0["structural_fallback_dependency_count_from_7_0"],
        large_corpus_input_mode,
        records_written,
        shards_written,
        manifest_written
    )
    envelope_written = write_large_corpus_ingestion_envelope(envelope)

    # 8. 统计 source_text_ref_origin
    source_text_ref_origin_counts = {}
    for r in records:
        origin = r.get("source_text_ref_origin", "unknown")
        source_text_ref_origin_counts[origin] = source_text_ref_origin_counts.get(origin, 0) + 1

    # 9. 构建 summary
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        **states_7_0,
        "large_corpus_input_mode": large_corpus_input_mode,
        "external_large_corpus_input_loaded": external_loaded,
        "normalized_candidate_bridge_used": bridge_used,
        "large_corpus_record_count": manifest["large_corpus_record_count"],
        "delta_shard_count": manifest["delta_shard_count"],
        "total_sharded_record_count": manifest["total_sharded_record_count"],
        "source_text_ref_preserved_count": manifest["source_text_ref_preserved_count"],
        "source_text_ref_origin_counts": source_text_ref_origin_counts,
        "lineage_preserved_count": manifest["lineage_preserved_count"],
        "signature_preserved_count": manifest["signature_preserved_count"],
        "large_corpus_records_written": records_written,
        "large_corpus_delta_shards_written": shards_written,
        "large_corpus_shard_manifest_written": manifest_written,
        "large_corpus_ingestion_envelope_written": envelope_written,
        "large_corpus_generalization_7_1_summary_written": False,
        "large_corpus_ingestion_ready": envelope["large_corpus_ingestion_ready"],
        "next_primary_route": envelope["next_primary_route"],
        "next_primary_file_expected": envelope["next_primary_file_expected"],
        "large_corpus_generalization_7_1_receipt": "large_corpus_generalization_7_1_ready__large_corpus_records_sharded_and_handoff_to_record_recovery"
    }

    # 10. 写出 summary
    summary_path = get_large_corpus_generalization_7_1_summary_path()
    summary_written = write_json(summary_path, summary)
    summary["large_corpus_generalization_7_1_summary_written"] = summary_written
    if summary_written:
        write_json(summary_path, summary)

    return summary


# ==================== 14. 打印 7.1 summary ====================

def print_large_corpus_generalization_7_1_summary(summary: Dict[str, Any]) -> None:
    """打印第七轮 (7.1) 摘要"""
    print("\n" + "=" * 80)
    print("LARGE CORPUS GENERALIZATION 7.1 SUMMARY")
    print("=" * 80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_7_0_summary_loaded",
        "source_normalization_handoff_loaded",
        "text_source_normalization_registry_loaded",
        "text_source_resolution_candidates_loaded",
        "source_normalization_ready",
        "large_corpus_ingestion_allowed",
        "large_corpus_input_mode",
        "external_large_corpus_input_loaded",
        "normalized_candidate_bridge_used",
        "large_corpus_record_count",
        "delta_shard_count",
        "total_sharded_record_count",
        "source_text_ref_preserved_count",
        "source_text_ref_origin_counts",
        "lineage_preserved_count",
        "signature_preserved_count",
        "structural_fallback_dependency_count_from_7_0",
        "large_corpus_records_written",
        "large_corpus_delta_shards_written",
        "large_corpus_shard_manifest_written",
        "large_corpus_ingestion_envelope_written",
        "large_corpus_generalization_7_1_summary_written",
        "large_corpus_ingestion_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "large_corpus_generalization_7_1_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("=" * 80)
    print()


# ==================== 6. 7.1 状态加载 ====================

def load_7_1_states() -> Dict[str, Any]:
    """
    读取 7.1 产物并写入 summary 状态
    """
    source_7_1_summary = load_json(get_large_corpus_generalization_7_1_summary_path())
    source_ingestion_envelope = load_json(get_large_corpus_ingestion_envelope_path())
    source_shard_manifest = load_json(get_large_corpus_shard_manifest_path())
    source_delta_shards = load_jsonl(get_large_corpus_delta_shards_path())
    source_large_corpus_records = load_jsonl(get_large_corpus_records_path())

    states = {
        "source_7_1_summary_loaded": source_7_1_summary is not None,
        "source_ingestion_envelope_loaded": source_ingestion_envelope is not None,
        "source_shard_manifest_loaded": source_shard_manifest is not None,
        "source_delta_shards_loaded": len(source_delta_shards) > 0 if source_delta_shards is not None else False,
        "source_large_corpus_records_loaded": len(source_large_corpus_records) > 0 if source_large_corpus_records is not None else False,
        "large_corpus_ingestion_ready": False,
        "source_record_count": 0,
        "source_delta_shard_count": 0,
        "source_text_ref_preserved_count": 0,
        "lineage_preserved_count": 0,
        "signature_preserved_count": 0
    }

    if source_7_1_summary:
        states["large_corpus_ingestion_ready"] = source_7_1_summary.get("large_corpus_ingestion_ready", False)
    
    if source_shard_manifest:
        states["source_record_count"] = source_shard_manifest.get("large_corpus_record_count", 0)
        states["source_delta_shard_count"] = source_shard_manifest.get("delta_shard_count", 0)
        states["source_text_ref_preserved_count"] = source_shard_manifest.get("source_text_ref_preserved_count", 0)
        states["lineage_preserved_count"] = source_shard_manifest.get("lineage_preserved_count", 0)
        states["signature_preserved_count"] = source_shard_manifest.get("signature_preserved_count", 0)

    return states


# ==================== 7. 从 delta shard 恢复 records ====================

def recover_records_from_delta_shards(shards: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    从 delta shards 恢复 records
    """
    recovered = []
    for shard in shards:
        shard_id = shard.get("delta_shard_id", "unknown")
        shard_index = shard.get("shard_index", -1)
        records = shard.get("records", [])
        
        for record in records:
            recovered_record = {
                **record,
                "recovered_from_delta_shard_id": shard_id,
                "recovered_from_shard_index": shard_index
            }
            recovered.append(recovered_record)
    return recovered


def write_recovered_records(records: List[Dict[str, Any]]) -> bool:
    """
    写出恢复的记录
    """
    path = get_recovered_records_path()
    return write_jsonl(path, records)


# ==================== 8. 从 recovered records 生成 compact items ====================

def build_large_corpus_compact_items(recovered_records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    构建大语料 compact items
    """
    compact_items = []
    for idx, record in enumerate(recovered_records):
        record_id = record.get("record_id", f"unknown_{idx}")
        normalized_text = record.get("normalized_text", "")
        
        compact_item = {
            "compact_item_id": f"lc_compact_7_2_{idx:04d}",
            "record_ref": record_id,
            "source_text_ref": record.get("source_text_ref"),
            "source_text_ref_origin": record.get("source_text_ref_origin"),
            "lineage": record.get("lineage", {}),
            "signature": record.get("signature"),
            "runtime_tier": "active",
            "source_mode": record.get("source_mode"),
            "source_resolution_mode": record.get("source_resolution_mode"),
            "normalized_text_preview": as_text_preview(normalized_text, 160),
            "structural_fallback_used": record.get("structural_fallback_used", False),
            "payload_ref_only": True,
            "payload_ref": f"large_corpus_record:{record_id}"
        }
        compact_items.append(compact_item)
    return compact_items


def write_large_corpus_compact_items(items: List[Dict[str, Any]]) -> bool:
    """
    写出大语料 compact items
    """
    path = get_large_corpus_compact_items_path()
    return write_jsonl(path, items)


# ==================== 9. 构建 compact manifest ====================

def build_large_corpus_compact_manifest(compact_items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    构建大语料 compact manifest
    """
    total_items = len(compact_items)
    source_text_ref_count = sum(1 for item in compact_items if item.get("source_text_ref"))
    lineage_count = sum(1 for item in compact_items if item.get("lineage"))
    signature_count = sum(1 for item in compact_items if item.get("signature"))
    
    # 统计 origin
    origin_counts = {}
    for item in compact_items:
        origin = item.get("source_text_ref_origin", "unknown")
        origin_counts[origin] = origin_counts.get(origin, 0) + 1

    # 统计 runtime tier
    tier_counts = {}
    for item in compact_items:
        tier = item.get("runtime_tier", "unknown")
        tier_counts[tier] = tier_counts.get(tier, 0) + 1

    structural_fallback_count = sum(1 for item in compact_items if item.get("structural_fallback_used", False))
    payload_ref_only = all(item.get("payload_ref_only", False) for item in compact_items)

    generation_ready = (
        total_items > 0 and
        source_text_ref_count == total_items and
        lineage_count == total_items and
        signature_count == total_items and
        payload_ref_only
    )

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "recovered_record_count": total_items,
        "compact_item_count": total_items,
        "source_text_ref_preserved_count": source_text_ref_count,
        "source_text_ref_origin_counts": origin_counts,
        "compact_lineage_preserved_count": lineage_count,
        "compact_signature_preserved_count": signature_count,
        "runtime_tier_counts": tier_counts,
        "payload_ref_only": payload_ref_only,
        "structural_fallback_dependency_count": structural_fallback_count,
        "compact_generation_ready": generation_ready
    }


def write_large_corpus_compact_manifest(manifest: Dict[str, Any]) -> bool:
    """
    写出大语料 compact manifest
    """
    path = get_large_corpus_compact_manifest_path()
    return write_json(path, manifest)


# ==================== 10. 构建 7.2 summary ====================

def build_large_corpus_generalization_7_2_summary() -> Dict[str, Any]:
    """
    构建第七轮 (7.2) 摘要
    """
    # 1. 加载 7.1 状态
    states_7_1 = load_7_1_states()

    # 2. 恢复 records
    shards = load_jsonl(get_large_corpus_delta_shards_path())
    recovered_records = recover_records_from_delta_shards(shards)
    recovered_records_written = write_recovered_records(recovered_records)

    # 3. 生成 compact items
    compact_items = build_large_corpus_compact_items(recovered_records)
    compact_items_written = write_large_corpus_compact_items(compact_items)

    # 4. 构建 manifest
    manifest = build_large_corpus_compact_manifest(compact_items)
    manifest_written = write_large_corpus_compact_manifest(manifest)

    # 5. 构建 summary
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        **states_7_1,
        "recovered_record_count": len(recovered_records),
        "compact_item_count": len(compact_items),
        "source_text_ref_preserved_count": manifest["source_text_ref_preserved_count"],
        "source_text_ref_origin_counts": manifest["source_text_ref_origin_counts"],
        "compact_lineage_preserved_count": manifest["compact_lineage_preserved_count"],
        "compact_signature_preserved_count": manifest["compact_signature_preserved_count"],
        "runtime_tier_counts": manifest["runtime_tier_counts"],
        "payload_ref_only": manifest["payload_ref_only"],
        "structural_fallback_dependency_count": manifest["structural_fallback_dependency_count"],
        "recovered_records_written": recovered_records_written,
        "large_corpus_compact_items_written": compact_items_written,
        "large_corpus_compact_manifest_written": manifest_written,
        "large_corpus_generalization_7_2_summary_written": False,
        "record_recovery_ready": len(recovered_records) > 0,
        "compact_generation_ready": manifest["compact_generation_ready"],
        "next_primary_route": "runtime_schedule_and_recall_generalization",
        "next_primary_file_expected": "LARGE-CORPUS-GENERALIZATION-7.3.py",
        "large_corpus_generalization_7_2_receipt": "large_corpus_generalization_7_2_ready__records_recovered_and_compact_items_generated"
    }

    # 6. 写出 summary
    summary_path = get_large_corpus_generalization_7_2_summary_path()
    summary_written = write_json(summary_path, summary)
    summary["large_corpus_generalization_7_2_summary_written"] = summary_written
    if summary_written:
        write_json(summary_path, summary)

    return summary


# ==================== 11. 打印 7.2 summary ====================

def print_large_corpus_generalization_7_2_summary(summary: Dict[str, Any]) -> None:
    """打印第七轮 (7.2) 摘要"""
    print("\n" + "=" * 80)
    print("LARGE CORPUS GENERALIZATION 7.2 SUMMARY")
    print("=" * 80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_7_1_summary_loaded",
        "source_ingestion_envelope_loaded",
        "source_shard_manifest_loaded",
        "source_delta_shards_loaded",
        "source_large_corpus_records_loaded",
        "large_corpus_ingestion_ready",
        "source_record_count",
        "source_delta_shard_count",
        "recovered_record_count",
        "compact_item_count",
        "source_text_ref_preserved_count",
        "source_text_ref_origin_counts",
        "compact_lineage_preserved_count",
        "compact_signature_preserved_count",
        "runtime_tier_counts",
        "payload_ref_only",
        "structural_fallback_dependency_count",
        "recovered_records_written",
        "large_corpus_compact_items_written",
        "large_corpus_compact_manifest_written",
        "large_corpus_generalization_7_2_summary_written",
        "record_recovery_ready",
        "compact_generation_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "large_corpus_generalization_7_2_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("=" * 80)
    print()


# ==================== 6. 7.2 状态加载 ====================

def load_7_2_states() -> Dict[str, Any]:
    """
    读取 7.2 产物并写入 summary 状态
    """
    source_7_2_summary = load_json(get_large_corpus_generalization_7_2_summary_path())
    source_compact_manifest = load_json(get_large_corpus_compact_manifest_path())
    source_compact_items = load_jsonl(get_large_corpus_compact_items_path())
    source_recovered_records = load_jsonl(get_recovered_records_path())

    states = {
        "source_7_2_summary_loaded": source_7_2_summary is not None,
        "source_compact_manifest_loaded": source_compact_manifest is not None,
        "source_compact_items_loaded": len(source_compact_items) > 0 if source_compact_items is not None else False,
        "source_recovered_records_loaded": len(source_recovered_records) > 0 if source_recovered_records is not None else False,
        "record_recovery_ready": False,
        "compact_generation_ready": False,
        "source_compact_item_count": 0,
        "source_text_ref_preserved_count": 0,
        "compact_lineage_preserved_count": 0,
        "compact_signature_preserved_count": 0,
        "payload_ref_only": False,
        "structural_fallback_dependency_count": 0
    }

    if source_7_2_summary:
        states["record_recovery_ready"] = source_7_2_summary.get("record_recovery_ready", False)
        states["compact_generation_ready"] = source_7_2_summary.get("compact_generation_ready", False)

    if source_compact_manifest:
        states["source_compact_item_count"] = source_compact_manifest.get("compact_item_count", 0)
        states["source_text_ref_preserved_count"] = source_compact_manifest.get("source_text_ref_preserved_count", 0)
        states["compact_lineage_preserved_count"] = source_compact_manifest.get("compact_lineage_preserved_count", 0)
        states["compact_signature_preserved_count"] = source_compact_manifest.get("compact_signature_preserved_count", 0)
        states["payload_ref_only"] = source_compact_manifest.get("payload_ref_only", False)
        states["structural_fallback_dependency_count"] = source_compact_manifest.get("structural_fallback_dependency_count", 0)

    return states


# ==================== 7. 构建 runtime schedule ====================

def build_large_corpus_runtime_schedule(compact_items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    构建大语料运行时调度
    """
    active_items = []
    slow_items = []
    archive_items = []

    for item in compact_items:
        tier = item.get("runtime_tier", "active")
        schedule_item = {
            "compact_item_id": item.get("compact_item_id"),
            "record_ref": item.get("record_ref"),
            "source_text_ref": item.get("source_text_ref"),
            "source_text_ref_origin": item.get("source_text_ref_origin"),
            "runtime_tier": tier,
            "payload_ref": item.get("payload_ref"),
            "signature": item.get("signature"),
            "lineage": item.get("lineage", {}),
            "source_mode": item.get("source_mode"),
            "source_resolution_mode": item.get("source_resolution_mode")
        }
        
        if tier == "active":
            active_items.append(schedule_item)
        elif tier == "slow":
            slow_items.append(schedule_item)
        else:
            archive_items.append(schedule_item)

    schedule_ready = len(active_items) + len(slow_items) + len(archive_items) > 0

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "compact_item_count": len(compact_items),
        "active_item_count": len(active_items),
        "slow_item_count": len(slow_items),
        "archive_item_count": len(archive_items),
        "runtime_schedule_ready": schedule_ready,
        "active_items": active_items,
        "slow_items": slow_items,
        "archive_items": archive_items
    }


def write_large_corpus_runtime_schedule(schedule: Dict[str, Any]) -> bool:
    """
    写出大语料运行时调度
    """
    path = get_large_corpus_runtime_schedule_path()
    return write_json(path, schedule)


# ==================== 8. 构建 tier index ====================

def build_large_corpus_tier_index(runtime_schedule: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建大语料 tier 索引
    """
    active_index = [item["compact_item_id"] for item in runtime_schedule.get("active_items", [])]
    slow_index = [item["compact_item_id"] for item in runtime_schedule.get("slow_items", [])]
    archive_index = [item["compact_item_id"] for item in runtime_schedule.get("archive_items", [])]

    tier_counts = {
        "active": len(active_index),
        "slow": len(slow_index),
        "archive": len(archive_index)
    }

    tier_index_ready = True

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "tier_index_ready": tier_index_ready,
        "tier_counts": tier_counts,
        "active_index": active_index,
        "slow_index": slow_index,
        "archive_index": archive_index
    }


def write_large_corpus_tier_index(tier_index: Dict[str, Any]) -> bool:
    """
    写出大语料 tier 索引
    """
    path = get_large_corpus_tier_index_path()
    return write_json(path, tier_index)


# ==================== 9. 构建 recall index ====================

def build_large_corpus_recall_index(compact_items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    构建大语料召回索引
    """
    recall_index = {}
    traceable_count = 0

    for item in compact_items:
        cid = item.get("compact_item_id")
        if not cid:
            continue

        # 记录引用
        recall_index.setdefault(f"index:compact_item_id:{cid}", []).append(cid)
        
        record_ref = item.get("record_ref")
        if record_ref:
            recall_index.setdefault(f"index:record_ref:{record_ref}", []).append(cid)

        source_text_ref = item.get("source_text_ref")
        if source_text_ref:
            recall_index.setdefault(f"index:source_text_ref:{source_text_ref}", []).append(cid)
            traceable_count += 1

        signature = item.get("signature")
        if signature:
            recall_index.setdefault(f"index:signature:{signature}", []).append(cid)

        source_mode = item.get("source_mode")
        if source_mode:
            recall_index.setdefault(f"index:source_mode:{source_mode}", []).append(cid)

        source_resolution_mode = item.get("source_resolution_mode")
        if source_resolution_mode:
            recall_index.setdefault(f"index:source_resolution_mode:{source_resolution_mode}", []).append(cid)

        # Token 切分
        preview = item.get("normalized_text_preview", "")
        if preview:
            tokens = preview.split()
            for token in tokens:
                if token:
                    recall_index.setdefault(f"token:{token}", []).append(cid)

    recall_index_ready = len(recall_index) > 0

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "recall_index_ready": recall_index_ready,
        "recall_index_key_count": len(recall_index),
        "recall_index_item_ref_count": sum(len(v) for v in recall_index.values()),
        "source_text_ref_traceable_count": traceable_count,
        "recall_index": recall_index
    }


def write_large_corpus_recall_index(recall_index: Dict[str, Any]) -> bool:
    """
    写出大语料召回索引
    """
    path = get_large_corpus_recall_index_path()
    return write_json(path, recall_index)


# ==================== 10. 构建 recall probe ====================

def build_large_corpus_recall_probe(compact_items: List[Dict[str, Any]], recall_index: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建大语料召回探针
    """
    probes_data = []
    probe_items = compact_items[:10]
    hit_count = 0
    miss_count = 0

    for item in probe_items:
        cid = item.get("compact_item_id")
        record_ref = item.get("record_ref")
        source_text_ref = item.get("source_text_ref")
        signature = item.get("signature")

        record_ref_hit = cid in recall_index.get(f"index:record_ref:{record_ref}", []) if record_ref else False
        source_text_ref_hit = cid in recall_index.get(f"index:source_text_ref:{source_text_ref}", []) if source_text_ref else False
        signature_hit = cid in recall_index.get(f"index:signature:{signature}", []) if signature else False
        
        all_required_hits = record_ref_hit and source_text_ref_hit and signature_hit

        if all_required_hits:
            hit_count += 1
        else:
            miss_count += 1

        probes_data.append({
            "compact_item_id": cid,
            "record_ref_hit": record_ref_hit,
            "source_text_ref_hit": source_text_ref_hit,
            "signature_hit": signature_hit,
            "all_required_hits": all_required_hits
        })

    total_probes = len(probes_data)
    hit_ratio = hit_count / total_probes if total_probes > 0 else 0.0
    recall_probe_ready = total_probes > 0

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "recall_probe_ready": recall_probe_ready,
        "recall_probe_count": total_probes,
        "recall_probe_hit_count": hit_count,
        "recall_probe_miss_count": miss_count,
        "recall_probe_hit_ratio": hit_ratio,
        "probes": probes_data
    }


def write_large_corpus_recall_probe(probe: Dict[str, Any]) -> bool:
    """
    写出大语料召回探针
    """
    path = get_large_corpus_recall_probe_path()
    return write_json(path, probe)


# ==================== 11. 构建 7.3 summary ====================

def build_large_corpus_generalization_7_3_summary() -> Dict[str, Any]:
    """
    构建第七轮 (7.3) 摘要
    """
    # 1. 加载 7.2 状态
    states_7_2 = load_7_2_states()

    # 2. 加载 compact items
    compact_items = load_jsonl(get_large_corpus_compact_items_path())

    # 3. 构建 runtime schedule
    runtime_schedule = build_large_corpus_runtime_schedule(compact_items)
    runtime_schedule_written = write_large_corpus_runtime_schedule(runtime_schedule)

    # 4. 构建 tier index
    tier_index = build_large_corpus_tier_index(runtime_schedule)
    tier_index_written = write_large_corpus_tier_index(tier_index)

    # 5. 构建 recall index
    recall_index_data = build_large_corpus_recall_index(compact_items)
    recall_index_written = write_large_corpus_recall_index(recall_index_data)

    # 6. 构建 recall probe
    recall_probe = build_large_corpus_recall_probe(compact_items, recall_index_data["recall_index"])
    recall_probe_written = write_large_corpus_recall_probe(recall_probe)

    # 7. 判定 recall_generalization_ready
    recall_generalization_ready = (
        states_7_2["compact_generation_ready"] and
        states_7_2["source_compact_item_count"] > 0 and
        runtime_schedule["runtime_schedule_ready"] and
        tier_index["tier_index_ready"] and
        recall_index_data["recall_index_ready"] and
        recall_probe["recall_probe_ready"] and
        recall_index_data["source_text_ref_traceable_count"] == states_7_2["source_compact_item_count"] and
        recall_probe["recall_probe_hit_count"] == recall_probe["recall_probe_count"] and
        states_7_2["structural_fallback_dependency_count"] == 0
    )

    # 8. 构建 summary
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        **states_7_2,
        "active_item_count": runtime_schedule["active_item_count"],
        "slow_item_count": runtime_schedule["slow_item_count"],
        "archive_item_count": runtime_schedule["archive_item_count"],
        "recall_index_key_count": recall_index_data["recall_index_key_count"],
        "recall_index_item_ref_count": recall_index_data["recall_index_item_ref_count"],
        "recall_probe_count": recall_probe["recall_probe_count"],
        "recall_probe_hit_count": recall_probe["recall_probe_hit_count"],
        "recall_probe_miss_count": recall_probe["recall_probe_miss_count"],
        "recall_probe_hit_ratio": recall_probe["recall_probe_hit_ratio"],
        "source_text_ref_traceable_count": recall_index_data["source_text_ref_traceable_count"],
        "runtime_schedule_written": runtime_schedule_written,
        "tier_index_written": tier_index_written,
        "recall_index_written": recall_index_written,
        "recall_probe_written": recall_probe_written,
        "large_corpus_generalization_7_3_summary_written": False,
        "runtime_schedule_ready": runtime_schedule["runtime_schedule_ready"],
        "tier_index_ready": tier_index["tier_index_ready"],
        "recall_index_ready": recall_index_data["recall_index_ready"],
        "recall_probe_ready": recall_probe["recall_probe_ready"],
        "recall_generalization_ready": recall_generalization_ready,
        "next_primary_route": "dynamics_consumption_generalization",
        "next_primary_file_expected": "LARGE-CORPUS-GENERALIZATION-7.4.py",
        "large_corpus_generalization_7_3_receipt": "large_corpus_generalization_7_3_ready__runtime_schedule_and_recall_generalized"
    }

    # 9. 写出 summary
    summary_path = get_large_corpus_generalization_7_3_summary_path()
    summary_written = write_json(summary_path, summary)
    summary["large_corpus_generalization_7_3_summary_written"] = summary_written
    if summary_written:
        write_json(summary_path, summary)

    return summary


# ==================== 12. 打印 7.3 summary ====================

def print_large_corpus_generalization_7_3_summary(summary: Dict[str, Any]) -> None:
    """打印第七轮 (7.3) 摘要"""
    print("\n" + "=" * 80)
    print("LARGE CORPUS GENERALIZATION 7.3 SUMMARY")
    print("=" * 80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_7_2_summary_loaded",
        "source_compact_manifest_loaded",
        "source_compact_items_loaded",
        "source_recovered_records_loaded",
        "record_recovery_ready",
        "compact_generation_ready",
        "source_compact_item_count",
        "active_item_count",
        "slow_item_count",
        "archive_item_count",
        "recall_index_key_count",
        "recall_index_item_ref_count",
        "recall_probe_count",
        "recall_probe_hit_count",
        "recall_probe_miss_count",
        "recall_probe_hit_ratio",
        "source_text_ref_traceable_count",
        "source_text_ref_preserved_count",
        "compact_lineage_preserved_count",
        "compact_signature_preserved_count",
        "payload_ref_only",
        "structural_fallback_dependency_count",
        "runtime_schedule_written",
        "tier_index_written",
        "recall_index_written",
        "recall_probe_written",
        "large_corpus_generalization_7_3_summary_written",
        "runtime_schedule_ready",
        "tier_index_ready",
        "recall_index_ready",
        "recall_probe_ready",
        "recall_generalization_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "large_corpus_generalization_7_3_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("=" * 80)
    print()


# ==================== 6. 7.3 状态加载 ====================

def load_7_3_states() -> Dict[str, Any]:
    """
    读取 7.3 产物并写入 summary 状态
    """
    source_7_3_summary = load_json(get_large_corpus_generalization_7_3_summary_path())
    source_runtime_schedule = load_json(get_large_corpus_runtime_schedule_path())
    source_tier_index = load_json(get_large_corpus_tier_index_path())
    source_recall_index = load_json(get_large_corpus_recall_index_path())
    source_recall_probe = load_json(get_large_corpus_recall_probe_path())
    source_compact_items = load_jsonl(get_large_corpus_compact_items_path())

    states = {
        "source_7_3_summary_loaded": source_7_3_summary is not None,
        "source_runtime_schedule_loaded": source_runtime_schedule is not None,
        "source_tier_index_loaded": source_tier_index is not None,
        "source_recall_index_loaded": source_recall_index is not None,
        "source_recall_probe_loaded": source_recall_probe is not None,
        "source_compact_items_loaded": len(source_compact_items) > 0 if source_compact_items is not None else False,
        "recall_generalization_ready": False,
        "source_compact_item_count": 0,
        "active_item_count": 0,
        "slow_item_count": 0,
        "archive_item_count": 0,
        "recall_index_key_count": 0,
        "recall_probe_hit_ratio": 0.0,
        "source_text_ref_traceable_count": 0,
        "structural_fallback_dependency_count": 0
    }

    if source_7_3_summary:
        states["recall_generalization_ready"] = source_7_3_summary.get("recall_generalization_ready", False)
        states["source_compact_item_count"] = source_7_3_summary.get("source_compact_item_count", 0)
        states["active_item_count"] = source_7_3_summary.get("active_item_count", 0)
        states["slow_item_count"] = source_7_3_summary.get("slow_item_count", 0)
        states["archive_item_count"] = source_7_3_summary.get("archive_item_count", 0)
        states["recall_index_key_count"] = source_7_3_summary.get("recall_index_key_count", 0)
        states["recall_probe_hit_ratio"] = source_7_3_summary.get("recall_probe_hit_ratio", 0.0)
        states["source_text_ref_traceable_count"] = source_7_3_summary.get("source_text_ref_traceable_count", 0)
        states["structural_fallback_dependency_count"] = source_7_3_summary.get("structural_fallback_dependency_count", 0)

    return states


# ==================== 7. 构建 dynamics units ====================

def build_large_corpus_dynamics_units(compact_items: List[Dict[str, Any]], runtime_schedule: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    构建大语料动力学单元
    """
    count = len(compact_items)
    unit_q = 1.0 / count if count > 0 else 0.0
    
    # 计算平均 support_score 用于 pressure 计算
    scores = []
    for item in compact_items:
        score = 0.0
        if item.get("lineage"): score += 0.25
        if item.get("signature"): score += 0.25
        if item.get("source_text_ref"): score += 0.25
        if item.get("normalized_text_preview"): score += 0.25
        scores.append(score)
    
    mean_support = sum(scores) / count if count > 0 else 0.0

    dynamics_units = []
    for idx, item in enumerate(compact_items):
        support_score = scores[idx]
        pressure_score = abs(support_score - mean_support)
        fatigue_score = 0.0
        collapse_score = pressure_score * (1.0 + fatigue_score)

        unit = {
            "dynamics_unit_id": f"lc_dyn_7_4_{idx:04d}",
            "compact_item_id": item.get("compact_item_id"),
            "record_ref": item.get("record_ref"),
            "source_text_ref": item.get("source_text_ref"),
            "source_text_ref_origin": item.get("source_text_ref_origin"),
            "lineage": item.get("lineage", {}),
            "signature": item.get("signature"),
            "runtime_tier": item.get("runtime_tier", "active"),
            "payload_ref": item.get("payload_ref"),
            "source_mode": item.get("source_mode"),
            "source_resolution_mode": item.get("source_resolution_mode"),
            "normalized_text_preview": item.get("normalized_text_preview", ""),
            "structural_fallback_used": item.get("structural_fallback_used", False),
            "unit_q": unit_q,
            "support_score": support_score,
            "pressure_score": pressure_score,
            "fatigue_score": fatigue_score,
            "collapse_score": collapse_score,
            "competition_state": "active_competing"
        }
        dynamics_units.append(unit)
    return dynamics_units


def write_large_corpus_dynamics_units(units: List[Dict[str, Any]]) -> bool:
    """
    写出大语料动力学单元
    """
    path = get_large_corpus_dynamics_units_path()
    return write_jsonl(path, units)


# ==================== 8. 构建 competition field ====================

def build_large_corpus_competition_field(dynamics_units: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    构建大语料竞争场
    """
    count = len(dynamics_units)
    if count == 0:
        return {"competition_field_ready": False}

    total_existence_q = sum(u["unit_q"] for u in dynamics_units)
    support_scores = [u["support_score"] for u in dynamics_units]
    pressure_scores = [u["pressure_score"] for u in dynamics_units]
    fatigue_scores = [u["fatigue_score"] for u in dynamics_units]
    collapse_scores = [u["collapse_score"] for u in dynamics_units]

    sorted_support = sorted(support_scores, reverse=True)
    max_support = sorted_support[0]
    second_max_support = sorted_support[1] if len(sorted_support) > 1 else 0.0
    dominant_margin = max_support - second_max_support

    # 找出 dominant unit id
    dominant_unit_id = next((u["dynamics_unit_id"] for u in dynamics_units if u["support_score"] == max_support), "")

    source_backed_count = sum(1 for u in dynamics_units if u.get("source_text_ref"))
    structural_fallback_count = sum(1 for u in dynamics_units if u.get("structural_fallback_used", False))

    active_count = sum(1 for u in dynamics_units if u.get("runtime_tier") == "active")

    competition_field_ready = (
        count > 0 and
        abs(total_existence_q - 1.0) < 1e-9 and
        source_backed_count == count and
        structural_fallback_count == 0
    )

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "dynamics_unit_count": count,
        "active_dynamics_unit_count": active_count,
        "total_existence_q": total_existence_q,
        "max_unit_q": max(u["unit_q"] for u in dynamics_units),
        "min_unit_q": min(u["unit_q"] for u in dynamics_units),
        "mean_unit_q": sum(u["unit_q"] for u in dynamics_units) / count,
        "support_score_mean": sum(support_scores) / count,
        "support_score_max": max(support_scores),
        "support_score_min": min(support_scores),
        "pressure_score_mean": sum(pressure_scores) / count,
        "pressure_score_max": max(pressure_scores),
        "fatigue_score_mean": sum(fatigue_scores) / count,
        "collapse_score_max": max(collapse_scores),
        "dominant_unit_id": dominant_unit_id,
        "dominance_margin": dominant_margin,
        "source_backed_dynamics_unit_count": source_backed_count,
        "structural_fallback_dynamics_unit_count": structural_fallback_count,
        "competition_field_ready": competition_field_ready
    }


def write_large_corpus_competition_field(field: Dict[str, Any]) -> bool:
    """
    写出大语料竞争场
    """
    path = get_large_corpus_competition_field_path()
    return write_json(path, field)


# ==================== 9. 构建 dynamics consumption summary ====================

def build_large_corpus_dynamics_consumption_summary(dynamics_units: List[Dict[str, Any]], competition_field: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建大语料动力学消费摘要
    """
    count = len(dynamics_units)
    active_count = sum(1 for u in dynamics_units if u.get("runtime_tier") == "active")
    total_q = sum(u["unit_q"] for u in dynamics_units)
    
    support_scores = [u["support_score"] for u in dynamics_units]
    pressure_scores = [u["pressure_score"] for u in dynamics_units]
    fatigue_scores = [u["fatigue_score"] for u in dynamics_units]
    collapse_scores = [u["collapse_score"] for u in dynamics_units]

    support_dist_ready = len(set(support_scores)) > 0
    pressure_ready = all(p >= 0 for p in pressure_scores)
    fatigue_ready = all(f >= 0 for f in fatigue_scores)
    collapse_ready = all(c >= 0 for c in collapse_scores)

    dynamics_consumption_ready = (
        competition_field.get("competition_field_ready", False) and
        support_dist_ready and
        pressure_ready and
        fatigue_ready and
        collapse_ready
    )

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "dynamics_unit_count": count,
        "active_dynamics_unit_count": active_count,
        "total_existence_q": total_q,
        "support_distribution_ready": support_dist_ready,
        "dominance_margin": competition_field.get("dominance_margin", 0.0),
        "pressure_score_ready": pressure_ready,
        "fatigue_score_ready": fatigue_ready,
        "collapse_score_ready": collapse_ready,
        "competition_field_ready": competition_field.get("competition_field_ready", False),
        "source_backed_dynamics_unit_count": competition_field.get("source_backed_dynamics_unit_count", 0),
        "structural_fallback_dynamics_unit_count": competition_field.get("structural_fallback_dynamics_unit_count", 0),
        "dynamics_consumption_ready": dynamics_consumption_ready
    }


def write_large_corpus_dynamics_consumption_summary(summary: Dict[str, Any]) -> bool:
    """
    写出大语料动力学消费摘要
    """
    path = get_large_corpus_dynamics_consumption_summary_path()
    return write_json(path, summary)


# ==================== 10. 构建 7.4 summary ====================

def build_large_corpus_generalization_7_4_summary() -> Dict[str, Any]:
    """
    构建第七轮 (7.4) 摘要
    """
    # 1. 加载 7.3 状态
    states_7_3 = load_7_3_states()

    # 2. 加载 compact items 和 runtime schedule
    compact_items = load_jsonl(get_large_corpus_compact_items_path())
    runtime_schedule = load_json(get_large_corpus_runtime_schedule_path())

    # 3. 构建 dynamics units
    dynamics_units = build_large_corpus_dynamics_units(compact_items, runtime_schedule or {})
    units_written = write_large_corpus_dynamics_units(dynamics_units)

    # 4. 构建 competition field
    competition_field = build_large_corpus_competition_field(dynamics_units)
    field_written = write_large_corpus_competition_field(competition_field)

    # 5. 构建 dynamics consumption summary
    dyn_summary = build_large_corpus_dynamics_consumption_summary(dynamics_units, competition_field)
    dyn_summary_written = write_large_corpus_dynamics_consumption_summary(dyn_summary)

    # 6. 判定 readiness
    dynamics_consumption_generalization_ready = dyn_summary.get("dynamics_consumption_ready", False)

    # 7. 构建 summary
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        **states_7_3,
        "dynamics_unit_count": len(dynamics_units),
        "active_dynamics_unit_count": competition_field.get("active_dynamics_unit_count", 0),
        "total_existence_q": competition_field.get("total_existence_q", 0.0),
        "support_distribution_ready": dyn_summary.get("support_distribution_ready", False),
        "dominance_margin": dyn_summary.get("dominance_margin", 0.0),
        "pressure_score_ready": dyn_summary.get("pressure_score_ready", False),
        "fatigue_score_ready": dyn_summary.get("fatigue_score_ready", False),
        "collapse_score_ready": dyn_summary.get("collapse_score_ready", False),
        "competition_field_ready": dyn_summary.get("competition_field_ready", False),
        "source_backed_dynamics_unit_count": dyn_summary.get("source_backed_dynamics_unit_count", 0),
        "structural_fallback_dynamics_unit_count": dyn_summary.get("structural_fallback_dynamics_unit_count", 0),
        "large_corpus_dynamics_units_written": units_written,
        "large_corpus_competition_field_written": field_written,
        "large_corpus_dynamics_consumption_summary_written": dyn_summary_written,
        "large_corpus_generalization_7_4_summary_written": False,
        "dynamics_consumption_generalization_ready": dynamics_consumption_generalization_ready,
        "next_primary_route": "semantic_consumption_generalization",
        "next_primary_file_expected": "LARGE-CORPUS-GENERALIZATION-7.5.py",
        "large_corpus_generalization_7_4_receipt": "large_corpus_generalization_7_4_ready__dynamics_units_and_competition_field_generated"
    }

    # 8. 写出 summary
    summary_path = get_large_corpus_generalization_7_4_summary_path()
    summary_written = write_json(summary_path, summary)
    summary["large_corpus_generalization_7_4_summary_written"] = summary_written
    if summary_written:
        write_json(summary_path, summary)

    return summary


# ==================== 11. 打印 7.4 summary ====================

def print_large_corpus_generalization_7_4_summary(summary: Dict[str, Any]) -> None:
    """打印第七轮 (7.4) 摘要"""
    print("\n" + "=" * 80)
    print("LARGE CORPUS GENERALIZATION 7.4 SUMMARY")
    print("=" * 80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_7_3_summary_loaded",
        "source_runtime_schedule_loaded",
        "source_tier_index_loaded",
        "source_recall_index_loaded",
        "source_recall_probe_loaded",
        "source_compact_items_loaded",
        "recall_generalization_ready",
        "source_compact_item_count",
        "active_item_count",
        "slow_item_count",
        "archive_item_count",
        "recall_index_key_count",
        "recall_probe_hit_ratio",
        "source_text_ref_traceable_count",
        "structural_fallback_dependency_count",
        "dynamics_unit_count",
        "active_dynamics_unit_count",
        "total_existence_q",
        "support_distribution_ready",
        "dominance_margin",
        "pressure_score_ready",
        "fatigue_score_ready",
        "collapse_score_ready",
        "competition_field_ready",
        "source_backed_dynamics_unit_count",
        "structural_fallback_dynamics_unit_count",
        "large_corpus_dynamics_units_written",
        "large_corpus_competition_field_written",
        "large_corpus_dynamics_consumption_summary_written",
        "large_corpus_generalization_7_4_summary_written",
        "dynamics_consumption_generalization_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "large_corpus_generalization_7_4_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("=" * 80)
    print()


# ==================== 6. 7.4 状态加载 ====================

def load_7_4_states() -> Dict[str, Any]:
    """
    读取 7.4 产物并写入 summary 状态
    """
    source_7_4_summary = load_json(get_large_corpus_generalization_7_4_summary_path())
    source_dynamics_units = load_jsonl(get_large_corpus_dynamics_units_path())
    source_competition_field = load_json(get_large_corpus_competition_field_path())
    source_dynamics_consumption_summary = load_json(get_large_corpus_dynamics_consumption_summary_path())

    states = {
        "source_7_4_summary_loaded": source_7_4_summary is not None,
        "source_dynamics_units_loaded": len(source_dynamics_units) > 0 if source_dynamics_units is not None else False,
        "source_competition_field_loaded": source_competition_field is not None,
        "source_dynamics_consumption_summary_loaded": source_dynamics_consumption_summary is not None,
        "dynamics_consumption_generalization_ready": False,
        "dynamics_unit_count": 0,
        "active_dynamics_unit_count": 0,
        "total_existence_q": 0.0,
        "competition_field_ready": False,
        "source_backed_dynamics_unit_count": 0,
        "structural_fallback_dynamics_unit_count": 0,
        "support_distribution_ready": False,
        "pressure_score_ready": False,
        "fatigue_score_ready": False,
        "collapse_score_ready": False
    }

    if source_7_4_summary:
        states["dynamics_consumption_generalization_ready"] = source_7_4_summary.get("dynamics_consumption_generalization_ready", False)
        states["dynamics_unit_count"] = source_7_4_summary.get("dynamics_unit_count", 0)
        states["active_dynamics_unit_count"] = source_7_4_summary.get("active_dynamics_unit_count", 0)
        states["total_existence_q"] = source_7_4_summary.get("total_existence_q", 0.0)
        states["competition_field_ready"] = source_7_4_summary.get("competition_field_ready", False)
        states["source_backed_dynamics_unit_count"] = source_7_4_summary.get("source_backed_dynamics_unit_count", 0)
        states["structural_fallback_dynamics_unit_count"] = source_7_4_summary.get("structural_fallback_dynamics_unit_count", 0)
        states["support_distribution_ready"] = source_7_4_summary.get("support_distribution_ready", False)
        states["pressure_score_ready"] = source_7_4_summary.get("pressure_score_ready", False)
        states["fatigue_score_ready"] = source_7_4_summary.get("fatigue_score_ready", False)
        states["collapse_score_ready"] = source_7_4_summary.get("collapse_score_ready", False)

    return states


# ==================== 7. 构建 semantic consumption candidates ====================

def build_large_corpus_semantic_consumption_candidates(dynamics_units: List[Dict[str, Any]], competition_field: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    构建大语料语义消费候选
    """
    candidates = []
    for idx, unit in enumerate(dynamics_units):
        source_text_ref = unit.get("source_text_ref")
        semantic_basis_mode = "text_source_backed" if is_nonempty_text(source_text_ref) else "structural_fallback"
        
        semantic_source_trace = {
            "source_text_ref": source_text_ref,
            "signature": unit.get("signature"),
            "lineage": unit.get("lineage", {}),
            "payload_ref": unit.get("payload_ref")
        }

        semantic_weight = unit.get("unit_q", 0.0) * (1.0 + unit.get("support_score", 0.0) + unit.get("pressure_score", 0.0))

        candidate = {
            "semantic_candidate_id": f"lc_sem_candidate_7_5_{idx:04d}",
            "dynamics_unit_id": unit.get("dynamics_unit_id"),
            "compact_item_id": unit.get("compact_item_id"),
            "record_ref": unit.get("record_ref"),
            "source_text_ref": source_text_ref,
            "source_text_ref_origin": unit.get("source_text_ref_origin"),
            "lineage": unit.get("lineage", {}),
            "signature": unit.get("signature"),
            "runtime_tier": unit.get("runtime_tier", "active"),
            "payload_ref": unit.get("payload_ref"),
            "source_mode": unit.get("source_mode"),
            "source_resolution_mode": unit.get("source_resolution_mode"),
            "normalized_text_preview": unit.get("normalized_text_preview", ""),
            "unit_q": unit.get("unit_q", 0.0),
            "support_score": unit.get("support_score", 0.0),
            "pressure_score": unit.get("pressure_score", 0.0),
            "fatigue_score": unit.get("fatigue_score", 0.0),
            "collapse_score": unit.get("collapse_score", 0.0),
            "semantic_basis_mode": semantic_basis_mode,
            "semantic_source_trace": semantic_source_trace,
            "semantic_weight": semantic_weight,
            "structural_fallback_used": unit.get("structural_fallback_used", False)
        }
        candidates.append(candidate)
    return candidates


def write_large_corpus_semantic_consumption_candidates(candidates: List[Dict[str, Any]]) -> bool:
    """
    写出大语料语义消费候选
    """
    path = get_large_corpus_semantic_consumption_candidates_path()
    return write_jsonl(path, candidates)


# ==================== 8. 构建 semantic binding seeds ====================

def build_large_corpus_semantic_binding_seeds(semantic_candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    构建大语料语义绑定种子
    """
    seeds = []
    for idx, cand in enumerate(semantic_candidates):
        signature = cand.get("signature")
        source_text_ref = cand.get("source_text_ref")
        cid = cand.get("semantic_candidate_id")
        
        # binding_key 规则：优先 signature，其次 source_text_ref，最后 semantic_candidate_id
        binding_key = signature or source_text_ref or cid

        seed = {
            "semantic_binding_seed_id": f"lc_sem_seed_7_5_{idx:04d}",
            "semantic_candidate_id": cid,
            "dynamics_unit_id": cand.get("dynamics_unit_id"),
            "compact_item_id": cand.get("compact_item_id"),
            "record_ref": cand.get("record_ref"),
            "source_text_ref": source_text_ref,
            "signature": signature,
            "semantic_basis_mode": cand.get("semantic_basis_mode"),
            "semantic_weight": cand.get("semantic_weight", 0.0),
            "binding_key": binding_key,
            "binding_scope": "large_corpus_runtime_direct",
            "source_backed": cand.get("semantic_basis_mode") == "text_source_backed",
            "structural_fallback_used": cand.get("structural_fallback_used", False)
        }
        seeds.append(seed)
    return seeds


def write_large_corpus_semantic_binding_seeds(seeds: List[Dict[str, Any]]) -> bool:
    """
    写出大语料语义绑定种子
    """
    path = get_large_corpus_semantic_binding_seeds_path()
    return write_jsonl(path, seeds)


# ==================== 9. 构建 semantic attractor input shell ====================

def build_large_corpus_semantic_attractor_input_shell(binding_seeds: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    构建大语料语义吸引子输入壳
    """
    count = len(binding_seeds)
    source_backed_count = sum(1 for s in binding_seeds if s.get("source_backed", False))
    structural_fallback_count = sum(1 for s in binding_seeds if s.get("structural_fallback_used", False))
    
    weights = [s.get("semantic_weight", 0.0) for s in binding_seeds]
    total_weight = sum(weights)
    mean_weight = total_weight / count if count > 0 else 0.0
    max_weight = max(weights) if weights else 0.0
    min_weight = min(weights) if weights else 0.0

    # 统计 mode 和 scope
    mode_counts = {}
    scope_counts = {}
    for s in binding_seeds:
        m = s.get("semantic_basis_mode", "unknown")
        sc = s.get("binding_scope", "unknown")
        mode_counts[m] = mode_counts.get(m, 0) + 1
        scope_counts[sc] = scope_counts.get(sc, 0) + 1

    # 轻量预览（前 10 条）
    preview = []
    for s in binding_seeds[:10]:
        preview.append({
            "semantic_binding_seed_id": s.get("semantic_binding_seed_id"),
            "binding_key": s.get("binding_key"),
            "semantic_weight": s.get("semantic_weight"),
            "source_backed": s.get("source_backed")
        })

    attractor_ready = (
        count > 0 and
        source_backed_count == count and
        structural_fallback_count == 0
    )

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "semantic_binding_seed_count": count,
        "source_backed_seed_count": source_backed_count,
        "structural_fallback_seed_count": structural_fallback_count,
        "semantic_basis_mode_counts": mode_counts,
        "binding_scope_counts": scope_counts,
        "semantic_weight_total": total_weight,
        "semantic_weight_mean": mean_weight,
        "semantic_weight_max": max_weight,
        "semantic_weight_min": min_weight,
        "semantic_attractor_input_ready": attractor_ready,
        "binding_seeds_preview": preview
    }


def write_large_corpus_semantic_attractor_input_shell(shell: Dict[str, Any]) -> bool:
    """
    写出大语料语义吸引子输入壳
    """
    path = get_large_corpus_semantic_attractor_input_shell_path()
    return write_json(path, shell)


# ==================== 10. 构建 semantic consumption summary ====================

def build_large_corpus_semantic_consumption_summary(
    candidates: List[Dict[str, Any]], 
    binding_seeds: List[Dict[str, Any]], 
    attractor_input_shell: Dict[str, Any]
) -> Dict[str, Any]:
    """
    构建大语料语义消费摘要
    """
    cand_count = len(candidates)
    seed_count = len(binding_seeds)
    
    source_backed_cand = sum(1 for c in candidates if c.get("semantic_basis_mode") == "text_source_backed")
    source_backed_seed = sum(1 for s in binding_seeds if s.get("source_backed", False))
    
    structural_fallback_cand = sum(1 for c in candidates if c.get("structural_fallback_used", False))
    structural_fallback_seed = sum(1 for s in binding_seeds if s.get("structural_fallback_used", False))

    weights = [c.get("semantic_weight", 0.0) for c in candidates]
    total_weight = sum(weights)
    mean_weight = total_weight / cand_count if cand_count > 0 else 0.0

    # 统计 mode
    mode_counts = {}
    for c in candidates:
        m = c.get("semantic_basis_mode", "unknown")
        mode_counts[m] = mode_counts.get(m, 0) + 1

    attractor_ready = attractor_input_shell.get("semantic_attractor_input_ready", False)

    consumption_ready = (
        cand_count > 0 and
        seed_count == cand_count and
        source_backed_cand == cand_count and
        source_backed_seed == seed_count and
        structural_fallback_cand == 0 and
        structural_fallback_seed == 0 and
        attractor_ready
    )

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "semantic_candidate_count": cand_count,
        "semantic_binding_seed_count": seed_count,
        "source_backed_candidate_count": source_backed_cand,
        "source_backed_seed_count": source_backed_seed,
        "structural_fallback_candidate_count": structural_fallback_cand,
        "structural_fallback_seed_count": structural_fallback_seed,
        "semantic_basis_mode_counts": mode_counts,
        "semantic_weight_total": total_weight,
        "semantic_weight_mean": mean_weight,
        "semantic_consumption_ready": consumption_ready,
        "semantic_attractor_input_ready": attractor_ready
    }


def write_large_corpus_semantic_consumption_summary(summary: Dict[str, Any]) -> bool:
    """
    写出大语料语义消费摘要
    """
    path = get_large_corpus_semantic_consumption_summary_path()
    return write_json(path, summary)


# ==================== 11. 构建 7.5 summary ====================

def build_large_corpus_generalization_7_5_summary() -> Dict[str, Any]:
    """
    构建第七轮 (7.5) 摘要
    """
    # 1. 加载 7.4 状态
    states_7_4 = load_7_4_states()

    # 2. 加载 dynamics units 和 competition field
    dynamics_units = load_jsonl(get_large_corpus_dynamics_units_path())
    competition_field = load_json(get_large_corpus_competition_field_path())

    # 3. 构建 semantic candidates
    candidates = build_large_corpus_semantic_consumption_candidates(dynamics_units, competition_field or {})
    candidates_written = write_large_corpus_semantic_consumption_candidates(candidates)

    # 4. 构建 binding seeds
    seeds = build_large_corpus_semantic_binding_seeds(candidates)
    seeds_written = write_large_corpus_semantic_binding_seeds(seeds)

    # 5. 构建 attractor input shell
    shell = build_large_corpus_semantic_attractor_input_shell(seeds)
    shell_written = write_large_corpus_semantic_attractor_input_shell(shell)

    # 6. 构建 semantic consumption summary
    sem_summary = build_large_corpus_semantic_consumption_summary(candidates, seeds, shell)
    sem_summary_written = write_large_corpus_semantic_consumption_summary(sem_summary)

    # 7. 判定 readiness
    semantic_consumption_generalization_ready = sem_summary.get("semantic_consumption_ready", False)

    # 8. 构建 summary
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        **states_7_4,
        "semantic_candidate_count": sem_summary.get("semantic_candidate_count", 0),
        "semantic_binding_seed_count": sem_summary.get("semantic_binding_seed_count", 0),
        "source_backed_candidate_count": sem_summary.get("source_backed_candidate_count", 0),
        "source_backed_seed_count": sem_summary.get("source_backed_seed_count", 0),
        "structural_fallback_candidate_count": sem_summary.get("structural_fallback_candidate_count", 0),
        "structural_fallback_seed_count": sem_summary.get("structural_fallback_seed_count", 0),
        "semantic_basis_mode_counts": sem_summary.get("semantic_basis_mode_counts", {}),
        "semantic_weight_total": sem_summary.get("semantic_weight_total", 0.0),
        "semantic_weight_mean": sem_summary.get("semantic_weight_mean", 0.0),
        "semantic_attractor_input_ready": sem_summary.get("semantic_attractor_input_ready", False),
        "large_corpus_semantic_consumption_candidates_written": candidates_written,
        "large_corpus_semantic_binding_seeds_written": seeds_written,
        "large_corpus_semantic_attractor_input_shell_written": shell_written,
        "large_corpus_semantic_consumption_summary_written": sem_summary_written,
        "large_corpus_generalization_7_5_summary_written": False,
        "semantic_consumption_generalization_ready": semantic_consumption_generalization_ready,
        "next_primary_route": "semantic_shadow_gate_generalization",
        "next_primary_file_expected": "LARGE-CORPUS-GENERALIZATION-7.6.py",
        "large_corpus_generalization_7_5_receipt": "large_corpus_generalization_7_5_ready__semantic_candidates_and_binding_seeds_generated"
    }

    # 9. 写出 summary
    summary_path = get_large_corpus_generalization_7_5_summary_path()
    summary_written = write_json(summary_path, summary)
    summary["large_corpus_generalization_7_5_summary_written"] = summary_written
    if summary_written:
        write_json(summary_path, summary)

    return summary


# ==================== 12. 打印 7.5 summary ====================

def print_large_corpus_generalization_7_5_summary(summary: Dict[str, Any]) -> None:
    """打印第七轮 (7.5) 摘要"""
    print("\n" + "=" * 80)
    print("LARGE CORPUS GENERALIZATION 7.5 SUMMARY")
    print("=" * 80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_7_4_summary_loaded",
        "source_dynamics_units_loaded",
        "source_competition_field_loaded",
        "source_dynamics_consumption_summary_loaded",
        "dynamics_consumption_generalization_ready",
        "dynamics_unit_count",
        "active_dynamics_unit_count",
        "total_existence_q",
        "competition_field_ready",
        "source_backed_dynamics_unit_count",
        "structural_fallback_dynamics_unit_count",
        "semantic_candidate_count",
        "semantic_binding_seed_count",
        "source_backed_candidate_count",
        "source_backed_seed_count",
        "structural_fallback_candidate_count",
        "structural_fallback_seed_count",
        "semantic_basis_mode_counts",
        "semantic_weight_total",
        "semantic_weight_mean",
        "semantic_attractor_input_ready",
        "large_corpus_semantic_consumption_candidates_written",
        "large_corpus_semantic_binding_seeds_written",
        "large_corpus_semantic_attractor_input_shell_written",
        "large_corpus_semantic_consumption_summary_written",
        "large_corpus_generalization_7_5_summary_written",
        "semantic_consumption_generalization_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "large_corpus_generalization_7_5_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("=" * 80)
    print()


# ==================== 6. 7.5 状态加载 ====================

def load_8_0_states() -> Dict[str, Any]:
    """
    读取第七轮 close 与 7.7 产物
    """
    states = {}
    
    # 1. 加载 7.close summary
    try:
        with open(get_large_corpus_generalization_7_close_summary_path(), "r", encoding="utf-8") as f:
            states["source_7_close_summary"] = json.load(f)
            states["source_7_close_summary_loaded"] = True
    except Exception:
        states["source_7_close_summary"] = None
        states["source_7_close_summary_loaded"] = False

    # 2. 加载 7.close handoff
    try:
        with open(get_large_corpus_generalization_7_close_handoff_path(), "r", encoding="utf-8") as f:
            states["source_7_close_handoff"] = json.load(f)
            states["source_7_close_handoff_loaded"] = True
    except Exception:
        states["source_7_close_handoff"] = None
        states["source_7_close_handoff_loaded"] = False

    # 3. 加载 round_7_chain_manifest
    try:
        with open(get_large_corpus_round_7_chain_manifest_path(), "r", encoding="utf-8") as f:
            states["source_round_7_chain_manifest"] = json.load(f)
            states["source_round_7_chain_manifest_loaded"] = True
    except Exception:
        states["source_round_7_chain_manifest"] = None
        states["source_round_7_chain_manifest_loaded"] = False

    # 4. 加载 round_7_protocol_receipt
    try:
        with open(get_large_corpus_round_7_protocol_receipt_path(), "r", encoding="utf-8") as f:
            states["source_round_7_protocol_receipt"] = json.load(f)
            states["source_round_7_protocol_receipt_loaded"] = True
    except Exception:
        states["source_round_7_protocol_receipt"] = None
        states["source_round_7_protocol_receipt_loaded"] = False

    # 5. 加载 semantic_export_candidates
    try:
        states["source_semantic_export_candidates"] = list(load_jsonl(get_large_corpus_semantic_export_candidates_path()))
        states["source_semantic_export_candidates_loaded"] = len(states["source_semantic_export_candidates"]) > 0
    except Exception:
        states["source_semantic_export_candidates"] = []
        states["source_semantic_export_candidates_loaded"] = False

    # 6. 加载 semantic_export_readiness_bridge
    try:
        with open(get_large_corpus_semantic_export_readiness_bridge_path(), "r", encoding="utf-8") as f:
            states["source_semantic_export_readiness_bridge"] = json.load(f)
            states["source_semantic_export_readiness_bridge_loaded"] = True
    except Exception:
        states["source_semantic_export_readiness_bridge"] = None
        states["source_semantic_export_readiness_bridge_loaded"] = False

    # 7. 加载 semantic_export_manifest
    try:
        with open(get_large_corpus_semantic_export_manifest_path(), "r", encoding="utf-8") as f:
            states["source_semantic_export_manifest"] = json.load(f)
            states["source_semantic_export_manifest_loaded"] = True
    except Exception:
        states["source_semantic_export_manifest"] = None
        states["source_semantic_export_manifest_loaded"] = False
        
    return states


def normalize_ref_list(value: Any) -> List[str]:
    """
    兼容读取引用列表：None -> [], str -> [str], list -> filter empty
    """
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value else []
    if isinstance(value, list):
        return [str(v) for v in value if v]
    return [str(value)]


def is_readable_number(value: Any) -> bool:
    """
    判断 expression_weight 是否可读
    """
    if isinstance(value, (int, float)):
        return True
    if isinstance(value, str):
        try:
            float(value)
            return True
        except ValueError:
            return False
    return False


def normalize_ref_list(value: Any) -> List[str]:
    """
    兼容读取引用列表：None -> [], str -> [str], list -> filter empty
    """
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value else []
    if isinstance(value, list):
        return [str(v) for v in value if v]
    return [str(value)]


def first_nonempty(*values: Any) -> str:
    """
    返回第一个非空字符串。
    如果没有，返回 ""。
    """
    for v in values:
        if v and (not isinstance(v, str) or v.strip()):
            return str(v)
    return ""


def extract_candidate_grouping_hints(candidate: Dict[str, Any]) -> Dict[str, Any]:
    """
    从 candidate 中提取粗化分组线索。
    """
    source_text_refs = normalize_ref_list(candidate.get("source_text_refs"))
    signature_refs = normalize_ref_list(candidate.get("signature_refs"))
    
    # domain 优先级
    domain = first_nonempty(
        candidate.get("domain"),
        candidate.get("lineage", {}).get("domain") if isinstance(candidate.get("lineage"), dict) else None,
        candidate.get("metadata", {}).get("domain") if isinstance(candidate.get("metadata"), dict) else None,
        candidate.get("source_metadata", {}).get("domain") if isinstance(candidate.get("source_metadata"), dict) else None
    )
    
    # topic_cluster 优先级
    topic_cluster = first_nonempty(
        candidate.get("topic_cluster"),
        candidate.get("lineage", {}).get("topic_cluster") if isinstance(candidate.get("lineage"), dict) else None,
        candidate.get("metadata", {}).get("topic_cluster") if isinstance(candidate.get("metadata"), dict) else None,
        candidate.get("source_metadata", {}).get("topic_cluster") if isinstance(candidate.get("source_metadata"), dict) else None
    )
    
    # tags 优先级
    tags_raw = first_nonempty(
        candidate.get("tags"),
        candidate.get("lineage", {}).get("tags") if isinstance(candidate.get("lineage"), dict) else None,
        candidate.get("metadata", {}).get("tags") if isinstance(candidate.get("metadata"), dict) else None,
        candidate.get("source_metadata", {}).get("tags") if isinstance(candidate.get("source_metadata"), dict) else None
    )
    tags = normalize_ref_list(tags_raw)
    primary_tag = tags[0] if tags else "missing_tag"
    
    binding_scope = candidate.get("binding_scope") or "default_scope"
    binding_key = candidate.get("binding_key") or "missing_binding_key"
    primary_source_text_ref = source_text_refs[0] if source_text_refs else "missing_source_text_ref"
    primary_signature_ref = signature_refs[0] if signature_refs else "missing_signature_ref"
    
    return {
        "expression_frame_candidate_id": candidate.get("expression_frame_candidate_id"),
        "binding_scope": binding_scope,
        "binding_key": binding_key,
        "domain": domain or "missing_domain",
        "topic_cluster": topic_cluster or "missing_topic_cluster",
        "primary_tag": primary_tag,
        "primary_source_text_ref": primary_source_text_ref,
        "primary_signature_ref": primary_signature_ref
    }


def build_coarse_key_variants(hints: Dict[str, Any]) -> Dict[str, str]:
    """
    返回这些 key。
    """
    return {
        "strict_key": f"{hints['binding_scope']}::{hints['binding_key']}::{hints['primary_signature_ref']}",
        "binding_key": f"{hints['binding_scope']}::{hints['binding_key']}",
        "domain_key": hints['domain'],
        "domain_topic_key": f"{hints['domain']}::{hints['topic_cluster']}",
        "tag_key": hints['primary_tag'],
        "source_key": hints['primary_source_text_ref'],
        "scope_key": hints['binding_scope']
    }


def build_group_stats_for_key(candidates: List[Dict[str, Any]], key_name: str) -> Dict[str, Any]:
    """
    对所有 candidates 按 key_name 分组并统计。
    """
    groups = {}
    for c in candidates:
        hints = extract_candidate_grouping_hints(c)
        keys = build_coarse_key_variants(hints)
        k = keys.get(key_name, "unknown")
        if k not in groups:
            groups[k] = []
        groups[k].append(c)
    
    group_count = len(groups)
    candidate_count = sum(len(members) for members in groups.values())
    single_member_group_count = sum(1 for members in groups.values() if len(members) == 1)
    multi_member_group_count = sum(1 for members in groups.values() if len(members) > 1)
    max_group_size = max((len(members) for members in groups.values()), default=0)
    mean_group_size = candidate_count / group_count if group_count > 0 else 0
    
    # top_groups
    sorted_groups = sorted(groups.items(), key=lambda x: len(x[1]), reverse=True)
    top_groups = []
    for gk, members in sorted_groups[:20]:
        sample_refs = [m.get("expression_frame_candidate_id") for m in members[:10]]
        top_groups.append({
            "group_key": gk,
            "candidate_count": len(members),
            "sample_candidate_refs": sample_refs
        })
    
    return {
        "key_name": key_name,
        "candidate_count": candidate_count,
        "group_count": group_count,
        "single_member_group_count": single_member_group_count,
        "multi_member_group_count": multi_member_group_count,
        "max_group_size": max_group_size,
        "mean_group_size": mean_group_size,
        "top_groups": top_groups
    }


def build_expression_group_coarsening_probe(candidates: List[Dict[str, Any]], strict_groups: List[Dict[str, Any]], manifest_8_2: Dict[str, Any]) -> Dict[str, Any]:
    """
    对以下 key 生成 stats。
    """
    key_names = [
        "strict_key",
        "binding_key",
        "domain_key",
        "domain_topic_key",
        "tag_key",
        "source_key",
        "scope_key"
    ]
    
    stats_map = {}
    for kn in key_names:
        stats_map[kn] = build_group_stats_for_key(candidates, kn)
    
    # best_coarse_key 选择规则
    best_coarse_key = "none"
    best_coarse_group_count = 0
    best_coarse_multi_member_group_count = 0
    best_coarse_max_group_size = 0
    
    priority_keys = ["domain_topic_key", "tag_key", "domain_key", "binding_key", "scope_key"]
    
    for pk in priority_keys:
        s = stats_map[pk]
        if s["multi_member_group_count"] > 0 and s["group_count"] > 1:
            best_coarse_key = pk
            best_coarse_group_count = s["group_count"]
            best_coarse_multi_member_group_count = s["multi_member_group_count"]
            best_coarse_max_group_size = s["max_group_size"]
            break
    
    coarsening_probe_ready = (
        len(candidates) > 0 and
        stats_map["strict_key"]["group_count"] > 0 and
        any(stats_map[k]["group_count"] > 0 for k in key_names)
    )
    
    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "source_candidate_count": len(candidates),
        "source_8_2_expression_group_count": manifest_8_2.get("expression_frame_group_count", 0),
        "source_8_2_single_member_group_count": manifest_8_2.get("single_member_group_count", 0),
        "source_8_2_multi_member_group_count": manifest_8_2.get("multi_member_group_count", 0),
        "strict_key_stats": stats_map["strict_key"],
        "binding_key_stats": stats_map["binding_key"],
        "domain_key_stats": stats_map["domain_key"],
        "domain_topic_key_stats": stats_map["domain_topic_key"],
        "tag_key_stats": stats_map["tag_key"],
        "source_key_stats": stats_map["source_key"],
        "scope_key_stats": stats_map["scope_key"],
        "best_coarse_key": best_coarse_key,
        "best_coarse_group_count": best_coarse_group_count,
        "best_coarse_multi_member_group_count": best_coarse_multi_member_group_count,
        "best_coarse_max_group_size": best_coarse_max_group_size,
        "coarsening_probe_ready": coarsening_probe_ready
    }


def build_expression_group_coarsening_samples(probe: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    从每个 key stats 的 top_groups 中抽样写入 jsonl。
    """
    samples = []
    key_names = [
        "strict_key_stats",
        "binding_key_stats",
        "domain_key_stats",
        "domain_topic_key_stats",
        "tag_key_stats",
        "source_key_stats",
        "scope_key_stats"
    ]
    
    for kn in key_names:
        stats = probe.get(kn, {})
        top_groups = stats.get("top_groups", [])
        for tg in top_groups[:20]:
            samples.append({
                "key_name": stats.get("key_name"),
                "group_key": tg.get("group_key"),
                "candidate_count": tg.get("candidate_count"),
                "sample_candidate_refs": tg.get("sample_candidate_refs")
            })
    return samples


def build_output_feedback_shadow_8_2_1_handoff(probe: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建交接文件。
    """
    output_feedback_shadow_8_2_1_ready = probe.get("coarsening_probe_ready", False)
    
    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "output_feedback_shadow_8_2_1_ready": output_feedback_shadow_8_2_1_ready,
        "source_candidate_count": probe.get("source_candidate_count", 0),
        "source_8_2_expression_group_count": probe.get("source_8_2_expression_group_count", 0),
        "best_coarse_key": probe.get("best_coarse_key"),
        "best_coarse_group_count": probe.get("best_coarse_group_count", 0),
        "best_coarse_multi_member_group_count": probe.get("best_coarse_multi_member_group_count", 0),
        "best_coarse_max_group_size": probe.get("best_coarse_max_group_size", 0),
        "coarsening_probe_ready": probe.get("coarsening_probe_ready", False),
        "real_expression_write_allowed": False,
        "real_output_write_allowed": False,
        "real_feedback_write_allowed": False,
        "next_primary_route": "expression_group_feedback_shadow_observation",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.3.py",
        "handoff_ready": output_feedback_shadow_8_2_1_ready
    }


def build_output_feedback_shadow_8_2_1_summary() -> Dict[str, Any]:
    """
    构建摘要。
    """
    states = load_8_2_1_states()
    
    candidates = states.get("candidates", [])
    manifest_8_2 = states.get("manifest_8_2", {})
    
    # 运行探针逻辑
    probe = build_expression_group_coarsening_probe(candidates, [], manifest_8_2)
    samples = build_expression_group_coarsening_samples(probe)
    handoff = build_output_feedback_shadow_8_2_1_handoff(probe)
    
    # 写出文件
    with open(get_expression_group_coarsening_probe_path(), 'w', encoding='utf-8') as f:
        json.dump(probe, f, ensure_ascii=False, indent=2)
    
    with open(get_expression_group_coarsening_samples_path(), 'w', encoding='utf-8') as f:
        for s in samples:
            f.write(json.dumps(s, ensure_ascii=False) + '\n')
    
    with open(get_output_feedback_shadow_8_2_1_handoff_path(), 'w', encoding='utf-8') as f:
        json.dump(handoff, f, ensure_ascii=False, indent=2)
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_8_1_1_summary_loaded": states.get("source_8_1_1_summary_loaded", False),
        "source_8_1_1_handoff_loaded": states.get("source_8_1_1_handoff_loaded", False),
        "source_expression_frame_candidates_after_void_boundary_loaded": states.get("source_expression_frame_candidates_after_void_boundary_loaded", False),
        "source_8_2_summary_loaded": states.get("source_8_2_summary_loaded", False),
        "source_8_2_handoff_loaded": states.get("source_8_2_handoff_loaded", False),
        "source_expression_frame_groups_loaded": states.get("source_expression_frame_groups_loaded", False),
        "source_expression_frame_group_manifest_loaded": states.get("source_expression_frame_group_manifest_loaded", False),
        "output_feedback_shadow_8_1_1_ready": states.get("output_feedback_shadow_8_1_1_ready", False),
        "output_feedback_shadow_8_2_ready": states.get("output_feedback_shadow_8_2_ready", False),
        "source_candidate_count": probe.get("source_candidate_count", 0),
        "source_8_2_expression_group_count": probe.get("source_8_2_expression_group_count", 0),
        "source_8_2_single_member_group_count": probe.get("source_8_2_single_member_group_count", 0),
        "source_8_2_multi_member_group_count": probe.get("source_8_2_multi_member_group_count", 0),
        "strict_key_group_count": probe.get("strict_key_stats", {}).get("group_count", 0),
        "strict_key_multi_member_group_count": probe.get("strict_key_stats", {}).get("multi_member_group_count", 0),
        "binding_key_group_count": probe.get("binding_key_stats", {}).get("group_count", 0),
        "binding_key_multi_member_group_count": probe.get("binding_key_stats", {}).get("multi_member_group_count", 0),
        "domain_key_group_count": probe.get("domain_key_stats", {}).get("group_count", 0),
        "domain_key_multi_member_group_count": probe.get("domain_key_stats", {}).get("multi_member_group_count", 0),
        "domain_topic_key_group_count": probe.get("domain_topic_key_stats", {}).get("group_count", 0),
        "domain_topic_key_multi_member_group_count": probe.get("domain_topic_key_stats", {}).get("multi_member_group_count", 0),
        "tag_key_group_count": probe.get("tag_key_stats", {}).get("group_count", 0),
        "tag_key_multi_member_group_count": probe.get("tag_key_stats", {}).get("multi_member_group_count", 0),
        "source_key_group_count": probe.get("source_key_stats", {}).get("group_count", 0),
        "source_key_multi_member_group_count": probe.get("source_key_stats", {}).get("multi_member_group_count", 0),
        "scope_key_group_count": probe.get("scope_key_stats", {}).get("group_count", 0),
        "scope_key_multi_member_group_count": probe.get("scope_key_stats", {}).get("multi_member_group_count", 0),
        "best_coarse_key": probe.get("best_coarse_key"),
        "best_coarse_group_count": probe.get("best_coarse_group_count", 0),
        "best_coarse_multi_member_group_count": probe.get("best_coarse_multi_member_group_count", 0),
        "best_coarse_max_group_size": probe.get("best_coarse_max_group_size", 0),
        "coarsening_probe_ready": probe.get("coarsening_probe_ready", False),
        "payload_ref_only": True,
        "real_expression_write_allowed": False,
        "real_output_write_allowed": False,
        "real_feedback_write_allowed": False,
        "expression_group_coarsening_probe_written": True,
        "expression_group_coarsening_samples_written": True,
        "output_feedback_shadow_8_2_1_handoff_written": True,
        "output_feedback_shadow_8_2_1_summary_written": True,
        "output_feedback_shadow_8_2_1_ready": states.get("output_feedback_shadow_8_2_1_ready", False),
        "next_primary_route": "expression_group_feedback_shadow_observation",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.3.py",
        "output_feedback_shadow_8_2_1_receipt": "output_feedback_shadow_8_2_1_ready__expression_group_coarsening_probe_generated" if states.get("output_feedback_shadow_8_2_1_ready", False) else "output_feedback_shadow_8_2_1_blocked__expression_group_coarsening_probe_incomplete"
    }
    
    # 判定 ready
    s = summary
    summary["output_feedback_shadow_8_2_1_ready"] = (
        s["source_8_1_1_summary_loaded"] == True and
        s["source_8_1_1_handoff_loaded"] == True and
        s["source_expression_frame_candidates_after_void_boundary_loaded"] == True and
        s["source_8_2_summary_loaded"] == True and
        s["source_8_2_handoff_loaded"] == True and
        s["source_expression_frame_groups_loaded"] == True and
        s["source_expression_frame_group_manifest_loaded"] == True and
        s["output_feedback_shadow_8_1_1_ready"] == True and
        s["output_feedback_shadow_8_2_ready"] == True and
        s["source_candidate_count"] > 0 and
        s["source_8_2_expression_group_count"] > 0 and
        s["coarsening_probe_ready"] == True and
        s["payload_ref_only"] == True and
        s["real_expression_write_allowed"] == False and
        s["real_output_write_allowed"] == False and
        s["real_feedback_write_allowed"] == False and
        s["expression_group_coarsening_probe_written"] == True and
        s["expression_group_coarsening_samples_written"] == True and
        s["output_feedback_shadow_8_2_1_handoff_written"] == True
    )
    
    if summary["output_feedback_shadow_8_2_1_ready"]:
        summary["output_feedback_shadow_8_2_1_receipt"] = "output_feedback_shadow_8_2_1_ready__expression_group_coarsening_probe_generated"
    else:
        summary["output_feedback_shadow_8_2_1_receipt"] = "output_feedback_shadow_8_2_1_blocked__expression_group_coarsening_probe_incomplete"
        
    with open(get_output_feedback_shadow_8_2_1_summary_path(), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        
    return summary


def print_output_feedback_shadow_8_2_1_summary(summary: Dict[str, Any]):
    """
    打印 8.2.1 summary。
    """
    print("\n" + "="*60)
    print("OUTPUT FEEDBACK SHADOW 8.2.1 SUMMARY")
    print("="*60)
    for k, v in summary.items():
        print(f"{k}: {v}")
    print("="*60)


def load_8_2_1_states() -> Dict[str, Any]:
    """
    加载 8.2.1 所需的状态。
    """
    states = {
        "source_8_1_1_summary_loaded": False,
        "source_8_1_1_handoff_loaded": False,
        "source_expression_frame_candidates_after_void_boundary_loaded": False,
        "source_8_2_summary_loaded": False,
        "source_8_2_handoff_loaded": False,
        "source_expression_frame_groups_loaded": False,
        "source_expression_frame_group_manifest_loaded": False,
        "output_feedback_shadow_8_1_1_ready": False,
        "output_feedback_shadow_8_2_ready": False,
        "candidates": [],
        "manifest_8_2": {},
        "output_feedback_shadow_8_2_1_ready": False
    }
    
    try:
        with open(get_output_feedback_shadow_8_1_1_summary_path(), 'r', encoding='utf-8') as f:
            s = json.load(f)
            states["source_8_1_1_summary_loaded"] = True
            states["output_feedback_shadow_8_1_1_ready"] = s.get("output_feedback_shadow_8_1_1_ready", False)
    except Exception:
        pass
        
    try:
        with open(get_output_feedback_shadow_8_1_1_handoff_path(), 'r', encoding='utf-8') as f:
            states["source_8_1_1_handoff_loaded"] = True
    except Exception:
        pass
        
    try:
        path = get_expression_frame_candidates_after_void_boundary_path()
        candidates = []
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        candidates.append(json.loads(line))
            states["source_expression_frame_candidates_after_void_boundary_loaded"] = True
        states["candidates"] = candidates
    except Exception:
        pass
        
    try:
        with open(get_output_feedback_shadow_8_2_summary_path(), 'r', encoding='utf-8') as f:
            s = json.load(f)
            states["source_8_2_summary_loaded"] = True
            states["output_feedback_shadow_8_2_ready"] = s.get("output_feedback_shadow_8_2_ready", False)
    except Exception:
        pass
        
    try:
        with open(get_output_feedback_shadow_8_2_handoff_path(), 'r', encoding='utf-8') as f:
            states["source_8_2_handoff_loaded"] = True
    except Exception:
        pass
        
    try:
        with open(get_expression_frame_group_manifest_path(), 'r', encoding='utf-8') as f:
            states["manifest_8_2"] = json.load(f)
            states["source_expression_frame_group_manifest_loaded"] = True
    except Exception:
        pass
        
    try:
        if os.path.exists(get_expression_frame_groups_path()):
            states["source_expression_frame_groups_loaded"] = True
    except Exception:
        pass
        
    return states


def normalize_ref_list(value: Any) -> List[str]:
    """
    兼容读取引用列表：None -> [], str -> [str], list -> filter empty
    """
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value else []
    if isinstance(value, list):
        return [str(v) for v in value if v]
    return [str(value)]


def get_nested_value(obj: Any, path: List[str]) -> Any:
    """
    按层读取 dict。读不到返回 None。
    """
    current = obj
    for key in path:
        if isinstance(current, dict):
            current = current.get(key)
        else:
            return None
    return current


def normalize_metadata_list(value: Any) -> List[str]:
    """
    兼容 None / str / list。
    """
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value.strip() else []
    if isinstance(value, list):
        return [str(v) for v in value if v and (not isinstance(v, str) or v.strip())]
    return [str(value)]


def extract_metadata_from_object(obj: Dict[str, Any]) -> Dict[str, Any]:
    """
    从任意 obj 提取 domain, topic_cluster, tags。
    """
    # domain 优先级
    domain = first_nonempty(
        obj.get("domain"),
        get_nested_value(obj, ["lineage", "domain"]),
        get_nested_value(obj, ["metadata", "domain"]),
        get_nested_value(obj, ["source_metadata", "domain"]),
        get_nested_value(obj, ["record_metadata", "domain"])
    )
    
    # topic_cluster 优先级
    topic_cluster = first_nonempty(
        obj.get("topic_cluster"),
        get_nested_value(obj, ["lineage", "topic_cluster"]),
        get_nested_value(obj, ["metadata", "topic_cluster"]),
        get_nested_value(obj, ["source_metadata", "topic_cluster"]),
        get_nested_value(obj, ["record_metadata", "topic_cluster"])
    )
    
    # tags 优先级
    tags_raw = first_nonempty(
        obj.get("tags"),
        get_nested_value(obj, ["lineage", "tags"]),
        get_nested_value(obj, ["metadata", "tags"]),
        get_nested_value(obj, ["source_metadata", "tags"]),
        get_nested_value(obj, ["record_metadata", "tags"])
    )
    tags = normalize_metadata_list(tags_raw)
    
    return {
        "domain": domain or "",
        "topic_cluster": topic_cluster or "",
        "tags": tags
    }


def build_upstream_metadata_indexes(semantic_export_candidates: List[Dict], large_corpus_records: List[Dict], large_corpus_delta_shards: List[Dict]) -> Dict[str, Any]:
    """
    构建索引。
    """
    indexes = {
        "semantic_by_candidate_id": {},
        "semantic_by_source_text_ref": {},
        "semantic_by_signature_ref": {},
        "record_by_record_id": {},
        "record_by_source_text_ref": {},
        "record_by_signature": {},
        "delta_record_by_record_id": {},
        "delta_record_by_source_text_ref": {},
        "delta_record_by_signature": {}
    }
    
    # semantic_export_candidates
    for c in semantic_export_candidates:
        cid = c.get("semantic_export_candidate_id")
        if cid:
            indexes["semantic_by_candidate_id"][cid] = c
        for ref in normalize_ref_list(c.get("source_text_refs")):
            if ref not in indexes["semantic_by_source_text_ref"]:
                indexes["semantic_by_source_text_ref"][ref] = c
        for ref in normalize_ref_list(c.get("signature_refs")):
            if ref not in indexes["semantic_by_signature_ref"]:
                indexes["semantic_by_signature_ref"][ref] = c
    
    # large_corpus_records
    for r in large_corpus_records:
        rid = r.get("record_id")
        if rid:
            indexes["record_by_record_id"][rid] = r
        ref = r.get("source_text_ref")
        if ref:
            if ref not in indexes["record_by_source_text_ref"]:
                indexes["record_by_source_text_ref"][ref] = r
        sig = r.get("signature")
        if sig:
            if sig not in indexes["record_by_signature"]:
                indexes["record_by_signature"][sig] = r
    
    # large_corpus_delta_shards
    for shard in large_corpus_delta_shards:
        for r in shard.get("records", []):
            rid = r.get("record_id")
            if rid:
                indexes["delta_record_by_record_id"][rid] = r
            ref = r.get("source_text_ref")
            if ref:
                if ref not in indexes["delta_record_by_source_text_ref"]:
                    indexes["delta_record_by_source_text_ref"][ref] = r
            sig = r.get("signature")
            if sig:
                if sig not in indexes["delta_record_by_signature"]:
                    indexes["delta_record_by_signature"][sig] = r
    
    return indexes


def recover_metadata_for_candidate(candidate: Dict[str, Any], indexes: Dict[str, Any]) -> Dict[str, Any]:
    """
    恢复元信息。
    """
    recovered_domain = ""
    recovered_topic_cluster = ""
    recovered_tags_set = set()
    sources = []
    
    # 1. candidate self
    meta_self = extract_metadata_from_object(candidate)
    if meta_self["domain"]:
        recovered_domain = meta_self["domain"]
        sources.append("candidate_self")
    if meta_self["topic_cluster"]:
        recovered_topic_cluster = meta_self["topic_cluster"]
    recovered_tags_set.update(meta_self["tags"])
    
    # Helper to try recovery from a source object
    def try_recover(obj, source_name):
        nonlocal recovered_domain, recovered_topic_cluster
        if not obj:
            return False
        meta = extract_metadata_from_object(obj)
        hit = False
        if meta["domain"] and not recovered_domain:
            recovered_domain = meta["domain"]
            hit = True
        if meta["topic_cluster"] and not recovered_topic_cluster:
            recovered_topic_cluster = meta["topic_cluster"]
            hit = True
        if meta["tags"]:
            recovered_tags_set.update(meta["tags"])
            hit = True
        if hit:
            sources.append(source_name)
        return hit
    
    semantic_ref = candidate.get("semantic_export_candidate_ref")
    source_text_refs = normalize_ref_list(candidate.get("source_text_refs"))
    signature_refs = normalize_ref_list(candidate.get("signature_refs"))
    
    # 2. semantic_by_candidate_id
    if semantic_ref and semantic_ref in indexes["semantic_by_candidate_id"]:
        try_recover(indexes["semantic_by_candidate_id"][semantic_ref], "semantic_by_candidate_id")
    
    # 3. semantic_by_source_text_ref
    for ref in source_text_refs:
        if ref in indexes["semantic_by_source_text_ref"]:
            if try_recover(indexes["semantic_by_source_text_ref"][ref], "semantic_by_source_text_ref"):
                break
    
    # 4. semantic_by_signature_ref
    for ref in signature_refs:
        if ref in indexes["semantic_by_signature_ref"]:
            if try_recover(indexes["semantic_by_signature_ref"][ref], "semantic_by_signature_ref"):
                break
    
    # 5. record_by_source_text_ref
    for ref in source_text_refs:
        if ref in indexes["record_by_source_text_ref"]:
            if try_recover(indexes["record_by_source_text_ref"][ref], "record_by_source_text_ref"):
                break
    
    # 6. record_by_signature
    for ref in signature_refs:
        if ref in indexes["record_by_signature"]:
            if try_recover(indexes["record_by_signature"][ref], "record_by_signature"):
                break
    
    # 7. delta_record_by_source_text_ref
    for ref in source_text_refs:
        if ref in indexes["delta_record_by_source_text_ref"]:
            if try_recover(indexes["delta_record_by_source_text_ref"][ref], "delta_record_by_source_text_ref"):
                break
    
    # 8. delta_record_by_signature
    for ref in signature_refs:
        if ref in indexes["delta_record_by_signature"]:
            if try_recover(indexes["delta_record_by_signature"][ref], "delta_record_by_signature"):
                break
    
    metadata_recovered = len(sources) > 1 or (recovered_domain and "candidate_self" not in sources) or (recovered_topic_cluster and "candidate_self" not in sources)
    
    return {
        "recovered_domain": recovered_domain,
        "recovered_topic_cluster": recovered_topic_cluster,
        "recovered_tags": sorted(list(recovered_tags_set)),
        "metadata_recovered": metadata_recovered,
        "metadata_recovery_sources": sources
    }


def build_candidates_with_recovered_metadata(candidates: List[Dict[str, Any]], indexes: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    逐个执行恢复并补字段。
    """
    result = []
    for c in candidates:
        recovery_info = recover_metadata_for_candidate(c, indexes)
        c_copy = c.copy()
        c_copy["metadata_recovery_checked"] = True
        c_copy.update(recovery_info)
        c_copy["metadata_recovery_stage"] = CURRENT_VERSION
        result.append(c_copy)
    return result


def build_metadata_group_stats(candidates_with_metadata: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    基于 recovered 字段统计。
    """
    domain_groups = {}
    domain_topic_groups = {}
    tag_groups = {}
    
    missing_domain_count = 0
    missing_topic_cluster_count = 0
    missing_tag_count = 0
    
    for c in candidates_with_metadata:
        d = c.get("recovered_domain", "") or "missing_domain"
        tc = c.get("recovered_topic_cluster", "") or "missing_topic_cluster"
        tags = c.get("recovered_tags", [])
        t = tags[0] if tags else "missing_tag"
        
        if d == "missing_domain": missing_domain_count += 1
        if tc == "missing_topic_cluster": missing_topic_cluster_count += 1
        if t == "missing_tag": missing_tag_count += 1
        
        dt_key = f"{d}::{tc}"
        
        domain_groups[d] = domain_groups.get(d, 0) + 1
        domain_topic_groups[dt_key] = domain_topic_groups.get(dt_key, 0) + 1
        tag_groups[t] = tag_groups.get(t, 0) + 1
    
    domain_group_count = len(domain_groups)
    domain_topic_group_count = len(domain_topic_groups)
    tag_group_count = len(tag_groups)
    
    domain_multi_member_group_count = sum(1 for v in domain_groups.values() if v > 1)
    domain_topic_multi_member_group_count = sum(1 for v in domain_topic_groups.values() if v > 1)
    tag_multi_member_group_count = sum(1 for v in tag_groups.values() if v > 1)
    
    max_domain_group_size = max(domain_groups.values(), default=0)
    max_domain_topic_group_size = max(domain_topic_groups.values(), default=0)
    max_tag_group_size = max(tag_groups.values(), default=0)
    
    return {
        "domain_group_count": domain_group_count,
        "domain_topic_group_count": domain_topic_group_count,
        "tag_group_count": tag_group_count,
        "domain_multi_member_group_count": domain_multi_member_group_count,
        "domain_topic_multi_member_group_count": domain_topic_multi_member_group_count,
        "tag_multi_member_group_count": tag_multi_member_group_count,
        "max_domain_group_size": max_domain_group_size,
        "max_domain_topic_group_size": max_domain_topic_group_size,
        "max_tag_group_size": max_tag_group_size,
        "missing_domain_count": missing_domain_count,
        "missing_topic_cluster_count": missing_topic_cluster_count,
        "missing_tag_count": missing_tag_count
    }


def build_expression_group_metadata_recovery_probe(candidates: List[Dict], candidates_with_metadata: List[Dict], probe_8_2_1: Dict, semantic_count: int, record_count: int, delta_count: int) -> Dict[str, Any]:
    """
    构建探针报告。
    """
    stats = build_metadata_group_stats(candidates_with_metadata)
    
    # metadata_recovery_source_counts
    source_counts = {}
    for c in candidates_with_metadata:
        for s in c.get("metadata_recovery_sources", []):
            source_counts[s] = source_counts.get(s, 0) + 1
    
    metadata_recovered_candidate_count = sum(1 for c in candidates_with_metadata if c.get("metadata_recovered", False))
    domain_recovered_count = sum(1 for c in candidates_with_metadata if c.get("recovered_domain"))
    topic_cluster_recovered_count = sum(1 for c in candidates_with_metadata if c.get("recovered_topic_cluster"))
    tag_recovered_count = sum(1 for c in candidates_with_metadata if c.get("recovered_tags"))
    
    metadata_recovery_probe_ready = (
        len(candidates) > 0 and
        len(candidates_with_metadata) == len(candidates) and
        semantic_count > 0
    )
    
    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "source_candidate_count": len(candidates),
        "source_8_2_1_best_coarse_key": probe_8_2_1.get("best_coarse_key"),
        "semantic_export_candidate_count": semantic_count,
        "large_corpus_record_count": record_count,
        "large_corpus_delta_shard_count": delta_count,
        "metadata_recovery_checked_count": len(candidates_with_metadata),
        "metadata_recovered_candidate_count": metadata_recovered_candidate_count,
        "domain_recovered_count": domain_recovered_count,
        "topic_cluster_recovered_count": topic_cluster_recovered_count,
        "tag_recovered_count": tag_recovered_count,
        "missing_domain_count": stats["missing_domain_count"],
        "missing_topic_cluster_count": stats["missing_topic_cluster_count"],
        "missing_tag_count": stats["missing_tag_count"],
        "domain_group_count": stats["domain_group_count"],
        "domain_topic_group_count": stats["domain_topic_group_count"],
        "tag_group_count": stats["tag_group_count"],
        "domain_multi_member_group_count": stats["domain_multi_member_group_count"],
        "domain_topic_multi_member_group_count": stats["domain_topic_multi_member_group_count"],
        "tag_multi_member_group_count": stats["tag_multi_member_group_count"],
        "max_domain_group_size": stats["max_domain_group_size"],
        "max_domain_topic_group_size": stats["max_domain_topic_group_size"],
        "max_tag_group_size": stats["max_tag_group_size"],
        "metadata_recovery_source_counts": source_counts,
        "metadata_recovery_probe_ready": metadata_recovery_probe_ready
    }


def build_metadata_recovery_samples(candidates_with_metadata: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    构建样本。
    """
    samples = []
    recovered_samples = [c for c in candidates_with_metadata if c.get("metadata_recovered", False)]
    
    if recovered_samples:
        for c in recovered_samples[:50]:
            samples.append({
                "expression_frame_candidate_id": c.get("expression_frame_candidate_id"),
                "recovered_domain": c.get("recovered_domain"),
                "recovered_topic_cluster": c.get("recovered_topic_cluster"),
                "recovered_tags": c.get("recovered_tags"),
                "metadata_recovery_sources": c.get("metadata_recovery_sources"),
                "source_text_refs": c.get("source_text_refs"),
                "signature_refs": c.get("signature_refs"),
                "semantic_export_candidate_ref": c.get("semantic_export_candidate_ref")
            })
    else:
        for c in candidates_with_metadata[:20]:
            samples.append({
                "expression_frame_candidate_id": c.get("expression_frame_candidate_id"),
                "recovered_domain": c.get("recovered_domain"),
                "recovered_topic_cluster": c.get("recovered_topic_cluster"),
                "recovered_tags": c.get("recovered_tags"),
                "metadata_recovery_sources": c.get("metadata_recovery_sources"),
                "source_text_refs": c.get("source_text_refs"),
                "signature_refs": c.get("signature_refs"),
                "semantic_export_candidate_ref": c.get("semantic_export_candidate_ref"),
                "metadata_recovered": False
            })
    return samples


def build_output_feedback_shadow_8_2_2_handoff(probe: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建交接文件。
    """
    output_feedback_shadow_8_2_2_ready = probe.get("metadata_recovery_probe_ready", False)
    
    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "output_feedback_shadow_8_2_2_ready": output_feedback_shadow_8_2_2_ready,
        "source_candidate_count": probe.get("source_candidate_count", 0),
        "metadata_recovered_candidate_count": probe.get("metadata_recovered_candidate_count", 0),
        "domain_recovered_count": probe.get("domain_recovered_count", 0),
        "topic_cluster_recovered_count": probe.get("topic_cluster_recovered_count", 0),
        "tag_recovered_count": probe.get("tag_recovered_count", 0),
        "domain_group_count": probe.get("domain_group_count", 0),
        "domain_topic_group_count": probe.get("domain_topic_group_count", 0),
        "tag_group_count": probe.get("tag_group_count", 0),
        "metadata_recovery_probe_ready": probe.get("metadata_recovery_probe_ready", False),
        "real_expression_write_allowed": False,
        "real_output_write_allowed": False,
        "real_feedback_write_allowed": False,
        "next_primary_route": "expression_group_feedback_shadow_observation",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.3.py",
        "handoff_ready": output_feedback_shadow_8_2_2_ready
    }


def build_output_feedback_shadow_8_2_2_summary() -> Dict[str, Any]:
    """
    构建摘要。
    """
    states = load_8_2_2_states()
    
    candidates = states.get("candidates", [])
    indexes = states.get("indexes", {})
    probe_8_2_1 = states.get("probe_8_2_1", {})
    
    candidates_with_metadata = build_candidates_with_recovered_metadata(candidates, indexes)
    samples = build_metadata_recovery_samples(candidates_with_metadata)
    
    semantic_count = len(states.get("semantic_export_candidates", []))
    record_count = len(states.get("large_corpus_records", []))
    delta_count = len(states.get("large_corpus_delta_shards", []))
    
    probe = build_expression_group_metadata_recovery_probe(candidates, candidates_with_metadata, probe_8_2_1, semantic_count, record_count, delta_count)
    handoff = build_output_feedback_shadow_8_2_2_handoff(probe)
    
    # Write files
    with open(get_expression_group_metadata_recovery_probe_path(), 'w', encoding='utf-8') as f:
        json.dump(probe, f, ensure_ascii=False, indent=2)
    
    with open(get_expression_frame_candidates_with_recovered_metadata_path(), 'w', encoding='utf-8') as f:
        for c in candidates_with_metadata:
            f.write(json.dumps(c, ensure_ascii=False) + '\n')
    
    with open(get_expression_group_metadata_recovery_samples_path(), 'w', encoding='utf-8') as f:
        for s in samples:
            f.write(json.dumps(s, ensure_ascii=False) + '\n')
    
    with open(get_output_feedback_shadow_8_2_2_handoff_path(), 'w', encoding='utf-8') as f:
        json.dump(handoff, f, ensure_ascii=False, indent=2)
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_8_1_1_summary_loaded": states.get("source_8_1_1_summary_loaded", False),
        "source_8_1_1_handoff_loaded": states.get("source_8_1_1_handoff_loaded", False),
        "source_expression_frame_candidates_after_void_boundary_loaded": states.get("source_expression_frame_candidates_after_void_boundary_loaded", False),
        "source_8_2_summary_loaded": states.get("source_8_2_summary_loaded", False),
        "source_8_2_handoff_loaded": states.get("source_8_2_handoff_loaded", False),
        "source_expression_frame_groups_loaded": states.get("source_expression_frame_groups_loaded", False),
        "source_expression_frame_group_manifest_loaded": states.get("source_expression_frame_group_manifest_loaded", False),
        "source_8_2_1_summary_loaded": states.get("source_8_2_1_summary_loaded", False),
        "source_8_2_1_handoff_loaded": states.get("source_8_2_1_handoff_loaded", False),
        "source_expression_group_coarsening_probe_loaded": states.get("source_expression_group_coarsening_probe_loaded", False),
        "source_semantic_export_candidates_loaded": states.get("source_semantic_export_candidates_loaded", False),
        "source_large_corpus_records_loaded": states.get("source_large_corpus_records_loaded", False),
        "source_large_corpus_delta_shards_loaded": states.get("source_large_corpus_delta_shards_loaded", False),
        "output_feedback_shadow_8_1_1_ready": states.get("output_feedback_shadow_8_1_1_ready", False),
        "output_feedback_shadow_8_2_ready": states.get("output_feedback_shadow_8_2_ready", False),
        "output_feedback_shadow_8_2_1_ready": states.get("output_feedback_shadow_8_2_1_ready", False),
        "source_candidate_count": probe.get("source_candidate_count", 0),
        "semantic_export_candidate_count": probe.get("semantic_export_candidate_count", 0),
        "large_corpus_record_count": probe.get("large_corpus_record_count", 0),
        "large_corpus_delta_shard_count": probe.get("large_corpus_delta_shard_count", 0),
        "metadata_recovery_checked_count": probe.get("metadata_recovery_checked_count", 0),
        "metadata_recovered_candidate_count": probe.get("metadata_recovered_candidate_count", 0),
        "domain_recovered_count": probe.get("domain_recovered_count", 0),
        "topic_cluster_recovered_count": probe.get("topic_cluster_recovered_count", 0),
        "tag_recovered_count": probe.get("tag_recovered_count", 0),
        "missing_domain_count": probe.get("missing_domain_count", 0),
        "missing_topic_cluster_count": probe.get("missing_topic_cluster_count", 0),
        "missing_tag_count": probe.get("missing_tag_count", 0),
        "domain_group_count": probe.get("domain_group_count", 0),
        "domain_topic_group_count": probe.get("domain_topic_group_count", 0),
        "tag_group_count": probe.get("tag_group_count", 0),
        "domain_multi_member_group_count": probe.get("domain_multi_member_group_count", 0),
        "domain_topic_multi_member_group_count": probe.get("domain_topic_multi_member_group_count", 0),
        "tag_multi_member_group_count": probe.get("tag_multi_member_group_count", 0),
        "max_domain_group_size": probe.get("max_domain_group_size", 0),
        "max_domain_topic_group_size": probe.get("max_domain_topic_group_size", 0),
        "max_tag_group_size": probe.get("max_tag_group_size", 0),
        "payload_ref_only": True,
        "real_expression_write_allowed": False,
        "real_output_write_allowed": False,
        "real_feedback_write_allowed": False,
        "expression_group_metadata_recovery_probe_written": True,
        "expression_frame_candidates_with_recovered_metadata_written": True,
        "expression_group_metadata_recovery_samples_written": True,
        "output_feedback_shadow_8_2_2_handoff_written": True,
        "output_feedback_shadow_8_2_2_summary_written": True,
        "output_feedback_shadow_8_2_2_ready": states.get("output_feedback_shadow_8_2_2_ready", False),
        "next_primary_route": "expression_group_feedback_shadow_observation",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.3.py",
        "output_feedback_shadow_8_2_2_receipt": "output_feedback_shadow_8_2_2_ready__metadata_recovery_probe_generated" if states.get("output_feedback_shadow_8_2_2_ready", False) else "output_feedback_shadow_8_2_2_blocked__metadata_recovery_probe_incomplete"
    }
    
    #判定 ready
    s = summary
    summary["output_feedback_shadow_8_2_2_ready"] = (
        s["source_8_1_1_summary_loaded"] == True and
        s["source_8_1_1_handoff_loaded"] == True and
        s["source_expression_frame_candidates_after_void_boundary_loaded"] == True and
        s["source_8_2_summary_loaded"] == True and
        s["source_8_2_handoff_loaded"] == True and
        s["source_expression_frame_groups_loaded"] == True and
        s["source_expression_frame_group_manifest_loaded"] == True and
        s["source_8_2_1_summary_loaded"] == True and
        s["source_8_2_1_handoff_loaded"] == True and
        s["source_expression_group_coarsening_probe_loaded"] == True and
        s["output_feedback_shadow_8_1_1_ready"] == True and
        s["output_feedback_shadow_8_2_ready"] == True and
        s["output_feedback_shadow_8_2_1_ready"] == True and
        s["source_candidate_count"] > 0 and
        s["metadata_recovery_checked_count"] == s["source_candidate_count"] and
        s["payload_ref_only"] == True and
        s["real_expression_write_allowed"] == False and
        s["real_output_write_allowed"] == False and
        s["real_feedback_write_allowed"] == False and
        s["expression_group_metadata_recovery_probe_written"] == True and
        s["expression_frame_candidates_with_recovered_metadata_written"] == True and
        s["expression_group_metadata_recovery_samples_written"] == True and
        s["output_feedback_shadow_8_2_2_handoff_written"] == True
    )
    
    if summary["output_feedback_shadow_8_2_2_ready"]:
        summary["output_feedback_shadow_8_2_2_receipt"] = "output_feedback_shadow_8_2_2_ready__metadata_recovery_probe_generated"
    else:
        summary["output_feedback_shadow_8_2_2_receipt"] = "output_feedback_shadow_8_2_2_blocked__metadata_recovery_probe_incomplete"
        
    with open(get_output_feedback_shadow_8_2_2_summary_path(), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        
    return summary


def print_output_feedback_shadow_8_2_2_summary(summary: Dict[str, Any]):
    """
    打印 8.2.2 summary。
    """
    print("\n" + "="*60)
    print("OUTPUT FEEDBACK SHADOW 8.2.2 SUMMARY")
    print("="*60)
    for k, v in summary.items():
        print(f"{k}: {v}")
    print("="*60)


def build_shadow_reference_indexes(output_shadow_candidates: List[Dict], feedback_shadow_observations: List[Dict]) -> Dict[str, Any]:
    """
    构建影子引用索引。
    """
    indexes = {
        "output_shadow_by_id": {},
        "feedback_shadow_by_id": {},
        "feedback_shadow_by_output_ref": {},
        "feedback_shadow_by_candidate_ref": {}
    }
    
    for c in output_shadow_candidates:
        cid = c.get("output_shadow_candidate_id")
        if cid:
            indexes["output_shadow_by_id"][cid] = c
    
    for obs in feedback_shadow_observations:
        oid = obs.get("feedback_shadow_observation_id")
        if oid:
            indexes["feedback_shadow_by_id"][oid] = obs
        
        out_ref = obs.get("output_shadow_candidate_ref")
        if out_ref:
            if out_ref not in indexes["feedback_shadow_by_output_ref"]:
                indexes["feedback_shadow_by_output_ref"][out_ref] = []
            indexes["feedback_shadow_by_output_ref"][out_ref].append(obs)
        
        for ref_key in ["expression_frame_candidate_ref", "semantic_export_candidate_ref", "source_candidate_ref"]:
            cref = obs.get(ref_key)
            if cref:
                if cref not in indexes["feedback_shadow_by_candidate_ref"]:
                    indexes["feedback_shadow_by_candidate_ref"][cref] = []
                indexes["feedback_shadow_by_candidate_ref"][cref].append(obs)
    
    return indexes


def group_candidates_by_recovered_domain(candidates: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """
    按 recovered_domain 分组。
    """
    groups = {}
    for c in candidates:
        domain = c.get("recovered_domain") or "missing_domain"
        if domain not in groups:
            groups[domain] = []
        groups[domain].append(c)
    return groups


def build_domain_feedback_shadow_observation(domain: str, candidates: List[Dict[str, Any]], indexes: Dict[str, Any], total_candidate_count: int, observation_index: int) -> Dict[str, Any]:
    """
    为每个域生成一个反馈影子观测（风险细分版）。
    """
    candidate_count = len(candidates)
    
    # Metrics
    all_str_refs = set()
    all_sig_refs = set()
    weights = []
    metadata_recovered_count = 0
    
    for c in candidates:
        for r in normalize_ref_list(c.get("source_text_refs")):
            all_str_refs.add(r)
        for r in normalize_ref_list(c.get("signature_refs")):
            all_sig_refs.add(r)
        w = c.get("expression_weight")
        if is_readable_number(w):
            weights.append(float(w))
        if c.get("metadata_recovered", False):
            metadata_recovered_count += 1
    
    mean_w = sum(weights) / len(weights) if weights else 0.0
    max_w = max(weights) if weights else 0.0
    
    # Representative refs (top 10 by weight)
    sorted_candidates = sorted(candidates, key=lambda x: float(x.get("expression_weight", 0)), reverse=True)
    representative_refs = [c.get("expression_frame_candidate_id") for c in sorted_candidates[:10]]
    
    # Risk assessment - Refined
    paired_shadow_link_count = 0
    direct_feedback_target_loop_count = 0
    real_write_gate_open = False
    feedback_learning_gate_open = False
    output_feedback_loop_risk = False
    
    candidate_ids = {c.get("expression_frame_candidate_id") for c in candidates}
    
    for c in candidates:
        out_ref = c.get("output_shadow_candidate_ref")
        if out_ref and out_ref in indexes["feedback_shadow_by_output_ref"]:
            paired_shadow_link_count += 1
    
    for c in candidates:
        cid = c.get("expression_frame_candidate_id")
        if cid and cid in indexes["feedback_shadow_by_candidate_ref"]:
            # Check if it's a direct loop or just a paired shadow
            obs_list = indexes["feedback_shadow_by_candidate_ref"][cid]
            for obs in obs_list:
                # Check direct feedback targets
                if obs.get("expression_frame_candidate_ref") in candidate_ids or \
                   obs.get("feedback_target_candidate_ref") in candidate_ids or \
                   obs.get("feedback_learning_target_ref") in candidate_ids or \
                   obs.get("source_candidate_ref") in candidate_ids:
                    direct_feedback_target_loop_count += 1
                # Check write gates
                if obs.get("real_write_allowed", False):
                    real_write_gate_open = True
                if obs.get("feedback_learning_allowed", False):
                    feedback_learning_gate_open = True
    
    # Refined self_echo_risk
    self_echo_risk = (
        direct_feedback_target_loop_count > 0 or
        real_write_gate_open or
        feedback_learning_gate_open
    )
    
    # Check output_feedback_loop_risk (remains similar but more specific)
    for c in candidates:
        cid = c.get("expression_frame_candidate_id")
        if cid and cid in indexes["feedback_shadow_by_candidate_ref"]:
            output_feedback_loop_risk = True
            break
    
    over_amplification_risk = (candidate_count / total_candidate_count > 0.5) if total_candidate_count > 0 else False
    
    feedback_shadow_allowed = not (self_echo_risk or output_feedback_loop_risk or over_amplification_risk)
    
    feedback_shadow_signal = (
        candidate_count > 0 and
        len(all_str_refs) > 0 and
        len(all_sig_refs) > 0 and
        feedback_shadow_allowed
    )
    
    domain_feedback_shadow_ready = (
        feedback_shadow_signal and
        metadata_recovered_count == candidate_count and
        not real_write_gate_open and
        not feedback_learning_gate_open and
        not output_feedback_loop_risk and
        not self_echo_risk
    )
    
    return {
        "domain_feedback_shadow_observation_id": f"domain_feedback_shadow_8_3_1_{observation_index:04d}",
        "recovered_domain": domain,
        "candidate_count": candidate_count,
        "source_text_ref_count": len(all_str_refs),
        "signature_ref_count": len(all_sig_refs),
        "metadata_recovered_count": metadata_recovered_count,
        "mean_expression_weight": mean_w,
        "max_expression_weight": max_w,
        "representative_expression_frame_candidate_refs": representative_refs,
        "paired_shadow_link_count": paired_shadow_link_count,
        "paired_shadow_link_exists": paired_shadow_link_count > 0,
        "direct_feedback_target_loop_count": direct_feedback_target_loop_count,
        "direct_feedback_target_loop": direct_feedback_target_loop_count > 0,
        "real_write_gate_open": real_write_gate_open,
        "feedback_learning_gate_open": feedback_learning_gate_open,
        "feedback_shadow_signal": feedback_shadow_signal,
        "self_echo_risk": self_echo_risk,
        "output_feedback_loop_risk": output_feedback_loop_risk,
        "over_amplification_risk": over_amplification_risk,
        "feedback_shadow_allowed": feedback_shadow_allowed,
        "domain_feedback_shadow_ready": domain_feedback_shadow_ready,
        "real_feedback_write_allowed": False,
        "real_feedback_learning_allowed": False,
        "real_output_write_allowed": False,
        "real_expression_write_allowed": False,
        "risk_refinement_stage": CURRENT_VERSION
    }


def build_expression_domain_feedback_shadow_observations(candidates: List[Dict[str, Any]], indexes: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    按 recovered_domain 分组并生成观测。
    """
    groups = group_candidates_by_recovered_domain(candidates)
    observations = []
    
    for idx, (domain, members) in enumerate(sorted(groups.items())):
        obs = build_domain_feedback_shadow_observation(domain, members, indexes, len(candidates), idx)
        observations.append(obs)
    
    return observations


def build_expression_feedback_shadow_observation_manifest(candidates: List[Dict[str, Any]], observations: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    构建观测清单。
    """
    observed_candidate_count = sum(o["candidate_count"] for o in observations)
    domain_feedback_shadow_ready_count = sum(1 for o in observations if o["domain_feedback_shadow_ready"])
    feedback_shadow_signal_count = sum(1 for o in observations if o["feedback_shadow_signal"])
    self_echo_risk_count = sum(1 for o in observations if o["self_echo_risk"])
    output_feedback_loop_risk_count = sum(1 for o in observations if o["output_feedback_loop_risk"])
    over_amplification_risk_count = sum(1 for o in observations if o["over_amplification_risk"])
    feedback_shadow_allowed_count = sum(1 for o in observations if o["feedback_shadow_allowed"])
    
    max_domain_candidate_count = max((o["candidate_count"] for o in observations), default=0)
    mean_domain_candidate_count = observed_candidate_count / len(observations) if observations else 0
    
    manifest_ready = (
        len(candidates) > 0 and
        len(observations) > 0 and
        observed_candidate_count == len(candidates) and
        domain_feedback_shadow_ready_count == len(observations) and
        True and # payload_ref_only
        not any(o["real_feedback_write_allowed"] for o in observations) and
        not any(o["real_feedback_learning_allowed"] for o in observations) and
        not any(o["real_output_write_allowed"] for o in observations) and
        not any(o["real_expression_write_allowed"] for o in observations)
    )
    
    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "source_candidate_count": len(candidates),
        "domain_observation_count": len(observations),
        "observed_candidate_count": observed_candidate_count,
        "domain_feedback_shadow_ready_count": domain_feedback_shadow_ready_count,
        "feedback_shadow_signal_count": feedback_shadow_signal_count,
        "self_echo_risk_count": self_echo_risk_count,
        "output_feedback_loop_risk_count": output_feedback_loop_risk_count,
        "over_amplification_risk_count": over_amplification_risk_count,
        "feedback_shadow_allowed_count": feedback_shadow_allowed_count,
        "max_domain_candidate_count": max_domain_candidate_count,
        "mean_domain_candidate_count": mean_domain_candidate_count,
        "payload_ref_only": True,
        "real_feedback_write_allowed": False,
        "real_feedback_learning_allowed": False,
        "real_output_write_allowed": False,
        "real_expression_write_allowed": False,
        "expression_feedback_shadow_observation_manifest_ready": manifest_ready
    }


def build_output_feedback_shadow_8_3_handoff(manifest: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建交接文件。
    """
    output_feedback_shadow_8_3_ready = manifest.get("expression_feedback_shadow_observation_manifest_ready", False)
    
    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "output_feedback_shadow_8_3_ready": output_feedback_shadow_8_3_ready,
        "source_candidate_count": manifest.get("source_candidate_count", 0),
        "domain_observation_count": manifest.get("domain_observation_count", 0),
        "observed_candidate_count": manifest.get("observed_candidate_count", 0),
        "domain_feedback_shadow_ready_count": manifest.get("domain_feedback_shadow_ready_count", 0),
        "feedback_shadow_signal_count": manifest.get("feedback_shadow_signal_count", 0),
        "self_echo_risk_count": manifest.get("self_echo_risk_count", 0),
        "output_feedback_loop_risk_count": manifest.get("output_feedback_loop_risk_count", 0),
        "over_amplification_risk_count": manifest.get("over_amplification_risk_count", 0),
        "payload_ref_only": manifest.get("payload_ref_only", True),
        "real_feedback_write_allowed": False,
        "real_feedback_learning_allowed": False,
        "real_output_write_allowed": False,
        "real_expression_write_allowed": False,
        "next_primary_route": "output_feedback_shadow_gate",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.4.py",
        "handoff_ready": output_feedback_shadow_8_3_ready
    }


def build_output_feedback_shadow_8_3_1_summary() -> Dict[str, Any]:
    """
    构建摘要（8.3.1 风险细分版）。
    """
    states = load_8_3_states()
    
    candidates = states.get("candidates", [])
    indexes = states.get("indexes", {})
    
    observations = build_expression_domain_feedback_shadow_observations(candidates, indexes)
    manifest = build_expression_feedback_shadow_observation_manifest(candidates, observations)
    handoff = build_output_feedback_shadow_8_3_handoff(manifest)
    
    # Write files
    with open(get_expression_domain_feedback_shadow_observations_refined_path(), 'w', encoding='utf-8') as f:
        for o in observations:
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
    
    with open(get_expression_feedback_shadow_risk_refinement_manifest_path(), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    
    with open(get_output_feedback_shadow_8_3_1_handoff_path(), 'w', encoding='utf-8') as f:
        json.dump(handoff, f, ensure_ascii=False, indent=2)
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_8_2_2_summary_loaded": states.get("source_8_2_2_summary_loaded", False),
        "source_8_2_2_handoff_loaded": states.get("source_8_2_2_handoff_loaded", False),
        "source_expression_group_metadata_recovery_probe_loaded": states.get("source_expression_group_metadata_recovery_probe_loaded", False),
        "source_expression_frame_candidates_with_recovered_metadata_loaded": states.get("source_expression_frame_candidates_with_recovered_metadata_loaded", False),
        "source_output_shadow_candidates_loaded": states.get("source_output_shadow_candidates_loaded", False),
        "source_feedback_shadow_observations_loaded": states.get("source_feedback_shadow_observations_loaded", False),
        "output_feedback_shadow_8_2_2_ready": states.get("output_feedback_shadow_8_2_2_ready", False),
        "source_candidate_count": manifest.get("source_candidate_count", 0),
        "output_shadow_candidate_count": len(states.get("output_shadow_candidates", [])),
        "feedback_shadow_observation_count": len(states.get("feedback_shadow_observations", [])),
        "domain_observation_count": manifest.get("domain_observation_count", 0),
        "observed_candidate_count": manifest.get("observed_candidate_count", 0),
        "domain_feedback_shadow_ready_count": manifest.get("domain_feedback_shadow_ready_count", 0),
        "feedback_shadow_signal_count": manifest.get("feedback_shadow_signal_count", 0),
        "self_echo_risk_count": manifest.get("self_echo_risk_count", 0),
        "output_feedback_loop_risk_count": manifest.get("output_feedback_loop_risk_count", 0),
        "over_amplification_risk_count": manifest.get("over_amplification_risk_count", 0),
        "feedback_shadow_allowed_count": manifest.get("feedback_shadow_allowed_count", 0),
        "real_write_gate_open_count": sum(1 for o in observations if o.get("real_write_gate_open", False)),
        "feedback_learning_gate_open_count": sum(1 for o in observations if o.get("feedback_learning_gate_open", False)),
        "max_domain_candidate_count": manifest.get("max_domain_candidate_count", 0),
        "mean_domain_candidate_count": manifest.get("mean_domain_candidate_count", 0),
        "payload_ref_only": True,
        "real_feedback_write_allowed": False,
        "real_feedback_learning_allowed": False,
        "real_output_write_allowed": False,
        "real_expression_write_allowed": False,
        "expression_domain_feedback_shadow_observations_refined_written": True,
        "expression_feedback_shadow_risk_refinement_manifest_written": True,
        "output_feedback_shadow_8_3_1_handoff_written": True,
        "output_feedback_shadow_8_3_1_summary_written": True,
        "output_feedback_shadow_8_3_1_ready": states.get("output_feedback_shadow_8_3_1_ready", False),
        "next_primary_route": "output_feedback_shadow_gate",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.4.py",
        "output_feedback_shadow_8_3_1_receipt": "output_feedback_shadow_8_3_1_ready__risk_refinement_complete" if states.get("output_feedback_shadow_8_3_1_ready", False) else "output_feedback_shadow_8_3_1_blocked__risk_refinement_incomplete"
    }
    
    # 判定 ready (8.3.1 rules)
    s = summary
    summary["output_feedback_shadow_8_3_1_ready"] = (
        s["domain_observation_count"] > 0 and
        s["observed_candidate_count"] == s["source_candidate_count"] and
        s["domain_feedback_shadow_ready_count"] == s["domain_observation_count"] and
        s["self_echo_risk_count"] == 0 and
        s["output_feedback_loop_risk_count"] == 0 and
        s["real_write_gate_open_count"] == 0 and
        s["feedback_learning_gate_open_count"] == 0 and
        s["real_feedback_write_allowed"] == False and
        s["real_feedback_learning_allowed"] == False and
        s["real_output_write_allowed"] == False and
        s["real_expression_write_allowed"] == False and
        s["expression_domain_feedback_shadow_observations_refined_written"] == True and
        s["expression_feedback_shadow_risk_refinement_manifest_written"] == True and
        s["output_feedback_shadow_8_3_1_handoff_written"] == True
    )
    
    if summary["output_feedback_shadow_8_3_1_ready"]:
        summary["output_feedback_shadow_8_3_1_receipt"] = "output_feedback_shadow_8_3_1_ready__risk_refinement_complete"
    else:
        summary["output_feedback_shadow_8_3_1_receipt"] = "output_feedback_shadow_8_3_1_blocked__risk_refinement_incomplete"
        
    with open(get_output_feedback_shadow_8_3_1_summary_path(), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        
    return summary


def print_output_feedback_shadow_8_3_1_summary(summary: Dict[str, Any]):
    """
    打印 8.3.1 summary。
    """
    print("\n" + "="*60)
    print("OUTPUT FEEDBACK SHADOW 8.3.1 SUMMARY")
    print("="*60)
    for k, v in summary.items():
        print(f"{k}: {v}")
    print("="*60)


# ==================== 8.4 输出反馈影子门控 ====================

def build_output_feedback_shadow_gate_decision(observation: Dict[str, Any], index: int) -> Dict[str, Any]:
    """
    为每条 refined domain observation 生成一条 gate decision。
    """
    domain_feedback_shadow_observation_id = observation.get("domain_feedback_shadow_observation_id", "")
    recovered_domain = observation.get("recovered_domain", "")
    candidate_count = observation.get("candidate_count", 0)
    feedback_shadow_signal = observation.get("feedback_shadow_signal", False)
    feedback_shadow_allowed = observation.get("feedback_shadow_allowed", False)
    domain_feedback_shadow_ready = observation.get("domain_feedback_shadow_ready", False)
    self_echo_risk = observation.get("self_echo_risk", False)
    output_feedback_loop_risk = observation.get("output_feedback_loop_risk", False)
    over_amplification_risk = observation.get("over_amplification_risk", False)
    real_write_gate_open = observation.get("real_write_gate_open", False)
    feedback_learning_gate_open = observation.get("feedback_learning_gate_open", False)
    real_feedback_write_allowed = observation.get("real_feedback_write_allowed", False)
    real_feedback_learning_allowed = observation.get("real_feedback_learning_allowed", False)
    real_output_write_allowed = observation.get("real_output_write_allowed", False)
    real_expression_write_allowed = observation.get("real_expression_write_allowed", False)
    
    # 判定 shadow_gate_decision
    if (domain_feedback_shadow_ready == True and
        feedback_shadow_signal == True and
        feedback_shadow_allowed == True and
        self_echo_risk == False and
        output_feedback_loop_risk == False and
        over_amplification_risk == False and
        real_write_gate_open == False and
        feedback_learning_gate_open == False and
        real_feedback_write_allowed == False and
        real_feedback_learning_allowed == False and
        real_output_write_allowed == False and
        real_expression_write_allowed == False):
        shadow_gate_decision = "pass_shadow"
        shadow_gate_reason = "shadow_feedback_observation_allowed_with_real_write_closed"
    elif (self_echo_risk == True or
          output_feedback_loop_risk == True or
          over_amplification_risk == True or
          real_write_gate_open == True or
          feedback_learning_gate_open == True or
          real_feedback_write_allowed == True or
          real_feedback_learning_allowed == True or
          real_output_write_allowed == True or
          real_expression_write_allowed == True):
        shadow_gate_decision = "block_shadow"
        shadow_gate_reason = "shadow_feedback_observation_blocked_by_risk_or_real_gate"
    else:
        shadow_gate_decision = "hold_shadow"
        shadow_gate_reason = "shadow_feedback_observation_incomplete"
    
    shadow_gate_passed = shadow_gate_decision == "pass_shadow"
    
    gate_decision_id = f"output_feedback_shadow_gate_8_4_{index:04d}"
    
    return {
        "gate_decision_id": gate_decision_id,
        "source_observation_id": domain_feedback_shadow_observation_id,
        "recovered_domain": recovered_domain,
        "candidate_count": candidate_count,
        "feedback_shadow_signal": feedback_shadow_signal,
        "feedback_shadow_allowed": feedback_shadow_allowed,
        "domain_feedback_shadow_ready": domain_feedback_shadow_ready,
        "self_echo_risk": self_echo_risk,
        "output_feedback_loop_risk": output_feedback_loop_risk,
        "over_amplification_risk": over_amplification_risk,
        "real_write_gate_open": real_write_gate_open,
        "feedback_learning_gate_open": feedback_learning_gate_open,
        "shadow_gate_decision": shadow_gate_decision,
        "shadow_gate_reason": shadow_gate_reason,
        "shadow_gate_passed": shadow_gate_passed,
        "real_feedback_write_allowed": real_feedback_write_allowed,
        "real_feedback_learning_allowed": real_feedback_learning_allowed,
        "real_output_write_allowed": real_output_write_allowed,
        "real_expression_write_allowed": real_expression_write_allowed
    }


def build_output_feedback_shadow_gate_decisions(refined_observations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    逐条调用 build_output_feedback_shadow_gate_decision。
    按 recovered_domain 排序输出。
    """
    decisions = []
    for idx, obs in enumerate(refined_observations):
        decision = build_output_feedback_shadow_gate_decision(obs, idx)
        decisions.append(decision)
    
    # 按 recovered_domain 排序
    decisions.sort(key=lambda x: x.get("recovered_domain", ""))
    
    return decisions


def build_output_feedback_shadow_gate_manifest(decisions: List[Dict[str, Any]], source_count: int) -> Dict[str, Any]:
    """
    构建输出反馈影子门控清单。
    """
    shadow_gate_passed_count = sum(1 for d in decisions if d.get("shadow_gate_decision") == "pass_shadow")
    shadow_gate_held_count = sum(1 for d in decisions if d.get("shadow_gate_decision") == "hold_shadow")
    shadow_gate_blocked_count = sum(1 for d in decisions if d.get("shadow_gate_decision") == "block_shadow")
    
    self_echo_risk_count = sum(1 for d in decisions if d.get("self_echo_risk", False))
    output_feedback_loop_risk_count = sum(1 for d in decisions if d.get("output_feedback_loop_risk", False))
    over_amplification_risk_count = sum(1 for d in decisions if d.get("over_amplification_risk", False))
    real_write_gate_open_count = sum(1 for d in decisions if d.get("real_write_gate_open", False))
    feedback_learning_gate_open_count = sum(1 for d in decisions if d.get("feedback_learning_gate_open", False))
    
    manifest = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "source_refined_observation_count": source_count,
        "shadow_gate_decision_count": len(decisions),
        "shadow_gate_passed_count": shadow_gate_passed_count,
        "shadow_gate_held_count": shadow_gate_held_count,
        "shadow_gate_blocked_count": shadow_gate_blocked_count,
        "self_echo_risk_count": self_echo_risk_count,
        "output_feedback_loop_risk_count": output_feedback_loop_risk_count,
        "over_amplification_risk_count": over_amplification_risk_count,
        "real_write_gate_open_count": real_write_gate_open_count,
        "feedback_learning_gate_open_count": feedback_learning_gate_open_count,
        "payload_ref_only": True,
        "real_feedback_write_allowed": False,
        "real_feedback_learning_allowed": False,
        "real_output_write_allowed": False,
        "real_expression_write_allowed": False,
        "output_feedback_shadow_gate_manifest_ready": False
    }
    
    # 判定 ready
    m = manifest
    manifest["output_feedback_shadow_gate_manifest_ready"] = (
        m["source_refined_observation_count"] > 0 and
        m["shadow_gate_decision_count"] == m["source_refined_observation_count"] and
        m["shadow_gate_passed_count"] == m["shadow_gate_decision_count"] and
        m["shadow_gate_held_count"] == 0 and
        m["shadow_gate_blocked_count"] == 0 and
        m["self_echo_risk_count"] == 0 and
        m["output_feedback_loop_risk_count"] == 0 and
        m["over_amplification_risk_count"] == 0 and
        m["real_write_gate_open_count"] == 0 and
        m["feedback_learning_gate_open_count"] == 0 and
        m["real_feedback_write_allowed"] == False and
        m["real_feedback_learning_allowed"] == False and
        m["real_output_write_allowed"] == False and
        m["real_expression_write_allowed"] == False
    )
    
    return manifest


def build_output_feedback_shadow_8_4_handoff(manifest: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建 8.4 handoff。
    """
    output_feedback_shadow_8_4_ready = manifest.get("output_feedback_shadow_gate_manifest_ready", False)
    
    handoff = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "output_feedback_shadow_8_4_ready": output_feedback_shadow_8_4_ready,
        "source_refined_observation_count": manifest.get("source_refined_observation_count", 0),
        "shadow_gate_decision_count": manifest.get("shadow_gate_decision_count", 0),
        "shadow_gate_passed_count": manifest.get("shadow_gate_passed_count", 0),
        "shadow_gate_held_count": manifest.get("shadow_gate_held_count", 0),
        "shadow_gate_blocked_count": manifest.get("shadow_gate_blocked_count", 0),
        "payload_ref_only": manifest.get("payload_ref_only", True),
        "real_feedback_write_allowed": manifest.get("real_feedback_write_allowed", False),
        "real_feedback_learning_allowed": manifest.get("real_feedback_learning_allowed", False),
        "real_output_write_allowed": manifest.get("real_output_write_allowed", False),
        "real_expression_write_allowed": manifest.get("real_expression_write_allowed", False),
        "next_primary_route": "expression_bridge_handoff",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.5.py",
        "handoff_ready": output_feedback_shadow_8_4_ready
    }
    
    return handoff


def build_output_feedback_shadow_8_4_summary() -> Dict[str, Any]:
    """
    构建 8.4 summary。
    """
    # 加载 8.3.1 主链产物
    source_8_3_1_summary_loaded = False
    source_8_3_1_handoff_loaded = False
    source_refined_observations_loaded = False
    source_risk_refinement_manifest_loaded = False
    output_feedback_shadow_8_3_1_ready = False
    
    refined_observations = []
    
    try:
        with open(get_output_feedback_shadow_8_3_1_summary_path(), 'r', encoding='utf-8') as f:
            summary_8_3_1 = json.load(f)
            source_8_3_1_summary_loaded = True
            output_feedback_shadow_8_3_1_ready = summary_8_3_1.get("output_feedback_shadow_8_3_1_ready", False)
    except Exception:
        pass
    
    try:
        with open(get_output_feedback_shadow_8_3_1_handoff_path(), 'r', encoding='utf-8') as f:
            json.load(f)
            source_8_3_1_handoff_loaded = True
    except Exception:
        pass
    
    try:
        path = get_expression_domain_feedback_shadow_observations_refined_path()
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        refined_observations.append(json.loads(line))
            source_refined_observations_loaded = True
    except Exception:
        pass
    
    try:
        with open(get_expression_feedback_shadow_risk_refinement_manifest_path(), 'r', encoding='utf-8') as f:
            json.load(f)
            source_risk_refinement_manifest_loaded = True
    except Exception:
        pass
    
    # 生成 gate decisions
    decisions = build_output_feedback_shadow_gate_decisions(refined_observations)
    
    # 写入 decisions
    with open(get_output_feedback_shadow_gate_decisions_path(), 'w', encoding='utf-8') as f:
        for d in decisions:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    
    # 构建 manifest
    manifest = build_output_feedback_shadow_gate_manifest(decisions, len(refined_observations))
    
    # 写入 manifest
    with open(get_output_feedback_shadow_gate_manifest_path(), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    
    # 构建 handoff
    handoff = build_output_feedback_shadow_8_4_handoff(manifest)
    
    # 写入 handoff
    with open(get_output_feedback_shadow_8_4_handoff_path(), 'w', encoding='utf-8') as f:
        json.dump(handoff, f, ensure_ascii=False, indent=2)
    
    # 计算统计数据
    shadow_gate_passed_count = manifest.get("shadow_gate_passed_count", 0)
    shadow_gate_held_count = manifest.get("shadow_gate_held_count", 0)
    shadow_gate_blocked_count = manifest.get("shadow_gate_blocked_count", 0)
    self_echo_risk_count = manifest.get("self_echo_risk_count", 0)
    output_feedback_loop_risk_count = manifest.get("output_feedback_loop_risk_count", 0)
    over_amplification_risk_count = manifest.get("over_amplification_risk_count", 0)
    real_write_gate_open_count = manifest.get("real_write_gate_open_count", 0)
    feedback_learning_gate_open_count = manifest.get("feedback_learning_gate_open_count", 0)
    
    payload_ref_only = manifest.get("payload_ref_only", True)
    real_feedback_write_allowed = manifest.get("real_feedback_write_allowed", False)
    real_feedback_learning_allowed = manifest.get("real_feedback_learning_allowed", False)
    real_output_write_allowed = manifest.get("real_output_write_allowed", False)
    real_expression_write_allowed = manifest.get("real_expression_write_allowed", False)
    
    # 判定 ready
    output_feedback_shadow_8_4_ready = (
        source_8_3_1_summary_loaded == True and
        source_8_3_1_handoff_loaded == True and
        source_refined_observations_loaded == True and
        source_risk_refinement_manifest_loaded == True and
        output_feedback_shadow_8_3_1_ready == True and
        len(refined_observations) > 0 and
        len(decisions) == len(refined_observations) and
        shadow_gate_passed_count == len(decisions) and
        shadow_gate_held_count == 0 and
        shadow_gate_blocked_count == 0 and
        self_echo_risk_count == 0 and
        output_feedback_loop_risk_count == 0 and
        over_amplification_risk_count == 0 and
        real_write_gate_open_count == 0 and
        feedback_learning_gate_open_count == 0 and
        real_feedback_write_allowed == False and
        real_feedback_learning_allowed == False and
        real_output_write_allowed == False and
        real_expression_write_allowed == False
    )
    
    # 生成 receipt
    if output_feedback_shadow_8_4_ready:
        receipt = "output_feedback_shadow_8_4_ready__shadow_gate_decisions_passed"
    else:
        receipt = "output_feedback_shadow_8_4_blocked__shadow_gate_incomplete"
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_8_3_1_summary_loaded": source_8_3_1_summary_loaded,
        "source_8_3_1_handoff_loaded": source_8_3_1_handoff_loaded,
        "source_refined_observations_loaded": source_refined_observations_loaded,
        "source_risk_refinement_manifest_loaded": source_risk_refinement_manifest_loaded,
        "output_feedback_shadow_8_3_1_ready": output_feedback_shadow_8_3_1_ready,
        "source_refined_observation_count": len(refined_observations),
        "shadow_gate_decision_count": len(decisions),
        "shadow_gate_passed_count": shadow_gate_passed_count,
        "shadow_gate_held_count": shadow_gate_held_count,
        "shadow_gate_blocked_count": shadow_gate_blocked_count,
        "self_echo_risk_count": self_echo_risk_count,
        "output_feedback_loop_risk_count": output_feedback_loop_risk_count,
        "over_amplification_risk_count": over_amplification_risk_count,
        "real_write_gate_open_count": real_write_gate_open_count,
        "feedback_learning_gate_open_count": feedback_learning_gate_open_count,
        "payload_ref_only": payload_ref_only,
        "real_feedback_write_allowed": real_feedback_write_allowed,
        "real_feedback_learning_allowed": real_feedback_learning_allowed,
        "real_output_write_allowed": real_output_write_allowed,
        "real_expression_write_allowed": real_expression_write_allowed,
        "output_feedback_shadow_gate_decisions_written": True,
        "output_feedback_shadow_gate_manifest_written": True,
        "output_feedback_shadow_8_4_handoff_written": True,
        "output_feedback_shadow_8_4_summary_written": True,
        "output_feedback_shadow_8_4_ready": output_feedback_shadow_8_4_ready,
        "next_primary_route": "expression_bridge_handoff",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.5.py",
        "output_feedback_shadow_8_4_receipt": receipt
    }
    
    # 写入 summary
    with open(get_output_feedback_shadow_8_4_summary_path(), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    return summary


def print_output_feedback_shadow_8_4_summary(summary: Dict[str, Any]):
    """
    打印 8.4 summary。
    """
    print("\n" + "="*80)
    print("OUTPUT FEEDBACK SHADOW 8.4 SUMMARY")
    print("="*80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_8_3_1_summary_loaded",
        "source_8_3_1_handoff_loaded",
        "source_refined_observations_loaded",
        "source_risk_refinement_manifest_loaded",
        "output_feedback_shadow_8_3_1_ready",
        "source_refined_observation_count",
        "shadow_gate_decision_count",
        "shadow_gate_passed_count",
        "shadow_gate_held_count",
        "shadow_gate_blocked_count",
        "self_echo_risk_count",
        "output_feedback_loop_risk_count",
        "over_amplification_risk_count",
        "real_write_gate_open_count",
        "feedback_learning_gate_open_count",
        "payload_ref_only",
        "real_feedback_write_allowed",
        "real_feedback_learning_allowed",
        "real_output_write_allowed",
        "real_expression_write_allowed",
        "output_feedback_shadow_gate_decisions_written",
        "output_feedback_shadow_gate_manifest_written",
        "output_feedback_shadow_8_4_handoff_written",
        "output_feedback_shadow_8_4_summary_written",
        "output_feedback_shadow_8_4_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "output_feedback_shadow_8_4_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("="*80)
    print()


# ==================== 8.5 表达桥交接 ====================

def build_expression_bridge_candidate(gate_decision: Dict[str, Any], index: int) -> Dict[str, Any]:
    """
    为每条 pass_shadow gate decision 生成一条 expression_bridge_candidate。
    """
    recovered_domain = gate_decision.get("recovered_domain", "")
    candidate_count = gate_decision.get("candidate_count", 0)
    shadow_gate_decision = gate_decision.get("shadow_gate_decision", "")
    shadow_gate_passed = gate_decision.get("shadow_gate_passed", False)
    real_feedback_write_allowed = gate_decision.get("real_feedback_write_allowed", False)
    real_feedback_learning_allowed = gate_decision.get("real_feedback_learning_allowed", False)
    real_output_write_allowed = gate_decision.get("real_output_write_allowed", False)
    real_expression_write_allowed = gate_decision.get("real_expression_write_allowed", False)
    
    # bridge_signal 判定
    bridge_signal = (
        shadow_gate_passed == True and
        candidate_count > 0 and
        real_feedback_write_allowed == False and
        real_feedback_learning_allowed == False and
        real_output_write_allowed == False and
        real_expression_write_allowed == False
    )
    
    bridge_weight = candidate_count
    bridge_ready = bridge_signal
    
    if bridge_ready:
        bridge_reason = "expression_bridge_candidate_ready_from_passed_shadow_gate"
    else:
        bridge_reason = "expression_bridge_candidate_blocked_by_gate_or_real_write"
    
    expression_bridge_candidate_id = f"expression_bridge_8_5_{index:04d}"
    source_gate_decision_id = gate_decision.get("gate_decision_id", "")
    
    return {
        "expression_bridge_candidate_id": expression_bridge_candidate_id,
        "source_gate_decision_id": source_gate_decision_id,
        "recovered_domain": recovered_domain,
        "candidate_count": candidate_count,
        "shadow_gate_decision": shadow_gate_decision,
        "shadow_gate_passed": shadow_gate_passed,
        "bridge_signal": bridge_signal,
        "bridge_weight": bridge_weight,
        "bridge_ready": bridge_ready,
        "bridge_reason": bridge_reason,
        "real_feedback_write_allowed": real_feedback_write_allowed,
        "real_feedback_learning_allowed": real_feedback_learning_allowed,
        "real_output_write_allowed": real_output_write_allowed,
        "real_expression_write_allowed": real_expression_write_allowed
    }


def build_expression_bridge_candidates(passed_decisions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    逐条调用 build_expression_bridge_candidate。
    按 recovered_domain 排序输出。
    """
    candidates = []
    for idx, decision in enumerate(passed_decisions):
        candidate = build_expression_bridge_candidate(decision, idx)
        candidates.append(candidate)
    
    # 按 recovered_domain 排序
    candidates.sort(key=lambda x: x.get("recovered_domain", ""))
    
    return candidates


def build_expression_bridge_manifest(candidates: List[Dict[str, Any]], 
                                     source_gate_decision_count: int,
                                     source_shadow_gate_passed_count: int) -> Dict[str, Any]:
    """
    构建表达桥清单。
    """
    expression_bridge_ready_count = sum(1 for c in candidates if c.get("bridge_ready", False))
    bridge_signal_count = sum(1 for c in candidates if c.get("bridge_signal", False))
    
    bridge_weights = [c.get("bridge_weight", 0) for c in candidates]
    max_bridge_weight = max(bridge_weights) if bridge_weights else 0
    mean_bridge_weight = sum(bridge_weights) / len(bridge_weights) if bridge_weights else 0
    
    manifest = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "source_gate_decision_count": source_gate_decision_count,
        "source_shadow_gate_passed_count": source_shadow_gate_passed_count,
        "expression_bridge_candidate_count": len(candidates),
        "expression_bridge_ready_count": expression_bridge_ready_count,
        "bridge_signal_count": bridge_signal_count,
        "max_bridge_weight": max_bridge_weight,
        "mean_bridge_weight": round(mean_bridge_weight, 2),
        "payload_ref_only": True,
        "real_feedback_write_allowed": False,
        "real_feedback_learning_allowed": False,
        "real_output_write_allowed": False,
        "real_expression_write_allowed": False,
        "expression_bridge_manifest_ready": False
    }
    
    # 判定 ready
    m = manifest
    manifest["expression_bridge_manifest_ready"] = (
        m["source_gate_decision_count"] > 0 and
        m["source_shadow_gate_passed_count"] == m["source_gate_decision_count"] and
        m["expression_bridge_candidate_count"] == m["source_shadow_gate_passed_count"] and
        m["expression_bridge_ready_count"] == m["expression_bridge_candidate_count"] and
        m["bridge_signal_count"] == m["expression_bridge_candidate_count"] and
        m["real_feedback_write_allowed"] == False and
        m["real_feedback_learning_allowed"] == False and
        m["real_output_write_allowed"] == False and
        m["real_expression_write_allowed"] == False
    )
    
    return manifest


def build_output_feedback_shadow_8_5_handoff(manifest: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建 8.5 handoff。
    """
    output_feedback_shadow_8_5_ready = manifest.get("expression_bridge_manifest_ready", False)
    
    handoff = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "output_feedback_shadow_8_5_ready": output_feedback_shadow_8_5_ready,
        "source_gate_decision_count": manifest.get("source_gate_decision_count", 0),
        "source_shadow_gate_passed_count": manifest.get("source_shadow_gate_passed_count", 0),
        "expression_bridge_candidate_count": manifest.get("expression_bridge_candidate_count", 0),
        "expression_bridge_ready_count": manifest.get("expression_bridge_ready_count", 0),
        "bridge_signal_count": manifest.get("bridge_signal_count", 0),
        "max_bridge_weight": manifest.get("max_bridge_weight", 0),
        "mean_bridge_weight": manifest.get("mean_bridge_weight", 0),
        "payload_ref_only": manifest.get("payload_ref_only", True),
        "real_feedback_write_allowed": manifest.get("real_feedback_write_allowed", False),
        "real_feedback_learning_allowed": manifest.get("real_feedback_learning_allowed", False),
        "real_output_write_allowed": manifest.get("real_output_write_allowed", False),
        "real_expression_write_allowed": manifest.get("real_expression_write_allowed", False),
        "next_primary_route": "output_feedback_shadow_close",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.close.py",
        "handoff_ready": output_feedback_shadow_8_5_ready
    }
    
    return handoff


def build_output_feedback_shadow_8_5_summary() -> Dict[str, Any]:
    """
    构建 8.5 summary。
    """
    # 加载 8.4 主链产物
    source_8_4_summary_loaded = False
    source_8_4_handoff_loaded = False
    source_gate_decisions_loaded = False
    source_gate_manifest_loaded = False
    output_feedback_shadow_8_4_ready = False
    
    gate_decisions = []
    gate_manifest = {}
    
    try:
        with open(get_output_feedback_shadow_8_4_summary_path(), 'r', encoding='utf-8') as f:
            summary_8_4 = json.load(f)
            source_8_4_summary_loaded = True
            output_feedback_shadow_8_4_ready = summary_8_4.get("output_feedback_shadow_8_4_ready", False)
    except Exception:
        pass
    
    try:
        with open(get_output_feedback_shadow_8_4_handoff_path(), 'r', encoding='utf-8') as f:
            json.load(f)
            source_8_4_handoff_loaded = True
    except Exception:
        pass
    
    try:
        path = get_output_feedback_shadow_gate_decisions_path()
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        gate_decisions.append(json.loads(line))
            source_gate_decisions_loaded = True
    except Exception:
        pass
    
    try:
        with open(get_output_feedback_shadow_gate_manifest_path(), 'r', encoding='utf-8') as f:
            gate_manifest = json.load(f)
            source_gate_manifest_loaded = True
    except Exception:
        pass
    
    # 筛选 pass_shadow 的 decisions
    passed_decisions = [d for d in gate_decisions if d.get("shadow_gate_passed", False)]
    
    # 生成 expression_bridge_candidates
    candidates = build_expression_bridge_candidates(passed_decisions)
    
    # 写入 candidates
    with open(get_expression_bridge_candidates_path(), 'w', encoding='utf-8') as f:
        for c in candidates:
            f.write(json.dumps(c, ensure_ascii=False) + '\n')
    
    # 构建 manifest
    source_gate_decision_count = len(gate_decisions)
    source_shadow_gate_passed_count = len(passed_decisions)
    manifest = build_expression_bridge_manifest(candidates, source_gate_decision_count, source_shadow_gate_passed_count)
    
    # 写入 manifest
    with open(get_expression_bridge_manifest_path(), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    
    # 构建 handoff
    handoff = build_output_feedback_shadow_8_5_handoff(manifest)
    
    # 写入 handoff
    with open(get_output_feedback_shadow_8_5_handoff_path(), 'w', encoding='utf-8') as f:
        json.dump(handoff, f, ensure_ascii=False, indent=2)
    
    # 计算统计数据
    source_shadow_gate_held_count = gate_manifest.get("shadow_gate_held_count", 0)
    source_shadow_gate_blocked_count = gate_manifest.get("shadow_gate_blocked_count", 0)
    
    expression_bridge_ready_count = manifest.get("expression_bridge_ready_count", 0)
    bridge_signal_count = manifest.get("bridge_signal_count", 0)
    max_bridge_weight = manifest.get("max_bridge_weight", 0)
    mean_bridge_weight = manifest.get("mean_bridge_weight", 0)
    
    payload_ref_only = manifest.get("payload_ref_only", True)
    real_feedback_write_allowed = manifest.get("real_feedback_write_allowed", False)
    real_feedback_learning_allowed = manifest.get("real_feedback_learning_allowed", False)
    real_output_write_allowed = manifest.get("real_output_write_allowed", False)
    real_expression_write_allowed = manifest.get("real_expression_write_allowed", False)
    
    # 判定 ready
    output_feedback_shadow_8_5_ready = (
        source_8_4_summary_loaded == True and
        source_8_4_handoff_loaded == True and
        source_gate_decisions_loaded == True and
        source_gate_manifest_loaded == True and
        output_feedback_shadow_8_4_ready == True and
        source_gate_decision_count > 0 and
        source_shadow_gate_passed_count == source_gate_decision_count and
        source_shadow_gate_held_count == 0 and
        source_shadow_gate_blocked_count == 0 and
        len(candidates) == source_shadow_gate_passed_count and
        expression_bridge_ready_count == len(candidates) and
        bridge_signal_count == len(candidates) and
        real_feedback_write_allowed == False and
        real_feedback_learning_allowed == False and
        real_output_write_allowed == False and
        real_expression_write_allowed == False
    )
    
    # 生成 receipt
    if output_feedback_shadow_8_5_ready:
        receipt = "output_feedback_shadow_8_5_ready__expression_bridge_handoff_ready"
    else:
        receipt = "output_feedback_shadow_8_5_blocked__expression_bridge_handoff_incomplete"
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_8_4_summary_loaded": source_8_4_summary_loaded,
        "source_8_4_handoff_loaded": source_8_4_handoff_loaded,
        "source_gate_decisions_loaded": source_gate_decisions_loaded,
        "source_gate_manifest_loaded": source_gate_manifest_loaded,
        "output_feedback_shadow_8_4_ready": output_feedback_shadow_8_4_ready,
        "source_gate_decision_count": source_gate_decision_count,
        "source_shadow_gate_passed_count": source_shadow_gate_passed_count,
        "source_shadow_gate_held_count": source_shadow_gate_held_count,
        "source_shadow_gate_blocked_count": source_shadow_gate_blocked_count,
        "expression_bridge_candidate_count": len(candidates),
        "expression_bridge_ready_count": expression_bridge_ready_count,
        "bridge_signal_count": bridge_signal_count,
        "max_bridge_weight": max_bridge_weight,
        "mean_bridge_weight": mean_bridge_weight,
        "payload_ref_only": payload_ref_only,
        "real_feedback_write_allowed": real_feedback_write_allowed,
        "real_feedback_learning_allowed": real_feedback_learning_allowed,
        "real_output_write_allowed": real_output_write_allowed,
        "real_expression_write_allowed": real_expression_write_allowed,
        "expression_bridge_candidates_written": True,
        "expression_bridge_manifest_written": True,
        "output_feedback_shadow_8_5_handoff_written": True,
        "output_feedback_shadow_8_5_summary_written": True,
        "output_feedback_shadow_8_5_ready": output_feedback_shadow_8_5_ready,
        "next_primary_route": "output_feedback_shadow_close",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.close.py",
        "output_feedback_shadow_8_5_receipt": receipt
    }
    
    # 写入 summary
    with open(get_output_feedback_shadow_8_5_summary_path(), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    return summary


def print_output_feedback_shadow_8_5_summary(summary: Dict[str, Any]):
    """
    打印 8.5 summary。
    """
    print("\n" + "="*80)
    print("OUTPUT FEEDBACK SHADOW 8.5 SUMMARY")
    print("="*80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_8_4_summary_loaded",
        "source_8_4_handoff_loaded",
        "source_gate_decisions_loaded",
        "source_gate_manifest_loaded",
        "output_feedback_shadow_8_4_ready",
        "source_gate_decision_count",
        "source_shadow_gate_passed_count",
        "source_shadow_gate_held_count",
        "source_shadow_gate_blocked_count",
        "expression_bridge_candidate_count",
        "expression_bridge_ready_count",
        "bridge_signal_count",
        "max_bridge_weight",
        "mean_bridge_weight",
        "payload_ref_only",
        "real_feedback_write_allowed",
        "real_feedback_learning_allowed",
        "real_output_write_allowed",
        "real_expression_write_allowed",
        "expression_bridge_candidates_written",
        "expression_bridge_manifest_written",
        "output_feedback_shadow_8_5_handoff_written",
        "output_feedback_shadow_8_5_summary_written",
        "output_feedback_shadow_8_5_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "output_feedback_shadow_8_5_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("="*80)
    print()


# ==================== 8.close 输出反馈影子收口 ====================

def build_output_feedback_shadow_round_8_chain_manifest(
    summaries: Dict[str, Any],
    bridge_candidates: List[Dict[str, Any]],
    bridge_manifest: Dict[str, Any]
) -> Dict[str, Any]:
    """
    构建第八轮链路清单。
    """
    round_8_chain_route = [
        "semantic_export_candidate",
        "output_shadow_candidate",
        "feedback_shadow_observation",
        "expression_frame_candidate",
        "expression_void_boundary",
        "expression_frame_group",
        "expression_group_metadata_recovery",
        "domain_feedback_shadow_observation",
        "feedback_shadow_risk_refinement",
        "output_feedback_shadow_gate",
        "expression_bridge_handoff"
    ]
    
    # 检查 8.3 blocked diagnostic
    output_feedback_shadow_8_3_ready = summaries.get("8_3", {}).get("output_feedback_shadow_8_3_ready", False)
    output_feedback_shadow_8_3_blocked_diagnostic = not output_feedback_shadow_8_3_ready
    
    manifest = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "round_8_chain_complete": False,
        "output_feedback_shadow_8_0_ready": summaries.get("8_0", {}).get("output_feedback_shadow_8_0_ready", False),
        "output_feedback_shadow_8_1_ready": summaries.get("8_1", {}).get("output_feedback_shadow_8_1_ready", False),
        "output_feedback_shadow_8_1_1_ready": summaries.get("8_1_1", {}).get("output_feedback_shadow_8_1_1_ready", False),
        "output_feedback_shadow_8_2_ready": summaries.get("8_2", {}).get("output_feedback_shadow_8_2_ready", False),
        "output_feedback_shadow_8_2_1_ready": summaries.get("8_2_1", {}).get("output_feedback_shadow_8_2_1_ready", False),
        "output_feedback_shadow_8_2_2_ready": summaries.get("8_2_2", {}).get("output_feedback_shadow_8_2_2_ready", False),
        "output_feedback_shadow_8_3_ready": output_feedback_shadow_8_3_ready,
        "output_feedback_shadow_8_3_1_ready": summaries.get("8_3_1", {}).get("output_feedback_shadow_8_3_1_ready", False),
        "output_feedback_shadow_8_4_ready": summaries.get("8_4", {}).get("output_feedback_shadow_8_4_ready", False),
        "output_feedback_shadow_8_5_ready": summaries.get("8_5", {}).get("output_feedback_shadow_8_5_ready", False),
        "output_feedback_shadow_8_3_blocked_diagnostic": output_feedback_shadow_8_3_blocked_diagnostic,
        "expression_bridge_candidate_count": len(bridge_candidates),
        "expression_bridge_ready_count": bridge_manifest.get("expression_bridge_ready_count", 0),
        "bridge_signal_count": bridge_manifest.get("bridge_signal_count", 0),
        "max_bridge_weight": bridge_manifest.get("max_bridge_weight", 0),
        "mean_bridge_weight": bridge_manifest.get("mean_bridge_weight", 0),
        "payload_ref_only": True,
        "real_feedback_write_allowed": False,
        "real_feedback_learning_allowed": False,
        "real_output_write_allowed": False,
        "real_expression_write_allowed": False,
        "round_8_chain_route": round_8_chain_route
    }
    
    # 判定 round_8_chain_complete
    m = manifest
    manifest["round_8_chain_complete"] = (
        m["output_feedback_shadow_8_0_ready"] == True and
        m["output_feedback_shadow_8_1_ready"] == True and
        m["output_feedback_shadow_8_1_1_ready"] == True and
        m["output_feedback_shadow_8_2_ready"] == True and
        m["output_feedback_shadow_8_2_1_ready"] == True and
        m["output_feedback_shadow_8_2_2_ready"] == True and
        m["output_feedback_shadow_8_3_1_ready"] == True and
        m["output_feedback_shadow_8_4_ready"] == True and
        m["output_feedback_shadow_8_5_ready"] == True and
        m["expression_bridge_candidate_count"] > 0 and
        m["expression_bridge_ready_count"] == m["expression_bridge_candidate_count"] and
        m["bridge_signal_count"] == m["expression_bridge_candidate_count"] and
        m["payload_ref_only"] == True and
        m["real_feedback_write_allowed"] == False and
        m["real_feedback_learning_allowed"] == False and
        m["real_output_write_allowed"] == False and
        m["real_expression_write_allowed"] == False
    )
    
    return manifest


def build_output_feedback_shadow_round_8_protocol_receipt(manifest: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建第八轮协议收据。
    """
    round_8_chain_complete = manifest.get("round_8_chain_complete", False)
    round_8_primary_result = "semantic_export_to_expression_bridge_shadow_only_chain_closed"
    
    receipt = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "round_8_closed": round_8_chain_complete,
        "round_8_chain_complete": round_8_chain_complete,
        "round_8_primary_result": round_8_primary_result,
        "expression_bridge_candidate_count": manifest.get("expression_bridge_candidate_count", 0),
        "expression_bridge_ready_count": manifest.get("expression_bridge_ready_count", 0),
        "payload_ref_only": manifest.get("payload_ref_only", True),
        "real_feedback_write_allowed": manifest.get("real_feedback_write_allowed", False),
        "real_feedback_learning_allowed": manifest.get("real_feedback_learning_allowed", False),
        "real_output_write_allowed": manifest.get("real_output_write_allowed", False),
        "real_expression_write_allowed": manifest.get("real_expression_write_allowed", False),
        "protocol_receipt": ""
    }
    
    if round_8_chain_complete:
        receipt["protocol_receipt"] = "output_feedback_shadow_round_8_closed__expression_bridge_handoff_ready"
    else:
        receipt["protocol_receipt"] = "output_feedback_shadow_round_8_blocked__close_incomplete"
    
    return receipt


def build_output_feedback_shadow_close_handoff(manifest: Dict[str, Any], receipt: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建收口交接。
    """
    output_feedback_shadow_close_ready = manifest.get("round_8_chain_complete", False)
    
    handoff = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "output_feedback_shadow_close_ready": output_feedback_shadow_close_ready,
        "round_8_chain_complete": manifest.get("round_8_chain_complete", False),
        "round_8_primary_result": receipt.get("round_8_primary_result", ""),
        "expression_bridge_candidate_count": manifest.get("expression_bridge_candidate_count", 0),
        "expression_bridge_ready_count": manifest.get("expression_bridge_ready_count", 0),
        "bridge_signal_count": manifest.get("bridge_signal_count", 0),
        "payload_ref_only": manifest.get("payload_ref_only", True),
        "real_feedback_write_allowed": manifest.get("real_feedback_write_allowed", False),
        "real_feedback_learning_allowed": manifest.get("real_feedback_learning_allowed", False),
        "real_output_write_allowed": manifest.get("real_output_write_allowed", False),
        "real_expression_write_allowed": manifest.get("real_expression_write_allowed", False),
        "next_primary_route": "expression_bridge_consumption",
        "next_primary_file_expected": "EXPRESSION-BRIDGE-CONSUMPTION-9.0.py",
        "handoff_ready": output_feedback_shadow_close_ready
    }
    
    return handoff


def build_output_feedback_shadow_8_close_summary() -> Dict[str, Any]:
    """
    构建 8.close summary。
    """
    # 加载所有阶段 summary 和 handoff
    summaries = {}
    source_states = {}
    
    stage_pairs = [
        ("8_0", "output_feedback_shadow_8_0"),
        ("8_1", "output_feedback_shadow_8_1"),
        ("8_1_1", "output_feedback_shadow_8_1_1"),
        ("8_2", "output_feedback_shadow_8_2"),
        ("8_2_1", "output_feedback_shadow_8_2_1"),
        ("8_2_2", "output_feedback_shadow_8_2_2"),
        ("8_3", "output_feedback_shadow_8_3"),
        ("8_3_1", "output_feedback_shadow_8_3_1"),
        ("8_4", "output_feedback_shadow_8_4"),
        ("8_5", "output_feedback_shadow_8_5")
    ]
    
    for key, prefix in stage_pairs:
        summary_loaded = False
        handoff_loaded = False
        ready = False
        
        try:
            summary_path = os.path.join(get_runtime_direct_root(), f"{prefix}", f"{prefix}_summary.json")
            with open(summary_path, 'r', encoding='utf-8') as f:
                summary_data = json.load(f)
                summaries[key] = summary_data
                summary_loaded = True
                ready = summary_data.get(f"{prefix}_ready", False)
        except Exception:
            summaries[key] = {}
        
        try:
            handoff_path = os.path.join(get_runtime_direct_root(), f"{prefix}", f"{prefix}_handoff.json")
            with open(handoff_path, 'r', encoding='utf-8') as f:
                json.load(f)
                handoff_loaded = True
        except Exception:
            pass
        
        source_states[f"source_{prefix.replace('_', '_')}_summary_loaded"] = summary_loaded
        source_states[f"{prefix}_ready"] = ready
    
    # 加载 8.5 主输出
    source_expression_bridge_candidates_loaded = False
    source_expression_bridge_manifest_loaded = False
    bridge_candidates = []
    bridge_manifest = {}
    
    try:
        candidates_path = get_expression_bridge_candidates_path()
        if os.path.exists(candidates_path):
            with open(candidates_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        bridge_candidates.append(json.loads(line))
            source_expression_bridge_candidates_loaded = True
    except Exception:
        pass
    
    try:
        manifest_path = get_expression_bridge_manifest_path()
        with open(manifest_path, 'r', encoding='utf-8') as f:
            bridge_manifest = json.load(f)
            source_expression_bridge_manifest_loaded = True
    except Exception:
        pass
    
    # 构建 chain manifest
    chain_manifest = build_output_feedback_shadow_round_8_chain_manifest(summaries, bridge_candidates, bridge_manifest)
    
    # 写入 chain manifest
    with open(get_output_feedback_shadow_round_8_chain_manifest_path(), 'w', encoding='utf-8') as f:
        json.dump(chain_manifest, f, ensure_ascii=False, indent=2)
    
    # 构建 protocol receipt
    protocol_receipt = build_output_feedback_shadow_round_8_protocol_receipt(chain_manifest)
    
    # 写入 protocol receipt
    with open(get_output_feedback_shadow_round_8_protocol_receipt_path(), 'w', encoding='utf-8') as f:
        json.dump(protocol_receipt, f, ensure_ascii=False, indent=2)
    
    # 构建 handoff
    handoff = build_output_feedback_shadow_close_handoff(chain_manifest, protocol_receipt)
    
    # 写入 handoff
    with open(get_output_feedback_shadow_close_handoff_path(), 'w', encoding='utf-8') as f:
        json.dump(handoff, f, ensure_ascii=False, indent=2)
    
    # 提取统计数据
    round_8_chain_complete = chain_manifest.get("round_8_chain_complete", False)
    expression_bridge_candidate_count = chain_manifest.get("expression_bridge_candidate_count", 0)
    expression_bridge_ready_count = chain_manifest.get("expression_bridge_ready_count", 0)
    bridge_signal_count = chain_manifest.get("bridge_signal_count", 0)
    max_bridge_weight = chain_manifest.get("max_bridge_weight", 0)
    mean_bridge_weight = chain_manifest.get("mean_bridge_weight", 0)
    payload_ref_only = chain_manifest.get("payload_ref_only", True)
    real_feedback_write_allowed = chain_manifest.get("real_feedback_write_allowed", False)
    real_feedback_learning_allowed = chain_manifest.get("real_feedback_learning_allowed", False)
    real_output_write_allowed = chain_manifest.get("real_output_write_allowed", False)
    real_expression_write_allowed = chain_manifest.get("real_expression_write_allowed", False)
    
    # 8.3 blocked diagnostic
    output_feedback_shadow_8_3_blocked_diagnostic = chain_manifest.get("output_feedback_shadow_8_3_blocked_diagnostic", False)
    
    # 判定 ready
    output_feedback_shadow_close_ready = (
        all(source_states.get(f"source_output_feedback_shadow_{stage}_summary_loaded", False) 
            for stage in ["8_0", "8_1", "8_1_1", "8_2", "8_2_1", "8_2_2", "8_3", "8_3_1", "8_4", "8_5"]) and
        source_expression_bridge_candidates_loaded == True and
        source_expression_bridge_manifest_loaded == True and
        round_8_chain_complete == True and
        expression_bridge_candidate_count > 0 and
        expression_bridge_ready_count == expression_bridge_candidate_count and
        bridge_signal_count == expression_bridge_candidate_count and
        payload_ref_only == True and
        real_feedback_write_allowed == False and
        real_feedback_learning_allowed == False and
        real_output_write_allowed == False and
        real_expression_write_allowed == False
    )
    
    # 生成 receipt
    if output_feedback_shadow_close_ready:
        receipt_text = "output_feedback_shadow_8_close_ready__round_8_shadow_expression_bridge_closed"
    else:
        receipt_text = "output_feedback_shadow_8_close_blocked__round_8_close_incomplete"
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_8_0_summary_loaded": source_states.get("source_output_feedback_shadow_8_0_summary_loaded", False),
        "source_8_1_summary_loaded": source_states.get("source_output_feedback_shadow_8_1_summary_loaded", False),
        "source_8_1_1_summary_loaded": source_states.get("source_output_feedback_shadow_8_1_1_summary_loaded", False),
        "source_8_2_summary_loaded": source_states.get("source_output_feedback_shadow_8_2_summary_loaded", False),
        "source_8_2_1_summary_loaded": source_states.get("source_output_feedback_shadow_8_2_1_summary_loaded", False),
        "source_8_2_2_summary_loaded": source_states.get("source_output_feedback_shadow_8_2_2_summary_loaded", False),
        "source_8_3_summary_loaded": source_states.get("source_output_feedback_shadow_8_3_summary_loaded", False),
        "source_8_3_1_summary_loaded": source_states.get("source_output_feedback_shadow_8_3_1_summary_loaded", False),
        "source_8_4_summary_loaded": source_states.get("source_output_feedback_shadow_8_4_summary_loaded", False),
        "source_8_5_summary_loaded": source_states.get("source_output_feedback_shadow_8_5_summary_loaded", False),
        "source_expression_bridge_candidates_loaded": source_expression_bridge_candidates_loaded,
        "source_expression_bridge_manifest_loaded": source_expression_bridge_manifest_loaded,
        "output_feedback_shadow_8_3_blocked_diagnostic": output_feedback_shadow_8_3_blocked_diagnostic,
        "round_8_chain_complete": round_8_chain_complete,
        "expression_bridge_candidate_count": expression_bridge_candidate_count,
        "expression_bridge_ready_count": expression_bridge_ready_count,
        "bridge_signal_count": bridge_signal_count,
        "max_bridge_weight": max_bridge_weight,
        "mean_bridge_weight": mean_bridge_weight,
        "payload_ref_only": payload_ref_only,
        "real_feedback_write_allowed": real_feedback_write_allowed,
        "real_feedback_learning_allowed": real_feedback_learning_allowed,
        "real_output_write_allowed": real_output_write_allowed,
        "real_expression_write_allowed": real_expression_write_allowed,
        "output_feedback_shadow_round_8_chain_manifest_written": True,
        "output_feedback_shadow_round_8_protocol_receipt_written": True,
        "output_feedback_shadow_close_handoff_written": True,
        "output_feedback_shadow_8_close_summary_written": True,
        "output_feedback_shadow_close_ready": output_feedback_shadow_close_ready,
        "next_primary_route": "expression_bridge_consumption",
        "next_primary_file_expected": "EXPRESSION-BRIDGE-CONSUMPTION-9.0.py",
        "output_feedback_shadow_8_close_receipt": receipt_text
    }
    
    # 写入 summary
    with open(get_output_feedback_shadow_8_close_summary_path(), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    return summary


def print_output_feedback_shadow_8_close_summary(summary: Dict[str, Any]):
    """
    打印 8.close summary。
    """
    print("\n" + "="*80)
    print("OUTPUT FEEDBACK SHADOW 8.CLOSE SUMMARY")
    print("="*80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_8_0_summary_loaded",
        "source_8_1_summary_loaded",
        "source_8_1_1_summary_loaded",
        "source_8_2_summary_loaded",
        "source_8_2_1_summary_loaded",
        "source_8_2_2_summary_loaded",
        "source_8_3_summary_loaded",
        "source_8_3_1_summary_loaded",
        "source_8_4_summary_loaded",
        "source_8_5_summary_loaded",
        "source_expression_bridge_candidates_loaded",
        "source_expression_bridge_manifest_loaded",
        "output_feedback_shadow_8_3_blocked_diagnostic",
        "round_8_chain_complete",
        "expression_bridge_candidate_count",
        "expression_bridge_ready_count",
        "bridge_signal_count",
        "max_bridge_weight",
        "mean_bridge_weight",
        "payload_ref_only",
        "real_feedback_write_allowed",
        "real_feedback_learning_allowed",
        "real_output_write_allowed",
        "real_expression_write_allowed",
        "output_feedback_shadow_round_8_chain_manifest_written",
        "output_feedback_shadow_round_8_protocol_receipt_written",
        "output_feedback_shadow_close_handoff_written",
        "output_feedback_shadow_8_close_summary_written",
        "output_feedback_shadow_close_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "output_feedback_shadow_8_close_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("="*80)
    print()


# ==================== 9.0 表达桥进入输出运行影子 ====================

def load_round_8_runtime_sources() -> Dict[str, Any]:
    """
    加载第八轮收口与 8.5 来源。
    """
    states = {
        "source_8_close_summary_loaded": False,
        "source_8_close_handoff_loaded": False,
        "source_expression_bridge_candidates_loaded": False,
        "source_expression_bridge_manifest_loaded": False,
        "source_8_5_handoff_loaded": False,
        "source_8_5_summary_loaded": False,
        "output_feedback_shadow_close_ready": False,
        "output_feedback_shadow_8_5_ready": False,
        "expression_bridge_candidate_count": 0,
        "expression_bridge_ready_count": 0,
        "bridge_signal_count": 0,
        "real_feedback_write_allowed": False,
        "real_feedback_learning_allowed": False,
        "real_output_write_allowed": False,
        "real_expression_write_allowed": False,
        "expression_bridge_candidates": []
    }
    
    # 加载 8.close summary
    try:
        with open(get_output_feedback_shadow_8_close_summary_path(), 'r', encoding='utf-8') as f:
            summary_data = json.load(f)
            states["source_8_close_summary_loaded"] = True
            states["output_feedback_shadow_close_ready"] = summary_data.get("output_feedback_shadow_close_ready", False)
    except Exception:
        pass
    
    # 加载 8.close handoff
    try:
        with open(get_output_feedback_shadow_close_handoff_path(), 'r', encoding='utf-8') as f:
            json.load(f)
            states["source_8_close_handoff_loaded"] = True
    except Exception:
        pass
    
    # 加载 expression_bridge_candidates
    try:
        path = get_expression_bridge_candidates_path()
        if os.path.exists(path):
            candidates = []
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        candidates.append(json.loads(line))
            states["source_expression_bridge_candidates_loaded"] = True
            states["expression_bridge_candidates"] = candidates
    except Exception:
        pass
    
    # 加载 expression_bridge_manifest
    try:
        with open(get_expression_bridge_manifest_path(), 'r', encoding='utf-8') as f:
            manifest_data = json.load(f)
            states["source_expression_bridge_manifest_loaded"] = True
            states["expression_bridge_candidate_count"] = manifest_data.get("expression_bridge_candidate_count", 0)
            states["expression_bridge_ready_count"] = manifest_data.get("expression_bridge_ready_count", 0)
            states["bridge_signal_count"] = manifest_data.get("bridge_signal_count", 0)
            states["real_feedback_write_allowed"] = manifest_data.get("real_feedback_write_allowed", False)
            states["real_feedback_learning_allowed"] = manifest_data.get("real_feedback_learning_allowed", False)
            states["real_output_write_allowed"] = manifest_data.get("real_output_write_allowed", False)
            states["real_expression_write_allowed"] = manifest_data.get("real_expression_write_allowed", False)
    except Exception:
        pass
    
    # 加载 8.5 handoff
    try:
        with open(get_output_feedback_shadow_8_5_handoff_path(), 'r', encoding='utf-8') as f:
            json.load(f)
            states["source_8_5_handoff_loaded"] = True
    except Exception:
        pass
    
    # 加载 8.5 summary
    try:
        with open(get_output_feedback_shadow_8_5_summary_path(), 'r', encoding='utf-8') as f:
            summary_data = json.load(f)
            states["source_8_5_summary_loaded"] = True
            states["output_feedback_shadow_8_5_ready"] = summary_data.get("output_feedback_shadow_8_5_ready", False)
    except Exception:
        pass
    
    return states


def build_output_runtime_shadow(candidate: Dict[str, Any], index: int) -> Dict[str, Any]:
    """
    从 expression_bridge_candidate 构建 output_runtime_shadow。
    """
    expression_bridge_candidate_id = candidate.get("expression_bridge_candidate_id", "")
    source_gate_decision_id = candidate.get("source_gate_decision_id", "")
    recovered_domain = candidate.get("recovered_domain", "")
    bridge_weight = candidate.get("bridge_weight", 0)
    bridge_ready = candidate.get("bridge_ready", False)
    bridge_signal = candidate.get("bridge_signal", False)
    real_feedback_write_allowed = candidate.get("real_feedback_write_allowed", False)
    real_feedback_learning_allowed = candidate.get("real_feedback_learning_allowed", False)
    real_output_write_allowed = candidate.get("real_output_write_allowed", False)
    real_expression_write_allowed = candidate.get("real_expression_write_allowed", False)
    
    # 计算 runtime shadow 字段
    runtime_shadow_signal = bridge_ready and bridge_signal
    all_real_write_gates_closed = (
        real_feedback_write_allowed == False and
        real_feedback_learning_allowed == False and
        real_output_write_allowed == False and
        real_expression_write_allowed == False
    )
    runtime_shadow_ready = runtime_shadow_signal and all_real_write_gates_closed
    
    output_runtime_shadow_id = f"output_runtime_shadow_9_0_{index:04d}"
    
    return {
        "output_runtime_shadow_id": output_runtime_shadow_id,
        "source_expression_bridge_candidate_id": expression_bridge_candidate_id,
        "source_gate_decision_id": source_gate_decision_id,
        "recovered_domain": recovered_domain,
        "bridge_weight": bridge_weight,
        "bridge_ready": bridge_ready,
        "bridge_signal": bridge_signal,
        "runtime_shadow_signal": runtime_shadow_signal,
        "runtime_shadow_ready": runtime_shadow_ready,
        "runtime_observable": True,
        "output_mode": "runtime_shadow_only",
        "generated_output_text": "",
        "real_output_written": False,
        "real_expression_written": False,
        "payload_ref_only": True,
        "source_payload_ref": expression_bridge_candidate_id,
        "trace_source_hint": {
            "from_expression_bridge_candidate": True,
            "from_shadow_gate_decision": True,
            "from_feedback_shadow_observation": False
        },
        "real_feedback_write_allowed": real_feedback_write_allowed,
        "real_feedback_learning_allowed": real_feedback_learning_allowed,
        "real_output_write_allowed": real_output_write_allowed,
        "real_expression_write_allowed": real_expression_write_allowed
    }


def build_output_runtime_shadows(expression_bridge_candidates: List[Dict[str, Any]]) -> tuple:
    """
    批量构建 output_runtime_shadows。
    返回 (shadows, stats)
    """
    shadows = []
    stats = {
        "output_runtime_shadow_count": 0,
        "output_runtime_shadow_ready_count": 0,
        "runtime_shadow_signal_count": 0,
        "generated_output_text_nonempty_count": 0,
        "real_output_written_count": 0,
        "real_expression_written_count": 0,
        "payload_ref_only_count": 0
    }
    
    for idx, candidate in enumerate(expression_bridge_candidates):
        shadow = build_output_runtime_shadow(candidate, idx)
        shadows.append(shadow)
        
        # 统计
        stats["output_runtime_shadow_count"] += 1
        if shadow.get("runtime_shadow_ready", False):
            stats["output_runtime_shadow_ready_count"] += 1
        if shadow.get("runtime_shadow_signal", False):
            stats["runtime_shadow_signal_count"] += 1
        if shadow.get("generated_output_text", "") != "":
            stats["generated_output_text_nonempty_count"] += 1
        if shadow.get("real_output_written", False):
            stats["real_output_written_count"] += 1
        if shadow.get("real_expression_written", False):
            stats["real_expression_written_count"] += 1
        if shadow.get("payload_ref_only", False):
            stats["payload_ref_only_count"] += 1
    
    return shadows, stats


def build_output_runtime_shadow_manifest(shadows: List[Dict[str, Any]], 
                                         source_states: Dict[str, Any],
                                         stats: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建 output_runtime_shadow_manifest。
    """
    manifest = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "source_output_feedback_shadow_version": SOURCE_OUTPUT_FEEDBACK_SHADOW_VERSION,
        "source_next_primary_route": SOURCE_NEXT_PRIMARY_ROUTE,
        "current_primary_route": CURRENT_PRIMARY_ROUTE,
        "route_renamed_from_bridge_consumption": ROUTE_RENAMED_FROM_BRIDGE_CONSUMPTION,
        "expression_bridge_candidate_count": source_states.get("expression_bridge_candidate_count", 0),
        "output_runtime_shadow_count": stats.get("output_runtime_shadow_count", 0),
        "output_runtime_shadow_ready_count": stats.get("output_runtime_shadow_ready_count", 0),
        "runtime_shadow_signal_count": stats.get("runtime_shadow_signal_count", 0),
        "payload_ref_only": True,
        "real_feedback_write_allowed": source_states.get("real_feedback_write_allowed", False),
        "real_feedback_learning_allowed": source_states.get("real_feedback_learning_allowed", False),
        "real_output_write_allowed": source_states.get("real_output_write_allowed", False),
        "real_expression_write_allowed": source_states.get("real_expression_write_allowed", False)
    }
    
    return manifest


def build_output_feedback_runtime_9_0_handoff(summary: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建 9.0 handoff。
    """
    output_feedback_runtime_9_0_ready = summary.get("output_feedback_runtime_9_0_ready", False)
    
    handoff = {
        "handoff_ready": output_feedback_runtime_9_0_ready,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_output_feedback_shadow_version": SOURCE_OUTPUT_FEEDBACK_SHADOW_VERSION,
        "source_next_primary_route": SOURCE_NEXT_PRIMARY_ROUTE,
        "current_primary_route": CURRENT_PRIMARY_ROUTE,
        "route_renamed_from_bridge_consumption": ROUTE_RENAMED_FROM_BRIDGE_CONSUMPTION,
        "output_runtime_shadow_count": summary.get("output_runtime_shadow_count", 0),
        "output_runtime_shadow_ready_count": summary.get("output_runtime_shadow_ready_count", 0),
        "runtime_shadow_signal_count": summary.get("runtime_shadow_signal_count", 0),
        "payload_ref_only": summary.get("payload_ref_only", True),
        "real_feedback_write_allowed": summary.get("real_feedback_write_allowed", False),
        "real_feedback_learning_allowed": summary.get("real_feedback_learning_allowed", False),
        "real_output_write_allowed": summary.get("real_output_write_allowed", False),
        "real_expression_write_allowed": summary.get("real_expression_write_allowed", False),
        "next_primary_route": "feedback_trace_shadow",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-RUNTIME-9.1.py",
        "recommended_next_task_cn": "从 output runtime shadow 生成 feedback trace shadow"
    }
    
    return handoff


def load_8_3_states() -> Dict[str, Any]:
    """
    加载 8.3 所需的状态。
    """
    states = {
        "source_8_2_2_summary_loaded": False,
        "source_8_2_2_handoff_loaded": False,
        "source_expression_group_metadata_recovery_probe_loaded": False,
        "source_expression_frame_candidates_with_recovered_metadata_loaded": False,
        "source_output_shadow_candidates_loaded": False,
        "source_feedback_shadow_observations_loaded": False,
        "output_feedback_shadow_8_2_2_ready": False,
        "candidates": [],
        "output_shadow_candidates": [],
        "feedback_shadow_observations": [],
        "indexes": {},
        "output_feedback_shadow_8_3_ready": False
    }
    
    # Load 8.2.2
    try:
        with open(get_output_feedback_shadow_8_2_2_summary_path(), 'r', encoding='utf-8') as f:
            s = json.load(f)
            states["source_8_2_2_summary_loaded"] = True
            states["output_feedback_shadow_8_2_2_ready"] = s.get("output_feedback_shadow_8_2_2_ready", False)
    except Exception: pass
    try:
        with open(get_output_feedback_shadow_8_2_2_handoff_path(), 'r', encoding='utf-8') as f:
            states["source_8_2_2_handoff_loaded"] = True
    except Exception: pass
    try:
        with open(get_expression_group_metadata_recovery_probe_path(), 'r', encoding='utf-8') as f:
            states["source_expression_group_metadata_recovery_probe_loaded"] = True
    except Exception: pass
    
    # Load candidates with recovered metadata
    try:
        path = get_expression_frame_candidates_with_recovered_metadata_path()
        candidates = []
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line: candidates.append(json.loads(line))
            states["source_expression_frame_candidates_with_recovered_metadata_loaded"] = True
        states["candidates"] = candidates
    except Exception: pass
    
    # Load 8.0 shadow products
    try:
        path = get_output_shadow_candidates_path()
        osc = []
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line: osc.append(json.loads(line))
            states["source_output_shadow_candidates_loaded"] = True
        states["output_shadow_candidates"] = osc
    except Exception: pass
    
    try:
        path = get_feedback_shadow_observations_path()
        fso = []
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line: fso.append(json.loads(line))
            states["source_feedback_shadow_observations_loaded"] = True
        states["feedback_shadow_observations"] = fso
    except Exception: pass
    
    # Build indexes
    states["indexes"] = build_shadow_reference_indexes(
        states["output_shadow_candidates"],
        states["feedback_shadow_observations"]
    )
    
    return states


def load_8_2_2_states() -> Dict[str, Any]:
    """
    加载 8.2.2 所需的状态。
    """
    states = {
        "source_8_1_1_summary_loaded": False,
        "source_8_1_1_handoff_loaded": False,
        "source_expression_frame_candidates_after_void_boundary_loaded": False,
        "source_8_2_summary_loaded": False,
        "source_8_2_handoff_loaded": False,
        "source_expression_frame_groups_loaded": False,
        "source_expression_frame_group_manifest_loaded": False,
        "source_8_2_1_summary_loaded": False,
        "source_8_2_1_handoff_loaded": False,
        "source_expression_group_coarsening_probe_loaded": False,
        "source_semantic_export_candidates_loaded": False,
        "source_large_corpus_records_loaded": False,
        "source_large_corpus_delta_shards_loaded": False,
        "output_feedback_shadow_8_1_1_ready": False,
        "output_feedback_shadow_8_2_ready": False,
        "output_feedback_shadow_8_2_1_ready": False,
        "candidates": [],
        "semantic_export_candidates": [],
        "large_corpus_records": [],
        "large_corpus_delta_shards": [],
        "probe_8_2_1": {},
        "indexes": {},
        "output_feedback_shadow_8_2_2_ready": False
    }
    
    # Load 8.1.1
    try:
        with open(get_output_feedback_shadow_8_1_1_summary_path(), 'r', encoding='utf-8') as f:
            s = json.load(f)
            states["source_8_1_1_summary_loaded"] = True
            states["output_feedback_shadow_8_1_1_ready"] = s.get("output_feedback_shadow_8_1_1_ready", False)
    except Exception: pass
    try:
        with open(get_output_feedback_shadow_8_1_1_handoff_path(), 'r', encoding='utf-8') as f:
            states["source_8_1_1_handoff_loaded"] = True
    except Exception: pass
    
    # Load candidates
    try:
        path = get_expression_frame_candidates_after_void_boundary_path()
        candidates = []
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line: candidates.append(json.loads(line))
            states["source_expression_frame_candidates_after_void_boundary_loaded"] = True
        states["candidates"] = candidates
    except Exception: pass
    
    # Load 8.2
    try:
        with open(get_output_feedback_shadow_8_2_summary_path(), 'r', encoding='utf-8') as f:
            s = json.load(f)
            states["source_8_2_summary_loaded"] = True
            states["output_feedback_shadow_8_2_ready"] = s.get("output_feedback_shadow_8_2_ready", False)
    except Exception: pass
    try:
        with open(get_output_feedback_shadow_8_2_handoff_path(), 'r', encoding='utf-8') as f:
            states["source_8_2_handoff_loaded"] = True
    except Exception: pass
    try:
        if os.path.exists(get_expression_frame_groups_path()): states["source_expression_frame_groups_loaded"] = True
    except Exception: pass
    try:
        with open(get_expression_frame_group_manifest_path(), 'r', encoding='utf-8') as f:
            states["source_expression_frame_group_manifest_loaded"] = True
    except Exception: pass
    
    # Load 8.2.1
    try:
        with open(get_output_feedback_shadow_8_2_1_summary_path(), 'r', encoding='utf-8') as f:
            s = json.load(f)
            states["source_8_2_1_summary_loaded"] = True
            states["output_feedback_shadow_8_2_1_ready"] = s.get("output_feedback_shadow_8_2_1_ready", False)
    except Exception: pass
    try:
        with open(get_output_feedback_shadow_8_2_1_handoff_path(), 'r', encoding='utf-8') as f:
            states["source_8_2_1_handoff_loaded"] = True
    except Exception: pass
    try:
        with open(get_expression_group_coarsening_probe_path(), 'r', encoding='utf-8') as f:
            states["probe_8_2_1"] = json.load(f)
            states["source_expression_group_coarsening_probe_loaded"] = True
    except Exception: pass
    
    # Load 7.7 & 7.1
    try:
        path = get_large_corpus_semantic_export_candidates_path()
        sec = []
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line: sec.append(json.loads(line))
            states["source_semantic_export_candidates_loaded"] = True
        states["semantic_export_candidates"] = sec
    except Exception: pass
    
    try:
        path = get_large_corpus_records_path()
        lcr = []
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line: lcr.append(json.loads(line))
            states["source_large_corpus_records_loaded"] = True
        states["large_corpus_records"] = lcr
    except Exception: pass
    
    try:
        path = get_large_corpus_delta_shards_path()
        lcds = []
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line: lcds.append(json.loads(line))
            states["source_large_corpus_delta_shards_loaded"] = True
        states["large_corpus_delta_shards"] = lcds
    except Exception: pass
    
    # Build indexes
    states["indexes"] = build_upstream_metadata_indexes(
        states["semantic_export_candidates"],
        states["large_corpus_records"],
        states["large_corpus_delta_shards"]
    )
    
    return states


# ==================== 5. 构建 expression_frame_groups ====================

def build_expression_frame_groups(candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    按 group_key 对通过空无边界检查的候选进行分组
    """
    groups_map = {}
    for c in candidates:
        # 使用粗化探针中的逻辑来生成 strict_key 作为分组键
        hints = extract_candidate_grouping_hints(c)
        keys = build_coarse_key_variants(hints)
        gk = keys["strict_key"]
        if gk not in groups_map:
            groups_map[gk] = {
                "info": hints,
                "members": []
            }
        groups_map[gk]["members"].append(c)
    
    groups = []
    for idx, (gk, data) in enumerate(groups_map.items()):
        members = data["members"]
        info = data["info"]
        
        # Metrics
        member_refs = [m.get("expression_frame_candidate_id") for m in members]
        all_str_refs = set()
        all_sig_refs = set()
        weights = []
        
        for m in members:
            for r in normalize_ref_list(m.get("source_text_refs")):
                all_str_refs.add(r)
            for r in normalize_ref_list(m.get("signature_refs")):
                all_sig_refs.add(r)
            w = m.get("expression_weight")
            if is_readable_number(w):
                weights.append(float(w))
        
        mean_w = sum(weights) / len(weights) if weights else 0.0
        max_w = max(weights) if weights else 0.0
        
        # Representative
        rep_id = ""
        if weights:
            max_idx = weights.index(max_w)
            rep_id = members[max_idx].get("expression_frame_candidate_id", "")
        elif members:
            rep_id = members[0].get("expression_frame_candidate_id", "")
            
        # Status Flags
        all_sb = all(m.get("source_backed", False) for m in members)
        all_st = all(m.get("source_traceable", False) for m in members)
        all_sigt = all(m.get("signature_traceable", False) for m in members)
        all_so = all(m.get("shadow_only", False) for m in members)
        
        comp_pool_ready = (
            len(members) > 0 and
            len(all_str_refs) > 0 and
            len(all_sig_refs) > 0 and
            is_readable_number(mean_w) and
            is_readable_number(max_w)
        )
        
        group_ready = (
            comp_pool_ready and
            all_sb and all_st and all_sigt and all_so
        )
        
        groups.append({
            "expression_group_id": f"expr_group_8_2_{idx:04d}",
            "group_key": gk,
            "binding_scope": info["binding_scope"],
            "binding_key": info["binding_key"],
            "primary_signature_ref": info["primary_signature_ref"],
            "candidate_count": len(members),
            "source_text_ref_count": len(all_str_refs),
            "signature_ref_count": len(all_sig_refs),
            "mean_expression_weight": mean_w,
            "max_expression_weight": max_w,
            "representative_expression_frame_candidate_id": rep_id,
            "member_candidate_refs": member_refs,
            "group_weight": mean_w,
            "group_rank_hint": max_w,
            "competition_pool_ready": comp_pool_ready,
            "source_backed": all_sb,
            "source_traceable": all_st,
            "signature_traceable": all_sigt,
            "shadow_only": all_so,
            "payload_ref_only": True,
            "real_expression_write_allowed": False,
            "real_output_write_allowed": False,
            "real_feedback_write_allowed": False,
            "group_ready": group_ready
        })
        
    write_jsonl(get_expression_frame_groups_path(), groups)
    return groups


# ==================== 6. 构建 manifest ====================

def build_expression_frame_group_manifest(candidates: List[Dict[str, Any]], groups: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    构建表达帧分组清单
    """
    eligible_count = len(candidates)
    group_count = len(groups)
    grouped_count = sum(g.get("candidate_count", 0) for g in groups)
    ungrouped_count = eligible_count - grouped_count
    
    single_count = sum(1 for g in groups if g.get("candidate_count") == 1)
    multi_count = sum(1 for g in groups if g.get("candidate_count") > 1)
    
    sizes = [g.get("candidate_count", 0) for g in groups]
    max_size = max(sizes) if sizes else 0
    mean_size = grouped_count / group_count if group_count > 0 else 0.0
    
    sb_count = sum(1 for g in groups if g.get("source_backed", False))
    st_count = sum(1 for g in groups if g.get("source_traceable", False))
    sigt_count = sum(1 for g in groups if g.get("signature_traceable", False))
    so_count = sum(1 for g in groups if g.get("shadow_only", False))
    cp_ready_count = sum(1 for g in groups if g.get("competition_pool_ready", False))
    ready_count = sum(1 for g in groups if g.get("group_ready", False))
    
    manifest_ready = (
        eligible_count > 0 and
        group_count > 0 and
        grouped_count == eligible_count and
        ungrouped_count == 0 and
        ready_count == group_count
    )
    
    manifest = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "eligible_expression_frame_candidate_count": eligible_count,
        "expression_frame_group_count": group_count,
        "grouped_expression_frame_candidate_count": grouped_count,
        "ungrouped_expression_frame_candidate_count": ungrouped_count,
        "single_member_group_count": single_count,
        "multi_member_group_count": multi_count,
        "max_group_size": max_size,
        "mean_group_size": mean_size,
        "source_backed_group_count": sb_count,
        "source_traceable_group_count": st_count,
        "signature_traceable_group_count": sigt_count,
        "shadow_only_group_count": so_count,
        "competition_pool_ready_group_count": cp_ready_count,
        "group_ready_count": ready_count,
        "payload_ref_only": True,
        "real_expression_write_allowed": False,
        "real_output_write_allowed": False,
        "real_feedback_write_allowed": False,
        "expression_frame_group_manifest_ready": manifest_ready
    }
    
    write_json(get_expression_frame_group_manifest_path(), manifest)
    return manifest


# ==================== 7. 构建 handoff ====================

def build_output_feedback_shadow_8_2_handoff(manifest: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建第八轮交接 (8.2)
    """
    ready = manifest.get("expression_frame_group_manifest_ready", False)
    
    handoff = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "output_feedback_shadow_8_2_ready": ready,
        "eligible_expression_frame_candidate_count": manifest.get("eligible_expression_frame_candidate_count", 0),
        "expression_frame_group_count": manifest.get("expression_frame_group_count", 0),
        "grouped_expression_frame_candidate_count": manifest.get("grouped_expression_frame_candidate_count", 0),
        "competition_pool_ready_group_count": manifest.get("competition_pool_ready_group_count", 0),
        "group_ready_count": manifest.get("group_ready_count", 0),
        "payload_ref_only": True,
        "real_expression_write_allowed": False,
        "real_output_write_allowed": False,
        "real_feedback_write_allowed": False,
        "next_primary_route": "expression_group_feedback_shadow_observation",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.3.py",
        "handoff_ready": ready
    }
    
    write_json(get_output_feedback_shadow_8_2_handoff_path(), handoff)
    return handoff


# ==================== 8. 构建 8.2 summary ====================

def load_8_2_states() -> Dict[str, Any]:
    """
    读取 8.1.1 产物
    """
    states = {}
    try:
        with open(get_output_feedback_shadow_8_1_1_summary_path(), "r", encoding="utf-8") as f:
            states["source_8_1_1_summary"] = json.load(f)
            states["source_8_1_1_summary_loaded"] = True
    except Exception:
        states["source_8_1_1_summary"] = None
        states["source_8_1_1_summary_loaded"] = False

    try:
        with open(get_output_feedback_shadow_8_1_1_handoff_path(), "r", encoding="utf-8") as f:
            states["source_8_1_1_handoff"] = json.load(f)
            states["source_8_1_1_handoff_loaded"] = True
    except Exception:
        states["source_8_1_1_handoff"] = None
        states["source_8_1_1_handoff_loaded"] = False

    try:
        with open(get_expression_void_boundary_report_path(), "r", encoding="utf-8") as f:
            states["source_expression_void_boundary_report"] = json.load(f)
            states["source_expression_void_boundary_report_loaded"] = True
    except Exception:
        states["source_expression_void_boundary_report"] = None
        states["source_expression_void_boundary_report_loaded"] = False

    try:
        states["source_expression_frame_candidates_after_void_boundary"] = list(load_jsonl(get_expression_frame_candidates_after_void_boundary_path()))
        states["source_expression_frame_candidates_after_void_boundary_loaded"] = len(states["source_expression_frame_candidates_after_void_boundary"]) > 0
    except Exception:
        states["source_expression_frame_candidates_after_void_boundary"] = []
        states["source_expression_frame_candidates_after_void_boundary_loaded"] = False
        
    return states


def build_output_feedback_shadow_8_2_summary() -> Dict[str, Any]:
    """
    构建第八轮 (8.2) 摘要
    """
    states = load_8_2_states()
    
    # 8.1.1 Status
    s8_1_1_summary = states.get("source_8_1_1_summary") or {}
    out_8_1_1_ready = s8_1_1_summary.get("output_feedback_shadow_8_1_1_ready", False)
    eligible_count = s8_1_1_summary.get("void_boundary_passed_count", 0)
    
    # Build 8.2 Artifacts
    candidates = states.get("source_expression_frame_candidates_after_void_boundary", [])
    groups = build_expression_frame_groups(candidates)
    manifest = build_expression_frame_group_manifest(candidates, groups)
    handoff = build_output_feedback_shadow_8_2_handoff(manifest)
    
    # Metrics
    group_count = manifest.get("expression_frame_group_count", 0)
    grouped_count = manifest.get("grouped_expression_frame_candidate_count", 0)
    ungrouped_count = manifest.get("ungrouped_expression_frame_candidate_count", 0)
    ready_count = manifest.get("group_ready_count", 0)
    
    overall_ready = (
        states.get("source_8_1_1_summary_loaded", False) and
        states.get("source_8_1_1_handoff_loaded", False) and
        states.get("source_expression_void_boundary_report_loaded", False) and
        states.get("source_expression_frame_candidates_after_void_boundary_loaded", False) and
        out_8_1_1_ready and
        eligible_count > 0 and
        group_count > 0 and
        grouped_count == eligible_count and
        ungrouped_count == 0 and
        ready_count == group_count
    )
    
    receipt_msg = (
        "output_feedback_shadow_8_2_ready__expression_frame_groups_generated"
        if overall_ready
        else "output_feedback_shadow_8_2_blocked__expression_frame_grouping_incomplete"
    )
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_8_1_1_summary_loaded": states.get("source_8_1_1_summary_loaded", False),
        "source_8_1_1_handoff_loaded": states.get("source_8_1_1_handoff_loaded", False),
        "source_expression_void_boundary_report_loaded": states.get("source_expression_void_boundary_report_loaded", False),
        "source_expression_frame_candidates_after_void_boundary_loaded": states.get("source_expression_frame_candidates_after_void_boundary_loaded", False),
        "output_feedback_shadow_8_1_1_ready": out_8_1_1_ready,
        "eligible_expression_frame_candidate_count": eligible_count,
        "expression_frame_group_count": group_count,
        "grouped_expression_frame_candidate_count": grouped_count,
        "ungrouped_expression_frame_candidate_count": ungrouped_count,
        "single_member_group_count": manifest.get("single_member_group_count", 0),
        "multi_member_group_count": manifest.get("multi_member_group_count", 0),
        "max_group_size": manifest.get("max_group_size", 0),
        "mean_group_size": manifest.get("mean_group_size", 0.0),
        "source_backed_group_count": manifest.get("source_backed_group_count", 0),
        "source_traceable_group_count": manifest.get("source_traceable_group_count", 0),
        "signature_traceable_group_count": manifest.get("signature_traceable_group_count", 0),
        "shadow_only_group_count": manifest.get("shadow_only_group_count", 0),
        "competition_pool_ready_group_count": manifest.get("competition_pool_ready_group_count", 0),
        "group_ready_count": ready_count,
        "payload_ref_only": True,
        "real_expression_write_allowed": False,
        "real_output_write_allowed": False,
        "real_feedback_write_allowed": False,
        "expression_frame_groups_written": bool(groups),
        "expression_frame_group_manifest_written": bool(manifest),
        "output_feedback_shadow_8_2_handoff_written": bool(handoff),
        "output_feedback_shadow_8_2_summary_written": False,
        "output_feedback_shadow_8_2_ready": overall_ready,
        "next_primary_route": "expression_group_feedback_shadow_observation",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.3.py",
        "output_feedback_shadow_8_2_receipt": receipt_msg
    }
    
    summary_path = get_output_feedback_shadow_8_2_summary_path()
    summary_written = write_json(summary_path, summary)
    summary["output_feedback_shadow_8_2_summary_written"] = summary_written
    if summary_written:
        write_json(summary_path, summary)
        
    return summary


# ==================== 9. 打印 8.2 summary ====================

def print_output_feedback_shadow_8_2_summary(summary: Dict[str, Any]) -> None:
    """打印第八轮 (8.2) 摘要"""
    print("\n" + "=" * 80)
    print("OUTPUT FEEDBACK SHADOW 8.2 SUMMARY")
    print("=" * 80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_8_1_1_summary_loaded",
        "source_8_1_1_handoff_loaded",
        "source_expression_void_boundary_report_loaded",
        "source_expression_frame_candidates_after_void_boundary_loaded",
        "output_feedback_shadow_8_1_1_ready",
        "eligible_expression_frame_candidate_count",
        "expression_frame_group_count",
        "grouped_expression_frame_candidate_count",
        "ungrouped_expression_frame_candidate_count",
        "single_member_group_count",
        "multi_member_group_count",
        "max_group_size",
        "mean_group_size",
        "source_backed_group_count",
        "source_traceable_group_count",
        "signature_traceable_group_count",
        "shadow_only_group_count",
        "competition_pool_ready_group_count",
        "group_ready_count",
        "payload_ref_only",
        "real_expression_write_allowed",
        "real_output_write_allowed",
        "real_feedback_write_allowed",
        "expression_frame_groups_written",
        "expression_frame_group_manifest_written",
        "output_feedback_shadow_8_2_handoff_written",
        "output_feedback_shadow_8_2_summary_written",
        "output_feedback_shadow_8_2_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "output_feedback_shadow_8_2_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("=" * 80)
    print()


def build_output_feedback_runtime_9_0_summary() -> Dict[str, Any]:
    """
    构建 9.0 summary。
    """
    # 加载第八轮来源
    source_states = load_round_8_runtime_sources()
    
    # 获取 expression_bridge_candidates
    candidates = source_states.get("expression_bridge_candidates", [])
    
    # 构建 output_runtime_shadows
    shadows, stats = build_output_runtime_shadows(candidates)
    
    # 写入 output_runtime_shadows.jsonl
    with open(get_output_runtime_shadows_path(), 'w', encoding='utf-8') as f:
        for shadow in shadows:
            f.write(json.dumps(shadow, ensure_ascii=False) + '\n')
    
    # 构建 manifest
    manifest = build_output_runtime_shadow_manifest(shadows, source_states, stats)
    
    # 写入 manifest
    with open(get_output_runtime_shadow_manifest_path(), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    
    # 提取统计数据
    expression_bridge_candidate_count = source_states.get("expression_bridge_candidate_count", 0)
    expression_bridge_ready_count = source_states.get("expression_bridge_ready_count", 0)
    bridge_signal_count = source_states.get("bridge_signal_count", 0)
    
    output_runtime_shadow_count = stats.get("output_runtime_shadow_count", 0)
    output_runtime_shadow_ready_count = stats.get("output_runtime_shadow_ready_count", 0)
    runtime_shadow_signal_count = stats.get("runtime_shadow_signal_count", 0)
    generated_output_text_nonempty_count = stats.get("generated_output_text_nonempty_count", 0)
    real_output_written_count = stats.get("real_output_written_count", 0)
    real_expression_written_count = stats.get("real_expression_written_count", 0)
    payload_ref_only_count = stats.get("payload_ref_only_count", 0)
    
    payload_ref_only = manifest.get("payload_ref_only", True)
    real_feedback_write_allowed = manifest.get("real_feedback_write_allowed", False)
    real_feedback_learning_allowed = manifest.get("real_feedback_learning_allowed", False)
    real_output_write_allowed = manifest.get("real_output_write_allowed", False)
    real_expression_write_allowed = manifest.get("real_expression_write_allowed", False)
    
    # 判定 ready
    output_feedback_runtime_9_0_ready = (
        source_states.get("source_8_close_summary_loaded", False) == True and
        source_states.get("source_8_close_handoff_loaded", False) == True and
        source_states.get("source_expression_bridge_candidates_loaded", False) == True and
        source_states.get("source_expression_bridge_manifest_loaded", False) == True and
        source_states.get("source_8_5_handoff_loaded", False) == True and
        source_states.get("source_8_5_summary_loaded", False) == True and
        source_states.get("output_feedback_shadow_close_ready", False) == True and
        source_states.get("output_feedback_shadow_8_5_ready", False) == True and
        expression_bridge_candidate_count > 0 and
        output_runtime_shadow_count == expression_bridge_candidate_count and
        output_runtime_shadow_ready_count == expression_bridge_ready_count and
        runtime_shadow_signal_count == bridge_signal_count and
        payload_ref_only == True and
        generated_output_text_nonempty_count == 0 and
        real_output_written_count == 0 and
        real_expression_written_count == 0 and
        real_feedback_write_allowed == False and
        real_feedback_learning_allowed == False and
        real_output_write_allowed == False and
        real_expression_write_allowed == False
    )
    
    # 生成 receipt
    if output_feedback_runtime_9_0_ready:
        receipt_text = "output_feedback_runtime_9_0_ready__expression_bridge_to_runtime_shadow_complete"
    else:
        receipt_text = "output_feedback_runtime_9_0_blocked__runtime_shadow_incomplete"
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_output_feedback_shadow_version": SOURCE_OUTPUT_FEEDBACK_SHADOW_VERSION,
        "source_next_primary_route": SOURCE_NEXT_PRIMARY_ROUTE,
        "current_primary_route": CURRENT_PRIMARY_ROUTE,
        "route_renamed_from_bridge_consumption": ROUTE_RENAMED_FROM_BRIDGE_CONSUMPTION,
        "source_8_close_summary_loaded": source_states.get("source_8_close_summary_loaded", False),
        "source_8_close_handoff_loaded": source_states.get("source_8_close_handoff_loaded", False),
        "source_expression_bridge_candidates_loaded": source_states.get("source_expression_bridge_candidates_loaded", False),
        "source_expression_bridge_manifest_loaded": source_states.get("source_expression_bridge_manifest_loaded", False),
        "source_8_5_handoff_loaded": source_states.get("source_8_5_handoff_loaded", False),
        "source_8_5_summary_loaded": source_states.get("source_8_5_summary_loaded", False),
        "output_feedback_shadow_close_ready": source_states.get("output_feedback_shadow_close_ready", False),
        "output_feedback_shadow_8_5_ready": source_states.get("output_feedback_shadow_8_5_ready", False),
        "expression_bridge_candidate_count": expression_bridge_candidate_count,
        "expression_bridge_ready_count": expression_bridge_ready_count,
        "bridge_signal_count": bridge_signal_count,
        "output_runtime_shadow_count": output_runtime_shadow_count,
        "output_runtime_shadow_ready_count": output_runtime_shadow_ready_count,
        "runtime_shadow_signal_count": runtime_shadow_signal_count,
        "payload_ref_only": payload_ref_only,
        "payload_ref_only_count": payload_ref_only_count,
        "generated_output_text_nonempty_count": generated_output_text_nonempty_count,
        "real_output_written_count": real_output_written_count,
        "real_expression_written_count": real_expression_written_count,
        "real_feedback_write_allowed": real_feedback_write_allowed,
        "real_feedback_learning_allowed": real_feedback_learning_allowed,
        "real_output_write_allowed": real_output_write_allowed,
        "real_expression_write_allowed": real_expression_write_allowed,
        "output_runtime_shadows_written": True,
        "output_runtime_shadow_manifest_written": True,
        "output_feedback_runtime_9_0_handoff_written": True,
        "output_feedback_runtime_9_0_summary_written": True,
        "output_feedback_runtime_9_0_ready": output_feedback_runtime_9_0_ready,
        "next_primary_route": "feedback_trace_shadow",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-RUNTIME-9.1.py",
        "output_feedback_runtime_9_0_receipt": receipt_text
    }
    
    # 构建 handoff
    handoff = build_output_feedback_runtime_9_0_handoff(summary)
    
    # 写入 handoff
    with open(get_output_feedback_runtime_9_0_handoff_path(), 'w', encoding='utf-8') as f:
        json.dump(handoff, f, ensure_ascii=False, indent=2)
    
    # 写入 summary
    with open(get_output_feedback_runtime_9_0_summary_path(), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    return summary


def print_output_feedback_runtime_9_0_summary(summary: Dict[str, Any]):
    """
    打印 9.0 summary。
    """
    print("\n" + "="*80)
    print("OUTPUT FEEDBACK RUNTIME 9.0 SUMMARY")
    print("="*80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_output_feedback_shadow_version",
        "source_next_primary_route",
        "current_primary_route",
        "route_renamed_from_bridge_consumption",
        "output_feedback_runtime_9_0_ready",
        "expression_bridge_candidate_count",
        "output_runtime_shadow_count",
        "output_runtime_shadow_ready_count",
        "runtime_shadow_signal_count",
        "payload_ref_only",
        "generated_output_text_nonempty_count",
        "real_output_written_count",
        "real_expression_written_count",
        "real_feedback_write_allowed",
        "real_feedback_learning_allowed",
        "real_output_write_allowed",
        "real_expression_write_allowed",
        "next_primary_route",
        "next_primary_file_expected",
        "output_feedback_runtime_9_0_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("="*80)
    print()


# ==================== 9.1 从输出运行影子生成反馈追踪影子 ====================

def load_output_feedback_runtime_9_1_sources() -> Dict[str, Any]:
    """
    加载 9.1 所需的所有来源。
    """
    states = {
        # 9.0 sources
        "source_output_runtime_shadows_loaded": False,
        "source_output_runtime_shadow_manifest_loaded": False,
        "source_9_0_handoff_loaded": False,
        "source_9_0_summary_loaded": False,
        "output_feedback_runtime_9_0_ready": False,
        "output_runtime_shadows": [],
        
        # Round 8 sources
        "source_expression_bridge_candidates_loaded": False,
        "source_expression_bridge_manifest_loaded": False,
        "source_gate_decisions_loaded": False,
        "source_gate_manifest_loaded": False,
        "source_feedback_shadow_observations_loaded": False,
        "source_refined_feedback_observations_loaded": False,
        "source_risk_refinement_manifest_loaded": False,
        "source_8_close_summary_loaded": False,
        
        "expression_bridge_candidates": [],
        "gate_decisions": [],
        "feedback_shadow_observations": [],
        "refined_feedback_observations": [],
        
        # Source counts
        "expression_bridge_candidate_source_count": 0,
        "gate_decision_source_count": 0,
        "feedback_shadow_observation_source_count": 0,
        "refined_feedback_observation_source_count": 0,
        "output_runtime_shadow_source_count": 0
    }
    
    # Load 9.0 output_runtime_shadows
    try:
        path = get_output_runtime_shadows_path()
        if os.path.exists(path):
            shadows = []
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        shadows.append(json.loads(line))
            states["source_output_runtime_shadows_loaded"] = True
            states["output_runtime_shadows"] = shadows
            states["output_runtime_shadow_source_count"] = len(shadows)
    except Exception:
        pass
    
    # Load 9.0 manifest
    try:
        with open(get_output_runtime_shadow_manifest_path(), 'r', encoding='utf-8') as f:
            json.load(f)
            states["source_output_runtime_shadow_manifest_loaded"] = True
    except Exception:
        pass
    
    # Load 9.0 handoff
    try:
        with open(get_output_feedback_runtime_9_0_handoff_path(), 'r', encoding='utf-8') as f:
            json.load(f)
            states["source_9_0_handoff_loaded"] = True
    except Exception:
        pass
    
    # Load 9.0 summary
    try:
        with open(get_output_feedback_runtime_9_0_summary_path(), 'r', encoding='utf-8') as f:
            summary_data = json.load(f)
            states["source_9_0_summary_loaded"] = True
            states["output_feedback_runtime_9_0_ready"] = summary_data.get("output_feedback_runtime_9_0_ready", False)
    except Exception:
        pass
    
    # Load expression_bridge_candidates
    try:
        path = get_expression_bridge_candidates_path()
        if os.path.exists(path):
            candidates = []
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        candidates.append(json.loads(line))
            states["source_expression_bridge_candidates_loaded"] = True
            states["expression_bridge_candidates"] = candidates
            states["expression_bridge_candidate_source_count"] = len(candidates)
    except Exception:
        pass
    
    # Load gate_decisions
    try:
        path = get_output_feedback_shadow_gate_decisions_path()
        if os.path.exists(path):
            decisions = []
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        decisions.append(json.loads(line))
            states["source_gate_decisions_loaded"] = True
            states["gate_decisions"] = decisions
            states["gate_decision_source_count"] = len(decisions)
    except Exception:
        pass
    
    # Load feedback_shadow_observations
    try:
        path = get_feedback_shadow_observations_path()
        if os.path.exists(path):
            observations = []
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        observations.append(json.loads(line))
            states["source_feedback_shadow_observations_loaded"] = True
            states["feedback_shadow_observations"] = observations
            states["feedback_shadow_observation_source_count"] = len(observations)
    except Exception:
        pass
    
    # Load refined_feedback_observations
    try:
        path = get_expression_domain_feedback_shadow_observations_refined_path()
        if os.path.exists(path):
            observations = []
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        observations.append(json.loads(line))
            states["source_refined_feedback_observations_loaded"] = True
            states["refined_feedback_observations"] = observations
            states["refined_feedback_observation_source_count"] = len(observations)
    except Exception:
        pass
    
    # Load 8.close summary
    try:
        with open(get_output_feedback_shadow_8_close_summary_path(), 'r', encoding='utf-8') as f:
            json.load(f)
            states["source_8_close_summary_loaded"] = True
    except Exception:
        pass
    
    return states


def build_multi_key_index(rows: List[Dict[str, Any]], id_fields: List[str]) -> tuple:
    """
    建立多键索引。
    对每一行，遍历全部 id_fields。
    每个非空字段值都写入 index。
    如果字段值是数字，转成字符串后也写入。
    如果字段值重复，保留第一条，并额外统计 duplicate_key_count。
    
    返回：(index, index_key_count, duplicate_key_count)
    """
    index = {}
    duplicate_key_count = 0
    
    for row in rows:
        for field in id_fields:
            value = row.get(field)
            if value is not None and value != "":
                # 数字转字符串
                key = str(value) if not isinstance(value, str) else value
                
                if key in index:
                    duplicate_key_count += 1
                else:
                    index[key] = row
    
    index_key_count = len(index)
    return index, index_key_count, duplicate_key_count


def first_matched_row(index: Dict[str, Dict[str, Any]], keys: List[Any]) -> tuple:
    """
    按 keys 顺序查找第一个匹配的行。
    跳过 None 和空字符串。
    数字转字符串。
    
    找到第一条就返回：(matched_row, matched_key, matched_key_index)
    找不到返回：(None, "", -1)
    """
    for idx, key in enumerate(keys):
        if key is None or key == "":
            continue
        
        # 数字转字符串
        str_key = str(key) if not isinstance(key, str) else key
        
        if str_key in index:
            return index[str_key], str_key, idx
    
    return None, "", -1


def first_matched_row(index: Dict[str, Dict[str, Any]], keys: List[str]) -> tuple:
    """
    按 keys 顺序查找第一个匹配的 row。
    跳过 None 和空字符串。
    数字转字符串。
    找到第一条就返回：(matched_row, matched_key, matched_key_index)
    找不到返回：(None, "", -1)
    """
    for i, key in enumerate(keys):
        if key is None or key == "":
            continue
        # 数字转字符串
        key_str = str(key) if not isinstance(key, str) else key
        if key_str in index:
            return index[key_str], key_str, i
    return None, "", -1


def build_feedback_trace_shadow(
    output_runtime_shadow: Dict[str, Any],
    bridge_candidate_index: Dict[str, Dict[str, Any]],
    gate_decision_index: Dict[str, Dict[str, Any]],
    feedback_observation_index: Dict[str, Dict[str, Any]],
    refined_observation_index: Dict[str, Dict[str, Any]],
    index: int
) -> Dict[str, Any]:
    """
    从 output_runtime_shadow 构建 feedback_trace_shadow。
    """
    output_runtime_shadow_id = output_runtime_shadow.get("output_runtime_shadow_id", "")
    source_expression_bridge_candidate_id = output_runtime_shadow.get("source_expression_bridge_candidate_id", "")
    source_gate_decision_id = output_runtime_shadow.get("source_gate_decision_id", "")
    recovered_domain = output_runtime_shadow.get("recovered_domain", "")
    bridge_weight = output_runtime_shadow.get("bridge_weight", 0)
    runtime_shadow_signal = output_runtime_shadow.get("runtime_shadow_signal", False)
    runtime_shadow_ready = output_runtime_shadow.get("runtime_shadow_ready", False)
    source_payload_ref = output_runtime_shadow.get("source_payload_ref", "")
    real_feedback_write_allowed = output_runtime_shadow.get("real_feedback_write_allowed", False)
    real_feedback_learning_allowed = output_runtime_shadow.get("real_feedback_learning_allowed", False)
    real_output_write_allowed = output_runtime_shadow.get("real_output_write_allowed", False)
    real_expression_write_allowed = output_runtime_shadow.get("real_expression_write_allowed", False)
    
    # 匹配 bridge candidate（多键匹配）
    bridge_keys = [
        source_expression_bridge_candidate_id,
        source_payload_ref,
        source_gate_decision_id,
        recovered_domain
    ]
    bridge_candidate, bridge_matched_key, bridge_matched_key_index = first_matched_row(
        bridge_candidate_index, bridge_keys
    )
    matched_bridge = bridge_candidate is not None
    
    # 匹配 gate decision（多键匹配）
    gate_keys = [
        source_gate_decision_id,
        bridge_candidate.get("source_gate_decision_id", "") if matched_bridge and bridge_candidate else "",
        bridge_candidate.get("gate_decision_id", "") if matched_bridge and bridge_candidate else "",
        source_expression_bridge_candidate_id,
        source_payload_ref,
        recovered_domain
    ]
    gate_decision, gate_matched_key, gate_matched_key_index = first_matched_row(
        gate_decision_index, gate_keys
    )
    matched_gate = gate_decision is not None
    # gate_passed 优先从 gate_decision 读取多个字段
    gate_passed = False
    if matched_gate and gate_decision:
        gate_passed = (
            gate_decision.get("gate_passed", False) or
            gate_decision.get("shadow_gate_passed", False) or
            gate_decision.get("gate_decision_passed", False) or
            gate_decision.get("decision_passed", False) or
            gate_decision.get("decision", "") in ["passed", "allow"]
        )
    
    # 匹配 refined observation（多键匹配）
    refined_keys = [
        gate_decision.get("source_refined_observation_id", "") if matched_gate and gate_decision else "",
        gate_decision.get("refined_observation_id", "") if matched_gate and gate_decision else "",
        gate_decision.get("source_feedback_shadow_observation_id", "") if matched_gate and gate_decision else "",
        gate_decision.get("feedback_shadow_observation_id", "") if matched_gate and gate_decision else "",
        source_gate_decision_id,
        bridge_candidate.get("source_gate_decision_id", "") if matched_bridge and bridge_candidate else "",
        recovered_domain
    ]
    refined_observation, refined_matched_key, refined_matched_key_index = first_matched_row(
        refined_observation_index, refined_keys
    )
    matched_refined = refined_observation is not None
    
    # 匹配 feedback observation（多键匹配）
    feedback_keys = [
        refined_observation.get("source_feedback_shadow_observation_id", "") if matched_refined and refined_observation else "",
        refined_observation.get("feedback_shadow_observation_id", "") if matched_refined and refined_observation else "",
        refined_observation.get("domain_feedback_shadow_observation_id", "") if matched_refined and refined_observation else "",
        gate_decision.get("source_feedback_shadow_observation_id", "") if matched_gate and gate_decision else "",
        gate_decision.get("feedback_shadow_observation_id", "") if matched_gate and gate_decision else "",
        gate_decision.get("source_observation_id", "") if matched_gate and gate_decision else "",
        source_gate_decision_id,
        bridge_candidate.get("source_gate_decision_id", "") if matched_bridge and bridge_candidate else "",
        recovered_domain
    ]
    feedback_observation, feedback_matched_key, feedback_matched_key_index = first_matched_row(
        feedback_observation_index, feedback_keys
    )
    matched_feedback = feedback_observation is not None
    
    # 提取 feedback_shadow_signal 和 feedback_shadow_allowed
    feedback_shadow_signal = False
    feedback_shadow_allowed = False
    feedback_shadow_signal_inferred_from_refined_observation_match = False
    feedback_shadow_signal_inferred_from_observation_match = False
    feedback_shadow_allowed_inferred_from_refined_observation_match = False
    feedback_shadow_allowed_inferred_from_observation_match = False
    
    # 优先从 refined observation 读取
    if matched_refined and refined_observation:
        # 尝试读取显式字段
        explicit_signal = (
            refined_observation.get("feedback_shadow_signal", None) or
            refined_observation.get("shadow_signal", None) or
            refined_observation.get("observation_signal", None) or
            refined_observation.get("feedback_signal", None)
        )
        if explicit_signal is not None:
            feedback_shadow_signal = bool(explicit_signal)
        else:
            # 如果没有显式字段，允许推断
            feedback_shadow_signal = True
            feedback_shadow_signal_inferred_from_refined_observation_match = True
        
        feedback_shadow_allowed = (
            refined_observation.get("feedback_shadow_allowed", False) or
            refined_observation.get("shadow_allowed", False) or
            refined_observation.get("observation_allowed", False) or
            refined_observation.get("feedback_allowed", False)
        )
    # 其次从 feedback observation 读取
    elif matched_feedback and feedback_observation:
        feedback_shadow_signal = (
            feedback_observation.get("feedback_shadow_signal", False) or
            feedback_observation.get("shadow_signal", False) or
            feedback_observation.get("observation_signal", False) or
            feedback_observation.get("feedback_signal", False)
        )
        feedback_shadow_allowed = (
            feedback_observation.get("feedback_shadow_allowed", False) or
            feedback_observation.get("shadow_allowed", False) or
            feedback_observation.get("observation_allowed", False) or
            feedback_observation.get("feedback_allowed", False)
        )
    
    # 如果没有上述字段，但 observation 匹配成功，并且 gate_passed 为 True，可推断
    if not (matched_refined or matched_feedback):
        if matched_gate and gate_passed:
            feedback_shadow_signal = True
            feedback_shadow_signal_inferred_from_observation_match = True
    
    # 如果没有上述字段，但 observation 匹配成功，并且真实写入 gate 全部关闭，可推断
    all_real_gates_closed_for_inference = (
        real_feedback_write_allowed == False and
        real_feedback_learning_allowed == False and
        real_output_write_allowed == False and
        real_expression_write_allowed == False
    )
    if matched_refined and not feedback_shadow_allowed:
        if all_real_gates_closed_for_inference:
            feedback_shadow_allowed = True
            feedback_shadow_allowed_inferred_from_refined_observation_match = True
    elif matched_feedback and not feedback_shadow_allowed:
        if all_real_gates_closed_for_inference:
            feedback_shadow_allowed = True
            feedback_shadow_allowed_inferred_from_observation_match = True
    
    risk_refined = matched_refined
    
    # feedback_trace_source_available 和 feedback_trace_source_type
    feedback_trace_source_available = matched_refined or matched_feedback
    if matched_refined:
        feedback_trace_source_type = "refined_feedback_shadow_observation"
    elif matched_feedback and not matched_refined:
        feedback_trace_source_type = "raw_feedback_shadow_observation"
    else:
        feedback_trace_source_type = ""
    
    # trace_signal
    trace_signal = runtime_shadow_signal and gate_passed and feedback_trace_source_available and feedback_shadow_signal
    
    # trace_ready
    all_real_gates_closed = (
        real_feedback_write_allowed == False and
        real_feedback_learning_allowed == False and
        real_output_write_allowed == False and
        real_expression_write_allowed == False
    )
    payload_ref_only_flag = output_runtime_shadow.get("payload_ref_only", True)
    trace_ready = (
        trace_signal and
        runtime_shadow_ready and
        payload_ref_only_flag and
        feedback_trace_source_available and
        all_real_gates_closed
    )
    
    # trace_source_completeness
    if matched_bridge and matched_gate and matched_refined:
        trace_source_completeness = "full"
    elif matched_bridge and matched_gate and matched_feedback and not matched_refined:
        trace_source_completeness = "partial_without_refined"
    elif matched_bridge and matched_gate and not matched_feedback and not matched_refined:
        trace_source_completeness = "blocked_without_feedback_observation"
    elif not matched_bridge:
        trace_source_completeness = "blocked_without_bridge_candidate"
    elif not matched_gate:
        trace_source_completeness = "blocked_without_gate_decision"
    elif not runtime_shadow_ready:
        trace_source_completeness = "blocked_runtime_shadow_not_ready"
    else:
        trace_source_completeness = "blocked_without_required_receipt"
    
    # trace_block_reason
    if trace_ready:
        trace_block_reason = ""
    elif not matched_bridge:
        trace_block_reason = "bridge_candidate_missing"
    elif not matched_gate:
        trace_block_reason = "gate_decision_missing"
    elif not matched_feedback and not matched_refined:
        trace_block_reason = "feedback_trace_source_missing"
    elif not runtime_shadow_ready:
        trace_block_reason = "runtime_shadow_not_ready"
    elif not all_real_gates_closed:
        trace_block_reason = "real_write_gate_not_closed"
    elif not trace_signal:
        trace_block_reason = "trace_signal_false"
    else:
        trace_block_reason = ""
    
    feedback_trace_shadow_id = f"feedback_trace_shadow_9_1_{index:04d}"
    
    return {
        "feedback_trace_shadow_id": feedback_trace_shadow_id,
        "source_output_runtime_shadow_id": output_runtime_shadow_id,
        "source_expression_bridge_candidate_id": source_expression_bridge_candidate_id,
        "source_gate_decision_id": source_gate_decision_id,
        "source_feedback_shadow_observation_id": feedback_observation.get("feedback_shadow_observation_id", "") if matched_feedback else "",
        "source_refined_observation_id": refined_observation.get("domain_feedback_shadow_observation_id", "") if matched_refined else "",
        "recovered_domain": recovered_domain,
        "bridge_weight": bridge_weight,
        "runtime_shadow_signal": runtime_shadow_signal,
        "runtime_shadow_ready": runtime_shadow_ready,
        "gate_decision": gate_decision.get("shadow_gate_decision", "") if matched_gate else "",
        "gate_passed": gate_passed,
        "feedback_shadow_signal": feedback_shadow_signal,
        "feedback_shadow_allowed": feedback_shadow_allowed,
        "risk_refined": risk_refined,
        "trace_signal": trace_signal,
        "trace_ready": trace_ready,
        "trace_observable": True,
        "trace_mode": "structural_feedback_trace_shadow",
        "trace_source_type": "shadow_observation_and_gate_receipt",
        "trace_source_completeness": trace_source_completeness,
        "trace_block_reason": trace_block_reason,
        "matched_bridge_candidate": matched_bridge,
        "bridge_candidate_matched_key": bridge_matched_key if matched_bridge else "",
        "matched_gate_decision": matched_gate,
        "gate_decision_matched_key": gate_matched_key if matched_gate else "",
        "matched_refined_observation": matched_refined,
        "refined_observation_matched_key": refined_matched_key if matched_refined else "",
        "matched_feedback_observation": matched_feedback,
        "feedback_observation_matched_key": feedback_matched_key if matched_feedback else "",
        "feedback_trace_source_available": feedback_trace_source_available,
        "feedback_trace_source_type": feedback_trace_source_type,
        "feedback_shadow_signal_inferred_from_refined_observation_match": feedback_shadow_signal_inferred_from_refined_observation_match,
        "feedback_shadow_signal_inferred_from_observation_match": feedback_shadow_signal_inferred_from_observation_match,
        "feedback_shadow_allowed_inferred_from_refined_observation_match": feedback_shadow_allowed_inferred_from_refined_observation_match,
        "feedback_shadow_allowed_inferred_from_observation_match": feedback_shadow_allowed_inferred_from_observation_match,
        "real_user_feedback_present": False,
        "real_feedback_received": False,
        "real_feedback_written": False,
        "real_feedback_learning_written": False,
        "payload_ref_only": True,
        "real_feedback_write_allowed": real_feedback_write_allowed,
        "real_feedback_learning_allowed": real_feedback_learning_allowed,
        "real_output_write_allowed": real_output_write_allowed,
        "real_expression_write_allowed": real_expression_write_allowed
    }


def build_feedback_trace_shadows(source_bundle: Dict[str, Any]) -> tuple:
    """
    批量构建 feedback_trace_shadows。
    返回 (trace_shadows, stats, index_diagnostics)
    """
    output_runtime_shadows = source_bundle.get("output_runtime_shadows", [])
    expression_bridge_candidates = source_bundle.get("expression_bridge_candidates", [])
    gate_decisions = source_bundle.get("gate_decisions", [])
    feedback_shadow_observations = source_bundle.get("feedback_shadow_observations", [])
    refined_feedback_observations = source_bundle.get("refined_feedback_observations", [])
    
    # 建立多键索引
    id_fields_bridge = [
        "expression_bridge_candidate_id",
        "source_expression_bridge_candidate_id",
        "source_output_runtime_shadow_id",
        "source_gate_decision_id",
        "gate_decision_id",
        "source_payload_ref",
        "recovered_domain",
        "bridge_domain",
        "domain"
    ]
    
    id_fields_gate = [
        "gate_decision_id",
        "output_feedback_shadow_gate_decision_id",
        "source_gate_decision_id",
        "source_expression_bridge_candidate_id",
        "expression_bridge_candidate_id",
        "source_feedback_shadow_observation_id",
        "feedback_shadow_observation_id",
        "source_refined_observation_id",
        "refined_observation_id",
        "recovered_domain",
        "domain"
    ]
    
    id_fields_feedback = [
        "feedback_shadow_observation_id",
        "source_feedback_shadow_observation_id",
        "observation_id",
        "source_observation_id",
        "domain_feedback_shadow_observation_id",
        "source_gate_decision_id",
        "gate_decision_id",
        "source_expression_bridge_candidate_id",
        "expression_bridge_candidate_id",
        "recovered_domain",
        "domain"
    ]
    
    id_fields_refined = [
        "refined_observation_id",
        "source_refined_observation_id",
        "feedback_shadow_observation_id",
        "source_feedback_shadow_observation_id",
        "observation_id",
        "source_observation_id",
        "source_gate_decision_id",
        "gate_decision_id",
        "source_expression_bridge_candidate_id",
        "expression_bridge_candidate_id",
        "recovered_domain",
        "domain"
    ]
    
    bridge_candidate_index, bridge_idx_count, bridge_dup_count = build_multi_key_index(expression_bridge_candidates, id_fields_bridge)
    gate_decision_index, gate_idx_count, gate_dup_count = build_multi_key_index(gate_decisions, id_fields_gate)
    feedback_observation_index, feedback_idx_count, feedback_dup_count = build_multi_key_index(feedback_shadow_observations, id_fields_feedback)
    refined_observation_index, refined_idx_count, refined_dup_count = build_multi_key_index(refined_feedback_observations, id_fields_refined)
    
    index_diagnostics = {
        "bridge_candidate_index_key_count": bridge_idx_count,
        "gate_decision_index_key_count": gate_idx_count,
        "feedback_observation_index_key_count": feedback_idx_count,
        "refined_observation_index_key_count": refined_idx_count,
        "bridge_candidate_duplicate_key_count": bridge_dup_count,
        "gate_decision_duplicate_key_count": gate_dup_count,
        "feedback_observation_duplicate_key_count": feedback_dup_count,
        "refined_observation_duplicate_key_count": refined_dup_count
    }
    
    trace_shadows = []
    stats = {
        "output_runtime_shadow_count": len(output_runtime_shadows),
        "feedback_trace_shadow_count": 0,
        "feedback_trace_shadow_ready_count": 0,
        "trace_signal_count": 0,
        "matched_bridge_candidate_count": 0,
        "matched_gate_decision_count": 0,
        "matched_feedback_observation_count": 0,
        "matched_refined_observation_count": 0,
        "feedback_trace_source_available_count": 0,
        "feedback_trace_source_refined_count": 0,
        "feedback_trace_source_raw_count": 0,
        "feedback_trace_source_missing_count": 0,
        "trace_source_full_count": 0,
        "trace_source_partial_count": 0,
        "trace_source_blocked_count": 0,
        "real_user_feedback_present_count": 0,
        "real_feedback_received_count": 0,
        "real_feedback_written_count": 0,
        "real_feedback_learning_written_count": 0,
        "payload_ref_only_count": 0
    }
    
    for idx, shadow in enumerate(output_runtime_shadows):
        trace_shadow = build_feedback_trace_shadow(
            shadow,
            bridge_candidate_index,
            gate_decision_index,
            feedback_observation_index,
            refined_observation_index,
            idx
        )
        trace_shadows.append(trace_shadow)
        
        # 统计
        stats["feedback_trace_shadow_count"] += 1
        if trace_shadow.get("trace_ready", False):
            stats["feedback_trace_shadow_ready_count"] += 1
        if trace_shadow.get("trace_signal", False):
            stats["trace_signal_count"] += 1
        
        # 直接按布尔字段统计 matched count
        if trace_shadow.get("matched_bridge_candidate", False):
            stats["matched_bridge_candidate_count"] += 1
        if trace_shadow.get("matched_gate_decision", False):
            stats["matched_gate_decision_count"] += 1
        if trace_shadow.get("matched_feedback_observation", False):
            stats["matched_feedback_observation_count"] += 1
        if trace_shadow.get("matched_refined_observation", False):
            stats["matched_refined_observation_count"] += 1
        
        # 统计 feedback_trace_source
        if trace_shadow.get("feedback_trace_source_available", False):
            stats["feedback_trace_source_available_count"] += 1
            source_type = trace_shadow.get("feedback_trace_source_type", "")
            if source_type == "refined_feedback_shadow_observation":
                stats["feedback_trace_source_refined_count"] += 1
            elif source_type == "raw_feedback_shadow_observation":
                stats["feedback_trace_source_raw_count"] += 1
        else:
            stats["feedback_trace_source_missing_count"] += 1
        
        # 统计 completeness
        completeness = trace_shadow.get("trace_source_completeness", "")
        if completeness == "full":
            stats["trace_source_full_count"] += 1
        elif completeness == "partial_without_refined":
            stats["trace_source_partial_count"] += 1
        elif completeness.startswith("blocked_"):
            stats["trace_source_blocked_count"] += 1
        
        if trace_shadow.get("real_user_feedback_present", False):
            stats["real_user_feedback_present_count"] += 1
        if trace_shadow.get("real_feedback_received", False):
            stats["real_feedback_received_count"] += 1
        if trace_shadow.get("real_feedback_written", False):
            stats["real_feedback_written_count"] += 1
        if trace_shadow.get("real_feedback_learning_written", False):
            stats["real_feedback_learning_written_count"] += 1
        if trace_shadow.get("payload_ref_only", False):
            stats["payload_ref_only_count"] += 1
    
    return trace_shadows, stats, index_diagnostics


def build_feedback_trace_shadow_manifest(trace_shadows: List[Dict[str, Any]], source_states: Dict[str, Any], stats: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建 feedback_trace_shadow_manifest。
    """
    manifest = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_output_feedback_shadow_version": SOURCE_OUTPUT_FEEDBACK_SHADOW_VERSION,
        "source_output_feedback_runtime_version": "OUTPUT-FEEDBACK-RUNTIME-9.0",
        "output_runtime_shadow_count": stats.get("output_runtime_shadow_count", 0),
        "feedback_trace_shadow_count": stats.get("feedback_trace_shadow_count", 0),
        "feedback_trace_shadow_ready_count": stats.get("feedback_trace_shadow_ready_count", 0),
        "trace_signal_count": stats.get("trace_signal_count", 0),
        "matched_bridge_candidate_count": stats.get("matched_bridge_candidate_count", 0),
        "matched_gate_decision_count": stats.get("matched_gate_decision_count", 0),
        "matched_feedback_observation_count": stats.get("matched_feedback_observation_count", 0),
        "matched_refined_observation_count": stats.get("matched_refined_observation_count", 0),
        "feedback_trace_source_available_count": stats.get("feedback_trace_source_available_count", 0),
        "feedback_trace_source_refined_count": stats.get("feedback_trace_source_refined_count", 0),
        "feedback_trace_source_raw_count": stats.get("feedback_trace_source_raw_count", 0),
        "feedback_trace_source_missing_count": stats.get("feedback_trace_source_missing_count", 0),
        "trace_source_full_count": stats.get("trace_source_full_count", 0),
        "trace_source_partial_count": stats.get("trace_source_partial_count", 0),
        "trace_source_blocked_count": stats.get("trace_source_blocked_count", 0),
        "payload_ref_only": True,
        "real_user_feedback_present": False,
        "real_feedback_received": False,
        "real_feedback_written": False,
        "real_feedback_learning_written": False,
        "real_feedback_write_allowed": False,
        "real_feedback_learning_allowed": False,
        "real_output_write_allowed": False,
        "real_expression_write_allowed": False
    }
    
    return manifest


def build_output_feedback_runtime_9_1_handoff(summary: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建 9.1 handoff。
    """
    output_feedback_runtime_9_1_ready = summary.get("output_feedback_runtime_9_1_ready", False)
    
    handoff = {
        "handoff_ready": output_feedback_runtime_9_1_ready,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "feedback_trace_shadow_count": summary.get("feedback_trace_shadow_count", 0),
        "feedback_trace_shadow_ready_count": summary.get("feedback_trace_shadow_ready_count", 0),
        "trace_signal_count": summary.get("trace_signal_count", 0),
        "trace_source_full_count": summary.get("trace_source_full_count", 0),
        "trace_source_partial_count": summary.get("trace_source_partial_count", 0),
        "trace_source_blocked_count": summary.get("trace_source_blocked_count", 0),
        "payload_ref_only": summary.get("payload_ref_only", True),
        "real_user_feedback_present": summary.get("real_user_feedback_present_count", 0) == 0,
        "real_feedback_received": summary.get("real_feedback_received_count", 0) == 0,
        "real_feedback_written": summary.get("real_feedback_written_count", 0) == 0,
        "real_feedback_learning_written": summary.get("real_feedback_learning_written_count", 0) == 0,
        "real_feedback_write_allowed": summary.get("real_feedback_write_allowed", False),
        "real_feedback_learning_allowed": summary.get("real_feedback_learning_allowed", False),
        "real_output_write_allowed": summary.get("real_output_write_allowed", False),
        "real_expression_write_allowed": summary.get("real_expression_write_allowed", False),
        "next_primary_route": "feedback_influence_candidate",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-RUNTIME-9.2.py",
        "recommended_next_task_cn": "从 feedback trace shadow 生成受控 light-bias influence candidate"
    }
    
    return handoff


def build_output_feedback_runtime_9_1_summary() -> Dict[str, Any]:
    """
    构建 9.1 summary。
    """
    # 加载来源
    source_states = load_output_feedback_runtime_9_1_sources()
    
    # 构建 feedback_trace_shadows
    trace_shadows, stats, index_diagnostics = build_feedback_trace_shadows(source_states)
    
    # 写入 feedback_trace_shadows.jsonl
    with open(get_feedback_trace_shadows_path(), 'w', encoding='utf-8') as f:
        for shadow in trace_shadows:
            f.write(json.dumps(shadow, ensure_ascii=False) + '\n')
    
    # 构建 manifest
    manifest = build_feedback_trace_shadow_manifest(trace_shadows, source_states, stats)
    
    # 写入 manifest
    with open(get_feedback_trace_shadow_manifest_path(), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    
    # 提取统计数据
    output_runtime_shadow_count = stats.get("output_runtime_shadow_count", 0)
    feedback_trace_shadow_count = stats.get("feedback_trace_shadow_count", 0)
    feedback_trace_shadow_ready_count = stats.get("feedback_trace_shadow_ready_count", 0)
    trace_signal_count = stats.get("trace_signal_count", 0)
    
    matched_bridge_candidate_count = stats.get("matched_bridge_candidate_count", 0)
    matched_gate_decision_count = stats.get("matched_gate_decision_count", 0)
    matched_feedback_observation_count = stats.get("matched_feedback_observation_count", 0)
    matched_refined_observation_count = stats.get("matched_refined_observation_count", 0)
    
    feedback_trace_source_available_count = stats.get("feedback_trace_source_available_count", 0)
    feedback_trace_source_refined_count = stats.get("feedback_trace_source_refined_count", 0)
    feedback_trace_source_raw_count = stats.get("feedback_trace_source_raw_count", 0)
    feedback_trace_source_missing_count = stats.get("feedback_trace_source_missing_count", 0)
    
    trace_source_full_count = stats.get("trace_source_full_count", 0)
    trace_source_partial_count = stats.get("trace_source_partial_count", 0)
    trace_source_blocked_count = stats.get("trace_source_blocked_count", 0)
    
    real_user_feedback_present_count = stats.get("real_user_feedback_present_count", 0)
    real_feedback_received_count = stats.get("real_feedback_received_count", 0)
    real_feedback_written_count = stats.get("real_feedback_written_count", 0)
    real_feedback_learning_written_count = stats.get("real_feedback_learning_written_count", 0)
    payload_ref_only_count = stats.get("payload_ref_only_count", 0)
    
    # 提取索引诊断信息
    bridge_candidate_index_key_count = index_diagnostics.get("bridge_candidate_index_key_count", 0)
    gate_decision_index_key_count = index_diagnostics.get("gate_decision_index_key_count", 0)
    feedback_observation_index_key_count = index_diagnostics.get("feedback_observation_index_key_count", 0)
    refined_observation_index_key_count = index_diagnostics.get("refined_observation_index_key_count", 0)
    
    bridge_candidate_duplicate_key_count = index_diagnostics.get("bridge_candidate_duplicate_key_count", 0)
    gate_decision_duplicate_key_count = index_diagnostics.get("gate_decision_duplicate_key_count", 0)
    feedback_observation_duplicate_key_count = index_diagnostics.get("feedback_observation_duplicate_key_count", 0)
    refined_observation_duplicate_key_count = index_diagnostics.get("refined_observation_duplicate_key_count", 0)
    
    payload_ref_only = manifest.get("payload_ref_only", True)
    real_feedback_write_allowed = manifest.get("real_feedback_write_allowed", False)
    real_feedback_learning_allowed = manifest.get("real_feedback_learning_allowed", False)
    real_output_write_allowed = manifest.get("real_output_write_allowed", False)
    real_expression_write_allowed = manifest.get("real_expression_write_allowed", False)
    
    # 判定 ready
    output_feedback_runtime_9_1_ready = (
        source_states.get("source_output_runtime_shadows_loaded", False) == True and
        source_states.get("source_output_runtime_shadow_manifest_loaded", False) == True and
        source_states.get("source_9_0_handoff_loaded", False) == True and
        source_states.get("source_9_0_summary_loaded", False) == True and
        source_states.get("source_expression_bridge_candidates_loaded", False) == True and
        source_states.get("source_gate_decisions_loaded", False) == True and
        (source_states.get("source_feedback_shadow_observations_loaded", False) == True or
         source_states.get("source_refined_feedback_observations_loaded", False) == True) and
        source_states.get("output_feedback_runtime_9_0_ready", False) == True and
        output_runtime_shadow_count > 0 and
        feedback_trace_shadow_count == output_runtime_shadow_count and
        matched_bridge_candidate_count == output_runtime_shadow_count and
        matched_gate_decision_count == output_runtime_shadow_count and
        feedback_trace_source_available_count > 0 and
        (matched_feedback_observation_count > 0 or matched_refined_observation_count > 0) and
        feedback_trace_shadow_ready_count > 0 and
        trace_signal_count > 0 and
        payload_ref_only == True and
        real_user_feedback_present_count == 0 and
        real_feedback_received_count == 0 and
        real_feedback_written_count == 0 and
        real_feedback_learning_written_count == 0 and
        real_feedback_write_allowed == False and
        real_feedback_learning_allowed == False and
        real_output_write_allowed == False and
        real_expression_write_allowed == False
    )
    
    # 生成 receipt
    if output_feedback_runtime_9_1_ready:
        receipt_text = "output_feedback_runtime_9_1_2_ready__feedback_trace_shadow_refined_observation_source_complete"
    else:
        receipt_text = "output_feedback_runtime_9_1_2_blocked__feedback_trace_shadow_refined_observation_source_incomplete"
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_output_feedback_shadow_version": SOURCE_OUTPUT_FEEDBACK_SHADOW_VERSION,
        "source_output_feedback_runtime_version": "OUTPUT-FEEDBACK-RUNTIME-9.0",
        "source_output_runtime_shadows_loaded": source_states.get("source_output_runtime_shadows_loaded", False),
        "source_output_runtime_shadow_manifest_loaded": source_states.get("source_output_runtime_shadow_manifest_loaded", False),
        "source_9_0_handoff_loaded": source_states.get("source_9_0_handoff_loaded", False),
        "source_9_0_summary_loaded": source_states.get("source_9_0_summary_loaded", False),
        "source_expression_bridge_candidates_loaded": source_states.get("source_expression_bridge_candidates_loaded", False),
        "source_expression_bridge_manifest_loaded": source_states.get("source_expression_bridge_manifest_loaded", False),
        "source_gate_decisions_loaded": source_states.get("source_gate_decisions_loaded", False),
        "source_gate_manifest_loaded": source_states.get("source_gate_manifest_loaded", False),
        "source_feedback_shadow_observations_loaded": source_states.get("source_feedback_shadow_observations_loaded", False),
        "source_refined_feedback_observations_loaded": source_states.get("source_refined_feedback_observations_loaded", False),
        "source_risk_refinement_manifest_loaded": source_states.get("source_risk_refinement_manifest_loaded", False),
        "source_8_close_summary_loaded": source_states.get("source_8_close_summary_loaded", False),
        "expression_bridge_candidate_source_count": source_states.get("expression_bridge_candidate_source_count", 0),
        "gate_decision_source_count": source_states.get("gate_decision_source_count", 0),
        "feedback_shadow_observation_source_count": source_states.get("feedback_shadow_observation_source_count", 0),
        "refined_feedback_observation_source_count": source_states.get("refined_feedback_observation_source_count", 0),
        "output_runtime_shadow_source_count": source_states.get("output_runtime_shadow_source_count", 0),
        "output_feedback_runtime_9_0_ready": source_states.get("output_feedback_runtime_9_0_ready", False),
        "bridge_candidate_index_key_count": bridge_candidate_index_key_count,
        "gate_decision_index_key_count": gate_decision_index_key_count,
        "feedback_observation_index_key_count": feedback_observation_index_key_count,
        "refined_observation_index_key_count": refined_observation_index_key_count,
        "bridge_candidate_duplicate_key_count": bridge_candidate_duplicate_key_count,
        "gate_decision_duplicate_key_count": gate_decision_duplicate_key_count,
        "feedback_observation_duplicate_key_count": feedback_observation_duplicate_key_count,
        "refined_observation_duplicate_key_count": refined_observation_duplicate_key_count,
        "output_runtime_shadow_count": output_runtime_shadow_count,
        "feedback_trace_shadow_count": feedback_trace_shadow_count,
        "feedback_trace_shadow_ready_count": feedback_trace_shadow_ready_count,
        "trace_signal_count": trace_signal_count,
        "matched_bridge_candidate_count": matched_bridge_candidate_count,
        "matched_gate_decision_count": matched_gate_decision_count,
        "matched_feedback_observation_count": matched_feedback_observation_count,
        "matched_refined_observation_count": matched_refined_observation_count,
        "feedback_trace_source_available_count": feedback_trace_source_available_count,
        "feedback_trace_source_refined_count": feedback_trace_source_refined_count,
        "feedback_trace_source_raw_count": feedback_trace_source_raw_count,
        "feedback_trace_source_missing_count": feedback_trace_source_missing_count,
        "trace_source_full_count": trace_source_full_count,
        "trace_source_partial_count": trace_source_partial_count,
        "trace_source_blocked_count": trace_source_blocked_count,
        "real_user_feedback_present_count": real_user_feedback_present_count,
        "real_feedback_received_count": real_feedback_received_count,
        "real_feedback_written_count": real_feedback_written_count,
        "real_feedback_learning_written_count": real_feedback_learning_written_count,
        "payload_ref_only": payload_ref_only,
        "payload_ref_only_count": payload_ref_only_count,
        "real_feedback_write_allowed": real_feedback_write_allowed,
        "real_feedback_learning_allowed": real_feedback_learning_allowed,
        "real_output_write_allowed": real_output_write_allowed,
        "real_expression_write_allowed": real_expression_write_allowed,
        "feedback_trace_shadows_written": True,
        "feedback_trace_shadow_manifest_written": True,
        "output_feedback_runtime_9_1_handoff_written": True,
        "output_feedback_runtime_9_1_summary_written": True,
        "output_feedback_runtime_9_1_ready": output_feedback_runtime_9_1_ready,
        "next_primary_route": "feedback_influence_candidate",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-RUNTIME-9.2.py",
        "output_feedback_runtime_9_1_receipt": receipt_text
    }
    
    # 构建 handoff
    handoff = build_output_feedback_runtime_9_1_handoff(summary)
    
    # 写入 handoff
    with open(get_output_feedback_runtime_9_1_handoff_path(), 'w', encoding='utf-8') as f:
        json.dump(handoff, f, ensure_ascii=False, indent=2)
    
    # 写入 summary
    with open(get_output_feedback_runtime_9_1_summary_path(), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    return summary


def print_output_feedback_runtime_9_1_summary(summary: Dict[str, Any]):
    """
    打印 9.1.2 summary。
    """
    print("\n" + "="*80)
    print("OUTPUT FEEDBACK RUNTIME 9.1.2 SUMMARY")
    print("="*80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_expression_bridge_candidates_loaded",
        "source_gate_decisions_loaded",
        "source_feedback_shadow_observations_loaded",
        "source_refined_feedback_observations_loaded",
        "expression_bridge_candidate_source_count",
        "gate_decision_source_count",
        "feedback_shadow_observation_source_count",
        "refined_feedback_observation_source_count",
        "output_runtime_shadow_source_count",
        "bridge_candidate_index_key_count",
        "gate_decision_index_key_count",
        "feedback_observation_index_key_count",
        "refined_observation_index_key_count",
        "bridge_candidate_duplicate_key_count",
        "gate_decision_duplicate_key_count",
        "feedback_observation_duplicate_key_count",
        "refined_observation_duplicate_key_count",
        "output_feedback_runtime_9_1_ready",
        "output_feedback_runtime_9_0_ready",
        "output_runtime_shadow_count",
        "feedback_trace_shadow_count",
        "feedback_trace_shadow_ready_count",
        "trace_signal_count",
        "matched_bridge_candidate_count",
        "matched_gate_decision_count",
        "matched_feedback_observation_count",
        "matched_refined_observation_count",
        "feedback_trace_source_available_count",
        "feedback_trace_source_refined_count",
        "feedback_trace_source_raw_count",
        "feedback_trace_source_missing_count",
        "trace_source_full_count",
        "trace_source_partial_count",
        "trace_source_blocked_count",
        "payload_ref_only",
        "real_user_feedback_present_count",
        "real_feedback_received_count",
        "real_feedback_written_count",
        "real_feedback_learning_written_count",
        "real_feedback_write_allowed",
        "real_feedback_learning_allowed",
        "real_output_write_allowed",
        "real_expression_write_allowed",
        "next_primary_route",
        "next_primary_file_expected",
        "output_feedback_runtime_9_1_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("="*80)
    print()


def main():
    """主函数"""
    summary = build_output_feedback_runtime_9_1_summary()
    print_output_feedback_runtime_9_1_summary(summary)


if __name__ == "__main__":
    main()
