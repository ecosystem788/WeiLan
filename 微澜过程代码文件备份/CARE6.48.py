from __future__ import annotations
import time

from dataclasses import dataclass, field
from typing import Optional, Tuple
import hashlib
import re
import json
from pathlib import Path
from copy import deepcopy
from itertools import combinations



# ============================================================================
# [CORE_ARCHITECTURE_MAP]
# ============================================================================
#
# 微澜核心机制：守恒、差异、竞争、持有、释放、collapse、重组、痕迹、再出现。
#
# 当前主链：corpus → language frame / trace / prestate → structure memory → semantic structure → neighborhood → audit。
#
# 当前输出：compact diagnostic only。
# ============================================================================

CURRENT_VERSION = "CARE6.47"

DEFAULT_N13B_JSONL_CORPUS_PATH = "weilan_n13_seed_corpus_1mb.jsonl"


# Corpus Scale Profile

CORPUS_SCALE_PROFILE = "small_120"

CORPUS_SCALE_PROFILES = {
    "small_120": {
        "max_records": 120,
        "records_per_topic_cluster": 10,
    },
    "medium_240": {
        "max_records": 240,
        "records_per_topic_cluster": 20,
    },
    "large_480": {
        "max_records": 480,
        "records_per_topic_cluster": 40,
    },
}


def get_corpus_scale_profile_config() -> dict:
    return CORPUS_SCALE_PROFILES.get(
        CORPUS_SCALE_PROFILE,
        CORPUS_SCALE_PROFILES["small_120"],
    )


def get_corpus_scale_record_limit() -> int:
    return int(get_corpus_scale_profile_config().get("max_records", 120))


def get_corpus_scale_records_per_topic_cluster() -> int:
    return int(get_corpus_scale_profile_config().get("records_per_topic_cluster", 10))

# ===== Language Frame Configuration =====
LANGUAGE_FRAME_TYPES = (
    "char",
    "word",
    "sentence",
    "paragraph",
    "document",
)

LANGUAGE_HIERARCHY_RELATION_TYPES = (
    "document_to_paragraph",
    "paragraph_to_sentence",
    "sentence_to_word",
    "sentence_to_char",
)

LANGUAGE_FRAME_TYPE_CODE = {
    "char": 1,
    "word": 2,
    "sentence": 3,
    "paragraph": 4,
    "document": 5,
}

LANGUAGE_TRACE_TYPE_CODE = {
    "language_exposure_trace": 1101,
}

LANGUAGE_BUNDLE_TYPE_CODE = {
    "sentence_context_bundle": 1201,
    "paragraph_context_bundle": 1202,
    "document_context_bundle": 1203,
}

LANGUAGE_PRESTATE_TYPE_CODE = {
    "sentence_language_prestate": 1301,
    "paragraph_language_prestate": 1302,
    "document_language_prestate": 1303,
}


class N13bPipelineContext:
    """
    shared pipeline context。

    一次运行内的 pipeline 中间结果承载容器。

    生命周期：
    create → build → reuse → read → end。

    承载 selected records、record pipeline、stable projection、
    semantic memory、neighborhood、audit 的已构建结果。

    summary / observation / runtime 读取这些结果。
    """
    def __init__(self):
        # 输入记录
        self.selected_records: list = []
        
        # 记录流水线
        self.record_pipeline_results: list = []
        self.n13b_3_summary: dict = None
        
        # 稳定投影
        self.all_candidates: list = []
        self.source_map: dict = {}
        self.stable_language_structures: list = []
        self.n13b_4_summary: dict = None
        
        # 语义记忆
        self.semantic_candidates: list = []
        self.semantic_memory = None
        self.n13b_5_summary: dict = None
        
        # 邻域
        self.content_profiles: list = []
        self.similar_pairs: list = []
        self.different_pairs: list = []
        self.record_neighborhoods: dict = {}
        self.n13b_6_summary: dict = None
        
        # 审计
        self.n13b_7_summary: dict = None
    
    def is_built(self) -> bool:
        """检查 context 是否已构建完成。"""
        return len(self.selected_records) > 0 and self.n13b_7_summary is not None



# compact diagnostic fields



CURRENT_MINIMAL_FIELDS = (
    "current_version",
    "n13b_pipeline_ready",
)

STRUCTURE_MINIMAL_FIELDS = (
    "selected_record_count",
    "processed_record_count",
    "prestate_candidate_count",
    "stable_structure_count",
    "semantic_candidate_count",
    "semantic_binding_count",
    "semantic_attractor_count",
    "semantic_export_count",
    "short_memory_count",
    "family_count",
    "slow_memory_count",
    "attractor_prestate_count",
)

GUARD_MINIMAL_FIELDS = (
    "raw_text_leak_total_count",
    "semantic_label_nonempty_count",
    "candidate_scale_watch_count",
    "stable_overfine_watch_count",
    "stable_overmerge_watch_count",
    "semantic_overmerge_watch_count",
    "neighborhood_empty_watch_count",
    "recompute_risk_watch_count",
)

RUNTIME_MINIMAL_FIELDS = (
    "shared_context_runtime_seconds",
    "top_runtime_segment_name",
    "top_runtime_segment_seconds",
    "corpus_memory_runtime_ratio",
    "record_frame_pipeline_runtime_ratio",
)






























# 内容域稳定投影配置

LANGUAGE_CONTENT_STOPWORDS = {
    "的", "了", "着", "在", "是", "有", "和", "与", "被", "把",
    "一个", "一些", "几", "几片", "几道", "几个",
    "很", "还", "只", "又", "再", "然后", "一边",
    "上", "里", "前", "后", "旁", "处", "远处",
}

LANGUAGE_CONTENT_MIN_TOKEN_LEN = 2
LANGUAGE_CONTENT_MATCH_MIN_OVERLAP_COUNT = 4
LANGUAGE_CONTENT_MATCH_MIN_CONTAINMENT_RATIO = 0.10


@dataclass
class CorpusParsedRecord:
    """
    语料解析后的 record。

    允许持有 raw_text；下游结构层应使用 frame、trace、signature 或 source_id。
    """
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
    """
    语料 manifest 条目。

    保存 record 选择、分片和基础统计信息。
    """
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
    """
    语料 shard 选择规则。

    用于控制当前处理哪些 records。
    """
    shard_id: str = "n13b_2_balanced_1mb_preview"
    selection_mode: str = "balanced_by_topic"
    max_records: Optional[int] = None
    min_quality_score: float = 0.0
    include_domains: Tuple[str, ...] = ()
    include_topic_clusters: Tuple[str, ...] = ()
    records_per_topic_cluster: Optional[int] = 10



# ============================================================================
# [MEMORY_STATE_MODELS]
# ============================================================================
# short / family / slow / attractor prestate 的记忆对象。
#
# 对象归属
# - ShortMemoryItem：轮内短时重现痕迹。
# - FamilyMemoryItem：short memory 聚合出的 family 候选。
# - SlowMemoryItem：跨 cycle 的慢记忆候选。
# - AttractorPrestateItem：吸引子形成前的结构候选。

@dataclass
class ShortMemoryItem:
    """
    轮内短时重现痕迹。

    它不是 path / chunk / registry 的完整快照，只保存重现识别所需的最小 trace。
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
    由 short memory 聚合出的 family 候选。

    anchor_ids 是证据来源，不是 family identity。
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
    跨轮慢记忆候选。

    由 family registry 提取，用于保存跨 cycle 可重现的结构痕迹。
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
    由 slow memory 聚合出的吸引子前态候选。

    它是 attractor 形成前的结构候选，不是最终语义对象。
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
class SemanticBindingItem:
    """
    绑定到结构 prestate 的 semantic identity。

    semantic_label 仍为空壳字段；该对象不等于自然语言标签。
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
    semantic 层提供给后续 WIR / OUT 重建的只读出口。

    不是 ExpansionPlan。
    """
    export_key: Tuple[str, Tuple[int, ...]]
    semantic_attractor_key: Tuple[str, Tuple[int, ...]]
    source_semantic_keys: Tuple[Tuple[str, Tuple[str, Tuple[int, ...]]], ...] = ()
    source_prestate_keys: Tuple[Tuple[str, Tuple[int, ...]], ...] = ()
    export_signature: Tuple[int, ...] = ()
    export_strength: float = 0.0
    export_readiness_score: float = 0.0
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
class StructureMemoryState:
    """
    结构记忆承载状态。

    保存 short / family / slow / attractor prestate 容器。
    """
    short_memory: dict = field(default_factory=dict)
    slow_memory: dict = field(default_factory=dict)
    family_registry: dict = field(default_factory=dict)
    attractor_prestate_registry: dict = field(default_factory=dict)
    current_cycle_index: int = 0


@dataclass
class SystemState:
    structure_memory: StructureMemoryState
    semantic_memory: SemanticMemoryState
    step_index: int


# ============================================================================
# [LANGUAGE_DOMAIN_MODELS]
# ============================================================================

# 语言帧模型
#
# 对象归属
# - RawChineseTextItem / LanguageFrameItem / LanguageFrameCandidate：语言帧输入与候选。
# - LanguageFrameOccurrence / LanguageHierarchyEdge：语言出现与层级关系。
# - LanguageExposureItem / LanguageTraceItem：语言 exposure 与 trace。
# - LanguageContextBundleItem / LanguagePrestateCandidate：context bundle 与 prestate candidate。
# - StableLanguageStructureItem / LanguageSemanticBindingCandidate：稳定语言结构与语义绑定候选。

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
    语言帧主体。

    承载字、词、句、段、篇等离散语言单位。
    """
    language_frame_uid: str
    frame_type: str
    raw_text: str
    normalized_text: str
    source_tag: str = ""





@dataclass
class LanguageFrameOccurrence:
    """
    语言帧出现记录。

    描述某个 frame 在来源文本中的一次出现。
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
    语言层级边。

    描述文档、段、句、词、字之间的包含关系。
    """
    parent_uid: str
    child_uid: str
    relation_type: str = ""

    parent_occurrence_index: int = -1
    child_occurrence_index: int = -1

    source_tag: str = ""


# 语言曝光模型

@dataclass
class LanguageExposureItem:
    """
    语言 exposure 记录。

    把 occurrence 转成后续 trace 可使用的暴露事件。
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


# 语言追踪模型

@dataclass
class LanguageTraceItem:
    """
    语言 exposure 形成的 trace。

    用于后续 context bundle 和 prestate candidate。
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


# 语言上下文束模型

