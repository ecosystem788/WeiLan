# ============================================================================
# COMPACT-ARCHIVE-RECALL-close
# ============================================================================
#
# Compact Archive Recall Close Version。
#
# 本版定位：
# 汇总 COMPACT-ARCHIVE-RECALL-1、COMPACT-RUNTIME-SCHEDULE-1、COMPACT-RECALL-1 三段状态。
# 验证 compact schedule recall chain 完整闭合。
# 生成 runtime_main_entry 和 handoff 文件。
#
# 输出：
# - runtime_main_entry.json
# - compact_archive_recall_handoff.json
# - compact_archive_recall_close_summary.json
# ============================================================================

import json
from pathlib import Path
from typing import Dict, Any, List


CURRENT_VERSION = "DYNAMICS-SEMANTIC-CONSUMPTION-6.close"
CURRENT_STAGE = "dynamics_semantic_consumption_6_close"
CURRENT_STAGE_CN = "第六轮收口"
SOURCE_GATE_VERSION = "DYNAMICS-SEMANTIC-CONSUMPTION-6.5"
CLOSE_POLICY = "dynamics_semantic_consumption_6_close_v1"


# ============================================================================
# Path helpers
# ============================================================================

def get_artifact_root() -> Path:
    return Path("checkpoints") / "multi_shard_growth_1" / "multi_11026"


def get_runtime_direct_root() -> Path:
    return get_artifact_root() / "runtime_direct_deepening"


def get_dynamics_semantic_consumption_0_dir() -> Path:
    return get_runtime_direct_root() / "dynamics_semantic_consumption_0"


def get_consumption_input_envelope_path() -> Path:
    return get_dynamics_semantic_consumption_0_dir() / "consumption_input_envelope.json"


def get_dynamics_semantic_consumption_0_summary_path() -> Path:
    return get_dynamics_semantic_consumption_0_dir() / "dynamics_semantic_consumption_0_summary.json"


def get_dynamics_semantic_consumption_1_dir() -> Path:
    return get_runtime_direct_root() / "dynamics_semantic_consumption_1"


def get_dynamics_unit_bundle_path() -> Path:
    return get_dynamics_semantic_consumption_1_dir() / "dynamics_unit_bundle.json"


def get_dynamics_unit_index_path() -> Path:
    return get_dynamics_semantic_consumption_1_dir() / "dynamics_unit_index.json"


def get_dynamics_semantic_consumption_1_summary_path() -> Path:
    return get_dynamics_semantic_consumption_1_dir() / "dynamics_semantic_consumption_1_summary.json"


def get_dynamics_semantic_consumption_6_2_dir() -> Path:
    return get_runtime_direct_root() / "dynamics_semantic_consumption_6_2"


def get_competition_field_snapshot_path() -> Path:
    return get_dynamics_semantic_consumption_6_2_dir() / "competition_field_snapshot.json"


def get_competition_group_readout_path() -> Path:
    return get_dynamics_semantic_consumption_6_2_dir() / "competition_group_readout.json"


def get_dynamics_semantic_consumption_6_2_summary_path() -> Path:
    return get_dynamics_semantic_consumption_6_2_dir() / "dynamics_semantic_consumption_6_2_summary.json"


def get_dynamics_semantic_consumption_6_3_dir() -> Path:
    return get_runtime_direct_root() / "dynamics_semantic_consumption_6_3"


def get_semantic_consumption_candidate_bundle_path() -> Path:
    return get_dynamics_semantic_consumption_6_3_dir() / "semantic_consumption_candidate_bundle.json"


def get_semantic_binding_seed_bundle_path() -> Path:
    return get_dynamics_semantic_consumption_6_3_dir() / "semantic_binding_seed_bundle.json"


def get_semantic_attractor_input_shell_path() -> Path:
    return get_dynamics_semantic_consumption_6_3_dir() / "semantic_attractor_input_shell.json"


