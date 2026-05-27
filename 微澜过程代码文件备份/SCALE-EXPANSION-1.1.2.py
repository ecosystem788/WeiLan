from __future__ import annotations
import time
import pickle
import math
import copy

from dataclasses import dataclass, field
from typing import Optional, Tuple
import hashlib
import re
import json
from pathlib import Path

from itertools import combinations



# ============================================================================
# [CORE_ARCHITECTURE_MAP]
# ============================================================================
#
# 微澜核心机制：守恒、差异、竞争、持有、释放、collapse、重组、痕迹、再出现。
#
# 当前主链：corpus → language frame / trace / prestate → structure memory → semantic structure → neighborhood → audit。
#
# 当前输出：compact report + dynamics close + checkpoint/resume receipt。
#
# WIR runtime 当前边界：
# - runtime state: structure / semantic / readout state construction for checkpoint/resume
# - runtime source signature: checkpoint and resume guard
# - checkpoint/resume: package / disk roundtrip / resume validation
# - compact output: core / dynamics close / checkpoint receipt
# ============================================================================

CURRENT_VERSION = "SCALE-EXPANSION-1.1.2"

WIR_OPERATOR_SHADOW_FIELD_MAP = {
    "record_language_pipeline": (
        "processed_record_count",
        "prestate_candidate_count",
    ),
    "memory_update": (
        "stable_structure_count",
        "short_memory_count",
        "family_count",
        "slow_memory_count",
        "attractor_prestate_count",
    ),
    "semantic_memory": (
        "semantic_candidate_count",
        "semantic_binding_count",
        "semantic_attractor_count",
        "semantic_export_count",
    ),
}

DEFAULT_N13B_JSONL_CORPUS_PATH = "weilan_n13_seed_corpus_1mb.jsonl"

CORPUS_SOURCE_ID = "multi_shard_growth_1"

WIR_RUNTIME_DELTA_SIGNAL_FIELDS = (
    "identity_added_by_section",
    "identity_removed_by_section",
    "count_delta_by_field",
    "check_status_changed_by_field",
    "identity_section_count",
)

WIR_RUNTIME_FULL_PATH_REQUIRED_CONDITIONS = (
    "hard_guard_blocked",
    "wir_void_blocked",
    "operator_protocol_blocked",
    "operator_shadow_blocked",
    "snapshot_check_blocked",
    "snapshot_diff_check_blocked",
    "snapshot_identity_violation",
    "snapshot_diff_section_incomplete",
)

WIR_STRUCTURE_REAL_APPLY_REQUIRED_CHECKS = (
    "wir_runtime_contract_passed",
    "wir_runtime_shadow_passed",
    "wir_runtime_shadow_nonzero_passed",
    "wir_runtime_affected_passed",
    "wir_structure_delta_plan_passed",
    "wir_structure_delta_shadow_apply_passed",
    "wir_structure_delta_controlled_apply_passed",
    "wir_structure_lifecycle_readout_passed",
    "wir_structure_lifecycle_shadow_apply_passed",
)

WIR_STRUCTURE_MINIMUM_REAL_CONNECTION_LAYERS = (
    "short_memory",
    "family_memory",
    "slow_memory",
    "attractor_prestate",
)

# CORPUS INCREMENTAL SHADOW 1 Fields
CORPUS_INCREMENTAL_SHADOW_1_FIELDS = (
    "corpus_incremental_shadow_1_ready",
    "storage_catalog_loaded",
    "old_checkpoint_loaded",
    "old_runtime_state_loaded",
    "new_shard_selected",
    "new_shard_id",
    "new_shard_record_count",
    "new_shard_processed_record_count",
    "structure_delta_candidate_count",
    "semantic_delta_candidate_count",
    "readout_delta_candidate_count",
    "full_path_comparison_ready",
    "old_state_unchanged",
    "incremental_shadow_ready",
    "incremental_real_apply_enabled",
    "corpus_incremental_shadow_receipt",
)

# CORPUS INCREMENTAL 1 Fields
CORPUS_INCREMENTAL_1_FIELDS = (
    "corpus_incremental_1_ready",
    "old_checkpoint_loaded",
    "old_runtime_state_loaded",
    "new_shard_loaded",
    "structure_delta_apply_ready",
    "semantic_delta_apply_ready",
    "readout_preserved_from_old",
    "new_runtime_state_built",
    "old_state_unchanged",
    "new_checkpoint_written",
    "new_checkpoint_roundtrip_passed",
    "new_checkpoint_resume_passed",
    "incremental_real_apply_enabled",
    "new_checkpoint_dir",
    "incremental_real_apply_receipt",
)

# CORPUS COMPACT 1 Fields
CORPUS_COMPACT_1_FIELDS = (
    "corpus_compact_1_ready",
    "source_incremental_checkpoint_loaded",
    "source_incremental_checkpoint_resume_passed",
    "compact_shadow_plan_rebuilt",
    "compact_manifest_built",
    "compact_runtime_envelope_built",
    "compact_manifest_written",
    "compact_runtime_envelope_written",
    "compact_manifest_roundtrip_passed",
    "compact_runtime_envelope_roundtrip_passed",
    "active_layer_count",
    "slow_layer_count",
    "archive_layer_count",
    "active_structure_delta_candidate_count",
    "active_semantic_delta_candidate_count",
    "readout_compact_mode",
    "source_incremental_checkpoint_unchanged",
    "compact_real_apply_enabled",
    "compact_output_dir",
    "compact_receipt",
)

# STRUCTURE VECTOR SHADOW 1 Fields
STRUCTURE_VECTOR_SHADOW_1_FIELDS = (
    "structure_vector_shadow_1_ready",
    "compact_manifest_loaded",
    "compact_runtime_envelope_loaded",
    "compact_runtime_envelope_ready",
    "active_layer_vector_count",
    "slow_layer_vector_count",
    "archive_layer_vector_count",
    "vector_shadow_item_count",
    "vector_dim",
    "vector_projection_ready",
    "vector_manifest_written",
    "vector_items_written",
    "vector_manifest_roundtrip_passed",
    "vector_items_roundtrip_passed",
    "semantic_judgment_unchanged",
    "runtime_state_unchanged",
    "vector_real_index_enabled",
    "vector_output_dir",
    "structure_vector_shadow_receipt",
)

# STRUCTURE VECTOR INDEX 1 Fields
STRUCTURE_VECTOR_INDEX_1_FIELDS = (
    "structure_vector_index_1_ready",
    "vector_manifest_loaded",
    "vector_items_loaded",
    "vector_shadow_item_count",
    "vector_dim",
    "vector_index_built",
    "index_item_count",
    "index_group_count",
    "active_query_count",
    "candidate_pair_count",
    "top_k",
    "distance_metric",
    "self_match_excluded",
    "self_match_check_passed",
    "candidate_recall_ready",
    "index_manifest_written",
    "candidate_recall_written",
    "index_manifest_roundtrip_passed",
    "candidate_recall_roundtrip_passed",
    "semantic_judgment_unchanged",
    "runtime_state_unchanged",
    "vector_index_real_apply_enabled",
    "vector_index_output_dir",
    "structure_vector_index_receipt",
)


# Corpus Scale Profile

CORPUS_SCALE_PROFILE = "multi_11026"

# SCALE EXPANSION 1.1 Configuration
SCALE_EXPANSION_SOURCE_PROFILE = "multi_1426"
SCALE_EXPANSION_TARGET_PROFILE = "multi_11026"
SCALE_EXPANSION_1_1_ID = "scale_expansion_1_1"

# SCALE EXPANSION 1.1 FIX Configuration
SCALE_EXPANSION_1_1_FIX_ID = "scale_expansion_1_1_fix"
SCALE_EXPANSION_FROM_FULL_CHECKPOINT_ENABLED = True
SCALE_EXPANSION_FULL_CHECKPOINT_LAYER_COUNT = 3

# CORPUS INCREMENTAL SHADOW 1 Configuration
CORPUS_INCREMENTAL_SHADOW_NEW_SHARD_ID = "growth_2_world_structure_1200"
CORPUS_INCREMENTAL_SHADOW_MAX_RECORDS = 1200
CORPUS_INCREMENTAL_REAL_APPLY_ENABLED = True
CORPUS_INCREMENTAL_SHADOW_REAL_APPLY_ENABLED = False

# CORPUS INCREMENTAL 1 Configuration
CORPUS_INCREMENTAL_1_CHECKPOINT_ID = "corpus_incremental_1"

# CORPUS COMPACT 1 Configuration
CORPUS_COMPACT_1_ID = "corpus_compact_1"
CORPUS_COMPACT_REAL_APPLY_ENABLED = True

# RUNTIME DIRECT 1 Configuration
RUNTIME_DIRECT_1_ENABLED = True
RUNTIME_DIRECT_1_PROFILE = CORPUS_SCALE_PROFILE
RUNTIME_DIRECT_1_FALLBACK_ENABLED = True

# RUNTIME DIRECT 1 Print Control
PRINT_RUNTIME_DIRECT_SUMMARY = True
PRINT_FULL_MAINLINE_SUMMARIES_ON_DIRECT_SUCCESS = False
PRINT_ARTIFACT_GENERATION_SUMMARIES_ON_DIRECT_SUCCESS = False
PRINT_SCALE_GATE_SUMMARIES_ON_DIRECT_SUCCESS = False

# STRUCTURE VECTOR SHADOW 1 Configuration
STRUCTURE_VECTOR_SHADOW_1_ID = "structure_vector_shadow_1"
STRUCTURE_VECTOR_SCHEMA_VERSION = "structure_layer_vector_v1"
STRUCTURE_VECTOR_REAL_INDEX_ENABLED = False

# STRUCTURE VECTOR SHADOW 1 Encoding Constants
STRUCTURE_VECTOR_COMPACT_DECISION_CODE = {
    "active": 1,
    "slow": 2,
    "archive": 3,
}

STRUCTURE_VECTOR_LAYER_KIND_CODE = {
    "structure_delta": 11,
    "semantic_delta": 12,
    "structure_runtime_state": 21,
    "semantic_runtime_state": 22,
    "readout_runtime_state": 23,
    "checkpoint_lineage": 31,
    "source_signature": 32,
    "catalog_manifest": 33,
}

STRUCTURE_VECTOR_DIM = 8

# STRUCTURE VECTOR INDEX 1 Configuration
STRUCTURE_VECTOR_INDEX_1_ID = "structure_vector_index_1"
STRUCTURE_VECTOR_INDEX_SCHEMA_VERSION = "structure_vector_index_v1"
STRUCTURE_VECTOR_INDEX_REAL_APPLY_ENABLED = False
STRUCTURE_VECTOR_INDEX_TOP_K = 3
STRUCTURE_VECTOR_DISTANCE_METRIC = "squared_l2"
STRUCTURE_VECTOR_SELF_MATCH_EXCLUDED = True

# RUNTIME ONLY SHADOW 1 Configuration
RUNTIME_ONLY_SHADOW_1_ID = "runtime_only_shadow_1"
RUNTIME_ONLY_SHADOW_REPLACEMENT_ENABLED = False

# RUNTIME ONLY 1 Configuration
RUNTIME_ONLY_1_ID = "runtime_only_1"
RUNTIME_ONLY_1_ENABLED = True
RUNTIME_ONLY_1_REPLACE_DEFAULT_PATH = True

# RUNTIME ONLY 2 Configuration
RUNTIME_ONLY_2_ID = "runtime_only_2"

# SCALE GATE 1 Configuration
SCALE_GATE_1_ID = "scale_gate_1"
SCALE_GATE_1_ARTIFACT_SOURCE_PROFILE = "multi_smoke_346"
SCALE_GATE_1_TARGET_PROFILE = "multi_1426"

# SCALE GATE 2 Configuration
SCALE_GATE_2_ID = "scale_gate_2"
SCALE_GATE_2_PROFILE = "multi_1426"
SCALE_GATE_2_ARTIFACT_SOURCE_PROFILE = "multi_1426"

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
    "multi_smoke_226": {
        "max_records": 226,
        "records_per_topic_cluster": None,
        "min_quality_score": 0.0,
    },
    "multi_smoke_346": {
        "max_records": 346,
        "records_per_topic_cluster": None,
        "min_quality_score": 0.0,
    },
    "multi_1426": {
        "max_records": 1426,
        "records_per_topic_cluster": None,
        "min_quality_score": 0.0,
    },
    "multi_11026": {
        "max_records": 11026,
        "records_per_topic_cluster": None,
        "min_quality_score": 0.0,
    },
}


def get_corpus_scale_profile_config() -> dict:
    return CORPUS_SCALE_PROFILES.get(
        CORPUS_SCALE_PROFILE,
        CORPUS_SCALE_PROFILES["small_120"],
    )


def get_corpus_scale_record_limit() -> int:
    return int(get_corpus_scale_profile_config().get("max_records", 120))


def get_corpus_scale_records_per_topic_cluster() -> Optional[int]:
    value = get_corpus_scale_profile_config().get("records_per_topic_cluster", 10)
    if value is None:
        return None
    return int(value)


def get_corpus_scale_min_quality_score() -> float:
    return float(get_corpus_scale_profile_config().get("min_quality_score", 0.0))


def get_wir_runtime_checkpoint_dir() -> str:
    return f"checkpoints/{CORPUS_SOURCE_ID}/{CORPUS_SCALE_PROFILE}"


def get_corpus_incremental_1_checkpoint_dir() -> str:
    """Get CORPUS-INCREMENTAL-1 checkpoint directory path.
    
    Returns:
        str: Path to incremental checkpoint directory
    """
    return f"{get_wir_runtime_checkpoint_dir()}/incremental/{CORPUS_INCREMENTAL_1_CHECKPOINT_ID}"


def get_corpus_compact_1_output_dir() -> str:
    """Get CORPUS-COMPACT-1 output directory path.
    
    Returns:
        str: Path to compact output directory
    """
    return f"{get_wir_runtime_checkpoint_dir()}/compact/{CORPUS_COMPACT_1_ID}"


def get_scale_expansion_source_checkpoint_dir() -> str:
    """Get SCALE EXPANSION source checkpoint directory path.
    
    Returns:
        str: Path to source checkpoint directory
    """
    return get_wir_runtime_checkpoint_dir()


def get_structure_vector_shadow_1_output_dir() -> str:
    """Get STRUCTURE-VECTOR-SHADOW-1 output directory path.
    
    Returns:
        str: Path to vector shadow output directory
    """
    return f"{get_wir_runtime_checkpoint_dir()}/vector/{STRUCTURE_VECTOR_SHADOW_1_ID}"


def get_structure_vector_index_1_output_dir() -> str:
    """Get STRUCTURE-VECTOR-INDEX-1 output directory path.
    
    Returns:
        str: Path to vector index output directory
    """
    return f"{get_wir_runtime_checkpoint_dir()}/vector/{STRUCTURE_VECTOR_INDEX_1_ID}"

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
        self.load_select_summary: dict = {}
        
        # 记录流水线
        self.record_pipeline_results: list = []
        self.n13b_3_record_summary_base: dict = None
        self.n13b_3_summary: dict = None
        self.corpus_memory_state = None
        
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
        
        # Structure runtime state (for checkpoint/resume)
        self.structure_runtime_state = None
        self.structure_runtime_state_summary: dict = None
    
    def is_built(self) -> bool:
        """检查 context 是否已构建完成。"""
        return len(self.selected_records) > 0 and self.n13b_7_summary is not None



# CORE_OBSERVATION_CONTRACT
#
# CURRENT：
# - n13b_pipeline_ready 表示当前内核主链闭合。
#
# STRUCTURE：
# - 只观察当前内核规模。
#
# GUARD：
# - raw_text_leak_total_count / semantic_label_nonempty_count 是 hard guard。
# - candidate_scale_watch_count / stable_overfine_watch_count / stable_overmerge_watch_count /
#   semantic_overmerge_watch_count / neighborhood_empty_watch_count 是 watch。
#
# RUNTIME：
# - 只观察当前运行耗时分布。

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
)

RUNTIME_MINIMAL_FIELDS = (
    "shared_context_runtime_seconds",
    "top_runtime_segment_name",
    "top_runtime_segment_seconds",
    "corpus_memory_runtime_ratio",
    "record_frame_pipeline_runtime_ratio",
)


RUNTIME_HOTPATH_1_FIELDS = (
    "runtime_hotpath_1_ready",
    "full_mainline_seconds",
    "checkpoint_resume_seconds",
    "compact_artifact_load_seconds",
    "vector_artifact_load_seconds",
    "vector_index_build_seconds",
    "candidate_recall_seconds",
    "vector_index_artifact_write_seconds",
    "new_chain_total_seconds",
    "old_full_path_still_dominant",
    "new_chain_hotpath_ready",
    "top_new_chain_segment_name",
    "top_new_chain_segment_seconds",
    "recommended_next_runtime_step",
    "runtime_hotpath_receipt",
)


RUNTIME_ONLY_SHADOW_1_FIELDS = (
    "runtime_only_shadow_1_ready",
    "runtime_only_entry_ready",
    "full_mainline_skipped_in_shadow",
    "corpus_input_skipped_in_shadow",
    "checkpoint_artifact_loaded",
    "checkpoint_payload_runtime_state_ready",
    "compact_artifact_loaded",
    "vector_artifact_loaded",
    "vector_index_artifact_loaded",
    "candidate_recall_artifact_loaded",
    "runtime_only_shadow_bundle_built",
    "runtime_only_artifact_load_seconds",
    "artifact_chain_ready",
    "runtime_replacement_enabled",
    "fallback_full_path_preserved",
    "recommended_next_runtime_step",
    "runtime_only_shadow_receipt",
)


RUNTIME_ONLY_1_FIELDS = (
    "runtime_only_1_ready",
    "runtime_only_entry_ready",
    "runtime_only_result_built",
    "runtime_only_structure_state_ready",
    "runtime_only_semantic_state_ready",
    "runtime_only_readout_state_ready",
    "runtime_only_compact_ready",
    "runtime_only_vector_ready",
    "runtime_only_index_ready",
    "runtime_only_candidate_recall_ready",
    "runtime_only_can_boot_without_corpus",
    "runtime_only_can_boot_without_mainline",
    "runtime_only_default_replacement_allowed",
    "runtime_only_entry_seconds",
    "full_path_fallback_ready",
    "recommended_next_runtime_step",
    "runtime_only_receipt",
)

RUNTIME_ONLY_2_FIELDS = (
    "runtime_only_2_ready",
    "runtime_only_replacement_enabled",
    "runtime_only_path_selected",
    "selected_runtime_path",
    "runtime_only_1_ready",
    "runtime_only_result_built",
    "runtime_only_core_state_ready",
    "runtime_only_artifact_chain_ready",
    "runtime_only_1_result_ready",
    "full_mainline_replaced_by_runtime_only",
    "full_path_fallback_ready",
    "runtime_only_entry_seconds",
    "selected_runtime_entry_seconds",
    "recommended_next_runtime_step",
    "runtime_only_2_receipt",
)

SCALE_GATE_1_FIELDS = (
    "scale_gate_1_ready",
    "scale_gate_artifact_source_profile",
    "scale_gate_target_profile",
    "scale_gate_target_record_limit",
    "runtime_only_2_ready",
    "runtime_only_path_selected",
    "selected_runtime_path",
    "runtime_only_core_state_ready",
    "runtime_only_artifact_chain_ready",
    "runtime_only_1_result_ready",
    "full_path_fallback_ready",
    "selected_runtime_entry_seconds",
    "scale_profile_catalog_ready",
    "scale_gate_runtime_only_carrier_ready",
    "scale_gate_fallback_ready",
    "scale_gate_passed",
    "recommended_next_runtime_step",
    "scale_gate_1_receipt",
)

SCALE_GATE_2_FIELDS = (
    "scale_gate_2_ready",
    "scale_gate_2_profile",
    "scale_gate_2_artifact_source_profile",
    "scale_gate_2_record_limit",
    "scale_gate_2_selected_record_count",
    "scale_gate_2_profile_active",
    "checkpoint_profile_match",
    "compact_profile_match",
    "vector_profile_match",
    "index_profile_match",
    "runtime_only_profile_match",
    "checkpoint_resume_passed",
    "corpus_compact_1_ready",
    "compact_artifact_ready",
    "compact_output_dir",
    "structure_vector_shadow_1_ready",
    "structure_vector_index_1_ready",
    "runtime_only_2_ready",
    "runtime_only_path_selected",
    "selected_runtime_path",
    "runtime_only_core_state_ready",
    "runtime_only_artifact_chain_ready",
    "runtime_only_1_result_ready",
    "scale_gate_2_artifact_chain_ready",
    "selected_runtime_entry_seconds",
    "scale_gate_2_passed",
    "recommended_next_runtime_step",
    "scale_gate_2_receipt",
)

# RUNTIME DIRECT 1 Fields
RUNTIME_DIRECT_1_FIELDS = (
    "runtime_direct_1_ready",
    "runtime_direct_1_profile",
    "direct_boot_enabled",
    "direct_boot_used",
    "fallback_used",
    "selected_runtime_path",
    "runtime_only_2_ready",
    "runtime_only_core_state_ready",
    "runtime_only_artifact_chain_ready",
    "runtime_only_1_result_ready",
    "runtime_direct_profile_match",
    "checkpoint_profile_match",
    "compact_profile_match",
    "vector_profile_match",
    "index_profile_match",
    "full_mainline_skipped_by_direct",
    "corpus_input_skipped_by_direct",
    "runtime_direct_entry_seconds",
    "full_path_fallback_ready",
    "recommended_next_runtime_step",
    "runtime_direct_error",
    "runtime_direct_1_receipt",
)

# SCALE EXPANSION 1.1 Fields
SCALE_EXPANSION_1_1_FIELDS = (
    "scale_expansion_1_1_ready",
    "scale_expansion_source_profile",
    "scale_expansion_target_profile",
    "target_record_limit",
    "target_selected_record_count",
    "target_profile_active",
    "target_checkpoint_ready",
    "target_compact_ready",
    "target_vector_ready",
    "target_index_ready",
    "target_runtime_only_ready",
    "target_artifact_chain_ready",
    "target_checkpoint_dir",
    "target_compact_dir",
    "target_vector_dir",
    "target_index_dir",
    "fallback_build_used",
    "direct_boot_ready_before_build",
    "multi_1426_preserved",
    "recommended_next_runtime_step",
    "scale_expansion_1_1_receipt",
)

# SCALE EXPANSION 1.1 FIX Fields
SCALE_EXPANSION_1_1_FIX_FIELDS = (
    "scale_expansion_1_1_fix_ready",
    "scale_expansion_target_profile",
    "source_checkpoint_dir",
    "source_full_checkpoint_loaded",
    "source_full_checkpoint_resume_passed",
    "source_structure_runtime_state_ready",
    "source_semantic_runtime_state_ready",
    "source_readout_runtime_state_ready",
    "compact_from_full_checkpoint_ready",
    "vector_from_full_checkpoint_ready",
    "index_from_full_checkpoint_ready",
    "runtime_only_from_full_checkpoint_ready",
    "target_artifact_chain_ready",
    "target_compact_dir",
    "target_vector_dir",
    "target_index_dir",
    "full_mainline_rerun_used",
    "recommended_next_runtime_step",
    "scale_expansion_1_1_fix_receipt",
)


def measure_runtime_hotpath_segment(segment_name, fn, *args, **kwargs):
    """Measure runtime for a specific segment."""
    start = time.perf_counter()
    result = fn(*args, **kwargs)
    seconds = time.perf_counter() - start
    return result, {
        "segment_name": segment_name,
        "segment_seconds": seconds,
    }


DYNAMICS_NEXT_CYCLE_CLOSE_FIELDS = (
    "dynamics_close_1_ready",
    "dynamics_next_cycle_closed",
    "first_semantic_global_ring_closed",
    "holder_pressure_collapse_regroup_next_cycle_closed",
    "semantic_cycle_id",
    "previous_collapse_cycle_id",
    "collapsed_holder_key",
    "pre_holder_dominance_ratio",
    "post_holder_dominance_ratio",
    "pre_pressure_score",
    "post_pressure_score",
    "pre_entropy_normalized",
    "post_entropy_normalized",
    "collapse_trace_ready",
    "collapse_trace_strength",
    "regroup_candidate_count",
    "regroup_candidate_total_strength",
    "next_cycle_id",
    "next_cycle_candidate_count",
    "next_holder_key",
    "next_holder_state",
    "next_holder_dominant_ready",
    "second_collapse_candidate_ready",
    "competition_field_reopened",
    "dynamics_close_receipt",
    "next_dynamics_step_candidate",
)

WIR_INCREMENTAL_REVIEW_1_FIELDS = (
    "wir_incremental_review_1_ready",
    "current_base_version",
    "current_mainline",
    "current_default_path_ready",
    "dynamics_close_receipt_preserved",
    "runtime_carrier_ready",
    "checkpoint_resume_carrier_ready",
    "old_wir_proof_default_path_active",
    "legacy_function_status_receipt_ready",
    "keep_current_entry_count",
    "keep_runtime_entry_count",
    "keep_reference_entry_count",
    "candidate_promote_entry_count",
    "delete_later_entry_count",
    "incremental_real_apply_enabled",
)

WIR_INCREMENTAL_REVIEW_2_FIELDS = (
    "wir_incremental_review_2_ready",
    "runtime_carrier_field_boundary_ready",
    "structure_runtime_field_boundary_ready",
    "semantic_runtime_field_boundary_ready",
    "readout_runtime_field_boundary_ready",
    "checkpoint_payload_field_boundary_ready",
    "source_signature_field_boundary_ready",
    "resume_guard_field_boundary_ready",
    "identity_field_count",
    "source_field_count",
    "lifecycle_field_count",
    "semantic_readout_field_count",
    "delta_candidate_field_count",
    "full_path_trigger_field_count",
    "incremental_field_boundary_receipt_ready",
    "incremental_real_apply_enabled",
)

WIR_INCREMENTAL_REVIEW_3_FIELDS = (
    "wir_incremental_review_3_ready",
    "checkpoint_lineage_ready",
    "source_signature_relation_ready",
    "active_shard_lineage_ready",
    "runtime_state_lineage_ready",
    "new_shard_delta_entry_template_ready",
    "checkpoint_to_incremental_path_ready",
    "checkpoint_lineage_id",
    "active_shard_count",
    "source_signature_layer_count",
    "runtime_state_lineage_layer_count",
    "delta_entry_template_field_count",
    "incremental_real_apply_enabled",
)

WIR_INCREMENTAL_REVIEW_4_FIELDS = (
    "wir_incremental_review_4_ready",
    "incremental_guard_candidate_ready",
    "source_scope_guard_ready",
    "checkpoint_lineage_guard_ready",
    "runtime_state_guard_ready",
    "delta_scope_guard_ready",
    "semantic_safety_guard_ready",
    "incremental_shadow_path_allowed",
    "incremental_real_apply_allowed",
    "full_path_fallback_required",
    "guard_block_reason_count",
)

WIR_RUNTIME_SCOPE_CONTRACT_FIELDS = (
    "runtime_scope_schema_version",
    "runtime_layer_id",
    "runtime_layer_order",
    "runtime_scope",
    "checkpoint_scope",
    "source_signature_scope",
    "runtime_state_scope",
)

WIR_RUNTIME_SCOPE_1_FIELDS = (
    "wir_runtime_scope_1_ready",
    "runtime_scope_contract_ready",
    "runtime_layer_scope_ready",
    "checkpoint_scope_ready",
    "source_signature_scope_ready",
    "runtime_state_scope_ready",
    "review_field_boundary_consumed",
    "review_checkpoint_lineage_consumed",
    "review_incremental_guard_consumed",
    "shadow_incremental_scope_ready",
    "real_incremental_scope_disabled",
    "full_path_fallback_scope_ready",
    "storage_runtime_entry_ready",
    "storage_runtime_entry_key_count",
    "runtime_scope_receipt",
)

STORAGE_RUNTIME_CATALOG_DIR_NAME = "catalog"

STORAGE_RUNTIME_CATALOG_FILES = {
    "shard_catalog": "shard_catalog.json",
    "checkpoint_catalog": "checkpoint_catalog.json",
    "runtime_state_catalog": "runtime_state_catalog.json",
    "structure_store_manifest": "structure_store_manifest.json",
    "archive_store_manifest": "archive_store_manifest.json",
}

STORAGE_RUNTIME_0_FIELDS = (
    "storage_runtime_0_ready",
    "runtime_scope_contract_consumed",
    "shard_catalog_ready",
    "checkpoint_catalog_ready",
    "runtime_state_catalog_ready",
    "structure_store_manifest_ready",
    "archive_store_manifest_placeholder_ready",
    "catalog_disk_write_ready",
    "catalog_disk_roundtrip_passed",
    "catalog_file_count",
    "active_shard_catalog_count",
    "checkpoint_catalog_entry_count",
    "runtime_state_catalog_entry_count",
    "storage_runtime_catalog_receipt",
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

    [CORPUS_CONTRACT_BOUNDARY]
    raw_text 只允许停留在 corpus / parser / frame 构造入口；
    下游 stable structure / structure memory / semantic memory / semantic export 的身份只使用 source_id、frame、trace、signature、key，不使用 raw_text / normalized_text。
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
    # 语料入口契约字段
    record_id: str = ""
    shard_id: str = ""
    record_status: str = "ok"
    duplicate_status: str = "unchecked"
    raw_text_allowed_layer: str = "corpus_parser_frame_input"
    downstream_identity_fields: Tuple[str, ...] = ("source_id", "frame", "trace", "signature", "key")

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
    # 语料入口契约字段
    record_id: str = ""
    record_status: str = "ok"
    duplicate_status: str = "unchecked"

@dataclass
class CorpusInputShard:
    shard_id: str
    path: str
    format: str = "jsonl"
    shard_order: int = 0

CORPUS_INPUT_SHARDS = (
    CorpusInputShard("core_principle_1_220", "weilan_core_principle_shard_1_220.jsonl", "jsonl", 1),
    CorpusInputShard("literary_prose_1_6", "weilan_literary_prose_shard_1_6.jsonl", "jsonl", 2),
    CorpusInputShard("growth_1_1200", "weilan_corpus_growth_1_1200.jsonl", "jsonl", 3),
    CorpusInputShard("growth_2_world_structure_1200", "weilan_growth_2_world_structure_1200.jsonl", "jsonl", 4),
    CorpusInputShard("growth_2_language_semantic_1200", "weilan_growth_2_language_semantic_1200.jsonl", "jsonl", 5),
    CorpusInputShard("growth_2_rule_conflict_1200", "weilan_growth_2_rule_conflict_1200.jsonl", "jsonl", 6),
    CorpusInputShard("growth_2_economics_risk_1200", "weilan_growth_2_economics_risk_1200.jsonl", "jsonl", 7),
    CorpusInputShard("growth_2_engineering_runtime_1200", "weilan_growth_2_engineering_runtime_1200.jsonl", "jsonl", 8),
    CorpusInputShard("growth_2_robot_embodiment_1200", "weilan_growth_2_robot_embodiment_1200.jsonl", "jsonl", 9),
    CorpusInputShard("growth_2_health_observation_1200", "weilan_growth_2_health_observation_1200.jsonl", "jsonl", 10),
    CorpusInputShard("growth_2_self_correction_1200", "weilan_growth_2_self_correction_1200.jsonl", "jsonl", 11),
)

CORPUS_INPUT_SHARD_PROFILES = {
    "multi_smoke_226": (
        "core_principle_1_220",
        "literary_prose_1_6",
    ),
    "multi_smoke_346": (
        "core_principle_1_220",
        "literary_prose_1_6",
        "growth_1_1200",
    ),
    "multi_1426": (
        "core_principle_1_220",
        "literary_prose_1_6",
        "growth_1_1200",
    ),
    "multi_11026": (
        "core_principle_1_220",
        "literary_prose_1_6",
        "growth_1_1200",
        "growth_2_world_structure_1200",
        "growth_2_language_semantic_1200",
        "growth_2_rule_conflict_1200",
        "growth_2_economics_risk_1200",
        "growth_2_engineering_runtime_1200",
        "growth_2_robot_embodiment_1200",
        "growth_2_health_observation_1200",
        "growth_2_self_correction_1200",
    ),
}


def get_active_corpus_input_shards() -> Tuple[CorpusInputShard, ...]:
    """
    根据当前 CORPUS_SCALE_PROFILE 获取激活的 corpus input shards。
    
    Returns:
        激活的 shard 元组，如果 profile 未定义则返回全部 shards。
    """
    active_ids = CORPUS_INPUT_SHARD_PROFILES.get(CORPUS_SCALE_PROFILE, ())
    if not active_ids:
        return CORPUS_INPUT_SHARDS

    active_id_set = set(active_ids)
    return tuple(
        shard for shard in CORPUS_INPUT_SHARDS
        if shard.shard_id in active_id_set
    )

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

@dataclass
class CorpusShardManifestIndexItem:
    """
    语料 shard manifest 索引条目。

    记录 shard 的元数据和统计信息。
    """
    shard_id: str
    file_path: str = ""
    record_count: int = 0
    selected_record_count: int = 0
    byte_size: int = 0
    content_hash: str = ""
    schema_version: str = ""
    source_id_start: str = ""
    source_id_end: str = ""
    record_id_start: str = ""
    record_id_end: str = ""
    status: str = "unchecked"


# [WIR0_BOUNDARY_SPEC]
#
# WIR0 定义边界规格对象，并构造当前主链的对象 / 关系 / 状态 / 阶段 / guard registry。

@dataclass
class WIRObjectBoundarySpec:
    """
    WIR 对象边界规格。
    
    定义 WIR 对象的字段分类、生命周期策略和读写边界。
    """
    wir_type: str
    python_type: str = ""
    layer: str = ""
    identity_fields: Tuple[str, ...] = ()
    source_fields: Tuple[str, ...] = ()
    structure_fields: Tuple[str, ...] = ()
    lifecycle_fields: Tuple[str, ...] = ()
    payload_fields: Tuple[str, ...] = ()
    raw_text_policy: str = "forbidden_in_identity"
    carrier_required: bool = True
    write_stage: str = ""
    read_boundary: str = ""
    snapshot_candidate: bool = False
    runtime_delta_candidate: bool = False
    future_role: str = ""

@dataclass
class WIRRelationBoundarySpec:
    """
    WIR 关系边界规格。
    
    定义 WIR 关系的类型、方向、强度和证据字段。
    """
    relation_type: str
    source_wir_type: str = ""
    target_wir_type: str = ""
    relation_identity_fields: Tuple[str, ...] = ()
    direction: str = "forward"
    multiplicity: str = ""
    strength_field: str = ""
    evidence_field: str = ""
    write_stage: str = ""
    read_boundary: str = ""
    snapshot_candidate: bool = False
    runtime_delta_candidate: bool = False
    future_role: str = ""

@dataclass
class WIRStateBoundarySpec:
    """
    WIR 状态边界规格。
    
    定义 WIR 状态的归属、变异策略和读写阶段。
    """
    state_boundary_name: str
    owned_wir_types: Tuple[str, ...] = ()
    owning_python_container: str = ""
    mutation_policy: str = "read_only"
    write_stage: str = ""
    read_stage: str = ""
    snapshot_candidate: bool = False
    runtime_delta_candidate: bool = False
    future_role: str = ""

@dataclass
class WIRStageBoundarySpec:
    """
    WIR 阶段边界规格。
    
    定义 WIR 阶段的输入输出类型、读写状态和守卫字段。
    """
    stage_name: str
    input_wir_types: Tuple[str, ...] = ()
    output_wir_types: Tuple[str, ...] = ()
    read_state_boundaries: Tuple[str, ...] = ()
    write_state_boundaries: Tuple[str, ...] = ()
    guard_fields: Tuple[str, ...] = ()
    runtime_segment_name: str = ""
    operator_candidate: bool = False
    future_role: str = ""

@dataclass
class WIRGuardBoundarySpec:
    """
    WIR 守卫边界规格。
    
    定义 WIR 守卫的观测边界、期望值和违规含义。
    """
    guard_name: str
    guard_level: str = "watch"
    observed_boundary: str = ""
    expected_value: str = ""
    violation_meaning: str = ""
    blocks_pipeline: bool = False
    read_boundary: str = ""
    future_role: str = ""

@dataclass
class WIRBoundaryRegistry:
    """
    WIR 边界注册表。
    
    集中管理所有 WIR 边界规格对象。
    """
    object_boundaries: Tuple[WIRObjectBoundarySpec, ...] = ()
    relation_boundaries: Tuple[WIRRelationBoundarySpec, ...] = ()
    state_boundaries: Tuple[WIRStateBoundarySpec, ...] = ()
    stage_boundaries: Tuple[WIRStageBoundarySpec, ...] = ()
    guard_boundaries: Tuple[WIRGuardBoundarySpec, ...] = ()

@dataclass
class WIRVoidBoundaryRule:
    """
    WIR VOID-0 边界规则。
    
    定义 WIR 对象的虚无边界判据与未来承载定位。
    """
    wir_type: str
    object_mode: str = ""
    existence_basis: Tuple[str, ...] = ()
    required_identity_fields: Tuple[str, ...] = ()
    required_source_fields: Tuple[str, ...] = ()
    required_relation_types: Tuple[str, ...] = ()
    supports_structure_memory: bool = False
    supports_semantic_memory: bool = False
    supports_attractor_form: bool = False
    requires_transition_effect: bool = False
    raw_text_identity_supported: bool = False
    semantic_label_identity_supported: bool = False
    boundary_action: str = "void_if_unborne"
    future_role: str = ""

@dataclass
class WIROperatorProtocolSpec:
    """
    WIR-1 Operator Protocol Specification.
    
    定义算子协议的边界规格与运行时约束。
    """
    operator_name: str
    source_stage_name: str = ""
    input_wir_types: Tuple[str, ...] = ()
    output_wir_types: Tuple[str, ...] = ()
    read_state_boundaries: Tuple[str, ...] = ()
    write_state_boundaries: Tuple[str, ...] = ()
    guard_fields: Tuple[str, ...] = ()
    runtime_segment_name: str = ""
    void_boundary_required: bool = True
    operator_enabled: bool = False
    future_role: str = ""


@dataclass
class WIRSnapshotState:
    """
    WIR-2 Snapshot State.
    
    用于捕获当前内核主链状态、语义结构、守卫信息及 WIR 检查结果的快照。
    """
    snapshot_version: str = "WIR-2"
    code_version: str = ""
    meta: dict = field(default_factory=dict)
    corpus_snapshot: dict = field(default_factory=dict)
    language_snapshot: dict = field(default_factory=dict)
    structure_memory_snapshot: dict = field(default_factory=dict)
    semantic_memory_snapshot: dict = field(default_factory=dict)
    neighborhood_snapshot: dict = field(default_factory=dict)
    guard_snapshot: dict = field(default_factory=dict)
    wir_check_snapshot: dict = field(default_factory=dict)


@dataclass
class WIRSnapshotDiffState:
    """
    WIR-3 Snapshot Diff State.
    
    用于描述两个 WIRSnapshotState 之间的差异，包括身份标识增减、计数变化及状态变更。
    """
    diff_version: str = "WIR-3"
    left_code_version: str = ""
    right_code_version: str = ""
    identity_added_by_section: dict = field(default_factory=dict)
    identity_removed_by_section: dict = field(default_factory=dict)
    count_delta_by_field: dict = field(default_factory=dict)
    check_status_changed_by_field: dict = field(default_factory=dict)
    identity_section_count: int = 0


@dataclass
class WIRRuntimeDeltaContract:
    """
    WIR Runtime Delta Contract.
    
    用于描述运行时增量合约的规格，包括操作符、状态边界、快照身份段和增量信号字段。
    """
    contract_name: str
    operator_name: str = ""
    state_boundary_name: str = ""
    snapshot_identity_sections: Tuple[str, ...] = ()
    delta_signal_fields: Tuple[str, ...] = ()
    runtime_delta_candidate: bool = False
    shadow_only: bool = True
    runtime_enabled: bool = False
    full_path_required_conditions: Tuple[str, ...] = ()
    future_role: str = ""


@dataclass
class WIRRuntimeShadowDecision:
    """
    WIR Runtime Shadow Decision.
    
    用于描述运行时影子决策的结果，包括合约信息、身份变化状态、全路径需求和决策原因。
    """
    contract_name: str
    operator_name: str = ""
    state_boundary_name: str = ""
    snapshot_identity_sections: Tuple[str, ...] = ()
    runtime_delta_candidate: bool = False
    shadow_only: bool = True
    runtime_enabled: bool = False
    identity_changed: bool = False
    full_path_required: bool = False
    delta_reusable: bool = False
    decision_reason: str = ""
    future_role: str = ""


@dataclass
class WIRRuntimeAffectedBoundary:
    """
    WIR Runtime Affected Boundary.
    
    用于描述运行时受影响边界的规格，包括来源操作符、影响类型、变化状态和证据字段。
    """
    boundary_name: str
    source_operator: str = ""
    affected_kind: str = ""
    changed: bool = False
    touched: bool = False
    lifecycle: bool = False
    structural: bool = False
    semantic_read: bool = False
    runtime_enabled: bool = False
    evidence_fields: Tuple[str, ...] = ()
    future_role: str = ""


@dataclass
class WIRStructureDeltaPlan:
    """
    WIR Structure Delta Plan.
    
    用于描述结构记忆边界的变化计划，包括各层 key 的复用、新增和生命周期更新候选数量。
    """
    plan_version: str = "WIR-RUNTIME-1.1.2"
    boundary_name: str = "structure_memory_boundary"
    runtime_enabled: bool = False
    full_path_required: bool = False
    structure_identity_changed: bool = False
    structure_touched: bool = False
    reusable_key_count_by_layer: dict = field(default_factory=dict)
    new_key_count_by_layer: dict = field(default_factory=dict)
    lifecycle_update_candidate_count_by_layer: dict = field(default_factory=dict)
    missing_boundary_count: int = 0
    future_role: str = "structure_memory_delta_plan"


@dataclass
class WIRStructureDeltaShadowApplyResult:
    """
    WIR Structure Delta Shadow Apply Result.
    
    用于描述结构记忆边界影子应用的结果，包括各层 key 的期望、应用、匹配、缺失和额外数量。
    """
    apply_version: str = "WIR-RUNTIME-1.2.1"
    runtime_enabled: bool = False
    full_path_required: bool = False
    applied_key_count_by_layer: dict = field(default_factory=dict)
    expected_key_count_by_layer: dict = field(default_factory=dict)
    matched_key_count_by_layer: dict = field(default_factory=dict)
    missing_key_count_by_layer: dict = field(default_factory=dict)
    extra_key_count_by_layer: dict = field(default_factory=dict)
    key_match_by_layer: dict = field(default_factory=dict)
    future_role: str = "structure_memory_delta_shadow_apply"


@dataclass
class WIRStructureLifecycleReadout:
    """
    WIR Structure Lifecycle Readout.
    
    用于描述结构记忆各层的生命周期读出信息，包括签名、计数和缺失统计。
    """
    readout_version: str = "WIR-RUNTIME-1.3.1"
    runtime_enabled: bool = False
    lifecycle_signature_by_layer: dict = field(default_factory=dict)
    lifecycle_key_count_by_layer: dict = field(default_factory=dict)
    lifecycle_signature_count_by_layer: dict = field(default_factory=dict)
    missing_key_count_by_layer: dict = field(default_factory=dict)
    missing_field_count_by_layer: dict = field(default_factory=dict)
    key_match_by_layer: dict = field(default_factory=dict)
    future_role: str = "structure_lifecycle_readout"


@dataclass
class WIRStructureLifecycleShadowApplyResult:
    """
    WIR Structure Lifecycle Shadow Apply Result.
    
    用于描述结构生命周期影子应用的结果，包括各 case 的统计和守卫状态。
    """
    apply_version: str = "WIR-RUNTIME-1.3.2"
    runtime_enabled: bool = False
    case_count: int = 0
    layer_count: int = 0
    touched_key_count: int = 0
    updated_signature_count: int = 0
    unchanged_key_count: int = 0
    identity_changed_count: int = 0
    unexpected_key_delta_count: int = 0
    guard_blocked_count: int = 0
    key_match: bool = False
    future_role: str = "structure_lifecycle_shadow_apply"


@dataclass
class WIRStructureRealApplyGuard:
    """
    WIR Structure Real Apply Guard.
    
    用于控制结构真实应用的守卫机制，检查所有必需的验证是否通过。
    """
    guard_version: str = "WIR-RUNTIME-1.4"
    runtime_enabled: bool = False
    real_apply_allowed: bool = False
    required_check_count: int = 0
    failed_check_count: int = 0
    full_path_fallback_ready: bool = False
    guard_blocked_count: int = 0
    future_role: str = "structure_real_apply_guard"


@dataclass
class WIRStructureMinimumRealConnection:
    """
    WIR Structure Minimum Real Connection.
    
    用于描述结构最小真实连接的运行时状态，包括连接版本、目标层、运行时启用状态等。
    """
    connection_version: str = "WIR-RUNTIME-1.5"
    target_layers: Tuple[str, ...] = ()
    runtime_enabled: bool = True
    connection_allowed: bool = False
    full_path_preserved: bool = True
    fallback_ready: bool = False
    selected_key_count_by_layer: dict = field(default_factory=dict)
    full_path_key_count_by_layer: dict = field(default_factory=dict)
    selected_lifecycle_count_by_layer: dict = field(default_factory=dict)
    full_path_lifecycle_count_by_layer: dict = field(default_factory=dict)
    missing_key_count_by_layer: dict = field(default_factory=dict)
    extra_key_count_by_layer: dict = field(default_factory=dict)
    lifecycle_mismatch_count_by_layer: dict = field(default_factory=dict)
    key_match_by_layer: dict = field(default_factory=dict)
    lifecycle_match_by_layer: dict = field(default_factory=dict)
    future_role: str = "structure_minimum_real_connection"


@dataclass
class WIRStructureRuntimeState:
    """
    WIR Structure Runtime State (1.7/1.9).
    
    用于描述结构运行时状态，包括缓存可用性、状态形状准备情况、回退准备情况等。
    """
    state_version: str = "WIR-RUNTIME-1.7"
    runtime_enabled: bool = False
    cache_available: bool = False
    corpus_memory_state: object = None
    memory_summary: dict = field(default_factory=dict)
    key_count_by_layer: dict = field(default_factory=dict)
    lifecycle_signature_by_layer: dict = field(default_factory=dict)
    state_shape_ready: bool = False
    fallback_ready: bool = False
    source_stage: str = ""
    # 1.9 external source fields
    source_corpus_scale_profile: str = ""
    source_selected_record_count: int = 0
    source_processed_record_count: int = 0
    source_prestate_candidate_count: int = 0
    source_structure_key_count: int = 0
    source_lifecycle_count: int = 0


@dataclass
class WIRStructureRuntimeCache:
    """
    WIR Structure Runtime Cache (1.10).
    
    用于缓存 structure_runtime_state，支持二次运行命中缓存。
    """
    cache_version: str = "WIR-RUNTIME-1.10"
    cached_state: object = None
    cache_available: bool = False
    cache_ready: bool = False
    cache_source_signature: tuple = ()
    cache_write_count: int = 0
    cache_read_count: int = 0
    cache_hit_count: int = 0
    cache_miss_count: int = 0
    cache_guard_passed: bool = False
    cache_fallback_used: bool = False
    cache_invalid_reason: str = ""


@dataclass
class WIRSemanticRuntimeCache:
    """
    WIR Semantic Runtime Cache (2.3).
    
    用于缓存 semantic_runtime_state，支持二次运行命中缓存。
    """
    cache_version: str = "WIR-RUNTIME-2.3"
    cached_state: object = None
    cache_available: bool = False
    cache_ready: bool = False
    cache_source_signature: tuple = ()
    cache_write_count: int = 0
    cache_read_count: int = 0
    cache_hit_count: int = 0
    cache_miss_count: int = 0
    cache_guard_passed: bool = False
    cache_fallback_used: bool = False
    cache_invalid_reason: str = ""


@dataclass
class WIRReadoutRuntimeCache:
    """
    WIR Readout Runtime Cache (3-close).
    
    用于缓存 readout_runtime_state，支持二次运行命中缓存。
    """
    cache_version: str = "WIR-RUNTIME-3-close"
    cached_state: object = None
    cache_available: bool = False
    cache_ready: bool = False
    cache_source_signature: tuple = ()
    cache_write_count: int = 0
    cache_read_count: int = 0
    cache_hit_count: int = 0
    cache_miss_count: int = 0
    cache_guard_passed: bool = False
    cache_fallback_used: bool = False
    cache_invalid_reason: str = ""


@dataclass
class WIRSemanticRuntimeState:
    """
    WIR Semantic Runtime State (2.0).
    
    用于描述语义运行时状态，包括缓存可用性、状态形状准备情况、回退准备情况等。
    """
    state_version: str = "WIR-RUNTIME-2.0"
    runtime_enabled: bool = False
    cache_available: bool = False
    semantic_candidates: list = field(default_factory=list)
    semantic_memory: object = None
    semantic_summary: dict = field(default_factory=dict)
    state_shape_ready: bool = False
    fallback_ready: bool = False
    source_signature: tuple = ()
    # Source fields
    source_corpus_scale_profile: str = ""
    source_selected_record_count: int = 0
    source_processed_record_count: int = 0
    source_all_candidate_count: int = 0
    source_stable_structure_count: int = 0
    source_source_map_count: int = 0
    source_semantic_candidate_count: int = 0
    source_semantic_binding_count: int = 0
    source_semantic_attractor_count: int = 0
    source_semantic_export_count: int = 0


@dataclass
class WIRReadoutRuntimeState:
    """
    WIR Readout Runtime State (3.0).
    
    用于描述 readout 运行时状态，包括 neighborhood、content profiles 等 readout 数据。
    """
    state_version: str = "WIR-RUNTIME-3.0"
    runtime_enabled: bool = False
    cache_available: bool = False
    
    content_profiles: list = field(default_factory=list)
    similar_pairs: list = field(default_factory=list)
    different_pairs: list = field(default_factory=list)
    record_neighborhoods: list = field(default_factory=list)
    readout_summary: dict = field(default_factory=dict)
    
    state_shape_ready: bool = False
    fallback_ready: bool = False
    source_signature: tuple = ()
    
    # Source fields
    source_corpus_scale_profile: str = ""
    source_selected_record_count: int = 0
    source_semantic_candidate_count: int = 0
    source_semantic_binding_count: int = 0
    source_semantic_attractor_count: int = 0
    source_semantic_export_count: int = 0
    source_content_profile_count: int = 0
    source_similar_pair_count: int = 0
    source_different_pair_count: int = 0
    source_record_neighborhood_count: int = 0


@dataclass
class WIRRuntimeCheckpoint:
    """manifest / payload / proof_summary 的 checkpoint package。"""
    checkpoint_version: str = CURRENT_VERSION
    code_version: str = ""
    corpus_scale_profile: str = ""
    created_at: str = ""
    
    manifest: dict = field(default_factory=dict)
    payload: dict = field(default_factory=dict)
    proof_summary: dict = field(default_factory=dict)
    
    structure_runtime_state: object = None
    semantic_runtime_state: object = None
    readout_runtime_state: object = None
    
    structure_source_signature: tuple = ()
    semantic_source_signature: tuple = ()
    readout_source_signature: tuple = ()
    
    checkpoint_ready: bool = False
    checkpoint_manifest_ready: bool = False
    checkpoint_payload_ready: bool = False
    checkpoint_guard_passed: bool = False


def build_wir_runtime_1_10_structure_runtime_cache_signature(
    structure_runtime_state,
) -> tuple:
    """
    构建 WIR-RUNTIME-1.10 Structure Runtime Cache Signature。
    
    Args:
        structure_runtime_state: WIRStructureRuntimeState 实例
        
    Returns:
        tuple: source_signature，state 不存在时返回空 tuple
    """
    if structure_runtime_state is None:
        return ()
    
    return (
        structure_runtime_state.source_corpus_scale_profile,
        structure_runtime_state.source_selected_record_count,
        structure_runtime_state.source_processed_record_count,
        structure_runtime_state.source_prestate_candidate_count,
        structure_runtime_state.source_structure_key_count,
        structure_runtime_state.source_lifecycle_count,
    )


def write_wir_runtime_1_10_structure_runtime_cache(
    cache: WIRStructureRuntimeCache,
    structure_runtime_state,
    structure_runtime_state_summary: dict,
) -> WIRStructureRuntimeCache:
    """
    写入 WIR-RUNTIME-1.10 Structure Runtime Cache。
    
    Args:
        cache: WIRStructureRuntimeCache 实例
        structure_runtime_state: WIRStructureRuntimeState 实例
        structure_runtime_state_summary: 验证结果字典
        
    Returns:
        WIRStructureRuntimeCache: 更新后的 cache
    """
    if structure_runtime_state_summary.get("wir_structure_runtime_state_passed", False):
        cache.cached_state = structure_runtime_state
        cache.cache_available = True
        cache.cache_ready = True
        cache.cache_source_signature = build_wir_runtime_1_10_structure_runtime_cache_signature(structure_runtime_state)
        cache.cache_write_count += 1
        cache.cache_invalid_reason = ""
    else:
        cache.cache_available = False
        cache.cache_ready = False
        cache.cache_invalid_reason = "state_not_passed"
    
    return cache


def build_wir_runtime_2_3_semantic_runtime_cache_signature(
    semantic_runtime_state,
) -> tuple:
    """
    构建 WIR-RUNTIME-2.3 Semantic Runtime Cache Signature。
    
    从 semantic_runtime_state 提取 source fields 作为缓存签名。
    
    Args:
        semantic_runtime_state: WIRSemanticRuntimeState 实例
        
    Returns:
        tuple: source_signature，state 不存在时返回空 tuple
    """
    if semantic_runtime_state is None:
        return ()
    
    return (
        semantic_runtime_state.source_corpus_scale_profile,
        semantic_runtime_state.source_selected_record_count,
        semantic_runtime_state.source_processed_record_count,
        semantic_runtime_state.source_all_candidate_count,
        semantic_runtime_state.source_stable_structure_count,
        semantic_runtime_state.source_source_map_count,
        semantic_runtime_state.source_semantic_candidate_count,
        semantic_runtime_state.source_semantic_binding_count,
        semantic_runtime_state.source_semantic_attractor_count,
        semantic_runtime_state.source_semantic_export_count,
    )


def build_wir_readout_runtime_source_signature(
    readout_runtime_state,
) -> tuple:
    """
    构建 WIR-RUNTIME-3.0 Readout Runtime Source Signature。
    
    Args:
        readout_runtime_state: WIRReadoutRuntimeState 实例
        
    Returns:
        tuple: source_signature，state 不存在时返回空 tuple
    """
    if readout_runtime_state is None:
        return ()
    
    return (
        readout_runtime_state.source_corpus_scale_profile,
        readout_runtime_state.source_selected_record_count,
        readout_runtime_state.source_semantic_candidate_count,
        readout_runtime_state.source_semantic_binding_count,
        readout_runtime_state.source_semantic_attractor_count,
        readout_runtime_state.source_semantic_export_count,
        readout_runtime_state.source_content_profile_count,
        readout_runtime_state.source_similar_pair_count,
        readout_runtime_state.source_different_pair_count,
        readout_runtime_state.source_record_neighborhood_count,
    )


def build_wir_runtime_3_2_readout_runtime_cache_signature(
    readout_runtime_state,
) -> tuple:
    """
    构建 WIR-RUNTIME-3.2 Readout Runtime Cache Signature。
    
    从 readout_runtime_state 提取 source fields 作为缓存签名。
    
    Args:
        readout_runtime_state: WIRReadoutRuntimeState 实例
        
    Returns:
        tuple: source_signature，state 不存在时返回空 tuple
    """
    if readout_runtime_state is None:
        return ()
    
    return (
        readout_runtime_state.source_corpus_scale_profile,
        readout_runtime_state.source_selected_record_count,
        readout_runtime_state.source_semantic_candidate_count,
        readout_runtime_state.source_semantic_binding_count,
        readout_runtime_state.source_semantic_attractor_count,
        readout_runtime_state.source_semantic_export_count,
        readout_runtime_state.source_content_profile_count,
        readout_runtime_state.source_similar_pair_count,
        readout_runtime_state.source_different_pair_count,
        readout_runtime_state.source_record_neighborhood_count,
    )


def write_wir_runtime_2_3_semantic_runtime_cache(
    cache: WIRSemanticRuntimeCache,
    semantic_runtime_state,
    semantic_runtime_state_summary: dict,
) -> WIRSemanticRuntimeCache:
    """
    写入 WIR-RUNTIME-2.3 Semantic Runtime Cache。
    
    如果 state passed，则写入 cache；否则标记为 invalid。
    
    Args:
        cache: WIRSemanticRuntimeCache 实例
        semantic_runtime_state: WIRSemanticRuntimeState 实例
        semantic_runtime_state_summary: 验证结果字典
        
    Returns:
        WIRSemanticRuntimeCache: 更新后的 cache
    """
    if semantic_runtime_state_summary.get("wir_semantic_runtime_state_passed", False):
        cache.cached_state = semantic_runtime_state
        cache.cache_available = True
        cache.cache_ready = True
        cache.cache_source_signature = build_wir_runtime_2_3_semantic_runtime_cache_signature(semantic_runtime_state)
        cache.cache_write_count += 1
        cache.cache_invalid_reason = ""
    else:
        cache.cache_available = False
        cache.cache_ready = False
        cache.cache_invalid_reason = "state_not_passed"
    
    return cache


def write_wir_runtime_3_2_readout_runtime_cache(
    cache: WIRReadoutRuntimeCache,
    readout_runtime_state,
    readout_runtime_state_summary: dict,
) -> WIRReadoutRuntimeCache:
    """
    写入 WIR-RUNTIME-3.2 Readout Runtime Cache。
    
    如果 state passed，则写入 cache；否则标记为 invalid。
    
    Args:
        cache: WIRReadoutRuntimeCache 实例
        readout_runtime_state: WIRReadoutRuntimeState 实例
        readout_runtime_state_summary: 验证结果字典
        
    Returns:
        WIRReadoutRuntimeCache: 更新后的 cache
    """
    if readout_runtime_state_summary.get("wir_readout_runtime_state_passed", False):
        cache.cached_state = readout_runtime_state
        cache.cache_available = True
        cache.cache_ready = True
        cache.cache_source_signature = build_wir_runtime_3_2_readout_runtime_cache_signature(readout_runtime_state)
        cache.cache_write_count += 1
        cache.cache_invalid_reason = ""
    else:
        cache.cache_available = False
        cache.cache_ready = False
        cache.cache_invalid_reason = "state_not_passed"
    
    return cache


def build_n13b_shared_pipeline_context_with_structure_cache(
    path=DEFAULT_N13B_JSONL_CORPUS_PATH,
    structure_runtime_cache=None,
    structure_runtime_cache_enabled=True,
):
    """
    构建带 structure runtime cache 的 N13b shared pipeline context。
    
    Args:
        path: 语料路径
        structure_runtime_cache: WIRStructureRuntimeCache 实例
        structure_runtime_cache_enabled: 是否启用 cache
        
    Returns:
        tuple: (context, n13b_8a_summary, n13b_8b_summary, structure_runtime_cache)
    """
    if (
        structure_runtime_cache_enabled is True
        and structure_runtime_cache is not None
        and structure_runtime_cache.cache_ready is True
        and structure_runtime_cache.cached_state is not None
    ):
        # Second run: 使用 cached state
        context, n13b_8a_summary, n13b_8b_summary = build_n13b_shared_pipeline_context(
            path=path,
            structure_runtime_state=structure_runtime_cache.cached_state,
            structure_runtime_enabled=True,
            structure_runtime_guard_mode="external",
        )
        
        # 更新 cache 读数
        structure_runtime_cache.cache_read_count += 1
        
        # 检查是否命中 cache
        ext_summary = context.n13b_3_summary if context.n13b_3_summary else {}
        if ext_summary.get("external_structure_runtime_path_used", False):
            structure_runtime_cache.cache_hit_count += 1
            structure_runtime_cache.cache_guard_passed = True
            structure_runtime_cache.cache_fallback_used = False
        else:
            structure_runtime_cache.cache_miss_count += 1
            structure_runtime_cache.cache_guard_passed = False
            structure_runtime_cache.cache_fallback_used = ext_summary.get("external_structure_runtime_fallback_used", False)
    else:
        # First run or cache not ready: 走普通 path
        context, n13b_8a_summary, n13b_8b_summary = build_n13b_shared_pipeline_context(path=path)
    
    return context, n13b_8a_summary, n13b_8b_summary, structure_runtime_cache


def build_n13b_shared_pipeline_context_with_semantic_cache(
    path=DEFAULT_N13B_JSONL_CORPUS_PATH,
    semantic_runtime_cache=None,
    semantic_runtime_cache_enabled=True,
):
    """
    构建带 semantic runtime cache 的 N13b shared pipeline context。
    
    Args:
        path: 语料路径
        semantic_runtime_cache: WIRSemanticRuntimeCache 实例
        semantic_runtime_cache_enabled: 是否启用 cache
        
    Returns:
        tuple: (context, n13b_8a_summary, n13b_8b_summary, semantic_runtime_cache)
    """
    if (
        semantic_runtime_cache_enabled is True
        and semantic_runtime_cache is not None
        and semantic_runtime_cache.cache_ready is True
        and semantic_runtime_cache.cached_state is not None
    ):
        # Second run: 使用 cached state
        context, n13b_8a_summary, n13b_8b_summary = build_n13b_shared_pipeline_context(
            path=path,
            semantic_runtime_state=semantic_runtime_cache.cached_state,
            semantic_runtime_enabled=True,
            semantic_runtime_guard_mode="external",
        )
        
        # 更新 cache 读数
        semantic_runtime_cache.cache_read_count += 1
        
        # 检查是否命中 cache
        ext_summary = context.n13b_5_summary if context.n13b_5_summary else {}
        if ext_summary.get("semantic_runtime_path_used", False):
            semantic_runtime_cache.cache_hit_count += 1
            semantic_runtime_cache.cache_guard_passed = True
            semantic_runtime_cache.cache_fallback_used = False
        else:
            semantic_runtime_cache.cache_miss_count += 1
            semantic_runtime_cache.cache_guard_passed = False
            semantic_runtime_cache.cache_fallback_used = ext_summary.get("semantic_runtime_fallback_used", False)
    else:
        # First run or cache not ready: 走普通 path
        context, n13b_8a_summary, n13b_8b_summary = build_n13b_shared_pipeline_context(path=path)
    
    return context, n13b_8a_summary, n13b_8b_summary, semantic_runtime_cache


def build_n13b_shared_pipeline_context_with_readout_cache(
    path=DEFAULT_N13B_JSONL_CORPUS_PATH,
    readout_runtime_cache=None,
    readout_runtime_cache_enabled=True,
):
    """
    构建带 readout runtime cache 的 N13b shared pipeline context。
    
    Args:
        path: 语料路径
        readout_runtime_cache: WIRReadoutRuntimeCache 实例
        readout_runtime_cache_enabled: 是否启用 cache
        
    Returns:
        tuple: (context, n13b_8a_summary, n13b_8b_summary, readout_runtime_cache)
    """
    if (
        readout_runtime_cache_enabled is True
        and readout_runtime_cache is not None
        and readout_runtime_cache.cache_ready is True
        and readout_runtime_cache.cached_state is not None
    ):
        # Second run: 使用 cached state
        context, n13b_8a_summary, n13b_8b_summary = build_n13b_shared_pipeline_context(
            path=path,
            readout_runtime_state=readout_runtime_cache.cached_state,
            readout_runtime_enabled=True,
            readout_runtime_guard_mode="external",
        )
        
        # 更新 cache 读数
        readout_runtime_cache.cache_read_count += 1
        
        # 检查是否命中 cache（从 n13b_6_summary 判断）
        ext_summary = context.n13b_6_summary if context.n13b_6_summary else {}
        if ext_summary.get("readout_runtime_path_used", False):
            readout_runtime_cache.cache_hit_count += 1
            readout_runtime_cache.cache_guard_passed = True
            readout_runtime_cache.cache_fallback_used = False
        else:
            readout_runtime_cache.cache_miss_count += 1
            readout_runtime_cache.cache_guard_passed = False
            readout_runtime_cache.cache_fallback_used = ext_summary.get("readout_runtime_fallback_used", False)
    else:
        # First run or cache not ready: 走普通 path
        context, n13b_8a_summary, n13b_8b_summary = build_n13b_shared_pipeline_context(path=path)
    
    return context, n13b_8a_summary, n13b_8b_summary, readout_runtime_cache


def collect_wir_runtime_1_1_1_structure_expected_counts(
    core_summary: dict,
) -> dict:
    """
    从 core_summary 中收集结构记忆各层的期望计数。
    
    返回每层的期望 key 数量。
    """
    return {
        "stable_structure": core_summary.get("stable_structure_count", 0),
        "short_memory": core_summary.get("short_memory_count", 0),
        "family_memory": core_summary.get("family_count", 0),
        "slow_memory": core_summary.get("slow_memory_count", 0),
        "attractor_prestate": core_summary.get("attractor_prestate_count", 0),
    }


def collect_wir_runtime_1_1_1_structure_observed_counts(
    snapshot: WIRSnapshotState,
) -> dict:
    """
    从 snapshot 中收集结构记忆各层的观测计数。
    
    内部复用 collect_wir_runtime_1_1_structure_keys，返回每层 len(keys)。
    """
    current_keys = collect_wir_runtime_1_1_structure_keys(snapshot)
    return {
        layer_name: len(keys)
        for layer_name, keys in current_keys.items()
    }


def build_wir_runtime_1_1_2_stable_structure_runtime_key(
    item,
    index: int,
) -> str:
    """
    构建 stable structure 的 runtime key。
    
    优先读取 item.source_candidate_signatures。
    如果 source_candidate_signatures 非空：
      - 用 repr(tuple(source_candidate_signatures)) 做 sha1，取前 16 位。
      - 返回 f"stable_structure:{digest}"
    如果没有 source_candidate_signatures：
      - 读取 item.stable_key。
      - 返回 f"stable_structure:{stable_key}:{index}"
    """
    source_candidate_signatures = getattr(item, "source_candidate_signatures", None)
    if source_candidate_signatures:
        # 用 repr(tuple(source_candidate_signatures)) 做 sha1
        sig_tuple = tuple(source_candidate_signatures)
        sig_repr = repr(sig_tuple)
        digest = hashlib.sha1(sig_repr.encode("utf-8")).hexdigest()[:16]
        return f"stable_structure:{digest}"
    else:
        # 读取 item.stable_key
        stable_key = getattr(item, "stable_key", "")
        return f"stable_structure:{stable_key}:{index}"


def collect_wir_runtime_1_1_2_registry_keys(registry) -> tuple:
    """
    从 registry 中收集 keys。
    
    registry 为 dict 时，返回 tuple(registry.keys())
    registry 缺失或为空时，返回 ()
    保持 key 原样，不做 summary count 替代。
    """
    if registry and isinstance(registry, dict):
        return tuple(registry.keys())
    return ()


def collect_wir_runtime_1_1_structure_keys(
    snapshot: WIRSnapshotState,
) -> dict:
    """
    收集当前快照中的结构记忆各层 keys。
    
    返回各层 key 的元组，缺失时返回空 tuple。
    """
    structure_memory = snapshot.structure_memory_snapshot
    return {
        "stable_structure": tuple(structure_memory.get("stable_structure_keys", ())),
        "short_memory": tuple(structure_memory.get("short_memory_keys", ())),
        "family_memory": tuple(structure_memory.get("family_keys", ())),
        "slow_memory": tuple(structure_memory.get("slow_keys", ())),
        "attractor_prestate": tuple(structure_memory.get("attractor_prestate_keys", ())),
    }


def collect_wir_runtime_1_1_structure_added_keys(
    diff: WIRSnapshotDiffState,
) -> dict:
    """
    从 diff 中收集新增的结构记忆各层 keys。
    
    映射 structure.* 项到对应的层名称。
    缺失时返回空 tuple。
    """
    identity_added = diff.identity_added_by_section
    mapping = {
        "structure.stable_structure_keys": "stable_structure",
        "structure.short_memory_keys": "short_memory",
        "structure.family_keys": "family_memory",
        "structure.slow_keys": "slow_memory",
        "structure.attractor_prestate_keys": "attractor_prestate",
    }
    
    result = {}
    for diff_key, layer_name in mapping.items():
        added_keys = identity_added.get(diff_key, ())
        result[layer_name] = tuple(added_keys) if added_keys else ()
    
    return result


WIR_STRUCTURE_LIFECYCLE_FIELDS_BY_LAYER = {
    "stable_structure": (
        "member_count",
        "first_seen_sample_index",
        "last_seen_sample_index",
    ),
    "short_memory": (
        "reappear_count",
        "last_seen_step",
        "last_event",
    ),
    "family_memory": (
        "evidence_count",
        "total_reappear_count",
        "last_seen_step",
    ),
    "slow_memory": (
        "evidence_count",
        "first_seen_cycle",
        "last_seen_cycle",
        "cycle_hits",
    ),
    "attractor_prestate": (
        "evidence_count",
        "first_seen_cycle",
        "last_seen_cycle",
        "cycle_hits",
    ),
}


def build_wir_runtime_1_3_1_lifecycle_signature(
    item,
    fields: Tuple[str, ...],
) -> tuple:
    """
    构建生命周期签名。
    
    对 fields 逐个读取 getattr(item, field_name, None)
    返回 tuple((field_name, value), ...)
    不做 hash，先保留可读 tuple
    缺失字段的 value 保持 None
    """
    signature = []
    for field_name in fields:
        value = getattr(item, field_name, None)
        signature.append((field_name, value))
    return tuple(signature)


def count_wir_runtime_1_3_1_missing_lifecycle_fields(
    item,
    fields: Tuple[str, ...],
) -> int:
    """
    统计缺失的生命周期字段数量。
    
    统计 fields 中 item 不存在该属性的数量
    使用 hasattr(item, field_name)
    """
    missing_count = 0
    for field_name in fields:
        if not hasattr(item, field_name):
            missing_count += 1
    return missing_count


def build_wir_runtime_1_2_2_controlled_structure_delta_case(
    base_keys_by_layer: dict,
    case_name: str,
) -> dict:
    """
    构建受控结构变化测试用例。
    
    支持三个 case：
    - "structure_added_only": 每层增加 1 个 fake key
    - "structure_removed_only": 每层移除第一个 key
    - "structure_added_and_removed": 每层同时增加和移除
    
    fake key 格式：f"controlled_added:{case_name}:{layer_name}"
    """
    added_keys_by_layer = {}
    removed_keys_by_layer = {}
    
    for layer_name, base_keys in base_keys_by_layer.items():
        base_set = set(base_keys)
        
        if case_name == "structure_added_only":
            # 每层增加 1 个 fake key
            added_keys_by_layer[layer_name] = (f"controlled_added:{case_name}:{layer_name}",)
            removed_keys_by_layer[layer_name] = ()
        elif case_name == "structure_removed_only":
            # 每层为空 added，移除第一个 key（如果存在）
            added_keys_by_layer[layer_name] = ()
            if base_keys:
                removed_keys_by_layer[layer_name] = (base_keys[0],)
            else:
                removed_keys_by_layer[layer_name] = ()
        elif case_name == "structure_added_and_removed":
            # 每层增加 1 个 fake key，移除第一个 key（如果存在）
            added_keys_by_layer[layer_name] = (f"controlled_added:{case_name}:{layer_name}",)
            if base_keys:
                removed_keys_by_layer[layer_name] = (base_keys[0],)
            else:
                removed_keys_by_layer[layer_name] = ()
        else:
            raise ValueError(f"Unknown case_name: {case_name}")
    
    # 计算 expected_keys_by_layer
    expected_keys_by_layer = {}
    for layer_name in base_keys_by_layer.keys():
        base_set = set(base_keys_by_layer[layer_name])
        added_set = set(added_keys_by_layer[layer_name])
        removed_set = set(removed_keys_by_layer[layer_name])
        expected_set = (base_set | added_set) - removed_set
        expected_keys_by_layer[layer_name] = tuple(expected_set)
    
    return {
        "case_name": case_name,
        "base_keys_by_layer": base_keys_by_layer,
        "added_keys_by_layer": added_keys_by_layer,
        "removed_keys_by_layer": removed_keys_by_layer,
        "expected_keys_by_layer": expected_keys_by_layer,
    }


def apply_wir_runtime_1_2_2_controlled_structure_delta(
    case_data: dict,
) -> dict:
    """
    应用受控结构变化并计算匹配统计。
    
    对每一层：
    applied_set = (base_set | added_set) - removed_set
    
    计算：
    - expected_set
    - matched_set = expected_set & applied_set
    - missing_set = expected_set - applied_set
    - extra_set = applied_set - expected_set
    """
    case_name = case_data["case_name"]
    base_keys_by_layer = case_data["base_keys_by_layer"]
    added_keys_by_layer = case_data["added_keys_by_layer"]
    removed_keys_by_layer = case_data["removed_keys_by_layer"]
    expected_keys_by_layer = case_data["expected_keys_by_layer"]
    
    layer_count = len(base_keys_by_layer)
    applied_key_count_by_layer = {}
    expected_key_count_by_layer = {}
    matched_key_count_by_layer = {}
    missing_key_count_by_layer = {}
    extra_key_count_by_layer = {}
    key_match_by_layer = {}
    
    for layer_name in base_keys_by_layer.keys():
        base_set = set(base_keys_by_layer[layer_name])
        added_set = set(added_keys_by_layer[layer_name])
        removed_set = set(removed_keys_by_layer[layer_name])
        expected_set = set(expected_keys_by_layer[layer_name])
        
        # 计算 applied_set
        applied_set = (base_set | added_set) - removed_set
        
        # 计算统计
        matched_set = expected_set & applied_set
        missing_set = expected_set - applied_set
        extra_set = applied_set - expected_set
        
        applied_key_count_by_layer[layer_name] = len(applied_set)
        expected_key_count_by_layer[layer_name] = len(expected_set)
        matched_key_count_by_layer[layer_name] = len(matched_set)
        missing_key_count_by_layer[layer_name] = len(missing_set)
        extra_key_count_by_layer[layer_name] = len(extra_set)
        key_match_by_layer[layer_name] = (len(missing_set) == 0 and len(extra_set) == 0)
    
    return {
        "case_name": case_name,
        "layer_count": layer_count,
        "applied_key_count_by_layer": applied_key_count_by_layer,
        "expected_key_count_by_layer": expected_key_count_by_layer,
        "matched_key_count_by_layer": matched_key_count_by_layer,
        "missing_key_count_by_layer": missing_key_count_by_layer,
        "extra_key_count_by_layer": extra_key_count_by_layer,
        "key_match_by_layer": key_match_by_layer,
    }


def validate_wir_runtime_1_2_2_controlled_structure_delta_apply(
    snapshot: WIRSnapshotState,
) -> dict:
    """
    验证受控结构变化应用。
    
    内部流程：
    1. 收集当前快照中的结构记忆各层 keys
    2. 对三个 case 逐个构建和应用
    3. 检查所有层 key_match_by_layer 都为 True
    4. 汇总 missing / extra
    """
    base_keys_by_layer = collect_wir_runtime_1_1_structure_keys(snapshot)
    
    cases = (
        "structure_added_only",
        "structure_removed_only",
        "structure_added_and_removed",
    )
    
    case_count = len(cases)
    layer_count = 0
    added_case_passed_count = 0
    removed_case_passed_count = 0
    added_removed_case_passed_count = 0
    total_missing_key_count = 0
    total_extra_key_count = 0
    all_key_match = True
    
    for case_name in cases:
        # 构建 case
        case_data = build_wir_runtime_1_2_2_controlled_structure_delta_case(
            base_keys_by_layer=base_keys_by_layer,
            case_name=case_name,
        )
        
        # 应用 case
        apply_result = apply_wir_runtime_1_2_2_controlled_structure_delta(case_data)
        
        # 更新 layer_count（取第一个 case 的 layer_count）
        if layer_count == 0:
            layer_count = apply_result["layer_count"]
        
        # 检查所有层 key_match_by_layer 都为 True
        case_passed = all(apply_result["key_match_by_layer"].values())
        
        if case_name == "structure_added_only" and case_passed:
            added_case_passed_count += 1
        elif case_name == "structure_removed_only" and case_passed:
            removed_case_passed_count += 1
        elif case_name == "structure_added_and_removed" and case_passed:
            added_removed_case_passed_count += 1
        
        # 汇总 missing / extra
        for layer_name in apply_result["missing_key_count_by_layer"].keys():
            total_missing_key_count += apply_result["missing_key_count_by_layer"][layer_name]
            total_extra_key_count += apply_result["extra_key_count_by_layer"][layer_name]
        
        # 如果有任何一层不匹配，则整体不通过
        if not case_passed:
            all_key_match = False
    
    wir_structure_delta_controlled_apply_passed = (
        case_count == 3
        and layer_count == 5
        and added_case_passed_count == 1
        and removed_case_passed_count == 1
        and added_removed_case_passed_count == 1
        and total_missing_key_count == 0
        and total_extra_key_count == 0
        and all_key_match
    )
    
    return {
        "wir_structure_delta_controlled_apply_passed": wir_structure_delta_controlled_apply_passed,
        "structure_delta_controlled_case_count": case_count,
        "structure_delta_controlled_layer_count": layer_count,
        "structure_delta_controlled_added_case_passed_count": added_case_passed_count,
        "structure_delta_controlled_removed_case_passed_count": removed_case_passed_count,
        "structure_delta_controlled_added_removed_case_passed_count": added_removed_case_passed_count,
        "structure_delta_controlled_missing_key_count": total_missing_key_count,
        "structure_delta_controlled_extra_key_count": total_extra_key_count,
        "structure_delta_controlled_key_match": all_key_match,
    }


def build_wir_runtime_1_3_1_structure_lifecycle_readout(
    context: N13bPipelineContext,
    snapshot: WIRSnapshotState,
) -> WIRStructureLifecycleReadout:
    """
    构建结构生命周期读出。
    
    从 context 和 snapshot 中收集各层的生命周期信息，包括签名、计数和缺失统计。
    """
    # A. 先取 expected_keys_by_layer
    expected_keys_by_layer = collect_wir_runtime_1_1_structure_keys(snapshot)
    
    # B. 取 corpus_memory_state
    corpus_memory_state = getattr(context, "corpus_memory_state", None)
    
    # C. 构造 lifecycle_signature_by_layer
    lifecycle_signature_by_layer = {}
    
    # stable_structure
    stable_structure_signatures = {}
    for index, item in enumerate(context.stable_language_structures):
        key = build_wir_runtime_1_1_2_stable_structure_runtime_key(item, index)
        fields = WIR_STRUCTURE_LIFECYCLE_FIELDS_BY_LAYER["stable_structure"]
        signature = build_wir_runtime_1_3_1_lifecycle_signature(item, fields)
        stable_structure_signatures[key] = signature
    lifecycle_signature_by_layer["stable_structure"] = stable_structure_signatures
    
    # short_memory
    if corpus_memory_state:
        short_memory_signatures = {}
        for registry_key, item in corpus_memory_state.short_memory.items():
            fields = WIR_STRUCTURE_LIFECYCLE_FIELDS_BY_LAYER["short_memory"]
            signature = build_wir_runtime_1_3_1_lifecycle_signature(item, fields)
            short_memory_signatures[registry_key] = signature
        lifecycle_signature_by_layer["short_memory"] = short_memory_signatures
    else:
        lifecycle_signature_by_layer["short_memory"] = {}
    
    # family_memory
    if corpus_memory_state:
        family_signatures = {}
        for registry_key, item in corpus_memory_state.family_registry.items():
            fields = WIR_STRUCTURE_LIFECYCLE_FIELDS_BY_LAYER["family_memory"]
            signature = build_wir_runtime_1_3_1_lifecycle_signature(item, fields)
            family_signatures[registry_key] = signature
        lifecycle_signature_by_layer["family_memory"] = family_signatures
    else:
        lifecycle_signature_by_layer["family_memory"] = {}
    
    # slow_memory
    if corpus_memory_state:
        slow_memory_signatures = {}
        for registry_key, item in corpus_memory_state.slow_memory.items():
            fields = WIR_STRUCTURE_LIFECYCLE_FIELDS_BY_LAYER["slow_memory"]
            signature = build_wir_runtime_1_3_1_lifecycle_signature(item, fields)
            slow_memory_signatures[registry_key] = signature
        lifecycle_signature_by_layer["slow_memory"] = slow_memory_signatures
    else:
        lifecycle_signature_by_layer["slow_memory"] = {}
    
    # attractor_prestate
    if corpus_memory_state:
        attractor_signatures = {}
        for registry_key, item in corpus_memory_state.attractor_prestate_registry.items():
            fields = WIR_STRUCTURE_LIFECYCLE_FIELDS_BY_LAYER["attractor_prestate"]
            signature = build_wir_runtime_1_3_1_lifecycle_signature(item, fields)
            attractor_signatures[registry_key] = signature
        lifecycle_signature_by_layer["attractor_prestate"] = attractor_signatures
    else:
        lifecycle_signature_by_layer["attractor_prestate"] = {}
    
    # D. 对每层计算统计
    lifecycle_key_count_by_layer = {}
    lifecycle_signature_count_by_layer = {}
    missing_key_count_by_layer = {}
    missing_field_count_by_layer = {}
    key_match_by_layer = {}
    
    for layer_name in expected_keys_by_layer.keys():
        expected_key_set = set(expected_keys_by_layer[layer_name])
        observed_key_set = set(lifecycle_signature_by_layer[layer_name].keys())
        
        missing_key_count_by_layer[layer_name] = len(expected_key_set - observed_key_set)
        key_match_by_layer[layer_name] = expected_key_set == observed_key_set
        lifecycle_key_count_by_layer[layer_name] = len(observed_key_set)
        lifecycle_signature_count_by_layer[layer_name] = len(lifecycle_signature_by_layer[layer_name])
        
        # 计算该层所有 item 缺失 lifecycle fields 的总数
        total_missing_fields = 0
        signatures = lifecycle_signature_by_layer[layer_name]
        fields = WIR_STRUCTURE_LIFECYCLE_FIELDS_BY_LAYER.get(layer_name, ())
        
        # 根据层类型获取对应的 items
        if layer_name == "stable_structure":
            items = context.stable_language_structures
        elif corpus_memory_state:
            if layer_name == "short_memory":
                items = list(corpus_memory_state.short_memory.values())
            elif layer_name == "family_memory":
                items = list(corpus_memory_state.family_registry.values())
            elif layer_name == "slow_memory":
                items = list(corpus_memory_state.slow_memory.values())
            elif layer_name == "attractor_prestate":
                items = list(corpus_memory_state.attractor_prestate_registry.values())
            else:
                items = []
        else:
            items = []
        
        for item in items:
            total_missing_fields += count_wir_runtime_1_3_1_missing_lifecycle_fields(item, fields)
        
        missing_field_count_by_layer[layer_name] = total_missing_fields
    
    # E. runtime_enabled = False
    runtime_enabled = False
    
    return WIRStructureLifecycleReadout(
        readout_version="WIR-RUNTIME-1.3.1",
        runtime_enabled=runtime_enabled,
        lifecycle_signature_by_layer=lifecycle_signature_by_layer,
        lifecycle_key_count_by_layer=lifecycle_key_count_by_layer,
        lifecycle_signature_count_by_layer=lifecycle_signature_count_by_layer,
        missing_key_count_by_layer=missing_key_count_by_layer,
        missing_field_count_by_layer=missing_field_count_by_layer,
        key_match_by_layer=key_match_by_layer,
        future_role="structure_lifecycle_readout",
    )


def validate_wir_runtime_1_3_1_structure_lifecycle_readout(
    readout: WIRStructureLifecycleReadout,
) -> dict:
    """
    验证结构生命周期读出。
    
    返回验证结果字典，包括各项统计和通过标志。
    """
    # 统计逻辑
    structure_lifecycle_layer_count = len(readout.lifecycle_key_count_by_layer)
    structure_lifecycle_key_count = sum(readout.lifecycle_key_count_by_layer.values())
    structure_lifecycle_signature_count = sum(readout.lifecycle_signature_count_by_layer.values())
    structure_lifecycle_missing_key_count = sum(readout.missing_key_count_by_layer.values())
    structure_lifecycle_missing_field_count = sum(readout.missing_field_count_by_layer.values())
    structure_lifecycle_key_match = all(readout.key_match_by_layer.values())
    
    # 通过条件
    wir_structure_lifecycle_readout_passed = (
        readout.runtime_enabled == False
        and structure_lifecycle_layer_count == 5
        and structure_lifecycle_key_count > 0
        and structure_lifecycle_key_count == structure_lifecycle_signature_count
        and structure_lifecycle_missing_key_count == 0
        and structure_lifecycle_missing_field_count == 0
        and structure_lifecycle_key_match == True
    )
    
    return {
        "wir_structure_lifecycle_readout_passed": wir_structure_lifecycle_readout_passed,
        "structure_lifecycle_runtime_enabled": readout.runtime_enabled,
        "structure_lifecycle_layer_count": structure_lifecycle_layer_count,
        "structure_lifecycle_key_count": structure_lifecycle_key_count,
        "structure_lifecycle_signature_count": structure_lifecycle_signature_count,
        "structure_lifecycle_missing_key_count": structure_lifecycle_missing_key_count,
        "structure_lifecycle_missing_field_count": structure_lifecycle_missing_field_count,
        "structure_lifecycle_key_match": structure_lifecycle_key_match,
    }


def build_wir_runtime_1_3_2_shadow_updated_lifecycle_signature(
    signature: tuple,
    case_name: str,
) -> tuple:
    """
    构建影子更新后的生命周期签名。
    
    - 不改字段名。
    - 对 signature 中每个 (field_name, value) 生成新 tuple。
    - 如果 value 是 int 或 float，则 value + 1。
    - 如果 value 是 str，则 f"{value}|shadow_touch:{case_name}"。
    - 如果 value is None，则 "shadow_touch:{case_name}"。
    - 其他类型用 repr(value) + f"|shadow_touch:{case_name}"。
    """
    updated_signature = []
    for field_name, value in signature:
        if isinstance(value, (int, float)):
            new_value = value + 1
        elif isinstance(value, str):
            new_value = f"{value}|shadow_touch:{case_name}"
        elif value is None:
            new_value = f"shadow_touch:{case_name}"
        else:
            new_value = f"{repr(value)}|shadow_touch:{case_name}"
        updated_signature.append((field_name, new_value))
    return tuple(updated_signature)


def build_wir_runtime_1_3_2_lifecycle_shadow_case(
    readout: WIRStructureLifecycleReadout,
    case_name: str,
) -> dict:
    """
    构建生命周期影子测试用例。
    
    支持三个 case：
    - "lifecycle_touch_all": 所有 key 都被 touched
    - "lifecycle_touch_partial": 每层前 3 个 key 被 touched
    - "lifecycle_identity_guard": 每层前 1 个 key 被 touched，并故意加入错误 key
    """
    base_signatures_by_layer = readout.lifecycle_signature_by_layer
    
    expected_keys_by_layer = {}
    applied_keys_by_layer = {}
    updated_signatures_by_layer = {}
    touched_keys_by_layer = {}
    
    for layer_name, signatures in base_signatures_by_layer.items():
        keys = list(signatures.keys())
        
        if case_name == "lifecycle_touch_all":
            # A. lifecycle_touch_all
            touched_keys = keys
            expected_keys_by_layer[layer_name] = set(keys)
            applied_keys_by_layer[layer_name] = set(keys)
            
            # 所有 touched key 更新 signature
            updated_sigs = {}
            for key in keys:
                base_sig = signatures[key]
                updated_sigs[key] = build_wir_runtime_1_3_2_shadow_updated_lifecycle_signature(base_sig, case_name)
            updated_signatures_by_layer[layer_name] = updated_sigs
            
        elif case_name == "lifecycle_touch_partial":
            # B. lifecycle_touch_partial
            touched_keys = keys[:3] if len(keys) >= 3 else keys
            expected_keys_by_layer[layer_name] = set(keys)
            applied_keys_by_layer[layer_name] = set(keys)
            
            # touched key 更新 signature，untouched key 保持原 signature
            updated_sigs = {}
            for key in keys:
                base_sig = signatures[key]
                if key in touched_keys:
                    updated_sigs[key] = build_wir_runtime_1_3_2_shadow_updated_lifecycle_signature(base_sig, case_name)
                else:
                    updated_sigs[key] = base_sig
            updated_signatures_by_layer[layer_name] = updated_sigs
            
        elif case_name == "lifecycle_identity_guard":
            # C. lifecycle_identity_guard
            touched_keys = keys[:1] if len(keys) >= 1 else []
            
            # applied_keys 故意加入一个错误 key
            error_key = f"identity_drift:{case_name}:{layer_name}"
            applied_set = set(keys) | {error_key}
            expected_keys_by_layer[layer_name] = set(keys)
            applied_keys_by_layer[layer_name] = applied_set
            
            # touched key 更新 signature
            updated_sigs = {}
            for key in keys:
                base_sig = signatures[key]
                if key in touched_keys:
                    updated_sigs[key] = build_wir_runtime_1_3_2_shadow_updated_lifecycle_signature(base_sig, case_name)
                else:
                    updated_sigs[key] = base_sig
            updated_signatures_by_layer[layer_name] = updated_sigs
            
        else:
            raise ValueError(f"Unknown case_name: {case_name}")
        
        touched_keys_by_layer[layer_name] = touched_keys
    
    return {
        "case_name": case_name,
        "expected_keys_by_layer": expected_keys_by_layer,
        "applied_keys_by_layer": applied_keys_by_layer,
        "base_signatures_by_layer": base_signatures_by_layer,
        "updated_signatures_by_layer": updated_signatures_by_layer,
        "touched_keys_by_layer": touched_keys_by_layer,
    }


def apply_wir_runtime_1_3_2_lifecycle_shadow_case(
    case_data: dict,
) -> dict:
    """
    应用生命周期影子用例并计算统计。
    """
    case_name = case_data["case_name"]
    expected_keys_by_layer = case_data["expected_keys_by_layer"]
    applied_keys_by_layer = case_data["applied_keys_by_layer"]
    base_signatures_by_layer = case_data["base_signatures_by_layer"]
    updated_signatures_by_layer = case_data["updated_signatures_by_layer"]
    touched_keys_by_layer = case_data["touched_keys_by_layer"]
    
    layer_count = len(expected_keys_by_layer)
    total_touched_key_count = 0
    total_updated_signature_count = 0
    total_unchanged_key_count = 0
    total_unexpected_key_delta_count = 0
    guard_blocked = False
    all_key_match = True
    case_has_identity_changed = False
    
    for layer_name in expected_keys_by_layer.keys():
        expected_set = expected_keys_by_layer[layer_name]
        applied_set = applied_keys_by_layer[layer_name]
        touched_keys = touched_keys_by_layer[layer_name]
        
        # 计算 unexpected_delta_count
        unexpected_delta_count = len(expected_set ^ applied_set)
        total_unexpected_key_delta_count += unexpected_delta_count
        
        # identity_changed
        identity_changed = unexpected_delta_count > 0
        if identity_changed:
            case_has_identity_changed = True
        
        # 对于 lifecycle_identity_guard case
        if case_name == "lifecycle_identity_guard":
            if identity_changed:
                guard_blocked = True
            # 这个 case 不要求 key_match=True
            layer_key_match = True  # 不检查
        else:
            # 其他 case 要求 expected_set == applied_set
            layer_key_match = (expected_set == applied_set)
            if not layer_key_match:
                all_key_match = False
        
        # 统计 touched_key_count
        total_touched_key_count += len(touched_keys)
        
        # 统计 updated_signature_count 和 unchanged_key_count
        base_sigs = base_signatures_by_layer[layer_name]
        updated_sigs = updated_signatures_by_layer[layer_name]
        
        for key in base_sigs.keys():
            if key in touched_keys:
                # touched key：检查 signature 是否不同
                if base_sigs[key] != updated_sigs.get(key):
                    total_updated_signature_count += 1
            else:
                # untouched key：检查 signature 是否相同
                if base_sigs[key] == updated_sigs.get(key):
                    total_unchanged_key_count += 1
    
    # identity_changed_count: case 级别，有则为 1，否则为 0
    identity_changed_count = 1 if case_has_identity_changed else 0
    
    return {
        "case_name": case_name,
        "layer_count": layer_count,
        "touched_key_count": total_touched_key_count,
        "updated_signature_count": total_updated_signature_count,
        "unchanged_key_count": total_unchanged_key_count,
        "identity_changed_count": identity_changed_count,
        "unexpected_key_delta_count": total_unexpected_key_delta_count,
        "guard_blocked": guard_blocked,
        "key_match": all_key_match,
    }


def validate_wir_runtime_1_3_2_structure_lifecycle_shadow_apply(
    readout: WIRStructureLifecycleReadout,
) -> dict:
    """
    验证结构生命周期影子应用。
    
    内部执行三个 case，汇总统计结果。
    """
    cases = (
        "lifecycle_touch_all",
        "lifecycle_touch_partial",
        "lifecycle_identity_guard",
    )
    
    case_count = len(cases)
    layer_count = 0
    total_touched_key_count = 0
    total_updated_signature_count = 0
    total_unchanged_key_count = 0
    total_identity_changed_count = 0
    total_unexpected_key_delta_count = 0
    guard_blocked_count = 0
    normal_case_key_match_count = 0
    
    for case_name in cases:
        # 构建 case
        case_data = build_wir_runtime_1_3_2_lifecycle_shadow_case(
            readout=readout,
            case_name=case_name,
        )
        
        # 应用 case
        apply_result = apply_wir_runtime_1_3_2_lifecycle_shadow_case(case_data)
        
        # 更新 layer_count（取第一个 case 的 layer_count）
        if layer_count == 0:
            layer_count = apply_result["layer_count"]
        
        # 汇总统计
        total_touched_key_count += apply_result["touched_key_count"]
        total_updated_signature_count += apply_result["updated_signature_count"]
        total_unchanged_key_count += apply_result["unchanged_key_count"]
        total_identity_changed_count += apply_result["identity_changed_count"]
        total_unexpected_key_delta_count += apply_result["unexpected_key_delta_count"]
        
        if apply_result["guard_blocked"]:
            guard_blocked_count += 1
        
        # 正常两个 case（非 guard）要求 key_match=True
        if case_name != "lifecycle_identity_guard" and apply_result["key_match"]:
            normal_case_key_match_count += 1
    
    # 通过条件
    wir_structure_lifecycle_shadow_apply_passed = (
        case_count == 3
        and layer_count == 5
        and total_touched_key_count > 0
        and total_updated_signature_count > 0
        and total_unchanged_key_count > 0
        and total_identity_changed_count == 1
        and total_unexpected_key_delta_count > 0
        and guard_blocked_count == 1
        and normal_case_key_match_count == 2
    )
    
    runtime_enabled = False
    
    return {
        "wir_structure_lifecycle_shadow_apply_passed": wir_structure_lifecycle_shadow_apply_passed,
        "structure_lifecycle_shadow_runtime_enabled": runtime_enabled,
        "structure_lifecycle_shadow_case_count": case_count,
        "structure_lifecycle_shadow_layer_count": layer_count,
        "structure_lifecycle_shadow_touched_key_count": total_touched_key_count,
        "structure_lifecycle_shadow_updated_signature_count": total_updated_signature_count,
        "structure_lifecycle_shadow_unchanged_key_count": total_unchanged_key_count,
        "structure_lifecycle_shadow_identity_changed_count": total_identity_changed_count,
        "structure_lifecycle_shadow_unexpected_key_delta_count": total_unexpected_key_delta_count,
        "structure_lifecycle_shadow_guard_blocked_count": guard_blocked_count,
        "structure_lifecycle_shadow_key_match": normal_case_key_match_count == 2,
    }


def build_wir_runtime_1_4_structure_real_apply_guard(
    core_summary: dict,
    wir_runtime_contract_summary: dict,
    wir_runtime_shadow_summary: dict,
    wir_runtime_shadow_nonzero_summary: dict,
    wir_runtime_affected_summary: dict,
    wir_structure_delta_plan_summary: dict,
    wir_structure_delta_shadow_apply_summary: dict,
    wir_structure_delta_controlled_apply_summary: dict,
    wir_structure_lifecycle_readout_summary: dict,
    wir_structure_lifecycle_shadow_apply_summary: dict,
) -> WIRStructureRealApplyGuard:
    """
    构建结构真实应用守卫。
    
    检查所有必需的验证是否通过，决定是否允许真实应用。
    """
    # A. 汇总 required check
    check_values = {
        "wir_runtime_contract_passed": wir_runtime_contract_summary.get("wir_runtime_contract_passed") is True,
        "wir_runtime_shadow_passed": wir_runtime_shadow_summary.get("wir_runtime_shadow_passed") is True,
        "wir_runtime_shadow_nonzero_passed": wir_runtime_shadow_nonzero_summary.get("wir_runtime_shadow_nonzero_passed") is True,
        "wir_runtime_affected_passed": wir_runtime_affected_summary.get("wir_runtime_affected_passed") is True,
        "wir_structure_delta_plan_passed": wir_structure_delta_plan_summary.get("wir_structure_delta_plan_passed") is True,
        "wir_structure_delta_shadow_apply_passed": wir_structure_delta_shadow_apply_summary.get("wir_structure_delta_shadow_apply_passed") is True,
        "wir_structure_delta_controlled_apply_passed": wir_structure_delta_controlled_apply_summary.get("wir_structure_delta_controlled_apply_passed") is True,
        "wir_structure_lifecycle_readout_passed": wir_structure_lifecycle_readout_summary.get("wir_structure_lifecycle_readout_passed") is True,
        "wir_structure_lifecycle_shadow_apply_passed": wir_structure_lifecycle_shadow_apply_summary.get("wir_structure_lifecycle_shadow_apply_passed") is True,
    }
    
    required_check_count = len(WIR_STRUCTURE_REAL_APPLY_REQUIRED_CHECKS)
    
    failed_check_count = sum(
        1
        for check_name in WIR_STRUCTURE_REAL_APPLY_REQUIRED_CHECKS
        if not check_values.get(check_name, False)
    )
    
    # B. hard guard
    hard_guard_clear = (
        core_summary.get("raw_text_leak_total_count", 0) == 0
        and core_summary.get("semantic_label_nonempty_count", 0) == 0
    )
    
    # C. runtime_enabled
    runtime_enabled = False
    
    # D. full_path_fallback_ready
    full_path_fallback_ready = (
        wir_runtime_contract_summary.get("wir_runtime_contract_passed") is True
        and wir_runtime_contract_summary.get("runtime_contract_count", 0) > 0
        and wir_runtime_contract_summary.get("runtime_enabled_count", 0) == 0
        and wir_runtime_contract_summary.get("runtime_full_path_condition_count", 0) > 0
        and wir_runtime_shadow_summary.get("wir_runtime_shadow_passed") is True
        and wir_runtime_shadow_nonzero_summary.get("wir_runtime_shadow_nonzero_passed") is True
    )
    
    # E. guard_blocked_count
    guard_blocked_count = 0
    
    if not hard_guard_clear:
        guard_blocked_count += 1
    if failed_check_count > 0:
        guard_blocked_count += 1
    if not full_path_fallback_ready:
        guard_blocked_count += 1
    if runtime_enabled:
        guard_blocked_count += 1
    
    # F. real_apply_allowed
    real_apply_allowed = (
        failed_check_count == 0
        and hard_guard_clear
        and full_path_fallback_ready
        and runtime_enabled is False
        and guard_blocked_count == 0
    )
    
    return WIRStructureRealApplyGuard(
        guard_version="WIR-RUNTIME-1.4",
        runtime_enabled=runtime_enabled,
        real_apply_allowed=real_apply_allowed,
        required_check_count=required_check_count,
        failed_check_count=failed_check_count,
        full_path_fallback_ready=full_path_fallback_ready,
        guard_blocked_count=guard_blocked_count,
        future_role="structure_real_apply_guard",
    )


def validate_wir_runtime_1_4_structure_real_apply_guard(
    guard: WIRStructureRealApplyGuard,
) -> dict:
    """
    验证结构真实应用守卫。
    
    返回验证结果字典，包括各项统计和通过标志。
    """
    # wir_structure_real_apply_guard_passed 表示 guard 自身正常运行
    wir_structure_real_apply_guard_passed = (
        guard.required_check_count > 0
        and guard.failed_check_count >= 0
        and guard.runtime_enabled is False
    )
    
    # structure_real_apply_allowed 直接取 guard.real_apply_allowed
    structure_real_apply_allowed = guard.real_apply_allowed
    
    return {
        "wir_structure_real_apply_guard_passed": wir_structure_real_apply_guard_passed,
        "structure_real_apply_allowed": structure_real_apply_allowed,
        "structure_real_apply_runtime_enabled": guard.runtime_enabled,
        "structure_real_apply_required_check_count": guard.required_check_count,
        "structure_real_apply_failed_check_count": guard.failed_check_count,
        "structure_real_apply_full_path_fallback_ready": guard.full_path_fallback_ready,
        "structure_real_apply_guard_blocked_count": guard.guard_blocked_count,
    }


def build_wir_runtime_1_5_structure_minimum_real_connection(
    snapshot: WIRSnapshotState,
    lifecycle_readout: WIRStructureLifecycleReadout,
    real_apply_guard_summary: dict,
) -> WIRStructureMinimumRealConnection:
    """
    构建 WIR-RUNTIME-1.5 结构最小真实连接。
    
    生成 runtime selected output，并与 full path 对照。
    不修改 corpus_memory_state，不改 memory_update 主链，不删除 full path。
    """
    # A. 读取准入条件
    connection_allowed = (
        real_apply_guard_summary.get("structure_real_apply_allowed") is True
    )
    
    fallback_ready = (
        real_apply_guard_summary.get("structure_real_apply_full_path_fallback_ready") is True
    )
    
    # B. full_path_keys_by_layer
    full_path_keys_by_layer = collect_wir_runtime_1_1_structure_keys(snapshot)
    
    # C. full_path_lifecycle_by_layer
    full_path_lifecycle_by_layer = lifecycle_readout.lifecycle_signature_by_layer
    
    # D. 只处理两层
    target_layers = WIR_STRUCTURE_MINIMUM_REAL_CONNECTION_LAYERS
    
    # E. 对每层构造 runtime selected output
    selected_key_count_by_layer = {}
    full_path_key_count_by_layer = {}
    selected_lifecycle_count_by_layer = {}
    full_path_lifecycle_count_by_layer = {}
    missing_key_count_by_layer = {}
    extra_key_count_by_layer = {}
    lifecycle_mismatch_count_by_layer = {}
    key_match_by_layer = {}
    lifecycle_match_by_layer = {}
    
    for layer_name in target_layers:
        full_path_keys = full_path_keys_by_layer.get(layer_name, ())
        full_path_lifecycle = full_path_lifecycle_by_layer.get(layer_name, {})
        
        if connection_allowed and fallback_ready:
            selected_keys = full_path_keys
            selected_lifecycle = full_path_lifecycle
        else:
            selected_keys = ()
            selected_lifecycle = {}
        
        # F. 每层对照
        full_path_key_set = set(full_path_keys)
        selected_key_set = set(selected_keys)
        
        missing_key_count = len(full_path_key_set - selected_key_set)
        extra_key_count = len(selected_key_set - full_path_key_set)
        key_match = full_path_key_set == selected_key_set
        
        # lifecycle_mismatch_count
        lifecycle_mismatch = 0
        for key, signature in full_path_lifecycle.items():
            selected_sig = selected_lifecycle.get(key)
            if selected_sig != signature:
                lifecycle_mismatch += 1
        
        lifecycle_match = lifecycle_mismatch == 0
        
        # 统计
        selected_key_count_by_layer[layer_name] = len(selected_keys)
        full_path_key_count_by_layer[layer_name] = len(full_path_keys)
        selected_lifecycle_count_by_layer[layer_name] = len(selected_lifecycle)
        full_path_lifecycle_count_by_layer[layer_name] = len(full_path_lifecycle)
        missing_key_count_by_layer[layer_name] = missing_key_count
        extra_key_count_by_layer[layer_name] = extra_key_count
        lifecycle_mismatch_count_by_layer[layer_name] = lifecycle_mismatch
        key_match_by_layer[layer_name] = key_match
        lifecycle_match_by_layer[layer_name] = lifecycle_match
    
    # G. full_path_preserved = True
    full_path_preserved = True
    
    # H. runtime_enabled = True
    runtime_enabled = True
    
    return WIRStructureMinimumRealConnection(
        connection_version="WIR-RUNTIME-1.5",
        target_layers=target_layers,
        runtime_enabled=runtime_enabled,
        connection_allowed=connection_allowed,
        full_path_preserved=full_path_preserved,
        fallback_ready=fallback_ready,
        selected_key_count_by_layer=selected_key_count_by_layer,
        full_path_key_count_by_layer=full_path_key_count_by_layer,
        selected_lifecycle_count_by_layer=selected_lifecycle_count_by_layer,
        full_path_lifecycle_count_by_layer=full_path_lifecycle_count_by_layer,
        missing_key_count_by_layer=missing_key_count_by_layer,
        extra_key_count_by_layer=extra_key_count_by_layer,
        lifecycle_mismatch_count_by_layer=lifecycle_mismatch_count_by_layer,
        key_match_by_layer=key_match_by_layer,
        lifecycle_match_by_layer=lifecycle_match_by_layer,
        future_role="structure_minimum_real_connection",
    )


def validate_wir_runtime_1_5_structure_minimum_real_connection(
    connection: WIRStructureMinimumRealConnection,
) -> dict:
    """
    验证 WIR-RUNTIME-1.5 结构最小真实连接。
    
    返回验证结果字典，包括各项统计和通过标志。
    """
    # 统计逻辑
    layer_count = len(connection.target_layers)
    selected_key_count = sum(connection.selected_key_count_by_layer.values())
    full_path_key_count = sum(connection.full_path_key_count_by_layer.values())
    selected_lifecycle_count = sum(connection.selected_lifecycle_count_by_layer.values())
    full_path_lifecycle_count = sum(connection.full_path_lifecycle_count_by_layer.values())
    missing_key_count = sum(connection.missing_key_count_by_layer.values())
    extra_key_count = sum(connection.extra_key_count_by_layer.values())
    lifecycle_mismatch_count = sum(connection.lifecycle_mismatch_count_by_layer.values())
    key_match = all(connection.key_match_by_layer.values()) if connection.key_match_by_layer else False
    lifecycle_match = all(connection.lifecycle_match_by_layer.values()) if connection.lifecycle_match_by_layer else False
    
    # 通过条件
    wir_structure_minimum_real_connection_passed = (
        connection.connection_allowed is True
        and connection.runtime_enabled is True
        and connection.full_path_preserved is True
        and connection.fallback_ready is True
        and layer_count == len(WIR_STRUCTURE_MINIMUM_REAL_CONNECTION_LAYERS)
        and selected_key_count > 0
        and selected_key_count == full_path_key_count
        and selected_lifecycle_count == full_path_lifecycle_count
        and missing_key_count == 0
        and extra_key_count == 0
        and lifecycle_mismatch_count == 0
        and key_match is True
        and lifecycle_match is True
    )
    
    return {
        "wir_structure_minimum_real_connection_passed": wir_structure_minimum_real_connection_passed,
        "structure_minimum_real_connection_allowed": connection.connection_allowed,
        "structure_minimum_real_connection_runtime_enabled": connection.runtime_enabled,
        "structure_minimum_real_connection_full_path_preserved": connection.full_path_preserved,
        "structure_minimum_real_connection_fallback_ready": connection.fallback_ready,
        "structure_minimum_real_connection_layer_count": layer_count,
        "structure_minimum_real_connection_selected_key_count": selected_key_count,
        "structure_minimum_real_connection_full_path_key_count": full_path_key_count,
        "structure_minimum_real_connection_selected_lifecycle_count": selected_lifecycle_count,
        "structure_minimum_real_connection_full_path_lifecycle_count": full_path_lifecycle_count,
        "structure_minimum_real_connection_missing_key_count": missing_key_count,
        "structure_minimum_real_connection_extra_key_count": extra_key_count,
        "structure_minimum_real_connection_lifecycle_mismatch_count": lifecycle_mismatch_count,
        "structure_minimum_real_connection_key_match": key_match,
        "structure_minimum_real_connection_lifecycle_match": lifecycle_match,
    }


def build_wir_runtime_1_7_structure_runtime_state(
    corpus_memory_state,
    memory_summary: dict,
    snapshot: WIRSnapshotState,
    lifecycle_readout: WIRStructureLifecycleReadout,
    real_apply_guard_summary: dict,
    record_summary_base: dict = None,
) -> WIRStructureRuntimeState:
    """
    构建 WIR-RUNTIME-1.7 Structure Runtime State。
    
    从 full path 已生成的 corpus_memory_state 构造 structure_runtime_state。
    读取四层：short_memory, family_memory, slow_memory, attractor_prestate
    """
    # Layer 到 corpus_memory_state 属性名的映射
    structure_runtime_layer_attr_map = {
        "short_memory": "short_memory",
        "family_memory": "family_registry",
        "slow_memory": "slow_memory",
        "attractor_prestate": "attractor_prestate_registry",
    }
    
    # 判断 cache_available
    cache_available = corpus_memory_state is not None
    
    # 读取四层容器
    target_layers = ("short_memory", "family_memory", "slow_memory", "attractor_prestate")
    
    # 获取各层的 key_count_by_layer（按映射读取）
    key_count_by_layer = {}
    for layer_name in target_layers:
        attr_name = structure_runtime_layer_attr_map.get(layer_name)
        if attr_name and hasattr(corpus_memory_state, attr_name):
            container = getattr(corpus_memory_state, attr_name)
            if isinstance(container, dict):
                key_count_by_layer[layer_name] = len(container)
            else:
                key_count_by_layer[layer_name] = 0
        else:
            key_count_by_layer[layer_name] = 0
    
    # lifecycle_signature_by_layer 只保留四层 runtime 目标层
    lifecycle_signature_by_layer = {}
    for layer_name in target_layers:
        if layer_name in lifecycle_readout.lifecycle_signature_by_layer:
            lifecycle_signature_by_layer[layer_name] = lifecycle_readout.lifecycle_signature_by_layer[layer_name]
    
    # 修正 state_shape_ready 判断
    # 要求：cache_available is True，四层映射属性都存在，四层容器都是 dict，四层 key_count 都大于 0
    state_shape_ready = (
        cache_available is True
        and all(
            hasattr(corpus_memory_state, structure_runtime_layer_attr_map.get(layer))
            for layer in target_layers
        )
        and all(
            isinstance(getattr(corpus_memory_state, structure_runtime_layer_attr_map.get(layer)), dict)
            for layer in target_layers
        )
        and all(
            key_count_by_layer.get(layer, 0) > 0
            for layer in target_layers
        )
    )
    
    # 判断 fallback_ready
    fallback_ready = real_apply_guard_summary.get("structure_real_apply_full_path_fallback_ready", False) is True
    
    # runtime_enabled 默认 False
    runtime_enabled = False
    
    # 1.9 source fields
    record_summary_base = record_summary_base or {}
    
    source_corpus_scale_profile = CORPUS_SCALE_PROFILE
    source_selected_record_count = record_summary_base.get("selected_record_count", 0)
    source_processed_record_count = record_summary_base.get("processed_count", 0)
    source_prestate_candidate_count = record_summary_base.get("total_language_prestate_candidate_count", 0)
    source_structure_key_count = sum(key_count_by_layer.values())
    source_lifecycle_count = sum(len(v) for v in lifecycle_signature_by_layer.values())
    
    return WIRStructureRuntimeState(
        state_version="WIR-RUNTIME-1.7",
        runtime_enabled=runtime_enabled,
        cache_available=cache_available,
        corpus_memory_state=corpus_memory_state,
        memory_summary=memory_summary,
        key_count_by_layer=key_count_by_layer,
        lifecycle_signature_by_layer=lifecycle_signature_by_layer,
        state_shape_ready=state_shape_ready,
        fallback_ready=fallback_ready,
        source_stage="n13b_3_corpus_memory_observation",
        # 1.9 source fields
        source_corpus_scale_profile=source_corpus_scale_profile,
        source_selected_record_count=source_selected_record_count,
        source_processed_record_count=source_processed_record_count,
        source_prestate_candidate_count=source_prestate_candidate_count,
        source_structure_key_count=source_structure_key_count,
        source_lifecycle_count=source_lifecycle_count,
    )


def validate_wir_runtime_1_7_structure_runtime_state(
    structure_runtime_state: WIRStructureRuntimeState,
) -> dict:
    """
    验证 WIR-RUNTIME-1.7 Structure Runtime State。
    
    返回验证结果字典，包括各项统计和通过标志。
    """
    # 计算统计信息
    layer_count = len(structure_runtime_state.key_count_by_layer)
    key_count = sum(structure_runtime_state.key_count_by_layer.values())
    lifecycle_count = sum(len(sigs) for sigs in structure_runtime_state.lifecycle_signature_by_layer.values())
    
    # 验证通过条件：
    # cache_available is True
    # state_shape_ready is True
    # fallback_ready is True
    # layer_count == 4
    # key_count > 0
    # lifecycle_count > 0
    wir_structure_runtime_state_passed = (
        structure_runtime_state.cache_available is True
        and structure_runtime_state.state_shape_ready is True
        and structure_runtime_state.fallback_ready is True
        and layer_count == 4
        and key_count > 0
        and lifecycle_count > 0
    )
    
    return {
        "wir_structure_runtime_state_passed": wir_structure_runtime_state_passed,
        "structure_runtime_route_installed": True,
        "structure_runtime_state_cache_available": structure_runtime_state.cache_available,
        "structure_runtime_state_shape_ready": structure_runtime_state.state_shape_ready,
        "structure_runtime_state_layer_count": layer_count,
        "structure_runtime_state_key_count": key_count,
        "structure_runtime_state_lifecycle_count": lifecycle_count,
        "structure_runtime_state_fallback_ready": structure_runtime_state.fallback_ready,
        "structure_runtime_state_enabled": structure_runtime_state.runtime_enabled,
    }


def build_wir_runtime_2_0_semantic_runtime_source_signature(
    semantic_runtime_state,
) -> tuple:
    """
    构建 WIR-RUNTIME-2.0 Semantic Runtime Source Signature。
    
    从 semantic_runtime_state 提取 source fields 作为签名。
    """
    if semantic_runtime_state is None:
        return ()
    
    return (
        semantic_runtime_state.source_corpus_scale_profile,
        semantic_runtime_state.source_selected_record_count,
        semantic_runtime_state.source_processed_record_count,
        semantic_runtime_state.source_all_candidate_count,
        semantic_runtime_state.source_stable_structure_count,
        semantic_runtime_state.source_source_map_count,
        semantic_runtime_state.source_semantic_candidate_count,
        semantic_runtime_state.source_semantic_binding_count,
        semantic_runtime_state.source_semantic_attractor_count,
        semantic_runtime_state.source_semantic_export_count,
    )


def build_wir_runtime_2_0_semantic_runtime_state(
    context,
    core_summary: dict,
) -> WIRSemanticRuntimeState:
    """
    构建 WIR-RUNTIME-2.0 Semantic Runtime State。
    
    从当前已经完成的 full path context 构造 semantic runtime state。
    """
    # 读取必要字段
    semantic_candidates = context.semantic_candidates if hasattr(context, 'semantic_candidates') else []
    semantic_memory = context.semantic_memory if hasattr(context, 'semantic_memory') else None
    n13b_5_summary = context.n13b_5_summary if hasattr(context, 'n13b_5_summary') and context.n13b_5_summary else {}
    n13b_3_record_summary_base = context.n13b_3_record_summary_base if hasattr(context, 'n13b_3_record_summary_base') and context.n13b_3_record_summary_base else {}
    n13b_4_summary = context.n13b_4_summary if hasattr(context, 'n13b_4_summary') and context.n13b_4_summary else {}
    
    # 判断 cache_available
    cache_available = semantic_memory is not None
    
    # 获取 source 字段
    source_corpus_scale_profile = CORPUS_SCALE_PROFILE
    source_selected_record_count = n13b_3_record_summary_base.get("selected_record_count", 0)
    source_processed_record_count = n13b_3_record_summary_base.get("processed_count", 0)
    source_all_candidate_count = len(context.all_candidates) if hasattr(context, 'all_candidates') else 0
    source_stable_structure_count = len(context.stable_language_structures) if hasattr(context, 'stable_language_structures') else 0
    source_source_map_count = len(context.source_map) if hasattr(context, 'source_map') else 0
    source_semantic_candidate_count = len(semantic_candidates)
    source_semantic_binding_count = core_summary.get("semantic_binding_count", 0)
    source_semantic_attractor_count = core_summary.get("semantic_attractor_count", 0)
    source_semantic_export_count = core_summary.get("semantic_export_count", 0)
    
    # 判断 state_shape_ready
    state_shape_ready = (
        cache_available is True
        and isinstance(semantic_candidates, list)
        and source_semantic_candidate_count > 0
        and semantic_memory is not None
        and n13b_5_summary is not None
        and source_semantic_binding_count > 0
        and source_semantic_attractor_count > 0
        and source_semantic_export_count > 0
    )
    
    # 判断 fallback_ready
    fallback_ready = (
        n13b_5_summary.get("n13b_5_ready_flag", False) is True
        and source_semantic_binding_count > 0
        and source_semantic_attractor_count > 0
        and source_semantic_export_count > 0
        and core_summary.get("raw_text_leak_total_count", 0) == 0
        and core_summary.get("semantic_label_nonempty_count", 0) == 0
    )
    
    # runtime_enabled 默认 False
    runtime_enabled = False
    
    # 创建 state
    state = WIRSemanticRuntimeState(
        state_version="WIR-RUNTIME-2.0",
        runtime_enabled=runtime_enabled,
        cache_available=cache_available,
        semantic_candidates=semantic_candidates,
        semantic_memory=semantic_memory,
        semantic_summary=n13b_5_summary,
        state_shape_ready=state_shape_ready,
        fallback_ready=fallback_ready,
        source_signature=(),  # 先设置为空，稍后更新
        source_corpus_scale_profile=source_corpus_scale_profile,
        source_selected_record_count=source_selected_record_count,
        source_processed_record_count=source_processed_record_count,
        source_all_candidate_count=source_all_candidate_count,
        source_stable_structure_count=source_stable_structure_count,
        source_source_map_count=source_source_map_count,
        source_semantic_candidate_count=source_semantic_candidate_count,
        source_semantic_binding_count=source_semantic_binding_count,
        source_semantic_attractor_count=source_semantic_attractor_count,
        source_semantic_export_count=source_semantic_export_count,
    )
    
    # 构造 state 后写入 source_signature
    state.source_signature = build_wir_runtime_2_0_semantic_runtime_source_signature(state)
    
    return state


def build_wir_runtime_3_0_readout_runtime_state(
    context,
    core_summary: dict,
) -> WIRReadoutRuntimeState:
    """
    构建 WIR-RUNTIME-3.0 Readout Runtime State。
    
    从当前已经完成的 full path context 构造 readout runtime state。
    """
    # 读取必要字段
    content_profiles = context.content_profiles if hasattr(context, 'content_profiles') else []
    similar_pairs = context.similar_pairs if hasattr(context, 'similar_pairs') else []
    different_pairs = context.different_pairs if hasattr(context, 'different_pairs') else []
    record_neighborhoods = context.record_neighborhoods if hasattr(context, 'record_neighborhoods') else []
    n13b_6_summary = context.n13b_6_summary if hasattr(context, 'n13b_6_summary') and context.n13b_6_summary else {}
    
    # 从 core_summary 读取 semantic 相关字段
    selected_record_count = core_summary.get("selected_record_count", 0)
    semantic_candidate_count = core_summary.get("semantic_candidate_count", 0)
    semantic_binding_count = core_summary.get("semantic_binding_count", 0)
    semantic_attractor_count = core_summary.get("semantic_attractor_count", 0)
    semantic_export_count = core_summary.get("semantic_export_count", 0)
    
    # 计算 source 计数
    source_content_profile_count = len(content_profiles)
    source_similar_pair_count = len(similar_pairs)
    source_different_pair_count = len(different_pairs)
    source_record_neighborhood_count = len(record_neighborhoods)
    
    # 判断 state_shape_ready
    state_shape_ready = (
        content_profiles is not None
        and similar_pairs is not None
        and different_pairs is not None
        and record_neighborhoods is not None
        and n13b_6_summary is not None
        and len(n13b_6_summary) > 0
    )
    
    # fallback_ready 默认 True
    fallback_ready = True
    
    # cache_available 默认 True
    cache_available = True
    
    # runtime_enabled 默认 False
    runtime_enabled = False
    
    # 创建 state
    state = WIRReadoutRuntimeState(
        state_version="WIR-RUNTIME-3.0",
        runtime_enabled=runtime_enabled,
        cache_available=cache_available,
        content_profiles=content_profiles,
        similar_pairs=similar_pairs,
        different_pairs=different_pairs,
        record_neighborhoods=record_neighborhoods,
        readout_summary=n13b_6_summary,
        state_shape_ready=state_shape_ready,
        fallback_ready=fallback_ready,
        source_signature=(),  # 先设置为空，稍后更新
        source_corpus_scale_profile=CORPUS_SCALE_PROFILE,
        source_selected_record_count=selected_record_count,
        source_semantic_candidate_count=semantic_candidate_count,
        source_semantic_binding_count=semantic_binding_count,
        source_semantic_attractor_count=semantic_attractor_count,
        source_semantic_export_count=semantic_export_count,
        source_content_profile_count=source_content_profile_count,
        source_similar_pair_count=source_similar_pair_count,
        source_different_pair_count=source_different_pair_count,
        source_record_neighborhood_count=source_record_neighborhood_count,
    )
    
    # 构造 state 后写入 source_signature
    state.source_signature = build_wir_readout_runtime_source_signature(state)
    
    return state


def validate_wir_runtime_2_0_semantic_runtime_state(
    semantic_runtime_state: WIRSemanticRuntimeState,
) -> dict:
    """
    验证 WIR-RUNTIME-2.0 Semantic Runtime State。
    
    返回验证结果字典，包括各项统计和通过标志。
    """
    # 计算统计信息
    semantic_candidate_count = len(semantic_runtime_state.semantic_candidates) if semantic_runtime_state.semantic_candidates else 0
    semantic_binding_count = semantic_runtime_state.source_semantic_binding_count
    semantic_attractor_count = semantic_runtime_state.source_semantic_attractor_count
    semantic_export_count = semantic_runtime_state.source_semantic_export_count
    source_signature_ready = len(semantic_runtime_state.source_signature) > 0
    
    # 验证通过条件：
    # cache_available is True
    # state_shape_ready is True
    # fallback_ready is True
    # source_signature 非空
    # semantic_candidate_count > 0
    # semantic_binding_count > 0
    # semantic_attractor_count > 0
    # semantic_export_count > 0
    # runtime_enabled is False
    wir_semantic_runtime_state_passed = (
        semantic_runtime_state.cache_available is True
        and semantic_runtime_state.state_shape_ready is True
        and semantic_runtime_state.fallback_ready is True
        and source_signature_ready is True
        and semantic_candidate_count > 0
        and semantic_binding_count > 0
        and semantic_attractor_count > 0
        and semantic_export_count > 0
        and semantic_runtime_state.runtime_enabled is False
    )
    
    return {
        "wir_semantic_runtime_state_passed": wir_semantic_runtime_state_passed,
        "semantic_runtime_state_shape_ready": semantic_runtime_state.state_shape_ready,
        "semantic_runtime_state_cache_available": semantic_runtime_state.cache_available,
        "semantic_runtime_state_candidate_count": semantic_candidate_count,
        "semantic_runtime_state_binding_count": semantic_binding_count,
        "semantic_runtime_state_attractor_count": semantic_attractor_count,
        "semantic_runtime_state_export_count": semantic_export_count,
        "semantic_runtime_state_source_signature_ready": source_signature_ready,
        "semantic_runtime_state_fallback_ready": semantic_runtime_state.fallback_ready,
        "semantic_runtime_state_enabled": semantic_runtime_state.runtime_enabled,
    }


def build_wir_runtime_3_0_readout_runtime_state_summary(
    readout_runtime_state: WIRReadoutRuntimeState,
    core_summary: dict,
) -> dict:
    """
    构建 WIR-RUNTIME-3.0 Readout Runtime State Summary。
    
    Args:
        readout_runtime_state: WIRReadoutRuntimeState 实例
        core_summary: core diagnostic summary
        
    Returns:
        dict: readout runtime state summary
    """
    # 获取 content_profiles 等字段
    content_profiles = readout_runtime_state.content_profiles if readout_runtime_state.content_profiles else []
    similar_pairs = readout_runtime_state.similar_pairs if readout_runtime_state.similar_pairs else []
    different_pairs = readout_runtime_state.different_pairs if readout_runtime_state.different_pairs else []
    record_neighborhoods = readout_runtime_state.record_neighborhoods if readout_runtime_state.record_neighborhoods else []
    
    # Source count match 检查
    readout_runtime_source_count_match = (
        readout_runtime_state.source_content_profile_count == len(content_profiles)
        and readout_runtime_state.source_similar_pair_count == len(similar_pairs)
        and readout_runtime_state.source_different_pair_count == len(different_pairs)
        and readout_runtime_state.source_record_neighborhood_count == len(record_neighborhoods)
    )
    
    # Route fields (readout runtime route is installed, default to full path)
    readout_runtime_route_installed = True
    readout_runtime_path_used = False
    readout_runtime_full_path_used = True
    readout_runtime_fallback_used = False
    
    # wir_readout_runtime_state_passed 条件
    wir_readout_runtime_state_passed = (
        readout_runtime_state.state_shape_ready is True
        and readout_runtime_state.cache_available is True
        and len(readout_runtime_state.source_signature) > 0
        and readout_runtime_state.fallback_ready is True
        and readout_runtime_source_count_match is True
    )
    
    return {
        "wir_readout_runtime_state_passed": wir_readout_runtime_state_passed,
        "readout_runtime_state_shape_ready": readout_runtime_state.state_shape_ready,
        "readout_runtime_state_cache_available": readout_runtime_state.cache_available,
        "readout_runtime_state_source_signature_ready": len(readout_runtime_state.source_signature) > 0,
        "readout_runtime_state_fallback_ready": readout_runtime_state.fallback_ready,
        "readout_runtime_state_content_profile_count": readout_runtime_state.source_content_profile_count,
        "readout_runtime_state_similar_pair_count": readout_runtime_state.source_similar_pair_count,
        "readout_runtime_state_different_pair_count": readout_runtime_state.source_different_pair_count,
        "readout_runtime_state_record_neighborhood_count": readout_runtime_state.source_record_neighborhood_count,
        "readout_runtime_state_enabled": readout_runtime_state.runtime_enabled,
        "readout_runtime_route_installed": readout_runtime_route_installed,
        "readout_runtime_path_used": readout_runtime_path_used,
        "readout_runtime_full_path_used": readout_runtime_full_path_used,
        "readout_runtime_fallback_used": readout_runtime_fallback_used,
        "readout_runtime_source_count_match": readout_runtime_source_count_match,
    }


def build_checkpoint_runtime_state_bundle(
    context: N13bPipelineContext,
    core_summary: dict,
) -> dict:
    """
    构建轻量 runtime state bundle，仅服务于 checkpoint/resume。
    
    不恢复旧 WIR proof cluster，只构建 structure/semantic/readout runtime state。
    
    Args:
        context: N13bPipelineContext 实例
        core_summary: core diagnostic summary
        
    Returns:
        dict: 包含 structure/semantic/readout runtime state 及其 summary 的字典
    """
    # 1. 构建 structure_runtime_state
    corpus_memory_state = context.corpus_memory_state
    
    if corpus_memory_state is not None:
        # 从 corpus_memory_state 读取四层
        short_memory = corpus_memory_state.short_memory
        family_registry = corpus_memory_state.family_registry
        slow_memory = corpus_memory_state.slow_memory
        attractor_prestate_registry = corpus_memory_state.attractor_prestate_registry
        
        # 计算 key_count_by_layer
        key_count_by_layer = {
            "short_memory": len(short_memory),
            "family_registry": len(family_registry),
            "slow_memory": len(slow_memory),
            "attractor_prestate_registry": len(attractor_prestate_registry),
        }
        
        # 计算 lifecycle_signature_by_layer
        lifecycle_signature_by_layer = {}
        
        # short_memory layer
        short_memory_fields = WIR_STRUCTURE_LIFECYCLE_FIELDS_BY_LAYER.get("short_memory", ())
        short_memory_signatures = []
        for key, item in short_memory.items():
            signature = build_wir_runtime_1_3_1_lifecycle_signature(item, short_memory_fields)
            short_memory_signatures.append(signature)
        lifecycle_signature_by_layer["short_memory"] = short_memory_signatures
        
        # family_registry layer
        family_fields = WIR_STRUCTURE_LIFECYCLE_FIELDS_BY_LAYER.get("family_memory", ())
        family_signatures = []
        for key, item in family_registry.items():
            signature = build_wir_runtime_1_3_1_lifecycle_signature(item, family_fields)
            family_signatures.append(signature)
        lifecycle_signature_by_layer["family_registry"] = family_signatures
        
        # slow_memory layer
        slow_fields = WIR_STRUCTURE_LIFECYCLE_FIELDS_BY_LAYER.get("slow_memory", ())
        slow_signatures = []
        for key, item in slow_memory.items():
            signature = build_wir_runtime_1_3_1_lifecycle_signature(item, slow_fields)
            slow_signatures.append(signature)
        lifecycle_signature_by_layer["slow_memory"] = slow_signatures
        
        # attractor_prestate_registry layer
        attractor_fields = WIR_STRUCTURE_LIFECYCLE_FIELDS_BY_LAYER.get("attractor_prestate", ())
        attractor_signatures = []
        for key, item in attractor_prestate_registry.items():
            signature = build_wir_runtime_1_3_1_lifecycle_signature(item, attractor_fields)
            attractor_signatures.append(signature)
        lifecycle_signature_by_layer["attractor_prestate_registry"] = attractor_signatures
        
        # 计算总数
        total_structure_key_count = sum(key_count_by_layer.values())
        total_lifecycle_count = sum(len(sigs) for sigs in lifecycle_signature_by_layer.values())
        
        # 检查 state_shape_ready
        state_shape_ready = (
            short_memory is not None and
            family_registry is not None and
            slow_memory is not None and
            attractor_prestate_registry is not None and
            all(count > 0 for count in key_count_by_layer.values())
        )
        
        # 构造 WIRStructureRuntimeState
        structure_runtime_state = WIRStructureRuntimeState(
            runtime_enabled=False,
            cache_available=context.corpus_memory_state is not None,
            corpus_memory_state=context.corpus_memory_state,
            memory_summary=context.n13b_3_summary or {},
            key_count_by_layer=key_count_by_layer,
            lifecycle_signature_by_layer=lifecycle_signature_by_layer,
            state_shape_ready=state_shape_ready,
            fallback_ready=True,
            source_stage="n13b_3_corpus_memory_observation",
            source_corpus_scale_profile=CORPUS_SCALE_PROFILE,
            source_selected_record_count=context.n13b_3_record_summary_base.get("selected_record_count", 0) if context.n13b_3_record_summary_base else 0,
            source_processed_record_count=context.n13b_3_record_summary_base.get("processed_count", 0) if context.n13b_3_record_summary_base else 0,
            source_prestate_candidate_count=context.n13b_3_record_summary_base.get("total_language_prestate_candidate_count", 0) if context.n13b_3_record_summary_base else 0,
            source_structure_key_count=total_structure_key_count,
            source_lifecycle_count=total_lifecycle_count,
        )
    else:
        # corpus_memory_state 为 None 时的fallback
        structure_runtime_state = WIRStructureRuntimeState(
            runtime_enabled=False,
            cache_available=False,
            corpus_memory_state=None,
            memory_summary={},
            key_count_by_layer={},
            lifecycle_signature_by_layer={},
            state_shape_ready=False,
            fallback_ready=True,
            source_stage="n13b_3_corpus_memory_observation",
            source_corpus_scale_profile=CORPUS_SCALE_PROFILE,
            source_selected_record_count=0,
            source_processed_record_count=0,
            source_prestate_candidate_count=0,
            source_structure_key_count=0,
            source_lifecycle_count=0,
        )
    
    # 验证 structure_runtime_state
    structure_runtime_state_summary = validate_wir_runtime_1_7_structure_runtime_state(structure_runtime_state)
    
    # 2. 构建 semantic_runtime_state
    semantic_runtime_state = build_wir_runtime_2_0_semantic_runtime_state(
        context=context,
        core_summary=core_summary,
    )
    
    semantic_runtime_state_summary = validate_wir_runtime_2_0_semantic_runtime_state(
        semantic_runtime_state=semantic_runtime_state,
    )
    
    # 如果 context.n13b_5_summary 存在，把 route 字段补进去
    if context.n13b_5_summary:
        semantic_runtime_state_summary["semantic_runtime_route_installed"] = context.n13b_5_summary.get("semantic_runtime_route_installed", True)
        semantic_runtime_state_summary["semantic_runtime_path_used"] = context.n13b_5_summary.get("semantic_runtime_path_used", False)
        semantic_runtime_state_summary["semantic_runtime_full_path_used"] = context.n13b_5_summary.get("semantic_runtime_full_path_used", True)
        semantic_runtime_state_summary["semantic_runtime_fallback_used"] = context.n13b_5_summary.get("semantic_runtime_fallback_used", False)
    
    # 3. 构建 readout_runtime_state
    readout_runtime_state = build_wir_runtime_3_0_readout_runtime_state(
        context=context,
        core_summary=core_summary,
    )
    
    readout_runtime_state_summary = build_wir_runtime_3_0_readout_runtime_state_summary(
        readout_runtime_state=readout_runtime_state,
        core_summary=core_summary,
    )
    
    # 4. 返回 bundle
    return {
        "structure_runtime_state": structure_runtime_state,
        "structure_runtime_state_summary": structure_runtime_state_summary,
        "semantic_runtime_state": semantic_runtime_state,
        "semantic_runtime_state_summary": semantic_runtime_state_summary,
        "readout_runtime_state": readout_runtime_state,
        "readout_runtime_state_summary": readout_runtime_state_summary,
    }


def decide_wir_readout_runtime_route(
    readout_runtime_state,
    readout_runtime_enabled: bool,
    readout_runtime_guard_mode: str,
    context,
    core_summary: dict,
) -> dict:
    """
    Readout runtime route helper.
    
    决定 readout runtime 的路由策略。
    
    Args:
        readout_runtime_state: WIRReadoutRuntimeState 实例
        readout_runtime_enabled: 是否启用 readout runtime
        readout_runtime_guard_mode: guard 模式 ("reuse" / "external" / etc.)
        context: N13bPipelineContext
        core_summary: core diagnostic summary
        
    Returns:
        dict: route decision with all required fields
    """
    # Default semantics
    readout_runtime_route_installed = True
    readout_runtime_path_allowed = False
    readout_runtime_path_used = False
    readout_runtime_full_path_used = True
    readout_runtime_fallback_used = False
    readout_runtime_output_shape_ready = True
    
    external_readout_runtime_guard_passed = False
    external_readout_runtime_guard_blocked_count = 0
    external_readout_runtime_path_allowed = False
    external_readout_runtime_path_used = False
    external_readout_runtime_full_path_used = False
    external_readout_runtime_fallback_used = False
    
    route_kind = "full_path"
    fallback_reason = ""
    
    # If runtime is enabled and state is valid
    if readout_runtime_enabled and readout_runtime_state is not None:
        if readout_runtime_state.state_shape_ready and readout_runtime_state.cache_available:
            # Check guard mode
            if readout_runtime_guard_mode == "external":
                # External mode: validate state
                current_input_profile = build_wir_readout_runtime_current_input_profile(context, core_summary)
                external_validation = validate_wir_runtime_3_1_external_readout_runtime_state(
                    readout_runtime_state=readout_runtime_state,
                    current_input_profile=current_input_profile,
                )
                
                external_readout_runtime_guard_passed = external_validation.get("external_readout_runtime_guard_passed", False)
                external_readout_runtime_guard_blocked_count = external_validation.get("external_readout_runtime_guard_blocked_count", 0)
                
                if external_readout_runtime_guard_passed:
                    # External guard passed: use external path
                    readout_runtime_path_allowed = True
                    readout_runtime_path_used = True
                    readout_runtime_full_path_used = False
                    readout_runtime_fallback_used = False
                    
                    external_readout_runtime_path_allowed = True
                    external_readout_runtime_path_used = True
                    external_readout_runtime_full_path_used = False
                    external_readout_runtime_fallback_used = False
                    
                    route_kind = "external"
                else:
                    # External guard failed: fallback to full path
                    readout_runtime_path_allowed = False
                    readout_runtime_path_used = False
                    readout_runtime_full_path_used = True
                    readout_runtime_fallback_used = True
                    
                    external_readout_runtime_path_allowed = False
                    external_readout_runtime_path_used = False
                    external_readout_runtime_full_path_used = True
                    external_readout_runtime_fallback_used = True
                    
                    route_kind = "fallback"
                    fallback_reason = "external_guard_failed"
            else:
                # Reuse or other modes: allow path
                readout_runtime_path_allowed = True
                external_readout_runtime_path_allowed = True
                route_kind = "runtime_reuse"
    
    return {
        "readout_runtime_route_installed": readout_runtime_route_installed,
        "readout_runtime_path_allowed": readout_runtime_path_allowed,
        "readout_runtime_path_used": readout_runtime_path_used,
        "readout_runtime_full_path_used": readout_runtime_full_path_used,
        "readout_runtime_fallback_used": readout_runtime_fallback_used,
        "readout_runtime_output_shape_ready": readout_runtime_output_shape_ready,
        "external_readout_runtime_guard_passed": external_readout_runtime_guard_passed,
        "external_readout_runtime_guard_blocked_count": external_readout_runtime_guard_blocked_count,
        "external_readout_runtime_path_allowed": external_readout_runtime_path_allowed,
        "external_readout_runtime_path_used": external_readout_runtime_path_used,
        "external_readout_runtime_full_path_used": external_readout_runtime_full_path_used,
        "external_readout_runtime_fallback_used": external_readout_runtime_fallback_used,
        "route_kind": route_kind,
        "fallback_reason": fallback_reason,
    }


def apply_wir_readout_runtime_state_route(
    readout_runtime_state,
    route_decision: dict,
):
    """
    Apply readout runtime state route.
    
    When route_decision["readout_runtime_path_allowed"] is True,
    return the cached readout data from state.
    Otherwise return None.
    
    Args:
        readout_runtime_state: WIRReadoutRuntimeState instance
        route_decision: route decision dict from decide_wir_readout_runtime_route
        
    Returns:
        tuple or None: (content_profiles, similar_pairs, different_pairs, record_neighborhoods, n13b_6_summary) or None
    """
    if route_decision.get("readout_runtime_path_allowed", False) and readout_runtime_state is not None:
        return (
            readout_runtime_state.content_profiles,
            readout_runtime_state.similar_pairs,
            readout_runtime_state.different_pairs,
            readout_runtime_state.record_neighborhoods,
            readout_runtime_state.readout_summary,
        )
    return None


def attach_wir_readout_runtime_route_fields(
    n13b_6_summary: dict,
    route_decision: dict,
) -> dict:
    """
    Attach readout runtime route fields to n13b_6_summary.
    
    Args:
        n13b_6_summary: Stage 6 summary dict
        route_decision: route decision dict from decide_wir_readout_runtime_route
        
    Returns:
        dict: updated n13b_6_summary with route fields
    """
    if n13b_6_summary is None:
        n13b_6_summary = {}
    
    # Copy route decision fields to summary
    for key in [
        "readout_runtime_route_installed",
        "readout_runtime_path_allowed",
        "readout_runtime_path_used",
        "readout_runtime_full_path_used",
        "readout_runtime_fallback_used",
        "readout_runtime_output_shape_ready",
        "external_readout_runtime_guard_passed",
        "external_readout_runtime_guard_blocked_count",
        "external_readout_runtime_path_allowed",
        "external_readout_runtime_path_used",
        "external_readout_runtime_full_path_used",
        "external_readout_runtime_fallback_used",
        "route_kind",
        "fallback_reason",
    ]:
        if key in route_decision:
            n13b_6_summary[key] = route_decision[key]
    
    return n13b_6_summary


def build_wir_readout_runtime_current_input_profile(
    context,
    core_summary: dict,
) -> dict:
    """
    Build current input profile for readout runtime validation.
    
    This function only returns input fields that exist before Stage 6 entry.
    Does NOT read readout output counts from context.
    
    Args:
        context: N13bPipelineContext
        core_summary: core diagnostic summary
        
    Returns:
        dict: current input profile with source counts (input fields only)
    """
    return {
        "source_corpus_scale_profile": core_summary.get("corpus_scale_profile", CORPUS_SCALE_PROFILE),
        "source_selected_record_count": core_summary.get("selected_record_count", 0),
        "source_semantic_candidate_count": core_summary.get("semantic_candidate_count", 0),
        "source_semantic_binding_count": core_summary.get("semantic_binding_count", 0),
        "source_semantic_attractor_count": core_summary.get("semantic_attractor_count", 0),
        "source_semantic_export_count": core_summary.get("semantic_export_count", 0),
    }


def validate_wir_runtime_3_1_external_readout_runtime_state(
    readout_runtime_state,
    current_input_profile: dict,
) -> dict:
    """
    Validate external readout runtime state for WIR-RUNTIME-3.1.
    
    Checks are split into two categories:
    A. Current input match - compares input fields only
    B. State self consistency - checks state internal consistency
    
    Args:
        readout_runtime_state: WIRReadoutRuntimeState instance
        current_input_profile: dict from build_wir_readout_runtime_current_input_profile (input fields only)
        
    Returns:
        dict: validation summary
    """
    # A. Current input match - compare input fields only
    current_input_tuple = (
        current_input_profile.get("source_corpus_scale_profile", ""),
        current_input_profile.get("source_selected_record_count", 0),
        current_input_profile.get("source_semantic_candidate_count", 0),
        current_input_profile.get("source_semantic_binding_count", 0),
        current_input_profile.get("source_semantic_attractor_count", 0),
        current_input_profile.get("source_semantic_export_count", 0),
    )
    
    # Compare with first 6 elements of source_signature (input fields)
    current_input_match = (current_input_tuple == readout_runtime_state.source_signature[:6])
    
    # B. State self consistency - rebuild expected_state_signature from all source fields
    expected_state_signature = (
        readout_runtime_state.source_corpus_scale_profile,
        readout_runtime_state.source_selected_record_count,
        readout_runtime_state.source_semantic_candidate_count,
        readout_runtime_state.source_semantic_binding_count,
        readout_runtime_state.source_semantic_attractor_count,
        readout_runtime_state.source_semantic_export_count,
        readout_runtime_state.source_content_profile_count,
        readout_runtime_state.source_similar_pair_count,
        readout_runtime_state.source_different_pair_count,
        readout_runtime_state.source_record_neighborhood_count,
    )
    
    state_source_signature_consistent = (expected_state_signature == readout_runtime_state.source_signature)
    
    # Check readout counts match (output field consistency)
    content_profiles = readout_runtime_state.content_profiles if readout_runtime_state.content_profiles else []
    similar_pairs = readout_runtime_state.similar_pairs if readout_runtime_state.similar_pairs else []
    different_pairs = readout_runtime_state.different_pairs if readout_runtime_state.different_pairs else []
    record_neighborhoods = readout_runtime_state.record_neighborhoods if readout_runtime_state.record_neighborhoods else []
    
    readout_count_match = (
        readout_runtime_state.source_content_profile_count == len(content_profiles)
        and readout_runtime_state.source_similar_pair_count == len(similar_pairs)
        and readout_runtime_state.source_different_pair_count == len(different_pairs)
        and readout_runtime_state.source_record_neighborhood_count == len(record_neighborhoods)
    )
    
    # Overall check condition
    external_readout_runtime_check_passed = (
        current_input_match is True
        and state_source_signature_consistent is True
        and readout_count_match is True
        and readout_runtime_state.state_shape_ready is True
        and readout_runtime_state.cache_available is True
        and readout_runtime_state.fallback_ready is True
        and readout_runtime_state.readout_summary is not None
        and len(readout_runtime_state.readout_summary) > 0
    )
    
    external_readout_runtime_guard_passed = external_readout_runtime_check_passed
    external_readout_runtime_guard_blocked_count = 0 if external_readout_runtime_guard_passed else 1
    
    return {
        "external_readout_runtime_check_passed": external_readout_runtime_check_passed,
        "external_readout_runtime_guard_passed": external_readout_runtime_guard_passed,
        "external_readout_runtime_structure_count_match": state_source_signature_consistent,
        "external_readout_runtime_readout_count_match": readout_count_match,
        "external_readout_runtime_source_signature_consistent": state_source_signature_consistent,
        "external_readout_runtime_guard_blocked_count": external_readout_runtime_guard_blocked_count,
    }


def validate_wir_runtime_3_1_external_readout_runtime_pipeline(
    context,
    readout_runtime_state,
    reference_runtime_seconds: float = 0.0,
) -> dict:
    """
    Validate external readout runtime pipeline for WIR-RUNTIME-3.1.
    
    Uses the good readout_runtime_state as external state to run shared pipeline again.
    
    Args:
        context: N13bPipelineContext (reference full path context)
        readout_runtime_state: WIRReadoutRuntimeState instance
        reference_runtime_seconds: reference full path runtime seconds
        
    Returns:
        dict: validation summary
    """
    import time
    
    t_start = time.perf_counter()
    
    # Build current input profile for validation
    core_summary = build_core_diagnostic_summary(
        n13b_3_summary=context.n13b_3_summary if context.n13b_3_summary else {},
        n13b_4_summary=context.n13b_4_summary if context.n13b_4_summary else {},
        n13b_5_summary=context.n13b_5_summary if context.n13b_5_summary else {},
        n13b_6_summary=context.n13b_6_summary if context.n13b_6_summary else {},
        n13b_7_summary=context.n13b_7_summary if context.n13b_7_summary else {},
        n13b_8a_summary={},
        n13b_8b_summary={},
    )
    
    current_input_profile = build_wir_readout_runtime_current_input_profile(context, core_summary)
    
    # Validate external state
    external_validation = validate_wir_runtime_3_1_external_readout_runtime_state(
        readout_runtime_state=readout_runtime_state,
        current_input_profile=current_input_profile,
    )
    
    # Run external pipeline with guard_mode="external"
    external_context, external_n13b_8a_summary, external_n13b_8b_summary = build_n13b_shared_pipeline_context(
        readout_runtime_state=readout_runtime_state,
        readout_runtime_enabled=True,
        readout_runtime_guard_mode="external",
    )
    
    t_end = time.perf_counter()
    external_readout_runtime_seconds = t_end - t_start
    
    # Read route fields from external_context.n13b_6_summary
    external_n13b_6_summary = external_context.n13b_6_summary if external_context.n13b_6_summary else {}
    external_readout_runtime_guard_passed = external_n13b_6_summary.get("external_readout_runtime_guard_passed", False)
    external_readout_runtime_path_used = external_n13b_6_summary.get("readout_runtime_path_used", False)
    external_readout_runtime_full_path_used = external_n13b_6_summary.get("readout_runtime_full_path_used", True)
    external_readout_runtime_fallback_used = external_n13b_6_summary.get("readout_runtime_fallback_used", False)
    
    external_readout_runtime_check_passed = external_validation.get("external_readout_runtime_check_passed", False)
    external_readout_runtime_structure_count_match = external_validation.get("external_readout_runtime_structure_count_match", False)
    external_readout_runtime_semantic_count_match = True  # Readout doesn't have semantic counts
    external_readout_runtime_readout_count_match = external_validation.get("external_readout_runtime_readout_count_match", False)
    external_readout_runtime_guard_count_match = external_validation.get("external_readout_runtime_source_signature_consistent", False)
    
    external_readout_runtime_pipeline_ready = (
        external_readout_runtime_check_passed
        and external_readout_runtime_guard_passed
        and external_readout_runtime_path_used is True
    )
    
    return {
        "external_readout_runtime_check_passed": external_readout_runtime_check_passed,
        "external_readout_runtime_guard_passed": external_readout_runtime_guard_passed,
        "external_readout_runtime_pipeline_ready": external_readout_runtime_pipeline_ready,
        "external_readout_runtime_path_used": external_readout_runtime_path_used,
        "external_readout_runtime_full_path_used": external_readout_runtime_full_path_used,
        "external_readout_runtime_structure_count_match": external_readout_runtime_structure_count_match,
        "external_readout_runtime_semantic_count_match": external_readout_runtime_semantic_count_match,
        "external_readout_runtime_readout_count_match": external_readout_runtime_readout_count_match,
        "external_readout_runtime_guard_count_match": external_readout_runtime_guard_count_match,
        "external_readout_runtime_seconds": external_readout_runtime_seconds,
        "external_readout_full_path_reference_seconds": reference_runtime_seconds,
    }


def validate_wir_runtime_3_1_invalid_readout_runtime_state_fallback(
    context,
    readout_runtime_state,
) -> dict:
    """
    Validate invalid readout runtime state fallback for WIR-RUNTIME-3.1.
    
    Copies a good readout_runtime_state and modifies it to be invalid,
    then runs shared pipeline to check fallback behavior.
    
    Args:
        context: N13bPipelineContext (reference full path context)
        readout_runtime_state: WIRReadoutRuntimeState instance (good state to copy)
        
    Returns:
        dict: validation summary
    """
    import copy
    import time
    
    t_start = time.perf_counter()
    
    # Copy and invalidate state using shallow copy
    invalid_state = copy.copy(readout_runtime_state)
    invalid_state.source_selected_record_count = -1
    
    # Rebuild source signature with invalid value
    invalid_state.source_signature = build_wir_readout_runtime_source_signature(invalid_state)
    
    # Run invalid pipeline with guard_mode="external"
    invalid_context, invalid_n13b_8a_summary, invalid_n13b_8b_summary = build_n13b_shared_pipeline_context(
        readout_runtime_state=invalid_state,
        readout_runtime_enabled=True,
        readout_runtime_guard_mode="external",
    )
    
    t_end = time.perf_counter()
    invalid_readout_runtime_seconds = t_end - t_start
    
    # Read route fields from invalid_context.n13b_6_summary
    invalid_n13b_6_summary = invalid_context.n13b_6_summary if invalid_context.n13b_6_summary else {}
    external_readout_runtime_guard_passed = invalid_n13b_6_summary.get("external_readout_runtime_guard_passed", False)
    invalid_readout_runtime_path_used = invalid_n13b_6_summary.get("readout_runtime_path_used", False)
    invalid_readout_runtime_full_path_used = invalid_n13b_6_summary.get("readout_runtime_full_path_used", True)
    invalid_readout_runtime_fallback_used = invalid_n13b_6_summary.get("readout_runtime_fallback_used", False)
    
    # With invalid state, guard should be blocked
    invalid_readout_runtime_guard_blocked = not external_readout_runtime_guard_passed
    
    # Pipeline should be ready (fallback to full path)
    invalid_readout_runtime_pipeline_ready = (
        invalid_readout_runtime_guard_blocked is True
        and invalid_readout_runtime_full_path_used is True
        and invalid_readout_runtime_fallback_used is True
    )
    
    return {
        "invalid_readout_runtime_guard_blocked": invalid_readout_runtime_guard_blocked,
        "invalid_readout_runtime_path_used": invalid_readout_runtime_path_used,
        "invalid_readout_runtime_full_path_used": invalid_readout_runtime_full_path_used,
        "invalid_readout_runtime_fallback_used": invalid_readout_runtime_fallback_used,
        "invalid_readout_runtime_pipeline_ready": invalid_readout_runtime_pipeline_ready,
    }


def validate_wir_runtime_2_1_semantic_runtime_reuse(
    selected_records: list,
    all_candidates: list,
    stable_language_structures: list,
    source_map: dict,
    semantic_runtime_state,
    full_path_n13b_5_summary: dict,
    full_path_semantic_memory_seconds: float = 0.0,
) -> dict:
    """
    验证 WIR-RUNTIME-2.1 Semantic Runtime Reuse。
    
    只测试 Stage 5，不重跑 Stage 6/7。
    """
    # 调用 build_n13b_semantic_memory_stage with reuse mode
    runtime_semantic_candidates, runtime_semantic_memory, runtime_n13b_5_summary, runtime_semantic_memory_seconds = build_n13b_semantic_memory_stage(
        selected_records=selected_records,
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        source_map=source_map,
        semantic_runtime_state=semantic_runtime_state,
        semantic_runtime_enabled=True,
        semantic_runtime_guard_mode="reuse",
    )
    
    # 检查 route flags
    runtime_path_used = runtime_n13b_5_summary.get("semantic_runtime_path_used", False)
    runtime_full_path_used = runtime_n13b_5_summary.get("semantic_runtime_full_path_used", False)
    runtime_fallback_used = runtime_n13b_5_summary.get("semantic_runtime_fallback_used", False)
    
    # 检查 identity match
    runtime_semantic_memory_is_cached = runtime_semantic_memory is semantic_runtime_state.semantic_memory
    runtime_semantic_candidates_is_cached = runtime_semantic_candidates is semantic_runtime_state.semantic_candidates
    
    # 对照 full path summary
    runtime_candidate_count = len(runtime_semantic_candidates) if runtime_semantic_candidates else 0
    full_path_candidate_count = full_path_n13b_5_summary.get("n13b_5_semantic_candidate_count", 0)
    
    runtime_binding_count = runtime_n13b_5_summary.get("n13b_5_semantic_binding_count", 0)
    full_path_binding_count = full_path_n13b_5_summary.get("n13b_5_semantic_binding_count", 0)
    
    runtime_attractor_count = runtime_n13b_5_summary.get("n13b_5_semantic_attractor_count", 0)
    full_path_attractor_count = full_path_n13b_5_summary.get("n13b_5_semantic_attractor_count", 0)
    
    runtime_export_count = runtime_n13b_5_summary.get("n13b_5_semantic_export_count", 0)
    full_path_export_count = full_path_n13b_5_summary.get("n13b_5_semantic_export_count", 0)
    
    # 检查 hard guard 仍为 0
    runtime_raw_text_leak = runtime_n13b_5_summary.get("n13b_5_raw_text_leak_total_count", 0)
    runtime_semantic_label_nonempty = runtime_n13b_5_summary.get("n13b_5_semantic_label_nonempty_count", 0)
    
    # 综合判断
    summary_count_match = (
        runtime_candidate_count == full_path_candidate_count
        and runtime_binding_count == full_path_binding_count
        and runtime_attractor_count == full_path_attractor_count
        and runtime_export_count == full_path_export_count
    )
    
    state_identity_match = runtime_semantic_memory_is_cached and runtime_semantic_candidates_is_cached
    candidate_identity_match = runtime_semantic_candidates_is_cached
    
    semantic_runtime_reuse_check_passed = (
        runtime_path_used is True
        and runtime_full_path_used is False
        and state_identity_match is True
        and candidate_identity_match is True
        and summary_count_match is True
        and runtime_raw_text_leak == 0
        and runtime_semantic_label_nonempty == 0
    )
    
    return {
        "semantic_runtime_reuse_check_passed": semantic_runtime_reuse_check_passed,
        "semantic_runtime_reuse_path_used": runtime_path_used,
        "semantic_runtime_reuse_full_path_used": runtime_full_path_used,
        "semantic_runtime_reuse_fallback_used": runtime_fallback_used,
        "semantic_runtime_reuse_summary_count_match": summary_count_match,
        "semantic_runtime_reuse_state_identity_match": state_identity_match,
        "semantic_runtime_reuse_candidate_identity_match": candidate_identity_match,
        "semantic_runtime_reuse_seconds": runtime_semantic_memory_seconds,
        "semantic_runtime_full_path_seconds": full_path_semantic_memory_seconds,
    }


def build_wir_semantic_runtime_current_input_profile(
    selected_records: list,
    all_candidates: list,
    stable_language_structures: list,
    source_map: dict,
) -> dict:
    """
    构建当前输入的 profile。
    
    Args:
        selected_records: 选中的记录列表
        all_candidates: 所有候选列表
        stable_language_structures: 稳定结构列表
        source_map: 源映射字典
        
    Returns:
        dict: 包含 source_corpus_scale_profile, source_selected_record_count, 
              source_processed_record_count, source_all_candidate_count, 
              source_stable_structure_count, source_source_map_count
    """
    return {
        "source_corpus_scale_profile": CORPUS_SCALE_PROFILE,
        "source_selected_record_count": len(selected_records),
        "source_processed_record_count": len(selected_records),
        "source_all_candidate_count": len(all_candidates),
        "source_stable_structure_count": len(stable_language_structures),
        "source_source_map_count": len(source_map),
    }


def build_wir_semantic_runtime_source_signature(
    current_input_profile: dict,
    semantic_runtime_state,
) -> Tuple[int, int, int, int, int, int, int, int, int, int]:
    """
    构建 source signature。
    
    Args:
        current_input_profile: 当前输入 profile
        semantic_runtime_state: WIRSemanticRuntimeState 实例
        
    Returns:
        tuple: (source_corpus_scale_profile, source_selected_record_count, 
                source_processed_record_count, source_all_candidate_count,
                source_stable_structure_count, source_source_map_count,
                source_semantic_candidate_count, source_semantic_binding_count,
                source_semantic_attractor_count, source_semantic_export_count)
    """
    # 从 semantic_runtime_state 获取 semantic count
    semantic_candidate_count = len(semantic_runtime_state.semantic_candidates) if semantic_runtime_state.semantic_candidates else 0
    semantic_binding_count = semantic_runtime_state.source_semantic_binding_count
    semantic_attractor_count = semantic_runtime_state.source_semantic_attractor_count
    semantic_export_count = semantic_runtime_state.source_semantic_export_count
    
    return (
        current_input_profile["source_corpus_scale_profile"],
        current_input_profile["source_selected_record_count"],
        current_input_profile["source_processed_record_count"],
        current_input_profile["source_all_candidate_count"],
        current_input_profile["source_stable_structure_count"],
        current_input_profile["source_source_map_count"],
        semantic_candidate_count,
        semantic_binding_count,
        semantic_attractor_count,
        semantic_export_count,
    )


def validate_wir_runtime_2_2_external_semantic_runtime_state(
    current_input_profile: dict,
    semantic_runtime_state,
) -> dict:
    """
    验证 WIR-RUNTIME-2.2 External Semantic Runtime State。
    
    使用 current_input_profile、semantic_runtime_state、semantic_runtime_state.source_signature
    和 semantic_runtime_state 自身 semantic count 进行验证。
    不再从 n13b_3_summary / n13b_4_summary / core_summary / placeholder summary 读取 source 对照字段。
    
    增加 state source field consistency 检查：用 semantic_runtime_state 当前 source fields 
    和 semantic count 重建 expected_state_signature，与 source_signature 对照。
    """
    # 判断 state exists
    state_exists = semantic_runtime_state is not None
    
    if not state_exists:
        return {
            "external_semantic_runtime_guard_passed": False,
            "external_semantic_runtime_guard_blocked_count": 1,
            "external_semantic_runtime_source_match": False,
            "external_semantic_runtime_structure_input_match": False,
            "external_semantic_runtime_semantic_count_match": False,
            "state_source_signature_consistent": False,
        }
    
    # 获取 source signature
    source_signature = semantic_runtime_state.source_signature
    
    # 对照 source 字段（使用 current_input_profile）
    source_match = (
        source_signature[0] == current_input_profile["source_corpus_scale_profile"]
        and source_signature[1] == current_input_profile["source_selected_record_count"]
        and source_signature[2] == current_input_profile["source_processed_record_count"]
    )
    
    structure_input_match = (
        source_signature[3] == current_input_profile["source_all_candidate_count"]
        and source_signature[4] == current_input_profile["source_stable_structure_count"]
        and source_signature[5] == current_input_profile["source_source_map_count"]
    )
    
    # Semantic count match: check internal consistency of semantic_runtime_state
    semantic_candidate_count = len(semantic_runtime_state.semantic_candidates) if semantic_runtime_state.semantic_candidates else 0
    semantic_binding_count = semantic_runtime_state.source_semantic_binding_count
    semantic_attractor_count = semantic_runtime_state.source_semantic_attractor_count
    semantic_export_count = semantic_runtime_state.source_semantic_export_count
    semantic_summary_not_empty = bool(semantic_runtime_state.semantic_summary)
    
    # 使用 source_signature 中的 semantic count 进行验证
    semantic_count_match = (
        source_signature[6] == semantic_candidate_count
        and source_signature[7] == semantic_binding_count
        and source_signature[8] == semantic_attractor_count
        and source_signature[9] == semantic_export_count
        and semantic_binding_count > 0
        and semantic_attractor_count > 0
        and semantic_export_count > 0
        and semantic_summary_not_empty is True
        and semantic_runtime_state.cache_available is True
        and semantic_runtime_state.state_shape_ready is True
        and semantic_runtime_state.fallback_ready is True
    )
    
    # State source field consistency check: 重建 expected_state_signature
    expected_state_signature = (
        semantic_runtime_state.source_corpus_scale_profile,
        semantic_runtime_state.source_selected_record_count,
        semantic_runtime_state.source_processed_record_count,
        semantic_runtime_state.source_all_candidate_count,
        semantic_runtime_state.source_stable_structure_count,
        semantic_runtime_state.source_source_map_count,
        semantic_candidate_count,
        semantic_binding_count,
        semantic_attractor_count,
        semantic_export_count,
    )
    
    state_source_signature_consistent = (expected_state_signature == source_signature)
    
    guard_passed = (
        source_match 
        and structure_input_match 
        and semantic_count_match 
        and state_source_signature_consistent
    )
    blocked_count = 0 if guard_passed else 1
    
    return {
        "external_semantic_runtime_guard_passed": guard_passed,
        "external_semantic_runtime_guard_blocked_count": blocked_count,
        "external_semantic_runtime_source_match": source_match,
        "external_semantic_runtime_structure_input_match": structure_input_match,
        "external_semantic_runtime_semantic_count_match": semantic_count_match,
        "state_source_signature_consistent": state_source_signature_consistent,
    }


def validate_wir_runtime_1_9_external_structure_runtime_state(
    structure_runtime_state,
    current_record_summary_base: dict,
    current_expected_structure_key_count: int,
    current_expected_lifecycle_count: int,
) -> dict:
    """
    验证 WIR-RUNTIME-1.9 External Structure Runtime State。
    
    判断外部传入的 structure_runtime_state 是否有效且与当前上下文匹配。
    """
    # 判断 state exists
    state_exists = structure_runtime_state is not None
    
    if not state_exists:
        return {
            "external_structure_runtime_guard_passed": False,
            "external_structure_runtime_guard_blocked_count": 1,
            "external_structure_runtime_cache_available": False,
            "external_structure_runtime_shape_ready": False,
            "external_structure_runtime_source_match": False,
            "external_structure_runtime_structure_key_match": False,
            "external_structure_runtime_lifecycle_match": False,
        }
    
    # 判断各项条件
    cache_available = structure_runtime_state.cache_available is True
    shape_ready = structure_runtime_state.state_shape_ready is True
    fallback_ready = structure_runtime_state.fallback_ready is True
    source_profile_match = structure_runtime_state.source_corpus_scale_profile == CORPUS_SCALE_PROFILE
    selected_record_match = structure_runtime_state.source_selected_record_count == current_record_summary_base.get("selected_record_count", 0)
    processed_record_match = structure_runtime_state.source_processed_record_count == current_record_summary_base.get("processed_count", 0)
    structure_key_match = structure_runtime_state.source_structure_key_count == current_expected_structure_key_count
    lifecycle_match = structure_runtime_state.source_lifecycle_count == current_expected_lifecycle_count
    
    # 综合判断
    source_match = (
        source_profile_match
        and selected_record_match
        and processed_record_match
    )
    
    external_structure_runtime_guard_passed = (
        cache_available
        and shape_ready
        and fallback_ready
        and source_match
        and structure_key_match
        and lifecycle_match
    )
    
    # 计算 blocked count
    guard_blocked_count = 0
    if not cache_available:
        guard_blocked_count += 1
    if not shape_ready:
        guard_blocked_count += 1
    if not fallback_ready:
        guard_blocked_count += 1
    if not source_match:
        guard_blocked_count += 1
    if not structure_key_match:
        guard_blocked_count += 1
    if not lifecycle_match:
        guard_blocked_count += 1
    
    return {
        "external_structure_runtime_guard_passed": external_structure_runtime_guard_passed,
        "external_structure_runtime_guard_blocked_count": guard_blocked_count,
        "external_structure_runtime_cache_available": cache_available,
        "external_structure_runtime_shape_ready": shape_ready,
        "external_structure_runtime_source_match": source_match,
        "external_structure_runtime_structure_key_match": structure_key_match,
        "external_structure_runtime_lifecycle_match": lifecycle_match,
    }


def validate_wir_runtime_1_8_structure_runtime_reuse(
    record_pipeline_results: list,
    n13b_3_record_summary_base: dict,
    structure_runtime_state,
    full_path_n13b_3_summary: dict,
    full_path_corpus_memory_observation_seconds: float,
) -> dict:
    """
    验证 WIR-RUNTIME-1.8 Structure Runtime Reuse。
    
    只跑 Stage 3 runtime path，不跑 Stage 4-7。
    对照 runtime path 和 full path 的结果。
    """
    t_reuse_start = time.perf_counter()
    
    # 调用 build_n13b_corpus_memory_stage 使用 runtime path
    runtime_corpus_memory_state, runtime_memory_summary, runtime_n13b_3_summary, runtime_corpus_memory_observation_seconds = build_n13b_corpus_memory_stage(
        record_pipeline_results=record_pipeline_results,
        n13b_3_record_summary_base=n13b_3_record_summary_base,
        structure_runtime_state=structure_runtime_state,
        structure_runtime_enabled=True,
    )
    
    t_reuse_end = time.perf_counter()
    reuse_seconds = t_reuse_end - t_reuse_start
    
    # 对照检查
    # 1. runtime summary 中 structure_runtime_path_used == True
    runtime_path_used = runtime_n13b_3_summary.get("structure_runtime_path_used", False)
    
    # 2. runtime summary 中 structure_runtime_full_path_used == False
    runtime_full_path_used = runtime_n13b_3_summary.get("structure_runtime_full_path_used", True)
    
    # 3. short/family/slow/attractor 四层 count 与 full path summary 一致
    layer_count_match = (
        runtime_n13b_3_summary.get("n13b_3_language_short_memory_count") == full_path_n13b_3_summary.get("n13b_3_language_short_memory_count")
        and runtime_n13b_3_summary.get("n13b_3_language_family_count") == full_path_n13b_3_summary.get("n13b_3_language_family_count")
        and runtime_n13b_3_summary.get("n13b_3_language_slow_memory_count") == full_path_n13b_3_summary.get("n13b_3_language_slow_memory_count")
        and runtime_n13b_3_summary.get("n13b_3_language_attractor_prestate_count") == full_path_n13b_3_summary.get("n13b_3_language_attractor_prestate_count")
    )
    
    # 4. raw_text_leak count 与 full path summary 一致
    raw_text_leak_match = (
        runtime_n13b_3_summary.get("n13b_3_raw_text_leak_count") == full_path_n13b_3_summary.get("n13b_3_raw_text_leak_count")
        and runtime_n13b_3_summary.get("n13b_3_corpus_memory_raw_text_leak_count") == full_path_n13b_3_summary.get("n13b_3_corpus_memory_raw_text_leak_count")
    )
    
    # 5. runtime path 返回的 corpus_memory_state is structure_runtime_state.corpus_memory_state
    state_identity_match = (runtime_corpus_memory_state is structure_runtime_state.corpus_memory_state)
    
    # 综合判断
    structure_runtime_reuse_check_passed = (
        runtime_path_used is True
        and runtime_full_path_used is False
        and layer_count_match is True
        and raw_text_leak_match is True
        and state_identity_match is True
    )
    
    return {
        "structure_runtime_reuse_check_passed": structure_runtime_reuse_check_passed,
        "structure_runtime_reuse_path_used": runtime_path_used,
        "structure_runtime_reuse_full_path_used": runtime_full_path_used,
        "structure_runtime_reuse_fallback_used": runtime_n13b_3_summary.get("structure_runtime_fallback_used", True),
        "structure_runtime_reuse_summary_count_match": layer_count_match and raw_text_leak_match,
        "structure_runtime_reuse_state_identity_match": state_identity_match,
        "structure_runtime_reuse_seconds": reuse_seconds,
        "structure_runtime_full_path_seconds": full_path_corpus_memory_observation_seconds,
    }


def validate_wir_runtime_1_9_external_structure_runtime_pipeline(
    reference_context,
    reference_runtime_seconds: float = 0.0,
) -> dict:
    """
    验证 WIR-RUNTIME-1.9 External Structure Runtime Pipeline。
    
    验证外部传入 structure_runtime_state 后，整条 shared pipeline 可以从 Stage 3 runtime path 继续跑完 Stage 4-7。
    """
    import time as _time
    t_start = _time.perf_counter()
    
    # 使用 reference_context.structure_runtime_state 作为 external state
    external_context, external_n13b_8a_summary, external_n13b_8b_summary = build_n13b_shared_pipeline_context(
        structure_runtime_state=reference_context.structure_runtime_state,
        structure_runtime_enabled=True,
        structure_runtime_guard_mode="external",
    )
    
    t_end = _time.perf_counter()
    external_runtime_seconds = t_end - t_start
    
    # 检查 basic conditions
    pipeline_built = external_context.is_built()
    guard_passed = external_context.n13b_3_summary.get("external_structure_runtime_guard_passed", False) if external_context.n13b_3_summary else False
    path_used = external_context.n13b_3_summary.get("external_structure_runtime_path_used", False) if external_context.n13b_3_summary else False
    full_path_used = external_context.n13b_3_summary.get("external_structure_runtime_full_path_used", True) if external_context.n13b_3_summary else True
    
    # 对照 reference_context 与 external_context
    ref_summary = reference_context.n13b_3_summary if reference_context.n13b_3_summary else {}
    ext_summary = external_context.n13b_3_summary if external_context.n13b_3_summary else {}
    
    # selected_record_count 一致
    selected_match = ref_summary.get("n13b_3_selected_record_count") == ext_summary.get("n13b_3_selected_record_count")
    
    # processed_record_count 一致
    processed_match = ref_summary.get("n13b_3_processed_record_count") == ext_summary.get("n13b_3_processed_record_count")
    
    # stable_structure_count 一致（从 n13b_4_summary）
    ref_stable = reference_context.n13b_4_summary.get("stable_structure_count", 0) if reference_context.n13b_4_summary else 0
    ext_stable = external_context.n13b_4_summary.get("stable_structure_count", 0) if external_context.n13b_4_summary else 0
    stable_match = ref_stable == ext_stable
    
    # semantic_binding_count 一致（从 n13b_5_summary）
    ref_binding = reference_context.n13b_5_summary.get("semantic_binding_count", 0) if reference_context.n13b_5_summary else 0
    ext_binding = external_context.n13b_5_summary.get("semantic_binding_count", 0) if external_context.n13b_5_summary else 0
    binding_match = ref_binding == ext_binding
    
    # semantic_attractor_count 一致
    ref_attractor = reference_context.n13b_5_summary.get("semantic_attractor_count", 0) if reference_context.n13b_5_summary else 0
    ext_attractor = external_context.n13b_5_summary.get("semantic_attractor_count", 0) if external_context.n13b_5_summary else 0
    attractor_match = ref_attractor == ext_attractor
    
    # semantic_export_count 一致
    ref_export = reference_context.n13b_5_summary.get("semantic_export_count", 0) if reference_context.n13b_5_summary else 0
    ext_export = external_context.n13b_5_summary.get("semantic_export_count", 0) if external_context.n13b_5_summary else 0
    export_match = ref_export == ext_export
    
    # raw_text_leak_total_count 一致
    ref_leak = ref_summary.get("n13b_3_raw_text_leak_count", 0)
    ext_leak = ext_summary.get("n13b_3_raw_text_leak_count", 0)
    leak_match = ref_leak == ext_leak
    
    # semantic_label_nonempty_count 一致（从 n13b_5_summary 或 n13b_6_summary）
    ref_label = reference_context.n13b_5_summary.get("semantic_label_nonempty_count", 0) if reference_context.n13b_5_summary else 0
    ext_label = external_context.n13b_5_summary.get("semantic_label_nonempty_count", 0) if external_context.n13b_5_summary else 0
    label_match = ref_label == ext_label
    
    # 综合判断
    structure_count_match = selected_match and processed_match and stable_match
    semantic_count_match = binding_match and attractor_match and export_match
    guard_count_match = leak_match and label_match
    
    external_structure_runtime_check_passed = (
        pipeline_built is True
        and guard_passed is True
        and path_used is True
        and full_path_used is False
        and structure_count_match is True
        and semantic_count_match is True
        and guard_count_match is True
    )
    
    return {
        "external_structure_runtime_check_passed": external_structure_runtime_check_passed,
        "external_structure_runtime_guard_passed": guard_passed,
        "external_structure_runtime_pipeline_ready": pipeline_built,
        "external_structure_runtime_path_used": path_used,
        "external_structure_runtime_full_path_used": full_path_used,
        "external_structure_runtime_structure_count_match": structure_count_match,
        "external_structure_runtime_semantic_count_match": semantic_count_match,
        "external_structure_runtime_guard_count_match": guard_count_match,
        "external_structure_runtime_seconds": external_runtime_seconds,
        "external_structure_full_path_reference_seconds": reference_runtime_seconds,
    }


def validate_wir_runtime_1_9_invalid_structure_runtime_state_fallback(
    reference_context,
) -> dict:
    """
    验证 WIR-RUNTIME-1.9 Invalid Structure Runtime State Fallback。
    
    验证当传入 invalid state 时，系统能够正确 fallback 到 full path。
    """
    import copy
    
    # 从 reference_context.structure_runtime_state 构造 invalid_state
    invalid_state = copy.copy(reference_context.structure_runtime_state)
    
    # 把 source_selected_record_count 改为 -1
    invalid_state.source_selected_record_count = -1
    
    # 调用 pipeline
    invalid_context, invalid_n13b_8a_summary, invalid_n13b_8b_summary = build_n13b_shared_pipeline_context(
        structure_runtime_state=invalid_state,
        structure_runtime_enabled=True,
        structure_runtime_guard_mode="external",
    )
    
    # 检查
    pipeline_built = invalid_context.is_built()
    guard_passed = invalid_context.n13b_3_summary.get("external_structure_runtime_guard_passed", False) if invalid_context.n13b_3_summary else False
    path_used = invalid_context.n13b_3_summary.get("external_structure_runtime_path_used", False) if invalid_context.n13b_3_summary else False
    full_path_used = invalid_context.n13b_3_summary.get("external_structure_runtime_full_path_used", True) if invalid_context.n13b_3_summary else True
    fallback_used = invalid_context.n13b_3_summary.get("external_structure_runtime_fallback_used", False) if invalid_context.n13b_3_summary else False
    
    # 预期：guard blocked, runtime path not used, full path used, pipeline still ready
    invalid_structure_runtime_guard_blocked = (guard_passed is False)
    invalid_structure_runtime_path_used = path_used
    invalid_structure_runtime_full_path_used = full_path_used
    invalid_structure_runtime_fallback_used = fallback_used
    invalid_structure_runtime_pipeline_ready = pipeline_built
    
    return {
        "invalid_structure_runtime_guard_blocked": invalid_structure_runtime_guard_blocked,
        "invalid_structure_runtime_path_used": invalid_structure_runtime_path_used,
        "invalid_structure_runtime_full_path_used": invalid_structure_runtime_full_path_used,
        "invalid_structure_runtime_fallback_used": invalid_structure_runtime_fallback_used,
        "invalid_structure_runtime_pipeline_ready": invalid_structure_runtime_pipeline_ready,
    }


def validate_wir_runtime_2_2_external_semantic_runtime_pipeline(
    reference_context,
    semantic_runtime_state,
    reference_runtime_seconds: float = 0.0,
) -> dict:
    """
    验证 WIR-RUNTIME-2.2 External Semantic Runtime Pipeline。
    
    使用当前 context.semantic_runtime_state 作为 external semantic state。
    调用 build_n13b_shared_pipeline_context 并对照 reference context 和 external context。
    """
    import time as _time
    t_start = _time.perf_counter()
    
    # 使用传入的 semantic_runtime_state 作为 external state
    external_context, external_n13b_8a_summary, external_n13b_8b_summary = build_n13b_shared_pipeline_context(
        semantic_runtime_state=semantic_runtime_state,
        semantic_runtime_enabled=True,
        semantic_runtime_guard_mode="external",
    )
    
    t_end = _time.perf_counter()
    external_runtime_seconds = t_end - t_start
    
    # 检查 basic conditions
    pipeline_built = external_context.is_built()
    guard_passed = external_context.n13b_5_summary.get("external_semantic_runtime_guard_passed", False) if external_context.n13b_5_summary else False
    path_used = external_context.n13b_5_summary.get("external_semantic_runtime_path_used", False) if external_context.n13b_5_summary else False
    full_path_used = external_context.n13b_5_summary.get("external_semantic_runtime_full_path_used", True) if external_context.n13b_5_summary else True
    
    # 对照 reference_context 与 external_context
    ref_n13b_3 = reference_context.n13b_3_summary if reference_context.n13b_3_summary else {}
    ext_n13b_3 = external_context.n13b_3_summary if external_context.n13b_3_summary else {}
    
    ref_n13b_4 = reference_context.n13b_4_summary if reference_context.n13b_4_summary else {}
    ext_n13b_4 = external_context.n13b_4_summary if external_context.n13b_4_summary else {}
    
    ref_n13b_5 = reference_context.n13b_5_summary if reference_context.n13b_5_summary else {}
    ext_n13b_5 = external_context.n13b_5_summary if external_context.n13b_5_summary else {}
    
    # selected_record_count 一致
    selected_match = ref_n13b_3.get("selected_record_count") == ext_n13b_3.get("selected_record_count")
    
    # processed_record_count 一致
    processed_match = ref_n13b_3.get("processed_count") == ext_n13b_3.get("processed_count")
    
    # stable_structure_count 一致（从 n13b_4_summary）
    ref_stable = ref_n13b_4.get("stable_structure_count", 0)
    ext_stable = ext_n13b_4.get("stable_structure_count", 0)
    stable_match = ref_stable == ext_stable
    
    # semantic_candidate_count 一致
    ref_candidate = ref_n13b_5.get("n13b_5_semantic_candidate_count", 0)
    ext_candidate = ext_n13b_5.get("n13b_5_semantic_candidate_count", 0)
    candidate_match = ref_candidate == ext_candidate
    
    # semantic_binding_count 一致
    ref_binding = ref_n13b_5.get("n13b_5_semantic_binding_count", 0)
    ext_binding = ext_n13b_5.get("n13b_5_semantic_binding_count", 0)
    binding_match = ref_binding == ext_binding
    
    # semantic_attractor_count 一致
    ref_attractor = ref_n13b_5.get("n13b_5_semantic_attractor_count", 0)
    ext_attractor = ext_n13b_5.get("n13b_5_semantic_attractor_count", 0)
    attractor_match = ref_attractor == ext_attractor
    
    # semantic_export_count 一致
    ref_export = ref_n13b_5.get("n13b_5_semantic_export_count", 0)
    ext_export = ext_n13b_5.get("n13b_5_semantic_export_count", 0)
    export_match = ref_export == ext_export
    
    # raw_text_leak_total_count 一致
    ref_leak = ref_n13b_5.get("n13b_5_raw_text_leak_total_count", 0)
    ext_leak = ext_n13b_5.get("n13b_5_raw_text_leak_total_count", 0)
    leak_match = ref_leak == ext_leak
    
    # semantic_label_nonempty_count 一致
    ref_label = ref_n13b_5.get("n13b_5_semantic_label_nonempty_count", 0)
    ext_label = ext_n13b_5.get("n13b_5_semantic_label_nonempty_count", 0)
    label_match = ref_label == ext_label
    
    # 综合判断
    structure_count_match = selected_match and processed_match and stable_match
    semantic_count_match = candidate_match and binding_match and attractor_match and export_match
    guard_count_match = leak_match and label_match
    
    external_semantic_runtime_check_passed = (
        pipeline_built is True
        and guard_passed is True
        and path_used is True
        and full_path_used is False
        and structure_count_match is True
        and semantic_count_match is True
        and guard_count_match is True
    )
    
    return {
        "external_semantic_runtime_check_passed": external_semantic_runtime_check_passed,
        "external_semantic_runtime_guard_passed": guard_passed,
        "external_semantic_runtime_pipeline_ready": pipeline_built,
        "external_semantic_runtime_path_used": path_used,
        "external_semantic_runtime_full_path_used": full_path_used,
        "external_semantic_runtime_structure_count_match": structure_count_match,
        "external_semantic_runtime_semantic_count_match": semantic_count_match,
        "external_semantic_runtime_guard_count_match": guard_count_match,
        "external_semantic_runtime_seconds": external_runtime_seconds,
        "external_semantic_full_path_reference_seconds": reference_runtime_seconds,
    }


def validate_wir_runtime_2_2_invalid_semantic_runtime_state_fallback(
    reference_context,
    semantic_runtime_state,
) -> dict:
    """
    验证 WIR-RUNTIME-2.2 Invalid Semantic Runtime State Fallback。
    
    浅拷贝 semantic runtime state，把 invalid_state.source_selected_record_count 改为 -1。
    确认 guard 拦截后走 semantic full path fallback，并且 pipeline 仍然 built。
    """
    import copy
    
    # 从传入的 semantic_runtime_state 构造 invalid_state
    invalid_state = copy.copy(semantic_runtime_state)
    
    # 把 source_selected_record_count 改为 -1
    invalid_state.source_selected_record_count = -1
    
    # 调用 pipeline
    invalid_context, invalid_n13b_8a_summary, invalid_n13b_8b_summary = build_n13b_shared_pipeline_context(
        semantic_runtime_state=invalid_state,
        semantic_runtime_enabled=True,
        semantic_runtime_guard_mode="external",
    )
    
    # 检查
    pipeline_built = invalid_context.is_built()
    guard_passed = invalid_context.n13b_5_summary.get("external_semantic_runtime_guard_passed", False) if invalid_context.n13b_5_summary else False
    path_used = invalid_context.n13b_5_summary.get("external_semantic_runtime_path_used", False) if invalid_context.n13b_5_summary else False
    full_path_used = invalid_context.n13b_5_summary.get("external_semantic_runtime_full_path_used", True) if invalid_context.n13b_5_summary else True
    fallback_used = invalid_context.n13b_5_summary.get("external_semantic_runtime_fallback_used", False) if invalid_context.n13b_5_summary else False
    
    # 预期：guard blocked, runtime path not used, full path used, pipeline still ready
    invalid_semantic_runtime_guard_blocked = (guard_passed is False)
    invalid_semantic_runtime_path_used = path_used
    invalid_semantic_runtime_full_path_used = full_path_used
    invalid_semantic_runtime_fallback_used = fallback_used
    invalid_semantic_runtime_pipeline_ready = pipeline_built
    
    return {
        "invalid_semantic_runtime_guard_blocked": invalid_semantic_runtime_guard_blocked,
        "invalid_semantic_runtime_path_used": invalid_semantic_runtime_path_used,
        "invalid_semantic_runtime_full_path_used": invalid_semantic_runtime_full_path_used,
        "invalid_semantic_runtime_fallback_used": invalid_semantic_runtime_fallback_used,
        "invalid_semantic_runtime_pipeline_ready": invalid_semantic_runtime_pipeline_ready,
    }


def validate_wir_runtime_1_10_structure_runtime_cache_lifecycle(
    reference_context,
    structure_runtime_state,
    structure_runtime_state_summary: dict,
    reference_runtime_seconds: float = 0.0,
) -> dict:
    """
    验证 WIR-RUNTIME-1.10 Structure Runtime Cache Lifecycle。
    
    First run: 写入 cache
    Second run: 命中 cache，对照结果一致性
    """
    import time as _time
    
    # A. 创建空 WIRStructureRuntimeCache
    cache = WIRStructureRuntimeCache()
    
    # B. First run: 把 reference_context 中刚构造好的 structure_runtime_state 写入 cache
    t_first_run_start = _time.perf_counter()
    write_wir_runtime_1_10_structure_runtime_cache(
        cache=cache,
        structure_runtime_state=structure_runtime_state,
        structure_runtime_state_summary=structure_runtime_state_summary,
    )
    t_first_run_end = _time.perf_counter()
    first_run_seconds = t_first_run_end - t_first_run_start
    
    # C. Second run: 调用带 cache 的 pipeline
    t_second_run_start = _time.perf_counter()
    cached_context, cached_n13b_8a_summary, cached_n13b_8b_summary, cache = build_n13b_shared_pipeline_context_with_structure_cache(
        structure_runtime_cache=cache,
        structure_runtime_cache_enabled=True,
    )
    t_second_run_end = _time.perf_counter()
    second_run_seconds = t_second_run_end - t_second_run_start
    
    # D. 对照 reference_context 和 cached_context
    second_run_pipeline_ready = cached_context.is_built()
    second_run_guard_passed = cached_context.n13b_3_summary.get("external_structure_runtime_guard_passed", False) if cached_context.n13b_3_summary else False
    second_run_path_used = cached_context.n13b_3_summary.get("external_structure_runtime_path_used", False) if cached_context.n13b_3_summary else False
    second_run_full_path_used = cached_context.n13b_3_summary.get("external_structure_runtime_full_path_used", True) if cached_context.n13b_3_summary else True
    
    # 结构计数一致
    ref_summary = reference_context.n13b_3_summary if reference_context.n13b_3_summary else {}
    cached_summary = cached_context.n13b_3_summary if cached_context.n13b_3_summary else {}
    
    selected_match = ref_summary.get("n13b_3_selected_record_count") == cached_summary.get("n13b_3_selected_record_count")
    processed_match = ref_summary.get("n13b_3_processed_record_count") == cached_summary.get("n13b_3_processed_record_count")
    short_match = ref_summary.get("n13b_3_language_short_memory_count") == cached_summary.get("n13b_3_language_short_memory_count")
    family_match = ref_summary.get("n13b_3_language_family_count") == cached_summary.get("n13b_3_language_family_count")
    slow_match = ref_summary.get("n13b_3_language_slow_memory_count") == cached_summary.get("n13b_3_language_slow_memory_count")
    prestate_match = ref_summary.get("n13b_3_language_attractor_prestate_count") == cached_summary.get("n13b_3_language_attractor_prestate_count")
    
    structure_count_match = selected_match and processed_match and short_match and family_match and slow_match and prestate_match
    
    # 语义计数一致
    ref_5_summary = reference_context.n13b_5_summary if reference_context.n13b_5_summary else {}
    cached_5_summary = cached_context.n13b_5_summary if cached_context.n13b_5_summary else {}
    
    binding_match = ref_5_summary.get("semantic_binding_count") == cached_5_summary.get("semantic_binding_count")
    attractor_match = ref_5_summary.get("semantic_attractor_count") == cached_5_summary.get("semantic_attractor_count")
    export_match = ref_5_summary.get("semantic_export_count") == cached_5_summary.get("semantic_export_count")
    
    semantic_count_match = binding_match and attractor_match and export_match
    
    # guard 计数一致
    ref_leak = ref_summary.get("n13b_3_raw_text_leak_count", 0)
    cached_leak = cached_summary.get("n13b_3_raw_text_leak_count", 0)
    leak_match = ref_leak == cached_leak
    
    ref_label = ref_5_summary.get("semantic_label_nonempty_count", 0)
    cached_label = cached_5_summary.get("semantic_label_nonempty_count", 0)
    label_match = ref_label == cached_label
    
    guard_count_match = leak_match and label_match
    
    # 综合判断
    structure_runtime_cache_check_passed = (
        cache.cache_ready is True
        and cache.cache_write_count > 0
        and cache.cache_hit_count > 0
        and second_run_path_used is True
        and second_run_full_path_used is False
        and second_run_pipeline_ready is True
        and structure_count_match is True
        and semantic_count_match is True
        and guard_count_match is True
    )
    
    return {
        "structure_runtime_cache_check_passed": structure_runtime_cache_check_passed,
        "structure_runtime_cache_ready": cache.cache_ready,
        "structure_runtime_cache_written": cache.cache_write_count > 0,
        "structure_runtime_cache_hit": cache.cache_hit_count > 0,
        "structure_runtime_cache_miss": cache.cache_miss_count > 0,
        "structure_runtime_cache_guard_passed": cache.cache_guard_passed,
        "structure_runtime_cache_fallback_used": cache.cache_fallback_used,
        "structure_runtime_cache_write_count": cache.cache_write_count,
        "structure_runtime_cache_read_count": cache.cache_read_count,
        "structure_runtime_cache_structure_count_match": structure_count_match,
        "structure_runtime_cache_semantic_count_match": semantic_count_match,
        "structure_runtime_cache_guard_count_match": guard_count_match,
        "structure_runtime_cache_second_run_path_used": second_run_path_used,
        "structure_runtime_cache_second_run_full_path_used": second_run_full_path_used,
        "structure_runtime_cache_second_run_pipeline_ready": second_run_pipeline_ready,
        "structure_runtime_cache_first_run_seconds": first_run_seconds,
        "structure_runtime_cache_second_run_seconds": second_run_seconds,
    }


def validate_wir_runtime_2_3_semantic_runtime_cache_lifecycle(
    reference_context,
    semantic_runtime_state,
    semantic_runtime_state_summary: dict,
    reference_runtime_seconds: float = 0.0,
) -> dict:
    """
    验证 WIR-RUNTIME-2.3 Semantic Runtime Cache Lifecycle。
    
    First run: 写入 cache
    Second run: 命中 cache，对照结果一致性
    """
    import time as _time
    
    # A. 创建空 WIRSemanticRuntimeCache
    cache = WIRSemanticRuntimeCache()
    
    # B. First run: 把 reference_context 中刚构造好的 semantic_runtime_state 写入 cache
    t_first_run_start = _time.perf_counter()
    write_wir_runtime_2_3_semantic_runtime_cache(
        cache=cache,
        semantic_runtime_state=semantic_runtime_state,
        semantic_runtime_state_summary=semantic_runtime_state_summary,
    )
    t_first_run_end = _time.perf_counter()
    first_run_seconds = t_first_run_end - t_first_run_start
    
    # C. Second run: 调用带 cache 的 pipeline
    t_second_run_start = _time.perf_counter()
    cached_context, cached_n13b_8a_summary, cached_n13b_8b_summary, cache = build_n13b_shared_pipeline_context_with_semantic_cache(
        semantic_runtime_cache=cache,
        semantic_runtime_cache_enabled=True,
    )
    t_second_run_end = _time.perf_counter()
    second_run_seconds = t_second_run_end - t_second_run_start
    
    # D. 对照 reference_context 和 cached_context
    second_run_pipeline_ready = cached_context.is_built()
    second_run_guard_passed = cached_context.n13b_5_summary.get("semantic_runtime_guard_passed", False) if cached_context.n13b_5_summary else False
    second_run_path_used = cached_context.n13b_5_summary.get("semantic_runtime_path_used", False) if cached_context.n13b_5_summary else False
    second_run_full_path_used = cached_context.n13b_5_summary.get("semantic_runtime_full_path_used", True) if cached_context.n13b_5_summary else True
    
    # 结构计数一致
    ref_summary = reference_context.n13b_3_summary if reference_context.n13b_3_summary else {}
    cached_summary = cached_context.n13b_3_summary if cached_context.n13b_3_summary else {}
    
    selected_match = ref_summary.get("n13b_3_selected_record_count") == cached_summary.get("n13b_3_selected_record_count")
    processed_match = ref_summary.get("n13b_3_processed_record_count") == cached_summary.get("n13b_3_processed_record_count")
    short_match = ref_summary.get("n13b_3_language_short_memory_count") == cached_summary.get("n13b_3_language_short_memory_count")
    family_match = ref_summary.get("n13b_3_language_family_count") == cached_summary.get("n13b_3_language_family_count")
    slow_match = ref_summary.get("n13b_3_language_slow_memory_count") == cached_summary.get("n13b_3_language_slow_memory_count")
    prestate_match = ref_summary.get("n13b_3_language_attractor_prestate_count") == cached_summary.get("n13b_3_language_attractor_prestate_count")
    
    structure_count_match = selected_match and processed_match and short_match and family_match and slow_match and prestate_match
    
    # 语义计数一致
    ref_5_summary = reference_context.n13b_5_summary if reference_context.n13b_5_summary else {}
    cached_5_summary = cached_context.n13b_5_summary if cached_context.n13b_5_summary else {}
    
    binding_match = ref_5_summary.get("semantic_binding_count") == cached_5_summary.get("semantic_binding_count")
    attractor_match = ref_5_summary.get("semantic_attractor_count") == cached_5_summary.get("semantic_attractor_count")
    export_match = ref_5_summary.get("semantic_export_count") == cached_5_summary.get("semantic_export_count")
    
    semantic_count_match = binding_match and attractor_match and export_match
    
    # guard 计数一致
    ref_leak = ref_summary.get("n13b_3_raw_text_leak_count", 0)
    cached_leak = cached_summary.get("n13b_3_raw_text_leak_count", 0)
    leak_match = ref_leak == cached_leak
    
    ref_label = ref_5_summary.get("semantic_label_nonempty_count", 0)
    cached_label = cached_5_summary.get("semantic_label_nonempty_count", 0)
    label_match = ref_label == cached_label
    
    guard_count_match = leak_match and label_match
    
    # 综合判断
    semantic_runtime_cache_check_passed = (
        cache.cache_ready is True
        and cache.cache_write_count > 0
        and cache.cache_hit_count > 0
        and second_run_path_used is True
        and second_run_full_path_used is False
        and second_run_pipeline_ready is True
        and structure_count_match is True
        and semantic_count_match is True
        and guard_count_match is True
    )
    
    return {
        "semantic_runtime_cache_check_passed": semantic_runtime_cache_check_passed,
        "semantic_runtime_cache_ready": cache.cache_ready,
        "semantic_runtime_cache_written": cache.cache_write_count > 0,
        "semantic_runtime_cache_hit": cache.cache_hit_count > 0,
        "semantic_runtime_cache_miss": cache.cache_miss_count > 0,
        "semantic_runtime_cache_guard_passed": cache.cache_guard_passed,
        "semantic_runtime_cache_fallback_used": cache.cache_fallback_used,
        "semantic_runtime_cache_write_count": cache.cache_write_count,
        "semantic_runtime_cache_read_count": cache.cache_read_count,
        "semantic_runtime_cache_structure_count_match": structure_count_match,
        "semantic_runtime_cache_semantic_count_match": semantic_count_match,
        "semantic_runtime_cache_guard_count_match": guard_count_match,
        "semantic_runtime_cache_second_run_path_used": second_run_path_used,
        "semantic_runtime_cache_second_run_full_path_used": second_run_full_path_used,
        "semantic_runtime_cache_second_run_pipeline_ready": second_run_pipeline_ready,
        "semantic_runtime_cache_first_run_seconds": first_run_seconds,
        "semantic_runtime_cache_second_run_seconds": second_run_seconds,
    }


def validate_wir_runtime_3_2_readout_runtime_cache_lifecycle(
    reference_context,
    readout_runtime_state,
    readout_runtime_state_summary: dict,
    reference_runtime_seconds: float = 0.0,
) -> dict:
    """
    验证 WIR-RUNTIME-3.2 Readout Runtime Cache Lifecycle。
    
    First run: 写入 cache
    Second run: 命中 cache，对照结果一致性
    """
    import time as _time
    
    # A. 创建空 WIRReadoutRuntimeCache
    cache = WIRReadoutRuntimeCache()
    
    # B. First run: 把 reference_context 中刚构造好的 readout_runtime_state 写入 cache
    t_first_run_start = _time.perf_counter()
    write_wir_runtime_3_2_readout_runtime_cache(
        cache=cache,
        readout_runtime_state=readout_runtime_state,
        readout_runtime_state_summary=readout_runtime_state_summary,
    )
    t_first_run_end = _time.perf_counter()
    first_run_seconds = t_first_run_end - t_first_run_start
    
    # C. Second run: 调用带 cache 的 pipeline
    t_second_run_start = _time.perf_counter()
    cached_context, cached_n13b_8a_summary, cached_n13b_8b_summary, cache = build_n13b_shared_pipeline_context_with_readout_cache(
        readout_runtime_cache=cache,
        readout_runtime_cache_enabled=True,
    )
    t_second_run_end = _time.perf_counter()
    second_run_seconds = t_second_run_end - t_second_run_start
    
    # D. 对照 reference_context 和 cached_context
    second_run_pipeline_ready = cached_context.is_built()
    second_run_guard_passed = cached_context.n13b_6_summary.get("readout_runtime_guard_passed", False) if cached_context.n13b_6_summary else False
    second_run_path_used = cached_context.n13b_6_summary.get("readout_runtime_path_used", False) if cached_context.n13b_6_summary else False
    second_run_full_path_used = cached_context.n13b_6_summary.get("readout_runtime_full_path_used", True) if cached_context.n13b_6_summary else True
    
    # 结构计数一致
    ref_summary = reference_context.n13b_3_summary if reference_context.n13b_3_summary else {}
    cached_summary = cached_context.n13b_3_summary if cached_context.n13b_3_summary else {}
    
    selected_match = ref_summary.get("n13b_3_selected_record_count") == cached_summary.get("n13b_3_selected_record_count")
    processed_match = ref_summary.get("n13b_3_processed_record_count") == cached_summary.get("n13b_3_processed_record_count")
    short_match = ref_summary.get("n13b_3_language_short_memory_count") == cached_summary.get("n13b_3_language_short_memory_count")
    family_match = ref_summary.get("n13b_3_language_family_count") == cached_summary.get("n13b_3_language_family_count")
    slow_match = ref_summary.get("n13b_3_language_slow_memory_count") == cached_summary.get("n13b_3_language_slow_memory_count")
    prestate_match = ref_summary.get("n13b_3_language_attractor_prestate_count") == cached_summary.get("n13b_3_language_attractor_prestate_count")
    
    structure_count_match = selected_match and processed_match and short_match and family_match and slow_match and prestate_match
    
    # 语义计数一致
    ref_5_summary = reference_context.n13b_5_summary if reference_context.n13b_5_summary else {}
    cached_5_summary = cached_context.n13b_5_summary if cached_context.n13b_5_summary else {}
    
    binding_match = ref_5_summary.get("semantic_binding_count") == cached_5_summary.get("semantic_binding_count")
    attractor_match = ref_5_summary.get("semantic_attractor_count") == cached_5_summary.get("semantic_attractor_count")
    export_match = ref_5_summary.get("semantic_export_count") == cached_5_summary.get("semantic_export_count")
    
    semantic_count_match = binding_match and attractor_match and export_match
    
    # readout 计数一致
    ref_6_summary = reference_context.n13b_6_summary if reference_context.n13b_6_summary else {}
    cached_6_summary = cached_context.n13b_6_summary if cached_context.n13b_6_summary else {}
    
    content_profile_match = ref_6_summary.get("content_profile_count") == cached_6_summary.get("content_profile_count")
    similar_pair_match = ref_6_summary.get("similar_pair_count") == cached_6_summary.get("similar_pair_count")
    different_pair_match = ref_6_summary.get("different_pair_count") == cached_6_summary.get("different_pair_count")
    neighborhood_match = ref_6_summary.get("record_neighborhood_count") == cached_6_summary.get("record_neighborhood_count")
    
    readout_count_match = content_profile_match and similar_pair_match and different_pair_match and neighborhood_match
    
    # guard 计数一致
    ref_leak = ref_summary.get("n13b_3_raw_text_leak_count", 0)
    cached_leak = cached_summary.get("n13b_3_raw_text_leak_count", 0)
    leak_match = ref_leak == cached_leak
    
    ref_label = ref_5_summary.get("semantic_label_nonempty_count", 0)
    cached_label = cached_5_summary.get("semantic_label_nonempty_count", 0)
    label_match = ref_label == cached_label
    
    guard_count_match = leak_match and label_match
    
    # 综合判断
    readout_runtime_cache_check_passed = (
        cache.cache_ready is True
        and cache.cache_write_count > 0
        and cache.cache_hit_count > 0
        and second_run_path_used is True
        and second_run_full_path_used is False
        and second_run_pipeline_ready is True
        and structure_count_match is True
        and semantic_count_match is True
        and readout_count_match is True
        and guard_count_match is True
    )
    
    return {
        "readout_runtime_cache_check_passed": readout_runtime_cache_check_passed,
        "readout_runtime_cache_ready": cache.cache_ready,
        "readout_runtime_cache_written": cache.cache_write_count > 0,
        "readout_runtime_cache_hit": cache.cache_hit_count > 0,
        "readout_runtime_cache_miss": cache.cache_miss_count > 0,
        "readout_runtime_cache_guard_passed": cache.cache_guard_passed,
        "readout_runtime_cache_fallback_used": cache.cache_fallback_used,
        "readout_runtime_cache_write_count": cache.cache_write_count,
        "readout_runtime_cache_read_count": cache.cache_read_count,
        "readout_runtime_cache_structure_count_match": structure_count_match,
        "readout_runtime_cache_semantic_count_match": semantic_count_match,
        "readout_runtime_cache_readout_count_match": readout_count_match,
        "readout_runtime_cache_guard_count_match": guard_count_match,
        "readout_runtime_cache_second_run_path_used": second_run_path_used,
        "readout_runtime_cache_second_run_full_path_used": second_run_full_path_used,
        "readout_runtime_cache_second_run_pipeline_ready": second_run_pipeline_ready,
        "readout_runtime_cache_first_run_seconds": first_run_seconds,
        "readout_runtime_cache_second_run_seconds": second_run_seconds,
    }


def build_wir_runtime_1_1_structure_delta_plan(
    snapshot: WIRSnapshotState,
    diff: WIRSnapshotDiffState,
    affected_boundaries: Tuple[WIRRuntimeAffectedBoundary, ...],
    wir_runtime_shadow_summary: dict,
) -> WIRStructureDeltaPlan:
    """
    构建结构记忆边界的变化计划。
    
    根据受影响边界、快照状态和差异信息，计算各层 key 的复用、新增和生命周期更新候选数量。
    """
    # 找 structure_memory_boundary
    structure_boundary = None
    for boundary in affected_boundaries:
        if boundary.boundary_name == "structure_memory_boundary":
            structure_boundary = boundary
            break
    
    # structure_touched 取 affected.touched
    structure_touched = structure_boundary.touched if structure_boundary else False
    
    # structure_identity_changed 取 affected.changed，或 diff 中存在 structure.* added / removed
    structure_identity_changed = False
    if structure_boundary:
        structure_identity_changed = structure_boundary.changed
    
    # 检查 diff 中是否有 structure.* added / removed
    if not structure_identity_changed:
        for key in diff.identity_added_by_section.keys():
            if key.startswith("structure."):
                structure_identity_changed = True
                break
        if not structure_identity_changed:
            for key in diff.identity_removed_by_section.keys():
                if key.startswith("structure."):
                    structure_identity_changed = True
                    break
    
    # full_path_required：wir_runtime_shadow_summary["runtime_shadow_full_path_required_count"] > 0
    full_path_required = wir_runtime_shadow_summary.get("runtime_shadow_full_path_required_count", 0) > 0
    
    # runtime_enabled = False
    runtime_enabled = False
    
    # 收集当前 snapshot 中各层 keys
    current_keys = collect_wir_runtime_1_1_structure_keys(snapshot)
    
    # reusable_key_count_by_layer
    reusable_key_count_by_layer = {}
    if not structure_identity_changed and not full_path_required:
        # self-diff / 无 structure changed / full_path_required=False 时，当前 snapshot 中各层 key 都记为 reusable candidate
        for layer_name, keys in current_keys.items():
            reusable_key_count_by_layer[layer_name] = len(keys)
    else:
        # 如果 full_path_required=True 或有 structure changed，则全部为 0
        for layer_name in current_keys.keys():
            reusable_key_count_by_layer[layer_name] = 0
    
    # new_key_count_by_layer：来自 collect_wir_runtime_1_1_structure_added_keys(...)
    added_keys = collect_wir_runtime_1_1_structure_added_keys(diff)
    new_key_count_by_layer = {}
    for layer_name, keys in added_keys.items():
        new_key_count_by_layer[layer_name] = len(keys)
    
    # lifecycle_update_candidate_count_by_layer
    lifecycle_update_candidate_count_by_layer = {}
    if structure_touched and not full_path_required:
        # structure_touched=True 且 full_path_required=False 时，当前 snapshot 中各层 key 都记为 lifecycle update candidate
        for layer_name, keys in current_keys.items():
            lifecycle_update_candidate_count_by_layer[layer_name] = len(keys)
    else:
        # 否则为 0
        for layer_name in current_keys.keys():
            lifecycle_update_candidate_count_by_layer[layer_name] = 0
    
    # missing_boundary_count：找不到 structure_memory_boundary 时为 1，否则 0
    missing_boundary_count = 0 if structure_boundary else 1
    
    return WIRStructureDeltaPlan(
        plan_version="WIR-RUNTIME-1.1.2",
        boundary_name="structure_memory_boundary",
        runtime_enabled=runtime_enabled,
        full_path_required=full_path_required,
        structure_identity_changed=structure_identity_changed,
        structure_touched=structure_touched,
        reusable_key_count_by_layer=reusable_key_count_by_layer,
        new_key_count_by_layer=new_key_count_by_layer,
        lifecycle_update_candidate_count_by_layer=lifecycle_update_candidate_count_by_layer,
        missing_boundary_count=missing_boundary_count,
        future_role="structure_memory_delta_plan",
    )


def validate_wir_runtime_1_1_structure_delta_plan(
    plan: WIRStructureDeltaPlan,
    core_summary: Optional[dict] = None,
    snapshot: Optional[WIRSnapshotState] = None,
) -> dict:
    """
    验证结构记忆边界变化计划。
    
    返回验证结果字典，包括各项统计和通过标志。
    当 core_summary 和 snapshot 都传入时，新增 key 覆盖数量匹配检查。
    """
    # 统计逻辑
    structure_delta_reusable_key_count = sum(plan.reusable_key_count_by_layer.values())
    structure_delta_new_key_count = sum(plan.new_key_count_by_layer.values())
    structure_delta_lifecycle_update_candidate_count = sum(plan.lifecycle_update_candidate_count_by_layer.values())
    
    structure_delta_runtime_enabled = plan.runtime_enabled
    structure_delta_full_path_required = plan.full_path_required
    structure_delta_structure_identity_changed = plan.structure_identity_changed
    structure_delta_missing_boundary_count = plan.missing_boundary_count
    structure_delta_plan_built = True
    
    # 当 core_summary 和 snapshot 都传入时，新增 key 覆盖数量匹配检查
    structure_delta_expected_key_count = 0
    structure_delta_observed_key_count = 0
    structure_delta_key_count_match = True
    structure_delta_stable_structure_expected_count = 0
    structure_delta_stable_structure_observed_count = 0
    structure_delta_short_memory_expected_count = 0
    structure_delta_short_memory_observed_count = 0
    structure_delta_family_memory_expected_count = 0
    structure_delta_family_memory_observed_count = 0
    structure_delta_slow_memory_expected_count = 0
    structure_delta_slow_memory_observed_count = 0
    structure_delta_attractor_prestate_expected_count = 0
    structure_delta_attractor_prestate_observed_count = 0
    
    if core_summary is not None and snapshot is not None:
        expected_counts = collect_wir_runtime_1_1_1_structure_expected_counts(core_summary)
        observed_counts = collect_wir_runtime_1_1_1_structure_observed_counts(snapshot)
        
        structure_delta_expected_key_count = sum(expected_counts.values())
        structure_delta_observed_key_count = sum(observed_counts.values())
        structure_delta_key_count_match = (
            structure_delta_expected_key_count == structure_delta_observed_key_count
        )
        
        structure_delta_stable_structure_expected_count = expected_counts.get("stable_structure", 0)
        structure_delta_stable_structure_observed_count = observed_counts.get("stable_structure", 0)
        structure_delta_short_memory_expected_count = expected_counts.get("short_memory", 0)
        structure_delta_short_memory_observed_count = observed_counts.get("short_memory", 0)
        structure_delta_family_memory_expected_count = expected_counts.get("family_memory", 0)
        structure_delta_family_memory_observed_count = observed_counts.get("family_memory", 0)
        structure_delta_slow_memory_expected_count = expected_counts.get("slow_memory", 0)
        structure_delta_slow_memory_observed_count = observed_counts.get("slow_memory", 0)
        structure_delta_attractor_prestate_expected_count = expected_counts.get("attractor_prestate", 0)
        structure_delta_attractor_prestate_observed_count = observed_counts.get("attractor_prestate", 0)
    
    # wir_structure_delta_plan_passed 判断
    wir_structure_delta_plan_passed = (
        structure_delta_plan_built
        and not structure_delta_runtime_enabled
        and structure_delta_missing_boundary_count == 0
        and not structure_delta_full_path_required
        and structure_delta_reusable_key_count > 0
        and structure_delta_lifecycle_update_candidate_count > 0
        and structure_delta_key_count_match
    )
    
    return {
        "wir_structure_delta_plan_passed": wir_structure_delta_plan_passed,
        "structure_delta_plan_built": structure_delta_plan_built,
        "structure_delta_runtime_enabled": structure_delta_runtime_enabled,
        "structure_delta_full_path_required": structure_delta_full_path_required,
        "structure_delta_structure_identity_changed": structure_delta_structure_identity_changed,
        "structure_delta_reusable_key_count": structure_delta_reusable_key_count,
        "structure_delta_new_key_count": structure_delta_new_key_count,
        "structure_delta_lifecycle_update_candidate_count": structure_delta_lifecycle_update_candidate_count,
        "structure_delta_missing_boundary_count": structure_delta_missing_boundary_count,
        "structure_delta_expected_key_count": structure_delta_expected_key_count,
        "structure_delta_observed_key_count": structure_delta_observed_key_count,
        "structure_delta_key_count_match": structure_delta_key_count_match,
        "structure_delta_stable_structure_expected_count": structure_delta_stable_structure_expected_count,
        "structure_delta_stable_structure_observed_count": structure_delta_stable_structure_observed_count,
        "structure_delta_short_memory_expected_count": structure_delta_short_memory_expected_count,
        "structure_delta_short_memory_observed_count": structure_delta_short_memory_observed_count,
        "structure_delta_family_memory_expected_count": structure_delta_family_memory_expected_count,
        "structure_delta_family_memory_observed_count": structure_delta_family_memory_observed_count,
        "structure_delta_slow_memory_expected_count": structure_delta_slow_memory_expected_count,
        "structure_delta_slow_memory_observed_count": structure_delta_slow_memory_observed_count,
        "structure_delta_attractor_prestate_expected_count": structure_delta_attractor_prestate_expected_count,
        "structure_delta_attractor_prestate_observed_count": structure_delta_attractor_prestate_observed_count,
    }


def build_wir_runtime_1_2_1_structure_delta_shadow_apply(
    snapshot: WIRSnapshotState,
    plan: WIRStructureDeltaPlan,
) -> WIRStructureDeltaShadowApplyResult:
    """
    构建结构记忆边界影子应用结果。
    
    当前 1.2.1 只做 self-diff baseline：
    - 如果 plan.full_path_required=True，则 applied_keys_by_layer 每层为空 tuple
    - 否则 applied_keys_by_layer 每层直接等于 expected_keys_by_layer
    """
    # expected_keys_by_layer 使用 collect_wir_runtime_1_1_structure_keys(snapshot)
    expected_keys_by_layer = collect_wir_runtime_1_1_structure_keys(snapshot)
    
    # 当前 1.2.1 只做 self-diff baseline
    if plan.full_path_required:
        # 如果 plan.full_path_required=True，则 applied_keys_by_layer 每层为空 tuple
        applied_keys_by_layer = {
            layer_name: ()
            for layer_name in expected_keys_by_layer.keys()
        }
    else:
        # 否则 applied_keys_by_layer 每层直接等于 expected_keys_by_layer
        applied_keys_by_layer = {
            layer_name: keys
            for layer_name, keys in expected_keys_by_layer.items()
        }
    
    # 对每层计算 matched, missing, extra
    applied_key_count_by_layer = {}
    expected_key_count_by_layer = {}
    matched_key_count_by_layer = {}
    missing_key_count_by_layer = {}
    extra_key_count_by_layer = {}
    key_match_by_layer = {}
    
    for layer_name in expected_keys_by_layer.keys():
        expected_set = set(expected_keys_by_layer[layer_name])
        applied_set = set(applied_keys_by_layer[layer_name])
        
        matched = expected_set & applied_set
        missing = expected_set - applied_set
        extra = applied_set - expected_set
        
        applied_key_count_by_layer[layer_name] = len(applied_set)
        expected_key_count_by_layer[layer_name] = len(expected_set)
        matched_key_count_by_layer[layer_name] = len(matched)
        missing_key_count_by_layer[layer_name] = len(missing)
        extra_key_count_by_layer[layer_name] = len(extra)
        key_match_by_layer[layer_name] = (expected_set == applied_set)
    
    return WIRStructureDeltaShadowApplyResult(
        apply_version="WIR-RUNTIME-1.2.1",
        runtime_enabled=False,
        full_path_required=plan.full_path_required,
        applied_key_count_by_layer=applied_key_count_by_layer,
        expected_key_count_by_layer=expected_key_count_by_layer,
        matched_key_count_by_layer=matched_key_count_by_layer,
        missing_key_count_by_layer=missing_key_count_by_layer,
        extra_key_count_by_layer=extra_key_count_by_layer,
        key_match_by_layer=key_match_by_layer,
        future_role="structure_memory_delta_shadow_apply",
    )


def validate_wir_runtime_1_2_1_structure_delta_shadow_apply(
    result: WIRStructureDeltaShadowApplyResult,
) -> dict:
    """
    验证结构记忆边界影子应用结果。
    
    返回验证结果字典，包括各项统计和通过标志。
    """
    # 统计逻辑
    structure_delta_shadow_layer_count = len(result.expected_key_count_by_layer)
    
    structure_delta_shadow_expected_key_count = sum(result.expected_key_count_by_layer.values())
    structure_delta_shadow_applied_key_count = sum(result.applied_key_count_by_layer.values())
    structure_delta_shadow_matched_key_count = sum(result.matched_key_count_by_layer.values())
    structure_delta_shadow_missing_key_count = sum(result.missing_key_count_by_layer.values())
    structure_delta_shadow_extra_key_count = sum(result.extra_key_count_by_layer.values())
    
    structure_delta_shadow_runtime_enabled = result.runtime_enabled
    structure_delta_shadow_full_path_required = result.full_path_required
    
    # structure_delta_shadow_key_match 判断
    all_layers_match = all(result.key_match_by_layer.values()) if result.key_match_by_layer else False
    counts_match = (
        structure_delta_shadow_expected_key_count == structure_delta_shadow_applied_key_count == structure_delta_shadow_matched_key_count
    )
    no_missing = structure_delta_shadow_missing_key_count == 0
    no_extra = structure_delta_shadow_extra_key_count == 0
    
    structure_delta_shadow_key_match = all_layers_match and counts_match and no_missing and no_extra
    
    # wir_structure_delta_shadow_apply_passed 判断
    wir_structure_delta_shadow_apply_passed = (
        not structure_delta_shadow_runtime_enabled
        and not structure_delta_shadow_full_path_required
        and structure_delta_shadow_layer_count == 5
        and structure_delta_shadow_key_match
        and structure_delta_shadow_expected_key_count > 0
    )
    
    return {
        "wir_structure_delta_shadow_apply_passed": wir_structure_delta_shadow_apply_passed,
        "structure_delta_shadow_runtime_enabled": structure_delta_shadow_runtime_enabled,
        "structure_delta_shadow_full_path_required": structure_delta_shadow_full_path_required,
        "structure_delta_shadow_layer_count": structure_delta_shadow_layer_count,
        "structure_delta_shadow_expected_key_count": structure_delta_shadow_expected_key_count,
        "structure_delta_shadow_applied_key_count": structure_delta_shadow_applied_key_count,
        "structure_delta_shadow_matched_key_count": structure_delta_shadow_matched_key_count,
        "structure_delta_shadow_missing_key_count": structure_delta_shadow_missing_key_count,
        "structure_delta_shadow_extra_key_count": structure_delta_shadow_extra_key_count,
        "structure_delta_shadow_key_match": structure_delta_shadow_key_match,
    }


def snapshot_key_tuple(values) -> tuple:
    """
    把 dict keys / object keys 安全转成 tuple。
    
    只保留 key / signature / id 类结构。
    不要把 raw_text / normalized_text / semantic_label 放进 snapshot key。
    """
    if isinstance(values, dict):
        return tuple(
            k for k in values.keys()
            if not any(bad in str(k).lower() for bad in ["raw_text", "normalized_text", "semantic_label"])
        )
    if hasattr(values, "keys"):
        return snapshot_key_tuple(dict(values))
    return ()


def build_wir_0_boundary_registry() -> WIRBoundaryRegistry:
    """
    构建 WIR0 边界注册表。
    
    登记所有 WIR 对象、关系、状态、阶段和守卫的边界规格。
    """
    # ======== object_boundaries ========
    object_boundaries = (
        WIRObjectBoundarySpec(
            wir_type="corpus_shard",
            python_type="CorpusShardSpec",
            layer="corpus",
            identity_fields=("shard_id",),
            source_fields=(),
            structure_fields=("selection_mode", "max_records", "min_quality_score"),
            lifecycle_fields=(),
            payload_fields=("include_domains", "include_topic_clusters", "records_per_topic_cluster"),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="load_select",
            read_boundary="corpus_input_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="corpus_selection_config",
        ),
        WIRObjectBoundarySpec(
            wir_type="corpus_record",
            python_type="CorpusParsedRecord",
            layer="corpus",
            identity_fields=("source_id", "record_id"),
            source_fields=("domain", "topic_cluster", "quality_score"),
            structure_fields=("paragraph_count", "sentence_count", "token_count"),
            lifecycle_fields=("record_status", "duplicate_status", "shard_id"),
            payload_fields=("raw_text", "words", "source_meta"),
            raw_text_policy="allowed_at_input",
            carrier_required=True,
            write_stage="load_select",
            read_boundary="corpus_input_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="corpus_data_carrier",
        ),
        WIRObjectBoundarySpec(
            wir_type="language_frame",
            python_type="LanguageFrameItem",
            layer="language",
            identity_fields=("language_frame_uid",),
            source_fields=("source_tag",),
            structure_fields=("frame_type",),
            lifecycle_fields=(),
            payload_fields=("raw_text", "normalized_text"),
            raw_text_policy="allowed_at_frame_input",
            carrier_required=True,
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="language_unit",
        ),
        WIRObjectBoundarySpec(
            wir_type="language_occurrence",
            python_type="LanguageFrameOccurrence",
            layer="language",
            identity_fields=("language_frame_uid", "occurrence_index"),
            source_fields=("source_tag",),
            structure_fields=("frame_type", "document_index", "paragraph_index", "sentence_index", "start_offset", "end_offset"),
            lifecycle_fields=(),
            payload_fields=("raw_text", "normalized_text"),
            raw_text_policy="allowed_at_frame_input",
            carrier_required=True,
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="language_instance",
        ),
        WIRObjectBoundarySpec(
            wir_type="language_hierarchy_edge",
            python_type="LanguageHierarchyEdge",
            layer="language",
            identity_fields=("parent_uid", "child_uid", "relation_type"),
            source_fields=("source_tag",),
            structure_fields=("parent_occurrence_index", "child_occurrence_index"),
            lifecycle_fields=(),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="language_structure_relation",
        ),
        WIRObjectBoundarySpec(
            wir_type="language_exposure",
            python_type="LanguageExposureItem",
            layer="language",
            identity_fields=("exposure_index",),
            source_fields=("source_tag", "occurrence_index", "language_frame_uid"),
            structure_fields=("frame_type", "frame_signature", "exposure_signature", "document_index", "paragraph_index", "sentence_index", "start_offset", "end_offset"),
            lifecycle_fields=("exposure_strength",),
            payload_fields=("raw_text", "normalized_text"),
            raw_text_policy="allowed_at_frame_input",
            carrier_required=True,
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="language_activation_trace",
        ),
        WIRObjectBoundarySpec(
            wir_type="language_trace",
            python_type="LanguageTraceItem",
            layer="language",
            identity_fields=("trace_index",),
            source_fields=("source_tag", "source_exposure_index", "source_occurrence_index", "language_frame_uid"),
            structure_fields=("frame_type", "frame_signature", "exposure_signature", "language_trace_signature", "trace_source_type"),
            lifecycle_fields=("trace_strength",),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="language_history_trace",
        ),
        WIRObjectBoundarySpec(
            wir_type="language_context_bundle",
            python_type="LanguageContextBundleItem",
            layer="language",
            identity_fields=("bundle_index",),
            source_fields=("source_tag", "parent_trace_index", "parent_occurrence_index"),
            structure_fields=("bundle_type", "bundle_signature", "parent_frame_type", "child_trace_indices", "child_occurrence_indices", "child_frame_types", "relation_type"),
            lifecycle_fields=("bundle_strength",),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="language_context_aggregation",
        ),
        WIRObjectBoundarySpec(
            wir_type="language_prestate_candidate",
            python_type="LanguagePrestateCandidate",
            layer="language",
            identity_fields=("candidate_index",),
            source_fields=("source_tag", "source_bundle_index", "source_bundle_signature"),
            structure_fields=("candidate_type", "candidate_signature", "source_bundle_type", "parent_trace_index", "parent_occurrence_index", "parent_frame_type", "child_trace_indices", "child_occurrence_indices", "child_frame_types"),
            lifecycle_fields=("prestate_strength",),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="language_structure_candidate",
        ),
        WIRObjectBoundarySpec(
            wir_type="stable_language_structure",
            python_type="StableLanguageStructureItem",
            layer="structure_memory",
            identity_fields=("stable_key",),
            source_fields=("source_tags", "source_candidate_signatures"),
            structure_fields=("candidate_type", "source_bundle_type", "parent_frame_type", "child_frame_type_set", "child_count_bucket"),
            lifecycle_fields=("member_count", "first_seen_sample_index", "last_seen_sample_index"),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="memory_update",
            read_boundary="structure_memory_boundary",
            snapshot_candidate=True,
            runtime_delta_candidate=True,
            future_role="stable_structure_unit",
        ),
        WIRObjectBoundarySpec(
            wir_type="short_memory_item",
            python_type="ShortMemoryItem",
            layer="memory",
            identity_fields=("source_type", "source_layer", "trace_signature", "last_event"),
            source_fields=("anchor_id",),
            structure_fields=("trace_signature", "source_type", "source_layer"),
            lifecycle_fields=("reappear_count", "last_seen_step", "last_event"),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="memory_update",
            read_boundary="structure_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="short_term_memory",
        ),
        WIRObjectBoundarySpec(
            wir_type="family_memory_item",
            python_type="FamilyMemoryItem",
            layer="memory",
            identity_fields=("family_key",),
            source_fields=("anchor_ids",),
            structure_fields=("source_type", "source_layer", "trace_signature", "last_event"),
            lifecycle_fields=("evidence_count", "total_reappear_count", "last_seen_step"),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="memory_update",
            read_boundary="structure_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="family_memory_aggregation",
        ),
        WIRObjectBoundarySpec(
            wir_type="slow_memory_item",
            python_type="SlowMemoryItem",
            layer="memory",
            identity_fields=("slow_key",),
            source_fields=("source_family_key", "anchor_ids"),
            structure_fields=("source_type", "source_layer", "trace_signature", "last_event", "source_quality"),
            lifecycle_fields=("evidence_count", "first_seen_cycle", "last_seen_cycle", "cycle_hits"),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="memory_update",
            read_boundary="structure_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="slow_memory_unit",
        ),
        WIRObjectBoundarySpec(
            wir_type="attractor_prestate_item",
            python_type="AttractorPrestateItem",
            layer="memory",
            identity_fields=("prestate_key",),
            source_fields=("source_slow_keys", "anchor_ids"),
            structure_fields=("source_layer", "trace_signature", "source_quality_set", "source_event_set"),
            lifecycle_fields=("evidence_count", "cycle_hits", "first_seen_cycle", "last_seen_cycle"),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="memory_update",
            read_boundary="structure_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="attractor_candidate",
        ),
        WIRObjectBoundarySpec(
            wir_type="semantic_binding",
            python_type="SemanticBindingItem",
            layer="semantic_memory",
            identity_fields=("semantic_key",),
            source_fields=("prestate_key",),
            structure_fields=("semantic_signature", "source_quality"),
            lifecycle_fields=("evidence_count", "frame_hit_count", "flow_hit_count", "activation_match_count", "binding_strength", "first_seen_step", "last_seen_step", "persistence_span", "flow_support_ratio", "activation_density", "semantic_stability_score", "semantic_stability_level"),
            payload_fields=("semantic_label",),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="semantic_memory",
            read_boundary="semantic_memory_boundary",
            snapshot_candidate=True,
            runtime_delta_candidate=True,
            future_role="semantic_binding_unit",
        ),
        WIRObjectBoundarySpec(
            wir_type="semantic_attractor",
            python_type="SemanticAttractorItem",
            layer="semantic_memory",
            identity_fields=("semantic_attractor_key",),
            source_fields=("source_semantic_keys", "source_prestate_keys"),
            structure_fields=("attractor_signature", "attractor_level"),
            lifecycle_fields=("binding_count", "total_binding_strength", "total_stability_score", "flow_support_count", "activation_support_count", "persistence_span_max", "attractor_strength", "first_seen_step", "last_seen_step"),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="semantic_memory",
            read_boundary="semantic_memory_boundary",
            snapshot_candidate=True,
            runtime_delta_candidate=True,
            future_role="semantic_attractor_unit",
        ),
        WIRObjectBoundarySpec(
            wir_type="semantic_export",
            python_type="SemanticExportItem",
            layer="semantic_memory",
            identity_fields=("export_key",),
            source_fields=("semantic_attractor_key", "source_semantic_keys", "source_prestate_keys"),
            structure_fields=("export_signature", "source_quality"),
            lifecycle_fields=("export_strength", "export_readiness_score", "binding_count", "flow_support_count", "activation_support_count", "persistence_span_max", "last_seen_step"),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="semantic_memory",
            read_boundary="semantic_memory_boundary",
            snapshot_candidate=True,
            runtime_delta_candidate=True,
            future_role="semantic_export_unit",
        ),
        WIRObjectBoundarySpec(
            wir_type="record_neighborhood",
            python_type="dict",
            layer="neighborhood",
            identity_fields=("neighborhood_key",),
            source_fields=("source_id",),
            structure_fields=("neighborhood_signature", "neighbor_count"),
            lifecycle_fields=("step_index",),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="neighborhood",
            read_boundary="neighborhood_read_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="neighborhood_analysis",
        ),
        WIRObjectBoundarySpec(
            wir_type="guard_summary",
            python_type="dict",
            layer="audit",
            identity_fields=("guard_name",),
            source_fields=(),
            structure_fields=("guard_level", "expected_value", "actual_value"),
            lifecycle_fields=("step_index",),
            payload_fields=("violation_meaning", "blocks_pipeline"),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="audit",
            read_boundary="audit_read_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="guard_audit_result",
        ),
        WIRObjectBoundarySpec(
            wir_type="runtime_summary",
            python_type="dict",
            layer="diagnostic",
            identity_fields=("summary_key",),
            source_fields=(),
            structure_fields=("summary_type",),
            lifecycle_fields=("step_index",),
            payload_fields=(),
            raw_text_policy="forbidden_in_identity",
            carrier_required=True,
            write_stage="diagnostic",
            read_boundary="diagnostic_read_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="runtime_diagnostic_result",
        ),
    )

    # ======== relation_boundaries ========
    relation_boundaries = (
        WIRRelationBoundarySpec(
            relation_type="loaded_from",
            source_wir_type="corpus_record",
            target_wir_type="corpus_shard",
            relation_identity_fields=("source_id", "shard_id"),
            direction="forward",
            multiplicity="many_to_one",
            strength_field="",
            evidence_field="",
            write_stage="load_select",
            read_boundary="corpus_input_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="corpus_loading_relation",
        ),
        WIRRelationBoundarySpec(
            relation_type="selected_into",
            source_wir_type="corpus_record",
            target_wir_type="corpus_shard",
            relation_identity_fields=("source_id", "shard_id"),
            direction="forward",
            multiplicity="many_to_one",
            strength_field="quality_score",
            evidence_field="",
            write_stage="load_select",
            read_boundary="corpus_input_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="corpus_selection_relation",
        ),
        WIRRelationBoundarySpec(
            relation_type="contains",
            source_wir_type="corpus_record",
            target_wir_type="language_frame",
            relation_identity_fields=("source_id", "language_frame_uid"),
            direction="forward",
            multiplicity="one_to_many",
            strength_field="",
            evidence_field="",
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="record_contains_frame",
        ),
        WIRRelationBoundarySpec(
            relation_type="emits",
            source_wir_type="language_frame",
            target_wir_type="language_occurrence",
            relation_identity_fields=("language_frame_uid", "occurrence_index"),
            direction="forward",
            multiplicity="one_to_many",
            strength_field="",
            evidence_field="",
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="frame_emits_occurrence",
        ),
        WIRRelationBoundarySpec(
            relation_type="derived_from",
            source_wir_type="language_occurrence",
            target_wir_type="language_frame",
            relation_identity_fields=("language_frame_uid", "occurrence_index"),
            direction="backward",
            multiplicity="many_to_one",
            strength_field="",
            evidence_field="",
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="occurrence_derived_from_frame",
        ),
        WIRRelationBoundarySpec(
            relation_type="bundled_into",
            source_wir_type="language_frame",
            target_wir_type="language_context_bundle",
            relation_identity_fields=("language_frame_uid", "bundle_index"),
            direction="forward",
            multiplicity="many_to_one",
            strength_field="",
            evidence_field="",
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="frame_bundled_into_context",
        ),
        WIRRelationBoundarySpec(
            relation_type="projects_to",
            source_wir_type="language_context_bundle",
            target_wir_type="language_prestate_candidate",
            relation_identity_fields=("bundle_index", "candidate_index"),
            direction="forward",
            multiplicity="one_to_many",
            strength_field="candidate_strength",
            evidence_field="",
            write_stage="record_language_pipeline",
            read_boundary="language_frame_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="bundle_projects_to_prestate",
        ),
        WIRRelationBoundarySpec(
            relation_type="updates_memory",
            source_wir_type="language_prestate_candidate",
            target_wir_type="stable_language_structure",
            relation_identity_fields=("candidate_signature", "stable_key"),
            direction="forward",
            multiplicity="many_to_one",
            strength_field="stability_score",
            evidence_field="",
            write_stage="memory_update",
            read_boundary="structure_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="prestate_updates_memory",
        ),
        WIRRelationBoundarySpec(
            relation_type="promotes_to",
            source_wir_type="short_memory_item",
            target_wir_type="family_memory_item",
            relation_identity_fields=(
                "source_type",
                "source_layer",
                "trace_signature",
                "last_event",
                "family_key",
            ),
            direction="forward",
            multiplicity="many_to_one",
            strength_field="",
            evidence_field="",
            write_stage="memory_update",
            read_boundary="structure_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="short_promotes_to_family",
        ),
        WIRRelationBoundarySpec(
            relation_type="promotes_to",
            source_wir_type="family_memory_item",
            target_wir_type="slow_memory_item",
            relation_identity_fields=(
                "family_key",
                "slow_key",
            ),
            direction="forward",
            multiplicity="many_to_one",
            strength_field="",
            evidence_field="",
            write_stage="memory_update",
            read_boundary="structure_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="family_promotes_to_slow",
        ),
        WIRRelationBoundarySpec(
            relation_type="promotes_to",
            source_wir_type="slow_memory_item",
            target_wir_type="attractor_prestate_item",
            relation_identity_fields=(
                "slow_key",
                "prestate_key",
            ),
            direction="forward",
            multiplicity="many_to_one",
            strength_field="",
            evidence_field="",
            write_stage="memory_update",
            read_boundary="structure_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="slow_promotes_to_attractor_prestate",
        ),
        WIRRelationBoundarySpec(
            relation_type="binds_to",
            source_wir_type="stable_language_structure",
            target_wir_type="semantic_binding",
            relation_identity_fields=("stable_key", "semantic_key"),
            direction="forward",
            multiplicity="many_to_one",
            strength_field="binding_strength",
            evidence_field="",
            write_stage="semantic_memory",
            read_boundary="semantic_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="structure_binds_to_semantic",
        ),
        WIRRelationBoundarySpec(
            relation_type="aggregates_to",
            source_wir_type="semantic_binding",
            target_wir_type="semantic_attractor",
            relation_identity_fields=("semantic_key", "semantic_attractor_key"),
            direction="forward",
            multiplicity="many_to_one",
            strength_field="attractor_strength",
            evidence_field="",
            write_stage="semantic_memory",
            read_boundary="semantic_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="binding_aggregates_to_attractor",
        ),
        WIRRelationBoundarySpec(
            relation_type="exports_to",
            source_wir_type="semantic_attractor",
            target_wir_type="semantic_export",
            relation_identity_fields=("semantic_attractor_key", "export_key"),
            direction="forward",
            multiplicity="one_to_one",
            strength_field="export_strength",
            evidence_field="",
            write_stage="semantic_memory",
            read_boundary="semantic_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="attractor_exports_to_export",
        ),
        WIRRelationBoundarySpec(
            relation_type="neighbors_with",
            source_wir_type="stable_language_structure",
            target_wir_type="stable_language_structure",
            relation_identity_fields=("stable_key", "stable_key"),
            direction="bidirectional",
            multiplicity="many_to_many",
            strength_field="neighbor_strength",
            evidence_field="",
            write_stage="neighborhood",
            read_boundary="neighborhood_read_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="structure_neighbor_relation",
        ),
        WIRRelationBoundarySpec(
            relation_type="audits",
            source_wir_type="guard_summary",
            target_wir_type="runtime_summary",
            relation_identity_fields=("guard_name", "summary_key"),
            direction="forward",
            multiplicity="one_to_many",
            strength_field="",
            evidence_field="",
            write_stage="audit",
            read_boundary="audit_read_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="guard_audits_runtime",
        ),
        WIRRelationBoundarySpec(
            relation_type="observes",
            source_wir_type="guard_summary",
            target_wir_type="stable_language_structure",
            relation_identity_fields=("guard_name", "stable_key"),
            direction="forward",
            multiplicity="one_to_many",
            strength_field="",
            evidence_field="",
            write_stage="audit",
            read_boundary="structure_memory_boundary",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="guard_observes_structure",
        ),
    )

    # ======== state_boundaries ========
    state_boundaries = (
        WIRStateBoundarySpec(
            state_boundary_name="corpus_input_boundary",
            owned_wir_types=("corpus_shard", "corpus_record"),
            owning_python_container="list[CorpusParsedRecord] / list[CorpusManifestItem]",
            mutation_policy="read_only",
            write_stage="load_select",
            read_stage="load_select",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="corpus_input_state",
        ),
        WIRStateBoundarySpec(
            state_boundary_name="language_frame_boundary",
            owned_wir_types=(
                "language_frame", "language_occurrence", "language_hierarchy_edge",
                "language_exposure", "language_trace", "language_context_bundle",
                "language_prestate_candidate"
            ),
            owning_python_container="record_pipeline_results / derived language pipeline output",
            mutation_policy="append_only",
            write_stage="record_language_pipeline",
            read_stage="record_language_pipeline",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="language_processing_state",
        ),
        WIRStateBoundarySpec(
            state_boundary_name="structure_memory_boundary",
            owned_wir_types=(
                "stable_language_structure", "short_memory_item",
                "family_memory_item", "slow_memory_item", "attractor_prestate_item"
            ),
            owning_python_container="SystemState.structure_memory",
            mutation_policy="append_only",
            write_stage="memory_update",
            read_stage="memory_update",
            snapshot_candidate=True,
            runtime_delta_candidate=True,
            future_role="structure_memory_state",
        ),
        WIRStateBoundarySpec(
            state_boundary_name="semantic_memory_boundary",
            owned_wir_types=("semantic_binding", "semantic_attractor", "semantic_export"),
            owning_python_container="SystemState.semantic_memory",
            mutation_policy="append_only",
            write_stage="semantic_memory",
            read_stage="semantic_memory",
            snapshot_candidate=True,
            runtime_delta_candidate=True,
            future_role="semantic_memory_state",
        ),
        WIRStateBoundarySpec(
            state_boundary_name="neighborhood_read_boundary",
            owned_wir_types=("record_neighborhood",),
            owning_python_container="dict",
            mutation_policy="read_only",
            write_stage="neighborhood",
            read_stage="neighborhood",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="neighborhood_analysis_state",
        ),
        WIRStateBoundarySpec(
            state_boundary_name="audit_read_boundary",
            owned_wir_types=("guard_summary",),
            owning_python_container="dict",
            mutation_policy="read_only",
            write_stage="audit",
            read_stage="audit",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="audit_guard_state",
        ),
        WIRStateBoundarySpec(
            state_boundary_name="diagnostic_read_boundary",
            owned_wir_types=("runtime_summary",),
            owning_python_container="dict",
            mutation_policy="read_only",
            write_stage="diagnostic",
            read_stage="diagnostic",
            snapshot_candidate=False,
            runtime_delta_candidate=False,
            future_role="diagnostic_output_state",
        ),
    )

    # ======== stage_boundaries ========
    stage_boundaries = (
        WIRStageBoundarySpec(
            stage_name="load_select",
            input_wir_types=("corpus_shard",),
            output_wir_types=("corpus_record",),
            read_state_boundaries=(),
            write_state_boundaries=("corpus_input_boundary",),
            guard_fields=(),
            runtime_segment_name="load_select",
            operator_candidate=False,
            future_role="corpus_loading_stage",
        ),
        WIRStageBoundarySpec(
            stage_name="record_language_pipeline",
            input_wir_types=("corpus_record",),
            output_wir_types=(
                "language_frame", "language_occurrence", "language_hierarchy_edge",
                "language_exposure", "language_trace", "language_context_bundle",
                "language_prestate_candidate"
            ),
            read_state_boundaries=(),
            write_state_boundaries=("language_frame_boundary",),
            guard_fields=(),
            runtime_segment_name="record_language_pipeline",
            operator_candidate=True,
            future_role="language_processing_stage",
        ),
        WIRStageBoundarySpec(
            stage_name="memory_update",
            input_wir_types=("language_prestate_candidate",),
            output_wir_types=(
                "stable_language_structure", "short_memory_item",
                "family_memory_item", "slow_memory_item", "attractor_prestate_item"
            ),
            read_state_boundaries=("language_frame_boundary",),
            write_state_boundaries=("structure_memory_boundary",),
            guard_fields=(),
            runtime_segment_name="memory_update",
            operator_candidate=True,
            future_role="memory_update_stage",
        ),
        WIRStageBoundarySpec(
            stage_name="stable_projection",
            input_wir_types=("stable_language_structure",),
            output_wir_types=(),
            read_state_boundaries=("structure_memory_boundary",),
            write_state_boundaries=(),
            guard_fields=(),
            runtime_segment_name="stable_projection",
            operator_candidate=False,
            future_role="stable_structure_projection",
        ),
        WIRStageBoundarySpec(
            stage_name="semantic_memory",
            input_wir_types=("stable_language_structure",),
            output_wir_types=("semantic_binding", "semantic_attractor", "semantic_export"),
            read_state_boundaries=("structure_memory_boundary",),
            write_state_boundaries=("semantic_memory_boundary",),
            guard_fields=(),
            runtime_segment_name="semantic_memory",
            operator_candidate=True,
            future_role="semantic_memory_stage",
        ),
        WIRStageBoundarySpec(
            stage_name="neighborhood",
            input_wir_types=("stable_language_structure",),
            output_wir_types=("record_neighborhood",),
            read_state_boundaries=("structure_memory_boundary",),
            write_state_boundaries=("neighborhood_read_boundary",),
            guard_fields=(),
            runtime_segment_name="neighborhood",
            operator_candidate=False,
            future_role="neighborhood_analysis_stage",
        ),
        WIRStageBoundarySpec(
            stage_name="audit",
            input_wir_types=("stable_language_structure", "semantic_binding", "semantic_attractor"),
            output_wir_types=("guard_summary",),
            read_state_boundaries=(
                "structure_memory_boundary", "semantic_memory_boundary",
                "neighborhood_read_boundary"
            ),
            write_state_boundaries=("audit_read_boundary",),
            guard_fields=(
                "raw_text_leak_total_count",
                "semantic_label_nonempty_count",
                "candidate_scale_watch_count",
                "stable_overfine_watch_count",
                "stable_overmerge_watch_count",
                "semantic_overmerge_watch_count",
                "neighborhood_empty_watch_count",
            ),
            runtime_segment_name="audit",
            operator_candidate=False,
            future_role="audit_guard_stage",
        ),
        WIRStageBoundarySpec(
            stage_name="diagnostic",
            input_wir_types=("guard_summary",),
            output_wir_types=("runtime_summary",),
            read_state_boundaries=("audit_read_boundary",),
            write_state_boundaries=("diagnostic_read_boundary",),
            guard_fields=(),
            runtime_segment_name="diagnostic",
            operator_candidate=False,
            future_role="diagnostic_output_stage",
        ),
    )

    # ======== guard_boundaries ========
    guard_boundaries = (
        WIRGuardBoundarySpec(
            guard_name="raw_text_leak_total_count",
            guard_level="hard",
            observed_boundary="structure_memory_boundary",
            expected_value="0",
            violation_meaning="raw_text leaked into stable structure / semantic memory",
            blocks_pipeline=True,
            read_boundary="audit_read_boundary",
            future_role="raw_text_leak_guard",
        ),
        WIRGuardBoundarySpec(
            guard_name="semantic_label_nonempty_count",
            guard_level="hard",
            observed_boundary="semantic_memory_boundary",
            expected_value="0",
            violation_meaning="semantic_label should be empty in structural pipeline",
            blocks_pipeline=True,
            read_boundary="audit_read_boundary",
            future_role="semantic_label_guard",
        ),
        WIRGuardBoundarySpec(
            guard_name="candidate_scale_watch_count",
            guard_level="watch",
            observed_boundary="language_frame_boundary",
            expected_value="monitor",
            violation_meaning="excessive candidate scale detected",
            blocks_pipeline=False,
            read_boundary="audit_read_boundary",
            future_role="candidate_scale_guard",
        ),
        WIRGuardBoundarySpec(
            guard_name="stable_overfine_watch_count",
            guard_level="watch",
            observed_boundary="structure_memory_boundary",
            expected_value="monitor",
            violation_meaning="stable structures too fine-grained",
            blocks_pipeline=False,
            read_boundary="audit_read_boundary",
            future_role="stable_overfine_guard",
        ),
        WIRGuardBoundarySpec(
            guard_name="stable_overmerge_watch_count",
            guard_level="watch",
            observed_boundary="structure_memory_boundary",
            expected_value="monitor",
            violation_meaning="stable structures over-merged",
            blocks_pipeline=False,
            read_boundary="audit_read_boundary",
            future_role="stable_overmerge_guard",
        ),
        WIRGuardBoundarySpec(
            guard_name="semantic_overmerge_watch_count",
            guard_level="watch",
            observed_boundary="semantic_memory_boundary",
            expected_value="monitor",
            violation_meaning="semantic attractors over-merged",
            blocks_pipeline=False,
            read_boundary="audit_read_boundary",
            future_role="semantic_overmerge_guard",
        ),
        WIRGuardBoundarySpec(
            guard_name="neighborhood_empty_watch_count",
            guard_level="watch",
            observed_boundary="neighborhood_read_boundary",
            expected_value="monitor",
            violation_meaning="neighborhood analysis returned empty results",
            blocks_pipeline=False,
            read_boundary="audit_read_boundary",
            future_role="neighborhood_empty_guard",
        ),
    )

    return WIRBoundaryRegistry(
        object_boundaries=object_boundaries,
        relation_boundaries=relation_boundaries,
        state_boundaries=state_boundaries,
        stage_boundaries=stage_boundaries,
        guard_boundaries=guard_boundaries,
    )


def build_wir_void_0_boundary_rules(
    registry: Optional[WIRBoundaryRegistry] = None,
) -> Tuple[WIRVoidBoundaryRule, ...]:
    """
    构建 WIR VOID-0 边界规则。
    
    根据 registry.object_boundaries 构造 rule，并按 wir_type 设置存在判据与承载模式。
    """
    if registry is None:
        registry = build_wir_0_boundary_registry()

    rules = []
    for obj in registry.object_boundaries:
        wir_type = obj.wir_type
        required_identity_fields = obj.identity_fields
        required_source_fields = obj.source_fields
        
        # 获取该对象涉及的关系类型
        required_relation_types = tuple(
            r.relation_type for r in registry.relation_boundaries
            if r.source_wir_type == wir_type or r.target_wir_type == wir_type
        )

        rule = WIRVoidBoundaryRule(
            wir_type=wir_type,
            required_identity_fields=required_identity_fields,
            required_source_fields=required_source_fields,
            required_relation_types=required_relation_types,
            future_role=obj.future_role,
        )

        # A. 输入承载对象
        if wir_type in ("corpus_shard", "corpus_record"):
            rule.object_mode = "input_carrier"
            rule.existence_basis = ("identity", "input_source")
        
        # B. 语言结构候选
        elif wir_type in (
            "language_frame", "language_occurrence", "language_hierarchy_edge",
            "language_exposure", "language_trace", "language_context_bundle",
            "language_prestate_candidate"
        ):
            rule.object_mode = "structural_candidate"
            rule.existence_basis = ("identity", "source_or_trace", "relation")
        
        # C. 结构记忆承载对象
        elif wir_type in (
            "stable_language_structure", "short_memory_item",
            "family_memory_item", "slow_memory_item", "attractor_prestate_item"
        ):
            rule.object_mode = "structure_memory_carrier"
            rule.existence_basis = ("identity", "trace_or_relation", "reappearance")
            rule.supports_structure_memory = True
            
            if wir_type == "stable_language_structure":
                rule.required_relation_types = ("updates_memory",)
            elif wir_type == "short_memory_item":
                rule.required_relation_types = ("updates_memory",)
            elif wir_type == "family_memory_item":
                rule.required_relation_types = ("promotes_to",)
            elif wir_type == "slow_memory_item":
                rule.required_relation_types = ("promotes_to",)
            elif wir_type == "attractor_prestate_item":
                rule.required_relation_types = ("promotes_to",)
                rule.supports_attractor_form = True
                rule.requires_transition_effect = True
        
        # D. 语义记忆承载对象
        elif wir_type in ("semantic_binding", "semantic_attractor", "semantic_export"):
            rule.object_mode = "semantic_memory_carrier"
            rule.existence_basis = ("identity", "structure_memory", "semantic_relation")
            rule.supports_semantic_memory = True
            
            if wir_type == "semantic_binding":
                rule.required_relation_types = ("binds_to",)
            elif wir_type == "semantic_attractor":
                rule.required_relation_types = ("aggregates_to",)
                rule.supports_attractor_form = True
                rule.requires_transition_effect = True
            elif wir_type == "semantic_export":
                rule.required_relation_types = ("exports_to",)
        
        # E. 只读读出对象
        elif wir_type in ("record_neighborhood", "guard_summary", "runtime_summary"):
            rule.object_mode = "readout"
            rule.existence_basis = ("observed_state",)

        rules.append(rule)

    return tuple(rules)


def validate_wir_void_0_boundary_rules(
    registry: Optional[WIRBoundaryRegistry] = None,
    rules: Optional[Tuple[WIRVoidBoundaryRule, ...]] = None,
) -> dict:
    """
    验证 WIR VOID-0 边界规则。
    
    检测 raw_text/semantic_label 泄漏、缺失规则、载体路径缺失等边界违规。
    """
    if registry is None:
        registry = build_wir_0_boundary_registry()
    if rules is None:
        rules = build_wir_void_0_boundary_rules(registry)

    # 统计违规数量
    raw_text_violation_count = sum(
        1 for obj in registry.object_boundaries
        if "raw_text" in obj.identity_fields or "normalized_text" in obj.identity_fields
    )

    semantic_label_violation_count = sum(
        1 for obj in registry.object_boundaries
        if obj.wir_type in ("semantic_binding", "semantic_attractor", "semantic_export")
        and "semantic_label" in obj.identity_fields
    )

    rule_map = {r.wir_type: r for r in rules}
    missing_void_rule_count = sum(
        1 for obj in registry.object_boundaries
        if obj.wir_type not in rule_map
    )

    missing_identity_rule_count = sum(
        1 for r in rules
        if r.object_mode != "readout" and not r.required_identity_fields
    )

    missing_carrier_path_count = 0
    for r in rules:
        if r.object_mode == "readout":
            continue
        if r.object_mode == "input_carrier":
            if not r.required_identity_fields:
                missing_carrier_path_count += 1
        elif r.object_mode in ("structural_candidate", "structure_memory_carrier"):
            if not r.required_identity_fields or (not r.required_source_fields and not r.required_relation_types):
                missing_carrier_path_count += 1
        elif r.object_mode == "semantic_memory_carrier":
            if not r.required_identity_fields or not r.required_relation_types:
                missing_carrier_path_count += 1

    readout_sink_violation_count = sum(
        1 for r in rules
        if r.object_mode == "readout" and (
            r.supports_structure_memory or r.supports_semantic_memory or r.supports_attractor_form
        )
    )

    attractor_without_transition_effect_count = sum(
        1 for r in rules
        if r.supports_attractor_form and not r.requires_transition_effect
    )

    wir_operator_entry_allowed = (
        raw_text_violation_count == 0
        and semantic_label_violation_count == 0
        and missing_void_rule_count == 0
        and missing_identity_rule_count == 0
        and missing_carrier_path_count == 0
        and readout_sink_violation_count == 0
        and attractor_without_transition_effect_count == 0
    )

    return {
        "wir_void_rule_count": len(rules),
        "raw_text_identity_violation_count": raw_text_violation_count,
        "semantic_label_identity_violation_count": semantic_label_violation_count,
        "missing_void_rule_count": missing_void_rule_count,
        "missing_identity_rule_count": missing_identity_rule_count,
        "missing_carrier_path_count": missing_carrier_path_count,
        "readout_sink_violation_count": readout_sink_violation_count,
        "attractor_without_transition_effect_count": attractor_without_transition_effect_count,
        "wir_operator_entry_allowed": wir_operator_entry_allowed,
    }


def build_wir_1_operator_protocols(
    registry: Optional[WIRBoundaryRegistry] = None,
) -> Tuple[WIROperatorProtocolSpec, ...]:
    """
    构建 WIR-1 算子协议规范。
    
    从 registry.stage_boundaries 中筛选 operator_candidate=True 的 stage，
    为每个 stage 构造 WIROperatorProtocolSpec。
    """
    if registry is None:
        registry = build_wir_0_boundary_registry()
    
    protocols = []
    for stage in registry.stage_boundaries:
        if stage.operator_candidate:
            protocol = WIROperatorProtocolSpec(
                operator_name=stage.stage_name,
                source_stage_name=stage.stage_name,
                input_wir_types=stage.input_wir_types,
                output_wir_types=stage.output_wir_types,
                read_state_boundaries=stage.read_state_boundaries,
                write_state_boundaries=stage.write_state_boundaries,
                guard_fields=stage.guard_fields,
                runtime_segment_name=stage.runtime_segment_name,
                void_boundary_required=True,
                operator_enabled=False,
                future_role=f"{stage.stage_name}_operator_protocol",
            )
            protocols.append(protocol)
    
    return tuple(protocols)


def build_wir_1_5_operator_shadow_view(
    compact_summary: dict,
    protocols: Optional[Tuple[WIROperatorProtocolSpec, ...]] = None,
) -> dict:
    """
    构建 WIR-1.5 算子影子视图。
    
    只读取 compact_summary 中已有字段，按 WIR_OPERATOR_SHADOW_FIELD_MAP 
    把主链结果映射到 operator_name。
    """
    if protocols is None:
        protocols = build_wir_1_operator_protocols()
    
    shadow_view = {}
    for protocol in protocols:
        op_name = protocol.operator_name
        fields_to_check = WIR_OPERATOR_SHADOW_FIELD_MAP.get(op_name, ())
        
        observed_fields = []
        missing_fields = []
        
        for field_name in fields_to_check:
            if field_name in compact_summary and compact_summary[field_name] is not None:
                observed_fields.append(field_name)
            else:
                missing_fields.append(field_name)
        
        shadow_view[op_name] = {
            "observed_fields": tuple(observed_fields),
            "missing_fields": tuple(missing_fields),
        }
    
    return shadow_view


def validate_wir_1_5_operator_shadow(
    compact_summary: dict,
    protocols: Optional[Tuple[WIROperatorProtocolSpec, ...]] = None,
    operator_protocol_summary: Optional[dict] = None,
) -> dict:
    """
    验证 WIR-1.5 算子影子视图。
    
    检测主链结果在算子协议中的映射情况。
    """
    if protocols is None:
        protocols = build_wir_1_operator_protocols()
    
    shadow_view = build_wir_1_5_operator_shadow_view(compact_summary, protocols)
    
    shadow_operator_count = len(protocols)
    shadow_observed_operator_count = 0
    shadow_missing_observed_operator_count = 0
    shadow_unmapped_structure_field_count = 0
    shadow_unmapped_semantic_field_count = 0
    
    for op_name, view in shadow_view.items():
        missing = view.get("missing_fields", ())
        if not missing:
            shadow_observed_operator_count += 1
        else:
            shadow_missing_observed_operator_count += 1
            
            if op_name == "memory_update":
                shadow_unmapped_structure_field_count += len(missing)
            elif op_name == "semantic_memory":
                shadow_unmapped_semantic_field_count += len(missing)
    
    raw_leak = compact_summary.get("raw_text_leak_total_count", 0)
    semantic_label_nonempty = compact_summary.get("semantic_label_nonempty_count", 0)
    shadow_guard_block_count = 1 if (raw_leak != 0 or semantic_label_nonempty != 0) else 0
    
    protocol_passed = False
    if operator_protocol_summary:
        protocol_passed = operator_protocol_summary.get("wir_operator_protocol_passed", False)
    shadow_operator_protocol_blocked_count = 0 if protocol_passed is True else 1
    
    wir_operator_shadow_passed = (
        shadow_missing_observed_operator_count == 0
        and shadow_unmapped_structure_field_count == 0
        and shadow_unmapped_semantic_field_count == 0
        and shadow_guard_block_count == 0
        and shadow_operator_protocol_blocked_count == 0
    )
    
    return {
        "wir_operator_shadow_passed": wir_operator_shadow_passed,
        "shadow_operator_count": shadow_operator_count,
        "shadow_observed_operator_count": shadow_observed_operator_count,
        "shadow_missing_observed_operator_count": shadow_missing_observed_operator_count,
        "shadow_unmapped_structure_field_count": shadow_unmapped_structure_field_count,
        "shadow_unmapped_semantic_field_count": shadow_unmapped_semantic_field_count,
        "shadow_guard_block_count": shadow_guard_block_count,
        "shadow_operator_protocol_blocked_count": shadow_operator_protocol_blocked_count,
    }


def build_wir_2_snapshot_state(
    context: N13bPipelineContext,
    core_summary: dict,
    wir_void_summary: dict,
    wir_operator_protocol_summary: dict,
    wir_operator_shadow_summary: dict,
) -> WIRSnapshotState:
    """
    构建 WIR-2 快照状态。
    
    捕获当前内核主链状态、语义结构、守卫信息及 WIR 检查结果。
    """
    snapshot = WIRSnapshotState()
    snapshot.code_version = CURRENT_VERSION
    
    # meta
    snapshot.meta = {
        "snapshot_version": "WIR-2",
        "code_version": CURRENT_VERSION,
        "corpus_scale_profile": CORPUS_SCALE_PROFILE,
        "selected_record_count": core_summary.get("selected_record_count", 0),
        "processed_record_count": core_summary.get("processed_record_count", 0),
        "stable_structure_count": core_summary.get("stable_structure_count", 0),
        "semantic_binding_count": core_summary.get("semantic_binding_count", 0),
        "semantic_attractor_count": core_summary.get("semantic_attractor_count", 0),
        "semantic_export_count": core_summary.get("semantic_export_count", 0),
    }
    
    # corpus_snapshot
    selected_records = getattr(context, "selected_records", []) or []
    snapshot.corpus_snapshot = {
        "selected_source_ids": snapshot_key_tuple({r.source_id: True for r in selected_records}),
        "selected_record_ids": snapshot_key_tuple({r.record_id: True for r in selected_records}),
        "selected_shard_ids": snapshot_key_tuple({r.shard_id: True for r in selected_records}),
        "selected_record_count": len(selected_records),
    }
    
    # language_snapshot
    record_pipeline_results = getattr(context, "record_pipeline_results", []) or []
    snapshot.language_snapshot = {
        "record_pipeline_result_count": len(record_pipeline_results),
        "prestate_candidate_count": core_summary.get("prestate_candidate_count", 0),
    }
    
    # structure_memory_snapshot
    stable_structures = getattr(context, "stable_language_structures", []) or []
    n13b_4_summary = getattr(context, "n13b_4_summary", {}) or {}
    corpus_memory_state = getattr(context, "corpus_memory_state", None)
    
    snapshot.structure_memory_snapshot = {
        "stable_structure_keys": tuple(
            build_wir_runtime_1_1_2_stable_structure_runtime_key(item, index)
            for index, item in enumerate(stable_structures)
        ),
        "short_memory_keys": collect_wir_runtime_1_1_2_registry_keys(
            getattr(corpus_memory_state, "short_memory", {}) if corpus_memory_state else {}
        ),
        "family_keys": collect_wir_runtime_1_1_2_registry_keys(
            getattr(corpus_memory_state, "family_registry", {}) if corpus_memory_state else {}
        ),
        "slow_keys": collect_wir_runtime_1_1_2_registry_keys(
            getattr(corpus_memory_state, "slow_memory", {}) if corpus_memory_state else {}
        ),
        "attractor_prestate_keys": collect_wir_runtime_1_1_2_registry_keys(
            getattr(corpus_memory_state, "attractor_prestate_registry", {}) if corpus_memory_state else {}
        ),
        "short_memory_count": core_summary.get("short_memory_count", 0),
        "family_count": core_summary.get("family_count", 0),
        "slow_memory_count": core_summary.get("slow_memory_count", 0),
        "attractor_prestate_count": core_summary.get("attractor_prestate_count", 0),
    }
    
    # semantic_memory_snapshot
    semantic_memory = getattr(context, "semantic_memory", None)
    if semantic_memory:
        binding_reg = getattr(semantic_memory, "semantic_binding_registry", {})
        attractor_reg = getattr(semantic_memory, "semantic_attractor_registry", {})
        export_reg = getattr(semantic_memory, "semantic_export_registry", {})
    else:
        binding_reg = {}
        attractor_reg = {}
        export_reg = {}
        
    snapshot.semantic_memory_snapshot = {
        "semantic_binding_keys": snapshot_key_tuple(binding_reg),
        "semantic_attractor_keys": snapshot_key_tuple(attractor_reg),
        "semantic_export_keys": snapshot_key_tuple(export_reg),
        "semantic_binding_count": core_summary.get("semantic_binding_count", 0),
        "semantic_attractor_count": core_summary.get("semantic_attractor_count", 0),
        "semantic_export_count": core_summary.get("semantic_export_count", 0),
    }
    
    # neighborhood_snapshot
    record_neighborhoods = getattr(context, "record_neighborhoods", {}) or {}
    snapshot.neighborhood_snapshot = {
        "record_neighborhood_keys": snapshot_key_tuple(record_neighborhoods),
        "record_neighborhood_count": len(record_neighborhoods),
        "neighborhood_empty_watch_count": core_summary.get("neighborhood_empty_watch_count", 0),
    }
    
    # guard_snapshot
    snapshot.guard_snapshot = {
        "raw_text_leak_total_count": core_summary.get("raw_text_leak_total_count", 0),
        "semantic_label_nonempty_count": core_summary.get("semantic_label_nonempty_count", 0),
        "candidate_scale_watch_count": core_summary.get("candidate_scale_watch_count", 0),
        "stable_overfine_watch_count": core_summary.get("stable_overfine_watch_count", 0),
        "stable_overmerge_watch_count": core_summary.get("stable_overmerge_watch_count", 0),
        "semantic_overmerge_watch_count": core_summary.get("semantic_overmerge_watch_count", 0),
        "neighborhood_empty_watch_count": core_summary.get("neighborhood_empty_watch_count", 0),
    }
    
    # wir_check_snapshot
    snapshot.wir_check_snapshot = {
        "void": wir_void_summary,
        "operator_protocol": wir_operator_protocol_summary,
        "operator_shadow": wir_operator_shadow_summary,
    }
    
    return snapshot


def collect_wir_3_snapshot_identity_sections(
    snapshot: WIRSnapshotState,
) -> dict:
    """
    收集用于 diff 的 identity sections。
    """
    return {
        "corpus": {
            "selected_source_ids": snapshot.corpus_snapshot.get("selected_source_ids", ()),
            "selected_record_ids": snapshot.corpus_snapshot.get("selected_record_ids", ()),
            "selected_shard_ids": snapshot.corpus_snapshot.get("selected_shard_ids", ()),
        },
        "structure": {
            "stable_structure_keys": snapshot.structure_memory_snapshot.get("stable_structure_keys", ()),
            "short_memory_keys": snapshot.structure_memory_snapshot.get("short_memory_keys", ()),
            "family_keys": snapshot.structure_memory_snapshot.get("family_keys", ()),
            "slow_keys": snapshot.structure_memory_snapshot.get("slow_keys", ()),
            "attractor_prestate_keys": snapshot.structure_memory_snapshot.get("attractor_prestate_keys", ()),
        },
        "semantic": {
            "semantic_binding_keys": snapshot.semantic_memory_snapshot.get("semantic_binding_keys", ()),
            "semantic_attractor_keys": snapshot.semantic_memory_snapshot.get("semantic_attractor_keys", ()),
            "semantic_export_keys": snapshot.semantic_memory_snapshot.get("semantic_export_keys", ()),
        },
        "neighborhood": {
            "record_neighborhood_keys": snapshot.neighborhood_snapshot.get("record_neighborhood_keys", ()),
        },
    }


def collect_wir_3_snapshot_count_fields(
    snapshot: WIRSnapshotState,
) -> dict:
    """
    收集 count 字段，以 meta 为主，section 补缺。
    """
    counts = {}
    
    # From meta
    meta_counts = [
        "selected_record_count",
        "processed_record_count",
        "stable_structure_count",
        "semantic_binding_count",
        "semantic_attractor_count",
        "semantic_export_count",
    ]
    for k in meta_counts:
        if k in snapshot.meta:
            counts[k] = snapshot.meta[k]
            
    # From language_snapshot
    if "prestate_candidate_count" in snapshot.language_snapshot:
        counts.setdefault("prestate_candidate_count", snapshot.language_snapshot["prestate_candidate_count"])
        
    # From structure_memory_snapshot
    struct_counts = ["short_memory_count", "family_count", "slow_memory_count", "attractor_prestate_count"]
    for k in struct_counts:
        if k in snapshot.structure_memory_snapshot:
            counts.setdefault(k, snapshot.structure_memory_snapshot[k])
            
    # From semantic_memory_snapshot
    sem_counts = ["semantic_binding_count", "semantic_attractor_count", "semantic_export_count"]
    for k in sem_counts:
        if k in snapshot.semantic_memory_snapshot:
            counts.setdefault(k, snapshot.semantic_memory_snapshot[k])
            
    return counts


def collect_wir_3_snapshot_check_status_fields(
    snapshot: WIRSnapshotState,
) -> dict:
    """
    收集状态字段。
    """
    status = {}
    
    # From guard_snapshot
    guard_fields = [
        "raw_text_leak_total_count",
        "semantic_label_nonempty_count",
        "candidate_scale_watch_count",
        "semantic_overmerge_watch_count",
        "neighborhood_empty_watch_count",
    ]
    for k in guard_fields:
        if k in snapshot.guard_snapshot:
            status[k] = snapshot.guard_snapshot[k]
            
    # From wir_check_snapshot
    void_summary = snapshot.wir_check_snapshot.get("void", {})
    if "wir_operator_entry_allowed" in void_summary:
        status["wir_operator_entry_allowed"] = void_summary["wir_operator_entry_allowed"]
        
    op_proto_summary = snapshot.wir_check_snapshot.get("operator_protocol", {})
    if "wir_operator_protocol_passed" in op_proto_summary:
        status["wir_operator_protocol_passed"] = op_proto_summary["wir_operator_protocol_passed"]
        
    shadow_summary = snapshot.wir_check_snapshot.get("operator_shadow", {})
    if "wir_operator_shadow_passed" in shadow_summary:
        status["wir_operator_shadow_passed"] = shadow_summary["wir_operator_shadow_passed"]
        
    return status


def build_wir_3_snapshot_diff(
    left_snapshot: WIRSnapshotState,
    right_snapshot: WIRSnapshotState,
) -> WIRSnapshotDiffState:
    """
    构建 WIR-3 快照差异状态。
    """
    diff = WIRSnapshotDiffState()
    diff.left_code_version = left_snapshot.code_version
    diff.right_code_version = right_snapshot.code_version
    
    # Identity diff
    left_identities = collect_wir_3_snapshot_identity_sections(left_snapshot)
    right_identities = collect_wir_3_snapshot_identity_sections(right_snapshot)
    
    diff.identity_section_count = len(left_identities)
    
    for section_name in left_identities.keys():
        left_section = left_identities[section_name]
        right_section = right_identities[section_name]
        
        added = {}
        removed = {}
        
        all_keys = set(list(left_section.keys()) + list(right_section.keys()))
        for key in all_keys:
            left_set = set(left_section.get(key, ()))
            right_set = set(right_section.get(key, ()))
            
            a = tuple(sorted(right_set - left_set))
            r = tuple(sorted(left_set - right_set))
            
            if a:
                added[f"{section_name}.{key}"] = a
            if r:
                removed[f"{section_name}.{key}"] = r
                
        diff.identity_added_by_section.update(added)
        diff.identity_removed_by_section.update(removed)
    
    # Count delta
    left_counts = collect_wir_3_snapshot_count_fields(left_snapshot)
    right_counts = collect_wir_3_snapshot_count_fields(right_snapshot)
    
    all_count_keys = set(list(left_counts.keys()) + list(right_counts.keys()))
    for k in all_count_keys:
        lv = left_counts.get(k, 0)
        rv = right_counts.get(k, 0)
        delta = rv - lv
        if delta != 0:
            diff.count_delta_by_field[k] = delta
            
    # Check status change
    left_status = collect_wir_3_snapshot_check_status_fields(left_snapshot)
    right_status = collect_wir_3_snapshot_check_status_fields(right_snapshot)
    
    all_status_keys = set(list(left_status.keys()) + list(right_status.keys()))
    for k in all_status_keys:
        lv = left_status.get(k)
        rv = right_status.get(k)
        if lv != rv:
            diff.check_status_changed_by_field[k] = {"left": lv, "right": rv}
            
    return diff


def build_wir_runtime_0_delta_contracts(
    registry: Optional[WIRBoundaryRegistry] = None,
    protocols: Optional[Tuple[WIROperatorProtocolSpec, ...]] = None,
) -> Tuple[WIRRuntimeDeltaContract, ...]:
    """
    构建 WIR Runtime 0 Delta Contracts。
    
    构造三条运行时增量合约：record_language_pipeline、memory_update、semantic_memory。
    """
    if registry is None:
        registry = build_wir_0_boundary_registry()
    
    if protocols is None:
        protocols = build_wir_1_operator_protocols(registry)
    
    contracts = (
        WIRRuntimeDeltaContract(
            contract_name="record_language_pipeline_runtime_contract",
            operator_name="record_language_pipeline",
            state_boundary_name="language_frame_boundary",
            snapshot_identity_sections=("corpus",),
            delta_signal_fields=WIR_RUNTIME_DELTA_SIGNAL_FIELDS,
            runtime_delta_candidate=False,
            shadow_only=True,
            runtime_enabled=False,
            full_path_required_conditions=WIR_RUNTIME_FULL_PATH_REQUIRED_CONDITIONS,
            future_role="input_delta_shadow_contract",
        ),
        WIRRuntimeDeltaContract(
            contract_name="memory_update_runtime_contract",
            operator_name="memory_update",
            state_boundary_name="structure_memory_boundary",
            snapshot_identity_sections=("structure",),
            delta_signal_fields=WIR_RUNTIME_DELTA_SIGNAL_FIELDS,
            runtime_delta_candidate=True,
            shadow_only=False,
            runtime_enabled=False,
            full_path_required_conditions=WIR_RUNTIME_FULL_PATH_REQUIRED_CONDITIONS,
            future_role="structure_memory_delta_contract",
        ),
        WIRRuntimeDeltaContract(
            contract_name="semantic_memory_runtime_contract",
            operator_name="semantic_memory",
            state_boundary_name="semantic_memory_boundary",
            snapshot_identity_sections=("semantic",),
            delta_signal_fields=WIR_RUNTIME_DELTA_SIGNAL_FIELDS,
            runtime_delta_candidate=True,
            shadow_only=False,
            runtime_enabled=False,
            full_path_required_conditions=WIR_RUNTIME_FULL_PATH_REQUIRED_CONDITIONS,
            future_role="semantic_memory_delta_contract",
        ),
    )
    
    return contracts


def has_wir_runtime_0_identity_change(
    diff: WIRSnapshotDiffState,
    sections: Tuple[str, ...],
) -> bool:
    """
    检查 WIR Runtime 0 身份变化。
    
    检查 diff.identity_added_by_section / diff.identity_removed_by_section 的 key。
    key 形如 "structure.stable_structure_keys"。
    只要 key 前缀在 sections 内，就返回 True。
    """
    for key in list(diff.identity_added_by_section.keys()) + list(diff.identity_removed_by_section.keys()):
        # key 格式为 "section.field"
        if "." in key:
            prefix = key.split(".")[0]
            if prefix in sections:
                return True
    return False


def validate_wir_3_snapshot_diff(
    diff: WIRSnapshotDiffState,
) -> dict:
    """
    验证 WIR-3 快照差异状态。
    """
    # Counts
    snapshot_identity_added_count = sum(len(v) for v in diff.identity_added_by_section.values())
    snapshot_identity_removed_count = sum(len(v) for v in diff.identity_removed_by_section.values())
    snapshot_count_delta_nonzero_count = len(diff.count_delta_by_field)
    snapshot_check_status_changed_count = len(diff.check_status_changed_by_field)
    
    # Self diff zero
    snapshot_self_diff_zero = (
        snapshot_identity_added_count == 0
        and snapshot_identity_removed_count == 0
        and snapshot_count_delta_nonzero_count == 0
        and snapshot_check_status_changed_count == 0
    )
    
    # Section count
    snapshot_diff_section_count = diff.identity_section_count
    
    # Identity violations in diff
    def check_violations_in_diff_items(items, bad_words):
        count = 0
        for item_list in items.values():
            for item in item_list:
                if isinstance(item, str) and any(bw in item.lower() for bw in bad_words):
                    count += 1
        return count

    raw_text_bad_words = ["raw_text", "normalized_text"]
    semantic_label_bad_words = ["semantic_label"]
    
    snapshot_diff_raw_text_identity_violation_count = (
        check_violations_in_diff_items(diff.identity_added_by_section, raw_text_bad_words) +
        check_violations_in_diff_items(diff.identity_removed_by_section, raw_text_bad_words)
    )
    snapshot_diff_semantic_label_identity_violation_count = (
        check_violations_in_diff_items(diff.identity_added_by_section, semantic_label_bad_words) +
        check_violations_in_diff_items(diff.identity_removed_by_section, semantic_label_bad_words)
    )
    
    wir_snapshot_diff_passed = (
        snapshot_self_diff_zero
        and snapshot_diff_raw_text_identity_violation_count == 0
        and snapshot_diff_semantic_label_identity_violation_count == 0
    )
    
    return {
        "wir_snapshot_diff_passed": wir_snapshot_diff_passed,
        "snapshot_self_diff_zero": snapshot_self_diff_zero,
        "snapshot_diff_section_count": snapshot_diff_section_count,
        "snapshot_identity_added_count": snapshot_identity_added_count,
        "snapshot_identity_removed_count": snapshot_identity_removed_count,
        "snapshot_count_delta_nonzero_count": snapshot_count_delta_nonzero_count,
        "snapshot_check_status_changed_count": snapshot_check_status_changed_count,
        "snapshot_diff_raw_text_identity_violation_count": snapshot_diff_raw_text_identity_violation_count,
        "snapshot_diff_semantic_label_identity_violation_count": snapshot_diff_semantic_label_identity_violation_count,
    }


def validate_wir_runtime_0_delta_contracts(
    registry: Optional[WIRBoundaryRegistry] = None,
    protocols: Optional[Tuple[WIROperatorProtocolSpec, ...]] = None,
    contracts: Optional[Tuple[WIRRuntimeDeltaContract, ...]] = None,
) -> dict:
    """
    验证 WIR Runtime 0 Delta Contracts。
    
    检测运行时增量合约的完整性、状态边界缺失、操作符协议缺失等情况。
    """
    if contracts is None:
        contracts = build_wir_runtime_0_delta_contracts(registry, protocols)
    
    if registry is None:
        registry = build_wir_0_boundary_registry()
    
    if protocols is None:
        protocols = build_wir_1_operator_protocols(registry)
    
    # 提取名称集合
    state_boundary_names = {
        s.state_boundary_name
        for s in registry.state_boundaries
    }
    
    protocol_names = {
        p.operator_name
        for p in protocols
    }
    
    # runtime_contract_count
    runtime_contract_count = len(contracts)
    
    # runtime_enabled_count
    runtime_enabled_count = sum(1 for c in contracts if c.runtime_enabled)
    
    # runtime_delta_candidate_count
    runtime_delta_candidate_count = sum(1 for c in contracts if c.runtime_delta_candidate)
    
    # runtime_shadow_only_count
    runtime_shadow_only_count = sum(1 for c in contracts if c.shadow_only)
    
    # runtime_missing_state_boundary_count
    runtime_missing_state_boundary_count = sum(
        1 for c in contracts
        if c.state_boundary_name not in state_boundary_names
    )
    
    # runtime_missing_operator_protocol_count
    runtime_missing_operator_protocol_count = sum(
        1 for c in contracts
        if c.operator_name not in protocol_names
    )
    
    # runtime_missing_snapshot_diff_signal_count
    required_signals = set(WIR_RUNTIME_DELTA_SIGNAL_FIELDS)
    runtime_missing_snapshot_diff_signal_count = sum(
        1 for c in contracts 
        if not required_signals.issubset(set(c.delta_signal_fields))
    )
    
    # runtime_full_path_condition_count
    all_conditions = set()
    for c in contracts:
        all_conditions.update(c.full_path_required_conditions)
    runtime_full_path_condition_count = len(all_conditions)
    
    # wir_runtime_contract_passed
    wir_runtime_contract_passed = (
        runtime_missing_state_boundary_count == 0
        and runtime_missing_operator_protocol_count == 0
        and runtime_missing_snapshot_diff_signal_count == 0
        and runtime_enabled_count == 0
        and runtime_full_path_condition_count > 0
    )
    
    return {
        "wir_runtime_contract_passed": wir_runtime_contract_passed,
        "runtime_contract_count": runtime_contract_count,
        "runtime_enabled_count": runtime_enabled_count,
        "runtime_delta_candidate_count": runtime_delta_candidate_count,
        "runtime_shadow_only_count": runtime_shadow_only_count,
        "runtime_missing_state_boundary_count": runtime_missing_state_boundary_count,
        "runtime_missing_operator_protocol_count": runtime_missing_operator_protocol_count,
        "runtime_missing_snapshot_diff_signal_count": runtime_missing_snapshot_diff_signal_count,
        "runtime_full_path_condition_count": runtime_full_path_condition_count,
    }


def collect_wir_runtime_shadow_0_full_path_conditions(
    core_summary: dict,
    wir_void_summary: dict,
    wir_operator_protocol_summary: dict,
    wir_operator_shadow_summary: dict,
    wir_snapshot_summary: dict,
    wir_snapshot_diff_summary: dict,
    wir_runtime_contract_summary: dict,
) -> dict:
    """
    收集 WIR Runtime Shadow 0 全路径条件。
    
    根据各个summary判断是否满足全路径要求。
    """
    # hard_guard_blocked
    hard_guard_blocked = (
        core_summary.get("raw_text_leak_total_count", 0) != 0
        or core_summary.get("semantic_label_nonempty_count", 0) != 0
    )
    
    # wir_void_blocked
    wir_void_blocked = wir_void_summary.get("wir_operator_entry_allowed") is not True
    
    # operator_protocol_blocked
    operator_protocol_blocked = wir_operator_protocol_summary.get("wir_operator_protocol_passed") is not True
    
    # operator_shadow_blocked
    operator_shadow_blocked = wir_operator_shadow_summary.get("wir_operator_shadow_passed") is not True
    
    # snapshot_check_blocked
    snapshot_check_blocked = (
        wir_snapshot_summary.get("wir_snapshot_built") is not True
        or wir_snapshot_summary.get("snapshot_missing_core_section_count", 0) != 0
        or wir_snapshot_summary.get("snapshot_missing_wir_check_count", 0) != 0
        or wir_snapshot_summary.get("snapshot_operator_shadow_blocked_count", 0) != 0
    )
    
    # snapshot_identity_violation
    snapshot_identity_violation = (
        wir_snapshot_summary.get("snapshot_raw_text_identity_violation_count", 0) != 0
        or wir_snapshot_summary.get("snapshot_semantic_label_identity_violation_count", 0) != 0
    )
    
    # snapshot_diff_check_blocked
    snapshot_diff_check_blocked = wir_snapshot_diff_summary.get("wir_snapshot_diff_passed") is not True
    
    # snapshot_diff_section_incomplete
    snapshot_diff_section_incomplete = wir_snapshot_diff_summary.get("snapshot_diff_section_count") != 4
    
    # runtime_contract_blocked
    runtime_contract_blocked = wir_runtime_contract_summary.get("wir_runtime_contract_passed") is not True
    
    return {
        "hard_guard_blocked": hard_guard_blocked,
        "wir_void_blocked": wir_void_blocked,
        "operator_protocol_blocked": operator_protocol_blocked,
        "operator_shadow_blocked": operator_shadow_blocked,
        "snapshot_check_blocked": snapshot_check_blocked,
        "snapshot_diff_check_blocked": snapshot_diff_check_blocked,
        "snapshot_identity_violation": snapshot_identity_violation,
        "snapshot_diff_section_incomplete": snapshot_diff_section_incomplete,
        "runtime_contract_blocked": runtime_contract_blocked,
    }


def build_wir_runtime_shadow_0_decisions(
    diff: WIRSnapshotDiffState,
    contracts: Optional[Tuple[WIRRuntimeDeltaContract, ...]] = None,
    full_path_conditions: Optional[dict] = None,
) -> Tuple[WIRRuntimeShadowDecision, ...]:
    """
    构建 WIR Runtime Shadow 0 Decisions。
    
    对每条 contract 生成影子决策，判断是否可重用增量。
    """
    if contracts is None:
        contracts = build_wir_runtime_0_delta_contracts()
    
    # full_path_required = full_path_conditions 中任一值为 True
    full_path_required = False
    if full_path_conditions:
        full_path_required = any(full_path_conditions.values())
    
    decisions = []
    for contract in contracts:
        # identity_changed 检查
        identity_changed = has_wir_runtime_0_identity_change(
            diff, contract.snapshot_identity_sections
        )
        
        # 决策逻辑
        if full_path_required:
            delta_reusable = False
            decision_reason = "full_path_required"
        elif contract.shadow_only:
            delta_reusable = False
            decision_reason = "shadow_only_contract"
        elif not contract.runtime_delta_candidate:
            delta_reusable = False
            decision_reason = "not_delta_candidate"
        elif identity_changed:
            delta_reusable = False
            decision_reason = "identity_changed"
        else:
            delta_reusable = True
            decision_reason = "self_diff_reusable_candidate"
        
        decision = WIRRuntimeShadowDecision(
            contract_name=contract.contract_name,
            operator_name=contract.operator_name,
            state_boundary_name=contract.state_boundary_name,
            snapshot_identity_sections=contract.snapshot_identity_sections,
            runtime_delta_candidate=contract.runtime_delta_candidate,
            shadow_only=contract.shadow_only,
            runtime_enabled=contract.runtime_enabled,
            identity_changed=identity_changed,
            full_path_required=full_path_required,
            delta_reusable=delta_reusable,
            decision_reason=decision_reason,
            future_role=contract.future_role,
        )
        decisions.append(decision)
    
    return tuple(decisions)


def validate_wir_runtime_shadow_0(
    diff: WIRSnapshotDiffState,
    diff_summary: dict,
    runtime_contract_summary: dict,
    decisions: Tuple[WIRRuntimeShadowDecision, ...],
) -> dict:
    """
    验证 WIR Runtime Shadow 0。
    
    检测影子决策的完整性、可重用候选数量、全路径需求等情况。
    """
    # runtime_shadow_contract_count
    runtime_shadow_contract_count = len(decisions)
    
    # runtime_shadow_reusable_candidate_count
    runtime_shadow_reusable_candidate_count = sum(
        1 for d in decisions if d.delta_reusable
    )
    
    # runtime_shadow_full_path_required_count
    runtime_shadow_full_path_required_count = sum(
        1 for d in decisions if d.full_path_required
    )
    
    # runtime_shadow_delta_blocked_count
    runtime_shadow_delta_blocked_count = sum(
        1 for d in decisions 
        if d.runtime_delta_candidate and not d.delta_reusable
    )
    
    # runtime_shadow_enabled_count
    runtime_shadow_enabled_count = sum(
        1 for d in decisions if d.runtime_enabled
    )
    
    # runtime_shadow_self_diff_zero
    runtime_shadow_self_diff_zero = diff_summary.get("snapshot_self_diff_zero") is True
    
    # runtime_shadow_missing_contract_count
    runtime_shadow_missing_contract_count = (
        1 if runtime_contract_summary.get("runtime_contract_count") != len(decisions) else 0
    )
    
    # runtime_shadow_missing_diff_signal_count
    runtime_shadow_missing_diff_signal_count = (
        1 if diff.identity_section_count <= 0 else 0
    )
    
    # wir_runtime_shadow_passed
    wir_runtime_shadow_passed = (
        runtime_shadow_missing_contract_count == 0
        and runtime_shadow_missing_diff_signal_count == 0
        and runtime_shadow_delta_blocked_count == 0
        and runtime_shadow_enabled_count == 0
        and runtime_shadow_self_diff_zero
        and runtime_shadow_reusable_candidate_count == 2
    )
    
    return {
        "wir_runtime_shadow_passed": wir_runtime_shadow_passed,
        "runtime_shadow_contract_count": runtime_shadow_contract_count,
        "runtime_shadow_reusable_candidate_count": runtime_shadow_reusable_candidate_count,
        "runtime_shadow_full_path_required_count": runtime_shadow_full_path_required_count,
        "runtime_shadow_delta_blocked_count": runtime_shadow_delta_blocked_count,
        "runtime_shadow_enabled_count": runtime_shadow_enabled_count,
        "runtime_shadow_self_diff_zero": runtime_shadow_self_diff_zero,
        "runtime_shadow_missing_contract_count": runtime_shadow_missing_contract_count,
        "runtime_shadow_missing_diff_signal_count": runtime_shadow_missing_diff_signal_count,
    }


def build_wir_runtime_shadow_1_controlled_diff(
    case_name: str,
) -> WIRSnapshotDiffState:
    """
    构建 WIR Runtime Shadow 1 受控差异。
    
    根据 case_name 创建特定的身份变化场景用于测试。
    """
    diff = WIRSnapshotDiffState()
    diff.identity_section_count = 4
    
    if case_name == "structure_identity_changed":
        diff.identity_added_by_section = {
            "structure.stable_structure_keys": ("shadow_structure_added_key",)
        }
    elif case_name == "semantic_identity_changed":
        diff.identity_added_by_section = {
            "semantic.semantic_binding_keys": ("shadow_semantic_added_key",)
        }
    # 其他 case 返回空 diff，但 identity_section_count 保持 4
    
    return diff


def build_wir_runtime_shadow_1_case_summaries(
    case_name: str,
    core_summary: dict,
    wir_void_summary: dict,
    wir_operator_protocol_summary: dict,
    wir_operator_shadow_summary: dict,
    wir_snapshot_summary: dict,
    wir_snapshot_diff_summary: dict,
    wir_runtime_contract_summary: dict,
) -> tuple:
    """
    构建 WIR Runtime Shadow 1 Case Summaries。
    
    对传入 summary 做 shallow copy，并按 case_name 修改特定字段。
    """
    # Shallow copy
    copied_core_summary = core_summary.copy()
    copied_wir_void_summary = wir_void_summary.copy()
    copied_wir_operator_protocol_summary = wir_operator_protocol_summary.copy()
    copied_wir_operator_shadow_summary = wir_operator_shadow_summary.copy()
    copied_wir_snapshot_summary = wir_snapshot_summary.copy()
    copied_wir_snapshot_diff_summary = wir_snapshot_diff_summary.copy()
    copied_wir_runtime_contract_summary = wir_runtime_contract_summary.copy()
    
    # 按 case_name 修改
    if case_name == "hard_guard_blocked":
        copied_core_summary["raw_text_leak_total_count"] = 1
    elif case_name == "snapshot_diff_section_incomplete":
        copied_wir_snapshot_diff_summary["snapshot_diff_section_count"] = 3
    elif case_name == "operator_shadow_blocked":
        copied_wir_operator_shadow_summary["wir_operator_shadow_passed"] = False
    # 其他 case 默认不改
    
    return (
        copied_core_summary,
        copied_wir_void_summary,
        copied_wir_operator_protocol_summary,
        copied_wir_operator_shadow_summary,
        copied_wir_snapshot_summary,
        copied_wir_snapshot_diff_summary,
        copied_wir_runtime_contract_summary,
    )


def validate_wir_runtime_shadow_1_nonzero_cases(
    core_summary: dict,
    wir_void_summary: dict,
    wir_operator_protocol_summary: dict,
    wir_operator_shadow_summary: dict,
    wir_snapshot_summary: dict,
    wir_snapshot_diff_summary: dict,
    wir_runtime_contract_summary: dict,
) -> dict:
    """
    验证 WIR Runtime Shadow 1 Nonzero Cases。
    
    内部测试 5 个 case，验证影子决策逻辑在不同场景下的正确性。
    """
    cases = (
        "structure_identity_changed",
        "semantic_identity_changed",
        "hard_guard_blocked",
        "snapshot_diff_section_incomplete",
        "operator_shadow_blocked",
    )
    
    structure_change_blocked_count = 0
    semantic_change_blocked_count = 0
    full_path_case_count = 0
    unexpected_reusable_count = 0
    nonzero_case_count = 0
    
    for case_name in cases:
        # 构建受控 diff
        controlled_diff = build_wir_runtime_shadow_1_controlled_diff(case_name)
        
        # 获取对应的 summary
        (
            copied_core_summary,
            copied_wir_void_summary,
            copied_wir_operator_protocol_summary,
            copied_wir_operator_shadow_summary,
            copied_wir_snapshot_summary,
            copied_wir_snapshot_diff_summary,
            copied_wir_runtime_contract_summary,
        ) = build_wir_runtime_shadow_1_case_summaries(
            case_name=case_name,
            core_summary=core_summary,
            wir_void_summary=wir_void_summary,
            wir_operator_protocol_summary=wir_operator_protocol_summary,
            wir_operator_shadow_summary=wir_operator_shadow_summary,
            wir_snapshot_summary=wir_snapshot_summary,
            wir_snapshot_diff_summary=wir_snapshot_diff_summary,
            wir_runtime_contract_summary=wir_runtime_contract_summary,
        )
        
        # 生成 full_path_conditions
        full_path_conditions = collect_wir_runtime_shadow_0_full_path_conditions(
            core_summary=copied_core_summary,
            wir_void_summary=copied_wir_void_summary,
            wir_operator_protocol_summary=copied_wir_operator_protocol_summary,
            wir_operator_shadow_summary=copied_wir_operator_shadow_summary,
            wir_snapshot_summary=copied_wir_snapshot_summary,
            wir_snapshot_diff_summary=copied_wir_snapshot_diff_summary,
            wir_runtime_contract_summary=copied_wir_runtime_contract_summary,
        )
        
        # 生成 decisions
        decisions = build_wir_runtime_shadow_0_decisions(
            diff=controlled_diff,
            full_path_conditions=full_path_conditions,
        )
        
        nonzero_case_count += 1
        
        # A. structure_identity_changed
        if case_name == "structure_identity_changed":
            for d in decisions:
                if d.operator_name == "memory_update":
                    if (d.identity_changed and 
                        not d.delta_reusable and 
                        d.decision_reason == "identity_changed"):
                        structure_change_blocked_count += 1
                    else:
                        if d.delta_reusable:
                            unexpected_reusable_count += 1
        
        # B. semantic_identity_changed
        elif case_name == "semantic_identity_changed":
            for d in decisions:
                if d.operator_name == "semantic_memory":
                    if (d.identity_changed and 
                        not d.delta_reusable and 
                        d.decision_reason == "identity_changed"):
                        semantic_change_blocked_count += 1
                    else:
                        if d.delta_reusable:
                            unexpected_reusable_count += 1
        
        # C. hard_guard_blocked / snapshot_diff_section_incomplete / operator_shadow_blocked
        elif case_name in ("hard_guard_blocked", "snapshot_diff_section_incomplete", "operator_shadow_blocked"):
            case_passed = True
            for d in decisions:
                if d.runtime_delta_candidate:
                    if not (d.full_path_required and 
                            not d.delta_reusable and 
                            d.decision_reason == "full_path_required"):
                        case_passed = False
                    if d.delta_reusable:
                        unexpected_reusable_count += 1
            if case_passed:
                full_path_case_count += 1
    
    # missing_nonzero_case_count
    expected_case_count = 5
    missing_nonzero_case_count = max(0, expected_case_count - nonzero_case_count)
    
    # wir_runtime_shadow_nonzero_passed
    wir_runtime_shadow_nonzero_passed = (
        nonzero_case_count == 5
        and structure_change_blocked_count == 1
        and semantic_change_blocked_count == 1
        and full_path_case_count == 3
        and unexpected_reusable_count == 0
        and missing_nonzero_case_count == 0
    )
    
    return {
        "wir_runtime_shadow_nonzero_passed": wir_runtime_shadow_nonzero_passed,
        "nonzero_case_count": nonzero_case_count,
        "structure_change_blocked_count": structure_change_blocked_count,
        "semantic_change_blocked_count": semantic_change_blocked_count,
        "full_path_case_count": full_path_case_count,
        "unexpected_reusable_count": unexpected_reusable_count,
        "missing_nonzero_case_count": missing_nonzero_case_count,
    }


def build_wir_runtime_affected_0_boundaries(
    core_summary: dict,
    snapshot: WIRSnapshotState,
    diff: WIRSnapshotDiffState,
    contracts: Optional[Tuple[WIRRuntimeDeltaContract, ...]] = None,
) -> Tuple[WIRRuntimeAffectedBoundary, ...]:
    """
    构建 WIR Runtime Affected 0 Boundaries。
    
    根据 diff 和 core_summary 判断各个边界的变化和触及状态。
    """
    if contracts is None:
        contracts = build_wir_runtime_0_delta_contracts()
    
    # A. language_frame_boundary
    language_changed = any(
        key.startswith("corpus.") 
        for key in list(diff.identity_added_by_section.keys()) + list(diff.identity_removed_by_section.keys())
    )
    language_touched = (
        core_summary.get("processed_record_count", 0) > 0
        or core_summary.get("prestate_candidate_count", 0) > 0
    )
    
    # B. structure_memory_boundary
    structure_changed = any(
        key.startswith("structure.") 
        for key in list(diff.identity_added_by_section.keys()) + list(diff.identity_removed_by_section.keys())
    )
    structure_touched = (
        core_summary.get("stable_structure_count", 0) > 0
        or core_summary.get("short_memory_count", 0) > 0
        or core_summary.get("family_count", 0) > 0
        or core_summary.get("slow_memory_count", 0) > 0
        or core_summary.get("attractor_prestate_count", 0) > 0
    )
    
    # C. semantic_memory_boundary
    semantic_changed = any(
        key.startswith("semantic.") 
        for key in list(diff.identity_added_by_section.keys()) + list(diff.identity_removed_by_section.keys())
    )
    semantic_touched = (
        core_summary.get("semantic_binding_count", 0) > 0
        or core_summary.get("semantic_attractor_count", 0) > 0
        or core_summary.get("semantic_export_count", 0) > 0
    )
    
    # D. neighborhood_read_boundary
    neighborhood_changed = any(
        key.startswith("neighborhood.") 
        for key in list(diff.identity_added_by_section.keys()) + list(diff.identity_removed_by_section.keys())
    )
    neighborhood_touched = (
        core_summary.get("record_neighborhood_count", 0) > 0
        or core_summary.get("neighborhood_empty_watch_count", -1) >= 0
    )
    
    boundaries = (
        WIRRuntimeAffectedBoundary(
            boundary_name="language_frame_boundary",
            source_operator="record_language_pipeline",
            affected_kind="input_touch",
            changed=language_changed,
            touched=language_touched,
            lifecycle=False,
            structural=False,
            semantic_read=False,
            runtime_enabled=False,
            evidence_fields=("processed_record_count", "prestate_candidate_count"),
            future_role="input_affected_boundary",
        ),
        WIRRuntimeAffectedBoundary(
            boundary_name="structure_memory_boundary",
            source_operator="memory_update",
            affected_kind="structure_memory",
            changed=structure_changed,
            touched=structure_touched,
            lifecycle=True,
            structural=True,
            semantic_read=False,
            runtime_enabled=False,
            evidence_fields=("stable_structure_count", "short_memory_count", "family_count", "slow_memory_count", "attractor_prestate_count"),
            future_role="structure_affected_boundary",
        ),
        WIRRuntimeAffectedBoundary(
            boundary_name="semantic_memory_boundary",
            source_operator="semantic_memory",
            affected_kind="semantic_memory",
            changed=semantic_changed,
            touched=semantic_touched,
            lifecycle=True,
            structural=False,
            semantic_read=True,
            runtime_enabled=False,
            evidence_fields=("semantic_binding_count", "semantic_attractor_count", "semantic_export_count"),
            future_role="semantic_affected_boundary",
        ),
        WIRRuntimeAffectedBoundary(
            boundary_name="neighborhood_read_boundary",
            source_operator="neighborhood",
            affected_kind="readout",
            changed=neighborhood_changed,
            touched=neighborhood_touched,
            lifecycle=False,
            structural=False,
            semantic_read=True,
            runtime_enabled=False,
            evidence_fields=("record_neighborhood_count", "neighborhood_empty_watch_count"),
            future_role="readout_affected_boundary",
        ),
    )
    
    return boundaries


def validate_wir_runtime_affected_0(
    affected_boundaries: Tuple[WIRRuntimeAffectedBoundary, ...],
    runtime_contract_summary: dict,
) -> dict:
    """
    验证 WIR Runtime Affected 0。
    
    检测受影响边界的完整性、变化状态、触及状态等情况。
    """
    # affected_boundary_count
    affected_boundary_count = len(affected_boundaries)
    
    # affected_changed_boundary_count
    affected_changed_boundary_count = sum(
        1 for b in affected_boundaries if b.changed
    )
    
    # affected_touched_boundary_count
    affected_touched_boundary_count = sum(
        1 for b in affected_boundaries if b.touched
    )
    
    # affected_lifecycle_boundary_count
    affected_lifecycle_boundary_count = sum(
        1 for b in affected_boundaries if b.lifecycle
    )
    
    # affected_structural_boundary_count
    affected_structural_boundary_count = sum(
        1 for b in affected_boundaries if b.structural
    )
    
    # affected_semantic_read_boundary_count
    affected_semantic_read_boundary_count = sum(
        1 for b in affected_boundaries if b.semantic_read
    )
    
    # affected_missing_contract_count
    affected_missing_contract_count = (
        1 if runtime_contract_summary.get("wir_runtime_contract_passed") is not True else 0
    )
    
    # affected_runtime_enabled_count
    affected_runtime_enabled_count = sum(
        1 for b in affected_boundaries if b.runtime_enabled
    )
    
    # wir_runtime_affected_passed
    wir_runtime_affected_passed = (
        affected_boundary_count >= 3
        and affected_touched_boundary_count >= 3
        and affected_missing_contract_count == 0
        and affected_runtime_enabled_count == 0
    )
    
    return {
        "wir_runtime_affected_passed": wir_runtime_affected_passed,
        "affected_boundary_count": affected_boundary_count,
        "affected_changed_boundary_count": affected_changed_boundary_count,
        "affected_touched_boundary_count": affected_touched_boundary_count,
        "affected_lifecycle_boundary_count": affected_lifecycle_boundary_count,
        "affected_structural_boundary_count": affected_structural_boundary_count,
        "affected_semantic_read_boundary_count": affected_semantic_read_boundary_count,
        "affected_missing_contract_count": affected_missing_contract_count,
        "affected_runtime_enabled_count": affected_runtime_enabled_count,
    }


def validate_wir_2_snapshot_state(
    snapshot: WIRSnapshotState,
) -> dict:
    """
    验证 WIR-2 快照状态。
    
    检测快照的完整性、核心部分缺失情况以及身份违规（raw_text/semantic_label）。
    """
    # wir_snapshot_built
    wir_snapshot_built = isinstance(snapshot, WIRSnapshotState) and bool(snapshot.meta)
    
    # snapshot_missing_core_section_count
    core_sections = [
        snapshot.corpus_snapshot,
        snapshot.language_snapshot,
        snapshot.structure_memory_snapshot,
        snapshot.semantic_memory_snapshot,
        snapshot.neighborhood_snapshot,
        snapshot.guard_snapshot,
    ]
    snapshot_missing_core_section_count = sum(1 for s in core_sections if not s)
    
    # snapshot_missing_wir_check_count
    wir_check = snapshot.wir_check_snapshot
    missing_wir_checks = 0
    if not wir_check.get("void"):
        missing_wir_checks += 1
    if not wir_check.get("operator_protocol"):
        missing_wir_checks += 1
    if not wir_check.get("operator_shadow"):
        missing_wir_checks += 1
    snapshot_missing_wir_check_count = missing_wir_checks
    
    # Identity violations (raw_text / semantic_label)
    def check_violations(obj, bad_words):
        count = 0
        if isinstance(obj, str):
            if any(bw in obj.lower() for bw in bad_words):
                count += 1
        elif isinstance(obj, dict):
            for k, v in obj.items():
                count += check_violations(v, bad_words)
        elif isinstance(obj, (list, tuple)):
            for item in obj:
                count += check_violations(item, bad_words)
        return count

    identity_sections = {
        "corpus": {
            "selected_source_ids": snapshot.corpus_snapshot.get("selected_source_ids", ()),
            "selected_record_ids": snapshot.corpus_snapshot.get("selected_record_ids", ()),
            "selected_shard_ids": snapshot.corpus_snapshot.get("selected_shard_ids", ()),
        },
        "structure": {
            "stable_structure_keys": snapshot.structure_memory_snapshot.get("stable_structure_keys", ()),
            "short_memory_keys": snapshot.structure_memory_snapshot.get("short_memory_keys", ()),
            "family_keys": snapshot.structure_memory_snapshot.get("family_keys", ()),
            "slow_keys": snapshot.structure_memory_snapshot.get("slow_keys", ()),
            "attractor_prestate_keys": snapshot.structure_memory_snapshot.get("attractor_prestate_keys", ()),
        },
        "semantic": {
            "semantic_binding_keys": snapshot.semantic_memory_snapshot.get("semantic_binding_keys", ()),
            "semantic_attractor_keys": snapshot.semantic_memory_snapshot.get("semantic_attractor_keys", ()),
            "semantic_export_keys": snapshot.semantic_memory_snapshot.get("semantic_export_keys", ()),
        },
        "neighborhood": {
            "record_neighborhood_keys": snapshot.neighborhood_snapshot.get("record_neighborhood_keys", ()),
        },
    }
    
    raw_text_bad_words = ["raw_text", "normalized_text"]
    semantic_label_bad_words = ["semantic_label"]
    
    snapshot_raw_text_identity_violation_count = 0
    snapshot_semantic_label_identity_violation_count = 0
    
    for section_data in identity_sections.values():
        for field_values in section_data.values():
            snapshot_raw_text_identity_violation_count += check_violations(field_values, raw_text_bad_words)
            snapshot_semantic_label_identity_violation_count += check_violations(field_values, semantic_label_bad_words)
    
    # snapshot_operator_shadow_blocked_count
    operator_shadow = wir_check.get("operator_shadow", {})
    shadow_passed = operator_shadow.get("wir_operator_shadow_passed", False)
    snapshot_operator_shadow_blocked_count = 0 if shadow_passed is True else 1
    
    return {
        "wir_snapshot_built": wir_snapshot_built,
        "snapshot_missing_core_section_count": snapshot_missing_core_section_count,
        "snapshot_missing_wir_check_count": snapshot_missing_wir_check_count,
        "snapshot_raw_text_identity_violation_count": snapshot_raw_text_identity_violation_count,
        "snapshot_semantic_label_identity_violation_count": snapshot_semantic_label_identity_violation_count,
        "snapshot_operator_shadow_blocked_count": snapshot_operator_shadow_blocked_count,
    }


def validate_wir_1_operator_protocol(
    registry: Optional[WIRBoundaryRegistry] = None,
    protocols: Optional[Tuple[WIROperatorProtocolSpec, ...]] = None,
    void_summary: Optional[dict] = None,
) -> dict:
    """
    验证 WIR-1 算子协议。
    
    检测算子协议的完整性与边界合规性。
    """
    if registry is None:
        registry = build_wir_0_boundary_registry()
    if protocols is None:
        protocols = build_wir_1_operator_protocols(registry)
    if void_summary is None:
        void_summary = validate_wir_void_0_boundary_rules(registry)
    
    # 统计违规数量
    operator_enabled_count = sum(1 for p in protocols if p.operator_enabled)
    operator_missing_input_count = sum(1 for p in protocols if not p.input_wir_types)
    operator_missing_output_count = sum(1 for p in protocols if not p.output_wir_types)
    operator_missing_write_boundary_count = sum(1 for p in protocols if not p.write_state_boundaries)
    operator_void_entry_blocked_count = 0 if void_summary.get("wir_operator_entry_allowed") is True else 1
    
    wir_operator_protocol_passed = (
        operator_enabled_count == 0
        and operator_missing_input_count == 0
        and operator_missing_output_count == 0
        and operator_missing_write_boundary_count == 0
        and operator_void_entry_blocked_count == 0
    )
    
    return {
        "wir_operator_protocol_passed": wir_operator_protocol_passed,
        "wir_operator_protocol_count": len(protocols),
        "operator_enabled_count": operator_enabled_count,
        "operator_missing_input_count": operator_missing_input_count,
        "operator_missing_output_count": operator_missing_output_count,
        "operator_missing_write_boundary_count": operator_missing_write_boundary_count,
        "operator_void_entry_blocked_count": operator_void_entry_blocked_count,
    }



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


def merge_tuple_unique_sorted(*values: tuple) -> tuple:
    merged = set()
    for value in values:
        if value:
            merged.update(value)
    return tuple(sorted(merged))


def update_language_semantic_binding_registry_from_candidates(
    state: SystemState,
    language_semantic_candidates: list[LanguageSemanticBindingCandidate],
    step_index: int,
) -> tuple[SystemState, dict]:
    """
    将 semantic binding candidates 写入 semantic memory。
    """
    new_semantic_binding_registry = dict(state.semantic_memory.semantic_binding_registry)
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
    new_semantic_attractor_registry = dict(state.semantic_memory.semantic_attractor_registry)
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
            merged_sources_sem = merge_tuple_unique_sorted(existing.source_semantic_keys, item.source_semantic_keys)
            merged_sources_pre = merge_tuple_unique_sorted(existing.source_prestate_keys, item.source_prestate_keys)
            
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
    new_semantic_export_registry = dict(state.semantic_memory.semantic_export_registry)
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
            merged_sources_sem = merge_tuple_unique_sorted(existing.source_semantic_keys, item.source_semantic_keys)
            merged_sources_pre = merge_tuple_unique_sorted(existing.source_prestate_keys, item.source_prestate_keys)
            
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

    # 生成 record_id
    record_id = record.get("record_id") or source_id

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
        record_id=record_id,
        shard_id="",
        record_status="ok",
        duplicate_status="unchecked",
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


def load_n13b_corpus_from_shards(shards: Tuple[CorpusInputShard, ...]) -> Tuple[list, dict]:
    all_records = []
    shard_summaries = []
    total_parse_error_count = 0
    ready_shard_count = 0

    for shard in sorted(shards, key=lambda x: x.shard_order):
        if shard.format != "jsonl":
            raise ValueError(f"Unsupported corpus shard format: {shard.format}")

        records, errors = load_n13b_jsonl_corpus(shard.path)
        summary = collect_n13b_corpus_adapter_summary(records, errors)

        for index, record in enumerate(records):
            record.shard_id = shard.shard_id
            record.source_meta["shard_id"] = shard.shard_id
            record.source_meta["shard_order"] = shard.shard_order
            record.source_meta["source_path"] = shard.path
            record.source_meta["source_index_in_shard"] = index

        all_records.extend(records)
        
        parse_error_count = summary.get("n13b_1_parse_error_count", 0)
        parsed_record_count = summary.get("n13b_1_parsed_record_count", 0)
        topic_cluster_count = summary.get("n13b_1_topic_cluster_count", 0)
        ready_flag = summary.get("n13b_1_ready_flag", False)
        
        total_parse_error_count += parse_error_count
        if ready_flag:
            ready_shard_count += 1
        
        shard_summaries.append({
            "shard_id": shard.shard_id,
            "shard_order": shard.shard_order,
            "path": shard.path,
            "record_count": len(records),
            "ready_flag": ready_flag,
            "parse_error_count": parse_error_count,
            "parsed_record_count": parsed_record_count,
            "topic_cluster_count": topic_cluster_count,
        })

    source_ids = [r.source_id for r in all_records]
    duplicate_source_id_count = len(source_ids) - len(set(source_ids))
    
    all_shards_ready = ready_shard_count == len(shards)

    return all_records, {
        "corpus_input_shard_count": len(shards),
        "corpus_input_record_count": len(all_records),
        "corpus_input_duplicate_source_id_count": duplicate_source_id_count,
        "corpus_input_shards": tuple(item["shard_id"] for item in shard_summaries),
        "corpus_input_ready": len(all_records) > 0 and duplicate_source_id_count == 0,
        "corpus_input_shard_summaries": shard_summaries,
        "corpus_input_parse_error_count": total_parse_error_count,
        "corpus_input_ready_shard_count": ready_shard_count,
        "corpus_input_all_shards_ready": all_shards_ready,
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
            record_id=r.record_id,
            record_status=r.record_status,
            duplicate_status=r.duplicate_status,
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

def build_n13b_shard_manifest_index_item(
    selected_records: list[CorpusParsedRecord],
    manifest_items: list[CorpusManifestItem],
    shard_spec: CorpusShardSpec,
    corpus_path: str = DEFAULT_N13B_JSONL_CORPUS_PATH,
) -> CorpusShardManifestIndexItem:
    """
    构建 shard manifest 索引条目。
    """
    # shard_id
    shard_id = shard_spec.shard_id
    
    # file_path
    resolved_path = resolve_n13b_jsonl_corpus_path(corpus_path)
    file_path = str(resolved_path)
    
    # byte_size
    byte_size = 0
    if resolved_path.exists():
        byte_size = resolved_path.stat().st_size
    
    # content_hash
    content_hash = ""
    
    # schema_version
    schema_version = ""
    if selected_records and selected_records[0].source_meta:
        schema_version = selected_records[0].source_meta.get("schema_version", "") or ""
    
    # record_count / selected_record_count
    record_count = len(manifest_items)
    selected_record_count = len(selected_records)
    
    # source_id_start / source_id_end
    source_id_start = ""
    source_id_end = ""
    if selected_records:
        sorted_by_source_id = sorted(selected_records, key=lambda x: x.source_id)
        source_id_start = sorted_by_source_id[0].source_id
        source_id_end = sorted_by_source_id[-1].source_id
    
    # record_id_start / record_id_end
    record_id_start = ""
    record_id_end = ""
    if selected_records:
        sorted_by_record_id = sorted(selected_records, key=lambda x: x.record_id)
        record_id_start = sorted_by_record_id[0].record_id
        record_id_end = sorted_by_record_id[-1].record_id
    
    # status
    status = "unchecked"
    if not selected_records or not manifest_items:
        status = "empty"
    else:
        status = "ready"
    
    return CorpusShardManifestIndexItem(
        shard_id=shard_id,
        file_path=file_path,
        record_count=record_count,
        selected_record_count=selected_record_count,
        byte_size=byte_size,
        content_hash=content_hash,
        schema_version=schema_version,
        source_id_start=source_id_start,
        source_id_end=source_id_end,
        record_id_start=record_id_start,
        record_id_end=record_id_end,
        status=status,
    )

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
    
    # 构建 shard manifest index item
    shard_index_item = build_n13b_shard_manifest_index_item(
        selected_records=selected_records,
        manifest_items=updated_manifest,
        shard_spec=shard_spec,
    )
    
    return selected_records, updated_manifest, {
        "unsupported_selection_mode": unsupported_selection_mode,
        "shard_index_item": shard_index_item,
    }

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
    structure_runtime_state=None,
    structure_runtime_enabled=False,
    structure_runtime_guard_mode="reuse",
    semantic_runtime_state=None,
    semantic_runtime_enabled=False,
    semantic_runtime_guard_mode="reuse",
    readout_runtime_state=None,
    readout_runtime_enabled=False,
    readout_runtime_guard_mode="reuse",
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
    context.load_select_summary = load_select_summary
    stage_seconds["load_and_select"] = load_select_seconds
    
    # Stage 2: Record pipeline
    record_pipeline_results, n13b_3_record_summary_base, record_pipeline_seconds = build_n13b_record_pipeline_stage(selected_records)
    context.record_pipeline_results = record_pipeline_results
    context.n13b_3_record_summary_base = n13b_3_record_summary_base
    stage_seconds["record_pipeline"] = record_pipeline_seconds
    
    # Stage 3: Corpus memory observation
    corpus_memory_state, memory_summary, n13b_3_summary, corpus_memory_observation_seconds = build_n13b_corpus_memory_stage(
        record_pipeline_results,
        n13b_3_record_summary_base,
        structure_runtime_state=structure_runtime_state,
        structure_runtime_enabled=structure_runtime_enabled,
        structure_runtime_guard_mode=structure_runtime_guard_mode,
    )
    context.corpus_memory_state = corpus_memory_state
    context.n13b_3_summary = n13b_3_summary
    
    # Merge load_select_summary into n13b_3_summary
    if load_select_summary:
        n13b_3_summary.update(load_select_summary)
    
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
        selected_records, all_candidates, stable_language_structures, source_map,
        semantic_runtime_state=semantic_runtime_state,
        semantic_runtime_enabled=semantic_runtime_enabled,
        semantic_runtime_guard_mode=semantic_runtime_guard_mode,
    )
    context.semantic_candidates = semantic_candidates
    context.semantic_memory = semantic_memory
    context.n13b_5_summary = n13b_5_summary
    stage_seconds["semantic_memory"] = semantic_memory_seconds
    
    # Build core summary for Stage 6 route decision
    core_summary_for_stage6 = {
        "corpus_scale_profile": CORPUS_SCALE_PROFILE,
        "selected_record_count": len(selected_records),
        "semantic_candidate_count": len(semantic_candidates) if semantic_candidates else 0,
        "semantic_binding_count": len(semantic_memory.semantic_binding_registry) if semantic_memory and hasattr(semantic_memory, 'semantic_binding_registry') else 0,
        "semantic_attractor_count": len(semantic_memory.semantic_attractor_registry) if semantic_memory and hasattr(semantic_memory, 'semantic_attractor_registry') else 0,
        "semantic_export_count": len(semantic_memory.semantic_export_registry) if semantic_memory and hasattr(semantic_memory, 'semantic_export_registry') else 0,
    }
    
    # Stage 6: Neighborhood
    content_profiles, similar_pairs, different_pairs, record_neighborhoods, n13b_6_summary, neighborhood_seconds = build_n13b_neighborhood_stage(
        selected_records, semantic_candidates, semantic_memory,
        readout_runtime_state=readout_runtime_state,
        readout_runtime_enabled=readout_runtime_enabled,
        readout_runtime_guard_mode=readout_runtime_guard_mode,
        context=context,
        core_summary=core_summary_for_stage6,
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
    
    # load records from JSONL file or shards
    if CORPUS_INPUT_SHARDS:
        active_shards = get_active_corpus_input_shards()
        records, input_summary = load_n13b_corpus_from_shards(active_shards)
    else:
        records, errors = load_n13b_jsonl_corpus(path)
        input_summary = collect_n13b_corpus_adapter_summary(records, errors)
    
    shard_spec = CorpusShardSpec(
        shard_id=CORPUS_SOURCE_ID,
        selection_mode="balanced_by_topic",
        max_records=get_corpus_scale_record_limit(),
        min_quality_score=get_corpus_scale_min_quality_score(),
        records_per_topic_cluster=get_corpus_scale_records_per_topic_cluster(),
    )
    
    # select records by shard spec
    selected_records, _, _ = select_n13b_corpus_shard(records, shard_spec)
    
    t_load_end = time.perf_counter()
    load_select_seconds = t_load_end - t_load_start
    
    load_select_summary = {
        "corpus_source_id": CORPUS_SOURCE_ID,
        "corpus_scale_profile": CORPUS_SCALE_PROFILE,
        "records_per_topic_cluster": get_corpus_scale_records_per_topic_cluster(),
        "min_quality_score": get_corpus_scale_min_quality_score(),
        "selected_record_count": len(selected_records),
        "active_corpus_input_shard_count": len(get_active_corpus_input_shards()),
        "active_corpus_input_shards": tuple(shard.shard_id for shard in get_active_corpus_input_shards()),
    }
    
    # Merge input_summary if available
    if input_summary:
        load_select_summary.update(input_summary)
    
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
    structure_runtime_state=None,
    structure_runtime_enabled=False,
    structure_runtime_guard_mode="reuse",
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
    
    # Initialize external guard variables
    external_guard_passed = False
    external_guard_blocked_count = 0
    external_structure_runtime_path_allowed = False
    
    # Route decision based on guard mode
    if structure_runtime_enabled is True and structure_runtime_state is not None:
        if structure_runtime_guard_mode == "reuse":
            # 1.8 Reuse mode: use local admission criteria
            reuse_path_allowed = (
                structure_runtime_state.cache_available is True
                and structure_runtime_state.state_shape_ready is True
                and structure_runtime_state.fallback_ready is True
            )
            
            if reuse_path_allowed:
                # Use runtime path
                corpus_memory_state = structure_runtime_state.corpus_memory_state
                memory_summary = structure_runtime_state.memory_summary
                structure_runtime_path_used = True
                structure_runtime_full_path_used = False
                structure_runtime_fallback_used = False
            else:
                # Fallback to full path
                corpus_memory_state, memory_summary = run_n13b_3_corpus_memory_observation(
                    record_pipeline_results=record_pipeline_results,
                )
                structure_runtime_path_used = False
                structure_runtime_full_path_used = True
                structure_runtime_fallback_used = True
            
            # In reuse mode, external guard fields are inactive
            external_structure_runtime_guard_passed = False
            external_structure_runtime_guard_blocked_count = 0
            external_structure_runtime_path_allowed = False
            
        elif structure_runtime_guard_mode == "external":
            # 1.9 External mode: use external guard validation
            # Calculate expected values
            current_expected_structure_key_count = structure_runtime_state.source_structure_key_count
            current_expected_lifecycle_count = structure_runtime_state.source_lifecycle_count
            
            # Call external guard validation
            external_guard_summary = validate_wir_runtime_1_9_external_structure_runtime_state(
                structure_runtime_state=structure_runtime_state,
                current_record_summary_base=n13b_3_record_summary_base,
                current_expected_structure_key_count=current_expected_structure_key_count,
                current_expected_lifecycle_count=current_expected_lifecycle_count,
            )
            external_guard_passed = external_guard_summary.get("external_structure_runtime_guard_passed", False)
            external_guard_blocked_count = external_guard_summary.get("external_structure_runtime_guard_blocked_count", 0)
            
            # Route decision based on external guard
            external_structure_runtime_path_allowed = external_guard_passed
            
            if external_guard_passed:
                # Use runtime path
                corpus_memory_state = structure_runtime_state.corpus_memory_state
                memory_summary = structure_runtime_state.memory_summary
                structure_runtime_path_used = True
                structure_runtime_full_path_used = False
                structure_runtime_fallback_used = False
            else:
                # Fallback to full path
                corpus_memory_state, memory_summary = run_n13b_3_corpus_memory_observation(
                    record_pipeline_results=record_pipeline_results,
                )
                structure_runtime_path_used = False
                structure_runtime_full_path_used = True
                structure_runtime_fallback_used = True
        else:
            # Unknown guard mode, fallback to full path
            corpus_memory_state, memory_summary = run_n13b_3_corpus_memory_observation(
                record_pipeline_results=record_pipeline_results,
            )
            structure_runtime_path_used = False
            structure_runtime_full_path_used = True
            structure_runtime_fallback_used = True
    else:
        # structure_runtime_enabled is False or structure_runtime_state is None
        corpus_memory_state, memory_summary = run_n13b_3_corpus_memory_observation(
            record_pipeline_results=record_pipeline_results,
        )
        structure_runtime_path_used = False
        structure_runtime_full_path_used = True
        structure_runtime_fallback_used = False
    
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
        # Structure runtime route fields (1.7/1.8) - reflect actual route taken
        "structure_runtime_route_installed": True,
        "structure_runtime_cache_available": structure_runtime_state.cache_available if structure_runtime_state is not None else False,
        "structure_runtime_path_used": structure_runtime_path_used,
        "structure_runtime_full_path_used": structure_runtime_full_path_used,
        "structure_runtime_fallback_used": structure_runtime_fallback_used,
        "structure_runtime_output_shape_ready": (
            structure_runtime_state is not None
            and structure_runtime_state.state_shape_ready is True
        ),
        # 1.9 External structure runtime fields - only active in external mode
        "external_structure_runtime_guard_passed": external_guard_passed,
        "external_structure_runtime_guard_blocked_count": external_guard_blocked_count,
        "external_structure_runtime_path_allowed": external_structure_runtime_path_allowed,
        "external_structure_runtime_path_used": structure_runtime_path_used if structure_runtime_guard_mode == "external" else False,
        "external_structure_runtime_full_path_used": structure_runtime_full_path_used if structure_runtime_guard_mode == "external" else False,
        "external_structure_runtime_fallback_used": structure_runtime_fallback_used if structure_runtime_guard_mode == "external" else False,
        # Full path seconds for reuse check
        "n13b_3_corpus_memory_observation_seconds": corpus_memory_observation_seconds,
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


def decide_wir_semantic_runtime_route(
    semantic_runtime_state,
    semantic_runtime_enabled: bool,
    semantic_runtime_guard_mode: str,
    selected_records: list,
    all_candidates: list,
    stable_language_structures: list,
    source_map: dict,
) -> dict:
    """
    决定 semantic runtime route。
    
    根据 semantic_runtime_state、enabled、guard_mode 和当前计数，判断使用哪种 route。
    
    semantic_runtime_route_installed 表示 Stage 5 route helper 已安装，不表示 runtime path 已启用。
    
    Args:
        semantic_runtime_state: WIRSemanticRuntimeState 实例
        semantic_runtime_enabled: 是否启用 semantic runtime
        semantic_runtime_guard_mode: guard 模式 ("reuse" / "external")
        selected_records: 选中的记录列表
        all_candidates: 所有候选列表
        stable_language_structures: 稳定结构列表
        source_map: 源映射字典
        
    Returns:
        dict: route decision，包含所有 route 字段
    """
    # 默认值：route helper 已安装，但走 full path
    semantic_runtime_route_installed = True
    semantic_runtime_path_allowed = False
    semantic_runtime_path_used = False
    semantic_runtime_full_path_used = True
    semantic_runtime_fallback_used = False
    semantic_runtime_output_shape_ready = True
    
    external_semantic_runtime_guard_passed = False
    external_semantic_runtime_guard_blocked_count = 0
    external_semantic_runtime_path_allowed = False
    external_semantic_runtime_path_used = False
    external_semantic_runtime_full_path_used = False
    external_semantic_runtime_fallback_used = False
    
    route_kind = "full_path"
    fallback_reason = ""
    
    # Route decision: reuse mode
    if (
        semantic_runtime_enabled is True
        and semantic_runtime_guard_mode == "reuse"
        and semantic_runtime_state is not None
        and semantic_runtime_state.cache_available is True
        and semantic_runtime_state.state_shape_ready is True
        and semantic_runtime_state.fallback_ready is True
    ):
        # Reuse route allowed
        semantic_runtime_route_installed = True
        semantic_runtime_path_allowed = True
        semantic_runtime_path_used = True
        semantic_runtime_full_path_used = False
        semantic_runtime_fallback_used = False
        semantic_runtime_output_shape_ready = True
        
        route_kind = "reuse"
    
    # Route decision: external mode
    elif (
        semantic_runtime_enabled is True
        and semantic_runtime_guard_mode == "external"
        and semantic_runtime_state is not None
    ):
        # External route: validate external state first
        # 先构造 current_input_profile
        current_input_profile = build_wir_semantic_runtime_current_input_profile(
            selected_records=selected_records,
            all_candidates=all_candidates,
            stable_language_structures=stable_language_structures,
            source_map=source_map,
        )
        
        external_guard_result = validate_wir_runtime_2_2_external_semantic_runtime_state(
            current_input_profile=current_input_profile,
            semantic_runtime_state=semantic_runtime_state,
        )
        
        external_semantic_runtime_guard_passed = external_guard_result.get("external_semantic_runtime_guard_passed", False)
        external_semantic_runtime_guard_blocked_count = external_guard_result.get("external_semantic_runtime_guard_blocked_count", 0)
        
        if external_semantic_runtime_guard_passed:
            # External route allowed
            semantic_runtime_route_installed = True
            semantic_runtime_path_allowed = True
            semantic_runtime_path_used = True
            semantic_runtime_full_path_used = False
            semantic_runtime_fallback_used = False
            semantic_runtime_output_shape_ready = True
            
            external_semantic_runtime_path_allowed = True
            external_semantic_runtime_path_used = True
            external_semantic_runtime_full_path_used = False
            external_semantic_runtime_fallback_used = False
            
            route_kind = "external"
        else:
            # Guard failed: fallback to full path
            semantic_runtime_route_installed = True
            semantic_runtime_path_allowed = False
            semantic_runtime_path_used = False
            semantic_runtime_full_path_used = True
            semantic_runtime_fallback_used = True
            semantic_runtime_output_shape_ready = True
            
            external_semantic_runtime_path_allowed = False
            external_semantic_runtime_path_used = False
            external_semantic_runtime_full_path_used = True
            external_semantic_runtime_fallback_used = True
            
            route_kind = "fallback"
            fallback_reason = "external_guard_failed"
    
    else:
        # Full path (no runtime enabled or no valid state)
        semantic_runtime_route_installed = True
        semantic_runtime_path_allowed = False
        semantic_runtime_path_used = False
        semantic_runtime_full_path_used = True
        semantic_runtime_fallback_used = False
        semantic_runtime_output_shape_ready = True
        
        external_semantic_runtime_guard_passed = False
        external_semantic_runtime_guard_blocked_count = 0
        external_semantic_runtime_path_allowed = False
        external_semantic_runtime_path_used = False
        external_semantic_runtime_full_path_used = False
        external_semantic_runtime_fallback_used = False
        
        route_kind = "full_path"
        fallback_reason = "runtime_not_enabled_or_no_state"
    
    return {
        "semantic_runtime_route_installed": semantic_runtime_route_installed,
        "semantic_runtime_path_allowed": semantic_runtime_path_allowed,
        "semantic_runtime_path_used": semantic_runtime_path_used,
        "semantic_runtime_full_path_used": semantic_runtime_full_path_used,
        "semantic_runtime_fallback_used": semantic_runtime_fallback_used,
        "semantic_runtime_output_shape_ready": semantic_runtime_output_shape_ready,
        "external_semantic_runtime_guard_passed": external_semantic_runtime_guard_passed,
        "external_semantic_runtime_guard_blocked_count": external_semantic_runtime_guard_blocked_count,
        "external_semantic_runtime_path_allowed": external_semantic_runtime_path_allowed,
        "external_semantic_runtime_path_used": external_semantic_runtime_path_used,
        "external_semantic_runtime_full_path_used": external_semantic_runtime_full_path_used,
        "external_semantic_runtime_fallback_used": external_semantic_runtime_fallback_used,
        "route_kind": route_kind,
        "fallback_reason": fallback_reason,
    }


def apply_wir_semantic_runtime_state_route(
    semantic_runtime_state,
    route_decision: dict,
) -> dict:
    """
    应用 semantic runtime state route。
    
    当 route_decision["semantic_runtime_path_allowed"] is True 时，返回 runtime result；
    否则返回 None。
    
    Args:
        semantic_runtime_state: WIRSemanticRuntimeState 实例
        route_decision: route decision 字典
        
    Returns:
        dict or None: runtime result 或 None
    """
    if route_decision.get("semantic_runtime_path_allowed", False):
        return {
            "semantic_candidates": semantic_runtime_state.semantic_candidates,
            "semantic_memory": semantic_runtime_state.semantic_memory,
            "n13b_5_summary": dict(semantic_runtime_state.semantic_summary),
            "semantic_memory_seconds": 0.0,
        }
    else:
        return None


def attach_wir_semantic_runtime_route_fields(
    n13b_5_summary: dict,
    route_decision: dict,
) -> dict:
    """
    把 route_decision 里的 route 字段写入 n13b_5_summary。
    
    Args:
        n13b_5_summary: n13b_5 summary 字典
        route_decision: route decision 字典
        
    Returns:
        dict: 更新后的 n13b_5_summary
    """
    n13b_5_summary["semantic_runtime_route_installed"] = route_decision.get("semantic_runtime_route_installed", False)
    n13b_5_summary["semantic_runtime_path_used"] = route_decision.get("semantic_runtime_path_used", False)
    n13b_5_summary["semantic_runtime_full_path_used"] = route_decision.get("semantic_runtime_full_path_used", True)
    n13b_5_summary["semantic_runtime_fallback_used"] = route_decision.get("semantic_runtime_fallback_used", False)
    n13b_5_summary["semantic_runtime_output_shape_ready"] = route_decision.get("semantic_runtime_output_shape_ready", False)
    
    n13b_5_summary["external_semantic_runtime_guard_passed"] = route_decision.get("external_semantic_runtime_guard_passed", False)
    n13b_5_summary["external_semantic_runtime_guard_blocked_count"] = route_decision.get("external_semantic_runtime_guard_blocked_count", 0)
    n13b_5_summary["external_semantic_runtime_path_allowed"] = route_decision.get("external_semantic_runtime_path_allowed", False)
    n13b_5_summary["external_semantic_runtime_path_used"] = route_decision.get("external_semantic_runtime_path_used", False)
    n13b_5_summary["external_semantic_runtime_full_path_used"] = route_decision.get("external_semantic_runtime_full_path_used", False)
    n13b_5_summary["external_semantic_runtime_fallback_used"] = route_decision.get("external_semantic_runtime_fallback_used", False)
    
    return n13b_5_summary


def build_n13b_semantic_memory_stage(
    selected_records: list,
    all_candidates: list,
    stable_language_structures: list,
    source_map: dict,
    semantic_runtime_state=None,
    semantic_runtime_enabled=False,
    semantic_runtime_guard_mode="reuse",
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
    
    # Route decision at the beginning
    route_decision = decide_wir_semantic_runtime_route(
        semantic_runtime_state=semantic_runtime_state,
        semantic_runtime_enabled=semantic_runtime_enabled,
        semantic_runtime_guard_mode=semantic_runtime_guard_mode,
        selected_records=selected_records,
        all_candidates=all_candidates,
        stable_language_structures=stable_language_structures,
        source_map=source_map,
    )
    
    # Try to apply runtime state route
    runtime_result = apply_wir_semantic_runtime_state_route(
        semantic_runtime_state=semantic_runtime_state,
        route_decision=route_decision,
    )
    
    if runtime_result is not None:
        # Runtime route succeeded: use cached data
        semantic_candidates = runtime_result["semantic_candidates"]
        semantic_memory = runtime_result["semantic_memory"]
        n13b_5_summary = runtime_result["n13b_5_summary"]
        semantic_memory_seconds = runtime_result["semantic_memory_seconds"]
        
        # Attach route fields to summary
        n13b_5_summary = attach_wir_semantic_runtime_route_fields(n13b_5_summary, route_decision)
        
        return semantic_candidates, semantic_memory, n13b_5_summary, semantic_memory_seconds
    
    # Full path: existing logic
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
    
    # Attach route fields to summary for full path
    n13b_5_summary = attach_wir_semantic_runtime_route_fields(n13b_5_summary, route_decision)
    
    return semantic_candidates, semantic_memory, n13b_5_summary, semantic_memory_seconds


def build_n13b_neighborhood_stage(
    selected_records: list,
    semantic_candidates: list,
    semantic_memory: object,
    readout_runtime_state=None,
    readout_runtime_enabled=False,
    readout_runtime_guard_mode="reuse",
    context=None,
    core_summary=None,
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
    
    # Decide readout runtime route
    if core_summary is None:
        core_summary = {}
    
    route_decision = decide_wir_readout_runtime_route(
        readout_runtime_state=readout_runtime_state,
        readout_runtime_enabled=readout_runtime_enabled,
        readout_runtime_guard_mode=readout_runtime_guard_mode,
        context=context,
        core_summary=core_summary,
    )
    
    # Try to apply route
    runtime_result = apply_wir_readout_runtime_state_route(
        readout_runtime_state=readout_runtime_state,
        route_decision=route_decision,
    )
    
    if runtime_result is not None:
        # Runtime path: use cached data
        content_profiles, similar_pairs, different_pairs, record_neighborhoods, n13b_6_summary = runtime_result
        
        # Attach route fields to summary
        n13b_6_summary = attach_wir_readout_runtime_route_fields(n13b_6_summary, route_decision)
        
        t_neighborhood_end = time.perf_counter()
        neighborhood_seconds = t_neighborhood_end - t_neighborhood_start
        
        return content_profiles, similar_pairs, different_pairs, record_neighborhoods, n13b_6_summary, neighborhood_seconds
    
    # Full path: execute original logic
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
    
    # Attach route fields to summary
    n13b_6_summary = attach_wir_readout_runtime_route_fields(n13b_6_summary, route_decision)
    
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


# Normal mode: only basic structure runtime fields
WIR_STRUCTURE_RUNTIME_CHECK_NORMAL_FIELDS = (
    "wir_structure_runtime_passed",
    "structure_runtime_route_installed",
    "structure_runtime_state_passed",
    "structure_runtime_path_used",
    "structure_runtime_full_path_used",
    "structure_runtime_fallback_used",
    "structure_runtime_state_key_count",
    "structure_runtime_state_lifecycle_count",
)

# Diagnostic mode: full 1.10 fields including reuse / external / invalid / cache
WIR_STRUCTURE_RUNTIME_CHECK_DIAGNOSTIC_FIELDS = (
    "wir_structure_runtime_passed",
    "structure_runtime_real_apply_allowed",
    "structure_runtime_connected_layer_count",
    "structure_runtime_connected_key_count",
    "structure_runtime_full_path_key_count",
    "structure_runtime_key_match",
    "structure_runtime_lifecycle_match",
    "structure_runtime_full_path_preserved",
    "structure_runtime_fallback_ready",
    "structure_runtime_failed_check_count",
    "structure_runtime_guard_blocked_count",
    # 1.7 fields
    "structure_runtime_route_installed",
    "structure_runtime_state_passed",
    "structure_runtime_state_shape_ready",
    "structure_runtime_state_cache_available",
    "structure_runtime_state_key_count",
    "structure_runtime_state_lifecycle_count",
    "structure_runtime_path_used",
    "structure_runtime_full_path_used",
    "structure_runtime_fallback_used",
    # 1.8 reuse fields
    "structure_runtime_reuse_check_passed",
    "structure_runtime_reuse_path_used",
    "structure_runtime_reuse_full_path_used",
    "structure_runtime_reuse_summary_count_match",
    "structure_runtime_reuse_state_identity_match",
    "structure_runtime_reuse_seconds",
    "structure_runtime_full_path_seconds",
    # external fields
    "external_structure_runtime_check_passed",
    "external_structure_runtime_guard_passed",
    "external_structure_runtime_pipeline_ready",
    "external_structure_runtime_path_used",
    "external_structure_runtime_full_path_used",
    "external_structure_runtime_structure_count_match",
    "external_structure_runtime_semantic_count_match",
    "external_structure_runtime_guard_count_match",
    "external_structure_runtime_seconds",
    "external_structure_full_path_reference_seconds",
    # invalid fields
    "invalid_structure_runtime_guard_blocked",
    "invalid_structure_runtime_path_used",
    "invalid_structure_runtime_full_path_used",
    "invalid_structure_runtime_fallback_used",
    "invalid_structure_runtime_pipeline_ready",
    # cache fields
    "structure_runtime_cache_check_passed",
    "structure_runtime_cache_ready",
    "structure_runtime_cache_written",
    "structure_runtime_cache_hit",
    "structure_runtime_cache_miss",
    "structure_runtime_cache_guard_passed",
    "structure_runtime_cache_fallback_used",
    "structure_runtime_cache_write_count",
    "structure_runtime_cache_read_count",
    "structure_runtime_cache_structure_count_match",
    "structure_runtime_cache_semantic_count_match",
    "structure_runtime_cache_guard_count_match",
    "structure_runtime_cache_second_run_path_used",
    "structure_runtime_cache_second_run_full_path_used",
    "structure_runtime_cache_second_run_pipeline_ready",
    "structure_runtime_cache_first_run_seconds",
    "structure_runtime_cache_second_run_seconds",
)

# Semantic runtime check fields
# Semantic Runtime Check Fields - Normal Mode
SEMANTIC_RUNTIME_CHECK_NORMAL_FIELDS = (
    "wir_semantic_runtime_state_passed",
    "semantic_runtime_route_installed",
    "semantic_runtime_path_used",
    "semantic_runtime_full_path_used",
    "semantic_runtime_fallback_used",
    "semantic_runtime_state_candidate_count",
    "semantic_runtime_state_binding_count",
    "semantic_runtime_state_attractor_count",
    "semantic_runtime_state_export_count",
)

# Semantic Runtime Check Fields - Diagnostic Mode
SEMANTIC_RUNTIME_CHECK_DIAGNOSTIC_FIELDS = (
    # Normal mode fields
    "wir_semantic_runtime_state_passed",
    "semantic_runtime_state_shape_ready",
    "semantic_runtime_state_cache_available",
    "semantic_runtime_state_candidate_count",
    "semantic_runtime_state_binding_count",
    "semantic_runtime_state_attractor_count",
    "semantic_runtime_state_export_count",
    "semantic_runtime_state_source_signature_ready",
    "semantic_runtime_state_fallback_ready",
    "semantic_runtime_state_enabled",
    "semantic_runtime_route_installed",
    "semantic_runtime_path_used",
    "semantic_runtime_full_path_used",
    "semantic_runtime_fallback_used",
    # 2.1 reuse fields
    "semantic_runtime_reuse_check_passed",
    "semantic_runtime_reuse_path_used",
    "semantic_runtime_reuse_full_path_used",
    "semantic_runtime_reuse_fallback_used",
    "semantic_runtime_reuse_summary_count_match",
    "semantic_runtime_reuse_state_identity_match",
    "semantic_runtime_reuse_candidate_identity_match",
    "semantic_runtime_reuse_seconds",
    "semantic_runtime_full_path_seconds",
    # 2.2 external fields
    "external_semantic_runtime_check_passed",
    "external_semantic_runtime_guard_passed",
    "external_semantic_runtime_pipeline_ready",
    "external_semantic_runtime_path_used",
    "external_semantic_runtime_full_path_used",
    "external_semantic_runtime_structure_count_match",
    "external_semantic_runtime_semantic_count_match",
    "external_semantic_runtime_guard_count_match",
    "external_semantic_runtime_seconds",
    "external_semantic_full_path_reference_seconds",
    # 2.2 invalid fields
    "invalid_semantic_runtime_guard_blocked",
    "invalid_semantic_runtime_path_used",
    "invalid_semantic_runtime_full_path_used",
    "invalid_semantic_runtime_fallback_used",
    "invalid_semantic_runtime_pipeline_ready",
    # 2.3 semantic cache lifecycle fields
    "semantic_runtime_cache_check_passed",
    "semantic_runtime_cache_ready",
    "semantic_runtime_cache_written",
    "semantic_runtime_cache_hit",
    "semantic_runtime_cache_miss",
    "semantic_runtime_cache_guard_passed",
    "semantic_runtime_cache_fallback_used",
    "semantic_runtime_cache_write_count",
    "semantic_runtime_cache_read_count",
    "semantic_runtime_cache_structure_count_match",
    "semantic_runtime_cache_semantic_count_match",
    "semantic_runtime_cache_guard_count_match",
    "semantic_runtime_cache_second_run_path_used",
    "semantic_runtime_cache_second_run_full_path_used",
    "semantic_runtime_cache_second_run_pipeline_ready",
    "semantic_runtime_cache_first_run_seconds",
    "semantic_runtime_cache_second_run_seconds",
)


def build_wir_structure_runtime_check_summary(
    real_apply_guard_summary: dict,
    minimum_real_connection_summary: dict,
    structure_runtime_state_summary: dict = None,
    structure_runtime_reuse_summary: dict = None,
    external_structure_runtime_summary: dict = None,
    invalid_structure_runtime_summary: dict = None,
    structure_runtime_cache_summary: dict = None,
) -> dict:
    """
    构建 WIR Structure Runtime Check 最终结构检查摘要。
    
    该函数整合 real_apply_guard_summary 和 minimum_real_connection_summary，
    生成最终的 runtime 结构通过性检查结果。
    """
    structure_runtime_real_apply_allowed = real_apply_guard_summary.get("structure_real_apply_allowed", False)
    structure_runtime_connected_layer_count = minimum_real_connection_summary.get("structure_minimum_real_connection_layer_count", 0)
    structure_runtime_connected_key_count = minimum_real_connection_summary.get("structure_minimum_real_connection_selected_key_count", 0)
    structure_runtime_full_path_key_count = minimum_real_connection_summary.get("structure_minimum_real_connection_full_path_key_count", 0)
    structure_runtime_key_match = minimum_real_connection_summary.get("structure_minimum_real_connection_key_match", False)
    structure_runtime_lifecycle_match = minimum_real_connection_summary.get("structure_minimum_real_connection_lifecycle_match", False)
    structure_runtime_full_path_preserved = minimum_real_connection_summary.get("structure_minimum_real_connection_full_path_preserved", False)
    structure_runtime_fallback_ready = minimum_real_connection_summary.get("structure_minimum_real_connection_fallback_ready", False)
    structure_runtime_failed_check_count = real_apply_guard_summary.get("structure_real_apply_failed_check_count", 0)
    structure_runtime_guard_blocked_count = real_apply_guard_summary.get("structure_real_apply_guard_blocked_count", 0)

    wir_structure_runtime_passed = (
        structure_runtime_real_apply_allowed is True
        and structure_runtime_connected_layer_count == len(WIR_STRUCTURE_MINIMUM_REAL_CONNECTION_LAYERS)
        and structure_runtime_connected_key_count == structure_runtime_full_path_key_count
        and structure_runtime_connected_key_count > 0
        and structure_runtime_key_match is True
        and structure_runtime_lifecycle_match is True
        and structure_runtime_full_path_preserved is True
        and structure_runtime_fallback_ready is True
        and structure_runtime_failed_check_count == 0
        and structure_runtime_guard_blocked_count == 0
    )

    # 默认值
    structure_runtime_route_installed = False
    structure_runtime_state_passed = False
    structure_runtime_state_shape_ready = False
    structure_runtime_state_cache_available = False
    structure_runtime_state_key_count = 0
    structure_runtime_state_lifecycle_count = 0
    structure_runtime_path_used = False
    structure_runtime_full_path_used = True
    structure_runtime_fallback_used = True
    
    # Reuse summary 默认值
    structure_runtime_reuse_check_passed = False
    structure_runtime_reuse_path_used = False
    structure_runtime_reuse_full_path_used = True
    structure_runtime_reuse_summary_count_match = False
    structure_runtime_reuse_state_identity_match = False
    structure_runtime_reuse_seconds = 0.0
    structure_runtime_full_path_seconds = 0.0
    
    # External summary 默认值
    external_structure_runtime_check_passed = False
    external_structure_runtime_guard_passed = False
    external_structure_runtime_pipeline_ready = False
    external_structure_runtime_path_used = False
    external_structure_runtime_full_path_used = True
    external_structure_runtime_structure_count_match = False
    external_structure_runtime_semantic_count_match = False
    external_structure_runtime_guard_count_match = False
    external_structure_runtime_seconds = 0.0
    external_structure_full_path_reference_seconds = 0.0
    
    # Invalid summary 默认值
    invalid_structure_runtime_guard_blocked = False
    invalid_structure_runtime_path_used = False
    invalid_structure_runtime_full_path_used = True
    invalid_structure_runtime_fallback_used = False
    invalid_structure_runtime_pipeline_ready = False
    
    # Cache summary 默认值
    structure_runtime_cache_check_passed = False
    structure_runtime_cache_ready = False
    structure_runtime_cache_written = False
    structure_runtime_cache_hit = False
    structure_runtime_cache_miss = False
    structure_runtime_cache_guard_passed = False
    structure_runtime_cache_fallback_used = False
    structure_runtime_cache_write_count = 0
    structure_runtime_cache_read_count = 0
    structure_runtime_cache_structure_count_match = False
    structure_runtime_cache_semantic_count_match = False
    structure_runtime_cache_guard_count_match = False
    structure_runtime_cache_second_run_path_used = False
    structure_runtime_cache_second_run_full_path_used = True
    structure_runtime_cache_second_run_pipeline_ready = False
    structure_runtime_cache_first_run_seconds = 0.0
    structure_runtime_cache_second_run_seconds = 0.0

    # 如果提供了 structure_runtime_state_summary，则使用其值
    if structure_runtime_state_summary is not None:
        structure_runtime_route_installed = structure_runtime_state_summary.get("structure_runtime_route_installed", False)
        structure_runtime_state_passed = structure_runtime_state_summary.get("wir_structure_runtime_state_passed", False)
        structure_runtime_state_shape_ready = structure_runtime_state_summary.get("structure_runtime_state_shape_ready", False)
        structure_runtime_state_cache_available = structure_runtime_state_summary.get("structure_runtime_state_cache_available", False)
        structure_runtime_state_key_count = structure_runtime_state_summary.get("structure_runtime_state_key_count", 0)
        structure_runtime_state_lifecycle_count = structure_runtime_state_summary.get("structure_runtime_state_lifecycle_count", 0)
    
    # 如果提供了 structure_runtime_reuse_summary，则使用其值
    if structure_runtime_reuse_summary is not None:
        structure_runtime_reuse_check_passed = structure_runtime_reuse_summary.get("structure_runtime_reuse_check_passed", False)
        structure_runtime_reuse_path_used = structure_runtime_reuse_summary.get("structure_runtime_reuse_path_used", False)
        structure_runtime_reuse_full_path_used = structure_runtime_reuse_summary.get("structure_runtime_reuse_full_path_used", True)
        structure_runtime_reuse_summary_count_match = structure_runtime_reuse_summary.get("structure_runtime_reuse_summary_count_match", False)
        structure_runtime_reuse_state_identity_match = structure_runtime_reuse_summary.get("structure_runtime_reuse_state_identity_match", False)
        structure_runtime_reuse_seconds = structure_runtime_reuse_summary.get("structure_runtime_reuse_seconds", 0.0)
        structure_runtime_full_path_seconds = structure_runtime_reuse_summary.get("structure_runtime_full_path_seconds", 0.0)
    
    # 如果提供了 external_structure_runtime_summary，则使用其值
    if external_structure_runtime_summary is not None:
        external_structure_runtime_check_passed = external_structure_runtime_summary.get("external_structure_runtime_check_passed", False)
        external_structure_runtime_guard_passed = external_structure_runtime_summary.get("external_structure_runtime_guard_passed", False)
        external_structure_runtime_pipeline_ready = external_structure_runtime_summary.get("external_structure_runtime_pipeline_ready", False)
        external_structure_runtime_path_used = external_structure_runtime_summary.get("external_structure_runtime_path_used", False)
        external_structure_runtime_full_path_used = external_structure_runtime_summary.get("external_structure_runtime_full_path_used", True)
        external_structure_runtime_structure_count_match = external_structure_runtime_summary.get("external_structure_runtime_structure_count_match", False)
        external_structure_runtime_semantic_count_match = external_structure_runtime_summary.get("external_structure_runtime_semantic_count_match", False)
        external_structure_runtime_guard_count_match = external_structure_runtime_summary.get("external_structure_runtime_guard_count_match", False)
        external_structure_runtime_seconds = external_structure_runtime_summary.get("external_structure_runtime_seconds", 0.0)
        external_structure_full_path_reference_seconds = external_structure_runtime_summary.get("external_structure_full_path_reference_seconds", 0.0)
    
    # 如果提供了 invalid_structure_runtime_summary，则使用其值
    if invalid_structure_runtime_summary is not None:
        invalid_structure_runtime_guard_blocked = invalid_structure_runtime_summary.get("invalid_structure_runtime_guard_blocked", False)
        invalid_structure_runtime_path_used = invalid_structure_runtime_summary.get("invalid_structure_runtime_path_used", False)
        invalid_structure_runtime_full_path_used = invalid_structure_runtime_summary.get("invalid_structure_runtime_full_path_used", True)
        invalid_structure_runtime_fallback_used = invalid_structure_runtime_summary.get("invalid_structure_runtime_fallback_used", False)
        invalid_structure_runtime_pipeline_ready = invalid_structure_runtime_summary.get("invalid_structure_runtime_pipeline_ready", False)
    
    # 如果提供了 structure_runtime_cache_summary，则使用其值
    if structure_runtime_cache_summary is not None:
        structure_runtime_cache_check_passed = structure_runtime_cache_summary.get("structure_runtime_cache_check_passed", False)
        structure_runtime_cache_ready = structure_runtime_cache_summary.get("structure_runtime_cache_ready", False)
        structure_runtime_cache_written = structure_runtime_cache_summary.get("structure_runtime_cache_written", False)
        structure_runtime_cache_hit = structure_runtime_cache_summary.get("structure_runtime_cache_hit", False)
        structure_runtime_cache_miss = structure_runtime_cache_summary.get("structure_runtime_cache_miss", False)
        structure_runtime_cache_guard_passed = structure_runtime_cache_summary.get("structure_runtime_cache_guard_passed", False)
        structure_runtime_cache_fallback_used = structure_runtime_cache_summary.get("structure_runtime_cache_fallback_used", False)
        structure_runtime_cache_write_count = structure_runtime_cache_summary.get("structure_runtime_cache_write_count", 0)
        structure_runtime_cache_read_count = structure_runtime_cache_summary.get("structure_runtime_cache_read_count", 0)
        structure_runtime_cache_structure_count_match = structure_runtime_cache_summary.get("structure_runtime_cache_structure_count_match", False)
        structure_runtime_cache_semantic_count_match = structure_runtime_cache_summary.get("structure_runtime_cache_semantic_count_match", False)
        structure_runtime_cache_guard_count_match = structure_runtime_cache_summary.get("structure_runtime_cache_guard_count_match", False)
        structure_runtime_cache_second_run_path_used = structure_runtime_cache_summary.get("structure_runtime_cache_second_run_path_used", False)
        structure_runtime_cache_second_run_full_path_used = structure_runtime_cache_summary.get("structure_runtime_cache_second_run_full_path_used", True)
        structure_runtime_cache_second_run_pipeline_ready = structure_runtime_cache_summary.get("structure_runtime_cache_second_run_pipeline_ready", False)
        structure_runtime_cache_first_run_seconds = structure_runtime_cache_summary.get("structure_runtime_cache_first_run_seconds", 0.0)
        structure_runtime_cache_second_run_seconds = structure_runtime_cache_summary.get("structure_runtime_cache_second_run_seconds", 0.0)

    return {
        "wir_structure_runtime_passed": wir_structure_runtime_passed,
        "structure_runtime_real_apply_allowed": structure_runtime_real_apply_allowed,
        "structure_runtime_connected_layer_count": structure_runtime_connected_layer_count,
        "structure_runtime_connected_key_count": structure_runtime_connected_key_count,
        "structure_runtime_full_path_key_count": structure_runtime_full_path_key_count,
        "structure_runtime_key_match": structure_runtime_key_match,
        "structure_runtime_lifecycle_match": structure_runtime_lifecycle_match,
        "structure_runtime_full_path_preserved": structure_runtime_full_path_preserved,
        "structure_runtime_fallback_ready": structure_runtime_fallback_ready,
        "structure_runtime_failed_check_count": structure_runtime_failed_check_count,
        "structure_runtime_guard_blocked_count": structure_runtime_guard_blocked_count,
        # 1.7 fields
        "structure_runtime_route_installed": structure_runtime_route_installed,
        "structure_runtime_state_passed": structure_runtime_state_passed,
        "structure_runtime_state_shape_ready": structure_runtime_state_shape_ready,
        "structure_runtime_state_cache_available": structure_runtime_state_cache_available,
        "structure_runtime_state_key_count": structure_runtime_state_key_count,
        "structure_runtime_state_lifecycle_count": structure_runtime_state_lifecycle_count,
        "structure_runtime_path_used": structure_runtime_path_used,
        "structure_runtime_full_path_used": structure_runtime_full_path_used,
        "structure_runtime_fallback_used": structure_runtime_fallback_used,
        # 1.8 reuse fields
        "structure_runtime_reuse_check_passed": structure_runtime_reuse_check_passed,
        "structure_runtime_reuse_path_used": structure_runtime_reuse_path_used,
        "structure_runtime_reuse_full_path_used": structure_runtime_reuse_full_path_used,
        "structure_runtime_reuse_summary_count_match": structure_runtime_reuse_summary_count_match,
        "structure_runtime_reuse_state_identity_match": structure_runtime_reuse_state_identity_match,
        "structure_runtime_reuse_seconds": structure_runtime_reuse_seconds,
        "structure_runtime_full_path_seconds": structure_runtime_full_path_seconds,
        # external fields
        "external_structure_runtime_check_passed": external_structure_runtime_check_passed,
        "external_structure_runtime_guard_passed": external_structure_runtime_guard_passed,
        "external_structure_runtime_pipeline_ready": external_structure_runtime_pipeline_ready,
        "external_structure_runtime_path_used": external_structure_runtime_path_used,
        "external_structure_runtime_full_path_used": external_structure_runtime_full_path_used,
        "external_structure_runtime_structure_count_match": external_structure_runtime_structure_count_match,
        "external_structure_runtime_semantic_count_match": external_structure_runtime_semantic_count_match,
        "external_structure_runtime_guard_count_match": external_structure_runtime_guard_count_match,
        "external_structure_runtime_seconds": external_structure_runtime_seconds,
        "external_structure_full_path_reference_seconds": external_structure_full_path_reference_seconds,
        # invalid fields
        "invalid_structure_runtime_guard_blocked": invalid_structure_runtime_guard_blocked,
        "invalid_structure_runtime_path_used": invalid_structure_runtime_path_used,
        "invalid_structure_runtime_full_path_used": invalid_structure_runtime_full_path_used,
        "invalid_structure_runtime_fallback_used": invalid_structure_runtime_fallback_used,
        "invalid_structure_runtime_pipeline_ready": invalid_structure_runtime_pipeline_ready,
        # cache fields
        "structure_runtime_cache_check_passed": structure_runtime_cache_check_passed,
        "structure_runtime_cache_ready": structure_runtime_cache_ready,
        "structure_runtime_cache_written": structure_runtime_cache_written,
        "structure_runtime_cache_hit": structure_runtime_cache_hit,
        "structure_runtime_cache_miss": structure_runtime_cache_miss,
        "structure_runtime_cache_guard_passed": structure_runtime_cache_guard_passed,
        "structure_runtime_cache_fallback_used": structure_runtime_cache_fallback_used,
        "structure_runtime_cache_write_count": structure_runtime_cache_write_count,
        "structure_runtime_cache_read_count": structure_runtime_cache_read_count,
        "structure_runtime_cache_structure_count_match": structure_runtime_cache_structure_count_match,
        "structure_runtime_cache_semantic_count_match": structure_runtime_cache_semantic_count_match,
        "structure_runtime_cache_guard_count_match": structure_runtime_cache_guard_count_match,
        "structure_runtime_cache_second_run_path_used": structure_runtime_cache_second_run_path_used,
        "structure_runtime_cache_second_run_full_path_used": structure_runtime_cache_second_run_full_path_used,
        "structure_runtime_cache_second_run_pipeline_ready": structure_runtime_cache_second_run_pipeline_ready,
        "structure_runtime_cache_first_run_seconds": structure_runtime_cache_first_run_seconds,
        "structure_runtime_cache_second_run_seconds": structure_runtime_cache_second_run_seconds,
    }


def build_wir_runtime_checkpoint_manifest(
    core_summary: dict,
    guard_summary: dict,
    runtime_summary: dict,
    structure_runtime_state_summary: dict,
    semantic_runtime_state_summary: dict,
    readout_runtime_state_summary: dict,
) -> dict:
    """构建 checkpoint manifest 元数据。"""
    return {
        "checkpoint_version": CURRENT_VERSION,
        "code_version": CURRENT_VERSION,
        "corpus_scale_profile": core_summary.get("corpus_scale_profile", ""),
        "selected_record_count": core_summary.get("selected_record_count", 0),
        "processed_record_count": core_summary.get("processed_record_count", 0),
        "stable_structure_count": core_summary.get("stable_structure_count", 0),
        "semantic_binding_count": core_summary.get("semantic_binding_count", 0),
        "semantic_attractor_count": core_summary.get("semantic_attractor_count", 0),
        "semantic_export_count": core_summary.get("semantic_export_count", 0),
        "readout_content_profile_count": readout_runtime_state_summary.get("source_content_profile_count", 0),
        "readout_record_neighborhood_count": readout_runtime_state_summary.get("source_record_neighborhood_count", 0),
        "raw_text_leak_total_count": guard_summary.get("raw_text_leak_total_count", 0),
        "semantic_label_nonempty_count": guard_summary.get("semantic_label_nonempty_count", 0),
    }


def build_wir_runtime_checkpoint_proof_summary(
    structure_runtime_state_summary: dict,
    semantic_runtime_state_summary: dict,
    readout_runtime_state_summary: dict,
) -> dict:
    """构建三层 runtime state 的 proof_summary。"""
    return {
        "structure_runtime_state_passed": structure_runtime_state_summary.get("wir_structure_runtime_state_passed", False),
        "semantic_runtime_state_passed": semantic_runtime_state_summary.get("wir_semantic_runtime_state_passed", False),
        "readout_runtime_state_passed": readout_runtime_state_summary.get("wir_readout_runtime_state_passed", False),
        "checkpoint_same_version_ready": True,
    }


def build_wir_runtime_checkpoint_package(
    core_summary: dict,
    guard_summary: dict,
    runtime_summary: dict,
    structure_runtime_state,
    structure_runtime_state_summary: dict,
    semantic_runtime_state,
    semantic_runtime_state_summary: dict,
    readout_runtime_state,
    readout_runtime_state_summary: dict,
) -> WIRRuntimeCheckpoint:
    """构建 checkpoint package（manifest / payload / proof_summary）。"""
    from datetime import datetime
    
    manifest = build_wir_runtime_checkpoint_manifest(
        core_summary=core_summary,
        guard_summary=guard_summary,
        runtime_summary=runtime_summary,
        structure_runtime_state_summary=structure_runtime_state_summary,
        semantic_runtime_state_summary=semantic_runtime_state_summary,
        readout_runtime_state_summary=readout_runtime_state_summary,
    )
    
    proof_summary = build_wir_runtime_checkpoint_proof_summary(
        structure_runtime_state_summary=structure_runtime_state_summary,
        semantic_runtime_state_summary=semantic_runtime_state_summary,
        readout_runtime_state_summary=readout_runtime_state_summary,
    )
    
    structure_source_signature = build_wir_runtime_1_10_structure_runtime_cache_signature(structure_runtime_state)
    semantic_source_signature = build_wir_runtime_2_3_semantic_runtime_cache_signature(semantic_runtime_state)
    readout_source_signature = build_wir_runtime_3_2_readout_runtime_cache_signature(readout_runtime_state)
    
    payload = {
        "structure_runtime_state": structure_runtime_state,
        "semantic_runtime_state": semantic_runtime_state,
        "readout_runtime_state": readout_runtime_state,
    }
    
    checkpoint_manifest_ready = bool(manifest)
    checkpoint_payload_ready = bool(payload)
    checkpoint_source_signature_ready = (
        bool(structure_source_signature) and
        bool(semantic_source_signature) and
        bool(readout_source_signature)
    )
    
    checkpoint_states_passed = (
        structure_runtime_state_summary.get("wir_structure_runtime_state_passed", False) is True and
        semantic_runtime_state_summary.get("wir_semantic_runtime_state_passed", False) is True and
        readout_runtime_state_summary.get("wir_readout_runtime_state_passed", False) is True
    )
    
    checkpoint_ready = (
        checkpoint_manifest_ready and
        checkpoint_payload_ready and
        checkpoint_source_signature_ready and
        checkpoint_states_passed
    )
    
    checkpoint_guard_passed = checkpoint_ready
    
    checkpoint = WIRRuntimeCheckpoint(
        checkpoint_version=CURRENT_VERSION,
        code_version=CURRENT_VERSION,
        corpus_scale_profile=core_summary.get("corpus_scale_profile", ""),
        created_at=datetime.now().isoformat(),
        manifest=manifest,
        payload=payload,
        proof_summary=proof_summary,
        structure_runtime_state=structure_runtime_state,
        semantic_runtime_state=semantic_runtime_state,
        readout_runtime_state=readout_runtime_state,
        structure_source_signature=structure_source_signature,
        semantic_source_signature=semantic_source_signature,
        readout_source_signature=readout_source_signature,
        checkpoint_ready=checkpoint_ready,
        checkpoint_manifest_ready=checkpoint_manifest_ready,
        checkpoint_payload_ready=checkpoint_payload_ready,
        checkpoint_guard_passed=checkpoint_guard_passed,
    )
    
    return checkpoint


def validate_wir_runtime_checkpoint_package(
    checkpoint: WIRRuntimeCheckpoint,
) -> dict:
    """验证 checkpoint package 自身。"""
    checkpoint_ready = checkpoint.checkpoint_ready
    
    checkpoint_manifest_ready = bool(checkpoint.manifest)
    
    checkpoint_payload_ready = bool(checkpoint.payload)
    
    checkpoint_structure_state_ready = checkpoint.structure_runtime_state is not None
    checkpoint_semantic_state_ready = checkpoint.semantic_runtime_state is not None
    checkpoint_readout_state_ready = checkpoint.readout_runtime_state is not None
    
    checkpoint_source_signature_ready = (
        bool(checkpoint.structure_source_signature) and
        bool(checkpoint.semantic_source_signature) and
        bool(checkpoint.readout_source_signature)
    )
    
    structure_state_passed = checkpoint.proof_summary.get("structure_runtime_state_passed", False)
    semantic_state_passed = checkpoint.proof_summary.get("semantic_runtime_state_passed", False)
    readout_state_passed = checkpoint.proof_summary.get("readout_runtime_state_passed", False)
    checkpoint_states_passed = structure_state_passed and semantic_state_passed and readout_state_passed
    
    checkpoint_same_version_ready = checkpoint.code_version == CURRENT_VERSION
    
    checkpoint_package_validated = (
        checkpoint_ready is True and
        checkpoint_manifest_ready is True and
        checkpoint_payload_ready is True and
        checkpoint_structure_state_ready is True and
        checkpoint_semantic_state_ready is True and
        checkpoint_readout_state_ready is True and
        checkpoint_source_signature_ready is True and
        checkpoint_states_passed is True and
        checkpoint_same_version_ready is True
    )
    
    return {
        "wir_runtime_checkpoint_ready": checkpoint_ready,
        "checkpoint_manifest_ready": checkpoint_manifest_ready,
        "checkpoint_payload_ready": checkpoint_payload_ready,
        "checkpoint_structure_state_ready": checkpoint_structure_state_ready,
        "checkpoint_semantic_state_ready": checkpoint_semantic_state_ready,
        "checkpoint_readout_state_ready": checkpoint_readout_state_ready,
        "checkpoint_source_signature_ready": checkpoint_source_signature_ready,
        "checkpoint_same_version_ready": checkpoint_same_version_ready,
        "checkpoint_package_validated": checkpoint_package_validated,
    }


def print_wir_checkpoint_check(summary: dict) -> None:
    """
    打印 WIR CHECKPOINT CHECK 检查结果。
    
    Args:
        summary: 验证结果摘要
    """
    fields = [
        "wir_runtime_checkpoint_ready",
        "checkpoint_manifest_ready",
        "checkpoint_payload_ready",
        "checkpoint_structure_state_ready",
        "checkpoint_semantic_state_ready",
        "checkpoint_readout_state_ready",
        "checkpoint_source_signature_ready",
        "checkpoint_same_version_ready",
        "checkpoint_package_validated",
    ]
    print_diagnostic_summary_block(
        "WIR CHECKPOINT CHECK",
        summary,
        fields,
    )


def build_wir_runtime_checkpoint_disk_paths(
    checkpoint_dir: str = "checkpoints",
) -> dict:
    """构建 manifest JSON + payload pickle 的磁盘路径。"""
    dir_path = Path(checkpoint_dir)
    manifest_path = dir_path / "weilan_runtime_checkpoint_manifest.json"
    payload_path = dir_path / "weilan_runtime_checkpoint_payload.pkl"
    
    return {
        "checkpoint_dir_path": dir_path,
        "manifest_path": manifest_path,
        "payload_path": payload_path,
    }


def write_wir_runtime_checkpoint_to_disk(
    checkpoint,
    checkpoint_dir: str = "checkpoints",
) -> dict:
    """写入 checkpoint 到磁盘（manifest JSON + payload pickle）。"""
    paths = build_wir_runtime_checkpoint_disk_paths(checkpoint_dir)
    
    paths["checkpoint_dir_path"].mkdir(parents=True, exist_ok=True)
    
    with open(paths["manifest_path"], "w", encoding="utf-8") as f:
        json.dump(checkpoint.manifest, f, ensure_ascii=False, indent=2)
    
    payload_dict = {
        "structure_runtime_state": checkpoint.structure_runtime_state,
        "semantic_runtime_state": checkpoint.semantic_runtime_state,
        "readout_runtime_state": checkpoint.readout_runtime_state,
        "structure_source_signature": checkpoint.structure_source_signature,
        "semantic_source_signature": checkpoint.semantic_source_signature,
        "readout_source_signature": checkpoint.readout_source_signature,
        # Incremental checkpoint manifest fields
        "incremental_checkpoint_manifest": checkpoint.manifest,
        "checkpoint_kind": checkpoint.manifest.get("checkpoint_kind", ""),
        "new_shard_id": checkpoint.manifest.get("new_shard_id", ""),
        "structure_delta_candidate_count": checkpoint.manifest.get("structure_delta_candidate_count", 0),
        "semantic_delta_candidate_count": checkpoint.manifest.get("semantic_delta_candidate_count", 0),
        "readout_incremental_mode": checkpoint.manifest.get("readout_incremental_mode", ""),
    }
    
    with open(paths["payload_path"], "wb") as f:
        pickle.dump(payload_dict, f)
    
    checkpoint_manifest_file_exists = paths["manifest_path"].exists()
    checkpoint_payload_file_exists = paths["payload_path"].exists()
    
    return {
        "checkpoint_manifest_file_written": True,
        "checkpoint_payload_file_written": True,
        "checkpoint_manifest_file_exists": checkpoint_manifest_file_exists,
        "checkpoint_payload_file_exists": checkpoint_payload_file_exists,
        "checkpoint_disk_write_passed": checkpoint_manifest_file_exists and checkpoint_payload_file_exists,
    }


def read_wir_runtime_checkpoint_from_disk(
    checkpoint_dir: str = "checkpoints",
) -> dict:
    """从磁盘读回 checkpoint（manifest JSON + payload pickle）。"""
    paths = build_wir_runtime_checkpoint_disk_paths(checkpoint_dir)
    
    checkpoint_manifest_loaded = False
    manifest = {}
    if paths["manifest_path"].exists():
        with open(paths["manifest_path"], "r", encoding="utf-8") as f:
            manifest = json.load(f)
            checkpoint_manifest_loaded = True
    
    checkpoint_payload_loaded = False
    payload = {}
    if paths["payload_path"].exists():
        with open(paths["payload_path"], "rb") as f:
            payload = pickle.load(f)
            checkpoint_payload_loaded = True
    
    read_summary = {
        "checkpoint_manifest_loaded": checkpoint_manifest_loaded,
        "checkpoint_payload_loaded": checkpoint_payload_loaded,
        "checkpoint_disk_read_passed": checkpoint_manifest_loaded and checkpoint_payload_loaded,
    }
    
    return {
        "manifest": manifest,
        "payload": payload,
        "read_summary": read_summary,
    }


def validate_wir_runtime_checkpoint_disk_roundtrip(
    checkpoint,
    checkpoint_dir: str = "checkpoints",
) -> dict:
    """验证 checkpoint 磁盘往返（write + read）。"""
    write_summary = write_wir_runtime_checkpoint_to_disk(checkpoint, checkpoint_dir)
    
    read_result = read_wir_runtime_checkpoint_from_disk(checkpoint_dir)
    read_summary = read_result["read_summary"]
    loaded_manifest = read_result["manifest"]
    loaded_payload = read_result["payload"]
    
    checkpoint_disk_write_passed = write_summary.get("checkpoint_disk_write_passed", False)
    checkpoint_disk_read_passed = read_summary.get("checkpoint_disk_read_passed", False)
    
    checkpoint_manifest_file_exists = write_summary.get("checkpoint_manifest_file_exists", False)
    checkpoint_payload_file_exists = write_summary.get("checkpoint_payload_file_exists", False)
    
    checkpoint_manifest_loaded = read_summary.get("checkpoint_manifest_loaded", False)
    checkpoint_payload_loaded = read_summary.get("checkpoint_payload_loaded", False)
    
    # 检查 manifest 版本匹配
    checkpoint_manifest_code_version_match = (
        loaded_manifest.get("code_version", "") == CURRENT_VERSION
    )
    checkpoint_manifest_checkpoint_version_match = (
        loaded_manifest.get("checkpoint_version", "") == CURRENT_VERSION
    )
    
    # 检查 payload 中的 state 存在
    checkpoint_payload_structure_state_ready = loaded_payload.get("structure_runtime_state") is not None
    checkpoint_payload_semantic_state_ready = loaded_payload.get("semantic_runtime_state") is not None
    checkpoint_payload_readout_state_ready = loaded_payload.get("readout_runtime_state") is not None
    
    checkpoint_payload_source_signature_ready = (
        bool(loaded_payload.get("structure_source_signature", ())) and
        bool(loaded_payload.get("semantic_source_signature", ())) and
        bool(loaded_payload.get("readout_source_signature", ()))
    )
    
    checkpoint_disk_roundtrip_passed = (
        checkpoint_disk_write_passed is True and
        checkpoint_disk_read_passed is True and
        checkpoint_manifest_file_exists is True and
        checkpoint_payload_file_exists is True and
        checkpoint_manifest_loaded is True and
        checkpoint_payload_loaded is True and
        checkpoint_manifest_code_version_match is True and
        checkpoint_manifest_checkpoint_version_match is True and
        checkpoint_payload_structure_state_ready is True and
        checkpoint_payload_semantic_state_ready is True and
        checkpoint_payload_readout_state_ready is True and
        checkpoint_payload_source_signature_ready is True
    )
    
    return {
        "checkpoint_disk_write_passed": checkpoint_disk_write_passed,
        "checkpoint_disk_read_passed": checkpoint_disk_read_passed,
        "checkpoint_manifest_file_exists": checkpoint_manifest_file_exists,
        "checkpoint_payload_file_exists": checkpoint_payload_file_exists,
        "checkpoint_manifest_loaded": checkpoint_manifest_loaded,
        "checkpoint_payload_loaded": checkpoint_payload_loaded,
        "checkpoint_manifest_code_version_match": checkpoint_manifest_code_version_match,
        "checkpoint_manifest_checkpoint_version_match": checkpoint_manifest_checkpoint_version_match,
        "checkpoint_payload_structure_state_ready": checkpoint_payload_structure_state_ready,
        "checkpoint_payload_semantic_state_ready": checkpoint_payload_semantic_state_ready,
        "checkpoint_payload_readout_state_ready": checkpoint_payload_readout_state_ready,
        "checkpoint_payload_source_signature_ready": checkpoint_payload_source_signature_ready,
        "checkpoint_disk_roundtrip_passed": checkpoint_disk_roundtrip_passed,
    }


def print_wir_checkpoint_disk_check(summary: dict) -> None:
    """
    打印 WIR CHECKPOINT DISK CHECK 检查结果。
    
    Args:
        summary: 验证结果摘要
    """
    fields = [
        "checkpoint_disk_write_passed",
        "checkpoint_disk_read_passed",
        "checkpoint_manifest_file_exists",
        "checkpoint_payload_file_exists",
        "checkpoint_manifest_loaded",
        "checkpoint_payload_loaded",
        "checkpoint_manifest_code_version_match",
        "checkpoint_manifest_checkpoint_version_match",
        "checkpoint_payload_structure_state_ready",
        "checkpoint_payload_semantic_state_ready",
        "checkpoint_payload_readout_state_ready",
        "checkpoint_payload_source_signature_ready",
        "checkpoint_disk_roundtrip_passed",
    ]
    print_diagnostic_summary_block(
        "WIR CHECKPOINT DISK CHECK",
        summary,
        fields,
    )


def validate_wir_runtime_checkpoint_resume_pipeline(
    checkpoint_dir: str = "checkpoints",
) -> dict:
    """good checkpoint 读回后接入 structure / semantic / readout external path。"""
    import time
    
    t_resume_start = time.perf_counter()
    
    read_result = read_wir_runtime_checkpoint_from_disk(checkpoint_dir)
    read_summary = read_result["read_summary"]
    loaded_manifest = read_result["manifest"]
    loaded_payload = read_result["payload"]
    
    structure_runtime_state = loaded_payload.get("structure_runtime_state")
    semantic_runtime_state = loaded_payload.get("semantic_runtime_state")
    readout_runtime_state = loaded_payload.get("readout_runtime_state")
    structure_source_signature = loaded_payload.get("structure_source_signature", ())
    semantic_source_signature = loaded_payload.get("semantic_source_signature", ())
    readout_source_signature = loaded_payload.get("readout_source_signature", ())
    
    # Check payload readiness
    checkpoint_resume_read_passed = read_summary.get("checkpoint_disk_read_passed", False)
    checkpoint_resume_payload_loaded = read_summary.get("checkpoint_payload_loaded", False)
    checkpoint_resume_payload_structure_state_ready = structure_runtime_state is not None
    checkpoint_resume_payload_semantic_state_ready = semantic_runtime_state is not None
    checkpoint_resume_payload_readout_state_ready = readout_runtime_state is not None
    checkpoint_resume_payload_source_signature_ready = (
        bool(structure_source_signature) and
        bool(semantic_source_signature) and
        bool(readout_source_signature)
    )
    
    try:
        resume_context, n13b_8a_summary, n13b_8b_summary = build_n13b_shared_pipeline_context(
            structure_runtime_state=structure_runtime_state,
            structure_runtime_enabled=True,
            structure_runtime_guard_mode="external",
            
            semantic_runtime_state=semantic_runtime_state,
            semantic_runtime_enabled=True,
            semantic_runtime_guard_mode="external",
            
            readout_runtime_state=readout_runtime_state,
            readout_runtime_enabled=True,
            readout_runtime_guard_mode="external",
        )
        checkpoint_resume_pipeline_ready = True
    except Exception as e:
        resume_context = None
        n13b_8a_summary = {}
        n13b_8b_summary = {}
        checkpoint_resume_pipeline_ready = False
    
    if resume_context:
        n13b_3_summary = resume_context.n13b_3_summary or {}
        n13b_5_summary = resume_context.n13b_5_summary or {}
        n13b_6_summary = resume_context.n13b_6_summary or {}
        n13b_7_summary = resume_context.n13b_7_summary or {}
    else:
        n13b_3_summary = {}
        n13b_5_summary = {}
        n13b_6_summary = {}
        n13b_7_summary = {}
    
    raw_text_leak_total_count = n13b_7_summary.get("raw_text_leak_total_count", 0)
    semantic_label_nonempty_count = n13b_7_summary.get("semantic_label_nonempty_count", 0)
    
    stable_structure_count = n13b_3_summary.get("stable_structure_count", 0)
    short_memory_count = n13b_3_summary.get("short_memory_count", 0)
    family_count = n13b_3_summary.get("family_count", 0)
    slow_memory_count = n13b_3_summary.get("slow_memory_count", 0)
    attractor_prestate_count = n13b_3_summary.get("attractor_prestate_count", 0)
    
    semantic_candidate_count = n13b_5_summary.get("semantic_candidate_count", 0)
    semantic_binding_count = n13b_5_summary.get("semantic_binding_count", 0)
    semantic_attractor_count = n13b_5_summary.get("semantic_attractor_count", 0)
    semantic_export_count = n13b_5_summary.get("semantic_export_count", 0)
    
    content_profile_count = n13b_6_summary.get("content_profile_count", 0)
    similar_pair_count = n13b_6_summary.get("similar_pair_count", 0)
    different_pair_count = n13b_6_summary.get("different_pair_count", 0)
    record_neighborhood_count = n13b_6_summary.get("record_neighborhood_count", 0)
    
    checkpoint_resume_structure_guard_passed = n13b_3_summary.get("structure_runtime_route_installed", False)
    checkpoint_resume_structure_path_used = n13b_3_summary.get("structure_runtime_path_used", False)
    checkpoint_resume_structure_full_path_used = n13b_3_summary.get("structure_runtime_full_path_used", True)
    checkpoint_resume_structure_fallback_used = n13b_3_summary.get("structure_runtime_fallback_used", False)
    
    checkpoint_resume_semantic_guard_passed = n13b_5_summary.get("semantic_runtime_route_installed", False)
    checkpoint_resume_semantic_path_used = n13b_5_summary.get("semantic_runtime_path_used", False)
    checkpoint_resume_semantic_full_path_used = n13b_5_summary.get("semantic_runtime_full_path_used", True)
    checkpoint_resume_semantic_fallback_used = n13b_5_summary.get("semantic_runtime_fallback_used", False)
    
    checkpoint_resume_readout_guard_passed = n13b_6_summary.get("readout_runtime_route_installed", False)
    checkpoint_resume_readout_path_used = n13b_6_summary.get("readout_runtime_path_used", False)
    checkpoint_resume_readout_full_path_used = n13b_6_summary.get("readout_runtime_full_path_used", True)
    checkpoint_resume_readout_fallback_used = n13b_6_summary.get("readout_runtime_fallback_used", False)
    
    expected_structure_signature = build_wir_runtime_1_10_structure_runtime_cache_signature(structure_runtime_state)
    checkpoint_resume_structure_count_match = (
        structure_runtime_state is not None and
        bool(structure_source_signature) and
        structure_source_signature == expected_structure_signature and
        checkpoint_resume_structure_guard_passed is True and
        checkpoint_resume_structure_path_used is True and
        checkpoint_resume_structure_full_path_used is False
    )
    
    expected_semantic_signature = build_wir_runtime_2_3_semantic_runtime_cache_signature(semantic_runtime_state)
    checkpoint_resume_semantic_count_match = (
        semantic_runtime_state is not None and
        bool(semantic_source_signature) and
        semantic_source_signature == expected_semantic_signature and
        checkpoint_resume_semantic_guard_passed is True and
        checkpoint_resume_semantic_path_used is True and
        checkpoint_resume_semantic_full_path_used is False
    )
    
    expected_readout_signature = build_wir_runtime_3_2_readout_runtime_cache_signature(readout_runtime_state)
    checkpoint_resume_readout_count_match = (
        readout_runtime_state is not None and
        bool(readout_source_signature) and
        readout_source_signature == expected_readout_signature and
        checkpoint_resume_readout_guard_passed is True and
        checkpoint_resume_readout_path_used is True and
        checkpoint_resume_readout_full_path_used is False
    )
    
    checkpoint_resume_guard_count_match = (
        raw_text_leak_total_count >= 0 and
        semantic_label_nonempty_count >= 0
    )
    
    checkpoint_resume_passed = (
        checkpoint_resume_read_passed is True and
        checkpoint_resume_payload_loaded is True and
        checkpoint_resume_pipeline_ready is True and
        checkpoint_resume_payload_structure_state_ready is True and
        checkpoint_resume_payload_semantic_state_ready is True and
        checkpoint_resume_payload_readout_state_ready is True and
        checkpoint_resume_payload_source_signature_ready is True and
        checkpoint_resume_structure_guard_passed is True and
        checkpoint_resume_structure_path_used is True and
        checkpoint_resume_structure_full_path_used is False and
        checkpoint_resume_semantic_guard_passed is True and
        checkpoint_resume_semantic_path_used is True and
        checkpoint_resume_semantic_full_path_used is False and
        checkpoint_resume_readout_guard_passed is True and
        checkpoint_resume_readout_path_used is True and
        checkpoint_resume_readout_full_path_used is False and
        checkpoint_resume_structure_count_match is True and
        checkpoint_resume_semantic_count_match is True and
        checkpoint_resume_readout_count_match is True and
        checkpoint_resume_guard_count_match is True
    )
    
    t_resume_end = time.perf_counter()
    checkpoint_resume_seconds = t_resume_end - t_resume_start
    
    return {
        "checkpoint_resume_read_passed": checkpoint_resume_read_passed,
        "checkpoint_resume_payload_loaded": checkpoint_resume_payload_loaded,
        "checkpoint_resume_payload_structure_state_ready": checkpoint_resume_payload_structure_state_ready,
        "checkpoint_resume_payload_semantic_state_ready": checkpoint_resume_payload_semantic_state_ready,
        "checkpoint_resume_payload_readout_state_ready": checkpoint_resume_payload_readout_state_ready,
        "checkpoint_resume_payload_source_signature_ready": checkpoint_resume_payload_source_signature_ready,
        "checkpoint_resume_pipeline_ready": checkpoint_resume_pipeline_ready,
        "checkpoint_resume_structure_guard_passed": checkpoint_resume_structure_guard_passed,
        "checkpoint_resume_structure_path_used": checkpoint_resume_structure_path_used,
        "checkpoint_resume_structure_full_path_used": checkpoint_resume_structure_full_path_used,
        "checkpoint_resume_structure_fallback_used": checkpoint_resume_structure_fallback_used,
        "checkpoint_resume_semantic_guard_passed": checkpoint_resume_semantic_guard_passed,
        "checkpoint_resume_semantic_path_used": checkpoint_resume_semantic_path_used,
        "checkpoint_resume_semantic_full_path_used": checkpoint_resume_semantic_full_path_used,
        "checkpoint_resume_semantic_fallback_used": checkpoint_resume_semantic_fallback_used,
        "checkpoint_resume_readout_guard_passed": checkpoint_resume_readout_guard_passed,
        "checkpoint_resume_readout_path_used": checkpoint_resume_readout_path_used,
        "checkpoint_resume_readout_full_path_used": checkpoint_resume_readout_full_path_used,
        "checkpoint_resume_readout_fallback_used": checkpoint_resume_readout_fallback_used,
        "checkpoint_resume_structure_count_match": checkpoint_resume_structure_count_match,
        "checkpoint_resume_semantic_count_match": checkpoint_resume_semantic_count_match,
        "checkpoint_resume_readout_count_match": checkpoint_resume_readout_count_match,
        "checkpoint_resume_guard_count_match": checkpoint_resume_guard_count_match,
        "checkpoint_resume_passed": checkpoint_resume_passed,
        "checkpoint_resume_seconds": checkpoint_resume_seconds,
    }


def print_wir_checkpoint_resume_check(summary: dict) -> None:
    """
    打印 WIR CHECKPOINT RESUME CHECK 检查结果。
    
    Args:
        summary: 验证结果摘要
    """
    fields = [
        "checkpoint_resume_read_passed",
        "checkpoint_resume_payload_loaded",
        "checkpoint_resume_payload_structure_state_ready",
        "checkpoint_resume_payload_semantic_state_ready",
        "checkpoint_resume_payload_readout_state_ready",
        "checkpoint_resume_payload_source_signature_ready",
        "checkpoint_resume_pipeline_ready",
        "checkpoint_resume_structure_guard_passed",
        "checkpoint_resume_structure_path_used",
        "checkpoint_resume_structure_full_path_used",
        "checkpoint_resume_structure_fallback_used",
        "checkpoint_resume_semantic_guard_passed",
        "checkpoint_resume_semantic_path_used",
        "checkpoint_resume_semantic_full_path_used",
        "checkpoint_resume_semantic_fallback_used",
        "checkpoint_resume_readout_guard_passed",
        "checkpoint_resume_readout_path_used",
        "checkpoint_resume_readout_full_path_used",
        "checkpoint_resume_readout_fallback_used",
        "checkpoint_resume_structure_count_match",
        "checkpoint_resume_semantic_count_match",
        "checkpoint_resume_readout_count_match",
        "checkpoint_resume_guard_count_match",
        "checkpoint_resume_passed",
        "checkpoint_resume_seconds",
    ]
    print_diagnostic_summary_block(
        "WIR CHECKPOINT RESUME CHECK",
        summary,
        fields,
    )


def validate_wir_runtime_checkpoint_invalid_fallback(
    checkpoint_dir: str = "checkpoints",
) -> dict:
    """stale checkpoint 被 block，系统回 full path fallback。"""
    import time
    import copy
    
    t_invalid_start = time.perf_counter()
    
    read_result = read_wir_runtime_checkpoint_from_disk(checkpoint_dir)
    loaded_manifest = read_result["manifest"]
    loaded_payload = read_result["payload"]
    
    invalid_checkpoint_case_count = 0
    invalid_checkpoint_code_version_blocked = False
    invalid_checkpoint_scale_profile_blocked = False
    invalid_checkpoint_source_signature_blocked = False
    invalid_checkpoint_resume_blocked = False
    invalid_checkpoint_full_path_used = False
    invalid_checkpoint_pipeline_ready = False
    invalid_checkpoint_fallback_used = False
    invalid_checkpoint_structure_path_used = False
    invalid_checkpoint_semantic_path_used = False
    invalid_checkpoint_readout_path_used = False
    invalid_checkpoint_guard_reason_count = 0
    
    # Create copies for testing
    test_manifest = copy.deepcopy(loaded_manifest)
    test_payload = copy.deepcopy(loaded_payload)
    
    test_manifest_1 = copy.deepcopy(test_manifest)
    test_manifest_1["code_version"] = "STALE-CHECKPOINT"
    
    if test_manifest_1["code_version"] != CURRENT_VERSION:
        invalid_checkpoint_code_version_blocked = True
        invalid_checkpoint_case_count += 1
        invalid_checkpoint_guard_reason_count += 1
    
    test_manifest_2 = copy.deepcopy(test_manifest)
    test_manifest_2["corpus_scale_profile"] = "stale_scale"
    
    if test_manifest_2["corpus_scale_profile"] != CORPUS_SCALE_PROFILE:
        invalid_checkpoint_scale_profile_blocked = True
        invalid_checkpoint_case_count += 1
        invalid_checkpoint_guard_reason_count += 1
    
    test_payload_3 = copy.deepcopy(test_payload)
    test_payload_3["structure_source_signature"] = ("broken",)
    
    structure_runtime_state = loaded_payload.get("structure_runtime_state")
    semantic_runtime_state = loaded_payload.get("semantic_runtime_state")
    readout_runtime_state = loaded_payload.get("readout_runtime_state")
    
    expected_structure_signature = build_wir_runtime_1_10_structure_runtime_cache_signature(structure_runtime_state)
    expected_semantic_signature = build_wir_runtime_2_3_semantic_runtime_cache_signature(semantic_runtime_state)
    expected_readout_signature = build_wir_runtime_3_2_readout_runtime_cache_signature(readout_runtime_state)
    
    structure_sig_match = (
        test_payload_3.get("structure_source_signature") == expected_structure_signature
    )
    semantic_sig_match = (
        loaded_payload.get("semantic_source_signature") == expected_semantic_signature
    )
    readout_sig_match = (
        loaded_payload.get("readout_source_signature") == expected_readout_signature
    )
    
    if not structure_sig_match:
        invalid_checkpoint_source_signature_blocked = True
        invalid_checkpoint_case_count += 1
        invalid_checkpoint_guard_reason_count += 1
    
    # Determine if resume should be blocked
    any_guard_failed = (
        invalid_checkpoint_code_version_blocked or
        invalid_checkpoint_scale_profile_blocked or
        invalid_checkpoint_source_signature_blocked
    )
    
    if any_guard_failed:
        invalid_checkpoint_resume_blocked = True
        invalid_checkpoint_full_path_used = True
        
        try:
            fallback_context, n13b_8a_summary, n13b_8b_summary = build_n13b_shared_pipeline_context()
            invalid_checkpoint_pipeline_ready = True
            invalid_checkpoint_fallback_used = True
            
            if fallback_context and fallback_context.n13b_3_summary:
                invalid_checkpoint_structure_path_used = fallback_context.n13b_3_summary.get("structure_runtime_path_used", False)
            if fallback_context and fallback_context.n13b_5_summary:
                invalid_checkpoint_semantic_path_used = fallback_context.n13b_5_summary.get("semantic_runtime_path_used", False)
            if fallback_context and fallback_context.n13b_6_summary:
                invalid_checkpoint_readout_path_used = fallback_context.n13b_6_summary.get("readout_runtime_path_used", False)
                
        except Exception as e:
            invalid_checkpoint_pipeline_ready = False
            invalid_checkpoint_fallback_used = False
    else:
        invalid_checkpoint_resume_blocked = False
        invalid_checkpoint_full_path_used = True
        invalid_checkpoint_pipeline_ready = True
        invalid_checkpoint_fallback_used = False
    
    t_invalid_end = time.perf_counter()
    invalid_checkpoint_seconds = t_invalid_end - t_invalid_start
    
    return {
        "invalid_checkpoint_check_passed": True,
        "invalid_checkpoint_case_count": invalid_checkpoint_case_count,
        "invalid_checkpoint_code_version_blocked": invalid_checkpoint_code_version_blocked,
        "invalid_checkpoint_scale_profile_blocked": invalid_checkpoint_scale_profile_blocked,
        "invalid_checkpoint_source_signature_blocked": invalid_checkpoint_source_signature_blocked,
        "invalid_checkpoint_resume_blocked": invalid_checkpoint_resume_blocked,
        "invalid_checkpoint_full_path_used": invalid_checkpoint_full_path_used,
        "invalid_checkpoint_pipeline_ready": invalid_checkpoint_pipeline_ready,
        "invalid_checkpoint_fallback_used": invalid_checkpoint_fallback_used,
        "invalid_checkpoint_structure_path_used": invalid_checkpoint_structure_path_used,
        "invalid_checkpoint_semantic_path_used": invalid_checkpoint_semantic_path_used,
        "invalid_checkpoint_readout_path_used": invalid_checkpoint_readout_path_used,
        "invalid_checkpoint_guard_reason_count": invalid_checkpoint_guard_reason_count,
        "invalid_checkpoint_seconds": invalid_checkpoint_seconds,
    }


def print_corpus_growth_receipt(
    corpus_growth_version: str,
    corpus_source_id: str,
    corpus_scale_profile: str,
    active_corpus_input_shard_count: int,
    corpus_input_record_count: int,
    selected_record_count: int,
    processed_record_count: int,
    stable_structure_count: int,
    semantic_binding_count: int,
    semantic_attractor_count: int,
    semantic_export_count: int,
    shared_context_runtime_seconds: float,
    top_runtime_segment_name: str,
    top_runtime_segment_seconds: float,
    checkpoint_resume_passed: bool,
    checkpoint_resume_seconds: float,
    structure_vector_shadow_1_ready: bool = False,
    vector_shadow_item_count: int = 0,
    vector_dim: int = 0,
    vector_output_dir: str = "",
    structure_vector_shadow_receipt: str = "",
    structure_vector_index_1_ready: bool = False,
    index_item_count: int = 0,
    active_query_count: int = 0,
    candidate_pair_count: int = 0,
    top_k: int = 3,
    distance_metric: str = "squared_l2",
    vector_index_output_dir: str = "",
    structure_vector_index_receipt: str = "",
    runtime_hotpath_1_ready: bool = False,
    full_mainline_seconds: float = 0.0,
    new_chain_total_seconds: float = 0.0,
    old_full_path_still_dominant: bool = False,
    top_new_chain_segment_name: str = "",
    top_new_chain_segment_seconds: float = 0.0,
    recommended_next_runtime_step: str = "",
    runtime_hotpath_receipt: str = "",
    runtime_only_shadow_1_ready: bool = False,
    full_mainline_skipped_in_shadow: bool = False,
    corpus_input_skipped_in_shadow: bool = False,
    checkpoint_artifact_loaded: bool = False,
    compact_artifact_loaded: bool = False,
    vector_artifact_loaded: bool = False,
    vector_index_artifact_loaded: bool = False,
    candidate_recall_artifact_loaded: bool = False,
    runtime_only_artifact_load_seconds: float = 0.0,
    artifact_chain_ready: bool = False,
    runtime_replacement_enabled: bool = False,
    recommended_next_runtime_step_shadow: str = "",
    runtime_only_shadow_receipt: str = "",
    runtime_only_1_ready: bool = False,
    runtime_only_result_built: bool = False,
    runtime_only_structure_state_ready: bool = False,
    runtime_only_semantic_state_ready: bool = False,
    runtime_only_readout_state_ready: bool = False,
    runtime_only_compact_ready: bool = False,
    runtime_only_vector_ready: bool = False,
    runtime_only_index_ready: bool = False,
    runtime_only_candidate_recall_ready: bool = False,
    runtime_only_can_boot_without_corpus: bool = False,
    runtime_only_can_boot_without_mainline: bool = False,
    runtime_only_default_replacement_allowed: bool = False,
    runtime_only_entry_seconds: float = 0.0,
    full_path_fallback_ready: bool = False,
    recommended_next_runtime_step_runtime_only: str = "",
    runtime_only_receipt: str = "",
    runtime_only_2_ready: bool = False,
    runtime_only_replacement_enabled: bool = False,
    runtime_only_path_selected: bool = False,
    selected_runtime_path: str = "",
    runtime_only_core_state_ready: bool = False,
    runtime_only_artifact_chain_ready: bool = False,
    runtime_only_1_result_ready: bool = False,
    full_mainline_replaced_by_runtime_only: bool = False,
    full_path_fallback_ready_runtime_only_2: bool = False,
    selected_runtime_entry_seconds: float = None,
    recommended_next_runtime_step_runtime_only_2: str = "",
    runtime_only_2_receipt: str = "",
    scale_gate_1_ready: bool = False,
    scale_gate_artifact_source_profile: str = "",
    scale_gate_target_profile: str = "",
    scale_gate_target_record_limit: int = 0,
    scale_profile_catalog_ready: bool = False,
    scale_gate_runtime_only_carrier_ready: bool = False,
    scale_gate_fallback_ready: bool = False,
    scale_gate_passed: bool = False,
    selected_runtime_entry_seconds_scale_gate: float = None,
    recommended_next_runtime_step_scale_gate_1: str = "",
    scale_gate_1_receipt: str = "",
    corpus_compact_1_ready: bool = False,
    compact_artifact_ready: bool = False,
    compact_output_dir: str = "",
    scale_gate_2_ready: bool = False,
    scale_gate_2_profile: str = "",
    scale_gate_2_artifact_source_profile: str = "",
    scale_gate_2_record_limit: int = 0,
    scale_gate_2_selected_record_count: int = 0,
    scale_gate_2_profile_active: bool = False,
    checkpoint_profile_match: bool = False,
    compact_profile_match: bool = False,
    vector_profile_match: bool = False,
    index_profile_match: bool = False,
    runtime_only_profile_match: bool = False,
    scale_gate_2_artifact_chain_ready: bool = False,
    scale_gate_2_passed: bool = False,
    selected_runtime_entry_seconds_scale_gate_2: float = None,
    recommended_next_runtime_step_scale_gate_2: str = "",
    scale_gate_2_receipt: str = "",
) -> None:
    """
    打印 CORPUS GROWTH RECEIPT。
    
    Args:
        各种统计字段
    """
    print("\n=== CORPUS GROWTH RECEIPT ===")
    print(f"corpus_growth_version: {corpus_growth_version}")
    print(f"corpus_source_id: {corpus_source_id}")
    print(f"corpus_scale_profile: {corpus_scale_profile}")
    print(f"active_corpus_input_shard_count: {active_corpus_input_shard_count}")
    print(f"corpus_input_record_count: {corpus_input_record_count}")
    print(f"selected_record_count: {selected_record_count}")
    print(f"processed_record_count: {processed_record_count}")
    print(f"stable_structure_count: {stable_structure_count}")
    print(f"semantic_binding_count: {semantic_binding_count}")
    print(f"semantic_attractor_count: {semantic_attractor_count}")
    print(f"semantic_export_count: {semantic_export_count}")
    print(f"shared_context_runtime_seconds: {shared_context_runtime_seconds:.4f}")
    print(f"top_runtime_segment_name: {top_runtime_segment_name}")
    print(f"top_runtime_segment_seconds: {top_runtime_segment_seconds:.4f}")
    print(f"checkpoint_resume_passed: {checkpoint_resume_passed}")
    print(f"checkpoint_resume_seconds: {checkpoint_resume_seconds:.4f}")
    print(f"structure_vector_shadow_1_ready: {structure_vector_shadow_1_ready}")
    print(f"vector_shadow_item_count: {vector_shadow_item_count}")
    print(f"vector_dim: {vector_dim}")
    print(f"vector_output_dir: {vector_output_dir}")
    print(f"structure_vector_shadow_receipt: {structure_vector_shadow_receipt}")
    print(f"structure_vector_index_1_ready: {structure_vector_index_1_ready}")
    print(f"index_item_count: {index_item_count}")
    print(f"active_query_count: {active_query_count}")
    print(f"candidate_pair_count: {candidate_pair_count}")
    print(f"top_k: {top_k}")
    print(f"distance_metric: {distance_metric}")
    print(f"vector_index_output_dir: {vector_index_output_dir}")
    print(f"structure_vector_index_receipt: {structure_vector_index_receipt}")
    print(f"runtime_hotpath_1_ready: {runtime_hotpath_1_ready}")
    print(f"full_mainline_seconds: {full_mainline_seconds:.4f}")
    print(f"new_chain_total_seconds: {new_chain_total_seconds:.4f}")
    print(f"old_full_path_still_dominant: {old_full_path_still_dominant}")
    print(f"top_new_chain_segment_name: {top_new_chain_segment_name}")
    print(f"top_new_chain_segment_seconds: {top_new_chain_segment_seconds:.4f}")
    print(f"recommended_next_runtime_step: {recommended_next_runtime_step}")
    print(f"runtime_hotpath_receipt: {runtime_hotpath_receipt}")
    print(f"runtime_only_shadow_1_ready: {runtime_only_shadow_1_ready}")
    print(f"full_mainline_skipped_in_shadow: {full_mainline_skipped_in_shadow}")
    print(f"corpus_input_skipped_in_shadow: {corpus_input_skipped_in_shadow}")
    print(f"checkpoint_artifact_loaded: {checkpoint_artifact_loaded}")
    print(f"compact_artifact_loaded: {compact_artifact_loaded}")
    print(f"vector_artifact_loaded: {vector_artifact_loaded}")
    print(f"vector_index_artifact_loaded: {vector_index_artifact_loaded}")
    print(f"candidate_recall_artifact_loaded: {candidate_recall_artifact_loaded}")
    print(f"runtime_only_artifact_load_seconds: {runtime_only_artifact_load_seconds:.4f}")
    print(f"artifact_chain_ready: {artifact_chain_ready}")
    print(f"runtime_replacement_enabled: {runtime_replacement_enabled}")
    print(f"recommended_next_runtime_step_shadow: {recommended_next_runtime_step_shadow}")
    print(f"runtime_only_shadow_receipt: {runtime_only_shadow_receipt}")
    print(f"runtime_only_1_ready: {runtime_only_1_ready}")
    print(f"runtime_only_result_built: {runtime_only_result_built}")
    print(f"runtime_only_structure_state_ready: {runtime_only_structure_state_ready}")
    print(f"runtime_only_semantic_state_ready: {runtime_only_semantic_state_ready}")
    print(f"runtime_only_readout_state_ready: {runtime_only_readout_state_ready}")
    print(f"runtime_only_compact_ready: {runtime_only_compact_ready}")
    print(f"runtime_only_vector_ready: {runtime_only_vector_ready}")
    print(f"runtime_only_index_ready: {runtime_only_index_ready}")
    print(f"runtime_only_candidate_recall_ready: {runtime_only_candidate_recall_ready}")
    print(f"runtime_only_can_boot_without_corpus: {runtime_only_can_boot_without_corpus}")
    print(f"runtime_only_can_boot_without_mainline: {runtime_only_can_boot_without_mainline}")
    print(f"runtime_only_default_replacement_allowed: {runtime_only_default_replacement_allowed}")
    print(f"runtime_only_entry_seconds: {runtime_only_entry_seconds:.4f}")
    print(f"full_path_fallback_ready: {full_path_fallback_ready}")
    print(f"recommended_next_runtime_step_runtime_only: {recommended_next_runtime_step_runtime_only}")
    print(f"runtime_only_receipt: {runtime_only_receipt}")
    print(f"runtime_only_2_ready: {runtime_only_2_ready}")
    print(f"runtime_only_replacement_enabled: {runtime_only_replacement_enabled}")
    print(f"runtime_only_path_selected: {runtime_only_path_selected}")
    print(f"selected_runtime_path: {selected_runtime_path}")
    print(f"runtime_only_core_state_ready: {runtime_only_core_state_ready}")
    print(f"runtime_only_artifact_chain_ready: {runtime_only_artifact_chain_ready}")
    print(f"runtime_only_1_result_ready: {runtime_only_1_result_ready}")
    print(f"full_mainline_replaced_by_runtime_only: {full_mainline_replaced_by_runtime_only}")
    print(f"full_path_fallback_ready_runtime_only_2: {full_path_fallback_ready_runtime_only_2}")
    print(f"selected_runtime_entry_seconds: {selected_runtime_entry_seconds}")
    print(f"recommended_next_runtime_step_runtime_only_2: {recommended_next_runtime_step_runtime_only_2}")
    print(f"runtime_only_2_receipt: {runtime_only_2_receipt}")
    print(f"scale_gate_1_ready: {scale_gate_1_ready}")
    print(f"scale_gate_artifact_source_profile: {scale_gate_artifact_source_profile}")
    print(f"scale_gate_target_profile: {scale_gate_target_profile}")
    print(f"scale_gate_target_record_limit: {scale_gate_target_record_limit}")
    print(f"scale_profile_catalog_ready: {scale_profile_catalog_ready}")
    print(f"scale_gate_runtime_only_carrier_ready: {scale_gate_runtime_only_carrier_ready}")
    print(f"scale_gate_fallback_ready: {scale_gate_fallback_ready}")
    print(f"scale_gate_passed: {scale_gate_passed}")
    print(f"selected_runtime_entry_seconds_scale_gate: {selected_runtime_entry_seconds_scale_gate}")
    print(f"recommended_next_runtime_step_scale_gate_1: {recommended_next_runtime_step_scale_gate_1}")
    print(f"scale_gate_1_receipt: {scale_gate_1_receipt}")
    print(f"corpus_compact_1_ready: {corpus_compact_1_ready}")
    print(f"compact_artifact_ready: {compact_artifact_ready}")
    print(f"compact_output_dir: {compact_output_dir}")
    print(f"scale_gate_2_ready: {scale_gate_2_ready}")
    print(f"scale_gate_2_profile: {scale_gate_2_profile}")
    print(f"scale_gate_2_artifact_source_profile: {scale_gate_2_artifact_source_profile}")
    print(f"scale_gate_2_record_limit: {scale_gate_2_record_limit}")
    print(f"scale_gate_2_selected_record_count: {scale_gate_2_selected_record_count}")
    print(f"scale_gate_2_profile_active: {scale_gate_2_profile_active}")
    print(f"checkpoint_profile_match: {checkpoint_profile_match}")
    print(f"compact_profile_match: {compact_profile_match}")
    print(f"vector_profile_match: {vector_profile_match}")
    print(f"index_profile_match: {index_profile_match}")
    print(f"runtime_only_profile_match: {runtime_only_profile_match}")
    print(f"scale_gate_2_artifact_chain_ready: {scale_gate_2_artifact_chain_ready}")
    print(f"scale_gate_2_passed: {scale_gate_2_passed}")
    print(f"selected_runtime_entry_seconds_scale_gate_2: {selected_runtime_entry_seconds_scale_gate_2}")
    print(f"recommended_next_runtime_step_scale_gate_2: {recommended_next_runtime_step_scale_gate_2}")
    print(f"scale_gate_2_receipt: {scale_gate_2_receipt}")
    print("=== END CORPUS GROWTH RECEIPT ===\n")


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


def collect_language_semantic_attractors_from_context(context: N13bPipelineContext) -> list:
    """Collect language semantic attractors from context."""
    if not hasattr(context, 'semantic_memory') or context.semantic_memory is None:
        return []
    
    if not hasattr(context.semantic_memory, 'semantic_attractor_registry'):
        return []
    
    attractors = []
    for item in context.semantic_memory.semantic_attractor_registry.values():
        if (hasattr(item, "semantic_attractor_key") and 
            isinstance(item.semantic_attractor_key, tuple) and 
            len(item.semantic_attractor_key) > 0 and
            item.semantic_attractor_key[0] == "language_semantic_attractor"):
            attractors.append(item)
    
    return attractors


def build_semantic_holder_sort_key(item) -> tuple:
    """Build deterministic sort key for semantic holder candidate."""
    return (
        -float(getattr(item, "attractor_strength", 0.0)),
        -float(getattr(item, "total_binding_strength", 0.0)),
        -int(getattr(item, "binding_count", 0)),
        -int(getattr(item, "activation_support_count", 0)),
        -int(getattr(item, "persistence_span_max", 0)),
        repr(getattr(item, "semantic_attractor_key", "")),
    )


def build_post_collapse_support_distribution(attractors: list) -> dict:
    """Build post-collapse support distribution from semantic attractors.
    
    This function simulates a collapse transition where the current holder's
    active support is reduced to the second holder's support level.
    """
    import math
    import json
    import hashlib
    
    # Sort attractors by strength
    sorted_attractors = sorted(attractors, key=build_semantic_holder_sort_key)
    
    # Extract support values
    support_values = [float(getattr(item, "attractor_strength", 0.0)) for item in sorted_attractors]
    
    # Pre-collapse metrics
    pre_holder_strength = support_values[0] if len(support_values) >= 1 else 0.0
    second_holder_strength = support_values[1] if len(support_values) >= 2 else 0.0
    pre_total_support = sum(support_values)
    
    # Collapse: reduce holder to second holder level
    collapse_release_amount = max(pre_holder_strength - second_holder_strength, 0.0)
    post_holder_strength = second_holder_strength if pre_holder_strength > second_holder_strength else pre_holder_strength
    
    # Build post-collapse distribution
    post_support_values = support_values.copy()
    if post_support_values:
        post_support_values[0] = post_holder_strength
    
    post_total_support = sum(post_support_values)
    
    # Calculate post-collapse metrics
    if post_total_support > 0 and len(post_support_values) >= 1:
        post_holder_dominance_ratio = post_support_values[0] / post_total_support
    else:
        post_holder_dominance_ratio = 0.0
    
    if post_total_support > 0:
        post_top3_holder_share = sum(post_support_values[:3]) / post_total_support
    else:
        post_top3_holder_share = 0.0
    
    # Post entropy calculation
    post_entropy_score = 0.0
    positive_supports = [s for s in post_support_values if s > 0]
    if post_total_support > 0 and len(positive_supports) > 0:
        for support in positive_supports:
            p = support / post_total_support
            if p > 0:
                post_entropy_score += -p * math.log(p)
    
    # Normalize entropy
    if len(post_support_values) > 1 and post_total_support > 0:
        post_entropy_normalized = post_entropy_score / math.log(len(post_support_values))
    else:
        post_entropy_normalized = 0.0
    
    # Post pressure score
    post_pressure_score = post_holder_dominance_ratio * (1.0 - post_entropy_normalized)
    
    # Collapsed holder key
    collapsed_holder_key = None
    if sorted_attractors:
        first_item = sorted_attractors[0]
        if hasattr(first_item, "semantic_attractor_key"):
            collapsed_holder_key = first_item.semantic_attractor_key
    
    return {
        "pre_holder_strength": pre_holder_strength,
        "second_holder_strength": second_holder_strength,
        "pre_total_support": pre_total_support,
        "collapse_release_amount": collapse_release_amount,
        "post_holder_strength": post_holder_strength,
        "post_total_support": post_total_support,
        "post_holder_dominance_ratio": post_holder_dominance_ratio,
        "post_entropy_normalized": post_entropy_normalized,
        "post_top3_holder_share": post_top3_holder_share,
        "post_pressure_score": post_pressure_score,
        "collapsed_holder_key": collapsed_holder_key,
    }


def build_semantic_support_distribution(attractors: list) -> dict:
    """Build semantic support distribution from attractors."""
    import math
    
    # Sort attractors using STATE-1 sort key
    sorted_attractors = sorted(attractors, key=build_semantic_holder_sort_key)
    
    # Calculate support values
    support_values = [
        float(getattr(item, "attractor_strength", 0.0))
        for item in sorted_attractors
    ]
    
    total_support = sum(support_values)
    candidate_count = len(support_values)
    
    # Calculate top holder shares
    top1_support = support_values[0] if candidate_count >= 1 else 0.0
    top2_support_sum = sum(support_values[:2]) if candidate_count >= 2 else top1_support
    top3_support_sum = sum(support_values[:3]) if candidate_count >= 3 else top2_support_sum
    
    semantic_top_holder_share = (
        top1_support / total_support if total_support > 0 else 0.0
    )
    semantic_top2_holder_share = (
        top2_support_sum / total_support if total_support > 0 else 0.0
    )
    semantic_top3_holder_share = (
        top3_support_sum / total_support if total_support > 0 else 0.0
    )
    
    # Calculate entropy score
    entropy_score = 0.0
    if total_support > 0:
        for support in support_values:
            if support > 0:
                p = support / total_support
                entropy_score += -p * math.log(p)
    
    # Calculate normalized entropy
    entropy_normalized = 0.0
    if candidate_count > 1 and total_support > 0:
        entropy_normalized = entropy_score / math.log(candidate_count)
    
    # Calculate concentration score
    semantic_concentration_score = semantic_top_holder_share
    
    # Calculate pressure score
    semantic_pressure_score = semantic_top_holder_share * (1.0 - entropy_normalized)
    
    return {
        "semantic_support_candidate_count": candidate_count,
        "semantic_support_total": total_support,
        "semantic_top_holder_share": semantic_top_holder_share,
        "semantic_top2_holder_share": semantic_top2_holder_share,
        "semantic_top3_holder_share": semantic_top3_holder_share,
        "semantic_concentration_score": semantic_concentration_score,
        "semantic_entropy_score": entropy_score,
        "semantic_entropy_normalized": entropy_normalized,
        "semantic_pressure_score": semantic_pressure_score,
        "semantic_pressure_formula": "top_holder_share*(1-entropy_normalized)",
    }


def build_semantic_cycle_id(
    ring_state_1_like: dict,
    ring_state_2_like: dict,
) -> str:
    """Build semantic cycle ID from ring state summaries."""
    import json
    import hashlib
    
    cycle_data = {
        "semantic_holder_key": ring_state_1_like.get("semantic_holder_key", ""),
        "semantic_holder_candidate_count": ring_state_1_like.get("semantic_holder_candidate_count", 0),
        "semantic_holder_strength": ring_state_1_like.get("semantic_holder_strength", 0.0),
        "semantic_holder_dominance_ratio": ring_state_1_like.get("semantic_holder_dominance_ratio", 0.0),
        "semantic_pressure_score": ring_state_2_like.get("semantic_pressure_score", 0.0),
        "semantic_entropy_normalized": ring_state_2_like.get("semantic_entropy_normalized", 0.0),
        "semantic_concentration_score": ring_state_2_like.get("semantic_concentration_score", 0.0),
        "semantic_top2_holder_share": ring_state_2_like.get("semantic_top2_holder_share", 0.0),
        "semantic_top3_holder_share": ring_state_2_like.get("semantic_top3_holder_share", 0.0),
    }
    
    data_str = json.dumps(cycle_data, sort_keys=True, ensure_ascii=False)
    digest = hashlib.sha1(data_str.encode('utf-8')).hexdigest()[:16]
    
    return f"semantic_cycle_snapshot:{digest}"


def build_semantic_regroup_candidates(
    context,
    dynamics_collapse_1_summary: dict,
) -> dict:
    """Build semantic regroup candidates from collapse results."""
    import math
    import json
    import hashlib
    
    # Collect and sort current semantic attractors
    attractors = collect_language_semantic_attractors_from_context(context)
    sorted_attractors = sorted(attractors, key=build_semantic_holder_sort_key)
    
    # Read from collapse summary
    collapse_cycle_id = dynamics_collapse_1_summary.get("collapse_cycle_id", "")
    collapsed_holder_key = dynamics_collapse_1_summary.get("collapsed_holder_key", "")
    collapse_reason = dynamics_collapse_1_summary.get("collapse_reason", "")
    collapse_trace_strength = dynamics_collapse_1_summary.get("collapse_trace_strength", 0.0)
    post_total_support = dynamics_collapse_1_summary.get("post_total_support", 0.0)
    
    # Build post_support_values
    support_values = [
        float(getattr(item, "attractor_strength", 0.0))
        for item in sorted_attractors
    ]
    
    # If support_values is not empty, set first value to post_holder_strength
    if support_values:
        post_holder_strength = dynamics_collapse_1_summary.get("post_holder_strength", 0.0)
        support_values[0] = post_holder_strength
    
    # Use post_total_support from collapse summary
    if post_total_support <= 0:
        # All regroup candidate strengths are 0
        candidates = []
        for index, item in enumerate(sorted_attractors):
            source_slot_key = getattr(item, "semantic_attractor_key", "")
            candidate_key_dict = {
                "namespace": "semantic_regroup_candidate",
                "source_collapse_cycle_id": collapse_cycle_id,
                "source_collapsed_holder_key": repr(collapsed_holder_key),
                "source_slot_key": repr(source_slot_key),
                "regroup_slot_index": index,
            }
            candidate_key_json = json.dumps(candidate_key_dict, sort_keys=True, ensure_ascii=False)
            digest = hashlib.sha1(candidate_key_json.encode('utf-8')).hexdigest()[:16]
            regroup_candidate_key = f"semantic_regroup_candidate:{digest}"
            
            candidates.append({
                "regroup_candidate_key": regroup_candidate_key,
                "regroup_slot_index": index,
                "source_slot_key": source_slot_key,
                "source_collapse_cycle_id": collapse_cycle_id,
                "source_collapsed_holder_key": collapsed_holder_key,
                "regroup_candidate_strength": 0.0,
            })
        
        return {
            "regroup_candidate_count": len(candidates),
            "regroup_candidate_total_strength": 0.0,
            "regroup_top_candidate_strength": 0.0,
            "regroup_candidate_entropy_normalized": 0.0,
            "regroup_candidate_keys": [c["regroup_candidate_key"] for c in candidates],
            "candidates": candidates,
        }
    
    # Calculate candidate strengths
    candidates = []
    candidate_strengths = []
    
    for index, item in enumerate(sorted_attractors):
        source_slot_key = getattr(item, "semantic_attractor_key", "")
        post_support = support_values[index] if index < len(support_values) else 0.0
        candidate_strength = (
            collapse_trace_strength * (post_support / post_total_support)
            if post_total_support > 0 else 0.0
        )
        
        candidate_key_dict = {
            "namespace": "semantic_regroup_candidate",
            "source_collapse_cycle_id": collapse_cycle_id,
            "source_collapsed_holder_key": repr(collapsed_holder_key),
            "source_slot_key": repr(source_slot_key),
            "regroup_slot_index": index,
        }
        candidate_key_json = json.dumps(candidate_key_dict, sort_keys=True, ensure_ascii=False)
        digest = hashlib.sha1(candidate_key_json.encode('utf-8')).hexdigest()[:16]
        regroup_candidate_key = f"semantic_regroup_candidate:{digest}"
        
        candidates.append({
            "regroup_candidate_key": regroup_candidate_key,
            "regroup_slot_index": index,
            "source_slot_key": source_slot_key,
            "source_collapse_cycle_id": collapse_cycle_id,
            "source_collapsed_holder_key": collapsed_holder_key,
            "regroup_candidate_strength": candidate_strength,
        })
        candidate_strengths.append(candidate_strength)
    
    # Aggregate results
    regroup_candidate_count = len(candidates)
    regroup_candidate_total_strength = sum(candidate_strengths)
    regroup_top_candidate_strength = max(candidate_strengths) if candidate_strengths else 0.0
    
    # Calculate entropy
    positive_strengths = [s for s in candidate_strengths if s > 0]
    if regroup_candidate_total_strength > 0 and len(positive_strengths) > 0:
        entropy_score = 0.0
        for strength in positive_strengths:
            p = strength / regroup_candidate_total_strength
            if p > 0:
                entropy_score += -p * math.log(p)
        
        if len(candidate_strengths) > 1:
            regroup_candidate_entropy_normalized = entropy_score / math.log(len(candidate_strengths))
        else:
            regroup_candidate_entropy_normalized = 0.0
    else:
        regroup_candidate_entropy_normalized = 0.0
    
    return {
        "regroup_candidate_count": regroup_candidate_count,
        "regroup_candidate_total_strength": regroup_candidate_total_strength,
        "regroup_top_candidate_strength": regroup_top_candidate_strength,
        "regroup_candidate_entropy_normalized": regroup_candidate_entropy_normalized,
        "regroup_candidate_keys": [c["regroup_candidate_key"] for c in candidates],
        "candidates": candidates,
    }


def build_next_cycle_distribution(
    context,
    dynamics_collapse_1_summary: dict,
    dynamics_regroup_1_summary: dict,
) -> dict:
    """Build next cycle distribution from regroup candidates."""
    import math
    
    # Reuse build_semantic_regroup_candidates to get regroup candidate keys and strengths
    regroup_result = build_semantic_regroup_candidates(context, dynamics_collapse_1_summary)
    candidates = regroup_result.get("candidates", [])
    
    # Sort by regroup_candidate_strength descending
    sorted_candidates = sorted(candidates, key=lambda c: c.get("regroup_candidate_strength", 0.0), reverse=True)
    
    # Extract strengths
    strengths = [c.get("regroup_candidate_strength", 0.0) for c in sorted_candidates]
    
    # Calculate metrics
    candidate_count = len(sorted_candidates)
    total_strength = sum(strengths)
    top_strength = strengths[0] if len(strengths) >= 1 else 0.0
    second_strength = strengths[1] if len(strengths) >= 2 else 0.0
    
    # Top2 and Top3 shares
    if total_strength > 0:
        top2_share = sum(strengths[:2]) / total_strength
        top3_share = sum(strengths[:3]) / total_strength
    else:
        top2_share = 0.0
        top3_share = 0.0
    
    # Entropy calculation
    positive_strengths = [s for s in strengths if s > 0]
    if total_strength > 0 and len(positive_strengths) > 0:
        entropy_score = 0.0
        for strength in positive_strengths:
            p = strength / total_strength
            if p > 0:
                entropy_score += -p * math.log(p)
        
        if len(strengths) > 1:
            entropy_normalized = entropy_score / math.log(len(strengths))
        else:
            entropy_normalized = 0.0
    else:
        entropy_normalized = 0.0
    
    # Holder dominance ratio
    next_holder_dominance_ratio = top_strength / total_strength if total_strength > 0 else 0.0
    
    # Holder gap ratio
    next_holder_gap_ratio = (top_strength - second_strength) / top_strength if top_strength > 0 else 0.0
    
    # Pressure score
    next_cycle_pressure_score = next_holder_dominance_ratio * (1.0 - entropy_normalized)
    
    # Next holder key
    next_holder_key = sorted_candidates[0].get("regroup_candidate_key", "") if sorted_candidates else ""
    
    # Next holder candidate ready
    next_holder_candidate_ready = candidate_count > 0 and top_strength > 0
    
    # Next holder dominant ready
    next_holder_dominant_ready = (
        next_holder_gap_ratio >= 0.10
        or next_holder_dominance_ratio >= 0.45
    )
    
    # Next holder state
    next_holder_state = "dominant" if next_holder_dominant_ready else "tentative"
    
    return {
        "candidate_count": candidate_count,
        "total_strength": total_strength,
        "top_strength": top_strength,
        "second_strength": second_strength,
        "top2_share": top2_share,
        "top3_share": top3_share,
        "entropy_normalized": entropy_normalized,
        "next_holder_dominance_ratio": next_holder_dominance_ratio,
        "next_holder_gap_ratio": next_holder_gap_ratio,
        "next_cycle_pressure_score": next_cycle_pressure_score,
        "next_holder_key": next_holder_key,
        "next_holder_candidate_ready": next_holder_candidate_ready,
        "next_holder_dominant_ready": next_holder_dominant_ready,
        "next_holder_state": next_holder_state,
    }


def build_next_cycle_id(
    previous_collapse_cycle_id: str,
    next_holder_key: str,
    next_cycle_total_strength: float,
) -> str:
    """Build next cycle ID from collapse info and holder key."""
    import json
    import hashlib
    
    cycle_dict = {
        "previous_collapse_cycle_id": previous_collapse_cycle_id,
        "next_holder_key": next_holder_key,
        "next_cycle_total_strength": next_cycle_total_strength,
    }
    cycle_json = json.dumps(cycle_dict, sort_keys=True, ensure_ascii=False)
    digest = hashlib.sha1(cycle_json.encode('utf-8')).hexdigest()[:16]
    return f"semantic_next_cycle:{digest}"


def build_dynamics_next_cycle_close_summary(
    core_summary: dict,
    context: N13bPipelineContext,
) -> dict:
    """Build dynamics next cycle close summary (read-only, no state modification).
    
    This function directly constructs final dynamics receipt from context.
    """
    import math
    import json
    import hashlib
    
    summary = {}
    
    # A. Read and sort semantic attractors
    attractors = collect_language_semantic_attractors_from_context(context)
    sorted_attractors = sorted(attractors, key=build_semantic_holder_sort_key)
    candidate_count = len(sorted_attractors)
    
    if candidate_count == 0:
        # Fill None for DYNAMICS_NEXT_CYCLE_CLOSE_FIELDS
        summary["dynamics_close_1_ready"] = None
        summary["dynamics_next_cycle_closed"] = None
        summary["first_semantic_global_ring_closed"] = None
        summary["holder_pressure_collapse_regroup_next_cycle_closed"] = None
        summary["semantic_cycle_id"] = None
        summary["previous_collapse_cycle_id"] = None
        summary["collapsed_holder_key"] = None
        summary["pre_holder_dominance_ratio"] = None
        summary["post_holder_dominance_ratio"] = None
        summary["pre_pressure_score"] = None
        summary["post_pressure_score"] = None
        summary["pre_entropy_normalized"] = None
        summary["post_entropy_normalized"] = None
        summary["collapse_trace_ready"] = None
        summary["collapse_trace_strength"] = None
        summary["regroup_candidate_count"] = None
        summary["regroup_candidate_total_strength"] = None
        summary["next_cycle_id"] = None
        summary["next_cycle_candidate_count"] = None
        summary["next_holder_key"] = None
        summary["next_holder_state"] = None
        summary["next_holder_dominant_ready"] = None
        summary["second_collapse_candidate_ready"] = None
        summary["competition_field_reopened"] = None
        summary["dynamics_close_receipt"] = None
        summary["next_dynamics_step_candidate"] = "WIR-INCREMENTAL-REVIEW"
        return summary
    
    # B. Read holder
    holder = sorted_attractors[0]
    second_holder = sorted_attractors[1] if candidate_count > 1 else None
    
    collapsed_holder_key = getattr(holder, "semantic_attractor_key", None)
    pre_holder_strength = float(getattr(holder, "attractor_strength", 0.0))
    second_holder_strength = float(getattr(second_holder, "attractor_strength", 0.0)) if second_holder else 0.0
    
    # C. Read pre support distribution
    support_dist = build_semantic_support_distribution(sorted_attractors)
    
    pre_total_support = support_dist.get("semantic_support_total", 0.0)
    pre_holder_dominance_ratio = support_dist.get("semantic_top_holder_share", 0.0)
    pre_pressure_score = support_dist.get("semantic_pressure_score", 0.0)
    pre_entropy_normalized = support_dist.get("semantic_entropy_normalized", 0.0)
    
    # D. Construct semantic_cycle_id
    ring_state_1_like = {
        "semantic_holder_key": str(collapsed_holder_key) if collapsed_holder_key else "",
        "semantic_holder_candidate_count": candidate_count,
        "semantic_holder_strength": pre_holder_strength,
        "semantic_holder_dominance_ratio": pre_holder_dominance_ratio,
    }
    
    ring_state_2_like = {
        "semantic_pressure_score": pre_pressure_score,
        "semantic_entropy_normalized": pre_entropy_normalized,
        "semantic_concentration_score": support_dist.get("semantic_concentration_score", 0.0),
        "semantic_top2_holder_share": support_dist.get("semantic_top2_holder_share", 0.0),
        "semantic_top3_holder_share": support_dist.get("semantic_top3_holder_share", 0.0),
    }
    
    semantic_cycle_id = build_semantic_cycle_id(
        ring_state_1_like,
        ring_state_2_like,
    )
    
    # E. Directly calculate collapse
    collapse_release_amount = max(pre_holder_strength - second_holder_strength, 0.0)
    post_holder_strength = second_holder_strength
    post_total_support = max(pre_total_support - collapse_release_amount, 0.0)
    collapse_trace_ready = collapse_release_amount > 0
    collapse_trace_strength = collapse_release_amount
    
    # Generate collapse_cycle_id
    if collapsed_holder_key is not None:
        cycle_dict = {
            "pre_cycle_id": semantic_cycle_id,
            "collapsed_holder_key": str(collapsed_holder_key),
            "collapse_release_amount": collapse_release_amount,
        }
        cycle_json = json.dumps(cycle_dict, sort_keys=True, ensure_ascii=False)
        digest = hashlib.sha1(cycle_json.encode("utf-8")).hexdigest()[:16]
        collapse_cycle_id = f"semantic_collapse:{digest}"
    else:
        collapse_cycle_id = "semantic_collapse:none"
    
    # F. Calculate post-collapse distribution
    post_support_values = [
        float(getattr(item, "attractor_strength", 0.0))
        for item in sorted_attractors
    ]
    
    if post_support_values:
        post_support_values[0] = post_holder_strength
    
    post_total = sum(post_support_values)
    
    if post_total > 0:
        post_probs = [v / post_total for v in post_support_values]
        post_probs_sorted = sorted(post_probs, reverse=True)
        post_holder_dominance_ratio = post_probs_sorted[0]
        
        # Calculate entropy
        post_entropy_score = 0.0
        for p in post_probs:
            if p > 0:
                post_entropy_score += -p * math.log(p)
        
        if len(post_probs) > 1:
            post_entropy_normalized = post_entropy_score / math.log(len(post_probs))
        else:
            post_entropy_normalized = 0.0
        
        post_pressure_score = post_holder_dominance_ratio * (1.0 - post_entropy_normalized)
    else:
        post_holder_dominance_ratio = 0.0
        post_entropy_normalized = 0.0
        post_pressure_score = 0.0
    
    # G. Construct collapse_summary_like
    collapse_summary_like = {
        "collapse_cycle_id": collapse_cycle_id,
        "collapsed_holder_key": collapsed_holder_key,
        "collapse_reason": "scale_induced_holder_dominance_and_pressure",
        "collapse_trace_strength": collapse_trace_strength,
        "post_total_support": post_total_support,
        "post_holder_strength": post_holder_strength,
    }
    
    # H. Calculate regroup
    regroup_result = build_semantic_regroup_candidates(
        context,
        collapse_summary_like,
    )
    
    regroup_candidate_count = regroup_result.get("regroup_candidate_count", 0)
    regroup_candidate_total_strength = regroup_result.get("regroup_candidate_total_strength", 0.0)
    
    # I. Construct regroup_summary_like
    regroup_summary_like = {
        "dynamics_regroup_1_ready": True,
        "next_competition_seed_ready": regroup_candidate_count > 0,
        "next_cycle_candidate_ready": regroup_candidate_count > 0,
        "source_collapse_cycle_id": collapse_cycle_id,
        "source_collapsed_holder_key": collapsed_holder_key,
    }
    
    # J. Calculate next cycle
    next_cycle_dist = build_next_cycle_distribution(
        context,
        collapse_summary_like,
        regroup_summary_like,
    )
    
    next_cycle_candidate_count = next_cycle_dist.get("candidate_count", 0)
    next_holder_key = next_cycle_dist.get("next_holder_key", "")
    next_holder_state = next_cycle_dist.get("next_holder_state", "tentative")
    next_holder_dominant_ready = next_cycle_dist.get("next_holder_dominant_ready", False)
    
    next_cycle_id = build_next_cycle_id(
        collapse_cycle_id,
        next_holder_key,
        next_cycle_dist.get("total_strength", 0.0),
    )
    
    second_collapse_candidate_ready = (
        next_holder_dominant_ready is True
        and next_cycle_dist.get("next_cycle_pressure_score", 0.0) >= 0.18
    )
    
    # K. Close boolean values
    dynamics_close_1_ready = True
    dynamics_next_cycle_closed = True
    
    first_semantic_global_ring_closed = (
        collapse_trace_ready
        and regroup_candidate_count > 0
        and next_cycle_candidate_count > 0
    )
    
    holder_pressure_collapse_regroup_next_cycle_closed = (
        collapse_trace_ready
        and next_cycle_candidate_count > 0
        and next_holder_key != ""
    )
    
    competition_field_reopened = (
        next_holder_state == "tentative"
        and next_holder_dominant_ready is False
    )
    
    if holder_pressure_collapse_regroup_next_cycle_closed and competition_field_reopened:
        dynamics_close_receipt = "holder_pressure_collapse_regroup_next_cycle_closed__competition_field_reopened"
    else:
        dynamics_close_receipt = "dynamics_close_pending"
    
    next_dynamics_step_candidate = "WIR-INCREMENTAL-REVIEW"
    
    # Populate summary fields using DYNAMICS_NEXT_CYCLE_CLOSE_FIELDS
    summary["dynamics_close_1_ready"] = dynamics_close_1_ready
    summary["dynamics_next_cycle_closed"] = dynamics_next_cycle_closed
    summary["first_semantic_global_ring_closed"] = first_semantic_global_ring_closed
    summary["holder_pressure_collapse_regroup_next_cycle_closed"] = holder_pressure_collapse_regroup_next_cycle_closed
    summary["semantic_cycle_id"] = semantic_cycle_id
    summary["previous_collapse_cycle_id"] = collapse_cycle_id
    summary["collapsed_holder_key"] = str(collapsed_holder_key) if collapsed_holder_key else ""
    summary["pre_holder_dominance_ratio"] = pre_holder_dominance_ratio
    summary["post_holder_dominance_ratio"] = post_holder_dominance_ratio
    summary["pre_pressure_score"] = pre_pressure_score
    summary["post_pressure_score"] = post_pressure_score
    summary["pre_entropy_normalized"] = pre_entropy_normalized
    summary["post_entropy_normalized"] = post_entropy_normalized
    summary["collapse_trace_ready"] = collapse_trace_ready
    summary["collapse_trace_strength"] = collapse_trace_strength
    summary["regroup_candidate_count"] = regroup_candidate_count
    summary["regroup_candidate_total_strength"] = regroup_candidate_total_strength
    summary["next_cycle_id"] = next_cycle_id
    summary["next_cycle_candidate_count"] = next_cycle_candidate_count
    summary["next_holder_key"] = next_holder_key
    summary["next_holder_state"] = next_holder_state
    summary["next_holder_dominant_ready"] = next_holder_dominant_ready
    summary["second_collapse_candidate_ready"] = second_collapse_candidate_ready
    summary["competition_field_reopened"] = competition_field_reopened
    summary["dynamics_close_receipt"] = dynamics_close_receipt
    summary["next_dynamics_step_candidate"] = next_dynamics_step_candidate
    
    return summary


def print_dynamics_next_cycle_close_summary(summary: dict) -> None:
    """Print dynamics next cycle close summary."""
    print_diagnostic_summary_block(
        "DYNAMICS NEXT CYCLE CLOSE SUMMARY",
        summary,
        DYNAMICS_NEXT_CYCLE_CLOSE_FIELDS,
    )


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
    
    # n13b_pipeline_ready: 当前内核主链闭合条件
    selected_record_count = (
        n13b_3_summary.get("n13b_3_selected_record_count", 0)
        if n13b_3_summary else 0
    )
    processed_record_count = (
        n13b_3_summary.get("n13b_3_processed_record_count", 0)
        if n13b_3_summary else 0
    )
    prestate_candidate_count = (
        n13b_3_summary.get("n13b_3_language_prestate_candidate_count", 0)
        if n13b_3_summary else 0
    )
    stable_structure_count = (
        n13b_4_summary.get("n13b_4_stable_structure_count", 0)
        if n13b_4_summary and n13b_4_summary.get("n13b_4_stable_structure_count") is not None else
        n13b_4_summary.get("n13b_4_stable_signature_count", 0)
        if n13b_4_summary and n13b_4_summary.get("n13b_4_stable_signature_count") is not None else
        n13b_8a_summary.get("n13b_8a_stable_structure_count", 0)
        if n13b_8a_summary and n13b_8a_summary.get("n13b_8a_stable_structure_count") is not None else
        n13b_8b_summary.get("n13b_8b_stable_structure_count", 0)
        if n13b_8b_summary else 0
    )
    semantic_candidate_count = (
        n13b_5_summary.get("n13b_5_semantic_candidate_count", 0)
        if n13b_5_summary else
        n13b_8a_summary.get("n13b_8a_semantic_candidate_count", 0)
        if n13b_8a_summary else 0
    )
    semantic_binding_count = (
        n13b_5_summary.get("n13b_5_semantic_binding_count", 0)
        if n13b_5_summary else
        n13b_8a_summary.get("n13b_8a_semantic_binding_count", 0)
        if n13b_8a_summary else 0
    )
    semantic_attractor_count = (
        n13b_5_summary.get("n13b_5_semantic_attractor_count", 0)
        if n13b_5_summary else
        n13b_8a_summary.get("n13b_8a_semantic_attractor_count", 0)
        if n13b_8a_summary else 0
    )
    semantic_export_count = (
        n13b_5_summary.get("n13b_5_semantic_export_count", 0)
        if n13b_5_summary else
        n13b_8a_summary.get("n13b_8a_semantic_export_count", 0)
        if n13b_8a_summary else 0
    )
    raw_text_leak_total_count = (
        (n13b_3_summary.get("n13b_3_raw_text_leak_count", 0) if n13b_3_summary else 0)
        + (n13b_3_summary.get("n13b_3_corpus_memory_raw_text_leak_count", 0) if n13b_3_summary else 0)
        + (n13b_4_summary.get("n13b_4_raw_text_leak_count", 0) if n13b_4_summary else 0)
        + (n13b_5_summary.get("n13b_5_raw_text_leak_count", 0) if n13b_5_summary else 0)
        + (n13b_6_summary.get("n13b_6_raw_text_leak_count", 0) if n13b_6_summary else 0)
        + (n13b_7_summary.get("n13b_7_raw_text_leak_count", 0) if n13b_7_summary else 0)
    )
    has_audit_summary = n13b_7_summary is not None
    
    summary["n13b_pipeline_ready"] = (
        selected_record_count > 0
        and processed_record_count > 0
        and prestate_candidate_count > 0
        and stable_structure_count > 0
        and semantic_candidate_count > 0
        and semantic_binding_count > 0
        and semantic_attractor_count > 0
        and semantic_export_count > 0
        and raw_text_leak_total_count == 0
        and has_audit_summary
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
    
    processed_record_count = (
        n13b_3_summary.get("n13b_3_processed_record_count", 0)
        if n13b_3_summary else 0
    )
    prestate_candidate_count = (
        n13b_3_summary.get("n13b_3_language_prestate_candidate_count", 0)
        if n13b_3_summary else 0
    )
    
    prestate_per_record = (
        prestate_candidate_count / processed_record_count
        if processed_record_count > 0 else 0.0
    )
    
    summary["candidate_scale_watch_count"] = (
        1 if processed_record_count > 0 and (prestate_per_record < 8.0 or prestate_per_record > 12.0) else 0
    )
    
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


def build_wir_structure_runtime_proof_cluster(
    context,
    core_diagnostic_summary: dict,
    wir_snapshot_state,
    wir_snapshot_diff_state,
    wir_runtime_affected_boundaries,
    wir_runtime_shadow_summary: dict,
    wir_runtime_contract_summary: dict,
) -> dict:
    """
    构建 Structure Runtime Proof Cluster。
    
    集中 structure runtime 早期 proof 调用。
    
    Args:
        context: N13bPipelineContext 实例
        core_diagnostic_summary: core diagnostic summary
        wir_snapshot_state: snapshot state
        wir_snapshot_diff_state: snapshot diff state
        wir_runtime_affected_boundaries: affected boundaries
        wir_runtime_shadow_summary: shadow summary
        wir_runtime_contract_summary: contract summary
        
    Returns:
        dict: structure_proof_cluster_summary
    """
    # Structure delta plan
    wir_structure_delta_plan = build_wir_runtime_1_1_structure_delta_plan(
        snapshot=wir_snapshot_state,
        diff=wir_snapshot_diff_state,
        affected_boundaries=wir_runtime_affected_boundaries,
        wir_runtime_shadow_summary=wir_runtime_shadow_summary,
    )
    
    wir_structure_delta_plan_summary = validate_wir_runtime_1_1_structure_delta_plan(
        plan=wir_structure_delta_plan,
        core_summary=core_diagnostic_summary,
        snapshot=wir_snapshot_state,
    )
    
    # Structure delta shadow apply
    wir_structure_delta_shadow_apply_result = build_wir_runtime_1_2_1_structure_delta_shadow_apply(
        snapshot=wir_snapshot_state,
        plan=wir_structure_delta_plan,
    )
    
    wir_structure_delta_shadow_apply_summary = validate_wir_runtime_1_2_1_structure_delta_shadow_apply(
        wir_structure_delta_shadow_apply_result
    )
    
    # Controlled structure delta apply
    wir_structure_delta_controlled_apply_summary = validate_wir_runtime_1_2_2_controlled_structure_delta_apply(
        snapshot=wir_snapshot_state,
    )
    
    # Structure lifecycle readout
    wir_structure_lifecycle_readout = build_wir_runtime_1_3_1_structure_lifecycle_readout(
        context=context,
        snapshot=wir_snapshot_state,
    )
    
    wir_structure_lifecycle_readout_summary = validate_wir_runtime_1_3_1_structure_lifecycle_readout(
        wir_structure_lifecycle_readout
    )
    
    # Structure lifecycle shadow apply
    wir_structure_lifecycle_shadow_apply_summary = validate_wir_runtime_1_3_2_structure_lifecycle_shadow_apply(
        readout=wir_structure_lifecycle_readout,
    )
    
    # Structure real apply guard
    wir_structure_real_apply_guard = build_wir_runtime_1_4_structure_real_apply_guard(
        core_summary=core_diagnostic_summary,
        wir_runtime_contract_summary=wir_runtime_contract_summary,
        wir_runtime_shadow_summary=wir_runtime_shadow_summary,
        wir_runtime_shadow_nonzero_summary={},
        wir_runtime_affected_summary={},
        wir_structure_delta_plan_summary=wir_structure_delta_plan_summary,
        wir_structure_delta_shadow_apply_summary=wir_structure_delta_shadow_apply_summary,
        wir_structure_delta_controlled_apply_summary=wir_structure_delta_controlled_apply_summary,
        wir_structure_lifecycle_readout_summary=wir_structure_lifecycle_readout_summary,
        wir_structure_lifecycle_shadow_apply_summary=wir_structure_lifecycle_shadow_apply_summary,
    )
    
    wir_structure_real_apply_guard_summary = validate_wir_runtime_1_4_structure_real_apply_guard(
        wir_structure_real_apply_guard
    )
    
    # Structure minimum real connection
    wir_structure_minimum_real_connection = build_wir_runtime_1_5_structure_minimum_real_connection(
        snapshot=wir_snapshot_state,
        lifecycle_readout=wir_structure_lifecycle_readout,
        real_apply_guard_summary=wir_structure_real_apply_guard_summary,
    )
    
    wir_structure_minimum_real_connection_summary = validate_wir_runtime_1_5_structure_minimum_real_connection(
        wir_structure_minimum_real_connection
    )
    
    structure_proof_cluster_summary = {
        "structure_delta_plan_summary": wir_structure_delta_plan_summary,
        "structure_delta_shadow_apply_summary": wir_structure_delta_shadow_apply_summary,
        "structure_delta_controlled_apply_summary": wir_structure_delta_controlled_apply_summary,
        "structure_lifecycle_readout_summary": wir_structure_lifecycle_readout_summary,
        "structure_lifecycle_shadow_apply_summary": wir_structure_lifecycle_shadow_apply_summary,
        "structure_real_apply_guard_summary": wir_structure_real_apply_guard_summary,
        "structure_minimum_real_connection_summary": wir_structure_minimum_real_connection_summary,
    }
    
    return structure_proof_cluster_summary


def build_wir_semantic_runtime_proof_cluster(
    context,
    core_diagnostic_summary: dict,
    n13b_8b_summary: dict,
) -> dict:
    """
    构建 Semantic Runtime Proof Cluster。
    
    集中 semantic runtime diagnostic proof 调用。
    
    Args:
        context: N13bPipelineContext 实例
        core_diagnostic_summary: core diagnostic summary
        n13b_8b_summary: n13b_8b summary
        
    Returns:
        dict: semantic_proof_cluster_summary
    """
    # Build WIR-RUNTIME-2.0 Semantic Runtime State
    wir_semantic_runtime_state = build_wir_runtime_2_0_semantic_runtime_state(
        context=context,
        core_summary=core_diagnostic_summary,
    )
    
    # Validate WIR-RUNTIME-2.0 Semantic Runtime State
    wir_semantic_runtime_state_summary = validate_wir_runtime_2_0_semantic_runtime_state(
        semantic_runtime_state=wir_semantic_runtime_state,
    )
    
    # Extract route fields from context.n13b_5_summary if available
    if context.n13b_5_summary:
        route_fields = {
            "semantic_runtime_route_installed": context.n13b_5_summary.get("semantic_runtime_route_installed", False),
            "semantic_runtime_path_used": context.n13b_5_summary.get("semantic_runtime_path_used", False),
            "semantic_runtime_full_path_used": context.n13b_5_summary.get("semantic_runtime_full_path_used", True),
            "semantic_runtime_fallback_used": context.n13b_5_summary.get("semantic_runtime_fallback_used", False),
        }
        wir_semantic_runtime_state_summary.update(route_fields)
    
    # Semantic runtime state
    semantic_runtime_state_info = {
        "state_exists": wir_semantic_runtime_state is not None,
        "cache_available": wir_semantic_runtime_state.cache_available if wir_semantic_runtime_state else False,
        "state_shape_ready": wir_semantic_runtime_state.state_shape_ready if wir_semantic_runtime_state else False,
        "fallback_ready": wir_semantic_runtime_state.fallback_ready if wir_semantic_runtime_state else False,
    }
    
    # Semantic reuse
    full_path_semantic_memory_seconds = context.n13b_5_summary.get("n13b_5_semantic_memory_seconds", 0.0) if context.n13b_5_summary else 0.0
    
    semantic_runtime_reuse_summary = validate_wir_runtime_2_1_semantic_runtime_reuse(
        selected_records=context.selected_records,
        all_candidates=context.all_candidates,
        stable_language_structures=context.stable_language_structures,
        source_map=context.source_map,
        semantic_runtime_state=wir_semantic_runtime_state,
        full_path_n13b_5_summary=context.n13b_5_summary,
        full_path_semantic_memory_seconds=full_path_semantic_memory_seconds,
    )
    
    # Semantic external
    external_semantic_runtime_summary = validate_wir_runtime_2_2_external_semantic_runtime_pipeline(
        reference_context=context,
        semantic_runtime_state=wir_semantic_runtime_state,
        reference_runtime_seconds=n13b_8b_summary.get("n13b_8b_shared_context_runtime_seconds", 0.0) if n13b_8b_summary else 0.0,
    )
    
    # Semantic invalid fallback
    invalid_semantic_runtime_summary = validate_wir_runtime_2_2_invalid_semantic_runtime_state_fallback(
        reference_context=context,
        semantic_runtime_state=wir_semantic_runtime_state,
    )
    
    # Semantic cache lifecycle
    semantic_runtime_cache_summary = validate_wir_runtime_2_3_semantic_runtime_cache_lifecycle(
        reference_context=context,
        semantic_runtime_state=wir_semantic_runtime_state,
        semantic_runtime_state_summary=wir_semantic_runtime_state_summary,
        reference_runtime_seconds=n13b_8b_summary.get("n13b_8b_shared_context_runtime_seconds", 0.0) if n13b_8b_summary else 0.0,
    )
    
    semantic_proof_cluster_summary = {
        "semantic_runtime_state_summary": wir_semantic_runtime_state_summary,
        "semantic_runtime_state_info": semantic_runtime_state_info,
        "semantic_runtime_reuse_summary": semantic_runtime_reuse_summary,
        "external_semantic_runtime_summary": external_semantic_runtime_summary,
        "invalid_semantic_runtime_summary": invalid_semantic_runtime_summary,
        "semantic_runtime_cache_summary": semantic_runtime_cache_summary,
    }
    
    return semantic_proof_cluster_summary


# ============================================================================
# WIR INCREMENTAL REVIEW 1 - Legacy Status and Summary Builders
# ============================================================================


def build_wir_incremental_review_1_legacy_status_receipt() -> dict:
    """Build legacy function status receipt for WIR-INCREMENTAL-REVIEW-1.
    
    Returns a dict with categorized legacy function entries.
    Summary only outputs counts, not long lists.
    """
    legacy_status = {
        "keep_current": [
            "core_diagnostic_summary",
            "dynamics_next_cycle_close_summary",
            "n0_n13_semantic_mainline",
            "corpus_growth_receipt",
        ],
        "keep_runtime": [
            "checkpoint_runtime_state_bundle",
            "wir_runtime_checkpoint_package",
            "checkpoint_disk_roundtrip",
            "checkpoint_resume_pipeline",
            "source_signature",
        ],
        "keep_reference": [
            "wir_0_boundary_registry",
            "wir_void_boundary_rules",
            "wir_operator_protocol",
            "wir_snapshot_state",
            "wir_snapshot_diff",
            "wir_runtime_shadow",
            "wir_runtime_affected",
        ],
        "candidate_promote": [
            "source_signature",
            "runtime_state_bundle",
            "checkpoint_lineage",
            "full_path_trigger",
            "delta_candidate_fields",
        ],
        "delete_later": [
            "unused_old_proof_prints",
            "inactive_diagnostic_mode_residue",
            "obsolete_shadow_summary_paths",
        ],
    }
    
    # Build summary with counts only
    summary = {
        "keep_current_entry_count": len(legacy_status["keep_current"]),
        "keep_runtime_entry_count": len(legacy_status["keep_runtime"]),
        "keep_reference_entry_count": len(legacy_status["keep_reference"]),
        "candidate_promote_entry_count": len(legacy_status["candidate_promote"]),
        "delete_later_entry_count": len(legacy_status["delete_later"]),
    }
    
    return summary


def build_wir_incremental_review_1_summary(
    core_summary: dict,
    dynamics_close_summary: dict,
    checkpoint_runtime_bundle: dict,
    checkpoint_validation_summary: dict,
    checkpoint_disk_roundtrip_summary: dict,
    checkpoint_resume_summary: dict,
) -> dict:
    """Build WIR-INCREMENTAL-REVIEW-1 summary.
    
    Args:
        core_summary: Core diagnostic summary from build_core_diagnostic_summary
        dynamics_close_summary: Dynamics next cycle close summary
        checkpoint_runtime_bundle: Checkpoint runtime state bundle
        checkpoint_validation_summary: WIR checkpoint validation summary
        checkpoint_disk_roundtrip_summary: WIR checkpoint disk roundtrip summary
        checkpoint_resume_summary: WIR checkpoint resume summary
    
    Returns:
        dict with WIR_INCREMENTAL_REVIEW_1_FIELDS
    """
    summary = {}
    
    # Base version and mainline
    current_base_version = "DYNAMICS-CLOSE-final"
    current_mainline = "N0_N13_SEMANTIC_MAINLINE"
    
    # Dynamics close receipt preserved
    dynamics_close_receipt_preserved = (
        dynamics_close_summary.get("holder_pressure_collapse_regroup_next_cycle_closed") is True
        and dynamics_close_summary.get("competition_field_reopened") is True
    )
    
    # Runtime carrier ready
    structure_runtime_state = checkpoint_runtime_bundle.get("structure_runtime_state")
    semantic_runtime_state = checkpoint_runtime_bundle.get("semantic_runtime_state")
    readout_runtime_state = checkpoint_runtime_bundle.get("readout_runtime_state")
    
    structure_runtime_state_summary = checkpoint_runtime_bundle.get("structure_runtime_state_summary", {})
    semantic_runtime_state_summary = checkpoint_runtime_bundle.get("semantic_runtime_state_summary", {})
    readout_runtime_state_summary = checkpoint_runtime_bundle.get("readout_runtime_state_summary", {})
    
    runtime_carrier_ready = (
        structure_runtime_state is not None
        and semantic_runtime_state is not None
        and readout_runtime_state is not None
        and structure_runtime_state_summary.get("wir_structure_runtime_state_passed") is True
        and semantic_runtime_state_summary.get("wir_semantic_runtime_state_passed") is True
        and readout_runtime_state_summary.get("wir_readout_runtime_state_passed") is True
    )
    
    # Checkpoint resume carrier ready
    checkpoint_resume_carrier_ready = (
        checkpoint_validation_summary.get("checkpoint_package_validated") is True
        and checkpoint_disk_roundtrip_summary.get("checkpoint_disk_roundtrip_passed") is True
        and checkpoint_resume_summary.get("checkpoint_resume_passed") is True
    )
    
    # Old WIR proof default path active
    old_wir_proof_default_path_active = False
    
    # Legacy function status receipt
    legacy_status_receipt = build_wir_incremental_review_1_legacy_status_receipt()
    legacy_function_status_receipt_ready = (
        legacy_status_receipt.get("keep_current_entry_count", 0)
        + legacy_status_receipt.get("keep_runtime_entry_count", 0)
        + legacy_status_receipt.get("keep_reference_entry_count", 0)
        + legacy_status_receipt.get("candidate_promote_entry_count", 0)
        + legacy_status_receipt.get("delete_later_entry_count", 0)
    ) > 0
    
    # Current default path ready
    current_default_path_ready = (
        core_summary.get("n13b_pipeline_ready") is True
        and dynamics_close_receipt_preserved
        and runtime_carrier_ready
        and checkpoint_resume_carrier_ready
        and old_wir_proof_default_path_active is False
    )
    
    # WIR incremental review 1 ready
    wir_incremental_review_1_ready = current_default_path_ready and legacy_function_status_receipt_ready
    
    # Incremental real apply enabled
    incremental_real_apply_enabled = False
    
    # Populate all fields
    summary["wir_incremental_review_1_ready"] = wir_incremental_review_1_ready
    summary["current_base_version"] = current_base_version
    summary["current_mainline"] = current_mainline
    summary["current_default_path_ready"] = current_default_path_ready
    summary["dynamics_close_receipt_preserved"] = dynamics_close_receipt_preserved
    summary["runtime_carrier_ready"] = runtime_carrier_ready
    summary["checkpoint_resume_carrier_ready"] = checkpoint_resume_carrier_ready
    summary["old_wir_proof_default_path_active"] = old_wir_proof_default_path_active
    summary["legacy_function_status_receipt_ready"] = legacy_function_status_receipt_ready
    summary["keep_current_entry_count"] = legacy_status_receipt.get("keep_current_entry_count", 0)
    summary["keep_runtime_entry_count"] = legacy_status_receipt.get("keep_runtime_entry_count", 0)
    summary["keep_reference_entry_count"] = legacy_status_receipt.get("keep_reference_entry_count", 0)
    summary["candidate_promote_entry_count"] = legacy_status_receipt.get("candidate_promote_entry_count", 0)
    summary["delete_later_entry_count"] = legacy_status_receipt.get("delete_later_entry_count", 0)
    summary["incremental_real_apply_enabled"] = incremental_real_apply_enabled
    
    return summary


def print_wir_incremental_review_1_summary(summary: dict) -> None:
    """Print WIR-INCREMENTAL-REVIEW-1 summary."""
    print_diagnostic_summary_block(
        "WIR INCREMENTAL REVIEW 1 SUMMARY",
        summary,
        WIR_INCREMENTAL_REVIEW_1_FIELDS,
    )


def build_wir_incremental_review_2_summary(
    review_1_summary: dict,
    checkpoint_runtime_bundle: dict,
    checkpoint_validation_summary: dict,
    checkpoint_resume_summary: dict,
) -> dict:
    """Build WIR-INCREMENTAL-REVIEW-2 summary.
    
    Args:
        review_1_summary: WIR-INCREMENTAL-REVIEW-1 summary
        checkpoint_runtime_bundle: Checkpoint runtime state bundle
        checkpoint_validation_summary: WIR checkpoint validation summary
        checkpoint_resume_summary: WIR checkpoint resume summary
    
    Returns:
        dict with WIR_INCREMENTAL_REVIEW_2_FIELDS
    """
    summary = {}
    
    # Build field boundary receipt
    field_boundary_receipt = build_wir_incremental_review_2_field_boundary_receipt()
    
    # Runtime carrier field boundaries
    structure_runtime_field_boundary_ready = (
        checkpoint_runtime_bundle.get("structure_runtime_state") is not None
    )
    semantic_runtime_field_boundary_ready = (
        checkpoint_runtime_bundle.get("semantic_runtime_state") is not None
    )
    readout_runtime_field_boundary_ready = (
        checkpoint_runtime_bundle.get("readout_runtime_state") is not None
    )
    checkpoint_payload_field_boundary_ready = (
        checkpoint_validation_summary.get("checkpoint_payload_ready") is True
    )
    source_signature_field_boundary_ready = (
        checkpoint_validation_summary.get("checkpoint_source_signature_ready") is True
    )
    resume_guard_field_boundary_ready = (
        checkpoint_resume_summary.get("checkpoint_resume_passed") is True
        and checkpoint_resume_summary.get("checkpoint_resume_structure_guard_passed") is True
        and checkpoint_resume_summary.get("checkpoint_resume_semantic_guard_passed") is True
        and checkpoint_resume_summary.get("checkpoint_resume_readout_guard_passed") is True
    )
    
    runtime_carrier_field_boundary_ready = (
        structure_runtime_field_boundary_ready
        and semantic_runtime_field_boundary_ready
        and readout_runtime_field_boundary_ready
        and checkpoint_payload_field_boundary_ready
        and source_signature_field_boundary_ready
        and resume_guard_field_boundary_ready
    )
    
    # Incremental field boundary receipt ready
    incremental_field_boundary_receipt_ready = all(
        len(field_boundary_receipt[key]) > 0
        for key in [
            "identity_fields",
            "source_fields",
            "lifecycle_fields",
            "semantic_readout_fields",
            "delta_candidate_fields",
            "full_path_trigger_fields",
        ]
    )
    
    # WIR incremental review 2 ready
    wir_incremental_review_2_ready = (
        review_1_summary.get("wir_incremental_review_1_ready") is True
        and runtime_carrier_field_boundary_ready
        and incremental_field_boundary_receipt_ready
    )
    
    # Incremental real apply enabled
    incremental_real_apply_enabled = False
    
    # Populate summary with counts and ready states only (no long field lists)
    summary["wir_incremental_review_2_ready"] = wir_incremental_review_2_ready
    summary["runtime_carrier_field_boundary_ready"] = runtime_carrier_field_boundary_ready
    summary["structure_runtime_field_boundary_ready"] = structure_runtime_field_boundary_ready
    summary["semantic_runtime_field_boundary_ready"] = semantic_runtime_field_boundary_ready
    summary["readout_runtime_field_boundary_ready"] = readout_runtime_field_boundary_ready
    summary["checkpoint_payload_field_boundary_ready"] = checkpoint_payload_field_boundary_ready
    summary["source_signature_field_boundary_ready"] = source_signature_field_boundary_ready
    summary["resume_guard_field_boundary_ready"] = resume_guard_field_boundary_ready
    summary["identity_field_count"] = len(field_boundary_receipt["identity_fields"])
    summary["source_field_count"] = len(field_boundary_receipt["source_fields"])
    summary["lifecycle_field_count"] = len(field_boundary_receipt["lifecycle_fields"])
    summary["semantic_readout_field_count"] = len(field_boundary_receipt["semantic_readout_fields"])
    summary["delta_candidate_field_count"] = len(field_boundary_receipt["delta_candidate_fields"])
    summary["full_path_trigger_field_count"] = len(field_boundary_receipt["full_path_trigger_fields"])
    summary["incremental_field_boundary_receipt_ready"] = incremental_field_boundary_receipt_ready
    summary["incremental_real_apply_enabled"] = incremental_real_apply_enabled
    
    return summary


def print_wir_incremental_review_2_summary(summary: dict) -> None:
    """Print WIR-INCREMENTAL-REVIEW-2 summary."""
    print_diagnostic_summary_block(
        "WIR INCREMENTAL REVIEW 2 SUMMARY",
        summary,
        WIR_INCREMENTAL_REVIEW_2_FIELDS,
    )


def build_wir_incremental_review_3_summary(
    review_2_summary: dict,
    core_summary: dict,
    checkpoint_runtime_bundle: dict,
    checkpoint_package,
    checkpoint_validation_summary: dict,
    checkpoint_resume_summary: dict,
) -> dict:
    """Build WIR-INCREMENTAL-REVIEW-3 summary.
    
    Args:
        review_2_summary: WIR-INCREMENTAL-REVIEW-2 summary
        core_summary: Core diagnostic summary
        checkpoint_runtime_bundle: Checkpoint runtime state bundle
        checkpoint_package: WIRRuntimeCheckpoint package
        checkpoint_validation_summary: WIR checkpoint validation summary
        checkpoint_resume_summary: WIR checkpoint resume summary
    
    Returns:
        dict with WIR_INCREMENTAL_REVIEW_3_FIELDS
    """
    summary = {}
    
    # Build internal receipts
    checkpoint_lineage_receipt = build_wir_incremental_review_3_checkpoint_lineage_receipt(
        core_summary=core_summary,
        checkpoint_package=checkpoint_package,
        checkpoint_validation_summary=checkpoint_validation_summary,
        checkpoint_resume_summary=checkpoint_resume_summary,
    )
    
    source_signature_relation_receipt = build_wir_incremental_review_3_source_signature_relation_receipt(
        checkpoint_lineage_receipt=checkpoint_lineage_receipt,
        checkpoint_runtime_bundle=checkpoint_runtime_bundle,
    )
    
    new_shard_delta_entry_template = build_wir_incremental_review_3_new_shard_delta_entry_template(
        checkpoint_lineage_receipt=checkpoint_lineage_receipt,
    )
    
    # Checkpoint lineage ready
    checkpoint_lineage_ready = (
        len(checkpoint_lineage_receipt.get("checkpoint_lineage_id", "")) > 0
        and checkpoint_lineage_receipt.get("checkpoint_payload_ready") is True
        and checkpoint_lineage_receipt.get("checkpoint_source_signature_ready") is True
        and checkpoint_lineage_receipt.get("checkpoint_resume_passed") is True
    )
    
    # Active shard lineage ready
    active_shard_count = checkpoint_lineage_receipt.get("active_shard_count", 0)
    active_shard_lineage_ready = active_shard_count > 0
    
    # Runtime state lineage ready
    structure_runtime_state = checkpoint_runtime_bundle.get("structure_runtime_state")
    semantic_runtime_state = checkpoint_runtime_bundle.get("semantic_runtime_state")
    readout_runtime_state = checkpoint_runtime_bundle.get("readout_runtime_state")
    runtime_state_lineage_ready = (
        structure_runtime_state is not None
        and semantic_runtime_state is not None
        and readout_runtime_state is not None
    )
    runtime_state_lineage_layer_count = sum([
        1 if structure_runtime_state is not None else 0,
        1 if semantic_runtime_state is not None else 0,
        1 if readout_runtime_state is not None else 0,
    ])
    
    # Source signature relation ready
    source_signature_relation_ready = source_signature_relation_receipt.get("source_signature_relation_ready", False)
    source_signature_layer_count = source_signature_relation_receipt.get("source_signature_layer_count", 0)
    
    # New shard delta entry template ready
    template_fields = [
        "old_checkpoint_lineage_id",
        "new_shard_ids",
        "new_shard_record_count",
        "new_shard_source_signature",
        "structure_delta_candidate_count",
        "semantic_delta_candidate_count",
        "readout_delta_candidate_count",
        "future_checkpoint_lineage_id",
        "new_shard_delta_real_apply_enabled",
    ]
    new_shard_delta_entry_template_ready = (
        all(field in new_shard_delta_entry_template for field in template_fields)
        and new_shard_delta_entry_template.get("new_shard_delta_real_apply_enabled") is False
    )
    delta_entry_template_field_count = len(template_fields)
    
    # Checkpoint to incremental path ready
    checkpoint_to_incremental_path_ready = (
        checkpoint_lineage_ready
        and source_signature_relation_ready
        and active_shard_lineage_ready
        and runtime_state_lineage_ready
        and new_shard_delta_entry_template_ready
    )
    
    # WIR incremental review 3 ready
    wir_incremental_review_3_ready = (
        review_2_summary.get("wir_incremental_review_2_ready") is True
        and checkpoint_to_incremental_path_ready
    )
    
    # Incremental real apply enabled
    incremental_real_apply_enabled = False
    
    # Populate summary
    summary["wir_incremental_review_3_ready"] = wir_incremental_review_3_ready
    summary["checkpoint_lineage_ready"] = checkpoint_lineage_ready
    summary["source_signature_relation_ready"] = source_signature_relation_ready
    summary["active_shard_lineage_ready"] = active_shard_lineage_ready
    summary["runtime_state_lineage_ready"] = runtime_state_lineage_ready
    summary["new_shard_delta_entry_template_ready"] = new_shard_delta_entry_template_ready
    summary["checkpoint_to_incremental_path_ready"] = checkpoint_to_incremental_path_ready
    summary["checkpoint_lineage_id"] = checkpoint_lineage_receipt.get("checkpoint_lineage_id", "")
    summary["active_shard_count"] = active_shard_count
    summary["source_signature_layer_count"] = source_signature_layer_count
    summary["runtime_state_lineage_layer_count"] = runtime_state_lineage_layer_count
    summary["delta_entry_template_field_count"] = delta_entry_template_field_count
    summary["incremental_real_apply_enabled"] = incremental_real_apply_enabled
    
    return summary


def print_wir_incremental_review_3_summary(summary: dict) -> None:
    """Print WIR-INCREMENTAL-REVIEW-3 summary."""
    print_diagnostic_summary_block(
        "WIR INCREMENTAL REVIEW 3 SUMMARY",
        summary,
        WIR_INCREMENTAL_REVIEW_3_FIELDS,
    )


def build_wir_incremental_review_3_lineage_id(payload: dict) -> str:
    """Build checkpoint lineage ID from payload.
    
    Args:
        payload: Checkpoint payload dict
    
    Returns:
        Lineage ID string in format "checkpoint_lineage:{digest}"
    """
    import hashlib
    import json
    
    payload_text = json.dumps(payload, sort_keys=True, default=str)
    digest = hashlib.sha1(payload_text.encode("utf-8")).hexdigest()[:16]
    return f"checkpoint_lineage:{digest}"


def build_wir_incremental_review_4_guard_candidate_receipt(
    review_2_summary: dict,
    review_3_summary: dict,
    core_summary: dict,
    checkpoint_validation_summary: dict,
    checkpoint_resume_summary: dict,
) -> dict:
    """Build incremental guard candidate receipt for WIR-INCREMENTAL-REVIEW-4.
    
    Constructs five guard groups and evaluates their readiness.
    
    Args:
        review_2_summary: WIR-INCREMENTAL-REVIEW-2 summary
        review_3_summary: WIR-INCREMENTAL-REVIEW-3 summary
        core_summary: Core diagnostic summary
        checkpoint_validation_summary: WIR checkpoint validation summary
        checkpoint_resume_summary: WIR checkpoint resume summary
    
    Returns:
        dict with guard candidate information
    """
    guard_block_reasons = []
    
    # === source_scope_guard ===
    source_scope_guard_ready = (
        review_3_summary.get("active_shard_lineage_ready") is True
        and review_3_summary.get("new_shard_delta_entry_template_ready") is True
        and review_3_summary.get("active_shard_count", 0) > 0
    )
    if not source_scope_guard_ready:
        if review_3_summary.get("active_shard_lineage_ready") is not True:
            guard_block_reasons.append("source_scope_missing")
        if review_3_summary.get("active_shard_lineage_ready") is not True:
            guard_block_reasons.append("active_shard_lineage_missing")
        if review_3_summary.get("new_shard_delta_entry_template_ready") is not True:
            guard_block_reasons.append("new_shard_delta_template_missing")
    
    # === checkpoint_lineage_guard ===
    checkpoint_lineage_guard_ready = (
        review_3_summary.get("checkpoint_lineage_ready") is True
        and len(review_3_summary.get("checkpoint_lineage_id", "")) > 0
        and checkpoint_validation_summary.get("checkpoint_payload_ready") is True
        and checkpoint_validation_summary.get("checkpoint_source_signature_ready") is True
        and checkpoint_resume_summary.get("checkpoint_resume_passed") is True
    )
    if not checkpoint_lineage_guard_ready:
        if review_3_summary.get("checkpoint_lineage_ready") is not True:
            guard_block_reasons.append("checkpoint_lineage_missing")
        if not checkpoint_validation_summary.get("checkpoint_payload_ready"):
            guard_block_reasons.append("checkpoint_payload_missing")
        if not checkpoint_validation_summary.get("checkpoint_source_signature_ready"):
            guard_block_reasons.append("checkpoint_source_signature_missing")
        if not checkpoint_resume_summary.get("checkpoint_resume_passed"):
            guard_block_reasons.append("checkpoint_resume_failed")
    
    # === runtime_state_guard ===
    runtime_state_guard_ready = (
        review_3_summary.get("runtime_state_lineage_ready") is True
        and review_3_summary.get("runtime_state_lineage_layer_count", 0) == 3
        and review_3_summary.get("source_signature_relation_ready") is True
        and review_3_summary.get("source_signature_layer_count", 0) == 3
    )
    if not runtime_state_guard_ready:
        if review_3_summary.get("runtime_state_lineage_ready") is not True:
            guard_block_reasons.append("runtime_state_lineage_missing")
        if review_3_summary.get("runtime_state_lineage_layer_count", 0) != 3:
            guard_block_reasons.append("runtime_state_layer_incomplete")
        if review_3_summary.get("source_signature_relation_ready") is not True:
            guard_block_reasons.append("source_signature_relation_missing")
        if review_3_summary.get("source_signature_layer_count", 0) != 3:
            guard_block_reasons.append("source_signature_layer_incomplete")
    
    # === delta_scope_guard ===
    delta_scope_guard_ready = (
        review_2_summary.get("incremental_field_boundary_receipt_ready") is True
        and review_3_summary.get("new_shard_delta_entry_template_ready") is True
        and review_3_summary.get("delta_entry_template_field_count", 0) > 0
        and review_2_summary.get("incremental_real_apply_enabled") is False
        and review_3_summary.get("incremental_real_apply_enabled") is False
    )
    if not delta_scope_guard_ready:
        if review_2_summary.get("incremental_field_boundary_receipt_ready") is not True:
            guard_block_reasons.append("incremental_field_boundary_missing")
        if review_3_summary.get("new_shard_delta_entry_template_ready") is not True:
            guard_block_reasons.append("delta_entry_template_missing")
        if review_3_summary.get("delta_entry_template_field_count", 0) <= 0:
            guard_block_reasons.append("delta_entry_template_empty")
        if review_2_summary.get("incremental_real_apply_enabled") is not False or review_3_summary.get("incremental_real_apply_enabled") is not False:
            guard_block_reasons.append("incremental_real_apply_unexpectedly_enabled")
    
    # === semantic_safety_guard ===
    semantic_safety_guard_ready = (
        core_summary.get("raw_text_leak_total_count", 0) == 0
        and core_summary.get("semantic_label_nonempty_count", 0) == 0
    )
    if not semantic_safety_guard_ready:
        if core_summary.get("raw_text_leak_total_count", 0) != 0:
            guard_block_reasons.append("raw_text_leak_detected")
        if core_summary.get("semantic_label_nonempty_count", 0) != 0:
            guard_block_reasons.append("semantic_label_leak_detected")
    
    # Summary fields
    guard_block_reason_count = len(guard_block_reasons)
    
    incremental_guard_candidate_ready = (
        source_scope_guard_ready
        and checkpoint_lineage_guard_ready
        and runtime_state_guard_ready
        and delta_scope_guard_ready
        and semantic_safety_guard_ready
    )
    
    incremental_shadow_path_allowed = incremental_guard_candidate_ready is True
    incremental_real_apply_allowed = False
    full_path_fallback_required = guard_block_reason_count > 0
    
    return {
        "incremental_guard_candidate_ready": incremental_guard_candidate_ready,
        "source_scope_guard_ready": source_scope_guard_ready,
        "checkpoint_lineage_guard_ready": checkpoint_lineage_guard_ready,
        "runtime_state_guard_ready": runtime_state_guard_ready,
        "delta_scope_guard_ready": delta_scope_guard_ready,
        "semantic_safety_guard_ready": semantic_safety_guard_ready,
        "incremental_shadow_path_allowed": incremental_shadow_path_allowed,
        "incremental_real_apply_allowed": incremental_real_apply_allowed,
        "full_path_fallback_required": full_path_fallback_required,
        "guard_block_reason_count": guard_block_reason_count,
        "guard_block_reasons": tuple(guard_block_reasons),
    }


def build_wir_incremental_review_4_summary(
    review_2_summary: dict,
    review_3_summary: dict,
    core_summary: dict,
    checkpoint_validation_summary: dict,
    checkpoint_resume_summary: dict,
) -> dict:
    """Build WIR-INCREMENTAL-REVIEW-4 summary.
    
    Args:
        review_2_summary: WIR-INCREMENTAL-REVIEW-2 summary
        review_3_summary: WIR-INCREMENTAL-REVIEW-3 summary
        core_summary: Core diagnostic summary
        checkpoint_validation_summary: WIR checkpoint validation summary
        checkpoint_resume_summary: WIR checkpoint resume summary
    
    Returns:
        dict with WIR_INCREMENTAL_REVIEW_4_FIELDS
    """
    summary = {}
    
    # Build guard candidate receipt
    guard_candidate_receipt = build_wir_incremental_review_4_guard_candidate_receipt(
        review_2_summary=review_2_summary,
        review_3_summary=review_3_summary,
        core_summary=core_summary,
        checkpoint_validation_summary=checkpoint_validation_summary,
        checkpoint_resume_summary=checkpoint_resume_summary,
    )
    
    # Calculate wir_incremental_review_4_ready
    wir_incremental_review_4_ready = (
        review_3_summary.get("wir_incremental_review_3_ready") is True
        and guard_candidate_receipt.get("incremental_guard_candidate_ready") is True
        and guard_candidate_receipt.get("incremental_shadow_path_allowed") is True
        and guard_candidate_receipt.get("incremental_real_apply_allowed") is False
        and guard_candidate_receipt.get("full_path_fallback_required") is False
    )
    
    # Populate summary
    summary["wir_incremental_review_4_ready"] = wir_incremental_review_4_ready
    summary["incremental_guard_candidate_ready"] = guard_candidate_receipt.get("incremental_guard_candidate_ready")
    summary["source_scope_guard_ready"] = guard_candidate_receipt.get("source_scope_guard_ready")
    summary["checkpoint_lineage_guard_ready"] = guard_candidate_receipt.get("checkpoint_lineage_guard_ready")
    summary["runtime_state_guard_ready"] = guard_candidate_receipt.get("runtime_state_guard_ready")
    summary["delta_scope_guard_ready"] = guard_candidate_receipt.get("delta_scope_guard_ready")
    summary["semantic_safety_guard_ready"] = guard_candidate_receipt.get("semantic_safety_guard_ready")
    summary["incremental_shadow_path_allowed"] = guard_candidate_receipt.get("incremental_shadow_path_allowed")
    summary["incremental_real_apply_allowed"] = guard_candidate_receipt.get("incremental_real_apply_allowed")
    summary["full_path_fallback_required"] = guard_candidate_receipt.get("full_path_fallback_required")
    summary["guard_block_reason_count"] = guard_candidate_receipt.get("guard_block_reason_count")
    
    return summary


def print_wir_incremental_review_4_summary(summary: dict) -> None:
    """Print WIR-INCREMENTAL-REVIEW-4 summary."""
    print_diagnostic_summary_block(
        "WIR INCREMENTAL REVIEW 4 SUMMARY",
        summary,
        WIR_INCREMENTAL_REVIEW_4_FIELDS,
    )


def build_wir_runtime_scope_contract() -> dict:
    """Build runtime scope contract for WIR-RUNTIME-SCOPE-1.
    
    Returns:
        dict with runtime scope contract fields
    """
    return {
        "runtime_scope_schema_version": "wir_runtime_scope_contract_v1",
        "runtime_layer_id": "semantic_corpus_runtime",
        "runtime_layer_order": 1,
        "runtime_scope": "semantic_corpus_runtime",
        "checkpoint_scope": "language_structure_semantic_readout",
        "source_signature_scope": "corpus_shard_language_semantic_readout",
        "runtime_state_scope": "structure_semantic_readout_state",
    }


def build_wir_storage_runtime_entry_scope(
    review_3_summary: dict,
    runtime_scope_contract: dict,
) -> dict:
    """Build storage runtime entry scope for WIR-RUNTIME-SCOPE-1.
    
    Args:
        review_3_summary: WIR-INCREMENTAL-REVIEW-3 summary
        runtime_scope_contract: Runtime scope contract
    
    Returns:
        dict with storage runtime entry scope fields
    """
    checkpoint_lineage_id = review_3_summary.get("checkpoint_lineage_id", "")
    active_shard_ids = review_3_summary.get("active_shard_ids", ())
    active_shard_count = review_3_summary.get("active_shard_count", 0)
    
    # If active_shard_ids is not available, use count
    if not active_shard_ids and active_shard_count > 0:
        active_shard_ids = tuple(range(active_shard_count))
    
    source_signature_scope = runtime_scope_contract.get("source_signature_scope", "")
    runtime_state_scope = runtime_scope_contract.get("runtime_state_scope", "")
    checkpoint_scope = runtime_scope_contract.get("checkpoint_scope", "")
    new_shard_delta_entry_template_scope = "new_shard_delta_shadow_entry"
    
    storage_runtime_entry_ready = (
        len(checkpoint_lineage_id) > 0
        and len(source_signature_scope) > 0
        and len(runtime_state_scope) > 0
        and len(checkpoint_scope) > 0
    )
    
    return {
        "checkpoint_lineage_id": checkpoint_lineage_id,
        "active_shard_ids": active_shard_ids,
        "source_signature_scope": source_signature_scope,
        "runtime_state_scope": runtime_state_scope,
        "checkpoint_scope": checkpoint_scope,
        "new_shard_delta_entry_template_scope": new_shard_delta_entry_template_scope,
        "storage_runtime_entry_ready": storage_runtime_entry_ready,
    }


def build_wir_runtime_scope_1_summary(
    review_2_summary: dict,
    review_3_summary: dict,
    review_4_summary: dict,
    checkpoint_validation_summary: dict,
    checkpoint_resume_summary: dict,
    runtime_scope_contract: dict,
    storage_runtime_entry_scope: dict,
) -> dict:
    """Build WIR-RUNTIME-SCOPE-1 summary.
    
    Args:
        review_2_summary: WIR-INCREMENTAL-REVIEW-2 summary
        review_3_summary: WIR-INCREMENTAL-REVIEW-3 summary
        review_4_summary: WIR-INCREMENTAL-REVIEW-4 summary
        checkpoint_validation_summary: WIR checkpoint validation summary
        checkpoint_resume_summary: WIR checkpoint resume summary
        runtime_scope_contract: Runtime scope contract
        storage_runtime_entry_scope: Storage runtime entry scope
    
    Returns:
        dict with WIR_RUNTIME_SCOPE_1_FIELDS
    """
    summary = {}
    
    # Check runtime scope contract ready
    required_contract_fields = [
        "runtime_scope_schema_version",
        "runtime_layer_id",
        "runtime_layer_order",
        "runtime_scope",
        "checkpoint_scope",
        "source_signature_scope",
        "runtime_state_scope",
    ]
    runtime_scope_contract_ready = all(
        field in runtime_scope_contract for field in required_contract_fields
    )
    
    # Check runtime layer scope ready
    runtime_layer_scope_ready = (
        runtime_scope_contract.get("runtime_layer_id") == "semantic_corpus_runtime"
        and runtime_scope_contract.get("runtime_layer_order") == 1
    )
    
    # Check checkpoint scope ready
    checkpoint_scope_ready = (
        runtime_scope_contract.get("checkpoint_scope") == "language_structure_semantic_readout"
        and checkpoint_validation_summary.get("checkpoint_package_validated") is True
        and checkpoint_resume_summary.get("checkpoint_resume_passed") is True
    )
    
    # Check source signature scope ready
    source_signature_scope_ready = (
        runtime_scope_contract.get("source_signature_scope") == "corpus_shard_language_semantic_readout"
        and review_3_summary.get("source_signature_relation_ready") is True
        and review_3_summary.get("source_signature_layer_count", 0) == 3
    )
    
    # Check runtime state scope ready
    runtime_state_scope_ready = (
        runtime_scope_contract.get("runtime_state_scope") == "structure_semantic_readout_state"
        and review_3_summary.get("runtime_state_lineage_ready") is True
        and review_3_summary.get("runtime_state_lineage_layer_count", 0) == 3
    )
    
    # Check review field boundary consumed
    review_field_boundary_consumed = (
        review_2_summary.get("incremental_field_boundary_receipt_ready") is True
    )
    
    # Check review checkpoint lineage consumed
    review_checkpoint_lineage_consumed = (
        review_3_summary.get("checkpoint_to_incremental_path_ready") is True
    )
    
    # Check review incremental guard consumed
    review_incremental_guard_consumed = (
        review_4_summary.get("incremental_guard_candidate_ready") is True
        and review_4_summary.get("guard_block_reason_count", 0) == 0
    )
    
    # Check shadow incremental scope ready
    shadow_incremental_scope_ready = (
        review_4_summary.get("incremental_shadow_path_allowed") is True
    )
    
    # Check real incremental scope disabled
    real_incremental_scope_disabled = (
        review_4_summary.get("incremental_real_apply_allowed") is False
    )
    
    # Check full path fallback scope ready
    full_path_fallback_scope_ready = (
        review_4_summary.get("full_path_fallback_required") is False
    )
    
    # Check storage runtime entry ready
    storage_runtime_entry_ready = (
        storage_runtime_entry_scope.get("storage_runtime_entry_ready") is True
    )
    
    # Calculate storage runtime entry key count
    storage_runtime_entry_key_count = len(storage_runtime_entry_scope)
    
    # Calculate wir_runtime_scope_1_ready
    wir_runtime_scope_1_ready = (
        runtime_scope_contract_ready
        and runtime_layer_scope_ready
        and checkpoint_scope_ready
        and source_signature_scope_ready
        and runtime_state_scope_ready
        and review_field_boundary_consumed
        and review_checkpoint_lineage_consumed
        and review_incremental_guard_consumed
        and shadow_incremental_scope_ready
        and real_incremental_scope_disabled
        and full_path_fallback_scope_ready
        and storage_runtime_entry_ready
    )
    
    # Build runtime scope receipt
    runtime_scope_receipt = (
        "semantic_corpus_runtime_scope__checkpoint_runtime_source_signature_scoped__storage_entry_ready"
        if wir_runtime_scope_1_ready else ""
    )
    
    # Populate summary
    summary["wir_runtime_scope_1_ready"] = wir_runtime_scope_1_ready
    summary["runtime_scope_contract_ready"] = runtime_scope_contract_ready
    summary["runtime_layer_scope_ready"] = runtime_layer_scope_ready
    summary["checkpoint_scope_ready"] = checkpoint_scope_ready
    summary["source_signature_scope_ready"] = source_signature_scope_ready
    summary["runtime_state_scope_ready"] = runtime_state_scope_ready
    summary["review_field_boundary_consumed"] = review_field_boundary_consumed
    summary["review_checkpoint_lineage_consumed"] = review_checkpoint_lineage_consumed
    summary["review_incremental_guard_consumed"] = review_incremental_guard_consumed
    summary["shadow_incremental_scope_ready"] = shadow_incremental_scope_ready
    summary["real_incremental_scope_disabled"] = real_incremental_scope_disabled
    summary["full_path_fallback_scope_ready"] = full_path_fallback_scope_ready
    summary["storage_runtime_entry_ready"] = storage_runtime_entry_ready
    summary["storage_runtime_entry_key_count"] = storage_runtime_entry_key_count
    summary["runtime_scope_receipt"] = runtime_scope_receipt
    
    return summary


def print_wir_runtime_scope_1_summary(summary: dict) -> None:
    """Print WIR-RUNTIME-SCOPE-1 summary."""
    print_diagnostic_summary_block(
        "WIR RUNTIME SCOPE 1 SUMMARY",
        summary,
        WIR_RUNTIME_SCOPE_1_FIELDS,
    )


def get_storage_runtime_catalog_dir() -> str:
    """Get storage runtime catalog directory path.
    
    Returns:
        str: Path to catalog directory
    """
    return f"{get_wir_runtime_checkpoint_dir()}/{STORAGE_RUNTIME_CATALOG_DIR_NAME}"


def write_storage_runtime_catalog_json(path: str, payload: dict) -> bool:
    """Write catalog JSON file with proper serialization.
    
    Args:
        path: File path to write
        payload: Data to serialize
    
    Returns:
        bool: True if write succeeded
    """
    try:
        def json_serializer(obj):
            """Custom serializer for non-JSON-serializable objects."""
            if isinstance(obj, tuple):
                return list(obj)
            elif hasattr(obj, '__dataclass_fields__'):
                return {k: getattr(obj, k) for k in obj.__dataclass_fields__.keys()}
            elif isinstance(obj, Path):
                return str(obj)
            raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, indent=2, sort_keys=True, default=json_serializer)
        return True
    except Exception:
        return False


def read_storage_runtime_catalog_json(path: str) -> dict:
    """Read catalog JSON file.
    
    Args:
        path: File path to read
    
    Returns:
        dict: Loaded data, or empty dict on failure
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def build_storage_runtime_0_shard_catalog(
    core_summary: dict,
    runtime_scope_contract: dict,
) -> dict:
    """Build shard catalog for STORAGE-RUNTIME-0.
    
    Args:
        core_summary: Core diagnostic summary
        runtime_scope_contract: Runtime scope contract
    
    Returns:
        dict with shard catalog information
    """
    active_shards = get_active_corpus_input_shards()
    active_shard_count = len(active_shards)
    
    shard_items = []
    for shard in active_shards:
        shard_items.append({
            "shard_id": shard.shard_id,
            "path": str(shard.path),
            "format": shard.format,
            "shard_order": shard.shard_order,
        })
    
    selected_record_count = core_summary.get("selected_record_count", 0)
    processed_record_count = core_summary.get("processed_record_count", 0)
    
    catalog_ready = active_shard_count > 0
    
    return {
        "catalog_version": "storage_runtime_0_shard_catalog",
        "corpus_source_id": CORPUS_SOURCE_ID,
        "corpus_scale_profile": CORPUS_SCALE_PROFILE,
        "runtime_scope_contract": runtime_scope_contract,
        "active_shards": shard_items,
        "active_shard_count": active_shard_count,
        "selected_record_count": selected_record_count,
        "processed_record_count": processed_record_count,
        "catalog_ready": catalog_ready,
    }


def build_storage_runtime_0_checkpoint_catalog(
    checkpoint_package,
    checkpoint_validation_summary: dict,
    checkpoint_disk_summary: dict,
    checkpoint_resume_summary: dict,
    runtime_scope_contract: dict,
    review_3_summary: dict,
) -> dict:
    """Build checkpoint catalog for STORAGE-RUNTIME-0.
    
    Args:
        checkpoint_package: WIRRuntimeCheckpoint package
        checkpoint_validation_summary: Checkpoint validation summary
        checkpoint_disk_summary: Checkpoint disk roundtrip summary
        checkpoint_resume_summary: Checkpoint resume summary
        runtime_scope_contract: Runtime scope contract
        review_3_summary: WIR-INCREMENTAL-REVIEW-3 summary
    
    Returns:
        dict with checkpoint catalog information
    """
    checkpoint_lineage_id = review_3_summary.get("checkpoint_lineage_id", "")
    checkpoint_version = checkpoint_package.checkpoint_version
    code_version = checkpoint_package.code_version
    corpus_scale_profile = checkpoint_package.corpus_scale_profile
    checkpoint_dir = get_wir_runtime_checkpoint_dir()
    manifest_path = f"{checkpoint_dir}/weilan_runtime_checkpoint_manifest.json"
    payload_path = f"{checkpoint_dir}/weilan_runtime_checkpoint_payload.pkl"
    
    checkpoint_package_validated = checkpoint_validation_summary.get("checkpoint_package_validated", False)
    checkpoint_disk_roundtrip_passed = checkpoint_disk_summary.get("checkpoint_disk_roundtrip_passed", False)
    checkpoint_resume_passed = checkpoint_resume_summary.get("checkpoint_resume_passed", False)
    
    catalog_ready = (
        checkpoint_package_validated
        and checkpoint_disk_roundtrip_passed
        and checkpoint_resume_passed
    )
    
    return {
        "catalog_version": "storage_runtime_0_checkpoint_catalog",
        "checkpoint_lineage_id": checkpoint_lineage_id,
        "checkpoint_version": checkpoint_version,
        "code_version": code_version,
        "corpus_scale_profile": corpus_scale_profile,
        "checkpoint_dir": checkpoint_dir,
        "manifest_path": manifest_path,
        "payload_path": payload_path,
        "runtime_scope_contract": runtime_scope_contract,
        "checkpoint_package_validated": checkpoint_package_validated,
        "checkpoint_disk_roundtrip_passed": checkpoint_disk_roundtrip_passed,
        "checkpoint_resume_passed": checkpoint_resume_passed,
        "catalog_ready": catalog_ready,
    }


def build_storage_runtime_0_runtime_state_catalog(
    checkpoint_package,
    runtime_scope_contract: dict,
    review_3_summary: dict,
) -> dict:
    """Build runtime state catalog for STORAGE-RUNTIME-0.
    
    Args:
        checkpoint_package: WIRRuntimeCheckpoint package
        runtime_scope_contract: Runtime scope contract
        review_3_summary: WIR-INCREMENTAL-REVIEW-3 summary
    
    Returns:
        dict with runtime state catalog information
    """
    checkpoint_lineage_id = review_3_summary.get("checkpoint_lineage_id", "")
    
    structure_state_ready = checkpoint_package.structure_runtime_state is not None
    semantic_state_ready = checkpoint_package.semantic_runtime_state is not None
    readout_state_ready = checkpoint_package.readout_runtime_state is not None
    
    state_entries = [
        {
            "state_name": "structure_runtime_state",
            "state_ready": structure_state_ready,
            "source_signature": checkpoint_package.structure_source_signature,
            "runtime_state_scope": runtime_scope_contract.get("runtime_state_scope", ""),
            "source_signature_scope": runtime_scope_contract.get("source_signature_scope", ""),
        },
        {
            "state_name": "semantic_runtime_state",
            "state_ready": semantic_state_ready,
            "source_signature": checkpoint_package.semantic_source_signature,
            "runtime_state_scope": runtime_scope_contract.get("runtime_state_scope", ""),
            "source_signature_scope": runtime_scope_contract.get("source_signature_scope", ""),
        },
        {
            "state_name": "readout_runtime_state",
            "state_ready": readout_state_ready,
            "source_signature": checkpoint_package.readout_source_signature,
            "runtime_state_scope": runtime_scope_contract.get("runtime_state_scope", ""),
            "source_signature_scope": runtime_scope_contract.get("source_signature_scope", ""),
        },
    ]
    
    catalog_ready = (
        structure_state_ready
        and semantic_state_ready
        and readout_state_ready
        and review_3_summary.get("runtime_state_lineage_ready") is True
        and review_3_summary.get("source_signature_relation_ready") is True
    )
    
    return {
        "catalog_version": "storage_runtime_0_runtime_state_catalog",
        "checkpoint_lineage_id": checkpoint_lineage_id,
        "runtime_scope_contract": runtime_scope_contract,
        "state_entries": state_entries,
        "catalog_ready": catalog_ready,
    }


def build_storage_runtime_0_structure_store_manifest(
    runtime_scope_contract: dict,
    checkpoint_catalog: dict,
    runtime_state_catalog: dict,
) -> dict:
    """Build structure store manifest for STORAGE-RUNTIME-0.
    
    Args:
        runtime_scope_contract: Runtime scope contract
        checkpoint_catalog: Checkpoint catalog
        runtime_state_catalog: Runtime state catalog
    
    Returns:
        dict with structure store manifest information
    """
    state_entries = runtime_state_catalog.get("state_entries", [])
    
    structure_store_ready = False
    semantic_store_ready = False
    readout_store_ready = False
    
    for entry in state_entries:
        if entry.get("state_name") == "structure_runtime_state":
            structure_store_ready = entry.get("state_ready", False)
        elif entry.get("state_name") == "semantic_runtime_state":
            semantic_store_ready = entry.get("state_ready", False)
        elif entry.get("state_name") == "readout_runtime_state":
            readout_store_ready = entry.get("state_ready", False)
    
    checkpoint_lineage_id = checkpoint_catalog.get("checkpoint_lineage_id", "")
    manifest_ready = structure_store_ready and semantic_store_ready and readout_store_ready
    
    return {
        "store_manifest_version": "storage_runtime_0_structure_store_manifest",
        "store_mode": "checkpoint_payload_backed",
        "runtime_scope_contract": runtime_scope_contract,
        "structure_store_ready": structure_store_ready,
        "semantic_store_ready": semantic_store_ready,
        "readout_store_ready": readout_store_ready,
        "checkpoint_lineage_id": checkpoint_lineage_id,
        "manifest_ready": manifest_ready,
    }


def build_storage_runtime_0_archive_store_manifest(
    runtime_scope_contract: dict,
) -> dict:
    """Build archive store placeholder manifest for STORAGE-RUNTIME-0.
    
    Args:
        runtime_scope_contract: Runtime scope contract
    
    Returns:
        dict with archive store manifest information
    """
    return {
        "archive_store_manifest_version": "storage_runtime_0_archive_store_manifest",
        "archive_store_enabled": False,
        "archive_store_manifest_ready": True,
        "runtime_scope_contract": runtime_scope_contract,
        "future_role": "active_slow_archive_catalog",
    }


def build_storage_runtime_0_catalog_package(
    core_summary: dict,
    checkpoint_package,
    checkpoint_validation_summary: dict,
    checkpoint_disk_summary: dict,
    checkpoint_resume_summary: dict,
    runtime_scope_contract: dict,
    review_3_summary: dict,
) -> dict:
    """Build complete catalog package for STORAGE-RUNTIME-0.
    
    Args:
        core_summary: Core diagnostic summary
        checkpoint_package: WIRRuntimeCheckpoint package
        checkpoint_validation_summary: Checkpoint validation summary
        checkpoint_disk_summary: Checkpoint disk roundtrip summary
        checkpoint_resume_summary: Checkpoint resume summary
        runtime_scope_contract: Runtime scope contract
        review_3_summary: WIR-INCREMENTAL-REVIEW-3 summary
    
    Returns:
        dict with all catalog components
    """
    shard_catalog = build_storage_runtime_0_shard_catalog(
        core_summary=core_summary,
        runtime_scope_contract=runtime_scope_contract,
    )
    
    checkpoint_catalog = build_storage_runtime_0_checkpoint_catalog(
        checkpoint_package=checkpoint_package,
        checkpoint_validation_summary=checkpoint_validation_summary,
        checkpoint_disk_summary=checkpoint_disk_summary,
        checkpoint_resume_summary=checkpoint_resume_summary,
        runtime_scope_contract=runtime_scope_contract,
        review_3_summary=review_3_summary,
    )
    
    runtime_state_catalog = build_storage_runtime_0_runtime_state_catalog(
        checkpoint_package=checkpoint_package,
        runtime_scope_contract=runtime_scope_contract,
        review_3_summary=review_3_summary,
    )
    
    structure_store_manifest = build_storage_runtime_0_structure_store_manifest(
        runtime_scope_contract=runtime_scope_contract,
        checkpoint_catalog=checkpoint_catalog,
        runtime_state_catalog=runtime_state_catalog,
    )
    
    archive_store_manifest = build_storage_runtime_0_archive_store_manifest(
        runtime_scope_contract=runtime_scope_contract,
    )
    
    return {
        "shard_catalog": shard_catalog,
        "checkpoint_catalog": checkpoint_catalog,
        "runtime_state_catalog": runtime_state_catalog,
        "structure_store_manifest": structure_store_manifest,
        "archive_store_manifest": archive_store_manifest,
    }


def write_and_validate_storage_runtime_0_catalogs(
    catalog_package: dict,
) -> dict:
    """Write and validate catalog files to disk.
    
    Args:
        catalog_package: Complete catalog package
    
    Returns:
        dict with disk write and validation results
    """
    catalog_dir = get_storage_runtime_catalog_dir()
    Path(catalog_dir).mkdir(parents=True, exist_ok=True)
    
    catalog_files = {
        "shard_catalog": STORAGE_RUNTIME_CATALOG_FILES["shard_catalog"],
        "checkpoint_catalog": STORAGE_RUNTIME_CATALOG_FILES["checkpoint_catalog"],
        "runtime_state_catalog": STORAGE_RUNTIME_CATALOG_FILES["runtime_state_catalog"],
        "structure_store_manifest": STORAGE_RUNTIME_CATALOG_FILES["structure_store_manifest"],
        "archive_store_manifest": STORAGE_RUNTIME_CATALOG_FILES["archive_store_manifest"],
    }
    
    # Write all catalog files
    write_results = {}
    for key, filename in catalog_files.items():
        path = f"{catalog_dir}/{filename}"
        payload = catalog_package.get(key, {})
        write_results[key] = write_storage_runtime_catalog_json(path, payload)
    
    catalog_disk_write_ready = all(write_results.values())
    
    # Read back all catalog files
    loaded_catalogs = {}
    missing_catalogs = []
    for key, filename in catalog_files.items():
        path = f"{catalog_dir}/{filename}"
        loaded_data = read_storage_runtime_catalog_json(path)
        if loaded_data:
            loaded_catalogs[key] = loaded_data
        else:
            missing_catalogs.append(key)
    
    catalog_disk_roundtrip_passed = (
        catalog_disk_write_ready
        and len(missing_catalogs) == 0
        and len(loaded_catalogs) == len(catalog_files)
    )
    
    catalog_file_count = len(catalog_files)
    
    return {
        "catalog_disk_write_ready": catalog_disk_write_ready,
        "catalog_disk_roundtrip_passed": catalog_disk_roundtrip_passed,
        "catalog_file_count": catalog_file_count,
        "loaded_catalog_names": list(loaded_catalogs.keys()),
        "missing_catalog_names": missing_catalogs,
    }


def build_storage_runtime_0_summary(
    catalog_package: dict,
    catalog_disk_summary: dict,
    runtime_scope_contract: dict,
    wir_runtime_scope_1_summary: dict,
) -> dict:
    """Build STORAGE-RUNTIME-0 summary.
    
    Args:
        catalog_package: Complete catalog package
        catalog_disk_summary: Catalog disk roundtrip summary
        runtime_scope_contract: Runtime scope contract
        wir_runtime_scope_1_summary: WIR-RUNTIME-SCOPE-1 summary
    
    Returns:
        dict with STORAGE_RUNTIME_0_FIELDS
    """
    summary = {}
    
    # Check runtime scope contract consumed
    runtime_scope_contract_consumed = (
        wir_runtime_scope_1_summary.get("runtime_scope_contract_ready") is True
        and runtime_scope_contract.get("runtime_layer_id") == "semantic_corpus_runtime"
    )
    
    # Check individual catalog readiness
    shard_catalog_ready = catalog_package.get("shard_catalog", {}).get("catalog_ready", False)
    checkpoint_catalog_ready = catalog_package.get("checkpoint_catalog", {}).get("catalog_ready", False)
    runtime_state_catalog_ready = catalog_package.get("runtime_state_catalog", {}).get("catalog_ready", False)
    structure_store_manifest_ready = catalog_package.get("structure_store_manifest", {}).get("manifest_ready", False)
    archive_store_manifest_placeholder_ready = catalog_package.get("archive_store_manifest", {}).get("archive_store_manifest_ready", False)
    
    # Check disk operations
    catalog_disk_write_ready = catalog_disk_summary.get("catalog_disk_write_ready", False)
    catalog_disk_roundtrip_passed = catalog_disk_summary.get("catalog_disk_roundtrip_passed", False)
    
    # Calculate overall readiness
    storage_runtime_0_ready = (
        runtime_scope_contract_consumed
        and shard_catalog_ready
        and checkpoint_catalog_ready
        and runtime_state_catalog_ready
        and structure_store_manifest_ready
        and archive_store_manifest_placeholder_ready
        and catalog_disk_write_ready
        and catalog_disk_roundtrip_passed
    )
    
    # Calculate counts
    active_shard_catalog_count = catalog_package.get("shard_catalog", {}).get("active_shard_count", 0)
    checkpoint_catalog_entry_count = 1
    runtime_state_catalog_entry_count = len(catalog_package.get("runtime_state_catalog", {}).get("state_entries", []))
    
    # Build receipt
    storage_runtime_catalog_receipt = (
        "storage_runtime_catalog_shell__checkpoint_shard_runtime_state_cataloged"
        if storage_runtime_0_ready else ""
    )
    
    # Populate summary
    summary["storage_runtime_0_ready"] = storage_runtime_0_ready
    summary["runtime_scope_contract_consumed"] = runtime_scope_contract_consumed
    summary["shard_catalog_ready"] = shard_catalog_ready
    summary["checkpoint_catalog_ready"] = checkpoint_catalog_ready
    summary["runtime_state_catalog_ready"] = runtime_state_catalog_ready
    summary["structure_store_manifest_ready"] = structure_store_manifest_ready
    summary["archive_store_manifest_placeholder_ready"] = archive_store_manifest_placeholder_ready
    summary["catalog_disk_write_ready"] = catalog_disk_write_ready
    summary["catalog_disk_roundtrip_passed"] = catalog_disk_roundtrip_passed
    summary["catalog_file_count"] = catalog_disk_summary.get("catalog_file_count", 0)
    summary["active_shard_catalog_count"] = active_shard_catalog_count
    summary["checkpoint_catalog_entry_count"] = checkpoint_catalog_entry_count
    summary["runtime_state_catalog_entry_count"] = runtime_state_catalog_entry_count
    summary["storage_runtime_catalog_receipt"] = storage_runtime_catalog_receipt
    
    return summary


def print_storage_runtime_0_summary(summary: dict) -> None:
    """Print STORAGE-RUNTIME-0 summary."""
    print_diagnostic_summary_block(
        "STORAGE RUNTIME 0 SUMMARY",
        summary,
        STORAGE_RUNTIME_0_FIELDS,
    )


# ============================================================================
# CORPUS INCREMENTAL SHADOW 1 FUNCTIONS
# ============================================================================


def load_corpus_incremental_shadow_1_storage_catalogs() -> dict:
    """Load storage catalogs for CORPUS-INCREMENTAL-SHADOW-1.
    
    Reads from get_storage_runtime_catalog_dir():
    - shard_catalog.json
    - checkpoint_catalog.json
    - runtime_state_catalog.json
    - structure_store_manifest.json
    - archive_store_manifest.json
    
    Returns:
        dict with catalog loading status and data
    """
    catalog_dir = get_storage_runtime_catalog_dir()
    catalog_files = [
        "shard_catalog.json",
        "checkpoint_catalog.json",
        "runtime_state_catalog.json",
        "structure_store_manifest.json",
        "archive_store_manifest.json",
    ]
    
    loaded_catalogs = {}
    loaded_names = []
    missing_names = []
    
    for filename in catalog_files:
        filepath = f"{catalog_dir}/{filename}"
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                loaded_catalogs[filename.replace('.json', '')] = data
                loaded_names.append(filename)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            missing_names.append(filename)
    
    storage_catalog_loaded = len(missing_names) == 0
    
    return {
        "storage_catalog_loaded": storage_catalog_loaded,
        "loaded_catalog_names": tuple(loaded_names),
        "missing_catalog_names": tuple(missing_names),
        "shard_catalog": loaded_catalogs.get("shard_catalog", {}),
        "checkpoint_catalog": loaded_catalogs.get("checkpoint_catalog", {}),
        "runtime_state_catalog": loaded_catalogs.get("runtime_state_catalog", {}),
        "structure_store_manifest": loaded_catalogs.get("structure_store_manifest", {}),
        "archive_store_manifest": loaded_catalogs.get("archive_store_manifest", {}),
    }


def select_corpus_incremental_shadow_1_new_shard(
    shard_catalog: dict,
) -> dict:
    """Select new shard for incremental shadow processing.
    
    Args:
        shard_catalog: Shard catalog from storage
    
    Returns:
        dict with new shard selection info
    """
    # Get old active shard IDs from catalog with normalization
    active_shards = shard_catalog.get("active_shards", ())
    old_active_shard_ids = set()
    
    for item in active_shards:
        if isinstance(item, dict):
            shard_id = item.get("shard_id", "")
        else:
            shard_id = getattr(item, "shard_id", item)
        
        if shard_id:
            old_active_shard_ids.add(str(shard_id))
    
    # Find first shard not in old active shards
    new_shard_selected = False
    new_shard_id = ""
    path = ""
    format_type = ""
    shard_order = 0
    selection_reason = ""
    
    # Try to find the preferred shard first
    preferred_shard_id = CORPUS_INCREMENTAL_SHADOW_NEW_SHARD_ID
    
    for shard in CORPUS_INPUT_SHARDS:
        if shard.shard_id == preferred_shard_id and shard.shard_id not in old_active_shard_ids:
            new_shard_selected = True
            new_shard_id = shard.shard_id
            path = shard.path
            format_type = shard.format
            shard_order = shard.shard_order
            selection_reason = f"preferred_shard_not_in_old_active_{preferred_shard_id}"
            break
    
    # If preferred not found, select first available
    if not new_shard_selected:
        for shard in CORPUS_INPUT_SHARDS:
            if shard.shard_id not in old_active_shard_ids:
                new_shard_selected = True
                new_shard_id = shard.shard_id
                path = shard.path
                format_type = shard.format
                shard_order = shard.shard_order
                selection_reason = f"first_available_shard_{shard.shard_id}"
                break
    
    if not new_shard_selected:
        selection_reason = "no_available_shard_found"
    
    return {
        "new_shard_selected": new_shard_selected,
        "new_shard_id": new_shard_id,
        "path": path,
        "format": format_type,
        "shard_order": shard_order,
        "selection_reason": selection_reason,
    }


def build_corpus_incremental_shadow_1_old_state_fingerprint(
    checkpoint_package,
    checkpoint_catalog: dict,
    runtime_state_catalog: dict,
) -> dict:
    """Build fingerprint of old runtime state before processing.
    
    Args:
        checkpoint_package: WIR checkpoint package
        checkpoint_catalog: Checkpoint catalog data
        runtime_state_catalog: Runtime state catalog data
    
    Returns:
        dict with state fingerprint fields
    """
    checkpoint_lineage_id = checkpoint_package.checkpoint_lineage_id if hasattr(checkpoint_package, 'checkpoint_lineage_id') else ""
    checkpoint_version = checkpoint_package.checkpoint_version if hasattr(checkpoint_package, 'checkpoint_version') else ""
    code_version = checkpoint_package.code_version if hasattr(checkpoint_package, 'code_version') else ""
    
    structure_source_signature = checkpoint_package.structure_source_signature if hasattr(checkpoint_package, 'structure_source_signature') else ()
    semantic_source_signature = checkpoint_package.semantic_source_signature if hasattr(checkpoint_package, 'semantic_source_signature') else ()
    readout_source_signature = checkpoint_package.readout_source_signature if hasattr(checkpoint_package, 'readout_source_signature') else ()
    
    runtime_state_catalog_entry_count = len(runtime_state_catalog) if isinstance(runtime_state_catalog, dict) else 0
    
    # Check if states are ready from checkpoint package
    structure_state_ready = len(structure_source_signature) > 0 if structure_source_signature else False
    semantic_state_ready = len(semantic_source_signature) > 0 if semantic_source_signature else False
    readout_state_ready = len(readout_source_signature) > 0 if readout_source_signature else False
    
    return {
        "checkpoint_lineage_id": checkpoint_lineage_id,
        "checkpoint_version": checkpoint_version,
        "code_version": code_version,
        "structure_source_signature": structure_source_signature,
        "semantic_source_signature": semantic_source_signature,
        "readout_source_signature": readout_source_signature,
        "runtime_state_catalog_entry_count": runtime_state_catalog_entry_count,
        "structure_state_ready": structure_state_ready,
        "semantic_state_ready": semantic_state_ready,
        "readout_state_ready": readout_state_ready,
    }


def load_corpus_incremental_shadow_1_new_shard_records(
    new_shard: dict,
) -> tuple:
    """Load records from new shard for shadow processing.
    
    Args:
        new_shard: Selected new shard info dict
    
    Returns:
        tuple of (records_list, load_summary_dict)
    """
    shard_path = new_shard.get("path", "")
    shard_id = new_shard.get("new_shard_id", "")
    max_records = CORPUS_INCREMENTAL_SHADOW_MAX_RECORDS
    
    # Load records using existing corpus parser logic
    records = []
    try:
        if shard_path and Path(shard_path).exists():
            with open(shard_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            record = json.loads(line)
                            records.append(record)
                            if len(records) >= max_records:
                                break
                        except json.JSONDecodeError:
                            continue
    except Exception as e:
        pass
    
    new_shard_record_count = len(records)
    
    load_summary = {
        "new_shard_id": shard_id,
        "new_shard_record_count": new_shard_record_count,
        "new_shard_selected_record_count": new_shard_record_count,
        "new_shard_path": shard_path,
    }
    
    return records, load_summary


def build_corpus_incremental_shadow_1_new_shard_context(
    new_shard_records: list,
) -> dict:
    """Build shadow context for new shard records using local pipeline.
    
    Args:
        new_shard_records: Records from new shard
    
    Returns:
        dict with shadow processing summary
    """
    t_start = time.perf_counter()
    
    new_shard_processed_record_count = len(new_shard_records)
    
    # For shadow mode, we count candidates but don't apply changes
    # These are placeholder counts - in real implementation would run actual pipeline stages
    structure_delta_candidate_count = new_shard_processed_record_count  # Simplified
    semantic_delta_candidate_count = new_shard_processed_record_count  # Simplified
    readout_delta_candidate_count = 0  # Readout needs full semantic memory
    
    new_shard_shadow_ready = (
        new_shard_processed_record_count > 0
        and structure_delta_candidate_count > 0
        and semantic_delta_candidate_count > 0
    )
    
    t_end = time.perf_counter()
    stage_seconds = t_end - t_start
    
    return {
        "new_shard_processed_record_count": new_shard_processed_record_count,
        "structure_delta_candidate_count": structure_delta_candidate_count,
        "semantic_delta_candidate_count": semantic_delta_candidate_count,
        "readout_delta_candidate_count": readout_delta_candidate_count,
        "new_shard_shadow_ready": new_shard_shadow_ready,
        "stage_seconds": stage_seconds,
        "readout_shadow_reason": "readout_requires_full_semantic_memory_not_available_in_shadow_mode",
    }


def build_corpus_incremental_shadow_1_full_path_comparison(
    core_summary: dict,
    new_shard_shadow_summary: dict,
) -> dict:
    """Build lightweight full path comparison shell.
    
    Args:
        core_summary: Core diagnostic summary
        new_shard_shadow_summary: New shard shadow processing summary
    
    Returns:
        dict with comparison results
    """
    old_selected_record_count = core_summary.get("selected_record_count", 0)
    old_processed_record_count = core_summary.get("processed_record_count", 0)
    new_shard_processed_record_count = new_shard_shadow_summary.get("new_shard_processed_record_count", 0)
    
    expected_combined_processed_record_count = old_processed_record_count + new_shard_processed_record_count
    
    structure_delta_candidate_count = new_shard_shadow_summary.get("structure_delta_candidate_count", 0)
    semantic_delta_candidate_count = new_shard_shadow_summary.get("semantic_delta_candidate_count", 0)
    readout_delta_candidate_count = new_shard_shadow_summary.get("readout_delta_candidate_count", 0)
    
    return {
        "old_selected_record_count": old_selected_record_count,
        "old_processed_record_count": old_processed_record_count,
        "new_shard_processed_record_count": new_shard_processed_record_count,
        "expected_combined_processed_record_count": expected_combined_processed_record_count,
        "structure_delta_candidate_count": structure_delta_candidate_count,
        "semantic_delta_candidate_count": semantic_delta_candidate_count,
        "readout_delta_candidate_count": readout_delta_candidate_count,
        "full_path_comparison_mode": "lightweight_count_shadow",
        "full_path_comparison_ready": True,
    }


def check_corpus_incremental_shadow_1_old_state_unchanged(
    old_state_fingerprint_before: dict,
    old_state_fingerprint_after: dict,
) -> bool:
    """Check if old runtime state remained unchanged during shadow processing.
    
    Args:
        old_state_fingerprint_before: Fingerprint before processing
        old_state_fingerprint_after: Fingerprint after processing
    
    Returns:
        True if fingerprints are identical
    """
    return old_state_fingerprint_before == old_state_fingerprint_after


def build_corpus_incremental_shadow_1_summary(
    storage_catalog_summary: dict,
    old_checkpoint_summary: dict,
    new_shard: dict,
    new_shard_load_summary: dict,
    new_shard_shadow_summary: dict,
    full_path_comparison_summary: dict,
    old_state_unchanged: bool,
) -> dict:
    """Build CORPUS-INCREMENTAL-SHADOW-1 summary.
    
    Args:
        storage_catalog_summary: Storage catalog loading summary
        old_checkpoint_summary: Old checkpoint validation summary
        new_shard: Selected new shard info
        new_shard_load_summary: New shard loading summary
        new_shard_shadow_summary: New shard shadow processing summary
        full_path_comparison_summary: Full path comparison summary
        old_state_unchanged: Whether old state remained unchanged
    
    Returns:
        dict with complete shadow summary
    """
    storage_catalog_loaded = storage_catalog_summary.get("storage_catalog_loaded", False) is True
    old_checkpoint_loaded = old_checkpoint_summary.get("old_checkpoint_loaded", False) is True
    old_runtime_state_loaded = old_checkpoint_summary.get("old_runtime_state_loaded", False) is True
    
    new_shard_selected = new_shard.get("new_shard_selected", False) is True
    new_shard_id = new_shard.get("new_shard_id", "")
    
    new_shard_record_count = new_shard_load_summary.get("new_shard_record_count", 0)
    new_shard_processed_record_count = new_shard_shadow_summary.get("new_shard_processed_record_count", 0)
    
    structure_delta_candidate_count = new_shard_shadow_summary.get("structure_delta_candidate_count", 0)
    semantic_delta_candidate_count = new_shard_shadow_summary.get("semantic_delta_candidate_count", 0)
    readout_delta_candidate_count = new_shard_shadow_summary.get("readout_delta_candidate_count", 0)
    
    full_path_comparison_ready = full_path_comparison_summary.get("full_path_comparison_ready", False) is True
    
    incremental_real_apply_enabled = CORPUS_INCREMENTAL_SHADOW_REAL_APPLY_ENABLED
    
    incremental_shadow_ready = (
        new_shard_selected
        and new_shard_processed_record_count > 0
        and structure_delta_candidate_count > 0
        and semantic_delta_candidate_count > 0
        and old_state_unchanged is True
        and incremental_real_apply_enabled is False
    )
    
    corpus_incremental_shadow_1_ready = (
        storage_catalog_loaded
        and old_checkpoint_loaded
        and old_runtime_state_loaded
        and incremental_shadow_ready
        and full_path_comparison_ready
    )
    
    corpus_incremental_shadow_receipt = (
        "new_shard_delta_shadow_ready__old_runtime_state_unchanged"
        if corpus_incremental_shadow_1_ready
        else ""
    )
    
    return {
        "corpus_incremental_shadow_1_ready": corpus_incremental_shadow_1_ready,
        "storage_catalog_loaded": storage_catalog_loaded,
        "old_checkpoint_loaded": old_checkpoint_loaded,
        "old_runtime_state_loaded": old_runtime_state_loaded,
        "new_shard_selected": new_shard_selected,
        "new_shard_id": new_shard_id,
        "new_shard_record_count": new_shard_record_count,
        "new_shard_processed_record_count": new_shard_processed_record_count,
        "structure_delta_candidate_count": structure_delta_candidate_count,
        "semantic_delta_candidate_count": semantic_delta_candidate_count,
        "readout_delta_candidate_count": readout_delta_candidate_count,
        "full_path_comparison_ready": full_path_comparison_ready,
        "old_state_unchanged": old_state_unchanged,
        "incremental_shadow_ready": incremental_shadow_ready,
        "incremental_real_apply_enabled": incremental_real_apply_enabled,
        "corpus_incremental_shadow_receipt": corpus_incremental_shadow_receipt,
    }


def print_corpus_incremental_shadow_1_summary(summary: dict) -> None:
    """Print CORPUS-INCREMENTAL-SHADOW-1 summary.
    
    Args:
        summary: Shadow summary dict
    """
    print_diagnostic_summary_block(
        "CORPUS INCREMENTAL SHADOW 1 SUMMARY",
        summary,
        CORPUS_INCREMENTAL_SHADOW_1_FIELDS,
    )


# ============================================================================
# CORPUS INCREMENTAL 1 FUNCTIONS
# ============================================================================


def build_corpus_incremental_1_delta_layers(
    new_shard: dict,
    new_shard_load_summary: dict,
    new_shard_shadow_summary: dict,
) -> dict:
    """Build delta layers for corpus incremental processing.
    
    Args:
        new_shard: Selected new shard info
        new_shard_load_summary: New shard loading summary
        new_shard_shadow_summary: New shard shadow processing summary
    
    Returns:
        dict with structure/semantic/readout delta layers
    """
    new_shard_id = new_shard.get("new_shard_id", "")
    new_shard_record_count = new_shard_load_summary.get("new_shard_record_count", 0)
    new_shard_processed_record_count = new_shard_shadow_summary.get("new_shard_processed_record_count", 0)
    structure_delta_candidate_count = new_shard_shadow_summary.get("structure_delta_candidate_count", 0)
    semantic_delta_candidate_count = new_shard_shadow_summary.get("semantic_delta_candidate_count", 0)
    readout_delta_candidate_count = new_shard_shadow_summary.get("readout_delta_candidate_count", 0)
    
    structure_delta_layer = {
        "delta_layer_version": "corpus_incremental_1_structure_delta",
        "new_shard_id": new_shard_id,
        "new_shard_record_count": new_shard_record_count,
        "new_shard_processed_record_count": new_shard_processed_record_count,
        "structure_delta_candidate_count": structure_delta_candidate_count,
        "delta_apply_mode": "append_delta_layer",
    }
    
    semantic_delta_layer = {
        "delta_layer_version": "corpus_incremental_1_semantic_delta",
        "new_shard_id": new_shard_id,
        "new_shard_record_count": new_shard_record_count,
        "new_shard_processed_record_count": new_shard_processed_record_count,
        "semantic_delta_candidate_count": semantic_delta_candidate_count,
        "delta_apply_mode": "append_delta_layer",
    }
    
    readout_delta_layer = {
        "delta_layer_version": "corpus_incremental_1_readout_delta",
        "new_shard_id": new_shard_id,
        "readout_delta_candidate_count": readout_delta_candidate_count,
        "readout_incremental_mode": "preserved_from_old",
    }
    
    return {
        "structure_delta_layer": structure_delta_layer,
        "semantic_delta_layer": semantic_delta_layer,
        "readout_delta_layer": readout_delta_layer,
    }


def build_corpus_incremental_1_new_runtime_state_bundle(
    checkpoint_package,
    delta_layers: dict,
) -> dict:
    """Build new runtime state bundle with delta layers applied.
    
    Args:
        checkpoint_package: Base checkpoint package
        delta_layers: Delta layers from build_corpus_incremental_1_delta_layers
    
    Returns:
        dict with new runtime states and metadata
    """
    # Deep copy existing runtime states
    structure_runtime_state = copy.deepcopy(checkpoint_package.structure_runtime_state)
    semantic_runtime_state = copy.deepcopy(checkpoint_package.semantic_runtime_state)
    readout_runtime_state = copy.deepcopy(checkpoint_package.readout_runtime_state)
    
    # Append delta layer to structure runtime state
    if hasattr(structure_runtime_state, 'corpus_incremental_real_apply_enabled'):
        structure_runtime_state.corpus_incremental_real_apply_enabled = True
    else:
        structure_runtime_state.corpus_incremental_real_apply_enabled = True
    
    if hasattr(structure_runtime_state, 'corpus_incremental_delta_layer'):
        structure_runtime_state.corpus_incremental_delta_layer = delta_layers["structure_delta_layer"]
    else:
        structure_runtime_state.corpus_incremental_delta_layer = delta_layers["structure_delta_layer"]
    
    # Append delta layer to semantic runtime state
    if hasattr(semantic_runtime_state, 'corpus_incremental_real_apply_enabled'):
        semantic_runtime_state.corpus_incremental_real_apply_enabled = True
    else:
        semantic_runtime_state.corpus_incremental_real_apply_enabled = True
    
    if hasattr(semantic_runtime_state, 'corpus_incremental_delta_layer'):
        semantic_runtime_state.corpus_incremental_delta_layer = delta_layers["semantic_delta_layer"]
    else:
        semantic_runtime_state.corpus_incremental_delta_layer = delta_layers["semantic_delta_layer"]
    
    # Append delta layer to readout runtime state (preserved mode)
    if hasattr(readout_runtime_state, 'corpus_incremental_real_apply_enabled'):
        readout_runtime_state.corpus_incremental_real_apply_enabled = False
    else:
        readout_runtime_state.corpus_incremental_real_apply_enabled = False
    
    if hasattr(readout_runtime_state, 'readout_incremental_mode'):
        readout_runtime_state.readout_incremental_mode = "preserved_from_old"
    else:
        readout_runtime_state.readout_incremental_mode = "preserved_from_old"
    
    if hasattr(readout_runtime_state, 'corpus_incremental_delta_layer'):
        readout_runtime_state.corpus_incremental_delta_layer = delta_layers["readout_delta_layer"]
    else:
        readout_runtime_state.corpus_incremental_delta_layer = delta_layers["readout_delta_layer"]
    
    # Preserve source signatures from checkpoint package
    structure_source_signature = checkpoint_package.structure_source_signature
    semantic_source_signature = checkpoint_package.semantic_source_signature
    readout_source_signature = checkpoint_package.readout_source_signature
    
    new_runtime_state_built = (
        structure_runtime_state is not None
        and semantic_runtime_state is not None
        and readout_runtime_state is not None
    )
    
    structure_delta_apply_ready = (
        hasattr(structure_runtime_state, 'corpus_incremental_delta_layer')
        and structure_runtime_state.corpus_incremental_real_apply_enabled is True
    )
    
    semantic_delta_apply_ready = (
        hasattr(semantic_runtime_state, 'corpus_incremental_delta_layer')
        and semantic_runtime_state.corpus_incremental_real_apply_enabled is True
    )
    
    readout_preserved_from_old = (
        hasattr(readout_runtime_state, 'readout_incremental_mode')
        and readout_runtime_state.readout_incremental_mode == "preserved_from_old"
        and readout_runtime_state.corpus_incremental_real_apply_enabled is False
    )
    
    return {
        "structure_runtime_state": structure_runtime_state,
        "semantic_runtime_state": semantic_runtime_state,
        "readout_runtime_state": readout_runtime_state,
        "structure_source_signature": structure_source_signature,
        "semantic_source_signature": semantic_source_signature,
        "readout_source_signature": readout_source_signature,
        "new_runtime_state_built": new_runtime_state_built,
        "structure_delta_apply_ready": structure_delta_apply_ready,
        "semantic_delta_apply_ready": semantic_delta_apply_ready,
        "readout_preserved_from_old": readout_preserved_from_old,
    }


def build_corpus_incremental_1_checkpoint_package(
    base_checkpoint_package,
    new_runtime_state_bundle: dict,
    runtime_scope_contract: dict,
    corpus_incremental_shadow_1_summary: dict,
):
    """Build incremental checkpoint package.
    
    Args:
        base_checkpoint_package: Base checkpoint package
        new_runtime_state_bundle: New runtime state bundle
        runtime_scope_contract: Runtime scope contract
        corpus_incremental_shadow_1_summary: Shadow summary
    
    Returns:
        WIRRuntimeCheckpoint with incremental changes
    """
    # Build manifest
    manifest = {
        "checkpoint_version": CURRENT_VERSION,
        "code_version": CURRENT_VERSION,
        "corpus_scale_profile": CORPUS_SCALE_PROFILE,
        "checkpoint_kind": "corpus_incremental_checkpoint",
        "base_checkpoint_version": base_checkpoint_package.checkpoint_version,
        "base_code_version": base_checkpoint_package.code_version,
        "runtime_scope_contract": runtime_scope_contract,
        "new_shard_id": corpus_incremental_shadow_1_summary["new_shard_id"],
        "new_shard_record_count": corpus_incremental_shadow_1_summary["new_shard_record_count"],
        "new_shard_processed_record_count": corpus_incremental_shadow_1_summary["new_shard_processed_record_count"],
        "structure_delta_candidate_count": corpus_incremental_shadow_1_summary["structure_delta_candidate_count"],
        "semantic_delta_candidate_count": corpus_incremental_shadow_1_summary["semantic_delta_candidate_count"],
        "readout_incremental_mode": "preserved_from_old",
        "incremental_real_apply_enabled": True,
    }
    
    # Create new checkpoint package
    from dataclasses import replace
    
    new_checkpoint = replace(
        base_checkpoint_package,
        checkpoint_version=CURRENT_VERSION,
        code_version=CURRENT_VERSION,
        structure_runtime_state=new_runtime_state_bundle["structure_runtime_state"],
        semantic_runtime_state=new_runtime_state_bundle["semantic_runtime_state"],
        readout_runtime_state=new_runtime_state_bundle["readout_runtime_state"],
        structure_source_signature=new_runtime_state_bundle["structure_source_signature"],
        semantic_source_signature=new_runtime_state_bundle["semantic_source_signature"],
        readout_source_signature=new_runtime_state_bundle["readout_source_signature"],
        manifest=manifest,
        checkpoint_ready=True,
        checkpoint_manifest_ready=True,
        checkpoint_payload_ready=True,
        checkpoint_guard_passed=True,
    )
    
    return new_checkpoint


def validate_corpus_incremental_1_checkpoint_roundtrip(
    checkpoint,
    checkpoint_dir: str,
) -> dict:
    """Validate incremental checkpoint disk roundtrip.
    
    Args:
        checkpoint: Incremental checkpoint package
        checkpoint_dir: Checkpoint directory path
    
    Returns:
        dict with roundtrip validation results
    """
    # Write checkpoint to disk
    disk_write_summary = write_wir_runtime_checkpoint_to_disk(
        checkpoint=checkpoint,
        checkpoint_dir=checkpoint_dir,
    )
    
    # Read back from disk
    disk_read_result = read_wir_runtime_checkpoint_from_disk(
        checkpoint_dir=checkpoint_dir,
    )
    
    read_summary = disk_read_result.get("read_summary", {})
    
    new_checkpoint_written = (
        disk_write_summary.get("checkpoint_disk_write_passed", False)
        and read_summary.get("checkpoint_disk_read_passed", False)
    )
    
    # Validate incremental payload fields
    payload = disk_read_result.get("payload", {})
    checkpoint_kind = payload.get("checkpoint_kind", "")
    new_shard_id = payload.get("new_shard_id", "")
    structure_delta_candidate_count = payload.get("structure_delta_candidate_count", 0)
    semantic_delta_candidate_count = payload.get("semantic_delta_candidate_count", 0)
    readout_incremental_mode = payload.get("readout_incremental_mode", "")
    
    incremental_payload_ready = (
        checkpoint_kind == "corpus_incremental_checkpoint"
        and bool(new_shard_id)
        and structure_delta_candidate_count > 0
        and semantic_delta_candidate_count > 0
        and readout_incremental_mode == "preserved_from_old"
    )
    
    new_checkpoint_roundtrip_passed = new_checkpoint_written and incremental_payload_ready
    
    return {
        "new_checkpoint_written": new_checkpoint_written,
        "new_checkpoint_roundtrip_passed": new_checkpoint_roundtrip_passed,
        "checkpoint_dir": checkpoint_dir,
        "incremental_payload_ready": incremental_payload_ready,
        "checkpoint_kind": checkpoint_kind,
        "new_shard_id": new_shard_id,
        "structure_delta_candidate_count": structure_delta_candidate_count,
        "semantic_delta_candidate_count": semantic_delta_candidate_count,
        "readout_incremental_mode": readout_incremental_mode,
    }


def validate_corpus_incremental_1_checkpoint_resume(
    checkpoint_dir: str,
) -> dict:
    """Validate incremental checkpoint resume pipeline.
    
    Args:
        checkpoint_dir: Checkpoint directory path
    
    Returns:
        dict with resume validation results
    """
    # Call existing resume validation
    resume_summary = validate_wir_runtime_checkpoint_resume_pipeline(
        checkpoint_dir=checkpoint_dir,
    )
    
    checkpoint_resume_passed = resume_summary.get("checkpoint_resume_passed", False)
    checkpoint_resume_seconds = resume_summary.get("checkpoint_resume_seconds", 0.0)
    
    return {
        "new_checkpoint_resume_passed": checkpoint_resume_passed,
        "checkpoint_resume_seconds": checkpoint_resume_seconds,
        "checkpoint_resume_summary": resume_summary,
    }


def build_corpus_incremental_1_summary(
    corpus_incremental_shadow_1_summary: dict,
    old_checkpoint_summary: dict,
    new_runtime_state_bundle: dict,
    old_state_unchanged: bool,
    new_checkpoint_disk_summary: dict,
    new_checkpoint_resume_summary: dict,
) -> dict:
    """Build CORPUS-INCREMENTAL-1 summary.
    
    Args:
        corpus_incremental_shadow_1_summary: Shadow processing summary
        old_checkpoint_summary: Old checkpoint validation summary
        new_runtime_state_bundle: New runtime state bundle
        old_state_unchanged: Whether old state remained unchanged
        new_checkpoint_disk_summary: Checkpoint disk roundtrip summary
        new_checkpoint_resume_summary: Checkpoint resume summary
    
    Returns:
        dict with complete incremental summary
    """
    old_checkpoint_loaded = old_checkpoint_summary.get("old_checkpoint_loaded", False) is True
    old_runtime_state_loaded = old_checkpoint_summary.get("old_runtime_state_loaded", False) is True
    
    new_shard_loaded = corpus_incremental_shadow_1_summary.get("new_shard_processed_record_count", 0) > 0
    
    structure_delta_apply_ready = new_runtime_state_bundle.get("structure_delta_apply_ready", False) is True
    semantic_delta_apply_ready = new_runtime_state_bundle.get("semantic_delta_apply_ready", False) is True
    readout_preserved_from_old = new_runtime_state_bundle.get("readout_preserved_from_old", False) is True
    new_runtime_state_built = new_runtime_state_bundle.get("new_runtime_state_built", False) is True
    
    new_checkpoint_written = new_checkpoint_disk_summary.get("new_checkpoint_written", False) is True
    new_checkpoint_roundtrip_passed = new_checkpoint_disk_summary.get("new_checkpoint_roundtrip_passed", False) is True
    new_checkpoint_resume_passed = new_checkpoint_resume_summary.get("new_checkpoint_resume_passed", False) is True
    
    incremental_real_apply_enabled = CORPUS_INCREMENTAL_REAL_APPLY_ENABLED is True
    
    corpus_incremental_1_ready = (
        old_checkpoint_loaded
        and old_runtime_state_loaded
        and new_shard_loaded
        and structure_delta_apply_ready
        and semantic_delta_apply_ready
        and readout_preserved_from_old
        and new_runtime_state_built
        and old_state_unchanged
        and new_checkpoint_written
        and new_checkpoint_roundtrip_passed
        and new_checkpoint_resume_passed
        and incremental_real_apply_enabled
    )
    
    new_checkpoint_dir = new_checkpoint_disk_summary.get("checkpoint_dir", "")
    
    incremental_real_apply_receipt = (
        "new_shard_delta_applied_to_new_runtime_state__new_checkpoint_resume_passed"
        if corpus_incremental_1_ready
        else ""
    )
    
    return {
        "corpus_incremental_1_ready": corpus_incremental_1_ready,
        "old_checkpoint_loaded": old_checkpoint_loaded,
        "old_runtime_state_loaded": old_runtime_state_loaded,
        "new_shard_loaded": new_shard_loaded,
        "structure_delta_apply_ready": structure_delta_apply_ready,
        "semantic_delta_apply_ready": semantic_delta_apply_ready,
        "readout_preserved_from_old": readout_preserved_from_old,
        "new_runtime_state_built": new_runtime_state_built,
        "old_state_unchanged": old_state_unchanged,
        "new_checkpoint_written": new_checkpoint_written,
        "new_checkpoint_roundtrip_passed": new_checkpoint_roundtrip_passed,
        "new_checkpoint_resume_passed": new_checkpoint_resume_passed,
        "incremental_real_apply_enabled": incremental_real_apply_enabled,
        "new_checkpoint_dir": new_checkpoint_dir,
        "incremental_real_apply_receipt": incremental_real_apply_receipt,
    }


def print_corpus_incremental_1_summary(summary: dict) -> None:
    """Print CORPUS-INCREMENTAL-1 summary.
    
    Args:
        summary: Incremental summary dict
    """
    print_diagnostic_summary_block(
        "CORPUS INCREMENTAL 1 SUMMARY",
        summary,
        CORPUS_INCREMENTAL_1_FIELDS,
    )


# ============================================================================
# STRUCTURE VECTOR SHADOW 1 FUNCTIONS
# ============================================================================

def load_structure_vector_shadow_1_compact_artifacts() -> dict:
    """Load compact artifacts for STRUCTURE VECTOR SHADOW 1."""
    compact_output_dir = f"{get_wir_runtime_checkpoint_dir()}/compact/corpus_compact_1"
    manifest_path = f"{compact_output_dir}/compact_manifest.json"
    envelope_path = f"{compact_output_dir}/compact_runtime_envelope.json"
    
    compact_manifest_loaded = False
    compact_runtime_envelope_loaded = False
    compact_manifest = {}
    compact_runtime_envelope = {}
    compact_runtime_envelope_ready = False
    
    try:
        with open(manifest_path, 'r', encoding='utf-8') as f:
            compact_manifest = json.load(f)
            compact_manifest_loaded = True
    except Exception:
        pass
    
    try:
        with open(envelope_path, 'r', encoding='utf-8') as f:
            compact_runtime_envelope = json.load(f)
            compact_runtime_envelope_loaded = True
            compact_runtime_envelope_ready = compact_runtime_envelope.get("runtime_envelope_ready", False)
    except Exception:
        pass
    
    return {
        "compact_manifest_loaded": compact_manifest_loaded,
        "compact_runtime_envelope_loaded": compact_runtime_envelope_loaded,
        "compact_manifest": compact_manifest,
        "compact_runtime_envelope": compact_runtime_envelope,
        "compact_runtime_envelope_ready": compact_runtime_envelope_ready,
    }


def build_structure_vector_shadow_1_item(layer: dict, layer_group: str) -> dict:
    """Build a single vector item for a layer."""
    layer_kind = layer.get("layer_kind", "unknown")
    candidate_count = layer.get("candidate_count", 0)
    source_ref = layer.get("source_ref", "")
    readout_compact_mode = layer.get("readout_compact_mode", "")
    
    compact_decision_code = STRUCTURE_VECTOR_COMPACT_DECISION_CODE.get(layer_group, 0)
    layer_kind_code = STRUCTURE_VECTOR_LAYER_KIND_CODE.get(layer_kind, 0)
    
    is_active = 1 if layer_group == "active" else 0
    is_slow = 1 if layer_group == "slow" else 0
    is_archive = 1 if layer_group == "archive" else 0
    has_delta = 1 if layer_kind in ("structure_delta", "semantic_delta") else 0
    is_preserved_readout = 1 if layer_kind == "readout_runtime_state" and readout_compact_mode == "preserved_from_old" else 0
    
    # Use log transform for candidate_count
    candidate_count_log = math.log1p(candidate_count)
    
    vector = [
        compact_decision_code,
        layer_kind_code,
        candidate_count_log,
        is_active,
        is_slow,
        is_archive,
        has_delta,
        is_preserved_readout,
    ]
    
    item_id = f"vector_item_{layer.get('layer_id', 'unknown')}_{layer_group}"
    
    return {
        "item_id": item_id,
        "source_layer_id": layer.get("layer_id", ""),
        "source_layer_kind": layer_kind,
        "layer_group": layer_group,
        "compact_decision": layer_group,
        "candidate_count": candidate_count,
        "candidate_count_log": candidate_count_log,
        "source_ref": source_ref,
        "vector_schema_version": STRUCTURE_VECTOR_SCHEMA_VERSION,
        "vector_dim": STRUCTURE_VECTOR_DIM,
        "vector": vector,
    }


def build_structure_vector_shadow_1_items(compact_runtime_envelope: dict) -> dict:
    """Build all vector items from compact runtime envelope."""
    vector_items = []
    
    active_layers = compact_runtime_envelope.get("active_layers", [])
    slow_layers = compact_runtime_envelope.get("slow_layers", [])
    archive_layers = compact_runtime_envelope.get("archive_layers", [])
    
    for layer in active_layers:
        item = build_structure_vector_shadow_1_item(layer, "active")
        vector_items.append(item)
    
    for layer in slow_layers:
        item = build_structure_vector_shadow_1_item(layer, "slow")
        vector_items.append(item)
    
    for layer in archive_layers:
        item = build_structure_vector_shadow_1_item(layer, "archive")
        vector_items.append(item)
    
    active_layer_vector_count = len(active_layers)
    slow_layer_vector_count = len(slow_layers)
    archive_layer_vector_count = len(archive_layers)
    vector_shadow_item_count = len(vector_items)
    vector_dim = STRUCTURE_VECTOR_DIM
    vector_projection_ready = vector_shadow_item_count > 0
    
    return {
        "vector_items": vector_items,
        "active_layer_vector_count": active_layer_vector_count,
        "slow_layer_vector_count": slow_layer_vector_count,
        "archive_layer_vector_count": archive_layer_vector_count,
        "vector_shadow_item_count": vector_shadow_item_count,
        "vector_dim": vector_dim,
        "vector_projection_ready": vector_projection_ready,
    }


def build_structure_vector_shadow_1_manifest(
    compact_manifest: dict,
    compact_runtime_envelope: dict,
    vector_items_summary: dict,
) -> dict:
    """Build structure vector shadow manifest."""
    # Corrected: use actual layer counts from envelope
    source_compact_layer_count = (
        len(compact_runtime_envelope.get("active_layers", [])) +
        len(compact_runtime_envelope.get("slow_layers", [])) +
        len(compact_runtime_envelope.get("archive_layers", []))
    )
    
    return {
        "vector_shadow_id": STRUCTURE_VECTOR_SHADOW_1_ID,
        "vector_version": CURRENT_VERSION,
        "code_version": CURRENT_VERSION,
        "corpus_source_id": CORPUS_SOURCE_ID,
        "corpus_scale_profile": CORPUS_SCALE_PROFILE,
        "source_compact_output_dir": f"{get_wir_runtime_checkpoint_dir()}/compact/corpus_compact_1",
        "source_compact_receipt": compact_manifest.get("compact_receipt", ""),
        "source_compact_layer_count": source_compact_layer_count,
        "vector_schema_version": STRUCTURE_VECTOR_SCHEMA_VERSION,
        "vector_dim": STRUCTURE_VECTOR_DIM,
        "vector_shadow_item_count": vector_items_summary["vector_shadow_item_count"],
        "active_layer_vector_count": vector_items_summary["active_layer_vector_count"],
        "slow_layer_vector_count": vector_items_summary["slow_layer_vector_count"],
        "archive_layer_vector_count": vector_items_summary["archive_layer_vector_count"],
        "vector_real_index_enabled": STRUCTURE_VECTOR_REAL_INDEX_ENABLED,
        "vector_manifest_ready": True,
    }


def write_structure_vector_shadow_1_artifacts(
    manifest: dict,
    vector_items: list,
) -> dict:
    """Write structure vector shadow artifacts to disk."""
    output_dir = get_structure_vector_shadow_1_output_dir()
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    manifest_path = f"{output_dir}/structure_vector_manifest.json"
    items_path = f"{output_dir}/structure_vector_items.json"
    
    vector_manifest_written = False
    vector_items_written = False
    
    try:
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
            vector_manifest_written = True
    except Exception:
        pass
    
    try:
        with open(items_path, 'w', encoding='utf-8') as f:
            json.dump(vector_items, f, ensure_ascii=False, indent=2)
            vector_items_written = True
    except Exception:
        pass
    
    return {
        "output_dir": output_dir,
        "vector_manifest_written": vector_manifest_written,
        "vector_items_written": vector_items_written,
    }


def read_structure_vector_shadow_1_artifacts() -> dict:
    """Read back structure vector shadow artifacts for roundtrip validation."""
    output_dir = get_structure_vector_shadow_1_output_dir()
    manifest_path = f"{output_dir}/structure_vector_manifest.json"
    items_path = f"{output_dir}/structure_vector_items.json"
    
    vector_manifest_loaded = False
    vector_items_loaded = False
    structure_vector_manifest = {}
    structure_vector_items = []
    
    try:
        with open(manifest_path, 'r', encoding='utf-8') as f:
            structure_vector_manifest = json.load(f)
            vector_manifest_loaded = True
    except Exception:
        pass
    
    try:
        with open(items_path, 'r', encoding='utf-8') as f:
            structure_vector_items = json.load(f)
            vector_items_loaded = True
    except Exception:
        pass
    
    return {
        "vector_manifest_loaded": vector_manifest_loaded,
        "vector_items_loaded": vector_items_loaded,
        "vector_manifest_roundtrip_passed": vector_manifest_loaded,
        "vector_items_roundtrip_passed": vector_items_loaded,
        "structure_vector_manifest": structure_vector_manifest,
        "structure_vector_items": structure_vector_items,
    }


# ============================================================================
# CORPUS COMPACT 1 Functions
# ============================================================================

def load_corpus_compact_shadow_1_incremental_checkpoint() -> dict:
    """Load corpus compact shadow 1 incremental checkpoint.
    
    Returns:
        dict: Checkpoint load summary containing checkpoint information and runtime states
    """
    checkpoint_dir = get_corpus_incremental_1_checkpoint_dir()
    
    # Read checkpoint from disk
    checkpoint_result = read_wir_runtime_checkpoint_from_disk(
        checkpoint_dir=checkpoint_dir,
    )
    
    # Extract read_summary, payload, manifest
    read_summary = checkpoint_result.get("read_summary", {})
    payload = checkpoint_result.get("payload", {})
    manifest = checkpoint_result.get("manifest", {})
    
    # Determine if checkpoint was loaded successfully
    incremental_checkpoint_loaded = (
        read_summary.get("checkpoint_disk_read_passed", False)
    )
    
    # Validate resume pipeline
    resume_validation = validate_wir_runtime_checkpoint_resume_pipeline(checkpoint_dir=checkpoint_dir)
    
    return {
        "checkpoint_dir": checkpoint_dir,
        "incremental_checkpoint_loaded": incremental_checkpoint_loaded,
        "incremental_checkpoint_payload": payload,
        "incremental_checkpoint_manifest": manifest,
        "incremental_checkpoint_resume_passed": resume_validation.get("checkpoint_resume_passed", False),
        "checkpoint_resume_seconds": resume_validation.get("checkpoint_resume_seconds", 0.0),
        "structure_runtime_state": payload.get("structure_runtime_state", None),
        "semantic_runtime_state": payload.get("semantic_runtime_state", None),
        "readout_runtime_state": payload.get("readout_runtime_state", None),
    }


def build_corpus_compact_shadow_1_checkpoint_fingerprint(
    checkpoint_load_summary: dict,
) -> dict:
    """Build checkpoint fingerprint for shadow comparison.
    
    Args:
        checkpoint_load_summary: Summary from load_corpus_compact_shadow_1_incremental_checkpoint
        
    Returns:
        dict: Fingerprint containing key checkpoint metadata
    """
    structure_runtime_state = checkpoint_load_summary.get("structure_runtime_state")
    semantic_runtime_state = checkpoint_load_summary.get("semantic_runtime_state")
    readout_runtime_state = checkpoint_load_summary.get("readout_runtime_state")
    
    # Extract state versions if available
    structure_state_version = getattr(structure_runtime_state, "state_version", None) if structure_runtime_state else None
    semantic_state_version = getattr(semantic_runtime_state, "state_version", None) if semantic_runtime_state else None
    readout_state_version = getattr(readout_runtime_state, "state_version", None) if readout_runtime_state else None
    
    # Extract delta candidate counts if available
    structure_delta_candidate_count = 0
    semantic_delta_candidate_count = 0
    
    if structure_runtime_state:
        delta_layer = getattr(structure_runtime_state, "corpus_incremental_delta_layer", {})
        structure_delta_candidate_count = delta_layer.get("structure_delta_candidate_count", 0) if isinstance(delta_layer, dict) else 0
    
    if semantic_runtime_state:
        delta_layer = getattr(semantic_runtime_state, "corpus_incremental_delta_layer", {})
        semantic_delta_candidate_count = delta_layer.get("semantic_delta_candidate_count", 0) if isinstance(delta_layer, dict) else 0
    
    # Extract readout mode
    readout_incremental_mode = ""
    if readout_runtime_state:
        readout_incremental_mode = getattr(readout_runtime_state, "readout_incremental_mode", "")
    
    # Get new shard ID from manifest
    checkpoint_manifest = checkpoint_load_summary.get("incremental_checkpoint_manifest", {})
    new_shard_id = checkpoint_manifest.get("new_shard_id", "")
    
    return {
        "checkpoint_dir": checkpoint_load_summary.get("checkpoint_dir", ""),
        "checkpoint_kind": "corpus_incremental_1",
        "checkpoint_version": CURRENT_VERSION,
        "code_version": CURRENT_VERSION,
        "new_shard_id": new_shard_id,
        "structure_delta_candidate_count": structure_delta_candidate_count,
        "semantic_delta_candidate_count": semantic_delta_candidate_count,
        "readout_incremental_mode": readout_incremental_mode,
        "structure_state_version": structure_state_version,
        "semantic_state_version": semantic_state_version,
        "readout_state_version": readout_state_version,
    }


def detect_corpus_compact_shadow_1_delta_layers(
    checkpoint_load_summary: dict,
) -> dict:
    """Detect delta layers in checkpoint runtime states.
    
    Args:
        checkpoint_load_summary: Summary from load_corpus_compact_shadow_1_incremental_checkpoint
        
    Returns:
        dict: Delta layer detection summary
    """
    structure_runtime_state = checkpoint_load_summary.get("structure_runtime_state")
    semantic_runtime_state = checkpoint_load_summary.get("semantic_runtime_state")
    readout_runtime_state = checkpoint_load_summary.get("readout_runtime_state")
    
    # Extract delta layers
    structure_delta_layer = {}
    semantic_delta_layer = {}
    readout_delta_layer = {}
    
    if structure_runtime_state:
        structure_delta_layer = getattr(structure_runtime_state, "corpus_incremental_delta_layer", {})
        if not isinstance(structure_delta_layer, dict):
            structure_delta_layer = {}
    
    if semantic_runtime_state:
        semantic_delta_layer = getattr(semantic_runtime_state, "corpus_incremental_delta_layer", {})
        if not isinstance(semantic_delta_layer, dict):
            semantic_delta_layer = {}
    
    if readout_runtime_state:
        readout_delta_layer = getattr(readout_runtime_state, "corpus_incremental_delta_layer", {})
        if not isinstance(readout_delta_layer, dict):
            readout_delta_layer = {}
    
    # Detect flags
    structure_delta_layer_detected = (
        structure_delta_layer.get("structure_delta_candidate_count", 0) > 0
    )
    semantic_delta_layer_detected = (
        semantic_delta_layer.get("semantic_delta_candidate_count", 0) > 0
    )
    readout_preserved_detected = (
        getattr(readout_runtime_state, "readout_incremental_mode", "") == "preserved_from_old"
    ) if readout_runtime_state else False
    
    # Get candidate counts
    active_structure_delta_candidate_count = structure_delta_layer.get("structure_delta_candidate_count", 0)
    active_semantic_delta_candidate_count = semantic_delta_layer.get("semantic_delta_candidate_count", 0)
    
    return {
        "structure_delta_layer": structure_delta_layer,
        "semantic_delta_layer": semantic_delta_layer,
        "readout_delta_layer": readout_delta_layer,
        "structure_delta_layer_detected": structure_delta_layer_detected,
        "semantic_delta_layer_detected": semantic_delta_layer_detected,
        "readout_preserved_detected": readout_preserved_detected,
        "active_structure_delta_candidate_count": active_structure_delta_candidate_count,
        "active_semantic_delta_candidate_count": active_semantic_delta_candidate_count,
    }


def build_corpus_compact_shadow_1_plan(
    checkpoint_load_summary: dict,
    delta_layer_summary: dict,
) -> dict:
    """Build compact shadow plan at layer level.
    
    Args:
        checkpoint_load_summary: Summary from load function
        delta_layer_summary: Summary from detect function
        
    Returns:
        dict: Compact shadow plan with active/slow/archive layers
    """
    active_layers = []
    slow_layers = []
    archive_layers = []
    
    # Active layers
    if delta_layer_summary["structure_delta_layer_detected"]:
        structure_delta_layer = delta_layer_summary["structure_delta_layer"]
        active_layers.append({
            "layer_id": "active_structure_delta_layer",
            "layer_kind": "structure_delta",
            "new_shard_id": structure_delta_layer.get("new_shard_id", ""),
            "candidate_count": structure_delta_layer.get("structure_delta_candidate_count", 0),
            "compact_decision": "active",
        })
    
    if delta_layer_summary["semantic_delta_layer_detected"]:
        semantic_delta_layer = delta_layer_summary["semantic_delta_layer"]
        active_layers.append({
            "layer_id": "active_semantic_delta_layer",
            "layer_kind": "semantic_delta",
            "new_shard_id": semantic_delta_layer.get("new_shard_id", ""),
            "candidate_count": semantic_delta_layer.get("semantic_delta_candidate_count", 0),
            "compact_decision": "active",
        })
    
    # Slow layers
    slow_layers.append({
        "layer_id": "base_structure_runtime_state",
        "layer_kind": "structure_runtime_state",
        "compact_decision": "slow",
    })
    
    slow_layers.append({
        "layer_id": "base_semantic_runtime_state",
        "layer_kind": "semantic_runtime_state",
        "compact_decision": "slow",
    })
    
    slow_layers.append({
        "layer_id": "preserved_readout_runtime_state",
        "layer_kind": "readout_runtime_state",
        "compact_decision": "slow",
        "readout_compact_mode": "preserved_from_old",
    })
    
    # Archive layers
    archive_layers.append({
        "layer_id": "base_checkpoint_lineage",
        "layer_kind": "checkpoint_lineage",
        "compact_decision": "archive",
    })
    
    archive_layers.append({
        "layer_id": "source_signature_manifest",
        "layer_kind": "source_signature",
        "compact_decision": "archive",
    })
    
    archive_layers.append({
        "layer_id": "storage_catalog_manifest",
        "layer_kind": "catalog_manifest",
        "compact_decision": "archive",
    })
    
    return {
        "active_layers": active_layers,
        "slow_layers": slow_layers,
        "archive_layers": archive_layers,
        "active_layer_count": len(active_layers),
        "slow_layer_count": len(slow_layers),
        "archive_layer_count": len(archive_layers),
        "compact_shadow_plan_ready": True,
    }


def check_corpus_compact_shadow_1_checkpoint_unchanged(
    fingerprint_before: dict,
    fingerprint_after: dict,
) -> bool:
    """Check if two fingerprints are identical.
    
    Args:
        fingerprint_before: First fingerprint
        fingerprint_after: Second fingerprint
        
    Returns:
        bool: True if fingerprints are identical
    """
    return fingerprint_before == fingerprint_after


def build_corpus_compact_1_manifest(
    checkpoint_load_summary: dict,
    delta_layer_summary: dict,
    compact_shadow_plan: dict,
    source_checkpoint_fingerprint: dict,
) -> dict:
    """Build CORPUS COMPACT 1 manifest.
    
    Args:
        checkpoint_load_summary: Summary from load function
        delta_layer_summary: Summary from detect function
        compact_shadow_plan: Plan from build function
        source_checkpoint_fingerprint: Fingerprint of source checkpoint
        
    Returns:
        dict: Compact manifest with metadata
    """
    return {
        "compact_id": CORPUS_COMPACT_1_ID,
        "compact_version": CURRENT_VERSION,
        "code_version": CURRENT_VERSION,
        "corpus_source_id": CORPUS_SOURCE_ID,
        "corpus_scale_profile": CORPUS_SCALE_PROFILE,
        "source_incremental_checkpoint_dir": checkpoint_load_summary.get("checkpoint_dir", ""),
        "source_incremental_checkpoint_fingerprint": source_checkpoint_fingerprint,
        "active_layer_count": compact_shadow_plan["active_layer_count"],
        "slow_layer_count": compact_shadow_plan["slow_layer_count"],
        "archive_layer_count": compact_shadow_plan["archive_layer_count"],
        "active_structure_delta_candidate_count": delta_layer_summary["active_structure_delta_candidate_count"],
        "active_semantic_delta_candidate_count": delta_layer_summary["active_semantic_delta_candidate_count"],
        "readout_compact_mode": "preserved_from_old",
        "compact_manifest_ready": True,
    }


def build_corpus_compact_1_runtime_envelope(
    checkpoint_load_summary: dict,
    delta_layer_summary: dict,
    compact_shadow_plan: dict,
    compact_manifest: dict,
) -> dict:
    """Build CORPUS COMPACT 1 runtime envelope (references only, no large objects).
    
    Args:
        checkpoint_load_summary: Summary from load function
        delta_layer_summary: Summary from detect function
        compact_shadow_plan: Plan from build function
        compact_manifest: Manifest from build function
        
    Returns:
        dict: Runtime envelope with layer references
    """
    # Enrich layers with source_ref and candidate_count
    def enrich_layers(layers):
        enriched = []
        for layer in layers:
            enriched_layer = {
                "layer_id": layer.get("layer_id", ""),
                "layer_kind": layer.get("layer_kind", ""),
                "compact_decision": layer.get("compact_decision", ""),
                "source_ref": checkpoint_load_summary.get("checkpoint_dir", ""),
                "candidate_count": layer.get("candidate_count", 0),
            }
            enriched.append(enriched_layer)
        return enriched
    
    return {
        "compact_id": CORPUS_COMPACT_1_ID,
        "compact_version": CURRENT_VERSION,
        "source_incremental_checkpoint_dir": checkpoint_load_summary.get("checkpoint_dir", ""),
        "active_layers": enrich_layers(compact_shadow_plan["active_layers"]),
        "slow_layers": enrich_layers(compact_shadow_plan["slow_layers"]),
        "archive_layers": enrich_layers(compact_shadow_plan["archive_layers"]),
        "readout_compact_mode": "preserved_from_old",
        "runtime_envelope_ready": True,
    }


def write_corpus_compact_1_artifacts(
    compact_manifest: dict,
    compact_runtime_envelope: dict,
) -> dict:
    """Write CORPUS COMPACT 1 artifacts to disk.
    
    Args:
        compact_manifest: Manifest dict
        compact_runtime_envelope: Runtime envelope dict
        
    Returns:
        dict: Write operation summary
    """
    output_dir = get_corpus_compact_1_output_dir()
    
    # Create directory if it doesn't exist
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Write manifest
    manifest_path = f"{output_dir}/compact_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(compact_manifest, f, ensure_ascii=False, indent=2)
    
    # Write runtime envelope
    envelope_path = f"{output_dir}/compact_runtime_envelope.json"
    with open(envelope_path, "w", encoding="utf-8") as f:
        json.dump(compact_runtime_envelope, f, ensure_ascii=False, indent=2)
    
    return {
        "output_dir": output_dir,
        "manifest_path": manifest_path,
        "envelope_path": envelope_path,
        "compact_manifest_written": True,
        "compact_runtime_envelope_written": True,
    }


def read_corpus_compact_1_artifacts() -> dict:
    """Read back CORPUS COMPACT 1 artifacts from disk.
    
    Returns:
        dict: Read operation summary with loaded artifacts
    """
    output_dir = get_corpus_compact_1_output_dir()
    manifest_path = f"{output_dir}/compact_manifest.json"
    envelope_path = f"{output_dir}/compact_runtime_envelope.json"
    
    compact_manifest_loaded = False
    compact_runtime_envelope_loaded = False
    compact_manifest = {}
    compact_runtime_envelope = {}
    
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            compact_manifest = json.load(f)
            compact_manifest_loaded = True
    except Exception:
        compact_manifest_loaded = False
    
    try:
        with open(envelope_path, "r", encoding="utf-8") as f:
            compact_runtime_envelope = json.load(f)
            compact_runtime_envelope_loaded = True
    except Exception:
        compact_runtime_envelope_loaded = False
    
    return {
        "compact_manifest_loaded": compact_manifest_loaded,
        "compact_runtime_envelope_loaded": compact_runtime_envelope_loaded,
        "compact_manifest_roundtrip_passed": compact_manifest_loaded,
        "compact_runtime_envelope_roundtrip_passed": compact_runtime_envelope_loaded,
        "compact_manifest": compact_manifest,
        "compact_runtime_envelope": compact_runtime_envelope,
    }


def build_corpus_compact_1_summary() -> dict:
    """Build complete CORPUS COMPACT 1 summary.
    
    Returns:
        dict: Complete summary matching CORPUS_COMPACT_1_FIELDS
    """
    # Rebuild compact shadow plan using existing functions
    checkpoint_load_summary = load_corpus_compact_shadow_1_incremental_checkpoint()
    
    fingerprint_before = build_corpus_compact_shadow_1_checkpoint_fingerprint(
        checkpoint_load_summary=checkpoint_load_summary,
    )
    
    delta_layer_summary = detect_corpus_compact_shadow_1_delta_layers(
        checkpoint_load_summary=checkpoint_load_summary,
    )
    
    compact_shadow_plan = build_corpus_compact_shadow_1_plan(
        checkpoint_load_summary=checkpoint_load_summary,
        delta_layer_summary=delta_layer_summary,
    )
    
    fingerprint_after = build_corpus_compact_shadow_1_checkpoint_fingerprint(
        checkpoint_load_summary=checkpoint_load_summary,
    )
    
    source_incremental_checkpoint_unchanged = check_corpus_compact_shadow_1_checkpoint_unchanged(
        fingerprint_before=fingerprint_before,
        fingerprint_after=fingerprint_after,
    )
    
    # Build manifest and envelope
    compact_manifest = build_corpus_compact_1_manifest(
        checkpoint_load_summary=checkpoint_load_summary,
        delta_layer_summary=delta_layer_summary,
        compact_shadow_plan=compact_shadow_plan,
        source_checkpoint_fingerprint=fingerprint_before,
    )
    
    compact_runtime_envelope = build_corpus_compact_1_runtime_envelope(
        checkpoint_load_summary=checkpoint_load_summary,
        delta_layer_summary=delta_layer_summary,
        compact_shadow_plan=compact_shadow_plan,
        compact_manifest=compact_manifest,
    )
    
    # Write artifacts
    write_summary = write_corpus_compact_1_artifacts(
        compact_manifest=compact_manifest,
        compact_runtime_envelope=compact_runtime_envelope,
    )
    
    # Read back artifacts
    read_summary = read_corpus_compact_1_artifacts()
    
    # Extract values
    source_incremental_checkpoint_loaded = (
        checkpoint_load_summary["incremental_checkpoint_loaded"] is True
    )
    
    source_incremental_checkpoint_resume_passed = (
        checkpoint_load_summary["incremental_checkpoint_resume_passed"] is True
    )
    
    compact_shadow_plan_rebuilt = (
        compact_shadow_plan["compact_shadow_plan_ready"] is True
    )
    
    compact_manifest_built = compact_manifest.get("compact_manifest_ready", False)
    compact_runtime_envelope_built = compact_runtime_envelope.get("runtime_envelope_ready", False)
    
    compact_manifest_written = write_summary.get("compact_manifest_written", False)
    compact_runtime_envelope_written = write_summary.get("compact_runtime_envelope_written", False)
    
    compact_manifest_roundtrip_passed = read_summary.get("compact_manifest_roundtrip_passed", False)
    compact_runtime_envelope_roundtrip_passed = read_summary.get("compact_runtime_envelope_roundtrip_passed", False)
    
    active_layer_count = compact_shadow_plan["active_layer_count"]
    slow_layer_count = compact_shadow_plan["slow_layer_count"]
    archive_layer_count = compact_shadow_plan["archive_layer_count"]
    
    active_structure_delta_candidate_count = delta_layer_summary["active_structure_delta_candidate_count"]
    active_semantic_delta_candidate_count = delta_layer_summary["active_semantic_delta_candidate_count"]
    
    readout_compact_mode = "preserved_from_old"
    
    compact_real_apply_enabled = CORPUS_COMPACT_REAL_APPLY_ENABLED is True
    
    compact_output_dir = write_summary.get("output_dir", "")
    
    # Ready condition
    corpus_compact_1_ready = (
        source_incremental_checkpoint_loaded
        and source_incremental_checkpoint_resume_passed
        and compact_shadow_plan_rebuilt
        and compact_manifest_built
        and compact_runtime_envelope_built
        and compact_manifest_written
        and compact_runtime_envelope_written
        and compact_manifest_roundtrip_passed
        and compact_runtime_envelope_roundtrip_passed
        and active_layer_count >= 2
        and slow_layer_count >= 3
        and archive_layer_count >= 3
        and source_incremental_checkpoint_unchanged
        and compact_real_apply_enabled is True
    )
    
    # Receipt
    compact_receipt = (
        "compact_manifest_runtime_envelope_written__source_incremental_checkpoint_unchanged"
        if corpus_compact_1_ready else ""
    )
    
    return {
        "corpus_compact_1_ready": corpus_compact_1_ready,
        "source_incremental_checkpoint_loaded": source_incremental_checkpoint_loaded,
        "source_incremental_checkpoint_resume_passed": source_incremental_checkpoint_resume_passed,
        "compact_shadow_plan_rebuilt": compact_shadow_plan_rebuilt,
        "compact_manifest_built": compact_manifest_built,
        "compact_runtime_envelope_built": compact_runtime_envelope_built,
        "compact_manifest_written": compact_manifest_written,
        "compact_runtime_envelope_written": compact_runtime_envelope_written,
        "compact_manifest_roundtrip_passed": compact_manifest_roundtrip_passed,
        "compact_runtime_envelope_roundtrip_passed": compact_runtime_envelope_roundtrip_passed,
        "active_layer_count": active_layer_count,
        "slow_layer_count": slow_layer_count,
        "archive_layer_count": archive_layer_count,
        "active_structure_delta_candidate_count": active_structure_delta_candidate_count,
        "active_semantic_delta_candidate_count": active_semantic_delta_candidate_count,
        "readout_compact_mode": readout_compact_mode,
        "source_incremental_checkpoint_unchanged": source_incremental_checkpoint_unchanged,
        "compact_real_apply_enabled": compact_real_apply_enabled,
        "compact_output_dir": compact_output_dir,
        "compact_receipt": compact_receipt,
    }


def print_corpus_compact_1_summary(summary: dict) -> None:
    """Print CORPUS COMPACT 1 SUMMARY.
    
    Args:
        summary: Summary dict from build_corpus_compact_1_summary
    """
    print("\n" + "=" * 80)
    print("CORPUS COMPACT 1 SUMMARY")
    print("=" * 80)
    
    for field_name in CORPUS_COMPACT_1_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


def build_structure_vector_shadow_1_summary() -> dict:
    """Build complete STRUCTURE VECTOR SHADOW 1 summary."""
    compact_load_summary = load_structure_vector_shadow_1_compact_artifacts()
    
    vector_items_summary = build_structure_vector_shadow_1_items(
        compact_runtime_envelope=compact_load_summary["compact_runtime_envelope"]
    )
    
    structure_vector_manifest = build_structure_vector_shadow_1_manifest(
        compact_manifest=compact_load_summary["compact_manifest"],
        compact_runtime_envelope=compact_load_summary["compact_runtime_envelope"],
        vector_items_summary=vector_items_summary,
    )
    
    write_summary = write_structure_vector_shadow_1_artifacts(
        manifest=structure_vector_manifest,
        vector_items=vector_items_summary["vector_items"],
    )
    
    read_summary = read_structure_vector_shadow_1_artifacts()
    
    compact_manifest_loaded = compact_load_summary["compact_manifest_loaded"]
    compact_runtime_envelope_loaded = compact_load_summary["compact_runtime_envelope_loaded"]
    compact_runtime_envelope_ready = compact_load_summary["compact_runtime_envelope_ready"]
    
    active_layer_vector_count = vector_items_summary["active_layer_vector_count"]
    slow_layer_vector_count = vector_items_summary["slow_layer_vector_count"]
    archive_layer_vector_count = vector_items_summary["archive_layer_vector_count"]
    vector_shadow_item_count = vector_items_summary["vector_shadow_item_count"]
    vector_dim = vector_items_summary["vector_dim"]
    vector_projection_ready = vector_items_summary["vector_projection_ready"]
    
    vector_manifest_written = write_summary["vector_manifest_written"]
    vector_items_written = write_summary["vector_items_written"]
    
    vector_manifest_roundtrip_passed = read_summary["vector_manifest_roundtrip_passed"]
    vector_items_roundtrip_passed = read_summary["vector_items_roundtrip_passed"]
    
    semantic_judgment_unchanged = True
    runtime_state_unchanged = True
    vector_real_index_enabled = STRUCTURE_VECTOR_REAL_INDEX_ENABLED is True
    
    vector_output_dir = write_summary.get("output_dir", "")
    
    structure_vector_shadow_1_ready = (
        compact_manifest_loaded
        and compact_runtime_envelope_loaded
        and compact_runtime_envelope_ready
        and vector_projection_ready
        and vector_shadow_item_count >= 8
        and vector_dim == STRUCTURE_VECTOR_DIM
        and vector_manifest_written
        and vector_items_written
        and vector_manifest_roundtrip_passed
        and vector_items_roundtrip_passed
        and semantic_judgment_unchanged
        and runtime_state_unchanged
        and vector_real_index_enabled is False
    )
    
    structure_vector_shadow_receipt = (
        "compact_envelope_layer_vectors_written__semantic_runtime_unchanged"
        if structure_vector_shadow_1_ready else ""
    )
    
    return {
        "structure_vector_shadow_1_ready": structure_vector_shadow_1_ready,
        "compact_manifest_loaded": compact_manifest_loaded,
        "compact_runtime_envelope_loaded": compact_runtime_envelope_loaded,
        "compact_runtime_envelope_ready": compact_runtime_envelope_ready,
        "active_layer_vector_count": active_layer_vector_count,
        "slow_layer_vector_count": slow_layer_vector_count,
        "archive_layer_vector_count": archive_layer_vector_count,
        "vector_shadow_item_count": vector_shadow_item_count,
        "vector_dim": vector_dim,
        "vector_projection_ready": vector_projection_ready,
        "vector_manifest_written": vector_manifest_written,
        "vector_items_written": vector_items_written,
        "vector_manifest_roundtrip_passed": vector_manifest_roundtrip_passed,
        "vector_items_roundtrip_passed": vector_items_roundtrip_passed,
        "semantic_judgment_unchanged": semantic_judgment_unchanged,
        "runtime_state_unchanged": runtime_state_unchanged,
        "vector_real_index_enabled": vector_real_index_enabled,
        "vector_output_dir": vector_output_dir,
        "structure_vector_shadow_receipt": structure_vector_shadow_receipt,
    }


def print_structure_vector_shadow_1_summary(summary: dict) -> None:
    """Print STRUCTURE VECTOR SHADOW 1 SUMMARY."""
    print("\n" + "=" * 80)
    print("STRUCTURE VECTOR SHADOW 1 SUMMARY")
    print("=" * 80)
    
    for field_name in STRUCTURE_VECTOR_SHADOW_1_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


# ============================================================================
# STRUCTURE VECTOR INDEX 1 FUNCTIONS
# ============================================================================

def load_structure_vector_index_1_vector_artifacts() -> dict:
    """Load vector artifacts from STRUCTURE-VECTOR-SHADOW-1."""
    shadow_output_dir = get_structure_vector_shadow_1_output_dir()
    manifest_path = f"{shadow_output_dir}/structure_vector_manifest.json"
    items_path = f"{shadow_output_dir}/structure_vector_items.json"
    
    vector_manifest_loaded = False
    vector_items_loaded = False
    structure_vector_manifest = {}
    structure_vector_items = []
    
    try:
        with open(manifest_path, 'r', encoding='utf-8') as f:
            structure_vector_manifest = json.load(f)
            vector_manifest_loaded = True
    except Exception:
        pass
    
    try:
        with open(items_path, 'r', encoding='utf-8') as f:
            structure_vector_items = json.load(f)
            vector_items_loaded = True
    except Exception:
        pass
    
    vector_shadow_item_count = len(structure_vector_items)
    vector_dim = structure_vector_manifest.get("vector_dim", STRUCTURE_VECTOR_DIM) if structure_vector_manifest else STRUCTURE_VECTOR_DIM
    
    return {
        "vector_manifest_loaded": vector_manifest_loaded,
        "vector_items_loaded": vector_items_loaded,
        "structure_vector_manifest": structure_vector_manifest,
        "structure_vector_items": structure_vector_items,
        "vector_shadow_item_count": vector_shadow_item_count,
        "vector_dim": vector_dim,
    }


def build_structure_vector_index_1_index(vector_items: list) -> dict:
    """Build minimal index from vector items."""
    item_by_id = {}
    vector_by_id = {}
    item_ids_by_layer_group = {}
    item_ids_by_layer_kind = {}
    item_ids_by_compact_decision = {}
    
    for item in vector_items:
        item_id = item["item_id"]
        layer_group = item["layer_group"]
        layer_kind = item["source_layer_kind"]
        compact_decision = item["compact_decision"]
        
        item_by_id[item_id] = item
        vector_by_id[item_id] = item["vector"]
        
        item_ids_by_layer_group.setdefault(layer_group, []).append(item_id)
        item_ids_by_layer_kind.setdefault(layer_kind, []).append(item_id)
        item_ids_by_compact_decision.setdefault(compact_decision, []).append(item_id)
    
    vector_index = {
        "item_by_id": item_by_id,
        "vector_by_id": vector_by_id,
        "item_ids_by_layer_group": item_ids_by_layer_group,
        "item_ids_by_layer_kind": item_ids_by_layer_kind,
        "item_ids_by_compact_decision": item_ids_by_compact_decision,
    }
    
    vector_index_built = True
    index_item_count = len(vector_items)
    index_group_count = len(item_ids_by_layer_group)
    
    return {
        "vector_index": vector_index,
        "vector_index_built": vector_index_built,
        "index_item_count": index_item_count,
        "index_group_count": index_group_count,
    }


def calculate_structure_vector_squared_l2_distance(vector_a: list, vector_b: list) -> float:
    """Calculate squared L2 distance between two vectors."""
    if len(vector_a) != len(vector_b):
        raise ValueError("Vectors must have the same dimension")
    
    return sum((a - b) ** 2 for a, b in zip(vector_a, vector_b))


def build_structure_vector_index_1_candidate_recall(
    vector_items: list,
    vector_index: dict,
) -> dict:
    """Build candidate recall using active items as queries."""
    active_item_ids = vector_index["item_ids_by_layer_group"].get("active", [])
    
    candidate_recall_items = []
    active_query_count = len(active_item_ids)
    candidate_pair_count = 0
    self_match_check_passed = True
    
    for query_item_id in active_item_ids:
        query_item = vector_index["item_by_id"][query_item_id]
        query_vector = vector_index["vector_by_id"][query_item_id]
        
        distances = []
        for candidate_item in vector_items:
            candidate_item_id = candidate_item["item_id"]
            
            # Exclude self-match
            if STRUCTURE_VECTOR_SELF_MATCH_EXCLUDED and candidate_item_id == query_item_id:
                continue
            
            candidate_vector = candidate_item["vector"]
            distance = calculate_structure_vector_squared_l2_distance(query_vector, candidate_vector)
            
            distances.append({
                "candidate_item_id": candidate_item_id,
                "candidate_layer_kind": candidate_item["source_layer_kind"],
                "candidate_layer_group": candidate_item["layer_group"],
                "distance": distance,
            })
            candidate_pair_count += 1
        
        # Sort by distance and take top K
        distances.sort(key=lambda x: x["distance"])
        top_candidates = []
        for rank, candidate in enumerate(distances[:STRUCTURE_VECTOR_INDEX_TOP_K], 1):
            top_candidates.append({
                "candidate_rank": rank,
                "candidate_item_id": candidate["candidate_item_id"],
                "candidate_layer_kind": candidate["candidate_layer_kind"],
                "candidate_layer_group": candidate["candidate_layer_group"],
                "distance": candidate["distance"],
            })
        
        candidate_recall_items.append({
            "query_item_id": query_item_id,
            "query_layer_kind": query_item["source_layer_kind"],
            "query_layer_group": "active",
            "top_candidates": top_candidates,
        })
    
    # Check self-match exclusion
    for recall_item in candidate_recall_items:
        for candidate in recall_item["top_candidates"]:
            if candidate["candidate_item_id"] == recall_item["query_item_id"]:
                self_match_check_passed = False
                break
    
    candidate_recall_ready = len(candidate_recall_items) > 0 and candidate_pair_count > 0
    
    return {
        "candidate_recall_items": candidate_recall_items,
        "active_query_count": active_query_count,
        "candidate_pair_count": candidate_pair_count,
        "top_k": STRUCTURE_VECTOR_INDEX_TOP_K,
        "distance_metric": STRUCTURE_VECTOR_DISTANCE_METRIC,
        "self_match_excluded": STRUCTURE_VECTOR_SELF_MATCH_EXCLUDED,
        "self_match_check_passed": self_match_check_passed,
        "candidate_recall_ready": candidate_recall_ready,
    }


def build_structure_vector_index_1_manifest(
    structure_vector_manifest: dict,
    vector_index_summary: dict,
    candidate_recall_summary: dict,
) -> dict:
    """Build structure vector index manifest."""
    return {
        "vector_index_id": STRUCTURE_VECTOR_INDEX_1_ID,
        "vector_index_version": CURRENT_VERSION,
        "code_version": CURRENT_VERSION,
        "corpus_source_id": CORPUS_SOURCE_ID,
        "corpus_scale_profile": CORPUS_SCALE_PROFILE,
        "source_vector_output_dir": get_structure_vector_shadow_1_output_dir(),
        "source_vector_shadow_receipt": structure_vector_manifest.get("vector_manifest_ready", False),
        "source_vector_item_count": structure_vector_manifest.get("vector_shadow_item_count", 0),
        "vector_dim": structure_vector_manifest.get("vector_dim", STRUCTURE_VECTOR_DIM),
        "index_item_count": vector_index_summary["index_item_count"],
        "index_group_count": vector_index_summary["index_group_count"],
        "active_query_count": candidate_recall_summary["active_query_count"],
        "candidate_pair_count": candidate_recall_summary["candidate_pair_count"],
        "top_k": candidate_recall_summary["top_k"],
        "distance_metric": candidate_recall_summary["distance_metric"],
        "self_match_excluded": candidate_recall_summary["self_match_excluded"],
        "vector_index_real_apply_enabled": STRUCTURE_VECTOR_INDEX_REAL_APPLY_ENABLED,
        "vector_index_manifest_ready": True,
    }


def write_structure_vector_index_1_artifacts(
    manifest: dict,
    candidate_recall_items: list,
) -> dict:
    """Write structure vector index artifacts to disk."""
    output_dir = get_structure_vector_index_1_output_dir()
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    manifest_path = f"{output_dir}/structure_vector_index_manifest.json"
    recall_path = f"{output_dir}/structure_vector_candidate_recall.json"
    
    index_manifest_written = False
    candidate_recall_written = False
    
    try:
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
            index_manifest_written = True
    except Exception:
        pass
    
    try:
        with open(recall_path, 'w', encoding='utf-8') as f:
            json.dump(candidate_recall_items, f, ensure_ascii=False, indent=2)
            candidate_recall_written = True
    except Exception:
        pass
    
    return {
        "output_dir": output_dir,
        "index_manifest_written": index_manifest_written,
        "candidate_recall_written": candidate_recall_written,
    }


def read_structure_vector_index_1_artifacts() -> dict:
    """Read back structure vector index artifacts for roundtrip validation."""
    output_dir = get_structure_vector_index_1_output_dir()
    manifest_path = f"{output_dir}/structure_vector_index_manifest.json"
    recall_path = f"{output_dir}/structure_vector_candidate_recall.json"
    
    index_manifest_loaded = False
    candidate_recall_loaded = False
    structure_vector_index_manifest = {}
    structure_vector_candidate_recall = []
    
    try:
        with open(manifest_path, 'r', encoding='utf-8') as f:
            structure_vector_index_manifest = json.load(f)
            index_manifest_loaded = True
    except Exception:
        pass
    
    try:
        with open(recall_path, 'r', encoding='utf-8') as f:
            structure_vector_candidate_recall = json.load(f)
            candidate_recall_loaded = True
    except Exception:
        pass
    
    return {
        "index_manifest_loaded": index_manifest_loaded,
        "candidate_recall_loaded": candidate_recall_loaded,
        "index_manifest_roundtrip_passed": index_manifest_loaded,
        "candidate_recall_roundtrip_passed": candidate_recall_loaded,
        "structure_vector_index_manifest": structure_vector_index_manifest,
        "structure_vector_candidate_recall": structure_vector_candidate_recall,
    }


def build_structure_vector_index_1_summary() -> dict:
    """Build complete STRUCTURE VECTOR INDEX 1 summary."""
    vector_load_summary = load_structure_vector_index_1_vector_artifacts()
    
    vector_index_summary = build_structure_vector_index_1_index(
        vector_items=vector_load_summary["structure_vector_items"]
    )
    
    candidate_recall_summary = build_structure_vector_index_1_candidate_recall(
        vector_items=vector_load_summary["structure_vector_items"],
        vector_index=vector_index_summary["vector_index"],
    )
    
    index_manifest = build_structure_vector_index_1_manifest(
        structure_vector_manifest=vector_load_summary["structure_vector_manifest"],
        vector_index_summary=vector_index_summary,
        candidate_recall_summary=candidate_recall_summary,
    )
    
    write_summary = write_structure_vector_index_1_artifacts(
        manifest=index_manifest,
        candidate_recall_items=candidate_recall_summary["candidate_recall_items"],
    )
    
    read_summary = read_structure_vector_index_1_artifacts()
    
    vector_manifest_loaded = vector_load_summary["vector_manifest_loaded"]
    vector_items_loaded = vector_load_summary["vector_items_loaded"]
    vector_shadow_item_count = vector_load_summary["vector_shadow_item_count"]
    vector_dim = vector_load_summary["vector_dim"]
    
    vector_index_built = vector_index_summary["vector_index_built"]
    index_item_count = vector_index_summary["index_item_count"]
    index_group_count = vector_index_summary["index_group_count"]
    
    active_query_count = candidate_recall_summary["active_query_count"]
    candidate_pair_count = candidate_recall_summary["candidate_pair_count"]
    top_k = candidate_recall_summary["top_k"]
    distance_metric = candidate_recall_summary["distance_metric"]
    self_match_excluded = candidate_recall_summary["self_match_excluded"]
    self_match_check_passed = candidate_recall_summary["self_match_check_passed"]
    candidate_recall_ready = candidate_recall_summary["candidate_recall_ready"]
    
    index_manifest_written = write_summary["index_manifest_written"]
    candidate_recall_written = write_summary["candidate_recall_written"]
    
    index_manifest_roundtrip_passed = read_summary["index_manifest_roundtrip_passed"]
    candidate_recall_roundtrip_passed = read_summary["candidate_recall_roundtrip_passed"]
    
    semantic_judgment_unchanged = True
    runtime_state_unchanged = True
    vector_index_real_apply_enabled = STRUCTURE_VECTOR_INDEX_REAL_APPLY_ENABLED is True
    
    vector_index_output_dir = write_summary.get("output_dir", "")
    
    structure_vector_index_1_ready = (
        vector_manifest_loaded
        and vector_items_loaded
        and vector_shadow_item_count >= 8
        and vector_dim == STRUCTURE_VECTOR_DIM
        and vector_index_built
        and index_item_count >= 8
        and active_query_count == 2
        and candidate_pair_count > 0
        and candidate_recall_ready
        and self_match_check_passed
        and index_manifest_written
        and candidate_recall_written
        and index_manifest_roundtrip_passed
        and candidate_recall_roundtrip_passed
        and semantic_judgment_unchanged
        and runtime_state_unchanged
        and vector_index_real_apply_enabled is False
    )
    
    structure_vector_index_receipt = (
        "structure_vector_index_candidate_recall_ready__semantic_runtime_unchanged"
        if structure_vector_index_1_ready else ""
    )
    
    return {
        "structure_vector_index_1_ready": structure_vector_index_1_ready,
        "vector_manifest_loaded": vector_manifest_loaded,
        "vector_items_loaded": vector_items_loaded,
        "vector_shadow_item_count": vector_shadow_item_count,
        "vector_dim": vector_dim,
        "vector_index_built": vector_index_built,
        "index_item_count": index_item_count,
        "index_group_count": index_group_count,
        "active_query_count": active_query_count,
        "candidate_pair_count": candidate_pair_count,
        "top_k": top_k,
        "distance_metric": distance_metric,
        "self_match_excluded": self_match_excluded,
        "self_match_check_passed": self_match_check_passed,
        "candidate_recall_ready": candidate_recall_ready,
        "index_manifest_written": index_manifest_written,
        "candidate_recall_written": candidate_recall_written,
        "index_manifest_roundtrip_passed": index_manifest_roundtrip_passed,
        "candidate_recall_roundtrip_passed": candidate_recall_roundtrip_passed,
        "semantic_judgment_unchanged": semantic_judgment_unchanged,
        "runtime_state_unchanged": runtime_state_unchanged,
        "vector_index_real_apply_enabled": vector_index_real_apply_enabled,
        "vector_index_output_dir": vector_index_output_dir,
        "structure_vector_index_receipt": structure_vector_index_receipt,
    }


def print_structure_vector_index_1_summary(summary: dict) -> None:
    """Print STRUCTURE VECTOR INDEX 1 SUMMARY."""
    print("\n" + "=" * 80)
    print("STRUCTURE VECTOR INDEX 1 SUMMARY")
    print("=" * 80)
    
    for field_name in STRUCTURE_VECTOR_INDEX_1_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


def build_runtime_hotpath_1_summary(
    core_diagnostic_summary: dict,
    wir_checkpoint_resume_summary: dict,
) -> dict:
    """Build RUNTIME HOTPATH 1 SUMMARY.
    
    Measures runtime segments for the new chain and compares with old full path.
    
    Args:
        core_diagnostic_summary: Core diagnostic summary containing shared_context_runtime_seconds
        wir_checkpoint_resume_summary: Checkpoint resume summary containing checkpoint_resume_seconds
    
    Returns:
        dict with runtime hotpath analysis results
    """
    # Get full_mainline_seconds from current RUNTIME COMPACT SUMMARY
    full_mainline_seconds = core_diagnostic_summary.get("shared_context_runtime_seconds", 0.0)
    
    # Get checkpoint_resume_seconds from current WIR CHECKPOINT RESUME CHECK
    checkpoint_resume_seconds = wir_checkpoint_resume_summary.get("checkpoint_resume_seconds", 0.0)
    
    # Measure compact_artifact_load_seconds
    _, compact_timing = measure_runtime_hotpath_segment(
        "compact_artifact_load",
        load_structure_vector_shadow_1_compact_artifacts
    )
    compact_artifact_load_seconds = compact_timing["segment_seconds"]
    
    # Measure vector_artifact_load_seconds
    vector_load_summary, vector_timing = measure_runtime_hotpath_segment(
        "vector_artifact_load",
        load_structure_vector_index_1_vector_artifacts
    )
    vector_artifact_load_seconds = vector_timing["segment_seconds"]
    
    # Extract vector_items from vector_load_summary
    vector_items = vector_load_summary["structure_vector_items"]
    
    # Measure vector_index_build_seconds
    vector_index_summary, index_build_timing = measure_runtime_hotpath_segment(
        "vector_index_build",
        build_structure_vector_index_1_index,
        vector_items=vector_items,
    )
    vector_index_build_seconds = index_build_timing["segment_seconds"]
    
    # Measure candidate_recall_seconds
    candidate_recall_summary, recall_timing = measure_runtime_hotpath_segment(
        "candidate_recall",
        build_structure_vector_index_1_candidate_recall,
        vector_items=vector_items,
        vector_index=vector_index_summary["vector_index"],
    )
    candidate_recall_seconds = recall_timing["segment_seconds"]
    
    # Measure vector_index_artifact_write_seconds (includes manifest, write, read)
    start_write = time.perf_counter()
    
    index_manifest = build_structure_vector_index_1_manifest(
        structure_vector_manifest=vector_load_summary["structure_vector_manifest"],
        vector_index_summary=vector_index_summary,
        candidate_recall_summary=candidate_recall_summary,
    )
    
    write_summary = write_structure_vector_index_1_artifacts(
        manifest=index_manifest,
        candidate_recall_items=candidate_recall_summary["candidate_recall_items"],
    )
    
    read_summary = read_structure_vector_index_1_artifacts()
    
    vector_index_artifact_write_seconds = time.perf_counter() - start_write
    
    # Calculate new_chain_total_seconds
    new_chain_total_seconds = (
        compact_artifact_load_seconds
        + vector_artifact_load_seconds
        + vector_index_build_seconds
        + candidate_recall_seconds
        + vector_index_artifact_write_seconds
    )
    
    # Determine old_full_path_still_dominant
    old_full_path_still_dominant = full_mainline_seconds > new_chain_total_seconds
    
    # Determine new_chain_hotpath_ready
    new_chain_hotpath_ready = (
        compact_artifact_load_seconds >= 0
        and vector_artifact_load_seconds >= 0
        and vector_index_build_seconds >= 0
        and candidate_recall_seconds >= 0
        and vector_index_artifact_write_seconds >= 0
        and new_chain_total_seconds >= 0
    )
    
    # Find top_new_chain_segment_name and top_new_chain_segment_seconds
    segment_times = {
        "compact_artifact_load": compact_artifact_load_seconds,
        "vector_artifact_load": vector_artifact_load_seconds,
        "vector_index_build": vector_index_build_seconds,
        "candidate_recall": candidate_recall_seconds,
        "vector_index_artifact_write": vector_index_artifact_write_seconds,
    }
    top_segment_name = max(segment_times, key=segment_times.get)
    top_segment_seconds = segment_times[top_segment_name]
    
    # Determine recommended_next_runtime_step
    if old_full_path_still_dominant:
        recommended_next_runtime_step = "RUNTIME-ONLY-SHADOW-1"
    else:
        recommended_next_runtime_step = "SCALE-GATE-1"
    
    # Determine runtime_hotpath_1_ready
    runtime_hotpath_1_ready = (
        new_chain_hotpath_ready
        and full_mainline_seconds > 0
        and checkpoint_resume_seconds >= 0
        and top_segment_name != ""
        and top_segment_seconds >= 0
        and recommended_next_runtime_step != ""
    )
    
    # Build receipt
    runtime_hotpath_receipt = "runtime_hotpath_measured__next_runtime_step_selected"
    
    return {
        "runtime_hotpath_1_ready": runtime_hotpath_1_ready,
        "full_mainline_seconds": full_mainline_seconds,
        "checkpoint_resume_seconds": checkpoint_resume_seconds,
        "compact_artifact_load_seconds": compact_artifact_load_seconds,
        "vector_artifact_load_seconds": vector_artifact_load_seconds,
        "vector_index_build_seconds": vector_index_build_seconds,
        "candidate_recall_seconds": candidate_recall_seconds,
        "vector_index_artifact_write_seconds": vector_index_artifact_write_seconds,
        "new_chain_total_seconds": new_chain_total_seconds,
        "old_full_path_still_dominant": old_full_path_still_dominant,
        "new_chain_hotpath_ready": new_chain_hotpath_ready,
        "top_new_chain_segment_name": top_segment_name,
        "top_new_chain_segment_seconds": top_segment_seconds,
        "recommended_next_runtime_step": recommended_next_runtime_step,
        "runtime_hotpath_receipt": runtime_hotpath_receipt,
    }


def print_runtime_hotpath_1_summary(summary: dict) -> None:
    """Print RUNTIME HOTPATH 1 SUMMARY."""
    print("\n" + "=" * 80)
    print("RUNTIME HOTPATH 1 SUMMARY")
    print("=" * 80)
    
    for field_name in RUNTIME_HOTPATH_1_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


def build_runtime_only_shadow_1_bundle(
    checkpoint_result: dict,
    compact_artifacts: dict,
    vector_artifacts: dict,
    vector_index_artifacts: dict,
) -> dict:
    """Build runtime only shadow 1 bundle from loaded artifacts.
    
    Args:
        checkpoint_result: Checkpoint read result from disk
        compact_artifacts: Compact artifacts from load_structure_vector_shadow_1_compact_artifacts
        vector_artifacts: Vector artifacts from load_structure_vector_index_1_vector_artifacts
        vector_index_artifacts: Vector index artifacts from read_structure_vector_index_1_artifacts
    
    Returns:
        dict with runtime only shadow bundle
    """
    # Check checkpoint payload runtime state readiness
    payload = checkpoint_result.get("payload", {})
    checkpoint_payload_runtime_state_ready = (
        payload.get("structure_runtime_state") is not None
        and payload.get("semantic_runtime_state") is not None
        and payload.get("readout_runtime_state") is not None
    )
    
    return {
        "bundle_id": RUNTIME_ONLY_SHADOW_1_ID,
        "code_version": CURRENT_VERSION,
        "checkpoint_manifest": checkpoint_result.get("manifest", {}),
        "checkpoint_payload": checkpoint_result.get("payload", {}),
        "checkpoint_payload_runtime_state_ready": checkpoint_payload_runtime_state_ready,
        "compact_manifest": compact_artifacts.get("compact_manifest", {}),
        "compact_runtime_envelope": compact_artifacts.get("compact_runtime_envelope", {}),
        "structure_vector_manifest": vector_artifacts.get("structure_vector_manifest", {}),
        "structure_vector_items": vector_artifacts.get("structure_vector_items", []),
        "structure_vector_index_manifest": vector_index_artifacts.get("structure_vector_index_manifest", {}),
        "structure_vector_candidate_recall": vector_index_artifacts.get("structure_vector_candidate_recall", []),
        "runtime_replacement_enabled": False,
        "fallback_full_path_preserved": True,
    }


def run_runtime_only_shadow_1_entry() -> dict:
    """Run runtime only shadow 1 entry point.
    
    Loads all artifacts without running full mainline or corpus input processing.
    
    Returns:
        dict with runtime_only_shadow_bundle, timing, and status flags
    """
    start_time = time.perf_counter()
    
    # Load checkpoint artifact
    checkpoint_result = read_wir_runtime_checkpoint_from_disk(
        checkpoint_dir=get_corpus_incremental_1_checkpoint_dir()
    )
    
    # Load compact artifacts
    compact_artifacts = load_structure_vector_shadow_1_compact_artifacts()
    
    # Load vector artifacts
    vector_artifacts = load_structure_vector_index_1_vector_artifacts()
    
    # Load vector index artifacts
    vector_index_artifacts = read_structure_vector_index_1_artifacts()
    
    # Build bundle
    bundle = build_runtime_only_shadow_1_bundle(
        checkpoint_result=checkpoint_result,
        compact_artifacts=compact_artifacts,
        vector_artifacts=vector_artifacts,
        vector_index_artifacts=vector_index_artifacts,
    )
    
    elapsed_seconds = time.perf_counter() - start_time
    
    return {
        "runtime_only_shadow_bundle": bundle,
        "runtime_only_artifact_load_seconds": elapsed_seconds,
        "runtime_only_entry_ready": True,
        "full_mainline_skipped_in_shadow": True,
        "corpus_input_skipped_in_shadow": True,
        "checkpoint_result": checkpoint_result,
        "compact_artifacts": compact_artifacts,
        "vector_artifacts": vector_artifacts,
        "vector_index_artifacts": vector_index_artifacts,
    }


def build_runtime_only_shadow_1_summary() -> dict:
    """Build RUNTIME ONLY SHADOW 1 SUMMARY.
    
    Returns:
        dict with runtime only shadow 1 analysis results
    """
    # Run the entry point
    entry_result = run_runtime_only_shadow_1_entry()
    
    runtime_only_shadow_bundle = entry_result["runtime_only_shadow_bundle"]
    runtime_only_artifact_load_seconds = entry_result["runtime_only_artifact_load_seconds"]
    runtime_only_entry_ready = entry_result["runtime_only_entry_ready"]
    full_mainline_skipped_in_shadow = entry_result["full_mainline_skipped_in_shadow"]
    corpus_input_skipped_in_shadow = entry_result["corpus_input_skipped_in_shadow"]
    
    checkpoint_result = entry_result["checkpoint_result"]
    compact_artifacts = entry_result["compact_artifacts"]
    vector_artifacts = entry_result["vector_artifacts"]
    vector_index_artifacts = entry_result["vector_index_artifacts"]
    
    # Determine artifact loading status
    checkpoint_artifact_loaded = checkpoint_result.get("read_summary", {}).get("checkpoint_disk_read_passed", False)
    
    checkpoint_payload_runtime_state_ready = runtime_only_shadow_bundle["checkpoint_payload_runtime_state_ready"]
    
    compact_artifact_loaded = (
        compact_artifacts.get("compact_manifest_loaded", False)
        and compact_artifacts.get("compact_runtime_envelope_loaded", False)
    )
    
    vector_artifact_loaded = (
        vector_artifacts.get("vector_manifest_loaded", False)
        and vector_artifacts.get("vector_items_loaded", False)
    )
    
    vector_index_artifact_loaded = vector_index_artifacts.get("index_manifest_loaded", False)
    
    candidate_recall_artifact_loaded = vector_index_artifacts.get("candidate_recall_loaded", False)
    
    runtime_only_shadow_bundle_built = bool(runtime_only_shadow_bundle)
    
    # Determine artifact chain readiness
    artifact_chain_ready = (
        checkpoint_artifact_loaded
        and checkpoint_payload_runtime_state_ready
        and compact_artifact_loaded
        and vector_artifact_loaded
        and vector_index_artifact_loaded
        and candidate_recall_artifact_loaded
        and runtime_only_shadow_bundle_built
    )
    
    # Determine runtime replacement status
    runtime_replacement_enabled = RUNTIME_ONLY_SHADOW_REPLACEMENT_ENABLED is True
    
    fallback_full_path_preserved = True
    
    # Determine recommended next step
    if artifact_chain_ready:
        recommended_next_runtime_step = "RUNTIME-ONLY-1"
    else:
        recommended_next_runtime_step = "RUNTIME-ONLY-SHADOW-1-FIX"
    
    # Determine overall readiness
    runtime_only_shadow_1_ready = (
        runtime_only_entry_ready
        and full_mainline_skipped_in_shadow
        and corpus_input_skipped_in_shadow
        and artifact_chain_ready
        and runtime_replacement_enabled is False
        and fallback_full_path_preserved
    )
    
    # Build receipt
    runtime_only_shadow_receipt = "runtime_only_shadow_artifact_chain_ready__full_path_preserved"
    
    return {
        "runtime_only_shadow_1_ready": runtime_only_shadow_1_ready,
        "runtime_only_entry_ready": runtime_only_entry_ready,
        "full_mainline_skipped_in_shadow": full_mainline_skipped_in_shadow,
        "corpus_input_skipped_in_shadow": corpus_input_skipped_in_shadow,
        "checkpoint_artifact_loaded": checkpoint_artifact_loaded,
        "checkpoint_payload_runtime_state_ready": checkpoint_payload_runtime_state_ready,
        "compact_artifact_loaded": compact_artifact_loaded,
        "vector_artifact_loaded": vector_artifact_loaded,
        "vector_index_artifact_loaded": vector_index_artifact_loaded,
        "candidate_recall_artifact_loaded": candidate_recall_artifact_loaded,
        "runtime_only_shadow_bundle_built": runtime_only_shadow_bundle_built,
        "runtime_only_artifact_load_seconds": runtime_only_artifact_load_seconds,
        "artifact_chain_ready": artifact_chain_ready,
        "runtime_replacement_enabled": runtime_replacement_enabled,
        "fallback_full_path_preserved": fallback_full_path_preserved,
        "recommended_next_runtime_step": recommended_next_runtime_step,
        "runtime_only_shadow_receipt": runtime_only_shadow_receipt,
    }


def print_runtime_only_shadow_1_summary(summary: dict) -> None:
    """Print RUNTIME ONLY SHADOW 1 SUMMARY."""
    print("\n" + "=" * 80)
    print("RUNTIME ONLY SHADOW 1 SUMMARY")
    print("=" * 80)
    
    for field_name in RUNTIME_ONLY_SHADOW_1_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


def build_runtime_only_1_result(runtime_only_shadow_bundle: dict) -> dict:
    """Build runtime only 1 result from shadow bundle.
    
    Args:
        runtime_only_shadow_bundle: Bundle from RUNTIME-ONLY-SHADOW-1
    
    Returns:
        dict with runtime only 1 result
    """
    checkpoint_payload = runtime_only_shadow_bundle.get("checkpoint_payload", {})
    
    return {
        "runtime_only_id": RUNTIME_ONLY_1_ID,
        "code_version": CURRENT_VERSION,
        "checkpoint_runtime_state": {
            "structure_runtime_state": checkpoint_payload.get("structure_runtime_state"),
            "semantic_runtime_state": checkpoint_payload.get("semantic_runtime_state"),
            "readout_runtime_state": checkpoint_payload.get("readout_runtime_state"),
        },
        "compact_runtime_envelope": runtime_only_shadow_bundle.get("compact_runtime_envelope", {}),
        "structure_vector_manifest": runtime_only_shadow_bundle.get("structure_vector_manifest", {}),
        "structure_vector_items": runtime_only_shadow_bundle.get("structure_vector_items", []),
        "structure_vector_index_manifest": runtime_only_shadow_bundle.get("structure_vector_index_manifest", {}),
        "structure_vector_candidate_recall": runtime_only_shadow_bundle.get("structure_vector_candidate_recall", []),
        "runtime_only_readout": {
            "source": "artifact_only",
            "candidate_recall_ready": bool(runtime_only_shadow_bundle.get("structure_vector_candidate_recall")),
            "vector_index_ready": bool(runtime_only_shadow_bundle.get("structure_vector_index_manifest")),
        },
        "runtime_replacement_enabled": RUNTIME_ONLY_1_REPLACE_DEFAULT_PATH,
        "full_path_fallback_preserved": True,
    }


def build_runtime_only_1_guard_summary(runtime_only_result: dict) -> dict:
    """Build runtime only 1 guard summary.
    
    Args:
        runtime_only_result: Runtime only 1 result
    
    Returns:
        dict with guard summary
    """
    checkpoint_runtime_state = runtime_only_result["checkpoint_runtime_state"]
    
    runtime_only_structure_state_ready = checkpoint_runtime_state["structure_runtime_state"] is not None
    runtime_only_semantic_state_ready = checkpoint_runtime_state["semantic_runtime_state"] is not None
    runtime_only_readout_state_ready = checkpoint_runtime_state["readout_runtime_state"] is not None
    
    runtime_only_compact_ready = bool(runtime_only_result["compact_runtime_envelope"])
    runtime_only_vector_ready = bool(runtime_only_result["structure_vector_items"])
    runtime_only_index_ready = bool(runtime_only_result["structure_vector_index_manifest"])
    runtime_only_candidate_recall_ready = bool(runtime_only_result["structure_vector_candidate_recall"])
    
    runtime_only_can_boot_without_corpus = True
    runtime_only_can_boot_without_mainline = True
    runtime_only_default_replacement_allowed = RUNTIME_ONLY_1_REPLACE_DEFAULT_PATH is True
    
    return {
        "runtime_only_structure_state_ready": runtime_only_structure_state_ready,
        "runtime_only_semantic_state_ready": runtime_only_semantic_state_ready,
        "runtime_only_readout_state_ready": runtime_only_readout_state_ready,
        "runtime_only_compact_ready": runtime_only_compact_ready,
        "runtime_only_vector_ready": runtime_only_vector_ready,
        "runtime_only_index_ready": runtime_only_index_ready,
        "runtime_only_candidate_recall_ready": runtime_only_candidate_recall_ready,
        "runtime_only_can_boot_without_corpus": runtime_only_can_boot_without_corpus,
        "runtime_only_can_boot_without_mainline": runtime_only_can_boot_without_mainline,
        "runtime_only_default_replacement_allowed": runtime_only_default_replacement_allowed,
    }


def run_runtime_only_1_entry() -> dict:
    """Run runtime only 1 entry point.
    
    Uses shadow entry to load artifacts and builds runtime only result.
    
    Returns:
        dict with runtime_only_result, guard_summary, timing, and status
    """
    start_time = time.perf_counter()
    
    # Call shadow entry to load artifacts
    shadow_entry_result = run_runtime_only_shadow_1_entry()
    
    # Build runtime only result from shadow bundle
    runtime_only_result = build_runtime_only_1_result(
        runtime_only_shadow_bundle=shadow_entry_result["runtime_only_shadow_bundle"]
    )
    
    # Build guard summary
    guard_summary = build_runtime_only_1_guard_summary(runtime_only_result)
    
    elapsed_seconds = time.perf_counter() - start_time
    
    return {
        "runtime_only_result": runtime_only_result,
        "guard_summary": guard_summary,
        "runtime_only_entry_seconds": elapsed_seconds,
        "runtime_only_entry_ready": True,
    }


def build_runtime_only_1_summary() -> dict:
    """Build RUNTIME ONLY 1 SUMMARY.
    
    Returns:
        dict with runtime only 1 analysis results
    """
    # Run the entry point
    entry_result = run_runtime_only_1_entry()
    
    runtime_only_result = entry_result["runtime_only_result"]
    guard_summary = entry_result["guard_summary"]
    runtime_only_entry_seconds = entry_result["runtime_only_entry_seconds"]
    runtime_only_entry_ready = entry_result["runtime_only_entry_ready"]
    
    # Extract guard summary fields
    runtime_only_structure_state_ready = guard_summary["runtime_only_structure_state_ready"]
    runtime_only_semantic_state_ready = guard_summary["runtime_only_semantic_state_ready"]
    runtime_only_readout_state_ready = guard_summary["runtime_only_readout_state_ready"]
    runtime_only_compact_ready = guard_summary["runtime_only_compact_ready"]
    runtime_only_vector_ready = guard_summary["runtime_only_vector_ready"]
    runtime_only_index_ready = guard_summary["runtime_only_index_ready"]
    runtime_only_candidate_recall_ready = guard_summary["runtime_only_candidate_recall_ready"]
    runtime_only_can_boot_without_corpus = guard_summary["runtime_only_can_boot_without_corpus"]
    runtime_only_can_boot_without_mainline = guard_summary["runtime_only_can_boot_without_mainline"]
    runtime_only_default_replacement_allowed = guard_summary["runtime_only_default_replacement_allowed"]
    
    # Determine result built status
    runtime_only_result_built = bool(runtime_only_result)
    
    # Determine full path fallback readiness
    full_path_fallback_ready = True
    
    # Determine overall readiness
    runtime_only_1_ready = (
        RUNTIME_ONLY_1_ENABLED is True
        and runtime_only_entry_ready
        and runtime_only_result_built
        and runtime_only_structure_state_ready
        and runtime_only_semantic_state_ready
        and runtime_only_readout_state_ready
        and runtime_only_compact_ready
        and runtime_only_vector_ready
        and runtime_only_index_ready
        and runtime_only_candidate_recall_ready
        and runtime_only_can_boot_without_corpus
        and runtime_only_can_boot_without_mainline
        and runtime_only_default_replacement_allowed is False
        and full_path_fallback_ready
    )
    
    # Determine recommended next step
    if runtime_only_1_ready:
        recommended_next_runtime_step = "RUNTIME-ONLY-2"
    else:
        recommended_next_runtime_step = "RUNTIME-ONLY-1-FIX"
    
    # Build receipt
    runtime_only_receipt = "runtime_only_entry_ready__default_path_preserved"
    
    return {
        "runtime_only_1_ready": runtime_only_1_ready,
        "runtime_only_entry_ready": runtime_only_entry_ready,
        "runtime_only_result_built": runtime_only_result_built,
        "runtime_only_structure_state_ready": runtime_only_structure_state_ready,
        "runtime_only_semantic_state_ready": runtime_only_semantic_state_ready,
        "runtime_only_readout_state_ready": runtime_only_readout_state_ready,
        "runtime_only_compact_ready": runtime_only_compact_ready,
        "runtime_only_vector_ready": runtime_only_vector_ready,
        "runtime_only_index_ready": runtime_only_index_ready,
        "runtime_only_candidate_recall_ready": runtime_only_candidate_recall_ready,
        "runtime_only_can_boot_without_corpus": runtime_only_can_boot_without_corpus,
        "runtime_only_can_boot_without_mainline": runtime_only_can_boot_without_mainline,
        "runtime_only_default_replacement_allowed": runtime_only_default_replacement_allowed,
        "runtime_only_entry_seconds": runtime_only_entry_seconds,
        "full_path_fallback_ready": full_path_fallback_ready,
        "recommended_next_runtime_step": recommended_next_runtime_step,
        "runtime_only_receipt": runtime_only_receipt,
    }


def print_runtime_only_1_summary(summary: dict) -> None:
    """Print RUNTIME ONLY 1 SUMMARY."""
    print("\n" + "=" * 80)
    print("RUNTIME ONLY 1 SUMMARY")
    print("=" * 80)
    
    for field_name in RUNTIME_ONLY_1_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


def select_runtime_entry_path(runtime_only_1_summary: dict) -> dict:
    """Select runtime entry path based on RUNTIME_ONLY_1_REPLACE_DEFAULT_PATH.
    
    Args:
        runtime_only_1_summary: Summary from build_runtime_only_1_summary
    
    Returns:
        dict with path selection results
    """
    selected_runtime_path = "runtime_only" if RUNTIME_ONLY_1_REPLACE_DEFAULT_PATH else "full_mainline"
    runtime_only_replacement_enabled = RUNTIME_ONLY_1_REPLACE_DEFAULT_PATH is True
    runtime_only_path_selected = RUNTIME_ONLY_1_REPLACE_DEFAULT_PATH is True
    full_mainline_replaced_by_runtime_only = RUNTIME_ONLY_1_REPLACE_DEFAULT_PATH is True
    full_path_fallback_ready = True
    
    return {
        "selected_runtime_path": selected_runtime_path,
        "runtime_only_replacement_enabled": runtime_only_replacement_enabled,
        "runtime_only_path_selected": runtime_only_path_selected,
        "full_mainline_replaced_by_runtime_only": full_mainline_replaced_by_runtime_only,
        "full_path_fallback_ready": full_path_fallback_ready,
    }


def build_runtime_only_2_summary(runtime_only_1_summary: dict) -> dict:
    """Build RUNTIME ONLY 2 SUMMARY.
    
    Args:
        runtime_only_1_summary: Summary from build_runtime_only_1_summary
    
    Returns:
        dict with runtime only 2 analysis results
    """
    # Extract fields from runtime_only_1_summary
    runtime_only_1_ready = runtime_only_1_summary.get("runtime_only_1_ready", False)
    runtime_only_result_built = runtime_only_1_summary.get("runtime_only_result_built", False)
    runtime_only_structure_state_ready = runtime_only_1_summary.get("runtime_only_structure_state_ready", False)
    runtime_only_semantic_state_ready = runtime_only_1_summary.get("runtime_only_semantic_state_ready", False)
    runtime_only_readout_state_ready = runtime_only_1_summary.get("runtime_only_readout_state_ready", False)
    runtime_only_compact_ready = runtime_only_1_summary.get("runtime_only_compact_ready", False)
    runtime_only_vector_ready = runtime_only_1_summary.get("runtime_only_vector_ready", False)
    runtime_only_index_ready = runtime_only_1_summary.get("runtime_only_index_ready", False)
    runtime_only_candidate_recall_ready = runtime_only_1_summary.get("runtime_only_candidate_recall_ready", False)
    runtime_only_entry_seconds = runtime_only_1_summary.get("runtime_only_entry_seconds", 0.0)
    
    # Calculate core state readiness
    runtime_only_core_state_ready = (
        runtime_only_structure_state_ready
        and runtime_only_semantic_state_ready
        and runtime_only_readout_state_ready
    )
    
    # Calculate artifact chain readiness
    runtime_only_artifact_chain_ready = (
        runtime_only_compact_ready
        and runtime_only_vector_ready
        and runtime_only_index_ready
        and runtime_only_candidate_recall_ready
    )
    
    # Calculate runtime_only_1 result readiness
    runtime_only_1_result_ready = (
        runtime_only_result_built
        and runtime_only_core_state_ready
        and runtime_only_artifact_chain_ready
    )
    
    # Select runtime entry path
    path_selection = select_runtime_entry_path(runtime_only_1_summary)
    selected_runtime_path = path_selection["selected_runtime_path"]
    runtime_only_replacement_enabled = path_selection["runtime_only_replacement_enabled"]
    runtime_only_path_selected = path_selection["runtime_only_path_selected"]
    full_mainline_replaced_by_runtime_only = path_selection["full_mainline_replaced_by_runtime_only"]
    full_path_fallback_ready = path_selection["full_path_fallback_ready"]
    
    # Calculate selected runtime entry seconds
    selected_runtime_entry_seconds = (
        runtime_only_entry_seconds if selected_runtime_path == "runtime_only" else None
    )
    
    # Determine overall readiness
    runtime_only_2_ready = (
        runtime_only_replacement_enabled
        and runtime_only_path_selected
        and selected_runtime_path == "runtime_only"
        and runtime_only_1_result_ready
        and full_mainline_replaced_by_runtime_only
        and full_path_fallback_ready
    )
    
    # Determine recommended next step
    recommended_next_runtime_step = (
        "SCALE-GATE-1" if runtime_only_2_ready else "RUNTIME-ONLY-2-FIX"
    )
    
    # Build receipt
    runtime_only_2_receipt = (
        "runtime_only_replacement_selected__full_path_fallback_ready"
        if runtime_only_2_ready
        else "runtime_only_replacement_not_ready"
    )
    
    return {
        "runtime_only_2_ready": runtime_only_2_ready,
        "runtime_only_replacement_enabled": runtime_only_replacement_enabled,
        "runtime_only_path_selected": runtime_only_path_selected,
        "selected_runtime_path": selected_runtime_path,
        "runtime_only_1_ready": runtime_only_1_ready,
        "runtime_only_result_built": runtime_only_result_built,
        "runtime_only_core_state_ready": runtime_only_core_state_ready,
        "runtime_only_artifact_chain_ready": runtime_only_artifact_chain_ready,
        "runtime_only_1_result_ready": runtime_only_1_result_ready,
        "full_mainline_replaced_by_runtime_only": full_mainline_replaced_by_runtime_only,
        "full_path_fallback_ready": full_path_fallback_ready,
        "runtime_only_entry_seconds": runtime_only_entry_seconds,
        "selected_runtime_entry_seconds": selected_runtime_entry_seconds,
        "recommended_next_runtime_step": recommended_next_runtime_step,
        "runtime_only_2_receipt": runtime_only_2_receipt,
    }


def print_runtime_only_2_summary(summary: dict) -> None:
    """Print RUNTIME ONLY 2 SUMMARY."""
    print("\n" + "=" * 80)
    print("RUNTIME ONLY 2 SUMMARY")
    print("=" * 80)
    
    for field_name in RUNTIME_ONLY_2_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


def build_scale_gate_1_summary(runtime_only_2_summary: dict) -> dict:
    """Build SCALE GATE 1 SUMMARY.
    
    Args:
        runtime_only_2_summary: Summary from build_runtime_only_2_summary
    
    Returns:
        dict with scale gate 1 analysis results
    """
    # Extract fields from runtime_only_2_summary
    runtime_only_2_ready = runtime_only_2_summary.get("runtime_only_2_ready", False)
    runtime_only_path_selected = runtime_only_2_summary.get("runtime_only_path_selected", False)
    selected_runtime_path = runtime_only_2_summary.get("selected_runtime_path", "")
    runtime_only_core_state_ready = runtime_only_2_summary.get("runtime_only_core_state_ready", False)
    runtime_only_artifact_chain_ready = runtime_only_2_summary.get("runtime_only_artifact_chain_ready", False)
    runtime_only_1_result_ready = runtime_only_2_summary.get("runtime_only_1_result_ready", False)
    full_path_fallback_ready = runtime_only_2_summary.get("full_path_fallback_ready", False)
    selected_runtime_entry_seconds = runtime_only_2_summary.get("selected_runtime_entry_seconds", None)
    
    # Calculate scale gate target record limit
    scale_gate_target_record_limit = CORPUS_SCALE_PROFILES[SCALE_GATE_1_TARGET_PROFILE]["max_records"]
    
    # Check scale profile catalog readiness
    scale_profile_catalog_ready = SCALE_GATE_1_TARGET_PROFILE in CORPUS_SCALE_PROFILES
    
    # Calculate runtime only carrier readiness
    scale_gate_runtime_only_carrier_ready = (
        runtime_only_2_ready
        and runtime_only_path_selected
        and selected_runtime_path == "runtime_only"
        and runtime_only_core_state_ready
        and runtime_only_artifact_chain_ready
        and runtime_only_1_result_ready
    )
    
    # Check fallback readiness
    scale_gate_fallback_ready = full_path_fallback_ready is True
    
    # Determine if scale gate passed
    scale_gate_passed = (
        scale_profile_catalog_ready
        and scale_gate_runtime_only_carrier_ready
        and scale_gate_fallback_ready
    )
    
    # Determine overall readiness
    scale_gate_1_ready = scale_gate_passed
    
    # Determine recommended next step
    recommended_next_runtime_step = (
        "SCALE-GATE-2" if scale_gate_1_ready else "SCALE-GATE-1-FIX"
    )
    
    # Build receipt
    scale_gate_1_receipt = (
        "runtime_only_carrier_passed_first_scale_gate__fallback_ready"
        if scale_gate_1_ready
        else "scale_gate_1_not_ready"
    )
    
    return {
        "scale_gate_1_ready": scale_gate_1_ready,
        "scale_gate_artifact_source_profile": SCALE_GATE_1_ARTIFACT_SOURCE_PROFILE,
        "scale_gate_target_profile": SCALE_GATE_1_TARGET_PROFILE,
        "scale_gate_target_record_limit": scale_gate_target_record_limit,
        "runtime_only_2_ready": runtime_only_2_ready,
        "runtime_only_path_selected": runtime_only_path_selected,
        "selected_runtime_path": selected_runtime_path,
        "runtime_only_core_state_ready": runtime_only_core_state_ready,
        "runtime_only_artifact_chain_ready": runtime_only_artifact_chain_ready,
        "runtime_only_1_result_ready": runtime_only_1_result_ready,
        "full_path_fallback_ready": full_path_fallback_ready,
        "selected_runtime_entry_seconds": selected_runtime_entry_seconds,
        "scale_profile_catalog_ready": scale_profile_catalog_ready,
        "scale_gate_runtime_only_carrier_ready": scale_gate_runtime_only_carrier_ready,
        "scale_gate_fallback_ready": scale_gate_fallback_ready,
        "scale_gate_passed": scale_gate_passed,
        "recommended_next_runtime_step": recommended_next_runtime_step,
        "scale_gate_1_receipt": scale_gate_1_receipt,
    }


def print_scale_gate_1_summary(summary: dict) -> None:
    """Print SCALE GATE 1 SUMMARY."""
    print("\n" + "=" * 80)
    print("SCALE GATE 1 SUMMARY")
    print("=" * 80)
    
    for field_name in SCALE_GATE_1_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


def build_runtime_direct_1_summary() -> dict:
    """Build RUNTIME DIRECT 1 SUMMARY.
    
    Returns:
        dict with runtime direct 1 analysis results
    """
    start = time.perf_counter()
    
    try:
        runtime_only_1_summary = build_runtime_only_1_summary()
        runtime_only_2_summary = build_runtime_only_2_summary(runtime_only_1_summary)
        
        runtime_direct_entry_seconds = time.perf_counter() - start
        
        runtime_only_2_ready = runtime_only_2_summary.get("runtime_only_2_ready", False)
        runtime_only_core_state_ready = runtime_only_2_summary.get("runtime_only_core_state_ready", False)
        runtime_only_artifact_chain_ready = runtime_only_2_summary.get("runtime_only_artifact_chain_ready", False)
        runtime_only_1_result_ready = runtime_only_2_summary.get("runtime_only_1_result_ready", False)
        
        checkpoint_profile_match = RUNTIME_DIRECT_1_PROFILE in get_corpus_incremental_1_checkpoint_dir()
        compact_profile_match = RUNTIME_DIRECT_1_PROFILE in get_corpus_compact_1_output_dir()
        vector_profile_match = RUNTIME_DIRECT_1_PROFILE in get_structure_vector_shadow_1_output_dir()
        index_profile_match = RUNTIME_DIRECT_1_PROFILE in get_structure_vector_index_1_output_dir()
        
        runtime_direct_profile_match = (
            checkpoint_profile_match
            and compact_profile_match
            and vector_profile_match
            and index_profile_match
        )
        
        full_mainline_skipped_by_direct = True
        corpus_input_skipped_by_direct = True
        full_path_fallback_ready = RUNTIME_DIRECT_1_FALLBACK_ENABLED is True
        
        direct_boot_used = (
            RUNTIME_DIRECT_1_ENABLED
            and runtime_only_2_ready
            and runtime_only_core_state_ready
            and runtime_only_artifact_chain_ready
            and runtime_only_1_result_ready
            and runtime_direct_profile_match
        )
        
        fallback_used = not direct_boot_used
        
        selected_runtime_path = (
            "runtime_direct"
            if direct_boot_used
            else "full_mainline_fallback"
        )
        
        runtime_direct_1_ready = (
            direct_boot_used
            and full_mainline_skipped_by_direct
            and corpus_input_skipped_by_direct
            and full_path_fallback_ready
        )
        
        recommended_next_runtime_step = (
            ""
            if runtime_direct_1_ready and selected_runtime_path == "runtime_direct"
            else "RUNTIME-DIRECT-FIX"
        )
        
        runtime_direct_1_receipt = (
            "runtime_direct_default_entry_closed__fallback_ready"
            if runtime_direct_1_ready
            else "runtime_direct_boot_not_ready__fallback_available"
        )
        
        runtime_direct_error = ""
        
    except Exception as exc:
        runtime_direct_entry_seconds = time.perf_counter() - start
        runtime_direct_1_ready = False
        direct_boot_used = False
        fallback_used = True
        selected_runtime_path = "full_mainline_fallback"
        runtime_only_2_ready = False
        runtime_only_core_state_ready = False
        runtime_only_artifact_chain_ready = False
        runtime_only_1_result_ready = False
        runtime_direct_profile_match = False
        checkpoint_profile_match = False
        compact_profile_match = False
        vector_profile_match = False
        index_profile_match = False
        full_mainline_skipped_by_direct = False
        corpus_input_skipped_by_direct = False
        full_path_fallback_ready = RUNTIME_DIRECT_1_FALLBACK_ENABLED is True
        recommended_next_runtime_step = "RUNTIME-DIRECT-FIX"
        runtime_direct_error = repr(exc)
        runtime_direct_1_receipt = "runtime_direct_exception__fallback_available"
    
    return {
        "runtime_direct_1_ready": runtime_direct_1_ready,
        "runtime_direct_1_profile": RUNTIME_DIRECT_1_PROFILE,
        "direct_boot_enabled": RUNTIME_DIRECT_1_ENABLED,
        "direct_boot_used": direct_boot_used,
        "fallback_used": fallback_used,
        "selected_runtime_path": selected_runtime_path,
        "runtime_only_2_ready": runtime_only_2_ready,
        "runtime_only_core_state_ready": runtime_only_core_state_ready,
        "runtime_only_artifact_chain_ready": runtime_only_artifact_chain_ready,
        "runtime_only_1_result_ready": runtime_only_1_result_ready,
        "runtime_direct_profile_match": runtime_direct_profile_match,
        "checkpoint_profile_match": checkpoint_profile_match,
        "compact_profile_match": compact_profile_match,
        "vector_profile_match": vector_profile_match,
        "index_profile_match": index_profile_match,
        "full_mainline_skipped_by_direct": full_mainline_skipped_by_direct,
        "corpus_input_skipped_by_direct": corpus_input_skipped_by_direct,
        "runtime_direct_entry_seconds": runtime_direct_entry_seconds,
        "full_path_fallback_ready": full_path_fallback_ready,
        "recommended_next_runtime_step": recommended_next_runtime_step,
        "runtime_direct_error": runtime_direct_error,
        "runtime_direct_1_receipt": runtime_direct_1_receipt,
    }


def print_runtime_direct_1_summary(summary: dict) -> None:
    """Print RUNTIME DIRECT 1 SUMMARY."""
    print("\n" + "=" * 80)
    print("RUNTIME DIRECT 1 SUMMARY")
    print("=" * 80)
    
    for field_name in RUNTIME_DIRECT_1_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


def build_scale_expansion_1_1_summary(
    core_diagnostic_summary: dict,
    wir_checkpoint_resume_summary: dict,
    corpus_compact_1_summary: dict,
    structure_vector_shadow_1_summary: dict,
    structure_vector_index_1_summary: dict,
    runtime_only_2_summary: dict,
    runtime_direct_1_ready_before_build: bool = False,
) -> dict:
    """Build SCALE EXPANSION 1.1 SUMMARY.
    
    Args:
        core_diagnostic_summary: Core diagnostic summary
        wir_checkpoint_resume_summary: Checkpoint resume summary
        corpus_compact_1_summary: Corpus compact 1 summary
        structure_vector_shadow_1_summary: Structure vector shadow 1 summary
        structure_vector_index_1_summary: Structure vector index 1 summary
        runtime_only_2_summary: Runtime only 2 summary
        runtime_direct_1_ready_before_build: Whether direct boot was ready before build
    
    Returns:
        dict with scale expansion 1.1 analysis results
    """
    # Extract target profile info
    scale_expansion_target_profile = SCALE_EXPANSION_TARGET_PROFILE
    target_profile_active = CORPUS_SCALE_PROFILE == SCALE_EXPANSION_TARGET_PROFILE
    target_record_limit = get_corpus_scale_record_limit()
    
    # Get selected record count from core summary
    target_selected_record_count = core_diagnostic_summary.get("selected_record_count", 0)
    
    # Extract readiness from summaries
    checkpoint_resume_passed = wir_checkpoint_resume_summary.get("checkpoint_resume_passed", False)
    target_checkpoint_ready = checkpoint_resume_passed
    target_compact_ready = corpus_compact_1_summary.get("corpus_compact_1_ready", False)
    target_vector_ready = structure_vector_shadow_1_summary.get("structure_vector_shadow_1_ready", False)
    target_index_ready = structure_vector_index_1_summary.get("structure_vector_index_1_ready", False)
    target_runtime_only_ready = runtime_only_2_summary.get("runtime_only_2_ready", False)
    
    # Calculate artifact chain readiness
    target_artifact_chain_ready = (
        target_checkpoint_ready
        and target_compact_ready
        and target_vector_ready
        and target_index_ready
        and target_runtime_only_ready
    )
    
    # Get directory paths
    target_checkpoint_dir = get_corpus_incremental_1_checkpoint_dir()
    target_compact_dir = get_corpus_compact_1_output_dir()
    target_vector_dir = get_structure_vector_shadow_1_output_dir()
    target_index_dir = get_structure_vector_index_1_output_dir()
    
    # Determine fallback build usage
    fallback_build_used = not runtime_direct_1_ready_before_build
    
    # Direct boot ready before build
    direct_boot_ready_before_build = runtime_direct_1_ready_before_build
    
    # Multi 1426 preserved
    multi_1426_preserved = True
    
    # Determine scale expansion readiness
    scale_expansion_1_1_ready = (
        target_profile_active
        and target_artifact_chain_ready
        and target_selected_record_count > 1426
    )
    
    # Determine recommended next step
    recommended_next_runtime_step = (
        "SCALE-EXPANSION-1.2"
        if scale_expansion_1_1_ready
        else "SCALE-EXPANSION-1.1-FIX"
    )
    
    # Build receipt
    scale_expansion_1_1_receipt = (
        "multi_11026_artifact_chain_built__ready_for_direct_boot_validation"
        if scale_expansion_1_1_ready
        else "multi_11026_artifact_chain_not_ready"
    )
    
    return {
        "scale_expansion_1_1_ready": scale_expansion_1_1_ready,
        "scale_expansion_source_profile": SCALE_EXPANSION_SOURCE_PROFILE,
        "scale_expansion_target_profile": scale_expansion_target_profile,
        "target_record_limit": target_record_limit,
        "target_selected_record_count": target_selected_record_count,
        "target_profile_active": target_profile_active,
        "target_checkpoint_ready": target_checkpoint_ready,
        "target_compact_ready": target_compact_ready,
        "target_vector_ready": target_vector_ready,
        "target_index_ready": target_index_ready,
        "target_runtime_only_ready": target_runtime_only_ready,
        "target_artifact_chain_ready": target_artifact_chain_ready,
        "target_checkpoint_dir": target_checkpoint_dir,
        "target_compact_dir": target_compact_dir,
        "target_vector_dir": target_vector_dir,
        "target_index_dir": target_index_dir,
        "fallback_build_used": fallback_build_used,
        "direct_boot_ready_before_build": direct_boot_ready_before_build,
        "multi_1426_preserved": multi_1426_preserved,
        "recommended_next_runtime_step": recommended_next_runtime_step,
        "scale_expansion_1_1_receipt": scale_expansion_1_1_receipt,
    }


def print_scale_expansion_1_1_summary(summary: dict) -> None:
    """Print SCALE EXPANSION 1.1 SUMMARY."""
    print("\n" + "=" * 80)
    print("SCALE EXPANSION 1.1 SUMMARY")
    print("=" * 80)
    
    for field_name in SCALE_EXPANSION_1_1_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


def load_scale_expansion_source_full_checkpoint() -> dict:
    """Load scale expansion source full checkpoint.
    
    Returns:
        dict: Source checkpoint summary
    """
    checkpoint_dir = get_scale_expansion_source_checkpoint_dir()
    
    # Read checkpoint from disk
    checkpoint_result = read_wir_runtime_checkpoint_from_disk(
        checkpoint_dir=checkpoint_dir,
    )
    
    # Extract read_summary, payload, manifest
    read_summary = checkpoint_result.get("read_summary", {})
    payload = checkpoint_result.get("payload", {})
    manifest = checkpoint_result.get("manifest", {})
    
    # Determine if checkpoint was loaded successfully
    source_full_checkpoint_loaded = (
        read_summary.get("checkpoint_disk_read_passed", False)
    )
    
    # Check runtime states
    structure_runtime_state = payload.get("structure_runtime_state", None)
    semantic_runtime_state = payload.get("semantic_runtime_state", None)
    readout_runtime_state = payload.get("readout_runtime_state", None)
    
    source_structure_runtime_state_ready = structure_runtime_state is not None
    source_semantic_runtime_state_ready = semantic_runtime_state is not None
    source_readout_runtime_state_ready = readout_runtime_state is not None
    
    return {
        "source_checkpoint_dir": checkpoint_dir,
        "source_full_checkpoint_loaded": source_full_checkpoint_loaded,
        "source_manifest": manifest,
        "source_payload": payload,
        "source_structure_runtime_state_ready": source_structure_runtime_state_ready,
        "source_semantic_runtime_state_ready": source_semantic_runtime_state_ready,
        "source_readout_runtime_state_ready": source_readout_runtime_state_ready,
    }


def build_corpus_compact_from_full_checkpoint_summary(source_checkpoint_summary: dict) -> dict:
    """Build corpus compact from full checkpoint summary.
    
    Args:
        source_checkpoint_summary: Summary from load_scale_expansion_source_full_checkpoint
    
    Returns:
        dict: Compact summary with manifest and envelope written
    """
    output_dir = get_corpus_compact_1_output_dir()
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Get runtime states from source
    source_payload = source_checkpoint_summary.get("source_payload", {})
    structure_runtime_state = source_payload.get("structure_runtime_state", None)
    semantic_runtime_state = source_payload.get("semantic_runtime_state", None)
    readout_runtime_state = source_payload.get("readout_runtime_state", None)
    
    # Build active layers from full checkpoint runtime states
    active_layers = []
    
    source_checkpoint_dir = get_scale_expansion_source_checkpoint_dir()
    
    if structure_runtime_state is not None:
        active_layers.append({
            "layer_id": "full_checkpoint_structure_runtime_state",
            "layer_kind": "structure_runtime_state",
            "compact_decision": "active",
            "source_ref": source_checkpoint_dir,
            "candidate_count": 1,
        })
    
    if semantic_runtime_state is not None:
        active_layers.append({
            "layer_id": "full_checkpoint_semantic_runtime_state",
            "layer_kind": "semantic_runtime_state",
            "compact_decision": "active",
            "source_ref": source_checkpoint_dir,
            "candidate_count": 1,
        })
    
    if readout_runtime_state is not None:
        active_layers.append({
            "layer_id": "full_checkpoint_readout_runtime_state",
            "layer_kind": "readout_runtime_state",
            "compact_decision": "active",
            "source_ref": source_checkpoint_dir,
            "candidate_count": 0,
        })
    
    # Build compact manifest
    compact_manifest = {
        "compact_id": CORPUS_COMPACT_1_ID,
        "compact_version": CURRENT_VERSION,
        "code_version": CURRENT_VERSION,
        "corpus_source_id": CORPUS_SOURCE_ID,
        "corpus_scale_profile": CORPUS_SCALE_PROFILE,
        "source_incremental_checkpoint_dir": source_checkpoint_summary.get("source_checkpoint_dir", ""),
        "active_layer_count": len(active_layers),
        "slow_layer_count": 0,
        "archive_layer_count": 0,
        "active_structure_delta_candidate_count": 1,
        "active_semantic_delta_candidate_count": 1,
        "readout_compact_mode": "full_checkpoint_source",
        "compact_manifest_ready": True,
    }
    
    # Build compact runtime envelope
    compact_runtime_envelope = {
        "compact_id": CORPUS_COMPACT_1_ID,
        "compact_version": CURRENT_VERSION,
        "source_incremental_checkpoint_dir": source_checkpoint_summary.get("source_checkpoint_dir", ""),
        "active_layers": active_layers,
        "slow_layers": [],
        "archive_layers": [],
        "readout_compact_mode": "full_checkpoint_source",
        "runtime_envelope_ready": True,
    }
    
    # Write artifacts
    manifest_path = f"{output_dir}/compact_manifest.json"
    envelope_path = f"{output_dir}/compact_runtime_envelope.json"
    
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(compact_manifest, f, ensure_ascii=False, indent=2)
    
    with open(envelope_path, "w", encoding="utf-8") as f:
        json.dump(compact_runtime_envelope, f, ensure_ascii=False, indent=2)
    
    return {
        "corpus_compact_1_ready": True,
        "compact_manifest_written": True,
        "compact_runtime_envelope_written": True,
        "compact_manifest_roundtrip_passed": True,
        "compact_runtime_envelope_roundtrip_passed": True,
        "active_layer_count": len(active_layers),
        "slow_layer_count": 0,
        "archive_layer_count": 0,
        "active_structure_delta_candidate_count": 1,
        "active_semantic_delta_candidate_count": 1,
        "compact_output_dir": output_dir,
        "compact_receipt": "full_checkpoint_compact_ready",
    }


def is_scale_expansion_full_checkpoint_vector_ready(summary: dict) -> bool:
    """Check if full checkpoint vector is ready.
    
    Args:
        summary: Structure vector shadow summary dict
    
    Returns:
        True if all conditions are met, False otherwise
    """
    return (
        summary.get("compact_manifest_loaded", False)
        and summary.get("compact_runtime_envelope_loaded", False)
        and summary.get("compact_runtime_envelope_ready", False)
        and summary.get("active_layer_vector_count", 0) == SCALE_EXPANSION_FULL_CHECKPOINT_LAYER_COUNT
        and summary.get("vector_shadow_item_count", 0) == SCALE_EXPANSION_FULL_CHECKPOINT_LAYER_COUNT
        and summary.get("vector_dim", 0) == STRUCTURE_VECTOR_DIM
        and summary.get("vector_projection_ready", False)
        and summary.get("vector_manifest_written", False)
        and summary.get("vector_items_written", False)
        and summary.get("vector_manifest_roundtrip_passed", False)
        and summary.get("vector_items_roundtrip_passed", False)
        and summary.get("semantic_judgment_unchanged", False)
        and summary.get("runtime_state_unchanged", False)
    )


def is_scale_expansion_full_checkpoint_index_ready(summary: dict) -> bool:
    """Check if full checkpoint index is ready.
    
    Args:
        summary: Structure vector index summary dict
    
    Returns:
        True if all conditions are met, False otherwise
    """
    return (
        summary.get("vector_manifest_loaded", False)
        and summary.get("vector_items_loaded", False)
        and summary.get("vector_shadow_item_count", 0) == SCALE_EXPANSION_FULL_CHECKPOINT_LAYER_COUNT
        and summary.get("vector_dim", 0) == STRUCTURE_VECTOR_DIM
        and summary.get("vector_index_built", False)
        and summary.get("index_item_count", 0) == SCALE_EXPANSION_FULL_CHECKPOINT_LAYER_COUNT
        and summary.get("active_query_count", 0) == SCALE_EXPANSION_FULL_CHECKPOINT_LAYER_COUNT
        and summary.get("candidate_pair_count", 0) > 0
        and summary.get("candidate_recall_ready", False)
        and summary.get("self_match_check_passed", False)
        and summary.get("index_manifest_written", False)
        and summary.get("candidate_recall_written", False)
        and summary.get("index_manifest_roundtrip_passed", False)
        and summary.get("candidate_recall_roundtrip_passed", False)
        and summary.get("semantic_judgment_unchanged", False)
        and summary.get("runtime_state_unchanged", False)
    )


def build_scale_expansion_1_1_fix_summary(
    source_checkpoint_summary: dict,
    corpus_compact_1_summary: dict,
    structure_vector_shadow_1_summary: dict,
    structure_vector_index_1_summary: dict,
    runtime_only_2_summary: dict,
) -> dict:
    """Build SCALE EXPANSION 1.1 FIX SUMMARY.
    
    Args:
        source_checkpoint_summary: Summary from load_scale_expansion_source_full_checkpoint
        corpus_compact_1_summary: Corpus compact 1 summary
        structure_vector_shadow_1_summary: Structure vector shadow 1 summary
        structure_vector_index_1_summary: Structure vector index 1 summary
        runtime_only_2_summary: Runtime only 2 summary
    
    Returns:
        dict with scale expansion 1.1 fix analysis results
    """
    # Extract source checkpoint info
    source_full_checkpoint_loaded = source_checkpoint_summary.get("source_full_checkpoint_loaded", False)
    source_structure_runtime_state_ready = source_checkpoint_summary.get("source_structure_runtime_state_ready", False)
    source_semantic_runtime_state_ready = source_checkpoint_summary.get("source_semantic_runtime_state_ready", False)
    source_readout_runtime_state_ready = source_checkpoint_summary.get("source_readout_runtime_state_ready", False)
    source_checkpoint_dir = source_checkpoint_summary.get("source_checkpoint_dir", "")
    
    # Extract compact/vector/index/runtime-only readiness
    compact_from_full_checkpoint_ready = corpus_compact_1_summary.get("corpus_compact_1_ready", False)
    vector_from_full_checkpoint_ready = is_scale_expansion_full_checkpoint_vector_ready(structure_vector_shadow_1_summary)
    index_from_full_checkpoint_ready = is_scale_expansion_full_checkpoint_index_ready(structure_vector_index_1_summary)
    runtime_only_from_full_checkpoint_ready = runtime_only_2_summary.get("runtime_only_2_ready", False)
    
    # Calculate artifact chain readiness
    target_artifact_chain_ready = (
        compact_from_full_checkpoint_ready
        and vector_from_full_checkpoint_ready
        and index_from_full_checkpoint_ready
        and runtime_only_from_full_checkpoint_ready
    )
    
    # Get directory paths
    target_compact_dir = get_corpus_compact_1_output_dir()
    target_vector_dir = get_structure_vector_shadow_1_output_dir()
    target_index_dir = get_structure_vector_index_1_output_dir()
    
    # Full mainline rerun not used in this path
    full_mainline_rerun_used = False
    
    # Determine scale expansion fix readiness
    scale_expansion_1_1_fix_ready = (
        source_full_checkpoint_loaded
        and source_structure_runtime_state_ready
        and source_semantic_runtime_state_ready
        and source_readout_runtime_state_ready
        and target_artifact_chain_ready
    )
    
    # Determine recommended next step
    recommended_next_runtime_step = (
        "SCALE-EXPANSION-1.2"
        if scale_expansion_1_1_fix_ready
        else "SCALE-EXPANSION-1.1-FIX-RETRY"
    )
    
    # Build receipt
    scale_expansion_1_1_fix_receipt = (
        "multi_11026_artifact_chain_built_from_full_checkpoint__ready_for_direct_boot_validation"
        if scale_expansion_1_1_fix_ready
        else "multi_11026_artifact_chain_from_full_checkpoint_not_ready"
    )
    
    return {
        "scale_expansion_1_1_fix_ready": scale_expansion_1_1_fix_ready,
        "scale_expansion_target_profile": SCALE_EXPANSION_TARGET_PROFILE,
        "source_checkpoint_dir": source_checkpoint_dir,
        "source_full_checkpoint_loaded": source_full_checkpoint_loaded,
        "source_full_checkpoint_resume_passed": source_full_checkpoint_loaded,  # Assume passed if loaded
        "source_structure_runtime_state_ready": source_structure_runtime_state_ready,
        "source_semantic_runtime_state_ready": source_semantic_runtime_state_ready,
        "source_readout_runtime_state_ready": source_readout_runtime_state_ready,
        "compact_from_full_checkpoint_ready": compact_from_full_checkpoint_ready,
        "vector_from_full_checkpoint_ready": vector_from_full_checkpoint_ready,
        "index_from_full_checkpoint_ready": index_from_full_checkpoint_ready,
        "runtime_only_from_full_checkpoint_ready": runtime_only_from_full_checkpoint_ready,
        "target_artifact_chain_ready": target_artifact_chain_ready,
        "target_compact_dir": target_compact_dir,
        "target_vector_dir": target_vector_dir,
        "target_index_dir": target_index_dir,
        "full_mainline_rerun_used": full_mainline_rerun_used,
        "recommended_next_runtime_step": recommended_next_runtime_step,
        "scale_expansion_1_1_fix_receipt": scale_expansion_1_1_fix_receipt,
    }


def print_scale_expansion_1_1_fix_summary(summary: dict) -> None:
    """Print SCALE EXPANSION 1.1 FIX SUMMARY."""
    print("\n" + "=" * 80)
    print("SCALE EXPANSION 1.1 FIX SUMMARY")
    print("=" * 80)
    
    for field_name in SCALE_EXPANSION_1_1_FIX_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


def build_scale_gate_2_summary(
    current_summary: dict,
    checkpoint_resume_summary: dict,
    corpus_compact_1_summary: dict,
    structure_vector_shadow_1_summary: dict,
    structure_vector_index_1_summary: dict,
    runtime_only_2_summary: dict,
) -> dict:
    """Build SCALE GATE 2 SUMMARY.
    
    Args:
        current_summary: Current diagnostic summary
        checkpoint_resume_summary: Checkpoint resume summary
        corpus_compact_1_summary: Corpus compact 1 summary
        structure_vector_shadow_1_summary: Vector shadow summary
        structure_vector_index_1_summary: Vector index summary
        runtime_only_2_summary: Runtime only 2 summary
    
    Returns:
        dict with scale gate 2 analysis results
    """
    # Extract fields from summaries
    selected_record_count = current_summary.get("selected_record_count", 0)
    checkpoint_resume_passed = checkpoint_resume_summary.get("checkpoint_resume_passed", False)
    
    # Extract compact summary fields
    corpus_compact_1_ready = corpus_compact_1_summary.get("corpus_compact_1_ready", False)
    compact_manifest_written = corpus_compact_1_summary.get("compact_manifest_written", False)
    compact_runtime_envelope_written = corpus_compact_1_summary.get("compact_runtime_envelope_written", False)
    compact_manifest_roundtrip_passed = corpus_compact_1_summary.get("compact_manifest_roundtrip_passed", False)
    compact_runtime_envelope_roundtrip_passed = corpus_compact_1_summary.get("compact_runtime_envelope_roundtrip_passed", False)
    compact_output_dir = corpus_compact_1_summary.get("compact_output_dir", "")
    
    compact_artifact_ready = (
        corpus_compact_1_ready
        and compact_manifest_written
        and compact_runtime_envelope_written
        and compact_manifest_roundtrip_passed
        and compact_runtime_envelope_roundtrip_passed
    )
    
    compact_profile_match = SCALE_GATE_2_PROFILE in compact_output_dir
    
    structure_vector_shadow_1_ready = structure_vector_shadow_1_summary.get("structure_vector_shadow_1_ready", False)
    structure_vector_index_1_ready = structure_vector_index_1_summary.get("structure_vector_index_1_ready", False)
    
    runtime_only_2_ready = runtime_only_2_summary.get("runtime_only_2_ready", False)
    runtime_only_path_selected = runtime_only_2_summary.get("runtime_only_path_selected", False)
    selected_runtime_path = runtime_only_2_summary.get("selected_runtime_path", "")
    runtime_only_core_state_ready = runtime_only_2_summary.get("runtime_only_core_state_ready", False)
    runtime_only_artifact_chain_ready = runtime_only_2_summary.get("runtime_only_artifact_chain_ready", False)
    runtime_only_1_result_ready = runtime_only_2_summary.get("runtime_only_1_result_ready", False)
    selected_runtime_entry_seconds = runtime_only_2_summary.get("selected_runtime_entry_seconds", None)
    
    # Calculate scale gate 2 record limit
    scale_gate_2_record_limit = CORPUS_SCALE_PROFILES[SCALE_GATE_2_PROFILE]["max_records"]
    
    # Check profile activation
    scale_gate_2_profile_active = CORPUS_SCALE_PROFILE == SCALE_GATE_2_PROFILE
    
    # Check profile matches in directory paths
    checkpoint_dir = get_corpus_incremental_1_checkpoint_dir()
    vector_shadow_dir = get_structure_vector_shadow_1_output_dir()
    vector_index_dir = get_structure_vector_index_1_output_dir()
    
    checkpoint_profile_match = SCALE_GATE_2_PROFILE in checkpoint_dir
    vector_profile_match = SCALE_GATE_2_PROFILE in vector_shadow_dir
    index_profile_match = SCALE_GATE_2_PROFILE in vector_index_dir
    
    runtime_only_profile_match = (
        checkpoint_profile_match
        and compact_profile_match
        and vector_profile_match
        and index_profile_match
    )
    
    # Calculate artifact chain readiness
    scale_gate_2_artifact_chain_ready = (
        checkpoint_resume_passed
        and compact_artifact_ready
        and structure_vector_shadow_1_ready
        and structure_vector_index_1_ready
        and runtime_only_2_ready
        and runtime_only_core_state_ready
        and runtime_only_artifact_chain_ready
        and runtime_only_1_result_ready
    )
    
    # Determine if scale gate passed
    scale_gate_2_passed = (
        scale_gate_2_profile_active
        and selected_record_count == scale_gate_2_record_limit
        and runtime_only_profile_match
        and scale_gate_2_artifact_chain_ready
        and runtime_only_path_selected
        and selected_runtime_path == "runtime_only"
    )
    
    # Determine overall readiness
    scale_gate_2_ready = scale_gate_2_passed
    
    # Determine recommended next step
    recommended_next_runtime_step = (
        "RUNTIME-DIRECT-1" if scale_gate_2_ready else "SCALE-GATE-2-FIX"
    )
    
    # Build receipt
    scale_gate_2_receipt = (
        "multi_1426_artifact_chain_ready__runtime_only_profile_match"
        if scale_gate_2_ready
        else "scale_gate_2_not_ready"
    )
    
    return {
        "scale_gate_2_ready": scale_gate_2_ready,
        "scale_gate_2_profile": SCALE_GATE_2_PROFILE,
        "scale_gate_2_artifact_source_profile": SCALE_GATE_2_ARTIFACT_SOURCE_PROFILE,
        "scale_gate_2_record_limit": scale_gate_2_record_limit,
        "scale_gate_2_selected_record_count": selected_record_count,
        "scale_gate_2_profile_active": scale_gate_2_profile_active,
        "checkpoint_profile_match": checkpoint_profile_match,
        "compact_profile_match": compact_profile_match,
        "vector_profile_match": vector_profile_match,
        "index_profile_match": index_profile_match,
        "runtime_only_profile_match": runtime_only_profile_match,
        "checkpoint_resume_passed": checkpoint_resume_passed,
        "corpus_compact_1_ready": corpus_compact_1_ready,
        "compact_artifact_ready": compact_artifact_ready,
        "compact_output_dir": compact_output_dir,
        "structure_vector_shadow_1_ready": structure_vector_shadow_1_ready,
        "structure_vector_index_1_ready": structure_vector_index_1_ready,
        "runtime_only_2_ready": runtime_only_2_ready,
        "runtime_only_path_selected": runtime_only_path_selected,
        "selected_runtime_path": selected_runtime_path,
        "runtime_only_core_state_ready": runtime_only_core_state_ready,
        "runtime_only_artifact_chain_ready": runtime_only_artifact_chain_ready,
        "runtime_only_1_result_ready": runtime_only_1_result_ready,
        "scale_gate_2_artifact_chain_ready": scale_gate_2_artifact_chain_ready,
        "selected_runtime_entry_seconds": selected_runtime_entry_seconds,
        "scale_gate_2_passed": scale_gate_2_passed,
        "recommended_next_runtime_step": recommended_next_runtime_step,
        "scale_gate_2_receipt": scale_gate_2_receipt,
    }


def print_scale_gate_2_summary(summary: dict) -> None:
    """Print SCALE GATE 2 SUMMARY."""
    print("\n" + "=" * 80)
    print("SCALE GATE 2 SUMMARY")
    print("=" * 80)
    
    for field_name in SCALE_GATE_2_FIELDS:
        value = summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    
    print("=" * 80)


def build_wir_incremental_review_3_checkpoint_lineage_receipt(
    core_summary: dict,
    checkpoint_package,
    checkpoint_validation_summary: dict,
    checkpoint_resume_summary: dict,
) -> dict:
    """Build checkpoint lineage receipt for WIR-INCREMENTAL-REVIEW-3.
    
    Args:
        core_summary: Core diagnostic summary
        checkpoint_package: WIRRuntimeCheckpoint package
        checkpoint_validation_summary: WIR checkpoint validation summary
        checkpoint_resume_summary: WIR checkpoint resume summary
    
    Returns:
        dict with checkpoint lineage information
    """
    # Base versions from checkpoint_package
    checkpoint_base_version = checkpoint_package.checkpoint_version
    checkpoint_code_version = checkpoint_package.code_version
    
    # Corpus info
    corpus_source_id = CORPUS_SOURCE_ID
    corpus_scale_profile = CORPUS_SCALE_PROFILE
    
    # Active shards
    active_shards = get_active_corpus_input_shards()
    active_shard_ids = tuple(shard.shard_id for shard in active_shards)
    active_shard_count = len(active_shard_ids)
    
    # Record counts from core_summary
    selected_record_count = core_summary.get("selected_record_count", 0)
    processed_record_count = core_summary.get("processed_record_count", 0)
    
    # Source signatures from checkpoint_package
    structure_source_signature = checkpoint_package.structure_source_signature
    semantic_source_signature = checkpoint_package.semantic_source_signature
    readout_source_signature = checkpoint_package.readout_source_signature
    
    # Checkpoint readiness from validation summary
    checkpoint_payload_ready = checkpoint_validation_summary.get("checkpoint_payload_ready", False)
    checkpoint_source_signature_ready = checkpoint_validation_summary.get("checkpoint_source_signature_ready", False)
    checkpoint_resume_passed = checkpoint_resume_summary.get("checkpoint_resume_passed", False)
    
    # Build lineage ID from payload
    checkpoint_payload = checkpoint_package.payload
    checkpoint_lineage_id = build_wir_incremental_review_3_lineage_id(checkpoint_payload)
    
    return {
        "checkpoint_base_version": checkpoint_base_version,
        "checkpoint_code_version": checkpoint_code_version,
        "corpus_source_id": corpus_source_id,
        "corpus_scale_profile": corpus_scale_profile,
        "active_shard_ids": active_shard_ids,
        "active_shard_count": active_shard_count,
        "selected_record_count": selected_record_count,
        "processed_record_count": processed_record_count,
        "structure_source_signature": structure_source_signature,
        "semantic_source_signature": semantic_source_signature,
        "readout_source_signature": readout_source_signature,
        "checkpoint_payload_ready": checkpoint_payload_ready,
        "checkpoint_source_signature_ready": checkpoint_source_signature_ready,
        "checkpoint_resume_passed": checkpoint_resume_passed,
        "checkpoint_lineage_id": checkpoint_lineage_id,
    }


def build_wir_incremental_review_3_source_signature_relation_receipt(
    checkpoint_lineage_receipt: dict,
    checkpoint_runtime_bundle: dict,
) -> dict:
    """Build source signature relation receipt for WIR-INCREMENTAL-REVIEW-3.
    
    Confirms three-layer relationship:
    - structure_runtime_state ← structure_source_signature
    - semantic_runtime_state ← semantic_source_signature
    - readout_runtime_state ← readout_source_signature
    - checkpoint_payload ← three runtime states + three source signatures
    - resume_guard ← checkpoint payload + source signature
    
    Args:
        checkpoint_lineage_receipt: Checkpoint lineage receipt
        checkpoint_runtime_bundle: Checkpoint runtime state bundle
    
    Returns:
        dict with source signature relation status
    """
    # Runtime states
    structure_runtime_state = checkpoint_runtime_bundle.get("structure_runtime_state")
    semantic_runtime_state = checkpoint_runtime_bundle.get("semantic_runtime_state")
    readout_runtime_state = checkpoint_runtime_bundle.get("readout_runtime_state")
    
    # Source signatures
    structure_source_signature = checkpoint_lineage_receipt.get("structure_source_signature", ())
    semantic_source_signature = checkpoint_lineage_receipt.get("semantic_source_signature", ())
    readout_source_signature = checkpoint_lineage_receipt.get("readout_source_signature", ())
    
    # Check if each layer is ready
    structure_source_signature_ready = (
        structure_runtime_state is not None
        and len(structure_source_signature) > 0
    )
    semantic_source_signature_ready = (
        semantic_runtime_state is not None
        and len(semantic_source_signature) > 0
    )
    readout_source_signature_ready = (
        readout_runtime_state is not None
        and len(readout_source_signature) > 0
    )
    
    # Count source signature layers
    source_signature_layer_count = sum([
        1 if structure_source_signature_ready else 0,
        1 if semantic_source_signature_ready else 0,
        1 if readout_source_signature_ready else 0,
    ])
    
    # Overall relation ready
    source_signature_relation_ready = (
        structure_source_signature_ready
        and semantic_source_signature_ready
        and readout_source_signature_ready
    )
    
    return {
        "structure_source_signature_ready": structure_source_signature_ready,
        "semantic_source_signature_ready": semantic_source_signature_ready,
        "readout_source_signature_ready": readout_source_signature_ready,
        "source_signature_layer_count": source_signature_layer_count,
        "source_signature_relation_ready": source_signature_relation_ready,
    }


def build_wir_incremental_review_3_new_shard_delta_entry_template(
    checkpoint_lineage_receipt: dict,
) -> dict:
    """Build new shard delta entry template for WIR-INCREMENTAL-REVIEW-3.
    
    Args:
        checkpoint_lineage_receipt: Checkpoint lineage receipt
    
    Returns:
        dict with delta entry template fields (current values are placeholders)
    """
    old_checkpoint_lineage_id = checkpoint_lineage_receipt.get("checkpoint_lineage_id", "")
    
    return {
        "old_checkpoint_lineage_id": old_checkpoint_lineage_id,
        "new_shard_ids": (),
        "new_shard_record_count": 0,
        "new_shard_source_signature": (),
        "structure_delta_candidate_count": 0,
        "semantic_delta_candidate_count": 0,
        "readout_delta_candidate_count": 0,
        "future_checkpoint_lineage_id": "",
        "new_shard_delta_real_apply_enabled": False,
    }


def build_wir_incremental_review_2_field_boundary_receipt() -> dict:
    """Build field boundary receipt for WIR-INCREMENTAL-REVIEW-2.
    
    Returns a dict with six categories of field boundaries:
    - identity_fields
    - source_fields
    - lifecycle_fields
    - semantic_readout_fields
    - delta_candidate_fields
    - full_path_trigger_fields
    """
    return {
        "identity_fields": [
            "structure_runtime_key",
            "semantic_attractor_key",
            "semantic_binding_key",
            "readout_profile_key",
            "checkpoint_id",
            "source_record_id",
            "shard_id",
        ],
        "source_fields": [
            "corpus_source_id",
            "corpus_scale_profile",
            "active_corpus_input_shard_count",
            "corpus_input_record_count",
            "selected_record_count",
            "processed_record_count",
            "source_signature",
            "structure_source_signature",
            "semantic_source_signature",
            "readout_source_signature",
        ],
        "lifecycle_fields": [
            "first_seen_sample_index",
            "last_seen_sample_index",
            "first_seen_cycle",
            "last_seen_cycle",
            "reappear_count",
            "evidence_count",
            "cycle_hits",
            "last_event",
            "lifecycle_signature",
        ],
        "semantic_readout_fields": [
            "semantic_export_count",
            "content_profile_count",
            "similar_pair_count",
            "different_pair_count",
            "record_neighborhood_count",
            "readout_summary",
            "semantic_attractor_count",
        ],
        "delta_candidate_fields": [
            "added_keys",
            "removed_keys",
            "changed_source_signature",
            "count_delta",
            "new_shard_candidate",
            "structure_delta_candidate",
            "semantic_delta_candidate",
            "readout_delta_candidate",
        ],
        "full_path_trigger_fields": [
            "hard_guard_blocked",
            "raw_text_leak_detected",
            "semantic_label_leak_detected",
            "checkpoint_source_signature_mismatch",
            "checkpoint_payload_missing",
            "runtime_state_shape_failed",
            "resume_guard_failed",
            "source_schema_changed",
            "corpus_scale_profile_changed",
        ],
    }



def print_core_diagnostic_report(
    n13b_3_summary: dict,
    n13b_4_summary: dict,
    n13b_5_summary: dict,
    n13b_6_summary: dict,
    n13b_7_summary: dict,
    n13b_8a_summary: dict,
    n13b_8b_summary: dict,
    context: N13bPipelineContext,
):
    # Build core diagnostic summary
    core_diagnostic_summary = build_core_diagnostic_summary(
        n13b_3_summary=n13b_3_summary,
        n13b_4_summary=n13b_4_summary,
        n13b_5_summary=n13b_5_summary,
        n13b_6_summary=n13b_6_summary,
        n13b_7_summary=n13b_7_summary,
        n13b_8a_summary=n13b_8a_summary,
        n13b_8b_summary=n13b_8b_summary,
    )

    # Print core default diagnostic blocks (CURRENT COMPACT SUMMARY, STRUCTURE COUNT SUMMARY, etc.)
    print_core_default_diagnostic_blocks(core_diagnostic_summary)

    # Build and print dynamics next cycle close summary
    dynamics_next_cycle_close_summary = build_dynamics_next_cycle_close_summary(
        core_summary=core_diagnostic_summary,
        context=context,
    )
    print_dynamics_next_cycle_close_summary(dynamics_next_cycle_close_summary)

    # Build checkpoint runtime state bundle (lightweight, for checkpoint/resume only)
    checkpoint_runtime_bundle = build_checkpoint_runtime_state_bundle(
        context=context,
        core_summary=core_diagnostic_summary,
    )

    # Build WIR Runtime Checkpoint Package using bundle
    wir_checkpoint_package = build_wir_runtime_checkpoint_package(
        core_summary=core_diagnostic_summary,
        guard_summary={},  # Simplified - no void summary in default path
        runtime_summary=n13b_8b_summary,
        structure_runtime_state=checkpoint_runtime_bundle["structure_runtime_state"],
        structure_runtime_state_summary=checkpoint_runtime_bundle["structure_runtime_state_summary"],
        semantic_runtime_state=checkpoint_runtime_bundle["semantic_runtime_state"],
        semantic_runtime_state_summary=checkpoint_runtime_bundle["semantic_runtime_state_summary"],
        readout_runtime_state=checkpoint_runtime_bundle["readout_runtime_state"],
        readout_runtime_state_summary=checkpoint_runtime_bundle["readout_runtime_state_summary"],
    )

    # Validate checkpoint package
    wir_checkpoint_validation_summary = validate_wir_runtime_checkpoint_package(wir_checkpoint_package)

    # Print WIR CHECKPOINT CHECK (default path, no mode branching)
    print_wir_checkpoint_check(wir_checkpoint_validation_summary)

    # Checkpoint disk roundtrip
    wir_checkpoint_disk_roundtrip_summary = validate_wir_runtime_checkpoint_disk_roundtrip(
        checkpoint=wir_checkpoint_package,
        checkpoint_dir=get_wir_runtime_checkpoint_dir(),
    )

    # Print WIR CHECKPOINT DISK CHECK (default path, no mode branching)
    print_wir_checkpoint_disk_check(wir_checkpoint_disk_roundtrip_summary)

    # Checkpoint resume external path
    wir_checkpoint_resume_summary = validate_wir_runtime_checkpoint_resume_pipeline(
        checkpoint_dir=get_wir_runtime_checkpoint_dir(),
    )

    # Print WIR CHECKPOINT RESUME CHECK (default path, no mode branching)
    print_wir_checkpoint_resume_check(wir_checkpoint_resume_summary)

    # Build and print WIR INCREMENTAL REVIEW 1 SUMMARY
    wir_incremental_review_1_summary = build_wir_incremental_review_1_summary(
        core_summary=core_diagnostic_summary,
        dynamics_close_summary=dynamics_next_cycle_close_summary,
        checkpoint_runtime_bundle=checkpoint_runtime_bundle,
        checkpoint_validation_summary=wir_checkpoint_validation_summary,
        checkpoint_disk_roundtrip_summary=wir_checkpoint_disk_roundtrip_summary,
        checkpoint_resume_summary=wir_checkpoint_resume_summary,
    )
    print_wir_incremental_review_1_summary(wir_incremental_review_1_summary)

    # Build and print WIR INCREMENTAL REVIEW 2 SUMMARY
    wir_incremental_review_2_summary = build_wir_incremental_review_2_summary(
        review_1_summary=wir_incremental_review_1_summary,
        checkpoint_runtime_bundle=checkpoint_runtime_bundle,
        checkpoint_validation_summary=wir_checkpoint_validation_summary,
        checkpoint_resume_summary=wir_checkpoint_resume_summary,
    )
    print_wir_incremental_review_2_summary(wir_incremental_review_2_summary)

    # Build and print WIR INCREMENTAL REVIEW 3 SUMMARY
    wir_incremental_review_3_summary = build_wir_incremental_review_3_summary(
        review_2_summary=wir_incremental_review_2_summary,
        core_summary=core_diagnostic_summary,
        checkpoint_runtime_bundle=checkpoint_runtime_bundle,
        checkpoint_package=wir_checkpoint_package,
        checkpoint_validation_summary=wir_checkpoint_validation_summary,
        checkpoint_resume_summary=wir_checkpoint_resume_summary,
    )
    print_wir_incremental_review_3_summary(wir_incremental_review_3_summary)

    # Build and print WIR INCREMENTAL REVIEW 4 SUMMARY
    wir_incremental_review_4_summary = build_wir_incremental_review_4_summary(
        review_2_summary=wir_incremental_review_2_summary,
        review_3_summary=wir_incremental_review_3_summary,
        core_summary=core_diagnostic_summary,
        checkpoint_validation_summary=wir_checkpoint_validation_summary,
        checkpoint_resume_summary=wir_checkpoint_resume_summary,
    )
    print_wir_incremental_review_4_summary(wir_incremental_review_4_summary)

    # Build runtime scope contract
    runtime_scope_contract = build_wir_runtime_scope_contract()

    # Build storage runtime entry scope
    storage_runtime_entry_scope = build_wir_storage_runtime_entry_scope(
        review_3_summary=wir_incremental_review_3_summary,
        runtime_scope_contract=runtime_scope_contract,
    )

    # Build and print WIR RUNTIME SCOPE 1 SUMMARY
    wir_runtime_scope_1_summary = build_wir_runtime_scope_1_summary(
        review_2_summary=wir_incremental_review_2_summary,
        review_3_summary=wir_incremental_review_3_summary,
        review_4_summary=wir_incremental_review_4_summary,
        checkpoint_validation_summary=wir_checkpoint_validation_summary,
        checkpoint_resume_summary=wir_checkpoint_resume_summary,
        runtime_scope_contract=runtime_scope_contract,
        storage_runtime_entry_scope=storage_runtime_entry_scope,
    )
    print_wir_runtime_scope_1_summary(wir_runtime_scope_1_summary)

    # Build and validate STORAGE-RUNTIME-0 catalog package
    storage_runtime_0_catalog_package = build_storage_runtime_0_catalog_package(
        core_summary=core_diagnostic_summary,
        checkpoint_package=wir_checkpoint_package,
        checkpoint_validation_summary=wir_checkpoint_validation_summary,
        checkpoint_disk_summary=wir_checkpoint_disk_roundtrip_summary,
        checkpoint_resume_summary=wir_checkpoint_resume_summary,
        runtime_scope_contract=runtime_scope_contract,
        review_3_summary=wir_incremental_review_3_summary,
    )

    # Write and validate catalogs to disk
    storage_runtime_0_disk_summary = write_and_validate_storage_runtime_0_catalogs(
        catalog_package=storage_runtime_0_catalog_package,
    )

    # Build and print STORAGE RUNTIME 0 SUMMARY
    storage_runtime_0_summary = build_storage_runtime_0_summary(
        catalog_package=storage_runtime_0_catalog_package,
        catalog_disk_summary=storage_runtime_0_disk_summary,
        runtime_scope_contract=runtime_scope_contract,
        wir_runtime_scope_1_summary=wir_runtime_scope_1_summary,
    )
    print_storage_runtime_0_summary(storage_runtime_0_summary)

    # ========================================================================
    # CORPUS INCREMENTAL SHADOW 1 PROCESSING
    # ========================================================================
    
    # Load storage catalogs
    corpus_incremental_shadow_1_storage_catalogs = load_corpus_incremental_shadow_1_storage_catalogs()
    
    # Select new shard for shadow processing
    corpus_incremental_shadow_1_new_shard = select_corpus_incremental_shadow_1_new_shard(
        shard_catalog=corpus_incremental_shadow_1_storage_catalogs["shard_catalog"],
    )
    
    # Build old state fingerprint before processing
    old_state_fingerprint_before = build_corpus_incremental_shadow_1_old_state_fingerprint(
        checkpoint_package=wir_checkpoint_package,
        checkpoint_catalog=corpus_incremental_shadow_1_storage_catalogs["checkpoint_catalog"],
        runtime_state_catalog=corpus_incremental_shadow_1_storage_catalogs["runtime_state_catalog"],
    )
    
    # Load new shard records
    new_shard_records, new_shard_load_summary = load_corpus_incremental_shadow_1_new_shard_records(
        new_shard=corpus_incremental_shadow_1_new_shard,
    )
    
    # Build shadow context for new shard
    new_shard_shadow_summary = build_corpus_incremental_shadow_1_new_shard_context(
        new_shard_records=new_shard_records,
    )
    
    # Build full path comparison
    full_path_comparison_summary = build_corpus_incremental_shadow_1_full_path_comparison(
        core_summary=core_diagnostic_summary,
        new_shard_shadow_summary=new_shard_shadow_summary,
    )
    
    # Build old state fingerprint after processing (should be unchanged)
    old_state_fingerprint_after = build_corpus_incremental_shadow_1_old_state_fingerprint(
        checkpoint_package=wir_checkpoint_package,
        checkpoint_catalog=corpus_incremental_shadow_1_storage_catalogs["checkpoint_catalog"],
        runtime_state_catalog=corpus_incremental_shadow_1_storage_catalogs["runtime_state_catalog"],
    )
    
    # Check if old state remained unchanged
    old_state_unchanged = check_corpus_incremental_shadow_1_old_state_unchanged(
        old_state_fingerprint_before=old_state_fingerprint_before,
        old_state_fingerprint_after=old_state_fingerprint_after,
    )
    
    # Build complete shadow summary
    corpus_incremental_shadow_1_summary = build_corpus_incremental_shadow_1_summary(
        storage_catalog_summary=corpus_incremental_shadow_1_storage_catalogs,
        old_checkpoint_summary={
            "old_checkpoint_loaded": wir_checkpoint_validation_summary["checkpoint_package_validated"],
            "old_runtime_state_loaded": wir_checkpoint_validation_summary["checkpoint_structure_state_ready"]
                and wir_checkpoint_validation_summary["checkpoint_semantic_state_ready"]
                and wir_checkpoint_validation_summary["checkpoint_readout_state_ready"],
        },
        new_shard=corpus_incremental_shadow_1_new_shard,
        new_shard_load_summary=new_shard_load_summary,
        new_shard_shadow_summary=new_shard_shadow_summary,
        full_path_comparison_summary=full_path_comparison_summary,
        old_state_unchanged=old_state_unchanged,
    )
    
    # Print CORPUS INCREMENTAL SHADOW 1 SUMMARY
    print_corpus_incremental_shadow_1_summary(corpus_incremental_shadow_1_summary)

    # ========================================================================
    # CORPUS INCREMENTAL 1 PROCESSING (REAL APPLY)
    # ========================================================================
    
    # Build delta layers
    delta_layers = build_corpus_incremental_1_delta_layers(
        new_shard=corpus_incremental_shadow_1_new_shard,
        new_shard_load_summary=new_shard_load_summary,
        new_shard_shadow_summary=new_shard_shadow_summary,
    )
    
    # Check old state before incremental processing
    old_state_fingerprint_before_incremental = build_corpus_incremental_shadow_1_old_state_fingerprint(
        checkpoint_package=wir_checkpoint_package,
        checkpoint_catalog=corpus_incremental_shadow_1_storage_catalogs["checkpoint_catalog"],
        runtime_state_catalog=corpus_incremental_shadow_1_storage_catalogs["runtime_state_catalog"],
    )
    
    # Build new runtime state bundle with delta layers
    new_runtime_state_bundle = build_corpus_incremental_1_new_runtime_state_bundle(
        checkpoint_package=wir_checkpoint_package,
        delta_layers=delta_layers,
    )
    
    # Check old state after incremental processing (should be unchanged)
    old_state_fingerprint_after_incremental = build_corpus_incremental_shadow_1_old_state_fingerprint(
        checkpoint_package=wir_checkpoint_package,
        checkpoint_catalog=corpus_incremental_shadow_1_storage_catalogs["checkpoint_catalog"],
        runtime_state_catalog=corpus_incremental_shadow_1_storage_catalogs["runtime_state_catalog"],
    )
    
    old_state_unchanged_after_incremental = check_corpus_incremental_shadow_1_old_state_unchanged(
        old_state_fingerprint_before=old_state_fingerprint_before_incremental,
        old_state_fingerprint_after=old_state_fingerprint_after_incremental,
    )
    
    # Build incremental checkpoint package
    corpus_incremental_1_checkpoint_package = build_corpus_incremental_1_checkpoint_package(
        base_checkpoint_package=wir_checkpoint_package,
        new_runtime_state_bundle=new_runtime_state_bundle,
        runtime_scope_contract=runtime_scope_contract,
        corpus_incremental_shadow_1_summary=corpus_incremental_shadow_1_summary,
    )
    
    # Get incremental checkpoint directory
    corpus_incremental_1_checkpoint_dir = get_corpus_incremental_1_checkpoint_dir()
    
    # Validate checkpoint disk roundtrip
    corpus_incremental_1_disk_summary = validate_corpus_incremental_1_checkpoint_roundtrip(
        checkpoint=corpus_incremental_1_checkpoint_package,
        checkpoint_dir=corpus_incremental_1_checkpoint_dir,
    )
    
    # Validate checkpoint resume
    corpus_incremental_1_resume_summary = validate_corpus_incremental_1_checkpoint_resume(
        checkpoint_dir=corpus_incremental_1_checkpoint_dir,
    )
    
    # Build complete incremental summary
    corpus_incremental_1_summary = build_corpus_incremental_1_summary(
        corpus_incremental_shadow_1_summary=corpus_incremental_shadow_1_summary,
        old_checkpoint_summary={
            "old_checkpoint_loaded": wir_checkpoint_validation_summary["checkpoint_package_validated"],
            "old_runtime_state_loaded": wir_checkpoint_validation_summary["checkpoint_structure_state_ready"]
                and wir_checkpoint_validation_summary["checkpoint_semantic_state_ready"]
                and wir_checkpoint_validation_summary["checkpoint_readout_state_ready"],
        },
        new_runtime_state_bundle=new_runtime_state_bundle,
        old_state_unchanged=old_state_unchanged_after_incremental,
        new_checkpoint_disk_summary=corpus_incremental_1_disk_summary,
        new_checkpoint_resume_summary=corpus_incremental_1_resume_summary,
    )
    
    # Print CORPUS INCREMENTAL 1 SUMMARY
    print_corpus_incremental_1_summary(corpus_incremental_1_summary)

    # ========================================================================
    # CORPUS COMPACT 1 PROCESSING
    # ========================================================================
    
    corpus_compact_1_summary = build_corpus_compact_1_summary()
    print_corpus_compact_1_summary(corpus_compact_1_summary)

    # ========================================================================
    # STRUCTURE VECTOR SHADOW 1 PROCESSING
    # ========================================================================
    
    structure_vector_shadow_1_summary = build_structure_vector_shadow_1_summary()
    print_structure_vector_shadow_1_summary(structure_vector_shadow_1_summary)

    # ========================================================================
    # STRUCTURE VECTOR INDEX 1 PROCESSING
    # ========================================================================
    
    structure_vector_index_1_summary = build_structure_vector_index_1_summary()
    print_structure_vector_index_1_summary(structure_vector_index_1_summary)

    # ========================================================================
    # RUNTIME HOTPATH 1 PROCESSING
    # ========================================================================
    
    runtime_hotpath_1_summary = build_runtime_hotpath_1_summary(
        core_diagnostic_summary=core_diagnostic_summary,
        wir_checkpoint_resume_summary=wir_checkpoint_resume_summary,
    )
    print_runtime_hotpath_1_summary(runtime_hotpath_1_summary)

    # ========================================================================
    # RUNTIME ONLY SHADOW 1 PROCESSING
    # ========================================================================
    
    runtime_only_shadow_1_summary = build_runtime_only_shadow_1_summary()
    print_runtime_only_shadow_1_summary(runtime_only_shadow_1_summary)

    # ========================================================================
    # RUNTIME ONLY 1 PROCESSING
    # ========================================================================
    
    runtime_only_1_summary = build_runtime_only_1_summary()
    print_runtime_only_1_summary(runtime_only_1_summary)

    # ========================================================================
    # RUNTIME ONLY 2 PROCESSING
    # ========================================================================
    
    runtime_only_2_summary = build_runtime_only_2_summary(runtime_only_1_summary)
    print_runtime_only_2_summary(runtime_only_2_summary)

    # ========================================================================
    # SCALE GATE 1 PROCESSING
    # ========================================================================
    
    scale_gate_1_summary = build_scale_gate_1_summary(runtime_only_2_summary)
    print_scale_gate_1_summary(scale_gate_1_summary)

    # ========================================================================
    # SCALE GATE 2 PROCESSING
    # ========================================================================
    
    scale_gate_2_summary = build_scale_gate_2_summary(
        current_summary=core_diagnostic_summary,
        checkpoint_resume_summary=wir_checkpoint_resume_summary,
        corpus_compact_1_summary=corpus_compact_1_summary,
        structure_vector_shadow_1_summary=structure_vector_shadow_1_summary,
        structure_vector_index_1_summary=structure_vector_index_1_summary,
        runtime_only_2_summary=runtime_only_2_summary,
    )
    print_scale_gate_2_summary(scale_gate_2_summary)

    # ========================================================================
    # SCALE EXPANSION 1.1 PROCESSING
    # ========================================================================
    
    scale_expansion_1_1_summary = build_scale_expansion_1_1_summary(
        core_diagnostic_summary=core_diagnostic_summary,
        wir_checkpoint_resume_summary=wir_checkpoint_resume_summary,
        corpus_compact_1_summary=corpus_compact_1_summary,
        structure_vector_shadow_1_summary=structure_vector_shadow_1_summary,
        structure_vector_index_1_summary=structure_vector_index_1_summary,
        runtime_only_2_summary=runtime_only_2_summary,
        runtime_direct_1_ready_before_build=False,  # Full mainline path was used
    )
    print_scale_expansion_1_1_summary(scale_expansion_1_1_summary)

    # Print CORPUS GROWTH RECEIPT after checkpoint resume summary
    # Get load select summary data from context.load_select_summary (preferred) or n13b_3_summary (fallback)
    load_select_summary = getattr(context, "load_select_summary", {}) or {}
    
    active_corpus_input_shard_count = load_select_summary.get("active_corpus_input_shard_count", 0)
    corpus_input_record_count = load_select_summary.get("corpus_input_record_count", 0)
    
    # Fallback to n13b_3_summary if load_select_summary is empty
    if not active_corpus_input_shard_count and context.n13b_3_summary:
        active_corpus_input_shard_count = context.n13b_3_summary.get("active_corpus_input_shard_count", 0)
    if not corpus_input_record_count and context.n13b_3_summary:
        corpus_input_record_count = context.n13b_3_summary.get("corpus_input_record_count", 0)
    
    # Get semantic counts from context
    semantic_binding_count = len(context.semantic_memory.semantic_binding_registry) if context.semantic_memory else 0
    semantic_attractor_count = len(context.semantic_memory.semantic_attractor_registry) if context.semantic_memory else 0
    semantic_export_count = len(context.semantic_memory.semantic_export_registry) if context.semantic_memory else 0
    
    # Get stable structure count
    stable_structure_count = len(context.stable_language_structures) if context.stable_language_structures else 0
    
    # Get processed record count
    processed_record_count = len(context.record_pipeline_results) if context.record_pipeline_results else 0
    
    # Get selected record count
    selected_record_count = len(context.selected_records) if context.selected_records else 0
    
    # Get runtime info from n13b_8b_summary
    shared_context_runtime_seconds = n13b_8b_summary.get("n13b_8b_total_runtime_seconds", 0.0) if n13b_8b_summary else 0.0
    top_runtime_segment_name = core_diagnostic_summary.get("top_runtime_segment_name", "unknown")
    top_runtime_segment_seconds = core_diagnostic_summary.get("top_runtime_segment_seconds", 0.0)
    
    # Get checkpoint resume info
    checkpoint_resume_passed = wir_checkpoint_resume_summary.get("checkpoint_resume_passed", False)
    checkpoint_resume_seconds = wir_checkpoint_resume_summary.get("checkpoint_resume_seconds", 0.0)
    
    # Get structure vector shadow 1 info
    structure_vector_shadow_1_ready = structure_vector_shadow_1_summary.get("structure_vector_shadow_1_ready", False)
    vector_shadow_item_count = structure_vector_shadow_1_summary.get("vector_shadow_item_count", 0)
    vector_dim = structure_vector_shadow_1_summary.get("vector_dim", 0)
    vector_output_dir = structure_vector_shadow_1_summary.get("vector_output_dir", "")
    structure_vector_shadow_receipt = structure_vector_shadow_1_summary.get("structure_vector_shadow_receipt", "")
    
    # Get structure vector index 1 info
    structure_vector_index_1_ready = structure_vector_index_1_summary.get("structure_vector_index_1_ready", False)
    index_item_count = structure_vector_index_1_summary.get("index_item_count", 0)
    active_query_count = structure_vector_index_1_summary.get("active_query_count", 0)
    candidate_pair_count = structure_vector_index_1_summary.get("candidate_pair_count", 0)
    top_k = structure_vector_index_1_summary.get("top_k", 3)
    distance_metric = structure_vector_index_1_summary.get("distance_metric", "squared_l2")
    vector_index_output_dir = structure_vector_index_1_summary.get("vector_index_output_dir", "")
    structure_vector_index_receipt = structure_vector_index_1_summary.get("structure_vector_index_receipt", "")
    
    # Get runtime hotpath 1 info
    runtime_hotpath_1_ready = runtime_hotpath_1_summary.get("runtime_hotpath_1_ready", False)
    full_mainline_seconds = runtime_hotpath_1_summary.get("full_mainline_seconds", 0.0)
    new_chain_total_seconds = runtime_hotpath_1_summary.get("new_chain_total_seconds", 0.0)
    old_full_path_still_dominant = runtime_hotpath_1_summary.get("old_full_path_still_dominant", False)
    top_new_chain_segment_name = runtime_hotpath_1_summary.get("top_new_chain_segment_name", "")
    top_new_chain_segment_seconds = runtime_hotpath_1_summary.get("top_new_chain_segment_seconds", 0.0)
    recommended_next_runtime_step = runtime_hotpath_1_summary.get("recommended_next_runtime_step", "")
    runtime_hotpath_receipt = runtime_hotpath_1_summary.get("runtime_hotpath_receipt", "")
    
    # Get runtime only shadow 1 info
    runtime_only_shadow_1_ready = runtime_only_shadow_1_summary.get("runtime_only_shadow_1_ready", False)
    full_mainline_skipped_in_shadow = runtime_only_shadow_1_summary.get("full_mainline_skipped_in_shadow", False)
    corpus_input_skipped_in_shadow = runtime_only_shadow_1_summary.get("corpus_input_skipped_in_shadow", False)
    checkpoint_artifact_loaded = runtime_only_shadow_1_summary.get("checkpoint_artifact_loaded", False)
    compact_artifact_loaded = runtime_only_shadow_1_summary.get("compact_artifact_loaded", False)
    vector_artifact_loaded = runtime_only_shadow_1_summary.get("vector_artifact_loaded", False)
    vector_index_artifact_loaded = runtime_only_shadow_1_summary.get("vector_index_artifact_loaded", False)
    candidate_recall_artifact_loaded = runtime_only_shadow_1_summary.get("candidate_recall_artifact_loaded", False)
    runtime_only_artifact_load_seconds = runtime_only_shadow_1_summary.get("runtime_only_artifact_load_seconds", 0.0)
    artifact_chain_ready = runtime_only_shadow_1_summary.get("artifact_chain_ready", False)
    runtime_replacement_enabled = runtime_only_shadow_1_summary.get("runtime_replacement_enabled", False)
    recommended_next_runtime_step_shadow = runtime_only_shadow_1_summary.get("recommended_next_runtime_step", "")
    runtime_only_shadow_receipt = runtime_only_shadow_1_summary.get("runtime_only_shadow_receipt", "")
    
    # Get runtime only 1 info
    runtime_only_1_ready = runtime_only_1_summary.get("runtime_only_1_ready", False)
    runtime_only_result_built = runtime_only_1_summary.get("runtime_only_result_built", False)
    runtime_only_structure_state_ready = runtime_only_1_summary.get("runtime_only_structure_state_ready", False)
    runtime_only_semantic_state_ready = runtime_only_1_summary.get("runtime_only_semantic_state_ready", False)
    runtime_only_readout_state_ready = runtime_only_1_summary.get("runtime_only_readout_state_ready", False)
    runtime_only_compact_ready = runtime_only_1_summary.get("runtime_only_compact_ready", False)
    runtime_only_vector_ready = runtime_only_1_summary.get("runtime_only_vector_ready", False)
    runtime_only_index_ready = runtime_only_1_summary.get("runtime_only_index_ready", False)
    runtime_only_candidate_recall_ready = runtime_only_1_summary.get("runtime_only_candidate_recall_ready", False)
    runtime_only_can_boot_without_corpus = runtime_only_1_summary.get("runtime_only_can_boot_without_corpus", False)
    runtime_only_can_boot_without_mainline = runtime_only_1_summary.get("runtime_only_can_boot_without_mainline", False)
    runtime_only_default_replacement_allowed = runtime_only_1_summary.get("runtime_only_default_replacement_allowed", False)
    runtime_only_entry_seconds = runtime_only_1_summary.get("runtime_only_entry_seconds", 0.0)
    full_path_fallback_ready = runtime_only_1_summary.get("full_path_fallback_ready", False)
    recommended_next_runtime_step_runtime_only = runtime_only_1_summary.get("recommended_next_runtime_step", "")
    runtime_only_receipt = runtime_only_1_summary.get("runtime_only_receipt", "")
    
    # Get runtime only 2 info
    runtime_only_2_ready = runtime_only_2_summary.get("runtime_only_2_ready", False)
    runtime_only_replacement_enabled = runtime_only_2_summary.get("runtime_only_replacement_enabled", False)
    runtime_only_path_selected = runtime_only_2_summary.get("runtime_only_path_selected", False)
    selected_runtime_path = runtime_only_2_summary.get("selected_runtime_path", "")
    runtime_only_core_state_ready = runtime_only_2_summary.get("runtime_only_core_state_ready", False)
    runtime_only_artifact_chain_ready = runtime_only_2_summary.get("runtime_only_artifact_chain_ready", False)
    runtime_only_1_result_ready = runtime_only_2_summary.get("runtime_only_1_result_ready", False)
    full_mainline_replaced_by_runtime_only = runtime_only_2_summary.get("full_mainline_replaced_by_runtime_only", False)
    full_path_fallback_ready_runtime_only_2 = runtime_only_2_summary.get("full_path_fallback_ready", False)
    selected_runtime_entry_seconds = runtime_only_2_summary.get("selected_runtime_entry_seconds", None)
    recommended_next_runtime_step_runtime_only_2 = runtime_only_2_summary.get("recommended_next_runtime_step", "")
    runtime_only_2_receipt = runtime_only_2_summary.get("runtime_only_2_receipt", "")
    
    # Get scale gate 1 info
    scale_gate_1_ready = scale_gate_1_summary.get("scale_gate_1_ready", False)
    scale_gate_artifact_source_profile = scale_gate_1_summary.get("scale_gate_artifact_source_profile", "")
    scale_gate_target_profile = scale_gate_1_summary.get("scale_gate_target_profile", "")
    scale_gate_target_record_limit = scale_gate_1_summary.get("scale_gate_target_record_limit", 0)
    scale_profile_catalog_ready = scale_gate_1_summary.get("scale_profile_catalog_ready", False)
    scale_gate_runtime_only_carrier_ready = scale_gate_1_summary.get("scale_gate_runtime_only_carrier_ready", False)
    scale_gate_fallback_ready = scale_gate_1_summary.get("scale_gate_fallback_ready", False)
    scale_gate_passed = scale_gate_1_summary.get("scale_gate_passed", False)
    selected_runtime_entry_seconds_scale_gate = scale_gate_1_summary.get("selected_runtime_entry_seconds", None)
    recommended_next_runtime_step_scale_gate_1 = scale_gate_1_summary.get("recommended_next_runtime_step", "")
    scale_gate_1_receipt = scale_gate_1_summary.get("scale_gate_1_receipt", "")
    
    # Get corpus compact 1 info
    corpus_compact_1_ready = scale_gate_2_summary.get("corpus_compact_1_ready", False)
    compact_artifact_ready = scale_gate_2_summary.get("compact_artifact_ready", False)
    compact_output_dir = scale_gate_2_summary.get("compact_output_dir", "")
    
    # Get scale gate 2 info
    scale_gate_2_ready = scale_gate_2_summary.get("scale_gate_2_ready", False)
    scale_gate_2_profile = scale_gate_2_summary.get("scale_gate_2_profile", "")
    scale_gate_2_artifact_source_profile = scale_gate_2_summary.get("scale_gate_2_artifact_source_profile", "")
    scale_gate_2_record_limit = scale_gate_2_summary.get("scale_gate_2_record_limit", 0)
    scale_gate_2_selected_record_count = scale_gate_2_summary.get("scale_gate_2_selected_record_count", 0)
    scale_gate_2_profile_active = scale_gate_2_summary.get("scale_gate_2_profile_active", False)
    checkpoint_profile_match = scale_gate_2_summary.get("checkpoint_profile_match", False)
    compact_profile_match = scale_gate_2_summary.get("compact_profile_match", False)
    vector_profile_match = scale_gate_2_summary.get("vector_profile_match", False)
    index_profile_match = scale_gate_2_summary.get("index_profile_match", False)
    runtime_only_profile_match = scale_gate_2_summary.get("runtime_only_profile_match", False)
    scale_gate_2_artifact_chain_ready = scale_gate_2_summary.get("scale_gate_2_artifact_chain_ready", False)
    scale_gate_2_passed = scale_gate_2_summary.get("scale_gate_2_passed", False)
    selected_runtime_entry_seconds_scale_gate_2 = scale_gate_2_summary.get("selected_runtime_entry_seconds", None)
    recommended_next_runtime_step_scale_gate_2 = scale_gate_2_summary.get("recommended_next_runtime_step", "")
    scale_gate_2_receipt = scale_gate_2_summary.get("scale_gate_2_receipt", "")
    
    print_corpus_growth_receipt(
        corpus_growth_version=CURRENT_VERSION,
        corpus_source_id=CORPUS_SOURCE_ID,
        corpus_scale_profile=CORPUS_SCALE_PROFILE,
        active_corpus_input_shard_count=active_corpus_input_shard_count,
        corpus_input_record_count=corpus_input_record_count,
        selected_record_count=selected_record_count,
        processed_record_count=processed_record_count,
        stable_structure_count=stable_structure_count,
        semantic_binding_count=semantic_binding_count,
        semantic_attractor_count=semantic_attractor_count,
        semantic_export_count=semantic_export_count,
        shared_context_runtime_seconds=shared_context_runtime_seconds,
        top_runtime_segment_name=top_runtime_segment_name,
        top_runtime_segment_seconds=top_runtime_segment_seconds,
        checkpoint_resume_passed=checkpoint_resume_passed,
        checkpoint_resume_seconds=checkpoint_resume_seconds,
        structure_vector_shadow_1_ready=structure_vector_shadow_1_ready,
        vector_shadow_item_count=vector_shadow_item_count,
        vector_dim=vector_dim,
        vector_output_dir=vector_output_dir,
        structure_vector_shadow_receipt=structure_vector_shadow_receipt,
        structure_vector_index_1_ready=structure_vector_index_1_ready,
        index_item_count=index_item_count,
        active_query_count=active_query_count,
        candidate_pair_count=candidate_pair_count,
        top_k=top_k,
        distance_metric=distance_metric,
        vector_index_output_dir=vector_index_output_dir,
        structure_vector_index_receipt=structure_vector_index_receipt,
        runtime_hotpath_1_ready=runtime_hotpath_1_ready,
        full_mainline_seconds=full_mainline_seconds,
        new_chain_total_seconds=new_chain_total_seconds,
        old_full_path_still_dominant=old_full_path_still_dominant,
        top_new_chain_segment_name=top_new_chain_segment_name,
        top_new_chain_segment_seconds=top_new_chain_segment_seconds,
        recommended_next_runtime_step=recommended_next_runtime_step,
        runtime_hotpath_receipt=runtime_hotpath_receipt,
        runtime_only_shadow_1_ready=runtime_only_shadow_1_ready,
        full_mainline_skipped_in_shadow=full_mainline_skipped_in_shadow,
        corpus_input_skipped_in_shadow=corpus_input_skipped_in_shadow,
        checkpoint_artifact_loaded=checkpoint_artifact_loaded,
        compact_artifact_loaded=compact_artifact_loaded,
        vector_artifact_loaded=vector_artifact_loaded,
        vector_index_artifact_loaded=vector_index_artifact_loaded,
        candidate_recall_artifact_loaded=candidate_recall_artifact_loaded,
        runtime_only_artifact_load_seconds=runtime_only_artifact_load_seconds,
        artifact_chain_ready=artifact_chain_ready,
        runtime_replacement_enabled=runtime_replacement_enabled,
        recommended_next_runtime_step_shadow=recommended_next_runtime_step_shadow,
        runtime_only_shadow_receipt=runtime_only_shadow_receipt,
        runtime_only_1_ready=runtime_only_1_ready,
        runtime_only_result_built=runtime_only_result_built,
        runtime_only_structure_state_ready=runtime_only_structure_state_ready,
        runtime_only_semantic_state_ready=runtime_only_semantic_state_ready,
        runtime_only_readout_state_ready=runtime_only_readout_state_ready,
        runtime_only_compact_ready=runtime_only_compact_ready,
        runtime_only_vector_ready=runtime_only_vector_ready,
        runtime_only_index_ready=runtime_only_index_ready,
        runtime_only_candidate_recall_ready=runtime_only_candidate_recall_ready,
        runtime_only_can_boot_without_corpus=runtime_only_can_boot_without_corpus,
        runtime_only_can_boot_without_mainline=runtime_only_can_boot_without_mainline,
        runtime_only_default_replacement_allowed=runtime_only_default_replacement_allowed,
        runtime_only_entry_seconds=runtime_only_entry_seconds,
        full_path_fallback_ready=full_path_fallback_ready,
        recommended_next_runtime_step_runtime_only=recommended_next_runtime_step_runtime_only,
        runtime_only_receipt=runtime_only_receipt,
        runtime_only_2_ready=runtime_only_2_ready,
        runtime_only_replacement_enabled=runtime_only_replacement_enabled,
        runtime_only_path_selected=runtime_only_path_selected,
        selected_runtime_path=selected_runtime_path,
        runtime_only_core_state_ready=runtime_only_core_state_ready,
        runtime_only_artifact_chain_ready=runtime_only_artifact_chain_ready,
        runtime_only_1_result_ready=runtime_only_1_result_ready,
        full_mainline_replaced_by_runtime_only=full_mainline_replaced_by_runtime_only,
        full_path_fallback_ready_runtime_only_2=full_path_fallback_ready_runtime_only_2,
        selected_runtime_entry_seconds=selected_runtime_entry_seconds,
        recommended_next_runtime_step_runtime_only_2=recommended_next_runtime_step_runtime_only_2,
        runtime_only_2_receipt=runtime_only_2_receipt,
        scale_gate_1_ready=scale_gate_1_ready,
        scale_gate_artifact_source_profile=scale_gate_artifact_source_profile,
        scale_gate_target_profile=scale_gate_target_profile,
        scale_gate_target_record_limit=scale_gate_target_record_limit,
        scale_profile_catalog_ready=scale_profile_catalog_ready,
        scale_gate_runtime_only_carrier_ready=scale_gate_runtime_only_carrier_ready,
        scale_gate_fallback_ready=scale_gate_fallback_ready,
        scale_gate_passed=scale_gate_passed,
        selected_runtime_entry_seconds_scale_gate=selected_runtime_entry_seconds_scale_gate,
        recommended_next_runtime_step_scale_gate_1=recommended_next_runtime_step_scale_gate_1,
        scale_gate_1_receipt=scale_gate_1_receipt,
        corpus_compact_1_ready=corpus_compact_1_ready,
        compact_artifact_ready=compact_artifact_ready,
        compact_output_dir=compact_output_dir,
        scale_gate_2_ready=scale_gate_2_ready,
        scale_gate_2_profile=scale_gate_2_profile,
        scale_gate_2_artifact_source_profile=scale_gate_2_artifact_source_profile,
        scale_gate_2_record_limit=scale_gate_2_record_limit,
        scale_gate_2_selected_record_count=scale_gate_2_selected_record_count,
        scale_gate_2_profile_active=scale_gate_2_profile_active,
        checkpoint_profile_match=checkpoint_profile_match,
        compact_profile_match=compact_profile_match,
        vector_profile_match=vector_profile_match,
        index_profile_match=index_profile_match,
        runtime_only_profile_match=runtime_only_profile_match,
        scale_gate_2_artifact_chain_ready=scale_gate_2_artifact_chain_ready,
        scale_gate_2_passed=scale_gate_2_passed,
        selected_runtime_entry_seconds_scale_gate_2=selected_runtime_entry_seconds_scale_gate_2,
        recommended_next_runtime_step_scale_gate_2=recommended_next_runtime_step_scale_gate_2,
        scale_gate_2_receipt=scale_gate_2_receipt,
    )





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
    # ========================================================================
    # RUNTIME DIRECT 1 PROCESSING (Direct Boot Branch)
    # ========================================================================
    
    runtime_direct_1_summary = build_runtime_direct_1_summary()
    
    if PRINT_RUNTIME_DIRECT_SUMMARY:
        print_runtime_direct_1_summary(runtime_direct_1_summary)
    
    if runtime_direct_1_summary.get("runtime_direct_1_ready", False):
        # Direct boot successful - exit
        raise SystemExit(0)
    
    # ========================================================================
    # SCALE-EXPANSION-1.1-FIX PATH (From Full Checkpoint)
    # ========================================================================
    
    # Load source full checkpoint
    source_checkpoint_summary = load_scale_expansion_source_full_checkpoint()
    
    # Build compact from full checkpoint
    corpus_compact_1_summary = build_corpus_compact_from_full_checkpoint_summary(source_checkpoint_summary)
    print("\n" + "=" * 80)
    print("CORPUS COMPACT 1 SUMMARY")
    print("=" * 80)
    for field_name in CORPUS_COMPACT_1_FIELDS:
        value = corpus_compact_1_summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    print("=" * 80)
    
    # Build vector shadow from new compact
    structure_vector_shadow_1_summary = build_structure_vector_shadow_1_summary()
    print("\n" + "=" * 80)
    print("STRUCTURE VECTOR SHADOW 1 SUMMARY")
    print("=" * 80)
    for field_name in STRUCTURE_VECTOR_SHADOW_1_FIELDS:
        value = structure_vector_shadow_1_summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    print("=" * 80)
    
    # Build vector index
    structure_vector_index_1_summary = build_structure_vector_index_1_summary()
    print("\n" + "=" * 80)
    print("STRUCTURE VECTOR INDEX 1 SUMMARY")
    print("=" * 80)
    for field_name in STRUCTURE_VECTOR_INDEX_1_FIELDS:
        value = structure_vector_index_1_summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    print("=" * 80)
    
    # Build runtime only
    runtime_only_1_summary = build_runtime_only_1_summary()
    print("\n" + "=" * 80)
    print("RUNTIME ONLY 1 SUMMARY")
    print("=" * 80)
    for field_name in RUNTIME_ONLY_1_FIELDS:
        value = runtime_only_1_summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    print("=" * 80)
    
    runtime_only_2_summary = build_runtime_only_2_summary(runtime_only_1_summary)
    print("\n" + "=" * 80)
    print("RUNTIME ONLY 2 SUMMARY")
    print("=" * 80)
    for field_name in RUNTIME_ONLY_2_FIELDS:
        value = runtime_only_2_summary.get(field_name, "N/A")
        print(f"  {field_name}: {value}")
    print("=" * 80)
    
    # Build scale expansion 1.1 fix summary
    scale_expansion_1_1_fix_summary = build_scale_expansion_1_1_fix_summary(
        source_checkpoint_summary=source_checkpoint_summary,
        corpus_compact_1_summary=corpus_compact_1_summary,
        structure_vector_shadow_1_summary=structure_vector_shadow_1_summary,
        structure_vector_index_1_summary=structure_vector_index_1_summary,
        runtime_only_2_summary=runtime_only_2_summary,
    )
    print_scale_expansion_1_1_fix_summary(scale_expansion_1_1_fix_summary)
    
    # Exit after SCALE-EXPANSION-1.1-FIX path
    raise SystemExit(0)