@dataclass
class LanguageContextBundleItem:
    """
    句、段、篇级 context bundle。

    聚合局部语言 trace，形成结构上下文。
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


# 语言预状态模型

@dataclass
class LanguagePrestateCandidate:
    """
    由 language context bundle 形成的 prestate 候选。

    还不是 attractor prestate。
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
    语言语义绑定候选。

    只做 fine prestate 与 stable language structure 的双读配对，不是 SemanticBindingItem。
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





# ============================================================================
# [LANGUAGE_MEMORY_HELPERS]
# ============================================================================

# 短记忆辅助函数

def build_language_short_memory_key(candidate: LanguagePrestateCandidate) -> tuple:
    """
    构造 language short memory key。

    candidate_index 只作为 anchor_id，不进入稳定 key。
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

    不写入 raw_text / normalized_text。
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


# 族记忆辅助函数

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


# 慢记忆辅助函数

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


# 吸引子预状态辅助函数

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





# ============================================================================











# 语义绑定辅助函数

def build_language_semantic_binding_signature(
    fine_prestate_key: tuple,
    fine_trace_signature: Tuple[int, ...],
    stable_key: tuple,
) -> Tuple[int, ...]:
    """
    构造 language semantic binding signature。
    """
    content = str((fine_prestate_key, fine_trace_signature, stable_key)).encode('utf-8')
    hash_obj = hashlib.sha256(content)
    digest = hash_obj.digest()
    # 取前 16 字节转换为 4 个 int
    return tuple(int.from_bytes(digest[i:i+4], 'big') for i in range(0, 16, 4))


# 语义记忆辅助函数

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
    将 semantic binding candidates 写入 semantic memory。
    """
    new_semantic_binding_registry = deepcopy(state.semantic_memory.semantic_binding_registry)
    new_count = 0
    reused_count = 0
    with_stable_key_count = 0
    max_source_sample_count = 0
    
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
    
    new_semantic_memory = SemanticMemoryState(
        semantic_binding_registry=new_semantic_binding_registry,
        semantic_attractor_registry=state.semantic_memory.semantic_attractor_registry,
        semantic_export_registry=state.semantic_memory.semantic_export_registry,
    )
    
    new_state = SystemState(
        structure_memory=state.structure_memory,
        semantic_memory=new_semantic_memory,
        step_index=state.step_index,
    )
    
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





# 语义吸引子辅助函数