def get_dynamics_semantic_consumption_6_3_summary_path() -> Path:
    return get_dynamics_semantic_consumption_6_3_dir() / "dynamics_semantic_consumption_6_3_summary.json"


def get_dynamics_semantic_consumption_6_4_dir() -> Path:
    return get_runtime_direct_root() / "dynamics_semantic_consumption_6_4"


def get_semantic_attractor_shadow_items_path() -> Path:
    return get_dynamics_semantic_consumption_6_4_dir() / "semantic_attractor_shadow_items.json"


def get_semantic_attractor_shadow_readout_path() -> Path:
    return get_dynamics_semantic_consumption_6_4_dir() / "semantic_attractor_shadow_readout.json"


def get_semantic_attractor_shadow_group_readout_path() -> Path:
    return get_dynamics_semantic_consumption_6_4_dir() / "semantic_attractor_shadow_group_readout.json"


def get_dynamics_semantic_consumption_6_4_summary_path() -> Path:
    return get_dynamics_semantic_consumption_6_4_dir() / "dynamics_semantic_consumption_6_4_summary.json"


def get_dynamics_semantic_consumption_6_5_dir() -> Path:
    return get_runtime_direct_root() / "dynamics_semantic_consumption_6_5"


def get_semantic_attractor_shadow_gate_path() -> Path:
    return get_dynamics_semantic_consumption_6_5_dir() / "semantic_attractor_shadow_gate.json"


def get_semantic_attractor_gate_receipt_path() -> Path:
    return get_dynamics_semantic_consumption_6_5_dir() / "semantic_attractor_gate_receipt.json"


def get_dynamics_semantic_consumption_6_5_summary_path() -> Path:
    return get_dynamics_semantic_consumption_6_5_dir() / "dynamics_semantic_consumption_6_5_summary.json"


# ============================================================================
# JSON helpers
# ============================================================================

def load_json(path: Path) -> Dict[str, Any]:
    result = {
        "path": str(path),
        "exists": path.exists(),
        "loaded": False,
        "data": None,
        "error": ""
    }
    
    if not path.exists():
        result["error"] = "file_not_found"
        return result
    
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["loaded"] = True
        result["data"] = data
    except Exception as e:
        result["error"] = str(e)
    
    return result


def write_json(path: Path, data: Any) -> bool:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


# ============================================================================
# safe_entropy_normalized
# ============================================================================

def safe_entropy_normalized(values: List[float]) -> Dict[str, float]:
    """
    输入 support list。
    
    计算：
    total = sum(values)
    p_i = value / total
    support_entropy = -sum(p_i * log(p_i))
    support_entropy_normalized = support_entropy / log(n)
    
    规则：
    n <= 1 时 normalized = 0.0
    total <= 0 时 entropy 和 normalized 都为 0.0
    """
    import math
    
    n = len(values)
    total = sum(values)
    
    if n <= 1 or total <= 0:
        return {
            "support_entropy": 0.0,
            "support_entropy_normalized": 0.0
        }
    
    # 计算熵
    support_entropy = 0.0
    for value in values:
        if value > 0:
            p_i = value / total
            support_entropy -= p_i * math.log(p_i)
    
    # 归一化
    support_entropy_normalized = support_entropy / math.log(n)
    
    return {
        "support_entropy": support_entropy,
        "support_entropy_normalized": support_entropy_normalized
    }


# ============================================================================
# build_quantum_chain_map
# ============================================================================

