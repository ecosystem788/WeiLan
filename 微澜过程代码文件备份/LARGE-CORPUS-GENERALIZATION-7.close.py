"""
LARGE-CORPUS-GENERALIZATION-7.close
来源支撑的大语料协议收口阶段
"""

import json
import os
from typing import Any, Dict, List, Optional


# ==================== 1. 版本与阶段 ====================

CURRENT_VERSION = "LARGE-CORPUS-GENERALIZATION-7.close"
CURRENT_STAGE = "source_backed_large_corpus_protocol_close"
CURRENT_STAGE_CN = "来源支撑的大语料协议收口"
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
    return os.path.join(get_large_corpus_generalization_7_close_dir(), "large_corpus_round_7_chain_manifest.json")


def get_large_corpus_round_7_runtime_object_map_path() -> str:
    """获取第七轮运行时对象映射路径"""
    return os.path.join(get_large_corpus_generalization_7_close_dir(), "large_corpus_round_7_runtime_object_map.json")


def get_large_corpus_generalization_7_close_handoff_path() -> str:
    """获取第七轮交接路径"""
    return os.path.join(get_large_corpus_generalization_7_close_dir(), "large_corpus_generalization_7_close_handoff.json")


def get_large_corpus_round_7_protocol_receipt_path() -> str:
    """获取第七轮协议收据路径"""
    return os.path.join(get_large_corpus_generalization_7_close_dir(), "large_corpus_round_7_protocol_receipt.json")


def get_large_corpus_generalization_7_close_summary_path() -> str:
    """获取第七轮 (7.close) 摘要路径"""
    return os.path.join(get_large_corpus_generalization_7_close_dir(), "large_corpus_generalization_7_close_summary.json")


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

def load_all_stage_summaries() -> Dict[str, Any]:
    """
    读取 7.0 到 7.7 summary
    """
    summaries = {}
    paths = {
        "7_0": get_large_corpus_generalization_7_0_summary_path(),
        "7_1": get_large_corpus_generalization_7_1_summary_path(),
        "7_2": get_large_corpus_generalization_7_2_summary_path(),
        "7_3": get_large_corpus_generalization_7_3_summary_path(),
        "7_4": get_large_corpus_generalization_7_4_summary_path(),
        "7_5": get_large_corpus_generalization_7_5_summary_path(),
        "7_6": get_large_corpus_generalization_7_6_summary_path(),
        "7_7": get_large_corpus_generalization_7_7_summary_path(),
    }
    
    for key, path in paths.items():
        try:
            with open(path, "r", encoding="utf-8") as f:
                summaries[key] = json.load(f)
        except Exception:
            summaries[key] = None
            
    return summaries


# ==================== 4. 汇总第七轮链条状态 ====================