def build_language_semantic_attractor_signature(stable_key: tuple) -> Tuple[int, ...]:
    """
    对 stable_key 做稳定哈希。
    """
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
    从稳定 semantic binding 聚合 semantic attractor。
    """
    new_semantic_attractor_registry = deepcopy(state.semantic_memory.semantic_attractor_registry)
    new_count = 0
    reused_count = 0
    total_binding_count = 0
    max_binding_count = 0
    cross_sample_count = 0
    overmerge_watch_count = 0
    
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
    
    new_semantic_memory = SemanticMemoryState(
        semantic_binding_registry=state.semantic_memory.semantic_binding_registry,
        semantic_attractor_registry=new_semantic_attractor_registry,
        semantic_export_registry=state.semantic_memory.semantic_export_registry,
    )
    
    new_state = SystemState(
        structure_memory=state.structure_memory,
        semantic_memory=new_semantic_memory,
        step_index=state.step_index,
    )
    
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




# 语义导出辅助函数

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
        export_readiness_score=attractor.attractor_strength,
        binding_count=attractor.binding_count,
        flow_support_count=0,
        activation_support_count=attractor.activation_support_count,
        persistence_span_max=attractor.persistence_span_max,
        source_quality="language_semantic_attractor",
        last_seen_step=step_index,
    )


def collect_language_semantic_export_candidates_from_attractor_registry(state: SystemState) -> list[SemanticAttractorItem]:
    """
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
    从 semantic attractor candidates 更新 semantic export registry。
    """
    new_semantic_export_registry = deepcopy(state.semantic_memory.semantic_export_registry)
    new_count = 0
    reused_count = 0
    total_binding_count = 0
    max_strength = 0.0
    total_strength = 0.0
    max_readout_score = 0.0
    
    for attractor in language_semantic_attractors:
        key = build_language_semantic_export_key(attractor)
        item = build_language_semantic_export_item_from_attractor(attractor, step_index)
        
        total_binding_count += item.binding_count
        max_strength = max(max_strength, item.export_strength)
        total_strength += item.export_strength
        max_readout_score = max(max_readout_score, item.export_readiness_score)
        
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
                export_readiness_score=max(existing.export_readiness_score, item.export_readiness_score),
                binding_count=existing.binding_count + item.binding_count,
                flow_support_count=existing.flow_support_count,
                activation_support_count=existing.activation_support_count + item.activation_support_count,
                persistence_span_max=max(existing.persistence_span_max, item.persistence_span_max),
                source_quality=existing.source_quality,
                last_seen_step=step_index,
            )
            new_semantic_export_registry[key] = updated_item
            reused_count += 1
    
    new_semantic_memory = SemanticMemoryState(
        semantic_binding_registry=state.semantic_memory.semantic_binding_registry,
        semantic_attractor_registry=state.semantic_memory.semantic_attractor_registry,
        semantic_export_registry=new_semantic_export_registry,
    )
    
    new_state = SystemState(
        structure_memory=state.structure_memory,
        semantic_memory=new_semantic_memory,
        step_index=state.step_index,
    )
    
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
        "language_semantic_export_readout_score_max": max_readout_score,
        "language_semantic_export_raw_text_leak_count": raw_text_leak,
        "semantic_label_nonempty_count": semantic_label_nonempty_count,
        "n13_4_ready_flag": n13_4_ready_flag,
    }
    
    return new_state, summary

































# 语料适配器辅助函数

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


# Manifest / 分片加载辅助函数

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


# 记录流水线观测

def build_n13b_language_input_from_record(
    record: CorpusParsedRecord,
) -> tuple:
    """
    从 CorpusParsedRecord 构建语言输入。
    """
    raw_text_item = RawChineseTextItem(
        raw_text=record.raw_text,
        source_tag=record.source_id,
    )
    
    words_tuple = tuple(record.words)
    
    return raw_text_item, words_tuple

def run_n13b_3_record_language_pipeline(
    record: CorpusParsedRecord,
) -> dict:
    """
    从 record 构造语言帧、occurrence、hierarchy、trace 和 prestate。
    """
    raw_text_item, words_tuple = build_n13b_language_input_from_record(record)
    
    language_frames, frame_cut_summary = build_language_frames_from_sample(
        raw_text=raw_text_item.raw_text,
        word_candidates=list(words_tuple),
        source_tag=raw_text_item.source_tag,
    )
    
    language_occurrences, occurrence_summary = build_language_occurrences_from_sample(
        raw_text=raw_text_item.raw_text,
        word_candidates=list(words_tuple),
        source_tag=raw_text_item.source_tag,
    )
    
    language_hierarchy_edges, hierarchy_summary = build_language_hierarchy_edges_from_occurrences(
        occurrences=language_occurrences,
        source_tag=raw_text_item.source_tag,
    )
    
    language_exposures, exposure_summary = build_language_exposure_sequence_from_occurrences(
        language_occurrences=language_occurrences,
    )
    
    language_traces, trace_summary = build_language_trace_items_from_exposures(
        language_exposure_sequence=language_exposures,
    )
    
    language_context_bundles, bundle_summary = build_language_context_bundles(
        language_trace_items=language_traces,
        language_hierarchy_edges=language_hierarchy_edges,
    )
    
    language_prestate_candidates, prestate_summary = build_language_prestate_candidates_from_bundles(
        language_context_bundles=language_context_bundles,
    )
    
    raw_text_leak_count = 0
    for candidate in language_prestate_candidates:
        if hasattr(candidate, 'raw_text') or hasattr(candidate, 'normalized_text'):
            raw_text_leak_count += 1
    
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


# ======== EDIT: corpus memory observation replay helpers ========

def apply_language_short_memory_replay_update(
    structure_memory: StructureMemoryState,
    language_prestate_candidates: list[LanguagePrestateCandidate],
    step_index: int,
) -> dict:
    """
    直接更新传入的 structure_memory.short_memory，避免 deepcopy 和重建 SystemState。
    
    [IO] IN: structure_memory (mutable), candidates, step_index | OUT: summary dict
    """
    new_count = 0
    reused_count = 0
    
    for candidate in language_prestate_candidates:
        key = build_language_short_memory_key(candidate)
        
        if key not in structure_memory.short_memory:
            item = build_language_short_memory_item(candidate, step_index)
            structure_memory.short_memory[key] = item
            new_count += 1
        else:
            existing_item = structure_memory.short_memory[key]
            updated_item = ShortMemoryItem(
                source_type=existing_item.source_type,
                source_layer=existing_item.source_layer,
                anchor_id=existing_item.anchor_id,
                trace_signature=existing_item.trace_signature,
                reappear_count=existing_item.reappear_count + 1,
                last_seen_step=step_index,
                last_event="language_prestate_reappearance",
            )
            structure_memory.short_memory[key] = updated_item
            reused_count += 1
    
    summary = {
        "language_short_memory_candidate_count": len(language_prestate_candidates),
        "language_short_memory_new_count": new_count,
        "language_short_memory_reused_count": reused_count,
    }
    
    return summary


def apply_language_family_replay_update(
    structure_memory: StructureMemoryState,
    language_family_candidates: list[FamilyMemoryItem],
    summary: dict = None,
) -> dict:
    """
    直接更新传入的 structure_memory.family_registry，避免 deepcopy 和重建 SystemState。
    
    [IO] IN: structure_memory (mutable), candidates, summary | OUT: summary dict
    """
    new_count = 0
    reused_count = 0
    
    for candidate in language_family_candidates:
        key = candidate.family_key
        
        if key not in structure_memory.family_registry:
            structure_memory.family_registry[key] = candidate
            new_count += 1
        else:
            existing_item = structure_memory.family_registry[key]
            
            # Touched fast update - 结构身份字段一致判断
            family_touched_fast_path = (
                existing_item.family_key == candidate.family_key
                and existing_item.source_type == candidate.source_type
                and existing_item.source_layer == candidate.source_layer
                and existing_item.trace_signature == candidate.trace_signature
                and existing_item.last_event == candidate.last_event
            )
            
            if family_touched_fast_path:
                # Fast path: anchor_ids merge optimization
                if set(candidate.anchor_ids).issubset(set(existing_item.anchor_ids)):
                    merged_anchor_ids = existing_item.anchor_ids
                else:
                    merged_anchor_ids = tuple(sorted(set(existing_item.anchor_ids + candidate.anchor_ids)))
                
                last_seen_step_value = max(existing_item.last_seen_step, candidate.last_seen_step)
                
                # 直接更新 existing_item 的 touched 字段
                existing_item.evidence_count += candidate.evidence_count
                existing_item.total_reappear_count += candidate.total_reappear_count
                existing_item.anchor_ids = merged_anchor_ids
                existing_item.last_seen_step = last_seen_step_value
                
                structure_memory.family_registry[key] = existing_item
                reused_count += 1
                continue
            
            # Fallback: 走原 updated_item 构造路径
            
            # Fast path: anchor_ids merge optimization
            if set(candidate.anchor_ids).issubset(set(existing_item.anchor_ids)):
                merged_anchor_ids = existing_item.anchor_ids
            else:
                merged_anchor_ids = tuple(sorted(set(existing_item.anchor_ids + candidate.anchor_ids)))
            
            last_seen_step_value = max(existing_item.last_seen_step, candidate.last_seen_step)
            
            updated_item = FamilyMemoryItem(
                family_key=existing_item.family_key,
                source_type=existing_item.source_type,
                source_layer=existing_item.source_layer,
                trace_signature=existing_item.trace_signature,
                last_event=existing_item.last_event,
                evidence_count=existing_item.evidence_count + candidate.evidence_count,
                total_reappear_count=existing_item.total_reappear_count + candidate.total_reappear_count,
                anchor_ids=merged_anchor_ids,
                last_seen_step=last_seen_step_value,
            )
            structure_memory.family_registry[key] = updated_item
            reused_count += 1
    
    summary_dict = {
        "language_family_candidate_count": len(language_family_candidates),
        "language_family_new_count": new_count,
        "language_family_reused_count": reused_count,
    }
    
    return summary_dict


def apply_language_slow_memory_replay_update(
    structure_memory: StructureMemoryState,
    language_slow_candidates: list[SlowMemoryItem],
    cycle_index: int,
) -> dict:
    """
    直接更新传入的 structure_memory.slow_memory，避免 deepcopy 和重建 SystemState。
    
    [IO] IN: structure_memory (mutable), candidates, cycle_index | OUT: summary dict
    """
    new_count = 0
    reused_count = 0
    
    for candidate in language_slow_candidates:
        key = candidate.slow_key
        
        if key not in structure_memory.slow_memory:
            structure_memory.slow_memory[key] = candidate
            new_count += 1
        else:
            existing_item = structure_memory.slow_memory[key]
            
            # Touched fast update - 结构身份字段一致判断
            slow_touched_fast_path = (
                existing_item.slow_key == candidate.slow_key
                and existing_item.source_family_key == candidate.source_family_key
                and existing_item.source_type == candidate.source_type
                and existing_item.source_layer == candidate.source_layer
                and existing_item.trace_signature == candidate.trace_signature
                and existing_item.last_event == candidate.last_event
                and existing_item.source_quality == candidate.source_quality
            )
            
            if slow_touched_fast_path:
                # Fast path: anchor_ids merge optimization
                if set(candidate.anchor_ids).issubset(set(existing_item.anchor_ids)):
                    merged_anchor_ids = existing_item.anchor_ids
                else:
                    merged_anchor_ids = tuple(sorted(set(existing_item.anchor_ids + candidate.anchor_ids)))
                
                # Restore original lifecycle merge for slow existing objects
                first_seen_cycle_value = min(existing_item.first_seen_cycle, candidate.first_seen_cycle)
                last_seen_cycle_value = max(existing_item.last_seen_cycle, candidate.last_seen_cycle)
                
                # 直接更新 existing_item 的 touched 字段
                existing_item.evidence_count += candidate.evidence_count
                existing_item.anchor_ids = merged_anchor_ids
                existing_item.first_seen_cycle = first_seen_cycle_value
                existing_item.last_seen_cycle = last_seen_cycle_value
                existing_item.cycle_hits += 1
                
                structure_memory.slow_memory[key] = existing_item
                reused_count += 1
                continue
            
            # Fallback: 走原 updated_item 构造路径
            
            # Fast path: anchor_ids merge optimization
            if set(candidate.anchor_ids).issubset(set(existing_item.anchor_ids)):
                merged_anchor_ids = existing_item.anchor_ids
            else:
                merged_anchor_ids = tuple(sorted(set(existing_item.anchor_ids + candidate.anchor_ids)))
            
            # Restore original lifecycle merge for slow existing objects
            first_seen_cycle_value = min(existing_item.first_seen_cycle, candidate.first_seen_cycle)
            last_seen_cycle_value = max(existing_item.last_seen_cycle, candidate.last_seen_cycle)
            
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
                first_seen_cycle=first_seen_cycle_value,
                last_seen_cycle=last_seen_cycle_value,
                cycle_hits=existing_item.cycle_hits + 1,
            )
            structure_memory.slow_memory[key] = updated_item
            reused_count += 1
    
    summary = {
        "language_slow_memory_candidate_count": len(language_slow_candidates),
        "language_slow_memory_new_count": new_count,
        "language_slow_memory_reused_count": reused_count,
    }
    
    return summary




def apply_language_attractor_prestate_replay_update(
    structure_memory: StructureMemoryState,
    language_attractor_prestate_candidates: list[AttractorPrestateItem],
) -> dict:
    """
    直接更新传入的 structure_memory.attractor_prestate_registry，避免 deepcopy 和重建 SystemState。
    
    [IO] IN: structure_memory (mutable), candidates | OUT: summary dict
    """
    # 局部绑定 registry
    registry = structure_memory.attractor_prestate_registry
    
    # 局部计数变量
    new_count = 0
    reused_count = 0
    
    for candidate in language_attractor_prestate_candidates:
        key = candidate.prestate_key
        
        if key not in registry:
            registry[key] = candidate
            new_count += 1
        else:
            existing_item = registry.get(key)
            
            # 对每个 tuple 字段进行 boolean missing 判定
            # source_quality_set
            existing_quality = existing_item.source_quality_set
            candidate_quality = candidate.source_quality_set
            quality_missing = False
            if candidate_quality:
                if len(candidate_quality) == 1:
                    quality_missing = candidate_quality[0] not in existing_quality
                else:
                    for item in candidate_quality:
                        if item not in existing_quality:
                            quality_missing = True
                            break
            
            # source_event_set
            existing_event = existing_item.source_event_set
            candidate_event = candidate.source_event_set
            event_missing = False
            if candidate_event:
                if len(candidate_event) == 1:
                    event_missing = candidate_event[0] not in existing_event
                else:
                    for item in candidate_event:
                        if item not in existing_event:
                            event_missing = True
                            break
            
            # source_slow_keys
            existing_slow_keys = existing_item.source_slow_keys
            candidate_slow_keys = candidate.source_slow_keys
            slow_key_missing = False
            if candidate_slow_keys:
                if len(candidate_slow_keys) == 1:
                    slow_key_missing = candidate_slow_keys[0] not in existing_slow_keys
                else:
                    for item in candidate_slow_keys:
                        if item not in existing_slow_keys:
                            slow_key_missing = True
                            break
            
            # anchor_ids
            existing_anchor = existing_item.anchor_ids
            candidate_anchor = candidate.anchor_ids
            anchor_missing = False
            if candidate_anchor:
                if len(candidate_anchor) == 1:
                    anchor_missing = candidate_anchor[0] not in existing_anchor
                else:
                    for item in candidate_anchor:
                        if item not in existing_anchor:
                            anchor_missing = True
                            break
            
            # structural_covered 判断
            structural_covered = (
                not quality_missing
                and not event_missing
                and not slow_key_missing
                and not anchor_missing
            )
            
            # Touched fast update - 结构身份字段一致判断
            attractor_touched_fast_path = (
                existing_item.prestate_key == candidate.prestate_key
                and existing_item.source_layer == candidate.source_layer
                and existing_item.trace_signature == candidate.trace_signature
            )
            
            if attractor_touched_fast_path:
                # 复用当前已有的 merged_quality / merged_event / merged_slow_keys / merged_anchor / new_evidence_count / new_first_seen_cycle / new_last_seen_cycle 计算
                # lifecycle / evidence 字段计算新值
                new_evidence_count = max(existing_item.evidence_count, candidate.evidence_count)
                new_first_seen_cycle = min(existing_item.first_seen_cycle, candidate.first_seen_cycle)
                new_last_seen_cycle = max(existing_item.last_seen_cycle, candidate.last_seen_cycle)
                
                # source_quality_set merge
                if quality_missing:
                    if len(candidate_quality) == 1:
                        merged_quality = tuple(sorted(existing_quality + candidate_quality))
                    else:
                        merged_quality = tuple(sorted(set(existing_quality) | set(candidate_quality)))
                else:
                    merged_quality = existing_quality
                
                # source_event_set merge
                if event_missing:
                    if len(candidate_event) == 1:
                        merged_event = tuple(sorted(existing_event + candidate_event))
                    else:
                        merged_event = tuple(sorted(set(existing_event) | set(candidate_event)))
                else:
                    merged_event = existing_event
                
                # source_slow_keys merge
                if slow_key_missing:
                    if len(candidate_slow_keys) == 1:
                        merged_slow_keys = tuple(sorted(existing_slow_keys + candidate_slow_keys))
                    else:
                        merged_slow_keys = tuple(sorted(set(existing_slow_keys) | set(candidate_slow_keys)))
                else:
                    merged_slow_keys = existing_slow_keys
                
                # anchor_ids merge
                if anchor_missing:
                    merged_anchor = tuple(sorted(set(existing_anchor) | set(candidate_anchor)))
                else:
                    merged_anchor = existing_anchor
                
                # 直接更新 existing_item
                existing_item.evidence_count = new_evidence_count
                existing_item.cycle_hits = max(existing_item.cycle_hits, candidate.cycle_hits)
                existing_item.source_quality_set = merged_quality
                existing_item.source_event_set = merged_event
                existing_item.source_slow_keys = merged_slow_keys
                existing_item.anchor_ids = merged_anchor
                existing_item.first_seen_cycle = new_first_seen_cycle
                existing_item.last_seen_cycle = new_last_seen_cycle
                
                registry[key] = existing_item
                reused_count += 1
                continue
            
            # Fallback: 走原 updated_item 构造路径
            
            # lifecycle / evidence 字段计算新值
            new_evidence_count = max(existing_item.evidence_count, candidate.evidence_count)
            new_first_seen_cycle = min(existing_item.first_seen_cycle, candidate.first_seen_cycle)
            new_last_seen_cycle = max(existing_item.last_seen_cycle, candidate.last_seen_cycle)
            
            lifecycle_changed = (
                new_evidence_count != existing_item.evidence_count
                or new_first_seen_cycle != existing_item.first_seen_cycle
                or new_last_seen_cycle != existing_item.last_seen_cycle
            )
            
            # Case 1: structural_covered 且 not lifecycle_changed
            if structural_covered and not lifecycle_changed:
                # 直接复用 existing_item，不做任何修改
                reused_count += 1
                continue
            
            # Case 2: structural_covered 且 lifecycle_changed
            if structural_covered and lifecycle_changed:
                # 只 replace lifecycle / evidence 字段
                updated_item = AttractorPrestateItem(
                    prestate_key=existing_item.prestate_key,
                    source_layer=existing_item.source_layer,
                    trace_signature=existing_item.trace_signature,
                    evidence_count=new_evidence_count,
                    cycle_hits=max(existing_item.cycle_hits, candidate.cycle_hits),
                    source_quality_set=existing_item.source_quality_set,
                    source_event_set=existing_item.source_event_set,
                    source_slow_keys=existing_item.source_slow_keys,
                    anchor_ids=existing_item.anchor_ids,
                    first_seen_cycle=new_first_seen_cycle,
                    last_seen_cycle=new_last_seen_cycle,
                )
                registry[key] = updated_item
                reused_count += 1
            else:
                # Case 3: structural_covered 为 False，需要 merge
                # 只对 missing=True 的字段做 merge
                if quality_missing:
                    if len(candidate_quality) == 1:
                        merged_quality = tuple(sorted(existing_quality + candidate_quality))
                    else:
                        merged_quality = tuple(sorted(set(existing_quality) | set(candidate_quality)))
                else:
                    merged_quality = existing_quality
                
                if event_missing:
                    if len(candidate_event) == 1:
                        merged_event = tuple(sorted(existing_event + candidate_event))
                    else:
                        merged_event = tuple(sorted(set(existing_event) | set(candidate_event)))
                else:
                    merged_event = existing_event
                
                if slow_key_missing:
                    if len(candidate_slow_keys) == 1:
                        merged_slow_keys = tuple(sorted(existing_slow_keys + candidate_slow_keys))
                    else:
                        merged_slow_keys = tuple(sorted(set(existing_slow_keys) | set(candidate_slow_keys)))
                else:
                    merged_slow_keys = existing_slow_keys
                
                if anchor_missing:
                    merged_anchor = tuple(sorted(set(existing_anchor) | set(candidate_anchor)))
                else:
                    merged_anchor = existing_anchor
                
                
                updated_item = AttractorPrestateItem(
                    prestate_key=existing_item.prestate_key,
                    source_layer=existing_item.source_layer,
                    trace_signature=existing_item.trace_signature,
                    evidence_count=new_evidence_count,
                    cycle_hits=max(existing_item.cycle_hits, candidate.cycle_hits),
                    source_quality_set=merged_quality,
                    source_event_set=merged_event,
                    source_slow_keys=merged_slow_keys,
                    anchor_ids=merged_anchor,
                    first_seen_cycle=new_first_seen_cycle,
                    last_seen_cycle=new_last_seen_cycle,
                )
                registry[key] = updated_item
                reused_count += 1
    
    summary = {
        "language_attractor_prestate_candidate_count": len(language_attractor_prestate_candidates),
        "language_attractor_prestate_new_count": new_count,
        "language_attractor_prestate_reused_count": reused_count,
    }
    
    return summary


# Corpus memory observation


def run_n13b_3_corpus_memory_observation(
    record_pipeline_results: list[dict],
) -> tuple:
    """
    运行 corpus memory observation。
    """
    # 初始化独立的 StructureMemoryState
    temp_structure_memory = StructureMemoryState(
        short_memory={},
        slow_memory={},
        family_registry={},
        attractor_prestate_registry={},
        current_cycle_index=0,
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
        short_mem_summary_1 = apply_language_short_memory_replay_update(
            structure_memory=temp_structure_memory,
            language_prestate_candidates=language_prestate_candidates,
            step_index=cycle_index,
        )
        
        # 第二轮
        short_mem_summary_2 = apply_language_short_memory_replay_update(
            structure_memory=temp_structure_memory,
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
            temp_structure_memory.short_memory,
        )
        
        family_summary_1 = apply_language_family_replay_update(
            structure_memory=temp_structure_memory,
            language_family_candidates=language_family_candidates_1,
            summary=None,
        )
        
        # 第二次 collect + update（复用 round1 的 candidates）
        language_family_candidates_2 = language_family_candidates_1
        
        family_summary_2 = apply_language_family_replay_update(
            structure_memory=temp_structure_memory,
            language_family_candidates=language_family_candidates_2,
            summary=None,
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
            family_registry=temp_structure_memory.family_registry,
            cycle_index=cycle_index_1,
        )
        
        slow_summary_1 = apply_language_slow_memory_replay_update(
            structure_memory=temp_structure_memory,
            language_slow_candidates=slow_candidates_1,
            cycle_index=cycle_index_1,
        )
        
        # 第二轮 - 复用 round1 的 candidate list
        slow_candidates_2 = slow_candidates_1
        
        slow_summary_2 = apply_language_slow_memory_replay_update(
            structure_memory=temp_structure_memory,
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
            temp_structure_memory.slow_memory
        )
        
        attractor_summary_1 = apply_language_attractor_prestate_replay_update(
            structure_memory=temp_structure_memory,
            language_attractor_prestate_candidates=attractor_candidates_1,
        )
        
        # 第二次 collect + update（复用 round1 的 candidates）
        attractor_candidates_2 = attractor_candidates_1
        
        attractor_summary_2 = apply_language_attractor_prestate_replay_update(
            structure_memory=temp_structure_memory,
            language_attractor_prestate_candidates=attractor_candidates_2,
        )
        
        # 以第二次 summary 为准
        attractor_summary = attractor_summary_2
        
        # 检查是否有 record 产生了 attractor prestate（candidate_count > 0 表示有处理）
        if attractor_summary.get("language_attractor_prestate_candidate_count", 0) > 0:
            n13b_3_record_with_attractor_prestate_count += 1
        
        # 检查 raw_text leak
        total_raw_text_leak_count += result.get("raw_text_leak_count", 0)
    
    # 统计
    final_structure_memory = temp_structure_memory
    
    # 计算 compact summary 需要的字段
    n13b_3_language_short_memory_count = len(final_structure_memory.short_memory)
    n13b_3_language_family_count = len(final_structure_memory.family_registry)
    n13b_3_language_slow_memory_count = len(final_structure_memory.slow_memory)
    n13b_3_language_attractor_prestate_count = len(final_structure_memory.attractor_prestate_registry)
    n13b_3_corpus_memory_raw_text_leak_count = total_raw_text_leak_count
    
    summary = {
        "n13b_3_record_with_short_memory_count": n13b_3_record_with_short_memory_count,
        "n13b_3_record_with_family_count": n13b_3_record_with_family_count,
        "n13b_3_record_with_slow_memory_count": n13b_3_record_with_slow_memory_count,
        "n13b_3_record_with_attractor_prestate_count": n13b_3_record_with_attractor_prestate_count,
        "n13b_3_language_short_memory_count": n13b_3_language_short_memory_count,
        "n13b_3_language_family_count": n13b_3_language_family_count,
        "n13b_3_language_slow_memory_count": n13b_3_language_slow_memory_count,
        "n13b_3_language_attractor_prestate_count": n13b_3_language_attractor_prestate_count,
        "n13b_3_corpus_memory_raw_text_leak_count": n13b_3_corpus_memory_raw_text_leak_count,
    }
    
    return final_structure_memory, summary



def collect_n13b_4_stable_projection_inputs(
    record_pipeline_results: list[dict],
) -> tuple:
    """
    收集 stable projection 输入。
    """
    
    all_candidates = []
    source_map = {}
    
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
    构造 stable language structures。
    """
    # 按 candidate_signature 分组，构建 stable structures
    signature_to_candidates = {}
    signature_to_source_info = {}
    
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