def build_quantum_chain_map(summary_0: Dict[str, Any], summary_1: Dict[str, Any], summary_6_2: Dict[str, Any], summary_6_3: Dict[str, Any], summary_6_4: Dict[str, Any], gate_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建量子链路图。
    """
    chain_nodes = [
        {
            "node_order": 1,
            "node_name": "compact_item",
            "source_version": "COMPACT-ARCHIVE-RECALL-close",
            "ready_flag_name": "source_close_ready",
            "ready": summary_0.get("source_close_ready", False),
            "main_count_field": "compact_item_count",
            "main_count": summary_0.get("compact_item_count", 0),
            "state_field": "compact_state",
            "state_value": summary_0.get("compact_state", "")
        },
        {
            "node_order": 2,
            "node_name": "consumption_candidate",
            "source_version": "DYNAMICS-SEMANTIC-CONSUMPTION-0",
            "ready_flag_name": "dynamics_semantic_consumption_0_ready",
            "ready": summary_0.get("dynamics_semantic_consumption_0_ready", False),
            "main_count_field": "consumption_candidate_count",
            "main_count": summary_0.get("consumption_candidate_count", 0),
            "state_field": "consumption_input_state",
            "state_value": summary_0.get("consumption_input_state", "")
        },
        {
            "node_order": 3,
            "node_name": "dynamics_unit",
            "source_version": "DYNAMICS-SEMANTIC-CONSUMPTION-1",
            "ready_flag_name": "dynamics_semantic_consumption_1_ready",
            "ready": summary_1.get("dynamics_semantic_consumption_1_ready", False),
            "main_count_field": "dynamics_unit_count",
            "main_count": summary_1.get("dynamics_unit_count", 0),
            "state_field": "dynamics_unit_projection_state",
            "state_value": summary_1.get("dynamics_unit_projection_state", "")
        },
        {
            "node_order": 4,
            "node_name": "competition_unit",
            "source_version": "DYNAMICS-SEMANTIC-CONSUMPTION-6.2",
            "ready_flag_name": "dynamics_semantic_consumption_6_2_ready",
            "ready": summary_6_2.get("dynamics_semantic_consumption_6_2_ready", False),
            "main_count_field": "competition_unit_count",
            "main_count": summary_6_2.get("competition_unit_count", 0),
            "state_field": "competition_field_state",
            "state_value": summary_6_2.get("competition_field_state", "")
        },
        {
            "node_order": 5,
            "node_name": "semantic_consumption_candidate",
            "source_version": "DYNAMICS-SEMANTIC-CONSUMPTION-6.3",
            "ready_flag_name": "dynamics_semantic_consumption_6_3_ready",
            "ready": summary_6_3.get("dynamics_semantic_consumption_6_3_ready", False),
            "main_count_field": "semantic_consumption_candidate_count",
            "main_count": summary_6_3.get("semantic_consumption_candidate_count", 0),
            "state_field": "semantic_consumption_state",
            "state_value": summary_6_3.get("semantic_consumption_state", "")
        },
        {
            "node_order": 6,
            "node_name": "semantic_binding_seed",
            "source_version": "DYNAMICS-SEMANTIC-CONSUMPTION-6.3",
            "ready_flag_name": "dynamics_semantic_consumption_6_3_ready",
            "ready": summary_6_3.get("dynamics_semantic_consumption_6_3_ready", False),
            "main_count_field": "semantic_binding_seed_count",
            "main_count": summary_6_3.get("semantic_binding_seed_count", 0),
            "state_field": "semantic_input_state",
            "state_value": summary_6_3.get("semantic_input_state", "")
        },
        {
            "node_order": 7,
            "node_name": "semantic_attractor_input_shell",
            "source_version": "DYNAMICS-SEMANTIC-CONSUMPTION-6.3",
            "ready_flag_name": "dynamics_semantic_consumption_6_3_ready",
            "ready": summary_6_3.get("dynamics_semantic_consumption_6_3_ready", False),
            "main_count_field": "semantic_binding_seed_count",
            "main_count": summary_6_3.get("semantic_binding_seed_count", 0),
            "state_field": "semantic_input_state",
            "state_value": summary_6_3.get("semantic_input_state", "")
        },
        {
            "node_order": 8,
            "node_name": "semantic_attractor_shadow",
            "source_version": "DYNAMICS-SEMANTIC-CONSUMPTION-6.4",
            "ready_flag_name": "dynamics_semantic_consumption_6_4_ready",
            "ready": summary_6_4.get("dynamics_semantic_consumption_6_4_ready", False),
            "main_count_field": "semantic_attractor_shadow_item_count",
            "main_count": summary_6_4.get("semantic_attractor_shadow_item_count", 0),
            "state_field": "semantic_attractor_shadow_state",
            "state_value": summary_6_4.get("semantic_attractor_shadow_state", "")
        },
        {
            "node_order": 9,
            "node_name": "semantic_attractor_shadow_gate",
            "source_version": "DYNAMICS-SEMANTIC-CONSUMPTION-6.5",
            "ready_flag_name": "semantic_attractor_shadow_gate_ready",
            "ready": gate_data.get("semantic_attractor_shadow_gate_ready", False),
            "main_count_field": "shadow_item_count",
            "main_count": gate_data.get("shadow_item_count", 0),
            "state_field": "semantic_attractor_gate_decision",
            "state_value": gate_data.get("semantic_attractor_gate_decision", "")
        },
        {
            "node_order": 10,
            "node_name": "blocked_real_write",
            "source_version": "DYNAMICS-SEMANTIC-CONSUMPTION-6.5",
            "ready_flag_name": "semantic_attractor_real_write_allowed",
            "ready": not gate_data.get("semantic_attractor_real_write_allowed", True),
            "main_count_field": "shadow_item_count",
            "main_count": gate_data.get("shadow_item_count", 0),
            "state_field": "semantic_attractor_gate_block_reason",
            "state_value": gate_data.get("semantic_attractor_gate_block_reason", "")
        }
    ]
    
    chain_complete = all(node["ready"] for node in chain_nodes)
    chain_node_count = len(chain_nodes)
    
    return {
        "schema_version": CLOSE_POLICY,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "close_policy": CLOSE_POLICY,
        
        "chain_complete": chain_complete,
        "chain_node_count": chain_node_count,
        "chain_nodes": chain_nodes
    }


# ============================================================================
# build_dynamics_semantic_consumption_6_handoff
# ============================================================================

def build_dynamics_semantic_consumption_6_handoff(close_summary: Dict[str, Any], gate_receipt: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建动力学语义消费第六轮交接文件。
    """
    source_close_ready = close_summary.get("round_6_close_core_ready", False)
    final_gate_decision = gate_receipt.get("gate_decision", "")
    semantic_attractor_real_write_allowed = gate_receipt.get("semantic_attractor_real_write_allowed", False)
    semantic_attractor_gate_block_reason = gate_receipt.get("primary_block_reason", "")
    semantic_attractor_write_performed = gate_receipt.get("semantic_attractor_write_performed", False)
    next_primary_route = "large_corpus_generalization"
    
    handoff_ready = (
        source_close_ready == True and
        final_gate_decision == "blocked" and
        semantic_attractor_real_write_allowed == False and
        semantic_attractor_write_performed == False and
        next_primary_route == "large_corpus_generalization"
    )
    
    return {
        "schema_version": CLOSE_POLICY,
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        
        "handoff_ready": handoff_ready,
        "source_close_ready": source_close_ready,
        "completed_round": "DYNAMICS-SEMANTIC-CONSUMPTION-6",
        "completed_round_cn": "动力学语义消费第六轮",
        
        "final_gate_decision": final_gate_decision,
        "semantic_attractor_real_write_allowed": semantic_attractor_real_write_allowed,
        "semantic_attractor_gate_block_reason": semantic_attractor_gate_block_reason,
        "semantic_attractor_write_performed": semantic_attractor_write_performed,
        
        "round_6_final_conclusion": "runtime_direct_compact_items_reconnected_to_dynamics_and_semantic_consumption_shadow_gate",
        "round_6_blocked_reason_summary": "flat_structural_seed_shadow_blocked_real_semantic_attractor_write",
        
        "next_primary_route": "large_corpus_generalization",
        "next_primary_file_expected": "LARGE-CORPUS-GENERALIZATION-7.0.py",
        "next_round_name": "LARGE-CORPUS-GENERALIZATION",
        "next_round_name_cn": "大规模语料泛化轮",
        "next_round_primary_entry": "text_source_recovery_and_source_normalization",
        
        "recommended_first_task": "text_source_recovery_or_semantic_signal_injection",
        "recommended_first_task_cn": "正文源恢复 / 语义信号接入",
        
        "handoff_receipt": "dynamics_semantic_consumption_6_handoff_ready__to_large_corpus_generalization" if handoff_ready else "dynamics_semantic_consumption_6_handoff_not_ready"
    }


# ============================================================================
# Build dynamics_semantic_consumption_6_close_summary
# ============================================================================

def build_dynamics_semantic_consumption_6_close_summary() -> Dict[str, Any]:
    # 读取所有输入文件
    summary_0_result = load_json(Path("checkpoints/multi_shard_growth_1/multi_11026/runtime_direct_deepening/dynamics_semantic_consumption_0/dynamics_semantic_consumption_0_summary.json"))
    summary_1_result = load_json(Path("checkpoints/multi_shard_growth_1/multi_11026/runtime_direct_deepening/dynamics_semantic_consumption_1/dynamics_semantic_consumption_1_summary.json"))
    summary_6_2_result = load_json(Path("checkpoints/multi_shard_growth_1/multi_11026/runtime_direct_deepening/dynamics_semantic_consumption_6_2/dynamics_semantic_consumption_6_2_summary.json"))
    summary_6_3_result = load_json(Path("checkpoints/multi_shard_growth_1/multi_11026/runtime_direct_deepening/dynamics_semantic_consumption_6_3/dynamics_semantic_consumption_6_3_summary.json"))
    summary_6_4_result = load_json(Path("checkpoints/multi_shard_growth_1/multi_11026/runtime_direct_deepening/dynamics_semantic_consumption_6_4/dynamics_semantic_consumption_6_4_summary.json"))
    gate_result = load_json(Path("checkpoints/multi_shard_growth_1/multi_11026/runtime_direct_deepening/dynamics_semantic_consumption_6_5/semantic_attractor_shadow_gate.json"))
    gate_receipt_result = load_json(Path("checkpoints/multi_shard_growth_1/multi_11026/runtime_direct_deepening/dynamics_semantic_consumption_6_5/semantic_attractor_gate_receipt.json"))
    summary_6_5_result = load_json(Path("checkpoints/multi_shard_growth_1/multi_11026/runtime_direct_deepening/dynamics_semantic_consumption_6_5/dynamics_semantic_consumption_6_5_summary.json"))
    
    summary_0_data = summary_0_result.get("data", {})
    summary_1_data = summary_1_result.get("data", {})
    summary_6_2_data = summary_6_2_result.get("data", {})
    summary_6_3_data = summary_6_3_result.get("data", {})
    summary_6_4_data = summary_6_4_result.get("data", {})
    gate_data = gate_result.get("data", {})
    gate_receipt_data = gate_receipt_result.get("data", {})
    summary_6_5_data = summary_6_5_result.get("data", {})
    
    # 获取各阶段ready状态
    consumption_input_ready = summary_0_data.get("dynamics_semantic_consumption_0_ready", False)
    dynamics_unit_projection_ready = summary_1_data.get("dynamics_semantic_consumption_1_ready", False)
    competition_field_observation_ready = summary_6_2_data.get("dynamics_semantic_consumption_6_2_ready", False)
    semantic_consumption_adapter_ready = summary_6_3_data.get("dynamics_semantic_consumption_6_3_ready", False)
    semantic_attractor_shadow_readout_ready = summary_6_4_data.get("dynamics_semantic_consumption_6_4_ready", False)
    semantic_attractor_shadow_gate_ready = gate_data.get("semantic_attractor_shadow_gate_ready", False)
    
    # 获取计数
    compact_item_count = summary_0_data.get("compact_item_count", 0)
    consumption_candidate_count = summary_0_data.get("consumption_candidate_count", 0)
    dynamics_unit_count = summary_1_data.get("dynamics_unit_count", 0)
    competition_unit_count = summary_6_2_data.get("competition_unit_count", 0)
    semantic_consumption_candidate_count = summary_6_3_data.get("semantic_consumption_candidate_count", 0)
    semantic_binding_seed_count = summary_6_3_data.get("semantic_binding_seed_count", 0)
    semantic_attractor_shadow_item_count = summary_6_4_data.get("semantic_attractor_shadow_item_count", 0)
    
    # 获取总量
    existence_budget_total = summary_1_data.get("existence_budget_total", 0.0)
    initial_q_sum = summary_1_data.get("initial_q_sum", 0.0)
    total_support = summary_6_2_data.get("total_support", 0.0)
    total_binding_support = summary_6_3_data.get("total_binding_support", 0.0)
    total_shadow_support = summary_6_4_data.get("total_shadow_support", 0.0)
    
    # 获取状态
    competition_field_state = summary_6_2_data.get("competition_field_state", "")
    semantic_consumption_mode = summary_6_3_data.get("semantic_consumption_mode", "")
    semantic_input_state = summary_6_3_data.get("semantic_input_state", "")
    semantic_attractor_shadow_state = summary_6_4_data.get("semantic_attractor_shadow_state", "")
    
    text_semantic_signal_available = summary_6_2_data.get("text_semantic_signal_available", False)
    structural_seed_consumption_ready = summary_6_3_data.get("structural_seed_consumption_ready", False)
    semantic_competition_ready = summary_6_3_data.get("semantic_competition_ready", False)
    
    semantic_attractor_real_write_allowed = gate_data.get("semantic_attractor_real_write_allowed", False)
    semantic_attractor_gate_decision = gate_data.get("semantic_attractor_gate_decision", "")
    semantic_attractor_gate_block_reason = gate_data.get("semantic_attractor_gate_block_reason", "")
    secondary_block_reason_count = gate_data.get("secondary_block_reason_count", 0)
    semantic_attractor_write_performed = gate_data.get("semantic_attractor_write_performed", False)
    
    # 构建 quantum chain map
    quantum_chain_map = build_quantum_chain_map(summary_0_data, summary_1_data, summary_6_2_data, summary_6_3_data, summary_6_4_data, gate_data)
    round_6_chain_complete = quantum_chain_map.get("chain_complete", False)
    
    # 写入 quantum chain map
    quantum_chain_map_written = write_json(
        Path("checkpoints/multi_shard_growth_1/multi_11026/runtime_direct_deepening/dynamics_semantic_consumption_6_close/dynamics_semantic_consumption_6_quantum_chain_map.json"),
        quantum_chain_map
    )
    
    # 计算 round_6_real_write_blocked_correctly
    round_6_real_write_blocked_correctly = (
        semantic_attractor_gate_decision == "blocked" and
        semantic_attractor_real_write_allowed == False and
        semantic_attractor_write_performed == False and
        semantic_attractor_gate_block_reason == "flat_structural_seed_shadow"
    )
    
    round_6_close_conclusion = "compact_recall_runtime_direct_chain_reconnected_to_dynamics_semantic_consumption_and_shadow_gate_real_write_blocked_correctly"
    
    # 计算 round_6_close_core_ready
    round_6_close_core_ready = (
        consumption_input_ready == True and
        dynamics_unit_projection_ready == True and
        competition_field_observation_ready == True and
        semantic_consumption_adapter_ready == True and
        semantic_attractor_shadow_readout_ready == True and
        semantic_attractor_shadow_gate_ready == True and
        semantic_attractor_gate_decision == "blocked" and
        semantic_attractor_real_write_allowed == False and
        semantic_attractor_write_performed == False and
        semantic_attractor_gate_block_reason == "flat_structural_seed_shadow" and
        round_6_chain_complete == True and
        round_6_real_write_blocked_correctly == True and
        quantum_chain_map_written == True and
        summary_0_data.get("input_records_loaded", False) == False and
        summary_0_data.get("record_reprocessed", False) == False and
        summary_0_data.get("memory_shell_rewrite", False) == False and
        summary_0_data.get("semantic_model_used", False) == False and
        summary_0_data.get("embedding_used", False) == False
    )
    
    # 构建 close summary 初稿
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "source_gate_version": SOURCE_GATE_VERSION,
        
        "dynamics_semantic_consumption_6_close_ready": False,
        "round_6_close_core_ready": round_6_close_core_ready,
        
        "consumption_input_ready": consumption_input_ready,
        "dynamics_unit_projection_ready": dynamics_unit_projection_ready,
        "competition_field_observation_ready": competition_field_observation_ready,
        "semantic_consumption_adapter_ready": semantic_consumption_adapter_ready,
        "semantic_attractor_shadow_readout_ready": semantic_attractor_shadow_readout_ready,
        "semantic_attractor_shadow_gate_ready": semantic_attractor_shadow_gate_ready,
        
        "compact_item_count": compact_item_count,
        "consumption_candidate_count": consumption_candidate_count,
        "dynamics_unit_count": dynamics_unit_count,
        "competition_unit_count": competition_unit_count,
        "semantic_consumption_candidate_count": semantic_consumption_candidate_count,
        "semantic_binding_seed_count": semantic_binding_seed_count,
        "semantic_attractor_shadow_item_count": semantic_attractor_shadow_item_count,
        
        "existence_budget_total": existence_budget_total,
        "initial_q_sum": initial_q_sum,
        "total_support": total_support,
        "total_binding_support": total_binding_support,
        "total_shadow_support": total_shadow_support,
        
        "competition_field_state": competition_field_state,
        "semantic_consumption_mode": semantic_consumption_mode,
        "semantic_input_state": semantic_input_state,
        "semantic_attractor_shadow_state": semantic_attractor_shadow_state,
        
        "text_semantic_signal_available": text_semantic_signal_available,
        "structural_seed_consumption_ready": structural_seed_consumption_ready,
        "semantic_competition_ready": semantic_competition_ready,
        
        "semantic_attractor_real_write_allowed": semantic_attractor_real_write_allowed,
        "semantic_attractor_gate_decision": semantic_attractor_gate_decision,
        "semantic_attractor_gate_block_reason": semantic_attractor_gate_block_reason,
        "secondary_block_reason_count": secondary_block_reason_count,
        "semantic_attractor_write_performed": semantic_attractor_write_performed,
        
        "round_6_chain_complete": round_6_chain_complete,
        "round_6_real_write_blocked_correctly": round_6_real_write_blocked_correctly,
        "round_6_close_conclusion": round_6_close_conclusion,
        
        "quantum_chain_map_written": quantum_chain_map_written,
        "dynamics_semantic_consumption_6_handoff_written": False,
        "dynamics_semantic_consumption_6_handoff_ready": False,
        "dynamics_semantic_consumption_6_close_summary_written": False,
        
        "input_records_loaded": False,
        "record_reprocessed": False,
        "memory_shell_rewrite": False,
        "semantic_model_used": False,
        "embedding_used": False,
        
        "next_primary_route": "large_corpus_generalization",
        "next_primary_file_expected": "LARGE-CORPUS-GENERALIZATION-7.0.py",
        
        "dynamics_semantic_consumption_6_close_receipt": "dynamics_semantic_consumption_6_close_not_ready"
    }
    
    # 构建 handoff
    handoff = build_dynamics_semantic_consumption_6_handoff(summary, gate_receipt_data)
    
    # 读取 handoff_ready
    dynamics_semantic_consumption_6_handoff_ready = handoff.get("handoff_ready", False)
    
    # 写入 handoff
    dynamics_semantic_consumption_6_handoff_written = write_json(
        Path("checkpoints/multi_shard_growth_1/multi_11026/runtime_direct_deepening/dynamics_semantic_consumption_6_close/dynamics_semantic_consumption_6_handoff.json"),
        handoff
    )
    
    summary["dynamics_semantic_consumption_6_handoff_written"] = dynamics_semantic_consumption_6_handoff_written
    summary["dynamics_semantic_consumption_6_handoff_ready"] = dynamics_semantic_consumption_6_handoff_ready
    
    # 计算最终 close ready
    dynamics_semantic_consumption_6_close_ready = (
        round_6_close_core_ready == True and
        dynamics_semantic_consumption_6_handoff_written == True and
        dynamics_semantic_consumption_6_handoff_ready == True
    )
    
    summary["dynamics_semantic_consumption_6_close_ready"] = dynamics_semantic_consumption_6_close_ready
    if dynamics_semantic_consumption_6_close_ready:
        summary["dynamics_semantic_consumption_6_close_receipt"] = "dynamics_semantic_consumption_6_close_ready__round_6_closed_and_handoff_to_large_corpus_generalization"
    
    # 设置 summary_written = True（最后写出 summary）
    summary["dynamics_semantic_consumption_6_close_summary_written"] = True
    
    # 写入 summary 文件
    close_dir = Path("checkpoints/multi_shard_growth_1/multi_11026/runtime_direct_deepening/dynamics_semantic_consumption_6_close")
    close_dir.mkdir(parents=True, exist_ok=True)
    
    write_json(
        close_dir / "dynamics_semantic_consumption_6_close_summary.json",
        summary
    )
    
    return summary


