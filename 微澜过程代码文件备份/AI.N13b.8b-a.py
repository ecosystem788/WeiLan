from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Optional, Tuple, List
import math
import numpy as np
import hashlib
import re
import json
import time
from pathlib import Path
from copy import deepcopy


# ============================================================================
# [AI_NAVIGATION_MAP] - Quick Reference for AI Assistant
# ============================================================================
#
# === VERSION INFO ===
# Current Version: N13b.8b-a
# Last Updated: 2026-05-01
#
# === KEY_FUNCTIONS ===
# Pipeline Core Functions:
#   - build_n13b_shared_pipeline_context (line ~7048)     # Main shared context builder
#   - run_n13b_3_record_language_pipeline (line ~5105)    # Record-level language processing
#   - collect_n13b_4_stable_projection_summary (line ~5637) # Stable projection summary
#   - run_n13b_5_semantic_memory_observation (line ~5937)  # Semantic memory observation
#   - print_final_summary (line ~18739)                   # Final output printer
#
# Data Processing Functions:
#   - load_n13b_jsonl_corpus                              # Load JSONL corpus
#   - select_n13b_corpus_shard                            # Select corpus shard
#   - build_n13b_4_stable_language_structures             # Build stable structures
#   - build_n13b_5_language_semantic_candidates           # Build semantic candidates
#
# === DATA_CLASSES ===
# Context Classes:
#   - N13bPipelineContext (line ~158)                     # Main pipeline context
#
# State Classes:
#   - RelationState, RelationTraceState                   # Relation states
#   - UnitState, ChunkState, PathState                    # Structural states
#   - MemoryState, PhaseState, HierarchyState             # Memory states
#
# Data Record Classes:
#   - CorpusParsedRecord, CorpusManifestItem              # Corpus records
#   - CorpusShardSpec                                     # Shard specification
#   - ShortMemoryItem, FamilyMemoryItem, SlowMemoryItem   # Memory items
#
# === MAIN_FLOW_STEPS (in build_n13b_shared_pipeline_context) ===
# Step 1-2: Load corpus + Select shard (lines ~7068-7086)
# Step 3: Record pipeline (N13b.3) (lines ~7088-7179)
# Step 4-5: Stable projection (N13b.4) (lines ~7181-7210)
# Step 6-7: Semantic memory (N13b.5) (lines ~7212-7244)
# Step 8-11: Neighborhood analysis (N13b.6) (lines ~7246-7282)
# Step 12: Audit summary (N13b.7) (lines ~7284-7293)
#
# === SUMMARY_OUTPUTS ===
# Pipeline Stage Summaries:
#   - n13b_3_summary    # Record pipeline results
#   - n13b_4_summary    # Stable projection results
#   - n13b_5_summary    # Semantic memory results
#   - n13b_6_summary    # Neighborhood analysis results
#   - n13b_7_summary    # Audit summary results
#   - n13b_8a_summary   # Context readiness summary
#   - n13b_8b_summary   # Performance metrics summary
#
# === CODE_ORGANIZATION ===
# LOCKED ZONE: Configuration constants and core definitions (lines ~54-150)
# DATA STRUCTURES: All data classes and state definitions (lines ~155-650)
# HELPER FUNCTIONS: Utility functions and validators (lines ~650-1470)
# PIPELINE FUNCTIONS: Main processing pipeline functions (lines ~1470-7000)
# OBSERVATION FUNCTIONS: Analysis and observation functions (lines ~7000-18700)
# OUTPUT FUNCTIONS: Printing and reporting functions (lines ~18700-19300)
# MAIN EXECUTION: Entry point and execution flow (lines ~19300-19953)
#
# === DEVELOPMENT_GUIDELINES ===
# 1. Follow the LOCKED/EDIT zone pattern for modifications
# 2. Use PIPELINE_STEP markers to identify logical blocks
# 3. Add [DATA_FLOW] comments for variable transformations
# 4. Document function contracts with @FUNCTION/@INPUT/@OUTPUT tags
# 5. Update navigation map when adding new core functions/classes
# ============================================================================

# ============================================================
# N10 边界：
# 中文文本已完成 frame / occurrence / hierarchy / FrameCandidate / FrameMemory 旁路承载。
# N10 不负责 trace / prestate / bridge signature。

# ========================================================================
# LOCKED ZONE: CONFIGURATION CONSTANTS
# ========================================================================
#
# [AI友好开发指南]
#
# === 编码规范 ===
# 1. 区域锚点：尊重'LOCKED ZONE'（常量/模型）和'EDIT ZONE'（逻辑）。
# 2. 管道步骤：使用 '# PIPELINE_STEP: NAME' 标记逻辑块。
# 3. 数据流：使用 '# [DATA_FLOW] input -> output' 追踪变量演变。
# 4. I/O契约：用 '@FUNCTION', '@INPUT', '@OUTPUT', '@DEPENDENCIES' 文档化函数签名。
#
# === 维护规则（代码修改后）===
# 5. 添加新核心函数/类时，将其名称添加到相应列表中。
# 6. 更新函数签名：如果添加新的核心函数，添加 '@FUNCTION' 签名称块。
# 7. 添加数据流标记：对于新的数据转换，添加 '# [DATA_FLOW]' 注释。
#
# === 指令模糊处理 ===
# 8. 遇到模糊的指令时暂停：如果指令模糊、矛盾、目标不明确或缺少关键信息，
#    暂停执行并报告问题。不要猜测或假设。
#
CURRENT_VERSION = "N13b.8b-a"

DEFAULT_N13B_JSONL_CORPUS_PATH = "weilan_n13_seed_corpus_1mb.jsonl"
DEFAULT_TOTAL_STEPS = 4000
PRINT_DETAILED_SUMMARY = False

# ============================================================
# 打印控制开关
# ============================================================

PRINT_BASELINE_STEP_LOGS = False  # 是否打印 N9 baseline 逐步日志

# ============================================================
# N10.1 语言帧基础层配置
# ============================================================

LANGUAGE_FRAME_TYPES = (
    "char",
    "word",
    "sentence",
    "paragraph",
    "document",
)

# ============================================================
# N10.4.2 语言层级关系类型配置
# ============================================================

LANGUAGE_HIERARCHY_RELATION_TYPES = (
    "document_to_paragraph",
    "paragraph_to_sentence",
    "sentence_to_word",
    "sentence_to_char",
)

# ============================================================
# N10.5.1 语言帧类型代码配置
# ============================================================

LANGUAGE_FRAME_TYPE_CODE = {
    "char": 1,
    "word": 2,
    "sentence": 3,
    "paragraph": 4,
    "document": 5,
}

# ============================================================
# N11 边界：
# N11 完成 occurrence → exposure → trace → context bundle → language prestate candidate。
# N11 不写入 short / family / slow / attractor_prestate；这些进入 N12。

# ============================================================
# Language Trace Type Code
# ============================================================

LANGUAGE_TRACE_TYPE_CODE = {
    "language_exposure_trace": 1101,
}

# ============================================================
# Language Context Bundle Type Code
# ============================================================

LANGUAGE_BUNDLE_TYPE_CODE = {
    "sentence_context_bundle": 1201,
    "paragraph_context_bundle": 1202,
    "document_context_bundle": 1203,
}

# ============================================================
# Language Prestate Candidate Type Code
# ============================================================

LANGUAGE_PRESTATE_TYPE_CODE = {
    "sentence_language_prestate": 1301,
    "paragraph_language_prestate": 1302,
    "document_language_prestate": 1303,
}

# ============================================================================
# [DATA_STRUCTURES] - All Data Classes and State Definitions
# ============================================================================
# This section contains all data classes used throughout the pipeline.
# Organized by functional groups:
#   1. Pipeline Context (N13bPipelineContext)
#   2. Corpus Records (CorpusParsedRecord, CorpusManifestItem, etc.)
#   3. State Classes (RelationState, UnitState, etc.)
#   4. Memory Items (ShortMemoryItem, FamilyMemoryItem, etc.)
# ============================================================================

# --------------------------------------------------
# [GROUP 1] Pipeline Context
# --------------------------------------------------

# ============================================================
# N13b Shared Pipeline Context
# ============================================================

class N13bPipelineContext:
    """
    N13b Shared Pipeline Context: 集中保存 N13b.3-N13b.7 的中间结果，减少重复计算。
    
    内存级 context，不做磁盘缓存。
    """
    def __init__(self):
        # 原始数据
        self.selected_records: list = []
        
        # N13b.3 结果
        self.record_pipeline_results: list = []
        self.n13b_3_summary: dict = None
        
        # N13b.4 结果
        self.all_candidates: list = []
        self.source_map: dict = {}
        self.stable_language_structures: list = []
        self.n13b_4_summary: dict = None
        
        # N13b.5 结果
        self.semantic_candidates: list = []
        self.semantic_memory = None
        self.n13b_5_summary: dict = None
        
        # N13b.6 结果
        self.content_profiles: list = []
        self.similar_pairs: list = []
        self.different_pairs: list = []
        self.record_neighborhoods: dict = {}
        self.n13b_6_summary: dict = None
        
        # N13b.7 结果
        self.n13b_7_summary: dict = None
    
    def is_built(self) -> bool:
        """检查 context 是否已构建完成。"""
        return len(self.selected_records) > 0 and self.n13b_7_summary is not None

# ============================================================
# N10.2.1 语言样本文件路径配置
# ============================================================

DEFAULT_LANGUAGE_RAW_TEXT_PATH = "中文语言帧小样本_001_雨后的河岸_raw.txt"
DEFAULT_LANGUAGE_WORDS_PATH = "中文语言帧小样本_001_雨后的河岸_words.txt"

# ============================================================
# N12.5 受控语料配置
# ============================================================

CONTROLLED_CORPUS_SPECS = (
    (
        "rainy_path_002",
        "中文语言帧小样本_002_雨后小径_raw.txt",
        "中文语言帧小样本_002_雨后小径_words.txt",
    ),
    (
        "morning_courtyard_003",
        "中文语言帧小样本_003_清晨庭院_raw.txt",
        "中文语言帧小样本_003_清晨庭院_words.txt",
    ),
    (
        "night_station_004",
        "中文语言帧小样本_004_夜晚车站_raw.txt",
        "中文语言帧小样本_004_夜晚车站_words.txt",
    ),
)

# ============================================================
# N13.5 测试语料与配对配置
# ============================================================

N13_5_TEST_CORPUS_SPECS = (
    (
        "rainy_bank_005",
        "中文语言帧小样本_005_雨后河岸_raw.txt",
        "中文语言帧小样本_005_雨后河岸_words.txt",
    ),
    (
        "outpatient_pharmacy_006",
        "中文语言帧小样本_006_门诊药房_raw.txt",
        "中文语言帧小样本_006_门诊药房_words.txt",
    ),
)

N13_5_SIMILAR_SAMPLE_PAIRS = (
    ("rainy_path_002", "rainy_bank_005"),
)

N13_5_DIFFERENT_SAMPLE_PAIRS = (
    ("rainy_path_002", "outpatient_pharmacy_006"),
    ("morning_courtyard_003", "outpatient_pharmacy_006"),
    ("night_station_004", "outpatient_pharmacy_006"),
    ("rainy_bank_005", "outpatient_pharmacy_006"),
)

# ============================================================
# N13.6 内容域稳定投影配置
# ============================================================

LANGUAGE_CONTENT_STOPWORDS = {
    "的", "了", "着", "在", "是", "有", "和", "与", "被", "把",
    "一个", "一些", "几", "几片", "几道", "几个",
    "很", "还", "只", "又", "再", "然后", "一边",
    "上", "里", "前", "后", "旁", "处", "远处",
}

LANGUAGE_CONTENT_MIN_TOKEN_LEN = 2
LANGUAGE_CONTENT_MATCH_MIN_OVERLAP_COUNT = 4
LANGUAGE_CONTENT_MATCH_MIN_CONTAINMENT_RATIO = 0.10


# ============================================================
# N0 基座说明 (N0.4)
# ============================================================
#
# N0.1：主体与痕迹边界（对象与历史分离）
# N0.2：闭环语言统一（持有 / 积累 / 释放 / 再出现）
# N0.3：关系单位与关系闭环（active / trace / regroup）
# N0.4：基座收口（结构稳定，作为上层承载）
#
# 核心逻辑：
# 守恒 → 竞争 → 持有 → 积累 → 释放 → 痕迹 → 再出现 / 重组


# ============================================================
# 阶段边界说明 (N1.6b.1)
# ============================================================
# N1 已锁死的原理：
#   1) 竞争增差异
#   2) collapse 减差异
#   3) collapse 后直接回普通竞争
#   4) collapse 后 unit id 重置
#   5) 同一规则可稳定复制局部寡头环
#
# N1 当前未锁死的内容：
#   1) compute_competitive_forces(...) 的具体函数形态
#   2) update_fatigue(...) 的具体函数形态
#   3) check_collapse(...) 的具体阈值形态
#   4) redistribute_after_collapse(...) 的具体重分布形态
#
# 固定验收指标（本版及以后继续沿用）：
#   - collapse_intervals
#   - head_to_collapse_steps
#   - collapse_to_reopen_steps
#   - cycle_peak_q_values
#   - cycle_peak_gap_values
#   - cycle_peak_fatigue_values
#   - collapse_dom_drop_values
#   - collapse_gap_drop_values
#   - cycle_entropy_values
#   - cycle_uniformity_values
#
# 阶段状态说明：
#   - N1 已完成到 N1.5b，并在 N1.6a 观察到：
#     固定 unit_count 下，局部寡头环可稳定复制
#     但全局均一化趋势未稳定成立
#   - 当前 N1.6b.1 目标：
#     收口原理、指标、命名、打印模板
#     不改动力学行为


# ============================================================
# 关系单位定义 (N0.3.1.1)
# ============================================================
# 关系是系统内正式结构单位，不是注释或旁白。
# 四类最小结构关系：continuation / inheritance / replacement / reappearance


# ============================================================
# 关系闭环映射 (N0.3.3.1)
# ============================================================
# continuation relation 进入闭环语义解释，只做语义统一，不新增机制字段。
#
# 四层闭环对照：
# - unit 层：hold -> accumulation -> release -> reappearance
# - path 层：hold_count -> pressure_count -> release -> new holder
# - relation 层：连续形成 -> 重复形成 -> 压入 traces -> regrouped=True


# --------------------------------------------------
# [GROUP 2] Corpus Records
# --------------------------------------------------

@dataclass
class CorpusParsedRecord:
    source_id: str
    domain: str
    topic_cluster: str
    quality_score: float
    raw_text: str
    words: Tuple[str, ...] = ()
    paragraph_count: int = 0
    sentence_count: int = 0
    token_count: int = 0
    source_meta: dict = field(default_factory=dict)

@dataclass
class CorpusManifestItem:
    source_id: str
    domain: str
    topic_cluster: str
    quality_score: float
    paragraph_count: int = 0
    sentence_count: int = 0
    token_count: int = 0
    raw_text_length: int = 0
    selected: bool = False
    shard_id: str = ""

@dataclass
class CorpusShardSpec:
    shard_id: str = "n13b_2_balanced_1mb_preview"
    selection_mode: str = "balanced_by_topic"
    max_records: Optional[int] = None
    min_quality_score: float = 0.0
    include_domains: Tuple[str, ...] = ()
    include_topic_clusters: Tuple[str, ...] = ()
    records_per_topic_cluster: Optional[int] = 10


# --------------------------------------------------
# [GROUP 3] State Classes
# --------------------------------------------------

@dataclass
class RelationState:
    """
    关系状态对象：关系作为系统内正式结构单位
    
    字段说明：
    - relation_id: 关系身份（relation identity）
    - relation_type: 关系类型（continuation / inheritance / replacement / reappearance）
    - source_id: 关系源端身份（可以是主体 id 或痕迹 id）
    - target_id: 关系目标端身份（可以是主体 id 或痕迹 id）
    - source_layer: str = ""
      * source_layer 用于区分关系源端所属层级
    - target_layer: str = ""
      * target_layer 用于区分关系目标端所属层级
      * source_layer / target_layer 用于区分关系两端所属层级，避免 chunk/path 等不同层的同 id 误命中
    - relation_trace: 关系留下的最小痕迹（tuple of int）
      * relation_trace 是关系活动结束后留下的结构信息
      * relation_trace 不等于关系仍然活跃
    - active: bool = True
      * active=True 表示关系当前仍活跃
      * active=False 表示关系已结束，只留下 relation trace
      * relation inactive 不等于主体失活
    - regrouped_from_trace: bool = False
      * regrouped_from_trace=True 表示这条 active relation 的形成，可在旧 relation_traces 中找到同类同端点痕迹
      * 这只是"重现识别"，不是"trace 反向控制生成"
    - pressure_trace: int = 0
      * pressure_trace 是 relation 层 accumulation 的最小机制挂点
      * 它只表示当前 active continuation relation 的最小积累痕迹
      * 当前不参与 relation 生成条件，不参与竞争控制
    
    重要区分：
    - 关系不是主体，关系连接主体或主体与痕迹
    - 关系不是痕迹本身，relation_trace 只是关系活动后的残留
    - 关系断裂后可以留下 relation trace，但这不代表关系本体继续存在
    """
    relation_id: int
    relation_type: str
    source_id: int
    target_id: int
    source_layer: str = ""
    target_layer: str = ""
    relation_trace: Tuple[int, ...] = ()
    active: bool = True
    regrouped_from_trace: bool = False
    pressure_trace: int = 0


@dataclass
class RelationTraceState:
    """
    关系痕迹状态对象：用于承载压缩后的 relation trace
    
    字段说明：
    - relation_type: 关系类型
    - source_id: 关系源端身份
    - target_id: 关系目标端身份
    - source_layer: str = ""
      * source_layer 用于区分关系源端所属层级
    - target_layer: str = ""
      * target_layer 用于区分关系目标端所属层级
      * source_layer / target_layer 用于保留压缩 trace 的层级信息，供后续重现识别使用
    - relation_trace: 关系留下的最小痕迹
    
    重要说明：
    - RelationTraceState 只用于承载压缩后的 relation trace
    - 它不是 active relation
    - 它是 relation 结束后留下的最小结构痕迹
    """
    relation_type: str
    source_id: int
    target_id: int
    source_layer: str = ""
    target_layer: str = ""
    relation_trace: Tuple[int, ...] = ()


# ========================================================================
# LOCKED_CORE_ZONE: DATA_STRUCTURES_N0_N9
# ========================================================================

# ============================================================
# 1. 数据结构
# ============================================================

# ============================================================
# Unit 层持有机制 (N0.2.3.1)
# ============================================================
# hold_trace 是 unit 层“持有”的最小机制挂点，记录 dominant unit 的连续持有痕迹。
# 它只作为最小机制表达，不主导动力学。


# ========================================================================
# LOCKED ZONE: DATA MODELS & STATE DEFINITIONS
# ========================================================================

@dataclass
class UnitState:
    """Unit 主体对象：统一对象语言"""
    unit_id: int
    current_unit_id: int
    history_unit_ids: Tuple[int, ...]
    q: float
    fatigue: float
    alive: bool = True
    hold_trace: int = 0
    pressure_trace: int = 0


@dataclass
class ChunkState:
    """
    Chunk 主体对象：统一对象语言
    
    语义边界：
    - current_unit_ids = 当前 chunk 主体锚点（current anchor）
    - history_unit_ids = chunk 主体携带的最小历史痕迹（history trace）
    - history_unit_ids 是"最小有效痕迹"，不是完整历史系统
    """
    chunk_id: int
    current_unit_ids: Tuple[int, ...]
    history_unit_ids: Tuple[int, ...]
    occupancy: float
    age: int
    alive: bool
    hold_trace: int = 0
    pressure_trace: int = 0


@dataclass
class PathState:
    """
    Path 主体对象：统一对象语言
    
    语义边界：
    - current_chunk_id = 当前主体锚点（current anchor）
    - history_chunk_ids = 该主体携带的历史痕迹（history trace）
    - history_chunk_ids 被继承时，不代表 path 主体连续
    - 新主体可以带历史，但带历史不等于旧主体续存
    
    Path 层闭环映射 (N0.2.1)：
    - hold_count = 持有（hold，显式计数字段）
    - pressure_count = 积累（accumulation，慢变量）
    - release = 释放（release，高层主体释放事件）
    - new holder = 再出现（reappearance，新高层主体位点占据）
    """
    path_id: int                          # identity
    current_chunk_id: int                 # current / anchor
    history_chunk_ids: Tuple[int, ...]    # history / trace
    occupancy: float                      # occupancy / strength
    age: int                              # time accumulation
    alive: bool                           # alive / state
    hold_count: int = 0                   # state variable
    pressure_count: int = 0               # state variable


@dataclass
class MemoryState:
    node_strength: np.ndarray
    edge_strength: np.ndarray


@dataclass
class PhaseState:
    phi: float
    cycle_index: int


# ============================================================
# Identity 边界 (N0.1.2)
# ============================================================
# Unit 层：collapse 后 identity 重置。Chunk/Path 层：命中条件满足时复用 id，否则新建。
# Release 不删除 path，只让 holder 失活并保留其历史痕迹。


# ============================================================
# 主体 / 痕迹分离 (N0.1.3)
# ============================================================
# current_* 表示当前主体锚点，history_* 表示历史痕迹。历史继承 != 主体连续。
# 主体失活后保留的是 inactive record（历史记录）或 inherited trace（结构信息），两者不同。


# ============================================================
# 闭环统一 (N0.2.1)
# ============================================================
# 统一状态语义：持有（hold）、积累（accumulation）、释放（release）、再出现（reappearance）。


# ============================================================
# 最小闭环读数补齐 (N0.2.2)
# ============================================================
# 补“最小闭环读数”，优先在 ObserveState / summary 层对齐 unit / path。


@dataclass
class HierarchyState:
    """
    Registry 是主体存在方式，不是缓存。alive=False 表示当前步不活跃，不表示主体被删除。
    inactive record（历史记录）与 history trace（结构信息）不同层次。
    relation_records 记录 active relation，relation_traces 记录压缩后的 inactive relation trace。
    """
    chunk_registry: dict[int, ChunkState] = field(default_factory=dict)
    next_chunk_id: int = 0
    path_registry: dict[int, PathState] = field(default_factory=dict)
    next_path_id: int = 0
    relation_records: List[RelationState] = field(default_factory=list)
    next_relation_id: int = 0
    relation_traces: List[RelationTraceState] = field(default_factory=list)
    relation_trace_keys: set = field(default_factory=set)


# --------------------------------------------------
# [GROUP 4] Memory Items
# --------------------------------------------------

@dataclass
class ShortMemoryItem:
    """
    轮内短时重现痕迹。
    不是 path / chunk / registry 的完整快照。
    """
    source_type: str                      # "relation" / "path" / "release_reform"
    source_layer: str                     # "path" / "chunk"
    anchor_id: int                        # 当前锚点 id（如 path_id）
    trace_signature: Tuple[int, ...]      # 最小 trace 签名
    reappear_count: int = 0               # 轮内重现次数
    last_seen_step: int = -1              # 最近一次出现步
    last_event: str = ""                  # "regroup" / "release_reform" / "continuation"


@dataclass
class FamilyMemoryItem:
    """
    从 short_memory 压缩出的 family 候选。
    anchor_ids 只是证据来源，不是 family identity。
    """
    family_key: Tuple[str, str, Tuple[int, ...], str]
    source_type: str
    source_layer: str
    trace_signature: Tuple[int, ...]
    last_event: str
    evidence_count: int = 0
    total_reappear_count: int = 0
    anchor_ids: Tuple[int, ...] = ()
    last_seen_step: int = -1


@dataclass
class SlowMemoryItem:
    """
    从 family_registry 提取的跨轮慢记忆候选。
    """
    slow_key: Tuple[str, str, Tuple[int, ...], str]
    source_family_key: Tuple[str, str, Tuple[int, ...], str]
    source_type: str
    source_layer: str
    trace_signature: Tuple[int, ...]
    last_event: str
    evidence_count: int = 0
    anchor_ids: Tuple[int, ...] = ()
    source_quality: str = ""
    first_seen_cycle: int = -1
    last_seen_cycle: int = -1
    cycle_hits: int = 0


@dataclass
class AttractorPrestateItem:
    """
    由 slow_memory 聚合出的吸引子前态候选。
    """
    prestate_key: Tuple[str, Tuple[int, ...]]
    source_layer: str
    trace_signature: Tuple[int, ...]
    evidence_count: int = 0
    cycle_hits: int = 0
    source_quality_set: Tuple[str, ...] = ()
    source_event_set: Tuple[str, ...] = ()
    source_slow_keys: Tuple[Tuple[str, str, Tuple[int, ...], str], ...] = ()
    anchor_ids: Tuple[int, ...] = ()
    first_seen_cycle: int = -1
    last_seen_cycle: int = -1


@dataclass
class FrameState:
    """
    系统当前状态截面的 frame 主体。
    input_trace 只保存来源痕迹，不保存完整外部输入。
    """
    frame_id: int
    frame_signature: Tuple[int, ...]
    source_type: str
    input_trace: Tuple[int, ...] = ()
    active_prestate_keys: Tuple[Tuple[str, Tuple[int, ...]], ...] = ()
    frame_strength: float = 0.0
    age: int = 0
    last_seen_step: int = -1
    alive: bool = True


@dataclass
class FrameCandidate:
    """
    frame 旁路候选。
    还不是正式 FrameState。
    """
    frame_signature: Tuple[int, ...]
    source_type: str
    input_trace: Tuple[int, ...] = ()
    frame_strength: float = 1.0
    last_seen_step: int = -1


@dataclass
class FramePrestateActivationItem:
    """
    frame → attractor_prestate 的激活关系记录。
    不是 frame 主体，也不是 prestate 主体。
    """
    frame_id: int
    prestate_key: Tuple[str, Tuple[int, ...]]
    match_score: float = 0.0
    activation_strength: float = 0.0
    match_count: int = 0
    first_seen_step: int = -1
    last_seen_step: int = -1


@dataclass
class FrameFlowItem:
    """
    跨 frame 的 flow 关系记录。
    只描述激活集合的保持、切换和脱落。
    """
    flow_id: int
    source_frame_ids: Tuple[int, ...] = ()
    target_frame_ids: Tuple[int, ...] = ()
    shared_prestate_keys: Tuple[Tuple[str, Tuple[int, ...]], ...] = ()
    new_prestate_keys: Tuple[Tuple[str, Tuple[int, ...]], ...] = ()
    dropped_prestate_keys: Tuple[Tuple[str, Tuple[int, ...]], ...] = ()
    flow_type: str = ""
    flow_strength: float = 0.0
    first_seen_step: int = -1
    last_seen_step: int = -1


@dataclass
class FrameMemoryState:
    """
    frame 层承载状态。
    保存 frame / activation / flow 注册表。
    """
    frame_registry: dict[int, FrameState] = field(default_factory=dict)
    frame_key_to_id: dict[Tuple[str, Tuple[int, ...]], int] = field(default_factory=dict)
    activation_registry: dict[
        Tuple[int, Tuple[str, Tuple[int, ...]]],
        FramePrestateActivationItem
    ] = field(default_factory=dict)
    flow_registry: dict[int, FrameFlowItem] = field(default_factory=dict)
    next_frame_id: int = 0
    next_flow_id: int = 0
    current_frame_id: Optional[int] = None
    last_active_frame_ids: Tuple[int, ...] = ()
    last_active_prestate_keys: Tuple[Tuple[str, Tuple[int, ...]], ...] = ()


@dataclass
class SemanticBindingCandidate:
    """
    由 frame-prestate activation / flow 证据形成的 semantic binding 候选。
    还不是 semantic attractor。
    """
    semantic_key: Tuple[str, Tuple[str, Tuple[int, ...]]]
    prestate_key: Tuple[str, Tuple[int, ...]]
    semantic_signature: Tuple[int, ...]
    evidence_count: int = 0
    frame_hit_count: int = 0
    flow_hit_count: int = 0
    activation_match_count: int = 0
    binding_strength: float = 0.0
    last_seen_step: int = -1


@dataclass
class SemanticBindingItem:
    """
    绑定到结构 prestate 的 semantic identity。
    semantic_label 仍为空壳字段。
    """
    semantic_key: Tuple[str, Tuple[str, Tuple[int, ...]]]
    prestate_key: Tuple[str, Tuple[int, ...]]
    semantic_signature: Tuple[int, ...]
    evidence_count: int = 0
    frame_hit_count: int = 0
    flow_hit_count: int = 0
    activation_match_count: int = 0
    binding_strength: float = 0.0
    first_seen_step: int = -1
    last_seen_step: int = -1
    source_quality: str = ""
    semantic_label: str = ""
    persistence_span: int = 0
    flow_support_ratio: float = 0.0
    activation_density: float = 0.0
    semantic_stability_score: float = 0.0
    semantic_stability_level: str = ""


@dataclass
class SemanticAttractorItem:
    """
    由稳定 semantic binding 聚合出的语义吸引结构。
    不是自然语言标签，不是输出计划。
    """
    semantic_attractor_key: Tuple[str, Tuple[int, ...]]
    source_semantic_keys: Tuple[Tuple[str, Tuple[str, Tuple[int, ...]]], ...] = ()
    source_prestate_keys: Tuple[Tuple[str, Tuple[int, ...]], ...] = ()
    attractor_signature: Tuple[int, ...] = ()
    binding_count: int = 0
    total_binding_strength: float = 0.0
    total_stability_score: float = 0.0
    flow_support_count: int = 0
    activation_support_count: int = 0
    persistence_span_max: int = 0
    attractor_strength: float = 0.0
    first_seen_step: int = -1
    last_seen_step: int = -1
    attractor_level: str = ""


@dataclass
class SemanticExportItem:
    """
    N6 提供给 N7 的只读语义出口。
    不是 ExpansionPlan。
    """
    export_key: Tuple[str, Tuple[int, ...]]
    semantic_attractor_key: Tuple[str, Tuple[int, ...]]
    source_semantic_keys: Tuple[Tuple[str, Tuple[str, Tuple[int, ...]]], ...] = ()
    source_prestate_keys: Tuple[Tuple[str, Tuple[int, ...]], ...] = ()
    export_signature: Tuple[int, ...] = ()
    export_strength: float = 0.0
    expansion_readiness_score: float = 0.0
    binding_count: int = 0
    flow_support_count: int = 0
    activation_support_count: int = 0
    persistence_span_max: int = 0
    source_quality: str = ""
    last_seen_step: int = -1


@dataclass
class SemanticMemoryState:
    """
    semantic 层承载状态。
    保存 binding / attractor / export 注册表。
    """
    semantic_binding_registry: dict[
        Tuple[str, Tuple[str, Tuple[int, ...]]],
        SemanticBindingItem
    ] = field(default_factory=dict)
    semantic_attractor_registry: dict[
        Tuple[str, Tuple[int, ...]],
        SemanticAttractorItem
    ] = field(default_factory=dict)
    semantic_export_registry: dict[
        Tuple[str, Tuple[int, ...]],
        SemanticExportItem
    ] = field(default_factory=dict)


@dataclass
class ExpansionPlanCandidate:
    """
    来自 semantic export 的 expansion plan 候选。
    不写入 expansion_plan_registry，不生成语言输出。
    """
    plan_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    source_attractor_key: Tuple[str, Tuple[int, ...]]
    source_semantic_keys: Tuple[Tuple[str, Tuple[str, Tuple[int, ...]]], ...] = ()
    source_prestate_keys: Tuple[Tuple[str, Tuple[int, ...]], ...] = ()
    expansion_signature: Tuple[int, ...] = ()
    expansion_strength: float = 0.0
    expansion_readiness_score: float = 0.0
    plan_stage: str = "candidate"
    last_seen_step: int = -1


@dataclass
class ExpansionPlanItem:
    """
    从 semantic export 到语言外壳之间的结构展开计划。
    不是自然语言输出，不是 prompt。
    """
    plan_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    source_attractor_key: Tuple[str, Tuple[int, ...]]
    source_semantic_keys: Tuple[Tuple[str, Tuple[str, Tuple[int, ...]]], ...] = ()
    source_prestate_keys: Tuple[Tuple[str, Tuple[int, ...]], ...] = ()
    expansion_signature: Tuple[int, ...] = ()
    expansion_strength: float = 0.0
    expansion_readiness_score: float = 0.0
    plan_stage: str = ""
    reuse_count: int = 0
    first_seen_step: int = -1
    last_seen_step: int = -1


@dataclass
class LanguageRenderRequestCandidate:
    """
    面向 renderer 的结构化请求候选。
    不是 prompt，不是模型调用。
    """
    request_key: Tuple[str, Tuple[int, ...]]
    source_plan_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    source_attractor_key: Tuple[str, Tuple[int, ...]]
    render_signature: Tuple[int, ...] = ()
    render_strength: float = 0.0
    render_readiness_score: float = 0.0
    render_intent: str = "render_structure"
    request_stage: str = "candidate"
    last_seen_step: int = -1


@dataclass
class LanguageRenderRequestItem:
    """
    正式 language render request 主体。
    承载结构化渲染请求，不包含模型 response。
    """
    request_key: Tuple[str, Tuple[int, ...]]
    source_plan_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    source_attractor_key: Tuple[str, Tuple[int, ...]]
    render_signature: Tuple[int, ...] = ()
    render_strength: float = 0.0
    render_readiness_score: float = 0.0
    render_intent: str = "render_structure"
    request_stage: str = ""
    reuse_count: int = 0
    first_seen_step: int = -1
    last_seen_step: int = -1


@dataclass
class LanguageRenderPackage:
    """
    renderer 的结构化输入包。
    不写入 registry，不包含 output_text。
    """
    package_id: str
    source_request_key: Tuple[str, Tuple[int, ...]]
    source_plan_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    source_attractor_key: Tuple[str, Tuple[int, ...]]
    render_signature: Tuple[int, ...] = ()
    render_strength: float = 0.0
    render_readiness_score: float = 0.0
    render_intent: str = "render_structure"
    package_stage: str = "ready"


@dataclass
class RendererConfig:
    """
    renderer 运行配置。
    不写入 SystemState。
    """
    renderer_mode: str = "deterministic_stub"
    renderer_name: str = "local_deterministic_stub"
    allow_external_renderer: bool = False


@dataclass
class RendererResult:
    """
    renderer 返回结果。
    不是 registry 主体。
    """
    output_id: str = ""
    output_text: str = ""
    renderer_type: str = "none"
    renderer_status: str = "unrendered"


DEFAULT_RENDERER_CONFIG = RendererConfig()


@dataclass
class OutputTraceCandidate:
    """
    内部输出痕迹候选。
    output_text 只承载 renderer stub 的结构化文本。
    """
    output_key: Tuple[str, Tuple[int, ...]]
    source_request_key: Tuple[str, Tuple[int, ...]]
    source_plan_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    source_attractor_key: Tuple[str, Tuple[int, ...]]
    output_signature: Tuple[int, ...] = ()
    output_strength: float = 0.0
    output_readiness_score: float = 0.0
    output_channel: str = "internal_stub"
    output_stage: str = "candidate"
    last_seen_step: int = -1
    output_id: str = ""
    output_text: str = ""
    renderer_type: str = "none"
    renderer_status: str = "unrendered"
    source_package_id: str = ""
    render_window_included: bool = False
    render_window_rank: int = -1


@dataclass
class OutputTraceItem:
    """
    正式输出痕迹记录。
    不是 feedback，不是模型 response。
    """
    output_key: Tuple[str, Tuple[int, ...]]
    source_request_key: Tuple[str, Tuple[int, ...]]
    source_plan_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    source_attractor_key: Tuple[str, Tuple[int, ...]]
    output_signature: Tuple[int, ...] = ()
    output_strength: float = 0.0
    output_readiness_score: float = 0.0
    output_channel: str = "internal_stub"
    output_stage: str = ""
    reuse_count: int = 0
    first_seen_step: int = -1
    last_seen_step: int = -1
    output_id: str = ""
    output_text: str = ""
    renderer_type: str = "none"
    renderer_status: str = "unrendered"
    source_package_id: str = ""
    render_window_included: bool = False
    render_window_rank: int = -1


@dataclass
class ExpansionReadinessBiasItem:
    """
    feedback influence 派生出的 expansion readiness bias。
    不覆盖原 plan readiness，不参与 plan 选择。
    """
    bias_key: Tuple[str, Tuple[int, ...]]
    target_plan_key: Tuple[str, Tuple[int, ...]]
    source_influence_key: Tuple[str, Tuple[int, ...]]
    source_feedback_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    bias_signature: Tuple[int, ...] = ()
    base_readiness_score: float = 0.0
    feedback_bias_score: float = 0.0
    adjusted_readiness_score: float = 0.0
    bias_mode: str = "feedback_readiness_bias"
    bias_stage: str = ""
    reuse_count: int = 0
    first_seen_step: int = -1
    last_seen_step: int = -1


@dataclass
class ExpansionReadinessBiasEffectItem:
    """
    readiness bias 的影子观测。
    不选择 plan，不回写 readiness，不反控主链。
    """
    effect_key: Tuple[str, Tuple[int, ...]]
    target_plan_key: Tuple[str, Tuple[int, ...]]
    source_bias_key: Tuple[str, Tuple[int, ...]]
    effect_signature: Tuple[int, ...] = ()
    base_readiness_score: float = 0.0
    feedback_bias_score: float = 0.0
    adjusted_readiness_score: float = 0.0
    base_rank: int = -1
    adjusted_rank: int = -1
    rank_delta: int = 0
    effect_mode: str = "shadow_rank_observation"
    effect_stage: str = ""
    reuse_count: int = 0
    first_seen_step: int = -1
    last_seen_step: int = -1


@dataclass
class ExpansionMemoryState:
    """
    expansion 层承载状态。
    保存 plan / render request / output trace / readiness bias 注册表。
    """
    expansion_plan_registry: dict[
        Tuple[str, Tuple[int, ...]],
        ExpansionPlanItem
    ] = field(default_factory=dict)
    language_render_request_registry: dict[
        Tuple[str, Tuple[int, ...]],
        LanguageRenderRequestItem
    ] = field(default_factory=dict)
    output_trace_registry: dict[
        Tuple[str, Tuple[int, ...]],
        OutputTraceItem
    ] = field(default_factory=dict)
    expansion_readiness_bias_registry: dict[
        Tuple[str, Tuple[int, ...]],
        ExpansionReadinessBiasItem
    ] = field(default_factory=dict)
    expansion_readiness_bias_effect_registry: dict[
        Tuple[str, Tuple[int, ...]],
        ExpansionReadinessBiasEffectItem
    ] = field(default_factory=dict)


@dataclass
class FeedbackTraceCandidate:
    """
    来自 output trace 的 feedback trace 候选。
    不写入 feedback registry，不反控结构。
    """
    feedback_key: Tuple[str, Tuple[int, ...]]
    source_output_key: Tuple[str, Tuple[int, ...]]
    source_request_key: Tuple[str, Tuple[int, ...]]
    source_plan_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    source_attractor_key: Tuple[str, Tuple[int, ...]]
    feedback_signature: Tuple[int, ...] = ()
    feedback_strength: float = 0.0
    feedback_signal_type: str = "internal_continuity"
    feedback_stage: str = "candidate"
    last_seen_step: int = -1


@dataclass
class FeedbackTraceItem:
    """
    正式 feedback trace。
    不是用户反馈，不是 reward。
    """
    feedback_key: Tuple[str, Tuple[int, ...]]
    source_output_key: Tuple[str, Tuple[int, ...]]
    source_request_key: Tuple[str, Tuple[int, ...]]
    source_plan_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    source_attractor_key: Tuple[str, Tuple[int, ...]]
    feedback_signature: Tuple[int, ...] = ()
    feedback_strength: float = 0.0
    feedback_signal_type: str = "internal_continuity"
    feedback_stage: str = ""
    reuse_count: int = 0
    first_seen_step: int = -1
    last_seen_step: int = -1


@dataclass
class FeedbackInfluenceCandidate:
    """
    feedback 可形成的轻扰动方向候选。
    不是 reward，不是 score modifier。
    """
    influence_key: Tuple[str, Tuple[int, ...]]
    source_feedback_key: Tuple[str, Tuple[int, ...]]
    source_output_key: Tuple[str, Tuple[int, ...]]
    source_request_key: Tuple[str, Tuple[int, ...]]
    source_plan_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    source_attractor_key: Tuple[str, Tuple[int, ...]]
    influence_signature: Tuple[int, ...] = ()
    influence_strength: float = 0.0
    influence_target_layer: str = "expansion"
    influence_mode: str = "readiness_bias"
    influence_stage: str = "candidate"
    last_seen_step: int = -1


@dataclass
class FeedbackInfluenceItem:
    """
    正式 feedback influence。
    只表示轻扰动方向，不直接改 expansion readiness。
    """
    influence_key: Tuple[str, Tuple[int, ...]]
    source_feedback_key: Tuple[str, Tuple[int, ...]]
    source_output_key: Tuple[str, Tuple[int, ...]]
    source_request_key: Tuple[str, Tuple[int, ...]]
    source_plan_key: Tuple[str, Tuple[int, ...]]
    source_export_key: Tuple[str, Tuple[int, ...]]
    source_attractor_key: Tuple[str, Tuple[int, ...]]
    influence_signature: Tuple[int, ...] = ()
    influence_strength: float = 0.0
    influence_target_layer: str = "expansion"
    influence_mode: str = "readiness_bias"
    influence_stage: str = ""
    reuse_count: int = 0
    first_seen_step: int = -1
    last_seen_step: int = -1


@dataclass
class FeedbackMemoryState:
    """
    feedback 层承载状态。
    保存 feedback trace / influence 注册表。
    """
    feedback_trace_registry: dict[
        Tuple[str, Tuple[int, ...]],
        FeedbackTraceItem
    ] = field(default_factory=dict)
    feedback_influence_registry: dict[
        Tuple[str, Tuple[int, ...]],
        FeedbackInfluenceItem
    ] = field(default_factory=dict)


@dataclass
class StructureMemoryState:
    """
    结构记忆承载位。
    包含 short / family / slow / attractor_prestate 四类容器。
    """
    short_memory: dict = field(default_factory=dict)
    slow_memory: dict = field(default_factory=dict)
    family_registry: dict = field(default_factory=dict)
    attractor_prestate_registry: dict = field(default_factory=dict)
    current_cycle_index: int = 0


@dataclass
class SystemState:
    units: List[UnitState]
    memory: MemoryState
    phase: PhaseState
    hierarchy: HierarchyState
    structure_memory: StructureMemoryState
    frame_memory: FrameMemoryState
    semantic_memory: SemanticMemoryState
    expansion_memory: ExpansionMemoryState
    feedback_memory: FeedbackMemoryState
    step_index: int


# ========================================================================
# EDIT ZONE: N10_N11_LANGUAGE_DOMAIN HELPERS
# ========================================================================

# ============================================================
# Language Frame Domain Model
# ========================================================

@dataclass
class RawChineseTextItem:
    """
    原始中文文本项。
    """
    raw_text: str
    source_tag: str = ""


@dataclass
class LanguageFrameItem:
    """
    稳定语言帧对象。
    UID 只绑定 frame_type + normalized_text，不绑定 occurrence 位置。
    """
    language_frame_uid: str
    frame_type: str
    raw_text: str
    normalized_text: str
    source_tag: str = ""


@dataclass
class LanguageFrameCandidate:
    """
    语言帧旁路候选。
    还不是正式 FrameState。
    """
    frame_type: str
    raw_text: str
    normalized_text: str
    source_tag: str = ""
    candidate_strength: float = 1.0


@dataclass
class LanguageFrameOccurrence:
    """
    一次语言帧出现记录。
    记录 frame 身份、位置和文本，不改变 frame UID。
    """
    language_frame_uid: str
    frame_type: str
    source_tag: str = ""
    occurrence_index: int = -1

    document_index: int = 0
    paragraph_index: int = -1
    sentence_index: int = -1

    start_offset: int = -1
    end_offset: int = -1

    raw_text: str = ""
    normalized_text: str = ""


@dataclass
class LanguageHierarchyEdge:
    """
    occurrence 层级边。
    连接 document / paragraph / sentence / word / char 的出现关系。
    """
    parent_uid: str
    child_uid: str
    relation_type: str = ""

    parent_occurrence_index: int = -1
    child_occurrence_index: int = -1

    source_tag: str = ""


# ============================================================
# Language Exposure Domain Model
# ============================================================

@dataclass
class LanguageExposureItem:
    """
    一次 occurrence 的显现事件。
    区分稳定 frame_signature 和具体 exposure_signature。
    """
    exposure_index: int
    occurrence_index: int
    language_frame_uid: str
    frame_type: str

    frame_signature: Tuple[int, ...] = ()
    exposure_signature: Tuple[int, ...] = ()

    document_index: int = 0
    paragraph_index: int = -1
    sentence_index: int = -1

    start_offset: int = -1
    end_offset: int = -1

    raw_text: str = ""
    normalized_text: str = ""
    source_tag: str = ""
    exposure_strength: float = 1.0


# ============================================================
# Language Trace Domain Model
# ============================================================

@dataclass
class LanguageTraceItem:
    """
    exposure 转成的语言 trace。
    保留来源 exposure，不写入 memory。
    """
    trace_index: int
    source_exposure_index: int
    source_occurrence_index: int
    language_frame_uid: str
    frame_type: str

    trace_source_type: str = "language_exposure"

    frame_signature: Tuple[int, ...] = ()
    exposure_signature: Tuple[int, ...] = ()
    language_trace_signature: Tuple[int, ...] = ()

    document_index: int = 0
    paragraph_index: int = -1
    sentence_index: int = -1

    start_offset: int = -1
    end_offset: int = -1

    trace_strength: float = 1.0
    source_tag: str = ""


# ============================================================
# Language Context Bundle Domain Model
# ============================================================

@dataclass
class LanguageContextBundleItem:
    """
    按 hierarchy 聚合出的局部上下文包。
    用于 sentence / paragraph / document 层级结构。
    """
    bundle_index: int
    bundle_type: str
    bundle_signature: Tuple[int, ...]

    parent_trace_index: int
    parent_occurrence_index: int
    parent_frame_type: str

    child_trace_indices: Tuple[int, ...] = ()
    child_occurrence_indices: Tuple[int, ...] = ()
    child_frame_types: Tuple[str, ...] = ()

    relation_type: str = ""
    bundle_strength: float = 1.0
    source_tag: str = ""


# ============================================================
# Language Prestate Candidate Domain Model
# ============================================================

@dataclass
class LanguagePrestateCandidate:
    """
    context bundle 提升出的语言前态候选。
    仍是旁路候选，不写入 attractor_prestate。
    """
    candidate_index: int
    candidate_type: str
    candidate_signature: Tuple[int, ...]

    source_bundle_index: int
    source_bundle_type: str
    source_bundle_signature: Tuple[int, ...]

    parent_trace_index: int
    parent_occurrence_index: int
    parent_frame_type: str

    child_trace_indices: Tuple[int, ...] = ()
    child_occurrence_indices: Tuple[int, ...] = ()
    child_frame_types: Tuple[str, ...] = ()

    prestate_strength: float = 1.0
    source_tag: str = ""


@dataclass
class StableLanguageStructureItem:
    """
    跨样本稳定的语言结构项。
    stable_key 不使用 raw_text / normalized_text。
    """
    stable_key: tuple
    candidate_type: str
    source_bundle_type: str
    parent_frame_type: str
    child_frame_type_set: Tuple[str, ...] = ()
    child_count_bucket: str = ""
    member_count: int = 0
    source_tags: Tuple[str, ...] = ()
    source_candidate_signatures: Tuple[Tuple[int, ...], ...] = ()
    first_seen_sample_index: int = -1
    last_seen_sample_index: int = -1


@dataclass
class LanguageSemanticBindingCandidate:
    """
    N13.1 语言语义绑定候选。
    只做 fine prestate 与 stable language structure 的双读配对。
    不是 SemanticBindingItem，不写 semantic registry。
    """
    candidate_key: tuple
    fine_prestate_key: tuple
    fine_trace_signature: Tuple[int, ...]
    stable_key: tuple
    stable_language_key: tuple
    source_candidate_signature: Tuple[int, ...]
    candidate_type: str = ""
    source_bundle_type: str = ""
    parent_frame_type: str = ""
    child_frame_type_set: Tuple[str, ...] = ()
    child_count_bucket: str = ""
    source_tags: Tuple[str, ...] = ()
    source_sample_count: int = 0
    evidence_count: int = 0
    binding_signature: Tuple[int, ...] = ()
    binding_strength: float = 0.0


# ========================================================================
# EDIT ZONE: N12_LANGUAGE_MEMORY_HELPERS
# ========================================================================

# ============================================================
# N12.1 Language Short Memory Helpers
# ========================================================

def build_language_short_memory_key(candidate: LanguagePrestateCandidate) -> tuple:
    """
    构造 language short memory key。
    
    candidate_index 只能作为 anchor_id 使用，不作为稳定 key。
    """
    return (
        "language_prestate",
        "language",
        candidate.candidate_signature,
        candidate.candidate_type,
    )


def build_language_short_memory_item(
    candidate: LanguagePrestateCandidate,
    step_index: int,
) -> ShortMemoryItem:
    """
    将 language prestate candidate 转换为 ShortMemoryItem。
    
    不写入 raw_text / normalized_text / 原句 / 原段落。
    """
    return ShortMemoryItem(
        source_type="language_prestate",
        source_layer="language",
        anchor_id=candidate.candidate_index,
        trace_signature=candidate.candidate_signature,
        reappear_count=0,
        last_seen_step=step_index,
        last_event="language_prestate_reappearance",
    )


def update_language_short_memory_from_prestate_candidates(
    state: SystemState,
    language_prestate_candidates: list[LanguagePrestateCandidate],
    step_index: int,
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState, list[LanguagePrestateCandidate], int | OUT: tuple[SystemState, dict]
    
    从 language prestate candidates 更新 language short memory。
    """
    import copy
    
    # PIPELINE_STEP: PREPARE
    # [DATA_FLOW] state.structure_memory.short_memory -> new_short_memory
    new_short_memory = copy.deepcopy(state.structure_memory.short_memory)
    
    new_count = 0
    reused_count = 0
    
    # PIPELINE_STEP: PROCESS CANDIDATES
    for candidate in language_prestate_candidates:
        # [DATA_FLOW] candidate -> key
        key = build_language_short_memory_key(candidate)
        
        if key not in new_short_memory:
            # PIPELINE_STEP: WRITE NEW ITEM
            # [DATA_FLOW] candidate, step_index -> item -> new_short_memory[key]
            item = build_language_short_memory_item(candidate, step_index)
            new_short_memory[key] = item
            new_count += 1
        else:
            # PIPELINE_STEP: UPDATE EXISTING ITEM
            existing_item = new_short_memory[key]
            # [DATA_FLOW] existing_item, step_index -> updated_item -> new_short_memory[key]
            updated_item = ShortMemoryItem(
                source_type=existing_item.source_type,
                source_layer=existing_item.source_layer,
                anchor_id=existing_item.anchor_id,
                trace_signature=existing_item.trace_signature,
                reappear_count=existing_item.reappear_count + 1,
                last_seen_step=step_index,
                last_event="language_prestate_reappearance",
            )
            new_short_memory[key] = updated_item
            reused_count += 1
    
    # PIPELINE_STEP: COMPUTE SUMMARY
    # [DATA_FLOW] new_short_memory, language_prestate_candidates -> summary metrics
    language_short_memory_count = len(new_short_memory)
    language_short_memory_candidate_count = len(language_prestate_candidates)
    
    # [DATA_FLOW] new_short_memory -> language_short_memory_reappear_total_count
    language_short_memory_reappear_total_count = sum(
        item.reappear_count for item in new_short_memory.values()
        if hasattr(item, 'source_layer') and item.source_layer == "language"
    )
    
    # [DATA_FLOW] new_short_memory -> language_short_memory_raw_text_leak_count
    language_short_memory_raw_text_leak_count = count_language_short_memory_raw_text_leak(new_short_memory)
    
    # [DATA_FLOW] metrics -> language_short_memory_ready_flag
    language_short_memory_ready_flag = (
        language_short_memory_candidate_count > 0
        and language_short_memory_count > 0
        and reused_count > 0
        and language_short_memory_reappear_total_count > 0
        and language_short_memory_raw_text_leak_count == 0
    )
    
    # PIPELINE_STEP: RETURN NEW STATE
    # [DATA_FLOW] new_short_memory, state -> new_structure_memory -> new_state
    new_structure_memory = StructureMemoryState(
        short_memory=new_short_memory,
        slow_memory=state.structure_memory.slow_memory,
        family_registry=state.structure_memory.family_registry,
        attractor_prestate_registry=state.structure_memory.attractor_prestate_registry,
        current_cycle_index=state.structure_memory.current_cycle_index,
    )
    
    new_state = SystemState(
        units=state.units,
        memory=state.memory,
        phase=state.phase,
        hierarchy=state.hierarchy,
        structure_memory=new_structure_memory,
        frame_memory=state.frame_memory,
        semantic_memory=state.semantic_memory,
        expansion_memory=state.expansion_memory,
        feedback_memory=state.feedback_memory,
        step_index=state.step_index,
    )
    
    summary = {
        "language_short_memory_candidate_count": language_short_memory_candidate_count,
        "language_short_memory_count": language_short_memory_count,
        "language_short_memory_new_count": new_count,
        "language_short_memory_reused_count": reused_count,
        "language_short_memory_reappear_total_count": language_short_memory_reappear_total_count,
        "language_short_memory_raw_text_leak_count": language_short_memory_raw_text_leak_count,
        "language_short_memory_ready_flag": language_short_memory_ready_flag,
    }
    
    return new_state, summary


def count_language_short_memory_raw_text_leak(short_memory: dict) -> int:
    """
    检查 language short memory item 中不应出现 raw_text / normalized_text 字段。
    
    对 source_layer == "language" 的 ShortMemoryItem 做检查。
    如果 hasattr(item, "raw_text") 或 hasattr(item, "normalized_text")，计数 +1。
    正常应为 0。
    """
    leak_count = 0
    for item in short_memory.values():
        if hasattr(item, 'source_layer') and item.source_layer == "language":
            if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
                leak_count += 1
    return leak_count


# ============================================================
# N12.2 Language Family Helpers
# ============================================================

def build_language_family_key(item: ShortMemoryItem) -> tuple:
    """
    构造 language family key。
    """
    return (
        item.source_type,
        item.source_layer,
        item.trace_signature,
        item.last_event,
    )


def build_language_family_item_from_short_memory_item(
    item: ShortMemoryItem,
) -> FamilyMemoryItem:
    """
    将 ShortMemoryItem 转换为 FamilyMemoryItem。
    """
    return FamilyMemoryItem(
        family_key=build_language_family_key(item),
        source_type=item.source_type,
        source_layer=item.source_layer,
        trace_signature=item.trace_signature,
        last_event=item.last_event,
        evidence_count=1,
        total_reappear_count=item.reappear_count,
        anchor_ids=(item.anchor_id,),
        last_seen_step=item.last_seen_step,
    )


def collect_language_family_candidates_from_short_memory(
    short_memory: dict,
) -> list[FamilyMemoryItem]:
    """
    从 short_memory 收集 language family candidates。
    
    只处理：
    - item.source_layer == "language"
    - item.source_type == "language_prestate"
    """
    candidates = []
    for item in short_memory.values():
        if (hasattr(item, 'source_layer') and item.source_layer == "language" and
            hasattr(item, 'source_type') and item.source_type == "language_prestate"):
            candidate = build_language_family_item_from_short_memory_item(item)
            candidates.append(candidate)
    return candidates


def update_language_family_registry_from_candidates(
    state: SystemState,
    language_family_candidates: list[FamilyMemoryItem],
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState, list[FamilyMemoryItem] | OUT: tuple[SystemState, dict]
    
    从 language family candidates 更新 family_registry。
    """
    import copy
    
    # PIPELINE_STEP: PREPARE
    # [DATA_FLOW] state.structure_memory.family_registry -> new_family_registry
    new_family_registry = copy.deepcopy(state.structure_memory.family_registry)
    
    new_count = 0
    reused_count = 0
    
    # PIPELINE_STEP: PROCESS CANDIDATES
    for candidate in language_family_candidates:
        key = candidate.family_key
        
        if key not in new_family_registry:
            # PIPELINE_STEP: WRITE NEW ITEM
            # [DATA_FLOW] candidate -> new_family_registry[key]
            new_family_registry[key] = candidate
            new_count += 1
        else:
            # PIPELINE_STEP: UPDATE EXISTING ITEM
            existing_item = new_family_registry[key]
            # [DATA_FLOW] existing_item, candidate -> merged_anchor_ids -> updated_item
            merged_anchor_ids = tuple(sorted(set(existing_item.anchor_ids + candidate.anchor_ids)))
            updated_item = FamilyMemoryItem(
                family_key=existing_item.family_key,
                source_type=existing_item.source_type,
                source_layer=existing_item.source_layer,
                trace_signature=existing_item.trace_signature,
                last_event=existing_item.last_event,
                evidence_count=existing_item.evidence_count + candidate.evidence_count,
                total_reappear_count=existing_item.total_reappear_count + candidate.total_reappear_count,
                anchor_ids=merged_anchor_ids,
                last_seen_step=max(existing_item.last_seen_step, candidate.last_seen_step),
            )
            new_family_registry[key] = updated_item
            reused_count += 1
    
    # PIPELINE_STEP: COMPUTE SUMMARY
    # [DATA_FLOW] new_family_registry -> metrics
    global_family_count = len(new_family_registry)
    language_family_count = sum(
        1 for item in new_family_registry.values()
        if hasattr(item, "source_layer") and item.source_layer == "language"
    )
    language_family_candidate_count = len(language_family_candidates)
    
    # [DATA_FLOW] new_family_registry -> language_family_total_evidence_count
    language_family_total_evidence_count = sum(
        item.evidence_count for item in new_family_registry.values()
        if hasattr(item, 'source_layer') and item.source_layer == "language"
    )
    language_family_total_reappear_count = sum(
        item.total_reappear_count for item in new_family_registry.values()
        if hasattr(item, 'source_layer') and item.source_layer == "language"
    )
    
    # [DATA_FLOW] new_family_registry -> language_family_anchor_diversity_max
    language_family_anchor_diversity_max = max(
        (len(item.anchor_ids) for item in new_family_registry.values()
         if hasattr(item, 'source_layer') and item.source_layer == "language"),
        default=0
    )
    
    # [DATA_FLOW] new_family_registry -> language_family_raw_text_leak_count
    language_family_raw_text_leak_count = count_language_family_raw_text_leak(new_family_registry)
    
    # [DATA_FLOW] metrics -> language_family_ready_flag
    language_family_ready_flag = (
        language_family_candidate_count > 0
        and language_family_count > 0
        and reused_count > 0
        and language_family_total_evidence_count > 0
        and language_family_total_reappear_count > 0
        and language_family_raw_text_leak_count == 0
    )
    
    # PIPELINE_STEP: RETURN NEW STATE
    # [DATA_FLOW] new_family_registry, state -> new_structure_memory -> new_state
    new_structure_memory = StructureMemoryState(
        short_memory=state.structure_memory.short_memory,
        slow_memory=state.structure_memory.slow_memory,
        family_registry=new_family_registry,
        attractor_prestate_registry=state.structure_memory.attractor_prestate_registry,
        current_cycle_index=state.structure_memory.current_cycle_index,
    )
    
    new_state = SystemState(
        units=state.units,
        memory=state.memory,
        phase=state.phase,
        hierarchy=state.hierarchy,
        structure_memory=new_structure_memory,
        frame_memory=state.frame_memory,
        semantic_memory=state.semantic_memory,
        expansion_memory=state.expansion_memory,
        feedback_memory=state.feedback_memory,
        step_index=state.step_index,
    )
    
    summary = {
        "language_family_candidate_count": language_family_candidate_count,
        "language_family_count": language_family_count,
        "global_family_count": global_family_count,
        "language_family_new_count": new_count,
        "language_family_reused_count": reused_count,
        "language_family_total_evidence_count": language_family_total_evidence_count,
        "language_family_total_reappear_count": language_family_total_reappear_count,
        "language_family_anchor_diversity_max": language_family_anchor_diversity_max,
        "language_family_raw_text_leak_count": language_family_raw_text_leak_count,
        "language_family_ready_flag": language_family_ready_flag,
    }
    
    return new_state, summary


def count_language_family_raw_text_leak(family_registry: dict) -> int:
    """
    检查 source_layer == "language" 的 FamilyMemoryItem。
    
    如果 hasattr(item, "raw_text") 或 hasattr(item, "normalized_text")，计数 +1。
    """
    leak_count = 0
    for item in family_registry.values():
        if hasattr(item, 'source_layer') and item.source_layer == "language":
            if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
                leak_count += 1
    return leak_count


# ============================================================
# N12.3 Language Slow Memory Helpers
# ============================================================

def build_language_slow_key(item: FamilyMemoryItem) -> tuple:
    """
    构造 language slow key。
    """
    return (
        item.source_type,
        item.source_layer,
        item.trace_signature,
        item.last_event,
    )


def build_language_slow_memory_item_from_family_item(
    item: FamilyMemoryItem,
    cycle_index: int,
) -> SlowMemoryItem:
    """
    将 FamilyMemoryItem 转换为 SlowMemoryItem。
    """
    return SlowMemoryItem(
        slow_key=build_language_slow_key(item),
        source_family_key=item.family_key,
        source_type=item.source_type,
        source_layer=item.source_layer,
        trace_signature=item.trace_signature,
        last_event=item.last_event,
        evidence_count=item.evidence_count,
        anchor_ids=item.anchor_ids,
        source_quality="language_repeated",
        first_seen_cycle=cycle_index,
        last_seen_cycle=cycle_index,
        cycle_hits=1,
    )


def collect_language_slow_memory_candidates_from_family_registry(
    family_registry: dict,
    cycle_index: int,
) -> list[SlowMemoryItem]:
    """
    从 family_registry 收集 language slow memory candidates。
    
    只处理：
    - item.source_layer == "language"
    - item.source_type == "language_prestate"
    - item.evidence_count >= 2
    - item.total_reappear_count >= 2
    """
    candidates = []
    for item in family_registry.values():
        if (hasattr(item, 'source_layer') and item.source_layer == "language" and
            hasattr(item, 'source_type') and item.source_type == "language_prestate" and
            hasattr(item, 'evidence_count') and item.evidence_count >= 2 and
            hasattr(item, 'total_reappear_count') and item.total_reappear_count >= 2):
            candidate = build_language_slow_memory_item_from_family_item(item, cycle_index)
            candidates.append(candidate)
    return candidates


def update_language_slow_memory_from_candidates(
    state: SystemState,
    language_slow_candidates: list[SlowMemoryItem],
    cycle_index: int,
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState, list[SlowMemoryItem], int | OUT: tuple[SystemState, dict]
    
    从 language slow memory candidates 更新 slow_memory。
    """
    import copy
    
    # PIPELINE_STEP: PREPARE
    # [DATA_FLOW] state.structure_memory.slow_memory -> new_slow_memory
    new_slow_memory = copy.deepcopy(state.structure_memory.slow_memory)
    
    new_count = 0
    reused_count = 0
    
    # PIPELINE_STEP: PROCESS CANDIDATES
    for candidate in language_slow_candidates:
        key = candidate.slow_key
        
        if key not in new_slow_memory:
            # PIPELINE_STEP: WRITE NEW ITEM
            # [DATA_FLOW] candidate -> new_slow_memory[key]
            new_slow_memory[key] = candidate
            new_count += 1
        else:
            # PIPELINE_STEP: UPDATE EXISTING ITEM
            existing_item = new_slow_memory[key]
            # [DATA_FLOW] existing_item, candidate, cycle_index -> updated_item
            merged_anchor_ids = tuple(sorted(set(existing_item.anchor_ids + candidate.anchor_ids)))
            updated_item = SlowMemoryItem(
                slow_key=existing_item.slow_key,
                source_family_key=existing_item.source_family_key,
                source_type=existing_item.source_type,
                source_layer=existing_item.source_layer,
                trace_signature=existing_item.trace_signature,
                last_event=existing_item.last_event,
                evidence_count=existing_item.evidence_count + candidate.evidence_count,
                anchor_ids=merged_anchor_ids,
                source_quality=existing_item.source_quality,
                first_seen_cycle=min(existing_item.first_seen_cycle, candidate.first_seen_cycle),
                last_seen_cycle=max(existing_item.last_seen_cycle, cycle_index),
                cycle_hits=existing_item.cycle_hits + 1,
            )
            new_slow_memory[key] = updated_item
            reused_count += 1
    
    # PIPELINE_STEP: COMPUTE SUMMARY
    # [DATA_FLOW] new_slow_memory -> language_items (filtered)
    language_items = [
        item for item in new_slow_memory.values()
        if hasattr(item, 'source_layer') and item.source_layer == "language"
    ]
    
    language_slow_memory_count = len(language_items)
    language_slow_memory_candidate_count = len(language_slow_candidates)
    
    # [DATA_FLOW] language_items -> metrics
    language_slow_memory_total_evidence_count = sum(
        item.evidence_count for item in language_items
    )
    language_slow_memory_total_cycle_hits = sum(
        item.cycle_hits for item in language_items
    )
    
    language_slow_memory_reappeared_count = sum(
        1 for item in language_items if item.cycle_hits > 1
    )
    
    language_slow_memory_max_cycle_span = max(
        (item.last_seen_cycle - item.first_seen_cycle for item in language_items),
        default=0
    )
    
    language_slow_memory_source_quality_count = sum(
        1 for item in language_items if hasattr(item, 'source_quality') and item.source_quality
    )
    
    language_slow_memory_anchor_diversity_max = max(
        (len(item.anchor_ids) for item in language_items),
        default=0
    )
    
    # [DATA_FLOW] new_slow_memory -> language_slow_memory_raw_text_leak_count
    language_slow_memory_raw_text_leak_count = count_language_slow_memory_raw_text_leak(new_slow_memory)
    
    # [DATA_FLOW] metrics -> language_slow_memory_ready_flag
    language_slow_memory_ready_flag = (
        language_slow_memory_candidate_count > 0
        and language_slow_memory_count > 0
        and reused_count > 0
        and language_slow_memory_total_cycle_hits > 0
        and language_slow_memory_reappeared_count > 0
        and language_slow_memory_max_cycle_span > 0
        and language_slow_memory_raw_text_leak_count == 0
    )
    
    # PIPELINE_STEP: RETURN NEW STATE
    # [DATA_FLOW] new_slow_memory, state -> new_structure_memory -> new_state
    new_structure_memory = StructureMemoryState(
        short_memory=state.structure_memory.short_memory,
        slow_memory=new_slow_memory,
        family_registry=state.structure_memory.family_registry,
        attractor_prestate_registry=state.structure_memory.attractor_prestate_registry,
        current_cycle_index=state.structure_memory.current_cycle_index,
    )
    
    new_state = SystemState(
        units=state.units,
        memory=state.memory,
        phase=state.phase,
        hierarchy=state.hierarchy,
        structure_memory=new_structure_memory,
        frame_memory=state.frame_memory,
        semantic_memory=state.semantic_memory,
        expansion_memory=state.expansion_memory,
        feedback_memory=state.feedback_memory,
        step_index=state.step_index,
    )
    
    summary = {
        "language_slow_memory_candidate_count": language_slow_memory_candidate_count,
        "language_slow_memory_count": language_slow_memory_count,
        "language_slow_memory_new_count": new_count,
        "language_slow_memory_reused_count": reused_count,
        "language_slow_memory_total_evidence_count": language_slow_memory_total_evidence_count,
        "language_slow_memory_total_cycle_hits": language_slow_memory_total_cycle_hits,
        "language_slow_memory_reappeared_count": language_slow_memory_reappeared_count,
        "language_slow_memory_max_cycle_span": language_slow_memory_max_cycle_span,
        "language_slow_memory_source_quality_count": language_slow_memory_source_quality_count,
        "language_slow_memory_anchor_diversity_max": language_slow_memory_anchor_diversity_max,
        "language_slow_memory_raw_text_leak_count": language_slow_memory_raw_text_leak_count,
        "language_slow_memory_ready_flag": language_slow_memory_ready_flag,
    }
    
    return new_state, summary


def count_language_slow_memory_raw_text_leak(slow_memory: dict) -> int:
    """
    检查 source_layer == "language" 的 SlowMemoryItem。
    
    如果 hasattr(item, "raw_text") 或 hasattr(item, "normalized_text")，计数 +1。
    """
    leak_count = 0
    for item in slow_memory.values():
        if hasattr(item, 'source_layer') and item.source_layer == "language":
            if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
                leak_count += 1
    return leak_count


# ============================================================
# N12.4 Language Attractor Prestate Helpers
# ============================================================

def build_language_attractor_prestate_key(item: SlowMemoryItem) -> tuple:
    """
    构造 language attractor prestate key。
    """
    return (
        "language",
        item.trace_signature,
    )


def build_language_attractor_prestate_item_from_slow_memory_item(
    item: SlowMemoryItem,
) -> AttractorPrestateItem:
    """
    将 SlowMemoryItem 转换为 AttractorPrestateItem。
    """
    return AttractorPrestateItem(
        prestate_key=build_language_attractor_prestate_key(item),
        source_layer="language",
        trace_signature=item.trace_signature,
        evidence_count=item.evidence_count,
        cycle_hits=item.cycle_hits,
        source_quality_set=(item.source_quality,),
        source_event_set=(item.last_event,),
        source_slow_keys=(item.slow_key,),
        anchor_ids=item.anchor_ids,
        first_seen_cycle=item.first_seen_cycle,
        last_seen_cycle=item.last_seen_cycle,
    )


def collect_language_attractor_prestate_candidates_from_slow_memory(
    slow_memory: dict,
) -> list[AttractorPrestateItem]:
    """
    从 slow_memory 收集 language attractor prestate candidates。
    
    只处理：
    - item.source_layer == "language"
    - item.source_type == "language_prestate"
    - item.source_quality == "language_repeated"
    - item.evidence_count >= 2
    - item.cycle_hits >= 2
    - item.last_seen_cycle > item.first_seen_cycle
    """
    candidates = []
    for item in slow_memory.values():
        if (hasattr(item, 'source_layer') and item.source_layer == "language" and
            hasattr(item, 'source_type') and item.source_type == "language_prestate" and
            hasattr(item, 'source_quality') and item.source_quality == "language_repeated" and
            hasattr(item, 'evidence_count') and item.evidence_count >= 2 and
            hasattr(item, 'cycle_hits') and item.cycle_hits >= 2 and
            hasattr(item, 'last_seen_cycle') and hasattr(item, 'first_seen_cycle') and
            item.last_seen_cycle > item.first_seen_cycle):
            candidate = build_language_attractor_prestate_item_from_slow_memory_item(item)
            candidates.append(candidate)
    return candidates


def update_language_attractor_prestate_registry_from_candidates(
    state: SystemState,
    language_attractor_prestate_candidates: list[AttractorPrestateItem],
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState, list[AttractorPrestateItem] | OUT: tuple[SystemState, dict]
    
    从 language attractor prestate candidates 更新 attractor_prestate_registry。
    """
    import copy
    
    # PIPELINE_STEP: PREPARE
    # [DATA_FLOW] state.structure_memory.attractor_prestate_registry -> new_attractor_prestate_registry
    new_attractor_prestate_registry = copy.deepcopy(state.structure_memory.attractor_prestate_registry)
    
    new_count = 0
    reused_count = 0
    
    # PIPELINE_STEP: PROCESS CANDIDATES
    for candidate in language_attractor_prestate_candidates:
        key = candidate.prestate_key
        
        if key not in new_attractor_prestate_registry:
            # PIPELINE_STEP: WRITE NEW ITEM
            # [DATA_FLOW] candidate -> new_attractor_prestate_registry[key]
            new_attractor_prestate_registry[key] = candidate
            new_count += 1
        else:
            # PIPELINE_STEP: UPDATE EXISTING ITEM
            existing_item = new_attractor_prestate_registry[key]
            # [DATA_FLOW] existing_item, candidate -> merged_sets -> updated_item
            merged_source_quality_set = tuple(sorted(set(existing_item.source_quality_set + candidate.source_quality_set)))
            merged_source_event_set = tuple(sorted(set(existing_item.source_event_set + candidate.source_event_set)))
            merged_source_slow_keys = tuple(sorted(set(existing_item.source_slow_keys + candidate.source_slow_keys)))
            merged_anchor_ids = tuple(sorted(set(existing_item.anchor_ids + candidate.anchor_ids)))
            updated_item = AttractorPrestateItem(
                prestate_key=existing_item.prestate_key,
                source_layer=existing_item.source_layer,
                trace_signature=existing_item.trace_signature,
                evidence_count=max(existing_item.evidence_count, candidate.evidence_count),
                cycle_hits=max(existing_item.cycle_hits, candidate.cycle_hits),
                source_quality_set=merged_source_quality_set,
                source_event_set=merged_source_event_set,
                source_slow_keys=merged_source_slow_keys,
                anchor_ids=merged_anchor_ids,
                first_seen_cycle=min(existing_item.first_seen_cycle, candidate.first_seen_cycle),
                last_seen_cycle=max(existing_item.last_seen_cycle, candidate.last_seen_cycle),
            )
            new_attractor_prestate_registry[key] = updated_item
            reused_count += 1
    
    # PIPELINE_STEP: COMPUTE SUMMARY
    # [DATA_FLOW] new_attractor_prestate_registry -> language_items (filtered)
    language_items = [
        item for item in new_attractor_prestate_registry.values()
        if hasattr(item, 'source_layer') and item.source_layer == "language"
    ]
    
    language_attractor_prestate_count = len(language_items)
    language_attractor_prestate_candidate_count = len(language_attractor_prestate_candidates)
    
    # [DATA_FLOW] language_items -> metrics
    language_attractor_prestate_total_evidence_count = sum(
        item.evidence_count for item in language_items
    )
    language_attractor_prestate_total_cycle_hits = sum(
        item.cycle_hits for item in language_items
    )
    
    language_attractor_prestate_source_slow_key_count = sum(
        len(item.source_slow_keys) for item in language_items
    )
    
    language_attractor_prestate_source_quality_count = sum(
        1 for item in language_items if hasattr(item, 'source_quality_set') and item.source_quality_set
    )
    
    language_attractor_prestate_event_diversity_max = max(
        (len(item.source_event_set) for item in language_items),
        default=0
    )
    
    language_attractor_prestate_anchor_diversity_max = max(
        (len(item.anchor_ids) for item in language_items),
        default=0
    )
    
    language_attractor_prestate_cycle_span_max = max(
        (item.last_seen_cycle - item.first_seen_cycle for item in language_items),
        default=0
    )
    
    # [DATA_FLOW] new_attractor_prestate_registry -> language_attractor_prestate_raw_text_leak_count
    language_attractor_prestate_raw_text_leak_count = count_language_attractor_prestate_raw_text_leak(new_attractor_prestate_registry)
    
    # [DATA_FLOW] metrics -> language_attractor_prestate_ready_flag
    language_attractor_prestate_ready_flag = (
        language_attractor_prestate_candidate_count > 0
        and language_attractor_prestate_count > 0
        and reused_count > 0
        and language_attractor_prestate_total_evidence_count > 0
        and language_attractor_prestate_total_cycle_hits > 0
        and language_attractor_prestate_source_slow_key_count > 0
        and language_attractor_prestate_cycle_span_max > 0
        and language_attractor_prestate_raw_text_leak_count == 0
    )
    
    # PIPELINE_STEP: RETURN NEW STATE
    # [DATA_FLOW] new_attractor_prestate_registry, state -> new_structure_memory -> new_state
    new_structure_memory = StructureMemoryState(
        short_memory=state.structure_memory.short_memory,
        slow_memory=state.structure_memory.slow_memory,
        family_registry=state.structure_memory.family_registry,
        attractor_prestate_registry=new_attractor_prestate_registry,
        current_cycle_index=state.structure_memory.current_cycle_index,
    )
    
    new_state = SystemState(
        units=state.units,
        memory=state.memory,
        phase=state.phase,
        hierarchy=state.hierarchy,
        structure_memory=new_structure_memory,
        frame_memory=state.frame_memory,
        semantic_memory=state.semantic_memory,
        expansion_memory=state.expansion_memory,
        feedback_memory=state.feedback_memory,
        step_index=state.step_index,
    )
    
    summary = {
        "language_attractor_prestate_candidate_count": language_attractor_prestate_candidate_count,
        "language_attractor_prestate_count": language_attractor_prestate_count,
        "language_attractor_prestate_new_count": new_count,
        "language_attractor_prestate_reused_count": reused_count,
        "language_attractor_prestate_total_evidence_count": language_attractor_prestate_total_evidence_count,
        "language_attractor_prestate_total_cycle_hits": language_attractor_prestate_total_cycle_hits,
        "language_attractor_prestate_source_slow_key_count": language_attractor_prestate_source_slow_key_count,
        "language_attractor_prestate_source_quality_count": language_attractor_prestate_source_quality_count,
        "language_attractor_prestate_event_diversity_max": language_attractor_prestate_event_diversity_max,
        "language_attractor_prestate_anchor_diversity_max": language_attractor_prestate_anchor_diversity_max,
        "language_attractor_prestate_cycle_span_max": language_attractor_prestate_cycle_span_max,
        "language_attractor_prestate_raw_text_leak_count": language_attractor_prestate_raw_text_leak_count,
        "language_attractor_prestate_ready_flag": language_attractor_prestate_ready_flag,
    }
    
    return new_state, summary


def count_language_attractor_prestate_raw_text_leak(attractor_prestate_registry: dict) -> int:
    """
    检查 source_layer == "language" 的 AttractorPrestateItem。
    
    如果 hasattr(item, "raw_text") 或 hasattr(item, "normalized_text")，计数 +1。
    """
    leak_count = 0
    for item in attractor_prestate_registry.values():
        if hasattr(item, 'source_layer') and item.source_layer == "language":
            if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
                leak_count += 1
    return leak_count


def count_language_short_memory_items(state: SystemState) -> int:
    return sum(1 for item in state.structure_memory.short_memory.values() if getattr(item, 'source_layer', None) == "language")

def count_language_family_items(state: SystemState) -> int:
    return sum(1 for item in state.structure_memory.family_registry.values() if getattr(item, 'source_layer', None) == "language")

def count_language_slow_memory_items(state: SystemState) -> int:
    return sum(1 for item in state.structure_memory.slow_memory.values() if getattr(item, 'source_layer', None) == "language")

def count_language_attractor_prestate_items(state: SystemState) -> int:
    return sum(1 for item in state.structure_memory.attractor_prestate_registry.values() if getattr(item, 'source_layer', None) == "language")


def bucket_language_child_count(child_count: int) -> str:
    if child_count == 0:
        return "empty"
    elif child_count <= 8:
        return "small"
    elif child_count <= 32:
        return "medium"
    else:
        return "large"


def build_stable_language_structure_key(candidate: LanguagePrestateCandidate) -> tuple:
    return (
        "language_stable",
        candidate.candidate_type,
        candidate.source_bundle_type,
        candidate.parent_frame_type,
        tuple(sorted(set(candidate.child_frame_types))),
        bucket_language_child_count(len(candidate.child_frame_types)),
    )


def build_stable_language_structure_item(
    candidate: LanguagePrestateCandidate,
    source_tag: str,
    sample_index: int,
) -> StableLanguageStructureItem:
    return StableLanguageStructureItem(
        stable_key=build_stable_language_structure_key(candidate),
        candidate_type=candidate.candidate_type,
        source_bundle_type=candidate.source_bundle_type,
        parent_frame_type=candidate.parent_frame_type,
        child_frame_type_set=tuple(sorted(set(candidate.child_frame_types))),
        child_count_bucket=bucket_language_child_count(len(candidate.child_frame_types)),
        member_count=1,
        source_tags=(source_tag,),
        source_candidate_signatures=(candidate.candidate_signature,),
        first_seen_sample_index=sample_index,
        last_seen_sample_index=sample_index,
    )


def update_stable_language_structure_registry_from_candidates(
    stable_registry: dict,
    language_prestate_candidates: list[LanguagePrestateCandidate],
    source_tag: str,
    sample_index: int,
) -> tuple[dict, dict]:
    new_registry = dict(stable_registry)
    new_count = 0
    reused_count = 0
    cross_sample_reused_count = 0
    
    for candidate in language_prestate_candidates:
        key = build_stable_language_structure_key(candidate)
        
        if key not in new_registry:
            new_registry[key] = build_stable_language_structure_item(candidate, source_tag, sample_index)
            new_count += 1
        else:
            existing = new_registry[key]
            is_cross_sample_reuse = source_tag not in existing.source_tags
            
            merged_source_tags = tuple(sorted(set(existing.source_tags + (source_tag,))))
            merged_sigs = tuple(sorted(set(existing.source_candidate_signatures + (candidate.candidate_signature,))))
            
            updated_item = StableLanguageStructureItem(
                stable_key=existing.stable_key,
                candidate_type=existing.candidate_type,
                source_bundle_type=existing.source_bundle_type,
                parent_frame_type=existing.parent_frame_type,
                child_frame_type_set=existing.child_frame_type_set,
                child_count_bucket=existing.child_count_bucket,
                member_count=existing.member_count + 1,
                source_tags=merged_source_tags,
                source_candidate_signatures=merged_sigs,
                first_seen_sample_index=min(existing.first_seen_sample_index, sample_index),
                last_seen_sample_index=max(existing.last_seen_sample_index, sample_index),
            )
            new_registry[key] = updated_item
            reused_count += 1
            if is_cross_sample_reuse:
                cross_sample_reused_count += 1
    
    summary = {
        "stable_language_sample_prestate_candidate_count": len(language_prestate_candidates),
        "stable_language_signature_new_count": new_count,
        "stable_language_signature_reused_count": reused_count,
        "stable_language_cross_sample_reused_count": cross_sample_reused_count,
    }
    
    return new_registry, summary


def count_stable_language_raw_text_leak(stable_registry: dict) -> int:
    leak_count = 0
    for item in stable_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            leak_count += 1
    return leak_count


def build_language_prestate_candidates_from_inputs(
    raw_text: str,
    word_candidates: list[str],
    source_tag: str,
) -> list[LanguagePrestateCandidate]:
    language_occurrences, _ = build_language_occurrences_from_sample(
        raw_text=raw_text,
        word_candidates=word_candidates,
        source_tag=source_tag,
    )
    
    language_hierarchy_edges, _ = build_language_hierarchy_edges_from_occurrences(
        occurrences=language_occurrences,
        source_tag=source_tag,
    )
    
    n11_result = run_n11_language_bridge_pipeline(
        language_occurrences=language_occurrences,
        language_hierarchy_edges=language_hierarchy_edges,
    )
    
    return n11_result["language_prestate_candidates"]


# ========================================================================
# EDIT ZONE: N12.5 CONTROLLED CORPUS REPLAY HELPERS
# ========================================================================

def run_language_sample_memory_replay(
    state: SystemState,
    raw_text: str,
    word_candidates: list[str],
    source_tag: str,
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState, str, list[str], str | OUT: tuple[SystemState, dict]
    
    单样本 N10→N12.4 memory replay。
    """
    # PIPELINE_STEP: BUILD N10/N11 LANGUAGE DOMAIN
    # [DATA_FLOW] raw_text, word_candidates, source_tag -> language_prestate_candidates
    
    # 1. Build language frames
    language_frames, _ = build_language_frames_from_sample(
        raw_text=raw_text,
        word_candidates=word_candidates,
        source_tag=source_tag,
    )
    
    # 2. Build language occurrences
    language_occurrences, _ = build_language_occurrences_from_sample(
        raw_text=raw_text,
        word_candidates=word_candidates,
        source_tag=source_tag,
    )
    
    # 3. Build language hierarchy edges
    language_hierarchy_edges, _ = build_language_hierarchy_edges_from_occurrences(
        occurrences=language_occurrences,
        source_tag=source_tag,
    )
    
    # 4. Reuse N11 bridge pipeline (exposure -> trace -> bundle -> prestate)
    n11_result = run_n11_language_bridge_pipeline(
        language_occurrences=language_occurrences,
        language_hierarchy_edges=language_hierarchy_edges,
    )
    
    language_prestate_candidates = n11_result["language_prestate_candidates"]
    
    sample_prestate_candidate_count = len(language_prestate_candidates)
    
    # PIPELINE_STEP: N12.1 SHORT MEMORY REPLAY (2 rounds)
    short_count_before = count_language_short_memory_items(state)
    
    cycle_index_1 = state.structure_memory.current_cycle_index
    cycle_index_2 = cycle_index_1 + 1
    
    # Round 1
    state, _ = update_language_short_memory_from_prestate_candidates(
        state=state,
        language_prestate_candidates=language_prestate_candidates,
        step_index=state.step_index,
    )
    
    # Round 2
    state, short_summary = update_language_short_memory_from_prestate_candidates(
        state=state,
        language_prestate_candidates=language_prestate_candidates,
        step_index=state.step_index + 1,
    )
    
    short_count_after = count_language_short_memory_items(state)
    sample_language_short_memory_new_count = short_count_after - short_count_before
    sample_language_short_memory_reused_count = max(0, sample_prestate_candidate_count - sample_language_short_memory_new_count)
    
    # PIPELINE_STEP: N12.2 FAMILY MEMORY REPLAY (2 rounds)
    family_count_before = count_language_family_items(state)
    
    family_candidates = collect_language_family_candidates_from_short_memory(
        state.structure_memory.short_memory
    )
    
    # Round 1
    state, _ = update_language_family_registry_from_candidates(
        state=state,
        language_family_candidates=family_candidates,
    )
    
    # Round 2
    state, family_summary = update_language_family_registry_from_candidates(
        state=state,
        language_family_candidates=family_candidates,
    )
    
    family_count_after = count_language_family_items(state)
    sample_language_family_new_count = family_count_after - family_count_before
    sample_language_family_reused_count = max(0, sample_prestate_candidate_count - sample_language_family_new_count)
    
    # PIPELINE_STEP: N12.3 SLOW MEMORY REPLAY (2 rounds)
    slow_count_before = count_language_slow_memory_items(state)
    
    # Round 1
    slow_candidates_1 = collect_language_slow_memory_candidates_from_family_registry(
        family_registry=state.structure_memory.family_registry,
        cycle_index=cycle_index_1,
    )
    
    state, _ = update_language_slow_memory_from_candidates(
        state=state,
        language_slow_candidates=slow_candidates_1,
        cycle_index=cycle_index_1,
    )
    
    # Round 2
    slow_candidates_2 = collect_language_slow_memory_candidates_from_family_registry(
        family_registry=state.structure_memory.family_registry,
        cycle_index=cycle_index_2,
    )
    
    state, slow_summary = update_language_slow_memory_from_candidates(
        state=state,
        language_slow_candidates=slow_candidates_2,
        cycle_index=cycle_index_2,
    )
    
    slow_count_after = count_language_slow_memory_items(state)
    sample_language_slow_memory_new_count = slow_count_after - slow_count_before
    sample_language_slow_memory_reused_count = max(0, sample_prestate_candidate_count - sample_language_slow_memory_new_count)
    
    # PIPELINE_STEP: N12.4 ATTRACTOR PRESTATE REPLAY (2 rounds)
    attractor_count_before = count_language_attractor_prestate_items(state)
    
    attractor_candidates = collect_language_attractor_prestate_candidates_from_slow_memory(
        state.structure_memory.slow_memory
    )
    
    # Round 1
    state, _ = update_language_attractor_prestate_registry_from_candidates(
        state=state,
        language_attractor_prestate_candidates=attractor_candidates,
    )
    
    # Round 2
    state, attractor_summary = update_language_attractor_prestate_registry_from_candidates(
        state=state,
        language_attractor_prestate_candidates=attractor_candidates,
    )
    
    attractor_count_after = count_language_attractor_prestate_items(state)
    sample_language_attractor_prestate_new_count = attractor_count_after - attractor_count_before
    sample_language_attractor_prestate_reused_count = max(0, sample_prestate_candidate_count - sample_language_attractor_prestate_new_count)
    sample_language_attractor_prestate_count_after = attractor_count_after
    
    # PIPELINE_STEP: COMPUTE SAMPLE SUMMARY
    sample_raw_text_leak_count = (
        short_summary['language_short_memory_raw_text_leak_count']
        + family_summary['language_family_raw_text_leak_count']
        + slow_summary['language_slow_memory_raw_text_leak_count']
        + attractor_summary['language_attractor_prestate_raw_text_leak_count']
    )
    
    summary = {
        "sample_source_tag": source_tag,
        "sample_prestate_candidate_count": sample_prestate_candidate_count,
        "sample_language_short_memory_new_count": sample_language_short_memory_new_count,
        "sample_language_short_memory_reused_count": sample_language_short_memory_reused_count,
        "sample_language_family_new_count": sample_language_family_new_count,
        "sample_language_family_reused_count": sample_language_family_reused_count,
        "sample_language_slow_memory_new_count": sample_language_slow_memory_new_count,
        "sample_language_slow_memory_reused_count": sample_language_slow_memory_reused_count,
        "sample_language_attractor_prestate_new_count": sample_language_attractor_prestate_new_count,
        "sample_language_attractor_prestate_reused_count": sample_language_attractor_prestate_reused_count,
        "sample_language_attractor_prestate_count_after": sample_language_attractor_prestate_count_after,
        "sample_raw_text_leak_count": sample_raw_text_leak_count,
    }
    
    return state, summary


def run_n12_5_controlled_corpus_replay(
    state: SystemState,
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState | OUT: tuple[SystemState, dict]
    
    N12.5 受控语料 replay。
    """
    import os
    
    # PIPELINE_STEP: INITIALIZE
    corpus_sample_count = 0
    corpus_total_prestate_candidate_count = 0
    corpus_language_short_memory_new_count = 0
    corpus_language_short_memory_reused_count = 0
    corpus_language_family_new_count = 0
    corpus_language_family_reused_count = 0
    corpus_language_slow_memory_new_count = 0
    corpus_language_slow_memory_reused_count = 0
    corpus_language_attractor_prestate_new_count = 0
    corpus_language_attractor_prestate_reused_count = 0
    corpus_raw_text_leak_count = 0
    
    attractor_count_initial = sum(
        1 for item in state.structure_memory.attractor_prestate_registry.values()
        if hasattr(item, 'source_layer') and item.source_layer == "language"
    )
    
    # PIPELINE_STEP: PROCESS EACH SAMPLE
    for spec in CONTROLLED_CORPUS_SPECS:
        source_tag, raw_text_path, words_path = spec
        
        # Load sample inputs
        raw_text = load_text_file(raw_text_path)
        word_candidates, _ = load_word_candidates(words_path)
        
        # Replay this sample
        state, sample_summary = run_language_sample_memory_replay(
            state=state,
            raw_text=raw_text,
            word_candidates=word_candidates,
            source_tag=source_tag,
        )
        
        # Accumulate metrics
        corpus_sample_count += 1
        corpus_total_prestate_candidate_count += sample_summary['sample_prestate_candidate_count']
        corpus_language_short_memory_new_count += sample_summary['sample_language_short_memory_new_count']
        corpus_language_short_memory_reused_count += sample_summary['sample_language_short_memory_reused_count']
        corpus_language_family_new_count += sample_summary['sample_language_family_new_count']
        corpus_language_family_reused_count += sample_summary['sample_language_family_reused_count']
        corpus_language_slow_memory_new_count += sample_summary['sample_language_slow_memory_new_count']
        corpus_language_slow_memory_reused_count += sample_summary['sample_language_slow_memory_reused_count']
        corpus_language_attractor_prestate_new_count += sample_summary['sample_language_attractor_prestate_new_count']
        corpus_language_attractor_prestate_reused_count += sample_summary['sample_language_attractor_prestate_reused_count']
        corpus_raw_text_leak_count += sample_summary['sample_raw_text_leak_count']
    
    # PIPELINE_STEP: COMPUTE CORPUS-LEVEL METRICS
    attractor_count_final = sum(
        1 for item in state.structure_memory.attractor_prestate_registry.values()
        if hasattr(item, 'source_layer') and item.source_layer == "language"
    )
    
    corpus_language_attractor_prestate_count = attractor_count_final
    corpus_language_attractor_growth_count = corpus_language_attractor_prestate_new_count
    
    corpus_language_attractor_reuse_ratio = (
        corpus_language_attractor_prestate_reused_count / max(1, corpus_total_prestate_candidate_count)
    )
    
    corpus_language_attractor_growth_ratio = (
        corpus_language_attractor_growth_count / max(1, corpus_total_prestate_candidate_count)
    )
    
    # Compute cycle_span_max and anchor_diversity_max from final state
    language_attractor_items = [
        item for item in state.structure_memory.attractor_prestate_registry.values()
        if hasattr(item, 'source_layer') and item.source_layer == "language"
    ]
    
    corpus_language_attractor_cycle_span_max = max(
        (item.last_seen_cycle - item.first_seen_cycle for item in language_attractor_items),
        default=0
    )
    
    corpus_language_attractor_anchor_diversity_max = max(
        (len(item.anchor_ids) for item in language_attractor_items),
        default=0
    )
    
    # ready_flag
    n12_5_ready_flag = (
        corpus_sample_count >= 3
        and corpus_total_prestate_candidate_count > 0
        and corpus_language_attractor_prestate_reused_count > 0
        and corpus_language_attractor_prestate_count > 0
        and corpus_raw_text_leak_count == 0
    )
    
    summary = {
        "n12_5_ready_flag": n12_5_ready_flag,
        "corpus_sample_count": corpus_sample_count,
        "corpus_total_prestate_candidate_count": corpus_total_prestate_candidate_count,
        "corpus_language_short_memory_new_count": corpus_language_short_memory_new_count,
        "corpus_language_short_memory_reused_count": corpus_language_short_memory_reused_count,
        "corpus_language_family_new_count": corpus_language_family_new_count,
        "corpus_language_family_reused_count": corpus_language_family_reused_count,
        "corpus_language_slow_memory_new_count": corpus_language_slow_memory_new_count,
        "corpus_language_slow_memory_reused_count": corpus_language_slow_memory_reused_count,
        "corpus_language_attractor_prestate_reused_count": corpus_language_attractor_prestate_reused_count,
        "corpus_language_attractor_prestate_count": corpus_language_attractor_prestate_count,
        "corpus_language_attractor_new_count": corpus_language_attractor_prestate_new_count,
        "corpus_language_attractor_reuse_ratio": corpus_language_attractor_reuse_ratio,
        "corpus_language_attractor_growth_count": corpus_language_attractor_growth_count,
        "corpus_language_attractor_growth_ratio": corpus_language_attractor_growth_ratio,
        "corpus_language_attractor_cycle_span_max": corpus_language_attractor_cycle_span_max,
        "corpus_language_attractor_anchor_diversity_max": corpus_language_attractor_anchor_diversity_max,
        "corpus_raw_text_leak_count": corpus_raw_text_leak_count,
    }
    
    return state, summary


def run_n12_6_controlled_corpus_stable_projection() -> dict:
    """
    [IO] IN: None | OUT: dict
    
    N12.6 稳定结构投影。
    """
    # PIPELINE_STEP: INITIALIZE
    stable_registry = {}
    corpus_sample_count = 0
    stable_language_prestate_candidate_count = 0
    stable_language_signature_new_count = 0
    stable_language_signature_reused_count = 0
    stable_language_cross_sample_reused_count = 0
    
    for sample_index, spec in enumerate(CONTROLLED_CORPUS_SPECS):
        source_tag, raw_text_path, words_path = spec
        
        raw_text = load_text_file(raw_text_path)
        word_candidates, _ = load_word_candidates(words_path)
        
        language_prestate_candidates = build_language_prestate_candidates_from_inputs(
            raw_text=raw_text,
            word_candidates=word_candidates,
            source_tag=source_tag,
        )
        
        stable_registry, sample_stable_summary = update_stable_language_structure_registry_from_candidates(
            stable_registry=stable_registry,
            language_prestate_candidates=language_prestate_candidates,
            source_tag=source_tag,
            sample_index=sample_index,
        )
        
        corpus_sample_count += 1
        stable_language_prestate_candidate_count += sample_stable_summary['stable_language_sample_prestate_candidate_count']
        stable_language_signature_new_count += sample_stable_summary['stable_language_signature_new_count']
        stable_language_signature_reused_count += sample_stable_summary['stable_language_signature_reused_count']
        stable_language_cross_sample_reused_count += sample_stable_summary['stable_language_cross_sample_reused_count']
    
    # PIPELINE_STEP: COMPUTE SUMMARY
    stable_language_signature_count = len(stable_registry)
    
    stable_language_reuse_ratio = (
        stable_language_signature_reused_count / max(1, stable_language_prestate_candidate_count)
    )
    
    stable_language_cross_sample_reuse_ratio = (
        stable_language_cross_sample_reused_count / max(1, stable_language_prestate_candidate_count)
    )
    
    member_counts = [item.member_count for item in stable_registry.values()]
    stable_language_cluster_max_member_count = max(member_counts, default=0)
    stable_language_cluster_avg_member_count = (sum(member_counts) / len(member_counts)) if member_counts else 0.0
    
    sample_counts = [len(item.source_tags) for item in stable_registry.values()]
    stable_language_cluster_max_sample_count = max(sample_counts, default=0)
    
    stable_language_raw_text_leak_count = count_stable_language_raw_text_leak(stable_registry)
    
    stable_language_signature_ready_flag = (
        corpus_sample_count >= 3
        and stable_language_prestate_candidate_count > 0
        and stable_language_signature_count > 0
        and stable_language_cross_sample_reused_count > 0
        and stable_language_cross_sample_reuse_ratio > 0
        and stable_language_raw_text_leak_count == 0
    )
    
    summary = {
        "stable_language_corpus_sample_count": corpus_sample_count,
        "stable_language_prestate_candidate_count": stable_language_prestate_candidate_count,
        "stable_language_signature_count": stable_language_signature_count,
        "stable_language_signature_new_count": stable_language_signature_new_count,
        "stable_language_signature_reused_count": stable_language_signature_reused_count,
        "stable_language_cross_sample_reused_count": stable_language_cross_sample_reused_count,
        "stable_language_reuse_ratio": stable_language_reuse_ratio,
        "stable_language_cross_sample_reuse_ratio": stable_language_cross_sample_reuse_ratio,
        "stable_language_cluster_max_member_count": stable_language_cluster_max_member_count,
        "stable_language_cluster_max_sample_count": stable_language_cluster_max_sample_count,
        "stable_language_cluster_avg_member_count": stable_language_cluster_avg_member_count,
        "stable_language_raw_text_leak_count": stable_language_raw_text_leak_count,
        "stable_language_signature_ready_flag": stable_language_signature_ready_flag,
    }
    
    return {
        "stable_language_structure_registry": stable_registry,
        "n12_6_summary": summary,
    }


# ============================================================
# N13.1 Language Semantic Binding Candidate Helpers
# ============================================================

def build_language_semantic_binding_signature(
    fine_prestate_key: tuple,
    fine_trace_signature: Tuple[int, ...],
    stable_key: tuple,
) -> Tuple[int, ...]:
    """
    [IO] IN: tuple, Tuple[int, ...], tuple | OUT: Tuple[int, ...]
    
    使用 hashlib.sha256 生成稳定哈希，不使用 raw_text / normalized_text。
    """
    import hashlib
    content = str((fine_prestate_key, fine_trace_signature, stable_key)).encode('utf-8')
    hash_obj = hashlib.sha256(content)
    digest = hash_obj.digest()
    # 取前 16 字节转换为 4 个 int
    return tuple(int.from_bytes(digest[i:i+4], 'big') for i in range(0, 16, 4))


def build_language_semantic_candidate_key(
    fine_item: AttractorPrestateItem,
    stable_item: StableLanguageStructureItem,
) -> tuple:
    return (
        "language_semantic_candidate",
        stable_item.stable_key,
        fine_item.prestate_key,
    )


def build_language_semantic_binding_candidate(
    fine_item: AttractorPrestateItem,
    stable_item: StableLanguageStructureItem,
) -> LanguageSemanticBindingCandidate:
    binding_sig = build_language_semantic_binding_signature(
        fine_item.prestate_key,
        fine_item.trace_signature,
        stable_item.stable_key,
    )
    
    return LanguageSemanticBindingCandidate(
        candidate_key=build_language_semantic_candidate_key(fine_item, stable_item),
        fine_prestate_key=fine_item.prestate_key,
        fine_trace_signature=fine_item.trace_signature,
        stable_key=stable_item.stable_key,
        stable_language_key=stable_item.stable_key,
        source_candidate_signature=fine_item.trace_signature,
        candidate_type=stable_item.candidate_type,
        source_bundle_type=stable_item.source_bundle_type,
        parent_frame_type=stable_item.parent_frame_type,
        child_frame_type_set=stable_item.child_frame_type_set,
        child_count_bucket=stable_item.child_count_bucket,
        source_tags=stable_item.source_tags,
        source_sample_count=len(stable_item.source_tags),
        evidence_count=stable_item.member_count,
        binding_signature=binding_sig,
        binding_strength=float(stable_item.member_count),
    )


def count_language_semantic_candidate_raw_text_leak(candidates: list[LanguageSemanticBindingCandidate]) -> int:
    leak_count = 0
    for c in candidates:
        if hasattr(c, 'raw_text') or hasattr(c, 'normalized_text'):
            leak_count += 1
    return leak_count


def collect_language_semantic_binding_candidates(
    state: SystemState,
    stable_language_structure_registry: dict,
) -> tuple[list[LanguageSemanticBindingCandidate], dict]:
    """
    [IO] IN: SystemState, dict | OUT: tuple[list, dict]
    
    双读配对：Fine Attractor Prestate + Stable Language Structure。
    """
    # PIPELINE_STEP: PREPARE INDICES
    fine_items = [
        item for item in state.structure_memory.attractor_prestate_registry.values()
        if getattr(item, 'source_layer', None) == "language"
    ]
    
    stable_items = list(stable_language_structure_registry.values())
    
    signature_to_stable = {}
    for s_item in stable_items:
        for sig in s_item.source_candidate_signatures:
            signature_to_stable.setdefault(sig, []).append(s_item)
    
    # PIPELINE_STEP: MATCHING
    candidates = []
    unmapped_fine_count = 0
    cross_sample_count = 0
    
    for f_item in fine_items:
        matched_stables = signature_to_stable.get(f_item.trace_signature, [])
        if not matched_stables:
            unmapped_fine_count += 1
            continue
        
        for s_item in matched_stables:
            c = build_language_semantic_binding_candidate(f_item, s_item)
            candidates.append(c)
            if len(s_item.source_tags) > 1:
                cross_sample_count += 1
    
    # PIPELINE_STEP: COMPUTE SUMMARY
    mapping_ratio = len(candidates) / max(1, len(fine_items))
    raw_text_leak = count_language_semantic_candidate_raw_text_leak(candidates)
    
    n13_1_ready_flag = (
        len(candidates) > 0
        and len(fine_items) > 0
        and len(stable_items) > 0
        and (len(fine_items) - unmapped_fine_count) > 0
        and mapping_ratio > 0
        and raw_text_leak == 0
    )
    
    summary = {
        "language_semantic_candidate_count": len(candidates),
        "language_semantic_fine_prestate_count": len(fine_items),
        "language_semantic_stable_structure_count": len(stable_items),
        "language_semantic_fine_to_stable_mapped_count": len(fine_items) - unmapped_fine_count,
        "language_semantic_unmapped_fine_count": unmapped_fine_count,
        "language_semantic_mapping_ratio": mapping_ratio,
        "language_semantic_candidate_cross_sample_count": cross_sample_count,
        "language_semantic_raw_text_leak_count": raw_text_leak,
        "n13_1_ready_flag": n13_1_ready_flag,
    }
    
    return candidates, summary


def run_n13_1_language_semantic_candidate_pipeline(
    state: SystemState,
    stable_language_structure_registry: dict,
) -> dict:
    """
    [IO] IN: SystemState, dict | OUT: dict
    """
    language_semantic_candidates, language_semantic_candidate_summary = collect_language_semantic_binding_candidates(
        state=state,
        stable_language_structure_registry=stable_language_structure_registry,
    )
    
    return {
        "language_semantic_candidates": language_semantic_candidates,
        "language_semantic_candidate_summary": language_semantic_candidate_summary,
    }


# ============================================================
# N13.2 Language Semantic Binding Registry Helpers
# ============================================================

def build_language_semantic_binding_key(candidate: LanguageSemanticBindingCandidate) -> tuple:
    return (
        "language_semantic",
        ("fine_stable", candidate.binding_signature),
    )


def build_language_semantic_binding_item_from_candidate(
    candidate: LanguageSemanticBindingCandidate,
    step_index: int,
) -> SemanticBindingItem:
    return SemanticBindingItem(
        semantic_key=build_language_semantic_binding_key(candidate),
        prestate_key=candidate.fine_prestate_key,
        semantic_signature=candidate.binding_signature,
        evidence_count=candidate.evidence_count,
        frame_hit_count=candidate.source_sample_count,
        flow_hit_count=0,
        activation_match_count=1,
        binding_strength=candidate.binding_strength,
        first_seen_step=step_index,
        last_seen_step=step_index,
        source_quality="language_semantic_candidate",
        semantic_label="",
        persistence_span=0,
        flow_support_ratio=0.0,
        activation_density=0.0,
        semantic_stability_score=0.0,
        semantic_stability_level="",
    )


def count_language_semantic_binding_raw_text_leak(semantic_binding_registry: dict) -> int:
    leak_count = 0
    for item in semantic_binding_registry.values():
        if hasattr(item, 'semantic_key') and item.semantic_key[0] == "language_semantic":
            if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
                leak_count += 1
    return leak_count


def update_language_semantic_binding_registry_from_candidates(
    state: SystemState,
    language_semantic_candidates: list[LanguageSemanticBindingCandidate],
    step_index: int,
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState, list, int | OUT: tuple[SystemState, dict]
    
    将 N13.1 候选写入语义绑定注册表。
    """
    # PIPELINE_STEP: PREPARE
    new_semantic_binding_registry = deepcopy(state.semantic_memory.semantic_binding_registry)
    new_count = 0
    reused_count = 0
    with_stable_key_count = 0
    max_source_sample_count = 0
    
    # PIPELINE_STEP: PROCESS CANDIDATES
    for candidate in language_semantic_candidates:
        key = build_language_semantic_binding_key(candidate)
        
        if candidate.stable_key:
            with_stable_key_count += 1
        
        max_source_sample_count = max(max_source_sample_count, candidate.source_sample_count)
        
        if key not in new_semantic_binding_registry:
            new_semantic_binding_registry[key] = build_language_semantic_binding_item_from_candidate(candidate, step_index)
            new_count += 1
        else:
            existing_item = new_semantic_binding_registry[key]
            updated_item = SemanticBindingItem(
                semantic_key=existing_item.semantic_key,
                prestate_key=existing_item.prestate_key,
                semantic_signature=existing_item.semantic_signature,
                evidence_count=max(existing_item.evidence_count, candidate.evidence_count),
                frame_hit_count=max(existing_item.frame_hit_count, candidate.source_sample_count),
                flow_hit_count=existing_item.flow_hit_count,
                activation_match_count=existing_item.activation_match_count + 1,
                binding_strength=max(existing_item.binding_strength, candidate.binding_strength),
                first_seen_step=existing_item.first_seen_step,
                last_seen_step=step_index,
                source_quality=existing_item.source_quality,
                semantic_label=existing_item.semantic_label,
                persistence_span=max(0, step_index - existing_item.first_seen_step),
                flow_support_ratio=existing_item.flow_support_ratio,
                activation_density=existing_item.activation_density,
                semantic_stability_score=existing_item.semantic_stability_score,
                semantic_stability_level=existing_item.semantic_stability_level,
            )
            new_semantic_binding_registry[key] = updated_item
            reused_count += 1
    
    # PIPELINE_STEP: UPDATE STATE
    new_semantic_memory = SemanticMemoryState(
        semantic_binding_registry=new_semantic_binding_registry,
        semantic_attractor_registry=state.semantic_memory.semantic_attractor_registry,
        semantic_export_registry=state.semantic_memory.semantic_export_registry,
    )
    
    new_state = SystemState(
        units=state.units,
        memory=state.memory,
        phase=state.phase,
        hierarchy=state.hierarchy,
        structure_memory=state.structure_memory,
        frame_memory=state.frame_memory,
        semantic_memory=new_semantic_memory,
        expansion_memory=state.expansion_memory,
        feedback_memory=state.feedback_memory,
        step_index=state.step_index,
    )
    
    # PIPELINE_STEP: COMPUTE SUMMARY
    language_semantic_binding_count = sum(
        1 for item in new_semantic_binding_registry.values()
        if hasattr(item, 'semantic_key') and item.semantic_key[0] == "language_semantic"
    )
    
    semantic_label_nonempty_count = sum(
        1 for item in new_semantic_binding_registry.values()
        if hasattr(item, 'semantic_label') and item.semantic_label
    )
    
    raw_text_leak = count_language_semantic_binding_raw_text_leak(new_semantic_binding_registry)
    
    n13_2_ready_flag = (
        len(language_semantic_candidates) > 0
        and language_semantic_binding_count > 0
        and with_stable_key_count > 0
        and raw_text_leak == 0
        and semantic_label_nonempty_count == 0
    )
    
    summary = {
        "language_semantic_binding_candidate_count": len(language_semantic_candidates),
        "language_semantic_binding_count": language_semantic_binding_count,
        "language_semantic_binding_new_count": new_count,
        "language_semantic_binding_reused_count": reused_count,
        "language_semantic_binding_with_stable_key_count": with_stable_key_count,
        "language_semantic_binding_source_sample_count_max": max_source_sample_count,
        "language_semantic_binding_raw_text_leak_count": raw_text_leak,
        "semantic_label_nonempty_count": semantic_label_nonempty_count,
        "n13_2_ready_flag": n13_2_ready_flag,
    }
    
    return new_state, summary


def run_n13_2_language_semantic_binding_pipeline(
    state: SystemState,
    language_semantic_candidates: list[LanguageSemanticBindingCandidate],
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState, list | OUT: tuple[SystemState, dict]
    """
    new_state, n13_2_summary = update_language_semantic_binding_registry_from_candidates(
        state=state,
        language_semantic_candidates=language_semantic_candidates,
        step_index=state.step_index,
    )
    return new_state, n13_2_summary


# ============================================================
# N13.3 Language Semantic Attractor Helpers
# ============================================================

def build_language_semantic_attractor_signature(stable_key: tuple) -> Tuple[int, ...]:
    """
    [IO] IN: tuple | OUT: Tuple[int, ...]
    
    对 stable_key 做稳定哈希。
    """
    import hashlib
    content = str(stable_key).encode('utf-8')
    hash_obj = hashlib.sha256(content)
    digest = hash_obj.digest()
    return tuple(int.from_bytes(digest[i:i+4], 'big') for i in range(0, 16, 4))


def build_language_semantic_attractor_key(stable_key: tuple) -> tuple:
    return (
        "language_semantic_attractor",
        build_language_semantic_attractor_signature(stable_key),
    )


def collect_language_semantic_binding_groups_by_stable_key(
    state: SystemState,
    language_semantic_candidates: list[LanguageSemanticBindingCandidate],
) -> dict:
    """
    [IO] IN: SystemState, list | OUT: dict
    
    按 stable_key 分组已写入的 binding。
    """
    groups = {}
    registry = state.semantic_memory.semantic_binding_registry
    
    for candidate in language_semantic_candidates:
        binding_key = build_language_semantic_binding_key(candidate)
        if binding_key in registry:
            stable_key = candidate.stable_key
            groups.setdefault(stable_key, []).append(registry[binding_key])
    
    return groups


def build_language_semantic_attractor_item_from_group(
    stable_key: tuple,
    bindings: list[SemanticBindingItem],
) -> SemanticAttractorItem:
    return SemanticAttractorItem(
        semantic_attractor_key=build_language_semantic_attractor_key(stable_key),
        source_semantic_keys=tuple(sorted(set(b.semantic_key for b in bindings))),
        source_prestate_keys=tuple(sorted(set(b.prestate_key for b in bindings))),
        attractor_signature=build_language_semantic_attractor_signature(stable_key),
        binding_count=len(bindings),
        total_binding_strength=sum(b.binding_strength for b in bindings),
        total_stability_score=sum(b.semantic_stability_score for b in bindings),
        flow_support_count=0,
        activation_support_count=len(bindings),
        persistence_span_max=max(b.persistence_span for b in bindings),
        attractor_strength=sum(b.binding_strength for b in bindings),
        first_seen_step=min(b.first_seen_step for b in bindings),
        last_seen_step=max(b.last_seen_step for b in bindings),
        attractor_level="language_stable_structure",
    )


def count_language_semantic_attractor_raw_text_leak(semantic_attractor_registry: dict) -> int:
    leak_count = 0
    for item in semantic_attractor_registry.values():
        if hasattr(item, 'semantic_attractor_key') and item.semantic_attractor_key[0] == "language_semantic_attractor":
            if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
                leak_count += 1
    return leak_count


def update_language_semantic_attractor_registry_from_groups(
    state: SystemState,
    groups: dict,
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState, dict | OUT: tuple[SystemState, dict]
    
    将分组后的 binding 聚合为语义吸引子。
    """
    # PIPELINE_STEP: PREPARE
    new_semantic_attractor_registry = deepcopy(state.semantic_memory.semantic_attractor_registry)
    new_count = 0
    reused_count = 0
    total_binding_count = 0
    max_binding_count = 0
    cross_sample_count = 0
    overmerge_watch_count = 0
    
    # PIPELINE_STEP: PROCESS GROUPS
    for stable_key, bindings in groups.items():
        key = build_language_semantic_attractor_key(stable_key)
        item = build_language_semantic_attractor_item_from_group(stable_key, bindings)
        
        total_binding_count += item.binding_count
        max_binding_count = max(max_binding_count, item.binding_count)
        if item.activation_support_count > 1:
            cross_sample_count += 1
        if item.binding_count >= 30:
            overmerge_watch_count += 1
        
        if key not in new_semantic_attractor_registry:
            new_semantic_attractor_registry[key] = item
            new_count += 1
        else:
            existing = new_semantic_attractor_registry[key]
            merged_sources_sem = tuple(sorted(set(existing.source_semantic_keys + item.source_semantic_keys)))
            merged_sources_pre = tuple(sorted(set(existing.source_prestate_keys + item.source_prestate_keys)))
            
            updated_item = SemanticAttractorItem(
                semantic_attractor_key=existing.semantic_attractor_key,
                source_semantic_keys=merged_sources_sem,
                source_prestate_keys=merged_sources_pre,
                attractor_signature=existing.attractor_signature,
                binding_count=existing.binding_count + item.binding_count,
                total_binding_strength=existing.total_binding_strength + item.total_binding_strength,
                total_stability_score=existing.total_stability_score + item.total_stability_score,
                flow_support_count=existing.flow_support_count,
                activation_support_count=existing.activation_support_count + item.activation_support_count,
                persistence_span_max=max(existing.persistence_span_max, item.persistence_span_max),
                attractor_strength=existing.attractor_strength + item.attractor_strength,
                first_seen_step=min(existing.first_seen_step, item.first_seen_step),
                last_seen_step=max(existing.last_seen_step, item.last_seen_step),
                attractor_level=existing.attractor_level,
            )
            new_semantic_attractor_registry[key] = updated_item
            reused_count += 1
    
    # PIPELINE_STEP: UPDATE STATE
    new_semantic_memory = SemanticMemoryState(
        semantic_binding_registry=state.semantic_memory.semantic_binding_registry,
        semantic_attractor_registry=new_semantic_attractor_registry,
        semantic_export_registry=state.semantic_memory.semantic_export_registry,
    )
    
    new_state = SystemState(
        units=state.units,
        memory=state.memory,
        phase=state.phase,
        hierarchy=state.hierarchy,
        structure_memory=state.structure_memory,
        frame_memory=state.frame_memory,
        semantic_memory=new_semantic_memory,
        expansion_memory=state.expansion_memory,
        feedback_memory=state.feedback_memory,
        step_index=state.step_index,
    )
    
    # PIPELINE_STEP: COMPUTE SUMMARY
    attractor_count = sum(
        1 for item in new_semantic_attractor_registry.values()
        if hasattr(item, 'semantic_attractor_key') and item.semantic_attractor_key[0] == "language_semantic_attractor"
    )
    
    avg_binding_count = (total_binding_count / attractor_count) if attractor_count > 0 else 0.0
    
    semantic_label_nonempty_count = sum(
        1 for item in state.semantic_memory.semantic_binding_registry.values()
        if hasattr(item, 'semantic_label') and item.semantic_label
    )
    
    raw_text_leak = count_language_semantic_attractor_raw_text_leak(new_semantic_attractor_registry)
    
    n13_3_ready_flag = (
        len(groups) > 0
        and attractor_count > 0
        and total_binding_count > 0
        and max_binding_count > 1
        and raw_text_leak == 0
        and semantic_label_nonempty_count == 0
    )
    
    summary = {
        "language_semantic_attractor_group_count": len(groups),
        "language_semantic_attractor_count": attractor_count,
        "language_semantic_attractor_new_count": new_count,
        "language_semantic_attractor_reused_count": reused_count,
        "language_semantic_attractor_binding_count_total": total_binding_count,
        "language_semantic_attractor_binding_count_max": max_binding_count,
        "language_semantic_attractor_binding_count_avg": avg_binding_count,
        "language_semantic_attractor_cross_sample_count": cross_sample_count,
        "language_semantic_attractor_overmerge_watch_count": overmerge_watch_count,
        "language_semantic_attractor_raw_text_leak_count": raw_text_leak,
        "semantic_label_nonempty_count": semantic_label_nonempty_count,
        "n13_3_ready_flag": n13_3_ready_flag,
    }
    
    return new_state, summary


def run_n13_3_language_semantic_attractor_pipeline(
    state: SystemState,
    language_semantic_candidates: list[LanguageSemanticBindingCandidate],
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState, list | OUT: tuple[SystemState, dict]
    """
    groups = collect_language_semantic_binding_groups_by_stable_key(
        state=state,
        language_semantic_candidates=language_semantic_candidates,
    )
    
    new_state, n13_3_summary = update_language_semantic_attractor_registry_from_groups(
        state=state,
        groups=groups,
    )
    
    return new_state, n13_3_summary


# ============================================================
# N13.4 Language Semantic Export Helpers
# ============================================================

def build_language_semantic_export_key(attractor: SemanticAttractorItem) -> tuple:
    return (
        "language_semantic_export",
        attractor.attractor_signature,
    )


def build_language_semantic_export_item_from_attractor(
    attractor: SemanticAttractorItem,
    step_index: int,
) -> SemanticExportItem:
    return SemanticExportItem(
        export_key=build_language_semantic_export_key(attractor),
        semantic_attractor_key=attractor.semantic_attractor_key,
        source_semantic_keys=attractor.source_semantic_keys,
        source_prestate_keys=attractor.source_prestate_keys,
        export_signature=attractor.attractor_signature,
        export_strength=attractor.attractor_strength,
        expansion_readiness_score=attractor.attractor_strength,
        binding_count=attractor.binding_count,
        flow_support_count=0,
        activation_support_count=attractor.activation_support_count,
        persistence_span_max=attractor.persistence_span_max,
        source_quality="language_semantic_attractor",
        last_seen_step=step_index,
    )


def collect_language_semantic_export_candidates_from_attractor_registry(state: SystemState) -> list[SemanticAttractorItem]:
    """
    [IO] IN: SystemState | OUT: list[SemanticAttractorItem]
    
    收集所有 language_semantic_attractor。
    """
    return [
        item for item in state.semantic_memory.semantic_attractor_registry.values()
        if hasattr(item, 'semantic_attractor_key') and item.semantic_attractor_key[0] == "language_semantic_attractor"
    ]


def count_language_semantic_export_raw_text_leak(semantic_export_registry: dict) -> int:
    leak_count = 0
    for item in semantic_export_registry.values():
        if hasattr(item, 'export_key') and item.export_key[0] == "language_semantic_export":
            if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
                leak_count += 1
    return leak_count


def update_language_semantic_export_registry_from_attractors(
    state: SystemState,
    language_semantic_attractors: list[SemanticAttractorItem],
    step_index: int,
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState, list, int | OUT: tuple[SystemState, dict]
    
    将语义吸引子导出为语义输出项。
    """
    # PIPELINE_STEP: PREPARE
    new_semantic_export_registry = deepcopy(state.semantic_memory.semantic_export_registry)
    new_count = 0
    reused_count = 0
    total_binding_count = 0
    max_strength = 0.0
    total_strength = 0.0
    max_readiness = 0.0
    
    # PIPELINE_STEP: PROCESS ATTRACTORS
    for attractor in language_semantic_attractors:
        key = build_language_semantic_export_key(attractor)
        item = build_language_semantic_export_item_from_attractor(attractor, step_index)
        
        total_binding_count += item.binding_count
        max_strength = max(max_strength, item.export_strength)
        total_strength += item.export_strength
        max_readiness = max(max_readiness, item.expansion_readiness_score)
        
        if key not in new_semantic_export_registry:
            new_semantic_export_registry[key] = item
            new_count += 1
        else:
            existing = new_semantic_export_registry[key]
            merged_sources_sem = tuple(sorted(set(existing.source_semantic_keys + item.source_semantic_keys)))
            merged_sources_pre = tuple(sorted(set(existing.source_prestate_keys + item.source_prestate_keys)))
            
            updated_item = SemanticExportItem(
                export_key=existing.export_key,
                semantic_attractor_key=existing.semantic_attractor_key,
                source_semantic_keys=merged_sources_sem,
                source_prestate_keys=merged_sources_pre,
                export_signature=existing.export_signature,
                export_strength=max(existing.export_strength, item.export_strength),
                expansion_readiness_score=max(existing.expansion_readiness_score, item.expansion_readiness_score),
                binding_count=existing.binding_count + item.binding_count,
                flow_support_count=existing.flow_support_count,
                activation_support_count=existing.activation_support_count + item.activation_support_count,
                persistence_span_max=max(existing.persistence_span_max, item.persistence_span_max),
                source_quality=existing.source_quality,
                last_seen_step=step_index,
            )
            new_semantic_export_registry[key] = updated_item
            reused_count += 1
    
    # PIPELINE_STEP: UPDATE STATE
    new_semantic_memory = SemanticMemoryState(
        semantic_binding_registry=state.semantic_memory.semantic_binding_registry,
        semantic_attractor_registry=state.semantic_memory.semantic_attractor_registry,
        semantic_export_registry=new_semantic_export_registry,
    )
    
    new_state = SystemState(
        units=state.units,
        memory=state.memory,
        phase=state.phase,
        hierarchy=state.hierarchy,
        structure_memory=state.structure_memory,
        frame_memory=state.frame_memory,
        semantic_memory=new_semantic_memory,
        expansion_memory=state.expansion_memory,
        feedback_memory=state.feedback_memory,
        step_index=state.step_index,
    )
    
    # PIPELINE_STEP: COMPUTE SUMMARY
    export_count = sum(
        1 for item in new_semantic_export_registry.values()
        if hasattr(item, 'export_key') and item.export_key[0] == "language_semantic_export"
    )
    
    avg_strength = (total_strength / export_count) if export_count > 0 else 0.0
    
    semantic_label_nonempty_count = sum(
        1 for item in state.semantic_memory.semantic_binding_registry.values()
        if hasattr(item, 'semantic_label') and item.semantic_label
    )
    
    raw_text_leak = count_language_semantic_export_raw_text_leak(new_semantic_export_registry)
    
    n13_4_ready_flag = (
        len(language_semantic_attractors) > 0
        and export_count > 0
        and total_binding_count > 0
        and raw_text_leak == 0
        and semantic_label_nonempty_count == 0
    )
    
    summary = {
        "language_semantic_export_candidate_count": len(language_semantic_attractors),
        "language_semantic_export_count": export_count,
        "language_semantic_export_new_count": new_count,
        "language_semantic_export_reused_count": reused_count,
        "language_semantic_export_binding_count_total": total_binding_count,
        "language_semantic_export_strength_max": max_strength,
        "language_semantic_export_strength_avg": avg_strength,
        "language_semantic_export_readiness_max": max_readiness,
        "language_semantic_export_raw_text_leak_count": raw_text_leak,
        "semantic_label_nonempty_count": semantic_label_nonempty_count,
        "n13_4_ready_flag": n13_4_ready_flag,
    }
    
    return new_state, summary


def run_n13_4_language_semantic_export_pipeline(
    state: SystemState,
) -> tuple[SystemState, dict]:
    """
    [IO] IN: SystemState | OUT: tuple[SystemState, dict]
    """
    language_semantic_attractors = collect_language_semantic_export_candidates_from_attractor_registry(
        state=state,
    )
    
    new_state, n13_4_summary = update_language_semantic_export_registry_from_attractors(
        state=state,
        language_semantic_attractors=language_semantic_attractors,
        step_index=state.step_index,
    )
    
    return new_state, n13_4_summary


# ============================================================
# N13.5 Language Semantic Replay Observation Helpers
# ============================================================

def collect_language_semantic_export_keys_for_sample(
    state: SystemState,
    stable_language_structure_registry: dict,
    source_tag: str,
    raw_text_path: str,
    words_path: str,
) -> dict:
    """
    [IO] IN: SystemState, dict, str, str, str | OUT: dict
    
    观测单个样本在现有语义导出中的命中情况。
    """
    # PIPELINE_STEP: BUILD CANDIDATES
    raw_text = load_text_file(raw_text_path)
    word_candidates, _ = load_word_candidates(words_path)
    language_prestate_candidates = build_language_prestate_candidates_from_inputs(
        raw_text=raw_text,
        word_candidates=word_candidates,
        source_tag=source_tag,
    )
    
    matched_stable_keys = set()
    matched_attractor_keys = set()
    matched_export_keys = set()
    
    export_registry = state.semantic_memory.semantic_export_registry
    
    for candidate in language_prestate_candidates:
        stable_key = build_stable_language_structure_key(candidate)
        if stable_key in stable_language_structure_registry:
            matched_stable_keys.add(stable_key)
            attractor_key = build_language_semantic_attractor_key(stable_key)
            matched_attractor_keys.add(attractor_key)
            
            # Find matching exports
            for export_item in export_registry.values():
                if (hasattr(export_item, 'semantic_attractor_key') and 
                    export_item.semantic_attractor_key == attractor_key):
                    matched_export_keys.add(export_item.export_key)
    
    # N13.8 Fine Profile Collection
    fine_prestate_key_set = {
        (
            "fine_prestate",
            getattr(c, 'candidate_type', 'unknown'),
            getattr(c, 'candidate_signature', str(c)),
        )
        for c in language_prestate_candidates
    }
    
    fine_trace_signature_set = {
        getattr(c, 'candidate_signature', str(c))
        for c in language_prestate_candidates
    }
    
    # Shadow binding keys for observation only
    fine_binding_key_set = {
        (
            "fine_binding_shadow",
            getattr(c, 'candidate_type', 'unknown'),
            getattr(c, 'candidate_signature', str(c)),
        )
        for c in language_prestate_candidates
    }
    
    summary = {
        "source_tag": source_tag,
        "prestate_candidate_count": len(language_prestate_candidates),
        "word_candidate_count": len(word_candidates),
        "matched_stable_key_set": tuple(sorted(matched_stable_keys)),
        "matched_attractor_key_set": tuple(sorted(matched_attractor_keys)),
        "matched_export_key_set": tuple(sorted(matched_export_keys)),
        "fine_prestate_key_set": tuple(sorted(fine_prestate_key_set)),
        "fine_binding_key_set": tuple(sorted(fine_binding_key_set)),
        "fine_trace_signature_set": tuple(sorted(fine_trace_signature_set)),
        "matched_stable_key_count": len(matched_stable_keys),
        "matched_attractor_key_count": len(matched_attractor_keys),
        "matched_export_key_count": len(matched_export_keys),
        "matched_export_key_preview": tuple(str(k) for k in sorted(matched_export_keys)[:5]),
        "matched_stable_key_profile": tuple(str(k)[:120] for k in sorted(matched_stable_keys)[:5]),
        "raw_text_leak_count": 0,
    }
    
    return summary


def compute_export_overlap_ratio(export_keys_a: tuple, export_keys_b: tuple) -> float:
    set_a = set(export_keys_a)
    set_b = set(export_keys_b)
    union = set_a | set_b
    if not union:
        return 0.0
    intersection = set_a & set_b
    return len(intersection) / len(union)


def compute_n13_5_pair_overlap_summary(sample_observation_by_tag: dict) -> dict:
    """
    [IO] IN: dict | OUT: dict
    """
    similar_ratios = []
    different_ratios = []
    cross_sample_count = 0
    all_export_keys = set()
    pair_detail = {"similar": {}, "different": {}}
    
    for tag_a, tag_b in N13_5_SIMILAR_SAMPLE_PAIRS:
        obs_a = sample_observation_by_tag.get(tag_a, {})
        obs_b = sample_observation_by_tag.get(tag_b, {})
        ratio = compute_export_overlap_ratio(
            obs_a.get("matched_export_key_set", ()),
            obs_b.get("matched_export_key_set", ())
        )
        similar_ratios.append(ratio)
        all_export_keys.update(obs_a.get("matched_export_key_set", ()))
        all_export_keys.update(obs_b.get("matched_export_key_set", ()))
        pair_detail["similar"][f"{tag_a}__{tag_b}"] = ratio
        
        if set(obs_a.get("matched_attractor_key_set", ())) & set(obs_b.get("matched_attractor_key_set", ())):
            cross_sample_count += 1
    
    for tag_a, tag_b in N13_5_DIFFERENT_SAMPLE_PAIRS:
        obs_a = sample_observation_by_tag.get(tag_a, {})
        obs_b = sample_observation_by_tag.get(tag_b, {})
        ratio = compute_export_overlap_ratio(
            obs_a.get("matched_export_key_set", ()),
            obs_b.get("matched_export_key_set", ())
        )
        different_ratios.append(ratio)
        all_export_keys.update(obs_a.get("matched_export_key_set", ()))
        all_export_keys.update(obs_b.get("matched_export_key_set", ()))
        pair_detail["different"][f"{tag_a}__{tag_b}"] = ratio
    
    similar_avg = sum(similar_ratios) / max(1, len(similar_ratios))
    different_avg = sum(different_ratios) / max(1, len(different_ratios))
    
    return {
        "similar_text_semantic_overlap_ratio": similar_avg,
        "different_text_semantic_overlap_ratio": different_avg,
        "semantic_overlap_gap": similar_avg - different_avg,
        "same_stable_attractor_cross_sample_count": cross_sample_count,
        "fine_binding_distinct_count": len(all_export_keys),
        "similar_pair_count": len(N13_5_SIMILAR_SAMPLE_PAIRS),
        "different_pair_count": len(N13_5_DIFFERENT_SAMPLE_PAIRS),
        "pair_overlap_detail": pair_detail,
    }


def build_n13_5_export_hit_distribution(sample_observation_by_tag: dict) -> dict:
    """
    [IO] IN: dict | OUT: dict
    """
    export_to_samples = {}
    total_replay_samples = len(sample_observation_by_tag)
    
    for tag, obs in sample_observation_by_tag.items():
        for key in obs.get("matched_export_key_set", ()):
            export_to_samples.setdefault(key, set()).add(tag)
    
    hit_counts = [len(samples) for samples in export_to_samples.values()]
    all_sample_count = sum(1 for c in hit_counts if c == total_replay_samples)
    
    distribution = {str(k): tuple(sorted(v)) for k, v in export_to_samples.items()}
    
    return {
        "export_hit_distribution": distribution,
        "export_hit_count_max": max(hit_counts, default=0),
        "export_hit_count_avg": (sum(hit_counts) / len(hit_counts)) if hit_counts else 0.0,
        "export_hit_all_sample_count": all_sample_count,
    }


def run_n13_5_language_semantic_replay_observation(
    state: SystemState,
    stable_language_structure_registry: dict,
) -> dict:
    """
    [IO] IN: SystemState, dict | OUT: dict
    
    N13.5 观测：比较相似组与差异组的语言语义导出重叠度。
    """
    # PIPELINE_STEP: OBSERVE ALL SAMPLES
    replay_specs = list(CONTROLLED_CORPUS_SPECS) + list(N13_5_TEST_CORPUS_SPECS)
    sample_observation_by_tag = {}
    total_matched_export = 0
    sample_with_match_count = 0
    raw_text_leak = 0
    
    for spec in replay_specs:
        source_tag, raw_text_path, words_path = spec
        obs = collect_language_semantic_export_keys_for_sample(
            state=state,
            stable_language_structure_registry=stable_language_structure_registry,
            source_tag=source_tag,
            raw_text_path=raw_text_path,
            words_path=words_path,
        )
        sample_observation_by_tag[source_tag] = obs
        total_matched_export += obs['matched_export_key_count']
        if obs['matched_export_key_count'] > 0:
            sample_with_match_count += 1
    
    # PIPELINE_STEP: COMPUTE PAIR SUMMARY
    pair_summary = compute_n13_5_pair_overlap_summary(sample_observation_by_tag)
    dist_summary = build_n13_5_export_hit_distribution(sample_observation_by_tag)
    
    baseline_count = len(CONTROLLED_CORPUS_SPECS)
    test_count = len(N13_5_TEST_CORPUS_SPECS)
    raw_text_leak_total = sum(obs.get("raw_text_leak_count", 0) for obs in sample_observation_by_tag.values())
    
    n13_5_ready_flag = (
        len(replay_specs) >= 5
        and test_count == 2
        and sample_with_match_count > 0
        and raw_text_leak_total == 0
    )
    
    # Build preview
    preview = {}
    for tag, obs in sample_observation_by_tag.items():
        preview[tag] = {
            "prestate_candidate_count": obs['prestate_candidate_count'],
            "word_candidate_count": obs.get('word_candidate_count', 0),
            "matched_stable_key_count": obs['matched_stable_key_count'],
            "matched_attractor_key_count": obs['matched_attractor_key_count'],
            "matched_export_key_count": obs['matched_export_key_count'],
            "matched_export_key_preview": obs['matched_export_key_preview'],
            "matched_stable_key_profile": obs['matched_stable_key_profile'],
        }
    
    summary = {
        "n13_5_ready_flag": n13_5_ready_flag,
        "n13_5_replay_sample_count": len(replay_specs),
        "n13_5_test_sample_count": test_count,
        "n13_5_baseline_sample_count": baseline_count,
        "n13_5_sample_with_export_match_count": sample_with_match_count,
        "n13_5_total_matched_export_count": total_matched_export,
        **pair_summary,
        **dist_summary,
        "n13_5_raw_text_leak_count": raw_text_leak_total,
        "n13_5_sample_observation_preview": preview,
    }
    
    return summary


# ============================================================
# N13.6 Content-Aware Stable Projection Observation Helpers
# ============================================================

def build_language_content_word_signature(word_text: str) -> int:
    stripped = word_text.strip()
    digest = hashlib.sha1(stripped.encode("utf-8")).hexdigest()
    return int(digest[:8], 16)


def extract_language_content_signature_set_from_word_candidates(word_candidates: list) -> tuple:
    signatures = set()
    for wc in word_candidates:
        if isinstance(wc, str):
            text = wc
        else:
            text = getattr(wc, "normalized_text", None) or getattr(wc, "raw_text", "")

        stripped = str(text).strip()
        if not stripped:
            continue
        if stripped in LANGUAGE_CONTENT_STOPWORDS:
            continue
        if len(stripped) < LANGUAGE_CONTENT_MIN_TOKEN_LEN:
            continue

        signatures.add(build_language_content_word_signature(stripped))

    return tuple(sorted(signatures))


def build_content_aware_stable_language_profile_for_sample(
    source_tag: str,
    raw_text_path: str,
    words_path: str,
) -> dict:
    """
    [IO] IN: str, str, str | OUT: dict
    """
    # PIPELINE_STEP: BUILD PROFILE
    raw_text = load_text_file(raw_text_path)
    word_candidates, _ = load_word_candidates(words_path)
    language_prestate_candidates = build_language_prestate_candidates_from_inputs(
        raw_text=raw_text,
        word_candidates=word_candidates,
        source_tag=source_tag,
    )
    
    content_signature_set = extract_language_content_signature_set_from_word_candidates(word_candidates)
    structure_stable_keys = tuple(sorted(set(
        build_stable_language_structure_key(candidate)
        for candidate in language_prestate_candidates
    )))
    
    return {
        "source_tag": source_tag,
        "prestate_candidate_count": len(language_prestate_candidates),
        "word_candidate_count": len(word_candidates),
        "structure_stable_keys": structure_stable_keys,
        "structure_stable_key_count": len(structure_stable_keys),
        "content_signature_set": content_signature_set,
        "content_signature_count": len(content_signature_set),
        "raw_text_leak_count": 0,
    }


def build_content_aware_stable_language_registry() -> tuple[dict, dict, dict]:
    """
    [IO] IN: None | OUT: tuple[dict, dict, dict]
    """
    # PIPELINE_STEP: BUILD BASELINE (002/003/004 only)
    replay_specs = CONTROLLED_CORPUS_SPECS
    content_registry = {}
    baseline_profiles_by_tag = {}
    total_signatures = 0
    raw_text_leak = 0
    
    for spec in replay_specs:
        source_tag, raw_text_path, words_path = spec
        profile = build_content_aware_stable_language_profile_for_sample(source_tag, raw_text_path, words_path)
        baseline_profiles_by_tag[source_tag] = profile
        total_signatures += profile['content_signature_count']
        
        for stable_key in profile['structure_stable_keys']:
            entry = content_registry.setdefault(
                stable_key,
                {
                    "structure_stable_key": stable_key,
                    "source_tags": [],
                    "content_signature_set": set(),
                    "source_content_signature_sets": {},
                    "sample_count": 0,
                },
            )
            entry['source_tags'].append(source_tag)
            entry['content_signature_set'].update(profile['content_signature_set'])
            entry['source_content_signature_sets'].setdefault(source_tag, set()).update(profile['content_signature_set'])
            entry['sample_count'] += 1
    
    # Convert sets to tuples for stability
    for key in content_registry:
        content_registry[key]['source_tags'] = tuple(sorted(content_registry[key]['source_tags']))
        content_registry[key]['content_signature_set'] = tuple(sorted(content_registry[key]['content_signature_set']))
        content_registry[key]['source_content_signature_sets'] = {
            k: tuple(sorted(v)) for k, v in content_registry[key]['source_content_signature_sets'].items()
        }
    
    summary = {
        "n13_6_content_baseline_sample_count": len(replay_specs),
        "n13_6_content_structure_key_count": len(content_registry),
        "n13_6_content_signature_total_count": total_signatures,
        "n13_6_content_raw_text_leak_count": raw_text_leak,
    }
    
    return content_registry, baseline_profiles_by_tag, summary


def compute_content_signature_overlap(
    sample_content_signature_set: set,
    baseline_content_signature_set: set,
) -> dict:
    overlap_set = set(sample_content_signature_set) & set(baseline_content_signature_set)
    union_set = set(sample_content_signature_set) | set(baseline_content_signature_set)

    overlap_count = len(overlap_set)
    sample_count = len(sample_content_signature_set)
    baseline_count = len(baseline_content_signature_set)
    union_count = len(union_set)

    containment_denominator = min(sample_count, baseline_count)
    containment_ratio = (
        overlap_count / containment_denominator
        if containment_denominator > 0
        else 0.0
    )

    jaccard_ratio = (
        overlap_count / union_count
        if union_count > 0
        else 0.0
    )

    matched = (
        overlap_count >= LANGUAGE_CONTENT_MATCH_MIN_OVERLAP_COUNT
        and containment_ratio >= LANGUAGE_CONTENT_MATCH_MIN_CONTAINMENT_RATIO
    )

    return {
        "overlap_count": overlap_count,
        "sample_count": sample_count,
        "baseline_count": baseline_count,
        "union_count": union_count,
        "containment_ratio": containment_ratio,
        "jaccard_ratio": jaccard_ratio,
        "matched": matched,
    }


def compute_best_source_content_match(
    sample_content_signature_set: set,
    source_content_signature_sets: dict,
) -> dict:
    best_source_tag = ""
    best_result = {
        "overlap_count": 0,
        "sample_count": len(sample_content_signature_set),
        "baseline_count": 0,
        "union_count": len(sample_content_signature_set),
        "containment_ratio": 0.0,
        "jaccard_ratio": 0.0,
        "matched": False,
    }

    for source_tag, baseline_set in source_content_signature_sets.items():
        result = compute_content_signature_overlap(
            sample_content_signature_set,
            baseline_set,
        )

        current_rank = (
            result["matched"],
            result["overlap_count"],
            result["containment_ratio"],
            result["jaccard_ratio"],
        )
        best_rank = (
            best_result["matched"],
            best_result["overlap_count"],
            best_result["containment_ratio"],
            best_result["jaccard_ratio"],
        )

        if current_rank > best_rank:
            best_source_tag = source_tag
            best_result = result

    best_result = dict(best_result)
    best_result["best_baseline_source_tag"] = best_source_tag
    return best_result


def collect_content_aware_language_semantic_export_keys_for_sample(
    state: SystemState,
    content_registry: dict,
    source_tag: str,
    raw_text_path: str,
    words_path: str,
) -> dict:
    """
    [IO] IN: SystemState, dict, str, str, str | OUT: dict
    """
    # PIPELINE_STEP: OBSERVE WITH CONTENT FILTER
    sample_profile = build_content_aware_stable_language_profile_for_sample(source_tag, raw_text_path, words_path)
    
    content_matched_structure_keys = set()
    content_matched_export_keys = set()
    best_overlap_count = 0
    best_containment_ratio = 0.0
    best_jaccard_ratio = 0.0
    best_baseline_source_tag = ""
    
    export_registry = state.semantic_memory.semantic_export_registry
    
    for stable_key in sample_profile['structure_stable_keys']:
        entry = content_registry.get(stable_key, {})
        source_content_signature_sets = entry.get("source_content_signature_sets", {})
        
        if not source_content_signature_sets:
            continue
            
        best_match = compute_best_source_content_match(
            sample_content_signature_set=set(sample_profile['content_signature_set']),
            source_content_signature_sets=source_content_signature_sets,
        )
        
        if not best_match['matched']:
            continue
            
        content_matched_structure_keys.add(stable_key)
        if best_match['overlap_count'] > best_overlap_count:
            best_overlap_count = best_match['overlap_count']
            best_containment_ratio = best_match['containment_ratio']
            best_jaccard_ratio = best_match['jaccard_ratio']
            best_baseline_source_tag = best_match['best_baseline_source_tag']
        
        attractor_key = build_language_semantic_attractor_key(stable_key)
        for export_item in export_registry.values():
            if (hasattr(export_item, 'semantic_attractor_key') and 
                export_item.semantic_attractor_key == attractor_key):
                content_matched_export_keys.add(export_item.export_key)
    
    return {
        "source_tag": source_tag,
        "prestate_candidate_count": sample_profile['prestate_candidate_count'],
        "word_candidate_count": sample_profile["word_candidate_count"],
        "structure_stable_key_count": sample_profile['structure_stable_key_count'],
        "content_signature_set": sample_profile["content_signature_set"],
        "content_signature_count": sample_profile['content_signature_count'],
        "content_matched_structure_key_count": len(content_matched_structure_keys),
        "content_matched_export_key_set": tuple(sorted(content_matched_export_keys)),
        "content_matched_export_count": len(content_matched_export_keys),
        "content_best_baseline_source_tag": best_baseline_source_tag,
        "content_best_overlap_count": best_overlap_count,
        "content_best_containment_ratio": best_containment_ratio,
        "content_best_jaccard_ratio": best_jaccard_ratio,
        "raw_text_leak_count": 0,
    }


def build_n13_6_content_aware_replay_observation(state: SystemState) -> tuple[dict, dict]:
    """
    [IO] IN: SystemState | OUT: tuple[dict, dict]
    """
    # PIPELINE_STEP: BUILD REGISTRY AND OBSERVE
    content_registry, _, content_baseline_summary = build_content_aware_stable_language_registry()
    
    replay_specs = list(CONTROLLED_CORPUS_SPECS) + list(N13_5_TEST_CORPUS_SPECS)
    content_sample_observation_by_tag = {}
    
    for spec in replay_specs:
        source_tag, raw_text_path, words_path = spec
        obs = collect_content_aware_language_semantic_export_keys_for_sample(
            state=state,
            content_registry=content_registry,
            source_tag=source_tag,
            raw_text_path=raw_text_path,
            words_path=words_path,
        )
        content_sample_observation_by_tag[source_tag] = obs
    
    return content_sample_observation_by_tag, content_baseline_summary


def compute_n13_6_content_aware_pair_overlap_summary(content_sample_observation_by_tag: dict) -> dict:
    """
    [IO] IN: dict | OUT: dict
    """
    similar_ratios = []
    different_ratios = []
    pair_detail = {"similar": {}, "different": {}}
    
    for tag_a, tag_b in N13_5_SIMILAR_SAMPLE_PAIRS:
        obs_a = content_sample_observation_by_tag.get(tag_a, {})
        obs_b = content_sample_observation_by_tag.get(tag_b, {})
        ratio = compute_export_overlap_ratio(
            obs_a.get("content_matched_export_key_set", ()),
            obs_b.get("content_matched_export_key_set", ())
        )
        similar_ratios.append(ratio)
        pair_detail["similar"][f"{tag_a}__{tag_b}"] = ratio
    
    for tag_a, tag_b in N13_5_DIFFERENT_SAMPLE_PAIRS:
        obs_a = content_sample_observation_by_tag.get(tag_a, {})
        obs_b = content_sample_observation_by_tag.get(tag_b, {})
        ratio = compute_export_overlap_ratio(
            obs_a.get("content_matched_export_key_set", ()),
            obs_b.get("content_matched_export_key_set", ())
        )
        different_ratios.append(ratio)
        pair_detail["different"][f"{tag_a}__{tag_b}"] = ratio
    
    similar_avg = sum(similar_ratios) / max(1, len(similar_ratios))
    different_avg = sum(different_ratios) / max(1, len(different_ratios))
    
    return {
        "content_aware_similar_overlap_ratio": similar_avg,
        "content_aware_different_overlap_ratio": different_avg,
        "content_aware_semantic_overlap_gap": similar_avg - different_avg,
        "content_aware_pair_overlap_detail": pair_detail,
    }


def build_n13_6_content_export_hit_distribution(content_sample_observation_by_tag: dict) -> dict:
    """
    [IO] IN: dict | OUT: dict
    """
    export_to_samples = {}
    total_replay_samples = len(content_sample_observation_by_tag)
    
    for tag, obs in content_sample_observation_by_tag.items():
        for key in obs.get("content_matched_export_key_set", ()):
            export_to_samples.setdefault(key, set()).add(tag)
    
    hit_counts = [len(samples) for samples in export_to_samples.values()]
    all_sample_count = sum(1 for c in hit_counts if c == total_replay_samples)
    
    distribution = {str(k): tuple(sorted(v)) for k, v in export_to_samples.items()}
    
    return {
        "content_export_hit_distribution": distribution,
        "content_export_hit_count_max": max(hit_counts, default=0),
        "content_export_hit_count_avg": (sum(hit_counts) / len(hit_counts)) if hit_counts else 0.0,
        "content_export_hit_all_sample_count": all_sample_count,
    }


def run_n13_6_content_aware_stable_projection_observation(state: SystemState) -> dict:
    """
    [IO] IN: SystemState | OUT: dict
    """
    # PIPELINE_STEP: RUN OBSERVATION
    content_sample_observation_by_tag, content_baseline_summary = build_n13_6_content_aware_replay_observation(state)
    pair_summary = compute_n13_6_content_aware_pair_overlap_summary(content_sample_observation_by_tag)
    hit_dist_summary = build_n13_6_content_export_hit_distribution(content_sample_observation_by_tag)
    
    total_matched_export = sum(obs['content_matched_export_count'] for obs in content_sample_observation_by_tag.values())
    sample_with_match = sum(1 for obs in content_sample_observation_by_tag.values() if obs['content_matched_export_count'] > 0)
    raw_text_leak_total = sum(obs.get('raw_text_leak_count', 0) for obs in content_sample_observation_by_tag.values())
    
    n13_6_ready_flag = (
        content_baseline_summary['n13_6_content_baseline_sample_count'] == 3
        and len(content_sample_observation_by_tag) == 5
        and content_baseline_summary.get("n13_6_content_signature_total_count", 0) > 0
        and raw_text_leak_total == 0
    )
    
    # Build pairwise content matrix
    pairwise_detail = {}
    required_pairs = [
        ("rainy_bank_005", "rainy_path_002"),
        ("rainy_bank_005", "morning_courtyard_003"),
        ("rainy_bank_005", "night_station_004"),
        ("outpatient_pharmacy_006", "rainy_path_002"),
        ("outpatient_pharmacy_006", "morning_courtyard_003"),
        ("outpatient_pharmacy_006", "night_station_004"),
    ]
    for tag_a, tag_b in required_pairs:
        obs_a = content_sample_observation_by_tag.get(tag_a, {})
        obs_b = content_sample_observation_by_tag.get(tag_b, {})
        set_a = set(obs_a.get("content_signature_set", []))
        set_b = set(obs_b.get("content_signature_set", []))
        result = compute_content_signature_overlap(set_a, set_b)
        pairwise_detail[f"{tag_a}__{tag_b}"] = {
            "overlap_count": result['overlap_count'],
            "containment_ratio": result['containment_ratio'],
            "jaccard_ratio": result['jaccard_ratio'],
            "matched": result['matched'],
        }
    
    # Build preview
    preview = {}
    for tag, obs in content_sample_observation_by_tag.items():
        preview[tag] = {
            "prestate_candidate_count": obs['prestate_candidate_count'],
            "word_candidate_count": obs.get('word_candidate_count', 0),
            "structure_stable_key_count": obs['structure_stable_key_count'],
            "content_signature_count": obs['content_signature_count'],
            "content_matched_structure_key_count": obs['content_matched_structure_key_count'],
            "content_matched_export_count": obs['content_matched_export_count'],
            "content_best_baseline_source_tag": obs.get('content_best_baseline_source_tag', ''),
            "content_best_overlap_count": obs.get('content_best_overlap_count', 0),
            "content_best_containment_ratio": obs.get('content_best_containment_ratio', 0.0),
            "content_best_jaccard_ratio": obs.get('content_best_jaccard_ratio', 0.0),
        }
    
    summary = {
        "n13_6_ready_flag": n13_6_ready_flag,
        **content_baseline_summary,
        "n13_6_content_replay_sample_count": len(content_sample_observation_by_tag),
        "n13_6_content_sample_with_export_match_count": sample_with_match,
        "n13_6_content_total_matched_export_count": total_matched_export,
        **pair_summary,
        **hit_dist_summary,
        "n13_6_content_raw_text_leak_count": raw_text_leak_total,
        "content_pairwise_match_detail": pairwise_detail,
        "n13_6_content_sample_observation_preview": preview,
    }
    
    return summary


# ============================================================
# N13.7 Semantic Proximity Observation Helpers
# ============================================================

def compute_export_overlap_metrics(export_key_set_a, export_key_set_b) -> dict:
    set_a = set(export_key_set_a)
    set_b = set(export_key_set_b)
    intersection = set_a & set_b
    union = set_a | set_b

    overlap_count = len(intersection)
    union_count = len(union)

    jaccard_ratio = (
        overlap_count / union_count
        if union_count > 0
        else 0.0
    )

    containment_denominator = min(len(set_a), len(set_b))
    containment_ratio = (
        overlap_count / containment_denominator
        if containment_denominator > 0
        else 0.0
    )

    return {
        "overlap_count": overlap_count,
        "union_count": union_count,
        "jaccard_ratio": jaccard_ratio,
        "containment_ratio": containment_ratio,
    }


def compute_n13_7_semantic_proximity_pairwise_detail(
    raw_sample_observation_by_tag: dict,
    content_sample_observation_by_tag: dict,
) -> dict:
    pair_specs = []

    for tag_a, tag_b in N13_5_SIMILAR_SAMPLE_PAIRS:
        pair_specs.append(("similar", tag_a, tag_b))

    for tag_a, tag_b in N13_5_DIFFERENT_SAMPLE_PAIRS:
        pair_specs.append(("different", tag_a, tag_b))

    detail = {}
    similar_content_ratios = []
    different_content_ratios = []
    similar_distance_scores = []
    different_distance_scores = []
    structure_overmerge_suppressed_count = 0

    for pair_type, tag_a, tag_b in pair_specs:
        raw_a = raw_sample_observation_by_tag.get(tag_a, {})
        raw_b = raw_sample_observation_by_tag.get(tag_b, {})
        content_a = content_sample_observation_by_tag.get(tag_a, {})
        content_b = content_sample_observation_by_tag.get(tag_b, {})

        raw_metrics = compute_export_overlap_metrics(
            raw_a.get("matched_export_key_set", ()),
            raw_b.get("matched_export_key_set", ()),
        )

        content_metrics = compute_export_overlap_metrics(
            content_a.get("content_matched_export_key_set", ()),
            content_b.get("content_matched_export_key_set", ()),
        )

        content_overlap_ratio = content_metrics["jaccard_ratio"]
        distance_score = 1.0 - content_overlap_ratio

        overmerge_suppressed = (
            raw_metrics["jaccard_ratio"] > 0.0
            and content_metrics["jaccard_ratio"] == 0.0
        )

        if overmerge_suppressed:
            structure_overmerge_suppressed_count += 1

        if pair_type == "similar":
            similar_content_ratios.append(content_overlap_ratio)
            similar_distance_scores.append(distance_score)
        else:
            different_content_ratios.append(content_overlap_ratio)
            different_distance_scores.append(distance_score)

        detail[f"{tag_a}__{tag_b}"] = {
            "pair_type": pair_type,
            "raw_export_jaccard_ratio": raw_metrics["jaccard_ratio"],
            "raw_export_containment_ratio": raw_metrics["containment_ratio"],
            "content_aware_export_jaccard_ratio": content_metrics["jaccard_ratio"],
            "content_aware_export_containment_ratio": content_metrics["containment_ratio"],
            "content_aware_export_distance_score": distance_score,
            "raw_overlap_count": raw_metrics["overlap_count"],
            "content_aware_overlap_count": content_metrics["overlap_count"],
            "structure_overmerge_suppressed": overmerge_suppressed,
        }

    similar_overlap_avg = (
        sum(similar_content_ratios) / len(similar_content_ratios)
        if similar_content_ratios
        else 0.0
    )
    different_overlap_avg = (
        sum(different_content_ratios) / len(different_content_ratios)
        if different_content_ratios
        else 0.0
    )
    similar_distance_avg = (
        sum(similar_distance_scores) / len(similar_distance_scores)
        if similar_distance_scores
        else 1.0
    )
    different_distance_avg = (
        sum(different_distance_scores) / len(different_distance_scores)
        if different_distance_scores
        else 1.0
    )

    return {
        "semantic_proximity_pairwise_detail": detail,
        "content_aware_similar_proximity_overlap_avg": similar_overlap_avg,
        "content_aware_different_proximity_overlap_avg": different_overlap_avg,
        "content_aware_proximity_overlap_gap": similar_overlap_avg - different_overlap_avg,
        "content_aware_similar_distance_avg": similar_distance_avg,
        "content_aware_different_distance_avg": different_distance_avg,
        "content_aware_distance_gap": different_distance_avg - similar_distance_avg,
        "structure_overmerge_suppressed_count": structure_overmerge_suppressed_count,
    }


def compute_content_domain_pairwise_nearest_baseline_summary(
    content_sample_observation_by_tag: dict,
) -> dict:
    baseline_tags = [spec[0] for spec in CONTROLLED_CORPUS_SPECS]
    test_tags = [spec[0] for spec in N13_5_TEST_CORPUS_SPECS]

    nearest_detail = {}

    for test_tag in test_tags:
        test_obs = content_sample_observation_by_tag.get(test_tag, {})
        test_content_set = set(test_obs.get("content_signature_set", ()))

        ranked = []

        for baseline_tag in baseline_tags:
            baseline_obs = content_sample_observation_by_tag.get(baseline_tag, {})
            baseline_content_set = set(baseline_obs.get("content_signature_set", ()))

            content_metrics = compute_content_signature_overlap(
                test_content_set,
                baseline_content_set,
            )

            export_metrics = compute_export_overlap_metrics(
                test_obs.get("content_matched_export_key_set", ()),
                baseline_obs.get("content_matched_export_key_set", ()),
            )

            ranked.append(
                (
                    bool(content_metrics.get("matched", False)),
                    content_metrics.get("overlap_count", 0),
                    content_metrics.get("containment_ratio", 0.0),
                    content_metrics.get("jaccard_ratio", 0.0),
                    export_metrics.get("jaccard_ratio", 0.0),
                    baseline_tag,
                    content_metrics,
                    export_metrics,
                )
            )

        ranked.sort(reverse=True)

        if ranked:
            (
                best_matched,
                best_content_overlap,
                best_content_containment,
                best_content_jaccard,
                best_export_jaccard,
                best_tag,
                best_content_metrics,
                best_export_metrics,
            ) = ranked[0]
        else:
            best_matched = False
            best_content_overlap = 0
            best_content_containment = 0.0
            best_content_jaccard = 0.0
            best_export_jaccard = 0.0
            best_tag = ""
            best_content_metrics = {}
            best_export_metrics = {}

        nearest_detail[test_tag] = {
            "nearest_content_semantic_baseline_source_tag": best_tag,
            "nearest_content_domain_matched": bool(best_matched),
            "nearest_content_overlap_count": best_content_overlap,
            "nearest_content_containment_ratio": best_content_containment,
            "nearest_content_jaccard_ratio": best_content_jaccard,
            "nearest_content_aware_export_jaccard_ratio": best_export_jaccard,
            "ranked_baseline_sources": tuple(
                {
                    "source_tag": item[5],
                    "content_matched": bool(item[0]),
                    "content_overlap_count": item[1],
                    "content_containment_ratio": item[2],
                    "content_jaccard_ratio": item[3],
                    "content_aware_export_jaccard_ratio": item[4],
                }
                for item in ranked
            ),
        }

    return nearest_detail


def run_n13_7_semantic_proximity_observation(
    state: SystemState,
    stable_language_structure_registry: dict,
) -> dict:
    replay_specs = list(CONTROLLED_CORPUS_SPECS) + list(N13_5_TEST_CORPUS_SPECS)

    raw_sample_observation_by_tag = {}
    for source_tag, raw_text_path, words_path in replay_specs:
        obs = collect_language_semantic_export_keys_for_sample(
            state=state,
            stable_language_structure_registry=stable_language_structure_registry,
            source_tag=source_tag,
            raw_text_path=raw_text_path,
            words_path=words_path,
        )
        raw_sample_observation_by_tag[source_tag] = obs

    content_sample_observation_by_tag, _ = build_n13_6_content_aware_replay_observation(
        state=state,
    )

    pair_summary = compute_n13_7_semantic_proximity_pairwise_detail(
        raw_sample_observation_by_tag=raw_sample_observation_by_tag,
        content_sample_observation_by_tag=content_sample_observation_by_tag,
    )

    nearest_summary = compute_content_domain_pairwise_nearest_baseline_summary(
        content_sample_observation_by_tag=content_sample_observation_by_tag,
    )

    rainy_nearest = nearest_summary.get("rainy_bank_005", {}).get(
        "nearest_content_semantic_baseline_source_tag",
        "",
    )

    outpatient_nearest_matched = nearest_summary.get("outpatient_pharmacy_006", {}).get(
        "nearest_content_domain_matched",
        False,
    )

    outpatient_nearest_overlap = nearest_summary.get("outpatient_pharmacy_006", {}).get(
        "nearest_content_overlap_count",
        0,
    )

    n13_7_ready_flag = (
        pair_summary["content_aware_proximity_overlap_gap"] > 0.0
        and pair_summary["content_aware_distance_gap"] > 0.0
        and rainy_nearest == "rainy_path_002"
        and not outpatient_nearest_matched
        and pair_summary["structure_overmerge_suppressed_count"] > 0
    )

    return {
        "n13_7_ready_flag": n13_7_ready_flag,
        "semantic_proximity_sample_count": len(replay_specs),
        "nearest_semantic_baseline_by_test_sample": nearest_summary,
        **pair_summary,
    }


# ============================================================
# N13.8 Fine Difference Retention Observation Helpers
# ============================================================

def compute_set_overlap_detail(set_a, set_b) -> dict:
    a = set(set_a)
    b = set(set_b)
    shared = a & b
    only_a = a - b
    only_b = b - a
    union = a | b

    return {
        "shared_count": len(shared),
        "unique_count_a": len(only_a),
        "unique_count_b": len(only_b),
        "union_count": len(union),
        "jaccard_ratio": (
            len(shared) / len(union)
            if len(union) > 0
            else 0.0
        ),
        "retention_ratio": (
            (len(only_a) + len(only_b)) / max(len(a) + len(b), 1)
        ),
    }


def collect_n13_8_sample_fine_profile(
    state: SystemState,
    stable_language_structure_registry: dict,
    source_tag: str,
    raw_text_path: str,
    words_path: str,
) -> dict:
    obs = collect_language_semantic_export_keys_for_sample(
        state=state,
        stable_language_structure_registry=stable_language_structure_registry,
        source_tag=source_tag,
        raw_text_path=raw_text_path,
        words_path=words_path,
    )

    fine_prestate_key_set = set(obs.get("fine_prestate_key_set", ()))
    fine_binding_key_set = set(obs.get("fine_binding_key_set", ()))
    fine_trace_signature_set = set(obs.get("fine_trace_signature_set", ()))
    raw_export_key_set = set(obs.get("matched_export_key_set", ()))

    return {
        "source_tag": source_tag,
        "fine_prestate_key_set": fine_prestate_key_set,
        "fine_binding_key_set": fine_binding_key_set,
        "fine_trace_signature_set": fine_trace_signature_set,
        "raw_export_key_set": raw_export_key_set,
        "fine_prestate_count": len(fine_prestate_key_set),
        "fine_binding_count": len(fine_binding_key_set),
        "fine_trace_signature_count": len(fine_trace_signature_set),
        "raw_export_count": len(raw_export_key_set),
    }


def compute_n13_8_pairwise_fine_difference_detail(
    fine_profile_by_tag: dict,
    content_sample_observation_by_tag: dict,
) -> dict:
    pair_specs = (
        ("primary_similar", "rainy_path_002", "rainy_bank_005"),
        ("secondary_natural", "morning_courtyard_003", "rainy_bank_005"),
        ("different_domain", "rainy_bank_005", "outpatient_pharmacy_006"),
        ("different_domain", "rainy_path_002", "outpatient_pharmacy_006"),
    )

    detail = {}
    fine_overcollapse_watch_count = 0

    for pair_type, tag_a, tag_b in pair_specs:
        profile_a = fine_profile_by_tag.get(tag_a, {})
        profile_b = fine_profile_by_tag.get(tag_b, {})

        content_a = content_sample_observation_by_tag.get(tag_a, {})
        content_b = content_sample_observation_by_tag.get(tag_b, {})

        content_export_overlap = compute_set_overlap_detail(
            content_a.get("content_matched_export_key_set", ()),
            content_b.get("content_matched_export_key_set", ()),
        )

        fine_prestate_overlap = compute_set_overlap_detail(
            profile_a.get("fine_prestate_key_set", ()),
            profile_b.get("fine_prestate_key_set", ()),
        )

        fine_binding_overlap = compute_set_overlap_detail(
            profile_a.get("fine_binding_key_set", ()),
            profile_b.get("fine_binding_key_set", ()),
        )

        fine_trace_overlap = compute_set_overlap_detail(
            profile_a.get("fine_trace_signature_set", ()),
            profile_b.get("fine_trace_signature_set", ()),
        )

        shared_content_export_count = content_export_overlap["shared_count"]

        overcollapsed = (
            shared_content_export_count > 0
            and fine_prestate_overlap["unique_count_a"] == 0
            and fine_prestate_overlap["unique_count_b"] == 0
        )

        if overcollapsed:
            fine_overcollapse_watch_count += 1

        key = f"{tag_a}__{tag_b}"
        detail[key] = {
            "pair_type": pair_type,
            "shared_content_export_count": shared_content_export_count,
            "content_export_jaccard_ratio": content_export_overlap["jaccard_ratio"],
            "fine_prestate_shared_count": fine_prestate_overlap["shared_count"],
            "fine_prestate_unique_count_a": fine_prestate_overlap["unique_count_a"],
            "fine_prestate_unique_count_b": fine_prestate_overlap["unique_count_b"],
            "fine_prestate_jaccard_ratio": fine_prestate_overlap["jaccard_ratio"],
            "fine_prestate_difference_retention_ratio": fine_prestate_overlap["retention_ratio"],
            "fine_binding_shared_count": fine_binding_overlap["shared_count"],
            "fine_binding_unique_count_a": fine_binding_overlap["unique_count_a"],
            "fine_binding_unique_count_b": fine_binding_overlap["unique_count_b"],
            "fine_binding_jaccard_ratio": fine_binding_overlap["jaccard_ratio"],
            "fine_binding_difference_retention_ratio": fine_binding_overlap["retention_ratio"],
            "fine_trace_shared_count": fine_trace_overlap["shared_count"],
            "fine_trace_unique_count_a": fine_trace_overlap["unique_count_a"],
            "fine_trace_unique_count_b": fine_trace_overlap["unique_count_b"],
            "fine_trace_jaccard_ratio": fine_trace_overlap["jaccard_ratio"],
            "fine_trace_difference_retention_ratio": fine_trace_overlap["retention_ratio"],
            "fine_overcollapsed": overcollapsed,
        }

    return {
        "n13_8_pairwise_fine_difference_detail": detail,
        "fine_overcollapse_watch_count": fine_overcollapse_watch_count,
    }


def run_n13_8_fine_difference_retention_observation(
    state: SystemState,
    stable_language_structure_registry: dict,
) -> dict:
    replay_specs = list(CONTROLLED_CORPUS_SPECS) + list(N13_5_TEST_CORPUS_SPECS)

    fine_profile_by_tag = {}

    for source_tag, raw_text_path, words_path in replay_specs:
        fine_profile_by_tag[source_tag] = collect_n13_8_sample_fine_profile(
            state=state,
            stable_language_structure_registry=stable_language_structure_registry,
            source_tag=source_tag,
            raw_text_path=raw_text_path,
            words_path=words_path,
        )

    content_sample_observation_by_tag, _ = build_n13_6_content_aware_replay_observation(
        state=state,
    )

    pairwise_summary = compute_n13_8_pairwise_fine_difference_detail(
        fine_profile_by_tag=fine_profile_by_tag,
        content_sample_observation_by_tag=content_sample_observation_by_tag,
    )

    detail = pairwise_summary["n13_8_pairwise_fine_difference_detail"]

    primary_key = "rainy_path_002__rainy_bank_005"
    primary = detail.get(primary_key, {})

    outpatient_profile = fine_profile_by_tag.get("outpatient_pharmacy_006", {})

    n13_8_ready_flag = (
        primary.get("shared_content_export_count", 0) > 0
        and primary.get("fine_prestate_unique_count_a", 0) > 0
        and primary.get("fine_prestate_unique_count_b", 0) > 0
        and primary.get("fine_prestate_difference_retention_ratio", 0.0) > 0.3
        and outpatient_profile.get("fine_prestate_count", 0) > 0
        and pairwise_summary["fine_overcollapse_watch_count"] == 0
    )

    sample_fine_profile_preview = {}
    for tag, profile in fine_profile_by_tag.items():
        sample_fine_profile_preview[tag] = {
            "fine_prestate_count": profile.get("fine_prestate_count", 0),
            "fine_binding_count": profile.get("fine_binding_count", 0),
            "fine_trace_signature_count": profile.get("fine_trace_signature_count", 0),
            "raw_export_count": profile.get("raw_export_count", 0),
        }

    return {
        "n13_8_ready_flag": n13_8_ready_flag,
        "sample_fine_profile_preview": sample_fine_profile_preview,
        **pairwise_summary,
    }


# ============================================================
# N13b.1 JSONL Corpus Adapter Helpers
# ============================================================

def resolve_n13b_jsonl_corpus_path(path: str = DEFAULT_N13B_JSONL_CORPUS_PATH) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    try:
        base = Path(__file__).resolve().parent
    except NameError:
        base = Path.cwd()
    return base / path

def parse_n13b_jsonl_record(record: dict) -> tuple[Optional[CorpusParsedRecord], Optional[str]]:
    source_id = record.get("source_id")
    domain = record.get("domain")
    topic_cluster = record.get("topic_cluster")
    paragraphs = record.get("paragraphs")

    if not source_id or not isinstance(source_id, str):
        return None, "missing_or_invalid_source_id"
    if not domain or not isinstance(domain, str):
        return None, "missing_or_invalid_domain"
    if not topic_cluster or not isinstance(topic_cluster, str):
        return None, "missing_or_invalid_topic_cluster"
    if not isinstance(paragraphs, list):
        return None, "invalid_paragraphs_format"

    raw_parts = []
    all_tokens_ordered = []
    seen_tokens = set()
    sentence_count = 0
    paragraph_count = len(paragraphs)

    for para in paragraphs:
        if not isinstance(para, dict):
            continue
        sentences = para.get("sentences", [])
        if not isinstance(sentences, list):
            continue
        
        para_sentences = []
        for sent in sentences:
            if not isinstance(sent, dict):
                continue
            text = sent.get("text", "")
            tokens = sent.get("tokens", [])
            if not isinstance(tokens, list):
                tokens = []
            
            para_sentences.append(text)
            sentence_count += 1
            
            for t in tokens:
                if isinstance(t, str) and t not in seen_tokens:
                    seen_tokens.add(t)
                    all_tokens_ordered.append(t)
        
        para_text = "".join(para_sentences)
        if para_text:
            raw_parts.append(para_text)

    raw_text = "\n\n".join(raw_parts)
    if not raw_text.strip():
        return None, "empty_raw_text"

    quality_score = float(record.get("quality_score", 0.0))
    source_meta = {
        "schema_version": record.get("schema_version"),
        "source_type": record.get("source_type"),
        "license_note": record.get("license_note"),
        "domain": domain,
        "topic_cluster": topic_cluster,
        "quality_score": quality_score,
    }

    parsed = CorpusParsedRecord(
        source_id=source_id,
        domain=domain,
        topic_cluster=topic_cluster,
        quality_score=quality_score,
        raw_text=raw_text,
        words=tuple(all_tokens_ordered),
        paragraph_count=paragraph_count,
        sentence_count=sentence_count,
        token_count=len(all_tokens_ordered),
        source_meta=source_meta,
    )
    return parsed, None

def load_n13b_jsonl_corpus(path: str = DEFAULT_N13B_JSONL_CORPUS_PATH, max_records: Optional[int] = None) -> tuple[list[CorpusParsedRecord], list[str]]:
    resolved_path = resolve_n13b_jsonl_corpus_path(path)
    records = []
    errors = []
    
    if not resolved_path.exists():
        return [], [f"file_not_found: {resolved_path}"]

    with open(resolved_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError as e:
                errors.append(f"json_decode_error: {str(e)}")
                continue
            
            parsed, err = parse_n13b_jsonl_record(data)
            if err:
                errors.append(f"parse_error ({data.get('source_id', 'unknown')}): {err}")
                continue
            
            records.append(parsed)
            if max_records and len(records) >= max_records:
                break
    
    return records, errors

def collect_n13b_corpus_adapter_summary(records: list[CorpusParsedRecord], errors: list[str]) -> dict:
    total_lines = len(records) + len(errors)
    parsed_count = len(records)
    error_count = len(errors)
    
    domains = set()
    clusters = set()
    sentence_total = 0
    token_total = 0
    empty_text_count = 0
    source_ids = []
    quality_scores = []
    
    for r in records:
        domains.add(r.domain)
        clusters.add(r.topic_cluster)
        sentence_total += r.sentence_count
        token_total += r.token_count
        if not r.raw_text.strip():
            empty_text_count += 1
        source_ids.append(r.source_id)
        quality_scores.append(r.quality_score)
    
    unique_source_ids = set(source_ids)
    duplicate_count = len(source_ids) - len(unique_source_ids)
    
    q_min = min(quality_scores) if quality_scores else 0.0
    q_max = max(quality_scores) if quality_scores else 0.0
    q_avg = sum(quality_scores) / len(quality_scores) if quality_scores else 0.0
    
    ready_flag = (
        parsed_count > 0
        and error_count == 0
        and duplicate_count == 0
        and len(domains) > 1
        and len(clusters) > 1
        and sentence_total > 0
        and token_total > 0
        and empty_text_count == 0
    )
    
    return {
        "n13b_1_jsonl_record_count": total_lines,
        "n13b_1_parsed_record_count": parsed_count,
        "n13b_1_parse_error_count": error_count,
        "n13b_1_domain_count": len(domains),
        "n13b_1_topic_cluster_count": len(clusters),
        "n13b_1_sentence_count": sentence_total,
        "n13b_1_token_count": token_total,
        "n13b_1_empty_text_count": empty_text_count,
        "n13b_1_duplicate_source_id_count": duplicate_count,
        "n13b_1_quality_score_min": q_min,
        "n13b_1_quality_score_avg": q_avg,
        "n13b_1_quality_score_max": q_max,
        "n13b_1_source_preview": tuple(source_ids[:5]),
        "n13b_1_ready_flag": ready_flag,
    }

def run_n13b_1_corpus_adapter_observation(path: str = DEFAULT_N13B_JSONL_CORPUS_PATH) -> dict:
    records, errors = load_n13b_jsonl_corpus(path)
    summary = collect_n13b_corpus_adapter_summary(records, errors)
    return summary


# ============================================================
# N13b.2 Manifest / Shard Loader Helpers
# ============================================================

def build_n13b_corpus_manifest(records: list[CorpusParsedRecord]) -> list[CorpusManifestItem]:
    manifest = []
    for r in records:
        manifest.append(CorpusManifestItem(
            source_id=r.source_id,
            domain=r.domain,
            topic_cluster=r.topic_cluster,
            quality_score=r.quality_score,
            paragraph_count=r.paragraph_count,
            sentence_count=r.sentence_count,
            token_count=r.token_count,
            raw_text_length=len(r.raw_text),
        ))
    return manifest

def filter_n13b_records_by_shard_spec(
    records: list[CorpusParsedRecord],
    shard_spec: CorpusShardSpec,
) -> list[CorpusParsedRecord]:
    filtered = []
    for r in records:
        if r.quality_score < shard_spec.min_quality_score:
            continue
        if shard_spec.include_domains and r.domain not in shard_spec.include_domains:
            continue
        if shard_spec.include_topic_clusters and r.topic_cluster not in shard_spec.include_topic_clusters:
            continue
        filtered.append(r)
    return filtered

def select_n13b_records_balanced_by_topic(
    records: list[CorpusParsedRecord],
    records_per_topic_cluster: Optional[int],
    max_records: Optional[int],
) -> list[CorpusParsedRecord]:
    from collections import defaultdict
    groups = defaultdict(list)
    for r in records:
        groups[r.topic_cluster].append(r)
    
    selected = []
    for cluster, items in groups.items():
        items.sort(key=lambda x: (-x.quality_score, x.source_id))
        limit = records_per_topic_cluster if records_per_topic_cluster is not None else len(items)
        selected.extend(items[:limit])
    
    selected.sort(key=lambda x: (x.topic_cluster, -x.quality_score, x.source_id))
    
    if max_records is not None:
        selected = selected[:max_records]
    
    return selected

def select_n13b_records_top_quality(
    records: list[CorpusParsedRecord],
    max_records: Optional[int],
) -> list[CorpusParsedRecord]:
    sorted_records = sorted(records, key=lambda x: (-x.quality_score, x.source_id))
    if max_records is not None:
        return sorted_records[:max_records]
    return sorted_records

def select_n13b_corpus_shard(
    records: list[CorpusParsedRecord],
    shard_spec: CorpusShardSpec,
) -> tuple[list[CorpusParsedRecord], list[CorpusManifestItem], dict]:
    full_manifest = build_n13b_corpus_manifest(records)
    filtered_records = filter_n13b_records_by_shard_spec(records, shard_spec)
    
    unsupported_selection_mode = False
    selected_records = []
    
    if shard_spec.selection_mode == "balanced_by_topic":
        selected_records = select_n13b_records_balanced_by_topic(
            filtered_records,
            shard_spec.records_per_topic_cluster,
            shard_spec.max_records,
        )
    elif shard_spec.selection_mode == "top_quality":
        selected_records = select_n13b_records_top_quality(
            filtered_records,
            shard_spec.max_records,
        )
    else:
        unsupported_selection_mode = True
    
    selected_ids = {r.source_id for r in selected_records}
    updated_manifest = []
    for item in full_manifest:
        if item.source_id in selected_ids:
            item.selected = True
            item.shard_id = shard_spec.shard_id
        updated_manifest.append(item)
    
    return selected_records, updated_manifest, {"unsupported_selection_mode": unsupported_selection_mode}

def collect_n13b_shard_loader_summary(
    selected_records: list[CorpusParsedRecord],
    manifest_items: list[CorpusManifestItem],
    shard_spec: CorpusShardSpec,
    unsupported_selection_mode: bool = False,
) -> dict:
    manifest_count = len(manifest_items)
    selected_count = len(selected_records)
    unselected_count = manifest_count - selected_count
    selection_ratio = selected_count / manifest_count if manifest_count > 0 else 0.0
    
    domains = set()
    clusters = set()
    sentence_total = 0
    token_total = 0
    quality_scores = []
    source_ids = []
    cluster_counts = {}
    
    for r in selected_records:
        domains.add(r.domain)
        clusters.add(r.topic_cluster)
        sentence_total += r.sentence_count
        token_total += r.token_count
        quality_scores.append(r.quality_score)
        source_ids.append(r.source_id)
        cluster_counts[r.topic_cluster] = cluster_counts.get(r.topic_cluster, 0) + 1
    
    unique_source_ids = set(source_ids)
    duplicate_count = len(source_ids) - len(unique_source_ids)
    empty_count = sum(1 for r in selected_records if not r.raw_text.strip())
    
    q_min = min(quality_scores) if quality_scores else 0.0
    q_max = max(quality_scores) if quality_scores else 0.0
    q_avg = sum(quality_scores) / len(quality_scores) if quality_scores else 0.0
    
    rpc_values = list(cluster_counts.values())
    rpc_min = min(rpc_values) if rpc_values else 0
    rpc_max = max(rpc_values) if rpc_values else 0
    
    balanced_ready = (
        len(clusters) > 1
        and rpc_min > 0
        and (shard_spec.records_per_topic_cluster is None or rpc_max <= shard_spec.records_per_topic_cluster)
    )
    
    ready_flag = (
        manifest_count > 0
        and selected_count > 0
        and duplicate_count == 0
        and len(domains) > 1
        and len(clusters) > 1
        and sentence_total > 0
        and token_total > 0
        and empty_count == 0
        and not unsupported_selection_mode
    )
    
    return {
        "n13b_2_manifest_record_count": manifest_count,
        "n13b_2_selected_record_count": selected_count,
        "n13b_2_unselected_record_count": unselected_count,
        "n13b_2_selection_ratio": selection_ratio,
        "n13b_2_selected_domain_count": len(domains),
        "n13b_2_selected_topic_cluster_count": len(clusters),
        "n13b_2_selected_sentence_count": sentence_total,
        "n13b_2_selected_token_count": token_total,
        "n13b_2_min_quality_score": q_min,
        "n13b_2_avg_quality_score": q_avg,
        "n13b_2_max_quality_score": q_max,
        "n13b_2_duplicate_source_id_count": duplicate_count,
        "n13b_2_selection_empty_count": empty_count,
        "n13b_2_records_per_topic_cluster_min": rpc_min,
        "n13b_2_records_per_topic_cluster_max": rpc_max,
        "n13b_2_balanced_shard_ready_flag": balanced_ready,
        "n13b_2_unsupported_selection_mode": unsupported_selection_mode,
        "n13b_2_ready_flag": ready_flag,
    }

def run_n13b_2_shard_loader_observation(path: str = DEFAULT_N13B_JSONL_CORPUS_PATH) -> dict:
    records, _ = load_n13b_jsonl_corpus(path)
    shard_spec = CorpusShardSpec(
        shard_id="n13b_2_balanced_1mb_preview",
        selection_mode="balanced_by_topic",
        max_records=None,
        min_quality_score=0.93,
        records_per_topic_cluster=10,
    )
    selected_records, manifest_items, extra = select_n13b_corpus_shard(records, shard_spec)
    summary = collect_n13b_shard_loader_summary(
        selected_records, manifest_items, shard_spec, extra.get("unsupported_selection_mode", False)
    )
    return summary


# ============================================================
# N13b.3 Selected Shard → N10/N11/N12 Language Pipeline Observation
# ============================================================

def build_n13b_language_input_from_record(
    record: CorpusParsedRecord,
) -> tuple:
    """
    N13b.3 Helper: 从 CorpusParsedRecord 构建语言输入。
    
    要求：
    - RawChineseTextItem.raw_text = record.raw_text
    - RawChineseTextItem.source_tag = record.source_id
    - words = record.words
    - 不使用 topic_cluster 作为 source_tag
    - 不修改 record
    
    Returns:
        tuple: (RawChineseTextItem, Tuple[str, ...])
    """
    from typing import Tuple
    
    raw_text_item = RawChineseTextItem(
        raw_text=record.raw_text,
        source_tag=record.source_id,
    )
    
    words_tuple = tuple(record.words)
    
    return raw_text_item, words_tuple


# @FUNCTION: run_n13b_3_record_language_pipeline
# @LINE: ~5089
# @INPUT: record (CorpusParsedRecord) - single corpus record
# @OUTPUT: dict - record pipeline result with language_frames, occurrences, hierarchy, etc.
# @DEPENDENCIES: build_n13b_language_input_from_record, build_language_frames_from_sample,
#                build_language_occurrences_from_sample, build_language_hierarchy_edges_from_sample,
#                build_language_exposures_from_sample, build_language_traces_from_sample,
#                build_language_context_bundles_from_sample, build_language_prestate_candidates_from_sample
# @SIDE_EFFECTS: none (pure function)
def run_n13b_3_record_language_pipeline(
    record: CorpusParsedRecord,
) -> dict:
    """
    N13b.3 Helper: 单条 record 语言结构 pipeline。
    
    要求：
    - 调用 build_n13b_language_input_from_record(record)
    - 复用当前已有 N10/N11 helper，把单条 record 转成：
      language_frames, language_occurrences, language_hierarchy_edges,
      language_exposures, language_traces, language_context_bundles,
      language_prestate_candidates
    - 不写 frame_memory / structure_memory / semantic_memory
    - 只返回本 record 的统计 dict 和必要的 language_prestate_candidates
    
    Returns:
        dict: 包含 source_id, domain, topic_cluster, 各种计数和 language_prestate_candidates
    """
    # Step 1: 构建语言输入
    raw_text_item, words_tuple = build_n13b_language_input_from_record(record)
    
    # Step 2: N10 - 构建 frames
    language_frames, frame_cut_summary = build_language_frames_from_sample(
        raw_text=raw_text_item.raw_text,
        word_candidates=list(words_tuple),
        source_tag=raw_text_item.source_tag,
    )
    
    # Step 3: N10 - 构建 occurrences
    language_occurrences, occurrence_summary = build_language_occurrences_from_sample(
        raw_text=raw_text_item.raw_text,
        word_candidates=list(words_tuple),
        source_tag=raw_text_item.source_tag,
    )
    
    # Step 4: N10 - 构建 hierarchy edges
    language_hierarchy_edges, hierarchy_summary = build_language_hierarchy_edges_from_occurrences(
        occurrences=language_occurrences,
        source_tag=raw_text_item.source_tag,
    )
    
    # Step 5: N11 - 构建 exposures
    language_exposures, exposure_summary = build_language_exposure_sequence_from_occurrences(
        language_occurrences=language_occurrences,
    )
    
    # Step 6: N11 - 构建 traces
    language_traces, trace_summary = build_language_trace_items_from_exposures(
        language_exposure_sequence=language_exposures,
    )
    
    # Step 7: N11 - 构建 context bundles
    language_context_bundles, bundle_summary = build_language_context_bundles(
        language_trace_items=language_traces,
        language_hierarchy_edges=language_hierarchy_edges,
    )
    
    # Step 8: N11 - 构建 prestate candidates
    language_prestate_candidates, prestate_summary = build_language_prestate_candidates_from_bundles(
        language_context_bundles=language_context_bundles,
    )
    
    # Step 9: 检查 raw_text leak
    raw_text_leak_count = 0
    for candidate in language_prestate_candidates:
        if hasattr(candidate, 'raw_text') or hasattr(candidate, 'normalized_text'):
            raw_text_leak_count += 1
    
    # Step 10: 汇总返回
    return {
        "source_id": record.source_id,
        "domain": record.domain,
        "topic_cluster": record.topic_cluster,
        "language_frame_count": len(language_frames),
        "language_occurrence_count": len(language_occurrences),
        "language_hierarchy_edge_count": len(language_hierarchy_edges),
        "language_exposure_count": len(language_exposures),
        "language_trace_count": len(language_traces),
        "language_context_bundle_count": len(language_context_bundles),
        "language_prestate_candidate_count": len(language_prestate_candidates),
        "raw_text_leak_count": raw_text_leak_count,
        "language_prestate_candidates": language_prestate_candidates,
    }


def run_n13b_3_corpus_memory_observation(
    record_pipeline_results: list[dict],
) -> tuple:
    """
    N13b.3 Helper: 独立 corpus memory 更新。
    
    要求：
    - 初始化独立的 StructureMemoryState()
    - 不复用主线 state.structure_memory
    - 从每条 record_pipeline_result 取 language_prestate_candidates
    - 逐条更新 short_memory, family_registry, slow_memory, attractor_prestate_registry
    - 构造最小临时 SystemState 来复用现有更新函数
    - 临时 state 只用于本函数内部，不返回给主线
    - cycle_index 可以对每条 record 递增
    - 不改任何 N12 更新逻辑
    
    Returns:
        tuple: (StructureMemoryState, summary_dict)
    """
    from copy import deepcopy
    
    # 初始化独立的 StructureMemoryState
    temp_structure_memory = StructureMemoryState(
        short_memory={},
        slow_memory={},
        family_registry={},
        attractor_prestate_registry={},
        current_cycle_index=0,
    )
    
    # 构造最小临时 SystemState
    temp_state = SystemState(
        units=[],
        memory=None,
        phase=None,
        hierarchy=None,
        structure_memory=temp_structure_memory,
        frame_memory=None,
        semantic_memory=None,
        expansion_memory=None,
        feedback_memory=None,
        step_index=0,
    )
    
    # 统计变量
    n13b_3_record_with_short_memory_count = 0
    n13b_3_record_with_family_count = 0
    n13b_3_record_with_slow_memory_count = 0
    n13b_3_record_with_attractor_prestate_count = 0
    total_raw_text_leak_count = 0
    
    # 逐条处理 record
    for record_idx, result in enumerate(record_pipeline_results):
        language_prestate_candidates = result.get("language_prestate_candidates", [])
        
        if not language_prestate_candidates:
            continue
        
        cycle_index = record_idx
        
        # ===== Short Memory: 两轮写入 =====
        # 第一轮
        temp_state, short_mem_summary_1 = update_language_short_memory_from_prestate_candidates(
            state=temp_state,
            language_prestate_candidates=language_prestate_candidates,
            step_index=cycle_index,
        )
        
        # 第二轮
        temp_state, short_mem_summary_2 = update_language_short_memory_from_prestate_candidates(
            state=temp_state,
            language_prestate_candidates=language_prestate_candidates,
            step_index=cycle_index + 1,
        )
        
        # 以第二次 summary 为准
        short_mem_summary = short_mem_summary_2
        
        # 检查是否有 record 产生了 short memory（candidate_count > 0 表示有处理）
        if short_mem_summary.get("language_short_memory_candidate_count", 0) > 0:
            n13b_3_record_with_short_memory_count += 1
        
        # ===== Family Registry: 两轮写入 =====
        # 第一次 collect + update
        language_family_candidates_1 = collect_language_family_candidates_from_short_memory(
            temp_state.structure_memory.short_memory,
        )
        
        temp_state, family_summary_1 = update_language_family_registry_from_candidates(
            state=temp_state,
            language_family_candidates=language_family_candidates_1,
        )
        
        # 第二次 collect + update
        language_family_candidates_2 = collect_language_family_candidates_from_short_memory(
            temp_state.structure_memory.short_memory,
        )
        
        temp_state, family_summary_2 = update_language_family_registry_from_candidates(
            state=temp_state,
            language_family_candidates=language_family_candidates_2,
        )
        
        # 以第二次 summary 为准
        family_summary = family_summary_2
        
        # 检查是否有 record 产生了 family（candidate_count > 0 表示有处理）
        if family_summary.get("language_family_candidate_count", 0) > 0:
            n13b_3_record_with_family_count += 1
        
        # ===== Slow Memory: 两轮写入 =====
        cycle_index_1 = cycle_index
        cycle_index_2 = cycle_index + 1
        
        # 第一轮
        slow_candidates_1 = collect_language_slow_memory_candidates_from_family_registry(
            family_registry=temp_state.structure_memory.family_registry,
            cycle_index=cycle_index_1,
        )
        
        temp_state, slow_summary_1 = update_language_slow_memory_from_candidates(
            state=temp_state,
            language_slow_candidates=slow_candidates_1,
            cycle_index=cycle_index_1,
        )
        
        # 第二轮
        slow_candidates_2 = collect_language_slow_memory_candidates_from_family_registry(
            family_registry=temp_state.structure_memory.family_registry,
            cycle_index=cycle_index_2,
        )
        
        temp_state, slow_summary_2 = update_language_slow_memory_from_candidates(
            state=temp_state,
            language_slow_candidates=slow_candidates_2,
            cycle_index=cycle_index_2,
        )
        
        # 以第二次 summary 为准
        slow_summary = slow_summary_2
        
        # 检查是否有 record 产生了 slow memory（candidate_count > 0 表示有处理）
        if slow_summary.get("language_slow_memory_candidate_count", 0) > 0:
            n13b_3_record_with_slow_memory_count += 1
        
        # ===== Attractor Prestate: 两轮写入 =====
        # 第一次 collect + update
        attractor_candidates_1 = collect_language_attractor_prestate_candidates_from_slow_memory(
            temp_state.structure_memory.slow_memory
        )
        
        temp_state, attractor_summary_1 = update_language_attractor_prestate_registry_from_candidates(
            state=temp_state,
            language_attractor_prestate_candidates=attractor_candidates_1,
        )
        
        # 第二次 collect + update
        attractor_candidates_2 = collect_language_attractor_prestate_candidates_from_slow_memory(
            temp_state.structure_memory.slow_memory
        )
        
        temp_state, attractor_summary_2 = update_language_attractor_prestate_registry_from_candidates(
            state=temp_state,
            language_attractor_prestate_candidates=attractor_candidates_2,
        )
        
        # 以第二次 summary 为准
        attractor_summary = attractor_summary_2
        
        # 检查是否有 record 产生了 attractor prestate（candidate_count > 0 表示有处理）
        if attractor_summary.get("language_attractor_prestate_candidate_count", 0) > 0:
            n13b_3_record_with_attractor_prestate_count += 1
        
        # 检查 raw_text leak
        total_raw_text_leak_count += result.get("raw_text_leak_count", 0)
    
    # 最终统计
    final_structure_memory = temp_state.structure_memory
    
    # 四层合计 raw_text leak count
    corpus_memory_raw_text_leak_count = (
        count_language_short_memory_raw_text_leak(final_structure_memory.short_memory)
        + count_language_family_raw_text_leak(final_structure_memory.family_registry)
        + count_language_slow_memory_raw_text_leak(final_structure_memory.slow_memory)
        + count_language_attractor_prestate_raw_text_leak(final_structure_memory.attractor_prestate_registry)
    )
    
    summary = {
        "n13b_3_language_short_memory_count": len(final_structure_memory.short_memory),
        "n13b_3_language_family_count": len(final_structure_memory.family_registry),
        "n13b_3_language_slow_memory_count": len(final_structure_memory.slow_memory),
        "n13b_3_language_attractor_prestate_count": len(final_structure_memory.attractor_prestate_registry),
        "n13b_3_record_with_short_memory_count": n13b_3_record_with_short_memory_count,
        "n13b_3_record_with_family_count": n13b_3_record_with_family_count,
        "n13b_3_record_with_slow_memory_count": n13b_3_record_with_slow_memory_count,
        "n13b_3_record_with_attractor_prestate_count": n13b_3_record_with_attractor_prestate_count,
        "n13b_3_corpus_memory_raw_text_leak_count": corpus_memory_raw_text_leak_count,
    }
    
    return final_structure_memory, summary


def run_n13b_3_selected_shard_language_pipeline_observation(
    path: str = DEFAULT_N13B_JSONL_CORPUS_PATH,
) -> dict:
    """
    N13b.3 Main: selected shard → N10/N11/N12 language pipeline observation.
    
    流程：
    1. 调用 load_n13b_jsonl_corpus(path)
    2. 使用与 N13b.2 相同的默认 CorpusShardSpec
    3. 调用 select_n13b_corpus_shard 得到 selected_records
    4. 对 selected_records 逐条调用 run_n13b_3_record_language_pipeline
    5. 调用 run_n13b_3_corpus_memory_observation
    6. 汇总 summary
    
    Returns:
        dict: N13b.3 observation summary
    """
    # Step 1: 加载语料
    records, _ = load_n13b_jsonl_corpus(path)
    
    # Step 2: 定义 shard spec（与 N13b.2 相同）
    shard_spec = CorpusShardSpec(
        shard_id="n13b_2_balanced_1mb_preview",
        selection_mode="balanced_by_topic",
        max_records=None,
        min_quality_score=0.93,
        records_per_topic_cluster=10,
    )
    
    # Step 3: 选择 shard
    selected_records, _, _ = select_n13b_corpus_shard(records, shard_spec)
    
    # Step 4: 逐条处理 record
    record_pipeline_results = []
    processed_count = 0
    failed_count = 0
    
    for record in selected_records:
        try:
            result = run_n13b_3_record_language_pipeline(record)
            record_pipeline_results.append(result)
            processed_count += 1
        except Exception as e:
            failed_count += 1
            print(f"Failed to process record {record.source_id}: {e}")
    
    # Step 5: 更新 corpus memory
    corpus_memory_state, memory_summary = run_n13b_3_corpus_memory_observation(
        record_pipeline_results=record_pipeline_results,
    )
    
    # Step 6: 汇总统计
    selected_record_count = len(selected_records)
    
    # 聚合各 record 的统计
    total_language_frame_count = sum(r["language_frame_count"] for r in record_pipeline_results)
    total_language_occurrence_count = sum(r["language_occurrence_count"] for r in record_pipeline_results)
    total_language_hierarchy_edge_count = sum(r["language_hierarchy_edge_count"] for r in record_pipeline_results)
    total_language_exposure_count = sum(r["language_exposure_count"] for r in record_pipeline_results)
    total_language_trace_count = sum(r["language_trace_count"] for r in record_pipeline_results)
    total_context_bundle_count = sum(r["language_context_bundle_count"] for r in record_pipeline_results)
    total_language_prestate_candidate_count = sum(r["language_prestate_candidate_count"] for r in record_pipeline_results)
    total_raw_text_leak_count = sum(r["raw_text_leak_count"] for r in record_pipeline_results)
    
    # 统计有特定结构的 record 数量
    record_with_frame_count = sum(1 for r in record_pipeline_results if r["language_frame_count"] > 0)
    record_with_hierarchy_count = sum(1 for r in record_pipeline_results if r["language_hierarchy_edge_count"] > 0)
    record_with_prestate_count = sum(1 for r in record_pipeline_results if r["language_prestate_candidate_count"] > 0)
    
    # 统计 domain 和 topic cluster
    domains = set(r["domain"] for r in record_pipeline_results)
    topic_clusters = set(r["topic_cluster"] for r in record_pipeline_results)
    
    # ready flag 计算
    n13b_3_ready_flag = (
        processed_count == selected_record_count
        and failed_count == 0
        and selected_record_count > 0
        and total_language_frame_count > 0
        and total_language_occurrence_count > 0
        and total_language_hierarchy_edge_count > 0
        and total_language_exposure_count > 0
        and total_language_trace_count > 0
        and total_context_bundle_count > 0
        and total_language_prestate_candidate_count > 0
        and record_with_frame_count == selected_record_count
        and record_with_hierarchy_count == selected_record_count
        and record_with_prestate_count == selected_record_count
        and memory_summary["n13b_3_record_with_attractor_prestate_count"] > 0
        and memory_summary["n13b_3_language_attractor_prestate_count"] > 0
        and total_raw_text_leak_count == 0
        and memory_summary["n13b_3_corpus_memory_raw_text_leak_count"] == 0
    )
    
    summary = {
        "n13b_3_ready_flag": n13b_3_ready_flag,
        "n13b_3_selected_record_count": selected_record_count,
        "n13b_3_processed_record_count": processed_count,
        "n13b_3_failed_record_count": failed_count,
        "n13b_3_topic_cluster_count": len(topic_clusters),
        "n13b_3_domain_count": len(domains),
        "n13b_3_language_frame_count": total_language_frame_count,
        "n13b_3_language_occurrence_count": total_language_occurrence_count,
        "n13b_3_language_hierarchy_edge_count": total_language_hierarchy_edge_count,
        "n13b_3_language_exposure_count": total_language_exposure_count,
        "n13b_3_language_trace_count": total_language_trace_count,
        "n13b_3_context_bundle_count": total_context_bundle_count,
        "n13b_3_language_prestate_candidate_count": total_language_prestate_candidate_count,
        "n13b_3_record_with_frame_count": record_with_frame_count,
        "n13b_3_record_with_hierarchy_count": record_with_hierarchy_count,
        "n13b_3_record_with_prestate_count": record_with_prestate_count,
        "n13b_3_record_with_short_memory_count": memory_summary["n13b_3_record_with_short_memory_count"],
        "n13b_3_record_with_family_count": memory_summary["n13b_3_record_with_family_count"],
        "n13b_3_record_with_slow_memory_count": memory_summary["n13b_3_record_with_slow_memory_count"],
        "n13b_3_record_with_attractor_prestate_count": memory_summary["n13b_3_record_with_attractor_prestate_count"],
        "n13b_3_language_short_memory_count": memory_summary["n13b_3_language_short_memory_count"],
        "n13b_3_language_family_count": memory_summary["n13b_3_language_family_count"],
        "n13b_3_language_slow_memory_count": memory_summary["n13b_3_language_slow_memory_count"],
        "n13b_3_language_attractor_prestate_count": memory_summary["n13b_3_language_attractor_prestate_count"],
        "n13b_3_raw_text_leak_count": total_raw_text_leak_count,
        "n13b_3_corpus_memory_raw_text_leak_count": memory_summary["n13b_3_corpus_memory_raw_text_leak_count"],
    }
    
    return summary


# ============================================================
# N13b.4 Stable Projection Scaling Observation
# ============================================================

def collect_n13b_4_stable_projection_inputs(
    record_pipeline_results: list[dict],
) -> tuple:
    """
    N13b.4 Helper: 收集 stable projection 输入。
    
    要求：
    - 汇总所有 record 的 language_prestate_candidates
    - 建立 candidate_signature → source_id / domain / topic_cluster 的来源映射
    - 如果同一个 candidate_signature 出现在多个 record，来源信息要累计
    - topic_cluster / domain 只用于 summary，不参与 stable key
    
    Returns:
        tuple: (all_candidates, source_map)
        - all_candidates: 所有 candidates 列表
        - source_map: dict[candidate_signature] -> {source_ids, domains, topic_clusters}
    """
    from typing import Dict, Set
    
    all_candidates = []
    source_map: Dict[tuple, dict] = {}
    
    for result in record_pipeline_results:
        candidates = result.get("language_prestate_candidates", [])
        source_id = result.get("source_id", "")
        domain = result.get("domain", "")
        topic_cluster = result.get("topic_cluster", "")
        
        for candidate in candidates:
            all_candidates.append(candidate)
            
            sig = candidate.candidate_signature
            if sig not in source_map:
                source_map[sig] = {
                    "source_ids": set(),
                    "domains": set(),
                    "topic_clusters": set(),
                }
            
            source_map[sig]["source_ids"].add(source_id)
            source_map[sig]["domains"].add(domain)
            source_map[sig]["topic_clusters"].add(topic_cluster)
    
    return all_candidates, source_map


def build_n13b_4_stable_language_structures(
    all_candidates: list[LanguagePrestateCandidate],
    source_map: dict,
) -> list:
    """
    N13b.4 Helper: 构造 stable language structures。
    
    复用 N12.6 的 stable projection helper：
    - build_stable_language_structure_key
    - build_stable_language_structure_item
    
    要求：
    - stable_key 不包含 raw_text / normalized_text
    - stable_key 不包含 source_id / topic_cluster / domain
    - source_tags 使用 source_id
    - 不写 state，不写 registry
    
    Returns:
        list[StableLanguageStructureItem]
    """
    # 按 candidate_signature 分组，构建 stable structures
    signature_to_candidates: Dict[tuple, list] = {}
    signature_to_source_info: Dict[tuple, dict] = {}
    
    for candidate in all_candidates:
        sig = candidate.candidate_signature
        if sig not in signature_to_candidates:
            signature_to_candidates[sig] = []
            signature_to_source_info[sig] = source_map.get(sig, {})
        signature_to_candidates[sig].append(candidate)
    
    stable_structures = []
    
    for sig, candidates in signature_to_candidates.items():
        # 使用第一个 candidate 构建 stable key
        first_candidate = candidates[0]
        stable_key = build_stable_language_structure_key(first_candidate)
        
        # 收集 source_tags（去重后排序）
        source_info = signature_to_source_info.get(sig, {})
        source_ids = sorted(source_info.get("source_ids", set()))
        
        # 构建 stable structure item
        # 注意：这里简化处理，member_count 为该 signature 出现的次数
        stable_item = StableLanguageStructureItem(
            stable_key=stable_key,
            candidate_type=first_candidate.candidate_type,
            source_bundle_type=first_candidate.source_bundle_type,
            parent_frame_type=first_candidate.parent_frame_type,
            child_frame_type_set=tuple(sorted(set(first_candidate.child_frame_types))),
            child_count_bucket=bucket_language_child_count(len(first_candidate.child_frame_types)),
            member_count=len(candidates),
            source_tags=tuple(source_ids),
            source_candidate_signatures=(sig,),
            first_seen_sample_index=0,
            last_seen_sample_index=len(source_ids) - 1,
        )
        
        stable_structures.append(stable_item)
    
    return stable_structures


# @FUNCTION: collect_n13b_4_stable_projection_summary
# @LINE: ~5624
# @INPUT: all_candidates (list), stable_language_structures (list), source_map (dict), selected_record_count (int)
# @OUTPUT: dict - N13b.4 summary with reuse ratios, cluster stats, ready_flag
# @DEPENDENCIES: none (pure aggregation function)
# @SIDE_EFFECTS: none (pure function)
def collect_n13b_4_stable_projection_summary(
    all_candidates: list[LanguagePrestateCandidate],
    stable_language_structures: list,
    source_map: dict,
    selected_record_count: int,
) -> dict:
    """
    N13b.4 Helper: 收集 stable projection summary。
    
    统计字段包括：
    - n13b_4_selected_record_count
    - n13b_4_prestate_candidate_count
    - n13b_4_stable_signature_count
    - n13b_4_stable_signature_reused_count
    - n13b_4_stable_reuse_ratio
    - n13b_4_cross_record_reused_count
    - n13b_4_cross_record_reuse_ratio
    - n13b_4_cluster_max_member_count
    - n13b_4_cluster_avg_member_count
    - n13b_4_cluster_max_record_count
    - n13b_4_cluster_max_topic_count
    - n13b_4_cluster_max_domain_count
    - n13b_4_overfine_watch_count
    - n13b_4_overmerge_watch_count
    - n13b_4_raw_text_leak_count
    - n13b_4_ready_flag
    """
    prestate_candidate_count = len(all_candidates)
    stable_signature_count = len(stable_language_structures)
    
    # stable_signature_reused_count: sum(max(0, member_count - 1))
    stable_signature_reused_count = sum(
        max(0, item.member_count - 1)
        for item in stable_language_structures
    )
    
    # stable_reuse_ratio
    stable_reuse_ratio = stable_signature_reused_count / max(1, prestate_candidate_count)
    
    # cross_record_reused_count: stable structure 覆盖 source_id 数量 > 1 的数量
    cross_record_reused_count = sum(
        1 for item in stable_language_structures
        if len(item.source_tags) > 1
    )
    
    # cross_record_reuse_ratio
    cross_record_reuse_ratio = cross_record_reused_count / max(1, stable_signature_count)
    
    # cluster 统计
    member_counts = [item.member_count for item in stable_language_structures]
    cluster_max_member_count = max(member_counts) if member_counts else 0
    cluster_avg_member_count = (
        sum(member_counts) / len(member_counts) if member_counts else 0.0
    )
    
    # cluster_max_record_count: 单个 cluster 覆盖的最大 source_id 数量
    cluster_record_counts = [len(item.source_tags) for item in stable_language_structures]
    cluster_max_record_count = max(cluster_record_counts) if cluster_record_counts else 0
    
    # cluster_max_topic_count / cluster_max_domain_count
    cluster_topic_counts = []
    cluster_domain_counts = []
    
    for item in stable_language_structures:
        # 从 source_map 中获取该 cluster 覆盖的 topic/domain
        sigs = item.source_candidate_signatures
        topics = set()
        domains = set()
        
        for sig in sigs:
            info = source_map.get(sig, {})
            topics.update(info.get("topic_clusters", set()))
            domains.update(info.get("domains", set()))
        
        cluster_topic_counts.append(len(topics))
        cluster_domain_counts.append(len(domains))
    
    cluster_max_topic_count = max(cluster_topic_counts) if cluster_topic_counts else 0
    cluster_max_domain_count = max(cluster_domain_counts) if cluster_domain_counts else 0
    
    # overfine_watch_count
    overfine_watch_count = 1 if stable_signature_count >= 0.9 * prestate_candidate_count else 0
    
    # overmerge_watch_count
    overmerge_watch_count = 0
    threshold_member = 0.25 * prestate_candidate_count
    
    for item in stable_language_structures:
        sigs = item.source_candidate_signatures
        topics = set()
        
        for sig in sigs:
            info = source_map.get(sig, {})
            topics.update(info.get("topic_clusters", set()))
        
        if item.member_count >= threshold_member and len(topics) >= 6:
            overmerge_watch_count += 1
    
    # raw_text_leak_count
    raw_text_leak_count = 0
    for item in stable_language_structures:
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            raw_text_leak_count += 1
    
    # ready flag
    n13b_4_ready_flag = (
        prestate_candidate_count > 0
        and stable_signature_count > 0
        and stable_signature_reused_count > 0
        and cross_record_reused_count > 0
        and stable_reuse_ratio > 0
        and raw_text_leak_count == 0
        and overfine_watch_count == 0
    )
    
    return {
        "n13b_4_selected_record_count": selected_record_count,
        "n13b_4_prestate_candidate_count": prestate_candidate_count,
        "n13b_4_stable_signature_count": stable_signature_count,
        "n13b_4_stable_signature_reused_count": stable_signature_reused_count,
        "n13b_4_stable_reuse_ratio": stable_reuse_ratio,
        "n13b_4_cross_record_reused_count": cross_record_reused_count,
        "n13b_4_cross_record_reuse_ratio": cross_record_reuse_ratio,
        "n13b_4_cluster_max_member_count": cluster_max_member_count,
        "n13b_4_cluster_avg_member_count": cluster_avg_member_count,
        "n13b_4_cluster_max_record_count": cluster_max_record_count,
        "n13b_4_cluster_max_topic_count": cluster_max_topic_count,
        "n13b_4_cluster_max_domain_count": cluster_max_domain_count,
        "n13b_4_overfine_watch_count": overfine_watch_count,
        "n13b_4_overmerge_watch_count": overmerge_watch_count,
        "n13b_4_raw_text_leak_count": raw_text_leak_count,
        "n13b_4_ready_flag": n13b_4_ready_flag,
    }


def run_n13b_4_stable_projection_scaling_observation(
    path: str = DEFAULT_N13B_JSONL_CORPUS_PATH,
) -> dict:
    """
    N13b.4 Main: Stable Projection Scaling Observation.
    
    流程：
    1. load_n13b_jsonl_corpus(path)
    2. 使用与 N13b.2 / N13b.3 相同默认 CorpusShardSpec
    3. select_n13b_corpus_shard
    4. 对 selected_records 逐条 run_n13b_3_record_language_pipeline
    5. collect_n13b_4_stable_projection_inputs
    6. 构造 stable_language_structures
    7. collect_n13b_4_stable_projection_summary
    8. 返回 summary
    
    Returns:
        dict: N13b.4 observation summary
    """
    # Step 1: 加载语料
    records, _ = load_n13b_jsonl_corpus(path)
    
    # Step 2: 定义 shard spec（与 N13b.2 / N13b.3 相同）
    shard_spec = CorpusShardSpec(
        shard_id="n13b_2_balanced_1mb_preview",
        selection_mode="balanced_by_topic",
        max_records=None,
        min_quality_score=0.93,
        records_per_topic_cluster=10,
    )
    
    # Step 3: 选择 shard
    selected_records, _, _ = select_n13b_corpus_shard(records, shard_spec)
    selected_record_count = len(selected_records)
    
    # Step 4: 逐条处理 record（复用 N13b.3 的 pipeline）
    record_pipeline_results = []
    
    for record in selected_records:
        try:
            result = run_n13b_3_record_language_pipeline(record)
            record_pipeline_results.append(result)
        except Exception as e:
            print(f"Failed to process record {record.source_id}: {e}")
    
    # Step 5: 收集 stable projection 输入
    all_candidates, source_map = collect_n13b_4_stable_projection_inputs(
        record_pipeline_results=record_pipeline_results,
    )
    
    # Step 6: 构造 stable language structures
    stable_language_structures = build_n13b_4_stable_language_structures(
        all_candidates=all_candidates,
        source_map=source_map,
    )
    
    # Step 7: 收集 summary
    summary = collect_n13b_4_stable_projection_summary(
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        source_map=source_map,
        selected_record_count=selected_record_count,
    )
    
    return summary


# ============================================================
# N13b.5 Semantic Scaling Observation (1MB Shard)
# ============================================================

def build_n13b_5_language_semantic_candidates(
    all_candidates: list[LanguagePrestateCandidate],
    stable_language_structures: list,
    source_map: dict | None = None,
) -> list:
    """
    N13b.5 Helper: 构造 semantic candidates。
    
    要求：
    - fine prestate candidate 与 stable_language_structure 做双读配对
    - 不修改 N13.1 原 helper
    - 不把 raw_text / normalized_text 放入 candidate
    - 不把 topic_cluster / domain 放入 candidate key
    - source_tags 优先从 source_map 获取，兜底从 stable structures 聚合
    
    Returns:
        list[LanguageSemanticBindingCandidate]
    """
    # 构建 stable_key → [stable_structures] 聚合映射
    stable_key_to_structures = {}
    for structure in stable_language_structures:
        stable_key_to_structures.setdefault(structure.stable_key, []).append(structure)
    
    semantic_candidates = []
    
    for candidate in all_candidates:
        # 尝试匹配 stable structure
        stable_key = build_stable_language_structure_key(candidate)
        
        if stable_key in stable_key_to_structures:
            stable_structures = stable_key_to_structures[stable_key]
            
            # 构建 semantic binding candidate
            # 复用 N13.1 的逻辑：fine_prestate_key + stable_key → binding_signature
            fine_prestate_key = (
                "language_prestate",
                candidate.candidate_type,
                candidate.candidate_signature,
            )
            fine_trace_signature = candidate.candidate_signature
            
            binding_signature = build_language_semantic_binding_signature(
                fine_prestate_key=fine_prestate_key,
                fine_trace_signature=fine_trace_signature,
                stable_key=stable_key,
            )
            
            # source_tags 优先从 source_map 获取
            source_info = (source_map or {}).get(candidate.candidate_signature, {})
            source_tags = tuple(sorted(source_info.get("source_ids", set())))
            
            # 如果 source_tags 为空，从 stable structures 聚合作为兜底
            if not source_tags:
                fallback_source_tags = set()
                for structure in stable_structures:
                    fallback_source_tags.update(getattr(structure, "source_tags", ()))
                source_tags = tuple(sorted(fallback_source_tags))
            
            # evidence_count 和 binding_strength 使用该 stable_key 下所有 structures 的 member_count 聚合值
            stable_member_count = sum(getattr(structure, "member_count", 0) for structure in stable_structures)
            
            semantic_candidate = LanguageSemanticBindingCandidate(
                candidate_key=("language_semantic_candidate", stable_key, fine_prestate_key),
                fine_prestate_key=fine_prestate_key,
                fine_trace_signature=fine_trace_signature,
                stable_key=stable_key,
                stable_language_key=stable_key,
                source_candidate_signature=candidate.candidate_signature,
                candidate_type=candidate.candidate_type,
                source_bundle_type=candidate.source_bundle_type,
                parent_frame_type=candidate.parent_frame_type,
                child_frame_type_set=tuple(sorted(set(candidate.child_frame_types))),
                child_count_bucket=bucket_language_child_count(len(candidate.child_frame_types)),
                source_tags=source_tags,
                source_sample_count=len(source_tags),
                evidence_count=stable_member_count,
                binding_signature=binding_signature,
                binding_strength=float(stable_member_count),
            )
            
            semantic_candidates.append(semantic_candidate)
    
    return semantic_candidates


# @FUNCTION: run_n13b_5_semantic_memory_observation
# @LINE: ~5921
# @INPUT: semantic_candidates (list) - list of language semantic candidates
# @OUTPUT: tuple (SemanticMemoryState, summary_dict) - populated semantic memory and stats
# @DEPENDENCIES: run_n13_2_language_semantic_binding_pipeline,
#                run_n13_3_language_semantic_attractor_pipeline,
#                run_n13_4_language_semantic_export_pipeline,
#                collect_n13b_5_semantic_memory_summary
# @SIDE_EFFECTS: creates temporary SemanticMemoryState, no global state modification
def run_n13b_5_semantic_memory_observation(
    semantic_candidates: list,
) -> tuple:
    """
    N13b.5 Helper: 独立 semantic memory observation。
    
    要求：
    - 初始化独立 SemanticMemoryState()
    - 不复用主线 state.semantic_memory
    - 复用现有 N13.2 / N13.3 / N13.4 helper
    - 不修改这些 helper 的定义和内部逻辑
    - 只在局部 semantic memory 中写入 binding / attractor / export
    - 不接 ExpansionMemoryState，不接 N14
    
    Returns:
        tuple: (SemanticMemoryState, summary_dict)
    """
    # 初始化独立 SemanticMemoryState
    temp_semantic_memory = SemanticMemoryState(
        semantic_binding_registry={},
        semantic_attractor_registry={},
        semantic_export_registry={},
    )
    
    # 构造最小临时 SystemState
    temp_state = SystemState(
        units=[],
        memory=None,
        phase=None,
        hierarchy=None,
        structure_memory=StructureMemoryState(
            short_memory={},
            slow_memory={},
            family_registry={},
            attractor_prestate_registry={},
            current_cycle_index=0,
        ),
        frame_memory=None,
        semantic_memory=temp_semantic_memory,
        expansion_memory=None,
        feedback_memory=None,
        step_index=0,
    )
    
    # N13.2: semantic binding
    temp_state, n13_2_summary = run_n13_2_language_semantic_binding_pipeline(
        state=temp_state,
        language_semantic_candidates=semantic_candidates,
    )
    
    # N13.3: semantic attractor
    temp_state, n13_3_summary = run_n13_3_language_semantic_attractor_pipeline(
        state=temp_state,
        language_semantic_candidates=semantic_candidates,
    )
    
    # N13.4: semantic export
    temp_state, n13_4_summary = run_n13_4_language_semantic_export_pipeline(
        state=temp_state,
    )
    
    # 合并 summary
    combined_summary = {
        **n13_2_summary,
        **n13_3_summary,
        **n13_4_summary,
    }
    
    return temp_state.semantic_memory, combined_summary


def collect_n13b_5_semantic_scaling_summary(
    selected_records: list,
    all_candidates: list[LanguagePrestateCandidate],
    stable_language_structures: list,
    semantic_candidates: list,
    semantic_memory,
    source_map: dict,
    semantic_summary: dict,
) -> dict:
    """
    N13b.5 Helper: 收集 semantic scaling summary。
    """
    selected_record_count = len(selected_records)
    prestate_candidate_count = len(all_candidates)
    stable_structure_count = len(stable_language_structures)
    
    # semantic counts
    semantic_candidate_count = len(semantic_candidates)
    semantic_binding_count = len(semantic_memory.semantic_binding_registry)
    semantic_attractor_count = len(semantic_memory.semantic_attractor_registry)
    semantic_export_count = len(semantic_memory.semantic_export_registry)
    
    # fine to stable mapping
    fine_to_stable_mapped_count = semantic_candidate_count
    unmapped_fine_count = prestate_candidate_count - fine_to_stable_mapped_count
    mapping_ratio = fine_to_stable_mapped_count / max(1, prestate_candidate_count)
    
    # binding with stable key count
    binding_with_stable_key_count = sum(
        1 for item in semantic_memory.semantic_binding_registry.values()
        if hasattr(item, 'semantic_key') and len(item.semantic_key) >= 2
    )
    
    # 构建 semantic_signature → source_tags 映射（从 semantic_candidates）
    sig_to_source_tags = {}
    for candidate in semantic_candidates:
        sig = candidate.binding_signature
        if sig not in sig_to_source_tags:
            sig_to_source_tags[sig] = set()
        # 直接使用 candidate 的 source_tags
        if hasattr(candidate, 'source_tags'):
            sig_to_source_tags[sig].update(candidate.source_tags)
    
    # binding source record count max
    # 通过 binding 的 semantic_signature 反查 candidate 的 source_tags
    binding_source_record_counts = []
    for item in semantic_memory.semantic_binding_registry.values():
        if hasattr(item, 'semantic_signature'):
            sig = item.semantic_signature
            source_ids = sig_to_source_tags.get(sig, set())
            if source_ids:
                binding_source_record_counts.append(len(source_ids))
    
    binding_source_record_count_max = max(binding_source_record_counts) if binding_source_record_counts else 0
    
    # attractor stats
    attractor_binding_counts = []
    attractor_cross_record_count = 0
    attractor_cross_topic_counts = []
    attractor_cross_domain_counts = []
    
    for item in semantic_memory.semantic_attractor_registry.values():
        if hasattr(item, 'binding_count'):
            attractor_binding_counts.append(item.binding_count)
        
        # 通过 attractor 的 source_semantic_keys 反查 binding，再反查 source_tags
        if hasattr(item, 'source_semantic_keys'):
            all_source_ids = set()
            all_topics = set()
            all_domains = set()
            
            for semantic_key in item.source_semantic_keys:
                # semantic_key 是 binding 的 key，从 registry 中获取 binding
                binding = semantic_memory.semantic_binding_registry.get(semantic_key)
                if binding and hasattr(binding, 'semantic_signature'):
                    sig = binding.semantic_signature
                    # 从 sig_to_source_tags 中获取 source_ids
                    source_ids = sig_to_source_tags.get(sig, set())
                    all_source_ids.update(source_ids)
                    
                    # 从 source_map 中获取 topic/domain
                    info = source_map.get(sig, {})
                    all_topics.update(info.get("topic_clusters", set()))
                    all_domains.update(info.get("domains", set()))
            
            # cross-record: 覆盖 source_id 数量 > 1
            if len(all_source_ids) > 1:
                attractor_cross_record_count += 1
            
            attractor_cross_topic_counts.append(len(all_topics))
            attractor_cross_domain_counts.append(len(all_domains))
    
    attractor_binding_count_total = sum(attractor_binding_counts) if attractor_binding_counts else 0
    attractor_binding_count_max = max(attractor_binding_counts) if attractor_binding_counts else 0
    attractor_binding_count_avg = (
        sum(attractor_binding_counts) / len(attractor_binding_counts)
        if attractor_binding_counts else 0.0
    )
    
    attractor_cross_topic_count_max = max(attractor_cross_topic_counts) if attractor_cross_topic_counts else 0
    attractor_cross_domain_count_max = max(attractor_cross_domain_counts) if attractor_cross_domain_counts else 0
    
    # overmerge watch
    attractor_overmerge_watch_count = 0
    threshold_binding = 0.25 * semantic_binding_count if semantic_binding_count > 0 else 0
    
    for item in semantic_memory.semantic_attractor_registry.values():
        binding_count = getattr(item, 'binding_count', 0)
        
        if hasattr(item, 'source_semantic_keys'):
            all_topics = set()
            
            for semantic_key in item.source_semantic_keys:
                binding = semantic_memory.semantic_binding_registry.get(semantic_key)
                if binding and hasattr(binding, 'semantic_signature'):
                    sig = binding.semantic_signature
                    info = source_map.get(sig, {})
                    all_topics.update(info.get("topic_clusters", set()))
            
            if binding_count >= threshold_binding and len(all_topics) >= 6:
                attractor_overmerge_watch_count += 1
    
    # export stats
    export_binding_counts = []
    export_strengths = []
    export_readinesses = []
    
    for item in semantic_memory.semantic_export_registry.values():
        if hasattr(item, 'binding_count'):
            export_binding_counts.append(item.binding_count)
        if hasattr(item, 'export_strength'):
            export_strengths.append(item.export_strength)
        # N13.4 中 expansion_readiness_score = attractor.attractor_strength
        if hasattr(item, 'expansion_readiness_score'):
            export_readinesses.append(item.expansion_readiness_score)
        elif hasattr(item, 'readiness_score'):
            # 备选字段名
            export_readinesses.append(item.readiness_score)
    
    export_binding_count_total = sum(export_binding_counts) if export_binding_counts else 0
    export_strength_max = max(export_strengths) if export_strengths else 0.0
    export_strength_avg = (
        sum(export_strengths) / len(export_strengths) if export_strengths else 0.0
    )
    export_readiness_max = max(export_readinesses) if export_readinesses else 0.0
    
    # raw text leak check
    raw_text_leak_count = 0
    
    # Check semantic candidates
    for candidate in semantic_candidates:
        if hasattr(candidate, 'raw_text') or hasattr(candidate, 'normalized_text'):
            raw_text_leak_count += 1
    
    # Check bindings
    for item in semantic_memory.semantic_binding_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            raw_text_leak_count += 1
    
    # Check attractors
    for item in semantic_memory.semantic_attractor_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            raw_text_leak_count += 1
    
    # Check exports
    for item in semantic_memory.semantic_export_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            raw_text_leak_count += 1
    
    # semantic label nonempty count
    semantic_label_nonempty_count = sum(
        1 for item in semantic_memory.semantic_binding_registry.values()
        if hasattr(item, 'semantic_label') and item.semantic_label
    )
    
    # ready flag
    n13b_5_ready_flag = (
        semantic_candidate_count > 0
        and semantic_binding_count > 0
        and semantic_attractor_count > 0
        and semantic_export_count > 0
        and fine_to_stable_mapped_count > 0
        and mapping_ratio > 0
        and binding_with_stable_key_count > 0
        and export_binding_count_total > 0
        and raw_text_leak_count == 0
        and semantic_label_nonempty_count == 0
    )
    
    return {
        "n13b_5_selected_record_count": selected_record_count,
        "n13b_5_prestate_candidate_count": prestate_candidate_count,
        "n13b_5_stable_structure_count": stable_structure_count,
        "n13b_5_semantic_candidate_count": semantic_candidate_count,
        "n13b_5_semantic_binding_count": semantic_binding_count,
        "n13b_5_semantic_attractor_count": semantic_attractor_count,
        "n13b_5_semantic_export_count": semantic_export_count,
        "n13b_5_fine_to_stable_mapped_count": fine_to_stable_mapped_count,
        "n13b_5_unmapped_fine_count": unmapped_fine_count,
        "n13b_5_mapping_ratio": mapping_ratio,
        "n13b_5_binding_with_stable_key_count": binding_with_stable_key_count,
        "n13b_5_binding_source_record_count_max": binding_source_record_count_max,
        "n13b_5_attractor_binding_count_total": attractor_binding_count_total,
        "n13b_5_attractor_binding_count_max": attractor_binding_count_max,
        "n13b_5_attractor_binding_count_avg": attractor_binding_count_avg,
        "n13b_5_attractor_cross_record_count": attractor_cross_record_count,
        "n13b_5_attractor_cross_topic_count_max": attractor_cross_topic_count_max,
        "n13b_5_attractor_cross_domain_count_max": attractor_cross_domain_count_max,
        "n13b_5_attractor_overmerge_watch_count": attractor_overmerge_watch_count,
        "n13b_5_export_binding_count_total": export_binding_count_total,
        "n13b_5_export_strength_max": export_strength_max,
        "n13b_5_export_strength_avg": export_strength_avg,
        "n13b_5_export_readiness_max": export_readiness_max,
        "n13b_5_raw_text_leak_count": raw_text_leak_count,
        "n13b_5_semantic_label_nonempty_count": semantic_label_nonempty_count,
        "n13b_5_ready_flag": n13b_5_ready_flag,
    }


def run_n13b_5_semantic_scaling_observation(
    path: str = DEFAULT_N13B_JSONL_CORPUS_PATH,
) -> dict:
    """
    N13b.5 Main: Semantic Scaling Observation.
    
    流程：
    1. load_n13b_jsonl_corpus(path)
    2. 使用默认 CorpusShardSpec
    3. select_n13b_corpus_shard 得到 selected_records
    4. 对 selected_records 逐条 run_n13b_3_record_language_pipeline
    5. collect_n13b_4_stable_projection_inputs
    6. 构造 stable_language_structures
    7. build_n13b_5_language_semantic_candidates
    8. run_n13b_5_semantic_memory_observation
    9. collect_n13b_5_semantic_scaling_summary
    10. 返回 summary
    
    Returns:
        dict: N13b.5 observation summary
    """
    # Step 1: 加载语料
    records, _ = load_n13b_jsonl_corpus(path)
    
    # Step 2: 定义 shard spec
    shard_spec = CorpusShardSpec(
        shard_id="n13b_2_balanced_1mb_preview",
        selection_mode="balanced_by_topic",
        max_records=None,
        min_quality_score=0.93,
        records_per_topic_cluster=10,
    )
    
    # Step 3: 选择 shard
    selected_records, _, _ = select_n13b_corpus_shard(records, shard_spec)
    
    # Step 4: 逐条处理 record
    record_pipeline_results = []
    
    for record in selected_records:
        try:
            result = run_n13b_3_record_language_pipeline(record)
            record_pipeline_results.append(result)
        except Exception as e:
            print(f"Failed to process record {record.source_id}: {e}")
    
    # Step 5: 收集 stable projection 输入
    all_candidates, source_map = collect_n13b_4_stable_projection_inputs(
        record_pipeline_results=record_pipeline_results,
    )
    
    # Step 6: 构造 stable language structures
    stable_language_structures = build_n13b_4_stable_language_structures(
        all_candidates=all_candidates,
        source_map=source_map,
    )
    
    # Step 7: 构造 semantic candidates
    semantic_candidates = build_n13b_5_language_semantic_candidates(
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        source_map=source_map,
    )
    
    # Step 8: semantic memory observation
    semantic_memory, semantic_summary = run_n13b_5_semantic_memory_observation(
        semantic_candidates=semantic_candidates,
    )
    
    # Step 9: 收集 summary
    summary = collect_n13b_5_semantic_scaling_summary(
        selected_records=selected_records,
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
        source_map=source_map,
        semantic_summary=semantic_summary,
    )
    
    return summary


# ============================================================
# N13b.6 Content-Aware Semantic Neighborhood Observation
# ============================================================

def build_n13b_6_record_content_profiles(
    selected_records: list,
) -> list[dict]:
    """
    N13b.6 Helper: 构造 record content profile。
    
    每条 record 生成：
    - source_id
    - topic_cluster
    - domain
    - content_tokens (过滤后的 tokens)
    - content_signature (hash of content_tokens)
    
    Returns:
        list[dict]
    """
    profiles = []
    
    for record in selected_records:
        # 过滤 content tokens
        content_tokens = [
            word for word in record.words
            if word not in LANGUAGE_CONTENT_STOPWORDS
            and len(word) >= LANGUAGE_CONTENT_MIN_TOKEN_LEN
        ]
        
        # 计算 content signature
        import hashlib
        content_str = "|".join(sorted(content_tokens))
        content_hash = hashlib.sha256(content_str.encode('utf-8')).hexdigest()
        
        profile = {
            "source_id": record.source_id,
            "topic_cluster": record.topic_cluster,
            "domain": record.domain,
            "content_tokens": set(content_tokens),
            "content_signature": content_hash,
        }
        
        profiles.append(profile)
    
    return profiles


def build_n13b_6_record_pairs(
    content_profiles: list[dict],
    max_pairs_per_type: int = 120,
) -> tuple[list[tuple], list[tuple]]:
    """
    N13b.6 Helper: 构造 similar / different pairs。
    
    similar pairs: 同 topic_cluster, content_overlap > 0
    different pairs: 不同 topic_cluster, 优先选 content_overlap 较低的 pair
    
    Returns:
        tuple: (similar_pairs, different_pairs)
        每个 pair 是 (profile_a, profile_b, overlap)
    """
    from itertools import combinations
    
    similar_pairs = []
    different_pairs = []
    
    # 按 topic_cluster 分组
    cluster_to_profiles = {}
    for profile in content_profiles:
        cluster = profile["topic_cluster"]
        if cluster not in cluster_to_profiles:
            cluster_to_profiles[cluster] = []
        cluster_to_profiles[cluster].append(profile)
    
    # 生成 similar pairs (同 cluster)
    for cluster, profiles in cluster_to_profiles.items():
        if len(profiles) < 2:
            continue
        
        for a, b in combinations(profiles, 2):
            tokens_a = a["content_tokens"]
            tokens_b = b["content_tokens"]
            
            intersection = tokens_a & tokens_b
            union = tokens_a | tokens_b
            overlap = len(intersection) / max(1, len(union))
            
            if overlap > 0:
                similar_pairs.append((a, b, overlap))
    
    # 生成 different pairs (不同 cluster)
    all_clusters = list(cluster_to_profiles.keys())
    if len(all_clusters) >= 2:
        for i in range(len(all_clusters)):
            for j in range(i + 1, len(all_clusters)):
                cluster_a = all_clusters[i]
                cluster_b = all_clusters[j]
                
                profiles_a = cluster_to_profiles[cluster_a]
                profiles_b = cluster_to_profiles[cluster_b]
                
                for a in profiles_a:
                    for b in profiles_b:
                        tokens_a = a["content_tokens"]
                        tokens_b = b["content_tokens"]
                        
                        intersection = tokens_a & tokens_b
                        union = tokens_a | tokens_b
                        overlap = len(intersection) / max(1, len(union))
                        
                        different_pairs.append((a, b, overlap))
    
    # 排序：similar_pairs 按 overlap 从高到低，different_pairs 按 overlap 从低到高
    similar_pairs.sort(key=lambda x: x[2], reverse=True)
    different_pairs.sort(key=lambda x: x[2], reverse=False)
    
    # 限制数量
    similar_pairs = similar_pairs[:max_pairs_per_type]
    different_pairs = different_pairs[:max_pairs_per_type]
    
    return similar_pairs, different_pairs


def build_n13b_6_record_semantic_neighborhoods(
    selected_records: list,
    semantic_candidates: list,
    semantic_memory,
) -> dict:
    """
    N13b.6 Helper: 构造 record semantic neighborhoods。
    
    用 semantic_candidates 的 source_tags 作为 source_id 入口，为每个 source_id 聚合三层 key：
    1. binding_keys: 从 semantic_candidate 对应的 semantic binding 取 key
       通过 semantic_candidate.binding_signature 与 binding.semantic_signature 对齐
    2. attractor_keys: 通过 semantic_attractor.source_semantic_keys 反查 binding key
    3. export_keys: 通过 semantic_export.semantic_attractor_key 反查
    
    Returns:
        dict[source_id] -> {binding_keys, attractor_keys, export_keys}
    """
    # Step 1: 构建 binding_signature → source_ids 映射（从 semantic_candidates）
    binding_sig_to_source_ids = {}
    for candidate in semantic_candidates:
        if hasattr(candidate, 'binding_signature') and hasattr(candidate, 'source_tags'):
            sig = candidate.binding_signature
            if sig not in binding_sig_to_source_ids:
                binding_sig_to_source_ids[sig] = set()
            binding_sig_to_source_ids[sig].update(candidate.source_tags)
    
    # Step 2: 初始化 neighborhoods
    neighborhoods = {}
    for record in selected_records:
        neighborhoods[record.source_id] = {
            "binding_keys": set(),
            "attractor_keys": set(),
            "export_keys": set(),
        }
    
    # Step 3: 从 bindings 聚合 binding_keys
    # 通过 binding.semantic_signature 对齐到 source_ids
    for binding_key, binding_item in semantic_memory.semantic_binding_registry.items():
        if hasattr(binding_item, 'semantic_signature'):
            sig = binding_item.semantic_signature
            source_ids = binding_sig_to_source_ids.get(sig, set())
            
            for source_id in source_ids:
                if source_id in neighborhoods:
                    neighborhoods[source_id]["binding_keys"].add(binding_key)
    
    # Step 4: 从 attractors 聚合 attractor_keys
    # 通过 attractor.source_semantic_keys → binding_key → binding.semantic_signature → source_ids
    for attractor_key, attractor_item in semantic_memory.semantic_attractor_registry.items():
        if hasattr(attractor_item, 'source_semantic_keys'):
            for binding_key in attractor_item.source_semantic_keys:
                binding = semantic_memory.semantic_binding_registry.get(binding_key)
                if binding and hasattr(binding, 'semantic_signature'):
                    sig = binding.semantic_signature
                    source_ids = binding_sig_to_source_ids.get(sig, set())
                    
                    for source_id in source_ids:
                        if source_id in neighborhoods:
                            neighborhoods[source_id]["attractor_keys"].add(attractor_key)
    
    # Step 5: 从 exports 聚合 export_keys
    # 通过 export.semantic_attractor_key → attractor → source_semantic_keys → binding → source_ids
    for export_key, export_item in semantic_memory.semantic_export_registry.items():
        if hasattr(export_item, 'semantic_attractor_key'):
            attractor_key = export_item.semantic_attractor_key
            attractor_item = semantic_memory.semantic_attractor_registry.get(attractor_key)
            
            if attractor_item and hasattr(attractor_item, 'source_semantic_keys'):
                for binding_key in attractor_item.source_semantic_keys:
                    binding = semantic_memory.semantic_binding_registry.get(binding_key)
                    if binding and hasattr(binding, 'semantic_signature'):
                        sig = binding.semantic_signature
                        source_ids = binding_sig_to_source_ids.get(sig, set())
                        
                        for source_id in source_ids:
                            if source_id in neighborhoods:
                                neighborhoods[source_id]["export_keys"].add(export_key)
    
    return neighborhoods


def collect_n13b_6_semantic_neighborhood_summary(
    selected_records: list,
    content_profiles: list[dict],
    similar_pairs: list[tuple],
    different_pairs: list[tuple],
    neighborhoods: dict,
    semantic_candidates: list,
    semantic_memory,
) -> dict:
    """
    N13b.6 Helper: 收集 semantic neighborhood summary。
    """
    selected_record_count = len(selected_records)
    topic_clusters = set(p["topic_cluster"] for p in content_profiles)
    topic_cluster_count = len(topic_clusters)
    content_profile_count = len(content_profiles)
    
    similar_pair_count = len(similar_pairs)
    different_pair_count = len(different_pairs)
    
    # Content overlap
    similar_content_overlaps = [overlap for _, _, overlap in similar_pairs]
    different_content_overlaps = [overlap for _, _, overlap in different_pairs]
    
    similar_content_overlap_avg = (
        sum(similar_content_overlaps) / len(similar_content_overlaps)
        if similar_content_overlaps else 0.0
    )
    different_content_overlap_avg = (
        sum(different_content_overlaps) / len(different_content_overlaps)
        if different_content_overlaps else 0.0
    )
    content_overlap_gap = similar_content_overlap_avg - different_content_overlap_avg
    
    # Binding neighborhood overlap
    def compute_neighborhood_overlap(neighbors_a, neighbors_b, key_type):
        set_a = neighbors_a.get(key_type, set())
        set_b = neighbors_b.get(key_type, set())
        
        if not set_a and not set_b:
            return 0.0
        
        intersection = set_a & set_b
        union = set_a | set_b
        
        return len(intersection) / max(1, len(union))
    
    similar_binding_overlaps = []
    different_binding_overlaps = []
    similar_attractor_overlaps = []
    different_attractor_overlaps = []
    similar_export_overlaps = []
    different_export_overlaps = []
    
    for profile_a, profile_b, _ in similar_pairs:
        source_id_a = profile_a["source_id"]
        source_id_b = profile_b["source_id"]
        
        neigh_a = neighborhoods.get(source_id_a, {})
        neigh_b = neighborhoods.get(source_id_b, {})
        
        similar_binding_overlaps.append(compute_neighborhood_overlap(neigh_a, neigh_b, "binding_keys"))
        similar_attractor_overlaps.append(compute_neighborhood_overlap(neigh_a, neigh_b, "attractor_keys"))
        similar_export_overlaps.append(compute_neighborhood_overlap(neigh_a, neigh_b, "export_keys"))
    
    for profile_a, profile_b, _ in different_pairs:
        source_id_a = profile_a["source_id"]
        source_id_b = profile_b["source_id"]
        
        neigh_a = neighborhoods.get(source_id_a, {})
        neigh_b = neighborhoods.get(source_id_b, {})
        
        different_binding_overlaps.append(compute_neighborhood_overlap(neigh_a, neigh_b, "binding_keys"))
        different_attractor_overlaps.append(compute_neighborhood_overlap(neigh_a, neigh_b, "attractor_keys"))
        different_export_overlaps.append(compute_neighborhood_overlap(neigh_a, neigh_b, "export_keys"))
    
    similar_binding_overlap_avg = (
        sum(similar_binding_overlaps) / len(similar_binding_overlaps)
        if similar_binding_overlaps else 0.0
    )
    different_binding_overlap_avg = (
        sum(different_binding_overlaps) / len(different_binding_overlaps)
        if different_binding_overlaps else 0.0
    )
    binding_neighborhood_gap = similar_binding_overlap_avg - different_binding_overlap_avg
    
    similar_attractor_overlap_avg = (
        sum(similar_attractor_overlaps) / len(similar_attractor_overlaps)
        if similar_attractor_overlaps else 0.0
    )
    different_attractor_overlap_avg = (
        sum(different_attractor_overlaps) / len(different_attractor_overlaps)
        if different_attractor_overlaps else 0.0
    )
    attractor_neighborhood_gap = similar_attractor_overlap_avg - different_attractor_overlap_avg
    
    similar_export_overlap_avg = (
        sum(similar_export_overlaps) / len(similar_export_overlaps)
        if similar_export_overlaps else 0.0
    )
    different_export_overlap_avg = (
        sum(different_export_overlaps) / len(different_export_overlaps)
        if different_export_overlaps else 0.0
    )
    export_neighborhood_gap = similar_export_overlap_avg - different_export_overlap_avg
    
    # overmerge watch
    overmerge_watch_count = 0
    if binding_neighborhood_gap > 0 and attractor_neighborhood_gap <= 0:
        overmerge_watch_count = 1
    
    # raw text leak check
    raw_text_leak_count = 0
    # Check neighborhoods (should not contain raw text)
    for source_id, neigh in neighborhoods.items():
        for key_type in ["binding_keys", "attractor_keys", "export_keys"]:
            keys = neigh.get(key_type, set())
            for key in keys:
                if isinstance(key, str) and ('raw_text' in key or 'normalized_text' in key):
                    raw_text_leak_count += 1
    
    # positive gap ready flag
    positive_gap_ready_flag = (
        content_overlap_gap > 0
        and binding_neighborhood_gap > 0
    )
    
    # ready flag
    n13b_6_ready_flag = (
        content_profile_count == selected_record_count
        and similar_pair_count > 0
        and different_pair_count > 0
        and content_overlap_gap > 0
        and binding_neighborhood_gap > 0
        and raw_text_leak_count == 0
    )
    
    # 诊断字段：统计覆盖情况
    # semantic candidate source record coverage
    semantic_candidate_source_ids = set()
    for candidate in semantic_candidates:
        if hasattr(candidate, 'source_tags'):
            semantic_candidate_source_ids.update(candidate.source_tags)
    n13b_6_semantic_candidate_source_record_coverage_count = len(semantic_candidate_source_ids)
    
    # binding source record coverage
    binding_source_ids = set()
    for binding_key, binding_item in semantic_memory.semantic_binding_registry.items():
        if hasattr(binding_item, 'semantic_signature'):
            sig = binding_item.semantic_signature
            for candidate in semantic_candidates:
                if hasattr(candidate, 'binding_signature') and candidate.binding_signature == sig:
                    if hasattr(candidate, 'source_tags'):
                        binding_source_ids.update(candidate.source_tags)
    n13b_6_binding_source_record_coverage_count = len(binding_source_ids)
    
    # neighborhood nonempty record count
    n13b_6_binding_neighborhood_nonempty_record_count = sum(
        1 for neigh in neighborhoods.values()
        if len(neigh.get("binding_keys", set())) > 0
    )
    n13b_6_attractor_neighborhood_nonempty_record_count = sum(
        1 for neigh in neighborhoods.values()
        if len(neigh.get("attractor_keys", set())) > 0
    )
    n13b_6_export_neighborhood_nonempty_record_count = sum(
        1 for neigh in neighborhoods.values()
        if len(neigh.get("export_keys", set())) > 0
    )
    
    # pair with nonempty neighborhood count
    n13b_6_pair_with_nonempty_binding_neighborhood_count = 0
    n13b_6_pair_with_nonempty_attractor_neighborhood_count = 0
    n13b_6_pair_with_nonempty_export_neighborhood_count = 0
    
    all_pairs = similar_pairs + different_pairs
    for profile_a, profile_b, _ in all_pairs:
        source_id_a = profile_a["source_id"]
        source_id_b = profile_b["source_id"]
        
        neigh_a = neighborhoods.get(source_id_a, {})
        neigh_b = neighborhoods.get(source_id_b, {})
        
        has_binding = (len(neigh_a.get("binding_keys", set())) > 0 or 
                      len(neigh_b.get("binding_keys", set())) > 0)
        has_attractor = (len(neigh_a.get("attractor_keys", set())) > 0 or 
                        len(neigh_b.get("attractor_keys", set())) > 0)
        has_export = (len(neigh_a.get("export_keys", set())) > 0 or 
                     len(neigh_b.get("export_keys", set())) > 0)
        
        if has_binding:
            n13b_6_pair_with_nonempty_binding_neighborhood_count += 1
        if has_attractor:
            n13b_6_pair_with_nonempty_attractor_neighborhood_count += 1
        if has_export:
            n13b_6_pair_with_nonempty_export_neighborhood_count += 1
    
    return {
        "n13b_6_selected_record_count": selected_record_count,
        "n13b_6_topic_cluster_count": topic_cluster_count,
        "n13b_6_content_profile_count": content_profile_count,
        "n13b_6_similar_pair_count": similar_pair_count,
        "n13b_6_different_pair_count": different_pair_count,
        "n13b_6_similar_content_overlap_avg": similar_content_overlap_avg,
        "n13b_6_different_content_overlap_avg": different_content_overlap_avg,
        "n13b_6_content_overlap_gap": content_overlap_gap,
        "n13b_6_similar_binding_overlap_avg": similar_binding_overlap_avg,
        "n13b_6_different_binding_overlap_avg": different_binding_overlap_avg,
        "n13b_6_binding_neighborhood_gap": binding_neighborhood_gap,
        "n13b_6_similar_attractor_overlap_avg": similar_attractor_overlap_avg,
        "n13b_6_different_attractor_overlap_avg": different_attractor_overlap_avg,
        "n13b_6_attractor_neighborhood_gap": attractor_neighborhood_gap,
        "n13b_6_similar_export_overlap_avg": similar_export_overlap_avg,
        "n13b_6_different_export_overlap_avg": different_export_overlap_avg,
        "n13b_6_export_neighborhood_gap": export_neighborhood_gap,
        "n13b_6_positive_gap_ready_flag": positive_gap_ready_flag,
        "n13b_6_overmerge_watch_count": overmerge_watch_count,
        "n13b_6_raw_text_leak_count": raw_text_leak_count,
        "n13b_6_semantic_candidate_source_record_coverage_count": n13b_6_semantic_candidate_source_record_coverage_count,
        "n13b_6_binding_source_record_coverage_count": n13b_6_binding_source_record_coverage_count,
        "n13b_6_binding_neighborhood_nonempty_record_count": n13b_6_binding_neighborhood_nonempty_record_count,
        "n13b_6_attractor_neighborhood_nonempty_record_count": n13b_6_attractor_neighborhood_nonempty_record_count,
        "n13b_6_export_neighborhood_nonempty_record_count": n13b_6_export_neighborhood_nonempty_record_count,
        "n13b_6_pair_with_nonempty_binding_neighborhood_count": n13b_6_pair_with_nonempty_binding_neighborhood_count,
        "n13b_6_pair_with_nonempty_attractor_neighborhood_count": n13b_6_pair_with_nonempty_attractor_neighborhood_count,
        "n13b_6_pair_with_nonempty_export_neighborhood_count": n13b_6_pair_with_nonempty_export_neighborhood_count,
        "n13b_6_ready_flag": n13b_6_ready_flag,
    }


# ============================================================================
# [OBSERVATION_FUNCTIONS] - Analysis and Observation Functions
# ============================================================================
# Functions that perform analysis, observation, and statistical collection.
# Organized by analysis type:
#   1. Content-Aware Analysis (run_n13b_6_content_aware_semantic_neighborhood_observation)
#   2. Semantic Audit (run_n13b_7_semantic_audit_observation)
#   3. Scaling Analysis (various collect_*_summary functions)
# ============================================================================

def run_n13b_6_content_aware_semantic_neighborhood_observation(
    path: str = DEFAULT_N13B_JSONL_CORPUS_PATH,
) -> dict:
    """
    N13b.6 Main: Content-Aware Semantic Neighborhood Observation.
    
    流程复用 N13b.5：
    selected_records
    → record_pipeline_results
    → stable projection
    → semantic candidates
    → semantic memory
    → content profiles
    → similar / different pairs
    → semantic neighborhoods
    → N13b.6 summary
    
    Returns:
        dict: N13b.6 observation summary
    """
    # Step 1-4: 复用 N13b.5 的流程
    records, _ = load_n13b_jsonl_corpus(path)
    
    shard_spec = CorpusShardSpec(
        shard_id="n13b_2_balanced_1mb_preview",
        selection_mode="balanced_by_topic",
        max_records=None,
        min_quality_score=0.93,
        records_per_topic_cluster=10,
    )
    
    selected_records, _, _ = select_n13b_corpus_shard(records, shard_spec)
    
    # 逐条处理 record
    record_pipeline_results = []
    for record in selected_records:
        try:
            result = run_n13b_3_record_language_pipeline(record)
            record_pipeline_results.append(result)
        except Exception as e:
            print(f"Failed to process record {record.source_id}: {e}")
    
    # 收集 stable projection 输入
    all_candidates, source_map = collect_n13b_4_stable_projection_inputs(
        record_pipeline_results=record_pipeline_results,
    )
    
    # 构造 stable language structures
    stable_language_structures = build_n13b_4_stable_language_structures(
        all_candidates=all_candidates,
        source_map=source_map,
    )
    
    # 构造 semantic candidates
    semantic_candidates = build_n13b_5_language_semantic_candidates(
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        source_map=source_map,
    )
    
    # semantic memory observation
    semantic_memory, semantic_summary = run_n13b_5_semantic_memory_observation(
        semantic_candidates=semantic_candidates,
    )
    
    # Step 5: 构造 content profiles
    content_profiles = build_n13b_6_record_content_profiles(selected_records)
    
    # Step 6: 构造 pairs
    similar_pairs, different_pairs = build_n13b_6_record_pairs(content_profiles)
    
    # Step 7: 构造 semantic neighborhoods
    neighborhoods = build_n13b_6_record_semantic_neighborhoods(
        selected_records=selected_records,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
    )
    
    # Step 8: 收集 summary
    summary = collect_n13b_6_semantic_neighborhood_summary(
        selected_records=selected_records,
        content_profiles=content_profiles,
        similar_pairs=similar_pairs,
        different_pairs=different_pairs,
        neighborhoods=neighborhoods,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
    )
    
    return summary


def run_n13b_7_semantic_audit_observation(
    path: str = DEFAULT_N13B_JSONL_CORPUS_PATH,
) -> dict:
    """
    N13b.7 Main: Semantic Audit Summary.
    
    复用 N13b.6 已经生成的 semantic_memory 和 neighborhood summary。
    只增加观测值，不重新计算。
    
    Returns:
        dict: N13b.7 audit summary
    """
    # Step 1-8: 复用 N13b.6 的完整流程
    records, _ = load_n13b_jsonl_corpus(path)
    
    shard_spec = CorpusShardSpec(
        shard_id="n13b_2_balanced_1mb_preview",
        selection_mode="balanced_by_topic",
        max_records=None,
        min_quality_score=0.93,
        records_per_topic_cluster=10,
    )
    
    selected_records, _, _ = select_n13b_corpus_shard(records, shard_spec)
    
    # 逐条处理 record
    record_pipeline_results = []
    for record in selected_records:
        try:
            result = run_n13b_3_record_language_pipeline(record)
            record_pipeline_results.append(result)
        except Exception as e:
            print(f"Failed to process record {record.source_id}: {e}")
    
    # 收集 stable projection 输入
    all_candidates, source_map = collect_n13b_4_stable_projection_inputs(
        record_pipeline_results=record_pipeline_results,
    )
    
    # 构造 stable language structures
    stable_language_structures = build_n13b_4_stable_language_structures(
        all_candidates=all_candidates,
        source_map=source_map,
    )
    
    # 构造 semantic candidates
    semantic_candidates = build_n13b_5_language_semantic_candidates(
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        source_map=source_map,
    )
    
    # semantic memory observation
    semantic_memory, semantic_summary = run_n13b_5_semantic_memory_observation(
        semantic_candidates=semantic_candidates,
    )
    
    # content profiles
    content_profiles = build_n13b_6_record_content_profiles(selected_records)
    
    # pairs
    similar_pairs, different_pairs = build_n13b_6_record_pairs(content_profiles)
    
    # semantic neighborhoods
    neighborhoods = build_n13b_6_record_semantic_neighborhoods(
        selected_records=selected_records,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
    )
    
    # N13b.6 summary
    n13b_6_summary = collect_n13b_6_semantic_neighborhood_summary(
        selected_records=selected_records,
        content_profiles=content_profiles,
        similar_pairs=similar_pairs,
        different_pairs=different_pairs,
        neighborhoods=neighborhoods,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
    )
    
    # N13b.7 audit summary (新增)
    n13b_7_summary = collect_n13b_7_semantic_audit_summary(
        semantic_memory=semantic_memory,
        n13b_6_summary=n13b_6_summary,
    )
    
    return n13b_7_summary


# ============================================================
# N13b.7 Semantic Audit Summary
# ============================================================

def collect_n13b_7_semantic_audit_summary(
    semantic_memory,
    n13b_6_summary: dict,
) -> dict:
    """
    N13b.7 Helper: 收集 semantic audit summary。
    
    只增加观测值，复用 N13b.6 已经生成的 semantic_memory 和 neighborhood summary。
    """
    # 从 semantic_memory 获取 attractor 统计
    attractor_binding_counts = []
    for item in semantic_memory.semantic_attractor_registry.values():
        if hasattr(item, 'binding_count'):
            attractor_binding_counts.append(item.binding_count)
    
    attractor_binding_count_total = sum(attractor_binding_counts) if attractor_binding_counts else 0
    attractor_binding_count_max = max(attractor_binding_counts) if attractor_binding_counts else 0
    attractor_binding_count_avg = (
        sum(attractor_binding_counts) / len(attractor_binding_counts)
        if attractor_binding_counts else 0.0
    )
    
    # attractor_concentration_ratio
    attractor_concentration_ratio = (
        attractor_binding_count_max / max(1, attractor_binding_count_total)
    )
    
    # 从 semantic_memory 获取 export 统计
    export_strengths = []
    export_strengths_normalized = []
    
    for item in semantic_memory.semantic_export_registry.values():
        if hasattr(item, 'export_strength'):
            export_strengths.append(item.export_strength)
            
            # export_strength_normalized = export_strength / max(1, binding_count)
            binding_count = getattr(item, 'binding_count', 1)
            normalized = item.export_strength / max(1, binding_count)
            export_strengths_normalized.append(normalized)
    
    export_strength_max = max(export_strengths) if export_strengths else 0.0
    export_strength_avg = (
        sum(export_strengths) / len(export_strengths) if export_strengths else 0.0
    )
    export_strength_normalized_max = max(export_strengths_normalized) if export_strengths_normalized else 0.0
    export_strength_normalized_avg = (
        sum(export_strengths_normalized) / len(export_strengths_normalized)
        if export_strengths_normalized else 0.0
    )
    
    # 从 n13b_6_summary 获取 neighborhood gaps
    binding_neighborhood_gap = n13b_6_summary.get("n13b_6_binding_neighborhood_gap", 0.0)
    attractor_neighborhood_gap = n13b_6_summary.get("n13b_6_attractor_neighborhood_gap", 0.0)
    export_neighborhood_gap = n13b_6_summary.get("n13b_6_export_neighborhood_gap", 0.0)
    
    # material_source_record_coverage_count = n13b_6_export_neighborhood_nonempty_record_count
    material_source_record_coverage_count = n13b_6_summary.get(
        "n13b_6_export_neighborhood_nonempty_record_count", 0
    )
    
    # raw_text_leak_count (检查 semantic_memory)
    raw_text_leak_count = 0
    
    # Check bindings
    for item in semantic_memory.semantic_binding_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            raw_text_leak_count += 1
    
    # Check attractors
    for item in semantic_memory.semantic_attractor_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            raw_text_leak_count += 1
    
    # Check exports
    for item in semantic_memory.semantic_export_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            raw_text_leak_count += 1
    
    # ready flag
    n13b_7_ready_flag = (
        binding_neighborhood_gap > 0
        and material_source_record_coverage_count > 0
        and raw_text_leak_count == 0
    )
    
    return {
        "n13b_7_ready_flag": n13b_7_ready_flag,
        "n13b_7_attractor_concentration_ratio": attractor_concentration_ratio,
        "n13b_7_attractor_binding_count_max": attractor_binding_count_max,
        "n13b_7_attractor_binding_count_avg": attractor_binding_count_avg,
        "n13b_7_export_strength_max": export_strength_max,
        "n13b_7_export_strength_avg": export_strength_avg,
        "n13b_7_export_strength_normalized_max": export_strength_normalized_max,
        "n13b_7_export_strength_normalized_avg": export_strength_normalized_avg,
        "n13b_7_binding_neighborhood_gap": binding_neighborhood_gap,
        "n13b_7_attractor_neighborhood_gap": attractor_neighborhood_gap,
        "n13b_7_export_neighborhood_gap": export_neighborhood_gap,
        "n13b_7_material_source_record_coverage_count": material_source_record_coverage_count,
        "n13b_7_raw_text_leak_count": raw_text_leak_count,
    }


# ============================================================
# N13b Shared Pipeline Context Builder
# ============================================================

# @FUNCTION: build_n13b_shared_pipeline_context
# @LINE: ~7006
# @INPUT: path (str) - JSONL corpus file path
# @OUTPUT: (context: N13bPipelineContext, n13b_8a_summary: dict, n13b_8b_summary: dict)
# @DEPENDENCIES: load_n13b_jsonl_corpus, select_n13b_corpus_shard, run_n13b_3_record_language_pipeline,
#                collect_n13b_4_stable_projection_inputs, stable projection functions,
#                build_n13b_5_language_semantic_candidates, run_n13b_5_semantic_memory_observation,
#                build_n13b_6_record_content_profiles, build_n13b_6_record_pairs,
#                build_n13b_6_record_semantic_neighborhoods, collect_n13b_6/7 summaries
# @SIDE_EFFECTS: prints progress messages, no disk I/O (memory-only)
# @PERF: ~40s total runtime (see n13b_8b_summary for breakdown)

# ============================================================================
# [PIPELINE_CORE] - Main Pipeline Processing Functions
# ============================================================================
# Core pipeline functions that orchestrate the entire N13b processing flow.
# Organized by pipeline stage:
#   1. Context Building (build_n13b_shared_pipeline_context)
#   2. Record Processing (run_n13b_3_record_language_pipeline)
#   3. Stable Projection (collect_n13b_4_stable_projection_summary)
#   4. Semantic Memory (run_n13b_5_semantic_memory_observation)
#   5. Neighborhood Analysis (run_n13b_6_content_aware_semantic_neighborhood_observation)
#   6. Audit Summary (run_n13b_7_semantic_audit_observation)
# ============================================================================

def build_n13b_shared_pipeline_context(
    path: str = DEFAULT_N13B_JSONL_CORPUS_PATH,
) -> Tuple[N13bPipelineContext, dict, dict]:
    """
    N13b Shared Pipeline Context Builder: 构建共享 pipeline context，减少重复计算。
    
    流程只跑一次：
    - load_n13b_jsonl_corpus
    - select_n13b_corpus_shard
    - run_n13b_3_record_language_pipeline
    - collect_n13b_4_stable_projection_inputs
    - stable projection
    - build_n13b_5_language_semantic_candidates
    - run_n13b_5_semantic_memory_observation
    - build_n13b_6_record_content_profiles
    - build_n13b_6_record_pairs
    - build_n13b_6_record_semantic_neighborhoods
    - collect_n13b_6_semantic_neighborhood_summary
    - collect_n13b_7_semantic_audit_summary
    
    Returns:
        N13bPipelineContext: 包含所有中间结果的共享 context
    """
    context = N13bPipelineContext()
    
    # 总计时器
    t_start = time.perf_counter()
    
    # Step 1-2: Load corpus + Select shard (load_and_select)
    t_load_start = time.perf_counter()
    # [DATA_FLOW] JSONL file -> records list
    records, _ = load_n13b_jsonl_corpus(path)
    
    # Step 2: Select shard
    shard_spec = CorpusShardSpec(
        shard_id="n13b_2_balanced_1mb_preview",
        selection_mode="balanced_by_topic",
        max_records=None,
        min_quality_score=0.93,
        records_per_topic_cluster=10,
    )
    
    # [DATA_FLOW] records -> selected_records (shard selection)
    selected_records, _, _ = select_n13b_corpus_shard(records, shard_spec)
    context.selected_records = selected_records
    t_load_end = time.perf_counter()
    n13b_8b_load_and_select_seconds = t_load_end - t_load_start
    
    # Step 3: Run record language pipeline (N13b.3)
    t_record_start = time.perf_counter()
    record_pipeline_results = []
    # [DATA_FLOW] selected_records -> record_pipeline_results (N13b.3 pipeline)
    for record in selected_records:
        try:
            result = run_n13b_3_record_language_pipeline(record)
            record_pipeline_results.append(result)
        except Exception as e:
            print(f"Failed to process record {record.source_id}: {e}")
    
    context.record_pipeline_results = record_pipeline_results
    t_record_end = time.perf_counter()
    n13b_8b_record_pipeline_seconds = t_record_end - t_record_start
    
    # Collect N13b.3 summary（复用原统计口径）
    # Step 5: 更新 corpus memory
    corpus_memory_state, memory_summary = run_n13b_3_corpus_memory_observation(
        record_pipeline_results=record_pipeline_results,
    )
    
    # Step 6: 汇总统计
    selected_record_count = len(selected_records)
    processed_count = len(record_pipeline_results)
    failed_count = selected_record_count - processed_count
    
    total_language_frame_count = sum(r["language_frame_count"] for r in record_pipeline_results)
    total_language_occurrence_count = sum(r["language_occurrence_count"] for r in record_pipeline_results)
    total_language_hierarchy_edge_count = sum(r["language_hierarchy_edge_count"] for r in record_pipeline_results)
    total_language_exposure_count = sum(r["language_exposure_count"] for r in record_pipeline_results)
    total_language_trace_count = sum(r["language_trace_count"] for r in record_pipeline_results)
    total_context_bundle_count = sum(r["language_context_bundle_count"] for r in record_pipeline_results)
    total_language_prestate_candidate_count = sum(r["language_prestate_candidate_count"] for r in record_pipeline_results)
    total_raw_text_leak_count = sum(r["raw_text_leak_count"] for r in record_pipeline_results)
    
    record_with_frame_count = sum(1 for r in record_pipeline_results if r["language_frame_count"] > 0)
    record_with_hierarchy_count = sum(1 for r in record_pipeline_results if r["language_hierarchy_edge_count"] > 0)
    record_with_prestate_count = sum(1 for r in record_pipeline_results if r["language_prestate_candidate_count"] > 0)
    
    domains = set(r["domain"] for r in record_pipeline_results)
    topic_clusters = set(r["topic_cluster"] for r in record_pipeline_results)
    
    n13b_3_ready_flag = (
        processed_count == selected_record_count
        and failed_count == 0
        and selected_record_count > 0
        and total_language_frame_count > 0
        and total_language_occurrence_count > 0
        and total_language_hierarchy_edge_count > 0
        and total_language_exposure_count > 0
        and total_language_trace_count > 0
        and total_context_bundle_count > 0
        and total_language_prestate_candidate_count > 0
        and record_with_frame_count == selected_record_count
        and record_with_hierarchy_count == selected_record_count
        and record_with_prestate_count == selected_record_count
        and memory_summary["n13b_3_record_with_attractor_prestate_count"] > 0
        and memory_summary["n13b_3_language_attractor_prestate_count"] > 0
        and total_raw_text_leak_count == 0
        and memory_summary["n13b_3_corpus_memory_raw_text_leak_count"] == 0
    )
    
    n13b_3_summary = {
        "n13b_3_ready_flag": n13b_3_ready_flag,
        "n13b_3_selected_record_count": selected_record_count,
        "n13b_3_processed_record_count": processed_count,
        "n13b_3_failed_record_count": failed_count,
        "n13b_3_topic_cluster_count": len(topic_clusters),
        "n13b_3_domain_count": len(domains),
        "n13b_3_language_frame_count": total_language_frame_count,
        "n13b_3_language_occurrence_count": total_language_occurrence_count,
        "n13b_3_language_hierarchy_edge_count": total_language_hierarchy_edge_count,
        "n13b_3_language_exposure_count": total_language_exposure_count,
        "n13b_3_language_trace_count": total_language_trace_count,
        "n13b_3_context_bundle_count": total_context_bundle_count,
        "n13b_3_language_prestate_candidate_count": total_language_prestate_candidate_count,
        "n13b_3_record_with_frame_count": record_with_frame_count,
        "n13b_3_record_with_hierarchy_count": record_with_hierarchy_count,
        "n13b_3_record_with_prestate_count": record_with_prestate_count,
        "n13b_3_record_with_short_memory_count": memory_summary["n13b_3_record_with_short_memory_count"],
        "n13b_3_record_with_family_count": memory_summary["n13b_3_record_with_family_count"],
        "n13b_3_record_with_slow_memory_count": memory_summary["n13b_3_record_with_slow_memory_count"],
        "n13b_3_record_with_attractor_prestate_count": memory_summary["n13b_3_record_with_attractor_prestate_count"],
        "n13b_3_language_short_memory_count": memory_summary["n13b_3_language_short_memory_count"],
        "n13b_3_language_family_count": memory_summary["n13b_3_language_family_count"],
        "n13b_3_language_slow_memory_count": memory_summary["n13b_3_language_slow_memory_count"],
        "n13b_3_language_attractor_prestate_count": memory_summary["n13b_3_language_attractor_prestate_count"],
        "n13b_3_raw_text_leak_count": total_raw_text_leak_count,
        "n13b_3_corpus_memory_raw_text_leak_count": memory_summary["n13b_3_corpus_memory_raw_text_leak_count"],
    }
    
    context.n13b_3_summary = n13b_3_summary
    
    # Step 4-5 + N13b.4 summary: stable_projection
    t_stable_start = time.perf_counter()
    # Step 4: Collect stable projection inputs (N13b.4)
    # [DATA_FLOW] record_pipeline_results -> all_candidates, source_map (N13b.4 inputs)
    all_candidates, source_map = collect_n13b_4_stable_projection_inputs(
        record_pipeline_results=record_pipeline_results,
    )
    
    context.all_candidates = all_candidates
    context.source_map = source_map
    
    # Step 5: Build stable language structures (N13b.4)
    # [DATA_FLOW] all_candidates + source_map -> stable_language_structures (stable projection)
    stable_language_structures = build_n13b_4_stable_language_structures(
        all_candidates=all_candidates,
        source_map=source_map,
    )
    
    context.stable_language_structures = stable_language_structures
    
    # Collect N13b.4 summary（复用 collect_n13b_4_stable_projection_summary）
    n13b_4_summary = collect_n13b_4_stable_projection_summary(
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        source_map=source_map,
        selected_record_count=len(selected_records),
    )
    context.n13b_4_summary = n13b_4_summary
    t_stable_end = time.perf_counter()
    n13b_8b_stable_projection_seconds = t_stable_end - t_stable_start
    
    # Step 6-7 + N13b.5 summary: semantic_memory
    t_semantic_start = time.perf_counter()
    # Step 6: Build semantic candidates (N13b.5)
    # [DATA_FLOW] all_candidates + stable_language_structures -> semantic_candidates (N13b.5)
    semantic_candidates = build_n13b_5_language_semantic_candidates(
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        source_map=source_map,
    )
    
    context.semantic_candidates = semantic_candidates
    
    # Step 7: Semantic memory observation (N13b.5)
    # [DATA_FLOW] semantic_candidates -> semantic_memory (binding/attractor/export)
    semantic_memory, semantic_summary = run_n13b_5_semantic_memory_observation(
        semantic_candidates=semantic_candidates,
    )
    
    context.semantic_memory = semantic_memory
    
    # Collect N13b.5 summary
    n13b_5_summary = collect_n13b_5_semantic_scaling_summary(
        selected_records=selected_records,
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
        source_map=source_map,
        semantic_summary=semantic_summary,
    )
    context.n13b_5_summary = n13b_5_summary
    t_semantic_end = time.perf_counter()
    n13b_8b_semantic_memory_seconds = t_semantic_end - t_semantic_start
    
    # Step 8-11: neighborhood
    t_neighborhood_start = time.perf_counter()
    # Step 8: Build content profiles (N13b.6)
    # [DATA_FLOW] selected_records -> content_profiles (N13b.6)
    content_profiles = build_n13b_6_record_content_profiles(selected_records)
    context.content_profiles = content_profiles
    
    # Step 9: Build pairs (N13b.6)
    # [DATA_FLOW] content_profiles -> similar_pairs, different_pairs (pairwise comparison)
    similar_pairs, different_pairs = build_n13b_6_record_pairs(content_profiles)
    context.similar_pairs = similar_pairs
    context.different_pairs = different_pairs
    
    # Step 10: Build semantic neighborhoods (N13b.6)
    # [DATA_FLOW] selected_records + semantic_candidates + semantic_memory -> neighborhoods
    neighborhoods = build_n13b_6_record_semantic_neighborhoods(
        selected_records=selected_records,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
    )
    
    context.record_neighborhoods = neighborhoods
    
    # Step 11: Collect N13b.6 summary
    n13b_6_summary = collect_n13b_6_semantic_neighborhood_summary(
        selected_records=selected_records,
        content_profiles=content_profiles,
        similar_pairs=similar_pairs,
        different_pairs=different_pairs,
        neighborhoods=neighborhoods,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
    )
    
    context.n13b_6_summary = n13b_6_summary
    t_neighborhood_end = time.perf_counter()
    n13b_8b_neighborhood_seconds = t_neighborhood_end - t_neighborhood_start
    
    # Step 12 + N13b.8b summary: audit_summary
    t_audit_start = time.perf_counter()
    # Step 12: Collect N13b.7 audit summary
    # [DATA_FLOW] semantic_memory + n13b_6_summary -> n13b_7_summary (audit)
    n13b_7_summary = collect_n13b_7_semantic_audit_summary(
        semantic_memory=semantic_memory,
        n13b_6_summary=n13b_6_summary,
    )
    
    context.n13b_7_summary = n13b_7_summary
    
    # Collect N13b.8a summary（自身 ready summary）
    context_built_flag = context.is_built()
    
    summary_complete_flag = (
        context.n13b_3_summary is not None
        and context.n13b_4_summary is not None
        and context.n13b_5_summary is not None
        and context.n13b_6_summary is not None
        and context.n13b_7_summary is not None
    )
    
    n13b_8a_ready_flag = (
        context_built_flag
        and context.n13b_3_summary is not None
        and context.n13b_4_summary is not None
        and context.n13b_5_summary is not None
        and context.n13b_6_summary is not None
        and context.n13b_7_summary is not None
    )
    
    n13b_8a_summary = {
        "n13b_8a_ready_flag": n13b_8a_ready_flag,
        "n13b_8a_context_built": context_built_flag,
        "n13b_8a_selected_record_count": len(context.selected_records),
        "n13b_8a_record_pipeline_result_count": len(context.record_pipeline_results),
        "n13b_8a_all_candidate_count": len(context.all_candidates),
        "n13b_8a_stable_structure_count": len(context.stable_language_structures),
        "n13b_8a_semantic_candidate_count": len(context.semantic_candidates),
        "n13b_8a_semantic_binding_count": len(context.semantic_memory.semantic_binding_registry) if context.semantic_memory else 0,
        "n13b_8a_content_profile_count": len(context.content_profiles),
        "n13b_8a_record_neighborhood_count": len(context.record_neighborhoods),
        "n13b_8a_has_n13b_3_summary": context.n13b_3_summary is not None,
        "n13b_8a_has_n13b_4_summary": context.n13b_4_summary is not None,
        "n13b_8a_has_n13b_5_summary": context.n13b_5_summary is not None,
        "n13b_8a_has_n13b_6_summary": context.n13b_6_summary is not None,
        "n13b_8a_has_n13b_7_summary": context.n13b_7_summary is not None,
        "n13b_8a_summary_complete_flag": summary_complete_flag,
    }
    
    # 总计时
    t_end = time.perf_counter()
    n13b_8b_total_runtime_seconds = t_end - t_start
    n13b_8b_audit_summary_seconds = t_end - t_audit_start
    
    # N13b.8b summary (timing + scale baseline)
    n13b_8b_summary = {
        # Timing fields
        "n13b_8b_total_runtime_seconds": n13b_8b_total_runtime_seconds,
        "n13b_8b_load_and_select_seconds": n13b_8b_load_and_select_seconds,
        "n13b_8b_record_pipeline_seconds": n13b_8b_record_pipeline_seconds,
        "n13b_8b_stable_projection_seconds": n13b_8b_stable_projection_seconds,
        "n13b_8b_semantic_memory_seconds": n13b_8b_semantic_memory_seconds,
        "n13b_8b_neighborhood_seconds": n13b_8b_neighborhood_seconds,
        "n13b_8b_audit_summary_seconds": n13b_8b_audit_summary_seconds,
        # Scale baseline fields
        "n13b_8b_selected_record_count": len(context.selected_records),
        "n13b_8b_record_pipeline_result_count": len(context.record_pipeline_results),
        "n13b_8b_all_candidate_count": len(context.all_candidates),
        "n13b_8b_stable_structure_count": len(context.stable_language_structures),
        "n13b_8b_semantic_candidate_count": len(context.semantic_candidates),
        "n13b_8b_semantic_binding_count": len(context.semantic_memory.semantic_binding_registry) if context.semantic_memory else 0,
        "n13b_8b_content_profile_count": len(context.content_profiles),
        "n13b_8b_record_neighborhood_count": len(context.record_neighborhoods),
    }
    
    return context, n13b_8a_summary, n13b_8b_summary

def normalize_chinese_text(text: str) -> str:
    """
    中文文本归一化。
    替换全角空格、strip、压缩连续空白。
    """
    if not isinstance(text, str):
        text = str(text)
    
    # 替换全角空格（U+3000）为普通空格
    text = text.replace('\u3000', ' ')
    
    # strip()
    text = text.strip()
    
    # 连续空白压成一个普通空格
    text = re.sub(r'\s+', ' ', text)
    
    return text


def build_language_frame_uid(
    frame_type: str,
    normalized_text: str,
    source_tag: str = "",
) -> str:
    """
    构造稳定语言帧 UID。
    不使用 Python hash，不绑定位置。
    """
    if frame_type not in LANGUAGE_FRAME_TYPES:
        raise ValueError(f"Invalid frame_type: {frame_type}. Must be one of {LANGUAGE_FRAME_TYPES}")
    
    if not normalized_text:
        raise ValueError("normalized_text cannot be empty")
    
    # UID 输入只使用 frame_type + normalized_text
    uid_input = f"{frame_type}:{normalized_text}"
    
    digest = hashlib.sha1(uid_input.encode('utf-8')).hexdigest()[:16]
    
    return f"language_frame:{frame_type}:{digest}"


def build_language_frame_item(
    frame_type: str,
    raw_text: str,
    source_tag: str = "",
) -> LanguageFrameItem:
    """
    构建语言帧项目。
    归一化文本并生成稳定 UID。
    """
    normalized_text = normalize_chinese_text(raw_text)
    
    if not normalized_text:
        raise ValueError("normalized_text is empty after normalization")
    
    language_frame_uid = build_language_frame_uid(frame_type, normalized_text, source_tag)
    
    return LanguageFrameItem(
        language_frame_uid=language_frame_uid,
        frame_type=frame_type,
        raw_text=raw_text,
        normalized_text=normalized_text,
        source_tag=source_tag,
    )


def validate_language_frame_item(item: LanguageFrameItem) -> None:
    """
    验证语言帧项目。
    检查 frame_type、文本和 UID 一致性。
    """
    if item.frame_type not in LANGUAGE_FRAME_TYPES:
        raise ValueError(f"Invalid frame_type: {item.frame_type}")
    
    if not isinstance(item.raw_text, str):
        raise ValueError(f"raw_text must be str, got {type(item.raw_text)}")
    
    if not item.normalized_text:
        raise ValueError("normalized_text is empty")
    
    if not item.language_frame_uid:
        raise ValueError("language_frame_uid is empty")
    
    # 重新构建 UID 并验证
    expected_uid = build_language_frame_uid(item.frame_type, item.normalized_text, item.source_tag)
    if expected_uid != item.language_frame_uid:
        raise ValueError(
            f"UID mismatch: expected {expected_uid}, got {item.language_frame_uid}"
        )


def check_language_frame_uid_stability() -> dict:
    """
    语言帧 UID 稳定性自检。
    验证同一文本生成相同 UID，不同 frame_type 生成不同 UID。
    """
    passed = True
    checked_case_count = 0
    
    try:
        # Case 1: 同一 raw_text 重复 build，uid 一致
        raw_text = "测试文本"
        item1 = build_language_frame_item("word", raw_text, "test")
        item2 = build_language_frame_item("word", raw_text, "test")
        if item1.language_frame_uid != item2.language_frame_uid:
            passed = False
            print(f"Case 1 failed: UIDs differ for same text")
        checked_case_count += 1
        
        # Case 2: 同一文本但 frame_type 不同，uid 不同
        item_char = build_language_frame_item("char", raw_text, "test")
        item_word = build_language_frame_item("word", raw_text, "test")
        if item_char.language_frame_uid == item_word.language_frame_uid:
            passed = False
            print(f"Case 2 failed: UIDs same for different frame types")
        checked_case_count += 1
        
        # Case 3: 全角空格和连续空白归一化后 uid 一致
        raw_text_with_spaces = "  测试  \u3000  文本  "
        item_normalized = build_language_frame_item("word", raw_text_with_spaces, "test")
        item_clean = build_language_frame_item("word", "测试 文本", "test")
        if item_normalized.language_frame_uid != item_clean.language_frame_uid:
            passed = False
            print(f"Case 3 failed: UIDs differ after normalization")
        checked_case_count += 1
        
        # Case 4: 空文本 build_language_frame_item 会抛 ValueError
        try:
            build_language_frame_item("word", "", "test")
            passed = False
            print(f"Case 4 failed: Empty text should raise ValueError")
        except ValueError:
            pass  # Expected
        checked_case_count += 1
        
        # Case 5: 非法 frame_type 会抛 ValueError
        try:
            build_language_frame_item("invalid_type", "测试", "test")
            passed = False
            print(f"Case 5 failed: Invalid frame_type should raise ValueError")
        except ValueError:
            pass  # Expected
        checked_case_count += 1
        
    except Exception as e:
        print(f"Stability check error: {e}")
        passed = False
    
    return {
        "language_frame_uid_stability_check_passed": passed,
        "checked_case_count": checked_case_count,
    }


# ============================================================
# Language Sample Input Helpers
# ============================================================

def resolve_local_text_path(path: str) -> Path:
    """
    N10.2.1 解析本地文本文件路径
    
    逻辑：
    - 先把 path 转成 Path
    - 如果是绝对路径，直接返回
    - 如果不是绝对路径，优先按当前 py 文件所在目录拼接
    - 如果该路径存在，返回它
    - 如果不存在，再按当前工作目录拼接
    - 如果该路径存在，返回它
    - 如果仍不存在，返回当前 py 文件所在目录拼接出的路径，让后续 open() 抛 FileNotFoundError
    
    Args:
        path: 文件路径字符串
        
    Returns:
        Path 对象
    """
    p = Path(path)
    
    # 如果是绝对路径，直接返回
    if p.is_absolute():
        return p
    
    # 优先按当前 py 文件所在目录拼接
    script_dir = Path(__file__).resolve().parent
    script_path = script_dir / path
    if script_path.exists():
        return script_path
    
    # 再按当前工作目录拼接
    cwd_path = Path.cwd() / path
    if cwd_path.exists():
        return cwd_path
    
    # 如果仍不存在，返回当前 py 文件所在目录拼接出的路径
    return script_path


def load_text_file(path: str) -> str:
    """
    N10.2.1 加载文本文件
    
    逻辑：
    - 使用 resolve_local_text_path(path)
    - 使用 encoding="utf-8"
    - 读取并返回全文字符串
    
    Args:
        path: 文件路径
        
    Returns:
        文件内容字符串
        
    Raises:
        FileNotFoundError: 如果文件不存在
    """
    resolved_path = resolve_local_text_path(path)
    with open(resolved_path, encoding="utf-8") as f:
        return f.read()


def load_word_candidates(path: str) -> tuple[list[str], dict]:
    """
    N10.2.1 加载单词候选列表
    
    逻辑：
    - 逐行读取，支持一词一行或一行多词（空白符分隔）
    - strip 空行
    - 过滤文件名/标题样式 token（如包含 ".txt" 或以 "中文语言帧小样本_" 开头）
    - 按出现顺序去重
    - 返回 unique_words 和 summary
    
    Args:
        path: 单词文件路径
        
    Returns:
        tuple: (unique_words, summary)
        - unique_words: 去重后的单词列表
        - summary: 包含统计信息的字典
    """
    from pathlib import Path
    import re

    words: list[str] = []
    seen: set[str] = set()
    raw_line_count = 0
    total_token_count = 0
    filtered_token_count = 0

    p = Path(path)
    if not p.exists():
        return [], {"raw_line_count": 0, "total_token_count": 0, "filtered_token_count": 0, "unique_word_candidate_count": 0}

    for raw_line in p.read_text(encoding="utf-8").splitlines():
        raw_line_count += 1
        line = raw_line.strip()
        if not line:
            continue

        for token in re.split(r"\s+", line):
            word = token.strip()
            if not word:
                continue
            total_token_count += 1
            
            # Filter out filenames or headers
            if ".txt" in word or word.startswith("中文语言帧小样本_"):
                filtered_token_count += 1
                continue

            if word not in seen:
                seen.add(word)
                words.append(word)

    summary = {
        "raw_line_count": raw_line_count,
        "total_token_count": total_token_count,
        "filtered_token_count": filtered_token_count,
        "unique_word_candidate_count": len(words),
    }
    
    return words, summary


def load_language_sample_inputs(
    raw_text_path: str = DEFAULT_LANGUAGE_RAW_TEXT_PATH,
    words_path: str = DEFAULT_LANGUAGE_WORDS_PATH,
) -> tuple[str, list[str], dict]:
    """
    N10.2.1 加载语言样本输入
    
    逻辑：
    - raw_text = load_text_file(raw_text_path)
    - word_candidates, word_summary = load_word_candidates(words_path)
    - raw_text_ready = len(raw_text.strip()) > 0
    - word_candidates_ready = len(word_candidates) > 0
    - input_ready_flag = raw_text_ready and word_candidates_ready
    
    Args:
        raw_text_path: 原始文本文件路径
        words_path: 单词文件路径
        
    Returns:
        tuple: (raw_text, word_candidates, summary)
        - raw_text: 原始文本
        - word_candidates: 单词候选列表
        - summary: 包含统计信息的字典
    """
    raw_text = load_text_file(raw_text_path)
    word_candidates, word_summary = load_word_candidates(words_path)
    
    raw_text_ready = len(raw_text.strip()) > 0
    word_candidates_ready = len(word_candidates) > 0
    input_ready_flag = raw_text_ready and word_candidates_ready
    
    summary = {
        "raw_text_length": len(raw_text),
        "raw_text_ready": raw_text_ready,
        "word_candidate_count": len(word_candidates),
        "unique_word_candidate_count": word_summary["unique_word_candidate_count"],
        "total_token_count": word_summary.get("total_token_count", 0),
        "filtered_token_count": word_summary.get("filtered_token_count", 0),
        "input_ready_flag": input_ready_flag,
    }
    
    return raw_text, word_candidates, summary


# ============================================================
# Language Frame Cutting Helpers
# ============================================================

def split_chinese_paragraphs(raw_text: str) -> list[str]:
    """
    按空行切分中文段落。
    连续非空行合并为一个段，去掉空段。
    """
    lines = raw_text.splitlines()
    
    paragraphs = []
    current_paragraph_lines = []
    
    for line in lines:
        stripped_line = line.strip()
        if stripped_line:
            # 非空行，加入当前段落
            current_paragraph_lines.append(stripped_line)
        else:
            # 空行，如果当前段落有内容，则保存
            if current_paragraph_lines:
                paragraph = ' '.join(current_paragraph_lines)
                paragraphs.append(paragraph)
                current_paragraph_lines = []
    
    if current_paragraph_lines:
        paragraph = ' '.join(current_paragraph_lines)
        paragraphs.append(paragraph)
    
    return paragraphs


def split_chinese_sentences(paragraph: str) -> list[str]:
    """
    按中文句末标点切分句子。
    保留句末标点，去掉空句。
    """
    import re
    
    sentences = re.split(r'([。！？；])', paragraph)
    
    result = []
    for i in range(0, len(sentences), 2):
        if i + 1 < len(sentences):
            sentence = sentences[i] + sentences[i + 1]
        else:
            sentence = sentences[i]
        
        sentence = sentence.strip()
        if sentence:
            result.append(sentence)
    
    return result


def is_chinese_char(ch: str) -> bool:
    """
    判断是否为中文字符。
    只判断基本中文字符范围。
    """
    return "\u4e00" <= ch <= "\u9fff"


def extract_unique_chinese_chars(raw_text: str) -> list[str]:
    """
    N10.2.2 提取唯一中文字符
    
    逻辑：
    - 遍历 raw_text
    - 只保留 is_chinese_char(ch) 为 True 的字符
    - 按首次出现顺序去重
    - 返回 char list
    
    Args:
        raw_text: 原始文本
        
    Returns:
        唯一中文字符列表
    """
    seen = set()
    unique_chars = []
    
    for ch in raw_text:
        if is_chinese_char(ch) and ch not in seen:
            seen.add(ch)
            unique_chars.append(ch)
    
    return unique_chars


def build_language_frames_from_sample(
    raw_text: str,
    word_candidates: list[str],
    source_tag: str = "rainy_riverbank_001",
) -> tuple[list[LanguageFrameItem], dict]:
    """
    从样本构建语言帧。
    处理 document/paragraph/sentence/char/word 类型的帧。
    """
    frames: list[LanguageFrameItem] = []
    uid_to_item: dict[str, LanguageFrameItem] = {}
    duplicate_uid_conflict_count = 0
    
    def add_frame(frame_type: str, text: str):
        nonlocal duplicate_uid_conflict_count
        
        item = build_language_frame_item(frame_type, text, source_tag)
        
        validate_language_frame_item(item)
        
        if item.language_frame_uid not in uid_to_item:
            uid_to_item[item.language_frame_uid] = item
            frames.append(item)
        else:
            # UID 已存在，检查是否有冲突
            existing_item = uid_to_item[item.language_frame_uid]
            if (existing_item.frame_type != item.frame_type or 
                existing_item.normalized_text != item.normalized_text):
                duplicate_uid_conflict_count += 1
    
    add_frame("document", raw_text)
    document_frame_count = 1
    
    paragraphs = split_chinese_paragraphs(raw_text)
    raw_paragraph_count = len(paragraphs)
    paragraph_frame_count_before = len(frames)
    for paragraph in paragraphs:
        add_frame("paragraph", paragraph)
    paragraph_frame_count = len(frames) - paragraph_frame_count_before
    
    all_sentences = []
    for paragraph in paragraphs:
        sentences = split_chinese_sentences(paragraph)
        all_sentences.extend(sentences)
    raw_sentence_count = len(all_sentences)
    sentence_frame_count_before = len(frames)
    for sentence in all_sentences:
        add_frame("sentence", sentence)
    sentence_frame_count = len(frames) - sentence_frame_count_before
    
    chars = extract_unique_chinese_chars(raw_text)
    char_frame_count_before = len(frames)
    for char in chars:
        add_frame("char", char)
    char_frame_count = len(frames) - char_frame_count_before
    
    word_frame_count_before = len(frames)
    for word in word_candidates:
        add_frame("word", word)
    word_frame_count = len(frames) - word_frame_count_before
    
    summary = {
        "document_frame_count": document_frame_count,
        "paragraph_frame_count": paragraph_frame_count,
        "sentence_frame_count": sentence_frame_count,
        "char_frame_count": char_frame_count,
        "word_frame_count": word_frame_count,
        "total_language_frame_count": len(frames),
        "raw_paragraph_count": raw_paragraph_count,
        "raw_sentence_count": raw_sentence_count,
        "duplicate_uid_conflict_count": duplicate_uid_conflict_count,
        "all_language_frame_uid_valid": duplicate_uid_conflict_count == 0,
        # [GOLDEN SAMPLE] rainy_riverbank_golden_sample_match_flag
        "rainy_riverbank_golden_sample_match_flag": (
            paragraph_frame_count == 14
            and sentence_frame_count == 54
        ),
        "language_frame_cut_ready_flag": (
            document_frame_count == 1
            and paragraph_frame_count > 0
            and sentence_frame_count > 0
            and char_frame_count > 0
            and word_frame_count > 0
            and duplicate_uid_conflict_count == 0
        ),
    }
    
    return frames, summary


# ============================================================
# Language Occurrence Helpers
# ============================================================

def find_all_text_offsets(raw_text: str, target_text: str) -> list[tuple[int, int]]:
    """
    N10.3.1 查找文本中所有出现位置
    
    逻辑：
    - target_text 为空时返回 []
    - 用 raw_text.find(target_text, start) 查找所有出现位置
    - 每找到一次，记录 (start_offset, end_offset)
    - 下一次查找从 start_offset + 1 开始，允许重叠匹配
    - 返回 offset list
    
    Args:
        raw_text: 原始文本
        target_text: 目标文本
        
    Returns:
        offset 列表，每个元素为 (start_offset, end_offset)
    """
    if not target_text:
        return []
    
    offsets = []
    start = 0
    
    while True:
        pos = raw_text.find(target_text, start)
        if pos == -1:
            break
        offsets.append((pos, pos + len(target_text)))
        start = pos + 1  # 允许重叠匹配
    
    return offsets


def find_text_offset_from(raw_text: str, target_text: str, start_pos: int = 0) -> tuple[int, int]:
    """
    N10.3.1 从指定位置查找文本
    
    逻辑：
    - 用 raw_text.find(target_text, start_pos) 查找
    - 找不到则返回 (-1, -1)
    - 找到则返回 (start, start + len(target_text))
    
    用途：
    paragraph / sentence 按顺序定位，避免重复文本时误命中前面位置。
    
    Args:
        raw_text: 原始文本
        target_text: 目标文本
        start_pos: 起始位置
        
    Returns:
        (start_offset, end_offset)
    """
    pos = raw_text.find(target_text, start_pos)
    if pos == -1:
        return (-1, -1)
    return (pos, pos + len(target_text))


def build_language_frame_occurrence(
    frame_type: str,
    raw_text: str,
    occurrence_index: int,
    source_tag: str = "rainy_riverbank_001",
    document_index: int = 0,
    paragraph_index: int = -1,
    sentence_index: int = -1,
    start_offset: int = -1,
    end_offset: int = -1,
) -> LanguageFrameOccurrence:
    """
    构建语言帧 occurrence。
    记录 frame 身份、位置和文本，不改变 frame UID。
    """
    item = build_language_frame_item(frame_type, raw_text, source_tag)
    validate_language_frame_item(item)
    
    return LanguageFrameOccurrence(
        language_frame_uid=item.language_frame_uid,
        frame_type=frame_type,
        source_tag=source_tag,
        occurrence_index=occurrence_index,
        document_index=document_index,
        paragraph_index=paragraph_index,
        sentence_index=sentence_index,
        start_offset=start_offset,
        end_offset=end_offset,
        raw_text=raw_text,
        normalized_text=item.normalized_text,
    )


def _find_sentence_for_offset(
    sentence_occurrences: list[LanguageFrameOccurrence],
    offset: int,
) -> tuple[int, int]:
    """
    N10.3.1 内部 helper：根据 offset 找到对应的 sentence
    
    Args:
        sentence_occurrences: sentence occurrence 列表
        offset: 字符偏移量
        
    Returns:
        (paragraph_index, sentence_index)，找不到返回 (-1, -1)
    """
    for sent_occ in sentence_occurrences:
        if sent_occ.start_offset <= offset < sent_occ.end_offset:
            return (sent_occ.paragraph_index, sent_occ.sentence_index)
    return (-1, -1)


def build_language_occurrences_from_sample(
    raw_text: str,
    word_candidates: list[str],
    source_tag: str = "rainy_riverbank_001",
) -> tuple[list[LanguageFrameOccurrence], dict]:
    """
    N10.3.1 从样本构建语言帧 occurrence 表
    
    逻辑：
    A. 初始化
    B. document occurrence
    C. paragraph occurrence
    D. sentence occurrence
    E. char occurrence
    F. word occurrence
    G. summary
    
    Args:
        raw_text: 原始文本
        word_candidates: 单词候选列表
        source_tag: 来源标记
        
    Returns:
        tuple: (occurrences, summary)
        - occurrences: occurrence 列表
        - summary: 包含统计信息的字典
    """
    occurrences: list[LanguageFrameOccurrence] = []
    occurrence_index = 0
    
    def add_occurrence(
        frame_type: str,
        text: str,
        paragraph_index: int = -1,
        sentence_index: int = -1,
        start_offset: int = -1,
        end_offset: int = -1,
    ):
        nonlocal occurrence_index
        occ = build_language_frame_occurrence(
            frame_type=frame_type,
            raw_text=text,
            occurrence_index=occurrence_index,
            source_tag=source_tag,
            document_index=0,
            paragraph_index=paragraph_index,
            sentence_index=sentence_index,
            start_offset=start_offset,
            end_offset=end_offset,
        )
        occurrences.append(occ)
        occurrence_index += 1
    
    add_occurrence(
        frame_type="document",
        text=raw_text,
        paragraph_index=-1,
        sentence_index=-1,
        start_offset=0,
        end_offset=len(raw_text),
    )
    document_occurrence_count = 1
    
    paragraphs = split_chinese_paragraphs(raw_text)
    cursor = 0
    paragraph_indices_map = {}  # 用于后续 char/word 查找
    
    for para_idx, paragraph in enumerate(paragraphs):
        start, end = find_text_offset_from(raw_text, paragraph, cursor)
        if start != -1:
            add_occurrence(
                frame_type="paragraph",
                text=paragraph,
                paragraph_index=para_idx,
                sentence_index=-1,
                start_offset=start,
                end_offset=end,
            )
            paragraph_indices_map[para_idx] = (start, end)
            cursor = end
    
    paragraph_occurrence_count = len([o for o in occurrences if o.frame_type == "paragraph"])
    
    all_sentences = []
    sentence_occurrences_before = len(occurrences)
    global_sentence_index = 0
    
    for para_idx, paragraph in enumerate(paragraphs):
        sentences = split_chinese_sentences(paragraph)
        paragraph_start = paragraph_indices_map.get(para_idx, (0, 0))[0]
        paragraph_sentence_cursor = paragraph_start
        
        for sentence in sentences:
            start, end = find_text_offset_from(raw_text, sentence, paragraph_sentence_cursor)
            if start != -1:
                add_occurrence(
                    frame_type="sentence",
                    text=sentence,
                    paragraph_index=para_idx,
                    sentence_index=global_sentence_index,
                    start_offset=start,
                    end_offset=end,
                )
                paragraph_sentence_cursor = end
                global_sentence_index += 1
        
        all_sentences.extend(sentences)
    
    sentence_occurrences_after = len(occurrences)
    sentence_occurrence_count = sentence_occurrences_after - sentence_occurrences_before
    
    # 获取所有 sentence occurrences 用于后续查找
    sentence_occ_list = [o for o in occurrences if o.frame_type == "sentence"]
    
    char_occurrences_before = len(occurrences)
    
    for offset, ch in enumerate(raw_text):
        if is_chinese_char(ch):
            para_idx, sent_idx = _find_sentence_for_offset(sentence_occ_list, offset)
            add_occurrence(
                frame_type="char",
                text=ch,
                paragraph_index=para_idx,
                sentence_index=sent_idx,
                start_offset=offset,
                end_offset=offset + 1,
            )
    
    char_occurrences_after = len(occurrences)
    char_occurrence_count = char_occurrences_after - char_occurrences_before
    
    word_occurrences_before = len(occurrences)
    matched_words = set()
    
    for word in word_candidates:
        offsets = find_all_text_offsets(raw_text, word)
        if offsets:
            matched_words.add(word)
        
        for start, end in offsets:
            para_idx, sent_idx = _find_sentence_for_offset(sentence_occ_list, start)
            add_occurrence(
                frame_type="word",
                text=word,
                paragraph_index=para_idx,
                sentence_index=sent_idx,
                start_offset=start,
                end_offset=end,
            )
    
    word_occurrences_after = len(occurrences)
    word_occurrence_count = word_occurrences_after - word_occurrences_before
    
    word_candidate_matched_count = len(matched_words)
    word_candidate_unmatched_count = len(word_candidates) - word_candidate_matched_count
    
    total_language_occurrence_count = len(occurrences)
    occurrence_index_unique_count = len(set(x.occurrence_index for x in occurrences))
    
    summary = {
        "document_occurrence_count": document_occurrence_count,
        "paragraph_occurrence_count": paragraph_occurrence_count,
        "sentence_occurrence_count": sentence_occurrence_count,
        "char_occurrence_count": char_occurrence_count,
        "word_occurrence_count": word_occurrence_count,
        "total_language_occurrence_count": total_language_occurrence_count,
        "word_candidate_matched_count": word_candidate_matched_count,
        "word_candidate_unmatched_count": word_candidate_unmatched_count,
        "occurrence_index_unique_count": occurrence_index_unique_count,
        # [GOLDEN SAMPLE] rainy_riverbank_golden_sample_match_flag
        "rainy_riverbank_golden_sample_match_flag": (
            paragraph_occurrence_count == 14
            and sentence_occurrence_count == 54
            and char_occurrence_count == 951
            and word_occurrence_count == 265
        ),
        "occurrence_ready_flag": (
            document_occurrence_count == 1
            and paragraph_occurrence_count > 0
            and sentence_occurrence_count > 0
            and char_occurrence_count > 0
            and word_occurrence_count > 0
            and occurrence_index_unique_count == total_language_occurrence_count
        ),
    }
    
    return occurrences, summary


# ============================================================
# Language Hierarchy Helpers
# ============================================================

def build_language_hierarchy_edge(
    parent: LanguageFrameOccurrence,
    child: LanguageFrameOccurrence,
    relation_type: str,
    source_tag: str = "rainy_riverbank_001",
) -> LanguageHierarchyEdge:
    """
    N10.3.2 构建语言层级边
    
    逻辑：
    - parent_uid = parent.language_frame_uid
    - child_uid = child.language_frame_uid
    - relation_type = relation_type
    - parent_occurrence_index = parent.occurrence_index
    - child_occurrence_index = child.occurrence_index
    - source_tag = source_tag
    - 返回 LanguageHierarchyEdge
    
    Args:
        parent: 父节点 occurrence
        child: 子节点 occurrence
        relation_type: 关系类型
        source_tag: 来源标记
        
    Returns:
        LanguageHierarchyEdge
    """
    return LanguageHierarchyEdge(
        parent_uid=parent.language_frame_uid,
        child_uid=child.language_frame_uid,
        relation_type=relation_type,
        parent_occurrence_index=parent.occurrence_index,
        child_occurrence_index=child.occurrence_index,
        source_tag=source_tag,
    )


def build_language_hierarchy_edges_from_occurrences(
    occurrences: list[LanguageFrameOccurrence],
    source_tag: str = "rainy_riverbank_001",
) -> tuple[list[LanguageHierarchyEdge], dict]:
    """
    N10.3.2 从 occurrence 表构建语言层级边
    
    逻辑：
    A. 基础索引
    B. 生成 edges（4类）
    C. missing_child 检查
    D. unique 检查
    E. 各类 edge 数量统计
    F. occurrence 数量统计
    G. ready flag
    
    Args:
        occurrences: occurrence 列表
        source_tag: 来源标记
        
    Returns:
        tuple: (edges, summary)
        - edges: hierarchy edge 列表
        - summary: 包含统计信息的字典
    """
    document_occurrences = sorted(
        [o for o in occurrences if o.frame_type == "document"],
        key=lambda x: x.occurrence_index,
    )
    paragraph_occurrences = sorted(
        [o for o in occurrences if o.frame_type == "paragraph"],
        key=lambda x: x.occurrence_index,
    )
    sentence_occurrences = sorted(
        [o for o in occurrences if o.frame_type == "sentence"],
        key=lambda x: x.occurrence_index,
    )
    word_occurrences = sorted(
        [o for o in occurrences if o.frame_type == "word"],
        key=lambda x: x.occurrence_index,
    )
    char_occurrences = sorted(
        [o for o in occurrences if o.frame_type == "char"],
        key=lambda x: x.occurrence_index,
    )
    
    # 构造索引
    occurrence_by_index = {o.occurrence_index: o for o in occurrences}
    paragraph_by_paragraph_index = {o.paragraph_index: o for o in paragraph_occurrences}
    sentence_by_sentence_index = {o.sentence_index: o for o in sentence_occurrences}
    
    edges: list[LanguageHierarchyEdge] = []
    hierarchy_missing_parent_count = 0
    
    # 第一类：document_to_paragraph
    if document_occurrences:
        document_parent = document_occurrences[0]
        for paragraph in paragraph_occurrences:
            edge = build_language_hierarchy_edge(
                document_parent, paragraph, "document_to_paragraph", source_tag
            )
            edges.append(edge)
    
    document_to_paragraph_edge_count = len([e for e in edges if e.relation_type == "document_to_paragraph"])
    
    # 第二类：paragraph_to_sentence
    for sentence in sentence_occurrences:
        parent_paragraph = paragraph_by_paragraph_index.get(sentence.paragraph_index)
        if parent_paragraph:
            edge = build_language_hierarchy_edge(
                parent_paragraph, sentence, "paragraph_to_sentence", source_tag
            )
            edges.append(edge)
        else:
            hierarchy_missing_parent_count += 1
    
    paragraph_to_sentence_edge_count = len([e for e in edges if e.relation_type == "paragraph_to_sentence"])
    
    # 第三类：sentence_to_word
    for word in word_occurrences:
        parent_sentence = sentence_by_sentence_index.get(word.sentence_index)
        if parent_sentence:
            edge = build_language_hierarchy_edge(
                parent_sentence, word, "sentence_to_word", source_tag
            )
            edges.append(edge)
        else:
            hierarchy_missing_parent_count += 1
    
    sentence_to_word_edge_count = len([e for e in edges if e.relation_type == "sentence_to_word"])
    
    # 第四类：sentence_to_char
    for char in char_occurrences:
        parent_sentence = sentence_by_sentence_index.get(char.sentence_index)
        if parent_sentence:
            edge = build_language_hierarchy_edge(
                parent_sentence, char, "sentence_to_char", source_tag
            )
            edges.append(edge)
        else:
            hierarchy_missing_parent_count += 1
    
    sentence_to_char_edge_count = len([e for e in edges if e.relation_type == "sentence_to_char"])
    
    hierarchy_missing_child_count = 0
    for edge in edges:
        if edge.parent_occurrence_index not in occurrence_by_index:
            hierarchy_missing_parent_count += 1
        if edge.child_occurrence_index not in occurrence_by_index:
            hierarchy_missing_child_count += 1
    
    edge_keys = set()
    for edge in edges:
        key = (
            edge.relation_type,
            edge.parent_occurrence_index,
            edge.child_occurrence_index,
        )
        edge_keys.add(key)
    
    hierarchy_edge_unique_count = len(edge_keys)
    
    total_language_hierarchy_edge_count = len(edges)
    
    # F. occurrence 数量统计
    document_occurrence_count = len(document_occurrences)
    paragraph_occurrence_count = len(paragraph_occurrences)
    sentence_occurrence_count = len(sentence_occurrences)
    word_occurrence_count = len(word_occurrences)
    char_occurrence_count = len(char_occurrences)
    
    # G. ready flag
    hierarchy_ready_flag = (
        document_to_paragraph_edge_count == paragraph_occurrence_count
        and paragraph_to_sentence_edge_count == sentence_occurrence_count
        and sentence_to_word_edge_count == word_occurrence_count
        and sentence_to_char_edge_count == char_occurrence_count
        and hierarchy_missing_parent_count == 0
        and hierarchy_missing_child_count == 0
        and hierarchy_edge_unique_count == total_language_hierarchy_edge_count
    )
    
    summary = {
        "document_to_paragraph_edge_count": document_to_paragraph_edge_count,
        "paragraph_to_sentence_edge_count": paragraph_to_sentence_edge_count,
        "sentence_to_word_edge_count": sentence_to_word_edge_count,
        "sentence_to_char_edge_count": sentence_to_char_edge_count,
        "total_language_hierarchy_edge_count": total_language_hierarchy_edge_count,
        "hierarchy_missing_parent_count": hierarchy_missing_parent_count,
        "hierarchy_missing_child_count": hierarchy_missing_child_count,
        "hierarchy_edge_unique_count": hierarchy_edge_unique_count,
        "hierarchy_ready_flag": hierarchy_ready_flag,
    }
    
    return edges, summary


# ============================================================
# Language Offline Structure Summary Helpers
# ============================================================

def build_language_structure_summary(
    language_frames: list[LanguageFrameItem],
    language_occurrences: list[LanguageFrameOccurrence],
    language_hierarchy_edges: list[LanguageHierarchyEdge],
    uid_check_summary: dict,
    input_summary: dict,
    frame_cut_summary: dict,
    occurrence_summary: dict,
    hierarchy_summary: dict,
) -> dict:
    """
    N10.4.1 构建离线语言结构统一 summary
    
    汇总 N10.1 / N10.2.1 / N10.2.2 / N10.3.1 / N10.3.2 的结果
    
    Args:
        language_frames: 语言帧列表
        language_occurrences: occurrence 列表
        language_hierarchy_edges: hierarchy edge 列表
        uid_check_summary: UID 检查 summary
        input_summary: 输入 summary
        frame_cut_summary: 切帧 summary
        occurrence_summary: occurrence summary
        hierarchy_summary: hierarchy summary
        
    Returns:
        dict: 统一 summary
    """
    # 2. 统计 frame 数量
    frame_type_counts = {}
    for item in language_frames:
        frame_type = item.frame_type
        frame_type_counts[frame_type] = frame_type_counts.get(frame_type, 0) + 1
    
    language_frame_total_count = len(language_frames)
    document_frame_count = frame_type_counts.get("document", 0)
    paragraph_frame_count = frame_type_counts.get("paragraph", 0)
    sentence_frame_count = frame_type_counts.get("sentence", 0)
    char_frame_count = frame_type_counts.get("char", 0)
    word_frame_count = frame_type_counts.get("word", 0)
    
    # 3. 统计 occurrence 数量
    occurrence_type_counts = {}
    for item in language_occurrences:
        occ_type = item.frame_type
        occurrence_type_counts[occ_type] = occurrence_type_counts.get(occ_type, 0) + 1
    
    language_occurrence_total_count = len(language_occurrences)
    document_occurrence_count = occurrence_type_counts.get("document", 0)
    paragraph_occurrence_count = occurrence_type_counts.get("paragraph", 0)
    sentence_occurrence_count = occurrence_type_counts.get("sentence", 0)
    char_occurrence_count = occurrence_type_counts.get("char", 0)
    word_occurrence_count = occurrence_type_counts.get("word", 0)
    
    # 4. 统计 hierarchy edge 数量
    edge_type_counts = {}
    for edge in language_hierarchy_edges:
        edge_type = edge.relation_type
        edge_type_counts[edge_type] = edge_type_counts.get(edge_type, 0) + 1
    
    language_hierarchy_edge_total_count = len(language_hierarchy_edges)
    document_to_paragraph_edge_count = edge_type_counts.get("document_to_paragraph", 0)
    paragraph_to_sentence_edge_count = edge_type_counts.get("paragraph_to_sentence", 0)
    sentence_to_word_edge_count = edge_type_counts.get("sentence_to_word", 0)
    sentence_to_char_edge_count = edge_type_counts.get("sentence_to_char", 0)
    
    # 5. 汇总已有 ready flag
    language_frame_uid_stability_check_passed = uid_check_summary["language_frame_uid_stability_check_passed"]
    input_ready_flag = input_summary["input_ready_flag"]
    language_frame_cut_ready_flag = frame_cut_summary["language_frame_cut_ready_flag"]
    occurrence_ready_flag = occurrence_summary["occurrence_ready_flag"]
    hierarchy_ready_flag = hierarchy_summary["hierarchy_ready_flag"]
    
    # 6. 新增 language_offline_structure_ready_flag
    language_offline_structure_ready_flag = (
        language_frame_uid_stability_check_passed
        and input_ready_flag
        and language_frame_cut_ready_flag
        and occurrence_ready_flag
        and hierarchy_ready_flag
        and language_frame_total_count > 0
        and language_occurrence_total_count > 0
        and language_hierarchy_edge_total_count > 0
    )
    
    # 7. 返回 summary dict
    summary = {
        "language_frame_total_count": language_frame_total_count,
        "language_occurrence_total_count": language_occurrence_total_count,
        "language_hierarchy_edge_total_count": language_hierarchy_edge_total_count,
        
        "document_frame_count": document_frame_count,
        "paragraph_frame_count": paragraph_frame_count,
        "sentence_frame_count": sentence_frame_count,
        "char_frame_count": char_frame_count,
        "word_frame_count": word_frame_count,
        
        "document_occurrence_count": document_occurrence_count,
        "paragraph_occurrence_count": paragraph_occurrence_count,
        "sentence_occurrence_count": sentence_occurrence_count,
        "char_occurrence_count": char_occurrence_count,
        "word_occurrence_count": word_occurrence_count,
        
        "document_to_paragraph_edge_count": document_to_paragraph_edge_count,
        "paragraph_to_sentence_edge_count": paragraph_to_sentence_edge_count,
        "sentence_to_word_edge_count": sentence_to_word_edge_count,
        "sentence_to_char_edge_count": sentence_to_char_edge_count,
        
        "language_frame_uid_stability_check_passed": language_frame_uid_stability_check_passed,
        "input_ready_flag": input_ready_flag,
        "language_frame_cut_ready_flag": language_frame_cut_ready_flag,
        "occurrence_ready_flag": occurrence_ready_flag,
        "hierarchy_ready_flag": hierarchy_ready_flag,
        "language_offline_structure_ready_flag": language_offline_structure_ready_flag,
    }
    
    return summary


# ============================================================
# Language Structure Consistency Helpers
# ============================================================

def check_language_structure_consistency(
    raw_text: str,
    language_frames: list[LanguageFrameItem],
    language_occurrences: list[LanguageFrameOccurrence],
    language_hierarchy_edges: list[LanguageHierarchyEdge],
) -> dict:
    """
    N10.4.2 检查语言结构一致性
    
    检查 language_frames / language_occurrences / language_hierarchy_edges 是否自洽
    
    Args:
        raw_text: 原始文本
        language_frames: 语言帧列表
        language_occurrences: occurrence 列表
        language_hierarchy_edges: hierarchy edge 列表
        
    Returns:
        dict: 一致性检查 summary
    """
    # 3. frame consistency 检查
    frame_type_invalid_count = 0
    frame_uid_empty_count = 0
    frame_normalized_text_empty_count = 0
    frame_uid_conflict_count = 0
    
    uid_to_frame_info = {}  # uid -> (frame_type, normalized_text)
    unique_frame_uids = set()
    
    for item in language_frames:
        # 检查 frame_type
        if item.frame_type not in LANGUAGE_FRAME_TYPES:
            frame_type_invalid_count += 1
        
        # 检查 language_frame_uid
        if not item.language_frame_uid:
            frame_uid_empty_count += 1
        
        # 检查 normalized_text
        if not item.normalized_text:
            frame_normalized_text_empty_count += 1
        
        # 检查 UID 冲突
        uid = item.language_frame_uid
        if uid:
            unique_frame_uids.add(uid)
            if uid in uid_to_frame_info:
                existing_type, existing_norm = uid_to_frame_info[uid]
                if existing_type != item.frame_type or existing_norm != item.normalized_text:
                    frame_uid_conflict_count += 1
            else:
                uid_to_frame_info[uid] = (item.frame_type, item.normalized_text)
    
    frame_uid_duplicate_count = len(language_frames) - len(unique_frame_uids)
    
    frame_consistency_ready_flag = (
        frame_type_invalid_count == 0
        and frame_uid_empty_count == 0
        and frame_normalized_text_empty_count == 0
        and frame_uid_conflict_count == 0
        and frame_uid_duplicate_count == 0
    )
    
    # 4. occurrence consistency 检查
    occurrence_indices = [occ.occurrence_index for occ in language_occurrences]
    occurrence_index_duplicate_count = len(occurrence_indices) - len(set(occurrence_indices))
    
    occurrence_uid_missing_count = 0
    occurrence_frame_type_invalid_count = 0
    occurrence_raw_text_empty_count = 0
    occurrence_normalized_text_empty_count = 0
    occurrence_offset_invalid_count = 0
    occurrence_position_invalid_count = 0
    
    frame_uid_set = set(item.language_frame_uid for item in language_frames if item.language_frame_uid)
    
    for occ in language_occurrences:
        # 检查 UID 是否存在于 frames 中
        if occ.language_frame_uid not in frame_uid_set:
            occurrence_uid_missing_count += 1
        
        # 检查 frame_type
        if occ.frame_type not in LANGUAGE_FRAME_TYPES:
            occurrence_frame_type_invalid_count += 1
        
        # 检查 raw_text
        if not occ.raw_text:
            occurrence_raw_text_empty_count += 1
        
        # 检查 normalized_text
        if not occ.normalized_text:
            occurrence_normalized_text_empty_count += 1
        
        # 检查 offset 合法性
        if (occ.start_offset < 0 or occ.end_offset < 0 or 
            occ.end_offset < occ.start_offset or occ.end_offset > len(raw_text)):
            occurrence_offset_invalid_count += 1
        
        # 检查 position 合法性
        position_valid = True
        if occ.frame_type == "document":
            if occ.paragraph_index != -1 or occ.sentence_index != -1:
                position_valid = False
        elif occ.frame_type == "paragraph":
            if occ.paragraph_index < 0 or occ.sentence_index != -1:
                position_valid = False
        elif occ.frame_type == "sentence":
            if occ.paragraph_index < 0 or occ.sentence_index < 0:
                position_valid = False
        elif occ.frame_type in ("char", "word"):
            if occ.sentence_index < 0:
                position_valid = False
        
        if not position_valid:
            occurrence_position_invalid_count += 1
    
    occurrence_consistency_ready_flag = (
        occurrence_index_duplicate_count == 0
        and occurrence_uid_missing_count == 0
        and occurrence_frame_type_invalid_count == 0
        and occurrence_raw_text_empty_count == 0
        and occurrence_normalized_text_empty_count == 0
        and occurrence_offset_invalid_count == 0
        and occurrence_position_invalid_count == 0
    )
    
    # 5. hierarchy consistency 检查
    occurrence_by_index = {
        occ.occurrence_index: occ
        for occ in language_occurrences
    }
    
    hierarchy_parent_missing_count = 0
    hierarchy_child_missing_count = 0
    hierarchy_relation_type_invalid_count = 0
    hierarchy_relation_type_mismatch_count = 0
    
    edge_keys = []
    
    for edge in language_hierarchy_edges:
        # 检查 parent 是否存在
        if edge.parent_occurrence_index not in occurrence_by_index:
            hierarchy_parent_missing_count += 1
        
        # 检查 child 是否存在
        if edge.child_occurrence_index not in occurrence_by_index:
            hierarchy_child_missing_count += 1
        
        # 检查 relation_type
        if edge.relation_type not in LANGUAGE_HIERARCHY_RELATION_TYPES:
            hierarchy_relation_type_invalid_count += 1
        
        # 检查类型匹配
        if (edge.parent_occurrence_index in occurrence_by_index and 
            edge.child_occurrence_index in occurrence_by_index and
            edge.relation_type in LANGUAGE_HIERARCHY_RELATION_TYPES):
            
            parent = occurrence_by_index[edge.parent_occurrence_index]
            child = occurrence_by_index[edge.child_occurrence_index]
            
            type_match = True
            if edge.relation_type == "document_to_paragraph":
                if parent.frame_type != "document" or child.frame_type != "paragraph":
                    type_match = False
            elif edge.relation_type == "paragraph_to_sentence":
                if parent.frame_type != "paragraph" or child.frame_type != "sentence":
                    type_match = False
            elif edge.relation_type == "sentence_to_word":
                if parent.frame_type != "sentence" or child.frame_type != "word":
                    type_match = False
            elif edge.relation_type == "sentence_to_char":
                if parent.frame_type != "sentence" or child.frame_type != "char":
                    type_match = False
            
            if not type_match:
                hierarchy_relation_type_mismatch_count += 1
        
        # 记录 edge key
        edge_key = (
            edge.relation_type,
            edge.parent_occurrence_index,
            edge.child_occurrence_index,
        )
        edge_keys.append(edge_key)
    
    hierarchy_edge_duplicate_count = len(edge_keys) - len(set(edge_keys))
    
    hierarchy_consistency_ready_flag = (
        hierarchy_parent_missing_count == 0
        and hierarchy_child_missing_count == 0
        and hierarchy_relation_type_invalid_count == 0
        and hierarchy_relation_type_mismatch_count == 0
        and hierarchy_edge_duplicate_count == 0
    )
    
    # 6. coverage consistency 检查
    # 按 relation_type 建立 child_occurrence_index 集合
    document_to_paragraph_child_set = set()
    paragraph_to_sentence_child_set = set()
    sentence_to_word_child_set = set()
    sentence_to_char_child_set = set()
    
    for edge in language_hierarchy_edges:
        if edge.relation_type == "document_to_paragraph":
            document_to_paragraph_child_set.add(edge.child_occurrence_index)
        elif edge.relation_type == "paragraph_to_sentence":
            paragraph_to_sentence_child_set.add(edge.child_occurrence_index)
        elif edge.relation_type == "sentence_to_word":
            sentence_to_word_child_set.add(edge.child_occurrence_index)
        elif edge.relation_type == "sentence_to_char":
            sentence_to_char_child_set.add(edge.child_occurrence_index)
    
    paragraph_without_document_parent_count = 0
    sentence_without_paragraph_parent_count = 0
    word_without_sentence_parent_count = 0
    char_without_sentence_parent_count = 0
    
    for occ in language_occurrences:
        if occ.frame_type == "paragraph":
            if occ.occurrence_index not in document_to_paragraph_child_set:
                paragraph_without_document_parent_count += 1
        elif occ.frame_type == "sentence":
            if occ.occurrence_index not in paragraph_to_sentence_child_set:
                sentence_without_paragraph_parent_count += 1
        elif occ.frame_type == "word":
            if occ.occurrence_index not in sentence_to_word_child_set:
                word_without_sentence_parent_count += 1
        elif occ.frame_type == "char":
            if occ.occurrence_index not in sentence_to_char_child_set:
                char_without_sentence_parent_count += 1
    
    hierarchy_coverage_ready_flag = (
        paragraph_without_document_parent_count == 0
        and sentence_without_paragraph_parent_count == 0
        and word_without_sentence_parent_count == 0
        and char_without_sentence_parent_count == 0
    )
    
    # 7. final consistency
    language_structure_consistency_ready_flag = (
        frame_consistency_ready_flag
        and occurrence_consistency_ready_flag
        and hierarchy_consistency_ready_flag
        and hierarchy_coverage_ready_flag
    )
    
    summary = {
        "frame_type_invalid_count": frame_type_invalid_count,
        "frame_uid_empty_count": frame_uid_empty_count,
        "frame_normalized_text_empty_count": frame_normalized_text_empty_count,
        "frame_uid_conflict_count": frame_uid_conflict_count,
        "frame_uid_duplicate_count": frame_uid_duplicate_count,
        "frame_consistency_ready_flag": frame_consistency_ready_flag,
        
        "occurrence_index_duplicate_count": occurrence_index_duplicate_count,
        "occurrence_uid_missing_count": occurrence_uid_missing_count,
        "occurrence_frame_type_invalid_count": occurrence_frame_type_invalid_count,
        "occurrence_raw_text_empty_count": occurrence_raw_text_empty_count,
        "occurrence_normalized_text_empty_count": occurrence_normalized_text_empty_count,
        "occurrence_offset_invalid_count": occurrence_offset_invalid_count,
        "occurrence_position_invalid_count": occurrence_position_invalid_count,
        "occurrence_consistency_ready_flag": occurrence_consistency_ready_flag,
        
        "hierarchy_parent_missing_count": hierarchy_parent_missing_count,
        "hierarchy_child_missing_count": hierarchy_child_missing_count,
        "hierarchy_relation_type_invalid_count": hierarchy_relation_type_invalid_count,
        "hierarchy_relation_type_mismatch_count": hierarchy_relation_type_mismatch_count,
        "hierarchy_edge_duplicate_count": hierarchy_edge_duplicate_count,
        "hierarchy_consistency_ready_flag": hierarchy_consistency_ready_flag,
        
        "paragraph_without_document_parent_count": paragraph_without_document_parent_count,
        "sentence_without_paragraph_parent_count": sentence_without_paragraph_parent_count,
        "word_without_sentence_parent_count": word_without_sentence_parent_count,
        "char_without_sentence_parent_count": char_without_sentence_parent_count,
        "hierarchy_coverage_ready_flag": hierarchy_coverage_ready_flag,
        
        "language_structure_consistency_ready_flag": language_structure_consistency_ready_flag,
    }
    
    return summary


# ============================================================
# Language Frame Candidate Helpers
# ============================================================

def build_language_frame_signature(item: LanguageFrameItem) -> tuple[int, int, int]:
    """
    N10.5.1 构建语言帧 signature
    
    逻辑：
    - item.frame_type 必须在 LANGUAGE_FRAME_TYPE_CODE 中
    - item.language_frame_uid 不能为空
    - 使用 hashlib.sha1(item.language_frame_uid.encode("utf-8")).hexdigest()
    - 返回 (type_code, digest_part1, digest_part2)
    
    注意：
    - 不使用 Python hash()
    - 不把 occurrence_index / paragraph_index / sentence_index 放进 signature
    
    Args:
        item: LanguageFrameItem
        
    Returns:
        tuple: (type_code, int(digest[:8], 16), int(digest[8:16], 16))
    """
    if item.frame_type not in LANGUAGE_FRAME_TYPE_CODE:
        raise ValueError(f"Invalid frame_type: {item.frame_type}")
    
    if not item.language_frame_uid:
        raise ValueError("language_frame_uid is empty")
    
    digest = hashlib.sha1(item.language_frame_uid.encode("utf-8")).hexdigest()
    
    return (
        LANGUAGE_FRAME_TYPE_CODE[item.frame_type],
        int(digest[:8], 16),
        int(digest[8:16], 16),
    )


def build_frame_candidate_from_language_frame(
    item: LanguageFrameItem,
) -> FrameCandidate:
    """
    N10.5.1 从 LanguageFrameItem 构建 FrameCandidate
    
    逻辑：
    - signature = build_language_frame_signature(item)
    - 返回 FrameCandidate
    
    注意：
    - 不按 char / word / sentence 设置不同 strength
    - source_type 统一为 "language_frame"
    
    Args:
        item: LanguageFrameItem
        
    Returns:
        FrameCandidate
    """
    signature = build_language_frame_signature(item)
    
    return FrameCandidate(
        frame_signature=signature,
        source_type="language_frame",
        input_trace=signature,
        frame_strength=1.0,
        last_seen_step=-1,
    )


def collect_language_frame_candidates(
    language_frames: list[LanguageFrameItem],
) -> tuple[list[FrameCandidate], dict[tuple[int, ...], dict], dict]:
    """
    N10.5.1 收集语言帧 candidates
    
    逻辑：
    A. 初始化
    B. 按 language_frames 原始顺序遍历
    C. debug map
    D. duplicate / collision 统计
    E. summary
    
    Args:
        language_frames: 语言帧列表
        
    Returns:
        tuple: (language_frame_candidates, language_candidate_debug_map, summary)
    """
    # A. 初始化
    language_frame_candidates = []
    language_candidate_debug_map = {}
    signature_to_uid = {}
    duplicate_signature_count = 0
    signature_collision_count = 0
    
    # B. 按 language_frames 原始顺序遍历，不重新排序
    for item in language_frames:
        candidate = build_frame_candidate_from_language_frame(item)
        signature = candidate.frame_signature
        language_frame_candidates.append(candidate)
        
        # C. debug map
        language_candidate_debug_map[signature] = {
            "language_frame_uid": item.language_frame_uid,
            "frame_type": item.frame_type,
            "normalized_text": item.normalized_text,
        }
        
        # D. duplicate / collision 统计
        if signature in signature_to_uid:
            duplicate_signature_count += 1
            if signature_to_uid[signature] != item.language_frame_uid:
                signature_collision_count += 1
        else:
            signature_to_uid[signature] = item.language_frame_uid
    
    # E. summary
    summary = {
        "language_frame_candidate_count": len(language_frame_candidates),
        "language_frame_candidate_unique_signature_count": len(signature_to_uid),
        "language_frame_candidate_duplicate_signature_count": duplicate_signature_count,
        "language_frame_signature_collision_count": signature_collision_count,
        "language_frame_candidate_ready_flag": (
            len(language_frame_candidates) == len(language_frames)
            and duplicate_signature_count == 0
            and signature_collision_count == 0
        ),
    }
    
    return language_frame_candidates, language_candidate_debug_map, summary


# ============================================================
# Language Exposure Helpers
# ============================================================

def build_language_frame_signature_from_identity(
    frame_type: str,
    language_frame_uid: str,
) -> tuple[int, int, int]:
    """
    N11.1 从 frame_type 和 language_frame_uid 构建语言帧 signature
    
    逻辑：
    - frame_type 必须在 LANGUAGE_FRAME_TYPE_CODE 中
    - language_frame_uid 不能为空
    - 使用 hashlib.sha1(language_frame_uid.encode("utf-8")).hexdigest()
    - 返回 (type_code, int(digest[:8], 16), int(digest[8:16], 16))
    
    注意：
    这个逻辑必须和 N10.5.1 build_language_frame_signature(...) 保持一致。
    不要使用 Python hash()。
    不要把 occurrence_index 放进 frame_signature。
    
    Args:
        frame_type: 帧类型
        language_frame_uid: 语言帧 UID
        
    Returns:
        tuple: (type_code, int(digest[:8], 16), int(digest[8:16], 16))
    """
    if frame_type not in LANGUAGE_FRAME_TYPE_CODE:
        raise ValueError(f"Invalid frame_type: {frame_type}")
    
    if not language_frame_uid:
        raise ValueError("language_frame_uid is empty")
    
    digest = hashlib.sha1(language_frame_uid.encode("utf-8")).hexdigest()
    
    return (
        LANGUAGE_FRAME_TYPE_CODE[frame_type],
        int(digest[:8], 16),
        int(digest[8:16], 16),
    )


def build_language_exposure_signature(
    frame_signature: tuple[int, ...],
    occurrence_index: int,
) -> tuple[int, ...]:
    """
    N11.1 构建语言帧 exposure signature
    
    逻辑：
    - 返回 tuple(frame_signature) + (occurrence_index,)
    
    说明：
    frame_signature 表示稳定语言身份。
    exposure_signature 表示一次具体显现事件。
    因此 exposure_signature 要包含 occurrence_index。
    
    Args:
        frame_signature: 稳定语言帧签名
        occurrence_index: 出现索引
        
    Returns:
        tuple: frame_signature + (occurrence_index,)
    """
    return tuple(frame_signature) + (occurrence_index,)


def build_language_exposure_item_from_occurrence(
    occurrence: LanguageFrameOccurrence,
    exposure_index: int,
) -> LanguageExposureItem:
    """
    N11.1 从 LanguageFrameOccurrence 构建 LanguageExposureItem
    
    逻辑：
    - frame_signature = build_language_frame_signature_from_identity(...)
    - exposure_signature = build_language_exposure_signature(...)
    - 返回 LanguageExposureItem，字段来自 occurrence
    
    Args:
        occurrence: LanguageFrameOccurrence
        exposure_index: exposure 序列索引
        
    Returns:
        LanguageExposureItem
    """
    frame_signature = build_language_frame_signature_from_identity(
        occurrence.frame_type,
        occurrence.language_frame_uid,
    )

    exposure_signature = build_language_exposure_signature(
        frame_signature=frame_signature,
        occurrence_index=occurrence.occurrence_index,
    )

    return LanguageExposureItem(
        exposure_index=exposure_index,
        occurrence_index=occurrence.occurrence_index,
        language_frame_uid=occurrence.language_frame_uid,
        frame_type=occurrence.frame_type,
        frame_signature=frame_signature,
        exposure_signature=exposure_signature,
        document_index=occurrence.document_index,
        paragraph_index=occurrence.paragraph_index,
        sentence_index=occurrence.sentence_index,
        start_offset=occurrence.start_offset,
        end_offset=occurrence.end_offset,
        raw_text=occurrence.raw_text,
        normalized_text=occurrence.normalized_text,
        source_tag=occurrence.source_tag,
        exposure_strength=1.0,
    )


def build_language_exposure_sequence_from_occurrences(
    language_occurrences: list[LanguageFrameOccurrence],
) -> tuple[list[LanguageExposureItem], dict]:
    """
    将 occurrence 按显现顺序转成 exposure 序列。
    """
    frame_type_rank = {
        "document": 0,
        "paragraph": 1,
        "sentence": 2,
        "word": 3,
        "char": 4,
    }

    sorted_occurrences = sorted(
        language_occurrences,
        key=lambda occ: (
            occ.start_offset,
            frame_type_rank.get(occ.frame_type, 99),
            occ.end_offset,
            occ.occurrence_index,
        ),
    )

    exposure_sequence: list[LanguageExposureItem] = []
    for exposure_index, occurrence in enumerate(sorted_occurrences):
        exposure = build_language_exposure_item_from_occurrence(
            occurrence=occurrence,
            exposure_index=exposure_index,
        )
        exposure_sequence.append(exposure)

    language_exposure_total_count = len(exposure_sequence)

    document_language_exposure_count = sum(1 for x in exposure_sequence if x.frame_type == "document")
    paragraph_language_exposure_count = sum(1 for x in exposure_sequence if x.frame_type == "paragraph")
    sentence_language_exposure_count = sum(1 for x in exposure_sequence if x.frame_type == "sentence")
    word_language_exposure_count = sum(1 for x in exposure_sequence if x.frame_type == "word")
    char_language_exposure_count = sum(1 for x in exposure_sequence if x.frame_type == "char")

    language_exposure_index_unique_count = len(set(x.exposure_index for x in exposure_sequence))
    language_exposure_signature_unique_count = len(set(x.exposure_signature for x in exposure_sequence))
    language_exposure_frame_signature_unique_count = len(set(x.frame_signature for x in exposure_sequence))
    language_exposure_occurrence_ref_unique_count = len(set(x.occurrence_index for x in exposure_sequence))

    sort_keys = [
        (
            x.start_offset,
            frame_type_rank.get(x.frame_type, 99),
            x.end_offset,
            x.occurrence_index,
        )
        for x in exposure_sequence
    ]
    language_exposure_sequence_sorted_flag = sort_keys == sorted(sort_keys)

    # [DYNAMIC EXPECTED COUNT] from language_occurrences
    expected_document_count = sum(1 for o in language_occurrences if o.frame_type == "document")
    expected_paragraph_count = sum(1 for o in language_occurrences if o.frame_type == "paragraph")
    expected_sentence_count = sum(1 for o in language_occurrences if o.frame_type == "sentence")
    expected_word_count = sum(1 for o in language_occurrences if o.frame_type == "word")
    expected_char_count = sum(1 for o in language_occurrences if o.frame_type == "char")

    # [GOLDEN SAMPLE] rainy_riverbank_golden_sample_match_flag
    rainy_riverbank_golden_sample_match_flag = (
        paragraph_language_exposure_count == 14
        and sentence_language_exposure_count == 54
        and word_language_exposure_count == 265
        and char_language_exposure_count == 951
    )

    language_exposure_ready_flag = (
        language_exposure_total_count == len(language_occurrences)
        and document_language_exposure_count == expected_document_count
        and paragraph_language_exposure_count == expected_paragraph_count
        and sentence_language_exposure_count == expected_sentence_count
        and word_language_exposure_count == expected_word_count
        and char_language_exposure_count == expected_char_count
        and language_exposure_index_unique_count == language_exposure_total_count
        and language_exposure_signature_unique_count == language_exposure_total_count
        and language_exposure_occurrence_ref_unique_count == language_exposure_total_count
        and language_exposure_sequence_sorted_flag == True
    )

    summary = {
        "language_exposure_total_count": language_exposure_total_count,
        "document_language_exposure_count": document_language_exposure_count,
        "paragraph_language_exposure_count": paragraph_language_exposure_count,
        "sentence_language_exposure_count": sentence_language_exposure_count,
        "word_language_exposure_count": word_language_exposure_count,
        "char_language_exposure_count": char_language_exposure_count,
        "language_exposure_index_unique_count": language_exposure_index_unique_count,
        "language_exposure_signature_unique_count": language_exposure_signature_unique_count,
        "language_exposure_frame_signature_unique_count": language_exposure_frame_signature_unique_count,
        "language_exposure_occurrence_ref_unique_count": language_exposure_occurrence_ref_unique_count,
        "language_exposure_sequence_sorted_flag": language_exposure_sequence_sorted_flag,
        # [GOLDEN SAMPLE]
        "rainy_riverbank_golden_sample_match_flag": rainy_riverbank_golden_sample_match_flag,
        "language_exposure_ready_flag": language_exposure_ready_flag,
    }

    return exposure_sequence, summary


# ============================================================
# Language Trace Helpers
# ============================================================

def build_language_trace_signature(
    exposure_signature: tuple[int, ...],
) -> tuple[int, ...]:
    """
    N11.2 构建 language trace signature
    
    逻辑：
    - exposure_signature 不能为空
    - 返回：(LANGUAGE_TRACE_TYPE_CODE["language_exposure_trace"], *tuple(exposure_signature))
    
    注意：
    不要使用 Python hash()。
    不要重新计算 exposure_signature。
    不要加入 semantic / prestate 信息。
    
    Args:
        exposure_signature: exposure signature
        
    Returns:
        tuple: (trace_type_code, *exposure_signature)
    """
    if not exposure_signature:
        raise ValueError("exposure_signature is empty")
    
    return (
        LANGUAGE_TRACE_TYPE_CODE["language_exposure_trace"],
        *tuple(exposure_signature),
    )


def build_language_trace_item_from_exposure(
    exposure: LanguageExposureItem,
    trace_index: int,
) -> LanguageTraceItem:
    """
    N11.2 从 LanguageExposureItem 构建 LanguageTraceItem
    
    逻辑：
    - language_trace_signature = build_language_trace_signature(exposure.exposure_signature)
    - 返回 LanguageTraceItem，字段来自 exposure
    
    Args:
        exposure: LanguageExposureItem
        trace_index: trace 序列索引
        
    Returns:
        LanguageTraceItem
    """
    language_trace_signature = build_language_trace_signature(
        exposure_signature=exposure.exposure_signature,
    )

    return LanguageTraceItem(
        trace_index=trace_index,
        source_exposure_index=exposure.exposure_index,
        source_occurrence_index=exposure.occurrence_index,
        language_frame_uid=exposure.language_frame_uid,
        frame_type=exposure.frame_type,
        trace_source_type="language_exposure",
        frame_signature=exposure.frame_signature,
        exposure_signature=exposure.exposure_signature,
        language_trace_signature=language_trace_signature,
        document_index=exposure.document_index,
        paragraph_index=exposure.paragraph_index,
        sentence_index=exposure.sentence_index,
        start_offset=exposure.start_offset,
        end_offset=exposure.end_offset,
        trace_strength=exposure.exposure_strength,
        source_tag=exposure.source_tag,
    )


def build_language_trace_items_from_exposures(
    language_exposure_sequence: list[LanguageExposureItem],
) -> tuple[list[LanguageTraceItem], dict]:
    """
    N11.2 从 language_exposure_sequence 构建 language_trace_items
    
    逻辑：
    A. 初始化
    B. 按 language_exposure_sequence 原顺序遍历，不重新排序
    C. trace summary 统计
    D. trace consistency 检查
    E. ready flag
    F. 返回 summary
    
    Args:
        language_exposure_sequence: LanguageExposureItem 列表
        
    Returns:
        tuple: (language_trace_items, summary_dict)
    """
    # A. 初始化
    language_trace_items = []

    # B. 按 language_exposure_sequence 原顺序遍历
    for trace_index, exposure in enumerate(language_exposure_sequence):
        trace_item = build_language_trace_item_from_exposure(
            exposure=exposure,
            trace_index=trace_index,
        )
        language_trace_items.append(trace_item)

    # C. trace summary 统计
    language_trace_total_count = len(language_trace_items)

    document_language_trace_count = sum(1 for x in language_trace_items if x.frame_type == "document")
    paragraph_language_trace_count = sum(1 for x in language_trace_items if x.frame_type == "paragraph")
    sentence_language_trace_count = sum(1 for x in language_trace_items if x.frame_type == "sentence")
    word_language_trace_count = sum(1 for x in language_trace_items if x.frame_type == "word")
    char_language_trace_count = sum(1 for x in language_trace_items if x.frame_type == "char")

    language_trace_index_unique_count = len(set(x.trace_index for x in language_trace_items))
    language_trace_signature_unique_count = len(set(x.language_trace_signature for x in language_trace_items))
    language_trace_exposure_ref_unique_count = len(set(x.source_exposure_index for x in language_trace_items))
    language_trace_frame_signature_unique_count = len(set(x.frame_signature for x in language_trace_items))

    # D. trace consistency 检查
    exposure_by_index = {
        exposure.exposure_index: exposure
        for exposure in language_exposure_sequence
    }

    language_trace_source_missing_count = 0
    language_trace_signature_prefix_invalid_count = 0
    language_trace_exposure_signature_mismatch_count = 0

    for trace_item in language_trace_items:
        # A. source missing
        if trace_item.source_exposure_index not in exposure_by_index:
            language_trace_source_missing_count += 1

        # B. prefix invalid
        if (not trace_item.language_trace_signature or 
            trace_item.language_trace_signature[0] != LANGUAGE_TRACE_TYPE_CODE["language_exposure_trace"]):
            language_trace_signature_prefix_invalid_count += 1

        # C. exposure signature mismatch
        if trace_item.language_trace_signature[1:] != trace_item.exposure_signature:
            language_trace_exposure_signature_mismatch_count += 1

    # E. ready flag
    # [DYNAMIC EXPECTED COUNT] from language_exposure_sequence
    expected_document_count = sum(1 for e in language_exposure_sequence if e.frame_type == "document")
    expected_paragraph_count = sum(1 for e in language_exposure_sequence if e.frame_type == "paragraph")
    expected_sentence_count = sum(1 for e in language_exposure_sequence if e.frame_type == "sentence")
    expected_word_count = sum(1 for e in language_exposure_sequence if e.frame_type == "word")
    expected_char_count = sum(1 for e in language_exposure_sequence if e.frame_type == "char")

    # [GOLDEN SAMPLE] rainy_riverbank_golden_sample_match_flag
    rainy_riverbank_golden_sample_match_flag = (
        paragraph_language_trace_count == 14
        and sentence_language_trace_count == 54
        and word_language_trace_count == 265
        and char_language_trace_count == 951
    )

    language_trace_ready_flag = (
        language_trace_total_count == len(language_exposure_sequence)
        and document_language_trace_count == expected_document_count
        and paragraph_language_trace_count == expected_paragraph_count
        and sentence_language_trace_count == expected_sentence_count
        and word_language_trace_count == expected_word_count
        and char_language_trace_count == expected_char_count
        and language_trace_index_unique_count == language_trace_total_count
        and language_trace_signature_unique_count == language_trace_total_count
        and language_trace_exposure_ref_unique_count == language_trace_total_count
        and language_trace_source_missing_count == 0
        and language_trace_signature_prefix_invalid_count == 0
        and language_trace_exposure_signature_mismatch_count == 0
    )

    # F. 返回 summary
    summary = {
        "language_trace_total_count": language_trace_total_count,
        "document_language_trace_count": document_language_trace_count,
        "paragraph_language_trace_count": paragraph_language_trace_count,
        "sentence_language_trace_count": sentence_language_trace_count,
        "word_language_trace_count": word_language_trace_count,
        "char_language_trace_count": char_language_trace_count,
        "language_trace_index_unique_count": language_trace_index_unique_count,
        "language_trace_signature_unique_count": language_trace_signature_unique_count,
        "language_trace_exposure_ref_unique_count": language_trace_exposure_ref_unique_count,
        "language_trace_frame_signature_unique_count": language_trace_frame_signature_unique_count,
        "language_trace_source_missing_count": language_trace_source_missing_count,
        "language_trace_signature_prefix_invalid_count": language_trace_signature_prefix_invalid_count,
        "language_trace_exposure_signature_mismatch_count": language_trace_exposure_signature_mismatch_count,
        # [GOLDEN SAMPLE]
        "rainy_riverbank_golden_sample_match_flag": rainy_riverbank_golden_sample_match_flag,
        "language_trace_ready_flag": language_trace_ready_flag,
    }

    return language_trace_items, summary


# ============================================================
# Language Context Bundle Helpers
# ============================================================

def build_language_context_bundle_signature(
    bundle_type: str,
    parent_trace_index: int,
    child_trace_indices: tuple[int, ...],
) -> tuple[int, ...]:
    """
    N11.3 构建 language context bundle signature
    
    逻辑：
    - bundle_type 必须在 LANGUAGE_BUNDLE_TYPE_CODE 中
    - child_trace_indices 转成 tuple 后排序
    - 返回：(LANGUAGE_BUNDLE_TYPE_CODE[bundle_type], parent_trace_index, *sorted_child_trace_indices)
    
    Args:
        bundle_type: bundle 类型
        parent_trace_index: 父节点 trace 索引
        child_trace_indices: 子节点 trace 索引元组
        
    Returns:
        tuple: (bundle_type_code, parent_trace_index, *sorted_child_trace_indices)
    """
    if bundle_type not in LANGUAGE_BUNDLE_TYPE_CODE:
        raise ValueError(f"Invalid bundle_type: {bundle_type}")
    
    sorted_child_trace_indices = sorted(child_trace_indices)
    
    return (
        LANGUAGE_BUNDLE_TYPE_CODE[bundle_type],
        parent_trace_index,
        *sorted_child_trace_indices,
    )


def build_language_context_bundles(
    language_trace_items: list[LanguageTraceItem],
    language_hierarchy_edges: list[LanguageHierarchyEdge],
) -> tuple[list[LanguageContextBundleItem], dict]:
    """
    将 trace 按 hierarchy 聚合为 sentence / paragraph / document 上下文包。
    """
    # A. 准备索引
    trace_by_occurrence_index = {
        trace.source_occurrence_index: trace
        for trace in language_trace_items
    }

    sentence_child_traces: dict[int, list[LanguageTraceItem]] = {}
    paragraph_child_traces: dict[int, list[LanguageTraceItem]] = {}
    document_child_traces: dict[int, list[LanguageTraceItem]] = {}

    language_context_bundle_parent_missing_count = 0
    language_context_bundle_child_missing_count = 0

    # B. 遍历 language_hierarchy_edges 聚合 children
    for edge in language_hierarchy_edges:
        # A. 找 parent_trace
        parent_trace = trace_by_occurrence_index.get(edge.parent_occurrence_index)
        if parent_trace is None:
            language_context_bundle_parent_missing_count += 1
            continue

        # B. 找 child_trace
        child_trace = trace_by_occurrence_index.get(edge.child_occurrence_index)
        if child_trace is None:
            language_context_bundle_child_missing_count += 1
            continue

        # C. 按 relation_type 聚合
        if edge.relation_type in ["sentence_to_word", "sentence_to_char"]:
            sentence_child_traces.setdefault(parent_trace.trace_index, []).append(child_trace)
        elif edge.relation_type == "paragraph_to_sentence":
            paragraph_child_traces.setdefault(parent_trace.trace_index, []).append(child_trace)
        elif edge.relation_type == "document_to_paragraph":
            document_child_traces.setdefault(parent_trace.trace_index, []).append(child_trace)

    # C. 内部构建函数
    language_context_bundles: list[LanguageContextBundleItem] = []

    def append_bundle(
        bundle_type: str,
        parent_trace: LanguageTraceItem,
        child_traces: list[LanguageTraceItem],
        relation_type: str,
    ):
        # child_traces 按 trace_index 排序
        sorted_child_traces = sorted(child_traces, key=lambda x: x.trace_index)
        
        child_trace_indices = tuple(child.trace_index for child in sorted_child_traces)
        child_occurrence_indices = tuple(child.source_occurrence_index for child in sorted_child_traces)
        child_frame_types = tuple(child.frame_type for child in sorted_child_traces)
        
        bundle_signature = build_language_context_bundle_signature(
            bundle_type=bundle_type,
            parent_trace_index=parent_trace.trace_index,
            child_trace_indices=child_trace_indices,
        )

        language_context_bundles.append(LanguageContextBundleItem(
            bundle_index=len(language_context_bundles),
            bundle_type=bundle_type,
            bundle_signature=bundle_signature,
            parent_trace_index=parent_trace.trace_index,
            parent_occurrence_index=parent_trace.source_occurrence_index,
            parent_frame_type=parent_trace.frame_type,
            child_trace_indices=child_trace_indices,
            child_occurrence_indices=child_occurrence_indices,
            child_frame_types=child_frame_types,
            relation_type=relation_type,
            bundle_strength=1.0,
            source_tag=parent_trace.source_tag,
        ))

    # D. 构建三类 bundle (sentence → paragraph → document)
    # A. sentence_context_bundle
    for parent_trace_index in sorted(sentence_child_traces.keys()):
        parent_trace = language_trace_items[parent_trace_index]
        children = sentence_child_traces[parent_trace_index]
        append_bundle(
            bundle_type="sentence_context_bundle",
            parent_trace=parent_trace,
            child_traces=children,
            relation_type="sentence_to_word_char",
        )

    # B. paragraph_context_bundle
    for parent_trace_index in sorted(paragraph_child_traces.keys()):
        parent_trace = language_trace_items[parent_trace_index]
        children = paragraph_child_traces[parent_trace_index]
        append_bundle(
            bundle_type="paragraph_context_bundle",
            parent_trace=parent_trace,
            child_traces=children,
            relation_type="paragraph_to_sentence",
        )

    # C. document_context_bundle
    for parent_trace_index in sorted(document_child_traces.keys()):
        parent_trace = language_trace_items[parent_trace_index]
        children = document_child_traces[parent_trace_index]
        append_bundle(
            bundle_type="document_context_bundle",
            parent_trace=parent_trace,
            child_traces=children,
            relation_type="document_to_paragraph",
        )

    # E. summary 统计
    language_context_bundle_total_count = len(language_context_bundles)

    sentence_context_bundle_count = sum(1 for x in language_context_bundles if x.bundle_type == "sentence_context_bundle")
    paragraph_context_bundle_count = sum(1 for x in language_context_bundles if x.bundle_type == "paragraph_context_bundle")
    document_context_bundle_count = sum(1 for x in language_context_bundles if x.bundle_type == "document_context_bundle")

    language_context_bundle_signature_unique_count = len(set(x.bundle_signature for x in language_context_bundles))

    language_context_bundle_empty_child_count = sum(
        1 for x in language_context_bundles if len(x.child_trace_indices) == 0
    )

    # child total count
    sentence_context_word_child_total_count = 0
    sentence_context_char_child_total_count = 0
    paragraph_context_sentence_child_total_count = 0
    document_context_paragraph_child_total_count = 0

    for bundle in language_context_bundles:
        if bundle.bundle_type == "sentence_context_bundle":
            sentence_context_word_child_total_count += sum(1 for ft in bundle.child_frame_types if ft == "word")
            sentence_context_char_child_total_count += sum(1 for ft in bundle.child_frame_types if ft == "char")
        elif bundle.bundle_type == "paragraph_context_bundle":
            paragraph_context_sentence_child_total_count += sum(1 for ft in bundle.child_frame_types if ft == "sentence")
        elif bundle.bundle_type == "document_context_bundle":
            document_context_paragraph_child_total_count += sum(1 for ft in bundle.child_frame_types if ft == "paragraph")

    # F. ready flag
    # [GOLDEN SAMPLE] rainy_riverbank_golden_sample_match_flag
    rainy_riverbank_golden_sample_match_flag = (
        language_context_bundle_total_count == 69
        and sentence_context_word_child_total_count == 265
        and sentence_context_char_child_total_count == 951
        and paragraph_context_sentence_child_total_count == 54
        and document_context_paragraph_child_total_count == 14
    )

    language_context_bundle_ready_flag = (
        language_context_bundle_total_count == (
            sentence_context_bundle_count
            + paragraph_context_bundle_count
            + document_context_bundle_count
        )
        and language_context_bundle_signature_unique_count == language_context_bundle_total_count
        and language_context_bundle_parent_missing_count == 0
        and language_context_bundle_child_missing_count == 0
        and language_context_bundle_empty_child_count == 0
        and sentence_context_bundle_count > 0
        and paragraph_context_bundle_count > 0
        and document_context_bundle_count == 1
    )

    # G. 返回
    summary = {
        "language_context_bundle_total_count": language_context_bundle_total_count,
        "sentence_context_bundle_count": sentence_context_bundle_count,
        "paragraph_context_bundle_count": paragraph_context_bundle_count,
        "document_context_bundle_count": document_context_bundle_count,
        "language_context_bundle_signature_unique_count": language_context_bundle_signature_unique_count,
        "language_context_bundle_parent_missing_count": language_context_bundle_parent_missing_count,
        "language_context_bundle_child_missing_count": language_context_bundle_child_missing_count,
        "language_context_bundle_empty_child_count": language_context_bundle_empty_child_count,
        "sentence_context_word_child_total_count": sentence_context_word_child_total_count,
        "sentence_context_char_child_total_count": sentence_context_char_child_total_count,
        "paragraph_context_sentence_child_total_count": paragraph_context_sentence_child_total_count,
        "document_context_paragraph_child_total_count": document_context_paragraph_child_total_count,
        # [GOLDEN SAMPLE]
        "rainy_riverbank_golden_sample_match_flag": rainy_riverbank_golden_sample_match_flag,
        "language_context_bundle_ready_flag": language_context_bundle_ready_flag,
    }

    return language_context_bundles, summary


# ============================================================
# Language Prestate Candidate Helpers
# ============================================================

def map_bundle_type_to_language_prestate_type(bundle_type: str) -> str:
    """
    N11.4 将 bundle type 映射到 language prestate type
    
    逻辑：
    - sentence_context_bundle -> sentence_language_prestate
    - paragraph_context_bundle -> paragraph_language_prestate
    - document_context_bundle -> document_language_prestate
    - 其他类型抛 ValueError
    
    Args:
        bundle_type: bundle 类型
        
    Returns:
        str: language prestate type
    """
    mapping = {
        "sentence_context_bundle": "sentence_language_prestate",
        "paragraph_context_bundle": "paragraph_language_prestate",
        "document_context_bundle": "document_language_prestate",
    }
    
    if bundle_type not in mapping:
        raise ValueError(f"Invalid bundle_type: {bundle_type}")
    
    return mapping[bundle_type]


def build_language_prestate_candidate_signature(
    candidate_type: str,
    source_bundle_signature: tuple[int, ...],
) -> tuple[int, ...]:
    """
    N11.4 构建 language prestate candidate signature
    
    逻辑：
    - candidate_type 必须在 LANGUAGE_PRESTATE_TYPE_CODE 中
    - source_bundle_signature 不能为空
    - 返回：(LANGUAGE_PRESTATE_TYPE_CODE[candidate_type], *tuple(source_bundle_signature))
    
    Args:
        candidate_type: candidate 类型
        source_bundle_signature: 源 bundle 签名
        
    Returns:
        tuple: (candidate_type_code, *source_bundle_signature)
    """
    if candidate_type not in LANGUAGE_PRESTATE_TYPE_CODE:
        raise ValueError(f"Invalid candidate_type: {candidate_type}")
    
    if not source_bundle_signature:
        raise ValueError("source_bundle_signature is empty")
    
    return (
        LANGUAGE_PRESTATE_TYPE_CODE[candidate_type],
        *tuple(source_bundle_signature),
    )


def build_language_prestate_candidate_from_bundle(
    bundle: LanguageContextBundleItem,
    candidate_index: int,
) -> LanguagePrestateCandidate:
    """
    N11.4 从 LanguageContextBundleItem 构建 LanguagePrestateCandidate
    
    逻辑：
    - candidate_type = map_bundle_type_to_language_prestate_type(bundle.bundle_type)
    - candidate_signature = build_language_prestate_candidate_signature(...)
    - 返回 LanguagePrestateCandidate，字段来自 bundle
    
    Args:
        bundle: LanguageContextBundleItem
        candidate_index: candidate 序列索引
        
    Returns:
        LanguagePrestateCandidate
    """
    candidate_type = map_bundle_type_to_language_prestate_type(bundle.bundle_type)
    
    candidate_signature = build_language_prestate_candidate_signature(
        candidate_type=candidate_type,
        source_bundle_signature=bundle.bundle_signature,
    )

    return LanguagePrestateCandidate(
        candidate_index=candidate_index,
        candidate_type=candidate_type,
        candidate_signature=candidate_signature,
        source_bundle_index=bundle.bundle_index,
        source_bundle_type=bundle.bundle_type,
        source_bundle_signature=bundle.bundle_signature,
        parent_trace_index=bundle.parent_trace_index,
        parent_occurrence_index=bundle.parent_occurrence_index,
        parent_frame_type=bundle.parent_frame_type,
        child_trace_indices=bundle.child_trace_indices,
        child_occurrence_indices=bundle.child_occurrence_indices,
        child_frame_types=bundle.child_frame_types,
        prestate_strength=bundle.bundle_strength,
        source_tag=bundle.source_tag,
    )


def build_language_prestate_candidates_from_bundles(
    language_context_bundles: list[LanguageContextBundleItem],
) -> tuple[list[LanguagePrestateCandidate], dict]:
    """
    N11.4 从 language_context_bundles 构建 language_prestate_candidates
    
    逻辑：
    A. 初始化
    B. 按 language_context_bundles 原顺序遍历，不重新排序
    C. consistency 检查
    D. summary 统计
    E. ready flag
    F. 返回
    
    Args:
        language_context_bundles: LanguageContextBundleItem 列表
        
    Returns:
        tuple: (language_prestate_candidates, summary_dict)
    """
    # A. 初始化
    language_prestate_candidates = []

    # B. 按 language_context_bundles 原顺序遍历
    for candidate_index, bundle in enumerate(language_context_bundles):
        candidate = build_language_prestate_candidate_from_bundle(
            bundle=bundle,
            candidate_index=candidate_index,
        )
        language_prestate_candidates.append(candidate)

    # C. consistency 检查
    bundle_index_set = set(bundle.bundle_index for bundle in language_context_bundles)

    language_prestate_candidate_source_missing_count = 0
    language_prestate_candidate_empty_child_count = 0

    for candidate in language_prestate_candidates:
        # A. source missing
        if candidate.source_bundle_index not in bundle_index_set:
            language_prestate_candidate_source_missing_count += 1

        # B. empty child
        if len(candidate.child_trace_indices) == 0:
            language_prestate_candidate_empty_child_count += 1

    # D. summary 统计
    language_prestate_candidate_total_count = len(language_prestate_candidates)

    sentence_language_prestate_candidate_count = sum(
        1 for x in language_prestate_candidates if x.candidate_type == "sentence_language_prestate"
    )
    paragraph_language_prestate_candidate_count = sum(
        1 for x in language_prestate_candidates if x.candidate_type == "paragraph_language_prestate"
    )
    document_language_prestate_candidate_count = sum(
        1 for x in language_prestate_candidates if x.candidate_type == "document_language_prestate"
    )

    # [CONTEXT BUNDLE COUNTS] from language_context_bundles
    sentence_context_bundle_count = sum(1 for b in language_context_bundles if b.bundle_type == "sentence_context_bundle")
    paragraph_context_bundle_count = sum(1 for b in language_context_bundles if b.bundle_type == "paragraph_context_bundle")
    document_context_bundle_count = sum(1 for b in language_context_bundles if b.bundle_type == "document_context_bundle")

    language_prestate_candidate_signature_unique_count = len(
        set(x.candidate_signature for x in language_prestate_candidates)
    )
    language_prestate_candidate_source_bundle_ref_unique_count = len(
        set(x.source_bundle_index for x in language_prestate_candidates)
    )

    # child total count
    sentence_language_prestate_child_total_count = sum(
        len(x.child_trace_indices)
        for x in language_prestate_candidates
        if x.candidate_type == "sentence_language_prestate"
    )
    paragraph_language_prestate_child_total_count = sum(
        len(x.child_trace_indices)
        for x in language_prestate_candidates
        if x.candidate_type == "paragraph_language_prestate"
    )
    document_language_prestate_child_total_count = sum(
        len(x.child_trace_indices)
        for x in language_prestate_candidates
        if x.candidate_type == "document_language_prestate"
    )

    # E. ready flag
    # [GOLDEN SAMPLE] rainy_riverbank_golden_sample_match_flag
    rainy_riverbank_golden_sample_match_flag = (
        language_prestate_candidate_total_count == 69
        and sentence_language_prestate_child_total_count == 1216
        and paragraph_language_prestate_child_total_count == 54
        and document_language_prestate_child_total_count == 14
    )

    language_prestate_candidate_ready_flag = (
        language_prestate_candidate_total_count == (
            sentence_language_prestate_candidate_count
            + paragraph_language_prestate_candidate_count
            + document_language_prestate_candidate_count
        )
        and language_prestate_candidate_signature_unique_count == language_prestate_candidate_total_count
        and language_prestate_candidate_source_bundle_ref_unique_count == language_prestate_candidate_total_count
        and language_prestate_candidate_source_missing_count == 0
        and language_prestate_candidate_empty_child_count == 0
        and sentence_language_prestate_candidate_count == sentence_context_bundle_count
        and paragraph_language_prestate_candidate_count == paragraph_context_bundle_count
        and document_language_prestate_candidate_count == document_context_bundle_count
    )

    # F. 返回
    summary = {
        "language_prestate_candidate_total_count": language_prestate_candidate_total_count,
        "sentence_language_prestate_candidate_count": sentence_language_prestate_candidate_count,
        "paragraph_language_prestate_candidate_count": paragraph_language_prestate_candidate_count,
        "document_language_prestate_candidate_count": document_language_prestate_candidate_count,
        "language_prestate_candidate_signature_unique_count": language_prestate_candidate_signature_unique_count,
        "language_prestate_candidate_source_bundle_ref_unique_count": language_prestate_candidate_source_bundle_ref_unique_count,
        "language_prestate_candidate_source_missing_count": language_prestate_candidate_source_missing_count,
        "language_prestate_candidate_empty_child_count": language_prestate_candidate_empty_child_count,
        "sentence_language_prestate_child_total_count": sentence_language_prestate_child_total_count,
        "paragraph_language_prestate_child_total_count": paragraph_language_prestate_child_total_count,
        "document_language_prestate_child_total_count": document_language_prestate_child_total_count,
        # [GOLDEN SAMPLE]
        "rainy_riverbank_golden_sample_match_flag": rainy_riverbank_golden_sample_match_flag,
        "language_prestate_candidate_ready_flag": language_prestate_candidate_ready_flag,
    }

    return language_prestate_candidates, summary


# ============================================================
# Language Bridge Consistency Helpers
# ============================================================

def build_language_bridge_consistency_summary(
    language_occurrences: list[LanguageFrameOccurrence],
    language_exposure_sequence: list[LanguageExposureItem],
    language_trace_items: list[LanguageTraceItem],
    language_context_bundles: list[LanguageContextBundleItem],
    language_prestate_candidates: list[LanguagePrestateCandidate],
) -> dict:
    """
    N11.5.1 检查 N11.1-N11.4 的引用链是否一致
    
    逻辑：
    A. 准备索引
    B. 检查 occurrence → exposure
    C. 检查 exposure → trace
    D. 检查 parent trace → bundle
    E. 检查 child trace → bundle
    F. 检查 bundle → prestate candidate
    G. count match flag
    H. signature unique flag
    I. reference consistent flag
    J. ready flag
    K. 返回 summary
    
    Args:
        language_occurrences: LanguageFrameOccurrence 列表
        language_exposure_sequence: LanguageExposureItem 列表
        language_trace_items: LanguageTraceItem 列表
        language_context_bundles: LanguageContextBundleItem 列表
        language_prestate_candidates: LanguagePrestateCandidate 列表
        
    Returns:
        dict: consistency summary
    """
    # A. 准备索引
    occurrence_index_set = set(
        occurrence.occurrence_index
        for occurrence in language_occurrences
    )

    exposure_by_occurrence_index = {
        exposure.occurrence_index: exposure
        for exposure in language_exposure_sequence
    }

    exposure_index_set = set(
        exposure.exposure_index
        for exposure in language_exposure_sequence
    )

    trace_by_exposure_index = {
        trace.source_exposure_index: trace
        for trace in language_trace_items
    }

    trace_index_set = set(
        trace.trace_index
        for trace in language_trace_items
    )

    bundle_parent_trace_index_set = set(
        bundle.parent_trace_index
        for bundle in language_context_bundles
    )

    bundle_child_trace_index_set = set()
    for bundle in language_context_bundles:
        for child_idx in bundle.child_trace_indices:
            bundle_child_trace_index_set.add(child_idx)

    bundle_index_set = set(
        bundle.bundle_index
        for bundle in language_context_bundles
    )

    prestate_source_bundle_index_set = set(
        candidate.source_bundle_index
        for candidate in language_prestate_candidates
    )

    # B. 检查 occurrence → exposure
    language_bridge_occurrence_to_exposure_missing_count = 0
    for occurrence_index in occurrence_index_set:
        if occurrence_index not in exposure_by_occurrence_index:
            language_bridge_occurrence_to_exposure_missing_count += 1

    # C. 检查 exposure → trace
    language_bridge_exposure_to_trace_missing_count = 0
    for exposure_index in exposure_index_set:
        if exposure_index not in trace_by_exposure_index:
            language_bridge_exposure_to_trace_missing_count += 1

    # D. 检查 parent trace → bundle
    # 只有 sentence / paragraph / document trace 应该作为 parent 进入 bundle
    language_bridge_parent_trace_to_bundle_missing_count = 0
    for trace in language_trace_items:
        if trace.frame_type in ("sentence", "paragraph", "document"):
            if trace.trace_index not in bundle_parent_trace_index_set:
                language_bridge_parent_trace_to_bundle_missing_count += 1

    # E. 检查 child trace → bundle
    # word / char trace 应该作为 sentence bundle 的 child
    # sentence trace 应该作为 paragraph bundle 的 child
    # paragraph trace 应该作为 document bundle 的 child
    # document trace 不作为 child 检查
    language_bridge_child_trace_to_bundle_missing_count = 0
    for trace in language_trace_items:
        if trace.frame_type in ("word", "char", "sentence", "paragraph"):
            if trace.trace_index not in bundle_child_trace_index_set:
                language_bridge_child_trace_to_bundle_missing_count += 1

    # F. 检查 bundle → prestate candidate
    language_bridge_bundle_to_prestate_missing_count = 0
    for bundle_index in bundle_index_set:
        if bundle_index not in prestate_source_bundle_index_set:
            language_bridge_bundle_to_prestate_missing_count += 1

    # G. count match flag
    language_bridge_exposure_count_match_flag = (
        len(language_exposure_sequence) == len(language_occurrences)
    )

    language_bridge_trace_count_match_flag = (
        len(language_trace_items) == len(language_exposure_sequence)
    )

    language_bridge_bundle_count_match_flag = (
        len(language_context_bundles) == 69
    )

    language_bridge_prestate_count_match_flag = (
        len(language_prestate_candidates) == len(language_context_bundles)
    )

    # H. signature unique flag
    language_bridge_signature_unique_flag = (
        len(set(exposure.exposure_signature for exposure in language_exposure_sequence)) == len(language_exposure_sequence)
        and len(set(trace.language_trace_signature for trace in language_trace_items)) == len(language_trace_items)
        and len(set(bundle.bundle_signature for bundle in language_context_bundles)) == len(language_context_bundles)
        and len(set(candidate.candidate_signature for candidate in language_prestate_candidates)) == len(language_prestate_candidates)
    )

    # I. reference consistent flag
    language_bridge_reference_consistent_flag = (
        language_bridge_occurrence_to_exposure_missing_count == 0
        and language_bridge_exposure_to_trace_missing_count == 0
        and language_bridge_parent_trace_to_bundle_missing_count == 0
        and language_bridge_child_trace_to_bundle_missing_count == 0
        and language_bridge_bundle_to_prestate_missing_count == 0
    )

    # J. ready flag
    language_bridge_consistency_ready_flag = (
        language_bridge_exposure_count_match_flag
        and language_bridge_trace_count_match_flag
        and language_bridge_bundle_count_match_flag
        and language_bridge_prestate_count_match_flag
        and language_bridge_signature_unique_flag
        and language_bridge_reference_consistent_flag
    )

    # K. 返回 summary
    summary = {
        "language_bridge_occurrence_to_exposure_missing_count": language_bridge_occurrence_to_exposure_missing_count,
        "language_bridge_exposure_to_trace_missing_count": language_bridge_exposure_to_trace_missing_count,
        "language_bridge_parent_trace_to_bundle_missing_count": language_bridge_parent_trace_to_bundle_missing_count,
        "language_bridge_child_trace_to_bundle_missing_count": language_bridge_child_trace_to_bundle_missing_count,
        "language_bridge_bundle_to_prestate_missing_count": language_bridge_bundle_to_prestate_missing_count,

        "language_bridge_exposure_count": len(language_exposure_sequence),
        "language_bridge_trace_count": len(language_trace_items),
        "language_bridge_bundle_count": len(language_context_bundles),
        "language_bridge_prestate_candidate_count": len(language_prestate_candidates),

        "language_bridge_exposure_count_match_flag": language_bridge_exposure_count_match_flag,
        "language_bridge_trace_count_match_flag": language_bridge_trace_count_match_flag,
        "language_bridge_bundle_count_match_flag": language_bridge_bundle_count_match_flag,
        "language_bridge_prestate_count_match_flag": language_bridge_prestate_count_match_flag,

        "language_bridge_signature_unique_flag": language_bridge_signature_unique_flag,
        "language_bridge_reference_consistent_flag": language_bridge_reference_consistent_flag,
        "language_bridge_consistency_ready_flag": language_bridge_consistency_ready_flag,
    }

    return summary


# ============================================================
# Language Bridge Final Summary Helpers
# ============================================================

def build_n11_final_summary(
    language_exposure_summary: dict,
    language_trace_summary: dict,
    language_context_bundle_summary: dict,
    language_prestate_candidate_summary: dict,
    language_bridge_consistency_summary: dict,
) -> dict:
    """
    [IO] IN: 5 summaries (exposure, trace, bundle, prestate, consistency) | OUT: n11_final_summary
    N11.5.2 汇总 N11.1-N11.5.1 的 ready flag 和关键数量，作为 N11 封版检查
    
    Args:
        language_exposure_summary: N11.1 exposure summary
        language_trace_summary: N11.2 trace summary
        language_context_bundle_summary: N11.3 bundle summary
        language_prestate_candidate_summary: N11.4 prestate candidate summary
        language_bridge_consistency_summary: N11.5.1 bridge consistency summary
        
    Returns:
        dict: N11 final summary
    """
    # 2. 读取 ready flag
    language_exposure_ready_flag = language_exposure_summary.get("language_exposure_ready_flag", False)
    language_trace_ready_flag = language_trace_summary.get("language_trace_ready_flag", False)
    language_context_bundle_ready_flag = language_context_bundle_summary.get("language_context_bundle_ready_flag", False)
    language_prestate_candidate_ready_flag = language_prestate_candidate_summary.get("language_prestate_candidate_ready_flag", False)
    language_bridge_consistency_ready_flag = language_bridge_consistency_summary.get("language_bridge_consistency_ready_flag", False)

    # 3. 读取关键数量
    language_exposure_total_count = language_exposure_summary.get("language_exposure_total_count", 0)
    language_trace_total_count = language_trace_summary.get("language_trace_total_count", 0)
    language_context_bundle_total_count = language_context_bundle_summary.get("language_context_bundle_total_count", 0)
    language_prestate_candidate_total_count = language_prestate_candidate_summary.get("language_prestate_candidate_total_count", 0)

    sentence_context_bundle_count = language_context_bundle_summary.get("sentence_context_bundle_count", 0)
    paragraph_context_bundle_count = language_context_bundle_summary.get("paragraph_context_bundle_count", 0)
    document_context_bundle_count = language_context_bundle_summary.get("document_context_bundle_count", 0)

    sentence_language_prestate_candidate_count = language_prestate_candidate_summary.get("sentence_language_prestate_candidate_count", 0)
    paragraph_language_prestate_candidate_count = language_prestate_candidate_summary.get("paragraph_language_prestate_candidate_count", 0)
    document_language_prestate_candidate_count = language_prestate_candidate_summary.get("document_language_prestate_candidate_count", 0)

    # 4. n11_final_ready_flag
    n11_final_ready_flag = (
        language_exposure_ready_flag
        and language_trace_ready_flag
        and language_context_bundle_ready_flag
        and language_prestate_candidate_ready_flag
        and language_bridge_consistency_ready_flag
    )

    # 5. 返回 summary
    summary = {
        "language_exposure_ready_flag": language_exposure_ready_flag,
        "language_trace_ready_flag": language_trace_ready_flag,
        "language_context_bundle_ready_flag": language_context_bundle_ready_flag,
        "language_prestate_candidate_ready_flag": language_prestate_candidate_ready_flag,
        "language_bridge_consistency_ready_flag": language_bridge_consistency_ready_flag,

        "language_exposure_total_count": language_exposure_total_count,
        "language_trace_total_count": language_trace_total_count,
        "language_context_bundle_total_count": language_context_bundle_total_count,
        "language_prestate_candidate_total_count": language_prestate_candidate_total_count,

        "sentence_context_bundle_count": sentence_context_bundle_count,
        "paragraph_context_bundle_count": paragraph_context_bundle_count,
        "document_context_bundle_count": document_context_bundle_count,

        "sentence_language_prestate_candidate_count": sentence_language_prestate_candidate_count,
        "paragraph_language_prestate_candidate_count": paragraph_language_prestate_candidate_count,
        "document_language_prestate_candidate_count": document_language_prestate_candidate_count,

        "n11_final_ready_flag": n11_final_ready_flag,
    }

    return summary



# ============================================================
# Language Frame Memory Injection Helpers
# ============================================================

def inject_language_frame_candidates_to_frame_memory(
    base_frame_memory: FrameMemoryState,
    language_frame_candidates: list[FrameCandidate],
    step_index: int,
) -> tuple[FrameMemoryState, dict]:
    """
    N10.5.2 将语言帧 candidates 注入到 FrameMemory 中
    
    逻辑：
    A. 统计注入前数量
    B. 复制 FrameMemory（使用 deepcopy）
    C. 调用 update_frame_memory
    D. 统计注入后数量
    E. 统计 source_type
    F. 检查 signature 是否全部进入 frame_key_to_id
    G. ready flag
    H. 返回
    
    Args:
        base_frame_memory: 原始 FrameMemory
        language_frame_candidates: 语言帧 candidates
        step_index: 当前步骤索引
        
    Returns:
        tuple: (language_injected_frame_memory, summary)
    """
    # A. 统计注入前数量
    frame_memory_count_before_language_injection = len(base_frame_memory.frame_registry)
    
    # B. 复制 FrameMemory（必须使用 deepcopy）
    language_injected_frame_memory = deepcopy(base_frame_memory)
    
    # C. 调用现有 update_frame_memory
    language_injected_frame_memory = update_frame_memory(
        frame_memory=language_injected_frame_memory,
        candidates=language_frame_candidates,
        step_index=step_index,
    )
    
    # D. 统计注入后数量
    frame_memory_count_after_language_injection = len(language_injected_frame_memory.frame_registry)
    language_frame_memory_candidate_count = len(language_frame_candidates)
    language_frame_memory_inserted_count = (
        frame_memory_count_after_language_injection
        - frame_memory_count_before_language_injection
    )
    language_frame_memory_reused_count = (
        language_frame_memory_candidate_count
        - language_frame_memory_inserted_count
    )
    
    # E. 统计 source_type
    language_frame_memory_source_type_count = sum(
        1
        for frame in language_injected_frame_memory.frame_registry.values()
        if frame.source_type == "language_frame"
    )
    
    # F. 检查 signature 是否全部进入 frame_key_to_id
    language_frame_memory_missing_signature_count = 0
    for candidate in language_frame_candidates:
        key = ("language_frame", candidate.frame_signature)
        if key not in language_injected_frame_memory.frame_key_to_id:
            language_frame_memory_missing_signature_count += 1
    
    # G. ready flag
    language_frame_memory_injection_ready_flag = (
        language_frame_memory_candidate_count > 0
        and frame_memory_count_after_language_injection > frame_memory_count_before_language_injection
        and language_frame_memory_inserted_count > 0
        and language_frame_memory_source_type_count == language_frame_memory_candidate_count
        and language_frame_memory_missing_signature_count == 0
    )
    
    # H. 返回
    summary = {
        "frame_memory_count_before_language_injection": frame_memory_count_before_language_injection,
        "frame_memory_count_after_language_injection": frame_memory_count_after_language_injection,
        "language_frame_memory_candidate_count": language_frame_memory_candidate_count,
        "language_frame_memory_inserted_count": language_frame_memory_inserted_count,
        "language_frame_memory_reused_count": language_frame_memory_reused_count,
        "language_frame_memory_source_type_count": language_frame_memory_source_type_count,
        "language_frame_memory_missing_signature_count": language_frame_memory_missing_signature_count,
        "language_frame_memory_injection_ready_flag": language_frame_memory_injection_ready_flag,
    }
    
    return language_injected_frame_memory, summary


# ============================================================
# Language Repeated Injection Helpers
# ============================================================

def run_repeated_language_frame_injection_observation(
    base_frame_memory: FrameMemoryState,
    language_frame_candidates: list[FrameCandidate],
    base_step_index: int,
    round_count: int = 3,
) -> tuple[FrameMemoryState, dict]:
    """
    N10.6.1 运行多轮语言帧注入观测
    
    在临时 FrameMemory 副本上连续注入同一批 language_frame_candidates 3 轮
    
    Args:
        base_frame_memory: 原始 FrameMemory
        language_frame_candidates: 语言帧 candidates
        base_step_index: 基础步骤索引
        round_count: 注入轮数（默认 3）
        
    Returns:
        tuple: (language_repeated_frame_memory, summary)
    """
    # A. 初始化
    language_repeated_frame_memory = deepcopy(base_frame_memory)
    language_repeated_candidate_count = len(language_frame_candidates)
    language_repeated_initial_frame_count = len(language_repeated_frame_memory.frame_registry)
    
    round_inserted_counts = []
    round_reused_counts = []
    round_before_counts = []
    round_after_counts = []
    round_step_indices = []
    
    # B. 连续注入 round_count 轮
    for round_index in range(round_count):
        round_step_index = base_step_index + round_index + 1
        
        before_count = len(language_repeated_frame_memory.frame_registry)
        
        # 调用现有 update_frame_memory
        language_repeated_frame_memory = update_frame_memory(
            frame_memory=language_repeated_frame_memory,
            candidates=language_frame_candidates,
            step_index=round_step_index,
        )
        
        after_count = len(language_repeated_frame_memory.frame_registry)
        inserted_count = after_count - before_count
        reused_count = language_repeated_candidate_count - inserted_count
        
        round_before_counts.append(before_count)
        round_after_counts.append(after_count)
        round_inserted_counts.append(inserted_count)
        round_reused_counts.append(reused_count)
        round_step_indices.append(round_step_index)
    
    # 3. 注入后检查 language_frame signatures
    language_repeated_signature_missing_count = 0
    language_frame_ages = []
    language_frame_last_seen_steps = []
    
    for candidate in language_frame_candidates:
        key = ("language_frame", candidate.frame_signature)
        if key not in language_repeated_frame_memory.frame_key_to_id:
            language_repeated_signature_missing_count += 1
        else:
            frame_id = language_repeated_frame_memory.frame_key_to_id[key]
            frame = language_repeated_frame_memory.frame_registry[frame_id]
            language_frame_ages.append(frame.age)
            language_frame_last_seen_steps.append(frame.last_seen_step)
    
    # 4. 统计 age / last_seen
    if language_frame_ages:
        language_repeated_frame_age_min = min(language_frame_ages)
        language_repeated_frame_age_max = max(language_frame_ages)
        language_repeated_frame_age_mean = sum(language_frame_ages) / len(language_frame_ages)
    else:
        language_repeated_frame_age_min = 0
        language_repeated_frame_age_max = 0
        language_repeated_frame_age_mean = 0
    
    if language_frame_last_seen_steps:
        language_repeated_last_seen_step_min = min(language_frame_last_seen_steps)
        language_repeated_last_seen_step_max = max(language_frame_last_seen_steps)
    else:
        language_repeated_last_seen_step_min = -1
        language_repeated_last_seen_step_max = -1
    
    # 5. ready flag
    language_repeated_final_frame_count = len(language_repeated_frame_memory.frame_registry)
    
    language_repeated_injection_ready_flag = (
        language_repeated_candidate_count > 0
        and round_count == 3
        and language_repeated_initial_frame_count >= 0
        and language_repeated_final_frame_count >= language_repeated_initial_frame_count
        and round_inserted_counts[0] > 0
        and round_reused_counts[0] == 0
        and round_inserted_counts[1] == 0
        and round_reused_counts[1] == language_repeated_candidate_count
        and round_inserted_counts[2] == 0
        and round_reused_counts[2] == language_repeated_candidate_count
        and language_repeated_signature_missing_count == 0
        and language_repeated_frame_age_min > 0
        and language_repeated_last_seen_step_min == base_step_index + round_count
        and language_repeated_last_seen_step_max == base_step_index + round_count
    )
    
    # 6. 返回 summary
    summary = {
        "language_repeated_injection_round_count": round_count,
        "language_repeated_candidate_count": language_repeated_candidate_count,
        "language_repeated_initial_frame_count": language_repeated_initial_frame_count,
        "language_repeated_final_frame_count": language_repeated_final_frame_count,
        
        "language_repeated_round_step_indices": round_step_indices,
        "language_repeated_round_before_counts": round_before_counts,
        "language_repeated_round_after_counts": round_after_counts,
        "language_repeated_round_inserted_counts": round_inserted_counts,
        "language_repeated_round_reused_counts": round_reused_counts,
        
        "language_repeated_first_round_inserted_count": round_inserted_counts[0],
        "language_repeated_second_round_inserted_count": round_inserted_counts[1],
        "language_repeated_second_round_reused_count": round_reused_counts[1],
        "language_repeated_third_round_inserted_count": round_inserted_counts[2],
        "language_repeated_third_round_reused_count": round_reused_counts[2],
        
        "language_repeated_signature_missing_count": language_repeated_signature_missing_count,
        "language_repeated_frame_age_min": language_repeated_frame_age_min,
        "language_repeated_frame_age_max": language_repeated_frame_age_max,
        "language_repeated_frame_age_mean": language_repeated_frame_age_mean,
        "language_repeated_last_seen_step_min": language_repeated_last_seen_step_min,
        "language_repeated_last_seen_step_max": language_repeated_last_seen_step_max,
        "language_repeated_injection_ready_flag": language_repeated_injection_ready_flag,
    }
    
    return language_repeated_frame_memory, summary


# ============================================================
# Language Frame Type Deposit Helpers
# ============================================================

def build_language_frame_type_deposit_summary(
    language_repeated_frame_memory: FrameMemoryState,
    language_candidate_debug_map: dict[tuple[int, ...], dict],
) -> dict:
    """
    N10.6.2 构建语言帧类型分组沉淀 summary
    
    基于 language_repeated_frame_memory 和 language_candidate_debug_map 做分组统计
    
    Args:
        language_repeated_frame_memory: 多轮注入后的 FrameMemory
        language_candidate_debug_map: candidate debug map
        
    Returns:
        dict: 分组沉淀 summary
    """
    # A. 初始化五类统计容器
    frame_types = ("char", "word", "sentence", "paragraph", "document")
    
    count_by_type = {ft: 0 for ft in frame_types}
    missing_count_by_type = {ft: 0 for ft in frame_types}
    age_values_by_type = {ft: [] for ft in frame_types}
    last_seen_values_by_type = {ft: [] for ft in frame_types}
    
    # B. 遍历 language_candidate_debug_map
    for signature, debug_info in language_candidate_debug_map.items():
        frame_type = debug_info.get("frame_type", "")
        
        # 如果 frame_type 不在 frame_types，跳过
        if frame_type not in frame_types:
            continue
        
        count_by_type[frame_type] += 1
        
        key = ("language_frame", signature)
        
        # 检查 key 是否在 frame_key_to_id 中
        if key not in language_repeated_frame_memory.frame_key_to_id:
            missing_count_by_type[frame_type] += 1
            continue
        
        frame_id = language_repeated_frame_memory.frame_key_to_id[key]
        
        # 检查 frame_id 是否在 frame_registry 中
        if frame_id not in language_repeated_frame_memory.frame_registry:
            missing_count_by_type[frame_type] += 1
            continue
        
        frame = language_repeated_frame_memory.frame_registry[frame_id]
        
        # 记录 age 和 last_seen_step
        age_values_by_type[frame_type].append(frame.age)
        last_seen_values_by_type[frame_type].append(frame.last_seen_step)
    
    # 3. 每类 age / last_seen 统计
    def _min_max_mean(values: list[int]) -> tuple[int, int, float]:
        if not values:
            return (0, 0, 0.0)
        return (min(values), max(values), sum(values) / len(values))
    
    # 为每类生成统计
    char_age_min, char_age_max, char_age_mean = _min_max_mean(age_values_by_type["char"])
    word_age_min, word_age_max, word_age_mean = _min_max_mean(age_values_by_type["word"])
    sentence_age_min, sentence_age_max, sentence_age_mean = _min_max_mean(age_values_by_type["sentence"])
    paragraph_age_min, paragraph_age_max, paragraph_age_mean = _min_max_mean(age_values_by_type["paragraph"])
    document_age_min, document_age_max, document_age_mean = _min_max_mean(age_values_by_type["document"])
    
    char_last_seen_min, char_last_seen_max, _ = _min_max_mean(last_seen_values_by_type["char"])
    word_last_seen_min, word_last_seen_max, _ = _min_max_mean(last_seen_values_by_type["word"])
    sentence_last_seen_min, sentence_last_seen_max, _ = _min_max_mean(last_seen_values_by_type["sentence"])
    paragraph_last_seen_min, paragraph_last_seen_max, _ = _min_max_mean(last_seen_values_by_type["paragraph"])
    document_last_seen_min, document_last_seen_max, _ = _min_max_mean(last_seen_values_by_type["document"])
    
    # 5. ready flag
    language_frame_type_deposit_ready_flag = (
        count_by_type["char"] == 321
        and count_by_type["word"] == 202
        and count_by_type["sentence"] == 54
        and count_by_type["paragraph"] == 14
        and count_by_type["document"] == 1
        and missing_count_by_type["char"] == 0
        and missing_count_by_type["word"] == 0
        and missing_count_by_type["sentence"] == 0
        and missing_count_by_type["paragraph"] == 0
        and missing_count_by_type["document"] == 0
        and char_age_min > 0
        and word_age_min > 0
        and sentence_age_min > 0
        and paragraph_age_min > 0
        and document_age_min > 0
        and char_last_seen_min == 4003
        and char_last_seen_max == 4003
        and word_last_seen_min == 4003
        and word_last_seen_max == 4003
        and sentence_last_seen_min == 4003
        and sentence_last_seen_max == 4003
        and paragraph_last_seen_min == 4003
        and paragraph_last_seen_max == 4003
        and document_last_seen_min == 4003
        and document_last_seen_max == 4003
    )
    
    # 6. 返回 summary
    summary = {
        "char_language_frame_count": count_by_type["char"],
        "word_language_frame_count": count_by_type["word"],
        "sentence_language_frame_count": count_by_type["sentence"],
        "paragraph_language_frame_count": count_by_type["paragraph"],
        "document_language_frame_count": count_by_type["document"],
        
        "char_language_frame_missing_count": missing_count_by_type["char"],
        "word_language_frame_missing_count": missing_count_by_type["word"],
        "sentence_language_frame_missing_count": missing_count_by_type["sentence"],
        "paragraph_language_frame_missing_count": missing_count_by_type["paragraph"],
        "document_language_frame_missing_count": missing_count_by_type["document"],
        
        "char_language_frame_age_min": char_age_min,
        "char_language_frame_age_max": char_age_max,
        "char_language_frame_age_mean": char_age_mean,
        "word_language_frame_age_min": word_age_min,
        "word_language_frame_age_max": word_age_max,
        "word_language_frame_age_mean": word_age_mean,
        "sentence_language_frame_age_min": sentence_age_min,
        "sentence_language_frame_age_max": sentence_age_max,
        "sentence_language_frame_age_mean": sentence_age_mean,
        "paragraph_language_frame_age_min": paragraph_age_min,
        "paragraph_language_frame_age_max": paragraph_age_max,
        "paragraph_language_frame_age_mean": paragraph_age_mean,
        "document_language_frame_age_min": document_age_min,
        "document_language_frame_age_max": document_age_max,
        "document_language_frame_age_mean": document_age_mean,
        
        "char_language_frame_last_seen_min": char_last_seen_min,
        "char_language_frame_last_seen_max": char_last_seen_max,
        "word_language_frame_last_seen_min": word_last_seen_min,
        "word_language_frame_last_seen_max": word_last_seen_max,
        "sentence_language_frame_last_seen_min": sentence_last_seen_min,
        "sentence_language_frame_last_seen_max": sentence_last_seen_max,
        "paragraph_language_frame_last_seen_min": paragraph_last_seen_min,
        "paragraph_language_frame_last_seen_max": paragraph_last_seen_max,
        "document_language_frame_last_seen_min": document_last_seen_min,
        "document_language_frame_last_seen_max": document_last_seen_max,
        
        "language_frame_type_deposit_ready_flag": language_frame_type_deposit_ready_flag,
    }
    
    return summary


# ============================================================
# Language Frame Final Summary Helpers
# ============================================================

def build_n10_final_summary(
    uid_check_summary: dict,
    input_summary: dict,
    frame_cut_summary: dict,
    occurrence_summary: dict,
    hierarchy_summary: dict,
    language_structure_summary: dict,
    language_structure_consistency_summary: dict,
    language_frame_candidate_summary: dict,
    language_frame_memory_injection_summary: dict,
    language_repeated_injection_summary: dict,
    language_frame_type_deposit_summary: dict,
) -> dict:
    """
    [IO] IN: 10 summaries (uid, input, cut, occ, hier, struct, consist, cand, inj, deposit) | OUT: n10_final_summary
    N10 FINAL SUMMARY - N10 封版总结
    
    汇总 N10 各阶段 ready flag 和关键数量
    
    Args:
        uid_check_summary: UID 检查 summary
        input_summary: 输入 summary
        frame_cut_summary: 切帧 summary
        occurrence_summary: occurrence summary
        hierarchy_summary: hierarchy summary
        language_structure_summary: 语言结构 summary
        language_structure_consistency_summary: 语言结构一致性 summary
        language_frame_candidate_summary: FrameCandidate summary
        language_frame_memory_injection_summary: FrameMemory 注入 summary
        language_repeated_injection_summary: 多轮注入 summary
        language_frame_type_deposit_summary: 类型分组沉淀 summary
        
    Returns:
        dict: N10 final summary
    """
    # 2. 汇总 N10 各阶段 ready flag
    language_frame_uid_stability_check_passed = uid_check_summary["language_frame_uid_stability_check_passed"]
    input_ready_flag = input_summary["input_ready_flag"]
    language_frame_cut_ready_flag = frame_cut_summary["language_frame_cut_ready_flag"]
    occurrence_ready_flag = occurrence_summary["occurrence_ready_flag"]
    hierarchy_ready_flag = hierarchy_summary["hierarchy_ready_flag"]
    language_offline_structure_ready_flag = language_structure_summary["language_offline_structure_ready_flag"]
    language_structure_consistency_ready_flag = language_structure_consistency_summary["language_structure_consistency_ready_flag"]
    language_frame_candidate_ready_flag = language_frame_candidate_summary["language_frame_candidate_ready_flag"]
    language_frame_memory_injection_ready_flag = language_frame_memory_injection_summary["language_frame_memory_injection_ready_flag"]
    language_repeated_injection_ready_flag = language_repeated_injection_summary["language_repeated_injection_ready_flag"]
    language_frame_type_deposit_ready_flag = language_frame_type_deposit_summary["language_frame_type_deposit_ready_flag"]
    
    # 3. 汇总关键数量
    language_frame_total_count = language_structure_summary["language_frame_total_count"]
    language_occurrence_total_count = language_structure_summary["language_occurrence_total_count"]
    language_hierarchy_edge_total_count = language_structure_summary["language_hierarchy_edge_total_count"]
    
    language_frame_candidate_count = language_frame_candidate_summary["language_frame_candidate_count"]
    language_frame_memory_candidate_count = language_frame_memory_injection_summary["language_frame_memory_candidate_count"]
    language_repeated_candidate_count = language_repeated_injection_summary["language_repeated_candidate_count"]
    
    char_language_frame_count = language_frame_type_deposit_summary["char_language_frame_count"]
    word_language_frame_count = language_frame_type_deposit_summary["word_language_frame_count"]
    sentence_language_frame_count = language_frame_type_deposit_summary["sentence_language_frame_count"]
    paragraph_language_frame_count = language_frame_type_deposit_summary["paragraph_language_frame_count"]
    document_language_frame_count = language_frame_type_deposit_summary["document_language_frame_count"]
    
    language_repeated_final_frame_count = language_repeated_injection_summary["language_repeated_final_frame_count"]
    language_repeated_frame_age_min = language_repeated_injection_summary["language_repeated_frame_age_min"]
    language_repeated_frame_age_max = language_repeated_injection_summary["language_repeated_frame_age_max"]
    language_repeated_last_seen_step_min = language_repeated_injection_summary["language_repeated_last_seen_step_min"]
    language_repeated_last_seen_step_max = language_repeated_injection_summary["language_repeated_last_seen_step_max"]
    
    # 4. 新增 n10_final_ready_flag
    n10_final_ready_flag = (
        language_frame_uid_stability_check_passed
        and input_ready_flag
        and language_frame_cut_ready_flag
        and occurrence_ready_flag
        and hierarchy_ready_flag
        and language_offline_structure_ready_flag
        and language_structure_consistency_ready_flag
        and language_frame_candidate_ready_flag
        and language_frame_memory_injection_ready_flag
        and language_repeated_injection_ready_flag
        and language_frame_type_deposit_ready_flag
    )
    
    summary = {
        # Ready Flags
        "language_frame_uid_stability_check_passed": language_frame_uid_stability_check_passed,
        "input_ready_flag": input_ready_flag,
        "language_frame_cut_ready_flag": language_frame_cut_ready_flag,
        "occurrence_ready_flag": occurrence_ready_flag,
        "hierarchy_ready_flag": hierarchy_ready_flag,
        "language_offline_structure_ready_flag": language_offline_structure_ready_flag,
        "language_structure_consistency_ready_flag": language_structure_consistency_ready_flag,
        "language_frame_candidate_ready_flag": language_frame_candidate_ready_flag,
        "language_frame_memory_injection_ready_flag": language_frame_memory_injection_ready_flag,
        "language_repeated_injection_ready_flag": language_repeated_injection_ready_flag,
        "language_frame_type_deposit_ready_flag": language_frame_type_deposit_ready_flag,
        
        # Key Counts
        "language_frame_total_count": language_frame_total_count,
        "language_occurrence_total_count": language_occurrence_total_count,
        "language_hierarchy_edge_total_count": language_hierarchy_edge_total_count,
        "language_frame_candidate_count": language_frame_candidate_count,
        "language_frame_memory_candidate_count": language_frame_memory_candidate_count,
        "language_repeated_candidate_count": language_repeated_candidate_count,
        
        # Type Breakdown
        "char_language_frame_count": char_language_frame_count,
        "word_language_frame_count": word_language_frame_count,
        "sentence_language_frame_count": sentence_language_frame_count,
        "paragraph_language_frame_count": paragraph_language_frame_count,
        "document_language_frame_count": document_language_frame_count,
        
        # Repeated Injection Stats
        "language_repeated_final_frame_count": language_repeated_final_frame_count,
        "language_repeated_frame_age_min": language_repeated_frame_age_min,
        "language_repeated_frame_age_max": language_repeated_frame_age_max,
        "language_repeated_last_seen_step_min": language_repeated_last_seen_step_min,
        "language_repeated_last_seen_step_max": language_repeated_last_seen_step_max,
        
        # Final Flag
        "n10_final_ready_flag": n10_final_ready_flag,
    }
    
    return summary


# ============================================================
# N4.1.1 short_memory key helper
# ============================================================

def build_short_memory_key(
    source_type: str,
    source_layer: str,
    anchor_id: int,
    trace_signature: Tuple[int, ...],
) -> Tuple[str, str, int, Tuple[int, ...]]:
    return (source_type, source_layer, anchor_id, trace_signature)


# ============================================================
# N4.2.1 family key helper
# ============================================================

def build_family_key(
    source_type: str,
    source_layer: str,
    trace_signature: Tuple[int, ...],
    last_event: str,
) -> Tuple[str, str, Tuple[int, ...], str]:
    """
    构造 family key，不包含 anchor_id
    """
    return (source_type, source_layer, trace_signature, last_event)


def build_slow_memory_key(
    source_type: str,
    source_layer: str,
    trace_signature: Tuple[int, ...],
    last_event: str,
) -> Tuple[str, str, Tuple[int, ...], str]:
    """
    构造 slow_memory key
    
    返回：
    (source_type, source_layer, trace_signature, last_event)
    """
    return (source_type, source_layer, trace_signature, last_event)


def build_attractor_prestate_key(
    source_layer: str,
    trace_signature: Tuple[int, ...],
) -> Tuple[str, Tuple[int, ...]]:
    """
    构造 attractor_prestate key
    
    返回：
    (source_layer, trace_signature)
    """
    return (source_layer, trace_signature)


def build_frame_key(
    source_type: str,
    frame_signature: Tuple[int, ...],
) -> Tuple[str, Tuple[int, ...]]:
    return (source_type, frame_signature)


def build_frame_prestate_activation_key(
    frame_id: int,
    prestate_key: Tuple[str, Tuple[int, ...]],
) -> Tuple[int, Tuple[str, Tuple[int, ...]]]:
    return (frame_id, prestate_key)


def build_semantic_key(
    prestate_key: Tuple[str, Tuple[int, ...]],
) -> Tuple[str, Tuple[str, Tuple[int, ...]]]:
    return ("semantic", prestate_key)


def build_semantic_attractor_key(
    attractor_signature: Tuple[int, ...],
) -> Tuple[str, Tuple[int, ...]]:
    return ("semantic_attractor", attractor_signature)


def build_semantic_export_key(
    export_signature: Tuple[int, ...],
) -> Tuple[str, Tuple[int, ...]]:
    return ("semantic_export", export_signature)


def build_expansion_plan_key(
    expansion_signature: Tuple[int, ...],
) -> Tuple[str, Tuple[int, ...]]:
    return ("expansion_plan", expansion_signature)


def build_language_render_request_key(
    render_signature: Tuple[int, ...],
) -> Tuple[str, Tuple[int, ...]]:
    return ("language_render_request", render_signature)


def build_language_render_package_id(
    render_signature: Tuple[int, ...],
) -> str:
    """
    N9.2.1 构建 language render package ID。

    说明：
    - 不使用 uuid / 随机数
    - package_id 由 signature 决定
    """
    if render_signature:
        return "language_render_package:" + "_".join(str(x) for x in render_signature)
    else:
        return "language_render_package:empty"


def build_output_trace_key(
    output_signature: Tuple[int, ...],
) -> Tuple[str, Tuple[int, ...]]:
    return ("output_trace", output_signature)


def build_output_id(
    output_signature: Tuple[int, ...],
) -> str:
    if output_signature:
        return "output_trace:" + "_".join(str(x) for x in output_signature)
    else:
        return "output_trace:empty"


def build_feedback_trace_key(
    feedback_signature: Tuple[int, ...],
) -> Tuple[str, Tuple[int, ...]]:
    return ("feedback_trace", feedback_signature)


def build_feedback_influence_key(
    influence_signature: Tuple[int, ...],
) -> Tuple[str, Tuple[int, ...]]:
    return ("feedback_influence", influence_signature)


def build_expansion_readiness_bias_key(
    bias_signature: Tuple[int, ...],
) -> Tuple[str, Tuple[int, ...]]:
    return ("expansion_readiness_bias", bias_signature)


def build_expansion_readiness_bias_effect_key(
    effect_signature: Tuple[int, ...],
) -> Tuple[str, Tuple[int, ...]]:
    return ("expansion_readiness_bias_effect", effect_signature)


# ============================================================
# N4.1.1 short_memory 候选收集 helper
# ============================================================

def collect_short_memory_candidates(
    state: SystemState,
    obs: ObserveState,
) -> List[ShortMemoryItem]:
    """
    N4.1.1 候选来源边界：

    只允许来自现有闭环对象：
    1. relation_records 中的 path continuation relation
    2. regrouped_from_trace=True 的 active relation
    3. 高层 release 后当前仍能重新形成 holder 的最小记录

    不允许：
    - 整个 path 对象快照
    - 整个 registry 拷贝
    - 任意临时统计值
    """
    items: List[ShortMemoryItem] = []

    # A. 来自 active relation 的候选
    for r in state.hierarchy.relation_records:
        if r.source_layer != "path" or r.target_layer != "path":
            continue
        if r.relation_type != "continuation":
            continue

        event_name = "regroup" if r.regrouped_from_trace else "continuation"

        items.append(
            ShortMemoryItem(
                source_type="relation",
                source_layer="path",
                anchor_id=r.target_id,
                trace_signature=r.relation_trace,
                reappear_count=1 if r.regrouped_from_trace else 0,
                last_seen_step=state.step_index,
                last_event=event_name,
            )
        )

    # B. 来自高层 release 后再形成的候选（只记录最小事件，不复制 path）
    if obs.last_release_step is not None:
        holder_snapshot = get_holder_snapshot(state.hierarchy)
        holder_path_id = holder_snapshot.get("holder_path_id", -1)

        if holder_path_id != -1 and holder_path_id in state.hierarchy.path_registry:
            holder_path = state.hierarchy.path_registry[holder_path_id]

            trace_signature = holder_path.history_chunk_ids
            if trace_signature:
                items.append(
                    ShortMemoryItem(
                        source_type="release_reform",
                        source_layer="path",
                        anchor_id=holder_path_id,
                        trace_signature=trace_signature,
                        reappear_count=1,
                        last_seen_step=state.step_index,
                        last_event="release_reform",
                    )
                )

    return items


# ============================================================
# N4.1.1 short_memory 空写入口 helper（只占位，不接主链）
# ============================================================

def update_short_memory_placeholder(
    structure_memory: StructureMemoryState,
    candidates: List[ShortMemoryItem],
) -> StructureMemoryState:
    """
    N4.1.1 只做空写入口：
    - 当前直接返回原 structure_memory
    - 不真正写入
    - 仅为 N4.1.2 预留统一入口
    
    # legacy placeholder, kept for historical compatibility; not used by N4.1.2+
    
    注意：N4.1.2 已不再使用此函数，改用 update_short_memory
    """
    _ = candidates
    return structure_memory


# ============================================================
# N4.1.2 short_memory 真写入 helper
# ============================================================

def update_short_memory(
    structure_memory: StructureMemoryState,
    candidates: List[ShortMemoryItem],
    cycle_index: int,
) -> StructureMemoryState:
    """
    N4.1.2：
    - short_memory 只服务当前 cycle
    - cycle 变化时直接清空，开始新一轮
    - 同 key 条目在本轮内累积 reappear_count
    - 不写 family / slow_memory
    """
    # A. 若 cycle 已变化，重置 short_memory
    if cycle_index != structure_memory.current_cycle_index:
        new_short_memory = {}
        new_cycle_index = cycle_index
    else:
        new_short_memory = dict(structure_memory.short_memory)
        new_cycle_index = structure_memory.current_cycle_index

    # B. 写入当前候选
    for item in candidates:
        key = build_short_memory_key(
            source_type=item.source_type,
            source_layer=item.source_layer,
            anchor_id=item.anchor_id,
            trace_signature=item.trace_signature,
        )

        if key in new_short_memory:
            old_item = new_short_memory[key]
            new_short_memory[key] = ShortMemoryItem(
                source_type=old_item.source_type,
                source_layer=old_item.source_layer,
                anchor_id=old_item.anchor_id,
                trace_signature=old_item.trace_signature,
                reappear_count=old_item.reappear_count + 1,
                last_seen_step=item.last_seen_step,
                last_event=item.last_event,
            )
        else:
            new_short_memory[key] = ShortMemoryItem(
                source_type=item.source_type,
                source_layer=item.source_layer,
                anchor_id=item.anchor_id,
                trace_signature=item.trace_signature,
                reappear_count=max(1, item.reappear_count),
                last_seen_step=item.last_seen_step,
                last_event=item.last_event,
            )

    return StructureMemoryState(
        short_memory=new_short_memory,
        slow_memory=structure_memory.slow_memory,
        family_registry=structure_memory.family_registry,
        attractor_prestate_registry=structure_memory.attractor_prestate_registry,
        current_cycle_index=new_cycle_index,
    )


# ============================================================
# N4.1.1 debug summary（只读）
# ============================================================

def compute_short_memory_candidate_summary(
    candidates: List[ShortMemoryItem],
) -> dict:
    relation_candidate_count = sum(1 for x in candidates if x.source_type == "relation")
    release_reform_candidate_count = sum(1 for x in candidates if x.source_type == "release_reform")
    regroup_candidate_count = sum(1 for x in candidates if x.last_event == "regroup")

    return {
        "short_memory_candidate_count": len(candidates),
        "relation_candidate_count": relation_candidate_count,
        "release_reform_candidate_count": release_reform_candidate_count,
        "regroup_candidate_count": regroup_candidate_count,
    }


# ============================================================
# N4.1.2 short_memory summary helper
# ============================================================

def compute_short_memory_summary(
    structure_memory: StructureMemoryState,
) -> dict:
    items = list(structure_memory.short_memory.values())

    relation_item_count = sum(1 for x in items if x.source_type == "relation")
    release_reform_item_count = sum(1 for x in items if x.source_type == "release_reform")
    total_reappear_count = sum(x.reappear_count for x in items)
    max_reappear_count = max((x.reappear_count for x in items), default=0)

    return {
        "short_memory_cycle_index": structure_memory.current_cycle_index,
        "short_memory_count": len(items),
        "short_memory_total_reappear_count": total_reappear_count,
        "short_memory_relation_item_count": relation_item_count,
        "short_memory_release_reform_item_count": release_reform_item_count,
        "short_memory_max_reappear_count": max_reappear_count,
    }


# ============================================================
# N4.2.1 family candidate 收集 helper
# ============================================================

def collect_family_candidates_from_short_memory(
    structure_memory: StructureMemoryState,
) -> List[FamilyMemoryItem]:
    """
    从 short_memory 压缩出 family 候选
    
    逻辑：
    - 只读取 structure_memory.short_memory.values()
    - 对每个 ShortMemoryItem，用 source_type / source_layer / trace_signature / last_event 构造 family_key
    - 同 family_key 合并
    - evidence_count 累加 1
    - total_reappear_count 累加 item.reappear_count
    - anchor_ids 合并去重后排序，转 tuple
    - last_seen_step 取较大值
    """
    # 按 family_key 分组
    family_dict: dict[Tuple[str, str, Tuple[int, ...], str], dict] = {}
    
    for item in structure_memory.short_memory.values():
        family_key = build_family_key(
            source_type=item.source_type,
            source_layer=item.source_layer,
            trace_signature=item.trace_signature,
            last_event=item.last_event,
        )
        
        if family_key not in family_dict:
            family_dict[family_key] = {
                'source_type': item.source_type,
                'source_layer': item.source_layer,
                'trace_signature': item.trace_signature,
                'last_event': item.last_event,
                'evidence_count': 0,
                'total_reappear_count': 0,
                'anchor_ids_set': set(),
                'last_seen_step': -1,
            }
        
        entry = family_dict[family_key]
        entry['evidence_count'] += 1
        entry['total_reappear_count'] += item.reappear_count
        entry['anchor_ids_set'].add(item.anchor_id)
        entry['last_seen_step'] = max(entry['last_seen_step'], item.last_seen_step)
    
    # 构造 FamilyMemoryItem 列表
    candidates: List[FamilyMemoryItem] = []
    for family_key, data in family_dict.items():
        candidates.append(FamilyMemoryItem(
            family_key=family_key,
            source_type=data['source_type'],
            source_layer=data['source_layer'],
            trace_signature=data['trace_signature'],
            last_event=data['last_event'],
            evidence_count=data['evidence_count'],
            total_reappear_count=data['total_reappear_count'],
            anchor_ids=tuple(sorted(data['anchor_ids_set'])),
            last_seen_step=data['last_seen_step'],
        ))
    
    return candidates


# ============================================================
# N4.2.2 family candidate from items helper（增量边界）
# ============================================================

def collect_family_candidates_from_short_memory_items(
    items: List[ShortMemoryItem],
) -> List[FamilyMemoryItem]:
    """
    从本步 ShortMemoryItem 列表压缩出 family 候选（增量版本）
    
    逻辑与 collect_family_candidates_from_short_memory(...) 基本一致：
    - 输入改为本步 ShortMemoryItem 列表
    - 对每个 item，用 source_type / source_layer / trace_signature / last_event 构造 family_key
    - 同 family_key 合并
    - evidence_count 累加 1
    - total_reappear_count 累加 item.reappear_count
    - anchor_ids 合并去重后排序，转 tuple
    - last_seen_step 取较大值
    """
    # 按 family_key 分组
    family_dict: dict[Tuple[str, str, Tuple[int, ...], str], dict] = {}
    
    for item in items:
        family_key = build_family_key(
            source_type=item.source_type,
            source_layer=item.source_layer,
            trace_signature=item.trace_signature,
            last_event=item.last_event,
        )
        
        if family_key not in family_dict:
            family_dict[family_key] = {
                'source_type': item.source_type,
                'source_layer': item.source_layer,
                'trace_signature': item.trace_signature,
                'last_event': item.last_event,
                'evidence_count': 0,
                'total_reappear_count': 0,
                'anchor_ids_set': set(),
                'last_seen_step': -1,
            }
        
        entry = family_dict[family_key]
        entry['evidence_count'] += 1
        entry['total_reappear_count'] += item.reappear_count
        entry['anchor_ids_set'].add(item.anchor_id)
        entry['last_seen_step'] = max(entry['last_seen_step'], item.last_seen_step)
    
    # 构造 FamilyMemoryItem 列表
    candidates: List[FamilyMemoryItem] = []
    for family_key, data in family_dict.items():
        candidates.append(FamilyMemoryItem(
            family_key=family_key,
            source_type=data['source_type'],
            source_layer=data['source_layer'],
            trace_signature=data['trace_signature'],
            last_event=data['last_event'],
            evidence_count=data['evidence_count'],
            total_reappear_count=data['total_reappear_count'],
            anchor_ids=tuple(sorted(data['anchor_ids_set'])),
            last_seen_step=data['last_seen_step'],
        ))
    
    return candidates


# ============================================================
# N4.2.1 family candidate summary helper
# ============================================================

def compute_family_candidate_summary(
    candidates: List[FamilyMemoryItem],
) -> dict:
    """
    计算 family candidate 统计摘要
    """
    total_evidence_count = sum(x.evidence_count for x in candidates)
    total_reappear_count = sum(x.total_reappear_count for x in candidates)
    anchor_diversity_max = max((len(x.anchor_ids) for x in candidates), default=0)
    
    return {
        "family_candidate_count": len(candidates),
        "family_candidate_total_evidence_count": total_evidence_count,
        "family_candidate_total_reappear_count": total_reappear_count,
        "family_candidate_anchor_diversity_max": anchor_diversity_max,
    }


# ============================================================
# N4.2.2 family_registry 真写入 helper
# ============================================================

def update_family_registry(
    structure_memory: StructureMemoryState,
    candidates: List[FamilyMemoryItem],
) -> StructureMemoryState:
    """
    N4.2.2：family_registry 真写入
    
    逻辑：
    - 复制旧 structure_memory.family_registry
    - 对每个 FamilyMemoryItem，按 family_key 合并或新增
    - 不设置阈值，不筛选 candidate，不清空旧 registry
    - 不写 slow_memory，不新增 attractor
    """
    # 复制旧 family_registry
    new_family_registry = dict(structure_memory.family_registry)
    
    # 对每个 candidate 进行合并或新增
    for item in candidates:
        key = item.family_key
        
        if key in new_family_registry:
            # 已存在，合并
            old_item = new_family_registry[key]
            
            # 合并 anchor_ids
            merged_anchor_ids = tuple(sorted(set(old_item.anchor_ids) | set(item.anchor_ids)))
            
            new_family_registry[key] = FamilyMemoryItem(
                family_key=old_item.family_key,
                source_type=old_item.source_type,
                source_layer=old_item.source_layer,
                trace_signature=old_item.trace_signature,
                last_event=old_item.last_event,
                evidence_count=old_item.evidence_count + item.evidence_count,
                total_reappear_count=old_item.total_reappear_count + item.total_reappear_count,
                anchor_ids=merged_anchor_ids,
                last_seen_step=max(old_item.last_seen_step, item.last_seen_step),
            )
        else:
            # 不存在，直接写入
            new_family_registry[key] = FamilyMemoryItem(
                family_key=item.family_key,
                source_type=item.source_type,
                source_layer=item.source_layer,
                trace_signature=item.trace_signature,
                last_event=item.last_event,
                evidence_count=item.evidence_count,
                total_reappear_count=item.total_reappear_count,
                anchor_ids=item.anchor_ids,
                last_seen_step=item.last_seen_step,
            )
    
    return StructureMemoryState(
        short_memory=structure_memory.short_memory,
        slow_memory=structure_memory.slow_memory,
        family_registry=new_family_registry,
        attractor_prestate_registry=structure_memory.attractor_prestate_registry,
        current_cycle_index=structure_memory.current_cycle_index,
    )


# ============================================================
# N4.2.2 family_registry summary helper
# ============================================================

def compute_family_registry_summary(
    structure_memory: StructureMemoryState,
) -> dict:
    """
    统计 structure_memory.family_registry.values()
    """
    items = list(structure_memory.family_registry.values())
    
    total_evidence_count = sum(x.evidence_count for x in items)
    total_reappear_count = sum(x.total_reappear_count for x in items)
    anchor_diversity_max = max((len(x.anchor_ids) for x in items), default=0)
    last_seen_step_max = max((x.last_seen_step for x in items), default=-1)
    
    return {
        "family_count": len(items),
        "family_total_evidence_count": total_evidence_count,
        "family_total_reappear_count": total_reappear_count,
        "family_anchor_diversity_max": anchor_diversity_max,
        "family_last_seen_step_max": last_seen_step_max,
    }


# ============================================================
# N4.2.3.1 family 证据结构读数 helper
# ============================================================

def compute_family_evidence_structure_summary(
    structure_memory: StructureMemoryState,
) -> dict:
    """
    统计 family_registry 的证据结构分布
    
    统计字段：
    - family_relation_count / family_release_reform_count / family_regroup_count
    - family_*_total_evidence_count
    - family_*_total_reappear_count
    - family_multi_anchor_count
    - family_path_id_like_signature_count
    """
    items = list(structure_memory.family_registry.values())
    
    # 按 source_type 和 last_event 分类
    relation_items = [x for x in items if x.source_type == "relation"]
    release_reform_items = [x for x in items if x.source_type == "release_reform"]
    regroup_items = [x for x in items if x.last_event == "regroup"]
    
    # 多锚点 family
    multi_anchor_items = [x for x in items if len(x.anchor_ids) > 1]
    
    # path_id-like signature (trace_signature 长度为 1)
    path_id_like_items = [x for x in items if len(x.trace_signature) == 1]
    
    return {
        "family_relation_count": len(relation_items),
        "family_release_reform_count": len(release_reform_items),
        "family_regroup_count": len(regroup_items),
        
        "family_relation_total_evidence_count": sum(x.evidence_count for x in relation_items),
        "family_release_reform_total_evidence_count": sum(x.evidence_count for x in release_reform_items),
        "family_regroup_total_evidence_count": sum(x.evidence_count for x in regroup_items),
        
        "family_relation_total_reappear_count": sum(x.total_reappear_count for x in relation_items),
        "family_release_reform_total_reappear_count": sum(x.total_reappear_count for x in release_reform_items),
        "family_regroup_total_reappear_count": sum(x.total_reappear_count for x in regroup_items),
        
        "family_multi_anchor_count": len(multi_anchor_items),
        "family_path_id_like_signature_count": len(path_id_like_items),
    }


# ============================================================
# N4.2.3.2 family 成立判据 summary helper
# ============================================================

def compute_family_establishment_summary(
    structure_memory: StructureMemoryState,
) -> dict:
    """
    统计 family 的成立判据
    
    weak_family: source_type == "relation"
    strong_family: source_type == "release_reform" or last_event == "regroup"
    mature_family: len(anchor_ids) > 1 and len(trace_signature) > 1 and evidence_count > 1
    """
    items = list(structure_memory.family_registry.values())
    
    # 分类统计
    weak_families = [x for x in items if x.source_type == "relation"]
    strong_families = [x for x in items if x.source_type == "release_reform" or x.last_event == "regroup"]
    
    mature_families = [
        x for x in items
        if len(x.anchor_ids) > 1 and len(x.trace_signature) > 1 and x.evidence_count > 1
    ]
    
    # 多锚点 family
    multi_anchor_families = [x for x in items if len(x.anchor_ids) > 1]
    
    # 非 path-id-like signature (trace_signature 长度 > 1)
    non_path_id_like_families = [x for x in items if len(x.trace_signature) > 1]
    
    # mature family 的最大锚点多样性
    mature_family_anchor_diversity_max = max(
        (len(x.anchor_ids) for x in mature_families),
        default=0
    )
    
    # family 是否成立
    family_established_flag = len(mature_families) > 0
    
    return {
        "weak_family_count": len(weak_families),
        "strong_family_count": len(strong_families),
        "mature_family_count": len(mature_families),
        
        "weak_family_total_evidence_count": sum(x.evidence_count for x in weak_families),
        "strong_family_total_evidence_count": sum(x.evidence_count for x in strong_families),
        "mature_family_total_evidence_count": sum(x.evidence_count for x in mature_families),
        
        "multi_anchor_family_count": len(multi_anchor_families),
        "non_path_id_like_family_count": len(non_path_id_like_families),
        "mature_family_anchor_diversity_max": mature_family_anchor_diversity_max,
        
        "family_established_flag": family_established_flag,
    }


# ============================================================
# N4.2.3.3 family quality 收口 summary helper
# ============================================================

def compute_family_quality_summary(
    structure_memory: StructureMemoryState,
) -> dict:
    """
    Family quality 收口 summary
    
    分类定义：
    - mature_families: len(anchor_ids) > 1 and len(trace_signature) > 1 and evidence_count > 1
    - weak_families: source_type == "relation"
    - path_id_like_families: len(trace_signature) == 1
    - non_path_id_like_families: len(trace_signature) > 1
    """
    items = list(structure_memory.family_registry.values())
    
    if not items:
        return {
            "family_quality_ready_flag": False,
            "quality_mature_family_count": 0,
            "quality_weak_family_count": 0,
            "quality_path_id_like_family_count": 0,
            "quality_non_path_id_like_family_count": 0,
            "quality_mature_evidence_count": 0,
            "quality_weak_evidence_count": 0,
            "quality_mature_ratio": 0.0,
            "quality_path_id_like_ratio": 0.0,
        }
    
    # 分类
    mature_families = [
        x for x in items
        if len(x.anchor_ids) > 1 and len(x.trace_signature) > 1 and x.evidence_count > 1
    ]
    weak_families = [x for x in items if x.source_type == "relation"]
    path_id_like_families = [x for x in items if len(x.trace_signature) == 1]
    non_path_id_like_families = [x for x in items if len(x.trace_signature) > 1]
    
    # 计算证据数
    mature_evidence_count = sum(x.evidence_count for x in mature_families)
    weak_evidence_count = sum(x.evidence_count for x in weak_families)
    
    # 计算比例
    mature_ratio = len(mature_families) / len(items)
    path_id_like_ratio = len(path_id_like_families) / len(items)
    
    # family quality ready flag
    family_quality_ready_flag = (
        len(mature_families) > 0
        and max(len(x.anchor_ids) for x in mature_families) > 1
    )
    
    return {
        "family_quality_ready_flag": family_quality_ready_flag,
        "quality_mature_family_count": len(mature_families),
        "quality_weak_family_count": len(weak_families),
        "quality_path_id_like_family_count": len(path_id_like_families),
        "quality_non_path_id_like_family_count": len(non_path_id_like_families),
        "quality_mature_evidence_count": mature_evidence_count,
        "quality_weak_evidence_count": weak_evidence_count,
        "quality_mature_ratio": mature_ratio,
        "quality_path_id_like_ratio": path_id_like_ratio,
    }


# ============================================================
# N4.3.1 slow_memory candidate helper
# ============================================================

def collect_slow_memory_candidates_from_family_registry(
    structure_memory: StructureMemoryState,
) -> List[SlowMemoryItem]:
    """
    N4.3.1 从 family_registry 中收集 slow_memory candidates
    
    逻辑：
    - 只读取 structure_memory.family_registry.values()
    - 对每个 FamilyMemoryItem 判断来源质量
    - mature 优先：
      - len(item.anchor_ids) > 1
      - len(item.trace_signature) > 1
      - item.evidence_count > 1
      - source_quality = "mature"
    - 如果不是 mature，再判断 strong：
      - item.source_type == "release_reform" 或 item.last_event == "regroup"
      - len(item.trace_signature) > 1
      - source_quality = "strong"
    - weak relation family 不生成 slow candidate
    - 每个 family 最多生成一个 SlowMemoryItem
    - slow_key 使用 build_slow_memory_key(...)
    - source_family_key 使用 item.family_key
    - evidence_count 使用 item.evidence_count
    - anchor_ids 使用 item.anchor_ids
    - first_seen_cycle / last_seen_cycle / cycle_hits 先保持默认值
    - 返回 List[SlowMemoryItem]
    """
    candidates = []
    
    for item in structure_memory.family_registry.values():
        # 判断是否为 mature
        is_mature = (
            len(item.anchor_ids) > 1
            and len(item.trace_signature) > 1
            and item.evidence_count > 1
        )
        
        if is_mature:
            source_quality = "mature"
        else:
            # 判断是否为 strong
            is_strong = (
                (item.source_type == "release_reform" or item.last_event == "regroup")
                and len(item.trace_signature) > 1
            )
            
            if is_strong:
                source_quality = "strong"
            else:
                # weak relation family 不生成 slow candidate
                continue
        
        # 构建 slow_key
        slow_key = build_slow_memory_key(
            source_type=item.source_type,
            source_layer=item.source_layer,
            trace_signature=item.trace_signature,
            last_event=item.last_event,
        )
        
        # 创建 SlowMemoryItem
        slow_item = SlowMemoryItem(
            slow_key=slow_key,
            source_family_key=item.family_key,
            source_type=item.source_type,
            source_layer=item.source_layer,
            trace_signature=item.trace_signature,
            last_event=item.last_event,
            evidence_count=item.evidence_count,
            anchor_ids=item.anchor_ids,
            source_quality=source_quality,
            first_seen_cycle=-1,
            last_seen_cycle=-1,
            cycle_hits=0,
        )
        
        candidates.append(slow_item)
    
    return candidates


def compute_slow_memory_candidate_summary(
    candidates: List[SlowMemoryItem],
) -> dict:
    """
    计算 slow_memory candidate summary
    
    返回字段：
    - slow_candidate_count
    - slow_candidate_mature_count
    - slow_candidate_strong_count
    - slow_candidate_total_evidence_count
    - slow_candidate_anchor_diversity_max
    
    统计规则：
    - mature: source_quality == "mature"
    - strong: source_quality == "strong"
    - total_evidence_count: sum(item.evidence_count)
    - anchor_diversity_max: max(len(item.anchor_ids))
    """
    if not candidates:
        return {
            "slow_candidate_count": 0,
            "slow_candidate_mature_count": 0,
            "slow_candidate_strong_count": 0,
            "slow_candidate_total_evidence_count": 0,
            "slow_candidate_anchor_diversity_max": 0,
        }
    
    # 统计各类数量
    slow_candidate_count = len(candidates)
    slow_candidate_mature_count = sum(1 for item in candidates if item.source_quality == "mature")
    slow_candidate_strong_count = sum(1 for item in candidates if item.source_quality == "strong")
    slow_candidate_total_evidence_count = sum(item.evidence_count for item in candidates)
    slow_candidate_anchor_diversity_max = max(len(item.anchor_ids) for item in candidates) if candidates else 0
    
    return {
        "slow_candidate_count": slow_candidate_count,
        "slow_candidate_mature_count": slow_candidate_mature_count,
        "slow_candidate_strong_count": slow_candidate_strong_count,
        "slow_candidate_total_evidence_count": slow_candidate_total_evidence_count,
        "slow_candidate_anchor_diversity_max": slow_candidate_anchor_diversity_max,
    }


def update_slow_memory(
    structure_memory: StructureMemoryState,
    candidates: List[SlowMemoryItem],
    cycle_index: int,
) -> StructureMemoryState:
    """
    N4.3.2 slow_memory 真写入
    
    逻辑：
    - 复制旧 structure_memory.slow_memory
    - 对每个 SlowMemoryItem：
      - key = item.slow_key
      
    新 key：
    - 写入 SlowMemoryItem
    - first_seen_cycle = cycle_index
    - last_seen_cycle = cycle_index
    - cycle_hits = 1
    - evidence_count = item.evidence_count
    - anchor_ids = item.anchor_ids
    
    旧 key：
    - old_item = new_slow_memory[key]
    - 合并 anchor_ids，去重排序
    - 如果 cycle_index > old_item.last_seen_cycle：
      - cycle_hits = old_item.cycle_hits + 1
      - evidence_count = old_item.evidence_count + item.evidence_count
      - last_seen_cycle = cycle_index
    - 如果 cycle_index <= old_item.last_seen_cycle：
      - cycle_hits 保持 old_item.cycle_hits
      - evidence_count 保持 old_item.evidence_count
      - last_seen_cycle 保持 old_item.last_seen_cycle
    - first_seen_cycle 保持 old_item.first_seen_cycle
    - identity 字段保持 old_item
    
    返回新的 StructureMemoryState：
    - short_memory 保持原值
    - family_registry 保持原值
    - slow_memory 使用更新后的 new_slow_memory
    - current_cycle_index 保持原值
    """
    # 复制旧的 slow_memory
    new_slow_memory = dict(structure_memory.slow_memory)
    
    for item in candidates:
        key = item.slow_key
        
        if key not in new_slow_memory:
            # 新 key：写入 SlowMemoryItem
            new_item = SlowMemoryItem(
                slow_key=item.slow_key,
                source_family_key=item.source_family_key,
                source_type=item.source_type,
                source_layer=item.source_layer,
                trace_signature=item.trace_signature,
                last_event=item.last_event,
                evidence_count=item.evidence_count,
                anchor_ids=item.anchor_ids,
                source_quality=item.source_quality,
                first_seen_cycle=cycle_index,
                last_seen_cycle=cycle_index,
                cycle_hits=1,
            )
            new_slow_memory[key] = new_item
        else:
            # 旧 key：合并更新
            old_item = new_slow_memory[key]
            
            # 合并 anchor_ids，去重排序
            merged_anchor_ids = tuple(sorted(set(old_item.anchor_ids + item.anchor_ids)))
            
            # 计算 merged_source_quality（支持升级）
            if old_item.source_quality == "mature" or item.source_quality == "mature":
                merged_source_quality = "mature"
            else:
                merged_source_quality = old_item.source_quality
            
            if cycle_index > old_item.last_seen_cycle:
                # cycle_index > old_item.last_seen_cycle：增加 cycle_hits 和 evidence_count
                new_item = SlowMemoryItem(
                    slow_key=old_item.slow_key,
                    source_family_key=old_item.source_family_key,
                    source_type=old_item.source_type,
                    source_layer=old_item.source_layer,
                    trace_signature=old_item.trace_signature,
                    last_event=old_item.last_event,
                    evidence_count=old_item.evidence_count + item.evidence_count,
                    anchor_ids=merged_anchor_ids,
                    source_quality=merged_source_quality,
                    first_seen_cycle=old_item.first_seen_cycle,
                    last_seen_cycle=cycle_index,
                    cycle_hits=old_item.cycle_hits + 1,
                )
            else:
                # cycle_index <= old_item.last_seen_cycle：保持不变
                new_item = SlowMemoryItem(
                    slow_key=old_item.slow_key,
                    source_family_key=old_item.source_family_key,
                    source_type=old_item.source_type,
                    source_layer=old_item.source_layer,
                    trace_signature=old_item.trace_signature,
                    last_event=old_item.last_event,
                    evidence_count=old_item.evidence_count,
                    anchor_ids=merged_anchor_ids,
                    source_quality=merged_source_quality,
                    first_seen_cycle=old_item.first_seen_cycle,
                    last_seen_cycle=old_item.last_seen_cycle,
                    cycle_hits=old_item.cycle_hits,
                )
            
            new_slow_memory[key] = new_item
    
    # 返回新的 StructureMemoryState
    return StructureMemoryState(
        short_memory=structure_memory.short_memory,
        slow_memory=new_slow_memory,
        family_registry=structure_memory.family_registry,
        attractor_prestate_registry=structure_memory.attractor_prestate_registry,
        current_cycle_index=structure_memory.current_cycle_index,
    )


def compute_slow_memory_summary(
    structure_memory: StructureMemoryState,
) -> dict:
    """
    计算 slow_memory summary
    
    统计 structure_memory.slow_memory.values()
    
    返回字段：
    - slow_memory_count
    - slow_memory_total_cycle_hits
    - slow_memory_reappeared_count
    - slow_memory_max_cycle_span
    - slow_memory_mature_source_count
    - slow_memory_strong_source_count
    - slow_memory_anchor_diversity_max
    
    统计规则：
    - slow_memory_total_cycle_hits = sum(item.cycle_hits)
    - slow_memory_reappeared_count = cycle_hits > 1 的 item 数量
    - slow_memory_max_cycle_span = max(item.last_seen_cycle - item.first_seen_cycle)
    - mature_source_count = source_quality == "mature"
    - strong_source_count = source_quality == "strong"
    - anchor_diversity_max = max(len(item.anchor_ids))
    """
    items = list(structure_memory.slow_memory.values())
    
    if not items:
        return {
            "slow_memory_count": 0,
            "slow_memory_total_cycle_hits": 0,
            "slow_memory_reappeared_count": 0,
            "slow_memory_max_cycle_span": 0,
            "slow_memory_mature_source_count": 0,
            "slow_memory_strong_source_count": 0,
            "slow_memory_anchor_diversity_max": 0,
        }
    
    # 统计各类指标
    slow_memory_count = len(items)
    slow_memory_total_cycle_hits = sum(item.cycle_hits for item in items)
    slow_memory_reappeared_count = sum(1 for item in items if item.cycle_hits > 1)
    slow_memory_max_cycle_span = max(item.last_seen_cycle - item.first_seen_cycle for item in items)
    slow_memory_mature_source_count = sum(1 for item in items if item.source_quality == "mature")
    slow_memory_strong_source_count = sum(1 for item in items if item.source_quality == "strong")
    slow_memory_anchor_diversity_max = max(len(item.anchor_ids) for item in items)
    
    return {
        "slow_memory_count": slow_memory_count,
        "slow_memory_total_cycle_hits": slow_memory_total_cycle_hits,
        "slow_memory_reappeared_count": slow_memory_reappeared_count,
        "slow_memory_max_cycle_span": slow_memory_max_cycle_span,
        "slow_memory_mature_source_count": slow_memory_mature_source_count,
        "slow_memory_strong_source_count": slow_memory_strong_source_count,
        "slow_memory_anchor_diversity_max": slow_memory_anchor_diversity_max,
    }


def compute_slow_memory_establishment_summary(
    structure_memory: StructureMemoryState,
    candidate_count: int,
) -> dict:
    """
    N4.3.3 slow_memory 跨轮成立判据 summary
    
    返回字段：
    - slow_memory_established_flag
    - slow_memory_reappeared_ratio
    - slow_memory_mature_ratio
    - slow_memory_strong_ratio
    - slow_memory_long_span_count
    - slow_memory_candidate_to_memory_ratio
    - slow_memory_ready_for_attractor_count
    
    统计规则：
    - slow_memory_established_flag：
      - slow_memory_count > 0
      - slow_memory_reappeared_count > 0
      - slow_memory_max_cycle_span > 1
    - slow_memory_reappeared_ratio：
      - cycle_hits > 1 的 item 数量 / slow_memory_count
      - slow_memory_count 为 0 时返回 0.0
    - slow_memory_mature_ratio：
      - source_quality == "mature" 的 item 数量 / slow_memory_count
      - slow_memory_count 为 0 时返回 0.0
    - slow_memory_strong_ratio：
      - source_quality == "strong" 的 item 数量 / slow_memory_count
      - slow_memory_count 为 0 时返回 0.0
    - slow_memory_long_span_count：
      - last_seen_cycle - first_seen_cycle > 1 的 item 数量
    - slow_memory_candidate_to_memory_ratio：
      - slow_memory_count / candidate_count
      - candidate_count 为 0 时返回 0.0
    - slow_memory_ready_for_attractor_count：
      - cycle_hits > 1
      - source_quality 为 "mature" 或 "strong"
      - len(trace_signature) > 1
    """
    items = list(structure_memory.slow_memory.values())
    
    if not items:
        return {
            "slow_memory_established_flag": False,
            "slow_memory_reappeared_ratio": 0.0,
            "slow_memory_mature_ratio": 0.0,
            "slow_memory_strong_ratio": 0.0,
            "slow_memory_long_span_count": 0,
            "slow_memory_candidate_to_memory_ratio": 0.0,
            "slow_memory_ready_for_attractor_count": 0,
        }
    
    # 基础统计
    slow_memory_count = len(items)
    slow_memory_reappeared_count = sum(1 for item in items if item.cycle_hits > 1)
    slow_memory_max_cycle_span = max(item.last_seen_cycle - item.first_seen_cycle for item in items)
    
    # slow_memory_established_flag
    slow_memory_established_flag = (
        slow_memory_count > 0
        and slow_memory_reappeared_count > 0
        and slow_memory_max_cycle_span > 1
    )
    
    # 比例计算
    slow_memory_reappeared_ratio = slow_memory_reappeared_count / slow_memory_count if slow_memory_count > 0 else 0.0
    slow_memory_mature_ratio = sum(1 for item in items if item.source_quality == "mature") / slow_memory_count if slow_memory_count > 0 else 0.0
    slow_memory_strong_ratio = sum(1 for item in items if item.source_quality == "strong") / slow_memory_count if slow_memory_count > 0 else 0.0
    
    # long_span_count
    slow_memory_long_span_count = sum(1 for item in items if (item.last_seen_cycle - item.first_seen_cycle) > 1)
    
    # candidate_to_memory_ratio
    slow_memory_candidate_to_memory_ratio = slow_memory_count / candidate_count if candidate_count > 0 else 0.0
    
    # ready_for_attractor_count
    slow_memory_ready_for_attractor_count = sum(
        1 for item in items
        if item.cycle_hits > 1
        and item.source_quality in ("mature", "strong")
        and len(item.trace_signature) > 1
    )
    
    return {
        "slow_memory_established_flag": slow_memory_established_flag,
        "slow_memory_reappeared_ratio": slow_memory_reappeared_ratio,
        "slow_memory_mature_ratio": slow_memory_mature_ratio,
        "slow_memory_strong_ratio": slow_memory_strong_ratio,
        "slow_memory_long_span_count": slow_memory_long_span_count,
        "slow_memory_candidate_to_memory_ratio": slow_memory_candidate_to_memory_ratio,
        "slow_memory_ready_for_attractor_count": slow_memory_ready_for_attractor_count,
    }


# ============================================================
# N4.4.1 attractor_prestate candidate helper
# ============================================================

def collect_attractor_prestate_candidates_from_slow_memory(
    structure_memory: StructureMemoryState,
) -> List[AttractorPrestateItem]:
    """
    N4.4.1 从 slow_memory 中收集 attractor_prestate candidates
    
    逻辑：
    - 只读取 structure_memory.slow_memory.values()
    - 只接收：
      - item.cycle_hits > 1
      - len(item.trace_signature) > 1
      - item.source_quality in ("mature", "strong")
    - prestate_key 使用 build_attractor_prestate_key(item.source_layer, item.trace_signature)
    - 同 prestate_key 合并
    - evidence_count 累加 item.evidence_count
    - cycle_hits 累加 item.cycle_hits
    - source_quality_set 合并 item.source_quality，去重排序，转 tuple
    - source_event_set 合并 item.last_event，去重排序，转 tuple
    - source_slow_keys 合并 item.slow_key，去重排序，转 tuple
    - anchor_ids 合并 item.anchor_ids，去重排序，转 tuple
    - first_seen_cycle 取最小
    - last_seen_cycle 取最大
    - 返回 List[AttractorPrestateItem]
    """
    # 过滤符合条件的 slow_memory items
    filtered_items = [
        item for item in structure_memory.slow_memory.values()
        if item.cycle_hits > 1
        and len(item.trace_signature) > 1
        and item.source_quality in ("mature", "strong")
    ]
    
    # 按 prestate_key 分组
    prestate_dict = {}
    
    for item in filtered_items:
        prestate_key = build_attractor_prestate_key(item.source_layer, item.trace_signature)
        
        if prestate_key not in prestate_dict:
            prestate_dict[prestate_key] = {
                "source_layer": item.source_layer,
                "trace_signature": item.trace_signature,
                "evidence_count": item.evidence_count,
                "cycle_hits": item.cycle_hits,
                "source_quality_set": {item.source_quality},
                "source_event_set": {item.last_event},
                "source_slow_keys": {item.slow_key},
                "anchor_ids": set(item.anchor_ids),
                "first_seen_cycle": item.first_seen_cycle,
                "last_seen_cycle": item.last_seen_cycle,
            }
        else:
            # 合并
            existing = prestate_dict[prestate_key]
            existing["evidence_count"] += item.evidence_count
            existing["cycle_hits"] += item.cycle_hits
            existing["source_quality_set"].add(item.source_quality)
            existing["source_event_set"].add(item.last_event)
            existing["source_slow_keys"].add(item.slow_key)
            existing["anchor_ids"].update(item.anchor_ids)
            existing["first_seen_cycle"] = min(existing["first_seen_cycle"], item.first_seen_cycle)
            existing["last_seen_cycle"] = max(existing["last_seen_cycle"], item.last_seen_cycle)
    
    # 构建 AttractorPrestateItem 列表
    candidates = []
    for prestate_key, data in prestate_dict.items():
        candidate = AttractorPrestateItem(
            prestate_key=prestate_key,
            source_layer=data["source_layer"],
            trace_signature=data["trace_signature"],
            evidence_count=data["evidence_count"],
            cycle_hits=data["cycle_hits"],
            source_quality_set=tuple(sorted(data["source_quality_set"])),
            source_event_set=tuple(sorted(data["source_event_set"])),
            source_slow_keys=tuple(sorted(data["source_slow_keys"])),
            anchor_ids=tuple(sorted(data["anchor_ids"])),
            first_seen_cycle=data["first_seen_cycle"],
            last_seen_cycle=data["last_seen_cycle"],
        )
        candidates.append(candidate)
    
    return candidates


def compute_attractor_prestate_candidate_summary(
    candidates: List[AttractorPrestateItem],
) -> dict:
    """
    计算 attractor_prestate candidate summary
    
    返回字段：
    - attractor_prestate_candidate_count
    - attractor_prestate_mature_source_count
    - attractor_prestate_strong_source_count
    - attractor_prestate_total_evidence_count
    - attractor_prestate_total_cycle_hits
    - attractor_prestate_anchor_diversity_max
    - attractor_prestate_event_diversity_max
    
    统计规则：
    - mature_source_count：source_quality_set 中包含 "mature" 的 candidate 数
    - strong_source_count：source_quality_set 中包含 "strong" 的 candidate 数
    - total_evidence_count：sum(item.evidence_count)
    - total_cycle_hits：sum(item.cycle_hits)
    - anchor_diversity_max：max(len(item.anchor_ids))
    - event_diversity_max：max(len(item.source_event_set))
    """
    if not candidates:
        return {
            "attractor_prestate_candidate_count": 0,
            "attractor_prestate_mature_source_count": 0,
            "attractor_prestate_strong_source_count": 0,
            "attractor_prestate_total_evidence_count": 0,
            "attractor_prestate_total_cycle_hits": 0,
            "attractor_prestate_anchor_diversity_max": 0,
            "attractor_prestate_event_diversity_max": 0,
        }
    
    # 统计各类指标
    attractor_prestate_candidate_count = len(candidates)
    attractor_prestate_mature_source_count = sum(1 for item in candidates if "mature" in item.source_quality_set)
    attractor_prestate_strong_source_count = sum(1 for item in candidates if "strong" in item.source_quality_set)
    attractor_prestate_total_evidence_count = sum(item.evidence_count for item in candidates)
    attractor_prestate_total_cycle_hits = sum(item.cycle_hits for item in candidates)
    attractor_prestate_anchor_diversity_max = max(len(item.anchor_ids) for item in candidates)
    attractor_prestate_event_diversity_max = max(len(item.source_event_set) for item in candidates)
    
    return {
        "attractor_prestate_candidate_count": attractor_prestate_candidate_count,
        "attractor_prestate_mature_source_count": attractor_prestate_mature_source_count,
        "attractor_prestate_strong_source_count": attractor_prestate_strong_source_count,
        "attractor_prestate_total_evidence_count": attractor_prestate_total_evidence_count,
        "attractor_prestate_total_cycle_hits": attractor_prestate_total_cycle_hits,
        "attractor_prestate_anchor_diversity_max": attractor_prestate_anchor_diversity_max,
        "attractor_prestate_event_diversity_max": attractor_prestate_event_diversity_max,
    }


def update_attractor_prestate_registry(
    structure_memory: StructureMemoryState,
    candidates: List[AttractorPrestateItem],
) -> StructureMemoryState:
    """
    N4.4.2 attractor_prestate registry 真写入
    
    逻辑：
    - 复制旧 structure_memory.attractor_prestate_registry
    - 对每个 AttractorPrestateItem：
      - key = item.prestate_key
    
    新 key：
    - 直接写入 item
    
    旧 key：
    - old_item = new_registry[key]
    - 按 prestate_key 合并：
      - evidence_count = max(old_item.evidence_count, item.evidence_count)
      - cycle_hits = max(old_item.cycle_hits, item.cycle_hits)
      - source_quality_set 合并去重排序
      - source_event_set 合并去重排序
      - source_slow_keys 合并去重排序
      - anchor_ids 合并去重排序
      - first_seen_cycle 取较小值
      - last_seen_cycle 取较大值
      - source_layer / trace_signature / prestate_key 保持 old_item
    
    返回新的 StructureMemoryState：
    - short_memory 保持原值
    - slow_memory 保持原值
    - family_registry 保持原值
    - attractor_prestate_registry 使用更新后的 new_registry
    - current_cycle_index 保持原值
    """
    # 复制旧的 attractor_prestate_registry
    new_registry = dict(structure_memory.attractor_prestate_registry)
    
    for item in candidates:
        key = item.prestate_key
        
        if key not in new_registry:
            # 新 key：直接写入
            new_registry[key] = AttractorPrestateItem(
                prestate_key=item.prestate_key,
                source_layer=item.source_layer,
                trace_signature=item.trace_signature,
                evidence_count=item.evidence_count,
                cycle_hits=item.cycle_hits,
                source_quality_set=item.source_quality_set,
                source_event_set=item.source_event_set,
                source_slow_keys=item.source_slow_keys,
                anchor_ids=item.anchor_ids,
                first_seen_cycle=item.first_seen_cycle,
                last_seen_cycle=item.last_seen_cycle,
            )
        else:
            # 旧 key：合并
            old_item = new_registry[key]
            
            # 合并各字段（evidence_count 和 cycle_hits 取最大值，避免重复累计）
            merged_evidence_count = max(old_item.evidence_count, item.evidence_count)
            merged_cycle_hits = max(old_item.cycle_hits, item.cycle_hits)
            merged_source_quality_set = tuple(sorted(set(old_item.source_quality_set) | set(item.source_quality_set)))
            merged_source_event_set = tuple(sorted(set(old_item.source_event_set) | set(item.source_event_set)))
            merged_source_slow_keys = tuple(sorted(set(old_item.source_slow_keys) | set(item.source_slow_keys)))
            merged_anchor_ids = tuple(sorted(set(old_item.anchor_ids) | set(item.anchor_ids)))
            merged_first_seen_cycle = min(old_item.first_seen_cycle, item.first_seen_cycle)
            merged_last_seen_cycle = max(old_item.last_seen_cycle, item.last_seen_cycle)
            
            new_registry[key] = AttractorPrestateItem(
                prestate_key=old_item.prestate_key,
                source_layer=old_item.source_layer,
                trace_signature=old_item.trace_signature,
                evidence_count=merged_evidence_count,
                cycle_hits=merged_cycle_hits,
                source_quality_set=merged_source_quality_set,
                source_event_set=merged_source_event_set,
                source_slow_keys=merged_source_slow_keys,
                anchor_ids=merged_anchor_ids,
                first_seen_cycle=merged_first_seen_cycle,
                last_seen_cycle=merged_last_seen_cycle,
            )
    
    # 返回新的 StructureMemoryState
    return StructureMemoryState(
        short_memory=structure_memory.short_memory,
        slow_memory=structure_memory.slow_memory,
        family_registry=structure_memory.family_registry,
        attractor_prestate_registry=new_registry,
        current_cycle_index=structure_memory.current_cycle_index,
    )


# N4 performance boundary:
# 当前 family / slow_memory / attractor_prestate 仍允许全量扫描。
# 本阶段 registry 规模可控，优先保持对象边界与写入语义清晰。
# 后续 N5/N6 若 registry 持续增长，再引入增量索引或局部候选缓存。
# 本函数只封装写入链，不改变任何筛选、key、写入规则。


def collect_frame_candidates(
    state: SystemState,
    obs: ObserveState,
) -> List[FrameCandidate]:
    """
    N5.2 frame candidate 收集

    来源：
    1. 当前 holder path
    2. high_level_release
    3. regrouped relation

    只收集 candidate，不写 frame_memory。
    """
    candidates: List[FrameCandidate] = []

    # A. 当前 holder path
    holder_snapshot = get_holder_snapshot(state.hierarchy)
    holder_path_id = holder_snapshot.get("holder_path_id", -1)

    if holder_path_id != -1 and holder_path_id in state.hierarchy.path_registry:
        holder_path = state.hierarchy.path_registry[holder_path_id]

        if holder_path.history_chunk_ids:
            frame_signature = holder_path.history_chunk_ids
        else:
            frame_signature = (holder_path.current_chunk_id,)

        if frame_signature:
            candidates.append(
                FrameCandidate(
                    frame_signature=frame_signature,
                    source_type="holder",
                    input_trace=frame_signature,
                    frame_strength=1.0,
                    last_seen_step=state.step_index,
                )
            )

    # B. high_level_release
    if obs.last_release_step == state.step_index and holder_path_id != -1:
        if holder_path_id in state.hierarchy.path_registry:
            holder_path = state.hierarchy.path_registry[holder_path_id]
            frame_signature = holder_path.history_chunk_ids

            if frame_signature:
                candidates.append(
                    FrameCandidate(
                        frame_signature=frame_signature,
                        source_type="release",
                        input_trace=frame_signature,
                        frame_strength=1.0,
                        last_seen_step=state.step_index,
                    )
                )

    # C. regrouped relation
    for r in state.hierarchy.relation_records:
        if not r.regrouped_from_trace:
            continue
        if r.source_layer != "path" or r.target_layer != "path":
            continue
        if r.relation_type != "continuation":
            continue
        if not r.relation_trace:
            continue

        candidates.append(
            FrameCandidate(
                frame_signature=r.relation_trace,
                source_type="regroup",
                input_trace=r.relation_trace,
                frame_strength=1.0,
                last_seen_step=state.step_index,
            )
        )

    # D. 同一步去重：同 source_type + frame_signature 只保留一个
    dedup: dict[Tuple[str, Tuple[int, ...]], FrameCandidate] = {}
    for item in candidates:
        if not item.frame_signature:
            continue

        key = build_frame_key(item.source_type, item.frame_signature)
        if key not in dedup:
            dedup[key] = item

    return list(dedup.values())


def update_frame_memory(
    frame_memory: FrameMemoryState,
    candidates: List[FrameCandidate],
    step_index: int,
) -> FrameMemoryState:
    """
    N5.2 frame_memory 真写入

    规则：
    - 同 source_type + frame_signature 复用旧 frame_id
    - 新 frame 分配 next_frame_id
    - 复现 frame：age += 1，last_seen_step 更新
    - N5.2 不做衰减
    """
    new_registry = dict(frame_memory.frame_registry)
    new_key_to_id = dict(frame_memory.frame_key_to_id)
    next_frame_id = frame_memory.next_frame_id
    current_frame_id = frame_memory.current_frame_id

    for item in candidates:
        if not item.frame_signature:
            continue

        key = build_frame_key(item.source_type, item.frame_signature)

        if key in new_key_to_id:
            frame_id = new_key_to_id[key]
            old_frame = new_registry[frame_id]

            new_registry[frame_id] = FrameState(
                frame_id=old_frame.frame_id,
                frame_signature=old_frame.frame_signature,
                source_type=old_frame.source_type,
                input_trace=old_frame.input_trace,
                active_prestate_keys=old_frame.active_prestate_keys,
                frame_strength=max(old_frame.frame_strength, item.frame_strength),
                age=old_frame.age + 1,
                last_seen_step=step_index,
                alive=True,
            )
            current_frame_id = frame_id

        else:
            frame_id = next_frame_id
            next_frame_id += 1

            new_key_to_id[key] = frame_id
            new_registry[frame_id] = FrameState(
                frame_id=frame_id,
                frame_signature=item.frame_signature,
                source_type=item.source_type,
                input_trace=item.input_trace,
                active_prestate_keys=(),
                frame_strength=item.frame_strength,
                age=1,
                last_seen_step=step_index,
                alive=True,
            )
            current_frame_id = frame_id

    return FrameMemoryState(
        frame_registry=new_registry,
        frame_key_to_id=new_key_to_id,
        activation_registry=frame_memory.activation_registry,
        flow_registry=frame_memory.flow_registry,
        next_frame_id=next_frame_id,
        next_flow_id=frame_memory.next_flow_id,
        current_frame_id=current_frame_id,
        last_active_frame_ids=frame_memory.last_active_frame_ids,
        last_active_prestate_keys=frame_memory.last_active_prestate_keys,
    )


def collect_updated_trace_frame_ids(
    frame_candidates: List[FrameCandidate],
    frame_memory: FrameMemoryState,
) -> List[int]:
    """
    从本步 frame_candidates 反查已经写入的 trace frame_id。

    只返回 len(frame_signature) > 1 的 frame。
    """
    frame_ids = []

    for item in frame_candidates:
        if len(item.frame_signature) <= 1:
            continue

        key = build_frame_key(item.source_type, item.frame_signature)
        frame_id = frame_memory.frame_key_to_id.get(key)

        if frame_id is not None:
            frame_ids.append(frame_id)

    return sorted(set(frame_ids))


def compute_frame_prestate_match_score(
    frame_signature: Tuple[int, ...],
    prestate_signature: Tuple[int, ...],
) -> float:
    """
    使用结构重叠度计算 frame 与 prestate 的匹配分数。
    """
    if len(frame_signature) <= 1:
        return 0.0
    if len(prestate_signature) <= 1:
        return 0.0

    frame_set = set(frame_signature)
    prestate_set = set(prestate_signature)

    union_count = len(frame_set | prestate_set)
    if union_count == 0:
        return 0.0

    overlap_count = len(frame_set & prestate_set)
    return overlap_count / union_count


def collect_frame_prestate_activation_candidates(
    frame_memory: FrameMemoryState,
    structure_memory: StructureMemoryState,
    frame_ids: List[int],
    step_index: int,
) -> List[FramePrestateActivationItem]:
    """
    N5.3.1 frame → attractor_prestate 只读匹配。

    只读取 frame_memory.frame_registry 与
    structure_memory.attractor_prestate_registry。
    """
    candidates: List[FramePrestateActivationItem] = []

    for frame_id in frame_ids:
        frame = frame_memory.frame_registry.get(frame_id)
        if frame is None:
            continue
        if len(frame.frame_signature) <= 1:
            continue

        for prestate in structure_memory.attractor_prestate_registry.values():
            if prestate.source_layer != "path":
                continue
            if len(prestate.trace_signature) <= 1:
                continue

            match_score = compute_frame_prestate_match_score(
                frame_signature=frame.frame_signature,
                prestate_signature=prestate.trace_signature,
            )

            if match_score <= 0.0:
                continue

            candidates.append(
                FramePrestateActivationItem(
                    frame_id=frame.frame_id,
                    prestate_key=prestate.prestate_key,
                    match_score=match_score,
                    activation_strength=match_score * frame.frame_strength,
                    match_count=1,
                    first_seen_step=step_index,
                    last_seen_step=step_index,
                )
            )

    return candidates


def update_frame_prestate_activation(
    frame_memory: FrameMemoryState,
    candidates: List[FramePrestateActivationItem],
    step_index: int,
) -> FrameMemoryState:
    """
    N5.3.1 activation_registry 真写入。

    同 frame_id + prestate_key 复用旧 activation 关系。
    同步更新对应 FrameState.active_prestate_keys。
    """
    new_registry = dict(frame_memory.frame_registry)
    new_key_to_id = dict(frame_memory.frame_key_to_id)
    new_activation_registry = dict(frame_memory.activation_registry)

    updated_prestate_keys_by_frame: dict[int, set] = {}

    for item in candidates:
        key = build_frame_prestate_activation_key(
            frame_id=item.frame_id,
            prestate_key=item.prestate_key,
        )

        if key in new_activation_registry:
            old_item = new_activation_registry[key]
            new_activation_registry[key] = FramePrestateActivationItem(
                frame_id=old_item.frame_id,
                prestate_key=old_item.prestate_key,
                match_score=max(old_item.match_score, item.match_score),
                activation_strength=max(old_item.activation_strength, item.activation_strength),
                match_count=old_item.match_count + 1,
                first_seen_step=old_item.first_seen_step,
                last_seen_step=step_index,
            )
        else:
            new_activation_registry[key] = FramePrestateActivationItem(
                frame_id=item.frame_id,
                prestate_key=item.prestate_key,
                match_score=item.match_score,
                activation_strength=item.activation_strength,
                match_count=1,
                first_seen_step=step_index,
                last_seen_step=step_index,
            )

        if item.frame_id not in updated_prestate_keys_by_frame:
            updated_prestate_keys_by_frame[item.frame_id] = set()
        updated_prestate_keys_by_frame[item.frame_id].add(item.prestate_key)

    for frame_id, prestate_keys in updated_prestate_keys_by_frame.items():
        old_frame = new_registry.get(frame_id)
        if old_frame is None:
            continue

        merged_prestate_keys = tuple(
            sorted(set(old_frame.active_prestate_keys) | prestate_keys)
        )

        new_registry[frame_id] = FrameState(
            frame_id=old_frame.frame_id,
            frame_signature=old_frame.frame_signature,
            source_type=old_frame.source_type,
            input_trace=old_frame.input_trace,
            active_prestate_keys=merged_prestate_keys,
            frame_strength=old_frame.frame_strength,
            age=old_frame.age,
            last_seen_step=old_frame.last_seen_step,
            alive=old_frame.alive,
        )

    return FrameMemoryState(
        frame_registry=new_registry,
        frame_key_to_id=new_key_to_id,
        activation_registry=new_activation_registry,
        flow_registry=frame_memory.flow_registry,
        next_frame_id=frame_memory.next_frame_id,
        next_flow_id=frame_memory.next_flow_id,
        current_frame_id=frame_memory.current_frame_id,
        last_active_frame_ids=frame_memory.last_active_frame_ids,
        last_active_prestate_keys=frame_memory.last_active_prestate_keys,
    )


def update_frame_flow(
    frame_memory: FrameMemoryState,
    activation_candidates: List[FramePrestateActivationItem],
    step_index: int,
) -> FrameMemoryState:
    """
    N5.4 跨帧 flow 记录。

    使用本步 activation_candidates 形成当前 activation set，
    与上一帧 last_active_prestate_keys 对比。
    """
    new_registry = dict(frame_memory.frame_registry)
    new_key_to_id = dict(frame_memory.frame_key_to_id)
    new_activation_registry = dict(frame_memory.activation_registry)
    new_flow_registry = dict(frame_memory.flow_registry)

    previous_frame_ids = tuple(frame_memory.last_active_frame_ids)
    previous_prestate_keys = tuple(frame_memory.last_active_prestate_keys)

    current_frame_ids = tuple(sorted(set(x.frame_id for x in activation_candidates)))
    current_prestate_keys = tuple(sorted(set(x.prestate_key for x in activation_candidates)))

    previous_set = set(previous_prestate_keys)
    current_set = set(current_prestate_keys)

    shared_prestate_keys = tuple(sorted(previous_set & current_set))
    new_prestate_keys = tuple(sorted(current_set - previous_set))
    dropped_prestate_keys = tuple(sorted(previous_set - current_set))

    if not current_prestate_keys:
        flow_type = "empty"
    elif shared_prestate_keys:
        flow_type = "continuation"
    else:
        flow_type = "switch"

    flow_strength = max(
        (x.activation_strength for x in activation_candidates),
        default=0.0,
    )

    should_record_flow = bool(current_prestate_keys) or bool(previous_prestate_keys)

    next_flow_id = frame_memory.next_flow_id

    if should_record_flow:
        flow_id = next_flow_id
        next_flow_id += 1

        new_flow_registry[flow_id] = FrameFlowItem(
            flow_id=flow_id,
            source_frame_ids=previous_frame_ids,
            target_frame_ids=current_frame_ids,
            shared_prestate_keys=shared_prestate_keys,
            new_prestate_keys=new_prestate_keys,
            dropped_prestate_keys=dropped_prestate_keys,
            flow_type=flow_type,
            flow_strength=flow_strength,
            first_seen_step=step_index,
            last_seen_step=step_index,
        )

    return FrameMemoryState(
        frame_registry=new_registry,
        frame_key_to_id=new_key_to_id,
        activation_registry=new_activation_registry,
        flow_registry=new_flow_registry,
        next_frame_id=frame_memory.next_frame_id,
        next_flow_id=next_flow_id,
        current_frame_id=frame_memory.current_frame_id,
        last_active_frame_ids=current_frame_ids,
        last_active_prestate_keys=current_prestate_keys,
    )


def collect_semantic_binding_candidates(
    activation_candidates: List[FramePrestateActivationItem],
    frame_memory: FrameMemoryState,
    step_index: int,
) -> List[SemanticBindingCandidate]:
    """
    N6.1 semantic binding candidate 收集。

    只使用本步 activation_candidates 与本步新增 flow 截面。
    不全量重扫 activation_registry / flow_registry，避免重复累计历史证据。
    """
    grouped: dict[
        Tuple[str, Tuple[str, Tuple[int, ...]]],
        dict
    ] = {}

    # A. 本步 activation 证据
    frame_hits_by_prestate: dict[Tuple[str, Tuple[int, ...]], set] = {}
    activation_match_count_by_prestate: dict[Tuple[str, Tuple[int, ...]], int] = {}

    for item in activation_candidates:
        prestate_key = item.prestate_key

        if prestate_key not in frame_hits_by_prestate:
            frame_hits_by_prestate[prestate_key] = set()
        frame_hits_by_prestate[prestate_key].add(item.frame_id)

        activation_match_count_by_prestate[prestate_key] = (
            activation_match_count_by_prestate.get(prestate_key, 0)
            + max(1, item.match_count)
        )

    # B. 本步 flow 证据：只增强 shared_prestate_keys
    latest_flow = None
    if frame_memory.flow_registry:
        latest_flow = max(
            frame_memory.flow_registry.values(),
            key=lambda x: x.flow_id,
        )

    shared_flow_prestate_keys = set()
    if latest_flow is not None and latest_flow.last_seen_step == step_index:
        shared_flow_prestate_keys = set(latest_flow.shared_prestate_keys)

    all_prestate_keys = set(frame_hits_by_prestate.keys()) | shared_flow_prestate_keys

    for prestate_key in all_prestate_keys:
        semantic_key = build_semantic_key(prestate_key)
        semantic_signature = prestate_key[1]

        frame_hit_count = len(frame_hits_by_prestate.get(prestate_key, set()))
        activation_match_count = activation_match_count_by_prestate.get(prestate_key, 0)
        flow_hit_count = 1 if prestate_key in shared_flow_prestate_keys else 0

        evidence_count = frame_hit_count + activation_match_count + flow_hit_count
        binding_strength = (
            frame_hit_count
            + activation_match_count
            + 2 * flow_hit_count
        )

        grouped[semantic_key] = {
            "semantic_key": semantic_key,
            "prestate_key": prestate_key,
            "semantic_signature": semantic_signature,
            "evidence_count": evidence_count,
            "frame_hit_count": frame_hit_count,
            "flow_hit_count": flow_hit_count,
            "activation_match_count": activation_match_count,
            "binding_strength": float(binding_strength),
            "last_seen_step": step_index,
        }

    return [
        SemanticBindingCandidate(
            semantic_key=data["semantic_key"],
            prestate_key=data["prestate_key"],
            semantic_signature=data["semantic_signature"],
            evidence_count=data["evidence_count"],
            frame_hit_count=data["frame_hit_count"],
            flow_hit_count=data["flow_hit_count"],
            activation_match_count=data["activation_match_count"],
            binding_strength=data["binding_strength"],
            last_seen_step=data["last_seen_step"],
        )
        for data in grouped.values()
    ]


def update_semantic_binding_registry(
    semantic_memory: SemanticMemoryState,
    candidates: List[SemanticBindingCandidate],
    step_index: int,
) -> SemanticMemoryState:
    """
    N6.1 semantic_binding_registry 写入。

    同 semantic_key 复用旧 binding。
    semantic_label 在 N6.1 保持空字符串。
    """
    new_binding_registry = dict(semantic_memory.semantic_binding_registry)

    for item in candidates:
        key = item.semantic_key

        if key in new_binding_registry:
            old_item = new_binding_registry[key]

            new_evidence_count = old_item.evidence_count + item.evidence_count
            new_frame_hit_count = old_item.frame_hit_count + item.frame_hit_count
            new_flow_hit_count = old_item.flow_hit_count + item.flow_hit_count
            new_activation_match_count = (
                old_item.activation_match_count
                + item.activation_match_count
            )
            new_binding_strength = (
                new_frame_hit_count
                + new_activation_match_count
                + 2 * new_flow_hit_count
            )

            source_quality = (
                "stable"
                if new_flow_hit_count > 0 and new_activation_match_count > 1
                else "weak"
            )

            new_binding_registry[key] = SemanticBindingItem(
                semantic_key=old_item.semantic_key,
                prestate_key=old_item.prestate_key,
                semantic_signature=old_item.semantic_signature,
                evidence_count=new_evidence_count,
                frame_hit_count=new_frame_hit_count,
                flow_hit_count=new_flow_hit_count,
                activation_match_count=new_activation_match_count,
                binding_strength=float(new_binding_strength),
                first_seen_step=old_item.first_seen_step,
                last_seen_step=step_index,
                source_quality=source_quality,
                semantic_label="",
                persistence_span=0,
                flow_support_ratio=0.0,
                activation_density=0.0,
                semantic_stability_score=0.0,
                semantic_stability_level="",
            )

        else:
            source_quality = (
                "stable"
                if item.flow_hit_count > 0 and item.activation_match_count > 1
                else "weak"
            )

            new_binding_registry[key] = SemanticBindingItem(
                semantic_key=item.semantic_key,
                prestate_key=item.prestate_key,
                semantic_signature=item.semantic_signature,
                evidence_count=item.evidence_count,
                frame_hit_count=item.frame_hit_count,
                flow_hit_count=item.flow_hit_count,
                activation_match_count=item.activation_match_count,
                binding_strength=float(item.binding_strength),
                first_seen_step=step_index,
                last_seen_step=step_index,
                source_quality=source_quality,
                semantic_label="",
                persistence_span=0,
                flow_support_ratio=0.0,
                activation_density=0.0,
                semantic_stability_score=0.0,
                semantic_stability_level="",
            )

    return SemanticMemoryState(
        semantic_binding_registry=new_binding_registry,
        semantic_attractor_registry=semantic_memory.semantic_attractor_registry,
        semantic_export_registry=semantic_memory.semantic_export_registry,
    )


def compute_semantic_binding_stability_values(
    item: SemanticBindingItem,
) -> dict:
    """
    N6.2 semantic binding 稳定性读数。
    """
    evidence_count = max(0, item.evidence_count)
    activation_match_count = max(0, item.activation_match_count)
    flow_hit_count = max(0, item.flow_hit_count)

    persistence_span = 0
    if item.first_seen_step >= 0 and item.last_seen_step >= item.first_seen_step:
        persistence_span = item.last_seen_step - item.first_seen_step

    if evidence_count > 0:
        flow_support_ratio = flow_hit_count / evidence_count
        activation_density = activation_match_count / evidence_count
    else:
        flow_support_ratio = 0.0
        activation_density = 0.0

    semantic_stability_score = (
        float(activation_match_count)
        + 2.0 * float(flow_hit_count)
        + 0.05 * float(persistence_span)
    )

    if (
        flow_hit_count >= 2
        and activation_match_count >= 3
        and evidence_count >= 3
        and persistence_span > 0
    ):
        semantic_stability_level = "stable"
    elif (
        activation_match_count > 0
        and (flow_hit_count > 0 or persistence_span > 0)
    ):
        semantic_stability_level = "candidate"
    else:
        semantic_stability_level = "weak"

    return {
        "persistence_span": persistence_span,
        "flow_support_ratio": flow_support_ratio,
        "activation_density": activation_density,
        "semantic_stability_score": semantic_stability_score,
        "semantic_stability_level": semantic_stability_level,
    }


def update_semantic_binding_stability(
    semantic_memory: SemanticMemoryState,
) -> SemanticMemoryState:
    """
    N6.2 重算 semantic binding 稳定性。

    只更新 semantic_binding_registry 中每个 binding 的稳定性读数。
    不写 semantic_attractor_registry。
    """
    new_binding_registry = {}

    for key, item in semantic_memory.semantic_binding_registry.items():
        stability = compute_semantic_binding_stability_values(item)

        new_binding_registry[key] = SemanticBindingItem(
            semantic_key=item.semantic_key,
            prestate_key=item.prestate_key,
            semantic_signature=item.semantic_signature,
            evidence_count=item.evidence_count,
            frame_hit_count=item.frame_hit_count,
            flow_hit_count=item.flow_hit_count,
            activation_match_count=item.activation_match_count,
            binding_strength=item.binding_strength,
            first_seen_step=item.first_seen_step,
            last_seen_step=item.last_seen_step,
            source_quality=item.source_quality,
            semantic_label=item.semantic_label,
            persistence_span=stability["persistence_span"],
            flow_support_ratio=stability["flow_support_ratio"],
            activation_density=stability["activation_density"],
            semantic_stability_score=stability["semantic_stability_score"],
            semantic_stability_level=stability["semantic_stability_level"],
        )

    return SemanticMemoryState(
        semantic_binding_registry=new_binding_registry,
        semantic_attractor_registry=semantic_memory.semantic_attractor_registry,
        semantic_export_registry=semantic_memory.semantic_export_registry,
    )


def collect_semantic_attractor_candidates(
    semantic_memory: SemanticMemoryState,
) -> List[SemanticAttractorItem]:
    """
    N6.3 semantic attractor candidate 收集。

    只读取 semantic_binding_registry。
    只按完全相同 semantic_signature 聚合。
    """
    grouped: dict[Tuple[str, Tuple[int, ...]], dict] = {}

    for item in semantic_memory.semantic_binding_registry.values():
        if item.semantic_stability_level != "stable":
            continue
        if item.flow_hit_count < 2:
            continue
        if item.activation_match_count < 3:
            continue
        if item.persistence_span <= 0:
            continue

        attractor_signature = item.semantic_signature
        if not attractor_signature:
            continue

        key = build_semantic_attractor_key(attractor_signature)

        if key not in grouped:
            grouped[key] = {
                "semantic_attractor_key": key,
                "source_semantic_keys": set(),
                "source_prestate_keys": set(),
                "attractor_signature": attractor_signature,
                "binding_count": 0,
                "total_binding_strength": 0.0,
                "total_stability_score": 0.0,
                "flow_support_count": 0,
                "activation_support_count": 0,
                "persistence_span_max": 0,
                "first_seen_step": item.first_seen_step,
                "last_seen_step": item.last_seen_step,
            }

        data = grouped[key]
        data["source_semantic_keys"].add(item.semantic_key)
        data["source_prestate_keys"].add(item.prestate_key)
        data["binding_count"] += 1
        data["total_binding_strength"] += item.binding_strength
        data["total_stability_score"] += item.semantic_stability_score
        data["flow_support_count"] += item.flow_hit_count
        data["activation_support_count"] += item.activation_match_count
        data["persistence_span_max"] = max(
            data["persistence_span_max"],
            item.persistence_span,
        )

        if data["first_seen_step"] < 0:
            data["first_seen_step"] = item.first_seen_step
        elif item.first_seen_step >= 0:
            data["first_seen_step"] = min(
                data["first_seen_step"],
                item.first_seen_step,
            )

        data["last_seen_step"] = max(
            data["last_seen_step"],
            item.last_seen_step,
        )

    candidates: List[SemanticAttractorItem] = []

    for data in grouped.values():
        attractor_strength = (
            data["total_binding_strength"]
            + data["total_stability_score"]
            + 2.0 * data["flow_support_count"]
            + data["activation_support_count"]
        )

        if (
            data["binding_count"] > 0
            and data["flow_support_count"] > 0
            and data["activation_support_count"] > 0
            and data["persistence_span_max"] > 0
        ):
            attractor_level = "stable"
        else:
            attractor_level = "candidate"

        candidates.append(
            SemanticAttractorItem(
                semantic_attractor_key=data["semantic_attractor_key"],
                source_semantic_keys=tuple(sorted(data["source_semantic_keys"])),
                source_prestate_keys=tuple(sorted(data["source_prestate_keys"])),
                attractor_signature=data["attractor_signature"],
                binding_count=data["binding_count"],
                total_binding_strength=float(data["total_binding_strength"]),
                total_stability_score=float(data["total_stability_score"]),
                flow_support_count=data["flow_support_count"],
                activation_support_count=data["activation_support_count"],
                persistence_span_max=data["persistence_span_max"],
                attractor_strength=float(attractor_strength),
                first_seen_step=data["first_seen_step"],
                last_seen_step=data["last_seen_step"],
                attractor_level=attractor_level,
            )
        )

    return candidates


def update_semantic_attractor_registry(
    semantic_memory: SemanticMemoryState,
    candidates: List[SemanticAttractorItem],
) -> SemanticMemoryState:
    """
    N6.3 semantic_attractor_registry 重算式写入。

    attractor 是 binding 的高层投影。
    当前版本每步按当前 binding 重新计算 registry。
    """
    new_attractor_registry = {
        item.semantic_attractor_key: item
        for item in candidates
    }

    return SemanticMemoryState(
        semantic_binding_registry=semantic_memory.semantic_binding_registry,
        semantic_attractor_registry=new_attractor_registry,
        semantic_export_registry=semantic_memory.semantic_export_registry,
    )


def collect_semantic_export_candidates(
    semantic_memory: SemanticMemoryState,
) -> List[SemanticExportItem]:
    """
    N6.4 semantic export candidate 收集。

    只读取 semantic_attractor_registry。
    不选 active export。
    不生成 ExpansionPlan。
    """
    candidates: List[SemanticExportItem] = []

    for attractor in semantic_memory.semantic_attractor_registry.values():
        if attractor.attractor_level != "stable":
            continue
        if attractor.flow_support_count <= 0:
            continue
        if attractor.activation_support_count <= 0:
            continue
        if attractor.attractor_strength <= 0.0:
            continue

        export_signature = attractor.attractor_signature
        if not export_signature:
            continue

        export_key = build_semantic_export_key(export_signature)

        expansion_readiness_score = (
            attractor.attractor_strength
            + 2.0 * attractor.flow_support_count
            + attractor.activation_support_count
            + 0.05 * attractor.persistence_span_max
        )

        source_quality = (
            "ready"
            if expansion_readiness_score > 0.0
            and attractor.attractor_level == "stable"
            else "candidate"
        )

        candidates.append(
            SemanticExportItem(
                export_key=export_key,
                semantic_attractor_key=attractor.semantic_attractor_key,
                source_semantic_keys=attractor.source_semantic_keys,
                source_prestate_keys=attractor.source_prestate_keys,
                export_signature=export_signature,
                export_strength=attractor.attractor_strength,
                expansion_readiness_score=float(expansion_readiness_score),
                binding_count=attractor.binding_count,
                flow_support_count=attractor.flow_support_count,
                activation_support_count=attractor.activation_support_count,
                persistence_span_max=attractor.persistence_span_max,
                source_quality=source_quality,
                last_seen_step=attractor.last_seen_step,
            )
        )

    return candidates


def update_semantic_export_registry(
    semantic_memory: SemanticMemoryState,
    candidates: List[SemanticExportItem],
) -> SemanticMemoryState:
    """
    N6.4 semantic_export_registry 重算式写入。

    export 是 semantic attractor 面向 N7 的只读投影。
    当前版本每步按当前 attractor 重新计算 registry。
    """
    new_export_registry = {
        item.export_key: item
        for item in candidates
    }

    return SemanticMemoryState(
        semantic_binding_registry=semantic_memory.semantic_binding_registry,
        semantic_attractor_registry=semantic_memory.semantic_attractor_registry,
        semantic_export_registry=new_export_registry,
    )


def update_structure_memory_chain(
    state: SystemState,
    obs: ObserveState,
    structure_memory: StructureMemoryState,
    cycle_index: int,
) -> StructureMemoryState:
    """
    N4.4.5 N4 写入链收口
    
    按固定顺序执行 N4 写入链：
    1. short_memory
    2. family_registry
    3. slow_memory
    4. attractor_prestate_registry
    """
    # 1. short_memory
    short_memory_candidates = collect_short_memory_candidates(state, obs)
    new_structure_memory = update_short_memory(
        structure_memory=structure_memory,
        candidates=short_memory_candidates,
        cycle_index=cycle_index,
    )
    
    # 2. family_registry
    family_delta_candidates = collect_family_candidates_from_short_memory_items(
        short_memory_candidates
    )
    new_structure_memory = update_family_registry(
        structure_memory=new_structure_memory,
        candidates=family_delta_candidates,
    )
    
    # 3. slow_memory
    slow_candidates = collect_slow_memory_candidates_from_family_registry(
        new_structure_memory
    )
    new_structure_memory = update_slow_memory(
        structure_memory=new_structure_memory,
        candidates=slow_candidates,
        cycle_index=cycle_index,
    )
    
    # 4. attractor_prestate_registry
    attractor_prestate_candidates = collect_attractor_prestate_candidates_from_slow_memory(
        new_structure_memory
    )
    new_structure_memory = update_attractor_prestate_registry(
        structure_memory=new_structure_memory,
        candidates=attractor_prestate_candidates,
    )
    
    return new_structure_memory


def compute_attractor_prestate_registry_summary(
    structure_memory: StructureMemoryState,
) -> dict:
    """
    统计 structure_memory.attractor_prestate_registry.values()
    
    返回字段：
    - attractor_prestate_registry_count
    - attractor_prestate_registry_total_evidence_count
    - attractor_prestate_registry_total_cycle_hits
    - attractor_prestate_registry_mature_source_count
    - attractor_prestate_registry_strong_source_count
    - attractor_prestate_registry_anchor_diversity_max
    - attractor_prestate_registry_event_diversity_max
    
    统计规则：
    - mature_source_count：source_quality_set 中包含 "mature" 的 item 数
    - strong_source_count：source_quality_set 中包含 "strong" 的 item 数
    - total_evidence_count：sum(item.evidence_count)
    - total_cycle_hits：sum(item.cycle_hits)
    - anchor_diversity_max：max(len(item.anchor_ids))
    - event_diversity_max：max(len(item.source_event_set))
    """
    items = list(structure_memory.attractor_prestate_registry.values())
    
    if not items:
        return {
            "attractor_prestate_registry_count": 0,
            "attractor_prestate_registry_total_evidence_count": 0,
            "attractor_prestate_registry_total_cycle_hits": 0,
            "attractor_prestate_registry_mature_source_count": 0,
            "attractor_prestate_registry_strong_source_count": 0,
            "attractor_prestate_registry_anchor_diversity_max": 0,
            "attractor_prestate_registry_event_diversity_max": 0,
        }
    
    # 统计各类指标
    attractor_prestate_registry_count = len(items)
    attractor_prestate_registry_total_evidence_count = sum(item.evidence_count for item in items)
    attractor_prestate_registry_total_cycle_hits = sum(item.cycle_hits for item in items)
    attractor_prestate_registry_mature_source_count = sum(1 for item in items if "mature" in item.source_quality_set)
    attractor_prestate_registry_strong_source_count = sum(1 for item in items if "strong" in item.source_quality_set)
    attractor_prestate_registry_anchor_diversity_max = max(len(item.anchor_ids) for item in items)
    attractor_prestate_registry_event_diversity_max = max(len(item.source_event_set) for item in items)
    
    return {
        "attractor_prestate_registry_count": attractor_prestate_registry_count,
        "attractor_prestate_registry_total_evidence_count": attractor_prestate_registry_total_evidence_count,
        "attractor_prestate_registry_total_cycle_hits": attractor_prestate_registry_total_cycle_hits,
        "attractor_prestate_registry_mature_source_count": attractor_prestate_registry_mature_source_count,
        "attractor_prestate_registry_strong_source_count": attractor_prestate_registry_strong_source_count,
        "attractor_prestate_registry_anchor_diversity_max": attractor_prestate_registry_anchor_diversity_max,
        "attractor_prestate_registry_event_diversity_max": attractor_prestate_registry_event_diversity_max,
    }


def compute_attractor_prestate_establishment_summary(
    structure_memory: StructureMemoryState,
) -> dict:
    """
    N4.4.3 attractor_prestate 成立判据 summary
    
    返回字段：
    - attractor_prestate_established_flag
    - attractor_prestate_ready_count
    - attractor_prestate_ready_ratio
    - attractor_prestate_mature_ready_count
    - attractor_prestate_strong_ready_count
    - attractor_prestate_long_span_count
    - attractor_prestate_multi_anchor_count
    - attractor_prestate_cross_event_count
    - n4_memory_chain_ready_flag
    
    定义 ready item：
    - item.cycle_hits > 1
    - len(item.trace_signature) > 1
    - "mature" in item.source_quality_set 或 "strong" in item.source_quality_set
    
    字段计算规则：
    - attractor_prestate_established_flag：
      - registry_count > 0
      - ready_count > 0
      - total_cycle_hits > 0
    - attractor_prestate_ready_ratio：
      - ready_count / registry_count
      - registry_count 为 0 时返回 0.0
    - attractor_prestate_mature_ready_count：
      - ready item 中 source_quality_set 包含 "mature" 的数量
    - attractor_prestate_strong_ready_count：
      - ready item 中 source_quality_set 包含 "strong" 的数量
    - attractor_prestate_long_span_count：
      - last_seen_cycle - first_seen_cycle > 1 的 item 数量
    - attractor_prestate_multi_anchor_count：
      - len(anchor_ids) > 1 的 item 数量
    - attractor_prestate_cross_event_count：
      - len(source_event_set) > 1 的 item 数量
    - n4_memory_chain_ready_flag：
      - attractor_prestate_established_flag == True
      - ready_count > 0
    """
    items = list(structure_memory.attractor_prestate_registry.values())
    
    if not items:
        return {
            "attractor_prestate_established_flag": False,
            "attractor_prestate_ready_count": 0,
            "attractor_prestate_ready_ratio": 0.0,
            "attractor_prestate_mature_ready_count": 0,
            "attractor_prestate_strong_ready_count": 0,
            "attractor_prestate_long_span_count": 0,
            "attractor_prestate_multi_anchor_count": 0,
            "attractor_prestate_cross_event_count": 0,
            "n4_memory_chain_ready_flag": False,
        }
    
    # 基础统计
    registry_count = len(items)
    total_cycle_hits = sum(item.cycle_hits for item in items)
    
    # 定义 ready item
    ready_items = [
        item for item in items
        if item.cycle_hits > 1
        and len(item.trace_signature) > 1
        and ("mature" in item.source_quality_set or "strong" in item.source_quality_set)
    ]
    
    ready_count = len(ready_items)
    
    # attractor_prestate_established_flag
    attractor_prestate_established_flag = (
        registry_count > 0
        and ready_count > 0
        and total_cycle_hits > 0
    )
    
    # attractor_prestate_ready_ratio
    attractor_prestate_ready_ratio = ready_count / registry_count if registry_count > 0 else 0.0
    
    # mature/strong ready count
    attractor_prestate_mature_ready_count = sum(
        1 for item in ready_items if "mature" in item.source_quality_set
    )
    attractor_prestate_strong_ready_count = sum(
        1 for item in ready_items if "strong" in item.source_quality_set
    )
    
    # long_span_count
    attractor_prestate_long_span_count = sum(
        1 for item in items if (item.last_seen_cycle - item.first_seen_cycle) > 1
    )
    
    # multi_anchor_count
    attractor_prestate_multi_anchor_count = sum(
        1 for item in items if len(item.anchor_ids) > 1
    )
    
    # cross_event_count
    attractor_prestate_cross_event_count = sum(
        1 for item in items if len(item.source_event_set) > 1
    )
    
    # n4_memory_chain_ready_flag
    n4_memory_chain_ready_flag = (
        attractor_prestate_established_flag == True
        and ready_count > 0
    )
    
    return {
        "attractor_prestate_established_flag": attractor_prestate_established_flag,
        "attractor_prestate_ready_count": ready_count,
        "attractor_prestate_ready_ratio": attractor_prestate_ready_ratio,
        "attractor_prestate_mature_ready_count": attractor_prestate_mature_ready_count,
        "attractor_prestate_strong_ready_count": attractor_prestate_strong_ready_count,
        "attractor_prestate_long_span_count": attractor_prestate_long_span_count,
        "attractor_prestate_multi_anchor_count": attractor_prestate_multi_anchor_count,
        "attractor_prestate_cross_event_count": attractor_prestate_cross_event_count,
        "n4_memory_chain_ready_flag": n4_memory_chain_ready_flag,
    }


@dataclass(frozen=True)
class DynamicsConfig:
    initial_unit_count: int
    rebirth_growth_min: int
    rebirth_growth_ratio: float
    dt: float
    fatigue_rise: float
    fatigue_decay: float
    collapse_q_threshold: float
    collapse_fatigue_threshold: float
    redistribute_strength: float
    noise_scale: float
    memory_update_rate: float
    phase_speed: float
    conservation_tol: float
    phase_min: float
    phase_max: float
    collapse_fatigue_release_ratio: float


@dataclass(frozen=True)
class HierarchyConfig:
    chunk_top_k: int
    chunk_max_count: int
    chunk_min_occupancy: float
    chunk_segment_size: int

    path_max_len: int
    path_dominance_run_cap: int
    path_pressure_gap_min: float
    path_release_hold_min: int
    path_release_pressure_min: int

    max_inactive_chunks: int
    max_inactive_paths: int


@dataclass
class CollapseEvent:
    step_index: int
    cycle_index: int
    dominant_unit_id: int
    dominant_q_before: float
    fatigue_before: float


@dataclass
class RunMetrics:
    collapse_count: int
    dominant_switch_count: int
    max_dominance: float
    min_dominance: float
    conservation_error_max: float
    cycle_count: int


@dataclass
class ObserveState:
    """观察状态：收口所有观测变量"""
    # 基础统计
    max_dominance: float = 0.0
    min_dominance: float = 1.0
    dominant_switch_count: int = 0
    prev_dom_id: int = -1
    
    # Collapse 统计
    collapse_count: int = 0
    collapse_steps: List[int] = field(default_factory=list)
    
    # 前一步状态
    prev_dom_q: float = 0.0
    prev_gap: float = 0.0
    prev_dom_fatigue: float = 0.0  # N0.2.2 用于计算 fatigue rise run length
    
    # Ring 状态机
    ring_stage: int = 0
    ring_count: int = 0
    last_head_step: Optional[int] = None
    last_collapse_step: Optional[int] = None
    reopen_count: int = 0
    
    # 判定标志
    competition_established: bool = False
    collapse_established: bool = False
    replication_established: bool = False
    stability_established: bool = False
    uniformity_established: bool = False
    entropy_trend_established: bool = False
    
    # 区间统计
    collapse_intervals: List[int] = field(default_factory=list)
    head_to_collapse_steps: List[int] = field(default_factory=list)
    collapse_to_reopen_steps: List[int] = field(default_factory=list)
    
    # Collapse 形态统计
    collapse_dom_drop_values: List[float] = field(default_factory=list)
    collapse_gap_drop_values: List[float] = field(default_factory=list)
    
    # Cycle 峰值统计
    cycle_peak_q_values: List[float] = field(default_factory=list)
    cycle_peak_gap_values: List[float] = field(default_factory=list)
    cycle_peak_fatigue_values: List[float] = field(default_factory=list)
    
    # 均一化趋势统计
    cycle_entropy_values: List[float] = field(default_factory=list)
    cycle_uniformity_values: List[float] = field(default_factory=list)
    
    # 当前轮峰值追踪
    current_cycle_peak_q: float = 0.0
    current_cycle_peak_gap: float = 0.0
    current_cycle_peak_fatigue: float = 0.0
    
    # N2.1 分散度统计
    unit_count_values: List[int] = field(default_factory=list)
    mean_q_values: List[float] = field(default_factory=list)
    cycle_peak_unit_count_values: List[int] = field(default_factory=list)
    
    # N2.2 交接观测
    handoff_ready_flag: bool = False
    handoff_score_values: List[float] = field(default_factory=list)
    handoff_reasons: List[str] = field(default_factory=list)
    
    # N3.2.2b 高层主导跟踪
    prev_dominant_chunk_id: int = -1
    prev_dominant_path_id: int = -1
    
    dominant_chunk_switch_count: int = 0
    dominant_path_switch_count: int = 0
    
    current_dominant_chunk_run_length: int = 0
    current_dominant_path_run_length: int = 0
    
    max_dominant_chunk_run_length: int = 0
    max_dominant_path_run_length: int = 0
    
    # Chunk 层积累读数
    current_dominant_chunk_pressure_run_length: int = 0
    max_dominant_chunk_pressure_run_length: int = 0
    
    # N3.3.2 高层 release 观测
    high_level_release_count: int = 0
    high_level_release_steps: List[int] = field(default_factory=list)
    last_release_step: Optional[int] = None
    
    # N3.3.3 高层闭环追踪
    collapse_to_new_holder_steps: List[int] = field(default_factory=list)
    holder_changed_after_release_pending: bool = False
    released_holder_path_id: int = -1
    
    # N0.2.2 Unit 层最小闭环读数
    # 持有读数
    current_dominant_unit_run_length: int = 0
    max_dominant_unit_run_length: int = 0
    
    # 释放前持有长度统计
    unit_hold_lengths_before_collapse: List[int] = field(default_factory=list)
    
    # 积累读数
    current_dominant_unit_fatigue_rise_run_length: int = 0
    max_dominant_unit_fatigue_rise_run_length: int = 0
    
    # 释放事件计数
    unit_release_count: int = 0
    
    # 再出现读数
    unit_reappearance_count: int = 0


# ============================================================
# 2. 配置 / 初始化
# ============================================================

def init_config() -> DynamicsConfig:
    return DynamicsConfig(
        initial_unit_count=16,
        rebirth_growth_min=1,
        rebirth_growth_ratio=0.1,
        dt=0.05,
        fatigue_rise=0.08,
        fatigue_decay=0.02,
        collapse_q_threshold=0.0630,
        collapse_fatigue_threshold=0.31,
        redistribute_strength=0.85,
        noise_scale=1e-3,
        memory_update_rate=0.01,
        phase_speed=0.05,
        conservation_tol=1e-9,
        phase_min=0.0,
        phase_max=2.0 * math.pi,
        collapse_fatigue_release_ratio=0.92,
    )


def project_to_simplex(q: np.ndarray) -> np.ndarray:
    if q.ndim != 1:
        raise ValueError("project_to_simplex expects a 1D vector.")

    n = q.shape[0]
    if n == 0:
        raise ValueError("Cannot project empty vector to simplex.")

    u = np.sort(q)[::-1]
    cssv = np.cumsum(u) - 1.0
    rho_candidates = u - cssv / (np.arange(n) + 1)
    rho = np.nonzero(rho_candidates > 0)[0]

    if len(rho) == 0:
        return np.full(n, 1.0 / n, dtype=float)

    rho = rho[-1]
    theta = cssv[rho] / float(rho + 1)
    w = np.maximum(q - theta, 0.0)

    s = float(np.sum(w))
    if not np.isfinite(s) or s <= 0.0:
        return np.full(n, 1.0 / n, dtype=float)

    return w / s


def get_next_unit_count(
    n: int,
    growth_min: int,
    growth_ratio: float,
) -> int:
    delta = max(growth_min, int(np.ceil(n * growth_ratio)))
    return n + delta


def rebirth_distribution(
    unit_count: int,
    rng: np.random.Generator,
    noise_scale: float,
) -> np.ndarray:
    base = np.full(unit_count, 1.0 / unit_count, dtype=float)
    noise = rng.normal(loc=0.0, scale=noise_scale, size=unit_count)
    return project_to_simplex(base + noise)


def init_state(config: DynamicsConfig, seed: int = 0) -> SystemState:
    rng = np.random.default_rng(seed)

    base_q = np.full(config.initial_unit_count, 1.0 / config.initial_unit_count, dtype=float)
    noise = rng.normal(loc=0.0, scale=config.noise_scale, size=config.initial_unit_count)
    q0 = project_to_simplex(base_q + noise)

    # 先找初始 dominant unit_id
    dom0 = int(np.argmax(q0))

    units = [
        UnitState(
            unit_id=i,
            current_unit_id=i,
            history_unit_ids=(i,),
            q=float(q0[i]),
            fatigue=0.0,
            alive=True,
            hold_trace=1 if i == dom0 else 0,
            pressure_trace=0,
        )
        for i in range(config.initial_unit_count)
    ]

    memory = MemoryState(
        node_strength=np.zeros(config.initial_unit_count, dtype=float),
        edge_strength=np.zeros((config.initial_unit_count, config.initial_unit_count), dtype=float),
    )

    phase = PhaseState(phi=0.0, cycle_index=0)

    hierarchy = HierarchyState(
        chunk_registry={},
        next_chunk_id=0,
        path_registry={},
        next_path_id=0,
        relation_records=[],
        next_relation_id=0,
        relation_traces=[],
        relation_trace_keys=set(),
    )

    structure_memory = StructureMemoryState(
        short_memory={},
        slow_memory={},
        family_registry={},
        current_cycle_index=0,
    )

    frame_memory = FrameMemoryState()

    semantic_memory = SemanticMemoryState()

    expansion_memory = ExpansionMemoryState()

    feedback_memory = FeedbackMemoryState()

    state = SystemState(
        units=units,
        memory=memory,
        phase=phase,
        hierarchy=hierarchy,
        structure_memory=structure_memory,
        frame_memory=frame_memory,
        semantic_memory=semantic_memory,
        expansion_memory=expansion_memory,
        feedback_memory=feedback_memory,
        step_index=0,
    )

    check_invariants(state, config)
    return state


def init_metrics() -> RunMetrics:
    return RunMetrics(
        collapse_count=0,
        dominant_switch_count=0,
        max_dominance=0.0,
        min_dominance=1.0,
        conservation_error_max=0.0,
        cycle_count=0,
    )


def init_observe_state(st: SystemState) -> ObserveState:
    """由初始 state 自动生成 ObserveState"""
    q0 = extract_q(st.units)
    dom0 = int(np.argmax(q0))
    
    # 初始化高层 dominant 信息
    hierarchy_summary = compute_hierarchy_summary(st.hierarchy)
    top_chunk_id = hierarchy_summary['top_chunk_id']
    top_path_id = hierarchy_summary['top_path_id']
    
    # run_length 初值规则
    current_dominant_chunk_run_length = 1 if top_chunk_id != -1 else 0
    current_dominant_path_run_length = 1 if top_path_id != -1 else 0
    
    # Chunk 层积累读数初值
    current_dominant_chunk_pressure_run_length = 0
    max_dominant_chunk_pressure_run_length = 0
    
    return ObserveState(
        max_dominance=float(np.max(q0)),
        min_dominance=float(np.max(q0)),
        dominant_switch_count=0,
        prev_dom_id=dom0,
        collapse_count=0,
        collapse_steps=[],
        prev_dom_q=float(np.max(q0)),
        prev_gap=float(np.max(q0) - np.min(q0)),
        prev_dom_fatigue=float(st.units[dom0].fatigue),  # N0.2.2
        ring_stage=0,
        ring_count=0,
        last_head_step=None,
        last_collapse_step=None,
        reopen_count=0,
        competition_established=False,
        collapse_established=False,
        replication_established=False,
        stability_established=False,
        uniformity_established=False,
        entropy_trend_established=False,
        collapse_intervals=[],
        head_to_collapse_steps=[],
        collapse_to_reopen_steps=[],
        collapse_dom_drop_values=[],
        collapse_gap_drop_values=[],
        cycle_peak_q_values=[],
        cycle_peak_gap_values=[],
        cycle_peak_fatigue_values=[],
        cycle_entropy_values=[],
        cycle_uniformity_values=[],
        current_cycle_peak_q=float(np.max(q0)),
        current_cycle_peak_gap=float(np.max(q0) - np.min(q0)),
        current_cycle_peak_fatigue=float(st.units[dom0].fatigue),
        unit_count_values=[len(st.units)],
        mean_q_values=[1.0 / len(st.units)],
        cycle_peak_unit_count_values=[],
        handoff_ready_flag=False,
        handoff_score_values=[],
        handoff_reasons=[],
        # N3.2.2b 高层主导跟踪初始化
        prev_dominant_chunk_id=top_chunk_id,
        prev_dominant_path_id=top_path_id,
        dominant_chunk_switch_count=0,
        dominant_path_switch_count=0,
        current_dominant_chunk_run_length=current_dominant_chunk_run_length,
        current_dominant_path_run_length=current_dominant_path_run_length,
        max_dominant_chunk_run_length=current_dominant_chunk_run_length,
        max_dominant_path_run_length=current_dominant_path_run_length,
        # Chunk 层积累读数初始化
        current_dominant_chunk_pressure_run_length=current_dominant_chunk_pressure_run_length,
        max_dominant_chunk_pressure_run_length=max_dominant_chunk_pressure_run_length,
        # N0.2.2 Unit 层最小闭环读数初始化
        current_dominant_unit_run_length=1,  # step=0 时 dominant unit 已存在
        max_dominant_unit_run_length=1,
        unit_hold_lengths_before_collapse=[],
        current_dominant_unit_fatigue_rise_run_length=0,  # step=0 时没有前一步 fatigue 增长关系
        max_dominant_unit_fatigue_rise_run_length=0,
        unit_release_count=0,
        unit_reappearance_count=0,
    )


def update_observe_state(
    obs: ObserveState,
    st: SystemState,
    cfg: DynamicsConfig,
    collapse_event: Optional[CollapseEvent],
) -> Tuple[ObserveState, bool, Optional[str], Optional[str]]:
    """
    观测状态更新：收口所有观测变量的更新逻辑。
    
    Returns:
        obs: 更新后的观察状态
        should_print: 是否需要打印当前步信息
        collapse_line: collapse 事件打印文本，无事件时为 None
        reopen_line: reopen 事件打印文本，无事件时为 None
    """
    q = extract_q(st.units)
    dom_id = int(np.argmax(q))
    step = st.step_index

    unit_count = len(st.units)
    mean_q = 1.0 / unit_count

    obs.unit_count_values.append(unit_count)
    obs.mean_q_values.append(mean_q)

    dom_q = float(np.max(q))
    min_q = float(np.min(q))
    gap = dom_q - min_q
    dom_fatigue = float(st.units[dom_id].fatigue)

    # N0.2.2: 保存旧的 dominant unit_id、fatigue 和 run_length 用于计算
    old_dom_id = obs.prev_dom_id
    old_dom_fatigue = obs.prev_dom_fatigue
    old_dominant_unit_run_length = obs.current_dominant_unit_run_length

    if dom_id != obs.prev_dom_id:
        obs.dominant_switch_count += 1
        obs.prev_dom_id = dom_id

    if dom_q > obs.max_dominance:
        obs.max_dominance = dom_q

    if dom_q < obs.min_dominance:
        obs.min_dominance = dom_q

    if dom_q > obs.current_cycle_peak_q:
        obs.current_cycle_peak_q = dom_q

    if gap > obs.current_cycle_peak_gap:
        obs.current_cycle_peak_gap = gap

    if dom_fatigue > obs.current_cycle_peak_fatigue:
        obs.current_cycle_peak_fatigue = dom_fatigue

    form_excess = dom_q - mean_q

    gap_rising = gap > obs.prev_gap
    dom_rising = dom_q > obs.prev_dom_q
    head_formed = form_excess > 0.10 * mean_q

    if gap_rising and dom_rising:
        obs.competition_established = True

    if obs.ring_stage == 0 and gap_rising:
        obs.ring_stage = 1

    elif obs.ring_stage == 1 and head_formed:
        obs.ring_stage = 2
        if obs.last_head_step is None:
            obs.last_head_step = step

    collapse_line: Optional[str] = None
    reopen_line: Optional[str] = None
    
    # N0.2.2: 初始化 reopen 触发标记
    reopen_triggered = False

    if collapse_event is not None:
        obs.collapse_count += 1
        obs.collapse_steps.append(collapse_event.step_index)

        if len(obs.collapse_steps) >= 2:
            obs.collapse_intervals.append(obs.collapse_steps[-1] - obs.collapse_steps[-2])

        obs.cycle_peak_q_values.append(obs.current_cycle_peak_q)
        obs.cycle_peak_gap_values.append(obs.current_cycle_peak_gap)
        obs.cycle_peak_fatigue_values.append(obs.current_cycle_peak_fatigue)
        obs.cycle_peak_unit_count_values.append(unit_count)

        q_now = extract_q(st.units)
        obs.cycle_entropy_values.append(normalized_entropy(q_now))
        obs.cycle_uniformity_values.append(uniformity_score(q_now))

        obs.current_cycle_peak_q = dom_q
        obs.current_cycle_peak_gap = gap
        obs.current_cycle_peak_fatigue = dom_fatigue

        dom_drop = obs.prev_dom_q - dom_q
        gap_drop = obs.prev_gap - gap

        obs.collapse_dom_drop_values.append(dom_drop)
        obs.collapse_gap_drop_values.append(gap_drop)

        if dom_drop > 0.0 and gap_drop > 0.0:
            obs.collapse_established = True

        if obs.last_head_step is not None:
            obs.head_to_collapse_steps.append(step - obs.last_head_step)

        obs.last_collapse_step = step
        obs.ring_stage = 3

        collapse_line = (
            f"COLLAPSE "
            f"step={collapse_event.step_index} "
            f"dom={collapse_event.dominant_unit_id} "
            f"q_before={collapse_event.dominant_q_before:.12f} "
            f"fatigue_before={collapse_event.fatigue_before:.12f} "
            f"dom_drop={dom_drop:.12f} "
            f"gap_drop={gap_drop:.12f}"
        )

    if obs.ring_stage == 3 and gap_rising and dom_rising and head_formed:
        obs.reopen_count += 1
        if obs.last_collapse_step is not None:
            obs.collapse_to_reopen_steps.append(step - obs.last_collapse_step)
        obs.ring_count += 1
        obs.ring_stage = 1
        obs.last_head_step = step
        obs.last_collapse_step = None

        reopen_line = (
            f"REOPEN "
            f"step={step} "
            f"dom={dom_id} "
            f"q={dom_q:.12f} "
            f"gap={gap:.12f}"
        )
        
        # N0.2.2: 标记 reopen 事件已触发
        reopen_triggered = True

    should_print = (
        (step <= 20)
        or (step % 400 == 0)
        or (collapse_event is not None)
    )

    obs.prev_dom_q = dom_q
    obs.prev_gap = gap

    # N0.2.2 Unit 层最小闭环读数更新
    
    # 1. unit 层持有代理读数（current_dominant_unit_run_length）
    #    优先读取当前 dominant unit 的 hold_trace
    dom_unit = st.units[dom_id]
    obs.current_dominant_unit_run_length = dom_unit.hold_trace
    # 维护 max_dominant_unit_run_length
    if obs.current_dominant_unit_run_length > obs.max_dominant_unit_run_length:
        obs.max_dominant_unit_run_length = obs.current_dominant_unit_run_length
    
    # 2. unit 层积累代理读数（fatigue rise run length）
    #    优先读取当前 dominant unit 的 pressure_trace
    obs.current_dominant_unit_fatigue_rise_run_length = dom_unit.pressure_trace
    # 维护 max_dominant_unit_fatigue_rise_run_length
    if obs.current_dominant_unit_fatigue_rise_run_length > obs.max_dominant_unit_fatigue_rise_run_length:
        obs.max_dominant_unit_fatigue_rise_run_length = obs.current_dominant_unit_fatigue_rise_run_length
    
    # 3. unit 层释放读数
    if collapse_event is not None:
        obs.unit_release_count += 1
        # 把旧快照（上一时刻 dominant unit 的持有长度）记入 unit_hold_lengths_before_collapse
        obs.unit_hold_lengths_before_collapse.append(old_dominant_unit_run_length)
    
    # 4. unit 层再出现读数（沿用现有 reopen 口径）
    if reopen_triggered:
        obs.unit_reappearance_count += 1
    
    # N0.2.2: 所有 unit 层闭环读数更新完成后，再更新 prev_dom_fatigue
    obs.prev_dom_fatigue = dom_fatigue

    # N3.2.2b 高层主导跟踪
    obs = update_hierarchy_dominance_tracking(
        obs=obs,
        hierarchy=st.hierarchy,
    )
    
    # N3.3.3 高层 reappearance 追踪
    obs = update_high_level_reappearance_tracking(
        hierarchy=st.hierarchy,
        obs=obs,
        step_index=step,
    )

    return obs, should_print, collapse_line, reopen_line


# ============================================================
# 3. 基础工具
# ============================================================

# Chunk 投影参数
CHUNK_TOP_K = 3
CHUNK_MAX_COUNT = 3
CHUNK_MIN_OCCUPANCY = 0.03

# Path 参数
PATH_MAX_LEN = 4
PATH_DOMINANCE_RUN_CAP = 240
PATH_PRESSURE_GAP_MIN = 0.0010
PATH_RELEASE_HOLD_MIN = 80
PATH_RELEASE_PRESSURE_MIN = 40


def init_hierarchy_config() -> HierarchyConfig:
    return HierarchyConfig(
        chunk_top_k=CHUNK_TOP_K,
        chunk_max_count=CHUNK_MAX_COUNT,
        chunk_min_occupancy=CHUNK_MIN_OCCUPANCY,

        path_max_len=PATH_MAX_LEN,
        path_dominance_run_cap=PATH_DOMINANCE_RUN_CAP,
        path_pressure_gap_min=PATH_PRESSURE_GAP_MIN,
        path_release_hold_min=PATH_RELEASE_HOLD_MIN,
        path_release_pressure_min=PATH_RELEASE_PRESSURE_MIN,

        chunk_segment_size=2,

        max_inactive_chunks=512,
        max_inactive_paths=512,
    )


def compute_registry_size_summary(hierarchy: HierarchyState) -> dict:
    chunk_values = list(hierarchy.chunk_registry.values())
    path_values = list(hierarchy.path_registry.values())

    alive_chunk_count = sum(1 for c in chunk_values if c.alive)
    alive_path_count = sum(1 for p in path_values if p.alive)

    return {
        "chunk_registry_count": len(chunk_values),
        "alive_chunk_count": alive_chunk_count,
        "inactive_chunk_count": len(chunk_values) - alive_chunk_count,
        "path_registry_count": len(path_values),
        "alive_path_count": alive_path_count,
        "inactive_path_count": len(path_values) - alive_path_count,
    }


def prune_inactive_chunks(
    chunk_registry: dict[int, ChunkState],
    max_inactive_chunks: int,
) -> dict[int, ChunkState]:
    alive_items = {
        cid: chunk
        for cid, chunk in chunk_registry.items()
        if chunk.alive
    }

    inactive_items = [
        (cid, chunk)
        for cid, chunk in chunk_registry.items()
        if not chunk.alive
    ]

    if len(inactive_items) <= max_inactive_chunks:
        return dict(chunk_registry)

    # 保留 id 较新的 inactive 主体
    inactive_items = sorted(inactive_items, key=lambda x: x[0], reverse=True)
    kept_inactive = dict(inactive_items[:max_inactive_chunks])

    merged = {}
    merged.update(kept_inactive)
    merged.update(alive_items)
    return merged


def prune_inactive_paths(
    path_registry: dict[int, PathState],
    max_inactive_paths: int,
) -> dict[int, PathState]:
    alive_items = {
        pid: path
        for pid, path in path_registry.items()
        if path.alive
    }

    inactive_items = [
        (pid, path)
        for pid, path in path_registry.items()
        if not path.alive
    ]

    if len(inactive_items) <= max_inactive_paths:
        return dict(path_registry)

    # 保留 id 较新的 inactive 主体
    inactive_items = sorted(inactive_items, key=lambda x: x[0], reverse=True)
    kept_inactive = dict(inactive_items[:max_inactive_paths])

    merged = {}
    merged.update(kept_inactive)
    merged.update(alive_items)
    return merged


def prune_inactive_registries(
    hierarchy: HierarchyState,
    cfg: HierarchyConfig,
) -> HierarchyState:
    pruned_chunk_registry = prune_inactive_chunks(
        chunk_registry=hierarchy.chunk_registry,
        max_inactive_chunks=cfg.max_inactive_chunks,
    )

    pruned_path_registry = prune_inactive_paths(
        path_registry=hierarchy.path_registry,
        max_inactive_paths=cfg.max_inactive_paths,
    )

    return HierarchyState(
        chunk_registry=pruned_chunk_registry,
        next_chunk_id=hierarchy.next_chunk_id,
        path_registry=pruned_path_registry,
        next_path_id=hierarchy.next_path_id,
        relation_records=hierarchy.relation_records,
        next_relation_id=hierarchy.next_relation_id,
        relation_traces=hierarchy.relation_traces,
        relation_trace_keys=hierarchy.relation_trace_keys,
    )


def relation_trace_key(
    relation_type: str,
    source_layer: str,
    target_layer: str,
    source_id: int,
    target_id: int,
) -> Tuple[str, str, str, int, int]:
    return (relation_type, source_layer, target_layer, source_id, target_id)


def build_relation_trace_key_set(
    relation_traces: List[RelationTraceState],
) -> set:
    return {
        relation_trace_key(
            t.relation_type,
            t.source_layer,
            t.target_layer,
            t.source_id,
            t.target_id,
        )
        for t in relation_traces
    }


def append_relation_trace_if_missing(
    relation_traces: List[RelationTraceState],
    trace_key_set: set,
    trace: RelationTraceState,
) -> None:
    key = relation_trace_key(
        trace.relation_type,
        trace.source_layer,
        trace.target_layer,
        trace.source_id,
        trace.target_id,
    )
    if key not in trace_key_set:
        relation_traces.append(trace)
        trace_key_set.add(key)


def has_matching_relation_trace(
    trace_key_set: set,
    relation_type: str,
    source_layer: str,
    target_layer: str,
    source_id: int,
    target_id: int,
) -> bool:
    """
    检查是否存在匹配的 relation trace。
    
    规则：
    - 只检查是否存在匹配的 key（O(1) 查询）
    - 命中即返回 True，否则返回 False
    
    说明：
    - 这只是“重现识别”，不是“trace 反向控制生成”
    - trace 只做识别，不做控制
    """
    key = relation_trace_key(
        relation_type,
        source_layer,
        target_layer,
        source_id,
        target_id,
    )
    return key in trace_key_set


def extract_q(units: List[UnitState]) -> np.ndarray:
    return np.array([u.q for u in units], dtype=float)


def extract_fatigue(units: List[UnitState]) -> np.ndarray:
    return np.array([u.fatigue for u in units], dtype=float)


def rebuild_units(
    old_units: List[UnitState],
    new_q: np.ndarray,
    new_fatigue: np.ndarray,
    new_hold_traces: Optional[List[int]] = None,
    new_pressure_traces: Optional[List[int]] = None,
) -> List[UnitState]:
    if len(old_units) != len(new_q) or len(old_units) != len(new_fatigue):
        raise ValueError("rebuild_units length mismatch.")

    new_units: List[UnitState] = []
    for i, old in enumerate(old_units):
        hold_trace = new_hold_traces[i] if new_hold_traces is not None else old.hold_trace
        pressure_trace = new_pressure_traces[i] if new_pressure_traces is not None else old.pressure_trace
        new_units.append(
            UnitState(
                unit_id=old.unit_id,
                current_unit_id=old.current_unit_id,
                history_unit_ids=old.history_unit_ids,
                q=float(new_q[i]),
                fatigue=float(new_fatigue[i]),
                alive=True,
                hold_trace=hold_trace,
                pressure_trace=pressure_trace,
            )
        )
    return new_units


def dominant_unit_id(units: List[UnitState]) -> int:
    q = extract_q(units)
    return int(np.argmax(q))


def build_chunk_candidates_from_units(
    units: List[UnitState],
    cfg: HierarchyConfig,
) -> List[Tuple[Tuple[int, ...], float]]:
    """
    从当前 units 中构造“多个 chunk 候选”。
        
    规则：
    A. 先按 q 从高到低排序所有 units
    B. 不再只取一个 top_k chunk
    C. 改成顺序切段生成多个 chunk 候选：
       - 先从排序后的 units 里按顺序取 2 个 unit 组成一个 chunk
       - 再往后取 2 个 unit 组成下一个 chunk
       - 依次类推
    D. 每个 chunk 候选的：
       - current_unit_ids = 该段 unit_id tuple
       - occupancy = 该段所有 unit 的 q 之和
    E. occupancy < min_occupancy 的候选丢弃
    F. 最多保留 max_count 个 chunk 候选
    G. 当前版本固定 allow_overlap=False
       一个 unit 只属于一个 chunk 候选
        
    返回值：
    - 一个列表
    - 每个元素为：(current_unit_ids: Tuple[int, ...], occupancy: float)
    """
    # A. 按 q 从高到低排序
    sorted_units = sorted(units, key=lambda u: u.q, reverse=True)
    
    candidates: List[Tuple[Tuple[int, ...], float]] = []
    segment_size = cfg.chunk_segment_size
    
    # C. 顺序切段生成多个 chunk 候选
    for i in range(0, len(sorted_units), segment_size):
        # 如果已经达到最大数量，停止
        if len(candidates) >= cfg.chunk_max_count:
            break
        
        # 取一段 units
        segment_units = sorted_units[i:i + segment_size]
        
        # 如果不足 segment_size 个 unit，跳过（不处理尾部不完整段）
        if len(segment_units) < segment_size:
            break
        
        # D. 构造 chunk 候选
        current_unit_ids = tuple(u.unit_id for u in segment_units)
        occupancy = sum(u.q for u in segment_units)
        
        # E. occupancy < min_occupancy 的候选丢弃
        if occupancy < cfg.chunk_min_occupancy:
            continue
        
        candidates.append((current_unit_ids, float(occupancy)))
    
    return candidates


def update_chunk_registry(
    hierarchy: HierarchyState,
    units: List[UnitState],
    cfg: HierarchyConfig,
) -> HierarchyState:
    """
    把当前 step 投影出的多个 chunk 写入 / 更新到 registry。
    
    Identity 规则（chunk 层）：
    
    A. 获取本步 chunk candidates
    B. 复制旧 chunk_registry，默认所有旧 chunk alive=False（失活保留）
    C. 对每个 candidate 进行 identity 匹配：
       
       【命中条件】
       - current_unit_ids exact match + old chunk alive=True
       
       【复用行为】（满足命中条件时）
       - 复用 chunk_id（不新建）
       - current_unit_ids 更新为本步命中的 candidate_current_unit_ids
       - history_unit_ids：最小痕迹更新规则
         * 若 candidate_current_unit_ids 与 old_chunk.current_unit_ids 完全相同：
           history_unit_ids 保持旧值不变
         * （当前版本由于命中条件本身就是 exact match，所以实际保持旧值）
       - occupancy 更新
       - age += 1
       - alive=True
       - 生成一条 continuation relation
       
       【新建行为】（不满足命中条件时）
       - 新主体获得新的 chunk_id
       - current_unit_ids = candidate_current_unit_ids
       - history_unit_ids = candidate_current_unit_ids（新主体的初始痕迹，不是完整历史系统）
       - age = 0
       - alive=True
       
       【失活行为】（本步未命中的旧 chunk）
       - 只是 inactive / alive=False（inactive record）
       - 不是删除
       - registry 保留其历史主体记录
       - 注意：保留 registry 记录，不等于这些记录自动变成后续主体的 history trace
    
    D. 本步未命中的旧 chunk：保持 alive=False，不删除
    
    说明：
    - 这一版允许多个 alive chunk 同时存在
    - 但 identity 连续性规则保持不变：同一周期内，同一 current_unit_ids 命中，就复用同一个 chunk_id
    """
    # A. 获取本步 chunk candidates
    candidates = build_chunk_candidates_from_units(units, cfg)
    
    # 复制旧 relation_records（不做批量失活）
    new_relation_records: List[RelationState] = list(hierarchy.relation_records)
    old_next_relation_id = hierarchy.next_relation_id
    
    # B. 复制旧 chunk_registry，默认所有旧 chunk alive=False（失活保留）
    new_registry: dict[int, ChunkState] = {}
    for cid, chunk in hierarchy.chunk_registry.items():
        new_registry[cid] = ChunkState(
            chunk_id=chunk.chunk_id,
            current_unit_ids=chunk.current_unit_ids,
            history_unit_ids=chunk.history_unit_ids,
            occupancy=chunk.occupancy,
            age=chunk.age,
            alive=False,
            hold_trace=chunk.hold_trace,
            pressure_trace=chunk.pressure_trace,
        )
    
    # C. 对每个 candidate 进行 identity 匹配
    for candidate_current_unit_ids, candidate_occupancy in candidates:
        # 【命中条件】current_unit_ids exact match + old chunk alive=True
        matched_chunk_id: Optional[int] = None
        for cid, chunk in hierarchy.chunk_registry.items():
            if chunk.current_unit_ids == candidate_current_unit_ids and chunk.alive:
                matched_chunk_id = cid
                break
        
        if matched_chunk_id is not None:
            # 【复用行为】满足命中条件时
            old_chunk = new_registry[matched_chunk_id]
            # 计算 pressure_trace：若 occupancy 增长则 +1，否则保持
            new_pressure_trace = (
                old_chunk.pressure_trace + 1
                if candidate_occupancy > old_chunk.occupancy
                else old_chunk.pressure_trace
            )
            new_registry[matched_chunk_id] = ChunkState(
                chunk_id=old_chunk.chunk_id,
                current_unit_ids=candidate_current_unit_ids,
                history_unit_ids=old_chunk.history_unit_ids,
                occupancy=candidate_occupancy,
                age=old_chunk.age + 1,
                alive=True,
                hold_trace=old_chunk.hold_trace + 1,
                pressure_trace=new_pressure_trace,
            )
            # 检查是否存在匹配的 relation trace
            regrouped = has_matching_relation_trace(
                hierarchy.relation_trace_keys,
                "continuation",
                "chunk",
                "chunk",
                old_chunk.chunk_id,
                old_chunk.chunk_id,
            )
            # 生成 continuation relation（active=True）
            new_relation_records.append(RelationState(
                relation_id=old_next_relation_id,
                relation_type="continuation",
                source_id=old_chunk.chunk_id,
                target_id=old_chunk.chunk_id,
                source_layer="chunk",
                target_layer="chunk",
                relation_trace=(old_chunk.chunk_id,),
                active=True,
                regrouped_from_trace=regrouped,
                pressure_trace=1 if regrouped else 0,
            ))
            old_next_relation_id += 1
        else:
            # 【新建行为】不满足命中条件时
            new_chunk = ChunkState(
                chunk_id=hierarchy.next_chunk_id,
                current_unit_ids=candidate_current_unit_ids,
                history_unit_ids=candidate_current_unit_ids,
                occupancy=candidate_occupancy,
                age=0,
                alive=True,
                hold_trace=1,
                pressure_trace=0,
            )
            new_registry[hierarchy.next_chunk_id] = new_chunk
            hierarchy.next_chunk_id += 1
    
    return HierarchyState(
        chunk_registry=new_registry,
        next_chunk_id=hierarchy.next_chunk_id,
        path_registry=hierarchy.path_registry,
        next_path_id=hierarchy.next_path_id,
        relation_records=new_relation_records,
        next_relation_id=old_next_relation_id,
        relation_traces=hierarchy.relation_traces,
        relation_trace_keys=hierarchy.relation_trace_keys,
    )


def get_chunk_occupancy(
    hierarchy: HierarchyState,
    chunk_id: int,
) -> float:
    """
    根据 chunk_id 从 hierarchy.chunk_registry 中读取 occupancy。
    
    规则：
    - 若 chunk_id 存在，返回对应 occupancy
    - 若不存在，返回 0.0
    """
    if chunk_id in hierarchy.chunk_registry:
        return hierarchy.chunk_registry[chunk_id].occupancy
    return 0.0


def get_alive_chunk_ids(hierarchy: HierarchyState) -> List[int]:
    """
    从当前 hierarchy 中取出本步所有 alive chunk_id。
    
    规则：
    - 收集所有 alive=True 的 chunk_id
    - 按 chunk_id 从小到大返回
    - 如果没有，返回空列表
    """
    alive_chunk_ids = [
        chunk.chunk_id for chunk in hierarchy.chunk_registry.values()
        if chunk.alive
    ]
    
    # 按 chunk_id 从小到大返回
    return sorted(alive_chunk_ids)


def build_alive_path_index(
    path_registry: dict[int, PathState],
) -> dict[int, List[Tuple[int, PathState]]]:
    """
    构建索引：
    chunk_id -> [(path_id, path), ...]
    
    只包含 alive=True 的 path
    """
    index: dict[int, List[Tuple[int, PathState]]] = {}

    for pid, path in path_registry.items():
        if not path.alive:
            continue

        cid = path.current_chunk_id
        if cid not in index:
            index[cid] = []
        index[cid].append((pid, path))

    return index


def update_path_registry(
    hierarchy: HierarchyState,
    cfg: HierarchyConfig,
) -> HierarchyState:
    """
    更新 path registry，将当前 step 的多个 alive chunk 映射到高层主体（path）。
    
    Identity 规则（path 层）：
    
    A. 获取 current_chunk_ids = get_alive_chunk_ids(hierarchy)
    B. 如果 current_chunk_ids 为空：
       - 所有旧 path alive=False（失活保留）
       - 返回
    C. 复制旧 path_registry，默认所有旧 path alive=False（失活保留）
    D. 对 current_chunk_ids 逐个处理：
       
       【连续延续条件】
       只有同时满足以下三条，才视为同一 path 连续：
       - old path alive=True
       - current_chunk_id 相同
       - age < PATH_DOMINANCE_RUN_CAP
       
       【新主体生成条件】
       只要不满足连续延续条件，就不是旧主体继续，而是新 path 主体生成。
       - 新主体可以继承 source_path 的历史痕迹（history trace）
       - 但继承历史痕迹 != 继承主体身份
       - 即使它会继承 source_path 的有限 history_chunk_ids，
         也仍然是新 path_id，不是旧 path 变形延续
       - 新主体可以带历史，但带历史不等于旧主体续存。
       
       【失活保留】
       本步未命中的旧 path，只标记 alive=False（inactive record），不删除，不回收 id。
       Registry 保留其历史主体记录。
       注意：保留 registry 记录，不等于这些记录自动变成后续主体的 history trace。
    
    E. 同一个旧 path 在同一步只允许被一个 current_chunk_id 命中一次
       - 使用 used_path_ids 集合跟踪
    
    F. 未命中的旧 path：保持 alive=False，不删除
    """
    # A. 获取当前所有 alive chunk_ids
    current_chunk_ids = get_alive_chunk_ids(hierarchy)
    
    # 构建 alive path 索引
    alive_path_index = build_alive_path_index(hierarchy.path_registry)
    
    # 复制旧 relation_records（不做批量失活）
    new_relation_records: List[RelationState] = list(hierarchy.relation_records)
    old_next_relation_id = hierarchy.next_relation_id
    
    if not current_chunk_ids:
        # B. 没有 alive chunk，所有 path 标记为 alive=False
        new_path_registry: dict[int, PathState] = {}
        for pid, path in hierarchy.path_registry.items():
            new_path_registry[pid] = PathState(
                path_id=path.path_id,
                current_chunk_id=path.current_chunk_id,
                history_chunk_ids=path.history_chunk_ids,
                occupancy=path.occupancy,  # 保留原值
                age=path.age,
                alive=False,
                hold_count=path.hold_count,  # 保留原值
                pressure_count=path.pressure_count,  # 保留原值
            )
        
        return HierarchyState(
            chunk_registry=hierarchy.chunk_registry,
            next_chunk_id=hierarchy.next_chunk_id,
            path_registry=new_path_registry,
            next_path_id=hierarchy.next_path_id,
            relation_records=new_relation_records,
            next_relation_id=old_next_relation_id,
            relation_traces=hierarchy.relation_traces,
            relation_trace_keys=hierarchy.relation_trace_keys,
        )
    
    # C. 复制旧 path_registry，默认所有旧 path alive=False
    new_path_registry = {}
    for pid, path in hierarchy.path_registry.items():
        new_path_registry[pid] = PathState(
            path_id=path.path_id,
            current_chunk_id=path.current_chunk_id,
            history_chunk_ids=path.history_chunk_ids,
            occupancy=path.occupancy,  # 保留原值
            age=path.age,
            alive=False,
            hold_count=path.hold_count,  # 保留原值
            pressure_count=path.pressure_count,  # 保留原值
        )
    
    # E. 跟踪本步已使用的 path_ids
    used_path_ids: set[int] = set()
    
    # 构建所有 alive paths 列表（避免重复扫描）
    all_alive_paths = [
        (pid, path)
        for pid, path in hierarchy.path_registry.items()
        if path.alive and pid not in used_path_ids
    ]
    
    # D. 对 current_chunk_ids 逐个处理
    for current_chunk_id in current_chunk_ids:
        # 【连续延续条件】检查是否满足同一 path 连续（使用索引）
        same_chunk_continuation_paths = [
            (pid, path)
            for (pid, path) in alive_path_index.get(current_chunk_id, [])
            if pid not in used_path_ids
        ]
        
        if same_chunk_continuation_paths:
            # 找到同 chunk 连续命中的 path，选 age 最大的
            best_pid, best_path = max(same_chunk_continuation_paths, key=lambda x: x[1].age)
            
            # N3.2.3: 增加最长连续占据上限检查
            if best_path.age < cfg.path_dominance_run_cap:
                # 满足连续延续条件：复用原 path_id（continuation）
                new_path_registry[best_pid] = PathState(
                    path_id=best_path.path_id,
                    current_chunk_id=current_chunk_id,  # 当前主体锚点
                    history_chunk_ids=best_path.history_chunk_ids,  # 历史保持不变
                    occupancy=get_chunk_occupancy(hierarchy, current_chunk_id),  # 更新为当前 chunk 的 occupancy
                    age=best_path.age + 1,
                    alive=True,
                    hold_count=best_path.hold_count,  # 原值保留，由 update_high_level_holder_counts 统一更新
                    pressure_count=best_path.pressure_count,  # 原值保留，由 update_high_level_holder_counts 统一更新
                )
                used_path_ids.add(best_pid)
                # 检查是否存在匹配的 relation trace
                regrouped = has_matching_relation_trace(
                    hierarchy.relation_trace_keys,
                    "continuation",
                    "path",
                    "path",
                    best_path.path_id,
                    best_path.path_id,
                )
                # 生成 continuation relation（active=True）
                new_relation_records.append(RelationState(
                    relation_id=old_next_relation_id,
                    relation_type="continuation",
                    source_id=best_path.path_id,
                    target_id=best_path.path_id,
                    source_layer="path",
                    target_layer="path",
                    relation_trace=(best_path.path_id,),
                    active=True,
                    regrouped_from_trace=regrouped,
                    pressure_trace=1 if regrouped else 0,
                ))
                old_next_relation_id += 1
                continue
            # 若达到上限，不走连续延续，落入新主体生成
        
        # 【新主体生成条件】不满足连续延续条件，生成新 path 主体
        # A. 先找可作为“历史来源”的 source_paths（用于继承历史痕迹）
        source_paths = [
            (pid, path)
            for (pid, path) in all_alive_paths
            if pid not in used_path_ids
        ]
        
        if source_paths:
            # B. 从中选 age 最大的一条 source_path
            _, source_path = max(source_paths, key=lambda x: x[1].age)
            
            # 取它的 history_chunk_ids 尾部最多 path_max_len - 1 个
            if cfg.path_max_len > 1:
                source_tail = source_path.history_chunk_ids[-(cfg.path_max_len - 1):]
            else:
                source_tail = ()
            
            new_history = source_tail + (current_chunk_id,)
            
            # 新建 path 主体（新 path_id，不是旧 path 变形）
            # 新主体继承历史痕迹，但带历史 != 主体连续
            new_path = PathState(
                path_id=hierarchy.next_path_id,
                current_chunk_id=current_chunk_id,
                history_chunk_ids=new_history,
                occupancy=get_chunk_occupancy(hierarchy, current_chunk_id),
                age=0,
                alive=True,
                hold_count=0,  # 新建 path，计数器归零
                pressure_count=0,  # 新建 path，计数器归零
            )
        else:
            # C. 若 source_paths 为空，直接新建
            new_path = PathState(
                path_id=hierarchy.next_path_id,
                current_chunk_id=current_chunk_id,
                history_chunk_ids=(current_chunk_id,),
                occupancy=get_chunk_occupancy(hierarchy, current_chunk_id),
                age=0,
                alive=True,
                hold_count=0,  # 新建 path，计数器归零
                pressure_count=0,  # 新建 path，计数器归零
            )
        
        # D. 注册新 path 主体
        new_path_registry[hierarchy.next_path_id] = new_path
        hierarchy.next_path_id += 1
    
    return HierarchyState(
        chunk_registry=hierarchy.chunk_registry,
        next_chunk_id=hierarchy.next_chunk_id,
        path_registry=new_path_registry,
        next_path_id=hierarchy.next_path_id,
        relation_records=new_relation_records,
        next_relation_id=old_next_relation_id,
        relation_traces=hierarchy.relation_traces,
        relation_trace_keys=hierarchy.relation_trace_keys,
    )


# ============================================================
# 4. N1.0 空壳动力学函数
# ============================================================

# 职责：负责在守恒约束下给出增差异竞争势
def compute_competitive_forces(
    units: List[UnitState],
    memory: MemoryState,
    phase: PhaseState,
    config: DynamicsConfig,
    rng: np.random.Generator,
) -> np.ndarray:
    q = extract_q(units)
    fatigue = extract_fatigue(units)

    mean_q = float(np.mean(q))
    centered_q = q - mean_q

    noise = rng.normal(
        loc=0.0,
        scale=config.noise_scale,
        size=len(units),
    )

    COMPETE_GAIN = 3.0
    FATIGUE_GAIN = 1.0

    fatigue_penalty = FATIGUE_GAIN * (fatigue ** 2)

    forces = COMPETE_GAIN * centered_q - fatigue_penalty + noise
    return forces.astype(float)


# Unit 层闭环映射 (N0.2.1)：
#
# A. 持有（hold）- competitive_update(...)
#    - 高 q 主体持续占优，体现为主导 unit 对当前竞争位置的持续占据
#    - 当前 unit 层的“持有”是行为态，不是显式计数字段
#    - 它通过 q 值的动态演化隐式表达 dominant occupation
#
# B. 积累（accumulation）- update_fatigue(...)
#    - fatigue 是 unit 层的慢变量积累（slow variable accumulation）
#    - fatigue 不应再只被解释成普通惩罚项
#    - 它应明确解释为：主体长期持有后积累出来的释放压力
#
# C. 释放（release）- check_collapse(...)
#    - collapse 是 unit 层的释放事件
#    - 不是单纯“失败”，而是“高占据 + 高积累”达到阈值后的释放
#    - release = high dominant occupation + high accumulation -> threshold reached
#
# D. 再出现（reappearance）- rebuild_units_after_collapse_rebirth(...)
#    - rebirth 是 unit 层的再出现
#    - 但这里的再出现不是“原主体回来”
#    - 而是：collapse 后新一批可竞争 units 重建并重新进入竞争场
#    - 更像竞争场重开，不是单主体返回
#


def competitive_update(
    units: List[UnitState],
    forces: np.ndarray,
    config: DynamicsConfig,
) -> np.ndarray:
    """
    Unit 层持有（hold）机制：
    
    - 高 q 主体通过 competitive forces 持续占优
    - 体现为主导 unit 对当前竞争位置的持续占据（dominant occupation）
    - 这是隐式行为态，不是显式计数字段
    """
    q = extract_q(units)

    mean_force = float(np.mean(forces))
    new_q = q + config.dt * q * (forces - mean_force)

    return project_to_simplex(new_q)


# 职责：负责慢变量反压，不直接定义 collapse
def update_fatigue(
    units: List[UnitState],
    new_q: np.ndarray,
    config: DynamicsConfig,
) -> np.ndarray:
    """
    Unit 层积累（accumulation）机制：
    
    - fatigue 是 unit 层的慢变量积累（slow variable accumulation）
    - fatigue 不应再只被解释成普通惩罚项
    - 它应明确解释为：主体长期持有后积累出来的释放压力
    - fatigue 与 path 层的 pressure_count 属于同类慢变量，只是层级不同
    """
    old_fatigue = extract_fatigue(units)

    q_arr = np.asarray(new_q, dtype=float)
    mean_q = 1.0 / len(units)
    dominance_excess = np.maximum(q_arr - mean_q, 0.0)
    fatigue_drive = (dominance_excess / mean_q) ** 3

    new_fatigue = (
        old_fatigue
        + config.fatigue_rise * fatigue_drive
        - config.fatigue_decay * old_fatigue
    )

    return np.clip(new_fatigue, 0.0, 1.0).astype(float)


def update_phase(
    phase: PhaseState,
    q: np.ndarray,
    fatigue: np.ndarray,
    config: DynamicsConfig,
) -> PhaseState:
    _ = (q, fatigue)
    phi = phase.phi + config.phase_speed
    cycle_index = phase.cycle_index

    if phi >= config.phase_max:
        span = config.phase_max - config.phase_min
        if span <= 0:
            raise ValueError("Invalid phase range in config.")
        phi = config.phase_min + (phi - config.phase_min) % span
        cycle_index += 1

    return PhaseState(
        phi=float(phi),
        cycle_index=cycle_index,
    )


# 职责：负责 collapse 触发判定，不负责减差异本身
def check_collapse(
    q: np.ndarray,
    fatigue: np.ndarray,
    phase: PhaseState,
    config: DynamicsConfig,
) -> Tuple[bool, int]:
    """
    Unit 层释放（release）机制：
    
    - collapse 是 unit 层的释放事件
    - 不是单纯“失败”，而是“高占据 + 高积累”达到阈值后的释放
    - release = high dominant occupation (dom_q) + high accumulation (dom_fatigue) -> threshold reached
    - 这是主体长期持有后积累出来的压力达到临界点的自然结果
    """
    dom_id = int(np.argmax(q))
    dom_q = float(q[dom_id])
    dom_fatigue = float(fatigue[dom_id])

    collapse_flag = (
        dom_q >= config.collapse_q_threshold
        and dom_fatigue >= config.collapse_fatigue_threshold
    )

    return collapse_flag, (dom_id if collapse_flag else -1)


def update_unit_pressure_trace(
    old_units: List[UnitState],
    new_q: np.ndarray,
    new_fatigue: np.ndarray,
) -> List[int]:
    """
    Unit 层积累（accumulation）最小机制挂点：
    
    - pressure_trace 表示当前 dominant unit 的疲劳积累连续痕迹
    - 它不是完整压力状态机
    - 它只是 unit 层"积累"进入状态语义的最小挂点
    
    规则：
    A. 先找 old_dom_id 和 new_dom_id
    B. 对每个 unit：
       - 如果 unit_id == new_dom_id：
           - 若 new_dom_id == old_dom_id：
               - 若 new_fatigue[new_dom_id] > old_fatigue：
                   new_pressure_trace = old.pressure_trace + 1
               - 否则：
                   new_pressure_trace = old.pressure_trace
           - 否则（dominant 切换）：
               new_pressure_trace = 1 if new_fatigue[new_dom_id] > old_fatigue else 0
       - 其他 unit：
           new_pressure_trace = 0
    C. 只对当前 dominant unit 保留 pressure_trace
    D. 非 dominant 全部归零
    E. 这是最小积累挂点，不做分布式积累表达
    """
    old_q = extract_q(old_units)
    old_dom_id = int(np.argmax(old_q))
    new_dom_id = int(np.argmax(new_q))
    
    new_pressure_traces: List[int] = []
    for unit in old_units:
        if unit.unit_id == new_dom_id:
            if new_dom_id == old_dom_id:
                # dominant unit 未切换
                if new_fatigue[new_dom_id] > unit.fatigue:
                    new_pressure_traces.append(unit.pressure_trace + 1)
                else:
                    new_pressure_traces.append(unit.pressure_trace)
            else:
                # dominant unit 切换，新 dominant 根据 fatigue 增长初始化
                if new_fatigue[new_dom_id] > unit.fatigue:
                    new_pressure_traces.append(1)
                else:
                    new_pressure_traces.append(0)
        else:
            new_pressure_traces.append(0)
    
    return new_pressure_traces


def update_unit_hold_trace(
    old_units: List[UnitState],
    new_q: np.ndarray,
) -> List[int]:
    """
    Unit 层持有（hold）最小机制挂点：
    
    - hold_trace 表示当前 unit 作为 dominant subject 的连续持有痕迹
    - 它不是完整 hold_count 状态机
    - 它不是全局竞争控制器
    - 它只是 unit 层"持有"进入状态语义的最小挂点
    
    规则：
    A. 先找 old_dom_id 和 new_dom_id
    B. 对每个 unit：
       - 如果 unit_id == new_dom_id：
           - 若 new_dom_id == old_dom_id：
               new_hold_trace = old_hold_trace + 1
           - 否则：
               new_hold_trace = 1
       - 其他 unit：
           new_hold_trace = 0
    C. 只对当前 dominant unit 保留 hold_trace
    D. 非 dominant 全部归零
    E. 这是最小持有挂点，不做分布式持有表达
    """
    old_q = extract_q(old_units)
    old_dom_id = int(np.argmax(old_q))
    new_dom_id = int(np.argmax(new_q))
    
    new_hold_traces: List[int] = []
    for unit in old_units:
        if unit.unit_id == new_dom_id:
            if new_dom_id == old_dom_id:
                new_hold_traces.append(unit.hold_trace + 1)
            else:
                new_hold_traces.append(1)
        else:
            new_hold_traces.append(0)
    
    return new_hold_traces


# Collapse Identity 边界说明：
# - collapse rebirth 会重置 unit identity
# - 新 units 不继承旧 unit 主体连续性
# - 每个新 unit 获得新的 unit_id，current_unit_id = unit_id，history_unit_ids = (unit_id,)
def rebuild_units_after_collapse_rebirth(
    config: DynamicsConfig,
    old_units: List[UnitState],
    rng: np.random.Generator,
) -> List[UnitState]:
    """
    Unit 层再出现（reappearance）机制：
    
    - rebirth 是 unit 层的再出现
    - 但这里的再出现不是"原主体回来"
    - 而是：collapse 后新一批可竞争 units 重建并重新进入竞争场
    - 更像竞争场重开，不是单主体返回
    - 这是释放后的新一轮竞争开始，不是旧主体的复活
    """
    old_count = len(old_units)
    new_count = get_next_unit_count(
        n=old_count,
        growth_min=config.rebirth_growth_min,
        growth_ratio=config.rebirth_growth_ratio,
    )

    new_q = rebirth_distribution(
        unit_count=new_count,
        rng=rng,
        noise_scale=config.noise_scale,
    )
    new_fatigue = np.zeros(new_count, dtype=float)

    return [
        UnitState(
            unit_id=i,
            current_unit_id=i,
            history_unit_ids=(i,),
            q=float(new_q[i]),
            fatigue=float(new_fatigue[i]),
            alive=True,
            hold_trace=0,
            pressure_trace=0,
        )
        for i in range(new_count)
    ]


def update_memory(
    memory: MemoryState,
    q: np.ndarray,
    phase: PhaseState,
    config: DynamicsConfig,
) -> MemoryState:
    """
    当前版本 memory 不参与更新，直接返回原对象（避免无效复制）
    """
    return memory


# ============================================================
# 5. 不变量检查
# ============================================================

def check_invariants(state: SystemState, config: DynamicsConfig) -> None:
    q = extract_q(state.units)
    fatigue = extract_fatigue(state.units)

    if not np.all(np.isfinite(q)):
        raise RuntimeError("[N1.0] Non-finite q detected.")

    if np.any(q < -config.conservation_tol):
        raise RuntimeError(f"[N1.0] Negative q detected: min={float(np.min(q))}")

    q_sum = float(np.sum(q))
    err = abs(q_sum - 1.0)
    if err > config.conservation_tol:
        raise RuntimeError(f"[N1.0] Conservation violated: sum(q)={q_sum}, err={err}")

    if not np.all(np.isfinite(fatigue)):
        raise RuntimeError("[N1.0] Non-finite fatigue detected.")

    if not np.all(np.isfinite(state.memory.node_strength)):
        raise RuntimeError("[N1.0] Non-finite memory.node_strength detected.")

    if not np.all(np.isfinite(state.memory.edge_strength)):
        raise RuntimeError("[N1.0] Non-finite memory.edge_strength detected.")

    if not math.isfinite(state.phase.phi):
        raise RuntimeError("[N1.0] Non-finite phase.phi detected.")

    if state.phase.phi < config.phase_min - 1e-12 or state.phase.phi > config.phase_max + 1e-12:
        raise RuntimeError(
            f"[N1.0] phase.phi out of range: {state.phase.phi}, "
            f"expected [{config.phase_min}, {config.phase_max}]"
        )

    if state.step_index < 0:
        raise RuntimeError(f"[N1.0] Negative step_index: {state.step_index}")

    unit_ids = [u.unit_id for u in state.units]
    if len(unit_ids) != len(set(unit_ids)):
        raise RuntimeError("[N1.0] Duplicate unit_id detected.")

    if len(state.units) < 1:
        raise RuntimeError(
            f"[N1.0] units list is empty or invalid: len(units)={len(state.units)}"
        )

    if len(state.memory.node_strength) != len(state.units):
        raise RuntimeError(
            f"[N1.0] node_strength length mismatch: "
            f"len(node_strength)={len(state.memory.node_strength)}, "
            f"len(units)={len(state.units)}"
        )

    expected_shape = (len(state.units), len(state.units))
    if state.memory.edge_strength.shape != expected_shape:
        raise RuntimeError(
            f"[N1.0] edge_strength shape mismatch: "
            f"shape={state.memory.edge_strength.shape}, "
            f"expected={expected_shape}"
        )


# ============================================================
# 6. 主循环
# ============================================================

# 职责：负责把竞争、collapse、重置串成单步闭环
def run_step(
    state: SystemState,
    config: DynamicsConfig,
    hierarchy_cfg: HierarchyConfig,
    rng: np.random.Generator,
    obs: ObserveState,
) -> Tuple[SystemState, Optional[CollapseEvent], ObserveState]:
    units = state.units
    memory = state.memory
    phase = state.phase

    forces = compute_competitive_forces(
        units=units,
        memory=memory,
        phase=phase,
        config=config,
        rng=rng,
    )

    new_q = competitive_update(
        units=units,
        forces=forces,
        config=config,
    )

    new_fatigue = update_fatigue(
        units=units,
        new_q=new_q,
        config=config,
    )

    new_phase = update_phase(
        phase=phase,
        q=new_q,
        fatigue=new_fatigue,
        config=config,
    )

    collapse_flag, dom_id = check_collapse(
        q=new_q,
        fatigue=new_fatigue,
        phase=new_phase,
        config=config,
    )

    collapse_event: Optional[CollapseEvent] = None

    if collapse_flag:
        collapse_event = CollapseEvent(
            step_index=state.step_index + 1,
            cycle_index=new_phase.cycle_index,
            dominant_unit_id=dom_id,
            dominant_q_before=float(new_q[dom_id]),
            fatigue_before=float(new_fatigue[dom_id]),
        )

    if collapse_flag:
        new_units = rebuild_units_after_collapse_rebirth(
            config=config,
            old_units=units,
            rng=rng,
        )
        new_q = extract_q(new_units)
        new_fatigue = extract_fatigue(new_units)
        new_memory = MemoryState(
            node_strength=np.zeros(len(new_units), dtype=float),
            edge_strength=np.zeros((len(new_units), len(new_units)), dtype=float),
        )
    else:
        new_memory = update_memory(
            memory=memory,
            q=new_q,
            phase=new_phase,
            config=config,
        )
        new_q = project_to_simplex(new_q)
        
        # 计算 unit hold_trace 和 pressure_trace（基于最终写回 state 的 new_q）
        new_hold_traces = update_unit_hold_trace(
            old_units=units,
            new_q=new_q,
        )
        new_pressure_traces = update_unit_pressure_trace(
            old_units=units,
            new_q=new_q,
            new_fatigue=new_fatigue,
        )
        
        new_units = rebuild_units(
            old_units=units,
            new_q=new_q,
            new_fatigue=new_fatigue,
            new_hold_traces=new_hold_traces,
            new_pressure_traces=new_pressure_traces,
        )

    # 在 unit 主链完成后、调用 update_chunk_registry 之前
    # 先统一做一次 continuation relation 失活并压缩
    
    # A. 遍历旧 hierarchy.relation_records
    # B. continuation relation 压入 relation_traces（无论 active 状态）
    # C. 非 continuation relation 保留在 relation_records
    new_relation_traces: List[RelationTraceState] = list(state.hierarchy.relation_traces)
    kept_relation_records: List[RelationState] = []
    
    trace_key_set = set(state.hierarchy.relation_trace_keys)
    
    for r in state.hierarchy.relation_records:
        if r.relation_type == "continuation":
            # continuation relation：压入 relation_traces，不保留在 relation_records
            append_relation_trace_if_missing(
                relation_traces=new_relation_traces,
                trace_key_set=trace_key_set,
                trace=RelationTraceState(
                    relation_type=r.relation_type,
                    source_id=r.source_id,
                    target_id=r.target_id,
                    source_layer=r.source_layer,
                    target_layer=r.target_layer,
                    relation_trace=r.relation_trace,
                ),
            )
        else:
            # 非 continuation relation：原样保留
            kept_relation_records.append(r)
    
    # 构造 hierarchy_relations_deactivated
    hierarchy_relations_deactivated = HierarchyState(
        chunk_registry=state.hierarchy.chunk_registry,
        next_chunk_id=state.hierarchy.next_chunk_id,
        path_registry=state.hierarchy.path_registry,
        next_path_id=state.hierarchy.next_path_id,
        relation_records=kept_relation_records,
        next_relation_id=state.hierarchy.next_relation_id,
        relation_traces=new_relation_traces,
        relation_trace_keys=trace_key_set,
    )
    
    # 在 unit 主链完成后，先更新 chunk registry，再更新 path registry
    # 更新 chunk registry（使用已失活的 hierarchy）
    new_hierarchy_chunked = update_chunk_registry(
        hierarchy=hierarchy_relations_deactivated,
        units=new_units,
        cfg=hierarchy_cfg,
    )
    
    # 更新 path registry
    new_hierarchy_pathed = update_path_registry(
        hierarchy=new_hierarchy_chunked,
        cfg=hierarchy_cfg,
    )
    
    # 更新 holder 计数
    new_hierarchy_counted = update_high_level_holder_counts(
        hierarchy=new_hierarchy_pathed,
    )
    
    # 应用高层 release
    new_hierarchy, new_obs = apply_high_level_release(
        hierarchy=new_hierarchy_counted,
        step_index=state.step_index + 1,
        obs=obs,
    )
    
    # Prune inactive registries
    new_hierarchy = prune_inactive_registries(
        hierarchy=new_hierarchy,
        cfg=hierarchy_cfg,
    )

    # ============================================================
    # N4.1.2 short_memory 候选收集与真写入
    # ============================================================
    # 先构造当前步临时状态
    current_step_state = SystemState(
        units=new_units,
        memory=new_memory,
        phase=new_phase,
        hierarchy=new_hierarchy,
        structure_memory=state.structure_memory,
        frame_memory=state.frame_memory,
        semantic_memory=state.semantic_memory,
        expansion_memory=state.expansion_memory,
        feedback_memory=state.feedback_memory,
        step_index=state.step_index + 1,
    )

    # N4.4.5：N4 写入链收口
    new_structure_memory = update_structure_memory_chain(
        state=current_step_state,
        obs=new_obs,
        structure_memory=state.structure_memory,
        cycle_index=new_phase.cycle_index,
    )

    # N5.2：frame candidate 收集与 frame_memory 写入
    frame_candidates = collect_frame_candidates(
        state=current_step_state,
        obs=new_obs,
    )
    new_frame_memory = update_frame_memory(
        frame_memory=state.frame_memory,
        candidates=frame_candidates,
        step_index=state.step_index + 1,
    )

    # N5.3.1：本步 trace frame → attractor_prestate activation
    updated_trace_frame_ids = collect_updated_trace_frame_ids(
        frame_candidates=frame_candidates,
        frame_memory=new_frame_memory,
    )
    activation_candidates = collect_frame_prestate_activation_candidates(
        frame_memory=new_frame_memory,
        structure_memory=new_structure_memory,
        frame_ids=updated_trace_frame_ids,
        step_index=state.step_index + 1,
    )
    new_frame_memory = update_frame_prestate_activation(
        frame_memory=new_frame_memory,
        candidates=activation_candidates,
        step_index=state.step_index + 1,
    )

    # N5.4：跨帧 activation flow 记录
    new_frame_memory = update_frame_flow(
        frame_memory=new_frame_memory,
        activation_candidates=activation_candidates,
        step_index=state.step_index + 1,
    )

    # N6.1：semantic binding candidate 收集与写入
    semantic_binding_candidates = collect_semantic_binding_candidates(
        activation_candidates=activation_candidates,
        frame_memory=new_frame_memory,
        step_index=state.step_index + 1,
    )
    new_semantic_memory = update_semantic_binding_registry(
        semantic_memory=state.semantic_memory,
        candidates=semantic_binding_candidates,
        step_index=state.step_index + 1,
    )

    # N6.2：semantic binding 稳定性收口
    new_semantic_memory = update_semantic_binding_stability(
        semantic_memory=new_semantic_memory,
    )

    # N6.3：semantic attractor registry
    semantic_attractor_candidates = collect_semantic_attractor_candidates(
        semantic_memory=new_semantic_memory,
    )
    new_semantic_memory = update_semantic_attractor_registry(
        semantic_memory=new_semantic_memory,
        candidates=semantic_attractor_candidates,
    )

    # N6.4：N7 结构化导出接口
    semantic_export_candidates = collect_semantic_export_candidates(
        semantic_memory=new_semantic_memory,
    )
    new_semantic_memory = update_semantic_export_registry(
        semantic_memory=new_semantic_memory,
        candidates=semantic_export_candidates,
    )

    # N7.2：semantic export -> expansion plan candidate
    base_expansion_plan_candidates = collect_expansion_plan_candidates(
        semantic_memory=new_semantic_memory,
        step_index=state.step_index + 1,
    )

    # N8.8.1：feedback bias -> ExpansionPlanCandidate readiness
    expansion_plan_candidates, _feedback_adjustment_summary = apply_feedback_bias_to_expansion_plan_candidates(
        candidates=base_expansion_plan_candidates,
        expansion_memory=state.expansion_memory,
    )

    # N7.3：ExpansionPlan registry 写入与复现
    new_expansion_memory = update_expansion_plan_registry(
        expansion_memory=state.expansion_memory,
        candidates=expansion_plan_candidates,
        step_index=state.step_index + 1,
    )

    # N7.4：LanguageRenderRequest 接口
    language_render_request_candidates = collect_language_render_request_candidates(
        expansion_memory=new_expansion_memory,
        step_index=state.step_index + 1,
    )
    new_expansion_memory = update_language_render_request_registry(
        expansion_memory=new_expansion_memory,
        candidates=language_render_request_candidates,
        step_index=state.step_index + 1,
    )

    # N7.5：OutputTrace / Feedback Handoff 骨架
    output_trace_candidates = collect_output_trace_candidates(
        expansion_memory=new_expansion_memory,
        step_index=state.step_index + 1,
    )
    new_expansion_memory = update_output_trace_registry(
        expansion_memory=new_expansion_memory,
        candidates=output_trace_candidates,
        step_index=state.step_index + 1,
    )

    # N8.2：OutputTrace -> FeedbackTraceCandidate
    feedback_trace_candidates = collect_feedback_trace_candidates(
        expansion_memory=new_expansion_memory,
        step_index=state.step_index + 1,
    )

    # N8.3：FeedbackTrace registry 写入与复现
    new_feedback_memory = update_feedback_trace_registry(
        feedback_memory=state.feedback_memory,
        candidates=feedback_trace_candidates,
        step_index=state.step_index + 1,
    )

    # N8.4：FeedbackTrace -> FeedbackInfluenceCandidate
    feedback_influence_candidates = collect_feedback_influence_candidates(
        feedback_memory=new_feedback_memory,
        step_index=state.step_index + 1,
    )

    # N8.5：FeedbackInfluence registry 写入与复现
    new_feedback_memory = update_feedback_influence_registry(
        feedback_memory=new_feedback_memory,
        candidates=feedback_influence_candidates,
        step_index=state.step_index + 1,
    )

    # N8.6：feedback influence -> expansion readiness 轻扰动
    new_expansion_memory = update_expansion_readiness_bias_registry(
        expansion_memory=new_expansion_memory,
        feedback_memory=new_feedback_memory,
        step_index=state.step_index + 1,
    )

    # N8.7：feedback bias shadow observation
    new_expansion_memory = update_expansion_readiness_bias_effect_registry(
        expansion_memory=new_expansion_memory,
        step_index=state.step_index + 1,
    )

    new_state = SystemState(
        units=new_units,
        memory=new_memory,
        phase=new_phase,
        hierarchy=new_hierarchy,
        structure_memory=new_structure_memory,
        frame_memory=new_frame_memory,
        semantic_memory=new_semantic_memory,
        expansion_memory=new_expansion_memory,
        feedback_memory=new_feedback_memory,
        step_index=state.step_index + 1,
    )

    check_invariants(new_state, config)

    return new_state, collapse_event, new_obs


def update_metrics(
    metrics: RunMetrics,
    state: SystemState,
    collapse_event: Optional[CollapseEvent],
) -> RunMetrics:
    q = extract_q(state.units)
    dom = float(np.max(q))
    err = abs(float(np.sum(q)) - 1.0)

    return RunMetrics(
        collapse_count=metrics.collapse_count + (1 if collapse_event is not None else 0),
        dominant_switch_count=metrics.dominant_switch_count,
        max_dominance=max(metrics.max_dominance, dom),
        min_dominance=min(metrics.min_dominance, dom),
        conservation_error_max=max(metrics.conservation_error_max, err),
        cycle_count=max(metrics.cycle_count, state.phase.cycle_index),
    )


def run_system(
    init_state_value: SystemState,
    config: DynamicsConfig,
    hierarchy_cfg: HierarchyConfig,
    total_steps: int,
    seed: int = 0,
) -> Tuple[SystemState, RunMetrics, List[CollapseEvent]]:
    if total_steps < 0:
        raise ValueError("total_steps must be >= 0")

    rng = np.random.default_rng(seed)
    state = init_state_value
    metrics = init_metrics()
    collapse_events: List[CollapseEvent] = []
    obs = init_observe_state(state)

    metrics = update_metrics(metrics, state, None)

    for _ in range(total_steps):
        state, collapse_event, obs = run_step(state, config, hierarchy_cfg, rng, obs)
        if collapse_event is not None:
            collapse_events.append(collapse_event)
        metrics = update_metrics(metrics, state, collapse_event)

    return state, metrics, collapse_events


def compute_structure_memory_summary(
    structure_memory: StructureMemoryState,
) -> dict:
    return {
        "short_memory_count": len(structure_memory.short_memory),
        "slow_memory_count": len(structure_memory.slow_memory),
        "family_count": len(structure_memory.family_registry),
    }


def compute_frame_memory_consistency_summary(
    frame_memory: FrameMemoryState,
) -> dict:
    """
    N5.5 frame memory 一致性读数。

    只读检查：
    - frame_key_to_id 是否完整指向 frame_registry
    - activation_registry 是否引用有效 frame
    - FrameState.active_prestate_keys 是否能在 activation_registry 中找到对应关系
    - flow_registry 是否引用有效 frame / prestate activation
    - last_active_* 是否仍可被引用
    """
    frame_ids = set(frame_memory.frame_registry.keys())
    indexed_frame_ids = set(frame_memory.frame_key_to_id.values())

    frame_key_index_missing_count = len(frame_ids - indexed_frame_ids)
    frame_key_index_orphan_count = len(indexed_frame_ids - frame_ids)

    frame_key_mismatch_count = 0
    for key, frame_id in frame_memory.frame_key_to_id.items():
        frame = frame_memory.frame_registry.get(frame_id)
        if frame is None:
            frame_key_mismatch_count += 1
            continue

        actual_key = build_frame_key(
            source_type=frame.source_type,
            frame_signature=frame.frame_signature,
        )
        if actual_key != key:
            frame_key_mismatch_count += 1

    frame_key_index_consistent_flag = (
        frame_key_index_missing_count == 0
        and frame_key_index_orphan_count == 0
        and frame_key_mismatch_count == 0
    )

    activation_frame_ref_invalid_count = 0
    activation_key_set = set(frame_memory.activation_registry.keys())
    activation_prestate_key_set = set()

    for item in frame_memory.activation_registry.values():
        if item.frame_id not in frame_memory.frame_registry:
            activation_frame_ref_invalid_count += 1
        activation_prestate_key_set.add(item.prestate_key)

    active_prestate_key_ref_invalid_count = 0
    for frame in frame_memory.frame_registry.values():
        for prestate_key in frame.active_prestate_keys:
            activation_key = build_frame_prestate_activation_key(
                frame_id=frame.frame_id,
                prestate_key=prestate_key,
            )
            if activation_key not in activation_key_set:
                active_prestate_key_ref_invalid_count += 1

    flow_frame_ref_invalid_count = 0
    flow_prestate_ref_invalid_count = 0

    for flow in frame_memory.flow_registry.values():
        for frame_id in flow.source_frame_ids:
            if frame_id not in frame_memory.frame_registry:
                flow_frame_ref_invalid_count += 1

        for frame_id in flow.target_frame_ids:
            if frame_id not in frame_memory.frame_registry:
                flow_frame_ref_invalid_count += 1

        flow_prestate_keys = (
            set(flow.shared_prestate_keys)
            | set(flow.new_prestate_keys)
            | set(flow.dropped_prestate_keys)
        )
        for prestate_key in flow_prestate_keys:
            if prestate_key not in activation_prestate_key_set:
                flow_prestate_ref_invalid_count += 1

    last_active_frame_ref_invalid_count = sum(
        1
        for frame_id in frame_memory.last_active_frame_ids
        if frame_id not in frame_memory.frame_registry
    )

    last_active_prestate_ref_invalid_count = sum(
        1
        for prestate_key in frame_memory.last_active_prestate_keys
        if prestate_key not in activation_prestate_key_set
    )

    frame_memory_consistency_ready_flag = (
        frame_key_index_consistent_flag
        and activation_frame_ref_invalid_count == 0
        and active_prestate_key_ref_invalid_count == 0
        and flow_frame_ref_invalid_count == 0
        and flow_prestate_ref_invalid_count == 0
        and last_active_frame_ref_invalid_count == 0
        and last_active_prestate_ref_invalid_count == 0
    )

    return {
        "frame_key_index_missing_count": frame_key_index_missing_count,
        "frame_key_index_orphan_count": frame_key_index_orphan_count,
        "frame_key_mismatch_count": frame_key_mismatch_count,
        "frame_key_index_consistent_flag": frame_key_index_consistent_flag,

        "activation_frame_ref_invalid_count": activation_frame_ref_invalid_count,
        "active_prestate_key_ref_invalid_count": active_prestate_key_ref_invalid_count,

        "flow_frame_ref_invalid_count": flow_frame_ref_invalid_count,
        "flow_prestate_ref_invalid_count": flow_prestate_ref_invalid_count,

        "last_active_frame_ref_invalid_count": last_active_frame_ref_invalid_count,
        "last_active_prestate_ref_invalid_count": last_active_prestate_ref_invalid_count,

        "frame_memory_consistency_ready_flag": frame_memory_consistency_ready_flag,
    }


def compute_frame_memory_summary(
    frame_memory: FrameMemoryState,
) -> dict:
    items = list(frame_memory.frame_registry.values())
    active_items = [x for x in items if x.alive]

    weak_frame_count = sum(1 for x in items if len(x.frame_signature) == 1)
    trace_frame_count = sum(1 for x in items if len(x.frame_signature) > 1)
    frame_reappeared_count = sum(1 for x in items if x.age > 1)
    frame_total_age = sum(x.age for x in items)

    current_signature_length = 0
    if frame_memory.current_frame_id is not None:
        current_frame = frame_memory.frame_registry.get(frame_memory.current_frame_id)
        if current_frame is not None:
            current_signature_length = len(current_frame.frame_signature)

    holder_frame_count = sum(1 for x in items if x.source_type == "holder")
    release_frame_count = sum(1 for x in items if x.source_type == "release")
    regroup_frame_count = sum(1 for x in items if x.source_type == "regroup")

    activation_items = list(frame_memory.activation_registry.values())

    frame_to_prestate_match_count = len(activation_items)
    activated_prestate_count = len(set(x.prestate_key for x in activation_items))
    frame_activation_strength_max = max((x.activation_strength for x in activation_items), default=0.0)
    frame_activation_reappeared_count = sum(1 for x in activation_items if x.match_count > 1)
    active_frame_with_prestate_count = sum(1 for x in items if len(x.active_prestate_keys) > 0)

    flow_items = list(frame_memory.flow_registry.values())

    frame_flow_transition_count = len(flow_items)
    frame_flow_continuation_count = sum(1 for x in flow_items if x.flow_type == "continuation")
    frame_flow_switch_count = sum(1 for x in flow_items if x.flow_type == "switch")
    frame_flow_empty_count = sum(1 for x in flow_items if x.flow_type == "empty")
    frame_flow_shared_prestate_max = max((len(x.shared_prestate_keys) for x in flow_items), default=0)
    frame_flow_strength_max = max((x.flow_strength for x in flow_items), default=0.0)
    frame_flow_continuity_ratio = (
        frame_flow_continuation_count / frame_flow_transition_count
        if frame_flow_transition_count > 0
        else 0.0
    )

    last_active_frame_count = len(frame_memory.last_active_frame_ids)
    last_active_prestate_count = len(frame_memory.last_active_prestate_keys)

    consistency_summary = compute_frame_memory_consistency_summary(frame_memory)

    summary = {
        "frame_count": len(items),
        "active_frame_count": len(active_items),
        "current_frame_id": -1 if frame_memory.current_frame_id is None else frame_memory.current_frame_id,
        "frame_strength_max": max((x.frame_strength for x in items), default=0.0),
        "frame_last_seen_step_max": max((x.last_seen_step for x in items), default=-1),
        "frame_memory_ready_flag": True,

        "frame_total_age": frame_total_age,
        "frame_current_signature_length": current_signature_length,
        "holder_frame_count": holder_frame_count,
        "release_frame_count": release_frame_count,
        "regroup_frame_count": regroup_frame_count,
        "weak_frame_count": weak_frame_count,
        "trace_frame_count": trace_frame_count,
        "frame_reappeared_count": frame_reappeared_count,
        "frame_key_index_count": len(frame_memory.frame_key_to_id),
        "frame_write_ready_flag": len(items) > 0,

        "frame_to_prestate_match_count": frame_to_prestate_match_count,
        "activated_prestate_count": activated_prestate_count,
        "frame_activation_strength_max": frame_activation_strength_max,
        "frame_activation_reappeared_count": frame_activation_reappeared_count,
        "active_frame_with_prestate_count": active_frame_with_prestate_count,
        "frame_prestate_activation_ready_flag": frame_to_prestate_match_count > 0 and activated_prestate_count > 0,

        "frame_flow_transition_count": frame_flow_transition_count,
        "frame_flow_continuation_count": frame_flow_continuation_count,
        "frame_flow_switch_count": frame_flow_switch_count,
        "frame_flow_empty_count": frame_flow_empty_count,
        "frame_flow_shared_prestate_max": frame_flow_shared_prestate_max,
        "frame_flow_strength_max": frame_flow_strength_max,
        "frame_flow_continuity_ratio": frame_flow_continuity_ratio,
        "last_active_frame_count": last_active_frame_count,
        "last_active_prestate_count": last_active_prestate_count,
        "frame_flow_established_flag": frame_flow_transition_count > 0 and frame_flow_continuation_count > 0,
    }

    summary.update(consistency_summary)
    return summary


def compute_semantic_memory_consistency_summary(
    semantic_memory: SemanticMemoryState,
) -> dict:
    """
    N6.5 semantic memory 一致性读数。

    只读检查：
    - semantic_binding_registry key 是否匹配 item.semantic_key
    - semantic_attractor_registry key 是否匹配 item.semantic_attractor_key
    - semantic_export_registry key 是否匹配 item.export_key
    - attractor 是否引用有效 binding / prestate
    - export 是否引用有效 attractor / binding / prestate
    - semantic_label 是否仍保持空
    """
    binding_items = list(semantic_memory.semantic_binding_registry.values())
    attractor_items = list(semantic_memory.semantic_attractor_registry.values())
    export_items = list(semantic_memory.semantic_export_registry.values())

    binding_key_set = set(semantic_memory.semantic_binding_registry.keys())
    binding_prestate_key_set = set(x.prestate_key for x in binding_items)

    attractor_key_set = set(semantic_memory.semantic_attractor_registry.keys())

    binding_key_mismatch_count = 0
    for key, item in semantic_memory.semantic_binding_registry.items():
        if key != item.semantic_key:
            binding_key_mismatch_count += 1

    attractor_key_mismatch_count = 0
    for key, item in semantic_memory.semantic_attractor_registry.items():
        expected_key = build_semantic_attractor_key(item.attractor_signature)
        if key != item.semantic_attractor_key or key != expected_key:
            attractor_key_mismatch_count += 1

    export_key_mismatch_count = 0
    for key, item in semantic_memory.semantic_export_registry.items():
        expected_key = build_semantic_export_key(item.export_signature)
        if key != item.export_key or key != expected_key:
            export_key_mismatch_count += 1

    attractor_source_semantic_ref_invalid_count = 0
    attractor_source_prestate_ref_invalid_count = 0

    for item in attractor_items:
        for semantic_key in item.source_semantic_keys:
            if semantic_key not in binding_key_set:
                attractor_source_semantic_ref_invalid_count += 1

        for prestate_key in item.source_prestate_keys:
            if prestate_key not in binding_prestate_key_set:
                attractor_source_prestate_ref_invalid_count += 1

    export_attractor_ref_invalid_count = 0
    export_source_semantic_ref_invalid_count = 0
    export_source_prestate_ref_invalid_count = 0

    for item in export_items:
        if item.semantic_attractor_key not in attractor_key_set:
            export_attractor_ref_invalid_count += 1

        for semantic_key in item.source_semantic_keys:
            if semantic_key not in binding_key_set:
                export_source_semantic_ref_invalid_count += 1

        for prestate_key in item.source_prestate_keys:
            if prestate_key not in binding_prestate_key_set:
                export_source_prestate_ref_invalid_count += 1

    semantic_label_nonempty_count = sum(
        1 for item in binding_items if item.semantic_label
    )

    semantic_registry_consistent_flag = (
        binding_key_mismatch_count == 0
        and attractor_key_mismatch_count == 0
        and export_key_mismatch_count == 0
    )

    semantic_reference_consistent_flag = (
        attractor_source_semantic_ref_invalid_count == 0
        and attractor_source_prestate_ref_invalid_count == 0
        and export_attractor_ref_invalid_count == 0
        and export_source_semantic_ref_invalid_count == 0
        and export_source_prestate_ref_invalid_count == 0
    )

    semantic_label_clean_flag = semantic_label_nonempty_count == 0

    semantic_memory_consistency_ready_flag = (
        semantic_registry_consistent_flag
        and semantic_reference_consistent_flag
        and semantic_label_clean_flag
    )

    return {
        "semantic_binding_key_mismatch_count": binding_key_mismatch_count,
        "semantic_attractor_key_mismatch_count": attractor_key_mismatch_count,
        "semantic_export_key_mismatch_count": export_key_mismatch_count,

        "semantic_attractor_source_semantic_ref_invalid_count": attractor_source_semantic_ref_invalid_count,
        "semantic_attractor_source_prestate_ref_invalid_count": attractor_source_prestate_ref_invalid_count,

        "semantic_export_attractor_ref_invalid_count": export_attractor_ref_invalid_count,
        "semantic_export_source_semantic_ref_invalid_count": export_source_semantic_ref_invalid_count,
        "semantic_export_source_prestate_ref_invalid_count": export_source_prestate_ref_invalid_count,

        "semantic_registry_consistent_flag": semantic_registry_consistent_flag,
        "semantic_reference_consistent_flag": semantic_reference_consistent_flag,
        "semantic_label_clean_flag": semantic_label_clean_flag,
        "semantic_memory_consistency_ready_flag": semantic_memory_consistency_ready_flag,
    }


def compute_semantic_memory_summary(
    semantic_memory: SemanticMemoryState,
) -> dict:
    items = list(semantic_memory.semantic_binding_registry.values())

    stable_items = [x for x in items if x.source_quality == "stable"]
    weak_items = [x for x in items if x.source_quality == "weak"]
    reappeared_items = [x for x in items if x.evidence_count > 1]

    semantic_binding_strength_max = max(
        (x.binding_strength for x in items),
        default=0.0,
    )

    semantic_binding_last_seen_step_max = max(
        (x.last_seen_step for x in items),
        default=-1,
    )

    semantic_binding_from_flow_count = sum(
        1 for x in items if x.flow_hit_count > 0
    )
    semantic_binding_from_activation_count = sum(
        1 for x in items if x.activation_match_count > 0
    )

    semantic_label_nonempty_count = sum(
        1 for x in items if x.semantic_label
    )

    # N6.2: 稳定性读数
    stability_stable_items = [
        x for x in items if x.semantic_stability_level == "stable"
    ]
    stability_candidate_items = [
        x for x in items if x.semantic_stability_level == "candidate"
    ]
    stability_weak_items = [
        x for x in items if x.semantic_stability_level == "weak"
    ]

    semantic_stability_score_max = max(
        (x.semantic_stability_score for x in items),
        default=0.0,
    )

    semantic_stability_score_mean = (
        sum(x.semantic_stability_score for x in items) / len(items)
        if items
        else 0.0
    )

    semantic_persistent_binding_count = sum(
        1 for x in items if x.persistence_span > 0
    )

    semantic_flow_supported_binding_count = sum(
        1 for x in items if x.flow_hit_count > 0
    )

    semantic_activation_dense_binding_count = sum(
        1 for x in items if x.activation_density > 0.0
    )

    semantic_stability_ready_flag = (
        len(stability_stable_items) > 0
        and semantic_persistent_binding_count > 0
        and semantic_flow_supported_binding_count > 0
    )

    # N6.3: attractor 读数
    attractor_items = list(semantic_memory.semantic_attractor_registry.values())

    semantic_attractor_strength_max = max(
        (x.attractor_strength for x in attractor_items),
        default=0.0,
    )

    semantic_attractor_strength_mean = (
        sum(x.attractor_strength for x in attractor_items) / len(attractor_items)
        if attractor_items
        else 0.0
    )

    semantic_attractor_stable_count = sum(
        1 for x in attractor_items if x.attractor_level == "stable"
    )

    semantic_attractor_candidate_count = sum(
        1 for x in attractor_items if x.attractor_level == "candidate"
    )

    semantic_attractor_multi_binding_count = sum(
        1 for x in attractor_items if x.binding_count > 1
    )

    semantic_attractor_flow_supported_count = sum(
        1 for x in attractor_items if x.flow_support_count > 0
    )

    semantic_attractor_ready_for_expansion_count = sum(
        1
        for x in attractor_items
        if x.attractor_level == "stable"
        and x.flow_support_count > 0
        and x.activation_support_count > 0
    )

    semantic_attractor_established_flag = (
        len(attractor_items) > 0
        and semantic_attractor_stable_count > 0
        and semantic_attractor_ready_for_expansion_count > 0
    )

    # N6.4: export 读数
    export_items = list(semantic_memory.semantic_export_registry.values())

    semantic_export_count = len(export_items)

    semantic_export_ready_count = sum(
        1 for x in export_items if x.source_quality == "ready"
    )

    semantic_export_strength_max = max(
        (x.export_strength for x in export_items),
        default=0.0,
    )

    semantic_export_strength_mean = (
        sum(x.export_strength for x in export_items) / len(export_items)
        if export_items
        else 0.0
    )

    semantic_expansion_readiness_score_max = max(
        (x.expansion_readiness_score for x in export_items),
        default=0.0,
    )

    semantic_expansion_readiness_score_mean = (
        sum(x.expansion_readiness_score for x in export_items) / len(export_items)
        if export_items
        else 0.0
    )

    semantic_export_from_stable_attractor_count = sum(
        1 for x in export_items if x.source_quality == "ready"
    )

    semantic_export_ready_flag = (
        semantic_export_count > 0
        and semantic_export_ready_count > 0
    )

    summary = {
        "semantic_binding_count": len(items),
        "semantic_attractor_count": len(semantic_memory.semantic_attractor_registry),
        "semantic_binding_stable_count": len(stable_items),
        "semantic_binding_weak_count": len(weak_items),
        "semantic_binding_reappeared_count": len(reappeared_items),
        "semantic_binding_strength_max": semantic_binding_strength_max,
        "semantic_binding_last_seen_step_max": semantic_binding_last_seen_step_max,
        "semantic_binding_from_flow_count": semantic_binding_from_flow_count,
        "semantic_binding_from_activation_count": semantic_binding_from_activation_count,
        "semantic_label_nonempty_count": semantic_label_nonempty_count,
        "semantic_binding_ready_flag": len(items) > 0,
        # N6.2 稳定性字段
        "semantic_stability_stable_count": len(stability_stable_items),
        "semantic_stability_candidate_count": len(stability_candidate_items),
        "semantic_stability_weak_count": len(stability_weak_items),
        "semantic_stability_score_max": semantic_stability_score_max,
        "semantic_stability_score_mean": semantic_stability_score_mean,
        "semantic_persistent_binding_count": semantic_persistent_binding_count,
        "semantic_flow_supported_binding_count": semantic_flow_supported_binding_count,
        "semantic_activation_dense_binding_count": semantic_activation_dense_binding_count,
        "semantic_stability_ready_flag": semantic_stability_ready_flag,
        # N6.3 attractor 字段
        "semantic_attractor_strength_max": semantic_attractor_strength_max,
        "semantic_attractor_strength_mean": semantic_attractor_strength_mean,
        "semantic_attractor_stable_count": semantic_attractor_stable_count,
        "semantic_attractor_candidate_count": semantic_attractor_candidate_count,
        "semantic_attractor_multi_binding_count": semantic_attractor_multi_binding_count,
        "semantic_attractor_flow_supported_count": semantic_attractor_flow_supported_count,
        "semantic_attractor_ready_for_expansion_count": semantic_attractor_ready_for_expansion_count,
        "semantic_attractor_established_flag": semantic_attractor_established_flag,
        # N6.4 export 字段
        "semantic_export_count": semantic_export_count,
        "semantic_export_ready_count": semantic_export_ready_count,
        "semantic_export_strength_max": semantic_export_strength_max,
        "semantic_export_strength_mean": semantic_export_strength_mean,
        "semantic_expansion_readiness_score_max": semantic_expansion_readiness_score_max,
        "semantic_expansion_readiness_score_mean": semantic_expansion_readiness_score_mean,
        "semantic_export_from_stable_attractor_count": semantic_export_from_stable_attractor_count,
        "semantic_export_ready_flag": semantic_export_ready_flag,
    }

    # N6.5: 一致性检查
    consistency_summary = compute_semantic_memory_consistency_summary(
        semantic_memory=semantic_memory,
    )

    summary.update(consistency_summary)
    return summary


# ============================================================
# N7.2 expansion plan candidate 收集
# ============================================================

def collect_expansion_plan_candidates(
    semantic_memory: SemanticMemoryState,
    step_index: int,
) -> List[ExpansionPlanCandidate]:
    """
    N7.2 从 semantic_export_registry 收集 ExpansionPlanCandidate。

    只读取 semantic_export_registry。
    不写 expansion_plan_registry。
    不选择 active plan。
    """
    candidates: List[ExpansionPlanCandidate] = []

    for item in semantic_memory.semantic_export_registry.values():
        if item.source_quality != "ready":
            continue
        if item.expansion_readiness_score <= 0.0:
            continue
        if item.export_strength <= 0.0:
            continue
        if not item.export_signature:
            continue

        expansion_signature = item.export_signature
        plan_key = build_expansion_plan_key(expansion_signature)

        candidates.append(
            ExpansionPlanCandidate(
                plan_key=plan_key,
                source_export_key=item.export_key,
                source_attractor_key=item.semantic_attractor_key,
                source_semantic_keys=item.source_semantic_keys,
                source_prestate_keys=item.source_prestate_keys,
                expansion_signature=expansion_signature,
                expansion_strength=item.export_strength,
                expansion_readiness_score=item.expansion_readiness_score,
                plan_stage="candidate",
                last_seen_step=step_index,
            )
        )

    return candidates


def apply_feedback_bias_to_expansion_plan_candidates(
    candidates: List[ExpansionPlanCandidate],
    expansion_memory: ExpansionMemoryState,
) -> Tuple[List[ExpansionPlanCandidate], dict]:
    """
    N8.8.1 feedback bias -> ExpansionPlanCandidate readiness。

    说明：
    - 只读取上一状态 expansion_readiness_bias_registry
    - 只修改本步临时 ExpansionPlanCandidate
    - 不新增 registry
    - 不选择 plan
    - 不反控主链
    """
    bias_by_plan_key = {
        item.target_plan_key: item
        for item in expansion_memory.expansion_readiness_bias_registry.values()
        if item.bias_stage == "ready"
        and item.feedback_bias_score > 0.0
        and item.adjusted_readiness_score > item.base_readiness_score
    }

    adjusted_candidates: List[ExpansionPlanCandidate] = []

    adjustment_applied_count = 0
    adjustment_to_bias_match_count = 0
    adjustment_score_max = 0.0
    adjusted_readiness_score_max = 0.0

    for candidate in candidates:
        bias = bias_by_plan_key.get(candidate.plan_key)

        applied_feedback_bias_score = 0.0
        new_readiness_score = candidate.expansion_readiness_score

        if bias is not None and candidate.expansion_readiness_score > 0.0:
            adjustment_to_bias_match_count += 1

            applied_feedback_bias_score = min(
                bias.feedback_bias_score * 0.10,
                candidate.expansion_readiness_score * 0.01,
            )

            if applied_feedback_bias_score > 0.0:
                adjustment_applied_count += 1
                new_readiness_score = (
                    candidate.expansion_readiness_score
                    + applied_feedback_bias_score
                )

        adjusted_candidates.append(
            ExpansionPlanCandidate(
                plan_key=candidate.plan_key,
                source_export_key=candidate.source_export_key,
                source_attractor_key=candidate.source_attractor_key,
                source_semantic_keys=candidate.source_semantic_keys,
                source_prestate_keys=candidate.source_prestate_keys,
                expansion_signature=candidate.expansion_signature,
                expansion_strength=candidate.expansion_strength,
                expansion_readiness_score=new_readiness_score,
                plan_stage=candidate.plan_stage,
                last_seen_step=candidate.last_seen_step,
            )
        )

        adjustment_score_max = max(
            adjustment_score_max,
            applied_feedback_bias_score,
        )
        adjusted_readiness_score_max = max(
            adjusted_readiness_score_max,
            new_readiness_score,
        )

    feedback_adjustment_summary = {
        "expansion_feedback_adjusted_candidate_count": len(adjusted_candidates),
        "expansion_feedback_adjustment_to_bias_match_count": adjustment_to_bias_match_count,
        "expansion_feedback_adjustment_applied_count": adjustment_applied_count,
        "expansion_feedback_adjustment_score_max": adjustment_score_max,
        "expansion_feedback_adjusted_readiness_score_max": adjusted_readiness_score_max,
        "expansion_feedback_candidate_adjustment_ready_flag": (
            len(adjusted_candidates) > 0
            and adjustment_applied_count > 0
        ),
    }

    return adjusted_candidates, feedback_adjustment_summary


def update_expansion_plan_registry(
    expansion_memory: ExpansionMemoryState,
    candidates: List[ExpansionPlanCandidate],
    step_index: int,
) -> ExpansionMemoryState:
    """
    N7.3 ExpansionPlan registry 写入。

    说明：
    - 只把本步 ExpansionPlanCandidate 写入 expansion_plan_registry
    - 同 plan_key 复用旧 ExpansionPlanItem
    - 不选 active plan
    - 不生成语言请求
    """
    new_plan_registry = dict(expansion_memory.expansion_plan_registry)

    for item in candidates:
        key = item.plan_key

        if key in new_plan_registry:
            old_item = new_plan_registry[key]

            new_plan_registry[key] = ExpansionPlanItem(
                plan_key=old_item.plan_key,
                source_export_key=old_item.source_export_key,
                source_attractor_key=old_item.source_attractor_key,
                source_semantic_keys=old_item.source_semantic_keys,
                source_prestate_keys=old_item.source_prestate_keys,
                expansion_signature=old_item.expansion_signature,
                expansion_strength=item.expansion_strength,
                expansion_readiness_score=item.expansion_readiness_score,
                plan_stage="ready",
                reuse_count=old_item.reuse_count + 1,
                first_seen_step=old_item.first_seen_step,
                last_seen_step=step_index,
            )
        else:
            new_plan_registry[key] = ExpansionPlanItem(
                plan_key=item.plan_key,
                source_export_key=item.source_export_key,
                source_attractor_key=item.source_attractor_key,
                source_semantic_keys=item.source_semantic_keys,
                source_prestate_keys=item.source_prestate_keys,
                expansion_signature=item.expansion_signature,
                expansion_strength=item.expansion_strength,
                expansion_readiness_score=item.expansion_readiness_score,
                plan_stage="ready",
                reuse_count=1,
                first_seen_step=step_index,
                last_seen_step=step_index,
            )

    return ExpansionMemoryState(
        expansion_plan_registry=new_plan_registry,
        language_render_request_registry=expansion_memory.language_render_request_registry,
        output_trace_registry=expansion_memory.output_trace_registry,
        expansion_readiness_bias_registry=expansion_memory.expansion_readiness_bias_registry,
        expansion_readiness_bias_effect_registry=expansion_memory.expansion_readiness_bias_effect_registry,
    )


def collect_language_render_request_candidates(
    expansion_memory: ExpansionMemoryState,
    step_index: int,
) -> List[LanguageRenderRequestCandidate]:
    """
    N7.4 从 expansion_plan_registry 收集 LanguageRenderRequestCandidate。

    只读取 expansion_plan_registry。
    candidate 只作为本步临时变量。
    """
    candidates: List[LanguageRenderRequestCandidate] = []

    for item in expansion_memory.expansion_plan_registry.values():
        if item.plan_stage != "ready":
            continue
        if item.expansion_readiness_score <= 0.0:
            continue
        if item.expansion_strength <= 0.0:
            continue
        if not item.expansion_signature:
            continue

        render_signature = item.expansion_signature
        request_key = build_language_render_request_key(render_signature)

        candidates.append(
            LanguageRenderRequestCandidate(
                request_key=request_key,
                source_plan_key=item.plan_key,
                source_export_key=item.source_export_key,
                source_attractor_key=item.source_attractor_key,
                render_signature=render_signature,
                render_strength=item.expansion_strength,
                render_readiness_score=item.expansion_readiness_score,
                render_intent="render_structure",
                request_stage="candidate",
                last_seen_step=step_index,
            )
        )

    return candidates


def update_language_render_request_registry(
    expansion_memory: ExpansionMemoryState,
    candidates: List[LanguageRenderRequestCandidate],
    step_index: int,
) -> ExpansionMemoryState:
    """
    N7.4 language_render_request_registry 写入。

    同 request_key 复用旧 LanguageRenderRequestItem。
    """
    new_request_registry = dict(
        expansion_memory.language_render_request_registry
    )

    for item in candidates:
        key = item.request_key

        if key in new_request_registry:
            old_item = new_request_registry[key]

            new_request_registry[key] = LanguageRenderRequestItem(
                request_key=old_item.request_key,
                source_plan_key=old_item.source_plan_key,
                source_export_key=old_item.source_export_key,
                source_attractor_key=old_item.source_attractor_key,
                render_signature=old_item.render_signature,
                render_strength=item.render_strength,
                render_readiness_score=item.render_readiness_score,
                render_intent=old_item.render_intent,
                request_stage="ready",
                reuse_count=old_item.reuse_count + 1,
                first_seen_step=old_item.first_seen_step,
                last_seen_step=step_index,
            )
        else:
            new_request_registry[key] = LanguageRenderRequestItem(
                request_key=item.request_key,
                source_plan_key=item.source_plan_key,
                source_export_key=item.source_export_key,
                source_attractor_key=item.source_attractor_key,
                render_signature=item.render_signature,
                render_strength=item.render_strength,
                render_readiness_score=item.render_readiness_score,
                render_intent="render_structure",
                request_stage="ready",
                reuse_count=1,
                first_seen_step=step_index,
                last_seen_step=step_index,
            )

    return ExpansionMemoryState(
        expansion_plan_registry=expansion_memory.expansion_plan_registry,
        language_render_request_registry=new_request_registry,
        output_trace_registry=expansion_memory.output_trace_registry,
        expansion_readiness_bias_registry=expansion_memory.expansion_readiness_bias_registry,
        expansion_readiness_bias_effect_registry=expansion_memory.expansion_readiness_bias_effect_registry,
    )


# ============================================================
# N9.3: bounded render window 配置
# ============================================================
RENDER_WINDOW_TOP_K = 3
"""
语言外壳的有限渲染窗口预算。

说明：
- 这是语言外壳的有限渲染窗口预算
- 不是 plan 选择器
- 不改变 LanguageRenderRequest / OutputTrace / Feedback 的内部数量
"""


def build_language_render_package_from_request(
    request: LanguageRenderRequestItem,
) -> LanguageRenderPackage:
    """
    N9.2.1 从 LanguageRenderRequestItem 构建 LanguageRenderPackage。

    说明：
    - package_id 使用 build_language_render_package_id
    - 其余字段从 request 复制
    """
    return LanguageRenderPackage(
        package_id=build_language_render_package_id(request.render_signature),
        source_request_key=request.request_key,
        source_plan_key=request.source_plan_key,
        source_export_key=request.source_export_key,
        source_attractor_key=request.source_attractor_key,
        render_signature=request.render_signature,
        render_strength=request.render_strength,
        render_readiness_score=request.render_readiness_score,
        render_intent=request.render_intent,
        package_stage="ready",
    )


def render_language_output_deterministic_stub(
    package: LanguageRenderPackage,
) -> RendererResult:
    """
    N9.4.1 deterministic renderer stub - 只读取 LanguageRenderPackage。

    说明：
    - 只生成结构化文本，不接模型
    - 不使用 uuid / 随机数
    - output_id 由 signature 决定
    - 只读取 package 字段，不直接读取 request
    """
    output_id = build_output_id(package.render_signature)

    output_text = (
        f"[structure-render] package={package.package_id} "
        f"id={output_id} "
        f"signature={package.render_signature} "
        f"readiness={package.render_readiness_score:.6f} "
        f"intent={package.render_intent}"
    )

    return RendererResult(
        output_id=output_id,
        output_text=output_text,
        renderer_type="deterministic_stub",
        renderer_status="rendered",
    )


def render_language_output_external_placeholder(
    package: LanguageRenderPackage,
    config: RendererConfig,
) -> RendererResult:
    """
    N9.4.2 external renderer placeholder - 预留外部 renderer 接口。

    说明：
    - 这是 external renderer 的占位实现
    - 不调用任何外部模型
    - 不生成假文本
    - 不新增 prompt
    - 不新增 model client
    - output_text 始终为空字符串
    """
    output_id = build_output_id(package.render_signature)

    if not config.allow_external_renderer:
        return RendererResult(
            output_id=output_id,
            output_text="",
            renderer_type="external_placeholder",
            renderer_status="external_renderer_disabled",
        )
    else:
        return RendererResult(
            output_id=output_id,
            output_text="",
            renderer_type="external_placeholder",
            renderer_status="external_renderer_not_implemented",
        )


def render_language_output(
    package: LanguageRenderPackage,
    config: RendererConfig = DEFAULT_RENDERER_CONFIG,
) -> RendererResult:
    """
    N9.4.1 renderer interface - 根据配置调用不同的 renderer。

    说明：
    - 这是 renderer 的统一入口
    - 默认使用 deterministic_stub
    - 不支持的 renderer_mode 返回空结果
    """
    if config.renderer_mode == "deterministic_stub":
        return render_language_output_deterministic_stub(package)
    
    if config.renderer_mode == "external_placeholder":
        return render_language_output_external_placeholder(package, config)
    
    else:
        return RendererResult(
            output_id=build_output_id(package.render_signature),
            output_text="",
            renderer_type=config.renderer_mode,
            renderer_status="unsupported_renderer_mode",
        )


def select_language_render_window_requests(
    requests: List[LanguageRenderRequestItem],
    top_k: int = RENDER_WINDOW_TOP_K,
) -> dict[Tuple[str, Tuple[int, ...]], int]:
    """
    N9.3.1 选择 bounded render window 内的 language render requests。

    说明：
    - 只处理 request_stage == "ready" 的 request
    - 按 render_readiness_score 降序排序
    - 同分时用 request.request_key 做稳定 tie-break
    - 取前 top_k 个
    - 返回 dict：key = request.request_key, value = rank（从 0 开始）

    注意：
    - 不要在这个 helper 中生成 output_text
    - 不要在这个 helper 中调用 render_language_output_stub(...)
    - 不要在这个 helper 中修改任何 registry
    """
    # 过滤出 ready 状态的 requests
    ready_requests = [
        req for req in requests
        if req.request_stage == "ready"
    ]

    # 按 render_readiness_score 降序排序，同分时用 request_key 做稳定 tie-break
    sorted_requests = sorted(
        ready_requests,
        key=lambda req: (-req.render_readiness_score, req.request_key),
    )

    # 取前 top_k 个
    window_requests = sorted_requests[:top_k]

    # 构建 rank dict
    result: dict[Tuple[str, Tuple[int, ...]], int] = {}
    for rank, req in enumerate(window_requests):
        result[req.request_key] = rank

    return result


def collect_output_trace_candidates(
    expansion_memory: ExpansionMemoryState,
    step_index: int,
) -> List[OutputTraceCandidate]:
    """
    N7.5 从 language_render_request_registry 收集 OutputTraceCandidate。

    只读取 language_render_request_registry。
    candidate 只作为本步临时变量。
    N9.3.2: 接入 bounded render window，只有 top_k 生成非空 output_text。
    """
    candidates: List[OutputTraceCandidate] = []

    # N9.3.2: 先收集所有 ready 的 requests
    ready_requests = [
        request
        for request in expansion_memory.language_render_request_registry.values()
        if request.request_stage == "ready"
    ]

    # N9.3.2: 选择 render window
    window_rank_by_request_key = select_language_render_window_requests(
        requests=ready_requests,
        top_k=RENDER_WINDOW_TOP_K,
    )

    for item in ready_requests:
        if item.render_readiness_score <= 0.0:
            continue
        if item.render_strength <= 0.0:
            continue
        if not item.render_signature:
            continue

        output_signature = item.render_signature
        output_key = build_output_trace_key(output_signature)

        # N9.3.2: 构建 package
        package = build_language_render_package_from_request(item)

        # N9.3.2: 判断是否在 render window 内
        if item.request_key in window_rank_by_request_key:
            # Window 内：生成 output_text
            render_window_included = True
            render_window_rank = window_rank_by_request_key[item.request_key]
            
            # N9.4.1: 使用 renderer interface
            renderer_result = render_language_output(
                package,
                DEFAULT_RENDERER_CONFIG,
            )
            output_id = renderer_result.output_id
            output_text = renderer_result.output_text
            renderer_type = renderer_result.renderer_type
            renderer_status = renderer_result.renderer_status
        else:
            # Window 外：不生成 output_text
            render_window_included = False
            render_window_rank = -1
            output_id = build_output_id(item.render_signature)
            output_text = ""
            renderer_type = "deterministic_stub"
            renderer_status = "window_skipped"

        candidates.append(
            OutputTraceCandidate(
                output_key=output_key,
                source_request_key=item.request_key,
                source_plan_key=item.source_plan_key,
                source_export_key=item.source_export_key,
                source_attractor_key=item.source_attractor_key,
                output_signature=output_signature,
                output_strength=item.render_strength,
                output_readiness_score=item.render_readiness_score,
                output_channel="renderer_stub",
                output_stage="candidate",
                last_seen_step=item.last_seen_step,
                output_id=output_id,
                output_text=output_text,
                renderer_type=renderer_type,
                renderer_status=renderer_status,
                source_package_id=package.package_id,
                render_window_included=render_window_included,
                render_window_rank=render_window_rank,
            )
        )

    return candidates


def update_output_trace_registry(
    expansion_memory: ExpansionMemoryState,
    candidates: List[OutputTraceCandidate],
    step_index: int,
) -> ExpansionMemoryState:
    """
    N7.5 output_trace_registry 写入。

    同 output_key 复用旧 OutputTraceItem。
    """
    new_output_registry = dict(expansion_memory.output_trace_registry)

    for item in candidates:
        key = item.output_key

        if key in new_output_registry:
            old_item = new_output_registry[key]

            new_output_registry[key] = OutputTraceItem(
                output_key=old_item.output_key,
                source_request_key=old_item.source_request_key,
                source_plan_key=old_item.source_plan_key,
                source_export_key=old_item.source_export_key,
                source_attractor_key=old_item.source_attractor_key,
                output_signature=old_item.output_signature,
                output_strength=item.output_strength,
                output_readiness_score=item.output_readiness_score,
                output_channel=old_item.output_channel,
                output_stage="ready",
                reuse_count=old_item.reuse_count + 1,
                first_seen_step=old_item.first_seen_step,
                last_seen_step=step_index,
                output_id=item.output_id,
                output_text=item.output_text,
                renderer_type=item.renderer_type,
                renderer_status=item.renderer_status,
                source_package_id=item.source_package_id,
                render_window_included=item.render_window_included,
                render_window_rank=item.render_window_rank,
            )
        else:
            new_output_registry[key] = OutputTraceItem(
                output_key=item.output_key,
                source_request_key=item.source_request_key,
                source_plan_key=item.source_plan_key,
                source_export_key=item.source_export_key,
                source_attractor_key=item.source_attractor_key,
                output_signature=item.output_signature,
                output_strength=item.output_strength,
                output_readiness_score=item.output_readiness_score,
                output_channel="renderer_stub",
                output_stage="ready",
                reuse_count=1,
                first_seen_step=step_index,
                last_seen_step=step_index,
                output_id=item.output_id,
                output_text=item.output_text,
                renderer_type=item.renderer_type,
                renderer_status=item.renderer_status,
                source_package_id=item.source_package_id,
                render_window_included=item.render_window_included,
                render_window_rank=item.render_window_rank,
            )

    return ExpansionMemoryState(
        expansion_plan_registry=expansion_memory.expansion_plan_registry,
        language_render_request_registry=expansion_memory.language_render_request_registry,
        output_trace_registry=new_output_registry,
        expansion_readiness_bias_registry=expansion_memory.expansion_readiness_bias_registry,
        expansion_readiness_bias_effect_registry=expansion_memory.expansion_readiness_bias_effect_registry,
    )


def compute_expansion_memory_summary(
    expansion_memory: ExpansionMemoryState,
    expansion_plan_candidates: Optional[List[ExpansionPlanCandidate]] = None,
    language_render_request_candidates: Optional[List[LanguageRenderRequestCandidate]] = None,
    output_trace_candidates: Optional[List[OutputTraceCandidate]] = None,
    feedback_adjustment_summary: Optional[dict] = None,
) -> dict:
    """
    N7.1 expansion memory summary。

    当前只证明 expansion 容器已接入。
    """
    if expansion_plan_candidates is None:
        expansion_plan_candidates = []

    if language_render_request_candidates is None:
        language_render_request_candidates = []

    if output_trace_candidates is None:
        output_trace_candidates = []

    if feedback_adjustment_summary is None:
        feedback_adjustment_summary = {}

    items = list(expansion_memory.expansion_plan_registry.values())

    expansion_plan_ready_count = sum(
        1 for x in items if x.plan_stage == "ready"
    )

    expansion_plan_reappeared_count = sum(
        1 for x in items if x.reuse_count > 1
    )

    expansion_plan_strength_max = max(
        (x.expansion_strength for x in items),
        default=0.0,
    )

    expansion_readiness_score_max = max(
        (x.expansion_readiness_score for x in items),
        default=0.0,
    )

    # N7.2: expansion plan candidate 统计
    expansion_plan_candidate_count = len(expansion_plan_candidates)

    expansion_plan_candidate_ready_count = sum(
        1 for x in expansion_plan_candidates if x.plan_stage == "candidate"
    )

    expansion_candidate_strength_max = max(
        (x.expansion_strength for x in expansion_plan_candidates),
        default=0.0,
    )

    expansion_candidate_readiness_score_max = max(
        (x.expansion_readiness_score for x in expansion_plan_candidates),
        default=0.0,
    )

    expansion_candidate_from_export_count = sum(
        1 for x in expansion_plan_candidates if x.source_export_key
    )

    expansion_candidate_ready_flag = (
        expansion_plan_candidate_count > 0
        and expansion_plan_candidate_ready_count > 0
    )

    # N7.4: language render request registry 统计
    request_items = list(expansion_memory.language_render_request_registry.values())

    language_render_request_count = len(request_items)

    language_render_request_ready_count = sum(
        1 for x in request_items if x.request_stage == "ready"
    )

    language_render_request_reappeared_count = sum(
        1 for x in request_items if x.reuse_count > 1
    )

    language_render_strength_max = max(
        (x.render_strength for x in request_items),
        default=0.0,
    )

    language_render_readiness_score_max = max(
        (x.render_readiness_score for x in request_items),
        default=0.0,
    )

    language_render_request_ready_flag = (
        language_render_request_count > 0
        and language_render_request_ready_count > 0
    )

    # N7.4: language render request candidate 统计
    language_render_candidate_count = len(language_render_request_candidates)

    language_render_candidate_ready_count = sum(
        1 for x in language_render_request_candidates
        if x.request_stage == "candidate"
    )

    language_render_candidate_strength_max = max(
        (x.render_strength for x in language_render_request_candidates),
        default=0.0,
    )

    language_render_candidate_readiness_score_max = max(
        (x.render_readiness_score for x in language_render_request_candidates),
        default=0.0,
    )

    language_render_candidate_from_plan_count = sum(
        1 for x in language_render_request_candidates if x.source_plan_key
    )

    language_render_candidate_ready_flag = (
        language_render_candidate_count > 0
        and language_render_candidate_ready_count > 0
    )

    # N7.5: output trace registry 统计
    output_items = list(expansion_memory.output_trace_registry.values())

    output_trace_count = len(output_items)

    output_trace_ready_count = sum(
        1 for x in output_items if x.output_stage == "ready"
    )

    output_trace_reappeared_count = sum(
        1 for x in output_items if x.reuse_count > 1
    )

    output_trace_strength_max = max(
        (x.output_strength for x in output_items),
        default=0.0,
    )

    output_trace_readiness_score_max = max(
        (x.output_readiness_score for x in output_items),
        default=0.0,
    )

    output_trace_ready_flag = (
        output_trace_count > 0
        and output_trace_ready_count > 0
    )

    # N7.5: output trace candidate 统计
    output_trace_candidate_count = len(output_trace_candidates)

    output_trace_candidate_ready_count = sum(
        1 for x in output_trace_candidates if x.output_stage == "candidate"
    )

    output_trace_candidate_strength_max = max(
        (x.output_strength for x in output_trace_candidates),
        default=0.0,
    )

    output_trace_candidate_readiness_score_max = max(
        (x.output_readiness_score for x in output_trace_candidates),
        default=0.0,
    )

    output_trace_candidate_from_request_count = sum(
        1 for x in output_trace_candidates if x.source_request_key
    )

    output_trace_candidate_ready_flag = (
        output_trace_candidate_count > 0
        and output_trace_candidate_ready_count > 0
    )

    # N9.1.2: output text 相关统计
    items = expansion_memory.output_trace_registry.values()

    output_text_nonempty_count = sum(
        1 for x in items if x.output_text
    )

    output_trace_with_text_count = sum(
        1 for x in items if x.output_id and x.output_text
    )

    # N9.3.2: renderer_stub_output_count 只统计真正 rendered 且有 output_text 的
    renderer_stub_output_count = sum(
        1 for x in items
        if x.renderer_type == "deterministic_stub"
        and x.renderer_status == "rendered"
        and x.output_text
    )

    rendered_output_to_request_match_count = sum(
        1 for x in items
        if x.output_id and x.output_text
        and x.source_request_key in expansion_memory.language_render_request_registry
    )

    output_text_ready_flag = (
        output_trace_with_text_count > 0
        and rendered_output_to_request_match_count == output_trace_with_text_count
    )

    # N9.2.2: package 输入边界相关统计
    request_items = list(expansion_memory.language_render_request_registry.values())

    language_render_package_ready_count = sum(
        1 for x in request_items if x.request_stage == "ready"
    )

    output_trace_with_package_count = sum(
        1 for x in items if x.source_package_id
    )

    # N9.3.2: renderer_package_output_count 只统计真正 rendered 且有 source_package_id 的
    renderer_package_output_count = sum(
        1 for x in items
        if x.renderer_type == "deterministic_stub"
        and x.renderer_status == "rendered"
        and x.source_package_id
    )

    renderer_package_input_ready_flag = (
        output_trace_with_package_count > 0
        and output_trace_with_package_count == output_trace_count
    )

    # N9.3.2: bounded render window 相关统计
    render_window_top_k = RENDER_WINDOW_TOP_K

    render_window_included_count = sum(
        1 for x in items if x.render_window_included
    )

    render_window_skipped_count = sum(
        1 for x in items if x.renderer_status == "window_skipped"
    )

    render_window_text_count = sum(
        1 for x in items
        if x.render_window_included and x.output_text
    )

    render_window_ready_flag = (
        render_window_included_count > 0
        and render_window_text_count == render_window_included_count
        and len(list(items)) == output_trace_with_package_count
    )

    feedback_handoff_ready_flag = (
        output_trace_ready_flag
        and language_render_request_ready_flag
    )

    # N8.6: expansion readiness bias 统计
    bias_items = list(expansion_memory.expansion_readiness_bias_registry.values())

    expansion_readiness_bias_count = len(bias_items)

    expansion_readiness_bias_ready_count = sum(
        1 for x in bias_items if x.bias_stage == "ready"
    )

    expansion_readiness_bias_reappeared_count = sum(
        1 for x in bias_items if x.reuse_count > 1
    )

    expansion_feedback_bias_score_max = max(
        (x.feedback_bias_score for x in bias_items),
        default=0.0,
    )

    expansion_adjusted_readiness_score_max = max(
        (x.adjusted_readiness_score for x in bias_items),
        default=0.0,
    )

    expansion_base_readiness_score_max = max(
        (x.base_readiness_score for x in bias_items),
        default=0.0,
    )

    expansion_bias_to_plan_match_count = sum(
        1 for x in bias_items
        if x.target_plan_key in expansion_memory.expansion_plan_registry
    )

    expansion_readiness_bias_ready_flag = (
        expansion_readiness_bias_count > 0
        and expansion_readiness_bias_ready_count > 0
    )

    # N8.7: expansion readiness bias effect 统计
    effect_items = list(
        expansion_memory.expansion_readiness_bias_effect_registry.values()
    )

    expansion_bias_effect_count = len(effect_items)

    expansion_bias_effect_ready_count = sum(
        1 for x in effect_items if x.effect_stage == "ready"
    )

    expansion_bias_effect_reappeared_count = sum(
        1 for x in effect_items if x.reuse_count > 1
    )

    expansion_bias_rank_changed_count = sum(
        1 for x in effect_items if x.rank_delta != 0
    )

    expansion_bias_rank_improved_count = sum(
        1 for x in effect_items if x.rank_delta > 0
    )

    expansion_bias_rank_declined_count = sum(
        1 for x in effect_items if x.rank_delta < 0
    )

    expansion_bias_rank_delta_max = max(
        (x.rank_delta for x in effect_items),
        default=0,
    )

    expansion_bias_rank_delta_min = min(
        (x.rank_delta for x in effect_items),
        default=0,
    )

    expansion_bias_effect_to_plan_match_count = sum(
        1 for x in effect_items
        if x.target_plan_key in expansion_memory.expansion_plan_registry
    )

    expansion_bias_shadow_effect_ready_flag = (
        expansion_bias_effect_count > 0
        and expansion_bias_effect_ready_count > 0
        and expansion_bias_effect_to_plan_match_count == expansion_bias_effect_count
    )

    return {
        "expansion_plan_count": len(items),
        "expansion_plan_ready_count": expansion_plan_ready_count,
        "expansion_plan_reappeared_count": expansion_plan_reappeared_count,
        "expansion_plan_strength_max": expansion_plan_strength_max,
        "expansion_readiness_score_max": expansion_readiness_score_max,
        "expansion_plan_ready_flag": len(items) > 0 and expansion_plan_ready_count > 0,
        "expansion_memory_ready_flag": True,
        "expansion_plan_candidate_count": expansion_plan_candidate_count,
        "expansion_plan_candidate_ready_count": expansion_plan_candidate_ready_count,
        "expansion_candidate_strength_max": expansion_candidate_strength_max,
        "expansion_candidate_readiness_score_max": expansion_candidate_readiness_score_max,
        "expansion_candidate_from_export_count": expansion_candidate_from_export_count,
        "expansion_candidate_ready_flag": expansion_candidate_ready_flag,
        "language_render_request_count": language_render_request_count,
        "language_render_request_ready_count": language_render_request_ready_count,
        "language_render_request_reappeared_count": language_render_request_reappeared_count,
        "language_render_strength_max": language_render_strength_max,
        "language_render_readiness_score_max": language_render_readiness_score_max,
        "language_render_request_ready_flag": language_render_request_ready_flag,
        "language_render_candidate_count": language_render_candidate_count,
        "language_render_candidate_ready_count": language_render_candidate_ready_count,
        "language_render_candidate_strength_max": language_render_candidate_strength_max,
        "language_render_candidate_readiness_score_max": language_render_candidate_readiness_score_max,
        "language_render_candidate_from_plan_count": language_render_candidate_from_plan_count,
        "language_render_candidate_ready_flag": language_render_candidate_ready_flag,
        "output_trace_count": output_trace_count,
        "output_trace_ready_count": output_trace_ready_count,
        "output_trace_reappeared_count": output_trace_reappeared_count,
        "output_trace_strength_max": output_trace_strength_max,
        "output_trace_readiness_score_max": output_trace_readiness_score_max,
        "output_trace_ready_flag": output_trace_ready_flag,
        "output_trace_candidate_count": output_trace_candidate_count,
        "output_trace_candidate_ready_count": output_trace_candidate_ready_count,
        "output_trace_candidate_strength_max": output_trace_candidate_strength_max,
        "output_trace_candidate_readiness_score_max": output_trace_candidate_readiness_score_max,
        "output_trace_candidate_from_request_count": output_trace_candidate_from_request_count,
        "output_trace_candidate_ready_flag": output_trace_candidate_ready_flag,
        # N9.1.2: output text 相关统计
        "output_text_nonempty_count": output_text_nonempty_count,
        "output_trace_with_text_count": output_trace_with_text_count,
        "renderer_stub_output_count": renderer_stub_output_count,
        "rendered_output_to_request_match_count": rendered_output_to_request_match_count,
        "output_text_ready_flag": output_text_ready_flag,
        # N9.2.2: package 输入边界相关统计
        "language_render_package_ready_count": language_render_package_ready_count,
        "output_trace_with_package_count": output_trace_with_package_count,
        "renderer_package_output_count": renderer_package_output_count,
        "renderer_package_input_ready_flag": renderer_package_input_ready_flag,
        # N9.3.2: bounded render window 相关统计
        "render_window_top_k": render_window_top_k,
        "render_window_included_count": render_window_included_count,
        "render_window_skipped_count": render_window_skipped_count,
        "render_window_text_count": render_window_text_count,
        "render_window_ready_flag": render_window_ready_flag,
        "feedback_handoff_ready_flag": feedback_handoff_ready_flag,
        "expansion_readiness_bias_count": expansion_readiness_bias_count,
        "expansion_readiness_bias_ready_count": expansion_readiness_bias_ready_count,
        "expansion_readiness_bias_reappeared_count": expansion_readiness_bias_reappeared_count,
        "expansion_feedback_bias_score_max": expansion_feedback_bias_score_max,
        "expansion_adjusted_readiness_score_max": expansion_adjusted_readiness_score_max,
        "expansion_base_readiness_score_max": expansion_base_readiness_score_max,
        "expansion_bias_to_plan_match_count": expansion_bias_to_plan_match_count,
        "expansion_readiness_bias_ready_flag": expansion_readiness_bias_ready_flag,
        "expansion_bias_effect_count": expansion_bias_effect_count,
        "expansion_bias_effect_ready_count": expansion_bias_effect_ready_count,
        "expansion_bias_effect_reappeared_count": expansion_bias_effect_reappeared_count,
        "expansion_bias_rank_changed_count": expansion_bias_rank_changed_count,
        "expansion_bias_rank_improved_count": expansion_bias_rank_improved_count,
        "expansion_bias_rank_declined_count": expansion_bias_rank_declined_count,
        "expansion_bias_rank_delta_max": expansion_bias_rank_delta_max,
        "expansion_bias_rank_delta_min": expansion_bias_rank_delta_min,
        "expansion_bias_effect_to_plan_match_count": expansion_bias_effect_to_plan_match_count,
        "expansion_bias_shadow_effect_ready_flag": expansion_bias_shadow_effect_ready_flag,
        # N8.8.1: feedback adjustment 统计
        "expansion_feedback_adjusted_candidate_count": feedback_adjustment_summary.get("expansion_feedback_adjusted_candidate_count", 0),
        "expansion_feedback_adjustment_to_bias_match_count": feedback_adjustment_summary.get("expansion_feedback_adjustment_to_bias_match_count", 0),
        "expansion_feedback_adjustment_applied_count": feedback_adjustment_summary.get("expansion_feedback_adjustment_applied_count", 0),
        "expansion_feedback_adjustment_score_max": feedback_adjustment_summary.get("expansion_feedback_adjustment_score_max", 0.0),
        "expansion_feedback_adjusted_readiness_score_max": feedback_adjustment_summary.get("expansion_feedback_adjusted_readiness_score_max", 0.0),
        "expansion_feedback_candidate_adjustment_ready_flag": feedback_adjustment_summary.get("expansion_feedback_candidate_adjustment_ready_flag", False),
    }


def collect_feedback_trace_candidates(
    expansion_memory: ExpansionMemoryState,
    step_index: int,
) -> List[FeedbackTraceCandidate]:
    """
    N8.2 从 output_trace_registry 收集 FeedbackTraceCandidate。

    只读取 output_trace_registry。
    candidate 只作为本步临时变量。
    """
    candidates: List[FeedbackTraceCandidate] = []

    for item in expansion_memory.output_trace_registry.values():
        if item.output_stage != "ready":
            continue
        if item.output_readiness_score <= 0.0:
            continue
        if item.output_strength <= 0.0:
            continue
        if not item.output_signature:
            continue

        feedback_signature = item.output_signature
        feedback_key = build_feedback_trace_key(feedback_signature)

        candidates.append(
            FeedbackTraceCandidate(
                feedback_key=feedback_key,
                source_output_key=item.output_key,
                source_request_key=item.source_request_key,
                source_plan_key=item.source_plan_key,
                source_export_key=item.source_export_key,
                source_attractor_key=item.source_attractor_key,
                feedback_signature=feedback_signature,
                feedback_strength=item.output_strength,
                feedback_signal_type="internal_continuity",
                feedback_stage="candidate",
                last_seen_step=step_index,
            )
        )

    return candidates


def update_feedback_trace_registry(
    feedback_memory: FeedbackMemoryState,
    candidates: List[FeedbackTraceCandidate],
    step_index: int,
) -> FeedbackMemoryState:
    """
    N8.3 FeedbackTrace registry 写入。

    说明：
    - 只把本步 FeedbackTraceCandidate 写入 feedback_trace_registry
    - 同 feedback_key 复用旧 FeedbackTraceItem
    - 不反控 expansion / semantic / frame
    - 不计算 reward
    """
    new_feedback_registry = dict(feedback_memory.feedback_trace_registry)

    for item in candidates:
        key = item.feedback_key

        if key in new_feedback_registry:
            old_item = new_feedback_registry[key]

            new_feedback_registry[key] = FeedbackTraceItem(
                feedback_key=old_item.feedback_key,
                source_output_key=old_item.source_output_key,
                source_request_key=old_item.source_request_key,
                source_plan_key=old_item.source_plan_key,
                source_export_key=old_item.source_export_key,
                source_attractor_key=old_item.source_attractor_key,
                feedback_signature=old_item.feedback_signature,
                feedback_strength=item.feedback_strength,
                feedback_signal_type=old_item.feedback_signal_type,
                feedback_stage="ready",
                reuse_count=old_item.reuse_count + 1,
                first_seen_step=old_item.first_seen_step,
                last_seen_step=step_index,
            )
        else:
            new_feedback_registry[key] = FeedbackTraceItem(
                feedback_key=item.feedback_key,
                source_output_key=item.source_output_key,
                source_request_key=item.source_request_key,
                source_plan_key=item.source_plan_key,
                source_export_key=item.source_export_key,
                source_attractor_key=item.source_attractor_key,
                feedback_signature=item.feedback_signature,
                feedback_strength=item.feedback_strength,
                feedback_signal_type="internal_continuity",
                feedback_stage="ready",
                reuse_count=1,
                first_seen_step=step_index,
                last_seen_step=step_index,
            )

    return FeedbackMemoryState(
        feedback_trace_registry=new_feedback_registry,
        feedback_influence_registry=feedback_memory.feedback_influence_registry,
    )


def collect_feedback_influence_candidates(
    feedback_memory: FeedbackMemoryState,
    step_index: int,
) -> List[FeedbackInfluenceCandidate]:
    """
    N8.4 从 feedback_trace_registry 收集 FeedbackInfluenceCandidate。

    只读取 feedback_trace_registry。
    candidate 只作为本步临时变量。
    不写 influence registry。
    不改 expansion readiness。
    """
    candidates: List[FeedbackInfluenceCandidate] = []

    for item in feedback_memory.feedback_trace_registry.values():
        if item.feedback_stage != "ready":
            continue
        if item.feedback_strength <= 0.0:
            continue
        if item.feedback_signal_type != "internal_continuity":
            continue
        if not item.feedback_signature:
            continue

        influence_signature = item.feedback_signature
        influence_key = build_feedback_influence_key(influence_signature)

        candidates.append(
            FeedbackInfluenceCandidate(
                influence_key=influence_key,
                source_feedback_key=item.feedback_key,
                source_output_key=item.source_output_key,
                source_request_key=item.source_request_key,
                source_plan_key=item.source_plan_key,
                source_export_key=item.source_export_key,
                source_attractor_key=item.source_attractor_key,
                influence_signature=influence_signature,
                influence_strength=item.feedback_strength,
                influence_target_layer="expansion",
                influence_mode="readiness_bias",
                influence_stage="candidate",
                last_seen_step=step_index,
            )
        )

    return candidates


def update_feedback_influence_registry(
    feedback_memory: FeedbackMemoryState,
    candidates: List[FeedbackInfluenceCandidate],
    step_index: int,
) -> FeedbackMemoryState:
    """
    N8.5 FeedbackInfluence registry 写入。

    说明：
    - 只把本步 FeedbackInfluenceCandidate 写入 feedback_influence_registry
    - 同 influence_key 复用旧 FeedbackInfluenceItem
    - 不改 expansion readiness
    - 不反控主链
    """
    new_influence_registry = dict(feedback_memory.feedback_influence_registry)

    for item in candidates:
        key = item.influence_key

        if key in new_influence_registry:
            old_item = new_influence_registry[key]

            new_influence_registry[key] = FeedbackInfluenceItem(
                influence_key=old_item.influence_key,
                source_feedback_key=old_item.source_feedback_key,
                source_output_key=old_item.source_output_key,
                source_request_key=old_item.source_request_key,
                source_plan_key=old_item.source_plan_key,
                source_export_key=old_item.source_export_key,
                source_attractor_key=old_item.source_attractor_key,
                influence_signature=old_item.influence_signature,
                influence_strength=item.influence_strength,
                influence_target_layer=old_item.influence_target_layer,
                influence_mode=old_item.influence_mode,
                influence_stage="ready",
                reuse_count=old_item.reuse_count + 1,
                first_seen_step=old_item.first_seen_step,
                last_seen_step=step_index,
            )
        else:
            new_influence_registry[key] = FeedbackInfluenceItem(
                influence_key=item.influence_key,
                source_feedback_key=item.source_feedback_key,
                source_output_key=item.source_output_key,
                source_request_key=item.source_request_key,
                source_plan_key=item.source_plan_key,
                source_export_key=item.source_export_key,
                source_attractor_key=item.source_attractor_key,
                influence_signature=item.influence_signature,
                influence_strength=item.influence_strength,
                influence_target_layer="expansion",
                influence_mode="readiness_bias",
                influence_stage="ready",
                reuse_count=1,
                first_seen_step=step_index,
                last_seen_step=step_index,
            )

    return FeedbackMemoryState(
        feedback_trace_registry=feedback_memory.feedback_trace_registry,
        feedback_influence_registry=new_influence_registry,
    )


def update_expansion_readiness_bias_registry(
    expansion_memory: ExpansionMemoryState,
    feedback_memory: FeedbackMemoryState,
    step_index: int,
) -> ExpansionMemoryState:
    """
    N8.6 feedback influence -> expansion readiness bias。

    说明：
    - 只读 feedback_influence_registry 和 expansion_plan_registry
    - 只写 expansion_readiness_bias_registry
    - 不覆盖 ExpansionPlanItem.expansion_readiness_score
    - 不选择 plan
    """
    new_bias_registry = dict(expansion_memory.expansion_readiness_bias_registry)

    plan_by_key = expansion_memory.expansion_plan_registry

    for influence in feedback_memory.feedback_influence_registry.values():
        if influence.influence_stage != "ready":
            continue
        if influence.influence_target_layer != "expansion":
            continue
        if influence.influence_mode != "readiness_bias":
            continue
        if influence.influence_strength <= 0.0:
            continue
        if not influence.influence_signature:
            continue

        plan_key = influence.source_plan_key
        if plan_key not in plan_by_key:
            continue

        plan = plan_by_key[plan_key]
        if plan.plan_stage != "ready":
            continue
        if plan.expansion_readiness_score <= 0.0:
            continue

        base_readiness_score = plan.expansion_readiness_score
        feedback_bias_score = min(
            influence.influence_strength * 0.01,
            base_readiness_score * 0.10,
        )
        adjusted_readiness_score = base_readiness_score + feedback_bias_score

        bias_signature = influence.influence_signature
        bias_key = build_expansion_readiness_bias_key(bias_signature)

        if bias_key in new_bias_registry:
            old_item = new_bias_registry[bias_key]

            new_bias_registry[bias_key] = ExpansionReadinessBiasItem(
                bias_key=old_item.bias_key,
                target_plan_key=old_item.target_plan_key,
                source_influence_key=old_item.source_influence_key,
                source_feedback_key=old_item.source_feedback_key,
                source_export_key=old_item.source_export_key,
                bias_signature=old_item.bias_signature,
                base_readiness_score=base_readiness_score,
                feedback_bias_score=feedback_bias_score,
                adjusted_readiness_score=adjusted_readiness_score,
                bias_mode=old_item.bias_mode,
                bias_stage="ready",
                reuse_count=old_item.reuse_count + 1,
                first_seen_step=old_item.first_seen_step,
                last_seen_step=step_index,
            )
        else:
            new_bias_registry[bias_key] = ExpansionReadinessBiasItem(
                bias_key=bias_key,
                target_plan_key=plan.plan_key,
                source_influence_key=influence.influence_key,
                source_feedback_key=influence.source_feedback_key,
                source_export_key=influence.source_export_key,
                bias_signature=bias_signature,
                base_readiness_score=base_readiness_score,
                feedback_bias_score=feedback_bias_score,
                adjusted_readiness_score=adjusted_readiness_score,
                bias_mode="feedback_readiness_bias",
                bias_stage="ready",
                reuse_count=1,
                first_seen_step=step_index,
                last_seen_step=step_index,
            )

    return ExpansionMemoryState(
        expansion_plan_registry=expansion_memory.expansion_plan_registry,
        language_render_request_registry=expansion_memory.language_render_request_registry,
        output_trace_registry=expansion_memory.output_trace_registry,
        expansion_readiness_bias_registry=new_bias_registry,
        expansion_readiness_bias_effect_registry=expansion_memory.expansion_readiness_bias_effect_registry,
    )


def update_expansion_readiness_bias_effect_registry(
    expansion_memory: ExpansionMemoryState,
    step_index: int,
) -> ExpansionMemoryState:
    """
    N8.7 expansion readiness bias shadow observation。

    说明：
    - 只读 expansion_plan_registry / expansion_readiness_bias_registry
    - 只写 expansion_readiness_bias_effect_registry
    - 只做 shadow rank observation
    - 不选择 plan
    - 不回写 plan readiness
    """
    new_effect_registry = dict(
        expansion_memory.expansion_readiness_bias_effect_registry
    )

    ready_plans = [
        item for item in expansion_memory.expansion_plan_registry.values()
        if item.plan_stage == "ready"
        and item.expansion_readiness_score > 0.0
    ]

    ready_bias_items = [
        item for item in expansion_memory.expansion_readiness_bias_registry.values()
        if item.bias_stage == "ready"
        and item.target_plan_key in expansion_memory.expansion_plan_registry
        and item.base_readiness_score > 0.0
        and item.adjusted_readiness_score > 0.0
    ]

    if not ready_plans or not ready_bias_items:
        return ExpansionMemoryState(
            expansion_plan_registry=expansion_memory.expansion_plan_registry,
            language_render_request_registry=expansion_memory.language_render_request_registry,
            output_trace_registry=expansion_memory.output_trace_registry,
            expansion_readiness_bias_registry=expansion_memory.expansion_readiness_bias_registry,
            expansion_readiness_bias_effect_registry=new_effect_registry,
        )

    base_rank_by_plan_key = {
        item.plan_key: rank
        for rank, item in enumerate(
            sorted(
                ready_plans,
                key=lambda x: x.expansion_readiness_score,
                reverse=True,
            ),
            start=1,
        )
    }

    adjusted_rank_by_plan_key = {
        item.target_plan_key: rank
        for rank, item in enumerate(
            sorted(
                ready_bias_items,
                key=lambda x: x.adjusted_readiness_score,
                reverse=True,
            ),
            start=1,
        )
    }

    for item in ready_bias_items:
        plan_key = item.target_plan_key

        if plan_key not in base_rank_by_plan_key:
            continue
        if plan_key not in adjusted_rank_by_plan_key:
            continue

        base_rank = base_rank_by_plan_key[plan_key]
        adjusted_rank = adjusted_rank_by_plan_key[plan_key]
        rank_delta = base_rank - adjusted_rank

        effect_signature = item.bias_signature
        effect_key = build_expansion_readiness_bias_effect_key(effect_signature)

        if effect_key in new_effect_registry:
            old_item = new_effect_registry[effect_key]

            new_effect_registry[effect_key] = ExpansionReadinessBiasEffectItem(
                effect_key=old_item.effect_key,
                target_plan_key=old_item.target_plan_key,
                source_bias_key=old_item.source_bias_key,
                effect_signature=old_item.effect_signature,
                base_readiness_score=item.base_readiness_score,
                feedback_bias_score=item.feedback_bias_score,
                adjusted_readiness_score=item.adjusted_readiness_score,
                base_rank=base_rank,
                adjusted_rank=adjusted_rank,
                rank_delta=rank_delta,
                effect_mode=old_item.effect_mode,
                effect_stage="ready",
                reuse_count=old_item.reuse_count + 1,
                first_seen_step=old_item.first_seen_step,
                last_seen_step=step_index,
            )
        else:
            new_effect_registry[effect_key] = ExpansionReadinessBiasEffectItem(
                effect_key=effect_key,
                target_plan_key=plan_key,
                source_bias_key=item.bias_key,
                effect_signature=effect_signature,
                base_readiness_score=item.base_readiness_score,
                feedback_bias_score=item.feedback_bias_score,
                adjusted_readiness_score=item.adjusted_readiness_score,
                base_rank=base_rank,
                adjusted_rank=adjusted_rank,
                rank_delta=rank_delta,
                effect_mode="shadow_rank_observation",
                effect_stage="ready",
                reuse_count=1,
                first_seen_step=step_index,
                last_seen_step=step_index,
            )

    return ExpansionMemoryState(
        expansion_plan_registry=expansion_memory.expansion_plan_registry,
        language_render_request_registry=expansion_memory.language_render_request_registry,
        output_trace_registry=expansion_memory.output_trace_registry,
        expansion_readiness_bias_registry=expansion_memory.expansion_readiness_bias_registry,
        expansion_readiness_bias_effect_registry=new_effect_registry,
    )


def compute_feedback_memory_summary(
    feedback_memory: FeedbackMemoryState,
    feedback_trace_candidates: Optional[List[FeedbackTraceCandidate]] = None,
    feedback_influence_candidates: Optional[List[FeedbackInfluenceCandidate]] = None,
) -> dict:
    """
    N8 feedback memory summary。
    """
    if feedback_trace_candidates is None:
        feedback_trace_candidates = []

    if feedback_influence_candidates is None:
        feedback_influence_candidates = []
    items = list(feedback_memory.feedback_trace_registry.values())

    feedback_trace_ready_count = sum(
        1 for x in items if x.feedback_stage == "ready"
    )

    feedback_trace_reappeared_count = sum(
        1 for x in items if x.reuse_count > 1
    )

    feedback_strength_max = max(
        (x.feedback_strength for x in items),
        default=0.0,
    )

    # N8.2: feedback trace candidate 统计
    feedback_trace_candidate_count = len(feedback_trace_candidates)

    feedback_trace_candidate_ready_count = sum(
        1 for x in feedback_trace_candidates if x.feedback_stage == "candidate"
    )

    feedback_candidate_strength_max = max(
        (x.feedback_strength for x in feedback_trace_candidates),
        default=0.0,
    )

    feedback_candidate_from_output_count = sum(
        1 for x in feedback_trace_candidates if x.source_output_key
    )

    feedback_candidate_ready_flag = (
        feedback_trace_candidate_count > 0
        and feedback_trace_candidate_ready_count > 0
    )

    # N8.4: feedback influence candidate 统计
    feedback_influence_candidate_count = len(feedback_influence_candidates)

    feedback_influence_candidate_ready_count = sum(
        1 for x in feedback_influence_candidates
        if x.influence_stage == "candidate"
    )

    feedback_influence_strength_max = max(
        (x.influence_strength for x in feedback_influence_candidates),
        default=0.0,
    )

    feedback_influence_from_feedback_count = sum(
        1 for x in feedback_influence_candidates
        if x.source_feedback_key
    )

    feedback_influence_target_expansion_count = sum(
        1 for x in feedback_influence_candidates
        if x.influence_target_layer == "expansion"
    )

    feedback_influence_candidate_ready_flag = (
        feedback_influence_candidate_count > 0
        and feedback_influence_candidate_ready_count > 0
    )

    # N8.5: feedback influence registry 统计
    influence_items = list(feedback_memory.feedback_influence_registry.values())

    feedback_influence_count = len(influence_items)

    feedback_influence_ready_count = sum(
        1 for x in influence_items if x.influence_stage == "ready"
    )

    feedback_influence_reappeared_count = sum(
        1 for x in influence_items if x.reuse_count > 1
    )

    feedback_influence_strength_max = max(
        (x.influence_strength for x in influence_items),
        default=0.0,
    )

    feedback_influence_target_expansion_registry_count = sum(
        1 for x in influence_items if x.influence_target_layer == "expansion"
    )

    feedback_influence_ready_flag = (
        feedback_influence_count > 0
        and feedback_influence_ready_count > 0
    )

    return {
        "feedback_trace_count": len(items),
        "feedback_trace_ready_count": feedback_trace_ready_count,
        "feedback_trace_reappeared_count": feedback_trace_reappeared_count,
        "feedback_strength_max": feedback_strength_max,
        "feedback_memory_ready_flag": True,
        "feedback_trace_candidate_count": feedback_trace_candidate_count,
        "feedback_trace_candidate_ready_count": feedback_trace_candidate_ready_count,
        "feedback_candidate_strength_max": feedback_candidate_strength_max,
        "feedback_candidate_from_output_count": feedback_candidate_from_output_count,
        "feedback_candidate_ready_flag": feedback_candidate_ready_flag,
        "feedback_influence_candidate_count": feedback_influence_candidate_count,
        "feedback_influence_candidate_ready_count": feedback_influence_candidate_ready_count,
        "feedback_influence_strength_max": feedback_influence_strength_max,
        "feedback_influence_from_feedback_count": feedback_influence_from_feedback_count,
        "feedback_influence_target_expansion_count": feedback_influence_target_expansion_count,
        "feedback_influence_candidate_ready_flag": feedback_influence_candidate_ready_flag,
        "feedback_influence_count": feedback_influence_count,
        "feedback_influence_ready_count": feedback_influence_ready_count,
        "feedback_influence_reappeared_count": feedback_influence_reappeared_count,
        "feedback_influence_strength_max": feedback_influence_strength_max,
        "feedback_influence_target_expansion_registry_count": feedback_influence_target_expansion_registry_count,
        "feedback_influence_ready_flag": feedback_influence_ready_flag,
    }


# ============================================================
# 7. 摘要输出
# ============================================================

def compute_hierarchy_summary(
    hierarchy: HierarchyState,
) -> dict:
    """
    计算高层主导读数，只做观测，不做控制。
    
    输出至少包含以下字段：
    
    chunk 层：
    - alive_chunk_count
    - top_chunk_id
    - top_chunk_occupancy
    - second_chunk_occupancy
    - chunk_gap
    
    path 层：
    - alive_path_count
    - top_path_id
    - top_path_occupancy
    - second_path_occupancy
    - path_gap
    
    规则：
    A. 只统计 alive=True 的 chunk/path
    B. top1 / top2 都按 occupancy 排序
    C. 若只有 1 个 alive 主体：
       - second_xxx_occupancy = 0.0
       - gap = top1 - 0.0
    D. 若没有 alive 主体：
       - id = -1
       - occupancy = 0.0
       - gap = 0.0
    
    gap 口径统一为：
    - gap = top1 - top2
    """
    # Chunk 层统计
    alive_chunks = [c for c in hierarchy.chunk_registry.values() if c.alive]
    alive_chunk_count = len(alive_chunks)
    
    if alive_chunk_count == 0:
        top_chunk_id = -1
        top_chunk_occupancy = 0.0
        second_chunk_occupancy = 0.0
        chunk_gap = 0.0
    else:
        # 按 occupancy 从高到低排序
        sorted_chunks = sorted(alive_chunks, key=lambda c: c.occupancy, reverse=True)
        top_chunk_id = sorted_chunks[0].chunk_id
        top_chunk_occupancy = sorted_chunks[0].occupancy
        
        if alive_chunk_count >= 2:
            second_chunk_occupancy = sorted_chunks[1].occupancy
        else:
            second_chunk_occupancy = 0.0
        
        chunk_gap = top_chunk_occupancy - second_chunk_occupancy
    
    # Path 层统计
    alive_paths = [p for p in hierarchy.path_registry.values() if p.alive]
    alive_path_count = len(alive_paths)
    
    if alive_path_count == 0:
        top_path_id = -1
        top_path_occupancy = 0.0
        second_path_occupancy = 0.0
        path_gap = 0.0
    else:
        # 按 occupancy 从高到低排序
        sorted_paths = sorted(alive_paths, key=lambda p: p.occupancy, reverse=True)
        top_path_id = sorted_paths[0].path_id
        top_path_occupancy = sorted_paths[0].occupancy
        
        if alive_path_count >= 2:
            second_path_occupancy = sorted_paths[1].occupancy
        else:
            second_path_occupancy = 0.0
        
        path_gap = top_path_occupancy - second_path_occupancy
    
    return {
        'alive_chunk_count': alive_chunk_count,
        'top_chunk_id': top_chunk_id,
        'top_chunk_occupancy': top_chunk_occupancy,
        'second_chunk_occupancy': second_chunk_occupancy,
        'chunk_gap': chunk_gap,
        'top_chunk_hold_trace': hierarchy.chunk_registry[top_chunk_id].hold_trace if top_chunk_id != -1 else 0,
        'top_chunk_pressure_trace': hierarchy.chunk_registry[top_chunk_id].pressure_trace if top_chunk_id != -1 else 0,
        'alive_path_count': alive_path_count,
        'top_path_id': top_path_id,
        'top_path_occupancy': top_path_occupancy,
        'second_path_occupancy': second_path_occupancy,
        'path_gap': path_gap,
        'relation_count': len(hierarchy.relation_records),
        'continuation_relation_count': sum(1 for r in hierarchy.relation_records if r.relation_type == "continuation"),
        'active_relation_count': sum(1 for r in hierarchy.relation_records if r.active),
        'inactive_relation_count': sum(1 for r in hierarchy.relation_records if not r.active),
        'relation_trace_count': len(hierarchy.relation_traces),
        'regrouped_relation_count': sum(1 for r in hierarchy.relation_records if r.regrouped_from_trace),
        'relation_pressure_count': sum(1 for r in hierarchy.relation_records if r.pressure_trace > 0),
        'relation_release_count': len(hierarchy.relation_traces),
    }


def get_holder_snapshot(hierarchy: HierarchyState) -> dict:
    """
    轻量 holder/path 读数函数，只扫描一次 alive path。
    
    返回字段：
    - holder_path_id: 当前 top path_id（若无则为 -1）
    - path_gap: top1 与 top2 occupancy 差值
    - alive_path_count: alive path 数量
    - top_path_occupancy: top path 的 occupancy
    """
    # 只扫描一次 alive path
    alive_paths = [p for p in hierarchy.path_registry.values() if p.alive]
    alive_path_count = len(alive_paths)
    
    if alive_path_count == 0:
        return {
            'holder_path_id': -1,
            'path_gap': 0.0,
            'alive_path_count': 0,
            'top_path_occupancy': 0.0,
        }
    
    # 按 occupancy 排序一次
    sorted_paths = sorted(alive_paths, key=lambda p: p.occupancy, reverse=True)
    top_path_id = sorted_paths[0].path_id
    top_path_occupancy = sorted_paths[0].occupancy
    
    if alive_path_count >= 2:
        second_path_occupancy = sorted_paths[1].occupancy
    else:
        second_path_occupancy = 0.0
    
    path_gap = top_path_occupancy - second_path_occupancy
    
    return {
        'holder_path_id': top_path_id,
        'path_gap': path_gap,
        'alive_path_count': alive_path_count,
        'top_path_occupancy': top_path_occupancy,
    }


def update_high_level_holder_counts(
    hierarchy: HierarchyState,
    path_pressure_gap_min: float = PATH_PRESSURE_GAP_MIN,
) -> HierarchyState:
    """
    Path 层持有（hold）与积累（accumulation）机制：
    
    - hold_count = 主体对高层位置的连续持有（holding）
    - pressure_count = 主体在持有过程中的释放压力积累（accumulation）
    - pressure_count 与 unit 层 fatigue 属于同类慢变量（slow variable）
    - 只是层级不同，不应再被写成完全异质概念
    
    规则：
    A. 调用 get_holder_snapshot(hierarchy)
       取 holder_path_id = snapshot['holder_path_id']
       取 path_gap = snapshot['path_gap']
    
    B. 构造新的 path_registry（不要原地改旧对象）
    
    C. 只对 alive=True 的 path 更新计数
       alive=False 的 path：hold_count / pressure_count 保持原值不变
    
    D. 对每个 alive path：
       - 若 path.path_id == holder_path_id：
         - hold_count = old_hold_count + 1（持有累积）
         - 如果 path_gap >= path_pressure_gap_min：
             pressure_count = old_pressure_count + 1（压力积累）
         - 否则：
             pressure_count = old_pressure_count
       - 若 path.path_id != holder_path_id：
         - hold_count = 0（失去持有）
         - pressure_count = max(old_pressure_count - 1, 0)（压力衰减）
    
    E. 返回新的 HierarchyState
    """
    # A. 获取当前 holder 信息
    snapshot = get_holder_snapshot(hierarchy)
    holder_path_id = snapshot['holder_path_id']
    path_gap = snapshot['path_gap']
    
    # B. 构造新的 path_registry
    new_path_registry: dict[int, PathState] = {}
    
    for pid, path in hierarchy.path_registry.items():
        if not path.alive:
            # C. alive=False 的 path，保持原值不变
            new_path_registry[pid] = PathState(
                path_id=path.path_id,
                current_chunk_id=path.current_chunk_id,
                history_chunk_ids=path.history_chunk_ids,
                occupancy=path.occupancy,
                age=path.age,
                alive=False,
                hold_count=path.hold_count,
                pressure_count=path.pressure_count,
            )
        else:
            # D. alive=True 的 path，更新计数
            if path.path_id == holder_path_id:
                # Holder path
                new_hold_count = path.hold_count + 1
                if path_gap >= path_pressure_gap_min:
                    new_pressure_count = path.pressure_count + 1
                else:
                    new_pressure_count = path.pressure_count
            else:
                # Non-holder path
                new_hold_count = 0
                new_pressure_count = max(path.pressure_count - 1, 0)
            
            new_path_registry[pid] = PathState(
                path_id=path.path_id,
                current_chunk_id=path.current_chunk_id,
                history_chunk_ids=path.history_chunk_ids,
                occupancy=path.occupancy,
                age=path.age,
                alive=True,
                hold_count=new_hold_count,
                pressure_count=new_pressure_count,
            )
    
    # E. 返回新的 HierarchyState
    return HierarchyState(
        chunk_registry=hierarchy.chunk_registry,
        next_chunk_id=hierarchy.next_chunk_id,
        path_registry=new_path_registry,
        next_path_id=hierarchy.next_path_id,
        relation_records=hierarchy.relation_records,
        next_relation_id=hierarchy.next_relation_id,
        relation_traces=hierarchy.relation_traces,
    )


# Release Identity 边界说明：
# - release 使 holder path 失活，但不删除该主体记录
# - release 后的新 holder 不是原 holder 的连续复活，而是新的高层主体占位
# - holder path 保持 alive=False，保留 path_id 与 history_chunk_ids
def apply_high_level_release(
    hierarchy: HierarchyState,
    step_index: int,
    obs: ObserveState,
    path_release_hold_min: int = PATH_RELEASE_HOLD_MIN,
    path_release_pressure_min: int = PATH_RELEASE_PRESSURE_MIN,
) -> Tuple[HierarchyState, ObserveState]:
    """
    Path 层释放（release）机制：
    
    - release = 高层主体释放事件
    - 是高层持有被打断，不是主体被删除
    - release 使 holder path 失活（alive=False），但不删除该主体记录
    - 这是积累到一定程度后的自然释放，与 unit 层 collapse 属于同类事件
    
    应用高层 release 机制。
    
    规则：
    A. 调用 get_holder_snapshot(hierarchy)
       取 holder_path_id = snapshot['holder_path_id']
    
    B. 若 holder_path_id == -1 或不在 path_registry 中，直接返回原值
    
    C. 取 holder_path = hierarchy.path_registry[holder_path_id]
    
    D. release_event 触发条件：
       - holder_path.alive is True
       - holder_path.hold_count >= path_release_hold_min
       - holder_path.pressure_count >= path_release_pressure_min
    
    E. 若满足条件，执行 release：
       1) 构造新的 path_registry
       2) 只修改 holder path：
          - alive = False
          - hold_count = 0
          - pressure_count = 0
          - history_chunk_ids 只保留最后 2 个 chunk
          - current_chunk_id, occupancy, age 保持原值
       3) 其他 path 完全保持原值
       4) 更新 obs：
          - high_level_release_count += 1
          - high_level_release_steps.append(step_index)
          - last_release_step = step_index
    
    F. 返回新的 hierarchy 和更新后的 obs
    """
    # A. 获取当前 holder 信息
    snapshot = get_holder_snapshot(hierarchy)
    holder_path_id = snapshot['holder_path_id']
    
    # B. 检查 holder_path_id 是否有效
    if holder_path_id == -1 or holder_path_id not in hierarchy.path_registry:
        return hierarchy, obs
    
    # C. 取 holder path
    holder_path = hierarchy.path_registry[holder_path_id]
    
    # D. 检查 release 触发条件
    if not (holder_path.alive and 
            holder_path.hold_count >= path_release_hold_min and 
            holder_path.pressure_count >= path_release_pressure_min):
        # 不满足条件，返回原值
        return hierarchy, obs
    
    # E. 触发 release_event
    # 1) 构造新的 path_registry
    new_path_registry: dict[int, PathState] = {}
    
    for pid, path in hierarchy.path_registry.items():
        if pid == holder_path_id:
            # 2) 修改 holder path
            kept_history = holder_path.history_chunk_ids[-2:] if len(holder_path.history_chunk_ids) >= 2 else holder_path.history_chunk_ids
            
            new_path_registry[pid] = PathState(
                path_id=holder_path.path_id,
                current_chunk_id=holder_path.current_chunk_id,
                history_chunk_ids=kept_history,
                occupancy=holder_path.occupancy,
                age=holder_path.age,
                alive=False,
                hold_count=0,
                pressure_count=0,
            )
        else:
            # 3) 其他 path 保持原值
            new_path_registry[pid] = PathState(
                path_id=path.path_id,
                current_chunk_id=path.current_chunk_id,
                history_chunk_ids=path.history_chunk_ids,
                occupancy=path.occupancy,
                age=path.age,
                alive=path.alive,
                hold_count=path.hold_count,
                pressure_count=path.pressure_count,
            )
    
    # 4) 更新 obs
    new_obs = replace(
        obs,
        high_level_release_count=obs.high_level_release_count + 1,
        high_level_release_steps=obs.high_level_release_steps + [step_index],
        last_release_step=step_index,
        holder_changed_after_release_pending=True,
        released_holder_path_id=holder_path_id,
    )
    
    # F. 返回新的 hierarchy 和更新后的 obs
    new_hierarchy = HierarchyState(
        chunk_registry=hierarchy.chunk_registry,
        next_chunk_id=hierarchy.next_chunk_id,
        path_registry=new_path_registry,
        next_path_id=hierarchy.next_path_id,
        relation_records=hierarchy.relation_records,
        next_relation_id=hierarchy.next_relation_id,
        relation_traces=hierarchy.relation_traces,
        relation_trace_keys=hierarchy.relation_trace_keys,
    )
    
    return new_hierarchy, new_obs


def update_high_level_reappearance_tracking(
    hierarchy: HierarchyState,
    obs: ObserveState,
    step_index: int,
) -> ObserveState:
    """
    Path 层再出现（reappearance）机制：
    
    - 新 holder 出现 = 高层再出现（reappearance）
    - 不是原 holder 复活，而是新的高层主体位点占据形成
    - 这是释放后的新一轮高层主体竞争开始
    - 与 unit 层 rebirth 属于同类事件，只是层级不同
    
    更新高层 reappearance 追踪：记录 release 后新 holder 出现的步数。
    
    规则：
    A. 若 obs.holder_changed_after_release_pending is False，直接返回 obs
    
    B. 调用 get_holder_snapshot(hierarchy)
       取 current_holder_path_id = snapshot['holder_path_id']
    
    C. “新 holder 出现”的判定必须同时满足：
       - current_holder_path_id != -1
       - current_holder_path_id != obs.released_holder_path_id
       - obs.last_release_step is not None
       - step_index > obs.last_release_step（排除同一步切换）
    
    D. 若不满足，返回原 obs
    
    E. 若满足：
       - collapse_to_new_holder_steps.append(step_index - obs.last_release_step)
       - holder_changed_after_release_pending = False
       - released_holder_path_id = -1
    """
    # A. 检查是否处于 pending 状态
    if not obs.holder_changed_after_release_pending:
        return obs
    
    # B. 获取当前 holder
    snapshot = get_holder_snapshot(hierarchy)
    current_holder_path_id = snapshot['holder_path_id']
    
    # C. 检查新 holder 出现条件
    if (current_holder_path_id == -1 or 
        current_holder_path_id == obs.released_holder_path_id or
        obs.last_release_step is None or
        step_index <= obs.last_release_step):
        # 不满足条件，返回原 obs
        return obs
    
    # E. 新 holder 出现，更新统计
    steps_since_release = step_index - obs.last_release_step
    
    new_obs = replace(
        obs,
        collapse_to_new_holder_steps=obs.collapse_to_new_holder_steps + [steps_since_release],
        holder_changed_after_release_pending=False,
        released_holder_path_id=-1,
    )
    
    return new_obs


def summary(state: SystemState, metrics: RunMetrics, obs: ObserveState) -> str:
    """
    系统状态摘要输出函数。
    
    关系闭环读数映射：
    - active_relation_count → hold
    - relation_pressure_count → accumulation
    - relation_release_count → release（当前使用 relation_traces 数量作为最小代理读数）
    - regrouped_relation_count → reappearance
    """
    # N4 最终 summary 打印收口：只打印核心字段
    N4_PRINT_KEYS = [
        "short_memory_count",
        "family_count",
        "slow_memory_count",
        "attractor_prestate_registry_count",
        "family_established_flag",
        "slow_memory_established_flag",
        "attractor_prestate_established_flag",
        "n4_memory_chain_ready_flag",
        "mature_family_count",
        "quality_path_id_like_ratio",
        "slow_memory_reappeared_ratio",
        "slow_memory_ready_for_attractor_count",
        "attractor_prestate_ready_count",
        "attractor_prestate_multi_anchor_count",
        "attractor_prestate_cross_event_count",
    ]
    q = extract_q(state.units)
    dom_id = int(np.argmax(q))

    # 计算 path 统计（只保留 latest_path_length）
    alive_paths = [p for p in state.hierarchy.path_registry.values() if p.alive]
    latest_path_length = max((len(p.history_chunk_ids) for p in alive_paths), default=0)
    
    # 调用 compute_hierarchy_summary 获取高层读数
    hierarchy_summary = compute_hierarchy_summary(state.hierarchy)
    
    # 计算 holder 统计
    holder_path_id = hierarchy_summary['top_path_id']
    if holder_path_id != -1 and holder_path_id in state.hierarchy.path_registry:
        holder_hold_count = state.hierarchy.path_registry[holder_path_id].hold_count
        holder_pressure_count = state.hierarchy.path_registry[holder_path_id].pressure_count
    else:
        holder_hold_count = 0
        holder_pressure_count = 0

    lines = [
        "=== N2 SUMMARY ===",
        f"step_index: {state.step_index}",
        f"cycle_index: {state.phase.cycle_index}",
        f"dominant_unit_id: {dom_id}",
        f"dominant_q: {float(np.max(q)):.12f}",
        f"min_q: {float(np.min(q)):.12f}",
        f"collapse_count: {metrics.collapse_count}",
        f"dominant_switch_count: {metrics.dominant_switch_count}",
        f"cycle_count: {metrics.cycle_count}",
        f"unit_count: {len(state.units)}",
        f"mean_q: {1.0 / len(state.units):.12f}",
        f"chunk_count: {len(state.hierarchy.chunk_registry)}",
        f"path_count: {len(state.hierarchy.path_registry)}",
        "",
        "=== N3 HIERARCHY SUMMARY ===",
        f"alive_chunk_count: {hierarchy_summary['alive_chunk_count']}",
        f"alive_path_count: {hierarchy_summary['alive_path_count']}",
        f"top_chunk_occupancy: {hierarchy_summary['top_chunk_occupancy']:.12f}",
        f"top_path_occupancy: {hierarchy_summary['top_path_occupancy']:.12f}",
        f"chunk_gap: {hierarchy_summary['chunk_gap']:.12f}",
        f"path_gap: {hierarchy_summary['path_gap']:.12f}",
        f"latest_path_length: {latest_path_length}",
        f"dominant_chunk_switch_count: {obs.dominant_chunk_switch_count}",
        f"dominant_path_switch_count: {obs.dominant_path_switch_count}",
        f"current_dominant_chunk_run_length: {obs.current_dominant_chunk_run_length}",
        f"current_dominant_path_run_length: {obs.current_dominant_path_run_length}",
        f"max_dominant_chunk_run_length: {obs.max_dominant_chunk_run_length}",
        f"max_dominant_path_run_length: {obs.max_dominant_path_run_length}",
        f"top_chunk_hold_trace: {hierarchy_summary['top_chunk_hold_trace']}",
        f"top_chunk_pressure_trace: {hierarchy_summary['top_chunk_pressure_trace']}",
        f"current_dominant_chunk_pressure_run_length: {obs.current_dominant_chunk_pressure_run_length}",
        f"max_dominant_chunk_pressure_run_length: {obs.max_dominant_chunk_pressure_run_length}",
        f"relation_count: {hierarchy_summary['relation_count']}",
        f"continuation_relation_count: {hierarchy_summary['continuation_relation_count']}",
        f"active_relation_count: {hierarchy_summary['active_relation_count']}",
        f"inactive_relation_count: {hierarchy_summary['inactive_relation_count']}",
        f"relation_trace_count: {hierarchy_summary['relation_trace_count']}",
        f"regrouped_relation_count: {hierarchy_summary['regrouped_relation_count']}",
        f"relation_pressure_count: {hierarchy_summary['relation_pressure_count']}",
        f"relation_release_count: {hierarchy_summary['relation_release_count']}",
        f"holder_path_id: {hierarchy_summary['top_path_id']}",
        f"holder_hold_count: {holder_hold_count}",
        f"holder_pressure_count: {holder_pressure_count}",
        f"high_level_release_count: {obs.high_level_release_count}",
    ]
    
    # Registry size summary
    registry_size_summary = compute_registry_size_summary(state.hierarchy)
    lines.extend([
        f"chunk_registry_count: {registry_size_summary['chunk_registry_count']}",
        f"alive_chunk_count: {registry_size_summary['alive_chunk_count']}",
        f"inactive_chunk_count: {registry_size_summary['inactive_chunk_count']}",
        f"path_registry_count: {registry_size_summary['path_registry_count']}",
        f"alive_path_count: {registry_size_summary['alive_path_count']}",
        f"inactive_path_count: {registry_size_summary['inactive_path_count']}",
    ])
    
    # Structure memory summary (N4 interface)
    structure_memory_summary = compute_structure_memory_summary(state.structure_memory)
    
    # N4.1.1: short_memory candidate summary (只读打印)
    short_memory_candidates = collect_short_memory_candidates(state, obs)
    short_memory_candidate_summary = compute_short_memory_candidate_summary(short_memory_candidates)
    
    # N4.1.2: short_memory 正式观测（真实写入后的状态）
    short_memory_summary = compute_short_memory_summary(state.structure_memory)
    
    # N4.2.1: family candidate 观测（只读，从 short_memory 压缩）
    family_candidates = collect_family_candidates_from_short_memory(state.structure_memory)
    family_candidate_summary = compute_family_candidate_summary(family_candidates)
    
    # N4.2.2: family_registry 正式观测（真写入后的状态）
    family_registry_summary = compute_family_registry_summary(state.structure_memory)
    
    # N4.2.3.1: family 证据结构读数
    family_evidence_structure_summary = compute_family_evidence_structure_summary(state.structure_memory)
    
    # N4.2.3.2: family 成立判据 summary
    family_establishment_summary = compute_family_establishment_summary(state.structure_memory)
    
    # N4.2.3.3: family quality 收口 summary
    family_quality_summary = compute_family_quality_summary(state.structure_memory)
    
    # N4.3.1: slow_memory candidate 观测（只读，从 family_registry 提取）
    slow_candidates = collect_slow_memory_candidates_from_family_registry(state.structure_memory)
    slow_candidate_summary = compute_slow_memory_candidate_summary(slow_candidates)
    
    # N4.3.2: slow_memory 正式观测（真写入后的状态）
    slow_memory_summary = compute_slow_memory_summary(state.structure_memory)
    
    # N4.3.3: slow_memory 跨轮成立判据 summary
    slow_memory_establishment_summary = compute_slow_memory_establishment_summary(
        structure_memory=state.structure_memory,
        candidate_count=len(slow_candidates),
    )
    
    # N4.4.1: attractor_prestate candidate 观测（只读，从 slow_memory 聚合）
    attractor_prestate_candidates = collect_attractor_prestate_candidates_from_slow_memory(state.structure_memory)
    attractor_prestate_candidate_summary = compute_attractor_prestate_candidate_summary(attractor_prestate_candidates)
    
    # N4.4.2: attractor_prestate_registry 正式观测（真写入后的状态）
    attractor_prestate_registry_summary = compute_attractor_prestate_registry_summary(state.structure_memory)
    
    # N4.4.3: attractor_prestate 成立判据 summary
    attractor_prestate_establishment_summary = compute_attractor_prestate_establishment_summary(state.structure_memory)
    
    # 合并所有 N4 summary 到一个字典
    all_n4_summary = {}
    all_n4_summary.update(structure_memory_summary)
    all_n4_summary.update(short_memory_candidate_summary)
    all_n4_summary.update(short_memory_summary)
    all_n4_summary.update(family_candidate_summary)
    all_n4_summary.update(family_registry_summary)
    all_n4_summary.update(family_evidence_structure_summary)
    all_n4_summary.update(family_establishment_summary)
    all_n4_summary.update(family_quality_summary)
    all_n4_summary.update(slow_candidate_summary)
    all_n4_summary.update(slow_memory_summary)
    all_n4_summary.update(slow_memory_establishment_summary)
    all_n4_summary.update(attractor_prestate_candidate_summary)
    all_n4_summary.update(attractor_prestate_registry_summary)
    all_n4_summary.update(attractor_prestate_establishment_summary)
    
    # 只打印 N4_PRINT_KEYS 中指定的字段
    n4_lines = []
    for key in N4_PRINT_KEYS:
        if key in all_n4_summary:
            value = all_n4_summary[key]
            if isinstance(value, float):
                n4_lines.append(f"{key}: {value:.6f}")
            else:
                n4_lines.append(f"{key}: {value}")
    
    # 将 N4 summary 添加到 lines
    if n4_lines:
        lines.extend(["", "=== N4 MEMORY SUMMARY ==="] + n4_lines)
    
    # N5.1: 新增 frame summary 区块
    frame_memory_summary = compute_frame_memory_summary(state.frame_memory)
    
    lines.extend([
        "",
        "=== N5 FRAME SUMMARY ===",
        f"frame_count: {frame_memory_summary['frame_count']}",
        f"active_frame_count: {frame_memory_summary['active_frame_count']}",
        f"current_frame_id: {frame_memory_summary['current_frame_id']}",
        f"frame_strength_max: {frame_memory_summary['frame_strength_max']:.6f}",
        f"frame_last_seen_step_max: {frame_memory_summary['frame_last_seen_step_max']}",
        f"frame_memory_ready_flag: {frame_memory_summary['frame_memory_ready_flag']}",
        f"frame_total_age: {frame_memory_summary['frame_total_age']}",
        f"frame_current_signature_length: {frame_memory_summary['frame_current_signature_length']}",
        f"holder_frame_count: {frame_memory_summary['holder_frame_count']}",
        f"release_frame_count: {frame_memory_summary['release_frame_count']}",
        f"regroup_frame_count: {frame_memory_summary['regroup_frame_count']}",
        f"weak_frame_count: {frame_memory_summary['weak_frame_count']}",
        f"trace_frame_count: {frame_memory_summary['trace_frame_count']}",
        f"frame_reappeared_count: {frame_memory_summary['frame_reappeared_count']}",
        f"frame_key_index_count: {frame_memory_summary['frame_key_index_count']}",
        f"frame_write_ready_flag: {frame_memory_summary['frame_write_ready_flag']}",
        f"frame_to_prestate_match_count: {frame_memory_summary['frame_to_prestate_match_count']}",
        f"activated_prestate_count: {frame_memory_summary['activated_prestate_count']}",
        f"frame_activation_strength_max: {frame_memory_summary['frame_activation_strength_max']:.6f}",
        f"frame_activation_reappeared_count: {frame_memory_summary['frame_activation_reappeared_count']}",
        f"active_frame_with_prestate_count: {frame_memory_summary['active_frame_with_prestate_count']}",
        f"frame_prestate_activation_ready_flag: {frame_memory_summary['frame_prestate_activation_ready_flag']}",
        f"frame_flow_transition_count: {frame_memory_summary['frame_flow_transition_count']}",
        f"frame_flow_continuation_count: {frame_memory_summary['frame_flow_continuation_count']}",
        f"frame_flow_switch_count: {frame_memory_summary['frame_flow_switch_count']}",
        f"frame_flow_empty_count: {frame_memory_summary['frame_flow_empty_count']}",
        f"frame_flow_shared_prestate_max: {frame_memory_summary['frame_flow_shared_prestate_max']}",
        f"frame_flow_strength_max: {frame_memory_summary['frame_flow_strength_max']:.6f}",
        f"frame_flow_continuity_ratio: {frame_memory_summary['frame_flow_continuity_ratio']:.6f}",
        f"last_active_frame_count: {frame_memory_summary['last_active_frame_count']}",
        f"last_active_prestate_count: {frame_memory_summary['last_active_prestate_count']}",
        f"frame_flow_established_flag: {frame_memory_summary['frame_flow_established_flag']}",
    ])
    
    # N5.5: 新增 consistency summary 区块
    lines.extend([
        "",
        "=== N5 CONSISTENCY SUMMARY ===",
        f"frame_key_index_missing_count: {frame_memory_summary['frame_key_index_missing_count']}",
        f"frame_key_index_orphan_count: {frame_memory_summary['frame_key_index_orphan_count']}",
        f"frame_key_mismatch_count: {frame_memory_summary['frame_key_mismatch_count']}",
        f"frame_key_index_consistent_flag: {frame_memory_summary['frame_key_index_consistent_flag']}",
        f"activation_frame_ref_invalid_count: {frame_memory_summary['activation_frame_ref_invalid_count']}",
        f"active_prestate_key_ref_invalid_count: {frame_memory_summary['active_prestate_key_ref_invalid_count']}",
        f"flow_frame_ref_invalid_count: {frame_memory_summary['flow_frame_ref_invalid_count']}",
        f"flow_prestate_ref_invalid_count: {frame_memory_summary['flow_prestate_ref_invalid_count']}",
        f"last_active_frame_ref_invalid_count: {frame_memory_summary['last_active_frame_ref_invalid_count']}",
        f"last_active_prestate_ref_invalid_count: {frame_memory_summary['last_active_prestate_ref_invalid_count']}",
        f"frame_memory_consistency_ready_flag: {frame_memory_summary['frame_memory_consistency_ready_flag']}",
    ])
    
    # N6 SEMANTIC SUMMARY
    semantic_memory_summary = compute_semantic_memory_summary(state.semantic_memory)
    lines.extend([
        "",
        "=== N6 SEMANTIC SUMMARY ===",
        f"semantic_binding_count: {semantic_memory_summary['semantic_binding_count']}",
        f"semantic_attractor_count: {semantic_memory_summary['semantic_attractor_count']}",
        f"semantic_binding_stable_count: {semantic_memory_summary['semantic_binding_stable_count']}",
        f"semantic_binding_weak_count: {semantic_memory_summary['semantic_binding_weak_count']}",
        f"semantic_binding_reappeared_count: {semantic_memory_summary['semantic_binding_reappeared_count']}",
        f"semantic_binding_strength_max: {semantic_memory_summary['semantic_binding_strength_max']:.6f}",
        f"semantic_binding_last_seen_step_max: {semantic_memory_summary['semantic_binding_last_seen_step_max']}",
        f"semantic_binding_from_flow_count: {semantic_memory_summary['semantic_binding_from_flow_count']}",
        f"semantic_binding_from_activation_count: {semantic_memory_summary['semantic_binding_from_activation_count']}",
        f"semantic_label_nonempty_count: {semantic_memory_summary['semantic_label_nonempty_count']}",
        f"semantic_binding_ready_flag: {semantic_memory_summary['semantic_binding_ready_flag']}",
        # N6.2 稳定性字段
        f"semantic_stability_stable_count: {semantic_memory_summary['semantic_stability_stable_count']}",
        f"semantic_stability_candidate_count: {semantic_memory_summary['semantic_stability_candidate_count']}",
        f"semantic_stability_weak_count: {semantic_memory_summary['semantic_stability_weak_count']}",
        f"semantic_stability_score_max: {semantic_memory_summary['semantic_stability_score_max']:.6f}",
        f"semantic_stability_score_mean: {semantic_memory_summary['semantic_stability_score_mean']:.6f}",
        f"semantic_persistent_binding_count: {semantic_memory_summary['semantic_persistent_binding_count']}",
        f"semantic_flow_supported_binding_count: {semantic_memory_summary['semantic_flow_supported_binding_count']}",
        f"semantic_activation_dense_binding_count: {semantic_memory_summary['semantic_activation_dense_binding_count']}",
        f"semantic_stability_ready_flag: {semantic_memory_summary['semantic_stability_ready_flag']}",
        # N6.3 attractor 字段
        f"semantic_attractor_strength_max: {semantic_memory_summary['semantic_attractor_strength_max']:.6f}",
        f"semantic_attractor_strength_mean: {semantic_memory_summary['semantic_attractor_strength_mean']:.6f}",
        f"semantic_attractor_stable_count: {semantic_memory_summary['semantic_attractor_stable_count']}",
        f"semantic_attractor_candidate_count: {semantic_memory_summary['semantic_attractor_candidate_count']}",
        f"semantic_attractor_multi_binding_count: {semantic_memory_summary['semantic_attractor_multi_binding_count']}",
        f"semantic_attractor_flow_supported_count: {semantic_memory_summary['semantic_attractor_flow_supported_count']}",
        f"semantic_attractor_ready_for_expansion_count: {semantic_memory_summary['semantic_attractor_ready_for_expansion_count']}",
        f"semantic_attractor_established_flag: {semantic_memory_summary['semantic_attractor_established_flag']}",
        # N6.4 export 字段
        f"semantic_export_count: {semantic_memory_summary['semantic_export_count']}",
        f"semantic_export_ready_count: {semantic_memory_summary['semantic_export_ready_count']}",
        f"semantic_export_strength_max: {semantic_memory_summary['semantic_export_strength_max']:.6f}",
        f"semantic_export_strength_mean: {semantic_memory_summary['semantic_export_strength_mean']:.6f}",
        f"semantic_expansion_readiness_score_max: {semantic_memory_summary['semantic_expansion_readiness_score_max']:.6f}",
        f"semantic_expansion_readiness_score_mean: {semantic_memory_summary['semantic_expansion_readiness_score_mean']:.6f}",
        f"semantic_export_from_stable_attractor_count: {semantic_memory_summary['semantic_export_from_stable_attractor_count']}",
        f"semantic_export_ready_flag: {semantic_memory_summary['semantic_export_ready_flag']}",
    ])
    
    # N6.5: 新增 consistency summary 区块
    lines.extend([
        "",
        "=== N6 CONSISTENCY SUMMARY ===",
        f"semantic_binding_key_mismatch_count: {semantic_memory_summary['semantic_binding_key_mismatch_count']}",
        f"semantic_attractor_key_mismatch_count: {semantic_memory_summary['semantic_attractor_key_mismatch_count']}",
        f"semantic_export_key_mismatch_count: {semantic_memory_summary['semantic_export_key_mismatch_count']}",
        f"semantic_attractor_source_semantic_ref_invalid_count: {semantic_memory_summary['semantic_attractor_source_semantic_ref_invalid_count']}",
        f"semantic_attractor_source_prestate_ref_invalid_count: {semantic_memory_summary['semantic_attractor_source_prestate_ref_invalid_count']}",
        f"semantic_export_attractor_ref_invalid_count: {semantic_memory_summary['semantic_export_attractor_ref_invalid_count']}",
        f"semantic_export_source_semantic_ref_invalid_count: {semantic_memory_summary['semantic_export_source_semantic_ref_invalid_count']}",
        f"semantic_export_source_prestate_ref_invalid_count: {semantic_memory_summary['semantic_export_source_prestate_ref_invalid_count']}",
        f"semantic_registry_consistent_flag: {semantic_memory_summary['semantic_registry_consistent_flag']}",
        f"semantic_reference_consistent_flag: {semantic_memory_summary['semantic_reference_consistent_flag']}",
        f"semantic_label_clean_flag: {semantic_memory_summary['semantic_label_clean_flag']}",
        f"semantic_memory_consistency_ready_flag: {semantic_memory_summary['semantic_memory_consistency_ready_flag']}",
    ])
    
    # N7.1: 新增 expansion summary 区块
    base_expansion_plan_candidates_for_summary = collect_expansion_plan_candidates(
        semantic_memory=state.semantic_memory,
        step_index=state.step_index,
    )

    # N8.8.1：feedback bias -> ExpansionPlanCandidate readiness (summary 观测)
    adjusted_expansion_plan_candidates_for_summary, feedback_adjustment_summary_for_summary = apply_feedback_bias_to_expansion_plan_candidates(
        candidates=base_expansion_plan_candidates_for_summary,
        expansion_memory=state.expansion_memory,
    )

    language_render_request_candidates_for_summary = collect_language_render_request_candidates(
        expansion_memory=state.expansion_memory,
        step_index=state.step_index,
    )

    output_trace_candidates_for_summary = collect_output_trace_candidates(
        expansion_memory=state.expansion_memory,
        step_index=state.step_index,
    )

    expansion_memory_summary = compute_expansion_memory_summary(
        expansion_memory=state.expansion_memory,
        expansion_plan_candidates=adjusted_expansion_plan_candidates_for_summary,
        language_render_request_candidates=language_render_request_candidates_for_summary,
        output_trace_candidates=output_trace_candidates_for_summary,
        feedback_adjustment_summary=feedback_adjustment_summary_for_summary,
    )
    lines.extend([
        "",
        "=== N7 EXPANSION SUMMARY ===",
        f"expansion_plan_count: {expansion_memory_summary['expansion_plan_count']}",
        f"expansion_plan_ready_count: {expansion_memory_summary['expansion_plan_ready_count']}",
        f"expansion_plan_reappeared_count: {expansion_memory_summary['expansion_plan_reappeared_count']}",
        f"expansion_plan_strength_max: {expansion_memory_summary['expansion_plan_strength_max']:.6f}",
        f"expansion_readiness_score_max: {expansion_memory_summary['expansion_readiness_score_max']:.6f}",
        f"expansion_plan_ready_flag: {expansion_memory_summary['expansion_plan_ready_flag']}",
        f"expansion_memory_ready_flag: {expansion_memory_summary['expansion_memory_ready_flag']}",
        f"expansion_plan_candidate_count: {expansion_memory_summary['expansion_plan_candidate_count']}",
        f"expansion_plan_candidate_ready_count: {expansion_memory_summary['expansion_plan_candidate_ready_count']}",
        f"expansion_candidate_strength_max: {expansion_memory_summary['expansion_candidate_strength_max']:.6f}",
        f"expansion_candidate_readiness_score_max: {expansion_memory_summary['expansion_candidate_readiness_score_max']:.6f}",
        f"expansion_candidate_from_export_count: {expansion_memory_summary['expansion_candidate_from_export_count']}",
        f"expansion_candidate_ready_flag: {expansion_memory_summary['expansion_candidate_ready_flag']}",
        f"language_render_request_count: {expansion_memory_summary['language_render_request_count']}",
        f"language_render_request_ready_count: {expansion_memory_summary['language_render_request_ready_count']}",
        f"language_render_request_reappeared_count: {expansion_memory_summary['language_render_request_reappeared_count']}",
        f"language_render_strength_max: {expansion_memory_summary['language_render_strength_max']:.6f}",
        f"language_render_readiness_score_max: {expansion_memory_summary['language_render_readiness_score_max']:.6f}",
        f"language_render_request_ready_flag: {expansion_memory_summary['language_render_request_ready_flag']}",
        f"language_render_candidate_count: {expansion_memory_summary['language_render_candidate_count']}",
        f"language_render_candidate_ready_count: {expansion_memory_summary['language_render_candidate_ready_count']}",
        f"language_render_candidate_strength_max: {expansion_memory_summary['language_render_candidate_strength_max']:.6f}",
        f"language_render_candidate_readiness_score_max: {expansion_memory_summary['language_render_candidate_readiness_score_max']:.6f}",
        f"language_render_candidate_from_plan_count: {expansion_memory_summary['language_render_candidate_from_plan_count']}",
        f"language_render_candidate_ready_flag: {expansion_memory_summary['language_render_candidate_ready_flag']}",
        f"output_trace_count: {expansion_memory_summary['output_trace_count']}",
        f"output_trace_ready_count: {expansion_memory_summary['output_trace_ready_count']}",
        f"output_trace_reappeared_count: {expansion_memory_summary['output_trace_reappeared_count']}",
        f"output_trace_strength_max: {expansion_memory_summary['output_trace_strength_max']:.6f}",
        f"output_trace_readiness_score_max: {expansion_memory_summary['output_trace_readiness_score_max']:.6f}",
        f"output_trace_ready_flag: {expansion_memory_summary['output_trace_ready_flag']}",
        f"output_trace_candidate_count: {expansion_memory_summary['output_trace_candidate_count']}",
        f"output_trace_candidate_ready_count: {expansion_memory_summary['output_trace_candidate_ready_count']}",
        f"output_trace_candidate_strength_max: {expansion_memory_summary['output_trace_candidate_strength_max']:.6f}",
        f"output_trace_candidate_readiness_score_max: {expansion_memory_summary['output_trace_candidate_readiness_score_max']:.6f}",
        f"output_trace_candidate_from_request_count: {expansion_memory_summary['output_trace_candidate_from_request_count']}",
        f"output_trace_candidate_ready_flag: {expansion_memory_summary['output_trace_candidate_ready_flag']}",
        # N9.1.2: output text 相关统计
        f"output_text_nonempty_count: {expansion_memory_summary['output_text_nonempty_count']}",
        f"output_trace_with_text_count: {expansion_memory_summary['output_trace_with_text_count']}",
        f"renderer_stub_output_count: {expansion_memory_summary['renderer_stub_output_count']}",
        f"rendered_output_to_request_match_count: {expansion_memory_summary['rendered_output_to_request_match_count']}",
        f"output_text_ready_flag: {expansion_memory_summary['output_text_ready_flag']}",
        # N9.2.2: package 输入边界相关统计
        f"language_render_package_ready_count: {expansion_memory_summary['language_render_package_ready_count']}",
        f"output_trace_with_package_count: {expansion_memory_summary['output_trace_with_package_count']}",
        f"renderer_package_output_count: {expansion_memory_summary['renderer_package_output_count']}",
        f"renderer_package_input_ready_flag: {expansion_memory_summary['renderer_package_input_ready_flag']}",
        # N9.3.2: bounded render window 相关统计
        f"render_window_top_k: {expansion_memory_summary['render_window_top_k']}",
        f"render_window_included_count: {expansion_memory_summary['render_window_included_count']}",
        f"render_window_skipped_count: {expansion_memory_summary['render_window_skipped_count']}",
        f"render_window_text_count: {expansion_memory_summary['render_window_text_count']}",
        f"render_window_ready_flag: {expansion_memory_summary['render_window_ready_flag']}",
        f"feedback_handoff_ready_flag: {expansion_memory_summary['feedback_handoff_ready_flag']}",
        f"expansion_readiness_bias_count: {expansion_memory_summary['expansion_readiness_bias_count']}",
        f"expansion_readiness_bias_ready_count: {expansion_memory_summary['expansion_readiness_bias_ready_count']}",
        f"expansion_readiness_bias_reappeared_count: {expansion_memory_summary['expansion_readiness_bias_reappeared_count']}",
        f"expansion_feedback_bias_score_max: {expansion_memory_summary['expansion_feedback_bias_score_max']:.6f}",
        f"expansion_base_readiness_score_max: {expansion_memory_summary['expansion_base_readiness_score_max']:.6f}",
        f"expansion_adjusted_readiness_score_max: {expansion_memory_summary['expansion_adjusted_readiness_score_max']:.6f}",
        f"expansion_bias_to_plan_match_count: {expansion_memory_summary['expansion_bias_to_plan_match_count']}",
        f"expansion_readiness_bias_ready_flag: {expansion_memory_summary['expansion_readiness_bias_ready_flag']}",
        f"expansion_bias_effect_count: {expansion_memory_summary['expansion_bias_effect_count']}",
        f"expansion_bias_effect_ready_count: {expansion_memory_summary['expansion_bias_effect_ready_count']}",
        f"expansion_bias_effect_reappeared_count: {expansion_memory_summary['expansion_bias_effect_reappeared_count']}",
        f"expansion_bias_rank_changed_count: {expansion_memory_summary['expansion_bias_rank_changed_count']}",
        f"expansion_bias_rank_improved_count: {expansion_memory_summary['expansion_bias_rank_improved_count']}",
        f"expansion_bias_rank_declined_count: {expansion_memory_summary['expansion_bias_rank_declined_count']}",
        f"expansion_bias_rank_delta_max: {expansion_memory_summary['expansion_bias_rank_delta_max']}",
        f"expansion_bias_rank_delta_min: {expansion_memory_summary['expansion_bias_rank_delta_min']}",
        f"expansion_bias_effect_to_plan_match_count: {expansion_memory_summary['expansion_bias_effect_to_plan_match_count']}",
        f"expansion_bias_shadow_effect_ready_flag: {expansion_memory_summary['expansion_bias_shadow_effect_ready_flag']}",
        # N8.8.1: feedback adjustment 打印
        f"expansion_feedback_adjusted_candidate_count: {expansion_memory_summary['expansion_feedback_adjusted_candidate_count']}",
        f"expansion_feedback_adjustment_to_bias_match_count: {expansion_memory_summary['expansion_feedback_adjustment_to_bias_match_count']}",
        f"expansion_feedback_adjustment_applied_count: {expansion_memory_summary['expansion_feedback_adjustment_applied_count']}",
        f"expansion_feedback_adjustment_score_max: {expansion_memory_summary['expansion_feedback_adjustment_score_max']:.6f}",
        f"expansion_feedback_adjusted_readiness_score_max: {expansion_memory_summary['expansion_feedback_adjusted_readiness_score_max']:.6f}",
        f"expansion_feedback_candidate_adjustment_ready_flag: {expansion_memory_summary['expansion_feedback_candidate_adjustment_ready_flag']}",
    ])

    # N8.1: 新增 feedback summary 区块
    feedback_trace_candidates_for_summary = collect_feedback_trace_candidates(
        expansion_memory=state.expansion_memory,
        step_index=state.step_index,
    )

    feedback_influence_candidates_for_summary = collect_feedback_influence_candidates(
        feedback_memory=state.feedback_memory,
        step_index=state.step_index,
    )

    feedback_memory_summary = compute_feedback_memory_summary(
        feedback_memory=state.feedback_memory,
        feedback_trace_candidates=feedback_trace_candidates_for_summary,
        feedback_influence_candidates=feedback_influence_candidates_for_summary,
    )

    lines.extend([
        "",
        "=== N8 FEEDBACK SUMMARY ===",
        f"feedback_trace_count: {feedback_memory_summary['feedback_trace_count']}",
        f"feedback_trace_ready_count: {feedback_memory_summary['feedback_trace_ready_count']}",
        f"feedback_trace_reappeared_count: {feedback_memory_summary['feedback_trace_reappeared_count']}",
        f"feedback_strength_max: {feedback_memory_summary['feedback_strength_max']:.6f}",
        f"feedback_memory_ready_flag: {feedback_memory_summary['feedback_memory_ready_flag']}",
        f"feedback_trace_candidate_count: {feedback_memory_summary['feedback_trace_candidate_count']}",
        f"feedback_trace_candidate_ready_count: {feedback_memory_summary['feedback_trace_candidate_ready_count']}",
        f"feedback_candidate_strength_max: {feedback_memory_summary['feedback_candidate_strength_max']:.6f}",
        f"feedback_candidate_from_output_count: {feedback_memory_summary['feedback_candidate_from_output_count']}",
        f"feedback_candidate_ready_flag: {feedback_memory_summary['feedback_candidate_ready_flag']}",
        f"feedback_influence_candidate_count: {feedback_memory_summary['feedback_influence_candidate_count']}",
        f"feedback_influence_candidate_ready_count: {feedback_memory_summary['feedback_influence_candidate_ready_count']}",
        f"feedback_influence_strength_max: {feedback_memory_summary['feedback_influence_strength_max']:.6f}",
        f"feedback_influence_from_feedback_count: {feedback_memory_summary['feedback_influence_from_feedback_count']}",
        f"feedback_influence_target_expansion_count: {feedback_memory_summary['feedback_influence_target_expansion_count']}",
        f"feedback_influence_candidate_ready_flag: {feedback_memory_summary['feedback_influence_candidate_ready_flag']}",
        f"feedback_influence_count: {feedback_memory_summary['feedback_influence_count']}",
        f"feedback_influence_ready_count: {feedback_memory_summary['feedback_influence_ready_count']}",
        f"feedback_influence_reappeared_count: {feedback_memory_summary['feedback_influence_reappeared_count']}",
        f"feedback_influence_strength_max: {feedback_memory_summary['feedback_influence_strength_max']:.6f}",
        f"feedback_influence_target_expansion_registry_count: {feedback_memory_summary['feedback_influence_target_expansion_registry_count']}",
        f"feedback_influence_ready_flag: {feedback_memory_summary['feedback_influence_ready_flag']}",
    ])
    
    # N3.3.3: 新增高层闭环区块
    high_level_loop_established = (
        obs.high_level_release_count >= 2
        and len(obs.collapse_to_new_holder_steps) >= 2
    )
    
    lines.extend([
        "",
        "=== N3.3 HIGH-LEVEL LOOP SUMMARY ===",
        f"collapse_to_new_holder_steps: {obs.collapse_to_new_holder_steps}",
        f"high_level_loop_established: {high_level_loop_established}",
    ])
    
    # N0.2.2: 新增 unit 层闭环摘要区块
    lines.extend([
        "",
        "=== N0.2 UNIT LOOP SUMMARY ===",
        f"current_dominant_unit_run_length: {obs.current_dominant_unit_run_length}",
        f"max_dominant_unit_run_length: {obs.max_dominant_unit_run_length}",
        f"current_dominant_unit_fatigue_rise_run_length: {obs.current_dominant_unit_fatigue_rise_run_length}",
        f"max_dominant_unit_fatigue_rise_run_length: {obs.max_dominant_unit_fatigue_rise_run_length}",
        f"unit_release_count: {obs.unit_release_count}",
        f"unit_reappearance_count: {obs.unit_reappearance_count}",
        f"unit_hold_lengths_before_collapse: {obs.unit_hold_lengths_before_collapse}",
    ])
    
    return "\n".join(lines)


def normalized_entropy(q: np.ndarray) -> float:
    q = np.asarray(q, dtype=float)
    q = np.clip(q, 1e-15, 1.0)
    h = -float(np.sum(q * np.log(q)))
    h_max = math.log(len(q))
    if h_max <= 0.0:
        return 0.0
    return h / h_max


def uniformity_score(q: np.ndarray) -> float:
    q = np.asarray(q, dtype=float)
    n = len(q)
    if n <= 1:
        return 1.0
    uniform_q = np.full(n, 1.0 / n, dtype=float)
    l1 = float(np.sum(np.abs(q - uniform_q)))
    l1_max = 2.0 - 2.0 / n
    if l1_max <= 0.0:
        return 1.0
    score = 1.0 - (l1 / l1_max)
    return max(0.0, min(1.0, score))


def finalize_observe_state(
    obs: ObserveState,
) -> Tuple[
    ObserveState,
    Optional[float],
    Optional[float],
    Optional[float],
    Optional[float],
    Optional[float],
    Optional[float],
    Optional[float],
    Optional[float],
    Optional[float],
    Optional[float],
    Optional[float],
    Optional[float],
    Optional[float],
    bool,
    List[str],
]:
    """
    最终统计计算与状态判定：收口所有运行结束后的统计分析逻辑。
    
    Returns:
        obs: 更新后的观察状态（包含最终判定的 established 标志）
        collapse_interval_mean
        collapse_interval_std
        head_to_collapse_mean
        head_to_collapse_std
        collapse_to_reopen_mean
        collapse_to_reopen_std
        cycle_peak_q_std
        cycle_peak_gap_std
        cycle_peak_fatigue_std
        mean_unit_count
        mean_mean_q
        cycle_peak_unit_count_mean
        handoff_score
        handoff_ready_flag
        handoff_reasons
    """
    # replication_established 判定
    if (
        obs.collapse_count >= 3
        and len(obs.collapse_intervals) >= 2
        and len(obs.head_to_collapse_steps) >= 2
        and len(obs.collapse_to_reopen_steps) >= 2
    ):
        obs.replication_established = True

    # 区间统计量计算
    collapse_interval_mean: Optional[float] = None
    collapse_interval_std: Optional[float] = None
    head_to_collapse_mean: Optional[float] = None
    head_to_collapse_std: Optional[float] = None
    collapse_to_reopen_mean: Optional[float] = None
    collapse_to_reopen_std: Optional[float] = None
    cycle_peak_q_std: Optional[float] = None
    cycle_peak_gap_std: Optional[float] = None
    cycle_peak_fatigue_std: Optional[float] = None
    mean_unit_count: Optional[float] = None
    mean_mean_q: Optional[float] = None
    cycle_peak_unit_count_mean: Optional[float] = None
    handoff_score: Optional[float] = None
    handoff_reasons: List[str] = []

    if obs.collapse_intervals:
        collapse_interval_mean = float(np.mean(obs.collapse_intervals))
        collapse_interval_std = float(np.std(obs.collapse_intervals))

    if obs.head_to_collapse_steps:
        head_to_collapse_mean = float(np.mean(obs.head_to_collapse_steps))
        head_to_collapse_std = float(np.std(obs.head_to_collapse_steps))

    if obs.collapse_to_reopen_steps:
        collapse_to_reopen_mean = float(np.mean(obs.collapse_to_reopen_steps))
        collapse_to_reopen_std = float(np.std(obs.collapse_to_reopen_steps))

    if obs.cycle_peak_q_values:
        cycle_peak_q_std = float(np.std(obs.cycle_peak_q_values))

    if obs.cycle_peak_gap_values:
        cycle_peak_gap_std = float(np.std(obs.cycle_peak_gap_values))

    if obs.cycle_peak_fatigue_values:
        cycle_peak_fatigue_std = float(np.std(obs.cycle_peak_fatigue_values))

    if obs.unit_count_values:
        mean_unit_count = float(np.mean(obs.unit_count_values))

    if obs.mean_q_values:
        mean_mean_q = float(np.mean(obs.mean_q_values))

    if obs.cycle_peak_unit_count_values:
        cycle_peak_unit_count_mean = float(np.mean(obs.cycle_peak_unit_count_values))

    # N2.2 交接评分计算
    A = 0  # dispersal_accumulated
    if (
        obs.unit_count_values
        and obs.unit_count_values[-1] > obs.unit_count_values[0]
        and obs.mean_q_values
        and obs.mean_q_values[-1] < obs.mean_q_values[0]
    ):
        A = 1

    B = 0  # local_ring_preserved
    if obs.collapse_count >= 2 and obs.ring_count >= 2:
        B = 1

    C = 0  # peak_q_weakened
    if len(obs.cycle_peak_q_values) >= 4:
        mid = len(obs.cycle_peak_q_values) // 2
        first_half = obs.cycle_peak_q_values[:mid]
        second_half = obs.cycle_peak_q_values[mid:]
        if np.mean(second_half) < np.mean(first_half):
            C = 1

    D = 0  # peak_gap_weakened
    if len(obs.cycle_peak_gap_values) >= 4:
        mid = len(obs.cycle_peak_gap_values) // 2
        first_half = obs.cycle_peak_gap_values[:mid]
        second_half = obs.cycle_peak_gap_values[mid:]
        if np.mean(second_half) < np.mean(first_half):
            D = 1

    handoff_score = (A + B + C + D) / 4.0
    obs.handoff_score_values.append(handoff_score)
    
    # 明确规则：四个条件全部满足才 ready
    obs.handoff_ready_flag = (A == 1 and B == 1 and C == 1 and D == 1)
    
    # 生成交接理由列表
    if A == 1:
        handoff_reasons.append("dispersal_accumulated")
    if B == 1:
        handoff_reasons.append("local_ring_preserved")
    if C == 1:
        handoff_reasons.append("peak_q_weakened")
    if D == 1:
        handoff_reasons.append("peak_gap_weakened")
    
    obs.handoff_reasons = handoff_reasons

    # stability_established 判定
    if (
        obs.replication_established
        and collapse_interval_std is not None
        and head_to_collapse_std is not None
        and collapse_to_reopen_std is not None
        and cycle_peak_q_std is not None
        and cycle_peak_gap_std is not None
        and cycle_peak_fatigue_std is not None
    ):
        obs.stability_established = True

    # uniformity_established 判定
    if len(obs.cycle_uniformity_values) >= 3:
        if obs.cycle_uniformity_values[-1] > obs.cycle_uniformity_values[0]:
            obs.uniformity_established = True

    # entropy_trend_established 判定
    if len(obs.cycle_entropy_values) >= 3:
        if obs.cycle_entropy_values[-1] > obs.cycle_entropy_values[0]:
            obs.entropy_trend_established = True

    return (
        obs,
        collapse_interval_mean,
        collapse_interval_std,
        head_to_collapse_mean,
        head_to_collapse_std,
        collapse_to_reopen_mean,
        collapse_to_reopen_std,
        cycle_peak_q_std,
        cycle_peak_gap_std,
        cycle_peak_fatigue_std,
        mean_unit_count,
        mean_mean_q,
        cycle_peak_unit_count_mean,
        handoff_score,
        obs.handoff_ready_flag,
        handoff_reasons,
    )


def update_hierarchy_dominance_tracking(
    obs: ObserveState,
    hierarchy: HierarchyState,
) -> ObserveState:
    """
    根据当前 hierarchy 的 dominant 结果，更新高层主导切换与 run_length。
    
    内部规则：
    A. 调用 compute_hierarchy_summary(hierarchy)
       取 current_top_chunk_id 和 current_top_path_id
    
    B. 处理 chunk dominant：
       - 若 current_top_chunk_id == -1：run_length=0，不加 switch
       - 若与 prev_dominant_chunk_id 相同：run_length += 1
       - 若不同：switch_count += 1，run_length = 1，更新 prev_dominant_chunk_id
       - 更新 max_dominant_chunk_run_length
       - 优先读取 top chunk 的 hold_trace 作为 current_dominant_chunk_run_length
       - 读取 top chunk 的 pressure_trace 作为 current_dominant_chunk_pressure_run_length
       - 维护 max_dominant_chunk_pressure_run_length
    
    C. 处理 path dominant（规则与 chunk 完全对称）
    
    返回更新后的 obs
    """
    # A. 获取当前 dominant 信息
    hierarchy_summary = compute_hierarchy_summary(hierarchy)
    current_top_chunk_id = hierarchy_summary['top_chunk_id']
    current_top_path_id = hierarchy_summary['top_path_id']
    
    # B. 处理 chunk dominant
    if current_top_chunk_id == -1:
        # 没有 dominant chunk
        obs.current_dominant_chunk_run_length = 0
        obs.current_dominant_chunk_pressure_run_length = 0
    else:
        # 优先读取 top chunk 的 hold_trace
        top_chunk = hierarchy.chunk_registry[current_top_chunk_id]
        obs.current_dominant_chunk_run_length = top_chunk.hold_trace
        # 读取 top chunk 的 pressure_trace
        obs.current_dominant_chunk_pressure_run_length = top_chunk.pressure_trace
        
        # 处理 switch 计数（基于 id 连续性）
        if obs.prev_dominant_chunk_id != current_top_chunk_id:
            obs.dominant_chunk_switch_count += 1
            obs.prev_dominant_chunk_id = current_top_chunk_id
    
    # 更新 max run length
    obs.max_dominant_chunk_run_length = max(
        obs.max_dominant_chunk_run_length,
        obs.current_dominant_chunk_run_length
    )
    obs.max_dominant_chunk_pressure_run_length = max(
        obs.max_dominant_chunk_pressure_run_length,
        obs.current_dominant_chunk_pressure_run_length
    )
    
    # C. 处理 path dominant（规则与 chunk 完全对称）
    if current_top_path_id == -1:
        # 没有 dominant path
        obs.current_dominant_path_run_length = 0
    else:
        if obs.prev_dominant_path_id == current_top_path_id:
            # 相同的 dominant path，持续运行
            obs.current_dominant_path_run_length += 1
        else:
            # dominant path 发生切换
            obs.dominant_path_switch_count += 1
            obs.current_dominant_path_run_length = 1
            obs.prev_dominant_path_id = current_top_path_id
    
    # 更新 max run length
    obs.max_dominant_path_run_length = max(
        obs.max_dominant_path_run_length,
        obs.current_dominant_path_run_length
    )
    
    return obs


# ========================================================================
# OBSERVE_ZONE: SUMMARY_AND_PRINT_FUNCTIONS
# ========================================================================


def print_observe_report(
    obs: ObserveState,
    collapse_interval_mean: Optional[float],
    collapse_interval_std: Optional[float],
    head_to_collapse_mean: Optional[float],
    head_to_collapse_std: Optional[float],
    collapse_to_reopen_mean: Optional[float],
    collapse_to_reopen_std: Optional[float],
    cycle_peak_q_std: Optional[float],
    cycle_peak_gap_std: Optional[float],
    cycle_peak_fatigue_std: Optional[float],
    mean_unit_count: Optional[float],
    mean_mean_q: Optional[float],
    cycle_peak_unit_count_mean: Optional[float],
    handoff_score: Optional[float],
    handoff_ready_flag: bool,
    handoff_reasons: List[str],
) -> None:
    """
    最终报告打印：收口所有运行结束后的输出逻辑。
    
    参数：
        obs: 观察状态（包含所有 established 标志和统计数据）
        collapse_interval_mean/std: collapse 间隔统计
        head_to_collapse_mean/std: head 到 collapse 步数统计
        collapse_to_reopen_mean/std: collapse 到 reopen 步数统计
        cycle_peak_q_std/gap_std/fatigue_std: cycle 峰值标准差
    """
    # N9 refactored: detailed prints removed, data retained in obs
    pass


# ============================================================
# OBSERVE_ZONE: FINAL_SUMMARY_PRINT
# ============================================================

# ============================================================
# AI_EDIT_ZONE: FINAL_SUMMARY_PRINT
# ============================================================

# ============================================================
# Final Summary Print Helper
# ============================================================

def print_summary_block(title: str, summary: dict, keys: tuple[str, ...], detailed_keys: tuple[str, ...] = ()) -> None:
    """
    [IO] IN: str, dict, tuple, tuple | OUT: None
    通用摘要打印助手，支持默认打印与详细打印开关。
    """
    print(f"\n=== {title} ===")
    for key in keys:
        if key in summary:
            print(f"{key} = {summary[key]}")
    if PRINT_DETAILED_SUMMARY:
        for key in detailed_keys:
            if key in summary:
                print(f"{key} = {summary[key]}")

# @FUNCTION: print_final_summary
# @LINE: ~18715
# @INPUT: Multiple summary dicts (core_metrics, n10-n13, n13b.1-8b)
# @OUTPUT: None (prints to stdout)
# @DEPENDENCIES: none (pure output function)
# @SIDE_EFFECTS: prints formatted summary to console

# ============================================================================
# [OUTPUT_FUNCTIONS] - Printing and Reporting Functions
# ============================================================================
# Functions responsible for formatting and displaying results.
# Organized by output type:
#   1. Final Summary (print_final_summary)
#   2. Stage Summaries (various print_*_summary functions)
#   3. Performance Metrics (runtime statistics printing)
# ============================================================================

def print_final_summary(
    core_metrics_summary: dict,
    n10_final_summary: dict,
    n11_final_summary: dict,
    language_short_memory_summary: dict = None,
    language_family_summary: dict = None,
    n12_2_ready_flag: bool = None,
    language_slow_summary: dict = None,
    n12_3_ready_flag: bool = None,
    language_attractor_prestate_summary: dict = None,
    n12_4_ready_flag: bool = None,
    n12_5_summary: dict = None,
    n12_5_ready_flag: bool = None,
    n12_6_summary: dict = None,
    n12_6_ready_flag: bool = None,
    n13_1_summary: dict = None,
    n13_2_summary: dict = None,
    n13_3_summary: dict = None,
    n13_4_summary: dict = None,
    n13_5_summary: dict = None,
    n13_6_summary: dict = None,
    n13_7_summary: dict = None,
    n13_8_summary: dict = None,
    n13b_1_summary: dict = None,
    n13b_2_summary: dict = None,
    n13b_3_summary: dict = None,
    n13b_4_summary: dict = None,
    n13b_5_summary: dict = None,
    n13b_6_summary: dict = None,
    n13b_7_summary: dict = None,
    n13b_8a_summary: dict = None,
    n13b_8b_summary: dict = None,
) -> None:
    """
    最终摘要打印：只打印核心指标。
    """
    print("=== N9 CORE SUMMARY ===")
    print(f"collapse_count = {core_metrics_summary['collapse_count']}")
    print(f"ring_count = {core_metrics_summary['ring_count']}")
    print(f"reopen_count = {core_metrics_summary['reopen_count']}")
    print(f"competition_established = {core_metrics_summary['competition_established']}")
    print(f"collapse_established = {core_metrics_summary['collapse_established']}")
    print(f"replication_established = {core_metrics_summary['replication_established']}")
    print(f"stability_established = {core_metrics_summary['stability_established']}")
    print()

    print("=== N10 FINAL SUMMARY ===")
    print(f"n10_final_ready_flag = {n10_final_summary['n10_final_ready_flag']}")
    print(f"language_frame_total_count = {n10_final_summary['language_frame_total_count']}")
    print(f"language_occurrence_total_count = {n10_final_summary['language_occurrence_total_count']}")
    print(f"language_hierarchy_edge_total_count = {n10_final_summary['language_hierarchy_edge_total_count']}")
    print(f"language_frame_candidate_count = {n10_final_summary['language_frame_candidate_count']}")
    print(f"language_frame_memory_candidate_count = {n10_final_summary['language_frame_memory_candidate_count']}")
    print(f"language_repeated_candidate_count = {n10_final_summary['language_repeated_candidate_count']}")
    print(f"char_language_frame_count = {n10_final_summary['char_language_frame_count']}")
    print(f"word_language_frame_count = {n10_final_summary['word_language_frame_count']}")
    print(f"sentence_language_frame_count = {n10_final_summary['sentence_language_frame_count']}")
    print(f"paragraph_language_frame_count = {n10_final_summary['paragraph_language_frame_count']}")
    print(f"document_language_frame_count = {n10_final_summary['document_language_frame_count']}")
    print()

    print("=== N11 FINAL SUMMARY ===")
    print(f"n11_final_ready_flag = {n11_final_summary['n11_final_ready_flag']}")
    print(f"language_exposure_ready_flag = {n11_final_summary['language_exposure_ready_flag']}")
    print(f"language_trace_ready_flag = {n11_final_summary['language_trace_ready_flag']}")
    print(f"language_context_bundle_ready_flag = {n11_final_summary['language_context_bundle_ready_flag']}")
    print(f"language_prestate_candidate_ready_flag = {n11_final_summary['language_prestate_candidate_ready_flag']}")
    print(f"language_bridge_consistency_ready_flag = {n11_final_summary['language_bridge_consistency_ready_flag']}")
    print(f"language_exposure_total_count = {n11_final_summary['language_exposure_total_count']}")
    print(f"language_trace_total_count = {n11_final_summary['language_trace_total_count']}")
    print(f"language_context_bundle_total_count = {n11_final_summary['language_context_bundle_total_count']}")
    print(f"language_prestate_candidate_total_count = {n11_final_summary['language_prestate_candidate_total_count']}")
    print(f"sentence_context_bundle_count = {n11_final_summary['sentence_context_bundle_count']}")
    print(f"paragraph_context_bundle_count = {n11_final_summary['paragraph_context_bundle_count']}")
    print(f"document_context_bundle_count = {n11_final_summary['document_context_bundle_count']}")
    print(f"sentence_language_prestate_candidate_count = {n11_final_summary['sentence_language_prestate_candidate_count']}")
    print(f"paragraph_language_prestate_candidate_count = {n11_final_summary['paragraph_language_prestate_candidate_count']}")
    print(f"document_language_prestate_candidate_count = {n11_final_summary['document_language_prestate_candidate_count']}")
    print()

    # N12.1 FINAL SUMMARY
    if language_short_memory_summary is not None:
        print("=== N12.1 FINAL SUMMARY ===")
        print(f"n12_1_ready_flag = {language_short_memory_summary['language_short_memory_ready_flag']}")
        print(f"language_short_memory_ready_flag = {language_short_memory_summary['language_short_memory_ready_flag']}")
        print(f"language_short_memory_candidate_count = {language_short_memory_summary['language_short_memory_candidate_count']}")
        print(f"language_short_memory_count = {language_short_memory_summary['language_short_memory_count']}")
        print(f"language_short_memory_new_count = {language_short_memory_summary['language_short_memory_new_count']}")
        print(f"language_short_memory_reused_count = {language_short_memory_summary['language_short_memory_reused_count']}")
        print(f"language_short_memory_reappear_total_count = {language_short_memory_summary['language_short_memory_reappear_total_count']}")
        print(f"language_short_memory_raw_text_leak_count = {language_short_memory_summary['language_short_memory_raw_text_leak_count']}")
        print()

    # N12.2 FINAL SUMMARY
    if language_family_summary is not None and n12_2_ready_flag is not None:
        print("=== N12.2 FINAL SUMMARY ===")
        print(f"n12_2_ready_flag = {n12_2_ready_flag}")
        print(f"language_family_ready_flag = {language_family_summary['language_family_ready_flag']}")
        print(f"language_family_candidate_count = {language_family_summary['language_family_candidate_count']}")
        print(f"language_family_count = {language_family_summary['language_family_count']}")
        print(f"language_family_new_count = {language_family_summary['language_family_new_count']}")
        print(f"language_family_reused_count = {language_family_summary['language_family_reused_count']}")
        print(f"language_family_total_evidence_count = {language_family_summary['language_family_total_evidence_count']}")
        print(f"language_family_total_reappear_count = {language_family_summary['language_family_total_reappear_count']}")
        print(f"language_family_anchor_diversity_max = {language_family_summary['language_family_anchor_diversity_max']}")
        print(f"language_family_raw_text_leak_count = {language_family_summary['language_family_raw_text_leak_count']}")
        print()

    # N12.3 FINAL SUMMARY
    if language_slow_summary is not None and n12_3_ready_flag is not None:
        print("=== N12.3 FINAL SUMMARY ===")
        print(f"n12_3_ready_flag = {n12_3_ready_flag}")
        print(f"language_slow_memory_ready_flag = {language_slow_summary['language_slow_memory_ready_flag']}")
        print(f"language_slow_memory_candidate_count = {language_slow_summary['language_slow_memory_candidate_count']}")
        print(f"language_slow_memory_count = {language_slow_summary['language_slow_memory_count']}")
        print(f"language_slow_memory_new_count = {language_slow_summary['language_slow_memory_new_count']}")
        print(f"language_slow_memory_reused_count = {language_slow_summary['language_slow_memory_reused_count']}")
        print(f"language_slow_memory_total_evidence_count = {language_slow_summary['language_slow_memory_total_evidence_count']}")
        print(f"language_slow_memory_total_cycle_hits = {language_slow_summary['language_slow_memory_total_cycle_hits']}")
        print(f"language_slow_memory_reappeared_count = {language_slow_summary['language_slow_memory_reappeared_count']}")
        print(f"language_slow_memory_max_cycle_span = {language_slow_summary['language_slow_memory_max_cycle_span']}")
        print(f"language_slow_memory_source_quality_count = {language_slow_summary['language_slow_memory_source_quality_count']}")
        print(f"language_slow_memory_anchor_diversity_max = {language_slow_summary['language_slow_memory_anchor_diversity_max']}")
        print(f"language_slow_memory_raw_text_leak_count = {language_slow_summary['language_slow_memory_raw_text_leak_count']}")
        print()

    # N12.4 FINAL SUMMARY
    if language_attractor_prestate_summary is not None and n12_4_ready_flag is not None:
        print("=== N12.4 FINAL SUMMARY ===")
        print(f"n12_4_ready_flag = {n12_4_ready_flag}")
        print(f"language_attractor_prestate_ready_flag = {language_attractor_prestate_summary['language_attractor_prestate_ready_flag']}")
        print(f"language_attractor_prestate_candidate_count = {language_attractor_prestate_summary['language_attractor_prestate_candidate_count']}")
        print(f"language_attractor_prestate_count = {language_attractor_prestate_summary['language_attractor_prestate_count']}")
        print(f"language_attractor_prestate_new_count = {language_attractor_prestate_summary['language_attractor_prestate_new_count']}")
        print(f"language_attractor_prestate_reused_count = {language_attractor_prestate_summary['language_attractor_prestate_reused_count']}")
        print(f"language_attractor_prestate_total_evidence_count = {language_attractor_prestate_summary['language_attractor_prestate_total_evidence_count']}")
        print(f"language_attractor_prestate_total_cycle_hits = {language_attractor_prestate_summary['language_attractor_prestate_total_cycle_hits']}")
        print(f"language_attractor_prestate_source_slow_key_count = {language_attractor_prestate_summary['language_attractor_prestate_source_slow_key_count']}")
        print(f"language_attractor_prestate_source_quality_count = {language_attractor_prestate_summary['language_attractor_prestate_source_quality_count']}")
        print(f"language_attractor_prestate_event_diversity_max = {language_attractor_prestate_summary['language_attractor_prestate_event_diversity_max']}")
        print(f"language_attractor_prestate_anchor_diversity_max = {language_attractor_prestate_summary['language_attractor_prestate_anchor_diversity_max']}")
        print(f"language_attractor_prestate_cycle_span_max = {language_attractor_prestate_summary['language_attractor_prestate_cycle_span_max']}")
        print(f"language_attractor_prestate_raw_text_leak_count = {language_attractor_prestate_summary['language_attractor_prestate_raw_text_leak_count']}")
        print()

    # N12.5 FINAL SUMMARY
    if n12_5_summary is not None and n12_5_ready_flag is not None:
        print("=== N12.5 FINAL SUMMARY ===")
        print(f"n12_5_ready_flag = {n12_5_ready_flag}")
        print(f"corpus_sample_count = {n12_5_summary['corpus_sample_count']}")
        print(f"corpus_total_prestate_candidate_count = {n12_5_summary['corpus_total_prestate_candidate_count']}")
        print(f"corpus_language_short_memory_new_count = {n12_5_summary['corpus_language_short_memory_new_count']}")
        print(f"corpus_language_short_memory_reused_count = {n12_5_summary['corpus_language_short_memory_reused_count']}")
        print(f"corpus_language_family_new_count = {n12_5_summary['corpus_language_family_new_count']}")
        print(f"corpus_language_family_reused_count = {n12_5_summary['corpus_language_family_reused_count']}")
        print(f"corpus_language_slow_memory_new_count = {n12_5_summary['corpus_language_slow_memory_new_count']}")
        print(f"corpus_language_slow_memory_reused_count = {n12_5_summary['corpus_language_slow_memory_reused_count']}")
        print(f"corpus_language_attractor_prestate_reused_count = {n12_5_summary['corpus_language_attractor_prestate_reused_count']}")
        print(f"corpus_language_attractor_prestate_count = {n12_5_summary['corpus_language_attractor_prestate_count']}")
        print(f"corpus_language_attractor_new_count = {n12_5_summary['corpus_language_attractor_new_count']}")
        print(f"corpus_language_attractor_reuse_ratio = {n12_5_summary['corpus_language_attractor_reuse_ratio']}")
        print(f"corpus_language_attractor_growth_count = {n12_5_summary['corpus_language_attractor_growth_count']}")
        print(f"corpus_language_attractor_growth_ratio = {n12_5_summary['corpus_language_attractor_growth_ratio']}")
        print(f"corpus_language_attractor_cycle_span_max = {n12_5_summary['corpus_language_attractor_cycle_span_max']}")
        print(f"corpus_language_attractor_anchor_diversity_max = {n12_5_summary['corpus_language_attractor_anchor_diversity_max']}")
        print(f"corpus_raw_text_leak_count = {n12_5_summary['corpus_raw_text_leak_count']}")
        print()

    # N12.6 FINAL SUMMARY
    if n12_6_summary is not None and n12_6_ready_flag is not None:
        print("=== N12.6 FINAL SUMMARY ===")
        print(f"n12_6_ready_flag = {n12_6_ready_flag}")
        print(f"stable_language_signature_ready_flag = {n12_6_summary['stable_language_signature_ready_flag']}")
        print(f"stable_language_corpus_sample_count = {n12_6_summary['stable_language_corpus_sample_count']}")
        print(f"stable_language_prestate_candidate_count = {n12_6_summary['stable_language_prestate_candidate_count']}")
        print(f"stable_language_signature_count = {n12_6_summary['stable_language_signature_count']}")
        print(f"stable_language_signature_new_count = {n12_6_summary['stable_language_signature_new_count']}")
        print(f"stable_language_signature_reused_count = {n12_6_summary['stable_language_signature_reused_count']}")
        print(f"stable_language_cross_sample_reused_count = {n12_6_summary['stable_language_cross_sample_reused_count']}")
        print(f"stable_language_reuse_ratio = {n12_6_summary['stable_language_reuse_ratio']}")
        print(f"stable_language_cross_sample_reuse_ratio = {n12_6_summary['stable_language_cross_sample_reuse_ratio']}")
        print(f"stable_language_cluster_max_member_count = {n12_6_summary['stable_language_cluster_max_member_count']}")
        print(f"stable_language_cluster_max_sample_count = {n12_6_summary['stable_language_cluster_max_sample_count']}")
        print(f"stable_language_cluster_avg_member_count = {n12_6_summary['stable_language_cluster_avg_member_count']}")
        print(f"stable_language_raw_text_leak_count = {n12_6_summary['stable_language_raw_text_leak_count']}")
        print()

    # N13.1 FINAL SUMMARY
    if n13_1_summary is not None:
        print("=== N13.1 FINAL SUMMARY ===")
        print(f"n13_1_ready_flag = {n13_1_summary['n13_1_ready_flag']}")
        print(f"language_semantic_candidate_count = {n13_1_summary['language_semantic_candidate_count']}")
        print(f"language_semantic_fine_prestate_count = {n13_1_summary['language_semantic_fine_prestate_count']}")
        print(f"language_semantic_stable_structure_count = {n13_1_summary['language_semantic_stable_structure_count']}")
        print(f"language_semantic_fine_to_stable_mapped_count = {n13_1_summary['language_semantic_fine_to_stable_mapped_count']}")
        print(f"language_semantic_unmapped_fine_count = {n13_1_summary['language_semantic_unmapped_fine_count']}")
        print(f"language_semantic_mapping_ratio = {n13_1_summary['language_semantic_mapping_ratio']}")
        print(f"language_semantic_candidate_cross_sample_count = {n13_1_summary['language_semantic_candidate_cross_sample_count']}")
        print(f"language_semantic_raw_text_leak_count = {n13_1_summary['language_semantic_raw_text_leak_count']}")
        print()

    # N13.2 FINAL SUMMARY
    if n13_2_summary is not None:
        print("=== N13.2 FINAL SUMMARY ===")
        print(f"n13_2_ready_flag = {n13_2_summary['n13_2_ready_flag']}")
        print(f"language_semantic_binding_candidate_count = {n13_2_summary['language_semantic_binding_candidate_count']}")
        print(f"language_semantic_binding_count = {n13_2_summary['language_semantic_binding_count']}")
        print(f"language_semantic_binding_new_count = {n13_2_summary['language_semantic_binding_new_count']}")
        print(f"language_semantic_binding_reused_count = {n13_2_summary['language_semantic_binding_reused_count']}")
        print(f"language_semantic_binding_with_stable_key_count = {n13_2_summary['language_semantic_binding_with_stable_key_count']}")
        print(f"language_semantic_binding_source_sample_count_max = {n13_2_summary['language_semantic_binding_source_sample_count_max']}")
        print(f"language_semantic_binding_raw_text_leak_count = {n13_2_summary['language_semantic_binding_raw_text_leak_count']}")
        print(f"semantic_label_nonempty_count = {n13_2_summary['semantic_label_nonempty_count']}")
        print()

    # N13.3 FINAL SUMMARY
    if n13_3_summary is not None:
        print("=== N13.3 FINAL SUMMARY ===")
        print(f"n13_3_ready_flag = {n13_3_summary['n13_3_ready_flag']}")
        print(f"language_semantic_attractor_group_count = {n13_3_summary['language_semantic_attractor_group_count']}")
        print(f"language_semantic_attractor_count = {n13_3_summary['language_semantic_attractor_count']}")
        print(f"language_semantic_attractor_new_count = {n13_3_summary['language_semantic_attractor_new_count']}")
        print(f"language_semantic_attractor_reused_count = {n13_3_summary['language_semantic_attractor_reused_count']}")
        print(f"language_semantic_attractor_binding_count_total = {n13_3_summary['language_semantic_attractor_binding_count_total']}")
        print(f"language_semantic_attractor_binding_count_max = {n13_3_summary['language_semantic_attractor_binding_count_max']}")
        print(f"language_semantic_attractor_binding_count_avg = {n13_3_summary['language_semantic_attractor_binding_count_avg']}")
        print(f"language_semantic_attractor_cross_sample_count = {n13_3_summary['language_semantic_attractor_cross_sample_count']}")
        print(f"language_semantic_attractor_overmerge_watch_count = {n13_3_summary['language_semantic_attractor_overmerge_watch_count']}")
        print(f"language_semantic_attractor_raw_text_leak_count = {n13_3_summary['language_semantic_attractor_raw_text_leak_count']}")
        print(f"semantic_label_nonempty_count = {n13_3_summary['semantic_label_nonempty_count']}")
        print()

    # N13.4 FINAL SUMMARY
    if n13_4_summary is not None:
        print("=== N13.4 FINAL SUMMARY ===")
        print(f"n13_4_ready_flag = {n13_4_summary['n13_4_ready_flag']}")
        print(f"language_semantic_export_candidate_count = {n13_4_summary['language_semantic_export_candidate_count']}")
        print(f"language_semantic_export_count = {n13_4_summary['language_semantic_export_count']}")
        print(f"language_semantic_export_new_count = {n13_4_summary['language_semantic_export_new_count']}")
        print(f"language_semantic_export_reused_count = {n13_4_summary['language_semantic_export_reused_count']}")
        print(f"language_semantic_export_binding_count_total = {n13_4_summary['language_semantic_export_binding_count_total']}")
        print(f"language_semantic_export_strength_max = {n13_4_summary['language_semantic_export_strength_max']}")
        print(f"language_semantic_export_strength_avg = {n13_4_summary['language_semantic_export_strength_avg']}")
        print(f"language_semantic_export_readiness_max = {n13_4_summary['language_semantic_export_readiness_max']}")
        print(f"language_semantic_export_raw_text_leak_count = {n13_4_summary['language_semantic_export_raw_text_leak_count']}")
        print(f"semantic_label_nonempty_count = {n13_4_summary['semantic_label_nonempty_count']}")
        print()

    # N13.5 FINAL SUMMARY
    if n13_5_summary is not None:
        print_summary_block(
            "N13.5 FINAL SUMMARY",
            n13_5_summary,
            (
                "n13_5_ready_flag",
                "similar_text_semantic_overlap_ratio",
                "different_text_semantic_overlap_ratio",
                "semantic_overlap_gap",
            ),
            (
                "pair_overlap_detail",
                "n13_5_sample_observation_preview",
            )
        )

    # N13.6 FINAL SUMMARY
    if n13_6_summary is not None:
        print_summary_block(
            "N13.6 FINAL SUMMARY",
            n13_6_summary,
            (
                "n13_6_ready_flag",
                "content_aware_similar_overlap_ratio",
                "content_aware_different_overlap_ratio",
                "content_aware_semantic_overlap_gap",
            ),
            (
                "content_aware_pair_overlap_detail",
                "content_pairwise_match_detail",
                "n13_6_content_sample_observation_preview",
            )
        )

    # N13.7 FINAL SUMMARY
    if n13_7_summary is not None:
        print_summary_block(
            "N13.7 FINAL SUMMARY",
            n13_7_summary,
            (
                "n13_7_ready_flag",
                "content_aware_distance_gap",
                "structure_overmerge_suppressed_count",
            ),
            (
                "nearest_semantic_baseline_by_test_sample",
                "semantic_proximity_pairwise_detail",
            )
        )

    # N13.8 FINAL SUMMARY
    if n13_8_summary is not None:
        print_summary_block(
            "N13.8 FINAL SUMMARY",
            n13_8_summary,
            (
                "n13_8_ready_flag",
                "fine_overcollapse_watch_count",
                "fine_binding_distinct_count",
                "n13_8_raw_text_leak_count",
            ),
            (
                "sample_fine_profile_preview",
                "n13_8_pairwise_fine_difference_detail",
            )
        )

    # N13b.1 FINAL SUMMARY
    if n13b_1_summary is not None:
        print_summary_block(
            "N13b.1 FINAL SUMMARY",
            n13b_1_summary,
            (
                "n13b_1_ready_flag",
                "n13b_1_parsed_record_count",
                "n13b_1_parse_error_count",
                "n13b_1_duplicate_source_id_count",
                "n13b_1_domain_count",
                "n13b_1_topic_cluster_count",
                "n13b_1_sentence_count",
                "n13b_1_token_count",
                "n13b_1_quality_score_min",
                "n13b_1_quality_score_avg",
                "n13b_1_quality_score_max",
            ),
            ("n13b_1_source_preview",)
        )

    # N13b.2 FINAL SUMMARY
    if n13b_2_summary is not None:
        print_summary_block(
            "N13b.2 FINAL SUMMARY",
            n13b_2_summary,
            (
                "n13b_2_ready_flag",
                "n13b_2_manifest_record_count",
                "n13b_2_selected_record_count",
                "n13b_2_unselected_record_count",
                "n13b_2_selection_ratio",
                "n13b_2_selected_domain_count",
                "n13b_2_selected_topic_cluster_count",
                "n13b_2_selected_sentence_count",
                "n13b_2_selected_token_count",
                "n13b_2_min_quality_score",
                "n13b_2_avg_quality_score",
                "n13b_2_max_quality_score",
                "n13b_2_duplicate_source_id_count",
                "n13b_2_selection_empty_count",
                "n13b_2_records_per_topic_cluster_min",
                "n13b_2_records_per_topic_cluster_max",
                "n13b_2_balanced_shard_ready_flag",
                "n13b_2_unsupported_selection_mode",
            ),
            ()
        )

    # N13b.3 FINAL SUMMARY
    if n13b_3_summary is not None:
        print("=== N13b.3 FINAL SUMMARY ===")
        print(f"n13b_3_ready_flag = {n13b_3_summary['n13b_3_ready_flag']}")
        print(f"n13b_3_selected_record_count = {n13b_3_summary['n13b_3_selected_record_count']}")
        print(f"n13b_3_processed_record_count = {n13b_3_summary['n13b_3_processed_record_count']}")
        print(f"n13b_3_failed_record_count = {n13b_3_summary['n13b_3_failed_record_count']}")
        print(f"n13b_3_topic_cluster_count = {n13b_3_summary['n13b_3_topic_cluster_count']}")
        print(f"n13b_3_domain_count = {n13b_3_summary['n13b_3_domain_count']}")
        print(f"n13b_3_language_frame_count = {n13b_3_summary['n13b_3_language_frame_count']}")
        print(f"n13b_3_language_occurrence_count = {n13b_3_summary['n13b_3_language_occurrence_count']}")
        print(f"n13b_3_language_hierarchy_edge_count = {n13b_3_summary['n13b_3_language_hierarchy_edge_count']}")
        print(f"n13b_3_language_exposure_count = {n13b_3_summary['n13b_3_language_exposure_count']}")
        print(f"n13b_3_language_trace_count = {n13b_3_summary['n13b_3_language_trace_count']}")
        print(f"n13b_3_context_bundle_count = {n13b_3_summary['n13b_3_context_bundle_count']}")
        print(f"n13b_3_language_prestate_candidate_count = {n13b_3_summary['n13b_3_language_prestate_candidate_count']}")
        print(f"n13b_3_record_with_frame_count = {n13b_3_summary['n13b_3_record_with_frame_count']}")
        print(f"n13b_3_record_with_hierarchy_count = {n13b_3_summary['n13b_3_record_with_hierarchy_count']}")
        print(f"n13b_3_record_with_prestate_count = {n13b_3_summary['n13b_3_record_with_prestate_count']}")
        print(f"n13b_3_record_with_attractor_prestate_count = {n13b_3_summary['n13b_3_record_with_attractor_prestate_count']}")
        print(f"n13b_3_language_short_memory_count = {n13b_3_summary['n13b_3_language_short_memory_count']}")
        print(f"n13b_3_language_family_count = {n13b_3_summary['n13b_3_language_family_count']}")
        print(f"n13b_3_language_slow_memory_count = {n13b_3_summary['n13b_3_language_slow_memory_count']}")
        print(f"n13b_3_language_attractor_prestate_count = {n13b_3_summary['n13b_3_language_attractor_prestate_count']}")
        print(f"n13b_3_raw_text_leak_count = {n13b_3_summary['n13b_3_raw_text_leak_count']}")
        print(f"n13b_3_corpus_memory_raw_text_leak_count = {n13b_3_summary['n13b_3_corpus_memory_raw_text_leak_count']}")
        print()

    # N13b.4 FINAL SUMMARY
    if n13b_4_summary is not None:
        print("=== N13b.4 FINAL SUMMARY ===")
        print(f"n13b_4_ready_flag = {n13b_4_summary['n13b_4_ready_flag']}")
        print(f"n13b_4_selected_record_count = {n13b_4_summary['n13b_4_selected_record_count']}")
        print(f"n13b_4_prestate_candidate_count = {n13b_4_summary['n13b_4_prestate_candidate_count']}")
        print(f"n13b_4_stable_signature_count = {n13b_4_summary['n13b_4_stable_signature_count']}")
        print(f"n13b_4_stable_signature_reused_count = {n13b_4_summary['n13b_4_stable_signature_reused_count']}")
        print(f"n13b_4_stable_reuse_ratio = {n13b_4_summary['n13b_4_stable_reuse_ratio']}")
        print(f"n13b_4_cross_record_reused_count = {n13b_4_summary['n13b_4_cross_record_reused_count']}")
        print(f"n13b_4_cross_record_reuse_ratio = {n13b_4_summary['n13b_4_cross_record_reuse_ratio']}")
        print(f"n13b_4_cluster_max_member_count = {n13b_4_summary['n13b_4_cluster_max_member_count']}")
        print(f"n13b_4_cluster_avg_member_count = {n13b_4_summary['n13b_4_cluster_avg_member_count']}")
        print(f"n13b_4_cluster_max_record_count = {n13b_4_summary['n13b_4_cluster_max_record_count']}")
        print(f"n13b_4_cluster_max_topic_count = {n13b_4_summary['n13b_4_cluster_max_topic_count']}")
        print(f"n13b_4_cluster_max_domain_count = {n13b_4_summary['n13b_4_cluster_max_domain_count']}")
        print(f"n13b_4_overfine_watch_count = {n13b_4_summary['n13b_4_overfine_watch_count']}")
        print(f"n13b_4_overmerge_watch_count = {n13b_4_summary['n13b_4_overmerge_watch_count']}")
        print(f"n13b_4_raw_text_leak_count = {n13b_4_summary['n13b_4_raw_text_leak_count']}")
        print()

    # N13b.5 FINAL SUMMARY
    if n13b_5_summary is not None:
        print("=== N13b.5 FINAL SUMMARY ===")
        print(f"n13b_5_ready_flag = {n13b_5_summary['n13b_5_ready_flag']}")
        print(f"n13b_5_selected_record_count = {n13b_5_summary['n13b_5_selected_record_count']}")
        print(f"n13b_5_prestate_candidate_count = {n13b_5_summary['n13b_5_prestate_candidate_count']}")
        print(f"n13b_5_stable_structure_count = {n13b_5_summary['n13b_5_stable_structure_count']}")
        print(f"n13b_5_semantic_candidate_count = {n13b_5_summary['n13b_5_semantic_candidate_count']}")
        print(f"n13b_5_semantic_binding_count = {n13b_5_summary['n13b_5_semantic_binding_count']}")
        print(f"n13b_5_semantic_attractor_count = {n13b_5_summary['n13b_5_semantic_attractor_count']}")
        print(f"n13b_5_semantic_export_count = {n13b_5_summary['n13b_5_semantic_export_count']}")
        print(f"n13b_5_fine_to_stable_mapped_count = {n13b_5_summary['n13b_5_fine_to_stable_mapped_count']}")
        print(f"n13b_5_unmapped_fine_count = {n13b_5_summary['n13b_5_unmapped_fine_count']}")
        print(f"n13b_5_mapping_ratio = {n13b_5_summary['n13b_5_mapping_ratio']}")
        print(f"n13b_5_binding_with_stable_key_count = {n13b_5_summary['n13b_5_binding_with_stable_key_count']}")
        print(f"n13b_5_binding_source_record_count_max = {n13b_5_summary['n13b_5_binding_source_record_count_max']}")
        print(f"n13b_5_attractor_binding_count_total = {n13b_5_summary['n13b_5_attractor_binding_count_total']}")
        print(f"n13b_5_attractor_binding_count_max = {n13b_5_summary['n13b_5_attractor_binding_count_max']}")
        print(f"n13b_5_attractor_binding_count_avg = {n13b_5_summary['n13b_5_attractor_binding_count_avg']}")
        print(f"n13b_5_attractor_cross_record_count = {n13b_5_summary['n13b_5_attractor_cross_record_count']}")
        print(f"n13b_5_attractor_cross_topic_count_max = {n13b_5_summary['n13b_5_attractor_cross_topic_count_max']}")
        print(f"n13b_5_attractor_cross_domain_count_max = {n13b_5_summary['n13b_5_attractor_cross_domain_count_max']}")
        print(f"n13b_5_attractor_overmerge_watch_count = {n13b_5_summary['n13b_5_attractor_overmerge_watch_count']}")
        print(f"n13b_5_export_binding_count_total = {n13b_5_summary['n13b_5_export_binding_count_total']}")
        print(f"n13b_5_export_strength_max = {n13b_5_summary['n13b_5_export_strength_max']}")
        print(f"n13b_5_export_strength_avg = {n13b_5_summary['n13b_5_export_strength_avg']}")
        print(f"n13b_5_export_readiness_max = {n13b_5_summary['n13b_5_export_readiness_max']}")
        print(f"n13b_5_raw_text_leak_count = {n13b_5_summary['n13b_5_raw_text_leak_count']}")
        print(f"n13b_5_semantic_label_nonempty_count = {n13b_5_summary['n13b_5_semantic_label_nonempty_count']}")
        print()

    # N13b.6 FINAL SUMMARY
    if n13b_6_summary is not None:
        print("=== N13b.6 FINAL SUMMARY ===")
        print(f"n13b_6_ready_flag = {n13b_6_summary['n13b_6_ready_flag']}")
        print(f"n13b_6_selected_record_count = {n13b_6_summary['n13b_6_selected_record_count']}")
        print(f"n13b_6_topic_cluster_count = {n13b_6_summary['n13b_6_topic_cluster_count']}")
        print(f"n13b_6_content_profile_count = {n13b_6_summary['n13b_6_content_profile_count']}")
        print(f"n13b_6_similar_pair_count = {n13b_6_summary['n13b_6_similar_pair_count']}")
        print(f"n13b_6_different_pair_count = {n13b_6_summary['n13b_6_different_pair_count']}")
        print(f"n13b_6_similar_content_overlap_avg = {n13b_6_summary['n13b_6_similar_content_overlap_avg']}")
        print(f"n13b_6_different_content_overlap_avg = {n13b_6_summary['n13b_6_different_content_overlap_avg']}")
        print(f"n13b_6_content_overlap_gap = {n13b_6_summary['n13b_6_content_overlap_gap']}")
        print(f"n13b_6_similar_binding_overlap_avg = {n13b_6_summary['n13b_6_similar_binding_overlap_avg']}")
        print(f"n13b_6_different_binding_overlap_avg = {n13b_6_summary['n13b_6_different_binding_overlap_avg']}")
        print(f"n13b_6_binding_neighborhood_gap = {n13b_6_summary['n13b_6_binding_neighborhood_gap']}")
        print(f"n13b_6_similar_attractor_overlap_avg = {n13b_6_summary['n13b_6_similar_attractor_overlap_avg']}")
        print(f"n13b_6_different_attractor_overlap_avg = {n13b_6_summary['n13b_6_different_attractor_overlap_avg']}")
        print(f"n13b_6_attractor_neighborhood_gap = {n13b_6_summary['n13b_6_attractor_neighborhood_gap']}")
        print(f"n13b_6_similar_export_overlap_avg = {n13b_6_summary['n13b_6_similar_export_overlap_avg']}")
        print(f"n13b_6_different_export_overlap_avg = {n13b_6_summary['n13b_6_different_export_overlap_avg']}")
        print(f"n13b_6_export_neighborhood_gap = {n13b_6_summary['n13b_6_export_neighborhood_gap']}")
        print(f"n13b_6_positive_gap_ready_flag = {n13b_6_summary['n13b_6_positive_gap_ready_flag']}")
        print(f"n13b_6_overmerge_watch_count = {n13b_6_summary['n13b_6_overmerge_watch_count']}")
        print(f"n13b_6_raw_text_leak_count = {n13b_6_summary['n13b_6_raw_text_leak_count']}")
        print(f"n13b_6_semantic_candidate_source_record_coverage_count = {n13b_6_summary['n13b_6_semantic_candidate_source_record_coverage_count']}")
        print(f"n13b_6_binding_source_record_coverage_count = {n13b_6_summary['n13b_6_binding_source_record_coverage_count']}")
        print(f"n13b_6_binding_neighborhood_nonempty_record_count = {n13b_6_summary['n13b_6_binding_neighborhood_nonempty_record_count']}")
        print(f"n13b_6_attractor_neighborhood_nonempty_record_count = {n13b_6_summary['n13b_6_attractor_neighborhood_nonempty_record_count']}")
        print(f"n13b_6_export_neighborhood_nonempty_record_count = {n13b_6_summary['n13b_6_export_neighborhood_nonempty_record_count']}")
        print(f"n13b_6_pair_with_nonempty_binding_neighborhood_count = {n13b_6_summary['n13b_6_pair_with_nonempty_binding_neighborhood_count']}")
        print(f"n13b_6_pair_with_nonempty_attractor_neighborhood_count = {n13b_6_summary['n13b_6_pair_with_nonempty_attractor_neighborhood_count']}")
        print(f"n13b_6_pair_with_nonempty_export_neighborhood_count = {n13b_6_summary['n13b_6_pair_with_nonempty_export_neighborhood_count']}")
        print()

    # N13b.7 FINAL SUMMARY
    if n13b_7_summary is not None:
        print("=== N13b.7 FINAL SUMMARY ===")
        print(f"n13b_7_ready_flag = {n13b_7_summary['n13b_7_ready_flag']}")
        print(f"n13b_7_attractor_concentration_ratio = {n13b_7_summary['n13b_7_attractor_concentration_ratio']}")
        print(f"n13b_7_attractor_binding_count_max = {n13b_7_summary['n13b_7_attractor_binding_count_max']}")
        print(f"n13b_7_attractor_binding_count_avg = {n13b_7_summary['n13b_7_attractor_binding_count_avg']}")
        print(f"n13b_7_export_strength_max = {n13b_7_summary['n13b_7_export_strength_max']}")
        print(f"n13b_7_export_strength_avg = {n13b_7_summary['n13b_7_export_strength_avg']}")
        print(f"n13b_7_export_strength_normalized_max = {n13b_7_summary['n13b_7_export_strength_normalized_max']}")
        print(f"n13b_7_export_strength_normalized_avg = {n13b_7_summary['n13b_7_export_strength_normalized_avg']}")
        print(f"n13b_7_binding_neighborhood_gap = {n13b_7_summary['n13b_7_binding_neighborhood_gap']}")
        print(f"n13b_7_attractor_neighborhood_gap = {n13b_7_summary['n13b_7_attractor_neighborhood_gap']}")
        print(f"n13b_7_export_neighborhood_gap = {n13b_7_summary['n13b_7_export_neighborhood_gap']}")
        print(f"n13b_7_material_source_record_coverage_count = {n13b_7_summary['n13b_7_material_source_record_coverage_count']}")
        print(f"n13b_7_raw_text_leak_count = {n13b_7_summary['n13b_7_raw_text_leak_count']}")
        print()

    # N13b.8a FINAL SUMMARY
    if n13b_8a_summary is not None:
        print("=== N13b.8a FINAL SUMMARY ===")
        print(f"n13b_8a_context_built = {n13b_8a_summary['n13b_8a_context_built']}")
        print(f"n13b_8a_selected_record_count = {n13b_8a_summary['n13b_8a_selected_record_count']}")
        print(f"n13b_8a_record_pipeline_result_count = {n13b_8a_summary['n13b_8a_record_pipeline_result_count']}")
        print(f"n13b_8a_all_candidate_count = {n13b_8a_summary['n13b_8a_all_candidate_count']}")
        print(f"n13b_8a_stable_structure_count = {n13b_8a_summary['n13b_8a_stable_structure_count']}")
        print(f"n13b_8a_semantic_candidate_count = {n13b_8a_summary['n13b_8a_semantic_candidate_count']}")
        print(f"n13b_8a_semantic_binding_count = {n13b_8a_summary['n13b_8a_semantic_binding_count']}")
        print(f"n13b_8a_content_profile_count = {n13b_8a_summary['n13b_8a_content_profile_count']}")
        print(f"n13b_8a_record_neighborhood_count = {n13b_8a_summary['n13b_8a_record_neighborhood_count']}")
        print(f"n13b_8a_has_n13b_3_summary = {n13b_8a_summary['n13b_8a_has_n13b_3_summary']}")
        print(f"n13b_8a_has_n13b_4_summary = {n13b_8a_summary['n13b_8a_has_n13b_4_summary']}")
        print(f"n13b_8a_has_n13b_5_summary = {n13b_8a_summary['n13b_8a_has_n13b_5_summary']}")
        print(f"n13b_8a_has_n13b_6_summary = {n13b_8a_summary['n13b_8a_has_n13b_6_summary']}")
        print(f"n13b_8a_has_n13b_7_summary = {n13b_8a_summary['n13b_8a_has_n13b_7_summary']}")
        print(f"n13b_8a_summary_complete_flag = {n13b_8a_summary['n13b_8a_summary_complete_flag']}")
        print()

    # N13b.8b PERFORMANCE SUMMARY
    if n13b_8b_summary is not None:
        print("=== N13b.8b PERFORMANCE SUMMARY ===")
        print(f"n13b_8b_total_runtime_seconds = {n13b_8b_summary['n13b_8b_total_runtime_seconds']:.4f}")
        print(f"n13b_8b_load_and_select_seconds = {n13b_8b_summary['n13b_8b_load_and_select_seconds']:.4f}")
        print(f"n13b_8b_record_pipeline_seconds = {n13b_8b_summary['n13b_8b_record_pipeline_seconds']:.4f}")
        print(f"n13b_8b_stable_projection_seconds = {n13b_8b_summary['n13b_8b_stable_projection_seconds']:.4f}")
        print(f"n13b_8b_semantic_memory_seconds = {n13b_8b_summary['n13b_8b_semantic_memory_seconds']:.4f}")
        print(f"n13b_8b_neighborhood_seconds = {n13b_8b_summary['n13b_8b_neighborhood_seconds']:.4f}")
        print(f"n13b_8b_audit_summary_seconds = {n13b_8b_summary['n13b_8b_audit_summary_seconds']:.4f}")
        print(f"n13b_8b_selected_record_count = {n13b_8b_summary['n13b_8b_selected_record_count']}")
        print(f"n13b_8b_record_pipeline_result_count = {n13b_8b_summary['n13b_8b_record_pipeline_result_count']}")
        print(f"n13b_8b_all_candidate_count = {n13b_8b_summary['n13b_8b_all_candidate_count']}")
        print(f"n13b_8b_stable_structure_count = {n13b_8b_summary['n13b_8b_stable_structure_count']}")
        print(f"n13b_8b_semantic_candidate_count = {n13b_8b_summary['n13b_8b_semantic_candidate_count']}")
        print(f"n13b_8b_semantic_binding_count = {n13b_8b_summary['n13b_8b_semantic_binding_count']}")
        print(f"n13b_8b_content_profile_count = {n13b_8b_summary['n13b_8b_content_profile_count']}")
        print(f"n13b_8b_record_neighborhood_count = {n13b_8b_summary['n13b_8b_record_neighborhood_count']}")
        print()

    print("=== CURRENT VERSION SUMMARY ===")
    print(f"current_version = {CURRENT_VERSION}")
    print(f"n10_final_ready_flag = {n10_final_summary['n10_final_ready_flag']}")
    print(f"n11_final_ready_flag = {n11_final_summary['n11_final_ready_flag']}")
    if language_short_memory_summary is not None:
        print(f"n12_1_ready_flag = {language_short_memory_summary['language_short_memory_ready_flag']}")
    if n12_2_ready_flag is not None:
        print(f"n12_2_ready_flag = {n12_2_ready_flag}")
    if n12_3_ready_flag is not None:
        print(f"n12_3_ready_flag = {n12_3_ready_flag}")
    if n12_4_ready_flag is not None:
        print(f"n12_4_ready_flag = {n12_4_ready_flag}")
    if n12_5_ready_flag is not None:
        print(f"n12_5_ready_flag = {n12_5_ready_flag}")
    if n12_6_ready_flag is not None:
        print(f"n12_6_ready_flag = {n12_6_ready_flag}")
    if n13_1_summary is not None:
        print(f"n13_1_ready_flag = {n13_1_summary['n13_1_ready_flag']}")
    if n13_2_summary is not None:
        print(f"n13_2_ready_flag = {n13_2_summary['n13_2_ready_flag']}")
    if n13_3_summary is not None:
        print(f"n13_3_ready_flag = {n13_3_summary['n13_3_ready_flag']}")
    if n13_4_summary is not None:
        print(f"n13_4_ready_flag = {n13_4_summary['n13_4_ready_flag']}")
    if n13_5_summary is not None:
        print(f"n13_5_ready_flag = {n13_5_summary['n13_5_ready_flag']}")
    if n13_6_summary is not None:
        print(f"n13_6_ready_flag = {n13_6_summary['n13_6_ready_flag']}")
    if n13_7_summary is not None:
        print(f"n13_7_ready_flag = {n13_7_summary['n13_7_ready_flag']}")
    if n13_8_summary is not None:
        print(f"n13_8_ready_flag = {n13_8_summary['n13_8_ready_flag']}")
    if n13b_1_summary is not None:
        print(f"n13b_1_ready_flag = {n13b_1_summary['n13b_1_ready_flag']}")
    if n13b_2_summary is not None:
        print(f"n13b_2_ready_flag = {n13b_2_summary['n13b_2_ready_flag']}")
    if n13b_3_summary is not None:
        print(f"n13b_3_ready_flag = {n13b_3_summary['n13b_3_ready_flag']}")
    if n13b_4_summary is not None:
        print(f"n13b_4_ready_flag = {n13b_4_summary['n13b_4_ready_flag']}")
    if n13b_5_summary is not None:
        print(f"n13b_5_ready_flag = {n13b_5_summary['n13b_5_ready_flag']}")
    if n13b_6_summary is not None:
        print(f"n13b_6_ready_flag = {n13b_6_summary['n13b_6_ready_flag']}")
    if n13b_7_summary is not None:
        print(f"n13b_7_ready_flag = {n13b_7_summary['n13b_7_ready_flag']}")
    if n13b_8a_summary is not None:
        print(f"n13b_8a_context_built = {n13b_8a_summary['n13b_8a_context_built']}")
        print(f"n13b_8a_selected_record_count = {n13b_8a_summary['n13b_8a_selected_record_count']}")
        print(f"n13b_8a_record_pipeline_result_count = {n13b_8a_summary['n13b_8a_record_pipeline_result_count']}")
        print(f"n13b_8a_all_candidate_count = {n13b_8a_summary['n13b_8a_all_candidate_count']}")
        print(f"n13b_8a_stable_structure_count = {n13b_8a_summary['n13b_8a_stable_structure_count']}")
        print(f"n13b_8a_semantic_candidate_count = {n13b_8a_summary['n13b_8a_semantic_candidate_count']}")
        print(f"n13b_8a_semantic_binding_count = {n13b_8a_summary['n13b_8a_semantic_binding_count']}")
        print(f"n13b_8a_content_profile_count = {n13b_8a_summary['n13b_8a_content_profile_count']}")
        print(f"n13b_8a_record_neighborhood_count = {n13b_8a_summary['n13b_8a_record_neighborhood_count']}")
        print(f"n13b_8a_has_n13b_3_summary = {n13b_8a_summary['n13b_8a_has_n13b_3_summary']}")
        print(f"n13b_8a_has_n13b_4_summary = {n13b_8a_summary['n13b_8a_has_n13b_4_summary']}")
        print(f"n13b_8a_has_n13b_5_summary = {n13b_8a_summary['n13b_8a_has_n13b_5_summary']}")
        print(f"n13b_8a_has_n13b_6_summary = {n13b_8a_summary['n13b_8a_has_n13b_6_summary']}")
        print(f"n13b_8a_has_n13b_7_summary = {n13b_8a_summary['n13b_8a_has_n13b_7_summary']}")


# ========================================================================
# EDIT ZONE: PIPELINE IMPLEMENTATIONS
# ========================================================================

# ============================================================
# AI_EDIT_ZONE: N10_LANGUAGE_FRAME_PIPELINE
# ========================================================

# ============================================================
# Language Frame Pipeline
# ============================================================

def run_n10_language_frame_pipeline(
    st,
    raw_text_path: str = DEFAULT_LANGUAGE_RAW_TEXT_PATH,
    words_path: str = DEFAULT_LANGUAGE_WORDS_PATH,
) -> dict:
    """
    N10 pipeline：raw text → frame → occurrence → hierarchy → candidate → final summary。
    """
    # PIPELINE_STEP: INPUT
    
    # A. N10.1 UID stability check
    # [DATA_FLOW] -> uid_check_summary
    uid_check_summary = check_language_frame_uid_stability()

    # B. N10.2.1 sample input
    # [DATA_FLOW] raw_text_path, words_path -> raw_text, word_candidates, input_summary
    raw_text, word_candidates, input_summary = load_language_sample_inputs(
        raw_text_path=raw_text_path,
        words_path=words_path,
    )

    # PIPELINE_STEP: BUILD

    # C. N10.2.2 frame cut
    # [DATA_FLOW] raw_text, word_candidates -> language_frames, frame_cut_summary
    language_frames, frame_cut_summary = build_language_frames_from_sample(
        raw_text=raw_text,
        word_candidates=word_candidates,
    )

    # D. N10.3 occurrence
    # [DATA_FLOW] raw_text, word_candidates -> language_occurrences, occurrence_summary
    language_occurrences, occurrence_summary = build_language_occurrences_from_sample(
        raw_text=raw_text,
        word_candidates=word_candidates,
    )

    # E. N10.3 hierarchy
    # [DATA_FLOW] language_occurrences -> language_hierarchy_edges, hierarchy_summary
    language_hierarchy_edges, hierarchy_summary = build_language_hierarchy_edges_from_occurrences(
        occurrences=language_occurrences,
    )

    # F. N10.4 offline structure summary
    # [DATA_FLOW] frames, occurrences, edges, summaries -> language_structure_summary
    language_structure_summary = build_language_structure_summary(
        language_frames=language_frames,
        language_occurrences=language_occurrences,
        language_hierarchy_edges=language_hierarchy_edges,
        uid_check_summary=uid_check_summary,
        input_summary=input_summary,
        frame_cut_summary=frame_cut_summary,
        occurrence_summary=occurrence_summary,
        hierarchy_summary=hierarchy_summary,
    )

    # G. N10.4 consistency checker
    # [DATA_FLOW] raw_text, frames, occurrences, edges -> language_structure_consistency_summary
    language_structure_consistency_summary = check_language_structure_consistency(
        raw_text=raw_text,
        language_frames=language_frames,
        language_occurrences=language_occurrences,
        language_hierarchy_edges=language_hierarchy_edges,
    )

    # H. N10.5.1 FrameCandidate
    # [DATA_FLOW] language_frames -> language_frame_candidates, debug_map, summary
    language_frame_candidates, language_candidate_debug_map, language_frame_candidate_summary = collect_language_frame_candidates(
        language_frames=language_frames,
    )

    # I. N10.5.2 FrameMemory injection
    # [DATA_FLOW] base_frame_memory, candidates, step_index -> injected_frame_memory, summary
    language_injected_frame_memory, language_frame_memory_injection_summary = inject_language_frame_candidates_to_frame_memory(
        base_frame_memory=st.frame_memory,
        language_frame_candidates=language_frame_candidates,
        step_index=st.step_index,
    )

    # J. N10.6.1 repeated injection
    # [DATA_FLOW] base_frame_memory, candidates, step_index -> repeated_frame_memory, summary
    language_repeated_frame_memory, language_repeated_injection_summary = run_repeated_language_frame_injection_observation(
        base_frame_memory=st.frame_memory,
        language_frame_candidates=language_frame_candidates,
        base_step_index=st.step_index,
        round_count=3,
    )

    # K. N10.6.2 frame type deposit
    # [DATA_FLOW] repeated_frame_memory, debug_map -> language_frame_type_deposit_summary
    language_frame_type_deposit_summary = build_language_frame_type_deposit_summary(
        language_repeated_frame_memory=language_repeated_frame_memory,
        language_candidate_debug_map=language_candidate_debug_map,
    )

    # PIPELINE_STEP: SUMMARY

    # L. N10 final summary
    n10_final_summary = build_n10_final_summary(
        uid_check_summary=uid_check_summary,
        input_summary=input_summary,
        frame_cut_summary=frame_cut_summary,
        occurrence_summary=occurrence_summary,
        hierarchy_summary=hierarchy_summary,
        language_structure_summary=language_structure_summary,
        language_structure_consistency_summary=language_structure_consistency_summary,
        language_frame_candidate_summary=language_frame_candidate_summary,
        language_frame_memory_injection_summary=language_frame_memory_injection_summary,
        language_repeated_injection_summary=language_repeated_injection_summary,
        language_frame_type_deposit_summary=language_frame_type_deposit_summary,
    )

    # PIPELINE_STEP: RETURN
    
    return {
        "raw_text": raw_text,
        "word_candidates": word_candidates,

        "language_frames": language_frames,
        "language_occurrences": language_occurrences,
        "language_hierarchy_edges": language_hierarchy_edges,

        "language_frame_candidates": language_frame_candidates,
        "language_candidate_debug_map": language_candidate_debug_map,
        "language_frame_memory": language_injected_frame_memory,
        "language_repeated_frame_memory": language_repeated_frame_memory,

        "uid_check_summary": uid_check_summary,
        "input_summary": input_summary,
        "frame_cut_summary": frame_cut_summary,
        "occurrence_summary": occurrence_summary,
        "hierarchy_summary": hierarchy_summary,
        "language_structure_summary": language_structure_summary,
        "language_structure_consistency_summary": language_structure_consistency_summary,
        "language_frame_candidate_summary": language_frame_candidate_summary,
        "language_frame_memory_injection_summary": language_frame_memory_injection_summary,
        "language_repeated_injection_summary": language_repeated_injection_summary,
        "language_frame_type_deposit_summary": language_frame_type_deposit_summary,
        "n10_final_summary": n10_final_summary,
    }


# ============================================================
# AI_EDIT_ZONE: N11_LANGUAGE_BRIDGE_PIPELINE
# ============================================================

# ============================================================
# Language Bridge Pipeline
# ============================================================

def run_n11_language_bridge_pipeline(
    language_occurrences: list,
    language_hierarchy_edges: list,
) -> dict:
    """
    N11 pipeline：occurrence → exposure → trace → bundle → prestate candidate → final summary。
    """
    # PIPELINE_STEP: INPUT
    
    # A. N11.1 exposure
    # [DATA_FLOW] language_occurrences -> language_exposure_sequence, summary
    language_exposure_sequence, language_exposure_summary = build_language_exposure_sequence_from_occurrences(
        language_occurrences=language_occurrences,
    )

    # PIPELINE_STEP: BUILD

    # B. N11.2 trace
    # [DATA_FLOW] language_exposure_sequence -> language_trace_items, summary
    language_trace_items, language_trace_summary = build_language_trace_items_from_exposures(
        language_exposure_sequence=language_exposure_sequence,
    )

    # C. N11.3 context bundle
    # [DATA_FLOW] trace_items, hierarchy_edges -> language_context_bundles, summary
    language_context_bundles, language_context_bundle_summary = build_language_context_bundles(
        language_trace_items=language_trace_items,
        language_hierarchy_edges=language_hierarchy_edges,
    )

    # D. N11.4 language prestate candidate
    # [DATA_FLOW] language_context_bundles -> language_prestate_candidates, summary
    language_prestate_candidates, language_prestate_candidate_summary = build_language_prestate_candidates_from_bundles(
        language_context_bundles=language_context_bundles,
    )

    # E. N11.5.1 bridge consistency
    # [DATA_FLOW] occurrences, exposures, traces, bundles, candidates -> bridge_consistency_summary
    language_bridge_consistency_summary = build_language_bridge_consistency_summary(
        language_occurrences=language_occurrences,
        language_exposure_sequence=language_exposure_sequence,
        language_trace_items=language_trace_items,
        language_context_bundles=language_context_bundles,
        language_prestate_candidates=language_prestate_candidates,
    )

    # PIPELINE_STEP: SUMMARY

    # F. N11.5.2 final summary
    n11_final_summary = build_n11_final_summary(
        language_exposure_summary=language_exposure_summary,
        language_trace_summary=language_trace_summary,
        language_context_bundle_summary=language_context_bundle_summary,
        language_prestate_candidate_summary=language_prestate_candidate_summary,
        language_bridge_consistency_summary=language_bridge_consistency_summary,
    )

    # PIPELINE_STEP: RETURN
    
    return {
        "language_exposure_sequence": language_exposure_sequence,
        "language_trace_items": language_trace_items,
        "language_context_bundles": language_context_bundles,
        "language_prestate_candidates": language_prestate_candidates,

        "language_exposure_summary": language_exposure_summary,
        "language_trace_summary": language_trace_summary,
        "language_context_bundle_summary": language_context_bundle_summary,
        "language_prestate_candidate_summary": language_prestate_candidate_summary,
        "language_bridge_consistency_summary": language_bridge_consistency_summary,
        "n11_final_summary": n11_final_summary,
    }


# ========================================================================
# LOCKED ZONE: MAIN ENTRY POINT
# ========================================================================

# ============================================================
# Main Execution
# ========================================================

# ============================================================================
# [MAIN_EXECUTION] - Entry Point and Execution Flow
# ============================================================================
# The main execution block that orchestrates the entire pipeline.
# Flow:
#   1. Initialize configuration and state
#   2. Run N9 baseline simulation
#   3. Execute N10-N13 language processing pipelines
#   4. Build N13b shared context
#   5. Print final summary with performance metrics
# ============================================================================

if __name__ == "__main__":
    cfg = init_config()
    hcfg = init_hierarchy_config()
    st = init_state(cfg, seed=42)
    rng_seed = 42

    total_steps = DEFAULT_TOTAL_STEPS
    if PRINT_BASELINE_STEP_LOGS:
        print("=== N9 BASELINE OBSERVE START ===")

    q0 = extract_q(st.units)
    dom0 = int(np.argmax(q0))
    if PRINT_BASELINE_STEP_LOGS:
        print(
            f"step=0 "
            f"dominant_unit_id={dom0} "
            f"dominant_q={float(np.max(q0)):.12f} "
            f"min_q={float(np.min(q0)):.12f}"
        )

    rng = np.random.default_rng(rng_seed)

    # 初始化观察状态
    obs = init_observe_state(st)

    for _ in range(total_steps):
        st, collapse_event, obs = run_step(st, cfg, hcfg, rng, obs)

        # 调用观测更新函数
        obs, should_print, collapse_line, reopen_line = update_observe_state(
            obs=obs,
            st=st,
            cfg=cfg,
            collapse_event=collapse_event,
        )

        # 独立打印 collapse 事件
        if collapse_line is not None and PRINT_BASELINE_STEP_LOGS:
            print(collapse_line)

        # 独立打印 reopen 事件
        if reopen_line is not None and PRINT_BASELINE_STEP_LOGS:
            print(reopen_line)

        # 独立打印当前 step 信息
        if should_print and PRINT_BASELINE_STEP_LOGS:
            q = extract_q(st.units)
            dom_id = int(np.argmax(q))
            dom_q = float(np.max(q))
            min_q = float(np.min(q))
            gap = dom_q - min_q
            dom_fatigue = float(st.units[dom_id].fatigue)

            print(
                f"step={st.step_index} "
                f"dom={dom_id} "
                f"q={dom_q:.12f} "
                f"gap={gap:.12f} "
                f"fatigue={dom_fatigue:.12f}"
            )

    met = init_metrics()
    met = update_metrics(met, st, None)
    met.max_dominance = obs.max_dominance
    met.min_dominance = obs.min_dominance
    met.dominant_switch_count = obs.dominant_switch_count
    met.collapse_count = obs.collapse_count

    # 调用最终统计计算函数
    obs, collapse_interval_mean, collapse_interval_std, head_to_collapse_mean, head_to_collapse_std, collapse_to_reopen_mean, collapse_to_reopen_std, cycle_peak_q_std, cycle_peak_gap_std, cycle_peak_fatigue_std, mean_unit_count, mean_mean_q, cycle_peak_unit_count_mean, handoff_score, handoff_ready_flag, handoff_reasons = finalize_observe_state(obs)

    # N9 refactored: summary print removed
    # print(summary(st, met, obs))

    # N10 language frame pipeline
    n10_pipeline_result = run_n10_language_frame_pipeline(st=st)

    raw_text = n10_pipeline_result["raw_text"]
    word_candidates = n10_pipeline_result["word_candidates"]

    language_frames = n10_pipeline_result["language_frames"]
    language_occurrences = n10_pipeline_result["language_occurrences"]
    language_hierarchy_edges = n10_pipeline_result["language_hierarchy_edges"]

    language_frame_candidates = n10_pipeline_result["language_frame_candidates"]
    language_candidate_debug_map = n10_pipeline_result["language_candidate_debug_map"]
    language_frame_memory = n10_pipeline_result["language_frame_memory"]
    language_repeated_frame_memory = n10_pipeline_result["language_repeated_frame_memory"]

    uid_check_summary = n10_pipeline_result["uid_check_summary"]
    input_summary = n10_pipeline_result["input_summary"]
    frame_cut_summary = n10_pipeline_result["frame_cut_summary"]
    occurrence_summary = n10_pipeline_result["occurrence_summary"]
    hierarchy_summary = n10_pipeline_result["hierarchy_summary"]
    language_structure_summary = n10_pipeline_result["language_structure_summary"]
    language_structure_consistency_summary = n10_pipeline_result["language_structure_consistency_summary"]
    language_frame_candidate_summary = n10_pipeline_result["language_frame_candidate_summary"]
    language_frame_memory_injection_summary = n10_pipeline_result["language_frame_memory_injection_summary"]
    language_repeated_injection_summary = n10_pipeline_result["language_repeated_injection_summary"]
    language_frame_type_deposit_summary = n10_pipeline_result["language_frame_type_deposit_summary"]
    n10_final_summary = n10_pipeline_result["n10_final_summary"]

    # N11 language bridge pipeline
    n11_pipeline_result = run_n11_language_bridge_pipeline(
        language_occurrences=n10_pipeline_result["language_occurrences"],
        language_hierarchy_edges=n10_pipeline_result["language_hierarchy_edges"],
    )
    n11_final_summary = n11_pipeline_result["n11_final_summary"]

    # N12.1 language short memory pipeline
    language_prestate_candidates = n11_pipeline_result["language_prestate_candidates"]
    
    # 第一轮写入
    st, language_short_memory_summary_1 = update_language_short_memory_from_prestate_candidates(
        state=st,
        language_prestate_candidates=language_prestate_candidates,
        step_index=st.step_index,
    )
    
    # 第二轮写入（复用 key，增加 reappear_count）
    st, language_short_memory_summary = update_language_short_memory_from_prestate_candidates(
        state=st,
        language_prestate_candidates=language_prestate_candidates,
        step_index=st.step_index + 1,
    )

    # N12.2 language family pipeline
    language_family_candidates = collect_language_family_candidates_from_short_memory(
        st.structure_memory.short_memory
    )
    
    # 第一轮写入
    st, language_family_summary_1 = update_language_family_registry_from_candidates(
        state=st,
        language_family_candidates=language_family_candidates,
    )
    
    # 第二轮写入（复用 key，增加 evidence_count 和 total_reappear_count）
    st, language_family_summary = update_language_family_registry_from_candidates(
        state=st,
        language_family_candidates=language_family_candidates,
    )
    
    # 计算 n12_2_ready_flag
    n12_1_ready_flag = language_short_memory_summary['language_short_memory_ready_flag']
    language_family_ready_flag = language_family_summary['language_family_ready_flag']
    n12_2_ready_flag = n12_1_ready_flag and language_family_ready_flag

    # N12.3 language slow memory pipeline
    cycle_index_1 = st.structure_memory.current_cycle_index
    cycle_index_2 = cycle_index_1 + 1
    
    # 第一轮写入
    language_slow_candidates_1 = collect_language_slow_memory_candidates_from_family_registry(
        family_registry=st.structure_memory.family_registry,
        cycle_index=cycle_index_1,
    )
    
    st, language_slow_summary_1 = update_language_slow_memory_from_candidates(
        state=st,
        language_slow_candidates=language_slow_candidates_1,
        cycle_index=cycle_index_1,
    )
    
    # 第二轮写入
    language_slow_candidates_2 = collect_language_slow_memory_candidates_from_family_registry(
        family_registry=st.structure_memory.family_registry,
        cycle_index=cycle_index_2,
    )
    
    st, language_slow_summary = update_language_slow_memory_from_candidates(
        state=st,
        language_slow_candidates=language_slow_candidates_2,
        cycle_index=cycle_index_2,
    )
    
    # 计算 n12_3_ready_flag
    language_slow_memory_ready_flag = language_slow_summary['language_slow_memory_ready_flag']
    n12_3_ready_flag = n12_2_ready_flag and language_slow_memory_ready_flag

    # N12.4 language attractor prestate pipeline
    language_attractor_prestate_candidates = collect_language_attractor_prestate_candidates_from_slow_memory(
        st.structure_memory.slow_memory
    )
    
    # 第一轮写入
    st, language_attractor_prestate_summary_1 = update_language_attractor_prestate_registry_from_candidates(
        state=st,
        language_attractor_prestate_candidates=language_attractor_prestate_candidates,
    )
    
    # 第二轮写入
    st, language_attractor_prestate_summary = update_language_attractor_prestate_registry_from_candidates(
        state=st,
        language_attractor_prestate_candidates=language_attractor_prestate_candidates,
    )
    
    # 计算 n12_4_ready_flag
    language_attractor_prestate_ready_flag = language_attractor_prestate_summary['language_attractor_prestate_ready_flag']
    n12_4_ready_flag = n12_3_ready_flag and language_attractor_prestate_ready_flag

    # N12.5 controlled corpus replay
    st, n12_5_summary = run_n12_5_controlled_corpus_replay(st)
    n12_5_ready_flag = n12_4_ready_flag and n12_5_summary["n12_5_ready_flag"]

    # N12.6 stable projection
    n12_6_result = run_n12_6_controlled_corpus_stable_projection()
    stable_language_structure_registry = n12_6_result["stable_language_structure_registry"]
    n12_6_summary = n12_6_result["n12_6_summary"]
    
    n12_6_ready_flag = (
        n12_4_ready_flag
        and n12_5_summary["corpus_sample_count"] >= 3
        and n12_5_summary["corpus_raw_text_leak_count"] == 0
        and n12_6_summary["stable_language_signature_ready_flag"]
    )

    # N13.1 language semantic binding pipeline
    n13_1_result = run_n13_1_language_semantic_candidate_pipeline(
        state=st,
        stable_language_structure_registry=stable_language_structure_registry,
    )
    n13_1_summary = n13_1_result["language_semantic_candidate_summary"]

    # N13.2 language semantic binding registry pipeline
    language_semantic_candidates = n13_1_result["language_semantic_candidates"]
    st, n13_2_summary = run_n13_2_language_semantic_binding_pipeline(
        state=st,
        language_semantic_candidates=language_semantic_candidates,
    )

    # N13.3 language semantic attractor pipeline
    st, n13_3_summary = run_n13_3_language_semantic_attractor_pipeline(
        state=st,
        language_semantic_candidates=language_semantic_candidates,
    )

    # N13.4 language semantic export pipeline
    st, n13_4_summary = run_n13_4_language_semantic_export_pipeline(
        state=st,
    )

    # N13.5 language semantic replay observation
    n13_5_summary = run_n13_5_language_semantic_replay_observation(
        state=st,
        stable_language_structure_registry=stable_language_structure_registry,
    )

    # N13.6 content-aware stable projection observation
    n13_6_summary = run_n13_6_content_aware_stable_projection_observation(
        state=st,
    )

    # N13.7 semantic proximity observation
    n13_7_summary = run_n13_7_semantic_proximity_observation(
        state=st,
        stable_language_structure_registry=stable_language_structure_registry,
    )

    # N13.8 fine difference retention observation
    n13_8_summary = run_n13_8_fine_difference_retention_observation(
        state=st,
        stable_language_structure_registry=stable_language_structure_registry,
    )

    # N13b.1 JSONL corpus adapter observation
    n13b_1_summary = run_n13b_1_corpus_adapter_observation()

    # N13b.2 shard loader observation
    n13b_2_summary = run_n13b_2_shard_loader_observation()

    # [DATA_FLOW] Global timing: start full run timer (covers from main flow start to final print end)
    t_full_run_start = time.perf_counter()

    # N13b Shared Pipeline Context: 构建一次，复用所有结果
    # [DATA_FLOW] Build shared context (timing tracked internally)
    t_shared_context_start = time.perf_counter()
    shared_context, n13b_8a_summary, n13b_8b_summary = build_n13b_shared_pipeline_context()
    t_shared_context_end = time.perf_counter()
    n13b_8b_shared_context_runtime_seconds = t_shared_context_end - t_shared_context_start
    
    # 从 context 中提取各版本的 summary
    n13b_3_summary = shared_context.n13b_3_summary
    n13b_4_summary = shared_context.n13b_4_summary
    n13b_5_summary = shared_context.n13b_5_summary
    n13b_6_summary = shared_context.n13b_6_summary
    n13b_7_summary = shared_context.n13b_7_summary

    # 构造 N9 core metrics summary
    core_metrics_summary = {
        'collapse_count': obs.collapse_count,
        'ring_count': obs.ring_count,
        'reopen_count': obs.reopen_count,
        'competition_established': obs.competition_established,
        'collapse_established': obs.collapse_established,
        'replication_established': obs.replication_established,
        'stability_established': obs.stability_established,
    }

    # Calculate global layered timing before printing
    t_before_print = time.perf_counter()
    n13b_8b_shared_context_runtime_seconds = t_shared_context_end - t_shared_context_start
    
    # Update n13b_8b_summary with shared context timing fields
    n13b_8b_summary["n13b_8b_shared_context_runtime_seconds"] = n13b_8b_shared_context_runtime_seconds

    # 打印最终摘要（不包含 global timing）
    # [DATA_FLOW] Print final summary (timing tracked)
    t_print_start = time.perf_counter()
    print_final_summary(
        core_metrics_summary=core_metrics_summary,
        n10_final_summary=n10_final_summary,
        n11_final_summary=n11_final_summary,
        language_short_memory_summary=language_short_memory_summary,
        language_family_summary=language_family_summary,
        n12_2_ready_flag=n12_2_ready_flag,
        language_slow_summary=language_slow_summary,
        n12_3_ready_flag=n12_3_ready_flag,
        language_attractor_prestate_summary=language_attractor_prestate_summary,
        n12_4_ready_flag=n12_4_ready_flag,
        n12_5_summary=n12_5_summary,
        n12_5_ready_flag=n12_5_ready_flag,
        n12_6_summary=n12_6_summary,
        n12_6_ready_flag=n12_6_ready_flag,
        n13_1_summary=n13_1_summary,
        n13_2_summary=n13_2_summary,
        n13_3_summary=n13_3_summary,
        n13_4_summary=n13_4_summary,
        n13_5_summary=n13_5_summary,
        n13_6_summary=n13_6_summary,
        n13_7_summary=n13_7_summary,
        n13_8_summary=n13_8_summary,
        n13b_1_summary=n13b_1_summary,
        n13b_2_summary=n13b_2_summary,
        n13b_3_summary=n13b_3_summary,
        n13b_4_summary=n13b_4_summary,
        n13b_5_summary=n13b_5_summary,
        n13b_6_summary=n13b_6_summary,
        n13b_7_summary=n13b_7_summary,
        n13b_8a_summary=n13b_8a_summary,
        n13b_8b_summary=n13b_8b_summary,
    )
    t_print_end = time.perf_counter()
    n13b_8b_print_runtime_seconds = t_print_end - t_print_start
    
    # Calculate final global runtime metrics
    t_full_run_end = time.perf_counter()
    n13b_8b_full_run_runtime_seconds = t_full_run_end - t_full_run_start
    n13b_8b_outside_shared_context_runtime_seconds = (
        n13b_8b_full_run_runtime_seconds
        - n13b_8b_shared_context_runtime_seconds
        - n13b_8b_print_runtime_seconds
    )
    
    # Calculate segmented runtime (sum of all pipeline segments)
    n13b_8b_segmented_runtime_seconds = (
        n13b_8b_summary['n13b_8b_load_and_select_seconds']
        + n13b_8b_summary['n13b_8b_record_pipeline_seconds']
        + n13b_8b_summary['n13b_8b_stable_projection_seconds']
        + n13b_8b_summary['n13b_8b_semantic_memory_seconds']
        + n13b_8b_summary['n13b_8b_neighborhood_seconds']
        + n13b_8b_summary['n13b_8b_audit_summary_seconds']
    )
    
    # Calculate missing shared context runtime (overhead not accounted by segments)
    n13b_8b_missing_shared_context_runtime_seconds = (
        n13b_8b_shared_context_runtime_seconds - n13b_8b_segmented_runtime_seconds
    )
    
    # Print global runtime summary block (after all printing is done)
    print()
    print("=== N13b.8b GLOBAL RUNTIME SUMMARY ===")
    print(f"n13b_8b_full_run_runtime_seconds = {n13b_8b_full_run_runtime_seconds:.4f}")
    print(f"n13b_8b_shared_context_runtime_seconds = {n13b_8b_shared_context_runtime_seconds:.4f}")
    print(f"n13b_8b_segmented_runtime_seconds = {n13b_8b_segmented_runtime_seconds:.4f}")
    print(f"n13b_8b_missing_shared_context_runtime_seconds = {n13b_8b_missing_shared_context_runtime_seconds:.4f}")
    print(f"n13b_8b_outside_shared_context_runtime_seconds = {n13b_8b_outside_shared_context_runtime_seconds:.4f}")
    print(f"n13b_8b_print_runtime_seconds = {n13b_8b_print_runtime_seconds:.4f}")