def collect_n13b_4_stable_projection_summary(
    all_candidates: list[LanguagePrestateCandidate],
    stable_language_structures: list,
    source_map: dict,
    selected_record_count: int,
) -> dict:
    """
    汇总 stable projection summary。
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



# 语义记忆观测

def build_n13b_5_language_semantic_candidates(
    all_candidates: list[LanguagePrestateCandidate],
    stable_language_structures: list,
    source_map: dict | None = None,
) -> list:
    """
    构造 semantic candidates。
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
# fine_prestate_key + stable_key -> binding_signature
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

def run_n13b_5_semantic_memory_observation(
    semantic_candidates: list,
) -> tuple:
    """
    运行 semantic memory observation。
    """
    # 初始化独立 SemanticMemoryState
    temp_semantic_memory = SemanticMemoryState(
        semantic_binding_registry={},
        semantic_attractor_registry={},
        semantic_export_registry={},
    )
    
    # 构造最小临时 SystemState
    temp_state = SystemState(
        structure_memory=StructureMemoryState(
            short_memory={},
            slow_memory={},
            family_registry={},
            attractor_prestate_registry={},
            current_cycle_index=0,
        ),
        semantic_memory=temp_semantic_memory,
        step_index=0,
    )
    
# semantic binding
    temp_state, n13_2_summary = update_language_semantic_binding_registry_from_candidates(
        state=temp_state,
        language_semantic_candidates=semantic_candidates,
        step_index=temp_state.step_index,
    )
    
# semantic attractor
    groups = collect_language_semantic_binding_groups_by_stable_key(
        state=temp_state,
        language_semantic_candidates=semantic_candidates,
    )
    
    temp_state, n13_3_summary = update_language_semantic_attractor_registry_from_groups(
        state=temp_state,
        groups=groups,
    )
    