# ============================================================================
# Print summary
# ============================================================================

def print_dynamics_semantic_consumption_6_close_summary(summary: Dict[str, Any]) -> None:
    print("=" * 80)
    print("DYNAMICS SEMANTIC CONSUMPTION 6 CLOSE SUMMARY")
    print("=" * 80)
    
    fields = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "source_gate_version",
        
        "dynamics_semantic_consumption_6_close_ready",
        
        "consumption_input_ready",
        "dynamics_unit_projection_ready",
        "competition_field_observation_ready",
        "semantic_consumption_adapter_ready",
        "semantic_attractor_shadow_readout_ready",
        "semantic_attractor_shadow_gate_ready",
        
        "compact_item_count",
        "consumption_candidate_count",
        "dynamics_unit_count",
        "competition_unit_count",
        "semantic_consumption_candidate_count",
        "semantic_binding_seed_count",
        "semantic_attractor_shadow_item_count",
        
        "existence_budget_total",
        "initial_q_sum",
        "total_support",
        "total_binding_support",
        "total_shadow_support",
        
        "competition_field_state",
        "semantic_consumption_mode",
        "semantic_input_state",
        "semantic_attractor_shadow_state",
        
        "text_semantic_signal_available",
        "structural_seed_consumption_ready",
        "semantic_competition_ready",
        
        "semantic_attractor_real_write_allowed",
        "semantic_attractor_gate_decision",
        "semantic_attractor_gate_block_reason",
        "secondary_block_reason_count",
        "semantic_attractor_write_performed",
        
        "round_6_chain_complete",
        "round_6_close_core_ready",
        "round_6_real_write_blocked_correctly",
        "round_6_close_conclusion",
        
        "quantum_chain_map_written",
        "dynamics_semantic_consumption_6_handoff_written",
        "dynamics_semantic_consumption_6_handoff_ready",
        "dynamics_semantic_consumption_6_close_summary_written",
        
        "input_records_loaded",
        "record_reprocessed",
        "memory_shell_rewrite",
        "semantic_model_used",
        "embedding_used",
        
        "next_primary_route",
        "next_primary_file_expected",
        "dynamics_semantic_consumption_6_close_receipt"
    ]
    
    for field in fields:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("=" * 80)


# ============================================================================
# Main entry
# ============================================================================

if __name__ == "__main__":
    summary = build_dynamics_semantic_consumption_6_close_summary()
    print_dynamics_semantic_consumption_6_close_summary(summary)