def build_round_7_chain_manifest(stage_summaries: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建第七轮链条清单
    """
    loaded_count = sum(1 for s in stage_summaries.values() if s is not None)
    expected_count = len(stage_summaries)
    
    # 判定各阶段就绪情况
    ready_map = {
        "7_0_source_normalization_ready": bool(
            stage_summaries.get("7_0", {}).get("large_corpus_generalization_7_0_ready", False)
            or stage_summaries.get("7_0", {}).get("source_normalization_ready", False)
        ),
        "7_1_ingestion_ready": stage_summaries.get("7_1", {}).get("large_corpus_ingestion_ready", False),
        "7_2_compact_generation_ready": stage_summaries.get("7_2", {}).get("compact_generation_ready", False),
        "7_3_recall_generalization_ready": stage_summaries.get("7_3", {}).get("recall_generalization_ready", False),
        "7_4_dynamics_consumption_ready": stage_summaries.get("7_4", {}).get("dynamics_consumption_generalization_ready", False),
        "7_5_semantic_consumption_ready": stage_summaries.get("7_5", {}).get("semantic_consumption_generalization_ready", False),
        "7_6_shadow_gate_ready": stage_summaries.get("7_6", {}).get("semantic_shadow_gate_generalization_ready", False),
        "7_7_export_readiness_ready": stage_summaries.get("7_7", {}).get("semantic_export_readiness_bridge_ready", False),
    }
    
    stage_ready_count = sum(1 for v in ready_map.values() if v)
    round_7_chain_complete = (
        loaded_count == expected_count
        and stage_ready_count == expected_count
    )
    
    # 统计关键指标
    s7 = stage_summaries.get("7_7") or {}
    s2 = stage_summaries.get("7_2") or {}
    s1 = stage_summaries.get("7_1") or {}
    
    source_text_traceable = s7.get("source_text_ref_traceable_count", 0)
    
    lineage_preserved = s2.get("compact_lineage_preserved_count", 0)
    if lineage_preserved == 0:
        lineage_preserved = s1.get("lineage_preserved_count", 0)
        
    signature_traceable = s7.get("signature_traceable_count", 0)
    if signature_traceable == 0:
        signature_traceable = s2.get("compact_signature_preserved_count", 0)
        
    structural_fallback_values = [
        s7.get("structural_fallback_dependency_count", 0),
        stage_summaries.get("7_6", {}).get("structural_fallback_shadow_count", 0),
        stage_summaries.get("7_5", {}).get("structural_fallback_seed_count", 0),
        stage_summaries.get("7_4", {}).get("structural_fallback_dynamics_unit_count", 0),
        stage_summaries.get("7_3", {}).get("structural_fallback_dependency_count", 0),
        s2.get("structural_fallback_dependency_count", 0),
        s1.get("structural_fallback_dependency_count", 0),
    ]
    structural_fallback = max(v for v in structural_fallback_values if v is not None)
    
    payload_ref_only = s7.get("payload_ref_only", True)
    real_semantic_write = s7.get("real_semantic_write_allowed", False)
    export_bridge_ready = s7.get("semantic_export_readiness_bridge_ready", False)

    source_backed_large_corpus_protocol_closed = (
        round_7_chain_complete
        and source_text_traceable > 0
        and lineage_preserved > 0
        and signature_traceable > 0
        and structural_fallback == 0
        and payload_ref_only == True
        and real_semantic_write == False
    )
    
    runtime_direct_consumption_chain_ready = source_backed_large_corpus_protocol_closed

    manifest = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "stage_summary_loaded_count": loaded_count,
        "stage_summary_expected_count": expected_count,
        "stage_ready_count": stage_ready_count,
        "stage_ready_expected_count": expected_count,
        "stage_ready_map": ready_map,
        "round_7_chain_complete": round_7_chain_complete,
        "source_text_ref_traceable_count": source_text_traceable,
        "lineage_preserved_count": lineage_preserved,
        "signature_traceable_count": signature_traceable,
        "structural_fallback_dependency_count": structural_fallback,
        "payload_ref_only": payload_ref_only,
        "real_semantic_write_allowed": real_semantic_write,
        "semantic_export_readiness_bridge_ready": export_bridge_ready,
        "source_backed_large_corpus_protocol_closed": source_backed_large_corpus_protocol_closed,
        "runtime_direct_consumption_chain_ready": runtime_direct_consumption_chain_ready
    }
    
    write_json(get_large_corpus_round_7_chain_manifest_path(), manifest)
    return manifest


# ==================== 5. 构建 runtime object map ====================

def build_round_7_runtime_object_map(stage_summaries: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建第七轮运行时对象映射
    """
    objects = [
        {"object_name": "text_source_resolution_candidate", "source_stage": "7.0", "source_artifact": "text_source_resolution_candidates.json", "primary_ref_field": "candidate_id", "downstream_ref_field": "record_ref", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "large_corpus_record", "source_stage": "7.1", "source_artifact": "large_corpus_records.jsonl", "primary_ref_field": "record_id", "downstream_ref_field": "compact_item_id", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "delta_shard", "source_stage": "7.1", "source_artifact": "large_corpus_delta_shards.jsonl", "primary_ref_field": "shard_id", "downstream_ref_field": "recovered_from", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "recovered_record", "source_stage": "7.2", "source_artifact": "recovered_records.jsonl", "primary_ref_field": "record_id", "downstream_ref_field": "compact_item_id", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "compact_item", "source_stage": "7.2", "source_artifact": "large_corpus_compact_items.jsonl", "primary_ref_field": "compact_item_id", "downstream_ref_field": "dynamics_unit_id", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "runtime_schedule", "source_stage": "7.3", "source_artifact": "large_corpus_runtime_schedule.json", "primary_ref_field": "schedule_id", "downstream_ref_field": "runtime_tier", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "tier_index", "source_stage": "7.3", "source_artifact": "large_corpus_tier_index.json", "primary_ref_field": "tier_name", "downstream_ref_field": "tier_list", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "recall_index", "source_stage": "7.3", "source_artifact": "large_corpus_recall_index.json", "primary_ref_field": "index_key", "downstream_ref_field": "item_refs", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "recall_probe", "source_stage": "7.3", "source_artifact": "large_corpus_recall_probe.json", "primary_ref_field": "probe_id", "downstream_ref_field": "hit_ratio", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "dynamics_unit", "source_stage": "7.4", "source_artifact": "large_corpus_dynamics_units.jsonl", "primary_ref_field": "dynamics_unit_id", "downstream_ref_field": "semantic_candidate_id", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "competition_field", "source_stage": "7.4", "source_artifact": "large_corpus_competition_field.json", "primary_ref_field": "field_id", "downstream_ref_field": "dominant_unit_id", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "semantic_consumption_candidate", "source_stage": "7.5", "source_artifact": "large_corpus_semantic_consumption_candidates.jsonl", "primary_ref_field": "semantic_candidate_id", "downstream_ref_field": "semantic_binding_seed_id", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "semantic_binding_seed", "source_stage": "7.5", "source_artifact": "large_corpus_semantic_binding_seeds.jsonl", "primary_ref_field": "semantic_binding_seed_id", "downstream_ref_field": "binding_key", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "semantic_attractor_shadow", "source_stage": "7.6", "source_artifact": "large_corpus_semantic_attractor_shadow.json", "primary_ref_field": "semantic_attractor_shadow_id", "downstream_ref_field": "semantic_export_candidate_id", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "semantic_shadow_gate_decision", "source_stage": "7.6", "source_artifact": "large_corpus_semantic_shadow_gate_decision.json", "primary_ref_field": "gate_decision", "downstream_ref_field": "export_readiness_allowed", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "semantic_export_candidate", "source_stage": "7.7", "source_artifact": "large_corpus_semantic_export_candidates.jsonl", "primary_ref_field": "semantic_export_candidate_id", "downstream_ref_field": "export_ready", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
        {"object_name": "semantic_export_readiness_bridge", "source_stage": "7.7", "source_artifact": "large_corpus_semantic_export_readiness_bridge.json", "primary_ref_field": "bridge_id", "downstream_ref_field": "handoff_ready", "payload_ref_only": False, "source_backed": True, "structural_fallback_free": True},
    ]
    
    obj_map = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "runtime_objects": objects
    }
    
    write_json(get_large_corpus_round_7_runtime_object_map_path(), obj_map)
    return obj_map


# ==================== 6. 构建 close handoff ====================

def build_large_corpus_generalization_7_close_handoff(chain_manifest: Dict[str, Any], runtime_object_map: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建第七轮交接
    """
    round_7_complete = chain_manifest.get("round_7_chain_complete", False)
    export_bridge_ready = chain_manifest.get("semantic_export_readiness_bridge_ready", False)
    real_write = chain_manifest.get("real_semantic_write_allowed", False)
    
    protocol_closed = round_7_complete and not real_write
    runtime_chain_ready = round_7_complete
    
    handoff_ready = (
        round_7_complete
        and protocol_closed
        and export_bridge_ready
        and not real_write
    )
    
    handoff = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "round_7_chain_complete": round_7_complete,
        "source_backed_large_corpus_protocol_closed": protocol_closed,
        "runtime_direct_consumption_chain_ready": runtime_chain_ready,
        "semantic_export_readiness_bridge_ready": export_bridge_ready,
        "real_semantic_write_allowed": real_write,
        "next_primary_route": "output_feedback_shadow_entry",
        "next_primary_file_expected": "OUTPUT-FEEDBACK-SHADOW-8.0.py",
        "handoff_ready": handoff_ready
    }
    
    write_json(get_large_corpus_generalization_7_close_handoff_path(), handoff)
    return handoff


# ==================== 7. 构建 protocol receipt ====================

def build_large_corpus_round_7_protocol_receipt(chain_manifest: Dict[str, Any], handoff: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建第七轮协议收据
    """
    closed = handoff.get("source_backed_large_corpus_protocol_closed", False)
    
    receipt_msg = (
        "large_corpus_generalization_7_close_ready__source_backed_protocol_closed_and_handoff_to_output_feedback_shadow"
        if closed
        else "large_corpus_generalization_7_close_blocked__round_7_chain_or_source_trace_incomplete"
    )
    
    receipt = {
        "current_version": CURRENT_VERSION,
        "round_7_protocol_receipt": receipt_msg,
        "source_backed_large_corpus_protocol_closed": closed,
        "record_to_compact_closed": closed,
        "compact_to_runtime_schedule_closed": closed,
        "runtime_schedule_to_recall_closed": closed,
        "recall_to_dynamics_closed": closed,
        "dynamics_to_semantic_closed": closed,
        "semantic_to_shadow_gate_closed": closed,
        "shadow_gate_to_export_readiness_closed": closed,
        "output_feedback_shadow_entry_ready": handoff.get("handoff_ready", False)
    }
    
    write_json(get_large_corpus_round_7_protocol_receipt_path(), receipt)
    return receipt


# ==================== 8. 构建 7.close summary ====================

def build_large_corpus_generalization_7_close_summary() -> Dict[str, Any]:
    """
    构建第七轮 (7.close) 摘要
    """
    # 1. 加载所有阶段 summary
    stage_summaries = load_all_stage_summaries()
    
    # 2. 构建链条清单
    chain_manifest = build_round_7_chain_manifest(stage_summaries)
    
    # 3. 构建对象映射
    runtime_object_map = build_round_7_runtime_object_map(stage_summaries)
    
    # 4. 构建交接
    handoff = build_large_corpus_generalization_7_close_handoff(chain_manifest, runtime_object_map)
    
    # 5. 构建收据
    receipt = build_large_corpus_round_7_protocol_receipt(chain_manifest, handoff)
    
    # 6. 汇总状态
    loaded_count = chain_manifest.get("stage_summary_loaded_count", 0)
    expected_count = chain_manifest.get("stage_summary_expected_count", 0)
    ready_count = chain_manifest.get("stage_ready_count", 0)
    chain_complete = chain_manifest.get("round_7_chain_complete", False)
    protocol_closed = handoff.get("source_backed_large_corpus_protocol_closed", False)
    runtime_chain_ready = handoff.get("runtime_direct_consumption_chain_ready", False)
    export_bridge_ready = handoff.get("semantic_export_readiness_bridge_ready", False)
    real_write = handoff.get("real_semantic_write_allowed", False)
    
    summary = {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "stage_summary_loaded_count": loaded_count,
        "stage_summary_expected_count": expected_count,
        "stage_ready_count": ready_count,
        "stage_ready_expected_count": expected_count,
        "round_7_chain_complete": chain_complete,
        "source_backed_large_corpus_protocol_closed": protocol_closed,
        "runtime_direct_consumption_chain_ready": runtime_chain_ready,
        "semantic_export_readiness_bridge_ready": export_bridge_ready,
        "source_text_ref_traceable_count": chain_manifest.get("source_text_ref_traceable_count", 0),
        "lineage_preserved_count": chain_manifest.get("lineage_preserved_count", 0),
        "signature_traceable_count": chain_manifest.get("signature_traceable_count", 0),
        "structural_fallback_dependency_count": chain_manifest.get("structural_fallback_dependency_count", 0),
        "payload_ref_only": chain_manifest.get("payload_ref_only", True),
        "real_semantic_write_allowed": real_write,
        "large_corpus_round_7_chain_manifest_written": bool(chain_manifest),
        "large_corpus_round_7_runtime_object_map_written": bool(runtime_object_map),
        "large_corpus_generalization_7_close_handoff_written": bool(handoff),
        "large_corpus_round_7_protocol_receipt_written": bool(receipt),
        "large_corpus_generalization_7_close_summary_written": False,
        "output_feedback_shadow_entry_ready": handoff.get("handoff_ready", False),
        "next_primary_route": handoff.get("next_primary_route", ""),
        "next_primary_file_expected": handoff.get("next_primary_file_expected", ""),
        "large_corpus_generalization_7_close_receipt": receipt.get("round_7_protocol_receipt", "")
    }
    
    # 写出 summary
    summary_path = get_large_corpus_generalization_7_close_summary_path()
    summary_written = write_json(summary_path, summary)
    summary["large_corpus_generalization_7_close_summary_written"] = summary_written
    if summary_written:
        write_json(summary_path, summary)
        
    return summary


# ==================== 9. 打印 7.close summary ====================

def print_large_corpus_generalization_7_close_summary(summary: Dict[str, Any]) -> None:
    """打印第七轮 (7.close) 摘要"""
    print("\n" + "=" * 80)
    print("LARGE CORPUS GENERALIZATION 7.close SUMMARY")
    print("=" * 80)
    
    field_order = [
        "current_version",
        "current_stage",
        "current_stage_cn",
        "stage_summary_loaded_count",
        "stage_summary_expected_count",
        "stage_ready_count",
        "stage_ready_expected_count",
        "round_7_chain_complete",
        "source_backed_large_corpus_protocol_closed",
        "runtime_direct_consumption_chain_ready",
        "semantic_export_readiness_bridge_ready",
        "source_text_ref_traceable_count",
        "lineage_preserved_count",
        "signature_traceable_count",
        "structural_fallback_dependency_count",
        "payload_ref_only",
        "real_semantic_write_allowed",
        "large_corpus_round_7_chain_manifest_written",
        "large_corpus_round_7_runtime_object_map_written",
        "large_corpus_generalization_7_close_handoff_written",
        "large_corpus_round_7_protocol_receipt_written",
        "large_corpus_generalization_7_close_summary_written",
        "output_feedback_shadow_entry_ready",
        "next_primary_route",
        "next_primary_file_expected",
        "large_corpus_generalization_7_close_receipt"
    ]
    
    for field in field_order:
        value = summary.get(field, "N/A")
        print(f"{field}: {value}")
    
    print("=" * 80)
    print()


# ==================== Main ====================

def main():
    """主函数"""
    summary = build_large_corpus_generalization_7_close_summary()
    print_large_corpus_generalization_7_close_summary(summary)


if __name__ == "__main__":
    main()