# semantic export
    language_semantic_attractors = collect_language_semantic_export_candidates_from_attractor_registry(
        state=temp_state,
    )
    
    temp_state, n13_4_summary = update_language_semantic_export_registry_from_attractors(
        state=temp_state,
        language_semantic_attractors=language_semantic_attractors,
        step_index=temp_state.step_index,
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
    汇总 semantic memory scaling observation。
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
        if hasattr(item, 'export_readiness_score'):
            export_readinesses.append(item.export_readiness_score)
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
    
    # 检查语义候选
    for candidate in semantic_candidates:
        if hasattr(candidate, 'raw_text') or hasattr(candidate, 'normalized_text'):
            raw_text_leak_count += 1
    
    # 检查绑定
    for item in semantic_memory.semantic_binding_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            raw_text_leak_count += 1
    
    # 检查吸引子
    for item in semantic_memory.semantic_attractor_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            raw_text_leak_count += 1
    
    # 检查导出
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



# 内容画像辅助函数

def build_n13b_6_record_content_profiles(
    selected_records: list,
) -> list[dict]:
    """
    构造 record content profile。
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
    收集 similar / different record pairs。
    """

    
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
    构造 record semantic neighborhood。
    """
    binding_sig_to_source_ids = {}
    for candidate in semantic_candidates:
        if hasattr(candidate, 'binding_signature') and hasattr(candidate, 'source_tags'):
            sig = candidate.binding_signature
            if sig not in binding_sig_to_source_ids:
                binding_sig_to_source_ids[sig] = set()
            binding_sig_to_source_ids[sig].update(candidate.source_tags)
    
    neighborhoods = {}
    for record in selected_records:
        neighborhoods[record.source_id] = {
            "binding_keys": set(),
            "attractor_keys": set(),
            "export_keys": set(),
        }
    
    # 通过 binding.semantic_signature 对齐到 source_ids
    for binding_key, binding_item in semantic_memory.semantic_binding_registry.items():
        if hasattr(binding_item, 'semantic_signature'):
            sig = binding_item.semantic_signature
            source_ids = binding_sig_to_source_ids.get(sig, set())
            
            for source_id in source_ids:
                if source_id in neighborhoods:
                    neighborhoods[source_id]["binding_keys"].add(binding_key)
    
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
    汇总 semantic neighborhood 观测指标。
    """
    selected_record_count = len(selected_records)
    topic_clusters = set(p["topic_cluster"] for p in content_profiles)
    topic_cluster_count = len(topic_clusters)
    content_profile_count = len(content_profiles)
    
    similar_pair_count = len(similar_pairs)
    different_pair_count = len(different_pairs)
    
    # 内容重叠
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
    
    # 绑定邻域重叠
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
    # 检查邻域（不应包含原始文本）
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
# [OBSERVATION_FUNCTIONS]
# ============================================================================
# 分析、观测与统计函数

# 观测边界
# observation functions 只读取当前结构状态，输出统计与一致性检查。
# observation 不承担结构选择、记忆写入或 semantic 判定。




# 审计摘要辅助函数

def collect_n13b_7_semantic_audit_summary(
    semantic_memory,
    n13b_6_summary: dict,
) -> dict:
    """
    检查 semantic binding / attractor / export 的一致性和 raw_text 泄漏。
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
    
    # 检查绑定
    for item in semantic_memory.semantic_binding_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            raw_text_leak_count += 1
    
    # 检查吸引子
    for item in semantic_memory.semantic_attractor_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            raw_text_leak_count += 1
    
    # 检查导出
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


# ============================================================================
# [PIPELINE_CORE]
# ============================================================================

# 跨层主链
# - language frame → occurrence / hierarchy → exposure / trace。
# - trace → context bundle → prestate candidate → short memory → family → slow memory → attractor prestate。
# - stable language structure → semantic binding → semantic attractor → semantic export。
# - semantic export → neighborhood → audit。

def build_n13b_shared_pipeline_context(
    path: str = DEFAULT_N13B_JSONL_CORPUS_PATH,
) -> Tuple[N13bPipelineContext, dict, dict]:
    """
    构建 shared pipeline context。

    构建顺序：
    selected records
    → record pipeline
    → corpus memory observation
    → stable projection
    → semantic memory
    → neighborhood
    → audit
    → ready summary。

    构建阶段契约：
    selected records：corpus path / shard spec → context.selected_records
    record pipeline：context.selected_records → context.record_pipeline_results / context.n13b_3_summary
    stable projection：context.record_pipeline_results → context.all_candidates / context.source_map / context.stable_language_structures / context.n13b_4_summary
    semantic memory：context.stable_language_structures → context.semantic_candidates / context.semantic_memory / context.n13b_5_summary
    neighborhood：context.semantic_memory → context.content_profiles / context.similar_pairs / context.different_pairs / context.record_neighborhoods / context.n13b_6_summary
    audit：context.semantic_memory / context.record_neighborhoods → context.n13b_7_summary
    ready summary：context summaries → shared_context_ready_summary

    返回已构建的 N13bPipelineContext，
    供 summary / observation / runtime 读取。
    """
    context = N13bPipelineContext()
    
    # 总计时器
    t_start = time.perf_counter()
    stage_seconds = {}
    
    # Stage 1: Load and select records
    selected_records, load_select_summary, load_select_seconds = build_n13b_load_select_stage(path)
    context.selected_records = selected_records
    stage_seconds["load_and_select"] = load_select_seconds
    
    # Stage 2: Record pipeline
    record_pipeline_results, n13b_3_record_summary_base, record_pipeline_seconds = build_n13b_record_pipeline_stage(selected_records)
    context.record_pipeline_results = record_pipeline_results
    stage_seconds["record_pipeline"] = record_pipeline_seconds
    
    # Stage 3: Corpus memory observation
    corpus_memory_state, memory_summary, n13b_3_summary, corpus_memory_observation_seconds = build_n13b_corpus_memory_stage(
        record_pipeline_results, n13b_3_record_summary_base
    )
    context.n13b_3_summary = n13b_3_summary
    stage_seconds["corpus_memory_observation"] = corpus_memory_observation_seconds
    
    # Stage 4: Stable projection
    all_candidates, source_map, stable_language_structures, n13b_4_summary, stable_projection_seconds = build_n13b_stable_projection_stage(
        record_pipeline_results, selected_records
    )
    context.all_candidates = all_candidates
    context.source_map = source_map
    context.stable_language_structures = stable_language_structures
    context.n13b_4_summary = n13b_4_summary
    stage_seconds["stable_projection"] = stable_projection_seconds
    
    # Stage 5: Semantic memory
    semantic_candidates, semantic_memory, n13b_5_summary, semantic_memory_seconds = build_n13b_semantic_memory_stage(
        selected_records, all_candidates, stable_language_structures, source_map
    )
    context.semantic_candidates = semantic_candidates
    context.semantic_memory = semantic_memory
    context.n13b_5_summary = n13b_5_summary
    stage_seconds["semantic_memory"] = semantic_memory_seconds
    
    # Stage 6: Neighborhood
    content_profiles, similar_pairs, different_pairs, record_neighborhoods, n13b_6_summary, neighborhood_seconds = build_n13b_neighborhood_stage(
        selected_records, semantic_candidates, semantic_memory
    )
    context.content_profiles = content_profiles
    context.similar_pairs = similar_pairs
    context.different_pairs = different_pairs
    context.record_neighborhoods = record_neighborhoods
    context.n13b_6_summary = n13b_6_summary
    stage_seconds["neighborhood"] = neighborhood_seconds
    
    # Stage 7: Audit
    n13b_7_summary, audit_summary_seconds = build_n13b_audit_stage(semantic_memory, n13b_6_summary)
    context.n13b_7_summary = n13b_7_summary
    stage_seconds["audit_summary"] = audit_summary_seconds
    
    # 计算总时间
    t_end = time.perf_counter()
    stage_seconds["total"] = t_end - t_start
    
    # Stage 8: Build ready and runtime summary
    n13b_8a_summary, n13b_8b_summary = build_n13b_ready_and_runtime_summary(context, stage_seconds)
    
    # 将 n13b_4_summary ~ n13b_7_summary 中的 ready flag 合并到 n13b_3_summary
    if context.n13b_4_summary and 'n13b_4_ready_flag' in context.n13b_4_summary:
        n13b_3_summary['n13b_4_ready_flag'] = context.n13b_4_summary['n13b_4_ready_flag']
    if context.n13b_5_summary and 'n13b_5_ready_flag' in context.n13b_5_summary:
        n13b_3_summary['n13b_5_ready_flag'] = context.n13b_5_summary['n13b_5_ready_flag']
    if context.n13b_6_summary and 'n13b_6_ready_flag' in context.n13b_6_summary:
        n13b_3_summary['n13b_6_ready_flag'] = context.n13b_6_summary['n13b_6_ready_flag']
    if context.n13b_7_summary and 'n13b_7_ready_flag' in context.n13b_7_summary:
        n13b_3_summary['n13b_7_ready_flag'] = context.n13b_7_summary['n13b_7_ready_flag']
    
    return context, n13b_8a_summary, n13b_8b_summary


# ============================================================================
# [STAGE_FUNCTIONS]
# 阶段函数：拆分 build_n13b_shared_pipeline_context 的各阶段逻辑
# ============================================================================

def build_n13b_load_select_stage(
    path: str = DEFAULT_N13B_JSONL_CORPUS_PATH,
) -> Tuple[list, dict, float]:
    """
    Stage 1: Load and select records.
    
    Returns:
        selected_records: 选中的记录列表
        load_select_summary: 加载和选择阶段的summary（目前为空dict）
        load_select_seconds: 耗时（秒）
    """
    t_load_start = time.perf_counter()
    
    # load records from JSONL file
    records, _ = load_n13b_jsonl_corpus(path)
    
    shard_spec = CorpusShardSpec(
        shard_id="n13b_2_balanced_1mb_preview",
        selection_mode="balanced_by_topic",
        max_records=get_corpus_scale_record_limit(),
        min_quality_score=0.93,
        records_per_topic_cluster=get_corpus_scale_records_per_topic_cluster(),
    )
    
    # select records by shard spec
    selected_records, _, _ = select_n13b_corpus_shard(records, shard_spec)
    
    t_load_end = time.perf_counter()
    load_select_seconds = t_load_end - t_load_start
    
    load_select_summary = {}
    
    return selected_records, load_select_summary, load_select_seconds


def build_n13b_record_pipeline_stage(
    selected_records: list,
) -> Tuple[list, dict, float]:
    """
    Stage 2: Run record language pipeline.
    
    Returns:
        record_pipeline_results: pipeline结果列表
        n13b_3_record_summary_base: n13b_3 summary的基础部分（不含memory observation）
        record_pipeline_seconds: 耗时（秒）
    """
    t_record_start = time.perf_counter()
    
    record_pipeline_results = []
    # run record pipeline for each selected record
    for record in selected_records:
        try:
            result = run_n13b_3_record_language_pipeline(record)
            record_pipeline_results.append(result)
        except Exception as e:
            print(f"Failed to process record {record.source_id}: {e}")
    
    t_record_end = time.perf_counter()
    record_pipeline_seconds = t_record_end - t_record_start
    
    # 计算基础统计信息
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
    
    n13b_3_record_summary_base = {
        "selected_record_count": selected_record_count,
        "processed_count": processed_count,
        "failed_count": failed_count,
        "topic_clusters": topic_clusters,
        "domains": domains,
        "total_language_frame_count": total_language_frame_count,
        "total_language_occurrence_count": total_language_occurrence_count,
        "total_language_hierarchy_edge_count": total_language_hierarchy_edge_count,
        "total_language_exposure_count": total_language_exposure_count,
        "total_language_trace_count": total_language_trace_count,
        "total_context_bundle_count": total_context_bundle_count,
        "total_language_prestate_candidate_count": total_language_prestate_candidate_count,
        "total_raw_text_leak_count": total_raw_text_leak_count,
        "record_with_frame_count": record_with_frame_count,
        "record_with_hierarchy_count": record_with_hierarchy_count,
        "record_with_prestate_count": record_with_prestate_count,
    }
    
    return record_pipeline_results, n13b_3_record_summary_base, record_pipeline_seconds


def build_n13b_corpus_memory_stage(
    record_pipeline_results: list,
    n13b_3_record_summary_base: dict,
) -> Tuple[dict, dict, dict, float]:
    """
    Stage 3: Corpus memory observation.
    
    Returns:
        corpus_memory_state: corpus memory状态
        memory_summary: memory observation summary
        n13b_3_summary: 完整的n13b_3 summary
        corpus_memory_observation_seconds: 耗时（秒）
    """
    t_corpus_mem_start = time.perf_counter()
    
    corpus_memory_state, memory_summary = run_n13b_3_corpus_memory_observation(
        record_pipeline_results=record_pipeline_results,
    )
    
    t_corpus_mem_end = time.perf_counter()
    corpus_memory_observation_seconds = t_corpus_mem_end - t_corpus_mem_start
    
    # 构建完整的n13b_3_summary
    selected_record_count = n13b_3_record_summary_base["selected_record_count"]
    processed_count = n13b_3_record_summary_base["processed_count"]
    failed_count = n13b_3_record_summary_base["failed_count"]
    topic_clusters = n13b_3_record_summary_base["topic_clusters"]
    domains = n13b_3_record_summary_base["domains"]
    
    total_language_frame_count = n13b_3_record_summary_base["total_language_frame_count"]
    total_language_occurrence_count = n13b_3_record_summary_base["total_language_occurrence_count"]
    total_language_hierarchy_edge_count = n13b_3_record_summary_base["total_language_hierarchy_edge_count"]
    total_language_exposure_count = n13b_3_record_summary_base["total_language_exposure_count"]
    total_language_trace_count = n13b_3_record_summary_base["total_language_trace_count"]
    total_context_bundle_count = n13b_3_record_summary_base["total_context_bundle_count"]
    total_language_prestate_candidate_count = n13b_3_record_summary_base["total_language_prestate_candidate_count"]
    total_raw_text_leak_count = n13b_3_record_summary_base["total_raw_text_leak_count"]
    
    record_with_frame_count = n13b_3_record_summary_base["record_with_frame_count"]
    record_with_hierarchy_count = n13b_3_record_summary_base["record_with_hierarchy_count"]
    record_with_prestate_count = n13b_3_record_summary_base["record_with_prestate_count"]
    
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
    
    return corpus_memory_state, memory_summary, n13b_3_summary, corpus_memory_observation_seconds


def build_n13b_stable_projection_stage(
    record_pipeline_results: list,
    selected_records: list,
) -> Tuple[list, dict, list, dict, float]:
    """
    Stage 4: Stable projection.
    
    Returns:
        all_candidates: 所有候选
        source_map: 源映射
        stable_language_structures: 稳定语言结构
        n13b_4_summary: n13b_4 summary
        stable_projection_seconds: 耗时（秒）
    """
    t_stable_input_start = time.perf_counter()
    
    # collect candidates and source map from pipeline results
    all_candidates, source_map = collect_n13b_4_stable_projection_inputs(
        record_pipeline_results=record_pipeline_results,
    )
    
    # build stable language structures from candidates
    stable_language_structures = build_n13b_4_stable_language_structures(
        all_candidates=all_candidates,
        source_map=source_map,
    )
    
    # 收集 stable projection summary
    n13b_4_summary = collect_n13b_4_stable_projection_summary(
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        source_map=source_map,
        selected_record_count=len(selected_records),
    )
    
    t_stable_end = time.perf_counter()
    stable_projection_seconds = t_stable_end - t_stable_input_start
    
    return all_candidates, source_map, stable_language_structures, n13b_4_summary, stable_projection_seconds


def build_n13b_semantic_memory_stage(
    selected_records: list,
    all_candidates: list,
    stable_language_structures: list,
    source_map: dict,
) -> Tuple[list, object, dict, float]:
    """
    Stage 5: Semantic memory.
    
    Returns:
        semantic_candidates: 语义候选
        semantic_memory: 语义记忆对象
        n13b_5_summary: n13b_5 summary
        semantic_memory_seconds: 耗时（秒）
    """
    t_semantic_candidate_start = time.perf_counter()
    
    # build semantic candidates from stable structures
    semantic_candidates = build_n13b_5_language_semantic_candidates(
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        source_map=source_map,
    )
    
    # build semantic memory from candidates
    semantic_memory, semantic_summary = run_n13b_5_semantic_memory_observation(
        semantic_candidates=semantic_candidates,
    )
    
    # 收集 semantic memory summary
    n13b_5_summary = collect_n13b_5_semantic_scaling_summary(
        selected_records=selected_records,
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
        source_map=source_map,
        semantic_summary=semantic_summary,
    )
    
    t_semantic_end = time.perf_counter()
    semantic_memory_seconds = t_semantic_end - t_semantic_candidate_start
    
    return semantic_candidates, semantic_memory, n13b_5_summary, semantic_memory_seconds


def build_n13b_neighborhood_stage(
    selected_records: list,
    semantic_candidates: list,
    semantic_memory: object,
) -> Tuple[list, list, list, list, dict, float]:
    """
    Stage 6: Neighborhood.
    
    Returns:
        content_profiles: 内容画像
        similar_pairs: 相似对
        different_pairs: 不同对
        record_neighborhoods: 记录邻域
        n13b_6_summary: n13b_6 summary
        neighborhood_seconds: 耗时（秒）
    """
    t_neighborhood_start = time.perf_counter()
    
    # build content profiles from selected records
    content_profiles = build_n13b_6_record_content_profiles(selected_records)
    
    # build similar and different pairs from content profiles
    similar_pairs, different_pairs = build_n13b_6_record_pairs(content_profiles)
    
    # build neighborhoods from records and semantic data
    record_neighborhoods = build_n13b_6_record_semantic_neighborhoods(
        selected_records=selected_records,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
    )
    
    n13b_6_summary = collect_n13b_6_semantic_neighborhood_summary(
        selected_records=selected_records,
        content_profiles=content_profiles,
        similar_pairs=similar_pairs,
        different_pairs=different_pairs,
        neighborhoods=record_neighborhoods,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
    )
    
    t_neighborhood_end = time.perf_counter()
    neighborhood_seconds = t_neighborhood_end - t_neighborhood_start
    
    return content_profiles, similar_pairs, different_pairs, record_neighborhoods, n13b_6_summary, neighborhood_seconds


def build_n13b_audit_stage(
    semantic_memory: object,
    n13b_6_summary: dict,
) -> Tuple[dict, float]:
    """
    Stage 7: Audit.
    
    Returns:
        n13b_7_summary: n13b_7 summary
        audit_summary_seconds: 耗时（秒）
    """
    t_audit_start = time.perf_counter()
    
    # build audit summary
    n13b_7_summary = collect_n13b_7_semantic_audit_summary(
        semantic_memory=semantic_memory,
        n13b_6_summary=n13b_6_summary,
    )
    
    t_audit_end = time.perf_counter()
    audit_summary_seconds = t_audit_end - t_audit_start
    
    return n13b_7_summary, audit_summary_seconds


def build_n13b_ready_and_runtime_summary(
    context: N13bPipelineContext,
    stage_seconds: dict,
) -> Tuple[dict, dict]:
    """
    Stage 8: Build ready flag and runtime summary.
    
    Args:
        context: 已填充的pipeline context
        stage_seconds: 各阶段耗时的字典
    
    Returns:
        n13b_8a_summary: ready summary
        n13b_8b_summary: runtime summary
    """
    # build context ready summary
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
    n13b_8b_total_runtime_seconds = stage_seconds.get("total", 0)
    
    # summary (timing + scale baseline)
    n13b_8b_summary = {
        # 时间字段
        "n13b_8b_total_runtime_seconds": n13b_8b_total_runtime_seconds,
        "n13b_8b_load_and_select_seconds": stage_seconds.get("load_and_select", 0),
        "n13b_8b_record_pipeline_seconds": stage_seconds.get("record_pipeline", 0),
        "n13b_8b_corpus_memory_observation_seconds": stage_seconds.get("corpus_memory_observation", 0),
        "n13b_8b_stable_projection_seconds": stage_seconds.get("stable_projection", 0),
        "n13b_8b_semantic_memory_seconds": stage_seconds.get("semantic_memory", 0),
        "n13b_8b_neighborhood_seconds": stage_seconds.get("neighborhood", 0),
        "n13b_8b_audit_summary_seconds": stage_seconds.get("audit_summary", 0),
        # 规模基线字段
        "n13b_8b_selected_record_count": len(context.selected_records),
        "n13b_8b_record_pipeline_result_count": len(context.record_pipeline_results),
        "n13b_8b_all_candidate_count": len(context.all_candidates),
        "n13b_8b_stable_structure_count": len(context.stable_language_structures),
        "n13b_8b_semantic_candidate_count": len(context.semantic_candidates),
        "n13b_8b_semantic_binding_count": len(context.semantic_memory.semantic_binding_registry) if context.semantic_memory else 0,
        "n13b_8b_content_profile_count": len(context.content_profiles),
        "n13b_8b_record_neighborhood_count": len(context.record_neighborhoods),
    }
    
    return n13b_8a_summary, n13b_8b_summary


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
    构造 LanguageFrameItem。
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





# 原始文本辅助函数







# 帧收集辅助函数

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
    提取唯一中文字符。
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
    source_tag: str = "",
) -> tuple[list[LanguageFrameItem], dict]:
    """
    收集 language frame candidates。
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


# Occurrence 辅助函数

def find_all_text_offsets(raw_text: str, target_text: str) -> list[tuple[int, int]]:
    """
    查找文本中所有出现位置。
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
    从指定位置查找文本。
    """
    pos = raw_text.find(target_text, start_pos)
    if pos == -1:
        return (-1, -1)
    return (pos, pos + len(target_text))


def build_language_frame_occurrence(
    frame_type: str,
    raw_text: str,
    occurrence_index: int,
    source_tag: str = "",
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
    根据 offset 找到对应的 sentence。
    """
    for sent_occ in sentence_occurrences:
        if sent_occ.start_offset <= offset < sent_occ.end_offset:
            return (sent_occ.paragraph_index, sent_occ.sentence_index)
    return (-1, -1)


def build_language_occurrences_from_sample(
    raw_text: str,
    word_candidates: list[str],
    source_tag: str = "",
) -> tuple[list[LanguageFrameOccurrence], dict]:
    """
    从 language frames 构造 occurrences。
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


# 层级辅助函数

def build_language_hierarchy_edge(
    parent: LanguageFrameOccurrence,
    child: LanguageFrameOccurrence,
    relation_type: str,
    source_tag: str = "",
) -> LanguageHierarchyEdge:
    """
    构造 LanguageHierarchyEdge。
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
    source_tag: str = "",
) -> tuple[list[LanguageHierarchyEdge], dict]:
    """
    从 language occurrences 构造 hierarchy edges。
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
    
    # occurrence 数量统计
    document_occurrence_count = len(document_occurrences)
    paragraph_occurrence_count = len(paragraph_occurrences)
    sentence_occurrence_count = len(sentence_occurrences)
    word_occurrence_count = len(word_occurrences)
    char_occurrence_count = len(char_occurrences)
    
    # ready flag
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


# 离线结构摘要辅助函数




# 结构一致性辅助函数








def build_language_frame_signature_from_identity(
    frame_type: str,
    language_frame_uid: str,
) -> tuple[int, int, int]:
    """
    从 frame_type 和 language_frame_uid 构建语言帧 signature。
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
    构造 language exposure signature。
    """
    return tuple(frame_signature) + (occurrence_index,)


def build_language_exposure_item_from_occurrence(
    occurrence: LanguageFrameOccurrence,
    exposure_index: int,
) -> LanguageExposureItem:
    """
    将 occurrence 转换为 language exposure。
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
        "language_exposure_ready_flag": language_exposure_ready_flag,
    }

    return exposure_sequence, summary


# 追踪辅助函数

def build_language_trace_signature(
    exposure_signature: tuple[int, ...],
) -> tuple[int, ...]:
    """
    构造 language trace signature。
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
    从 LanguageExposureItem 构建 LanguageTraceItem。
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
    从 language_exposure_sequence 构建 language_trace_items。
    """
    # 初始化
    language_trace_items = []

    # 按 language_exposure_sequence 原顺序遍历
    for trace_index, exposure in enumerate(language_exposure_sequence):
        trace_item = build_language_trace_item_from_exposure(
            exposure=exposure,
            trace_index=trace_index,
        )
        language_trace_items.append(trace_item)

    # trace summary 统计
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

    # trace consistency 检查
    exposure_by_index = {
        exposure.exposure_index: exposure
        for exposure in language_exposure_sequence
    }

    language_trace_source_missing_count = 0
    language_trace_signature_prefix_invalid_count = 0
    language_trace_exposure_signature_mismatch_count = 0

    for trace_item in language_trace_items:
        # source missing
        if trace_item.source_exposure_index not in exposure_by_index:
            language_trace_source_missing_count += 1

        # prefix invalid
        if (not trace_item.language_trace_signature or 
            trace_item.language_trace_signature[0] != LANGUAGE_TRACE_TYPE_CODE["language_exposure_trace"]):
            language_trace_signature_prefix_invalid_count += 1

        # exposure signature mismatch
        if trace_item.language_trace_signature[1:] != trace_item.exposure_signature:
            language_trace_exposure_signature_mismatch_count += 1

    # ready flag
    # [DYNAMIC EXPECTED COUNT] from language_exposure_sequence
    expected_document_count = sum(1 for e in language_exposure_sequence if e.frame_type == "document")
    expected_paragraph_count = sum(1 for e in language_exposure_sequence if e.frame_type == "paragraph")
    expected_sentence_count = sum(1 for e in language_exposure_sequence if e.frame_type == "sentence")
    expected_word_count = sum(1 for e in language_exposure_sequence if e.frame_type == "word")
    expected_char_count = sum(1 for e in language_exposure_sequence if e.frame_type == "char")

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

    # 返回 summary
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
        "language_trace_ready_flag": language_trace_ready_flag,
    }

    return language_trace_items, summary


# 上下文束辅助函数

def build_language_context_bundle_signature(
    bundle_type: str,
    parent_trace_index: int,
    child_trace_indices: tuple[int, ...],
) -> tuple[int, ...]:
    """
    构造 language context bundle signature。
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
    # 准备索引
    trace_by_occurrence_index = {
        trace.source_occurrence_index: trace
        for trace in language_trace_items
    }

    sentence_child_traces: dict[int, list[LanguageTraceItem]] = {}
    paragraph_child_traces: dict[int, list[LanguageTraceItem]] = {}
    document_child_traces: dict[int, list[LanguageTraceItem]] = {}

    language_context_bundle_parent_missing_count = 0
    language_context_bundle_child_missing_count = 0

    # 遍历 language_hierarchy_edges 聚合 children
    for edge in language_hierarchy_edges:
        # 找 parent_trace
        parent_trace = trace_by_occurrence_index.get(edge.parent_occurrence_index)
        if parent_trace is None:
            language_context_bundle_parent_missing_count += 1
            continue

        # 找 child_trace
        child_trace = trace_by_occurrence_index.get(edge.child_occurrence_index)
        if child_trace is None:
            language_context_bundle_child_missing_count += 1
            continue

        # 按 relation_type 聚合
        if edge.relation_type in ["sentence_to_word", "sentence_to_char"]:
            sentence_child_traces.setdefault(parent_trace.trace_index, []).append(child_trace)
        elif edge.relation_type == "paragraph_to_sentence":
            paragraph_child_traces.setdefault(parent_trace.trace_index, []).append(child_trace)
        elif edge.relation_type == "document_to_paragraph":
            document_child_traces.setdefault(parent_trace.trace_index, []).append(child_trace)

    # 内部构建函数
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

    # 构建三类 bundle (sentence → paragraph → document)
    # sentence_context_bundle
    for parent_trace_index in sorted(sentence_child_traces.keys()):
        parent_trace = language_trace_items[parent_trace_index]
        children = sentence_child_traces[parent_trace_index]
        append_bundle(
            bundle_type="sentence_context_bundle",
            parent_trace=parent_trace,
            child_traces=children,
            relation_type="sentence_to_word_char",
        )

    # paragraph_context_bundle
    for parent_trace_index in sorted(paragraph_child_traces.keys()):
        parent_trace = language_trace_items[parent_trace_index]
        children = paragraph_child_traces[parent_trace_index]
        append_bundle(
            bundle_type="paragraph_context_bundle",
            parent_trace=parent_trace,
            child_traces=children,
            relation_type="paragraph_to_sentence",
        )

    # document_context_bundle
    for parent_trace_index in sorted(document_child_traces.keys()):
        parent_trace = language_trace_items[parent_trace_index]
        children = document_child_traces[parent_trace_index]
        append_bundle(
            bundle_type="document_context_bundle",
            parent_trace=parent_trace,
            child_traces=children,
            relation_type="document_to_paragraph",
        )

    # summary 统计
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

    # ready flag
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

    # 返回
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
        "language_context_bundle_ready_flag": language_context_bundle_ready_flag,
    }

    return language_context_bundles, summary


# 预状态候选辅助函数

def map_bundle_type_to_language_prestate_type(bundle_type: str) -> str:
    """
    将 bundle type 映射到 language prestate type。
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
    构建 language prestate candidate signature。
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
    从 context bundle 构造 language prestate candidate。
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
    从 language_context_bundles 构建 language_prestate_candidates。
    """
    # 初始化
    language_prestate_candidates = []

    # 按 language_context_bundles 原顺序遍历
    for candidate_index, bundle in enumerate(language_context_bundles):
        candidate = build_language_prestate_candidate_from_bundle(
            bundle=bundle,
            candidate_index=candidate_index,
        )
        language_prestate_candidates.append(candidate)

    # consistency 检查
    bundle_index_set = set(bundle.bundle_index for bundle in language_context_bundles)

    language_prestate_candidate_source_missing_count = 0
    language_prestate_candidate_empty_child_count = 0

    for candidate in language_prestate_candidates:
        # source missing
        if candidate.source_bundle_index not in bundle_index_set:
            language_prestate_candidate_source_missing_count += 1

        # empty child
        if len(candidate.child_trace_indices) == 0:
            language_prestate_candidate_empty_child_count += 1

    # summary 统计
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

    # ready flag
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

    # 返回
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
        "language_prestate_candidate_ready_flag": language_prestate_candidate_ready_flag,
    }

    return language_prestate_candidates, summary


# ============================================================================
# CORE COMPACT DIAGNOSTIC
# ============================================================================



def print_diagnostic_summary_block(title: str, summary: dict, fields: tuple):
    """
    通用诊断卡片打印 helper：打印指定字段组的诊断信息。
    """
    print()
    print(f"=== {title} ===")
    for key in fields:
        print(f"{key} = {summary.get(key)}")


def build_core_default_diagnostic_block_registry() -> tuple:
    return (
        ("current", "CURRENT COMPACT SUMMARY", CURRENT_MINIMAL_FIELDS),
        ("structure", "STRUCTURE COUNT SUMMARY", STRUCTURE_MINIMAL_FIELDS),
        ("guard", "GUARD COMPACT SUMMARY", GUARD_MINIMAL_FIELDS),
        ("runtime", "RUNTIME COMPACT SUMMARY", RUNTIME_MINIMAL_FIELDS),
    )


def print_core_default_diagnostic_blocks(summary: dict) -> None:
    for block_id, title, fields in build_core_default_diagnostic_block_registry():
        print_diagnostic_summary_block(title, summary, fields)


def build_core_diagnostic_summary(
    n13b_3_summary: dict,
    n13b_4_summary: dict,
    n13b_5_summary: dict,
    n13b_6_summary: dict,
    n13b_7_summary: dict,
    n13b_8a_summary: dict,
    n13b_8b_summary: dict,
) -> dict:
    summary = {}

    summary["current_version"] = CURRENT_VERSION
    summary["n13b_pipeline_ready"] = (
        n13b_3_summary.get("n13b_pipeline_ready")
        if n13b_3_summary else None
    )

    # Structure fields from n13b_3_summary and n13b_8a_summary
    summary["selected_record_count"] = (
        n13b_3_summary.get("n13b_3_selected_record_count")
        if n13b_3_summary else
        n13b_8a_summary.get("n13b_8a_selected_record_count")
        if n13b_8a_summary else None
    )
    summary["processed_record_count"] = (
        n13b_3_summary.get("n13b_3_processed_record_count")
        if n13b_3_summary else
        n13b_8a_summary.get("n13b_8a_record_pipeline_result_count")
        if n13b_8a_summary else None
    )
    summary["prestate_candidate_count"] = (
        n13b_3_summary.get("n13b_3_language_prestate_candidate_count")
        if n13b_3_summary else None
    )
    summary["stable_structure_count"] = (
        n13b_4_summary.get("n13b_4_stable_structure_count")
        if n13b_4_summary and n13b_4_summary.get("n13b_4_stable_structure_count") is not None else
        n13b_4_summary.get("n13b_4_stable_signature_count")
        if n13b_4_summary and n13b_4_summary.get("n13b_4_stable_signature_count") is not None else
        n13b_8a_summary.get("n13b_8a_stable_structure_count")
        if n13b_8a_summary and n13b_8a_summary.get("n13b_8a_stable_structure_count") is not None else
        n13b_8b_summary.get("n13b_8b_stable_structure_count")
        if n13b_8b_summary else None
    )
    summary["semantic_candidate_count"] = (
        n13b_5_summary.get("n13b_5_semantic_candidate_count")
        if n13b_5_summary else
        n13b_8a_summary.get("n13b_8a_semantic_candidate_count")
        if n13b_8a_summary else None
    )
    summary["semantic_binding_count"] = (
        n13b_5_summary.get("n13b_5_semantic_binding_count")
        if n13b_5_summary else
        n13b_8a_summary.get("n13b_8a_semantic_binding_count")
        if n13b_8a_summary else None
    )
    summary["semantic_attractor_count"] = (
        n13b_5_summary.get("n13b_5_semantic_attractor_count")
        if n13b_5_summary else
        n13b_8a_summary.get("n13b_8a_semantic_attractor_count")
        if n13b_8a_summary else None
    )
    summary["semantic_export_count"] = (
        n13b_5_summary.get("n13b_5_semantic_export_count")
        if n13b_5_summary else
        n13b_8a_summary.get("n13b_8a_semantic_export_count")
        if n13b_8a_summary else None
    )

    summary["short_memory_count"] = (
        n13b_3_summary.get("n13b_3_language_short_memory_count")
        if n13b_3_summary else None
    )
    summary["family_count"] = (
        n13b_3_summary.get("n13b_3_language_family_count")
        if n13b_3_summary else None
    )
    summary["slow_memory_count"] = (
        n13b_3_summary.get("n13b_3_language_slow_memory_count")
        if n13b_3_summary else None
    )
    summary["attractor_prestate_count"] = (
        n13b_3_summary.get("n13b_3_language_attractor_prestate_count")
        if n13b_3_summary else None
    )

    # Guard fields from n13b_3_summary, n13b_4_summary, n13b_5_summary, n13b_6_summary
    summary["raw_text_leak_total_count"] = (
        (n13b_3_summary.get("n13b_3_raw_text_leak_count", 0) if n13b_3_summary else 0)
        + (n13b_3_summary.get("n13b_3_corpus_memory_raw_text_leak_count", 0) if n13b_3_summary else 0)
        + (n13b_4_summary.get("n13b_4_raw_text_leak_count", 0) if n13b_4_summary else 0)
        + (n13b_5_summary.get("n13b_5_raw_text_leak_count", 0) if n13b_5_summary else 0)
        + (n13b_6_summary.get("n13b_6_raw_text_leak_count", 0) if n13b_6_summary else 0)
        + (n13b_7_summary.get("n13b_7_raw_text_leak_count", 0) if n13b_7_summary else 0)
    )
    summary["semantic_label_nonempty_count"] = (
        n13b_5_summary.get("n13b_5_semantic_label_nonempty_count", 0)
        if n13b_5_summary else 0
    )
    summary["candidate_scale_watch_count"] = 0  # Placeholder
    summary["stable_overfine_watch_count"] = (
        n13b_4_summary.get("n13b_4_overfine_watch_count", 0)
        if n13b_4_summary else 0
    )
    summary["stable_overmerge_watch_count"] = (
        n13b_4_summary.get("n13b_4_overmerge_watch_count", 0)
        if n13b_4_summary else 0
    )
    summary["semantic_overmerge_watch_count"] = (
        (n13b_5_summary.get("n13b_5_attractor_overmerge_watch_count", 0) if n13b_5_summary else 0)
        + (n13b_6_summary.get("n13b_6_overmerge_watch_count", 0) if n13b_6_summary else 0)
    )
    summary["neighborhood_empty_watch_count"] = (
        1 if (n13b_6_summary.get("n13b_6_record_neighborhood_count", 0) if n13b_6_summary else 0) < (n13b_3_summary.get("n13b_3_selected_record_count", 0) if n13b_3_summary else 0) else 0
    )
    summary["recompute_risk_watch_count"] = 0  # Placeholder

    # Runtime fields from n13b_8b_summary
    summary["shared_context_runtime_seconds"] = (
        n13b_8b_summary.get("n13b_8b_total_runtime_seconds")
        if n13b_8b_summary else None
    )
    summary["top_runtime_segment_name"] = "corpus_memory_observation"  # Default priority
    summary["top_runtime_segment_seconds"] = (
        n13b_8b_summary.get("n13b_8b_corpus_memory_observation_seconds")
        if n13b_8b_summary else None
    )
    summary["corpus_memory_runtime_ratio"] = (
        (n13b_8b_summary.get("n13b_8b_corpus_memory_observation_seconds", 0) / max(n13b_8b_summary.get("n13b_8b_total_runtime_seconds", 1e-9), 1e-9))
        if n13b_8b_summary else None
    )
    summary["record_frame_pipeline_runtime_ratio"] = (
        (n13b_8b_summary.get("n13b_8b_record_pipeline_seconds", 0) / max(n13b_8b_summary.get("n13b_8b_total_runtime_seconds", 1e-9), 1e-9))
        if n13b_8b_summary else None
    )

    return summary



def print_core_diagnostic_report(
    n13b_3_summary: dict,
    n13b_4_summary: dict,
    n13b_5_summary: dict,
    n13b_6_summary: dict,
    n13b_7_summary: dict,
    n13b_8a_summary: dict,
    n13b_8b_summary: dict,
):
    core_diagnostic_summary = build_core_diagnostic_summary(
        n13b_3_summary=n13b_3_summary,
        n13b_4_summary=n13b_4_summary,
        n13b_5_summary=n13b_5_summary,
        n13b_6_summary=n13b_6_summary,
        n13b_7_summary=n13b_7_summary,
        n13b_8a_summary=n13b_8a_summary,
        n13b_8b_summary=n13b_8b_summary,
    )

    print_core_default_diagnostic_blocks(core_diagnostic_summary)



# ============================================================================
# [SUMMARY_OUTPUT]
# ============================================================================

# 输出边界
# summary / ready flag / audit / runtime 是观测出口。
# 它们读取主链结果，不反向修改 state、registry 或 pipeline 接线。

# summary registry
# core summary：core_metrics_summary / obs derived metrics。
# semantic summary：N13 / N13b semantic binding / attractor / export / neighborhood summaries。
# audit summary：N13b audit / raw text leak / material source coverage summaries。
# runtime summary：N13b.8b runtime segment summaries。





if __name__ == "__main__":
    # build shared context and record timing
    t_shared_context_start = time.perf_counter()
    shared_context, n13b_8a_summary, n13b_8b_summary = build_n13b_shared_pipeline_context()
    t_shared_context_end = time.perf_counter()
    n13b_8b_shared_context_runtime_seconds = t_shared_context_end - t_shared_context_start

    # write shared context runtime reading
    n13b_8b_summary["n13b_8b_shared_context_runtime_seconds"] = n13b_8b_shared_context_runtime_seconds

    # extract stage summaries from shared context
    n13b_3_summary = shared_context.n13b_3_summary
    n13b_4_summary = shared_context.n13b_4_summary
    n13b_5_summary = shared_context.n13b_5_summary
    n13b_6_summary = shared_context.n13b_6_summary
    n13b_7_summary = shared_context.n13b_7_summary

    # derive pipeline ready state as summary derived field
    if n13b_3_summary is not None:
        n13b_pipeline_ready = (
            bool(n13b_3_summary.get("n13b_3_ready_flag", False))
            and bool(n13b_3_summary.get("n13b_4_ready_flag", False))
            and bool(n13b_3_summary.get("n13b_5_ready_flag", False))
            and bool(n13b_3_summary.get("n13b_6_ready_flag", False))
            and bool(n13b_3_summary.get("n13b_7_ready_flag", False))
            and bool(n13b_8a_summary.get("n13b_8a_context_built", False) if n13b_8a_summary else False)
        )
        # write to all related summaries for passthrough
        n13b_3_summary["n13b_pipeline_ready"] = n13b_pipeline_ready
        if n13b_8a_summary:
            n13b_8a_summary["n13b_pipeline_ready"] = n13b_pipeline_ready


    # print compact diagnostics
    print_core_diagnostic_report(
        n13b_3_summary=n13b_3_summary,
        n13b_4_summary=n13b_4_summary,
        n13b_5_summary=n13b_5_summary,
        n13b_6_summary=n13b_6_summary,
        n13b_7_summary=n13b_7_summary,
        n13b_8a_summary=n13b_8a_summary,
        n13b_8b_summary=n13b_8b_summary,
    )

